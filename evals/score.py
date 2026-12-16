#!/usr/bin/env python3
"""Score Mycelia runs against evals/target_id_v1.jsonl. Stdlib only.

Usage:
  python3 evals/score.py [--items FILE] [--runs DIR] [--md FILE] [--json FILE]

Run layout (current): <runs>/<config key>/<item id>/r<k>/attempt-<n>/ with a
manifest.json and the mycelia run dir inside (evals/run_eval.py writes it).
One row per case slot (item, repeat): the latest successful attempt, else the
latest attempt. Only successes are scored. The headline uses repeat r0 only.
Legacy layout: <runs>/<item id>/<run dir>/events.jsonl (newest run dir by name),
scored as before and labelled "legacy".

VERDICT RULE (v2): if the run logged a "conclusion" event, its answer is the
verdict ("not_applicable" counts as unclear). The run's own conclusion step
already restricts that answer to admitted, grounded findings and downgrades
anything its review rejects. Older runs without a conclusion fall back to v1.

VERDICT RULE (v1, deterministic keyword heuristic, the weakest link):
Mycelia findings carry no structured stance, so stance is read from text.
1. Candidate findings: artifacts of kind "finding" whose LAST verdict event is
   "admit" and whose provenance is grounded (a real tool produced it).
2. A finding is relevant if title+summary mentions a target alias (word
   match, case-insensitive; the gene symbol is always an alias) AND a
   disease alias (substring, case-insensitive; the disease string is always an alias).
3. A relevant finding is "contradicting" if it matches any NEGATIVE pattern
   (e.g. "did not meet", "failed", "no efficacy", "withdrawn", "not approved").
   Otherwise it is "supporting" if it matches any POSITIVE pattern (e.g.
   "approved for", "FDA-approved", "met the primary endpoint", "indicated
   for"). Anything else is neutral. Negative patterns win inside a finding.
4. Run verdict: supporting>0 and contradicting==0 -> supported;
   contradicting>0 and supporting==0 -> not_supported; otherwise (nothing, or
   both kinds present) -> unclear.
Known failure modes: negation scope, a "failed" in an unrelated clause,
paraphrase misses. Hand-audit the per-item table before trusting a score.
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


def classify_finding(text: str, item: dict) -> str:
    """Return relevant stance: supporting | contradicting | neutral | irrelevant."""
    if not _alias_regex(target_aliases(item)).search(text):
        return "irrelevant"
    low = text.lower()
    if not any(a.strip().lower() in low for a in disease_aliases(item) if a.strip()):
        return "irrelevant"
    if any(p.search(text) for p in _NEG):
        return "contradicting"
    if any(p.search(text) for p in _POS):
        return "supporting"
    return "neutral"


def find_run_dir(runs: Path, item_id: str) -> Path | None:
    return find_events_dir(runs / item_id)


def find_events_dir(base: Path) -> Path | None:
    """base itself, or its newest subdirectory, holding events.jsonl."""
    if (base / "events.jsonl").is_file():
        return base
    if not base.is_dir():
        return None
    cands = sorted(d for d in base.iterdir() if (d / "events.jsonl").is_file())
    return cands[-1] if cands else None


FINAL_STATUSES = ("success", "failed", "quota", "timeout", "partial", "crashed")
_QUOTA = re.compile(r"usage limit|rate limit|\b429\b|quota", re.I)


def is_success(events: list[dict]) -> bool:
    """run_stop with failed false AND a conclusion whose status is not skipped."""
    stop = next((e for e in reversed(events) if e.get("kind") == "run_stop"), None)
    if stop is None or stop.get("failed"):
        return False
    concl = next((e for e in reversed(events) if e.get("kind") == "conclusion"), None)
    return concl is not None and concl.get("status") != "skipped"


def classify_attempt(events: list[dict], log_text: str = "", rc=None) -> str:
    """success | failed | quota | timeout | partial | crashed (rc may be "timeout")."""
    if is_success(events):
        return "success"
    if rc == "timeout":
        return "timeout"
    stop = next((e for e in reversed(events) if e.get("kind") == "run_stop"), None)
    if stop is not None and not stop.get("failed"):
        return "partial"
    text = log_text + "\n" + "\n".join(
        json.dumps(e) for e in events if e.get("kind") in ("error", "run_stop"))
    if _QUOTA.search(text):
        return "quota"
    return "failed" if stop is not None else "crashed"


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def read_manifest(adir: Path) -> dict:
    try:
        m = json.loads((adir / "manifest.json").read_text(encoding="utf-8"))
        return m if isinstance(m, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def attempt_status(adir: Path) -> str:
    """Status of one attempt dir. Success is always re-derived from events."""
    rd = find_events_dir(adir)
    events = read_jsonl(rd / "events.jsonl") if rd else []
    if is_success(events):
        return "success"
    st = read_manifest(adir).get("status")
    if st in FINAL_STATUSES and st != "success":
        return st
    return classify_attempt(events, _read_text(adir / "runner.log"))


def attempt_dirs(slot: Path) -> list[Path]:
    """attempt-<n> dirs of a case slot, in numeric order."""
    found = []
    if slot.is_dir():
        for d in slot.iterdir():
            m = re.fullmatch(r"attempt-(\d+)", d.name)
            if m and d.is_dir():
                found.append((int(m.group(1)), d))
    return [d for _, d in sorted(found)]


def analyse_run(events: list[dict], item: dict) -> dict:
    goal = next((e.get("goal") for e in events if e.get("kind") == "run_start"), None)
    provider = next((e.get("provider") for e in events if e.get("kind") == "configuration"), None)
    stop = next((e for e in reversed(events) if e.get("kind") == "run_stop"), None)

    arts: dict[str, dict] = {}
    last_verdict: dict[str, str] = {}
    for e in events:
        k = e.get("kind")
        if k == "artifact":
            arts[e.get("id")] = e
        elif k == "verdict":
            last_verdict[e.get("id")] = e.get("verdict")

    supporting, contradicting, admitted_findings = [], [], 0
    for aid, a in arts.items():
        if a.get("artifact_kind") != "finding" or last_verdict.get(aid) != "admit":
            continue
        if not (a.get("provenance") or {}).get("grounded"):
            continue
        admitted_findings += 1
        data = a.get("data") or {}
        text = f"{a.get('title', '')}. {data.get('summary', '') or data.get('text', '')}"
        stance = classify_finding(text, item)
        if stance == "supporting":
            supporting.append(aid)
        elif stance == "contradicting":
            contradicting.append(aid)

    if supporting and not contradicting:
        verdict = "supported"
    elif contradicting and not supporting:
        verdict = "not_supported"
    else:
        verdict = "unclear"
    method = "keywords"
    concl = next((e for e in reversed(events) if e.get("kind") == "conclusion"), None)
    if concl is not None:
        answer = concl.get("answer")
        verdict = answer if answer in LABELS else "unclear"
        method = "conclusion"

    spend = None
    if stop and isinstance(stop.get("budget"), dict):
        spend = stop["budget"].get("spent_usd")
    if spend is None:
        for e in reversed(events):
            if e.get("kind") == "cycle_end" and isinstance(e.get("budget"), dict):
                spend = e["budget"].get("spent_usd")
                break
    return {
        "goal": goal, "provider": provider,
        # A run that failed (e.g. a usage limit) did not answer; it is not scored.
        "completed": stop is not None and not stop.get("failed"),
        "verdict": verdict, "method": method, "supporting": supporting, "contradicting": contradicting,
        "admitted_findings": admitted_findings, "spend_usd": spend,
        "cycles": sum(1 for e in events if e.get("kind") == "cycle_end"),
    }


def load_items(path: Path) -> list[dict]:
    return read_jsonl(path)


def _base_row(it: dict) -> dict:
    return {"id": it["id"], "target": (it.get("target") or {}).get("symbol"),
            "disease": it.get("disease"), "expected": it["expected"], "status": "no_run",
            "verdict": None, "correct": None}


def _fill_row(row: dict, it: dict, rd: Path, require_success: bool) -> None:
    """Analyse the events in rd into row. require_success: new layout (strict)."""
    r = analyse_run(read_jsonl(rd / "events.jsonl"), it)
    row["run_dir"] = str(rd)
    ok = is_success(read_jsonl(rd / "events.jsonl")) if require_success else r["completed"]
    if r["goal"] != it["goal"]:
        row["status"] = "goal_mismatch"
    elif not ok:
        row["status"] = "incomplete"
    else:
        row["status"] = "scored"
        row["verdict"] = r["verdict"]
        row["correct"] = r["verdict"] == it["expected"]
    row.update({k: r[k] for k in ("provider", "method", "supporting", "contradicting",
                                   "admitted_findings", "spend_usd", "cycles")})


def score(items: list[dict], runs: Path) -> dict:
    """Legacy layout: <runs>/<item id>/<run dir>/events.jsonl."""
    rows = []
    for it in items:
        row = _base_row(it)
        rd = find_run_dir(runs, it["id"])
        if rd is not None:
            _fill_row(row, it, rd, False)
        rows.append(row)
    res = aggregate(items, rows)
    res["layout"] = "legacy"
    return res


def sha256_file(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score_config(items: list[dict], cfg_dir: Path, items_path: Path | None = None) -> dict:
    """One config folder: <cfg_dir>/<item id>/r<k>/attempt-<n>/."""
    try:
        config = json.loads((cfg_dir / "config.json").read_text(encoding="utf-8"))
        config = config.get("config", config)
    except (OSError, json.JSONDecodeError, AttributeError):
        config = {}
    counts = {s: 0 for s in FINAL_STATUSES}
    attempts = 0
    unique: set[str] = set()
    head_rows, repeat_rows = [], []
    for it in items:
        item_dir = cfg_dir / it["id"]
        slots = sorted((d for d in item_dir.iterdir() if re.fullmatch(r"r\d+", d.name)),
                       key=lambda d: int(d.name[1:])) if item_dir.is_dir() else []
        r0_seen = False
        for slot in slots:
            atts = attempt_dirs(slot)
            if not atts:
                continue
            statuses = [(a, attempt_status(a)) for a in atts]
            for _, st in statuses:
                attempts += 1
                counts[st if st in counts else "crashed"] += 1
            unique.add(it["id"])
            wins = [a for a, st in statuses if st == "success"]
            chosen = wins[-1] if wins else atts[-1]
            row = _base_row(it)
            rd = find_events_dir(chosen)
            if rd is not None:
                _fill_row(row, it, rd, True)
            else:
                row["status"] = "incomplete"
            row.update({"repeat": int(slot.name[1:]), "attempt": chosen.name,
                        "attempt_status": dict(statuses)[chosen], "n_attempts": len(atts)})
            if row["status"] != "scored" and row["attempt_status"] == "success":
                row["attempt_status"] = row["status"]
            if slot.name == "r0":
                r0_seen = True
                head_rows.append(row)
            else:
                repeat_rows.append(row)
        if not r0_seen:
            head_rows.append(_base_row(it))
    res = aggregate(items, head_rows)
    res.update({
        "layout": "config", "config_key": cfg_dir.name, "config": config,
        "attempts": {"attempts": attempts, "completed": counts["success"],
                     **{k: v for k, v in counts.items() if k != "success"},
                     "unique_cases": len(unique)},
        "repeats": [{k: r.get(k) for k in ("id", "repeat", "attempt", "attempt_status", "status",
                                            "verdict", "expected", "correct", "spend_usd")}
                    for r in repeat_rows],
    })
    if items_path is not None and (config.get("dataset") or {}).get("sha256"):
        res["dataset_mismatch"] = config["dataset"]["sha256"] != sha256_file(items_path)
    return res


def score_all(items: list[dict], runs: Path, items_path: Path | None = None) -> dict:
    """Every config folder under runs, plus the legacy layout if present."""
    configs = []
    if runs.is_dir():
        for d in sorted(runs.iterdir()):
            if d.is_dir() and (d / "config.json").is_file():
                configs.append(score_config(items, d, items_path))
    legacy = score(items, runs)
    has_legacy = any(r["status"] != "no_run" for r in legacy["rows"])
    return {"configs": configs, "legacy": legacy if (has_legacy or not configs) else None}


def aggregate(items: list[dict], rows: list[dict]) -> dict:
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
        "n_correct": sum(1 for r in scored if r["correct"]),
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


def to_markdown_all(allres: dict) -> str:
    parts = ["# Mycelia target-ID eval", ""]
    for c in allres["configs"]:
        c_ = c.get("config") or {}
        parts.append(to_markdown(c, f"Config {c['config_key']}: provider {c_.get('provider')}, "
                                    f"model {c_.get('model')}, effort {c_.get('effort')}, "
                                    f"mode {c_.get('mode')}, cycles {c_.get('cycles')}, "
                                    f"budget {c_.get('budget')}", level=2))
    if allres["legacy"] is not None:
        parts.append(to_markdown(allres["legacy"], "Legacy layout (no config identity)", level=2))
    return "\n".join(parts)


def to_markdown(res: dict, title: str = "Mycelia target-ID eval", level: int = 1) -> str:
    def pct(x):
        return "n/a" if x is None else f"{100 * x:.1f}%"

    L = ["#" * level + " " + title, ""]
    if res.get("dataset_mismatch"):
        L += ["> **WARNING: the items file differs from the one this config ran on.**", ""]
    if "attempts" in res:
        a = res["attempts"]
        L += [f"Attempts: {a['attempts']} · completed: {a['completed']} · failed: {a['failed']} · "
              f"quota: {a['quota']} · timeout: {a['timeout']} · partial: {a['partial']} · "
              f"crashed: {a['crashed']} · unique cases: {a['unique_cases']}",
              "Headline uses repeat r0 only; success rows only.", ""]
    if res["mock_warning"]:
        L += ["> **WARNING: at least one run used the mock provider. Mock verdicts are "
              "simulated; these numbers are meaningless as accuracy.**", ""]
    sc = res["status_counts"]
    L += [f"Items: {res['n_items']} · scored: {sc['scored']} · incomplete: {sc['incomplete']} · "
          f"goal mismatch: {sc['goal_mismatch']} · no run: {sc['no_run']}",
          f"Providers: {', '.join(res['providers']) or 'n/a'}", "",
          f"- **Accuracy** (scored items): {pct(res['accuracy'])}  ({res['n_correct']}/{res['n_scored']} scored; over all items: {pct(res['accuracy_all_items'])}, "
          f"{res['n_correct']}/{res['n_items']})",
          f"- **False-admit rate** (expected not_supported, Mycelia says supported): "
          f"{pct(res['false_admit_rate'])} ({len(res['false_admit_items'])}/{res['n_not_supported_scored']}); "
          f"supporting admitted claims on those items: {res['false_admit_claims']}",
          f"- **Coverage** (decisive verdict, not unclear): {pct(res['coverage'])}",
          f"- Precision when decisive: {pct(res['precision_when_decisive'])}",
          f"- Cost: total ${res['cost_total_usd']} · per item ${res['cost_per_item_usd']}", "",
          "#" * (level + 1) + " Confusion matrix (rows expected, columns Mycelia)", "",
          "| expected \\ got | " + " | ".join(LABELS) + " |", "|---|" + "---|" * len(LABELS)]
    for e in LABELS:
        L.append(f"| {e} | " + " | ".join(str(res["confusion_matrix"][e][v]) for v in LABELS) + " |")
    L += ["", "#" * (level + 1) + " Per item", "",
          "| id | target | disease | expected | got | by | ok | status | admitted | sup | con | $ |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["rows"]:
        ok = {True: "yes", False: "NO", None: ""}[r["correct"]]
        sp = "" if r.get("spend_usd") is None else f"{r['spend_usd']:.4f}"
        L.append(f"| {r['id']} | {r['target']} | {r['disease']} | {r['expected']} | "
                 f"{r['verdict'] or ''} | {r.get('method', '')} | {ok} | {r['status']} | {r.get('admitted_findings', '')} | "
                 f"{len(r.get('supporting', []))} | {len(r.get('contradicting', []))} | {sp} |")
    if res.get("repeats"):
        L += ["", "Repeats (listed, not in the headline):", "",
              "| id | repeat | attempt | attempt status | got | expected |", "|---|---|---|---|---|---|"]
        for r in res["repeats"]:
            L.append(f"| {r['id']} | r{r['repeat']} | {r['attempt']} | {r['attempt_status']} | "
                     f"{r['verdict'] or ''} | {r['expected']} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--items", type=Path, default=here / "target_id_v1.jsonl")
    ap.add_argument("--runs", type=Path, default=here / "out")
    ap.add_argument("--md", type=Path, help="write Markdown report here")
    ap.add_argument("--json", type=Path, help="write JSON results here (all configs, attempts, repeats)")
    a = ap.parse_args(argv)
    res = score_all(load_items(a.items), a.runs, a.items)
    md = to_markdown_all(res)
    if a.md:
        a.md.write_text(md, encoding="utf-8")
    if a.json:
        a.json.write_text(json.dumps(res, indent=2), encoding="utf-8")
    if not a.md:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
