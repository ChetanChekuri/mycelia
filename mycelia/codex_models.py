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


def _cache_file() -> Path:
    home = os.environ.get("CODEX_HOME")
    return (Path(home) if home else Path.home() / ".codex") / "models_cache.json"


def available() -> list[dict]:
    """[{id, name, efforts, default_effort, listed}] in Codex's own order."""
    try:
        data = json.loads(_cache_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    rows = data.get("models") if isinstance(data, dict) else data
    out = []
    for m in rows if isinstance(rows, list) else []:
        if not isinstance(m, dict) or not isinstance(m.get("slug"), str):
            continue
        levels = [lv.get("effort") for lv in m.get("supported_reasoning_levels") or []
                  if isinstance(lv, dict)]
        note = ""
        upgrade = m.get("upgrade") if isinstance(m.get("upgrade"), dict) else None
        if upgrade and upgrade.get("retirement_at"):
            note = f"retires {str(upgrade['retirement_at'])[:10]}"
        elif m.get("visibility", "list") != "list":
            note = "not in Codex's menu"
        out.append({
            "id": m["slug"],
            "note": note,
            "about": str(m.get("description") or ""),
            "name": str(m.get("display_name") or m["slug"]),
            "efforts": [e for e in EFFORTS if e in levels] or list(EFFORTS),
            "default_effort": m.get("default_reasoning_level") or DEFAULT_EFFORT,
            "listed": m.get("visibility", "list") == "list",
        })
    return out


def check(model: str, effort: str) -> str:
    """An error message, or "" when this model and effort can be used."""
    if effort not in EFFORTS:
        return f"unknown effort {effort!r}. Choose one of: {', '.join(EFFORTS)}"
    models = {m["id"]: m for m in available()}
    if not models:
        return ""
    if model not in models:
        listed = ", ".join(models)
        return f"ChatGPT model {model!r} is not offered to this sign-in. Available: {listed}"
    if effort not in models[model]["efforts"]:
        return f"{model} supports effort {', '.join(models[model]['efforts'])}, not {effort!r}"
    return ""
