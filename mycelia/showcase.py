"""Bundled public-record showcase: JAK1 in Crohn disease.

`mycelia --showcase` builds a complete, reproducible run directory from a
curated snapshot of real public records (retrieved 2026-12-19). It uses the
real Blackboard, provenance model, report writers and evidence ledger, with
zero network calls and zero model calls at build time.

The output is explicitly labelled as a curated snapshot, not a live AI run.
Its purpose is to show the decision workflow end to end: supporting evidence
across independent channels, admitted counter-evidence, a deferred genetics
gap, falsification checks and a decision dossier that refuses to call a
contested programme "ready".
"""

from __future__ import annotations

import hashlib
import json
import tempfile
import time
from pathlib import Path

from .blackboard import Artifact, Blackboard, Provenance
from .evidence import STANCES, TOOL_CHANNELS
from .htmlreport import safe_url

CASES_DIR = Path(__file__).resolve().parent / "cases"
DEFAULT_CASE = CASES_DIR / "jak1_crohn.json"

TOOL_ROLES = {
    "opentargets_disease_targets": "target",
    "opentargets_target_profile": "target",
    "uniprot_entry": "target",
    "human_protein_atlas": "target",
    "string_interactions": "target",
    "reactome_pathways": "target",
    "clinvar_gene_variants": "target",
    "gwas_catalog_associations": "target",
    "clinicaltrials_search": "clinical",
    "clinicaltrials_results": "clinical",
    "openfda_label": "clinical",
    "openfda_adverse_events": "clinical",
    "openfda_drug_approvals": "clinical",
    "chembl_target_mechanisms": "chem",
    "chembl_target_search": "chem",
    "chembl_activities": "chem",
    "rcsb_entry": "structure",
    "alphafold_prediction": "structure",
    "pubmed_search": "literature",
    "europepmc_abstracts": "literature",
}


def load_case(path: Path | str | None = None) -> dict:
    case_path = Path(path) if path else DEFAULT_CASE
    return json.loads(case_path.read_text(encoding="utf-8"))


def validate_case(case: dict) -> list[str]:
    """Return a list of problems. An empty list means the case is well formed."""
    problems: list[str] = []
    for key in ("case_id", "snapshot_date", "goal", "claims", "open_questions"):
        if not case.get(key):
            problems.append(f"missing {key}")
    claims = case.get("claims") or []
    if not isinstance(claims, list):
        return problems + ["claims must be a list"]
    ids: set[str] = set()
    for i, c in enumerate(claims):
        if not isinstance(c, dict):
            problems.append(f"claim {i} is not an object")
            continue
        cid = c.get("id") or f"#{i}"
        for key in ("id", "tool", "title", "summary", "source", "params", "stance", "claim"):
            if not c.get(key):
                problems.append(f"{cid}: missing {key}")
        if c.get("id") in ids:
            problems.append(f"{cid}: duplicate id")
        ids.add(c.get("id"))
        if c.get("stance") not in STANCES:
            problems.append(f"{cid}: stance must be one of {STANCES}")
        if c.get("tool") not in TOOL_CHANNELS and c.get("tool") not in TOOL_ROLES:
            problems.append(f"{cid}: unknown tool {c.get('tool')!r}")
        if safe_url(str(c.get("source") or "")) is None:
            problems.append(f"{cid}: source is not an http(s) URL")
        for u in c.get("records") or []:
            if safe_url(str(u)) is None:
                problems.append(f"{cid}: record URL is not an http(s) URL")
        claim = c.get("claim")
        if not isinstance(claim, dict) or not all(
            str(claim.get(k) or "").strip() for k in ("subject", "predicate", "object")
        ):
            problems.append(f"{cid}: claim needs subject, predicate and object")
        if len(str(c.get("summary") or "")) < 30:
            problems.append(f"{cid}: summary too short to be meaningful")
        if c.get("challenge") and c["challenge"] not in ids and c["challenge"] != c.get("id"):
            # Forward references are allowed; verify after the loop below.
            pass
        if not isinstance(c.get("params"), dict):
            problems.append(f"{cid}: params must be an object")
        try:
            conf = float(c.get("confidence"))
        except (TypeError, ValueError):
            problems.append(f"{cid}: confidence must be numeric")
        else:
            if not 0.0 <= conf <= 1.0:
                problems.append(f"{cid}: confidence outside 0..1")
    for c in claims:
        if isinstance(c, dict) and c.get("challenge"):
            target = next((x for x in claims if isinstance(x, dict) and x.get("id") == c["challenge"]), None)
            if target is None:
                problems.append(f"{c.get('id')}: challenge target {c['challenge']!r} not found")
            elif (target.get("verdict", "admit") != "admit"
                  or target.get("stance") != "supports"):
                problems.append(f"{c.get('id')}: challenge target {c['challenge']!r} must be an admitted support claim")
    if "initial_questions" in case and not isinstance(case["initial_questions"], list):
        problems.append("initial_questions must be a list when present")
    if claims and not any(c.get("stance") == "supports" for c in claims if isinstance(c, dict)):
        problems.append("case has no supporting claim")
    return problems


