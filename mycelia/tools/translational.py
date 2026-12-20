"""Translational evidence tools: human genetics, safety, systems and mechanisms.

The first registry covered target association, structures, bioactivity and
trial precedent. That is enough to form a hypothesis, not enough to kill one.
These adapters add the evidence a translational reviewer asks for next:

  * Is there human genetic support or Mendelian variation? (ClinVar, GWAS Catalog)
  * Where is the target expressed, and how broadly? (Human Protein Atlas)
  * What does the target sit next to in the cell? (STRING, Reactome)
  * What is the known mechanism and highest clinical phase? (ChEMBL mechanisms)
  * What do the approved label and post-market reports say? (openFDA)

Every endpoint is keyless and public. All functions fail through ToolResult, and
"no record" is returned as ``empty=True`` rather than an error or a finding.
"""

from __future__ import annotations

import re
import urllib.parse

from . import http
from .registry import ToolRegistry, ToolResult

CHEMBL = "https://www.ebi.ac.uk/chembl/api/data"
CLINVAR = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
CLINVAR_WEB = "https://www.ncbi.nlm.nih.gov/clinvar/"
GWAS = "https://www.ebi.ac.uk/gwas/rest/api/v2/associations"
GWAS_WEB = "https://www.ebi.ac.uk/gwas/search"
HPA_API = "https://www.proteinatlas.org/api/search_download.php"
STRING_API = "https://string-db.org/api/json/interaction_partners"
STRING_WEB = "https://string-db.org/cgi/network"
REACTOME = "https://reactome.org/ContentService/data/mapping/UniProt"
REACTOME_WEB = "https://reactome.org/content/query"
OPENFDA = "https://api.fda.gov/drug"
HPA_WEB = "https://www.proteinatlas.org"


def _openfda_get(path: str, params: dict) -> dict | None:
    """openFDA returns HTTP 404 with error.code=NOT_FOUND when nothing matches."""
    try:
        data = http.get_json(f"{OPENFDA}/{path}", params)
    except http.HttpError as exc:
        text = str(exc)
        if "404" in text and ("NOT_FOUND" in text or "No matches found" in text):
            return None
        raise
    return data if isinstance(data, dict) else None


def _quote_search(value: str) -> str:
    """Escape a value for an openFDA : "..." search phrase."""
    return str(value).replace("\\", "\\\\").replace('"', '\\"').strip()


def _openfda_search(field_pairs: list[tuple[str, str]], value: str) -> str:
    clause = " OR ".join(f'{field}:"{_quote_search(value)}"' for field in field_pairs)
    return f"({clause})" if len(field_pairs) > 1 else clause


def _indication_positions(text: str, needle: str) -> list[int]:
    """Find an indication phrase in label prose, tolerating possessives/punctuation.

    Label text says "Crohn's disease" or "Crohn’s disease" while a caller may
    pass "Crohn disease"; plain substring search missed those and reported NOT
    FOUND. Tokens are matched in order with optional possessive 's and any
    punctuation/whitespace between them.
    """
    tokens = re.findall(r"[A-Za-z0-9]+", str(needle or "").lower())
    if not tokens or not text:
        return []
    sep = r"(?:['’]s)?[^A-Za-z0-9]+"
    pattern = (r"(?<![A-Za-z0-9])" + sep.join(re.escape(t) for t in tokens)
               + r"(?:['’]s)?(?![A-Za-z0-9])")
    return [m.start() for m in re.finditer(pattern, text, flags=re.IGNORECASE)]


def _focus_excerpt(text: str, needle: str = "", *, before: int = 140, after: int = 900) -> str:
    """Bounded excerpt centred on `needle` when given, else the start of the text."""
    text = " ".join(str(text or "").split())
    if needle and str(needle).strip():
        candidates = _indication_positions(text, needle)
        if candidates:
            # Pick the match preceded by a numbered section heading when possible.
            pick = candidates[-1]
            for i in candidates:
                if re.search(r"(?:^|\s)\d+\.\s*\d*\s*$", text[max(0, i - 20):i]):
                    pick = i
                    break
            lo = max(0, pick - before)
            piece = text[lo: pick + after]
            return ("… " if lo > 0 else "") + http.trunc(piece, before + after + 2)
        return http.trunc(text, before + after)
    return http.trunc(text, before + after)


def _join(value, sep: str = ", ") -> str:
    if isinstance(value, list):
        return sep.join(str(x) for x in value if x not in (None, ""))
    return str(value or "")


