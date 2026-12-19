#!/usr/bin/env python3
"""Validate and freeze a benchmark v2 dataset into a versioned manifest.

Usage:
  python3 evals/freeze_v2.py --items evals/target_id_v2.jsonl \
      --manifest evals/target_id_v2_manifest.json --freeze-date 2026-12-19

The manifest records SHA-256 of the JSONL, family counts, label counts, and
annotation status so later edits are detectable. Re-running with a changed
dataset changes the hash; do not silently overwrite a frozen version.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

LABELS = ("supported", "not_supported", "contested", "insufficient")
FAMILIES = ("supported_clean", "supported_with_tension", "failed_programme",
            "contested", "negative_control")
REQUIRED = ("id", "schema_version", "task_family", "goal", "disease", "target",
            "expected", "expected_verdict", "verdict_rationale", "evidence_cutoff",
            "label_valid_as_of", "source_checked", "target_aliases", "disease_aliases",
            "supporting_concepts", "required_counter_concepts", "anchors", "provenance",
            "license", "annotation")


def validate_items(items: list[dict]) -> list[str]:
    problems: list[str] = []
    ids = set()
    for it in items:
        iid = it.get("id") or "?"
        for key in REQUIRED:
            if key not in it:
                problems.append(f"{iid}: missing {key}")
        if iid in ids:
            problems.append(f"{iid}: duplicate id")
        ids.add(iid)
        if it.get("expected_verdict") not in LABELS:
            problems.append(f"{iid}: bad expected_verdict {it.get('expected_verdict')!r}")
        if it.get("task_family") not in FAMILIES:
            problems.append(f"{iid}: bad task_family {it.get('task_family')!r}")
        goal = str(it.get("goal") or "")
        sym = (it.get("target") or {}).get("symbol") or ""
        if sym and sym not in goal:
            problems.append(f"{iid}: goal does not name target symbol {sym}")
        if it.get("expected_verdict") == "supported" and it.get("expected") != "supported":
            problems.append(f"{iid}: expected mirror mismatch for supported")
        if it.get("expected_verdict") == "not_supported" and it.get("expected") != "not_supported":
            problems.append(f"{iid}: expected mirror mismatch for not_supported")
        if it.get("expected_verdict") in ("contested", "insufficient") and it.get("expected") not in ("unclear", "contested", "insufficient"):
            problems.append(f"{iid}: expected mirror mismatch for {it['expected_verdict']}")
        for a in it.get("anchors") or []:
            u = str(a.get("url") or "")
            p = urlsplit(u)
            if p.scheme not in ("http", "https") or not p.netloc or not a.get("identifier"):
                problems.append(f"{iid}: invalid anchor {a!r}")
        for c in it.get("required_counter_concepts") or []:
            if not c.get("match_terms") or "flips_validity" not in c:
                problems.append(f"{iid}: counter concept missing match_terms/flips_validity")
        if it.get("task_family") == "supported_with_tension" and not (it.get("required_counter_concepts") or []):
            problems.append(f"{iid}: supported_with_tension needs required_counter_concepts")
        if it.get("task_family") in ("failed_programme", "contested") and not (it.get("required_counter_concepts") or []):
            problems.append(f"{iid}: {it['task_family']} needs required_counter_concepts")
        ann = it.get("annotation") or {}
        if ann.get("status") not in ("adjudicated", "frozen", "dual_reviewed"):
            problems.append(f"{iid}: annotation status is not adjudicated/frozen: {ann.get('status')!r}")
    return problems


def build_manifest(items: list[dict], raw: bytes, freeze_date: str, dataset_version: str) -> dict:
    ann = [it.get("annotation") or {} for it in items]
    return {
        "dataset": "mycelia-target-validity-v2",
        "dataset_version": dataset_version,
        "freeze_date": freeze_date,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "n_items": len(items),
        "family_counts": dict(Counter(it["task_family"] for it in items)),
        "label_counts": dict(Counter(it["expected_verdict"] for it in items)),
        "annotators": sorted({str(a.get("primary_annotator")) for a in ann if a.get("primary_annotator")}),
        "reviewers": sorted({str(a.get("secondary_reviewer")) for a in ann if a.get("secondary_reviewer")}),
        "adjudicator": sorted({str(a.get("adjudicator")) for a in ann if a.get("adjudicator")}),
        "annotation_status": sorted({str(a.get("status")) for a in ann if a.get("status")}),
        "license": "CC-BY-4.0 for annotations; source records retain their own terms.",
        "note": "Annotators are independent-context agent sessions, not external human domain experts. "
                "Freeze prevents silent edits; any label change requires a new dataset version.",
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--items", type=Path, required=True)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--freeze-date", required=True)
    ap.add_argument("--version", default="2.0")
    a = ap.parse_args(argv)
    raw = a.items.read_bytes()
    items = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    problems = validate_items(items)
    if problems:
        print("invalid dataset:")
        for p in problems:
            print(" -", p)
        return 1
    manifest = build_manifest(items, raw, a.freeze_date, a.version)
    a.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"froze {len(items)} items · sha256 {manifest['sha256'][:16]}… · {a.manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
