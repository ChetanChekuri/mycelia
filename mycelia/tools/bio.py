"""Evidence, target, structure and clinical tools.

Every endpoint here is a free public API requiring no key, and each was
reachable on 2026-12-10. All field names used in the Open Targets GraphQL
queries were validated against the live schema rather than guessed.
"""

from __future__ import annotations

import re

import xml.etree.ElementTree as ET

from . import http
from .registry import ToolRegistry, ToolResult

OT = "https://api.platform.opentargets.org/api/v4/graphql"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
UNIPROT = "https://rest.uniprot.org/uniprotkb"
RCSB_DATA = "https://data.rcsb.org/rest/v1/core/entry"
RCSB_SEARCH = "https://search.rcsb.org/rcsbsearch/v2/query"
AF = "https://alphafold.ebi.ac.uk/api/prediction"
CTGOV = "https://clinicaltrials.gov/api/v2/studies"
BIORXIV = "https://api.biorxiv.org/details"
OPENFDA = "https://api.fda.gov/drug"


def search_url(base: str, **params: str) -> str:
    """A link that reruns this exact search on the public site."""
    from urllib.parse import urlencode
    q = {k: v for k, v in params.items() if v}
    return f"{base}?{urlencode(q)}" if q else base


# Sections that say what a study found, kept first when an abstract is cut.
_FINDINGS = ("RESULT", "CONCLUSION", "FINDING", "INTERPRETATION", "OUTCOME")


def parse_abstracts(xml: str, limit: int = 600) -> dict[str, str]:
    """PMID -> abstract text from an efetch PubmedArticleSet. Never raises."""
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        return {}
    out: dict[str, str] = {}
    for art in root.iter("PubmedArticle"):
        pmid = (art.findtext("MedlineCitation/PMID") or "").strip()
        parts = []
        for node in art.iter("AbstractText"):
            text = " ".join("".join(node.itertext()).split())
            if not text:
                continue
            label = (node.get("Label") or node.get("NlmCategory") or "").strip()
            parts.append((label, text))
        if not pmid or not parts:
            continue
        if sum(len(t) for _, t in parts) > limit and any(
                any(k in lab.upper() for k in _FINDINGS) for lab, _ in parts):
            # Long structured abstract: results and conclusions matter most.
            parts.sort(key=lambda p: not any(k in p[0].upper() for k in _FINDINGS))
        out[pmid] = http.trunc(" ".join(f"{lab}: {t}" if lab else t for lab, t in parts), limit)
    return out


