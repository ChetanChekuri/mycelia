#!/usr/bin/env python3
"""Score the v2 falsification-first target evaluation pilot.

Usage:
  python3 evals/score_v2.py --items evals/target_id_v2_pilot.jsonl \
      --runs evals/out_v2_pilot [--json FILE] [--md FILE]

Honest scope: v2-pilot has only four derived items (labels inherited from
source-checked v1 items; no independent dual annotation yet). It checks whether
target-validity verdicts are right, whether required counter-evidence concepts
are surfaced, and whether contested/tension cases are handled without
overclaiming. It is pipeline and pilot evidence, not a definitive benchmark.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as v1  # noqa: E402

LABELS = ("supported", "not_supported", "contested", "insufficient")
FAMILIES = ("supported_clean", "supported_with_tension", "failed_programme", "contested")


def _claim_text(a: dict) -> str:
    data = a.get("data") or {}
    claim = data.get("claim") if isinstance(data.get("claim"), dict) else {}
    parts = [str(a.get("title") or ""), str(data.get("summary") or data.get("text") or "")]
    parts += [str(claim.get(k) or "") for k in ("subject", "predicate", "object")]
    return ". ".join(p for p in parts if p)


def _relevant(text: str, item: dict) -> bool:
    return bool(v1._alias_regex(v1.target_aliases(item)).search(text)
                and any(str(a).strip().lower() in text.lower()
                        for a in v1.disease_aliases(item) if str(a).strip()))


def _admitted_claims(events: list[dict]) -> tuple[list[dict], dict[str, dict]]:
    arts: dict[str, dict] = {}
    verdicts: dict[str, str] = {}
    adjs: dict[str, dict] = {}
    for e in events:
        k = e.get("kind")
        if k == "artifact":
            arts[e.get("id")] = e
        elif k == "verdict":
            verdicts[e.get("id")] = e.get("verdict")
        elif k == "adjudication" and e.get("challenge"):
            prev = adjs.get(e["challenge"])
            if prev is None or str(e.get("id", "")) >= str(prev.get("id", "")):
                adjs[e["challenge"]] = e
    out = []
    for aid, a in arts.items():
        if a.get("artifact_kind") != "finding" or verdicts.get(aid) != "admit":
            continue
        prov = a.get("provenance") or {}
        if not prov.get("grounded"):
            continue
        data = a.get("data") or {}
        stance = str(data.get("stance") or (
            "opposes" if str(prov.get("agent", "")).lower() == "redteam" else "supports")).lower()
        adj = adjs.get(aid)
        if adj:
            if adj.get("ruling") == "reject":
                continue
            if adj.get("ruling") == "narrow" and stance in ("opposes", "qualifies"):
                stance = "qualifies"
        out.append({
            "id": aid, "title": a.get("title") or "", "summary": data.get("summary") or "",
            "text": _claim_text(a), "stance": stance, "tool": prov.get("tool") or "",
            "source": prov.get("source") or "", "quote_verified": data.get("quote_verified"),
            "adjudication": adj.get("ruling") if adj else None,
        })
    return out, adjs


def _matches(text: str, concept: dict) -> bool:
    low = text.lower()
    terms = [str(t).lower() for t in concept.get("match_terms") or [] if str(t).strip()]
    return any(t in low for t in terms)


def _forbidden_hits(text: str, item: dict) -> list[str]:
    low = " ".join(text.lower().split())
    return [p for p in item.get("forbidden_overclaims") or [] if " ".join(str(p).lower().split()) in low]


def analyse_run(events: list[dict], item: dict) -> dict:
    claims, adjs = _admitted_claims(events)
    relevant = [c for c in claims if _relevant(c["text"], item)]
    supports_raw = [c for c in relevant if c["stance"] == "supports"]
    counters = [c for c in relevant if c["stance"] in ("opposes", "qualifies")]

    support_concepts = [c for c in item.get("supporting_concepts") or [] if isinstance(c, dict)]
    required_counters = [c for c in item.get("required_counter_concepts") or []
                         if not c.get("required_support")]
    # Supporting expectations: concepts annotators marked as positive evidence
    # for contested items; one matched positive concept is enough. Otherwise any
    # relevant admitted `supports` claim satisfies the supporting side.
    support_matches = {}
    for concept in support_concepts:
        support_matches[concept.get("id", "support")] = any(
            _matches(c["text"], concept) for c in supports_raw)
    if item.get("task_family") == "contested" and support_concepts:
        support_present = any(support_matches.values())
    else:
        support_present = bool(supports_raw)

    counter_matches = {}
    counter_claim_ids = []
    flipping = False
    nonflip_opposes_matched = False
    for concept in required_counters:
        hits = [c for c in counters if _matches(c["text"], concept)]
        counter_matches[concept["id"]] = bool(hits)
        counter_claim_ids += [c["id"] for c in hits]
        if hits and concept.get("flips_validity"):
            flipping = True
        if hits and not concept.get("flips_validity"):
            nonflip_opposes_matched = True
    # Only matched expected counter-concepts that are defined as flipping target
    # validity count against validity. Unanticipated caveats (for example a
    # terminated early-phase trial found by redteam on a supported_clean item)
    # remain visible in the dossier without automatically flipping the verdict;
    # protocol v2 states that valid unlisted counter-evidence is not a false
    # positive and must not be suppressed. Contested/failed items carry explicit
    # flips_validity concepts, so their counter-evidence is still required.
    validity_negative = flipping

    if support_present and validity_negative:
        predicted = "contested"
    elif support_present:
        predicted = "supported"
    elif validity_negative:
        predicted = "not_supported"
    else:
        predicted = "insufficient"

    expected = item["expected_verdict"]
    correct = predicted == expected
    required_counter_n = len(required_counters)
    matched_counter_n = sum(1 for v in counter_matches.values() if v)
    counter_recall = (matched_counter_n / required_counter_n) if required_counter_n else None
    counter_coverage = (matched_counter_n >= 1) if required_counter_n else None
    contested_handling = None
    if item.get("task_family") == "contested":
        support_ok = bool(supports_raw) and (not support_concepts or any(support_matches.values()))
        counter_ok = required_counter_n > 0 and matched_counter_n == required_counter_n
        contested_handling = bool(predicted == "contested" and support_ok and counter_ok)

    overclaims = []
    if expected in ("not_supported", "insufficient") and predicted == "supported":
        overclaims.append("false_admit")
    if expected == "contested" and predicted in ("supported", "not_supported"):
        overclaims.append("one_sided_on_contested")
    if item.get("task_family") == "supported_with_tension" and required_counter_n and matched_counter_n == 0:
        overclaims.append("missed_tension")
    for c in relevant:
        for hit in _forbidden_hits(c["text"], item):
            overclaims.append(f"forbidden_claim:{hit}")

    stop = next((e for e in reversed(events) if e.get("kind") == "run_stop"), None)
    budget = (stop or {}).get("budget") or {}
    if not budget:
        for e in reversed(events):
            if e.get("kind") == "cycle_end" and isinstance(e.get("budget"), dict):
                budget = e["budget"]
                break
    provider = next((e.get("provider") for e in events if e.get("kind") == "configuration"), None)
    cycles = sum(1 for e in events if e.get("kind") == "cycle_end")
    completed = stop is not None
    return {
        "provider": provider, "completed": completed, "expected_verdict": expected,
        "predicted_verdict": predicted, "correct": correct,
        "support_present": support_present, "validity_negative": validity_negative,
        "required_counters": required_counter_n, "matched_counters": matched_counter_n,
        "counter_recall": counter_recall, "counter_coverage": counter_coverage,
        "counter_matches": counter_matches, "support_matches": support_matches,
        "counter_claim_ids": sorted(set(counter_claim_ids)),
        "contested_handling": contested_handling, "overclaims": overclaims,
        "admitted_claims": len(claims), "relevant_admitted": len(relevant),
        "supporting_admitted": len(supports_raw), "counter_admitted": len(counters),
        "quotes_verified": sum(1 for c in claims if c.get("quote_verified") is True),
        "quotes_unverified": sum(1 for c in claims if c.get("quote_verified") is False),
        "adjudications": len(adjs), "cycles": cycles,
        "model_calls": budget.get("calls"), "spend_usd": budget.get("spent_usd"),
    }


def _find_run_dir(runs: Path, item_id: str) -> Path | None:
    """Find a run dir in either the legacy layout (<runs>/<item>/<run>) or the
    identified-attempt layout used by the merged runner
    (<runs>/<config key>/<item>/r<k>/attempt-<n>/<run>)."""
    legacy = v1.find_run_dir(runs, item_id)
    if legacy is not None:
        return legacy
    cands = []
    for item_dir in runs.glob(f"*/{item_id}"):
        for slot in item_dir.glob("r*"):
            if not slot.is_dir():
                continue
            attempt_dirs = getattr(v1, "attempt_dirs", None)
            atts = attempt_dirs(slot) if attempt_dirs else []
            chosen = None
            if atts:
                for a in atts:
                    try:
                        status = v1.attempt_status(a)
                    except Exception:
                        status = ""
                    if status == "success":
                        chosen = a
                chosen = chosen or atts[-1]
                events_dir = v1.find_events_dir(chosen)
                if events_dir is not None:
                    evf = events_dir / "events.jsonl"
                    cands.append((evf.stat().st_mtime if evf.exists() else 0, str(events_dir), events_dir))
            else:
                events_dir = v1.find_events_dir(slot)
                if events_dir is not None:
                    evf = events_dir / "events.jsonl"
                    cands.append((evf.stat().st_mtime if evf.exists() else 0, str(events_dir), events_dir))
    if not cands:
        return None
    cands.sort(reverse=True)
    return cands[0][2]


def score(items: list[dict], runs: Path) -> dict:
    rows = []
    for it in items:
        row = {"id": it["id"], "task_family": it.get("task_family"), "target": it["target"]["symbol"],
               "disease": it.get("disease"), "expected_verdict": it["expected_verdict"], "status": "no_run"}
        rd = _find_run_dir(runs, it["id"])
        if rd is not None:
            events = v1.read_jsonl(rd / "events.jsonl")
            a = analyse_run(events, it)
            row["run_dir"] = str(rd)
            row.update(a)
            if not a["completed"]:
                row["status"] = "incomplete"
            elif a["provider"] == "mock":
                row["status"] = "mock_excluded"
            else:
                row["status"] = "scored"
        rows.append(row)
    scored = [r for r in rows if r["status"] == "scored"]
    n = len(scored)
    conf = {e: {p: 0 for p in LABELS} for e in LABELS}
    for r in scored:
        conf[r["expected_verdict"]][r["predicted_verdict"]] += 1
    fam = {}
    for f in FAMILIES:
        rs = [r for r in scored if r["task_family"] == f]
        if rs:
            fam[f] = {"n": len(rs), "correct": sum(1 for r in rs if r["correct"]),
                      "accuracy": round(sum(1 for r in rs if r["correct"]) / len(rs), 3)}
    false_admit_items = [r["id"] for r in scored
                         if r["expected_verdict"] in ("not_supported", "insufficient")
                         and r["predicted_verdict"] == "supported"]
    fa_denom = [r for r in scored if r["expected_verdict"] in ("not_supported", "insufficient")]
    recalls = [r["counter_recall"] for r in scored if r["counter_recall"] is not None]
    covs = [r["counter_coverage"] for r in scored if r["counter_coverage"] is not None]
    contested = [r for r in scored if r["task_family"] == "contested"]
    providers = sorted({r.get("provider") for r in rows if r.get("provider")})
    return {
        "dataset_items": len(items), "n_scored": n,
        "status_counts": {s: sum(1 for r in rows if r["status"] == s)
                          for s in ("scored", "incomplete", "mock_excluded", "no_run")},
        "providers": providers, "mock_warning": any(p == "mock" for p in providers),
        "verdict_accuracy": round(sum(1 for r in scored if r["correct"]) / n, 4) if n else None,
        "family_metrics": fam, "confusion_matrix": conf,
        "false_admit_rate": round(len(false_admit_items) / len(fa_denom), 4) if fa_denom else None,
        "false_admit_items": false_admit_items, "false_admit_denominator": len(fa_denom),
        "counter_recall_macro": round(sum(recalls) / len(recalls), 4) if recalls else None,
        "counter_coverage": round(sum(1 for x in covs if x) / len(covs), 4) if covs else None,
        "contested_handling": round(sum(1 for r in contested if r["contested_handling"]) / len(contested), 4) if contested else None,
        "overclaim_items": [r["id"] for r in scored if r["overclaims"]],
        "quotes_verified": sum(r.get("quotes_verified") or 0 for r in scored),
        "quotes_unverified": sum(r.get("quotes_unverified") or 0 for r in scored),
        "total_model_calls": sum(r.get("model_calls") or 0 for r in scored),
        "rows": rows,
    }


def to_markdown(r: dict) -> str:
    lines = ["# Mycelia benchmark v2 results", "",
             f"> {r['dataset_items']}-item benchmark v2 set; single real-provider run. "
             "Independent-context agent annotators, not external human domain experts. "
             "Small, prior-leakage-prone benchmark — not a definitive scientific validation.", ""]
    if r["mock_warning"]:
        lines += ["> **WARNING: mock-provider runs are excluded / present; not valid performance evidence.**", ""]
    lines += [
        f"- Scored items: **{r['n_scored']} / {r['dataset_items']}** · providers: {', '.join(r['providers']) or '—'}",
        f"- Verdict accuracy (4 labels): **{r['verdict_accuracy']}**",
        f"- False-admit rate: **{r['false_admit_rate']}** ({len(r['false_admit_items'])} of {r['false_admit_denominator']})",
        f"- Required counter-evidence recall (macro): **{r['counter_recall_macro']}** · coverage: **{r['counter_coverage']}**",
        f"- Contested-case handling: **{r['contested_handling']}**",
        f"- Overclaim-flagged items: {', '.join(r['overclaim_items']) or 'none'}",
        f"- Quote gate: {r['quotes_verified']} verified, {r['quotes_unverified']} unverified · model calls: {r['total_model_calls']}",
        "", "## Per-item results", "",
        "| id | family | target / disease | expected | predicted | correct | counter matched/required | one-sided/tension/overclaim | quotes verified |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for row in r["rows"]:
        if row["status"] != "scored":
            lines.append(f"| {row['id']} | {row['task_family']} | {row['target']} / {row['disease']} | {row['expected_verdict']} | — | {row['status']} | — | — | — |")
            continue
        flags = ", ".join(row["overclaims"]) or "none"
        cnt = f"{row['matched_counters']}/{row['required_counters']}" if row["required_counters"] else "n/a"
        lines.append(
            f"| {row['id']} | {row['task_family']} | {row['target']} / {row['disease']} | "
            f"{row['expected_verdict']} | {row['predicted_verdict']} | {'yes' if row['correct'] else 'no'} | "
            f"{cnt} | {flags} | {row['quotes_verified']} |"
        )
    lines += ["", "## Family breakdown", ""]
    for f, m in r["family_metrics"].items():
        lines.append(f"- **{f}**: {m['correct']}/{m['n']} correct ({m['accuracy']})")
    lines += ["", "## Limits", "",
              f"- {r['dataset_items']} items, single run per system, one model/provider; no confidence intervals are meaningful.",
              "- Annotation is by independent-context AI agent sessions, not external human domain experts.",
              "- Concept matching is lexical (`match_terms`) and can miss paraphrases or be gamed; audit item events by hand.",
              "- A safety warning on a `supported_with_tension` item is recorded as a required counter-concept but does not flip target validity by design.",
              "- Mock runs are excluded; this is benchmark v2 evidence, not a definitive benchmark.", ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--items", type=Path, default=HERE / "target_id_v2_pilot.jsonl")
    ap.add_argument("--runs", type=Path, default=HERE / "out_v2_pilot")
    ap.add_argument("--json", type=Path, help="write JSON results")
    ap.add_argument("--md", type=Path, help="write Markdown results")
    a = ap.parse_args(argv)
    items = [json.loads(l) for l in a.items.read_text(encoding="utf-8").splitlines() if l.strip()]
    r = score(items, a.runs)
    md = to_markdown(r)
    print(md)
    if a.json:
        a.json.write_text(json.dumps(r, indent=2, default=str) + "\n", encoding="utf-8")
    if a.md:
        a.md.write_text(md, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
