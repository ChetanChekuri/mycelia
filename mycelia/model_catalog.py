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
import time
import urllib.error
import urllib.request

from .config import PRESETS

# What each kind of provider accepts. Codex levels come per model from Codex.
ANTHROPIC_EFFORTS = ("low", "medium", "high", "xhigh", "max")      # output_config.effort
OPENAI_EFFORTS = ("low", "medium", "high")                          # reasoning_effort
ALL_EFFORTS = ("low", "medium", "high", "xhigh", "max", "ultra")

_TTL = 300.0
_cache: dict[tuple, tuple[float, list[dict], str]] = {}


def efforts_for(provider: str) -> tuple[str, ...]:
    if provider == "codex":
        from .codex_models import EFFORTS
        return EFFORTS
    if provider in ("anthropic", "claude"):
        return ANTHROPIC_EFFORTS
    if provider == "mock":
        return ()
    return OPENAI_EFFORTS


def _get(url: str, headers: dict, timeout: float = 10.0) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def _anthropic(base: str, key: str) -> list[dict]:
    out, after = [], None
    for _ in range(10):                       # at most 10 pages of 1000
        url = f"{base}/models?limit=1000" + (f"&after_id={after}" if after else "")
        data = _get(url, {"x-api-key": key, "anthropic-version": "2023-06-01"})
        for m in data.get("data") or []:
            if isinstance(m, dict) and isinstance(m.get("id"), str):
                out.append({"id": m["id"], "name": str(m.get("display_name") or m["id"])})
        if not data.get("has_more") or not data.get("last_id"):
            break
        after = data["last_id"]
    return out


def _openai(base: str, key: str) -> list[dict]:
    data = _get(f"{base}/models", {"Authorization": f"Bearer {key}"} if key else {})
    rows = data.get("data") if isinstance(data, dict) else data
    out = []
    for m in rows if isinstance(rows, list) else []:
        if isinstance(m, dict) and isinstance(m.get("id"), str):
            out.append({"id": m["id"], "name": str(m.get("name") or m["id"])})
    return sorted(out, key=lambda m: m["id"].lower())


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
    cache_key = (provider, base, hash(key))
    hit = _cache.get(cache_key)
    if hit and time.monotonic() - hit[0] < _TTL:
        return hit[1], hit[2]
    try:
        rows = _anthropic(base, key) if provider == "anthropic" else _openai(base, key)
        problem = "" if rows else f"{provider} returned no models"
    except urllib.error.HTTPError as exc:
        rows, problem = [], f"{provider} refused the model list (HTTP {exc.code}). Check the key."
    except (urllib.error.URLError, OSError, ValueError) as exc:
        reason = getattr(exc, "reason", exc)
        rows, problem = [], f"could not reach {provider}: {reason}"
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
