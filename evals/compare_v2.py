#!/usr/bin/env python3
"""Render a comparison table from score_v2 reports and baseline_memory results."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def row(label: str, d: dict) -> tuple[str, dict]:
    if d.get("system") == "memory_only_model":
        return label, {
            "n": d.get("n"), "accuracy": d.get("verdict_accuracy"),
            "false_admit": d.get("false_admit_rate"),
            "recall": "n/a (no evidence retrieval)",
            "contested": "n/a", "quotes": "n/a", "calls": d.get("model_calls"),
        }
    return label, {
        "n": d.get("n_scored"), "accuracy": d.get("verdict_accuracy"),
        "false_admit": d.get("false_admit_rate"),
        "recall": d.get("counter_recall_macro"), "contested": d.get("contested_handling"),
        "quotes": f"{d.get('quotes_verified', 0)}/{d.get('quotes_verified', 0) + d.get('quotes_unverified', 0)}",
        "calls": d.get("total_model_calls"),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--report", action="append", required=True,
                    help="label=path/to/report.json (repeat)")
    ap.add_argument("--md", type=Path, help="write markdown table")
    a = ap.parse_args(argv)
    lines = ["| System | Items scored | Verdict accuracy | False-admit rate | Counter-evidence recall | Contested handling | Quotes verified | Model calls |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for spec in a.report:
        label, _, path = spec.partition("=")
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        name, r = row(label, d)
        lines.append(
            f"| {name} | {r['n']} | {r['accuracy']} | {r['false_admit']} | {r['recall']} | "
            f"{r['contested']} | {r['quotes']} | {r['calls']} |"
        )
    md = "\n".join(lines) + "\n"
    print(md)
    if a.md:
        a.md.write_text(md, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
