"""Evidence ledger and decision dossier.

The harness produces findings; a scientist needs a case file. This module turns
the blackboard into two deterministic, auditable artifacts written next to every
report:

  * evidence.json   machine-readable claims, sources, conflicts and scores
  * dossier.md      human-readable decision memo
  * dossier.html    the same memo as one self-contained page

The scoring rubric is deliberately transparent and bounded. It is NOT a
probability that a target is correct, and it does not replace expert review. It
rewards independent evidence channels, source diversity, translational data,
survived falsification and auditability; it is penalised by admitted
counter-evidence. Every point can be traced back to a claim and its provenance.

Nothing in this module calls a model or the network.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from collections import Counter, OrderedDict
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from .htmlreport import _e, _links, _CSP

LEDGER_SCHEMA = 1
STANCES = ("supports", "opposes", "qualifies", "context")

# tool name -> (channel key, channel label)
TOOL_CHANNELS: dict[str, tuple[str, str]] = {
    "clinicaltrials_search": ("clinical", "Clinical trials"),
    "clinicaltrials_results": ("clinical", "Posted trial results"),
    "openfda_label": ("safety", "FDA label & warnings"),
    "openfda_adverse_events": ("safety", "FAERS safety reports"),
    "openfda_drug_approvals": ("safety", "FDA approvals"),
    "clinvar_gene_variants": ("human_genetics", "ClinVar variants"),
    "gwas_catalog_associations": ("human_genetics", "GWAS associations"),
    "opentargets_disease_targets": ("target_association", "Target–disease association"),
    "opentargets_target_profile": ("target_association", "Target profile & tractability"),
    "uniprot_entry": ("protein", "Protein annotation"),
    "human_protein_atlas": ("expression", "Tissue expression"),
    "string_interactions": ("systems", "Protein interactions"),
    "reactome_pathways": ("systems", "Reactome pathways"),
    "rcsb_entry": ("structure", "Experimental structure"),
    "alphafold_prediction": ("structure", "Predicted structure"),
    "chembl_target_search": ("chemical", "ChEMBL target"),
    "chembl_activities": ("chemical", "Measured bioactivity"),
    "chembl_target_mechanisms": ("chemical", "Mechanism & clinical phase"),
    "pubchem_properties": ("chemical", "Physicochemical properties"),
    "smiles_analyse": ("cheminformatics", "Cheminformatics"),
    "lipinski_filter": ("cheminformatics", "Oral-property heuristics"),
    "structural_alerts": ("cheminformatics", "Structural alerts"),
    "pubmed_search": ("literature", "PubMed literature"),
    "europepmc_abstracts": ("literature", "Europe PMC abstracts"),
    "biorxiv_lookup": ("literature", "Preprint"),
    "python_exec": ("compute", "Local computation"),
}

CHANNEL_LABELS = {
    "clinical": "Clinical trials",
    "safety": "FDA safety & regulatory",
    "human_genetics": "Human genetics",
    "target_association": "Target–disease association",
    "protein": "Protein annotation",
    "expression": "Tissue expression",
    "systems": "Pathways & interactions",
    "structure": "3D structure",
    "chemical": "Chemical matter & mechanism",
    "cheminformatics": "Cheminformatics",
    "literature": "Literature",
    "compute": "Computation",
    "synthetic": "Synthetic demo records",
    "other": "Other evidence",
}

CORE_CHANNELS = (
    "human_genetics", "clinical", "safety", "chemical", "structure",
    "expression", "systems", "literature",
)

NEXT_CHECK = {
    "human_genetics": "Check ClinVar and GWAS Catalog for human genetic support",
    "clinical": "Map terminated and active trials with ClinicalTrials.gov",
    "safety": "Check the FDA label and FAERS reports for safety liability",
    "chemical": "Check ChEMBL mechanisms and potency series for chemical matter",
    "structure": "Check RCSB and AlphaFold for usable structural coverage",
    "expression": "Check Human Protein Atlas for expression breadth and safety-by-expression",
    "systems": "Check STRING and Reactome for pathway and complex context",
    "literature": "Check PubMed and Europe PMC for independent replication",
}

SOURCE_DOMAINS = {
    "pubmed.ncbi.nlm.nih.gov": "PubMed",
    "europepmc.org": "Europe PMC",
    "clinicaltrials.gov": "ClinicalTrials.gov",
    "www.ebi.ac.uk": "ChEMBL / GWAS Catalog",
    "platform.opentargets.org": "Open Targets",
    "www.uniprot.org": "UniProt",
    "www.rcsb.org": "RCSB PDB",
    "alphafold.ebi.ac.uk": "AlphaFold DB",
    "pubchem.ncbi.nlm.nih.gov": "PubChem",
    "www.proteinatlas.org": "Human Protein Atlas",
    "string-db.org": "STRING",
    "reactome.org": "Reactome",
    "api.fda.gov": "openFDA",
    "open.fda.gov": "openFDA",
    "dailymed.nlm.nih.gov": "DailyMed",
    "www.accessdata.fda.gov": "Drugs@FDA",
    "www.ncbi.nlm.nih.gov": "ClinVar",
    "doi.org": "DOI",
    "www.biorxiv.org": "bioRxiv",
    "www.medrxiv.org": "medRxiv",
    "demo": "Synthetic records",
    "sample": "Synthetic records",
}


def _clean(text, limit: int = 200) -> str:
    s = " ".join(str(text or "").split())
    return s[: limit - 1] + "…" if len(s) > limit else s


def _source_domain(url: str) -> str:
    try:
        parts = urlsplit(str(url or "").strip())
    except ValueError:
        return ""
    if parts.scheme in ("demo", "sample"):
        return "Synthetic records"
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return ""
    host = parts.hostname.lower()
    if host in SOURCE_DOMAINS:
        return SOURCE_DOMAINS[host]
    for known, label in SOURCE_DOMAINS.items():
        if host.endswith("." + known):
            return label
    return host.removeprefix("www.")


def _channel(provenance) -> tuple[str, str]:
    tool = str(getattr(provenance, "tool", "") or "")
    source = str(getattr(provenance, "source", "") or "")
    if source.startswith(("demo://", "sample://")):
        return "synthetic", CHANNEL_LABELS["synthetic"]
    if tool in TOOL_CHANNELS:
        return TOOL_CHANNELS[tool]
    if tool.startswith(("sample_", "read_")):
        return "synthetic", CHANNEL_LABELS["synthetic"]
    if tool.startswith("openfda_"):
        return "safety", CHANNEL_LABELS["safety"]
    return "other", CHANNEL_LABELS["other"]


def _norm_key(text) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).split())


def _stance(art) -> str:
    data = art.data if isinstance(art.data, dict) else {}
    raw = str(data.get("stance") or "").strip().lower()
    alias = {"support": "supports", "supporting": "supports", "oppose": "opposes",
             "opposing": "opposes", "contradicts": "opposes", "contradicting": "opposes",
             "qualify": "qualifies", "qualifying": "qualifies", "mixed": "qualifies",
             "neutral": "context", "background": "context"}
    raw = alias.get(raw, raw)
    if raw in STANCES:
        return raw
    # Legacy artifacts carry no stance. Admitted normal-worker findings default
    # to support; redteam output defaults to opposition.
    if str(getattr(art.provenance, "agent", "") or "").lower() == "redteam":
        return "opposes"
    return "supports"


def _claim_fields(art) -> tuple[str, str, str]:
    data = art.data if isinstance(art.data, dict) else {}
    claim = data.get("claim") if isinstance(data.get("claim"), dict) else {}
    subject = _clean(claim.get("subject") or data.get("subject") or "", 80)
    predicate = _clean(claim.get("predicate") or data.get("predicate") or "finding", 60)
    obj = _clean(claim.get("object") or data.get("object") or "", 80)
    return subject or "Unscoped", predicate, obj


def _evidence_sources(art) -> list[str]:
    p = art.provenance
    out: list[str] = []
    records = art.data.get("records") if isinstance(art.data, dict) else None
    if isinstance(records, list):
        out.extend(str(u) for u in records if isinstance(u, str) and u)
    if p.source and p.source not in out:
        out.append(p.source)
    return out[:6]


def _valid_falsification_close(reason) -> bool:
    """Only the loop's two review outcomes count as a completed falsification check."""
    text = str(reason or "")
    return text.startswith("no admitted counter-evidence") or text.startswith("challenged by")


