"""Question to research brief.

Before any research starts, the run says how it read the question. The brief
keeps the question word for word and fills a fixed set of fields. Each field
records where its value came from:

- "question": taken from the question's own words;
- "identifier": resolved from a database identifier;
- "assumption": not in the question, so the run assumed it and says so.

Common question shapes are read by code templates, which also write the
opening research questions, so a simple lookup needs no planner call. Only a
question no template recognises goes to the model planner, in one call that
returns the brief and the opening questions together. ``--brief off`` keeps
the old path: no brief, and the opening questions come from the seed call.
"""

from __future__ import annotations

import datetime as _dt
import re
from dataclasses import asdict, dataclass, field

BRIEF_VERSION = "brief-v1"

FIELDS = ("decision", "target", "drug", "disease", "population", "mechanism",
          "comparison", "region", "evidence_cutoff")
LABELS = {"decision": "Decision", "target": "Target", "drug": "Drug", "disease": "Disease",
          "population": "Population", "mechanism": "Mechanism", "comparison": "Comparison",
          "region": "Region", "evidence_cutoff": "Evidence up to"}
SOURCES = ("question", "identifier", "assumption")


@dataclass
class Brief:
    question: str
    path: str                                   # template:<name> | planner | planner-fallback
    version: str = BRIEF_VERSION
    values: dict = field(default_factory=dict)   # field -> text
    sources: dict = field(default_factory=dict)  # field -> question | identifier | assumption
    assumptions: list = field(default_factory=list)
    required_checks: list = field(default_factory=list)
    seeds: list = field(default_factory=list)    # opening research questions

    def set(self, name: str, value: str, source: str) -> None:
        if name not in FIELDS or not str(value or "").strip():
            return
        source = source if source in SOURCES else "assumption"
        self.values[name] = str(value).strip()
        self.sources[name] = source

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Brief":
        b = cls(question=str(d.get("question", "")), path=str(d.get("path", "")),
                version=str(d.get("version", BRIEF_VERSION)))
        for name, value in (d.get("values") or {}).items():
            b.set(name, value, (d.get("sources") or {}).get(name, "assumption"))
        b.assumptions = [str(x) for x in d.get("assumptions") or []]
        b.required_checks = [str(x) for x in d.get("required_checks") or []]
        b.seeds = [str(x) for x in d.get("seeds") or []]
        return b


# ----------------------------------------------------------------- templates

_SYMBOL = r"([A-Z][A-Z0-9-]{1,14})"
_TARGET_PATTERNS = (
    # Is IL23R a valid drug target for Crohn's disease?
    re.compile(r"^(?:is|would|could)\s+" + _SYMBOL + r"\s+(?:be\s+)?an?\s+(?:valid|validated|good|viable|promising|credible)?\s*"
               r"(?:drug\s+|therapeutic\s+)?target\s+(?:for|in)\s+(.+?)\s*[?.]?$", re.I),
    # IL23R is a valid drug target for Crohn's disease / IL23R as a target in X
    re.compile(r"^" + _SYMBOL + r"\s+(?:(?:is|as)\s+)?an?\s+(?:valid\s+|validated\s+|good\s+)?"
               r"(?:drug\s+|therapeutic\s+)?target\s+(?:for|in)\s+(.+?)\s*[?.]?$", re.I),
    # Is there (clinical) evidence that DPP4 is a valid drug target for type 2 diabetes?
    re.compile(r"^is\s+there\s+(?:\w+\s+)?evidence\s+that\s+" + _SYMBOL + r"\s+is\s+an?\s+(?:valid\s+|good\s+)?"
               r"(?:drug\s+|therapeutic\s+)?target\s+(?:for|in)\s+(.+?)\s*[?.]?$", re.I),
    # Should we target IL23R in Crohn's disease? / Could targeting IL23R treat Crohn's disease?
    re.compile(r"^(?:should\s+we|can\s+we|could\s+we)\s+target\s+" + _SYMBOL + r"\s+(?:for|in|to\s+treat)\s+(.+?)\s*[?.]?$", re.I),
    re.compile(r"^(?:would|could|does|can)\s+(?:targeting|inhibiting|blocking)\s+" + _SYMBOL
               + r"\s+(?:treat|help(?:\s+in)?|work\s+(?:for|in))\s+(.+?)\s*[?.]?$", re.I),
)

