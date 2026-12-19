"""Local project history: one folder per question, versioned briefs, reviewer notes.

Everything stays on this computer, in plain files:

    projects/<slug>/project.json      title, goal, target, disease, versions, notes
    projects/<slug>/briefs/v<n>.json  each saved evidence brief, never rewritten

A refresh is a new run of the same question. Saving its brief adds the next
version and records what changed by evidence id against the version before.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from pathlib import Path

from . import evidence_brief

_lock = threading.Lock()


def root(run_root: Path) -> Path:
    env = os.environ.get("MYCELIA_PROJECTS")
    return Path(env) if env else Path(run_root).resolve().parent / "projects"


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")[:60].strip("-")
    return s or "project"


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def _dir(base: Path, pid: str) -> Path:
    if not re.fullmatch(r"[a-z0-9-]{1,60}", pid or ""):
        raise ValueError("unknown project")
    return base / pid


def load(base: Path, pid: str) -> dict:
    path = _dir(base, pid) / "project.json"
    if not path.is_file():
        raise ValueError("unknown project")
    return json.loads(path.read_text(encoding="utf-8"))


def list_all(base: Path) -> list[dict]:
    if not base.is_dir():
        return []
    out = []
    for d in base.iterdir():
        try:
            p = json.loads((d / "project.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        last = (p.get("versions") or [{}])[-1]
        out.append({"id": p["id"], "title": p.get("title", ""), "goal": p.get("goal", ""),
                    "versions": len(p.get("versions") or []), "updated": p.get("updated", ""),
                    "answer": last.get("answer", ""), "reviewed": last.get("review_status", "not reviewed")})
    return sorted(out, key=lambda p: p["updated"], reverse=True)


def create(base: Path, goal: str, *, target: str = "", disease: str = "", title: str = "") -> dict:
    """The project for this question, made if it does not exist yet."""
    goal = " ".join(str(goal or "").split())
    if not goal:
        raise ValueError("a project needs a question")
    title = title or (f"{target} in {disease}" if target and disease else goal)
    pid = slug(f"{target}-{disease}" if target and disease else goal)
    with _lock:
        path = base / pid / "project.json"
        if path.is_file():
            p = json.loads(path.read_text(encoding="utf-8"))
            if p.get("goal") == goal:
                return p
            pid = f"{pid[:52]}-{int(time.time()) % 100000}"
        p = {"id": pid, "title": title, "goal": goal, "target": target, "disease": disease,
             "created": _now(), "updated": _now(), "versions": [], "notes": []}
        _write(base / pid / "project.json", p)
        return p


def save_version(base: Path, pid: str, run_dir: Path) -> dict:
    """Save the brief of a finished run as the project's next version."""
    brief = evidence_brief.from_run(run_dir)
    with _lock:
        p = load(base, pid)
        if any(v["run"] == brief["run"] for v in p["versions"]):
            raise ValueError(f"run {brief['run']} is already saved in this project")
        n = len(p["versions"]) + 1
        prev = None
        if p["versions"]:
            prev = json.loads((_dir(base, pid) / "briefs" / f"v{n - 1}.json").read_text(encoding="utf-8"))
        brief["version"] = n
        brief["project"] = pid
        if prev is not None:
            brief["changes"] = evidence_brief.diff(prev, brief)
        _write(_dir(base, pid) / "briefs" / f"v{n}.json", brief)
        p["versions"].append({"v": n, "run": brief["run"], "made_at": brief["made_at"], "mode": brief["mode"],
                              "answer": brief["decision"]["answer"], "review_status": "not reviewed",
                              "changes": brief.get("changes")})
        p["updated"] = _now()
        _write(_dir(base, pid) / "project.json", p)
        return p["versions"][-1]


def brief(base: Path, pid: str, v: int | None = None) -> dict:
    """One saved version, with the project's reviewer notes for it filled in."""
    p = load(base, pid)
    if not p["versions"]:
        raise ValueError("this project has no saved brief yet")
    v = v or p["versions"][-1]["v"]
    entry = next((x for x in p["versions"] if x["v"] == v), None)
    if entry is None:
        raise ValueError(f"no version {v}")
    b = json.loads((_dir(base, pid) / "briefs" / f"v{v}.json").read_text(encoding="utf-8"))
    b["review"] = {"status": entry.get("review_status", "not reviewed"),
                   "notes": [n for n in p["notes"] if n.get("version") == v]}
    return b


REVIEW_STATES = ("not reviewed", "in review", "reviewed", "needs changes")


def add_note(base: Path, pid: str, text: str, *, version: int | None = None, evidence_id: str = "",
             author: str = "", status: str = "") -> dict:
    """A reviewer note on a version, optionally on one evidence id, optionally setting the review status."""
    text = str(text or "").strip()[:4000]
    if not text and not status:
        raise ValueError("a note needs text")
    if status and status not in REVIEW_STATES:
        raise ValueError(f"review status must be one of: {', '.join(REVIEW_STATES)}")
    with _lock:
        p = load(base, pid)
        if not p["versions"]:
            raise ValueError("save a brief before adding notes")
        version = version or p["versions"][-1]["v"]
        entry = next((x for x in p["versions"] if x["v"] == version), None)
        if entry is None:
            raise ValueError(f"no version {version}")
        if evidence_id:
            b = json.loads((_dir(base, pid) / "briefs" / f"v{version}.json").read_text(encoding="utf-8"))
            if evidence_id not in {e["id"] for e in b["appendix"]}:
                raise ValueError(f"{evidence_id} is not in version {version}")
        note = {"at": _now(), "author": str(author or "")[:80], "text": text, "version": version,
                "evidence_id": evidence_id, "status": status}
        if text:
            p["notes"].append(note)
        if status:
            entry["review_status"] = status
        p["updated"] = _now()
        _write(_dir(base, pid) / "project.json", p)
        return note