def register(reg: ToolRegistry) -> None:
    # ================================================== mechanisms & phases

    @reg.add(
        "chembl_target_mechanisms",
        category="compound_activity",
        roles=("chem", "target", "clinical", "redteam"),
        description=(
            "Mechanism-of-action records from ChEMBL. Pass target_chembl_id (e.g. CHEMBL2835) "
            "to see which molecules act on a target, OR pass drug (e.g. 'upadacitinib') to "
            "link an approved drug to its specific molecular targets, actions and highest "
            "clinical phase. Use the drug lookup when an approved drug's label only names a "
            "kinase family and you need to verify the specific gene target."
        ),
        parameters={
            "type": "object",
            "properties": {
                "target_chembl_id": {"type": "string", "description": "e.g. CHEMBL2835"},
                "drug": {"type": "string", "description": "drug name, e.g. upadacitinib"},
                "limit": {"type": "integer", "default": 12, "minimum": 1, "maximum": 40},
            },
            "required": [],
        },
    )
    def chembl_target_mechanisms(target_chembl_id: str = "", drug: str = "",
                                 limit: int = 12) -> ToolResult:
        if drug.strip():
            dname = drug.strip()
            srch = http.get_json(
                f"{CHEMBL}/molecule/search",
                {"q": dname, "format": "json", "limit": 5},
            )
            mols = (srch or {}).get("molecules") or []
            exact = [m for m in mols if str(m.get("pref_name") or "").strip().lower() == dname.lower()]
            picks = (exact or mols)[:3]
            if not picks:
                return ToolResult(
                    ok=False,
                    error=f"ChEMBL knows no molecule named {dname!r}. Try a generic drug name.",
                )
            rows, seen, tried = [], set(), set()
            candidate_ids: list[str] = []
            for m in picks:
                for k in ("molecule_chembl_id", "parent_molecule_chembl_id"):
                    val = m.get(k)
                    if val and val not in candidate_ids:
                        candidate_ids.append(val)
            for mid in candidate_ids[:3]:
                # ChEMBL stores mechanisms on a salt/derivative record, so a
                # parent molecule id may need the parent_molecule_chembl_id filter.
                for key in ("molecule_chembl_id", "parent_molecule_chembl_id"):
                    if (key, mid) in tried:
                        continue
                    tried.add((key, mid))
                    mech_data = http.get_json(
                        f"{CHEMBL}/mechanism",
                        {key: mid, "format": "json", "limit": 100},
                    )
                    got = (mech_data or {}).get("mechanisms") or []
                    for mech in got:
                        mec_id = mech.get("mec_id") or id(mech)
                        if mec_id in seen:
                            continue
                        seen.add(mec_id)
                        rows.append({
                            "molecule": mech.get("molecule_chembl_id") or "",
                            "parent_molecule": mech.get("parent_molecule_chembl_id") or mid,
                            "target": mech.get("target_chembl_id") or "",
                            "mechanism": mech.get("mechanism_of_action") or "",
                            "action": mech.get("action_type") or "",
                            "max_phase": mech.get("max_phase"),
                            "disease_efficacy": bool(mech.get("disease_efficacy")),
                            "direct_interaction": bool(mech.get("direct_interaction")),
                        })
                    if got:
                        break  # this molecule id yielded mechanisms
                if rows:
                    break  # first matching molecule id was sufficient
            parent = next((m.get("molecule_chembl_id") for m in picks
                           if m.get("molecule_chembl_id")), "")
            source = (f"https://www.ebi.ac.uk/chembl/compound_report_card/{parent}/"
                      if parent else "https://www.ebi.ac.uk/chembl/")
            if not rows:
                return ToolResult(
                    ok=True, empty=True,
                    summary=f"ChEMBL found molecule(s) for {dname!r} but no mechanism-of-action records.",
                    data={"drug": dname, "molecules": [m.get("molecule_chembl_id") for m in picks],
                          "mechanisms": [], "total": 0},
                    source=source,
                )
            rows.sort(key=lambda r: (-(r["max_phase"] or 0), r["molecule"]))
            rows = rows[:limit]
            names = ", ".join(
                f"{m.get('pref_name') or 'unnamed'} ({m.get('molecule_chembl_id')})"
                for m in picks[:3]
            )
            listing = "\n".join(
                f"  {r['parent_molecule'] or r['molecule']}  phase {r['max_phase']}  "
                f"{r['action']}  target {r['target']} — {http.trunc(r['mechanism'], 120)}"
                for r in rows
            )
            return ToolResult(
                ok=True,
                summary=(
                    f"ChEMBL drug mechanism lookup for {dname!r} ({names}): {len(rows)} record(s).\n"
                    f"{listing}\n"
                    "  (ChEMBL mechanism/max_phase are registry annotations; verify the specific "
                    "gene target and indication before claiming target validity.)"
                ),
                data={"drug": dname, "molecules": [m.get("molecule_chembl_id") for m in picks],
                      "mechanisms": rows, "total": len(rows), "parent": parent},
                source=source,
            )
        tid = target_chembl_id.strip().upper()
        if not tid:
            return ToolResult(ok=False, error="give target_chembl_id or drug")
        if not re.fullmatch(r"CHEMBL\d+", tid):
            return ToolResult(
                ok=False,
                error=f"{tid!r} is not a ChEMBL target id. Run chembl_target_search first.",
            )
        data = http.get_json(
            f"{CHEMBL}/mechanism",
            {"target_chembl_id": tid, "format": "json", "limit": 200},
        )
        rows = []
        for m in (data or {}).get("mechanisms") or []:
            rows.append(
                {
                    "molecule": m.get("molecule_chembl_id") or "",
                    "parent_molecule": m.get("parent_molecule_chembl_id") or "",
                    "mechanism": m.get("mechanism_of_action") or "",
                    "action": m.get("action_type") or "",
                    "max_phase": m.get("max_phase"),
                    "disease_efficacy": bool(m.get("disease_efficacy")),
                    "direct_interaction": bool(m.get("direct_interaction")),
                }
            )
        total = ((data or {}).get("page_meta") or {}).get("total_count", len(rows))
        if not rows:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"ChEMBL lists no mechanism-of-action records for {tid}.",
                data={"mechanisms": [], "target": tid, "total": 0},
                source=f"https://www.ebi.ac.uk/chembl/target_report_card/{tid}/",
            )
        rows.sort(key=lambda r: (-(r["max_phase"] or 0), r["molecule"]))
        rows = rows[:limit]
        approved = sum(1 for r in rows if r.get("max_phase") == 4)
        listing = "\n".join(
            f"  {r['parent_molecule'] or r['molecule']}  phase {r['max_phase']}  "
            f"{r['action']}  {http.trunc(r['mechanism'], 100)}"
            for r in rows
        )
        return ToolResult(
            ok=True,
            summary=(
                f"{total} mechanism record(s) for {tid}; {approved} of the {len(rows)} shown "
                f"reached phase 4 (approved). Highest phase first:\n{listing}\n"
                "  (ChEMBL max_phase is a registry annotation, not proof of approval in a "
                "specific indication.)"
            ),
            data={
                "target": tid,
                "total": total,
                "mechanisms": rows,
                "phase4_shown": approved,
            },
            source=f"https://www.ebi.ac.uk/chembl/target_report_card/{tid}/",
        )

    # ========================================================= human genetics

    @reg.add(
        "clinvar_gene_variants",
        category="human_genetics",
        roles=("target", "literature", "redteam"),
        description=(
            "ClinVar germline variant records for a gene, optionally filtered by clinical "
            "significance. Useful for Mendelian support, loss-of-function tolerance and "
            "safety-by-genetics. Counts are records, not patients; classification is not "
            "medical advice and 'uncertain' variants are common."
        ),
        parameters={
            "type": "object",
            "properties": {
                "gene": {"type": "string", "description": "HGNC gene symbol, e.g. NOD2"},
                "significance": {
                    "type": "string",
                    "enum": ["pathogenic", "likely_pathogenic",
                             "pathogenic_or_likely_pathogenic", "any"],
                    "default": "pathogenic_or_likely_pathogenic",
                },
                "limit": {"type": "integer", "default": 8, "minimum": 1, "maximum": 20},
            },
            "required": ["gene"],
        },
    )
    def clinvar_gene_variants(
        gene: str, significance: str = "pathogenic_or_likely_pathogenic", limit: int = 8
    ) -> ToolResult:
        gene = gene.strip()
        term = f"{gene}[gene]"
        if significance == "pathogenic_or_likely_pathogenic":
            term += ' AND ("clinsig pathogenic"[Properties] OR "clinsig likely pathogenic"[Properties])'
        elif significance == "pathogenic":
            term += ' AND "clinsig pathogenic"[Properties]'
        elif significance == "likely_pathogenic":
            term += ' AND "clinsig likely pathogenic"[Properties]'
        elif significance == "any":
            term += ' AND "single_gene"[Properties]'

        srch = http.get_json(
            f"{CLINVAR}/esearch.fcgi",
            {"db": "clinvar", "term": term, "retmode": "json", "retmax": limit},
        )
        result = ((srch or {}).get("esearchresult") or {})
        uids = result.get("idlist") or []
        total = result.get("count", "0")
        source = (
            "https://www.ncbi.nlm.nih.gov/clinvar/?"
            + urllib.parse.urlencode({"term": term})
        )
        if not uids:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"ClinVar returned no {significance} variants for {gene!r} (total=0).",
                data={"gene": gene, "variants": [], "total": 0, "significance": significance},
                source=source,
            )
        summ = http.get_json(
            f"{CLINVAR}/esummary.fcgi",
            {"db": "clinvar", "id": ",".join(uids), "retmode": "json"},
        )
        res = (summ or {}).get("result") or {}
        rows = []
        for uid in uids:
            rec = res.get(uid) or {}
            if not isinstance(rec, dict) or not rec.get("uid"):
                continue
            germ = rec.get("germline_classification") or {}
            traits = [
                t.get("trait_name")
                for t in (germ.get("trait_set") or [])
                if isinstance(t, dict) and t.get("trait_name")
            ]
            genes = [
                g.get("symbol")
                for g in (rec.get("genes") or [])
                if isinstance(g, dict) and g.get("symbol")
            ]
            rows.append(
                {
                    "uid": str(uid),
                    "accession": rec.get("accession") or "",
                    "title": http.trunc(rec.get("title"), 180),
                    "genes": genes,
                    "classification": germ.get("description") or "not provided",
                    "review_status": germ.get("review_status") or "",
                    "traits": traits[:4],
                    "url": f"https://www.ncbi.nlm.nih.gov/clinvar/variation/{uid}/",
                }
            )
        if not rows:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"ClinVar listed {total} record(s) for {gene!r} but no summaries returned.",
                data={"gene": gene, "variants": [], "total": int(total or 0)},
                source=source,
            )
        listing = "\n".join(
            f"  {r['accession']}  {r['classification']}  {http.trunc(r['title'], 110)}\n"
            f"      review: {r['review_status'] or '—'}  trait: {', '.join(r['traits']) or '—'}"
            for r in rows
        )
        return ToolResult(
            ok=True,
            summary=(
                f"ClinVar: {total} {significance.replace('_', ' ')} record(s) for {gene}; "
                f"showing {len(rows)}:\n{listing}\n"
                "  (Record count, not patient count. Classification is not medical advice.)"
            ),
            data={
                "gene": gene,
                "significance": significance,
                "total": int(total or 0),
                "variants": rows,
            },
            source=source,
        )

    @reg.add(
        "gwas_catalog_associations",
        category="human_genetics",
        roles=("target", "literature", "redteam"),
        description=(
            "GWAS Catalog v2 literature-curated associations filtered by mapped gene and/or "
            "trait. Returns p-values, traits, effect alleles and PubMed IDs. An association "
            "is not causation and GWAS loci often span several genes; check whether the gene "
            "you care about is the likely causal one."
        ),
        parameters={
            "type": "object",
            "properties": {
                "gene": {"type": "string", "description": "mapped gene symbol, e.g. NOD2"},
                "trait": {"type": "string", "description": "trait / disease name, e.g. Crohn disease"},
                "limit": {"type": "integer", "default": 8, "minimum": 1, "maximum": 25},
            },
        },
    )
    def gwas_catalog_associations(gene: str = "", trait: str = "", limit: int = 8) -> ToolResult:
        gene, trait = gene.strip(), trait.strip()
        if not gene and not trait:
            return ToolResult(ok=False, error="give at least one of gene or trait")
        params: dict = {"page": 0, "size": 25}
        if gene:
            params["mapped_gene"] = gene
        if trait:
            params["efo_trait"] = trait
        data = http.get_json(GWAS, params)
        embedded = (data or {}).get("_embedded") or {}
        rows_raw = embedded.get("associations") or []
        page = (data or {}).get("page") or {}
        total = int(page.get("totalElements") or len(rows_raw))
        source = GWAS_WEB + "?" + urllib.parse.urlencode(
            {k: v for k, v in (("mapped_gene", gene), ("efo_trait", trait)) if v}
        )
        if not rows_raw:
            return ToolResult(
                ok=True,
                empty=True,
                summary=(
                    f"GWAS Catalog v2 returned no curated associations for "
                    f"{'gene=' + gene if gene else ''}{' ' if gene and trait else ''}"
                    f"{'trait=' + trait if trait else ''}."
                ),
                data={"associations": [], "total": 0, "query": {"gene": gene, "trait": trait}},
                source=source,
            )
        rows = []
        for a in rows_raw:
            traits = [
                t.get("efo_trait")
                for t in (a.get("efo_traits") or [])
                if isinstance(t, dict) and t.get("efo_trait")
            ] or [str(x) for x in (a.get("reported_trait") or [])]
            try:
                p = float(a.get("p_value")) if a.get("p_value") is not None else None
            except (TypeError, ValueError):
                p = None
            rows.append(
                {
                    "association_id": a.get("association_id"),
                    "p_value": p,
                    "traits": traits,
                    "mapped_genes": a.get("mapped_genes") or [],
                    "risk_allele": a.get("snp_effect_allele") or [],
                    "beta": a.get("beta") or a.get("or_value") or "",
                    "pubmed_id": str(a.get("pubmed_id") or ""),
                    "accession": a.get("accession_id") or "",
                    "url": (
                        f"https://www.ebi.ac.uk/gwas/rest/api/v2/associations/"
                        f"{a.get('association_id')}"
                        if a.get("association_id") is not None else source
                    ),
                }
            )
        rows.sort(key=lambda r: (r["p_value"] is None, r["p_value"] if r["p_value"] is not None else 1e9))
        rows = rows[:limit]
        listing = "\n".join(
            f"  p={('%.2e' % r['p_value']) if r['p_value'] is not None else 'NR'}  "
            f"{', '.join(r['traits']) or '—'}  [{', '.join(r['risk_allele']) or '—'}]  "
            f"gene(s): {', '.join(r['mapped_genes']) or '—'}  PMID {r['pubmed_id'] or '—'}"
            for r in rows
        )
        qualifier = (f" (highest-significance {len(rows)} of the first 25 associations "
                     "returned by GWAS Catalog v2, sorted locally by p-value)") if total > 25 else ""
        return ToolResult(
            ok=True,
            summary=(
                f"GWAS Catalog v2: {total} curated association(s) for "
                f"{'gene ' + gene if gene else ''}{' / ' if gene and trait else ''}"
                f"{'trait ' + trait if trait else ''}; showing {len(rows)}{qualifier}:\n{listing}"
            ),
            data={
                "total": total,
                "associations": rows,
                "query": {"gene": gene, "trait": trait},
            },
            source=source,
        )

    # ================================================= expression & systems

    @reg.add(
        "human_protein_atlas",
        category="target_intelligence",
        roles=("target", "redteam"),
        description=(
            "Human Protein Atlas summary for a gene: Ensembl id, RNA tissue specificity, "
            "tissue-enriched nTPM values and subcellular location. Broad, low-specificity "
            "expression is a safety-by-expression flag for systemic inhibition, not proof "
            "of toxicity."
        ),
        parameters={
            "type": "object",
            "properties": {
                "gene": {"type": "string", "description": "gene symbol, e.g. JAK1"}
            },
            "required": ["gene"],
        },
    )
    def human_protein_atlas(gene: str) -> ToolResult:
        gene = gene.strip()
        data = http.get_json(
            HPA_API,
            {
                "search": gene,
                "format": "json",
                "columns": "g,gs,eg,rnatsm,rnats,scml,scal",
                "compress": "no",
            },
        )
        rows = data if isinstance(data, list) else []
        exact = [r for r in rows if str(r.get("Gene", "")).upper() == gene.upper()]
        pick = (exact or [None])[0]
        if not pick:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"Human Protein Atlas returned no exact gene match for {gene!r}.",
                data={"gene": gene, "matches": len(rows)},
                source=f"{HPA_WEB}/{'%s' % urllib.parse.quote(gene)}",
            )
        ensembl = pick.get("Ensembl") or ""
        source = (
            f"https://www.proteinatlas.org/{ensembl}-{pick.get('Gene')}"
            if ensembl else f"https://www.proteinatlas.org/search/{pick.get('Gene')}"
        )
        ntpms = pick.get("RNA tissue specific nTPM") or {}
        if not isinstance(ntpms, dict):
            ntpms = {}
        out = {
            "gene": pick.get("Gene") or gene,
            "synonyms": pick.get("Gene synonym") or [],
            "ensembl": ensembl,
            "rna_tissue_specificity": pick.get("RNA tissue specificity") or "",
            "tissue_ntpm": ntpms,
            "subcellular_main": pick.get("Subcellular main location") or [],
            "subcellular_additional": pick.get("Subcellular additional location") or [],
        }
        ntpm_text = ", ".join(f"{k} {v}" for k, v in list(ntpms.items())[:6]) or "no tissue-enriched nTPM returned"
        return ToolResult(
            ok=True,
            summary=(
                f"{out['gene']} ({ensembl or '—'}) — Human Protein Atlas\n"
                f"  RNA tissue specificity: {out['rna_tissue_specificity'] or '—'}\n"
                f"  tissue-enriched nTPM: {ntpm_text}\n"
                f"  subcellular: {', '.join(out['subcellular_main'] + out['subcellular_additional']) or '—'}\n"
                "  (Expression pattern is a hypothesis-generating safety clue, not a toxicity verdict.)"
            ),
            data=out,
            source=source,
        )

    @reg.add(
        "string_interactions",
        category="target_intelligence",
        roles=("target", "structure"),
        description=(
            "STRING functional and physical interaction partners for a human protein, with "
            "combined and per-channel scores (0-1). Use for pathway context, complex members "
            "and paralogue selectivity risks. Interaction confidence is evidence, not proof."
        ),
        parameters={
            "type": "object",
            "properties": {
                "gene": {"type": "string", "description": "gene symbol, e.g. JAK1"},
                "limit": {"type": "integer", "default": 10, "minimum": 1, "maximum": 20},
                "min_score": {
                    "type": "number",
                    "default": 700,
                    "minimum": 0,
                    "maximum": 1000,
                    "description": "STRING combined score cutoff (0-1000)",
                },
            },
            "required": ["gene"],
        },
    )
    def string_interactions(gene: str, limit: int = 10, min_score: float = 700) -> ToolResult:
        gene = gene.strip()
        data = http.get_json(
            STRING_API,
            {
                "identifiers": gene,
                "species": 9606,
                "required_score": int(min_score),
                "limit": max(limit * 2, 10),
            },
        )
        rows = data if isinstance(data, list) else []
        parsed = []
        for r in rows:
            if not isinstance(r, dict):
                continue
            partner = r.get("preferredName_B") or r.get("preferredName_A") or ""
            try:
                score = float(r.get("score") or 0.0)
            except (TypeError, ValueError):
                score = 0.0
            parsed.append(
                {
                    "partner": partner,
                    "score": round(score, 3),
                    "experiments": r.get("escore"),
                    "database": r.get("dscore"),
                    "textmining": r.get("tscore"),
                }
            )
        parsed = [r for r in parsed if r["partner"] and r["partner"].upper() != gene.upper()]
        parsed.sort(key=lambda r: -r["score"])
        parsed = parsed[:limit]
        source = STRING_WEB + "?" + urllib.parse.urlencode(
            {"identifiers": gene, "species": 9606}
        )
        if not parsed:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"STRING returned no interaction partners for {gene!r} above {min_score}/1000.",
                data={"gene": gene, "partners": [], "min_score": min_score},
                source=source,
            )
        listing = "\n".join(
            f"  {r['partner']:<10} score {r['score']:.3f}  "
            f"(exp {r['experiments']}, db {r['database']}, text {r['textmining']})"
            for r in parsed
        )
        return ToolResult(
            ok=True,
            summary=(
                f"STRING partners for {gene} (Homo sapiens, score >= {min_score}/1000):\n{listing}"
            ),
            data={"gene": gene, "min_score": min_score, "partners": parsed},
            source=source,
        )

    @reg.add(
        "reactome_pathways",
        category="target_intelligence",
        roles=("target",),
        description=(
            "Reactome pathways annotated to a UniProt accession. Gives mechanism context "
            "and pathway-level safety or selectivity hypotheses. Use uniprot_entry first if "
            "you only have a gene symbol."
        ),
        parameters={
            "type": "object",
            "properties": {
                "accession": {"type": "string", "description": "UniProt accession, e.g. P23458"},
                "limit": {"type": "integer", "default": 12, "minimum": 1, "maximum": 40},
            },
            "required": ["accession"],
        },
    )
    def reactome_pathways(accession: str, limit: int = 12) -> ToolResult:
        acc = accession.strip().upper()
        url = f"{REACTOME}/{acc}/pathways"
        try:
            data = http.get_json(url, retries=2, timeout=30)
        except http.HttpError as exc:
            if "404" in str(exc):
                data = []
            else:
                raise
        rows = []
        seen = set()
        for p in data if isinstance(data, list) else []:
            if not isinstance(p, dict):
                continue
            stid = p.get("stId") or ""
            if not stid or stid in seen:
                continue
            seen.add(stid)
            rows.append(
                {
                    "stId": stid,
                    "name": p.get("displayName") or (p.get("name") or [""])[0],
                    "species": p.get("speciesName") or "",
                    "top_level": bool(p.get("isTopLevel")),
                    "url": f"https://reactome.org/content/detail/{stid}",
                }
            )
        rows.sort(key=lambda r: (not r["top_level"], r["name"]))
        rows = rows[:limit]
        source = REACTOME_WEB + "?" + urllib.parse.urlencode({"q": acc})
        if not rows:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"Reactome returned no pathway mapping for UniProt {acc}.",
                data={"accession": acc, "pathways": []},
                source=source,
            )
        listing = "\n".join(
            f"  {r['stId']:<14} {http.trunc(r['name'], 95)}"
            f"{'  [top-level]' if r['top_level'] else ''}"
            for r in rows
        )
        return ToolResult(
            ok=True,
            summary=f"{len(seen)} Reactome pathway(s) mapped to {acc}; showing {len(rows)}:\n{listing}",
            data={"accession": acc, "total": len(seen), "pathways": rows},
            source=source,
        )

    # ==================================================== FDA label & safety

    @reg.add(
        "openfda_label",
        category="safety_regulatory",
        roles=("clinical", "chem", "redteam"),
        description=(
            "Current FDA drug label sections via openFDA: boxed warning (if any), approved "
            "indications and key warnings. Use first for a safety/regulatory check and to "
            "verify whether a drug is approved in a specific indication. Label text is long; "
            "this tool returns bounded excerpts."
        ),
        parameters={
            "type": "object",
            "properties": {
                "drug": {
                    "type": "string",
                    "description": "generic or brand name, e.g. upadacitinib or Rinvoq",
                },
                "indication": {
                    "type": "string",
                    "default": "",
                    "description": "optional disease/indication to focus the label excerpt, e.g. Crohn disease",
                },
                "limit": {"type": "integer", "default": 1, "minimum": 1, "maximum": 3},
            },
            "required": ["drug"],
        },
    )
    def openfda_label(drug: str, indication: str = "", limit: int = 1) -> ToolResult:
        drug = drug.strip()
        needle = indication.strip()
        search = _openfda_search(
            ["openfda.generic_name", "openfda.brand_name", "openfda.substance_name"], drug
        )
        # One generic name can have several labels (e.g. ruxolitinib: topical
        # OPZELURA and oral JAKAFI). Fetch enough to find the one whose
        # indications match the question instead of judging by newest only.
        fetch_limit = max(limit, 10) if needle else limit
        data = _openfda_get("label.json", {"search": search, "limit": fetch_limit})
        results = (data or {}).get("results") or []
        if not results:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"openFDA drug labels returned no match for {drug!r}.",
                data={"drug": drug, "labels": []},
                source="https://open.fda.gov/apis/drug/label/",
            )
        rows = []
        for r in results:
            of = r.get("openfda") or {}
            full_ind = _join(r.get("indications_and_usage"), " ")
            matched = bool(needle and _indication_positions(full_ind, needle))
            rows.append(
                {
                    "brand_name": _join(of.get("brand_name")),
                    "generic_name": _join(of.get("generic_name")),
                    "manufacturer": _join(of.get("manufacturer_name")),
                    "application_number": _join(of.get("application_number")),
                    "effective_time": r.get("effective_time") or "",
                    "set_id": _join(of.get("spl_set_id")) or r.get("set_id") or "",
                    "has_boxed_warning": bool(r.get("boxed_warning")),
                    "boxed_warning": http.trunc(_join(r.get("boxed_warning"), " "), 950),
                    "indications_and_usage": _focus_excerpt(full_ind, needle) if needle else http.trunc(full_ind, 1100),
                    "indications_total_chars": len(full_ind),
                    "indication_searched": needle,
                    "indication_matched": matched if needle else None,
                    "mechanism_of_action": http.trunc(_join(r.get("mechanism_of_action"), " "), 600),
                    "warnings_and_cautions": http.trunc(
                        _join(r.get("warnings_and_cautions"), " "), 450
                    ),
                    "contraindications": http.trunc(_join(r.get("contraindications"), " "), 280),
                }
            )
        if needle:
            # Stable preference for the label that actually mentions the
            # requested indication; unmatched labels remain available when
            # no result matches (so the answer can still say NOT FOUND).
            rows.sort(key=lambda r: 0 if r["indication_matched"] else 1)
        rows = rows[:limit]
        first = rows[0]
        source = (
            f"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid={first['set_id']}"
            if first["set_id"] else "https://open.fda.gov/apis/drug/label/"
        )
        listing = []
        for r in rows:
            focus = ""
            if r["indication_searched"]:
                focus = (" — MATCHED in indications" if r["indication_matched"]
                         else " — NOT FOUND in indications")
            listing.append(
                f"  {r['brand_name'] or '—'} ({r['generic_name'] or '—'}) · "
                f"{r['manufacturer'] or '—'} · effective {r['effective_time'][:8] or '—'}\n"
                f"    boxed warning: {'YES — ' + http.trunc(r['boxed_warning'], 300) if r['has_boxed_warning'] else 'none'}\n"
                f"    mechanism: {http.trunc(r['mechanism_of_action'], 320) or 'not available in this label excerpt'}\n"
                f"    indications{focus}: {http.trunc(r['indications_and_usage'], 520)}"
            )
        return ToolResult(
            ok=True,
            summary=f"openFDA label match for {drug!r} ({len(rows)}):\n" + "\n".join(listing),
            data={"drug": drug, "indication": indication, "labels": rows},
            source=source,
        )

    @reg.add(
        "openfda_adverse_events",
        category="safety_regulatory",
        roles=("clinical", "redteam"),
        description=(
            "FDA Adverse Event Reporting System (FAERS) summary via openFDA: total reports "
            "mentioning a drug (in any role) and the most frequently reported reaction "
            "terms. Spontaneous reports are confounded by publicity, indication and "
            "duplicates; counts are NOT incidence and cannot establish causation. Use as a "
            "signal to investigate, never as proof of harm."
        ),
        parameters={
            "type": "object",
            "properties": {
                "drug": {"type": "string", "description": "generic or brand name"},
                "serious_only": {
                    "type": "boolean",
                    "default": False,
                    "description": "restrict to reports flagged serious",
                },
                "limit": {"type": "integer", "default": 10, "minimum": 1, "maximum": 20},
            },
            "required": ["drug"],
        },
    )
    def openfda_adverse_events(drug: str, serious_only: bool = False, limit: int = 10) -> ToolResult:
        drug = drug.strip()
        base = _openfda_search(
            ["patient.drug.openfda.generic_name", "patient.drug.openfda.brand_name",
             "patient.drug.openfda.substance_name"], drug
        )
        if serious_only:
            base = f"{base} AND serious:1"
        count_data = _openfda_get(
            "event.json",
            {"search": base, "count": "patient.reaction.reactionmeddrapt.exact"},
        )
        meta_data = _openfda_get("event.json", {"search": base, "limit": 1})
        terms = []
        if count_data:
            terms = [
                {"term": str(x.get("term") or ""), "reports": int(x.get("count") or 0)}
                for x in count_data.get("results") or []
                if isinstance(x, dict) and x.get("term")
            ]
        terms = sorted(terms, key=lambda x: -x["reports"])[:limit]
        total = (((meta_data or {}).get("meta") or {}).get("results") or {}).get("total")
        source = "https://api.fda.gov/drug/event.json?" + urllib.parse.urlencode(
            {"search": base, "count": "patient.reaction.reactionmeddrapt.exact"}
        )
        if not terms and not total:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"openFDA FAERS returned no reports matching {drug!r}.",
                data={"drug": drug, "reports": 0, "terms": [], "serious_only": serious_only},
                source=source,
            )
        listing = "\n".join(f"  {t['term']}: {t['reports']:,}" for t in terms)
        total_text = f"{int(total):,}" if total is not None else "unknown"
        return ToolResult(
            ok=True,
            summary=(
                f"FAERS (openFDA): {total_text} report(s) mention {drug!r}"
                f"{' (serious only)' if serious_only else ''}. Top reported reaction terms "
                f"(a report can list several terms):\n{listing}\n"
                "  (Spontaneous reports: counts are not incidence, lack a denominator, and "
                "do not establish causation. Treat as a safety signal only.)"
            ),
            data={
                "drug": drug,
                "serious_only": serious_only,
                "reports_total": int(total) if total is not None else None,
                "top_reactions": terms,
                "caveat": "FAERS counts are not incidence and do not establish causation.",
            },
            source=source,
        )

    @reg.add(
        "openfda_drug_approvals",
        category="safety_regulatory",
        roles=("clinical", "chem", "redteam"),
        description=(
            "FDA Drugs@FDA application records via openFDA: application number, sponsor, "
            "products and submission status/history. Use to check whether a specific drug "
            "has an FDA approval and when; it does not by itself establish the approved "
            "indication (use openfda_label for that)."
        ),
        parameters={
            "type": "object",
            "properties": {
                "drug": {"type": "string", "description": "generic or brand name"},
                "limit": {"type": "integer", "default": 5, "minimum": 1, "maximum": 10},
            },
            "required": ["drug"],
        },
    )
    def openfda_drug_approvals(drug: str, limit: int = 5) -> ToolResult:
        drug = drug.strip()
        rows = []
        for field in ("products.active_ingredients.name", "products.brand_name"):
            search = _openfda_search([field], drug)
            data = _openfda_get("drugsfda.json", {"search": search, "limit": limit})
            results = (data or {}).get("results") or []
            if results:
                rows = results
                break
        if not rows:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"openFDA Drugs@FDA returned no application for {drug!r}.",
                data={"drug": drug, "applications": []},
                source="https://open.fda.gov/apis/drug/drugsfda/",
            )
        apps = []
        for r in rows[:limit]:
            submissions = r.get("submissions") or []
            approved = [
                s for s in submissions
                if str(s.get("submission_status", "")).upper() == "AP"
            ]
            approved.sort(key=lambda s: str(s.get("submission_status_date", "")), reverse=True)
            latest = approved[0] if approved else {}
            products = []
            for p in (r.get("products") or [])[:6]:
                products.append(
                    {
                        "brand_name": p.get("brand_name") or "",
                        "active_ingredients": _join(
                            [
                                (a.get("name") or "") + (
                                    f" {a.get('strength')}" if a.get("strength") else ""
                                )
                                for a in (p.get("active_ingredients") or [])
                                if isinstance(a, dict)
                            ],
                            "; ",
                        ),
                        "dosage_form": p.get("dosage_form") or "",
                        "route": p.get("route") or "",
                        "marketing_status": p.get("marketing_status") or "",
                    }
                )
            app_no = r.get("application_number") or ""
            digits = re.sub(r"\D", "", app_no)
            apps.append(
                {
                    "application_number": app_no,
                    "sponsor": r.get("sponsor_name") or "",
                    "products": products,
                    "latest_approval_date": latest.get("submission_status_date") or "",
                    "latest_approval_type": latest.get("submission_type") or "",
                    "approval_count": len(approved),
                    "url": (
                        "https://www.accessdata.fda.gov/scripts/cder/daf/index.cfm"
                        f"?event=overview.process&ApplNo={digits}"
                        if digits else "https://open.fda.gov/apis/drug/drugsfda/"
                    ),
                }
            )
        first = apps[0]
        listing = "\n".join(
            f"  {a['application_number']}  {a['sponsor']}  approvals: {a['approval_count']}  "
            f"latest: {a['latest_approval_date'][:4] or '—'}\n"
            f"      {http.trunc('; '.join(p['brand_name'] + ' (' + p['active_ingredients'] + ')' for p in a['products']), 200)}"
            for a in apps
        )
        return ToolResult(
            ok=True,
            summary=f"Drugs@FDA applications matching {drug!r}:\n{listing}",
            data={"drug": drug, "applications": apps},
            source=first["url"],
        )
