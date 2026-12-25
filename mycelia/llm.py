"""Model client. Stdlib only.

Speaks to anything OpenAI-compatible (DeepSeek, Groq, Together, OpenRouter,
Ollama, vLLM, OpenAI) and to Anthropic. Also ships a mock provider so the
harness runs end to end with no API key, which matters for demos.

Tool calling: native when the endpoint supports it, with a JSON-block fallback
for weaker endpoints. Cheap models emit malformed calls often enough that the
fallback parser is not optional.
"""

from __future__ import annotations

import http.client
import contextlib
import json
import random
import re
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

from .config import PLANS, Config


class ModelError(RuntimeError):
    pass


class RunStop(RuntimeError):
    """A stop signal that also has to cross best-effort model calls."""


class BudgetExhausted(RunStop):
    pass


class ProviderFailure(RunStop):
    pass


class CallCancelled(RunStop):
    pass


class ProviderTimeout(RuntimeError):
    """One slow request. Not a RunStop: it fails the job that made it, not the run."""


@dataclass
class ToolCall:
    name: str
    args: dict
    id: str = ""


@dataclass
class Completion:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0
    model: str = ""
    raw: dict = field(default_factory=dict)


# --------------------------------------------------------------------------
# budget
# --------------------------------------------------------------------------


_STAGE = threading.local()