def _hash_claim(c: dict) -> str:
    payload = {k: c.get(k) for k in ("id", "tool", "params", "source", "title", "summary",
                                    "stance", "claim", "confidence")}
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode()
    ).hexdigest()


def _budget() -> dict:
    return {
        "calls": 0, "errors": 0, "estimated": 0, "tokens_in": 0, "tokens_out": 0,
        "subscription": False, "sample": False, "demo": False, "snapshot": True,
        "spent_usd": 0.0, "budget_usd": 0.0,
    }


def build_showcase(run_root: Path | str = "runs", case_path: Path | str | None = None) -> dict:
    """Build one run directory and return paths plus the evidence ledger."""
    case = load_case(case_path)
    problems = validate_case(case)
    if problems:
        raise ValueError("invalid showcase case: " + "; ".join(problems))
    run_root = Path(run_root)
    run_root.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    run_dir = Path(tempfile.mkdtemp(prefix=f"{stamp}-showcase-", dir=run_root))
    bb = Blackboard(case["goal"], run_dir)
    try:
        bb.started = time.time()
        bb.write_event("configuration", {
            "provider": "public-snapshot", "demo": False, "sample": False,
            "model": "none (curated public-record snapshot)", "max_cycles": None,
            "snapshot": case["snapshot_date"], "case_id": case["case_id"],
            "showcase": True, "falsify": True,
        })
        bb.cycle = 1
        bb.write_event("cycle_start", {"cycle": 1})
        initial = case.get("initial_questions") or []
        if isinstance(initial, str):
            initial = [initial]
        initial_qs = bb.seed_questions(list(initial), origin="seed") if initial else []

        # ---- cycle 1: supporting evidence ---------------------------------
        claims = case["claims"]
        id_map: dict[str, str] = {}
        jobs: dict[str, dict] = {}
        budget = _budget()
        order = [c for c in claims if c.get("verdict", "admit") == "admit"
                 and c.get("stance") == "supports"]
        rest = [c for c in claims if c not in order]

        def add_claim(c: dict, job_id: str) -> Artifact:
            stance = c["stance"]
            data = {
                "summary": c["summary"],
                "stance": stance,
                "claim": c["claim"],
                "evidence": c.get("evidence", ""),
                "claimed_confidence": max(0.0, min(1.0, float(c.get("confidence", 0.7)))),
                "snapshot_id": case["case_id"],
                "snapshot_date": case["snapshot_date"],
            }
            if c.get("records") and len(c["records"]) > 1:
                data["records"] = list(c["records"])
            if c.get("challenge"):
                target_id = id_map.get(c["challenge"])
                if not target_id:
                    raise ValueError(
                        f"{c['id']}: challenge target {c['challenge']!r} has not been admitted yet")
                data["challenge_target"] = target_id
            art = Artifact(
                kind="finding",
                title=c["title"],
                data=data,
                provenance=Provenance(
                    agent="redteam" if stance in ("opposes", "qualifies") else TOOL_ROLES.get(c["tool"], "target"),
                    tool=c["tool"],
                    params=dict(c["params"]),
                    source=c["source"],
                    note=f"snapshot job {job_id}",
                    result_hash=_hash_claim(c),
                ),
                job_id=job_id,
            )
            bb.add(art)
            id_map[c["id"]] = art.id
            return art

        artifacts_by_json_id: dict[str, Artifact] = {}
        for c in order:
            job_id = f"job-{c['id']}"
            art = add_claim(c, job_id)
            artifacts_by_json_id[c["id"]] = art
            verdict = c.get("verdict", "admit")
            score = round(float(c.get("confidence", 0.7)), 2)
            reason = c.get("review_reason") or "Grounded in the snapshot record and reviewed against its excerpt."
            bb.set_verdict(art.id, verdict, reason, score)
            jobs[job_id] = {"cycle": 1, "id": job_id, "role": TOOL_ROLES.get(c["tool"], "target"),
                            "question": "", "status": "done", "steps": 1,
                            "artifacts": [art.id], "budget": budget}
            bb.jobs_done += 1

        for q in initial_qs:
            bb.close_question(q.id, "answered by snapshot evidence (cycle 1)")
        bb.write_event("cycle_end", {"cycle": 1, "admitted": len(order), "new_results": len(order),
                                     "board": bb.stats(), "budget": budget})

        # ---- cycle 2: adversarial review + genetics gap ------------------
        bb.cycle = 2
        bb.write_event("cycle_start", {"cycle": 2})
        # Every supporting claim gets a recorded falsification check. The
        # snapshot pass reviewed label warnings, FAERS and genetics gaps; the
        # safety objections themselves are admitted below as challenges.
        falsify_questions = []
        for c in order:
            art = artifacts_by_json_id[c["id"]]
            text = (
                f"Try to refute admitted claim {art.id}: \"{art.title}\". Claim: {art.data['summary'][:320]} "
                "Search for terminated or failed trials, regulatory safety warnings, contradictory "
                "genetic or expression evidence, or chemical/structural liabilities."
            )
            made = bb.seed_questions([text], origin=f"falsify:{art.id}")
            for q in made:
                q.priority = max(q.priority, 5.0)
                bb.close_question(
                    q.id,
                    "no admitted counter-evidence (snapshot redteam pass; programme-level "
                    "safety objections tracked as challenge claims)",
                )
                bb.write_event("falsification_clear", {
                    "question": q.id, "target": art.id, "job": f"job-redteam-{art.id}",
                    "note": case.get("falsification_note", ""), "snapshot": True,
                })
                falsify_questions.append(q)
        # Add challenges and deferred items.
        for c in rest:
            stance = c["stance"]
            job_id = f"job-{c['id']}"
            art = add_claim(c, job_id)
            artifacts_by_json_id[c["id"]] = art
            verdict = c.get("verdict", "admit")
            score = round(float(c.get("confidence", 0.5)), 2)
            reason = c.get("review_reason") or "Reviewed against the snapshot excerpt."
            bb.set_verdict(art.id, verdict, reason, score)
            jobs[job_id] = {"cycle": 2, "id": job_id,
                            "role": "redteam" if stance in ("opposes", "qualifies") else TOOL_ROLES.get(c["tool"], "target"),
                            "question": "", "status": "done", "steps": 1,
                            "artifacts": [art.id], "budget": budget}
            bb.jobs_done += 1
            if verdict == "admit" and stance == "opposes":
                target_id = art.data.get("challenge_target", "")
                bb.write_event("falsification_challenge", {
                    "question": "", "target": target_id, "job": job_id,
                    "artifacts": [art.id], "snapshot": True,
                })
        open_qs = bb.seed_questions(list(case["open_questions"]), origin="snapshot:open")
        for i, q in enumerate(open_qs):
            q.priority = 2.0 if i == 0 else 1.0
        bb.write_event("cycle_end", {"cycle": 2, "admitted": sum(1 for c in rest if c.get("verdict", "admit") != "defer"),
                                     "new_results": len(rest), "board": bb.stats(), "budget": budget})
        for jid in sorted(jobs):
            bb.write_event("job_end", jobs[jid])

        provider = "public-snapshot"
        reason = f"curated public-record snapshot {case['snapshot_date']}"
        report = bb.write_report(provider=provider, budget=budget, reason=reason)
        bb.write_event("run_stop", {"reason": reason, "budget": budget, "failed": False,
                                    "snapshot": case["snapshot_date"], "case_id": case["case_id"]})
        ledger = json.loads((run_dir / "evidence.json").read_text(encoding="utf-8"))
        return {
            "run_dir": run_dir,
            "goal": case["goal"],
            "case_id": case["case_id"],
            "snapshot_date": case["snapshot_date"],
            "report_md": report,
            "report_html": run_dir / "report.html",
            "dossier_md": run_dir / "dossier.md",
            "dossier_html": run_dir / "dossier.html",
            "evidence_json": run_dir / "evidence.json",
            "ledger": ledger,
        }
    finally:
        bb.close()
