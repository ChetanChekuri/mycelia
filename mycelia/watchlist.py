"""Evidence Watchlist: refresh saved projects, save versions and summarize changes.

A saved project is a question plus versioned evidence briefs. Refreshing runs the
same question live as a new run, saves its brief as the next project version, and
returns the deterministic change alerts from ``evidence_brief.enrich_changes``.
The CLI (`--watchlist`, `--refresh-project`, `--monitor`) and tests share this
module; no server or background daemon is required.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

from . import projects
from .evidence_brief import change_lines


def build_refresh_argv(goal: str, run_root: Path, *, provider: str = "codex",
                       model: str | None = None, effort: str | None = None,
                       workers: str | None = None, cycles: int | None = None,
                       budget: float | None = None, no_followup: bool = False,
                       timeout: int = 3600) -> list[str]:
    argv = [sys.executable, "-m", "mycelia", "--plain", "--no-color",
            "--provider", str(provider or "codex"), "--run-dir", str(run_root)]
    if model:
        argv += ["--model", str(model)]
    if effort:
        argv += ["--effort", str(effort)]
    if workers not in (None, ""):
        argv += ["--workers", str(workers)]
    if cycles is not None:
        argv += ["--cycles", str(cycles)]
    if budget is not None:
        argv += ["--budget", str(budget)]
    if no_followup:
        argv.append("--no-followup")
    return argv + [goal]


def _run_dirs(run_root: Path) -> set[str]:
    if not run_root.is_dir():
        return set()
    return {p.name for p in run_root.iterdir()
            if p.is_dir() and (p / "events.jsonl").is_file()}


def _newest_new_run(run_root: Path, before: set[str]) -> Path | None:
    if not run_root.is_dir():
        return None
    cands = [p for p in run_root.iterdir()
             if p.is_dir() and (p / "events.jsonl").is_file() and p.name not in before]
    cands.sort(key=lambda p: ((p / "events.jsonl").stat().st_mtime, p.name), reverse=True)
    return cands[0] if cands else None


def default_runner(project: dict, run_root: Path, *, timeout: int = 3600, **kw):
    """Run one live refresh in a child process; return (returncode, run_dir)."""
    before = _run_dirs(run_root)
    argv = build_refresh_argv(project["goal"], run_root, timeout=timeout, **kw)
    try:
        proc = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, encoding="utf-8", errors="replace",
                              timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise ValueError(f"refresh timed out after {timeout}s") from None
    run_dir = _newest_new_run(run_root, before)
    if proc.returncode != 0:
        tail = " ".join((proc.stdout or "").splitlines()[-3:])[:500]
        raise ValueError(f"refresh run failed (exit {proc.returncode})" + (f": {tail}" if tail else ""))
    if run_dir is None:
        raise ValueError("refresh run finished without writing a run folder")
    return proc.returncode, run_dir


def refresh_project(base: Path, run_root: Path, pid: str, *, runner=None,
                    interval_days: int | None = None, timeout: int = 3600,
                    **run_kwargs) -> dict:
    """Refresh one saved project: run the same goal, save next version, diff it."""
    project = projects.load(base, pid)
    if interval_days is not None:
        project = projects.set_watch(base, pid, interval_days=interval_days)
    with projects.refresh_lock(base):
        if runner is not None:
            got = runner(project)
            rc, run_dir = got if isinstance(got, tuple) else (0, got)
        else:
            rc, run_dir = default_runner(project, run_root, timeout=timeout, **run_kwargs)
        if rc not in (0, None):
            raise ValueError(f"refresh run failed (exit {rc})")
        run_dir = Path(run_dir)
        if not (run_dir / "events.jsonl").is_file():
            raise ValueError("refresh produced no readable run")
        version = projects.save_version(base, pid, run_dir)
        brief = projects.brief(base, pid, version["v"])
    changes = version.get("changes") or {}
    return {"project": pid, "version": version, "brief": brief,
            "run": run_dir.name, "changes": changes,
            "lines": change_lines(changes) if changes else []}


def monitor(base: Path, run_root: Path, *, due_days: int | None = None, limit: int | None = None,
            dry_run: bool = False, runner=None, interval_days: int | None = None,
            timeout: int = 3600, **run_kwargs) -> dict:
    """Refresh every due project sequentially. Failures are recorded, not fatal."""
    due = projects.due_projects(base, due_days=due_days, limit=limit)
    result = {"dry_run": bool(dry_run), "due": due, "results": []}
    if dry_run:
        return result
    for row in due:
        item = {"project": row["id"], "title": row.get("title", ""), "ok": False, "error": ""}
        try:
            res = refresh_project(base, run_root, row["id"], runner=runner,
                                  interval_days=interval_days, timeout=timeout, **run_kwargs)
            item.update(ok=True, version=res["version"], changes=res["changes"],
                        lines=res["lines"], answer=res["brief"]["decision"]["answer"])
        except Exception as exc:  # noqa: BLE001 - one failed refresh must not hide the rest
            item["error"] = f"{type(exc).__name__}: {exc}"
        result["results"].append(item)
    return result