def register(reg: ToolRegistry) -> None:
    # ===================================================== 1. evidence

    @reg.add(
        "pubmed_search",
        category="evidence_retrieval",
        roles=("literature", "target", "clinical", "redteam"),
        description=(
            "Search PubMed for peer-reviewed papers. Returns titles, journals, years, "
            "PMIDs and, for the top 5, the abstract (results first). Use for established biology; use biorxiv_lookup for preprints. "
            "Supports PubMed query syntax, e.g. 'LRRK2 AND inhibitor AND 2024:2026[dp]'."
        ),
        parameters={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "PubMed query string"},
                "limit": {"type": "integer", "default": 8, "minimum": 1, "maximum": 25},
            },
            "required": ["query"],
        },
    )
    def pubmed_search(query: str, limit: int = 8) -> ToolResult:
        srch = http.get_json(
            f"{EUTILS}/esearch.fcgi",
            {"db": "pubmed", "term": query, "retmode": "json", "retmax": limit},
        )
        uids = (((srch or {}).get("esearchresult") or {}).get("idlist")) or []
        total = ((srch or {}).get("esearchresult") or {}).get("count", "0")
        if not uids:
            return ToolResult(
                ok=True,
                empty=True,
                summary=f"no PubMed hits for {query!r} (total={total})",
                data={"hits": [], "total": 0},
                source=search_url("https://pubmed.ncbi.nlm.nih.gov/", term=query),
            )
        summ = http.get_json(
            f"{EUTILS}/esummary.fcgi",
            {"db": "pubmed", "id": ",".join(uids), "retmode": "json"},
        )
        res = (summ or {}).get("result") or {}
        hits = []
        for uid in uids:
            rec = res.get(uid) or {}
            hits.append(
                {
                    "pmid": uid,
                    "title": http.trunc(rec.get("title"), 220),
                    "journal": rec.get("source", ""),
                    "date": rec.get("pubdate", ""),
                    "url": f"https://pubmed.ncbi.nlm.nih.gov/{uid}/",
                }
            )
        # Titles alone say a study exists, not what it found. Fetch abstracts
        # for the top hits; a failure here must not lose the search.
        top = uids[:5]
        try:
            abstracts = parse_abstracts(http.get_text(
                f"{EUTILS}/efetch.fcgi",
                {"db": "pubmed", "id": ",".join(top), "rettype": "abstract", "retmode": "xml"},
            ))
        except Exception:
            abstracts = {}
        for h in hits:
            if h["pmid"] in abstracts:
                h["abstract"] = abstracts[h["pmid"]]
        lines = [f"{h['date']} · {h['journal']} · {h['title']} (PMID {h['pmid']})"
                 + (f"\n     {h['abstract']}" if h.get("abstract") else "") for h in hits]
        return ToolResult(
            ok=True,
            summary=f"{total} total PubMed hits for {query!r}; top {len(hits)}:\n"
            + "\n".join(f"  {i+1}. {l}" for i, l in enumerate(lines)),
            data={"hits": hits, "total": int(total or 0), "query": query},
            source=search_url("https://pubmed.ncbi.nlm.nih.gov/", term=query),
        )

    @reg.add(
        "europepmc_abstracts",
        category="evidence_retrieval",
        roles=("literature", "clinical", "redteam"),
        description=(
            "Full abstracts from Europe PMC (includes preprints and PMC full text "
            "flags). Use when you need the actual abstract text, not just titles. "
            "Defaults to sorting by citation count so landmark trials/reviews surface "
            "ahead of recent low-signal papers. For trial conclusions use field syntax: "
            "TITLE_ABS:<drug> AND TITLE_ABS:<disease> (or a specific trial name). This "
            "service is intermittently unavailable; fall back to pubmed_search."
        ),
        parameters={
            "type": "object",
            "properties": {
                "query": {"type": "string",
                          "description": "Europe PMC query, e.g. 'TITLE_ABS:bevacizumab AND TITLE_ABS:glioblastoma'"},
                "limit": {"type": "integer", "default": 5, "minimum": 1, "maximum": 15},
                "sort": {
                    "type": "string",
                    "enum": ["cited", "recent"],
                    "default": "cited",
                    "description": "cited (default): highest citation count first; recent: newest first",
                },
            },
            "required": ["query"],
        },
    )
    def europepmc_abstracts(query: str, limit: int = 5, sort: str = "cited") -> ToolResult:
        sort_param = "P_PDATE_D desc" if str(sort).lower() == "recent" else "CITED desc"
        data = http.get_json(
            EPMC,
            {
                "query": query,
                "format": "json",
                "pageSize": limit,
                "resultType": "core",
                # Without an explicit sort Europe PMC's default order can put
                # brand-new low-signal papers ahead of the landmark trial. Citation
                # order surfaces the trial publications that answer the question.
                "sort": sort_param,
            },
            # Deliberately short. This endpoint is frequently unreachable
            # (503s, and TLS handshake timeouts observed on 2026-12-10), and a
            # perpetual loop must not spend a minute per worker discovering
            # that. Fail fast; the worker is told to fall back to PubMed.
            retries=1,
            timeout=12,
        )

        def compact_abstract(text: object, max_chars: int = 620) -> str:
            """Keep the beginning and the conclusion so a word limit never cuts
            off the result sentence (the part that matters for evidence)."""
            import html as _html
            import re as _re
            clean = _re.sub(r"<[^>]+>", " ", str(text or ""))
            clean = " ".join(_html.unescape(clean).split())
            if len(clean) <= max_chars:
                return clean
            head = 230
            tail = max_chars - head - 5
            return clean[:head].rstrip() + " … " + clean[-tail:].lstrip()

        rows = (((data or {}).get("resultList") or {}).get("result")) or []
        hits = []
        for r in rows:
            hits.append(
                {
                    "id": r.get("id"),
                    "doi": r.get("doi", ""),
                    "title": http.trunc(r.get("title"), 200),
                    "year": r.get("pubYear", ""),
                    "journal": r.get("journalTitle", "") or r.get("bookOrReportDetails", ""),
                    "abstract": compact_abstract(r.get("abstractText")),
                    "cited_by": r.get("citedByCount"),
                    "open_access": r.get("isOpenAccess", "N"),
                    "pmid": r.get("pmid", ""),
                    "url": (f"https://europepmc.org/article/{r.get('source')}/{r.get('id')}"
                            if r.get("source") and r.get("id") else ""),
                }
            )
        body = "\n\n".join(
            f"[{h['year']}] {h['title']}\n"
            f"  {http.trunc(h['journal'], 45)} · PMID {h['pmid'] or '—'} · cited {h['cited_by'] or 0}\n"
            f"  {h['abstract'] or '(no abstract)'}"
            for h in hits
        )
        return ToolResult(
            ok=True,
            empty=not hits,
            summary=f"{len(hits)} Europe PMC records for {query!r} (sorted by {sort}):\n\n{body}",
            data={"hits": hits},
            source=search_url("https://europepmc.org/search", query=query),
        )

    @reg.add(
        "biorxiv_lookup",
        category="evidence_retrieval",
        roles=("literature",),
        description=(
            "Fetch a bioRxiv or medRxiv preprint by DOI. NOTE: the bioRxiv API has no "
            "keyword search, so you must already have a DOI (get one from "
            "europepmc_abstracts, which indexes preprints). Preprints are NOT "
            "peer reviewed."
        ),
        parameters={
            "type": "object",
            "properties": {
                "doi": {"type": "string", "description": "e.g. 10.1101/2024.01.01.573814"},
                "server": {
                    "type": "string",
                    "enum": ["biorxiv", "medrxiv"],
                    "default": "biorxiv",
                },
            },
            "required": ["doi"],
        },
    )
    def biorxiv_lookup(doi: str, server: str = "biorxiv") -> ToolResult:
        data = http.get_json(f"{BIORXIV}/{server}/{doi.strip()}")
        coll = (data or {}).get("collection") or []
        if not coll:
            msg = ((data or {}).get("messages") or [{}])[0].get("status", "not found")
            return ToolResult(ok=False, error=f"no {server} record for DOI {doi!r}: {msg}")
        rec = coll[-1]
        return ToolResult(
            ok=True,
            summary=(
                f"{rec.get('title')}\n"
                f"  authors: {http.trunc(rec.get('authors'), 160)}\n"
                f"  date: {rec.get('date')}  version: {rec.get('version')}  "
                f"category: {rec.get('category')}\n"
                f"  PREPRINT — not peer reviewed\n"
                f"  abstract: {http.trunc(rec.get('abstract'), 700)}"
            ),
            data={"record": rec, "peer_reviewed": False},
            source=f"https://doi.org/{doi}",
        )

    # =============================================== 2. target intelligence

    def _ot(query: str, variables: dict | None = None) -> dict:
        payload: dict = {"query": query}
        if variables:
            payload["variables"] = variables
        data = http.post_json(OT, payload)
        if isinstance(data, dict) and data.get("errors"):
            raise http.HttpError(f"Open Targets GraphQL error: {data['errors'][:1]}")
        return (data or {}).get("data") or {}

    @reg.add(
        "opentargets_disease_targets",
        category="target_intelligence",
        roles=("target", "literature"),
        description=(
            "THE target-identification tool. Given a disease name, returns the "
            "highest-evidence protein targets with Open Targets association scores "
            "(0-1, aggregated across genetics, expression, pathways, literature and "
            "known drugs). Start target discovery here, not in the literature."
        ),
        parameters={
            "type": "object",
            "properties": {
                "disease": {"type": "string", "description": "disease name, e.g. 'Crohn disease'"},
                "limit": {"type": "integer", "default": 12, "minimum": 1, "maximum": 40},
            },
            "required": ["disease"],
        },
    )
    def opentargets_disease_targets(disease: str, limit: int = 12) -> ToolResult:
        found = _ot(
            '{ search(queryString: "%s", entityNames: ["disease"]) { hits { id name } } }'
            % disease.replace('"', '\\"')
        )
        hits = (((found.get("search") or {}).get("hits")) or [])
        if not hits:
            return ToolResult(ok=False, error=f"Open Targets knows no disease named {disease!r}")
        efo, name = hits[0]["id"], hits[0]["name"]

        d = _ot(
            """{ disease(efoId: "%s") { id name
                 associatedTargets(page: {index: 0, size: %d}) {
                   count rows { score target { id approvedSymbol approvedName } } } } }"""
            % (efo, limit)
        )
        dis = d.get("disease") or {}
        at = dis.get("associatedTargets") or {}
        rows = at.get("rows") or []
        targets = [
            {
                "symbol": (r.get("target") or {}).get("approvedSymbol"),
                "name": (r.get("target") or {}).get("approvedName"),
                "ensembl": (r.get("target") or {}).get("id"),
                "score": round(r.get("score") or 0.0, 4),
            }
            for r in rows
        ]
        listing = "\n".join(
            f"  {i+1:2d}. {t['symbol']:<12} {t['score']:.3f}  {http.trunc(t['name'], 60)}"
            for i, t in enumerate(targets)
        )
        return ToolResult(
            ok=True,
            empty=not targets,
            summary=(
                f"{name} ({efo}) has {at.get('count', 0)} associated targets. "
                f"Top {len(targets)} by aggregate evidence score:\n{listing}"
            ),
            data={"disease": name, "efo_id": efo, "total": at.get("count", 0), "targets": targets},
            source=f"https://platform.opentargets.org/disease/{efo}/associations",
        )

    @reg.add(
        "opentargets_target_profile",
        category="target_intelligence",
        roles=("target", "structure", "chem"),
        description=(
            "Profile one target: approved name, biotype, UniProt accessions, and "
            "tractability by modality (small molecule / antibody / PROTAC). Use the "
            "returned UniProt accession to fetch structures. Tractability tells you "
            "whether the target is druggable at all before you waste cycles on it."
        ),
        parameters={
            "type": "object",
            "properties": {
                "symbol": {"type": "string", "description": "gene symbol, e.g. LRRK2"},
            },
            "required": ["symbol"],
        },
    )
    def opentargets_target_profile(symbol: str) -> ToolResult:
        found = _ot(
            '{ search(queryString: "%s", entityNames: ["target"]) { hits { id name } } }'
            % symbol.replace('"', '\\"')
        )
        hits = (((found.get("search") or {}).get("hits")) or [])
        exact = [h for h in hits if (h.get("name") or "").upper() == symbol.upper()]
        pick = (exact or hits or [None])[0]
        if not pick:
            return ToolResult(ok=False, error=f"Open Targets knows no target named {symbol!r}")

        d = _ot(
            """{ target(ensemblId: "%s") { id approvedSymbol approvedName biotype
                 proteinIds { id source } tractability { modality value label } } }"""
            % pick["id"]
        )
        t = d.get("target") or {}
        if not t:
            return ToolResult(ok=False, error=f"no Open Targets profile for {symbol!r}")

        swiss = [
            p["id"] for p in (t.get("proteinIds") or []) if p.get("source") == "uniprot_swissprot"
        ]
        tract: dict[str, list[str]] = {}
        for row in t.get("tractability") or []:
            if row.get("value"):
                tract.setdefault(row.get("modality", "?"), []).append(row.get("label", "?"))

        tr_txt = (
            "\n".join(f"    {m}: {', '.join(v)}" for m, v in sorted(tract.items()))
            or "    (no positive tractability buckets — hard to drug)"
        )
        return ToolResult(
            ok=True,
            summary=(
                f"{t.get('approvedSymbol')} — {t.get('approvedName')}\n"
                f"  biotype: {t.get('biotype')}\n"
                f"  UniProt (reviewed): {', '.join(swiss) or 'none'}\n"
                f"  tractability:\n{tr_txt}"
            ),
            data={
                "symbol": t.get("approvedSymbol"),
                "name": t.get("approvedName"),
                "ensembl": t.get("id"),
                "uniprot": swiss,
                "tractability": tract,
            },
            source=f"https://platform.opentargets.org/target/{t.get('id')}",
        )

    @reg.add(
        "uniprot_entry",
        category="target_intelligence",
        roles=("target", "structure"),
        description=(
            "UniProt record for an accession: protein name, length, sequence, function, "
            "subcellular location and cross-references to PDB. The sequence is what you "
            "need for co-folding or homology work."
        ),
        parameters={
            "type": "object",
            "properties": {
                "accession": {"type": "string", "description": "e.g. Q5S007"},
                "include_sequence": {"type": "boolean", "default": False},
            },
            "required": ["accession"],
        },
    )
    def uniprot_entry(accession: str, include_sequence: bool = False) -> ToolResult:
        rec = http.get_json(f"{UNIPROT}/{accession.strip()}", {"format": "json"})
        if not isinstance(rec, dict) or not rec.get("primaryAccession"):
            return ToolResult(ok=False, error=f"no UniProt entry {accession!r}")

        name = (
            ((rec.get("proteinDescription") or {}).get("recommendedName") or {}).get("fullName")
            or {}
        ).get("value", "")
        seq = (rec.get("sequence") or {}).get("value", "")
        func = ""
        for c in rec.get("comments") or []:
            if c.get("commentType") == "FUNCTION":
                texts = c.get("texts") or []
                if texts:
                    func = http.trunc(texts[0].get("value"), 600)
                    break
        pdbs = [
            x.get("id")
            for x in rec.get("uniProtKBCrossReferences") or []
            if x.get("database") == "PDB"
        ]
        genes = [g.get("geneName", {}).get("value") for g in rec.get("genes") or []]

        data = {
            "accession": rec.get("primaryAccession"),
            "name": name,
            "genes": [g for g in genes if g],
            "length": (rec.get("sequence") or {}).get("length"),
            "function": func,
            "pdb_ids": pdbs[:40],
            "pdb_count": len(pdbs),
        }
        if include_sequence:
            data["sequence"] = seq

        return ToolResult(
            ok=True,
            summary=(
                f"{rec.get('primaryAccession')} {name}\n"
                f"  gene(s): {', '.join(data['genes']) or '—'}  length: {data['length']} aa\n"
                f"  experimental PDB structures: {len(pdbs)}"
                f"{' (' + ', '.join(pdbs[:8]) + ('…' if len(pdbs) > 8 else '') + ')' if pdbs else ''}\n"
                f"  function: {func or '—'}"
            ),
            data=data,
            source=f"https://www.uniprot.org/uniprotkb/{rec.get('primaryAccession')}",
        )

    # ================================================== 3. structure

    @reg.add(
        "rcsb_entry",
        category="structure_acquisition",
        roles=("structure", "chem"),
        description=(
            "Metadata for an experimental PDB structure: method, resolution, title, "
            "ligands present. Resolution below ~2.5 A and a bound ligand make a "
            "structure suitable for docking."
        ),
        parameters={
            "type": "object",
            "properties": {"pdb_id": {"type": "string", "description": "e.g. 8TXZ"}},
            "required": ["pdb_id"],
        },
    )
    def rcsb_entry(pdb_id: str) -> ToolResult:
        pid = pdb_id.strip().upper()
        rec = http.get_json(f"{RCSB_DATA}/{pid}")
        if not isinstance(rec, dict) or not rec.get("rcsb_id"):
            return ToolResult(ok=False, error=f"no PDB entry {pid!r}")
        exp = (rec.get("exptl") or [{}])[0]
        res = (rec.get("rcsb_entry_info") or {}).get("resolution_combined") or []
        info = rec.get("rcsb_entry_info") or {}
        data = {
            "pdb_id": rec.get("rcsb_id"),
            "title": (rec.get("struct") or {}).get("title", ""),
            "method": exp.get("method", ""),
            "resolution_a": res[0] if res else None,
            "polymer_entities": info.get("polymer_entity_count"),
            "ligand_count": info.get("nonpolymer_entity_count"),
            "deposited": (rec.get("rcsb_accession_info") or {}).get("initial_release_date", ""),
        }
        dockable = bool(data["resolution_a"] and data["resolution_a"] <= 2.5)
        return ToolResult(
            ok=True,
            summary=(
                f"{data['pdb_id']}: {http.trunc(data['title'], 150)}\n"
                f"  method: {data['method']}  resolution: {data['resolution_a']} A  "
                f"released: {data['deposited'][:10]}\n"
                f"  non-polymer entities (ligands/ions): {data['ligand_count']}\n"
                f"  suitable for docking on resolution alone: {'yes' if dockable else 'marginal'}"
            ),
            data=data,
            source=f"https://www.rcsb.org/structure/{data['pdb_id']}",
        )

    @reg.add(
        "alphafold_prediction",
        category="structure_acquisition",
        roles=("structure", "target"),
        description=(
            "AlphaFold predicted structure for a UniProt accession, with mean pLDDT "
            "confidence and a download URL for the PDB/CIF. Use when no experimental "
            "structure exists. pLDDT below 70 means the region is unreliable; below 50 "
            "usually means disordered. Do not dock into low-pLDDT regions."
        ),
        parameters={
            "type": "object",
            "properties": {"accession": {"type": "string", "description": "UniProt, e.g. Q5S007"}},
            "required": ["accession"],
        },
    )
    def alphafold_prediction(accession: str) -> ToolResult:
        recs = http.get_json(f"{AF}/{accession.strip()}")
        if not isinstance(recs, list) or not recs:
            return ToolResult(ok=False, error=f"no AlphaFold model for {accession!r}")
        r = recs[0]
        data = {
            "accession": r.get("uniprotAccession"),
            "gene": r.get("gene"),
            "organism": r.get("organismScientificName"),
            "model_version": r.get("latestVersion"),
            "pdb_url": r.get("pdbUrl"),
            "cif_url": r.get("cifUrl"),
            "pae_url": r.get("paeImageUrl"),
            "start": r.get("uniprotStart"),
            "end": r.get("uniprotEnd"),
        }
        return ToolResult(
            ok=True,
            summary=(
                f"AlphaFold model for {data['accession']} ({data['gene']}, {data['organism']})\n"
                f"  residues {data['start']}-{data['end']}  model v{data['model_version']}\n"
                f"  PDB: {data['pdb_url']}\n"
                f"  NOTE: predicted, not experimental. Check per-residue pLDDT in the "
                f"file before docking into any pocket."
            ),
            data=data,
            source=f"https://alphafold.ebi.ac.uk/entry/{data['accession']}",
        )

    # =================================================== 4. clinical

    @reg.add(
        "clinicaltrials_study",
        category="evidence_retrieval",
        roles=("clinical", "target", "literature"),
        description=(
            "Look up one ClinicalTrials.gov study by NCT id and return a compact evidence "
            "record: status, whether it completed, whether results were posted, arms, "
            "primary endpoints (with p-values if posted), serious adverse events, and why "
            "it stopped. Cite the record by its id (ev-NCT...)."
        ),
        parameters={
            "type": "object",
            "properties": {"nct": {"type": "string", "description": "NCT id, e.g. NCT01234567"}},
            "required": ["nct"],
        },
    )
    def clinicaltrials_study(nct: str) -> ToolResult:
        from ..evidence import trial_record
        nct = str(nct or "").strip().upper()
        if not re.fullmatch(r"NCT\d{8}", nct):
            return ToolResult(ok=False, error=f"not an NCT id: {nct!r}")
        data = http.get_json(f"{CTGOV}/{nct}", {"format": "json"})
        rec = trial_record(data or {})
        if rec is None:
            return ToolResult(ok=False, error=f"no study found for {nct}")
        return ToolResult(ok=True, summary=rec.line(1200), data={"record": rec.to_dict()}, source=rec.url)

    @reg.add(
        "clinicaltrials_search",
        category="evidence_retrieval",
        roles=("clinical", "target", "literature", "redteam"),
        description=(
            "Search ClinicalTrials.gov. Gives trial precedent: who tried what, at what "
            "phase, and whether it stopped. A terminated phase II on your target is the "
            "cheapest negative result you will ever get. Results are NOT relevance-sorted: "
            "to find late-stage outcome evidence pass phase='PHASE3' and has_results=true, "
            "then read the posted outcomes with clinicaltrials_results."
        ),
        parameters={
            "type": "object",
            "properties": {
                "condition": {"type": "string", "description": "disease/condition"},
                "intervention": {"type": "string", "description": "drug or target name"},
                "phase": {
                    "type": "string",
                    "enum": ["PHASE1", "PHASE2", "PHASE3", "PHASE4", "ANY"],
                    "default": "ANY",
                },
                "has_results": {
                    "type": "boolean",
                    "default": False,
                    "description": "only trials with posted outcome results",
                },
                "limit": {"type": "integer", "default": 8, "minimum": 1, "maximum": 25},
            },
            "required": [],
        },
    )
    def clinicaltrials_search(
        condition: str = "", intervention: str = "", phase: str = "ANY",
        has_results: bool = False, limit: int = 8,
    ) -> ToolResult:
        if not condition and not intervention:
            return ToolResult(ok=False, error="give at least one of condition or intervention")
        params: dict = {
            "pageSize": limit,
            "format": "json",
            "countTotal": "true",
            "fields": (
                "NCTId,BriefTitle,OverallStatus,Phase,Condition,InterventionName,"
                "LeadSponsorName,StartDate,WhyStopped,EnrollmentCount,HasResults"
            ),
        }
        if condition:
            params["query.cond"] = condition
        if intervention:
            params["query.intr"] = intervention
        if phase and phase != "ANY":
            params["filter.advanced"] = f"AREA[Phase]{phase}"
        if has_results:
            params["aggFilters"] = "results:with"

        data = http.get_json(CTGOV, params)
        studies = (data or {}).get("studies") or []
        rows = []
        for s in studies:
            ps = s.get("protocolSection") or {}
            idm = ps.get("identificationModule") or {}
            stat = ps.get("statusModule") or {}
            des = ps.get("designModule") or {}
            spon = (ps.get("sponsorCollaboratorsModule") or {}).get("leadSponsor") or {}
            arms = (ps.get("armsInterventionsModule") or {}).get("interventions") or []
            rows.append(
                {
                    "nct": idm.get("nctId"),
                    "title": http.trunc(idm.get("briefTitle"), 150),
                    "status": stat.get("overallStatus"),
                    "why_stopped": stat.get("whyStopped", ""),
                    "phase": ", ".join(des.get("phases") or []) or "N/A",
                    "enrollment": ((des.get("enrollmentInfo") or {}).get("count")),
                    "has_results": bool(s.get("hasResults")),
                    "sponsor": spon.get("name", ""),
                    "start": (stat.get("startDateStruct") or {}).get("date", ""),
                    "interventions": [a.get("name") for a in arms][:4],
                    "url": f"https://clinicaltrials.gov/study/{idm.get('nctId')}" if idm.get("nctId") else "",
                }
            )
        listing = "\n".join(
            f"  {r['nct']} [{r['phase']}] {r['status']}"
            f"{' · results posted' if r['has_results'] else ''}"
            f"{' — STOPPED: ' + http.trunc(r['why_stopped'], 90) if r['why_stopped'] else ''}\n"
            f"      {r['title']}\n"
            f"      sponsor: {r['sponsor']}  n={r['enrollment']}  start: {r['start'][:7]}"
            for r in rows
        )
        total = (data or {}).get("totalCount")
        return ToolResult(
            ok=True,
            empty=not rows,
            summary=(
                f"{total if total is not None else len(rows)} matching trials "
                f"(cond={condition or '—'}, intr={intervention or '—'}, phase={phase}"
                f"{', has_results=true' if has_results else ''}); "
                f"showing {len(rows)}:\n{listing or '  (none)'}"
            ),
            data={"trials": rows, "total": total},
            source=search_url("https://clinicaltrials.gov/search", cond=condition, intr=intervention),
        )

    @reg.add(
        "clinicaltrials_results",
        category="evidence_retrieval",
        roles=("clinical", "target", "literature", "redteam"),
        description=(
            "Fetch posted results for one ClinicalTrials.gov study by NCT id: status, why "
            "stopped, primary/secondary outcome measures with group values and 95% CIs, and "
            "adverse-event term counts. Use after clinicaltrials_search identifies a trial "
            "with results. Absence of posted results is returned as empty, not as evidence."
        ),
        parameters={
            "type": "object",
            "properties": {
                "nct_id": {"type": "string", "description": "e.g. NCT03345836"},
                "outcome_limit": {"type": "integer", "default": 4, "minimum": 1, "maximum": 10},
                "include_adverse_events": {"type": "boolean", "default": True},
            },
            "required": ["nct_id"],
        },
    )
    def clinicaltrials_results(
        nct_id: str, outcome_limit: int = 4, include_adverse_events: bool = True
    ) -> ToolResult:
        import re as _re
        nct = nct_id.strip().upper()
        if not _re.fullmatch(r"NCT\d{8}", nct):
            return ToolResult(ok=False, error=f"{nct_id!r} is not an NCT id (expected NCT + 8 digits)")
        rec = http.get_json(f"{CTGOV}/{nct}", {"format": "json"})
        if not isinstance(rec, dict):
            return ToolResult(ok=False, error=f"ClinicalTrials.gov returned no record for {nct}")
        ps = rec.get("protocolSection") or {}
        idm = ps.get("identificationModule") or {}
        stat = ps.get("statusModule") or {}
        des = ps.get("designModule") or {}
        arm = ps.get("armsInterventionsModule") or {}
        source = f"https://clinicaltrials.gov/study/{nct}"
        title = idm.get("briefTitle") or idm.get("officialTitle") or nct
        status = stat.get("overallStatus") or "UNKNOWN"
        why = stat.get("whyStopped") or ""
        phases = ", ".join(des.get("phases") or []) or "N/A"
        enrollment = (des.get("enrollmentInfo") or {}).get("count")
        interventions = [
            a.get("name") for a in (arm.get("interventions") or [])[:5] if isinstance(a, dict) and a.get("name")
        ]
        rs = rec.get("resultsSection") or {}
        om_mod = rs.get("outcomeMeasuresModule") or {}
        measures = om_mod.get("outcomeMeasures") or []
        has_results = bool(rec.get("hasResults")) and bool(measures)
        base = {
            "nct": nct, "title": http.trunc(title, 180), "status": status,
            "why_stopped": why, "phase": phases, "enrollment": enrollment,
            "interventions": interventions, "has_results": has_results, "url": source,
        }
        if not has_results:
            return ToolResult(
                ok=True, empty=True,
                summary=(
                    f"{nct} — {title}\n"
                    f"  status: {status}  phase: {phases}  enrollment: {enrollment}\n"
                    f"  posted results: NO (no outcome measures in the results section)\n"
                    f"  published conclusion: call europepmc_abstracts with "
                    f"TITLE_ABS:<drug> AND TITLE_ABS:<disease> before deciding\n"
                    + (f"  why stopped: {http.trunc(why, 200)}\n" if why else "") +
                    "  NOTE: absence of posted results is not evidence of efficacy or harm."
                ),
                data={**base, "outcomes": [], "adverse_events": None},
                source=source,
            )

        def _group_titles(o):
            return {
                str(g.get("id")): http.trunc(g.get("title") or str(g.get("id")), 60)
                for g in (o.get("groups") or []) if isinstance(g, dict) and g.get("id")
            }

        def _denoms(o):
            out = {}
            for d in (o.get("denoms") or [])[:1]:
                if not isinstance(d, dict):
                    continue
                for c in d.get("counts") or []:
                    if isinstance(c, dict) and c.get("groupId") is not None:
                        out[str(c.get("groupId"))] = str(c.get("value") or "")
            return out

        outcomes = []
        lines = []
        for o in measures[:outcome_limit]:
            if not isinstance(o, dict):
                continue
            gmap, dmap = _group_titles(o), _denoms(o)
            rows = []
            seen_groups = []
            classes = [c for c in (o.get("classes") or []) if isinstance(c, dict)]
            # If classes are repeated visits/timepoints, show the final one so a
            # raw early timepoint is not mistaken for the primary result. For
            # categorical classes keep the first class (its categories matter).
            chosen = classes[:1]
            timepoint = ""
            if len(classes) > 1:
                titles = [str(c.get("title") or "").lower() for c in classes]
                time_words = ("week", "month", "year", "day", "hour", "visit", "time")
                if sum(any(w in t for w in time_words) for t in titles) >= len(titles) - 1:
                    chosen = classes[-1:]
                    timepoint = str(chosen[0].get("title") or "")
            for cls in chosen:
                for cat in ((cls or {}).get("categories") or [])[:3]:
                    for m in (cat or {}).get("measurements") or []:
                        if not isinstance(m, dict):
                            continue
                        gid = str(m.get("groupId") or "")
                        gtitle = gmap.get(gid, gid or "group")
                        val = m.get("value")
                        if val is None:
                            continue
                        lo, hi = m.get("lowerLimit"), m.get("upperLimit")
                        ci = f" (95% CI {lo}–{hi})" if lo not in (None, "") and hi not in (None, "") else ""
                        denom = f" n={dmap[gid]}" if dmap.get(gid) else ""
                        rows.append(f"{gtitle}{denom}: {val}{ci}")
                        if gtitle not in seen_groups:
                            seen_groups.append(gtitle)
            analyses = []
            analysis_lines = []
            for a in (o.get("analyses") or [])[:4]:
                if not isinstance(a, dict):
                    continue
                gids = [str(g) for g in (a.get("groupIds") or [])]
                label = " vs ".join(gmap.get(g, g) for g in gids)
                bits = []
                param = a.get("paramValue")
                if param not in (None, ""):
                    bits.append(f"difference {param}")
                lo, hi = a.get("ciLowerLimit"), a.get("ciUpperLimit")
                if lo not in (None, "") and hi not in (None, ""):
                    pct = a.get("ciPctValue") or "95"
                    bits.append(f"{pct}% CI {lo} to {hi}")
                pval = a.get("pValue")
                if pval not in (None, ""):
                    bits.append(f"p={pval}")
                desc = http.trunc(a.get("groupDescription"), 100)
                if desc:
                    bits.append(desc)
                if label and bits:
                    analysis_lines.append(f"{label}: " + ", ".join(bits))
                    analyses.append({
                        "groups": label, "parameter": param,
                        "ci_lower": lo, "ci_upper": hi, "p_value": pval,
                        "description": desc,
                    })
            unit = o.get("unitOfMeasure") or ""
            role = o.get("type") or "OUTCOME"
            ot = http.trunc(o.get("title") or "Untitled outcome", 150)
            outcomes.append({
                "type": role, "title": ot, "description": http.trunc(o.get("description"), 500),
                "time_frame": http.trunc(o.get("timeFrame"), 160),
                "unit": unit, "groups": gmap, "denominators": dmap, "results": rows[:8],
                "timepoint": http.trunc(timepoint, 100), "analyses": analyses,
            })
            lines.append(
                f"  [{role}] {ot}" + (f" · unit: {unit}" if unit else "")
                + (f" · timepoint: {http.trunc(timepoint, 80)}" if timepoint else "")
            )
            for al in analysis_lines:
                lines.append("      analysis: " + al)
            if rows:
                lines.append("      " + " vs ".join(rows[:8]))
            else:
                lines.append("      (no numeric group values in the returned result rows)")

        ae = rs.get("adverseEventsModule") or {}
        serious = ae.get("seriousEvents") or []
        other = ae.get("otherEvents") or []
        ae_data = None
        ae_line = ""
        if include_adverse_events:
            ae_data = {
                "time_frame": http.trunc(ae.get("timeFrame"), 160),
                "frequency_threshold": http.trunc(ae.get("frequencyThreshold"), 120),
                "serious_event_terms": len(serious),
                "other_event_terms": len(other),
                "note": "Counts are event terms, not participant incidence; protocol definitions differ.",
            }
            ae_line = (
                f"  adverse events: {len(serious)} serious event term(s), {len(other)} other event term(s)"
                + (f"; time frame: {http.trunc(ae.get('timeFrame'), 80)}" if ae.get("timeFrame") else "")
                + " (event-term counts, not incidence; see record for definitions)"
            )
        notes = []
        if measures and len(measures) > outcome_limit:
            notes.append(f"{len(measures)} outcome measures posted; showing first {outcome_limit}")
        summary = (
            f"{nct} — {http.trunc(title, 170)}\n"
            f"  status: {status}  phase: {phases}  enrollment: {enrollment}  has posted results: YES\n"
            f"  interventions: {', '.join(interventions[:5]) or '—'}\n"
            f"  published conclusion: if values below are raw counts/event terms without an "
            f"effect estimate, call europepmc_abstracts with TITLE_ABS:<drug> AND "
            f"TITLE_ABS:<disease> (use the drug name in interventions/title, not the gene symbol)\n"
            f"  posted outcome results:\n" + ("\n".join(lines) if lines else "  (none parsed)")
            + (("\n" + ae_line) if ae_line else "")
            + (("\n  " + "; ".join(notes)) if notes else "")
            + "\n  (Values copied from ClinicalTrials.gov v2; check the record for estimands, missing data and multiplicity.)"
        )
        return ToolResult(
            ok=True,
            summary=(summary if len(summary) <= 3000 else summary[:2999] + "…"),
            data={**base, "outcomes": outcomes, "adverse_events": ae_data,
                  "total_outcomes": len(measures)},
            source=source,
        )
    # ================================================= 5. approvals, labels, papers

    def _openfda(endpoint: str, names: list[str], limit: int):
        """First openFDA hit for the canonical name, then each synonym. (data, name tried)."""
        from urllib.parse import quote
        data = {}
        for n in names:
            url = f'{OPENFDA}/{endpoint}.json?search=openfda.generic_name:"{quote(n)}"&limit={limit}'
            try:
                data = http.get_json(url) or {}
            except http.HttpError as exc:
                if "HTTP 404" in str(exc):      # openFDA answers 404 for "no match"
                    data = {}
                    continue
                raise
            if data.get("results"):
                return data, n
        return {}, names[0] if names else ""

    @reg.add(
        "fda_approvals",
        category="evidence_retrieval",
        roles=("clinical", "target", "literature"),
        description=(
            "Look up FDA approval records for a drug in openFDA Drugs@FDA. Returns one "
            "evidence record per application number (id ev-FDA-...), with brand, sponsor, "
            "submission status and the approval date. Salts are stripped and synonyms tried. "
            "Cite a record by its id."
        ),
        parameters={"type": "object",
                    "properties": {"drug": {"type": "string", "description": "generic drug name"}},
                    "required": ["drug"]},
    )
    def fda_approvals(drug: str) -> ToolResult:
        from ..evidence import approval_records
        from .chem import resolve_drug
        r = resolve_drug(drug)
        names = [r["canonical"], *r["synonyms"]]
        if not r["canonical"]:
            return ToolResult(ok=False, error="no drug name given")
        data, used = _openfda("drugsfda", names, 5)
        recs = approval_records(data, names, r["canonical"])
        url = f'{OPENFDA}/drugsfda.json?search=openfda.generic_name:"{used}"&limit=5'
        return ToolResult(ok=True, empty=not recs, source=url,
                          summary="\n".join(x.line(700) for x in recs) or f"no Drugs@FDA record for {r['canonical']!r}",
                          data={"records": [x.to_dict() for x in recs], "drug": r["canonical"],
                                "synonyms": r["synonyms"]})

    @reg.add(
        "drug_label",
        category="evidence_retrieval",
        roles=("clinical", "target", "literature"),
        description=(
            "Look up the FDA drug label (openFDA) for a drug: the start of the indications "
            "and usage text, and whether a boxed warning exists. Returns one evidence record "
            "(id ev-LABEL-<set id>). Check that the indication names the disease."
        ),
        parameters={"type": "object",
                    "properties": {
                        "drug": {"type": "string", "description": "generic drug name"},
                        "indication": {"type": "string", "default": "",
                                       "description": "optional disease/indication to prefer a matching label"},
                    },
                    "required": ["drug"]},
    )
    def drug_label(drug: str, indication: str = "") -> ToolResult:
        from ..evidence import label_record
        from .chem import resolve_drug
        from .translational import _indication_positions
        r = resolve_drug(drug)
        names = [r["canonical"], *r["synonyms"]]
        if not r["canonical"]:
            return ToolResult(ok=False, error="no drug name given")
        data, used = _openfda("label", names, 10)
        needle = indication.strip()
        if needle and data.get("results"):
            matched, rest = [], []
            for row in data["results"]:
                text = " ".join(" ".join(row.get("indications_and_usage") or []).split())
                (matched if _indication_positions(text, needle) else rest).append(row)
            if matched:
                data = {**data, "results": matched + rest}
        rec = label_record(data, names, r["canonical"])
        url = f'{OPENFDA}/label.json?search=openfda.generic_name:"{used}"&limit=10'
        if rec is None:
            return ToolResult(ok=True, empty=True, source=url, summary=f"no FDA label found for {r['canonical']!r}",
                              data={"records": []})
        return ToolResult(ok=True, source=rec.url, summary=rec.line(900),
                          data={"record": rec.to_dict(), "records": [rec.to_dict()]})

    @reg.add(
        "pubmed_record",
        category="evidence_retrieval",
        roles=("literature", "target", "clinical"),
        description=(
            "Look up one PubMed paper by PMID and return an evidence record (id ev-PMID-...): "
            "one exact sentence from the abstract (the conclusion if found), the publication "
            "date, and any NCT ids the paper names. Cite the record by its id."
        ),
        parameters={"type": "object",
                    "properties": {"pmid": {"type": "string", "description": "PubMed id, digits"}},
                    "required": ["pmid"]},
    )
    def pubmed_record(pmid: str) -> ToolResult:
        from ..evidence import paper_record
        pmid = str(pmid or "").strip()
        if not pmid.isdigit():
            return ToolResult(ok=False, error=f"not a PMID: {pmid!r}")
        summ = http.get_json(f"{EUTILS}/esummary.fcgi", {"db": "pubmed", "id": pmid, "retmode": "json"})
        rec_s = (((summ or {}).get("result") or {}).get(pmid)) or {}
        try:
            xml = http.get_text(f"{EUTILS}/efetch.fcgi",
                                {"db": "pubmed", "id": pmid, "rettype": "abstract", "retmode": "xml"})
        except Exception:
            xml = ""
        rec = paper_record(pmid, rec_s, xml)
        if rec is None:
            return ToolResult(ok=False, error=f"no PubMed record for {pmid}")
        return ToolResult(ok=True, summary=rec.line(1200), data={"record": rec.to_dict()}, source=rec.url)