def _falsification_attempts(bb) -> dict[str, dict]:
    """Map target artifact id -> falsification question state, from the frontier."""
    out: dict[str, dict] = {}
    with bb._lock:
        questions = list(bb.frontier.values())
    for q in questions:
        if not str(q.origin).startswith("falsify:"):
            continue
        target = str(q.origin).split(":", 1)[1]
        if not target:
            continue
        # A question closed for any other reason (for example retired by the
        # planner) is not a completed adversarial check and is ignored.
        if q.status == "closed" and not _valid_falsification_close(q.closed_reason):
            continue
        row = out.setdefault(target, {"asked": 0, "closed": 0, "open": 0})
        row["asked"] += 1
        if q.status == "closed":
            row["closed"] += 1
        else:
            row["open"] += 1
    return out


def _claim_record(art, falsification: dict[str, dict],
                  adjudication: dict | None = None) -> dict:
    p = art.provenance
    data = art.data if isinstance(art.data, dict) else {}
    subject, predicate, obj = _claim_fields(art)
    channel, channel_label = _channel(p)
    stance = _stance(art)
    sources = _evidence_sources(art)
    domains = sorted({_source_domain(u) for u in sources if _source_domain(u)})
    target = str(data.get("challenge_target") or "")
    # For challenge artifacts, also resolve the target by matching group if no explicit link.
    return {
        "id": art.id,
        "verdict": art.verdict,
        "title": _clean(art.title, 160),
        "summary": _clean(data.get("summary") or data.get("text") or "", 500),
        "stance": stance,
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "group": _norm_key(subject) + "|" + _norm_key(obj),
        "evidence_channel": channel,
        "evidence_channel_label": channel_label,
        "score": round(float(art.score or 0.0), 3),
        "claimed_confidence": data.get("claimed_confidence"),
        "quote": _clean(data.get("quote") or "", 420),
        "quote_verified": data.get("quote_verified"),
        "grounded": bool(p.grounded),
        "agent": str(p.agent or ""),
        "tool": str(p.tool or ""),
        "params": p.params if isinstance(p.params, dict) else {},
        "source": str(p.source or ""),
        "sources": sources,
        "source_domains": domains,
        "challenge_target": target,
        "adjudication": adjudication,
        "falsify_asked": int(falsification.get(art.id, {}).get("asked", 0)),
        "falsify_closed": int(falsification.get(art.id, {}).get("closed", 0)),
        "job_id": str(art.job_id or ""),
        "review_reason": _clean(art.verdict_reason, 240),
    }


