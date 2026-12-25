"""Which models and reasoning efforts each provider offers, for /model.

ChatGPT (Codex) is read from Codex's own model list. API providers are asked
live: GET {base_url}/models, which OpenAI, DeepSeek, Groq, Together,
OpenRouter, Ollama and most OpenAI-compatible servers answer, and Anthropic's
Models API. Lists are kept for five minutes. A provider that cannot be asked
returns an empty list and a reason; any model id can still be typed.

Effort is the provider's own reasoning-depth setting. "" means "leave it to
the provider" and sends nothing.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from .config import PRESETS

# What each kind of provider accepts. Codex levels come per model from Codex.
ANTHROPIC_EFFORTS = ("low", "medium", "high", "xhigh", "max")      # output_config.effort
OPENAI_EFFORTS = ("low", "medium", "high")                          # reasoning_effort
ALL_EFFORTS = ("low", "medium", "high", "xhigh", "max", "ultra")

_TTL = 300.0
_MAX_BODY = 8 * 1024 * 1024
_MAX_ID = 120
_SECRET_RE = re.compile(r"(?i)(sk-[a-z0-9_-]{4,}|bearer\s+[^\s,;]+|api[_-]?key\s*[:=]\s*\S+)")
_URL_CRED_RE = re.compile(r"(?i)([a-z][a-z0-9+.-]*://)[^/\s@]+@")
_cache: dict[tuple, tuple[float, list[dict], str]] = {}


class _InvalidListing(ValueError):
    pass


def efforts_for(provider: str) -> tuple[str, ...]:
    if provider == "codex":
        from .codex_models import EFFORTS
        return EFFORTS
    if provider in ("anthropic", "claude"):
        return ANTHROPIC_EFFORTS
    if provider == "mock":
        return ()
    return OPENAI_EFFORTS


def _safe_snippet(text, limit: int = 160) -> str:
    if not isinstance(text, str):
        text = str(text)
    line = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    line = "".join(ch if ch.isprintable() and ch != "\t" else " " for ch in line)
    line = " ".join(line.split())
    line = _URL_CRED_RE.sub(r"\1[redacted]@", line)
    line = _SECRET_RE.sub("[redacted]", line)
    return line[:limit]


def _model_id(value) -> str:
    if not isinstance(value, str):
        return ""
    value = value.strip()
    if not value or len(value) > _MAX_ID:
        return ""
    if not all(ch.isalnum() or ch in "._-:/@+" for ch in value):
        return ""
    return value


def _display_name(value, fallback: str) -> str:
    if not isinstance(value, str):
        return fallback
    cleaned = " ".join("".join(ch if ch.isprintable() else " " for ch in value).split())
    return cleaned[:120] or fallback


def _base_problem(base: str, key: str = "") -> str:
    try:
        parts = urllib.parse.urlsplit(base)
        host = parts.hostname
    except ValueError:
        return "the provider base URL is invalid"
    if parts.username or parts.password:
        return "the provider base URL must not contain credentials"
    if parts.scheme == "https" and host:
        return ""
    if parts.scheme == "http" and host in ("localhost", "127.0.0.1", "::1"):
        return ""
    if parts.scheme == "http" and host and not key:
        return ""                   # e.g. Ollama on another computer: no key to expose
    return "the provider base URL must use https (http is allowed only for localhost)"


def _get(url: str, headers: dict, timeout: float = 10.0):
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    for name, value in headers.items():
        req.add_unredirected_header(name, value)    # a redirect must not carry the key elsewhere
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read(_MAX_BODY + 1)
    if len(body) > _MAX_BODY:
        raise _InvalidListing("model list too large")
    try:
        return json.loads(body.decode("utf-8", "replace"))
    except ValueError:
        raise _InvalidListing("response was not JSON") from None


def _anthropic(base: str, key: str) -> list[dict]:
    out, after, seen = [], None, set()
    for _ in range(10):                       # at most 10 pages of 1000
        url = f"{base}/models?limit=1000"
        if after:
            url += "&after_id=" + urllib.parse.quote(after, safe="")
        data = _get(url, {"x-api-key": key, "anthropic-version": "2023-06-01"})
        if not isinstance(data, dict):
            raise _InvalidListing("anthropic response was not an object")
        rows = data.get("data")
        if not isinstance(rows, list):
            raise _InvalidListing("anthropic response had no model list")
        for m in rows:
            if not isinstance(m, dict):
                continue
            mid = _model_id(m.get("id"))
            if not mid or mid in seen:
                continue
            seen.add(mid)
            out.append({"id": mid, "name": _display_name(m.get("display_name"), mid)})
        has_more = data.get("has_more")
        if has_more is None or has_more is False:
            break
        if not isinstance(has_more, bool):
            raise _InvalidListing("anthropic pagination was malformed")
        last = data.get("last_id")
        if not isinstance(last, str) or not last.strip() or len(last) > 200 or last == after:
            raise _InvalidListing("anthropic pagination was malformed")
        if any(not ch.isprintable() or ch.isspace() for ch in last):
            raise _InvalidListing("anthropic pagination was malformed")
        after = last
    if rows and not out:
        raise _InvalidListing("anthropic model list had no valid entries")
    return out


def _openai(base: str, key: str) -> list[dict]:
    data = _get(f"{base}/models", {"Authorization": f"Bearer {key}"} if key else {})
    if isinstance(data, dict):
        rows = data.get("data")
    else:
        rows = data
    if not isinstance(rows, list):
        raise _InvalidListing("openai-compatible response had no model list")
    out, seen = [], set()
    for m in rows:
        if not isinstance(m, dict):
            continue
        mid = _model_id(m.get("id"))
        if not mid or mid in seen:
            continue
        seen.add(mid)
        out.append({"id": mid, "name": _display_name(m.get("name"), mid)})
    if rows and not out:
        raise _InvalidListing("openai-compatible model list had no valid entries")
    return sorted(out, key=lambda m: m["id"].lower())


def _reason_text(reason) -> str:
    if isinstance(reason, OSError) and reason.strerror:
        return _safe_snippet(reason.strerror)
    if isinstance(reason, BaseException):
        return type(reason).__name__
    return _safe_snippet(str(reason))


def list_models(provider: str, base_url: str = "", api_key: str = "") -> tuple[list[dict], str]:
    """([{id, name, efforts, note}], problem). problem is "" when the list is good."""
    provider = provider.lower()
    if provider == "codex":
        from .codex_models import available
        rows = available()
        return rows, "" if rows else "Codex has no model list yet. Run any codex command once."
    if provider == "mock":
        return [{"id": "mock", "name": "Mock model", "efforts": [], "note": "simulated, no account"}], ""
    if provider == "claude":
        from .claude_code import EFFORTS, MODELS
        return [{**m, "efforts": list(EFFORTS)} for m in MODELS], ""
    preset = PRESETS.get(provider)
    if preset is None:
        return [], f"unknown provider {provider!r}"
    base = (base_url or preset["base_url"]).rstrip("/")
    key = (api_key or "").strip()
    if provider not in ("ollama",) and not key:
        return [], f"set {preset['key_env']} to list {provider} models"
    problem = _base_problem(base, key)
    if problem:
        return [], problem
    cache_key = (provider, base, hash(key))
    hit = _cache.get(cache_key)
    if hit and time.monotonic() - hit[0] < _TTL:
        return hit[1], hit[2]
    try:
        rows = _anthropic(base, key) if provider == "anthropic" else _openai(base, key)
        problem = "" if rows else f"{provider} returned no models"
    except _InvalidListing:
        rows, problem = [], f"{provider} returned an invalid model list"
    except urllib.error.HTTPError as exc:
        try:
            exc.close()
        except Exception:  # noqa: BLE001
            pass
        rows, problem = [], f"{provider} refused the model list (HTTP {exc.code}). Check the key."
    except (urllib.error.URLError, OSError, ValueError, TypeError) as exc:
        reason = getattr(exc, "reason", exc)
        rows, problem = [], f"could not reach {provider}: {_reason_text(reason)}"
    levels = list(efforts_for(provider))
    rows = [{**m, "efforts": levels, "note": ""} for m in rows]
    _cache[cache_key] = (time.monotonic(), rows, problem)
    return rows, problem


def check_effort(provider: str, effort: str) -> str:
    """An error message, or "" when this provider takes this effort."""
    if not effort:
        return ""
    levels = efforts_for(provider)
    if not levels:
        return f"{provider} has no effort setting"
    if effort not in levels:
        return f"{provider} effort is one of: {', '.join(levels)}"
    return ""
