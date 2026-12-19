#!/usr/bin/env python3
"""Score Mycelia runs against evals/target_id_v1.jsonl. Stdlib only.

Usage:
  python3 evals/score.py [--items FILE] [--runs DIR] [--md FILE] [--json FILE] [--check-citations]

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
import statistics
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
            "verdict": None, "correct": None, "completed": False, "serious_error": None,
            "correct_uncertainty": None, "decisive": None, "seconds": None, "calls": None,
            "tokens_in": None, "tokens_out": None, "usage_kind": "unavailable",
            "citations_total": None, "citations_found": None, "citations_missing": None,
            "citations_unchecked": None}


# ---- usage, citations, per-row metrics -------------------------------------

def usage_from_events(events: list[dict]) -> dict:
    """calls, tokens_in, tokens_out, usage_kind from a run's events.

    A baseline writes a "usage" event with its own usage_kind. A Mycelia run has
    only the run_stop budget snapshot: "reported" if the provider gave token
    counts (no call priced from an estimate), "estimated" if any call was
    estimated, "unavailable" if there is no snapshot or no tokens in it.
    """
    none = {"calls": None, "tokens_in": None, "tokens_out": None, "usage_kind": "unavailable"}
    u = next((e for e in reversed(events) if e.get("kind") == "usage"), None)
    if u is not None:
        kind = u.get("usage_kind") if u.get("usage_kind") in ("reported", "estimated") else "unavailable"
        return {"calls": u.get("calls"), "tokens_in": u.get("tokens_in"),
                "tokens_out": u.get("tokens_out"), "usage_kind": kind}
    stop = next((e for e in reversed(events) if e.get("kind") == "run_stop"), None)
    b = stop.get("budget") if stop else None
    if not isinstance(b, dict) or "tokens_in" not in b or "tokens_out" not in b:
        return none
    tin, tout = b.get("tokens_in"), b.get("tokens_out")
    if not (tin or tout):
        return {**none, "calls": b.get("calls")}
    return {"calls": b.get("calls"), "tokens_in": tin, "tokens_out": tout,
            "usage_kind": "estimated" if b.get("estimated") else "reported"}


def citation_texts(events: list[dict]) -> tuple[list[str], int]:
    """Text to search for citation ids, and the number of cited strings with no id.

    Baselines: the conclusion's "citations" strings and statement. Mycelia: the
    statement plus the findings it cites in "for" and "against".
    """
    import citations
    concl = next((e for e in reversed(events) if e.get("kind") == "conclusion"), None)
    if concl is None:
        return [], 0
    texts = [str(concl.get("statement") or "")]
    unidentified = 0
    for c in concl.get("citations") or []:
        texts.append(str(c))
        if not citations.extract_ids(str(c)):
            unidentified += 1
    cited = set(concl.get("for") or []) | set(concl.get("against") or [])
    for e in events:
        if e.get("kind") == "artifact" and e.get("id") in cited:
            texts.append(json.dumps(e, default=str))
    return texts, unidentified


def check_row_citations(row: dict, events: list[dict], cit: dict) -> None:
    import citations
    texts, unidentified = citation_texts(events)
    ids = citations.extract_from_texts(texts)
    details = citations.check_exists(ids, fetch=cit.get("fetch"), cache_path=cit.get("cache_path"))
    row["citation_detail"] = list(details.values())
    row.update(citations.summarise(details, unidentified))


def _fill_row(row: dict, it: dict, rd: Path, require_success: bool,
              adir: Path | None = None, cit: dict | None = None) -> None:
    """Analyse the events in rd into row. require_success: new layout (strict).
    adir: the attempt dir (manifest.json for seconds). cit: citation options or None."""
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
        row["completed"] = True
        row["serious_error"] = r["verdict"] == "supported" and it["expected"] in ("not_supported", "unclear")
        row["correct_uncertainty"] = it["expected"] == "unclear" and r["verdict"] == "unclear"
        row["decisive"] = r["verdict"] in ("supported", "not_supported")
        events = read_jsonl(rd / "events.jsonl")
        row.update(usage_from_events(events))
        if adir is not None:
            row["seconds"] = read_manifest(adir).get("seconds")
        if cit and cit.get("check"):
            check_row_citations(row, events, cit)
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


def score_config(items: list[dict], cfg_dir: Path, items_path: Path | None = None,
                 cit: dict | None = None) -> dict:
    """One config folder: <cfg_dir>/<item id>/r<k>/attempt-<n>/.
    cit: {"check": True, "fetch": fn or None, "cache_path": Path or None} to check citations."""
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
                _fill_row(row, it, rd, True, chosen, cit)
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


def score_all(items: list[dict], runs: Path, items_path: Path | None = None,
              cit: dict | None = None) -> dict:
    """Every config folder under runs, plus the legacy layout if present."""
    configs = []
    if runs.is_dir():
        for d in sorted(runs.iterdir()):
            if d.is_dir() and (d / "config.json").is_file():
                configs.append(score_config(items, d, items_path, cit))
    legacy = score(items, runs)
    has_legacy = any(r["status"] != "no_run" for r in legacy["rows"])
    return {"configs": configs, "legacy": legacy if (has_legacy or not configs) else None,
            "paired": paired_table(configs)}


def config_label(c: dict) -> str:
    cf = c.get("config") or {}
    return f"{c.get('config_key')} ({cf.get('mode')}, {cf.get('provider')}/{cf.get('model') or 'default'})"


def paired_table(configs: list[dict]) -> list[dict]:
    """For each pair of configs on the same dataset (same file sha256, else same name):
    questions both completed, how many each got right, and the discordant pairs.
    Uses the headline rows (repeat r0). Counts only; no p-values."""
    groups: dict[str, list[dict]] = {}
    for c in configs:
        ds = (c.get("config") or {}).get("dataset") or {}
        groups.setdefault(ds.get("sha256") or ds.get("name") or "?", []).append(c)
    out = []
    for key, cs in groups.items():
        for i, a in enumerate(cs):
            for b in cs[i + 1:]:
                ra = {r["id"]: r for r in a["rows"] if r["status"] == "scored"}
                rb = {r["id"]: r for r in b["rows"] if r["status"] == "scored"}
                both = sorted(set(ra) & set(rb))
                ca = {i_ for i_ in both if ra[i_]["correct"]}
                cb = {i_ for i_ in both if rb[i_]["correct"]}
                out.append({
                    "dataset": (a.get("config") or {}).get("dataset", {}).get("name"),
                    "a": a["config_key"], "b": b["config_key"],
                    "a_label": config_label(a), "b_label": config_label(b),
                    "both_completed": len(both),
                    "a_correct": len(ca), "b_correct": len(cb),
                    "both_correct": len(ca & cb), "only_a": len(ca - cb),
                    "only_b": len(cb - ca), "neither": len(both) - len(ca | cb),
                    "only_a_items": sorted(ca - cb), "only_b_items": sorted(cb - ca)})
    return out


def _ratio(num: int, den: int) -> dict:
    return {"num": num, "den": den, "rate": round(num / den, 4) if den else None}


def _median(rows: list[dict], field: str) -> dict:
    vals = [r[field] for r in rows if isinstance(r.get(field), (int, float))]
    return {"value": round(statistics.median(vals), 2) if vals else None,
            "n": len(vals), "missing": len(rows) - len(vals)}


def compute_metrics(items: list[dict], scored: list[dict]) -> dict:
    """Per-config metrics over scored rows, each with numerator and denominator.

    serious-error rate: answered supported where expected is not_supported or
    unclear, over all scored. completion rate: scored over all items.
    correct uncertainty: over scored items whose expected label is unclear.
    tokens per usable answer: tokens over the scored rows that report usage, over
    the correct answers among those rows. A missing value is missing, not zero.
    """
    unclear = [r for r in scored if r["expected"] == "unclear"]
    with_tok = [r for r in scored if r.get("tokens_in") is not None and r.get("tokens_out") is not None]
    total_tok = sum(r["tokens_in"] + r["tokens_out"] for r in with_tok)
    n_correct_tok = sum(1 for r in with_tok if r["correct"])
    return {
        "accuracy": _ratio(sum(1 for r in scored if r["correct"]), len(scored)),
        "serious_error_rate": _ratio(sum(1 for r in scored if r["serious_error"]), len(scored)),
        "decisive_coverage": _ratio(sum(1 for r in scored if r["decisive"]), len(scored)),
        "completion_rate": _ratio(len(scored), len(items)),
        "correct_uncertainty": _ratio(sum(1 for r in unclear if r["correct_uncertainty"]), len(unclear)),
        "median_seconds": _median(scored, "seconds"),
        "median_calls": _median(scored, "calls"),
        "tokens_per_correct": {
            "total_tokens": total_tok, "correct": n_correct_tok,
            "value": round(total_tok / n_correct_tok, 1) if n_correct_tok else None,
            "n_with_usage": len(with_tok), "missing": len(scored) - len(with_tok),
            "usage_kinds": sorted({r["usage_kind"] for r in with_tok}),
        },
        "citations": _citation_totals(scored),
    }


def _citation_totals(scored: list[dict]) -> dict | None:
    checked = [r for r in scored if r.get("citations_total") is not None]
    if not checked:
        return None
    return {"rows_checked": len(checked),
            **{k: sum(r[k] for r in checked) for k in
               ("citations_total", "citations_found", "citations_missing", "citations_unchecked")}}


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
        "metrics": compute_metrics(items, scored),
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
    if len(allres["configs"]) > 1:
        parts.append(comparison_markdown(allres["configs"]))
    if allres.get("paired"):
        parts.append(paired_markdown(allres["paired"]))
    return "\n".join(parts)


def _fmt_ratio(m: dict) -> str:
    return "n/a" if m["rate"] is None else f"{100 * m['rate']:.1f}% ({m['num']}/{m['den']})"


def _fmt_median(m: dict) -> str:
    return "n/a" if m["value"] is None else f"{m['value']} (n={m['n']}, missing {m['missing']})"


def metrics_lines(m: dict) -> list[str]:
    t = m["tokens_per_correct"]
    tok = ("n/a" if t["value"] is None else f"{t['value']:.0f} ({t['total_tokens']} tokens / {t['correct']} correct)")
    L = [f"- Accuracy: {_fmt_ratio(m['accuracy'])}",
         f"- Serious-error rate (supported where expected not_supported or unclear): {_fmt_ratio(m['serious_error_rate'])}",
         f"- Decisive coverage: {_fmt_ratio(m['decisive_coverage'])}",
         f"- Completion rate: {_fmt_ratio(m['completion_rate'])}",
         f"- Correct uncertainty (expected unclear, answered unclear): {_fmt_ratio(m['correct_uncertainty'])}",
         f"- Median seconds: {_fmt_median(m['median_seconds'])}",
         f"- Median calls: {_fmt_median(m['median_calls'])}",
         f"- Tokens per usable answer: {tok}; usage missing on {t['missing']} rows; "
         f"kinds: {', '.join(t['usage_kinds']) or 'n/a'}"]
    c = m.get("citations")
    if c:
        L.append(f"- Citations (ids that exist in public databases, {c['rows_checked']} answers): "
                 f"{c['citations_found']} found, {c['citations_missing']} missing, "
                 f"{c['citations_unchecked']} unchecked of {c['citations_total']}. "
                 "Existence only; support is not judged.")
    return L


def comparison_markdown(configs: list[dict]) -> str:
    L = ["## Comparison across configs", "",
         "| config | accuracy | serious errors | decisive | completed | correct uncertainty | "
         "median s | median calls | tokens / correct |", "|---|---|---|---|---|---|---|---|---|"]
    for c in configs:
        m = c["metrics"]
        t = m["tokens_per_correct"]
        L.append(f"| {config_label(c)} | {_fmt_ratio(m['accuracy'])} | {_fmt_ratio(m['serious_error_rate'])} | "
                 f"{_fmt_ratio(m['decisive_coverage'])} | {_fmt_ratio(m['completion_rate'])} | "
                 f"{_fmt_ratio(m['correct_uncertainty'])} | {_fmt_median(m['median_seconds'])} | "
                 f"{_fmt_median(m['median_calls'])} | {'n/a' if t['value'] is None else round(t['value'])} |")
    return "\n".join(L) + "\n"


def paired_markdown(paired: list[dict]) -> str:
    L = ["## Paired comparison (same dataset, questions both completed, repeat r0)", "",
         "| A | B | both completed | A correct | B correct | both correct | only A | only B | neither |",
         "|---|---|---|---|---|---|---|---|---|"]
    for p in paired:
        L.append(f"| {p['a_label']} | {p['b_label']} | {p['both_completed']} | {p['a_correct']} | "
                 f"{p['b_correct']} | {p['both_correct']} | {p['only_a']} | {p['only_b']} | {p['neither']} |")
    L += ["", "Discordant pairs are the 'only A' and 'only B' columns. Counts only, no significance test.", ""]
    return "\n".join(L)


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
          f"- Cost: total ${res['cost_total_usd']} · per item ${res['cost_per_item_usd']}",
          *metrics_lines(res["metrics"]), "",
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
    ap.add_argument("--check-citations", action="store_true",
                    help="check that cited PMIDs, NCT ids, ChEMBL ids and DOIs exist (uses the network)")
    a = ap.parse_args(argv)
    cit = None
    if a.check_citations:
        base = a.json or a.md
        cache = (base.with_name(base.name + ".citations_cache.json") if base
                 else a.runs / "citations_cache.json")
        cit = {"check": True, "fetch": None, "cache_path": cache}
    res = score_all(load_items(a.items), a.runs, a.items, cit)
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