def build_ledger(bb, *, provider: str = "", budget: dict | None = None, reason: str = "") -> dict:
    """Compute the evidence ledger from the current board. No model, no network."""
    falsification = _falsification_attempts(bb)
    with bb._lock:
        findings = [a for a in bb.artifacts.values() if a.kind == "finding"]
        # Sort by immutable open time/id, not mutable priority: priorities are
        # not replayed by resume, so a priority-sorted list would make an
        # otherwise unchanged run fail its own audit after replay.
        open_questions = [
            {"id": q.id, "text": _clean(q.text, 220), "origin": q.origin}
            for q in sorted(bb.frontier.values(), key=lambda q: (q.opened, q.id))
            if q.status == "open"
        ][:12]
        all_adjudications = [dict(a) for a in getattr(bb, "adjudications", [])]
    # Latest valid ruling on each challenge wins; earlier rulings stay in the log.
    latest_adj: dict[str, dict] = {}
    for adj in all_adjudications:
        if adj.get("challenge") and adj.get("ruling") in ("uphold", "reject", "narrow"):
            prev = latest_adj.get(adj["challenge"])
            if prev is None or str(adj.get("id", "")) >= str(prev.get("id", "")):
                latest_adj[adj["challenge"]] = adj
    claims = [_claim_record(a, falsification, latest_adj.get(a.id)) for a in findings]
    admitted = [c for c in claims if c["verdict"] == "admit"]

    def effective_stance(c: dict) -> str | None:
        """Apply an expert ruling to the stake the claim takes in the decision.

        reject -> excluded from scoring (still displayed in adjudications)
        narrow -> a contested claim becomes a qualification
        uphold -> unchanged, with the ruling recorded
        """
        stance = c["stance"]
        adj = c.get("adjudication")
        if adj:
            if adj["ruling"] == "reject":
                return None
            if adj["ruling"] == "narrow" and stance in ("opposes", "qualifies"):
                return "qualifies"
        return stance

    deferred_by_group: dict[str, list[str]] = {}
    for c in claims:
        if c["verdict"] == "defer":
            deferred_by_group.setdefault(c["group"], []).append(c["id"])
    by_subject: "OrderedDict[str, list[dict]]" = OrderedDict()
    for c in admitted:
        by_subject.setdefault(c["group"], []).append(c)

    admitted_by_id = {c["id"]: c for c in admitted}
    # Explicit challenge_target links win; if a group has none, link every
    # supporter in that group to every effective opposer/qualifier in the group.
    links: list[tuple[str, str]] = []
    for c in admitted:
        target = c.get("challenge_target")
        if (target in admitted_by_id and target != c["id"]
                and effective_stance(c) in ("opposes", "qualifies")
                and effective_stance(admitted_by_id[target]) == "supports"):
            links.append((target, c["id"]))
    for key, group in by_subject.items():
        if any(admitted_by_id[t]["group"] == key for t, _ in links):
            continue
        supporters = [c for c in group if effective_stance(c) == "supports"]
        opposers = [c for c in group if effective_stance(c) in ("opposes", "qualifies")]
        for s in supporters:
            for o in opposers:
                if s["id"] != o["id"]:
                    links.append((s["id"], o["id"]))
    links = sorted(set(links))
    explicit_targets = {t for t, _ in links}

    groups: list[dict] = []
    for key, group in by_subject.items():
        own_ids = {c["id"] for c in group}
        own_support_ids = {c["id"] for c in group if effective_stance(c) == "supports"}
        # A challenge explicitly aimed at one of this group's supporting claims
        # counts here even if the planner/worker labelled its object differently.
        # Otherwise a cross-group objection could leave the target group looking
        # diligence-ready while a conflict is visibly open.
        linked = [c for c in admitted
                  if c["id"] not in own_ids and c.get("challenge_target") in own_support_ids]
        combined = group + linked
        supports = [c for c in group if effective_stance(c) == "supports"]
        effective_challenges = [c for c in combined if effective_stance(c) in ("opposes", "qualifies")]
        opposes = [c for c in effective_challenges if effective_stance(c) == "opposes"]
        qualifies = [c for c in effective_challenges if effective_stance(c) == "qualifies"]
        contexts = [c for c in combined if effective_stance(c) == "context"]
        excluded = [c for c in combined if effective_stance(c) is None]
        challenge_group = [c for c in combined
                           if c.get("adjudication") and c["stance"] in ("opposes", "qualifies")]
        support_channels = sorted({c["evidence_channel"] for c in supports})
        domains = sorted({d for c in supports for d in c["source_domains"] if d})
        tools = sorted({c["tool"] for c in supports if c["tool"]})
        # A rejected challenge is still shown under adjudications but does not
        # count as evidence for or against the claim.
        adjs_for_group = []
        for c in challenge_group:
            adj = c["adjudication"]
            adjs_for_group.append({
                "id": adj.get("id", ""), "challenge": c["id"], "ruling": adj["ruling"],
                "note": adj.get("note", ""), "reviewer": adj.get("reviewer", ""),
                "at": adj.get("at"), "title": c["title"], "summary": c["summary"],
                "original_stance": c["stance"], "effective_stance": effective_stance(c),
            })
        adjs_for_group.sort(key=lambda a: (a.get("at") or 0, a["id"]))
        # Supports are never adjudicated; effective support count is plain supports.

        # Falsification status. A challenge admitted against a supporting claim
        # makes the group contested/qualified. If no challenge was admitted,
        # at least one closed falsification question on every supporting claim
        # that has one, and all supporting claims asked, counts as passed.
        has_oppose = bool(opposes)
        has_qualify = bool(qualifies)
        all_opposes_upheld = bool(opposes) and all(
            c.get("adjudication") and c["adjudication"].get("ruling") == "uphold"
            for c in opposes
        )
        narrowed_qualifiers = [c for c in qualifies
                               if c.get("adjudication") and c["adjudication"].get("ruling") == "narrow"]
        all_qualifies_adjudicated = bool(qualifies) and all(c.get("adjudication") for c in qualifies)
        if has_oppose:
            falsify_status = "contested"
        elif has_qualify:
            falsify_status = "qualified"
        else:
            asked = [s for s in supports if s["falsify_asked"] > 0]
            closed = [s for s in supports if s["falsify_closed"] > 0]
            if supports and len(closed) == len(supports) and all(s["falsify_asked"] > 0 for s in supports):
                falsify_status = "passed"
            elif asked:
                falsify_status = "running"
            else:
                falsify_status = "not_run"

        # ----- transparent 0-100 rubric (not a probability) ----------------
        breadth_pts = min(30, 6 * len(support_channels))
        domain_pts = min(15, 5 * len(domains))
        tool_pts = 5 if len(tools) >= 2 else 0
        triangulation_pts = domain_pts + tool_pts
        translational_pts = (
            (10 if "clinical" in support_channels else 0)
            + (5 if "human_genetics" in support_channels else 0)
            + (5 if "safety" in support_channels else 0)
        )
        falsify_pts = {"passed": 20, "qualified": 5, "contested": 0,
                       "running": 0, "not_run": 0}[falsify_status]
        grounded = all(c["grounded"] for c in group)
        audit_pts = 10 if grounded and any(c["source"] for c in supports) else 0
        score = int(breadth_pts + triangulation_pts + translational_pts + falsify_pts + audit_pts)

        blockers: list[str] = []
        if has_oppose:
            blockers.append("counter-evidence upheld by expert adjudication" if all_opposes_upheld
                            else "contradicted by admitted counter-evidence")
        if has_qualify:
            blockers.append("materially qualified (narrowed by expert adjudication)"
                            if narrowed_qualifiers else
                            "materially qualified by admitted counter-evidence")
        if falsify_status == "not_run":
            blockers.append("adversarial falsification has not run")
        elif falsify_status == "running":
            blockers.append("falsification checks are still open")
        if len(support_channels) < 3:
            blockers.append("fewer than 3 independent evidence channels")
        if len(domains) < 3:
            blockers.append("fewer than 3 independent source domains")
        if not grounded:
            blockers.append("at least one admitted claim is ungrounded")

        missing = [ch for ch in CORE_CHANNELS if ch not in support_channels]
        observed = {c["evidence_channel"] for c in group}
        unexplored = [ch for ch in CORE_CHANNELS if ch not in observed]
        deferred_ids = sorted(deferred_by_group.get(key, []))
        if score < 25 or not supports:
            readiness = "insufficient"
        elif (score >= 75 and len(support_channels) >= 4 and len(domains) >= 3
              and falsify_status == "passed" and not blockers):
            readiness = "diligence_ready"
        elif score >= 50 and len(support_channels) >= 3 and len(supports) >= 2:
            readiness = "corroborated"
        else:
            readiness = "hypothesis"

        posture = {
            "contested": "contested",
            "qualified": "qualified",
            "passed": "falsification_passed",
            "running": "falsification_running",
            "not_run": "not_stress_tested",
        }[falsify_status]

        if readiness == "insufficient":
            decision = "Insufficient admitted evidence to form a view."
        elif has_oppose:
            if all_opposes_upheld:
                decision = ("Counter-evidence upheld by expert adjudication. Do not advance without "
                            "narrowing the claim or a named mitigation with a measurable test.")
            else:
                decision = ("Contested. Do not advance until the admitted counter-evidence is "
                            "resolved or the claim is narrowed.")
        elif has_qualify:
            if narrowed_qualifiers:
                decision = ("Narrowed by expert adjudication. Advance only within the narrowed claim "
                            "and target product profile, with a named mitigation and measurable assay.")
            else:
                decision = ("Qualified. Advance only if the admitted qualification is acceptable "
                            "within the target product profile, with a named mitigation and test.")
        elif readiness == "diligence_ready":
            decision = ("Ready for expert diligence. Source review and a prospective validation "
                        "plan are still required; this is not a clinical or investment verdict."
                        + (" An admitted challenge was rejected by expert adjudication."
                           if excluded else ""))
        elif readiness == "corroborated":
            decision = ("Corroborated across channels. Complete falsification and close evidence "
                        "gaps before promoting to diligence.")
        else:
            decision = "Early hypothesis. Gather independent evidence and run a falsification pass."

        next_checks: list[str] = []
        if has_oppose:
            if any(not c.get("adjudication") for c in opposes):
                next_checks.append("Convene an expert review to adjudicate the admitted counter-evidence "
                                   "or narrow the claim to what survives it.")
            else:
                next_checks.append("Counter-evidence was upheld by expert adjudication. Document the "
                                   "narrowed claim or named mitigation and the experiment that tests it.")
        if has_qualify:
            if all_qualifies_adjudicated:
                next_checks.append("Apply the adjudicated qualification or narrowed scope in the target "
                                   "product profile with a measurable mitigation or assay.")
            else:
                next_checks.append("State the qualification in the target product profile and attach a "
                                   "measurable mitigation / assay to it.")
        if falsify_status in ("not_run", "running"):
            next_checks.append("Complete an adversarial falsification pass (terminated trials, safety "
                               "labels, contradictory genetics or literature).")
        if deferred_ids:
            next_checks.append(f"Resolve {len(deferred_ids)} deferred claim(s) "
                               f"({', '.join(deferred_ids[:4])}) before promoting the group.")
        for ch in unexplored:
            if len(next_checks) >= 5:
                break
            next_checks.append(NEXT_CHECK[ch])
        if readiness == "diligence_ready":
            next_checks = [
                "Independent expert review of primary sources and the scoring rationale.",
                "Design a prospective validation experiment with explicit go/no-go thresholds.",
            ]
        elif not next_checks:
            next_checks.append("Ask an independent reviewer to re-check each admitted source and "
                               "the necessity of any remaining evidence gap.")

        subject = group[0]["subject"]
        obj = group[0]["object"]
        title = subject + (f" — {obj}" if obj else "")
        groups.append({
            "key": key,
            "title": title,
            "subject": subject,
            "object": obj,
            "readiness": readiness,
            "posture": posture,
            "falsification_status": falsify_status,
            "score": score,
            "score_breakdown": {
                "evidence_breadth": breadth_pts,
                "triangulation": triangulation_pts,
                "translational": translational_pts,
                "falsification": falsify_pts,
                "auditability": audit_pts,
            },
            "decision": decision,
            "blockers": blockers,
            "support_channels": support_channels,
            "missing_channels": missing,
            "next_checks": next_checks[:5],
            "support_ids": [c["id"] for c in supports],
            "oppose_ids": [c["id"] for c in opposes],
            "qualify_ids": [c["id"] for c in qualifies],
            "context_ids": [c["id"] for c in contexts],
            "excluded_ids": [c["id"] for c in excluded],
            "adjudications": adjs_for_group,
            "claim_ids": [c["id"] for c in combined],
            "support_count": len(supports),
            "oppose_count": len(opposes),
            "qualify_count": len(qualifies),
            "context_count": len(contexts),
            "deferred_ids": deferred_ids,
            "deferred": [
                {"id": c["id"], "title": c["title"], "summary": c["summary"],
                 "review_reason": c["review_reason"], "source": c["source"], "tool": c["tool"]}
                for c in claims if c["verdict"] == "defer" and c["group"] == key
            ],
        })

    readiness_rank = {"diligence_ready": 3, "corroborated": 2, "hypothesis": 1, "insufficient": 0}
    groups.sort(key=lambda g: (-readiness_rank.get(g["readiness"], 0), -g["score"], g["title"].lower()))

    conflicts = []
    for target_id, challenger_id in links:
        t, c = admitted_by_id[target_id], admitted_by_id[challenger_id]
        eff_c = effective_stance(c)
        if effective_stance(t) == "supports" and eff_c in ("opposes", "qualifies"):
            conflicts.append({
                "claim_id": target_id,
                "challenge_id": challenger_id,
                "group": t["group"],
                "kind": eff_c,
                "claim": t["title"],
                "challenge": c["title"],
                "summary": c["summary"],
                "source": c["source"],
                **({"adjudication": c["adjudication"]} if c.get("adjudication") else {}),
            })

    adjudication_rows = []
    for c in admitted:
        adj = c.get("adjudication")
        if adj and c["stance"] in ("opposes", "qualifies"):
            adjudication_rows.append({
                **adj,
                "challenge_title": c["title"],
                "group": c["group"],
                "original_stance": c["stance"],
                "effective_stance": effective_stance(c),
            })
    adjudication_rows.sort(key=lambda a: (a.get("at") or 0, a.get("id", "")))
    ruling_counts = Counter(a["ruling"] for a in latest_adj.values())
    unadjudicated = sum(
        1 for c in admitted
        if c["stance"] in ("opposes", "qualifies") and not c.get("adjudication")
    )

    sources: "OrderedDict[str, dict]" = OrderedDict()
    for c in admitted:
        for url in c["sources"] or ([c["source"]] if c["source"] else []):
            row = sources.setdefault(url, {
                "url": url, "domain": _source_domain(url), "tool": c["tool"],
                "channel": c["evidence_channel"], "claim_ids": [],
            })
            if c["id"] not in row["claim_ids"]:
                row["claim_ids"].append(c["id"])

    verdict_counts = Counter(c["verdict"] for c in claims)
    stance_counts = Counter(c["stance"] for c in admitted)
    effective_counts = Counter(
        eff for c in admitted if (eff := effective_stance(c)) is not None
    )
    falsify_all = [q for q in bb.frontier.values()
                   if str(q.origin).startswith("falsify:")
                   and not (q.status == "closed" and not _valid_falsification_close(q.closed_reason))]
    closed_falsify = sum(1 for q in falsify_all if q.status == "closed")
    total_falsify = len(falsify_all)
    summary = {
        "admitted_claims": len(admitted),
        "verdicts": dict(verdict_counts),
        "stances": {k: stance_counts.get(k, 0) for k in STANCES},
        "effective_stances": {k: effective_counts.get(k, 0) for k in STANCES},
        "groups": len(groups),
        "conflicts": len(conflicts),
        "contested_groups": sum(1 for g in groups if g["falsification_status"] == "contested"),
        "diligence_ready_groups": sum(1 for g in groups if g["readiness"] == "diligence_ready"),
        "falsification_questions": total_falsify,
        "falsification_closed": closed_falsify,
        "open_questions": len(open_questions),
        "sources": len(sources),
        "quotes_verified": sum(1 for c in admitted if c.get("quote_verified") is True),
        "quotes_unverified": sum(1 for c in admitted if c.get("quote_verified") is False),
        "adjudications": len(adjudication_rows),
        "rulings": {r: ruling_counts.get(r, 0) for r in ("uphold", "reject", "narrow")},
        "unadjudicated_challenges": unadjudicated,
    }
    ledger = {
        "schema_version": LEDGER_SCHEMA,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "goal": getattr(bb, "goal", ""),
        "provider": provider or "",
        "reason": reason or "",
        "snapshot": bool(budget and budget.get("snapshot")),
        "simulation": provider == "mock" or bool(budget and (budget.get("demo") or budget.get("sample"))),
        "summary": summary,
        "groups": groups,
        "claims": sorted(claims, key=lambda c: (c["group"], c["id"])),
        "conflicts": conflicts,
        "sources": list(sources.values()),
        "adjudications": adjudication_rows,
        "open_questions": open_questions,
        "method": {
            "name": "Mycelia evidence readiness rubric v1",
            "what_it_is": "A deterministic, transparent prioritisation aid over critic-admitted, "
                          "tool-grounded claims. It is not a probability of truth, a clinical "
                          "judgement, or an investment recommendation.",
            "max_points": 100,
            "components": {
                "evidence_breadth": "6 points per independent evidence channel supporting the claim, max 30",
                "triangulation": "5 per independent source domain (max 15) + 5 if >=2 tools produced support",
                "translational": "10 for clinical + 5 for human genetics + 5 for safety/regulatory support",
                "falsification": "20 if adversarial checks closed with no admitted counter-evidence; "
                                 "5 if qualified; 0 if contested, running or not run",
                "auditability": "10 if every admitted claim in the group is grounded with a source",
            },
            "levels": {
                "insufficient": "no supporting claim admitted, or score < 25",
                "hypothesis": "some support, but fewer than 3 channels / 2 claims / score < 50",
                "corroborated": "score >= 50, >=3 channels and >=2 supporting claims",
                "diligence_ready": "score >= 75, >=4 channels, >=3 domains, no blockers and "
                                   "falsification passed for every supporting claim",
            },
            "caveats": [
                "Counts can be gamed by splitting one source into several claims; read the underlying evidence.",
                "A passed falsification only means the scheduled adversarial searches were closed without an admitted challenge.",
                "Expert adjudications are recorded human rulings, not new tool-grounded evidence. A rejected challenge is excluded from the score and shown separately; a narrowed claim is treated as a qualification; an upheld challenge stays contested/qualified. Changing a ruling appends a new event and the latest ruling wins.",
                "Database links do not confirm that the claim is true; primary-source review remains necessary.",
                "FAERS counts are not incidence and cannot establish causation.",
            ],
        },
    }
    canonical = json.dumps(
        {"goal": ledger["goal"], "claims": ledger["claims"], "groups": ledger["groups"],
         "sources": ledger["sources"]},
        sort_keys=True, separators=(",", ":"), default=str,
    )
    ledger["audit_id"] = hashlib.sha256(canonical.encode()).hexdigest()[:16]
    return ledger


