"""What this computer can reach: signed-in plans, API keys, local models.

Reports only what a provider actually tells us. No provider publishes how much
of a subscription plan is left or when it resets, so nothing here invents a
figure: a plan reports its tier and no more. Two providers publish a credit
balance for an API key, and those are reported as the provider gives them.

Nothing in a snapshot carries a key, a token, an email address or an
organisation name. Standard library only.
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, asdict, field
from pathlib import Path

from .config import PRESETS, PLANS, _load_dotenv

# How long a snapshot is reused before the checks run again. The CLI checks
# start processes and the balance checks go over the network, so the page is
# free to poll.
CACHE_SECONDS = 30.0

# Providers whose calls run on a signed-in plan on this computer.
# Order sets the order of the panel.
ORDER = ("claude", "codex", "ollama", "anthropic", "openai", "openrouter",
         "deepseek", "groq", "together", "mock")

LABELS = {
    "claude": "Claude",
    "codex": "ChatGPT",
    "ollama": "Ollama (local)",
    "anthropic": "Anthropic API",
    "openai": "OpenAI API",
    "openrouter": "OpenRouter",
    "deepseek": "DeepSeek",
    "groq": "Groq",
    "together": "Together",
    "mock": "Mock",
}

# ready: usable right now. setup: installed or known, but needs a sign-in or a
# key. missing: not on this computer at all.
READY, SETUP, MISSING = "ready", "setup", "missing"


@dataclass
class Connection:
    key: str
    label: str
    kind: str              # plan | api key | local | built-in
    state: str             # READY | SETUP | MISSING
    detail: str            # one short line for the panel
    model: str = ""
    limits: str = ""       # what the provider says about remaining usage
    tags: list = field(default_factory=list)


def _env() -> dict:
    """The environment the CLI adapters run in, for shutil.which."""
    return {"PATH": os.environ.get("PATH", "")}


def _safe_text(value, limit: int = 160) -> str:
    """One line of plain text from external data: no control characters, bounded."""
    text = str(value if value is not None else "")
    text = "".join(" " if (ord(ch) < 32 or ord(ch) == 127) else ch for ch in text)
    text = " ".join(text.split())
    return text[:limit]


def _run(args: list, timeout: float, env: dict) -> tuple[int, str]:
    """Run a status command. env is the adapter's own allowlist: no API keys."""
    try:
        done = subprocess.run(args, capture_output=True, timeout=timeout, env=env,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""
    out = (done.stdout + done.stderr).decode("utf-8", "replace")
    return done.returncode, out


def _claude(probe: bool = True) -> Connection:
    """Claude Code's own sign-in. claude auth status reports the plan tier and
    when the sign-in expires. It also reports the account's email address and
    organisation, which stay out of the snapshot."""
    label, model = LABELS["claude"], PRESETS["claude"]["model"]
    if not probe:
        return Connection("claude", label, "plan", SETUP, "Not checked.", model)
    if not shutil.which("claude", path=_env()["PATH"]):
        return Connection("claude", label, "plan", MISSING,
                          "Claude Code is not installed on this computer.", model)
    from .claude_code import _environment
    code, out = _run([shutil.which("claude", path=_env()["PATH"]), "auth", "status"], 15, _environment())
    try:
        status = json.loads(out[out.index("{"):out.rindex("}") + 1])
    except (ValueError, IndexError):
        status = {}
    if not (isinstance(status, dict) and status.get("loggedIn")):
        return Connection("claude", label, "plan", SETUP,
                          "Signed out. Run: claude auth login", model)
    if status.get("authMethod") != "claude.ai":
        return Connection("claude", label, "plan", SETUP,
                          "Signed in, but not with a Claude account. "
                          "Run: claude auth login", model)
    tier = _safe_text(status.get("planTier") or status.get("subscriptionType") or "").strip()
    detail = f"Signed in on the {tier.capitalize()} plan." if tier else "Signed in."
    return Connection("claude", label, "plan", READY, detail, model,
                      "Claude does not report how much of the plan is left.")


def _codex(probe: bool = True) -> Connection:
    """The Codex CLI's ChatGPT sign-in. codex login status says whether the
    sign-in exists and nothing else: no plan name, no usage."""
    label, model = LABELS["codex"], PRESETS["codex"]["model"]
    if not probe:
        return Connection("codex", label, "plan", SETUP, "Not checked.", model)
    exe = shutil.which("codex", path=_env()["PATH"])
    if not exe:
        return Connection("codex", label, "plan", MISSING,
                          "The Codex CLI is not installed on this computer.", model)
    from .codex import _environment
    code, out = _run([exe, "login", "status"], 12, _environment())
    if code or "logged in using chatgpt" not in out.lower():
        return Connection("codex", label, "plan", SETUP,
                          "Signed out. Run: codex login", model)
    return Connection("codex", label, "plan", READY, "Signed in to ChatGPT.", model,
                      "Codex does not report how much of the plan is left.")


def _ollama(probe: bool) -> Connection:
    """A local Ollama server. Models run on this computer, so there is no
    quota and no spend. The model list comes from the server itself."""
    label = LABELS["ollama"]
    base = PRESETS["ollama"]["base_url"]
    if not probe:
        return Connection("ollama", label, "local", SETUP,
                          "Not checked.", PRESETS["ollama"]["model"])
    try:
        with urllib.request.urlopen(base.replace("/v1", "") + "/api/tags", timeout=1.5) as res:
            data = json.loads(res.read().decode("utf-8", "replace"))
    except (urllib.error.URLError, OSError, ValueError, TimeoutError):
        return Connection("ollama", label, "local", MISSING,
                          "No local server on port 11434.", PRESETS["ollama"]["model"])
    raw_models = data.get("models") if isinstance(data, dict) else []
    if not isinstance(raw_models, list):
        raw_models = []
    names = [_safe_text(m.get("name", ""), 80) for m in raw_models if isinstance(m, dict)]
    names = [n for n in names if n][:4]
    detail = f"Running with {len(raw_models)} model(s)." if names else "Running, no models pulled."
    return Connection("ollama", label, "local", READY if names else SETUP, detail,
                      names[0] if names else "",
                      "Runs on this computer: no usage limit and no spend.",
                      names)


def _authorized(url: str, key: str) -> dict:
    """GET a JSON object with the key. A redirect does not carry the key along."""
    req = urllib.request.Request(url)
    req.add_unredirected_header("Authorization", f"Bearer {key}")
    with urllib.request.urlopen(req, timeout=4) as res:
        return json.loads(res.read(1 << 20).decode("utf-8", "replace")) or {}


def _balance(provider: str, key: str) -> str:
    """The credit balance a provider publishes for an API key. Only two do.
    The key goes in the Authorization header and never into the result."""
    try:
        if provider == "openrouter":
            d = _authorized("https://openrouter.ai/api/v1/key", key).get("data") or {}
            used, limit = d.get("usage"), d.get("limit")
            used_ok = isinstance(used, (int, float)) and not isinstance(used, bool) and math.isfinite(used)
            limit_ok = isinstance(limit, (int, float)) and not isinstance(limit, bool) and math.isfinite(limit)
            if used_ok and limit_ok:
                return f"${max(0.0, limit - used):.2f} of ${limit:.2f} credit left."
            if used_ok:
                return f"${used:.2f} used. No credit limit set on this key."
        elif provider == "deepseek":
            d = _authorized("https://api.deepseek.com/user/balance", key)
            infos = d.get("balance_infos") or []
            if infos and isinstance(infos[0], dict):
                total = _safe_text(infos[0].get("total_balance", "?"), 40)
                currency = _safe_text(infos[0].get("currency", ""), 12)
                return f"{total} {currency} left.".strip()
    except Exception:  # noqa: BLE001 - offline, refused, or an unexpected reply shape
        return "Balance could not be read."
    return ""


def _api(provider: str, probe: bool) -> Connection:
    """A provider that bills an API key. Having a key says a call can be made,
    not that it will succeed: only a real call proves that."""
    preset = PRESETS[provider]
    label, model = LABELS[provider], preset["model"]
    # Same lookup as Config.load/webui.provider_key: a shared MYCELIA_API_KEY
    # can stand in for the provider-specific variable.
    key_env = preset["key_env"]
    own = os.environ.get(key_env, "").strip()
    key = os.environ.get("MYCELIA_API_KEY", "").strip() or own
    if not key:
        return Connection(provider, label, "api key", SETUP,
                          f"No key. Set {key_env}.", model)
    limits = ""
    if probe and provider in ("openrouter", "deepseek"):
        # The shared key may belong to any provider, so it is never sent out
        # just to draw this panel. Only the provider's own key is.
        limits = _balance(provider, own) if own else "Balance not checked: the key comes from MYCELIA_API_KEY."
    if not limits:
        limits = "This provider does not publish a balance for a key."
    return Connection(provider, label, "api key", READY, "Key is set.", model, limits)


_cache: tuple[float, list] = (0.0, [])


def _copy_rows(rows: list) -> list:
    """Plain JSON-safe copies, so a caller cannot mutate the cached snapshot."""
    out = []
    for r in rows:
        row = dict(r)
        row["tags"] = list(row.get("tags") or [])
        out.append(row)
    return out


def snapshot(probe: bool = True, use_cache: bool = True) -> list:
    """Every provider and what it reports, in panel order.

    probe=False skips everything that touches the network, for tests and for
    a first paint that must not wait. A probe=False snapshot is partial and
    never reads or fills the full-probe cache.
    """
    global _cache
    try:
        _load_dotenv(Path(".env"))
    except OSError:
        pass
    now = time.monotonic()
    if probe and use_cache and _cache[1] and now - _cache[0] < CACHE_SECONDS:
        return _copy_rows(_cache[1])
    rows = []
    for key in ORDER:
        if key == "claude":
            row = _claude(probe)
        elif key == "codex":
            row = _codex(probe)
        elif key == "ollama":
            row = _ollama(probe)
        elif key == "mock":
            row = Connection("mock", LABELS["mock"], "built-in", READY,
                             "Always available. Fixed answers, no model call.",
                             "mock", "No limit: nothing leaves this computer.")
        else:
            row = _api(key, probe)
        rows.append(asdict(row))
    if probe and use_cache:
        _cache = (now, rows)
    return _copy_rows(rows)


def summary(rows: list) -> str:
    """One line for the panel head."""
    ready = [r for r in rows if r["state"] == READY and r["key"] != "mock"]
    if not ready:
        return "Nothing connected yet. Mock runs work offline."
    plans = [r["label"] for r in ready if r["kind"] == "plan"]
    rest = len(ready) - len(plans)
    if plans and rest:
        return f"{', '.join(plans)} and {rest} more connected."
    if plans:
        return f"{' and '.join(plans)} connected."
    return f"{len(ready)} connected."