# Targets whose clinical evidence mostly comes through a ligand or a partner,
# so direct evidence on the named protein must be kept apart from pathway
# evidence. Values name the wider pathway members.
PATHWAY_PARTNERS = {
    "IL23R": "IL-23 (IL23A p19, IL12B p40) and IL12RB1",
    "IL23A": "the IL-23 receptor (IL23R, IL12RB1) and IL12B p40",
    "IL12B": "IL-12 and IL-23 and their receptors",
    "IL6R": "IL-6 (IL6) and gp130 (IL6ST)",
    "IL17A": "IL-17F and the IL-17 receptor (IL17RA)",
    "ITGB7": "integrin alpha-4/beta-7 and MAdCAM-1",
    "ITGA4": "integrins alpha-4/beta-1 and alpha-4/beta-7",
    "TNFSF15": "the TL1A receptor DR3 (TNFRSF25)",
    "TNFSF11": "RANK (TNFRSF11A)",
    "CALCA": "the CGRP receptor (CALCRL, RAMP1)",
}


def _clean_disease(text: str) -> str:
    text = " ".join(text.split()).strip().rstrip("?.!").strip()
    return re.sub(r"^(?:the\s+)?(?:treatment\s+of\s+|patients\s+with\s+)", "", text, flags=re.I)


def _match_target(question: str) -> tuple[str, str] | None:
    q = " ".join(question.split())
    for pat in _TARGET_PATTERNS:
        m = pat.search(q)
        if m and m.group(1).upper() == m.group(1):
            disease = _clean_disease(m.group(2))
            if disease:
                return m.group(1), disease
    return None


def _defaults(b: Brief, today: str) -> None:
    """Fill population, region and cutoff when the question left them out."""
    if "population" not in b.values:
        b.set("population", "people with the disease, any age, unless a source says otherwise", "assumption")
        b.assumptions.append("No population was named, so evidence in any patient group counts.")
    if "region" not in b.values:
        b.set("region", "any region; approvals from FDA or EMA count", "assumption")
        b.assumptions.append("No region was named, so an FDA or EMA approval counts.")
    if "evidence_cutoff" not in b.values:
        b.set("evidence_cutoff", today, "assumption")
        b.assumptions.append(f"Evidence published up to the run date ({today}) counts.")


def target_validity(question: str, today: str) -> Brief | None:
    hit = _match_target(question)
    if not hit:
        return None
    symbol, disease = hit
    b = Brief(question=question, path="template:target_validity")
    b.set("decision", f"Is {symbol} a valid drug target for {disease}: supported, not supported or unclear?", "question")
    b.set("target", symbol, "question")
    b.set("disease", disease, "question")
    b.set("mechanism", f"drugs acting on {symbol}, or on a complex that contains it", "assumption")
    b.set("comparison", "standard of care or placebo, as each trial defines it", "assumption")
    _defaults(b, today)
    b.assumptions.append(f"\"{symbol}\" is read as an HGNC gene symbol for a human protein.")
    b.required_checks = [
        f"Approved drugs acting on {symbol} for {disease} (ChEMBL mechanisms and indications)",
        f"Phase 2 and 3 trials of drugs on {symbol} in {disease}: outcome and whether results were posted",
        "Failed or stopped programmes, and why they stopped (efficacy, safety or business)",
        "Safety or regulatory problems that block an otherwise working drug",
    ]
    partners = PATHWAY_PARTNERS.get(symbol)
    if partners:
        b.required_checks.append(
            f"Keep direct evidence on {symbol} apart from evidence on its pathway ({partners}): "
            f"a drug on a pathway partner does not by itself validate {symbol}")
    b.seeds = [
        f"Which drugs act directly on {symbol}, and is any approved for {disease}?",
        f"What phase 2 and phase 3 trials have tested drugs acting on {symbol} in {disease}, and what were the results?",
        f"Have any {symbol}-directed programmes in {disease} failed or stopped, and why?",
        f"What human genetic or biomarker evidence links {symbol} to {disease}?",
        f"What safety problems have drugs acting on {symbol} shown?",
    ]
    if partners:
        b.seeds.append(f"Which clinical results in {disease} come from drugs on {symbol}'s pathway "
                       f"({partners}) rather than on {symbol} itself?")
    return b


_DRUG_PATTERNS = (
    # Does tanezumab work for osteoarthritis pain? / Is vedolizumab effective in ulcerative colitis?
    re.compile(r"^(?:does|did|do)\s+([a-z][a-z0-9-]{3,30}(?:mab|nib|tide|stat|sartan|parin|ciclib|lisib|zumab|ximab|umab|cept|ase|mide|vir|pril|olol|gliflozin|gliptin|glutide|tinib|rsen|siran|ran))\s+"
               r"(?:work|help)\s+(?:for|in|against)\s+(.+?)\s*[?.]?$", re.I),
    re.compile(r"^is\s+([a-z][a-z0-9-]{3,30})\s+(?:effective|efficacious|approved)\s+(?:for|in|against)\s+(.+?)\s*[?.]?$", re.I),
)