# --------------------------------------------------------------------------
# Markdown dossier
# --------------------------------------------------------------------------

LEVEL_LABELS = {
    "diligence_ready": "Diligence-ready",
    "corroborated": "Corroborated",
    "hypothesis": "Hypothesis",
    "insufficient": "Insufficient",
}
POSTURE_LABELS = {
    "contested": "Contested",
    "qualified": "Qualified",
    "falsification_passed": "Falsification passed",
    "falsification_running": "Falsification running",
    "not_stress_tested": "Not stress-tested",
}


def _mode_banner(ledger: dict) -> str:
    if ledger.get("simulation"):
        return "**Simulation** · Mock reasoning and verdicts. Do not use as evidence."
    if ledger.get("snapshot"):
        return ("**Curated public-record snapshot** · Deterministic extraction from bundled records; "
                "no model reasoning. Re-query live sources before acting.")
    return ""


def render_dossier_md(ledger: dict) -> str:
    s = ledger["summary"]
    lines = [
        "# Mycelia decision dossier",
        "",
        f"**Goal:** {_md(ledger.get('goal', ''), 500)}",
        "",
        f"Generated {ledger['generated_at']} · audit `{ledger['audit_id']}` · "
        f"readiness rubric {ledger['method']['name']}",
        "",
    ]
    banner = _mode_banner(ledger)
    if banner:
        lines += [f"> {banner}", ""]
    lines += [
        "## Decision posture",
        "",
        f"- **Groups evaluated:** {s['groups']} · **admitted claims:** {s['admitted_claims']} "
        f"(effective stance — support {s['effective_stances'].get('supports', 0)}, "
        f"oppose {s['effective_stances'].get('opposes', 0)}, "
        f"qualify {s['effective_stances'].get('qualifies', 0)}, "
        f"context {s['effective_stances'].get('context', 0)}; raw admitted: "
        f"support {s['stances'].get('supports', 0)}, oppose {s['stances'].get('opposes', 0)}, "
        f"qualify {s['stances'].get('qualifies', 0)})",
        f"- **Contested groups:** {s['contested_groups']} · **diligence-ready:** "
        f"{s['diligence_ready_groups']} · **distinct sources:** {s['sources']}",
        f"- **Falsification questions closed:** {s['falsification_closed']} of "
        f"{s['falsification_questions']} · **open questions:** {s['open_questions']}",
        f"- **Expert adjudications:** {s['adjudications']} "
        f"(uphold {s['rulings']['uphold']}, reject {s['rulings']['reject']}, "
        f"narrow {s['rulings']['narrow']}) · **unadjudicated challenges:** "
        f"{s['unadjudicated_challenges']}",
        "",
    ]
    if not ledger["groups"]:
        lines += [
            "_No admitted claim yet. The dossier will fill in as critic-admitted, "
            "tool-grounded evidence arrives._",
            "",
        ]
    else:
        lines += [
            "| Hypothesis | Readiness | Posture | Score | Support / oppose / qualify | Decision |",
            "|---|---|---|---|---|---|",
        ]
        for g in ledger["groups"]:
            lines.append(
                f"| {_md(g['title'])} "
                f"| {LEVEL_LABELS.get(g['readiness'], g['readiness'])} "
                f"| {POSTURE_LABELS.get(g['posture'], g['posture'])} "
                f"| {g['score']}/100 "
                f"| {g['support_count']} / {g['oppose_count']} / {g['qualify_count']} "
                f"| {_md(g['decision'])} |"
            )
        lines.append("")

    claims_by_id = {c["id"]: c for c in ledger["claims"]}
    for g in ledger["groups"]:
        lines += [
            f"## {_md(g['title'], 160)}",
            "",
            f"**Decision:** {_md(g['decision'], 500)}",
            "",
            f"**Readiness:** {LEVEL_LABELS.get(g['readiness'], g['readiness'])} "
            f"({g['score']}/100) · **Posture:** {POSTURE_LABELS.get(g['posture'], g['posture'])}",
            "",
            "Rubric: "
            + " · ".join(f"{k.replace('_', ' ')} {v}" for k, v in g["score_breakdown"].items())
            + " (max 30 + 20 + 20 + 20 + 10 = 100)",
            "",
        ]
        if g["blockers"]:
            lines += ["**Blockers:** " + _md("; ".join(g["blockers"]), 500), ""]
        if g["support_ids"]:
            lines += ["### Supporting case", ""]
            for cid in g["support_ids"]:
                c = claims_by_id[cid]
                lines.append(
                    f"- `{cid}` **{_md(c['title'])}** ({c['evidence_channel_label']}, "
                    f"critic {c['score']:.2f}) {'—' if c['source'] else ''} {_md(c['source'], 300)}"
                    f"\n  {_md(c['summary'], 600)}"
                    + (f"\n  Verified quote: “{_md(c['quote'], 320)}”"
                       if c.get("quote_verified") and c.get("quote") else "")
                )
            lines.append("")
        if g["oppose_ids"] or g["qualify_ids"]:
            lines += ["### Counter-evidence and qualifications", ""]
            for cid in g["oppose_ids"] + g["qualify_ids"] + g["context_ids"]:
                c = claims_by_id[cid]
                label = {"opposes": "CONTRADICTS", "qualifies": "QUALIFIES",
                         "context": "CONTEXT"}.get(c["stance"], c["stance"].upper())
                target = f" → challenges `{c['challenge_target']}`" if c["challenge_target"] else ""
                lines.append(
                    f"- `{cid}` **{label}** — **{_md(c['title'])}**{target}\n  "
                    f"{_md(c['summary'], 600)}\n  Source: {c['source'] or '—'}"
                )
            lines.append("")
        if g.get("adjudications"):
            lines += ["### Expert adjudications", ""]
            for adj in g["adjudications"]:
                eff = adj.get("effective_stance") or "excluded from score"
                lines.append(
                    f"- `{adj['id']}` **{str(adj['ruling']).upper()}** on `{adj['challenge']}` — "
                    f"{_md(adj['title'])} (original stance {adj.get('original_stance')}; "
                    f"effective: {eff})  \n  {_md(adj['note'], 500)} — reviewer: {_md(adj['reviewer'], 80)}"
                )
            lines.append("")
        if g.get("deferred"):
            lines += ["### Deferred evidence (excluded from score)", ""]
            for d in g["deferred"]:
                lines.append(
                    f"- `{d['id']}` **{_md(d['title'])}** — {_md(d['review_reason'] or 'not admitted', 360)}  \n"
                    f"  {_md(d['summary'], 520)}  \n  Source: {_md(d['source'], 300) or '—'}"
                )
            lines.append("")
        lines += ["### What would change our mind / next checks", ""]
        lines += [f"- {_md(x)}" for x in g["next_checks"]] or ["- None recorded."]
        lines.append("")

    if ledger["conflicts"]:
        lines += ["## Unresolved conflicts", ""]
        for c in ledger["conflicts"]:
            lines.append(
                f"- `{c['claim_id']}` vs `{c['challenge_id']}` ({c['kind']}): "
                f"**{_md(c['claim'])}** ↔ **{_md(c['challenge'])}** — {_md(c['summary'], 400)}"
            )
        lines.append("")

    if ledger["open_questions"]:
        lines += ["## Open questions", ""]
        for q in ledger["open_questions"][:10]:
            tag = "falsification" if q["origin"].startswith("falsify:") else q["origin"]
            lines.append(f"- `{q['id']}` [{tag}] {_md(q['text'])}")
        lines.append("")

    lines += [
        "## Method and limits",
        "",
        ledger["method"]["what_it_is"],
        "",
        "- Evidence breadth: 6 points per independent evidence channel supporting the claim, max 30.",
        "- Triangulation: 5 per independent source domain (max 15) + 5 if at least two tools produced support.",
        "- Translational data: 10 clinical + 5 human genetics + 5 safety/regulatory support.",
        "- Falsification: 20 if every supporting claim closed an adversarial check without admitted "
        "counter-evidence; 5 if qualified; 0 if contested, running or not run.",
        "- Auditability: 10 if every admitted claim is grounded with a source.",
        "",
        "**Levels.** Insufficient: no support or score < 25. Hypothesis: early support. "
        "Corroborated: score ≥ 50, ≥ 3 channels and ≥ 2 supporting claims. Diligence-ready: "
        "score ≥ 75, ≥ 4 channels, ≥ 3 domains, no blockers and falsification passed.",
        "",
        "**Limits.** This rubric counts and organises evidence; it does not weigh study quality "
        "statistically or prove truth. Splitting one source into several claims can inflate counts. "
        "A passed falsification means scheduled adversarial searches closed without an admitted "
        "challenge, not that no contradicting evidence exists. Expert adjudications are recorded "
        "human rulings, not new evidence: a rejected challenge is excluded from the score and shown "
        "above, a narrowed claim is treated as a qualification, and an upheld challenge stays "
        "contested or qualified. Database links do not confirm claims. "
        "FAERS report counts are not incidence and do not establish causation. Every result is a "
        "computational hypothesis for expert review and, eventually, wet-lab validation.",
        "",
        "See also: report.md · report.html · evidence.json",
        "",
    ]
    return "\n".join(lines)