class Budget:
    """One ledger for a run: model calls, tokens, source calls, time and cost.

    Shared across threads. Each call is booked to the stage that made it
    (seed, plan, work, conclude ...), set with ``with budget.stage(...)`` on
    the calling thread, and each booking carries that stage's reason, so
    every model call in the log says why it was made.
    """

    def __init__(self, cfg: Config) -> None:
        self.cfg = cfg
        self._lock = threading.Lock()
        self.tokens_in = 0
        self.tokens_out = 0
        self.calls = 0
        self.errors = 0
        self.estimated = 0     # calls priced from an estimate (provider sent no usage)
        self.tool_calls = 0
        self.stages: dict[str, dict] = {}
        self.started = time.time()
        self.prior_seconds = 0.0
        self.on_call = None    # callback(dict) for each booked model call

    @contextlib.contextmanager
    def stage(self, name: str, reason: str = ""):
        prev = getattr(_STAGE, "v", None)
        _STAGE.v = (name, reason)
        try:
            yield
        finally:
            _STAGE.v = prev

    @staticmethod
    def current_stage() -> tuple[str, str]:
        return getattr(_STAGE, "v", None) or ("other", "")

    def _bucket(self, name: str) -> dict:
        return self.stages.setdefault(name, {"calls": 0, "tokens_in": 0, "tokens_out": 0, "tool_calls": 0})

    def record(self, tin: int, tout: int) -> None:
        name, reason = self.current_stage()
        with self._lock:
            self.tokens_in += tin
            self.tokens_out += tout
            self.calls += 1
            b = self._bucket(name)
            b["calls"] += 1
            b["tokens_in"] += tin
            b["tokens_out"] += tout
            cb = self.on_call
        if cb:
            try:
                cb({"stage": name, "reason": reason, "tokens_in": tin, "tokens_out": tout})
            except Exception:  # noqa: BLE001 (logging must never fail a call)
                pass

    def record_tool(self, tool: str = "") -> None:
        name, _ = self.current_stage()
        with self._lock:
            self.tool_calls += 1
            self._bucket(name)["tool_calls"] += 1

    @property
    def seconds(self) -> float:
        return self.prior_seconds + (time.time() - self.started)

    def afford(self, n_jobs: int, *, per_job_calls: float, final_calls: float) -> int:
        """How many of n new jobs fit, keeping room for one checked final answer.

        Counts in model calls. With a dollar budget, the calls left are the
        dollars left over the average cost of a call so far. With a call cap
        (``max_calls``) the cap counts too. A subscription run with no call
        cap is not limited here.
        """
        with self._lock:
            calls, tin, tout = self.calls, self.tokens_in, self.tokens_out
        left = None
        if self.cfg.provider not in PLANS:
            spent = self.cfg.price(tin, tout)
            per_call = spent / calls if calls and spent > 0 else self.cfg.price(3000, 500)
            if per_call > 0:
                left = max(0.0, self.cfg.budget_usd - spent) / per_call
        cap = getattr(self.cfg, "max_calls", 0) or 0
        if cap:
            left = min(left, cap - calls) if left is not None else cap - calls
        if left is None:
            return n_jobs
        fit = int((left - final_calls) // max(1.0, per_job_calls))
        return max(0, min(n_jobs, fit))

    def restore(self, snap: dict) -> None:
        """Carry spend over from an earlier session of the same run (see resume.py)."""
        with self._lock:
            self.tokens_in = int(snap.get("tokens_in", 0))
            self.tokens_out = int(snap.get("tokens_out", 0))
            self.calls = int(snap.get("calls", 0))
            self.errors = int(snap.get("errors", 0))
            self.estimated = int(snap.get("estimated", 0))
            self.tool_calls = int(snap.get("tool_calls", 0))
            self.stages = {k: dict(v) for k, v in (snap.get("stages") or {}).items() if isinstance(v, dict)}
            self.prior_seconds = float(snap.get("seconds", 0.0) or 0.0)

    def record_error(self) -> None:
        with self._lock:
            self.errors += 1

    def record_estimate(self) -> None:
        """Count a call whose tokens were estimated because the provider sent no usage."""
        with self._lock:
            self.estimated += 1

    @property
    def spent(self) -> float:
        with self._lock:
            return self.cfg.price(self.tokens_in, self.tokens_out)

    @property
    def remaining(self) -> float:
        return max(0.0, self.cfg.budget_usd - self.spent)

    @property
    def exhausted(self) -> bool:
        return self.spent >= self.cfg.budget_usd

    # Stages that make the final answer. With a call cap, every other stage
    # stops a few calls early, so the final answer always has calls left.
    FINAL_STAGES = ("evidence_check", "conclude")

    @staticmethod
    def cap_reserve(cap: int) -> int:
        return min(3, max(1, cap // 4)) if cap > 1 else 0

    def check(self) -> None:
        cap = getattr(self.cfg, "max_calls", 0) or 0
        if cap and self.calls >= cap:
            raise BudgetExhausted(f"model call cap of {cap} reached ({self.calls} calls)")
        if cap and self.current_stage()[0] not in self.FINAL_STAGES and self.calls >= cap - self.cap_reserve(cap):
            # Not BudgetExhausted: the run then still makes its checked final answer.
            raise RunStop(f"stopped work to keep room for one checked final answer "
                          f"({self.calls} of {cap} model calls used)")
        if self.exhausted:
            reason = ("local usage threshold reached" if self.cfg.provider in PLANS
                      else f"budget of ${self.cfg.budget_usd:.2f} spent")
            raise BudgetExhausted(
                f"{reason} ({self.calls} calls, {self.tokens_in + self.tokens_out:,} tokens)"
            )

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "calls": self.calls,
                "errors": self.errors,
                "estimated": self.estimated,
                "tokens_in": self.tokens_in,
                "tokens_out": self.tokens_out,
                "subscription": self.cfg.provider in PLANS,
                "plan": PLANS.get(self.cfg.provider, ""),
                "sample": self.cfg.sample,
                "spent_usd": round(self.cfg.price(self.tokens_in, self.tokens_out), 4),
                "budget_usd": self.cfg.budget_usd,
                "tool_calls": self.tool_calls,
                "seconds": round(self.prior_seconds + (time.time() - self.started), 1),
                "max_calls": getattr(self.cfg, "max_calls", 0) or 0,
                "stages": {k: dict(v) for k, v in self.stages.items()},
            }


def _estimate_tokens(messages: list[dict], tools: list[dict] | None, comp: "Completion") -> tuple[int, int]:
    """Rough token counts (~4 characters a token) for a reply that carried no usage."""
    sent = json.dumps(messages, default=str) + (json.dumps(tools, default=str) if tools else "")
    got = (comp.text or "") + "".join(c.name + json.dumps(c.args, default=str) for c in comp.tool_calls)
    return max(1, len(sent) // 4), max(1, len(got) // 4)


# --------------------------------------------------------------------------
# JSON-block fallback protocol
# --------------------------------------------------------------------------

_FENCE = re.compile(r"```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```", re.S)


def _balanced_objects(text: str) -> list[str]:
    """Pull top-level {...} runs out of prose. Cheap models love prose."""
    out, depth, start, in_str, esc = [], 0, None, False, False
    for i, ch in enumerate(text):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            if depth:
                depth -= 1
                if depth == 0 and start is not None:
                    out.append(text[start : i + 1])
                    start = None
    return out


def parse_json_tool_calls(text: str) -> list[ToolCall]:
    """Extract tool calls from model prose.

    Accepts {"tool": name, "args": {...}}, {"name":..., "arguments":...},
    and arrays of either, inside fences or bare.
    """
    cands: list[str] = [m.group(1) for m in _FENCE.finditer(text)]
    cands += _balanced_objects(text)
    seen: set[str] = set()
    calls: list[ToolCall] = []

    def take(obj) -> None:
        if isinstance(obj, list):
            for o in obj:
                take(o)
            return
        if not isinstance(obj, dict):
            return
        name = obj.get("tool") or obj.get("name") or obj.get("tool_name")
        if not isinstance(name, str) or not name:
            return
        args = obj.get("args") or obj.get("arguments") or obj.get("parameters") or {}
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except Exception:
                args = {}
        if not isinstance(args, dict):
            args = {}
        key = name + json.dumps(args, sort_keys=True, default=str)
        if key in seen:
            return
        seen.add(key)
        calls.append(ToolCall(name=name, args=args))

    for blob in cands:
        try:
            take(json.loads(blob))
        except Exception:
            continue
    return calls


def extract_json_object(text: str) -> dict | None:
    """For structured non-tool replies (plans, critiques, skills)."""
    for blob in [m.group(1) for m in _FENCE.finditer(text)] + _balanced_objects(text):
        try:
            obj = json.loads(blob)
        except Exception:
            continue
        if isinstance(obj, dict):
            return obj
        if isinstance(obj, list) and obj and isinstance(obj[0], dict):
            return {"items": obj}
    return None


# --------------------------------------------------------------------------
# client
# --------------------------------------------------------------------------


class ModelClient:
    def __init__(self, cfg: Config, budget: Budget, *, stop: threading.Event | None = None) -> None:
        self.cfg = cfg
        self.budget = budget
        self._stop = stop if stop is not None else threading.Event()
        self._mock = _MockBackend(demo=cfg.demo) if cfg.provider == "mock" else None
        # Models that refused an effort setting; later calls leave it out.
        self._no_effort: set[str] = set()

    # ------------------------------------------------------------------

    def complete(
        self,
        messages: list[dict],
        *,
        model: str | None = None,
        tools: list[dict] | None = None,
        max_tokens: int | None = None,
        temperature: float | None = None,
        retries: int = 2,
    ) -> Completion:
        if retries < 0:
            raise ValueError("retries must be nonnegative")
        model = model or self.cfg.model_work
        max_tokens = max_tokens or self.cfg.max_tokens
        temperature = self.cfg.temperature if temperature is None else temperature

        for attempt in range(retries + 1):
            if self._stop.is_set():
                raise CallCancelled("run stopped")
            self.budget.check()
            if self.cfg.provider == "claude":
                from .claude_code import complete as claude_complete
                from .codex_models import EFFORT_TIMEOUT
                effort = self.cfg.effort or ""
                timeout = max(self.cfg.request_timeout, EFFORT_TIMEOUT.get(effort or "high", 0))
                try:
                    comp = claude_complete(messages, model, tools, timeout, self._stop, effort)
                except ProviderFailure:
                    self.budget.record_error()
                    raise
                self.budget.record(comp.tokens_in, comp.tokens_out)
                return comp
            if self.cfg.provider == "codex":
                from .codex import complete
                try:
                    from .codex_models import EFFORT_TIMEOUT
                    effort = self.cfg.effort or "high"
                    timeout = max(self.cfg.request_timeout, EFFORT_TIMEOUT.get(effort, 0))
                    comp = complete(messages, model, tools, timeout, self._stop, effort)
                except ProviderTimeout:
                    self.budget.record_error()
                    if attempt < retries:
                        continue
                    raise
                except ProviderFailure:
                    self.budget.record_error()
                    raise
                self.budget.record(comp.tokens_in, comp.tokens_out)
                return comp
            if self._mock is not None:
                comp = self._mock.complete(messages, tools)
                self.budget.record(comp.tokens_in, comp.tokens_out)
                return comp
            retry_after = 0
            effort = "" if model in self._no_effort else (self.cfg.effort or "")
            try:
                if self.cfg.provider == "anthropic":
                    comp = self._anthropic(messages, model, tools, max_tokens, temperature, effort)
                else:
                    comp = self._openai(messages, model, tools, max_tokens, temperature, effort)
                if not comp.tokens_in and not comp.tokens_out:
                    # Some endpoints omit usage. Counting the call as free would let
                    # --budget be overrun silently, so estimate ~4 characters a token.
                    comp.tokens_in, comp.tokens_out = _estimate_tokens(messages, tools, comp)
                    self.budget.record_estimate()
                self.budget.record(comp.tokens_in, comp.tokens_out)
                if not comp.tool_calls and tools and comp.text:
                    comp.tool_calls = parse_json_tool_calls(comp.text)
                return comp
            except RunStop:
                raise
            except urllib.error.HTTPError as exc:
                # A provider's response body or URL may contain credentials.
                # Keep only the status code in job notes and reports.
                exc.close()
                self.budget.record_error()
                last = f"provider returned HTTP {exc.code}"
                if exc.code == 400 and effort:
                    # This model has no effort setting. Retry at once without it.
                    self._no_effort.add(model)
                    continue
                if exc.code in (401, 403):
                    raise ProviderFailure(f"{last}. Check the configured key and model access.") from None
                if 400 <= exc.code < 500 and exc.code not in (408, 409, 425, 429):
                    raise ModelError(last) from None
                delay = str((exc.headers or {}).get("Retry-After", "")).strip()
                if delay.isascii() and delay.isdigit():
                    if len(delay) > 9 or int(delay) > self.cfg.request_timeout:
                        raise ProviderFailure(f"{last}. Requested retry delay exceeds the request timeout.") from None
                    retry_after = int(delay)
            except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError,
                    AttributeError, IndexError) as exc:
                self.budget.record_error()
                last = type(exc).__name__
            if attempt >= retries:
                break
            delay = max(retry_after, 1.5 * 2**attempt + random.random())
            if self._stop.wait(delay):
                raise CallCancelled("run stopped during retry")
        raise ModelError(f"model call failed after {retries + 1} attempts: {last}")

    # ------------------------------------------------------------------

    def _post(self, url: str, payload: dict, headers: dict) -> dict:
        body = json.dumps(payload).encode()
        # Credentials go on as unredirected headers: urllib replays ordinary
        # headers to whatever host a 3xx names, which would hand the provider's
        # key to another host. Everything else may follow the redirect.
        secret = ("authorization", "x-api-key", "api-key", "x-goog-api-key",
                  "proxy-authorization", "cookie")
        safe = {k: v for k, v in headers.items() if k.lower() not in secret}
        req = urllib.request.Request(url, data=body, headers=safe, method="POST")
        for key, value in headers.items():
            if key.lower() in secret:
                req.add_unredirected_header(key, value)
        with urllib.request.urlopen(req, timeout=self.cfg.request_timeout) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))

    def _openai(self, messages, model, tools, max_tokens, temperature, effort="") -> Completion:
        payload: dict = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        if effort:
            if self.cfg.provider == "openrouter":
                payload["reasoning"] = {"effort": effort}
            else:
                payload["reasoning_effort"] = effort
        if tools and self.cfg.native_tools:
            payload["tools"] = [
                {"type": "function", "function": t} for t in tools
            ]
            payload["tool_choice"] = "auto"

        headers = {"Content-Type": "application/json"}
        if self.cfg.api_key:
            headers["Authorization"] = f"Bearer {self.cfg.api_key}"

        data = self._post(f"{self.cfg.base_url.rstrip('/')}/chat/completions", payload, headers)
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        text = msg.get("content") or ""
        calls: list[ToolCall] = []
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function") or {}
            try:
                args = json.loads(fn.get("arguments") or "{}")
            except Exception:
                args = {}
            calls.append(
                ToolCall(name=fn.get("name", ""), args=args if isinstance(args, dict) else {}, id=tc.get("id", ""))
            )
        usage = data.get("usage") or {}
        return Completion(
            text=text if isinstance(text, str) else str(text),
            tool_calls=calls,
            tokens_in=int(usage.get("prompt_tokens") or 0),
            tokens_out=int(usage.get("completion_tokens") or 0),
            model=model,
            raw=data,
        )

    def _anthropic(self, messages, model, tools, max_tokens, temperature, effort="") -> Completion:
        system_parts = [m["content"] for m in messages if m.get("role") == "system"]
        convo = [m for m in messages if m.get("role") != "system"]
        # Current Claude models reject temperature, so it is not sent.
        payload: dict = {
            "model": model,
            "messages": convo or [{"role": "user", "content": "continue"}],
            "max_tokens": max_tokens,
        }
        if effort:
            payload["output_config"] = {"effort": effort}
        if system_parts:
            payload["system"] = "\n\n".join(system_parts)
        if tools and self.cfg.native_tools:
            payload["tools"] = [
                {
                    "name": t["name"],
                    "description": t.get("description", ""),
                    "input_schema": t.get("parameters") or {"type": "object", "properties": {}},
                }
                for t in tools
            ]

        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.cfg.api_key,
            "anthropic-version": "2023-06-01",
        }
        data = self._post(f"{self.cfg.base_url.rstrip('/')}/messages", payload, headers)
        text, calls = "", []
        for block in data.get("content") or []:
            if block.get("type") == "text":
                text += block.get("text") or ""
            elif block.get("type") == "tool_use":
                calls.append(
                    ToolCall(
                        name=block.get("name", ""),
                        args=block.get("input") or {},
                        id=block.get("id", ""),
                    )
                )
        usage = data.get("usage") or {}
        return Completion(
            text=text,
            tool_calls=calls,
            tokens_in=int(usage.get("input_tokens") or 0),
            tokens_out=int(usage.get("output_tokens") or 0),
            model=model,
            raw=data,
        )


