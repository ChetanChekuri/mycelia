"""Compact evidence records.

A record is one source, cut down to the fields a conclusion can rest on, with
a stable id. Stages pass the id, not the whole tool output: the lookup makes
the record, the conclusion cites ``ev-NCT01234567``, and the report shows the
same record under the same id.

Trials come first. A registry entry says three different things, and the
record keeps them apart:

- registered: the study exists on ClinicalTrials.gov;
- completed: its status is COMPLETED;
- results posted: results were posted to the registry.

A completed trial with no posted results is not evidence of benefit, and a
stopped trial is evidence against only when it was stopped for efficacy.

Scope is checked in code. A record whose conditions do not match the
question's disease, or whose population differs from the one asked about,
carries a scope flag. A conclusion that cites a flagged record as support is
downgraded.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field

TRIAL = "trial_registry"
APPROVAL = "approval"
LABEL = "label"
MECHANISM = "mechanism"
PAPER = "paper"

LIC_OPENFDA = "CC0 / public domain (openFDA)"
LIC_CHEMBL = "CC BY-SA 3.0"
LIC_CTGOV = "public domain (NLM)"
LIC_PUBMED = "NLM terms; abstract copyright belongs to the publisher"

_AGAINST = re.compile(r"\b(futility|lack of efficacy|did not meet|not meet (?:its|the) primary|"
                      r"no (?:significant )?(?:efficacy|benefit)|ineffective|failed to (?:show|demonstrate))\b", re.I)


@dataclass
class EvidenceRecord:
    id: str
    source_type: str
    citation: str
    url: str
    version: str = ""                              # last update date in the source
    entities: dict = field(default_factory=dict)   # interventions, conditions
    scope: dict = field(default_factory=dict)      # phase, ages, enrollment
    excerpt: str = ""                              # exact field text the stance rests on
    excerpt_field: str = ""                        # where the excerpt came from
    stance: str = "unknown"                        # for | against | neutral | unknown
    stance_basis: str = ""
    registered: bool = True
    status: str = ""
    completed: bool = False
    results_posted: bool = False
    arms: list = field(default_factory=list)
    endpoints: list = field(default_factory=list)  # primary endpoints, with p-values if posted
    harms: list = field(default_factory=list)      # serious adverse events by group, if posted
    scope_flags: list = field(default_factory=list)
    licence: str = ""                              # terms the source data is under
    source_version: str = ""                       # release or revision of the source database
    same_study: list = field(default_factory=list)  # ids of records that describe the same study
    details: dict = field(default_factory=dict)    # type-specific extras (label text, boxed warning)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "EvidenceRecord":
        known = {k: d[k] for k in cls.__dataclass_fields__ if k in d}
        return cls(**known)

    def line(self, width: int = 600) -> str:
        """The compact text a model sees: one record, cut to what matters."""
        if self.source_type == TRIAL:
            head = (f"status {self.status or '?'}; completed {'yes' if self.completed else 'no'}; "
                    f"results posted {'yes' if self.results_posted else 'no'}")
        else:
            head = f"{self.source_type}" + (f"; {self.status}" if self.status else "")
        bits = [f"[{self.id}] {self.citation}", head]
        if self.scope:
            bits.append("scope: " + ", ".join(f"{k} {v}" for k, v in self.scope.items() if v not in (None, "", [])))
        if self.entities.get("conditions"):
            bits.append("conditions: " + ", ".join(self.entities["conditions"][:4]))
        for e in self.endpoints[:2]:
            bits.append("primary endpoint: " + e.get("measure", "")
                        + (f" (p={e['p']})" if e.get("p") else ""))
        if self.excerpt:
            bits.append(f"{self.excerpt_field}: \"{self.excerpt}\"")
        if self.details.get("boxed_warning"):
            bits.append(f"boxed warning: \"{self.details['boxed_warning']}\"")
        if self.same_study:
            bits.append("same study as: " + ", ".join(self.same_study))
        bits.append(f"code stance: {self.stance}" + (f" ({self.stance_basis})" if self.stance_basis else ""))
        if self.scope_flags:
            bits.append("SCOPE: " + "; ".join(self.scope_flags))
        text = "\n".join(bits)
        return text if len(text) <= width else text[: width - 1] + "…"


def trial_id(nct: str) -> str:
    return f"ev-{nct.strip().upper()}"


def trial_record(study: dict) -> EvidenceRecord | None:
    """Build a record from one ClinicalTrials.gov v2 study object."""
    ps = study.get("protocolSection") or {}
    idm = ps.get("identificationModule") or {}
    nct = str(idm.get("nctId") or "").strip().upper()
    if not re.fullmatch(r"NCT\d{8}", nct):
        return None
    stat = ps.get("statusModule") or {}
    des = ps.get("designModule") or {}
    cond = (ps.get("conditionsModule") or {}).get("conditions") or []
    aim = ps.get("armsInterventionsModule") or {}
    elig = ps.get("eligibilityModule") or {}
    status = str(stat.get("overallStatus") or "")
    rec = EvidenceRecord(
        id=trial_id(nct), source_type=TRIAL,
        citation=f"{nct}: {idm.get('briefTitle') or idm.get('officialTitle') or ''}".strip(),
        url=f"https://clinicaltrials.gov/study/{nct}",
        version=str((stat.get("lastUpdatePostDateStruct") or {}).get("date") or ""),
        entities={"conditions": [str(c) for c in cond],
                  "interventions": [str(i.get("name")) for i in aim.get("interventions") or [] if i.get("name")]},
        scope={"phase": ", ".join(des.get("phases") or []),
               "ages": ", ".join(elig.get("stdAges") or []),
               "enrollment": (des.get("enrollmentInfo") or {}).get("count")},
        licence=LIC_CTGOV,
        source_version=str((stat.get("lastUpdatePostDateStruct") or {}).get("date") or ""),
        status=status, completed=status == "COMPLETED",
        results_posted=bool(study.get("hasResults")),
        arms=[{"label": a.get("label", ""), "type": a.get("type", ""),
               "interventions": a.get("interventionNames") or []}
              for a in aim.get("armGroups") or []][:6],
    )
    primary = [{"measure": str(o.get("measure") or ""), "time_frame": str(o.get("timeFrame") or "")}
               for o in (ps.get("outcomesModule") or {}).get("primaryOutcomes") or []][:3]
    res = study.get("resultsSection") or {}
    posted = [m for m in (res.get("outcomeMeasuresModule") or {}).get("outcomeMeasures") or []
              if str(m.get("type", "")).upper() == "PRIMARY"]
    for i, m in enumerate(posted[:3]):
        p = next((a.get("pValue") for a in m.get("analyses") or [] if a.get("pValue")), "")
        row = {"measure": str(m.get("title") or ""), "time_frame": str(m.get("timeFrame") or ""), "p": str(p or "")}
        if i < len(primary):
            primary[i].update({k: v for k, v in row.items() if v})
        else:
            primary.append(row)
    rec.endpoints = primary
    for g in ((res.get("adverseEventsModule") or {}).get("eventGroups") or [])[:6]:
        rec.harms.append({"group": str(g.get("title") or ""), "serious": g.get("seriousNumAffected"),
                          "at_risk": g.get("seriousNumAtRisk")})
    why = str(stat.get("whyStopped") or "").strip()
    if why:
        rec.excerpt, rec.excerpt_field = why[:300], "why stopped"
        if _AGAINST.search(why):
            rec.stance, rec.stance_basis = "against", "stopped for lack of efficacy"
        else:
            rec.stance, rec.stance_basis = "neutral", "stopped for a reason other than efficacy"
    elif rec.results_posted:
        rec.stance_basis = "results posted; read the endpoints before using it"
        if rec.endpoints:
            rec.excerpt, rec.excerpt_field = rec.endpoints[0]["measure"][:300], "primary endpoint"
    elif rec.completed:
        rec.stance, rec.stance_basis = "neutral", "completed, but no results posted"
    else:
        rec.stance, rec.stance_basis = "neutral", f"no outcome yet ({status.lower() or 'status unknown'})"
    return rec


# --------------------------------------------------------------------- scope

def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2 or w.isdigit()}


_GENERIC = {"disease", "syndrome", "disorder", "chronic", "acute", "severe", "moderate", "active",
            "patients", "with", "the", "and", "type"}


def check_scope(rec: EvidenceRecord, disease: str = "", aliases: list | tuple = (),
                population: str = "") -> list[str]:
    """Flags for a record that does not fit the question. Also stores them on the record."""
    flags = []
    names = [n for n in (disease, *aliases) if n]
    conds = rec.entities.get("conditions") or []
    if names and conds:
        want = [(_words(n) - _GENERIC) or _words(n) for n in names]
        have = _words(" ".join(conds))
        if not any(w and w <= have for w in want):
            flags.append(f"conditions ({', '.join(conds[:3])}) do not match {disease or names[0]}")
    if rec.source_type == LABEL and names:
        text = str(rec.details.get("indications") or rec.excerpt)
        have = _words(text)
        want = [(_words(n) - _GENERIC) or _words(n) for n in names]
        if not any(w and w <= have for w in want):
            flags.append(f"label indication does not mention {disease or names[0]}")
    ages = str(rec.scope.get("ages") or "")
    pop = population.lower()
    if ages:
        child_only = "CHILD" in ages and "ADULT" not in ages
        adult_only = "CHILD" not in ages
        if child_only and not re.search(r"\b(child|children|paediatric|pediatric|infant|adolescent)", pop):
            flags.append("children only")
        elif adult_only and re.search(r"\b(child|children|paediatric|pediatric|infant)", pop):
            flags.append("adults only, but the question asks about children")
    rec.scope_flags = flags
    return flags


def merge(old: EvidenceRecord, new: EvidenceRecord) -> EvidenceRecord:
    """Two lookups of the same study give one record: the newer version wins,
    and nothing known from either is lost."""
    first, second = (old, new) if (old.version or "") <= (new.version or "") else (new, old)
    d = first.to_dict()
    for k, v in second.to_dict().items():
        if v not in (None, "", [], {}, False) or k in ("stance", "stance_basis"):
            d[k] = v
    d["results_posted"] = old.results_posted or new.results_posted
    d["scope_flags"] = sorted(set(old.scope_flags) | set(new.scope_flags))
    d["same_study"] = sorted(set(old.same_study) | set(new.same_study))
    return EvidenceRecord.from_dict(d)


# ------------------------------------------------------- names and salts

_SALTS = {"hydrochloride", "dihydrochloride", "hcl", "sodium", "disodium", "potassium", "calcium",
          "magnesium", "tartrate", "bitartrate", "mesylate", "mesilate", "maleate", "fumarate",
          "succinate", "sulfate", "sulphate", "phosphate", "acetate", "citrate", "besylate",
          "tosylate", "bromide", "hydrobromide", "chloride", "malate", "lactate", "nitrate",
          "oxalate", "hemihydrate", "monohydrate", "dihydrate", "anhydrous", "hydrate"}


def strip_salts(name: str) -> str:
    """Lowercase a drug name and drop salt and hydrate words: "Xanomeline Tartrate" -> "xanomeline"."""
    words = re.findall(r"[a-z0-9][a-z0-9\-']*", str(name or "").lower())
    kept = [w for w in words if w not in _SALTS]
    return " ".join(kept or words)


def name_matches(candidates, names) -> bool:
    """True if any candidate drug name equals, or contains as whole words, any wanted name."""
    want = {strip_salts(n) for n in names if n}
    want.discard("")
    for c in candidates:
        g = strip_salts(c)
        if any(g == w or re.search(rf"\b{re.escape(w)}\b", g) for w in want):
            return True
    return False


# --------------------------------------------------------- dates, openFDA

def _date(raw) -> str:
    s = str(raw or "").strip()
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}" if re.fullmatch(r"\d{8}", s) else s


def approval_records(data: dict, names, canonical: str = "", source_version: str = "") -> list[EvidenceRecord]:
    """One record per Drugs@FDA application whose generic name matches one of ``names``.

    The approval date is the earliest ORIG submission with status AP. The same drug
    under two application numbers stays two records, both naming the same drug."""
    canonical = strip_salts(canonical or next(iter(names), ""))
    names = [n for n in names if n] or [canonical]
    out = []
    version = source_version or str(((data or {}).get("meta") or {}).get("last_updated") or "")
    for r in (data or {}).get("results") or []:
        app = str(r.get("application_number") or "").strip()
        if not app:
            continue
        generic = list((r.get("openfda") or {}).get("generic_name") or [])
        for p in r.get("products") or []:
            generic += [str(a.get("name") or "") for a in p.get("active_ingredients") or []]
        if generic and not name_matches(generic, names):
            continue
        subs = [s for s in r.get("submissions") or [] if isinstance(s, dict)]
        orig = sorted((s for s in subs if str(s.get("submission_type") or "").upper() == "ORIG"),
                      key=lambda s: str(s.get("submission_status_date") or "99999999"))
        ap = [s for s in orig if str(s.get("submission_status") or "").upper() == "AP"
              and s.get("submission_status_date")]
        approved = ap[0] if ap else None
        first = approved or (orig[0] if orig else {})
        dates = sorted(str(s.get("submission_status_date")) for s in subs if s.get("submission_status_date"))
        brands = sorted({str(b) for b in (r.get("openfda") or {}).get("brand_name") or []}
                        | {str(p.get("brand_name")) for p in r.get("products") or [] if p.get("brand_name")})
        sponsor = str(r.get("sponsor_name") or "")
        date = _date(approved.get("submission_status_date")) if approved else ""
        status = str(first.get("submission_status") or "")
        rec = EvidenceRecord(
            id=f"ev-FDA-{app}", source_type=APPROVAL,
            citation=f"FDA application {app}: {', '.join(brands[:2]) or canonical}" + (f" ({sponsor})" if sponsor else ""),
            url=f"https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm?event=overview.process&ApplNo="
                f"{re.sub(r'[^0-9]', '', app)}",
            version=date,
            entities={"drugs": [canonical], "brands": brands[:4]},
            scope={"application_number": app, "brand_name": ", ".join(brands[:2]), "sponsor": sponsor,
                   "submission_status": status or "?", "approval_date": date,
                   "first_submission": _date(dates[0]) if dates else "",
                   "latest_submission": _date(dates[-1]) if dates else ""},
            excerpt=(f"ORIG submission {first.get('submission_number', '')} status {status} on "
                     f"{_date(first.get('submission_status_date'))}" if first else ""),
            excerpt_field="submissions",
            status="approved" if approved else (f"not approved (ORIG status {status or '?'})" if orig else "no original submission listed"),
            licence=LIC_OPENFDA, source_version=version)
        if approved:
            rec.stance, rec.stance_basis = "for", f"FDA approval {date}"
        else:
            rec.stance, rec.stance_basis = "neutral", "no ORIG submission with status AP"
        out.append(rec)
    return out


def label_record(data: dict, names, canonical: str = "", source_version: str = "") -> EvidenceRecord | None:
    """One record from an openFDA drug label result (indications text, boxed warning)."""
    canonical = strip_salts(canonical or next(iter(names), ""))
    version = source_version or str(((data or {}).get("meta") or {}).get("last_updated") or "")
    for r in (data or {}).get("results") or []:
        set_id = str(r.get("set_id") or "").strip()
        if not set_id:
            continue
        of = r.get("openfda") or {}
        if of.get("generic_name") and names and not name_matches(of["generic_name"], names):
            continue
        ind = " ".join(" ".join(r.get("indications_and_usage") or []).split())
        boxed = " ".join(" ".join(r.get("boxed_warning") or []).split())
        brand = ", ".join((of.get("brand_name") or [])[:2])
        rec = EvidenceRecord(
            id=f"ev-LABEL-{set_id}", source_type=LABEL,
            citation=f"FDA label for {brand or canonical} (set {set_id})",
            url=f"https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid={set_id}",
            version=_date(r.get("effective_time")),
            entities={"drugs": [canonical], "brands": list(of.get("brand_name") or [])[:4]},
            scope={"boxed_warning": "yes" if boxed else "no"},
            excerpt=ind[:300], excerpt_field="indications_and_usage",
            status="label found" if ind else "label without indications text",
            licence=LIC_OPENFDA, source_version=version,
            details={"set_id": set_id, "indications": ind[:3000],
                     "boxed_warning": boxed[:200], "has_boxed_warning": bool(boxed)})
        if ind:
            rec.stance, rec.stance_basis = "for", "indication stated on the FDA label"
        else:
            rec.stance, rec.stance_basis = "neutral", "label has no indications text"
        return rec
    return None


# ------------------------------------------------------------ ChEMBL

def mechanism_record(hit: dict, release: str = "") -> EvidenceRecord | None:
    """One drug-target mechanism row from chembl_drug_mechanisms."""
    mol, tid = str(hit.get("chembl_id") or ""), str(hit.get("target_chembl_id") or "")
    text = str(hit.get("mechanism") or "").strip()
    if not mol or not tid or not text:
        return None
    via = str(hit.get("via") or "")
    ttype = str(hit.get("target_type") or ("PROTEIN COMPLEX" if via else "SINGLE PROTEIN"))
    drug = strip_salts(str(hit.get("title") or mol))
    return EvidenceRecord(
        id=f"ev-CHEMBL-{mol}-{tid}", source_type=MECHANISM,
        citation=f"ChEMBL mechanism: {drug} ({mol}) on {hit.get('target_name') or tid}",
        url=f"https://www.ebi.ac.uk/chembl/explore/compound/{mol}",
        entities={"drugs": [drug], "targets": [str(hit.get("target_name") or tid)]},
        scope={"target": tid, "target_type": ttype.lower() + (" (via complex)" if via else ""),
               "action": str(hit.get("action") or ""), "max_phase": hit.get("max_phase")},
        excerpt=text[:300], excerpt_field="mechanism_of_action",
        stance="neutral", stance_basis="mechanism of action, not clinical evidence",
        status=f"max phase {hit.get('max_phase', '?')}",
        licence=LIC_CHEMBL, source_version=release,
        details={"via": via} if via else {})


# ------------------------------------------------------------- PubMed

_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(])")
_CONCL = re.compile(r"^(?:in conclusion|we conclude|these (?:results|findings|data)|our (?:results|findings|data)"
                    r"|conclusions?\b)", re.I)


def pick_sentence(parts: list[tuple[str, str]]) -> tuple[str, str]:
    """(sentence, field) from abstract parts [(label, text)]: the conclusion sentence, else the first."""
    for label, text in parts:
        if any(k in label.upper() for k in ("CONCLUSION", "INTERPRETATION")) and text.strip():
            return _SENT.split(text.strip())[0], "abstract conclusion"
    for label, text in parts:
        for sent in _SENT.split(text.strip()):
            if _CONCL.match(sent):
                return sent, "abstract conclusion"
    for _, text in parts:
        if text.strip():
            return _SENT.split(text.strip())[0], "abstract first sentence"
    return "", ""


def paper_record(pmid: str, summary: dict | None, xml: str = "") -> EvidenceRecord | None:
    """A PubMed paper from esummary data and an efetch abstract."""
    import xml.etree.ElementTree as ET
    pmid = re.sub(r"\D", "", str(pmid or ""))
    summary = summary or {}
    parts, ncts, revised, pubdate, title = [], set(), "", "", str(summary.get("title") or "")
    if xml:
        try:
            root = ET.fromstring(xml)
        except ET.ParseError:
            root = None
        art = None
        if root is not None:
            for a in root.iter("PubmedArticle"):
                if (a.findtext("MedlineCitation/PMID") or "").strip() == pmid:
                    art = a
                    break
        if art is not None:
            for node in art.iter("AbstractText"):
                t = " ".join("".join(node.itertext()).split())
                if t:
                    parts.append(((node.get("Label") or node.get("NlmCategory") or "").strip(), t))
            for acc in art.iter("AccessionNumber"):
                ncts.update(re.findall(r"NCT\d{8}", str(acc.text or "").upper()))
            dr = art.find("MedlineCitation/DateRevised")
            if dr is not None:
                revised = "-".join((dr.findtext(k) or "").strip().zfill(2 if k != "Year" else 4)
                                   for k in ("Year", "Month", "Day"))
            at = art.find("MedlineCitation/Article/ArticleTitle")
            if at is not None and not title:
                title = " ".join("".join(at.itertext()).split())
            if not pubdate:
                y = art.findtext("MedlineCitation/Article/Journal/JournalIssue/PubDate/Year") or ""
                pubdate = y
    if not pmid or (not parts and not title):
        return None
    full = " ".join(t for _, t in parts)
    ncts.update(re.findall(r"NCT\d{8}", full.upper()))
    sentence, fld = pick_sentence(parts)
    pubdate = str(summary.get("pubdate") or summary.get("epubdate") or pubdate or "")
    rec = EvidenceRecord(
        id=f"ev-PMID-{pmid}", source_type=PAPER,
        citation=f"PMID {pmid}: {title}" + (f" ({summary['source']})" if summary.get("source") else ""),
        url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
        version=pubdate, entities={"nct": sorted(ncts)},
        excerpt=sentence[:600], excerpt_field=fld, status="abstract found" if parts else "no abstract",
        licence=LIC_PUBMED, source_version=revised,
        same_study=[trial_id(n) for n in sorted(ncts)])
    if sentence and _AGAINST.search(sentence):
        rec.stance, rec.stance_basis = "against", "abstract sentence reports no benefit"
    else:
        rec.stance, rec.stance_basis = "unknown", "read the abstract sentence before using it"
    return rec


# ------------------------------------------------- linking, ranking, status

def link_same_study(records: dict) -> None:
    """A paper that names an NCT id is linked to that trial's record, in both directions."""
    for r in records.values():
        for other in list(r.same_study):
            o = records.get(other)
            if o is not None and r.id not in o.same_study:
                o.same_study = sorted(set(o.same_study) | {r.id})


