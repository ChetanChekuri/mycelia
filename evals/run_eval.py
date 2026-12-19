#!/usr/bin/env python3
"""Run Mycelia on each eval item. Stdlib only.

Each item runs `python -m mycelia --provider P --cycles N --budget B --plain GOAL`
with --run-dir evals/out/<id>, sequentially. Items whose out dir already holds
a run with a run_stop event are skipped (use --force to redo).
--provider mock needs no API key but still calls public databases.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def is_done(item_dir: Path) -> bool:
    for ev in sorted(item_dir.glob("*/events.jsonl")):
        try:
            if '"kind": "run_stop"' in ev.read_text(encoding="utf-8"):
                return True
        except OSError:
            pass
    return False


def build_cmd(goal: str, provider: str, cycles: int, budget: float, run_dir: Path,
              *, jobs: int | None = None, workers: int | None = None, steps: int | None = None,
              stall_cycles: int | None = None, induce_every: int | None = None,
              no_falsify: bool = False) -> list[str]:
    cmd = [sys.executable, "-m", "mycelia", "--provider", provider, "--cycles", str(cycles),
           "--budget", str(budget), "--run-dir", str(run_dir), "--no-color", "--plain"]
    for flag, value in (("--jobs", jobs), ("--workers", workers), ("--steps", steps),
                        ("--stall-cycles", stall_cycles), ("--induce-every", induce_every)):
        if value is not None:
            cmd += [flag, str(value)]
    if no_falsify:
        cmd.append("--no-falsify")
    return cmd + [goal]


def select(items: list[dict], only: list[str] | None, limit: int | None) -> list[dict]:
    if only:
        wanted = set(only)
        unknown = wanted - {i["id"] for i in items}
        if unknown:
            raise SystemExit(f"unknown ids: {sorted(unknown)}")
        items = [i for i in items if i["id"] in wanted]
    return items[:limit] if limit else items


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--items", type=Path, default=HERE / "target_id_v1.jsonl")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--provider", default="mock")
    ap.add_argument("--cycles", type=int, default=3)
    ap.add_argument("--budget", type=float, default=0.5, help="USD per item")
    ap.add_argument("--limit", type=int, help="run only the first N selected items")
    ap.add_argument("--only", help="comma-separated item ids")
    ap.add_argument("--timeout", type=int, default=1800, help="seconds per item")
    ap.add_argument("--force", action="store_true", help="rerun items already done")
    ap.add_argument("--dry-run", action="store_true", help="print commands, run nothing")
    ap.add_argument("--jobs", type=int, help="job/cycle override passed to mycelia")
    ap.add_argument("--workers", type=int, help="worker override passed to mycelia")
    ap.add_argument("--steps", type=int, help="max tool calls per job override")
    ap.add_argument("--stall-cycles", type=int, help="stall-cycle override")
    ap.add_argument("--induce-every", type=int, help="skill-induction interval override")
    ap.add_argument("--no-falsify", action="store_true", help="disable redteam pass (ablation)")
    a = ap.parse_args(argv)

    items = [json.loads(l) for l in a.items.read_text(encoding="utf-8").splitlines() if l.strip()]
    items = select(items, a.only.split(",") if a.only else None, None)
    ran = 0
    for it in items:
        d = a.out / it["id"]
        if not a.force and is_done(d):
            print(f"skip {it['id']} (done)")
            continue
        if a.limit and ran >= a.limit:
            break
        cmd = build_cmd(it["goal"], a.provider, a.cycles, a.budget, d,
                        jobs=a.jobs, workers=a.workers, steps=a.steps,
                        stall_cycles=a.stall_cycles, induce_every=a.induce_every,
                        no_falsify=a.no_falsify)
        print(f"run  {it['id']}: {it['goal']}")
        if a.dry_run:
            print("     " + " ".join(cmd))
            ran += 1
            continue
        d.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        try:
            with (d / "runner.log").open("w", encoding="utf-8") as log:
                rc = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, timeout=a.timeout).returncode
        except subprocess.TimeoutExpired:
            rc = "timeout"
        (d / "meta.json").write_text(json.dumps(
            {"id": it["id"], "provider": a.provider, "cycles": a.cycles, "budget": a.budget,
             "jobs": a.jobs, "workers": a.workers, "steps": a.steps,
             "stall_cycles": a.stall_cycles, "induce_every": a.induce_every,
             "no_falsify": a.no_falsify,
             "returncode": rc, "seconds": round(time.time() - t0, 1)}), encoding="utf-8")
        print(f"     rc={rc} {time.time() - t0:.0f}s")
        ran += 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