def _md(text, limit: int = 240) -> str:
    """Escape a value for untrusted insertion into the Markdown dossier.

    `dossier.md` is plain text, but people render it in GitHub, editors and
    static-site generators. Escape HTML metacharacters, Markdown table pipes
    and link brackets so a tool result cannot inject markup or a javascript:
    link into the rendered document.
    """
    s = _clean(text, limit)
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = s.replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")
    return s


# --------------------------------------------------------------------------
# HTML dossier
# --------------------------------------------------------------------------

_DOSSIER_CSS = """
:root{color-scheme:light dark;--bg:#f6f4ee;--fg:#171612;--mut:#656157;--card:#fffdf8;--line:#dcd6c8;
--accent:#1f6f4a;--accent2:#0f4c81;--link:#155ea8;--ok:#166f3d;--okbg:#dff3e7;--warn:#855600;
--warnbg:#fbeccb;--bad:#a3291f;--badbg:#f9dedb;--neutral:#e9e6dd;--ink:#10231a}
@media(prefers-color-scheme:dark){:root{--bg:#11140f;--fg:#eceae1;--mut:#a09b8e;--card:#1a1f18;
--line:#353b31;--accent:#74d6a2;--accent2:#7db9ff;--link:#83bfff;--ok:#7ad6a0;--okbg:#173222;
--warn:#f0c36a;--warnbg:#3b2f14;--bad:#ff978d;--badbg:#3e1d19;--neutral:#2a2f27}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:64rem;margin:0 auto;padding:2.2rem 1.2rem 4rem}
header.top{display:flex;flex-wrap:wrap;gap:1rem;align-items:flex-end;justify-content:space-between;border-bottom:2px solid var(--fg);padding-bottom:1rem}
.kicker{font-size:.72rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--accent)}
h1{font-size:2rem;line-height:1.12;margin:.25rem 0 .4rem;letter-spacing:-.02em}
h2{font-size:1.25rem;margin:2.1rem 0 .8rem;letter-spacing:-.01em}
h3{font-size:1rem;margin:1.2rem 0 .45rem;text-transform:uppercase;letter-spacing:.07em;font-size:.78rem;color:var(--mut)}
.goal{font-size:1.06rem;margin:.2rem 0 .3rem;max-width:48rem}.mut{color:var(--mut)}
.meta{font-size:.8rem;color:var(--mut);font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.banner{border:1px solid var(--warn);background:var(--warnbg);color:var(--warn);padding:.7rem .95rem;border-radius:.5rem;margin:1.1rem 0;font-weight:650}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(9.5rem,1fr));gap:.7rem;margin:1.2rem 0 1.6rem}
.tile{background:var(--card);border:1px solid var(--line);border-radius:.6rem;padding:.8rem .9rem}
.tile b{display:block;font-size:1.55rem;letter-spacing:-.02em}.tile span{font-size:.78rem;color:var(--mut)}
table{border-collapse:collapse;width:100%;font-size:.88rem;background:var(--card);border:1px solid var(--line);border-radius:.5rem;overflow:hidden}
th,td{border-bottom:1px solid var(--line);padding:.55rem .65rem;text-align:left;vertical-align:top}
th{font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);background:var(--neutral)}
tr:last-child td{border-bottom:0}
.card{background:var(--card);border:1px solid var(--line);border-radius:.75rem;padding:1.15rem 1.2rem;margin:1rem 0 1.4rem;break-inside:avoid}
.card-head{display:flex;flex-wrap:wrap;align-items:flex-start;justify-content:space-between;gap:.7rem;border-bottom:1px solid var(--line);padding-bottom:.8rem}
.card-head h2{margin:.1rem 0 .2rem;font-size:1.4rem}
.badges{display:flex;flex-wrap:wrap;gap:.35rem}
.badge{font-size:.7rem;font-weight:800;text-transform:uppercase;letter-spacing:.05em;padding:.2rem .55rem;border-radius:1rem;white-space:nowrap;background:var(--neutral)}
.badge.ok{background:var(--okbg);color:var(--ok)}.badge.warn{background:var(--warnbg);color:var(--warn)}.badge.bad{background:var(--badbg);color:var(--bad)}
.decision{margin:.85rem 0 .2rem;font-size:1.02rem;font-weight:650}
.rubric{display:grid;grid-template-columns:repeat(auto-fit,minmax(8.5rem,1fr));gap:.45rem;margin:.9rem 0}
.rubric div{background:var(--neutral);border-radius:.4rem;padding:.45rem .55rem;font-size:.76rem}
.rubric b{display:block;font-size:1rem}
.bar{height:.5rem;background:var(--neutral);border-radius:1rem;overflow:hidden;margin:.35rem 0 .9rem}
.bar i{display:block;height:100%;background:var(--accent);border-radius:1rem}
.ev{border-left:3px solid var(--line);padding:.45rem .75rem;margin:.55rem 0;background:transparent}
.ev.support{border-left-color:var(--ok)}.ev.opposes{border-left-color:var(--bad)}.ev.qualifies{border-left-color:var(--warn)}.ev.adjudication{border-left-color:var(--accent2)}
.ev .t{font-weight:700}.ev .s{margin:.2rem 0;overflow-wrap:anywhere}.ev .p{font-size:.8rem;color:var(--mut)}
.pill{display:inline-block;font-size:.68rem;font-weight:800;letter-spacing:.04em;text-transform:uppercase;padding:.08rem .4rem;border-radius:.25rem;background:var(--neutral);color:var(--mut);margin-right:.3rem}
.pill.opposes{background:var(--badbg);color:var(--bad)}.pill.qualifies{background:var(--warnbg);color:var(--warn)}
.checklist{margin:.3rem 0 0;padding-left:1.15rem}.checklist li{margin:.22rem 0}
.blockers{background:var(--badbg);border:1px solid color-mix(in srgb,var(--bad) 35%,transparent);border-radius:.45rem;padding:.55rem .75rem;font-size:.88rem;margin:.7rem 0}
a{color:var(--link);overflow-wrap:anywhere}
code{font:0.84em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--neutral);padding:.08rem .28rem;border-radius:.25rem;overflow-wrap:anywhere}
details{margin-top:1.3rem;background:var(--card);border:1px solid var(--line);border-radius:.55rem;padding:.7rem .9rem}
summary{cursor:pointer;font-weight:700}
.empty{padding:1rem 1.1rem;border:1px dashed var(--line);border-radius:.6rem;color:var(--mut)}
.method{font-size:.88rem;color:var(--mut)}.method li{margin:.25rem 0}
footer{margin-top:2.5rem;border-top:1px solid var(--line);padding-top:.8rem;font-size:.8rem;color:var(--mut);display:flex;flex-wrap:wrap;gap:.6rem 1rem;justify-content:space-between}
@media print{:root{--bg:#fff;--fg:#000;--card:#fff;--line:#bbb;--mut:#444;--link:#000}body{font-size:10.5pt}main{max-width:none;padding:0}.card{break-inside:avoid}details{display:none}}
"""