def drug_efficacy(question: str, today: str) -> Brief | None:
    q = " ".join(question.split())
    for pat in _DRUG_PATTERNS:
        m = pat.search(q)
        if not m:
            continue
        drug, disease = m.group(1).lower(), _clean_disease(m.group(2))
        if not disease:
            continue
        b = Brief(question=question, path="template:drug_efficacy")
        b.set("decision", f"Does {drug} work for {disease}: supported, not supported or unclear?", "question")
        b.set("drug", drug, "question")
        b.set("disease", disease, "question")
        b.set("comparison", "placebo or standard of care, as each trial defines it", "assumption")
        _defaults(b, today)
        b.required_checks = [
            f"Approval status of {drug} for {disease} (FDA or EMA)",
            f"Phase 3 trials of {drug} in {disease}: primary endpoint met or not",
            "Safety or regulatory problems that block an otherwise working drug",
        ]
        b.seeds = [
            f"Is {drug} approved for {disease} anywhere, and by which agency?",
            f"What did phase 3 trials of {drug} in {disease} show on their primary endpoints?",
            f"What target does {drug} act on, and how?",
            f"What safety problems have been reported for {drug}?",
        ]
        return b
    return None


TEMPLATES = (target_validity, drug_efficacy)


# ------------------------------------------------------------------- planner

PLANNER_SYSTEM = """\
You read a drug-discovery research question before any research starts. Keep
the question as asked; do not answer it. Fill each field only with what the
question says. If a field is not in the question, either leave it empty or
fill it and list it in "assumed". Reply with ONLY this JSON:
{"decision": "...", "target": "...", "drug": "...", "disease": "...",
 "population": "...", "mechanism": "...", "comparison": "...", "region": "...",
 "assumed": ["field names you filled that the question did not state"],
 "assumptions": ["each assumption in one sentence"],
 "required_checks": ["3 to 6 checks the answer must cover"],
 "questions": ["5 to 8 concrete, separately answerable research questions"]}"""


def from_planner(question: str, reply: dict | None, today: str) -> Brief:
    """Build a brief from the planner's JSON. A bad reply still gives a brief."""
    reply = reply if isinstance(reply, dict) else {}
    b = Brief(question=question, path="planner" if reply else "planner-fallback")
    assumed = {str(x).strip() for x in reply.get("assumed") or [] if isinstance(x, str)}
    words = " ".join(question.lower().split())
    for name in FIELDS:
        value = reply.get(name)
        if not isinstance(value, str) or not value.strip():
            continue
        # A value counts as read from the question only if its words appear there.
        in_question = name not in assumed and all(
            w in words for w in re.findall(r"[a-z0-9]{3,}", value.lower())[:6])
        b.set(name, value, "question" if in_question else "assumption")
    b.assumptions += [str(x) for x in reply.get("assumptions") or [] if isinstance(x, str) and x.strip()]
    b.required_checks = [str(x) for x in reply.get("required_checks") or [] if isinstance(x, str) and x.strip()][:6]
    b.seeds = [str(x).strip() for x in reply.get("questions") or [] if isinstance(x, str) and x.strip()][:8]
    if "decision" not in b.values:
        b.set("decision", question, "question")
    _defaults(b, today)
    return b


def read_question(question: str, today: str | None = None) -> Brief | None:
    """Try every code template. None means the planner must read it."""
    today = today or _dt.date.today().isoformat()
    for template in TEMPLATES:
        b = template(question, today)
        if b:
            return b
    return None


# ------------------------------------------------------------------ rendering

def brief_lines(d: dict | None) -> list[tuple[str, str, str]]:
    """(label, value, source) rows, in field order, for every view."""
    if not d:
        return []
    values, sources = d.get("values") or {}, d.get("sources") or {}
    return [(LABELS[n], str(values[n]), str(sources.get(n, "assumption")))
            for n in FIELDS if values.get(n)]


def brief_path_text(d: dict) -> str:
    path = str(d.get("path", ""))
    if path.startswith("template:"):
        return f"read by the {path.split(':', 1)[1].replace('_', ' ')} template (no planner call)"
    if path == "planner":
        return "read by the model planner"
    if path == "planner-fallback":
        return "the planner reply could not be read; fields not in the question are unknown"
    return path


def brief_markdown(d: dict | None) -> list[str]:
    if not d:
        return []
    out = ["## Research brief", "", f"> {d.get('question', '')}", "",
           f"_{brief_path_text(d)} · {d.get('version', '')}_", "",
           "| Field | Value | From |", "|---|---|---|"]
    out += [f"| {label} | {value.replace('|', '/')} | {src} |" for label, value, src in brief_lines(d)]
    out.append("")
    if d.get("assumptions"):
        out += ["**Assumptions**", ""] + [f"- {a}" for a in d["assumptions"]] + [""]
    if d.get("required_checks"):
        out += ["**Required checks**", ""] + [f"- {c}" for c in d["required_checks"]] + [""]
    return out
