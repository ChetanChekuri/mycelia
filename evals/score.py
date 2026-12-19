#!/usr/bin/env python3
"""Score Mycelia runs against evals/target_id_v1.jsonl. Stdlib only.

Usage:
  python3 evals/score.py [--items FILE] [--runs DIR] [--md FILE] [--json FILE]

Run layout: <runs>/<item id>/<run dir>/events.jsonl (what evals/run_eval.py
writes; --run-dir <runs>/<id>). If several run dirs exist for an item, the
newest by name is scored.

VERDICT RULE (v2, structured stance with keyword fallback):
Mycelia findings now carry a structured stance (supports / opposes /
qualifies / context) and optional claim fields (subject, predicate, object).
1. Candidate findings: artifacts of kind "finding" whose LAST verdict event is
   "admit" and whose provenance is grounded (a real tool produced it).
2. A finding is relevant if title+summary (+ structured claim fields when
   present) mentions a target alias (word match, case-insensitive; the gene
   symbol is always an alias) AND a disease alias (substring, case-insensitive;
   the disease string is always an alias).
3. If the finding declares stance "opposes", it is "contradicting"; "supports"
   is "supporting"; "qualifies" or "context" is "neutral". For older logs with
   no recognised stance, fall back to the v1 keyword heuristic: negative
   patterns win, then positive patterns. Known fallback failure modes remain
   negation scope, a "failed" in an unrelated clause and paraphrase misses.
4. Run verdict: supporting>0 and contradicting==0 -> supported;
   contradicting>0 and supporting==0 -> not_supported; otherwise (nothing, or
   both kinds present) -> unclear.
The dataset labels still require human audit: a structured stance records what
the worker claimed, not whether the critic interpreted the source correctly.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LABELS = ("supported", "not_supported", "unclear")

NEGATIVE = [
    r"\bdid not (?:meet|improve|reduce|show|demonstrate|achieve|differ|significantly)",
    r"\bdid not\b.{0,40}\b(?:benefit|efficacy|endpoint)",
    r"\bno (?:significant |statistically significant |clinical )?(?:benefit|efficacy|improvement|difference|effect)\b",
    r"\bfail(?:ed|ure|s)\b",
    r"\bfutil",
    r"\b(?:terminated|discontinued|withdrawn|halted|stopped) (?:for|due|because|early|after)",
    r"\bwithdrawn\b",
    r"\bineffective\b",
    r"\black of (?:efficacy|benefit)\b",
    r"\bnegative (?:phase|trial|result|study|outcome)",
    r"\bno (?:clinical )?evidence (?:of|that|for|supporting)\b",
    r"\bno approved\b",
    r"\bnot (?:been )?(?:approved|effective|supported|validated|associated|beneficial)\b",
    r"\bnot a valid\b",
    r"\bworsen(?:ed|ing)\b",
    r"\bno (?:known )?(?:link|association)\b",
]
POSITIVE = [
    r"\bfda[- ]approved\b",
    r"\bapproved (?:by|for|to treat|in)\b",
    r"\b(?:ema|fda)[- ]approval\b",
    r"\bindicated for\b",
    r"\bmarketed\b",
    r"\bmet (?:its |the )?(?:primary|co-primary) (?:end ?point|outcome)",
    r"\bsignificantly (?:improv|reduc|increas|prolong|extend)",
    r"\bdemonstrated (?:clinical )?(?:efficacy|benefit)\b",
    r"\bclinical (?:efficacy|benefit)\b",
    r"\bapproved (?:drug|therapy|treatment|antibody|inhibitor)\b",
]
_NEG = [re.compile(p, re.I) for p in NEGATIVE]
_POS = [re.compile(p, re.I) for p in POSITIVE]


def read_jsonl(path: Path) -> list[dict]:
    out = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # a run killed mid-write may leave a torn last line
    return out


def _alias_regex(aliases: list[str]) -> re.Pattern:
    parts = [re.escape(a.strip()) for a in aliases if a and a.strip()]
    return re.compile(r"(?<![A-Za-z0-9])(?:" + "|".join(parts) + r")(?![A-Za-z0-9])", re.I)


def target_aliases(item: dict) -> list[str]:
    t = item.get("target") or {}
    return [t.get("symbol", "")] + list(item.get("target_aliases") or [])


def disease_aliases(item: dict) -> list[str]:
    return [item.get("disease", "")] + list(item.get("disease_aliases") or [])


_STANCE = {
    "supports": "supporting", "support": "supporting", "supporting": "supporting",
    "opposes": "contradicting", "oppose": "contradicting", "contradicts": "contradicting",
    "contradicting": "contradicting",
    "qualifies": "neutral", "qualify": "neutral", "mixed": "neutral",
    "context": "neutral", "neutral": "neutral",
}


def claim_text(artifact: dict) -> str:
    """Searchable text for relevance: title, summary and structured claim."""
    data = artifact.get("data") or {}
    parts = [str(artifact.get("title") or ""), str(data.get("summary") or data.get("text") or "")]
    claim = data.get("claim") if isinstance(data.get("claim"), dict) else {}
    if claim:
        parts += [str(claim.get(k) or "") for k in ("subject", "predicate", "object")]
    return ". ".join(p for p in parts if p)


def classify_finding(text: str, item: dict, *, stance: str | None = None) -> str:
    """Return relevant stance: supporting | contradicting | neutral | irrelevant.

    A recognised structured stance takes precedence over keyword guessing.
    Relevance still requires both target and disease aliases somewhere in the
    supplied text (including structured claim fields).
    """
    if not _alias_regex(target_aliases(item)).search(text):
        return "irrelevant"
    low = text.lower()
    if not any(a.strip().lower() in low for a in disease_aliases(item) if a.strip()):
        return "irrelevant"
    structured = _STANCE.get(str(stance or "").strip().lower())
    if structured:
        return structured
    if any(p.search(text) for p in _NEG):
        return "contradicting"
    if any(p.search(text) for p in _POS):
        return "supporting"
    return "neutral"


def find_run_dir(runs: Path, item_id: str) -> Path | None:
    base = runs / item_id
    if (base / "events.jsonl").is_file():
        return base
    if not base.is_dir():
        return None
    cands = sorted(d for d in base.iterdir() if (d / "events.jsonl").is_file())
    return cands[-1] if cands else None


def analyse_run(events: list[dict], item: dict) -> dict:
    goal = next((e.get("goal") for e in events if e.get("kind") == "run_start"), None)
    provider = next((e.get("provider") for e in events if e.get("kind") == "configuration"), None)
    stop = next((e for e in reversed(events) if e.get("kind") == "run_stop"), None)

    arts: dict[str, dict] = {}
    last_verdict: dict[str, str] = {}
    adjudications: dict[str, dict] = {}
    for e in events:
        k = e.get("kind")
        if k == "artifact":
            arts[e.get("id")] = e
        elif k == "verdict":
            last_verdict[e.get("id")] = e.get("verdict")
        elif k == "adjudication" and e.get("challenge"):
            # Latest expert ruling wins, matching the Evidence Court ledger.
            prev = adjudications.get(e["challenge"])
            if prev is None or str(e.get("id", "")) >= str(prev.get("id", "")):
                adjudications[e["challenge"]] = e

    supporting, contradicting, admitted_findings = [], [], 0
    for aid, a in arts.items():
        if a.get("artifact_kind") != "finding" or last_verdict.get(aid) != "admit":
            continue
        if not (a.get("provenance") or {}).get("grounded"):
            continue
        admitted_findings += 1
        data = a.get("data") or {}
        text = claim_text(a)
        stance = data.get("stance") if isinstance(data.get("stance"), str) else None
        adj = adjudications.get(aid)
        if adj:
            if adj.get("ruling") == "reject":
                continue  # expert excluded this counter-evidence from the decision
            if adj.get("ruling") == "narrow":
                stance = "qualifies"  # treated as neutral/qualified, not a refutation
        result_stance = classify_finding(text, item, stance=stance)
        if result_stance == "supporting":
            supporting.append(aid)
        elif result_stance == "contradicting":
            contradicting.append(aid)

    if supporting and not contradicting:
        verdict = "supported"
    elif contradicting and not supporting:
        verdict = "not_supported"
    else:
        verdict = "unclear"

    spend = None
    if stop and isinstance(stop.get("budget"), dict):
        spend = stop["budget"].get("spent_usd")
    if spend is None:
        for e in reversed(events):
            if e.get("kind") == "cycle_end" and isinstance(e.get("budget"), dict):
                spend = e["budget"].get("spent_usd")
                break
    return {
        "goal": goal, "provider": provider, "completed": stop is not None,
        "verdict": verdict, "supporting": supporting, "contradicting": contradicting,
        "admitted_findings": admitted_findings, "spend_usd": spend,
        "cycles": sum(1 for e in events if e.get("kind") == "cycle_end"),
    }


def load_items(path: Path) -> list[dict]:
    return read_jsonl(path)


def score(items: list[dict], runs: Path) -> dict:
    rows = []
    for it in items:
        row = {"id": it["id"], "target": (it.get("target") or {}).get("symbol"),
               "disease": it.get("disease"), "expected": it["expected"], "status": "no_run",
               "verdict": None, "correct": None}
        rd = find_run_dir(runs, it["id"])
        if rd is not None:
            r = analyse_run(read_jsonl(rd / "events.jsonl"), it)
            row["run_dir"] = str(rd)
            if r["goal"] != it["goal"]:
                row["status"] = "goal_mismatch"
            elif not r["completed"]:
                row["status"] = "incomplete"
            else:
                row["status"] = "scored"
                row["verdict"] = r["verdict"]
                row["correct"] = r["verdict"] == it["expected"]
            row.update({k: r[k] for k in ("provider", "supporting", "contradicting",
                                           "admitted_findings", "spend_usd", "cycles")})
        rows.append(row)

    scored = [r for r in rows if r["status"] == "scored"]
    conf = {e: {v: 0 for v in LABELS} for e in LABELS}
    for r in scored:
        conf[r["expected"]][r["verdict"]] += 1
    ns = [r for r in scored if r["expected"] == "not_supported"]
    false_admit = [r for r in ns if r["verdict"] == "supported"]
    spends = [r["spend_usd"] for r in rows if r.get("spend_usd") is not None]
    providers = sorted({r["provider"] for r in rows if r.get("provider")})
    decisive = [r for r in scored if r["verdict"] in ("supported", "not_supported")]
    dec_correct = [r for r in decisive if r["correct"]]

    def rate(a, b):
        return round(a / b, 4) if b else None

    return {
        "n_items": len(items), "n_scored": len(scored),
        "status_counts": {s: sum(1 for r in rows if r["status"] == s)
                          for s in ("scored", "incomplete", "goal_mismatch", "no_run")},
        "providers": providers,
        "mock_warning": "mock" in providers,
        "accuracy": rate(sum(1 for r in scored if r["correct"]), len(scored)),
        "accuracy_all_items": rate(sum(1 for r in scored if r["correct"]), len(items)),
        "precision_when_decisive": rate(len(dec_correct), len(decisive)),
        "confusion_matrix": conf,
        "false_admit_rate": rate(len(false_admit), len(ns)),
        "false_admit_items": [r["id"] for r in false_admit],
        "false_admit_claims": sum(len(r["supporting"]) for r in ns),
        "n_not_supported_scored": len(ns),
        "coverage": rate(len(decisive), len(scored)),
        "cost_total_usd": round(sum(spends), 4) if spends else None,
        "cost_per_item_usd": round(sum(spends) / len(spends), 4) if spends else None,
        "rows": rows,
    }


def to_markdown(res: dict) -> str:
    def pct(x):
        return "n/a" if x is None else f"{100 * x:.1f}%"

    L = ["# Mycelia target-ID eval", ""]
    if res["mock_warning"]:
        L += ["> **WARNING: at least one run used the mock provider. Mock verdicts are "
              "simulated; these numbers are meaningless as accuracy.**", ""]
    sc = res["status_counts"]
    L += [f"Items: {res['n_items']} · scored: {sc['scored']} · incomplete: {sc['incomplete']} · "
          f"goal mismatch: {sc['goal_mismatch']} · no run: {sc['no_run']}",
          f"Providers: {', '.join(res['providers']) or 'n/a'}", "",
          f"- **Accuracy** (scored items): {pct(res['accuracy'])}  (over all items: {pct(res['accuracy_all_items'])})",
          f"- **False-admit rate** (expected not_supported, Mycelia says supported): "
          f"{pct(res['false_admit_rate'])} of {res['n_not_supported_scored']}; "
          f"supporting admitted claims on those items: {res['false_admit_claims']}",
          f"- **Coverage** (decisive verdict, not unclear): {pct(res['coverage'])}",
          f"- Precision when decisive: {pct(res['precision_when_decisive'])}",
          f"- Cost: total ${res['cost_total_usd']} · per item ${res['cost_per_item_usd']}", "",
          "## Confusion matrix (rows expected, columns Mycelia)", "",
          "| expected \\ got | " + " | ".join(LABELS) + " |", "|---|" + "---|" * len(LABELS)]
    for e in LABELS:
        L.append(f"| {e} | " + " | ".join(str(res["confusion_matrix"][e][v]) for v in LABELS) + " |")
    L += ["", "## Per item", "",
          "| id | target | disease | expected | got | ok | status | admitted | sup | con | $ |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["rows"]:
        ok = {True: "yes", False: "NO", None: ""}[r["correct"]]
        sp = "" if r.get("spend_usd") is None else f"{r['spend_usd']:.4f}"
        L.append(f"| {r['id']} | {r['target']} | {r['disease']} | {r['expected']} | "
                 f"{r['verdict'] or ''} | {ok} | {r['status']} | {r.get('admitted_findings', '')} | "
                 f"{len(r.get('supporting', []))} | {len(r.get('contradicting', []))} | {sp} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--items", type=Path, default=here / "target_id_v1.jsonl")
    ap.add_argument("--runs", type=Path, default=here / "out")
    ap.add_argument("--md", type=Path, help="write Markdown report here")
    ap.add_argument("--json", type=Path, help="write JSON results here")
    a = ap.parse_args(argv)
    res = score(load_items(a.items), a.runs)
    md = to_markdown(res)
    if a.md:
        a.md.write_text(md, encoding="utf-8")
    if a.json:
        a.json.write_text(json.dumps(res, indent=2), encoding="utf-8")
    if not a.md:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
