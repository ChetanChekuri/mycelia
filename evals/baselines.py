#!/usr/bin/env python3
"""Comparison baselines for the target-ID eval. Stdlib only.

Run from the repo root:  python -m evals.baselines --mode no_tools|plain_agent ... "<question>"

  no_tools     one model call, answering from memory.
  plain_agent  the same model with the research tools Mycelia's literature, target
               and clinical workers get, in a simple loop of at most --steps model
               calls. No planner, critic or blackboard.

Both write the same event log as a Mycelia run, straight into --out:
events.jsonl with run_start, configuration, (tool_call...), conclusion, usage and
run_stop, so evals/score.py scores all three modes the same way.

Step cap (plain_agent): if the model has not produced its final JSON after --steps
calls, the run stops with run_stop failed=false and NO conclusion event. The scorer
sees that as status "partial" (not scored). There is no forced final answer.
The same applies when the budget runs out: partial, not failed. A provider error
or a quota/rate limit is a failed run.

The "answer" definitions below are copied from CONCLUDE_SYSTEM in mycelia/agents.py
and must be kept in step with it by hand. Unlike Mycelia's conclusion step, no
rule downgrades "supported" when the model names a blocking problem: the raw
answer is scored.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mycelia.config import Config  # noqa: E402
from mycelia.llm import (Budget, Completion, ModelClient, RunStop,  # noqa: E402
                         BudgetExhausted, ModelError, extract_json_object)
from mycelia.tools import build_registry  # noqa: E402

ANSWERS = ("supported", "not_supported", "unclear", "not_applicable")
TOOL_ROLES = ("literature", "target", "clinical")
RESULT_CHARS = 5000
MAX_CITATIONS = 50

DEFINITIONS = """\
Answer the question with one of:
  supported       the evidence shows the claim holds
  not_supported   the evidence shows it does not hold (e.g. failed trials)
  unclear         the evidence is mixed, indirect or too thin to decide
  not_applicable  the question is not a yes/no question

When the question asks whether a target is a valid drug target for a disease,
"holds" means a drug acting on the target helps patients with that disease at
an acceptable risk: an approved drug for that disease, or positive late-phase
trials with no blocking problem. Benefit alone is not enough. If the evidence
shows benefit but also a blocking problem, answer unclear. If trials of drugs on
the target failed to show benefit, answer not_supported, even when a safety
problem was also reported: a blocking problem only matters for a drug that
worked.

A blocking problem is one reported as stopping or holding back the drug for this
disease: a clinical hold, trials halted or ended for safety, a regulatory
rejection or withdrawal, or development discontinued. Known side effects listed
for an approved drug are not blocking problems.
"""

FORMAT = """\
Reply with ONLY {"answer": "supported", "statement": "two or three sentences",
"citations": ["PMID:12345678", "NCT01234567", "CHEMBL25"], "blocking": "none"}
In "citations" list the sources your answer rests on (PMIDs, NCT ids, ChEMBL ids,
DOIs). Cite only sources you are sure exist. Use [] if you have none. In
"blocking" name any blocking problem, or write "none".
"""

NO_TOOLS_SYSTEM = ("You answer a drug-target evidence question from your own knowledge. "
                   "You have no tools.\n\n" + DEFINITIONS + "\n" + FORMAT)

PLAIN_SYSTEM = """\
You answer a drug-target evidence question. You have @N@ research tools and at most
@STEPS@ model calls in total, including the final answer. Call one tool at a time.
Use the tools to check the evidence, then answer.

TOOLS:
@TOOLS@