def _sc(level: str) -> str:
    return {"diligence_ready": "ok", "corroborated": "ok", "hypothesis": "warn",
            "insufficient": "bad"}.get(level, "")


def _pc(posture: str) -> str:
    return {"contested": "bad", "qualified": "warn", "falsification_passed": "ok"}.get(posture, "")


def _c_link(c: dict) -> str:
    src = c.get("source") or ""
    link = _links(src, c.get("tool", "")) if src else '<span class="mut">none</span>'
    return link


def render_dossier_html(ledger: dict) -> str:
    s = ledger["summary"]
    claims_by_id = {c["id"]: c for c in ledger["claims"]}
    parts = [
        "<!DOCTYPE html>", '<html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="color-scheme" content="light dark">',
        f'<meta http-equiv="Content-Security-Policy" content="{_e(_CSP)}">',
        '<meta name="referrer" content="no-referrer">',
        "<title>Mycelia decision dossier</title>",
        f"<style>{_DOSSIER_CSS}</style></head><body><main>",
        '<header class="top"><div><div class="kicker">Mycelia · Evidence Court · Decision Dossier</div>',
        "<h1>What survives the evidence?</h1>",
        f'<p class="goal"><b>Goal:</b> {_e(ledger.get("goal", ""))}</p></div>',
        f'<div class="meta">Generated {_e(ledger["generated_at"])}<br>Audit {_e(ledger["audit_id"])} '
        f'· schema {_e(ledger["schema_version"])}</div></header>',
    ]
    banner = _mode_banner(ledger)
    if banner:
        parts.append(f'<div class="banner" role="note">{_e(banner.replace("**", ""))}</div>')
    tiles = [
        ("Groups evaluated", s["groups"]),
        ("Admitted claims", s["admitted_claims"]),
        ("Contested groups", s["contested_groups"]),
        ("Diligence-ready", s["diligence_ready_groups"]),
        ("Falsification closed", f'{s["falsification_closed"]}/{s["falsification_questions"]}'),
        ("Distinct sources", s["sources"]),
        ("Expert rulings", s["adjudications"]),
    ]
    parts.append('<div class="tiles">' + "".join(
        f"<div class=\"tile\"><b>{_e(v)}</b><span>{_e(k)}</span></div>" for k, v in tiles
    ) + "</div>")

    if not ledger["groups"]:
        parts.append('<div class="empty">No admitted claim yet. The dossier fills in as '
                     "critic-admitted, tool-grounded evidence arrives.</div>")
    else:
        parts.append("<h2>Decision posture</h2><table><thead><tr><th>Hypothesis</th><th>Readiness</th>"
                     "<th>Posture</th><th>Score</th><th>Support / oppose / qualify</th>"
                     "<th>Decision</th></tr></thead><tbody>")
        for g in ledger["groups"]:
            parts.append(
                f'<tr><td><b>{_e(g["title"])}</b></td>'
                f'<td><span class="badge {_sc(g["readiness"])}">{_e(LEVEL_LABELS.get(g["readiness"], g["readiness"]))}</span></td>'
                f'<td><span class="badge {_pc(g["posture"])}">{_e(POSTURE_LABELS.get(g["posture"], g["posture"]))}</span></td>'
                f'<td><b>{g["score"]}</b>/100</td>'
                f'<td>{g["support_count"]} / {g["oppose_count"]} / {g["qualify_count"]}</td>'
                f'<td>{_e(g["decision"])}</td></tr>'
            )
        parts.append("</tbody></table>")

    for g in ledger["groups"]:
        parts.append(f'<section class="card" id="group-{_e(g["key"].replace("|", "-"))}">')
        parts.append(
            f'<div class="card-head"><div><div class="kicker">{_e(" · ".join(g["support_channels"]) or "evidence")}</div>'
            f'<h2>{_e(g["title"])}</h2>'
            f'<div class="bar" title="{g["score"]} of 100"><i style="width:{max(0, min(100, g["score"]))}%"></i></div></div>'
            f'<div class="badges"><span class="badge {_sc(g["readiness"])}">{_e(LEVEL_LABELS.get(g["readiness"], g["readiness"]))} · {g["score"]}/100</span>'
            f'<span class="badge {_pc(g["posture"])}">{_e(POSTURE_LABELS.get(g["posture"], g["posture"]))}</span></div></div>'
        )
        parts.append(f'<p class="decision">{_e(g["decision"])}</p>')
        parts.append('<div class="rubric">' + "".join(
            f"<div><b>{_e(v)}</b>{_e(k.replace('_', ' '))}</div>"
            for k, v in g["score_breakdown"].items()
        ) + "</div>")
        if g["blockers"]:
            parts.append('<div class="blockers"><b>Blockers:</b> ' + _e("; ".join(g["blockers"])) + "</div>")

        def ev_html(cid: str) -> str:
            c = claims_by_id[cid]
            label = {"supports": "Supports", "opposes": "Contradicts",
                     "qualifies": "Qualifies", "context": "Context"}[c["stance"]]
            target = (f' · challenges <code>{_e(c["challenge_target"])}</code>'
                      if c.get("challenge_target") else "")
            return (
                f'<div class="ev {_e(c["stance"])}"><div class="t">'
                f'<span class="pill {_e(c["stance"])}">{_e(label)}</span>{_e(c["title"])}</div>'
                f'<div class="s">{_e(c["summary"])}</div>'
                + (f'<div class="s"><span class="mut">Verified quote:</span> “{_e(c["quote"])}”</div>'
                   if c.get("quote_verified") and c.get("quote") else "")
                + f'<div class="p"><code>{_e(cid)}</code> · {_e(c["evidence_channel_label"])} · '
                f'{_e(c["agent"] or "agent")} · critic {c["score"]:.2f}{target} · {_c_link(c)}</div></div>'
            )

        if g["support_ids"]:
            parts.append("<h3>Supporting case</h3>")
            parts += [ev_html(cid) for cid in g["support_ids"]]
        if g["oppose_ids"] or g["qualify_ids"] or g["context_ids"]:
            parts.append("<h3>Counter-evidence &amp; qualifications</h3>")
            parts += [ev_html(cid) for cid in g["oppose_ids"] + g["qualify_ids"] + g["context_ids"]]
        if g.get("adjudications"):
            parts.append("<h3>Expert adjudications</h3>")
            for adj in g["adjudications"]:
                eff = adj.get("effective_stance") or "excluded from score"
                parts.append(
                    f'<div class="ev adjudication"><div class="t">'
                    f'<span class="pill">{_e(str(adj["ruling"]).upper())}</span>'
                    f'{_e(adj["title"])} <code>{_e(adj["challenge"])}</code></div>'
                    f'<div class="s">{_e(adj["note"])}</div>'
                    f'<div class="p"><code>{_e(adj["id"])}</code> · reviewer {_e(adj["reviewer"])} · '
                    f'original stance {_e(adj.get("original_stance") or "")} · effective: {_e(eff)}</div></div>'
                )
        if g.get("deferred"):
            parts.append("<h3>Deferred evidence (excluded from score)</h3>")
            for d in g["deferred"]:
                src = _links(d["source"], d["tool"]) if d.get("source") else '<span class="mut">none</span>'
                parts.append(
                    f'<div class="ev context"><div class="t"><span class="pill">Deferred</span>'
                    f'{_e(d["title"])} <code>{_e(d["id"])}</code></div>'
                    f'<div class="s">{_e(d["summary"])}</div>'
                    f'<div class="p">Review: {_e(d["review_reason"] or "not admitted")} · {src}</div></div>'
                )
        parts.append("<h3>What would change our mind / next checks</h3><ul class=\"checklist\">"
                     + "".join(f"<li>{_e(x)}</li>" for x in g["next_checks"]) + "</ul>")
        parts.append("</section>")

    if ledger["conflicts"]:
        parts.append("<h2>Unresolved conflicts</h2><table><thead><tr><th>Supporting claim</th>"
                     "<th>Counter-evidence</th><th>Kind</th><th>Summary</th></tr></thead><tbody>")
        for c in ledger["conflicts"]:
            parts.append(
                f'<tr><td><code>{_e(c["claim_id"])}</code> {_e(c["claim"])}</td>'
                f'<td><code>{_e(c["challenge_id"])}</code> {_e(c["challenge"])}</td>'
                f'<td>{_e(c["kind"])}</td><td>{_e(c["summary"])}</td></tr>'
            )
        parts.append("</tbody></table>")

    if ledger["open_questions"]:
        parts.append("<h2>Open questions</h2><ul class=\"checklist\">" + "".join(
            f'<li><code>{_e(q["id"])}</code> [{_e("falsification" if q["origin"].startswith("falsify:") else q["origin"])}] '
            f'{_e(q["text"])}</li>' for q in ledger["open_questions"][:10]
        ) + "</ul>")

    m = ledger["method"]
    parts.append(
        '<details><summary>Method, rubric and limits</summary>'
        f'<div class="method"><p>{_e(m["what_it_is"])}</p><ul>'
        + "".join(f"<li><b>{_e(k.replace('_', ' '))}:</b> {_e(v)}</li>" for k, v in m["components"].items())
        + "</ul><p><b>Levels.</b> " + _e("; ".join(f"{k}: {v}" for k, v in m["levels"].items())) + "</p>"
        + "<p><b>Caveats.</b></p><ul>"
        + "".join(f"<li>{_e(x)}</li>" for x in m["caveats"])
        + "</ul></div></details>"
    )
    parts.append(
        '<footer><span>Every result is a computational hypothesis for expert review and wet-lab validation.</span>'
        '<span><a href="report.html">Full run report</a> · <a href="evidence.json">evidence.json</a> · '
        '<a href="report.md">report.md</a></span></footer>'
        "</main></body></html>"
    )
    return "\n".join(parts)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_artifacts(bb, *, provider: str = "", budget: dict | None = None,
                    reason: str = "") -> dict:
    """Build and atomically write dossier.md, dossier.html and evidence.json.

    evidence.json carries a `deliverables` manifest of SHA-256 hashes for the
    report and dossier files so `--audit` can detect later edits to them.
    """
    ledger = build_ledger(bb, provider=provider, budget=budget, reason=reason)
    dossier_md = render_dossier_md(ledger)
    dossier_html = render_dossier_html(ledger)
    bb._atomic_write(bb.run_dir / "dossier.md", dossier_md)
    bb._atomic_write(bb.run_dir / "dossier.html", dossier_html)
    deliverables = {}
    for name in ("report.md", "report.html", "dossier.md", "dossier.html"):
        p = bb.run_dir / name
        if p.is_file():
            deliverables[name] = _sha256_file(p)
    ledger["deliverables"] = deliverables
    bb._atomic_write(bb.run_dir / "evidence.json",
                     json.dumps(ledger, indent=2, sort_keys=True, default=str) + "\n")
    return ledger


