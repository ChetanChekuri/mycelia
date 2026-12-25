"""Which ChatGPT models and reasoning efforts this Codex sign-in offers.

Codex keeps the list in ~/.codex/models_cache.json (or $CODEX_HOME). Only the
model ids, display names and effort levels are read. If the file is missing or
unreadable, the list is empty and Mycelia accepts any model id.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULT_MODEL = "gpt-6-luna"
DEFAULT_EFFORT = "high"
# Every level current models offer, lowest first. Mycelia turns off Codex's
# helper agents, so "ultra" is deeper reasoning by the one model only.
EFFORTS = ("low", "medium", "high", "xhigh", "max", "ultra")
# Seconds one request may take. Deeper reasoning is slower; a fixed 120 s
# timed out at "high".
EFFORT_TIMEOUT = {"low": 120, "medium": 150, "high": 240, "xhigh": 420, "max": 600, "ultra": 900}
_MAX_ID = 100


def _cache_file() -> Path:
    home = os.environ.get("CODEX_HOME")
    return (Path(home).expanduser() if home else Path.home() / ".codex") / "models_cache.json"


def _valid_id(value) -> bool:
    return (isinstance(value, str) and 0 < len(value) <= _MAX_ID
            and all(ch.isalnum() or ch in "._-:/@+" for ch in value))


def _clean_text(value, limit: int = 200) -> str:
    if not isinstance(value, str):
        return ""
    cleaned = "".join(ch if ch.isprintable() else " " for ch in value)
    return " ".join(cleaned.split())[:limit]


def available() -> list[dict]:
    """[{id, name, efforts, default_effort, listed}] in Codex's own order."""
    try:
        data = json.loads(_cache_file().read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError):
        return []
    rows = data.get("models") if isinstance(data, dict) else data
    if not isinstance(rows, list):
        return []
    out, seen = [], set()
    for m in rows:
        if not isinstance(m, dict):
            continue
        slug = m.get("slug")
        if not _valid_id(slug) or slug in seen:
            continue
        seen.add(slug)
        raw_levels = m.get("supported_reasoning_levels")
        levels = set()
        if isinstance(raw_levels, list):
            for lv in raw_levels:
                if isinstance(lv, dict) and lv.get("effort") in EFFORTS:
                    levels.add(lv["effort"])
        levels = [e for e in EFFORTS if e in levels] or list(EFFORTS)
        default = m.get("default_reasoning_level")
        if not isinstance(default, str) or default not in levels:
            default = DEFAULT_EFFORT if DEFAULT_EFFORT in levels else levels[0]
        visibility = m.get("visibility", "list")
        listed = visibility == "list"
        note = ""
        upgrade = m.get("upgrade") if isinstance(m.get("upgrade"), dict) else None
        retirement = upgrade.get("retirement_at") if upgrade else None
        if isinstance(retirement, str) and retirement.strip():
            note = f"retires {_clean_text(retirement, 10)}"
        elif not listed:
            note = "not in Codex's menu"
        out.append({
            "id": slug,
            "note": note,
            "about": _clean_text(m.get("description"), 300),
            "name": _clean_text(m.get("display_name"), 120) or slug,
            "efforts": levels,
            "default_effort": default,
            "listed": listed,
        })
    return out


def check(model: str, effort: str) -> str:
    """An error message, or "" when this model and effort can be used."""
    if not isinstance(effort, str) or effort not in EFFORTS:
        return f"unknown effort {effort!r}. Choose one of: {', '.join(EFFORTS)}"
    if not _valid_id(model):
        return "not a valid ChatGPT model id"
    models = {m["id"]: m for m in available()}
    if not models:
        return ""
    if model not in models:
        listed = ", ".join(models)
        return f"ChatGPT model {model!r} is not offered to this sign-in. Available: {listed}"
    if effort not in models[model]["efforts"]:
        return f"{model} supports effort {', '.join(models[model]['efforts'])}, not {effort!r}"
    return ""