# --------------------------------------------------------------------------
# mock backend
# --------------------------------------------------------------------------


class _MockBackend:
    """Offline stand-in.

    It is not pretending to be smart. It makes syntactically valid tool calls
    against whatever registry it is handed and emits structured JSON for the
    planner, critic and inducer, so the control flow, the UI and the real API
    tools can all be exercised with no key. Findings it writes are labelled
    as mock in provenance.
    """

    def __init__(self, *, demo: bool = False) -> None:
        self._demo = demo
        self._n = 0
        self._rng = random.Random(7)

    def complete(self, messages: list[dict], tools: list[dict] | None) -> Completion:
        self._n += 1
        time.sleep(self._rng.uniform(0.12, 0.5))
        blob = "\n".join(str(m.get("content", "")) for m in messages)
        tin = max(1, len(blob) // 4)

        # Stop calling tools once the worker has results, so the closing-JSON
        # path, the critic and the frontier all actually get exercised.
        rounds = sum(1 for m in messages if m.get("role") == "assistant")
        if tools and (rounds >= 2 or (rounds and tools[0]["name"].startswith("sample_"))):
            payload = self._worker_findings(messages)
            text = f"```json\n{json.dumps(payload, indent=2)}\n```"
            return Completion(
                text=text, tokens_in=tin, tokens_out=max(1, len(text) // 4), model="mock"
            )

        if tools:
            spec = self._rng.choice(tools)
            args = self._fabricate_args(spec, blob)
            text = (
                f"Calling `{spec['name']}` to make progress on the current job.\n\n"
                f"```json\n{json.dumps({'tool': spec['name'], 'args': args})}\n```"
            )
            return Completion(
                text=text,
                tool_calls=[ToolCall(name=spec["name"], args=args)],
                tokens_in=tin,
                tokens_out=max(1, len(text) // 4),
                model="mock",
            )

        payload = self._structured(blob)
        text = f"```json\n{json.dumps(payload, indent=2)}\n```"
        return Completion(
            text=text, tokens_in=tin, tokens_out=max(1, len(text) // 4), model="mock"
        )

    # -- helpers --------------------------------------------------------

    def _fabricate_args(self, spec: dict, context: str) -> dict:
        schema = spec.get("parameters") or {}
        props: dict = schema.get("properties") or {}
        required = schema.get("required") or list(props)[:1]
        subject = self._subject(context)
        args: dict = {}
        for key in required:
            meta = props.get(key, {}) or {}
            typ = meta.get("type", "string")
            if "enum" in meta and meta["enum"]:
                args[key] = meta["enum"][0]
            elif typ == "integer":
                args[key] = int(meta.get("default") or 5)
            elif typ == "number":
                args[key] = float(meta.get("default") or 1.0)
            elif typ == "boolean":
                args[key] = bool(meta.get("default", True))
            elif typ == "array":
                args[key] = [subject]
            else:
                args[key] = meta.get("default") or subject
        return args

    _STOP = {
        "the", "and", "for", "with", "that", "this", "from", "into", "goal",
        "job", "task", "tool", "tools", "call", "step", "you", "your", "are",
        "use", "using", "find", "which", "what", "about", "their", "them",
    }

    def _subject(self, context: str) -> str:
        # Prefer the actual job objective or run goal, so mock tool calls hit
        # real data and the demo run reads coherently instead of picking
        # capitalised words out of the system prompt.
        for marker in ("YOUR JOB:", "GOAL OF THE RUN:", "GOAL:", "QUESTION:"):
            idx = context.find(marker)
            if idx != -1:
                line = context[idx + len(marker) :].splitlines()[0].strip()
                line = re.sub(r"\(bias toward .*?\)", "", line).strip()
                phrase = " ".join(
                    w for w in line.split() if w.lower() not in self._STOP
                )[:60].strip(" ?.,:;")
                if len(phrase) > 3:
                    return phrase
        words = re.findall(r"[A-Za-z][A-Za-z0-9-]{3,}", context[-1800:])
        caps = [w for w in words if w[0].isupper() and w.lower() not in self._STOP]
        pool = caps or [w for w in words if w.lower() not in self._STOP]
        return self._rng.choice(pool) if pool else "kinase"

    def _worker_findings(self, messages: list[dict]) -> dict:
        """Build a closing findings block out of the real tool output."""
        results = [
            str(m.get("content", ""))
            for m in messages
            if m.get("role") == "user" and "source:" in str(m.get("content", ""))
        ]
        tail = results[-1] if results else ""
        if not tail:
            tail = str(messages[-1].get("content", ""))
        source = tail.partition("\nsource: ")[2].split("\n")[0]
        index = re.match(r"result_index: (\d+)\n", tail)
        if index:
            tail = tail[index.end():]
        body = " ".join(tail.partition("\nsource: ")[0].split())[:600]
        title = f"Mock synthesis of retrieved data ({self._n})"
        if self._demo:
            role = source.rsplit("/", 1)[-1]
            title = {"clinical": "Trial outcomes", "target": "Protein link",
                     "literature": "Citations"}.get(role, f"Sample {role} record")
        if not body or body.startswith("ERROR"):
            return {"findings": [], "next_questions": [], "dead_end": True}
        return {
            "findings": [
                {
                    "title": title,
                    "summary": body,
                    "source": source,
                    "result_index": int(index.group(1)) if index else None,
                    "confidence": round(self._rng.uniform(0.5, 0.85), 2),
                }
            ],
            "next_questions": [] if self._demo else [f"follow up on {self._subject(tail)}"],
            "dead_end": False,
        }

    def _structured(self, context: str) -> dict:
        if self._demo:
            from .demo import demo_response
            response = demo_response(context)
            if response is not None:
                return response
        subject = self._subject(context)
        # Route on distinctive phrases from each prompt rather than loose
        # keywords, which previously mis-routed the planner to the skill shape.
        if "You write the conclusion of a research run" in context:
            ids = re.findall(r"^\[([\w-]+)\]", context, re.M)
            return {"answer": "supported" if ids else "unclear",
                    "statement": "Simulated conclusion from the mock provider.",
                    "for": ids[:2], "against": []}
        if "You check a run's conclusion" in context:
            return {"verdict": "admit", "reason": "Simulated review from the mock provider."}
        if "You are the verifier" in context:
            verdict = self._rng.choices(["admit", "defer", "reject"], [6, 2, 2])[0]
            return {
                "verdict": verdict,
                "confidence": round(self._rng.uniform(0.45, 0.9), 2),
                "reason": f"Simulated {verdict} decision from the mock provider.",
            }
        if "You review a proposed skill" in context:
            return {
                "verdict": self._rng.choices(["admit", "defer", "reject"], [5, 3, 2])[0],
                "reason": "mock review",
            }
        if "reusable procedure" in context:
            return {
                "skills": [
                    {
                        "name": f"mock_skill_{self._n}",
                        "goal": f"handle {subject} lookups without wasted calls",
                        "condition": f"the job mentions {subject}",
                        "action": "query the activity database before the literature",
                        "evidence": "mock-induction",
                    }
                ]
            }
        if "Break a drug-discovery goal" in context:
            return {
                "questions": [
                    f"Which protein targets have the strongest evidence for {subject}?",
                    f"What small-molecule binders are already known for {subject}?",
                    f"What clinical trials have been run in {subject}, and which stopped?",
                    f"Is there an experimental or predicted structure for {subject}?",
                    f"What is the published evidence base for {subject}?",
                ]
            }
        if "Answer using ONLY the run state" in context:
            return {"answer": f"mock answer about {subject} from the blackboard only"}
        return {
            "rationale": f"mock planner: expanding the frontier around {subject}",
            "jobs": [
                {
                    "role": role,
                    "objective": f"{obj} for {subject}",
                    "success": "a finding with a provenance record",
                }
                for role, obj in self._rng.sample(
                    [
                        ("literature", "summarise recent evidence"),
                        ("target", "score disease association"),
                        ("chem", "retrieve known actives"),
                        ("structure", "locate a usable 3D structure"),
                        ("clinical", "map trial precedent"),
                    ],
                    k=3,
                )
            ],
        }