def adjudicate_run(run_dir: Path | str, challenge: str, ruling: str, note: str,
                   reviewer: str = "operator") -> dict:
    """Record an expert ruling on a finished run and rewrite its reports.

    The append-only log gets an `adjudication` event; report.md, report.html,
    dossier.md, dossier.html and evidence.json are regenerated atomically. An
    audited run remains verifiable because the replay applies the same ruling.
    """
    from . import resume as resume_mod
    from .blackboard import Blackboard

    run_dir = Path(run_dir)
    state = resume_mod.load(run_dir)
    replayed = Blackboard("", run_dir, resume=True)
    try:
        resume_mod.restore_board(replayed, state)
        adj = replayed.adjudicate(challenge, ruling, note, reviewer)
        budget = dict(state.budget) if state.budget else None
        replayed.write_report(
            provider=state.provider or "", budget=budget,
            reason=f"expert adjudication {adj['id']}: {ruling} on {challenge}",
        )
        ledger = json.loads((run_dir / "evidence.json").read_text(encoding="utf-8"))
        group = next((g for g in ledger["groups"] if challenge in g.get("claim_ids", [])), None)
        return {
            "run_dir": run_dir, "adjudication": adj, "ledger": ledger, "group": group,
        }
    finally:
        replayed.close()


def audit_run(run_dir: Path | str) -> dict:
    """Recompute the ledger from events.jsonl and compare it with evidence.json.

    This is an offline integrity check: it detects an edited log, a stale or
    hand-edited dossier, or missing deliverables. It is a content hash, not a
    cryptographic signature or a guarantee that the underlying science is true.
    A run in progress cannot be audited because its writer holds the log lock.
    """
    from . import resume as resume_mod
    from .blackboard import Blackboard

    run_dir = Path(run_dir)
    stored = None
    problems: list[str] = []
    evidence_path = run_dir / "evidence.json"
    if evidence_path.is_file():
        try:
            loaded = json.loads(evidence_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                stored = loaded
            else:
                problems.append("evidence.json is not a JSON object")
        except (OSError, ValueError) as exc:
            problems.append(f"evidence.json is unreadable: {exc}")
    else:
        problems.append("evidence.json is missing")

    state = resume_mod.load(run_dir)
    replayed = Blackboard("", run_dir, resume=True)
    try:
        resume_mod.restore_board(replayed, state)
        recomputed = build_ledger(
            replayed, provider=state.provider,
            budget=dict(state.budget) if state.budget else None,
        )
    finally:
        replayed.close()

    files = {}
    for name in ("events.jsonl", "report.md", "report.html", "dossier.md",
                 "dossier.html", "evidence.json"):
        files[name] = (run_dir / name).is_file()
        if not files[name]:
            problems.append(f"{name} is missing")

    compare_keys = ("schema_version", "goal", "provider", "snapshot", "simulation",
                    "summary", "groups", "claims", "conflicts", "sources",
                    "adjudications", "open_questions", "method", "audit_id")
    mismatched: list[str] = []
    if stored:
        for key in compare_keys:
            if stored.get(key) != recomputed.get(key):
                mismatched.append(key)
    hash_match = bool(stored and stored.get("audit_id") == recomputed["audit_id"])
    summary_match = bool(stored and stored.get("summary") == recomputed["summary"])
    if stored:
        if not hash_match:
            problems.append(
                "audit_id mismatch: evidence.json records "
                f"{stored.get('audit_id')!r}, the log recomputes to {recomputed['audit_id']!r}"
            )
        if not summary_match:
            problems.append("summary counts in evidence.json do not match the replayed log")
        for key in mismatched:
            if key in ("audit_id", "summary"):
                continue
            problems.append(f"evidence.json field {key!r} does not match the replayed log")

    # Verify the report and dossier files against the hash manifest written
    # alongside evidence.json. This catches appended or edited prose that a
    # JSON content check alone would miss.
    manifest = stored.get("deliverables") if stored else None
    deliverables_ok = False
    if stored is not None:
        if not isinstance(manifest, dict) or not manifest:
            problems.append("evidence.json has no deliverables hash manifest")
        else:
            deliverables_ok = True
            for name, expected in sorted(manifest.items()):
                if name not in ("report.md", "report.html", "dossier.md", "dossier.html") \
                        or not isinstance(expected, str):
                    problems.append(f"invalid deliverables manifest entry {name!r}")
                    deliverables_ok = False
                    continue
                p = run_dir / name
                if not p.is_file():
                    problems.append(f"deliverables manifest names missing file {name}")
                    deliverables_ok = False
                    continue
                if _sha256_file(p) != expected:
                    problems.append(
                        f"{name} content does not match the hash recorded in evidence.json")
                    deliverables_ok = False
            for name in ("report.md", "report.html", "dossier.md", "dossier.html"):
                if name not in manifest and (run_dir / name).is_file():
                    problems.append(f"deliverables manifest is missing {name}")
                    deliverables_ok = False

    ok = not problems and hash_match and summary_match and deliverables_ok
    return {
        "ok": ok,
        "run_dir": str(run_dir),
        "stored_audit_id": (stored or {}).get("audit_id"),
        "recomputed_audit_id": recomputed["audit_id"],
        "hash_match": hash_match,
        "summary_match": summary_match,
        "content_match": not mismatched,
        "deliverables_match": deliverables_ok,
        "mismatched_fields": mismatched,
        "files": files,
        "problems": problems,
        "summary": recomputed["summary"],
        "provider": state.provider,
        "cycle": state.cycle,
        "goal": state.goal,
    }
