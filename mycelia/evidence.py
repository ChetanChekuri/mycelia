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

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "EvidenceRecord":
        known = {k: d[k] for k in cls.__dataclass_fields__ if k in d}
        return cls(**known)

    def line(self, width: int = 600) -> str:
        """The compact text a model sees: one record, cut to what matters."""
        bits = [f"[{self.id}] {self.citation}",
                f"status {self.status or '?'}; completed {'yes' if self.completed else 'no'}; "
                f"results posted {'yes' if self.results_posted else 'no'}"]
        if self.scope:
            bits.append("scope: " + ", ".join(f"{k} {v}" for k, v in self.scope.items() if v not in (None, "", [])))
        if self.entities.get("conditions"):
            bits.append("conditions: " + ", ".join(self.entities["conditions"][:4]))
        for e in self.endpoints[:2]:
            bits.append("primary endpoint: " + e.get("measure", "")
                        + (f" (p={e['p']})" if e.get("p") else ""))
        if self.excerpt:
            bits.append(f"{self.excerpt_field}: \"{self.excerpt}\"")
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
    return EvidenceRecord.from_dict(d)