""" + DEFINITIONS + "\n" + FORMAT + """
Your final reply must be only that JSON, with no tool call.
"""


class EventLog:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._fh = path.open("w", encoding="utf-8")

    def write(self, kind: str, **payload) -> None:
        self._fh.write(json.dumps({**payload, "at": round(time.time(), 3), "kind": kind},
                                  default=str) + "\n")
        self._fh.flush()

    def close(self) -> None:
        self._fh.close()


def parse_answer(text: str) -> dict | None:
    """The final JSON as a conclusion dict, or None when there is no valid answer."""
    obj = extract_json_object(text or "")
    if not isinstance(obj, dict):
        return None
    answer = str(obj.get("answer", "")).strip().lower().replace("-", "_").replace(" ", "_")
    if answer not in ANSWERS:
        return None
    raw = obj.get("citations")
    if isinstance(raw, str):
        raw = [raw]
    cites = []
    for c in raw if isinstance(raw, list) else []:
        s = " ".join(str(c).split())[:300]
        if s and s not in cites:
            cites.append(s)
    blocking = " ".join(str(obj.get("blocking") or "").split())[:300]
    if blocking.lower().strip(" .") in ("", "none", "no", "n/a", "na", "null"):
        blocking = ""
    return {"answer": answer, "proposed": answer,
            "statement": " ".join(str(obj.get("statement") or "").split())[:800],
            "for": [], "against": [], "blocking": blocking,
            "citations": cites[:MAX_CITATIONS], "status": "accepted"}


def usage_record(budget: Budget, provider_usage: list[dict]) -> dict:
    snap = budget.snapshot()
    total = snap["tokens_in"] + snap["tokens_out"]
    if snap["calls"] == 0 or total == 0:
        kind = "unavailable"
    elif snap["estimated"] > 0 or budget.cfg.provider == "mock":
        kind = "estimated"
    else:
        kind = "reported"
    rec = {"calls": snap["calls"], "tokens_in": snap["tokens_in"],
           "tokens_out": snap["tokens_out"], "usage_kind": kind}
    if provider_usage:
        rec["provider_usage"] = provider_usage
    return rec


def tool_union(registry) -> list[dict]:
    seen: dict[str, dict] = {}
    for role in TOOL_ROLES:
        for spec in registry.specs_for_role(role):
            seen.setdefault(spec["name"], spec)
    return list(seen.values())


def _tool_doc(tools: list[dict]) -> str:
    return "\n".join(
        f"  - {t['name']}({', '.join((t['parameters'].get('properties') or {}).keys())})"
        f"\n      {t['description']}" for t in tools)


def run_baseline(cfg: Config, mode: str, question: str, out: Path, steps: int = 8,
                 client: ModelClient | None = None, registry=None) -> int:
    """Run one baseline into out. Returns 0 unless the run failed."""
    out.mkdir(parents=True, exist_ok=True)
    log = EventLog(out / "events.jsonl")
    budget = Budget(cfg)
    client = client or ModelClient(cfg, budget)
    budget = client.budget
    provider_usage: list[dict] = []
    failed, reason, concl = False, "completed", None

    log.write("run_start", goal=question, mode=mode, schema="eval-baseline-1")
    log.write("configuration", provider=cfg.provider, model=cfg.model_work,
              effort=cfg.effort, budget_usd=cfg.budget_usd, mode=mode,
              steps=steps if mode == "plain_agent" else None)

    def call(messages, tools, max_tokens) -> Completion:
        comp = client.complete(messages, model=cfg.model_work, tools=tools, max_tokens=max_tokens)
        u = (comp.raw or {}).get("usage") if isinstance(comp.raw, dict) else None
        if u:
            provider_usage.append(u)
        return comp

    try:
        if mode == "no_tools":
            messages = [{"role": "system", "content": NO_TOOLS_SYSTEM},
                        {"role": "user", "content": f"QUESTION: {question}"}]
            concl = parse_answer(call(messages, None, 800).text)
            if concl is None:
                reason = "no valid final answer"
        else:
            registry = registry or build_registry(allow_code_exec=False, http_cache=cfg.http_cache)
            tools = tool_union(registry)
            allowed = {t["name"] for t in tools}
            system = (PLAIN_SYSTEM.replace("@N@", str(len(tools))).replace("@STEPS@", str(steps))
                      .replace("@TOOLS@", _tool_doc(tools)))
            messages = [{"role": "system", "content": system},
                        {"role": "user", "content": f"QUESTION: {question}"}]
            reason = "step cap reached"
            n_results = 0
            for _ in range(steps):
                comp = call(messages, tools, 1200)
                if not comp.tool_calls:
                    concl = parse_answer(comp.text)
                    if concl is not None:
                        reason = "completed"
                        break
                    messages.append({"role": "assistant", "content": comp.text or "(empty)"})
                    messages.append({"role": "user", "content":
                                     "Reply with ONLY the final JSON answer, or call a tool."})
                    continue
                tc = comp.tool_calls[0]
                if tc.name not in allowed:
                    res_text, ok = f"ERROR from {tc.name}: tool outside this tool set", False
                else:
                    res = registry.call(tc.name, tc.args)
                    res_text, ok = res.for_model(), res.ok
                n_results += 1
                log.write("tool_call", tool=tc.name, args=tc.args, ok=ok)
                messages.append({"role": "assistant", "content": comp.text or f"calling {tc.name}"})
                messages.append({"role": "user",
                                 "content": f"result_index: {n_results}\n" + res_text[:RESULT_CHARS]})
    except BudgetExhausted as exc:
        reason = f"budget: {exc}"
        concl = None
    except (RunStop, ModelError) as exc:
        failed, reason = True, f"{type(exc).__name__}: {exc}"
        log.write("error", message=reason)
        print(f"error: {reason}", file=sys.stderr)
    except Exception as exc:  # noqa: BLE001 (record any crash as a failed run)
        failed, reason = True, f"{type(exc).__name__}: {exc}"
        log.write("error", message=reason)
        print(f"error: {reason}", file=sys.stderr)

    if concl is not None and not failed:
        log.write("conclusion", **concl)
    usage = usage_record(budget, provider_usage)
    log.write("usage", **usage)
    log.write("run_stop", reason=reason, budget=budget.snapshot(), failed=failed)
    log.close()
    print(f"{mode}: {'failed' if failed else ('answered ' + concl['answer'] if concl else 'partial')}"
          f" ({reason})")
    return 1 if failed else 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--mode", required=True, choices=("no_tools", "plain_agent"))
    ap.add_argument("--provider", default="mock")
    ap.add_argument("--model")
    ap.add_argument("--effort")
    ap.add_argument("--budget", type=float, default=0.5, help="USD")
    ap.add_argument("--steps", type=int, default=8, help="plain_agent: max model calls")
    ap.add_argument("--out", type=Path, required=True, help="attempt dir for events.jsonl")
    ap.add_argument("question", nargs="+")
    return ap


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass
    ap = build_parser()
    a = ap.parse_args(argv)
    if a.steps < 1:
        ap.error("--steps must be positive")
    if not math.isfinite(a.budget) or a.budget <= 0:
        ap.error("--budget must be finite and positive")
    overrides: dict = {"budget_usd": a.budget}
    if a.model:
        overrides.update(model_plan=a.model, model_work=a.model, model_crit=a.model)
    if a.effort:
        overrides["effort"] = "" if a.effort == "auto" else a.effort
    try:
        cfg = Config.load(provider=a.provider, **overrides)
    except SystemExit as exc:
        print(f"configuration error: {exc}", file=sys.stderr)
        return 2
    return run_baseline(cfg, a.mode, " ".join(a.question).strip(), a.out, a.steps)


if __name__ == "__main__":
    raise SystemExit(main())