def _rank(r: EvidenceRecord) -> int | None:
    """Lower is stronger. None: not ranked (mechanism rows are not evidence of effect)."""
    if r.source_type == APPROVAL:
        return 1
    if r.source_type == LABEL:
        return 2
    if r.source_type == TRIAL:
        return 3 if r.results_posted else 5
    if r.source_type == PAPER:
        return 4
    return None


def balance(records) -> dict:
    """The strongest supporting and the strongest opposing record.

    Order: approval, label, trial with posted results, paper, trial without results.
    Records with a scope flag do not count on either side. Either side may be None."""
    recs = list(records.values() if isinstance(records, dict) else records)
    out = {"for": None, "against": None}
    for side in ("for", "against"):
        ranked = [(_rank(r), r.id, r) for r in recs
                  if r.stance == ("for" if side == "for" else "against")
                  and _rank(r) is not None and not r.scope_flags]
        if ranked:
            out[side] = min(ranked, key=lambda x: x[:2])[2]
    return out


STATUS_WORDS = {
    "no_records": "No evidence record was found.",
    "no_posted_results": "Trials were found, but none has posted results.",
    "lookup_failed": "A lookup failed and nothing was found.",
    "evidence_against": "The evidence found points against.",
    "mixed": "There is evidence on both sides.",
    "benefit_with_blocker": "There is evidence of benefit, with a blocking problem.",
    "supported_evidence": "The evidence found supports the claim.",
}


def evidence_status(records, findings=(), errors=(), blocking: str = "") -> str:
    recs = list(records.values() if isinstance(records, dict) else records)
    if not recs and not findings:
        return "lookup_failed" if errors else "no_records"
    b = balance(recs)
    if b["for"] and b["against"]:
        return "mixed"
    if b["against"]:
        return "evidence_against"
    if blocking:
        return "benefit_with_blocker"
    trials = [r for r in recs if r.source_type == TRIAL]
    if trials and not any(r.results_posted for r in trials) and not b["for"]:
        return "no_posted_results"
    if b["for"]:
        return "supported_evidence"
    return "no_records"


def missing_items(records, notes=(), errors=()) -> list[str]:
    recs = list(records.values() if isinstance(records, dict) else records)
    out = [f"no posted results for {r.id[3:]}" for r in recs if r.source_type == TRIAL and not r.results_posted]
    out += [str(n) for n in notes]
    out += [f"lookup failed: {e}" for e in list(errors)[:3]]
    return out
