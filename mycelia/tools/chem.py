"""Compound, activity and cheminformatics tools.

Design note on honesty: RDKit is optional. Where RDKit is absent we do NOT
hand-roll a fake molecular weight or a fake LogP — a wrong number that looks
right is worse than no number. Instead:

  * exact structural counts that can be read straight off a SMILES string are
    computed locally and labelled exact;
  * physicochemical properties (MW, XLogP, TPSA, H-bond counts) are fetched
    from PubChem, which is authoritative, free and keyless;
  * the full PAINS/Brenk catalogues need SMARTS matching, so without RDKit we
    run a small literal-pattern pre-screen and say so in the result.

If RDKit is installed, the richer paths light up automatically.
"""

from __future__ import annotations

import re

from . import http
from .registry import ToolRegistry, ToolResult

CHEMBL = "https://www.ebi.ac.uk/chembl/api/data"
PUG = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound"

try:  # optional
    from rdkit import Chem  # type: ignore
    from rdkit.Chem import Crippen, Descriptors, QED  # type: ignore
    from rdkit.Chem.Scaffolds import MurckoScaffold  # type: ignore

    HAVE_RDKIT = True
except Exception:  # pragma: no cover
    HAVE_RDKIT = False


# --------------------------------------------------------------------------
# local SMILES analysis, no dependencies
# --------------------------------------------------------------------------

_TWO_LETTER = ("Cl", "Br", "Si", "Se", "As", "Te", "Li", "Na", "Mg", "Al", "Ca", "Zn")
_ORGANIC = set("BCNOPSFI")

# Literal patterns that are reliable as text on a SMILES string. This is a
# pre-screen, not the PAINS catalogue.
_ALERTS: list[tuple[str, str, str]] = [
    ("nitro", r"\[?N\+?\]?\(=O\)\[?O-?\]?|N\(=O\)=O", "nitro group: frequent tox/mutagenicity flag"),
    ("azide", r"N=\[?N\+?\]?=\[?N-?\]?", "azide: unstable, often reactive"),
    ("acyl_halide", r"C\(=O\)(Cl|Br|F|I)", "acyl halide: reactive electrophile"),
    ("sulfonyl_halide", r"S\(=O\)\(=O\)(Cl|F|Br)", "sulfonyl halide: covalent reactive"),
    ("isocyanate", r"N=C=O", "isocyanate: reactive electrophile"),
    ("michael_ketone", r"C=CC\(=O\)", "enone: possible Michael acceptor (covalent)"),
    ("aldehyde", r"\[CH\]=O|C=O\)?$", "aldehyde: promiscuous reactive"),
    ("hydrazine", r"NN(?![a-z])", "hydrazine-like N-N: tox flag"),
    ("thiol", r"\[?SH\]?(?![a-z])", "free thiol: assay interference"),
    ("perhalo", r"(C\(F\)\(F\)F.*){3,}", "heavily fluorinated: PK and PFAS concerns"),
]


def smiles_counts(smiles: str) -> dict:
    """Exact structural counts readable directly from a SMILES string."""
    s = smiles.strip()
    i, heavy, arom, rings, charges = 0, 0, 0, set(), 0
    elements: dict[str, int] = {}
    halogens = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "[":
            j = s.find("]", i)
            if j == -1:
                break
            token = s[i + 1 : j]
            m = re.match(r"\d*([A-Za-z][a-z]?)", token)
            if m:
                el = m.group(1)
                if el.islower():
                    arom += 1
                    el = el.capitalize()
                heavy += 1 if el != "H" else 0
                if el != "H":
                    elements[el] = elements.get(el, 0) + 1
                if el in ("F", "Cl", "Br", "I"):
                    halogens += 1
            charges += token.count("+") + token.count("-")
            i = j + 1
            continue
        two = s[i : i + 2]
        if two in _TWO_LETTER:
            heavy += 1
            elements[two] = elements.get(two, 0) + 1
            if two in ("Cl", "Br"):
                halogens += 1
            i += 2
            continue
        if ch.isupper() and ch in _ORGANIC:
            heavy += 1
            elements[ch] = elements.get(ch, 0) + 1
            if ch in ("F", "I"):
                halogens += 1
            i += 1
            continue
        if ch.islower() and ch.upper() in _ORGANIC:
            heavy += 1
            arom += 1
            el = ch.upper()
            elements[el] = elements.get(el, 0) + 1
            i += 1
            continue
        if ch.isdigit():
            rings.add(ch)
            i += 1
            continue
        if ch == "%":
            rings.add(s[i : i + 3])
            i += 3
            continue
        i += 1

    return {
        "heavy_atoms": heavy,
        # Lowercase-aromatic notation only. A Kekulé SMILES (what PubChem
        # returns) writes aromatic rings with uppercase atoms and explicit
        # double bonds, so this will read 0 for a perfectly aromatic molecule.
        # Real aromaticity perception needs RDKit.
        "aromatic_notation_atoms": arom,
        "ring_closures": len(rings),
        "formal_charges": charges,
        "halogens": halogens,
        "elements": elements,
        "branches": s.count("("),
        "exact": True,
    }


def smiles_plausible(smiles: str) -> tuple[bool, str]:
    """Cheap syntax screen. Catches the malformed SMILES cheap models emit."""
    s = smiles.strip()
    if not s:
        return False, "empty"
    if len(s) > 600:
        return False, "implausibly long (>600 chars)"
    if s.count("(") != s.count(")"):
        return False, f"unbalanced parentheses ({s.count('(')} open, {s.count(')')} close)"
    if s.count("[") != s.count("]"):
        return False, "unbalanced square brackets"
    if re.search(r"[^A-Za-z0-9@+\-\[\]\(\)=#$:/\\.%*]", s):
        bad = set(re.findall(r"[^A-Za-z0-9@+\-\[\]\(\)=#$:/\\.%*]", s))
        return False, f"illegal characters: {sorted(bad)}"
    digits = re.findall(r"(?<!%)\d", re.sub(r"\[[^\]]*\]", "", s))
    for d in set(digits):
        if digits.count(d) % 2:
            return False, f"unclosed ring bond {d}"
    if not re.search(r"[A-Za-z]", s):
        return False, "no atoms"
    if HAVE_RDKIT:
        if Chem.MolFromSmiles(s) is None:
            return False, "RDKit could not parse it"
        return True, "parsed by RDKit"
    return True, "passed syntax pre-screen (RDKit not installed, so not fully validated)"


def _props_key(rec: dict, *names: str):
    for n in names:
        if n in rec:
            return rec[n]
    return None


# --------------------------------------------------------------------------



_ACCESSION = re.compile(r"[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9](?:[A-Z][A-Z0-9]{2}[0-9]){1,2}")


def _gene_names(t: dict) -> set[str]:
    out = {str(t.get("pref_name") or "").upper()}
    for c in t.get("target_components") or []:
        for syn in c.get("target_component_synonyms") or []:
            out.add(str(syn.get("component_synonym") or "").upper())
    return out


def _phase(value) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def _phase_label(p) -> str:
    return {4: "4 (approved)", 0: "unknown"}.get(p, f"{p}" if p else "unknown")


_COMPLEX_TYPES = ("PROTEIN COMPLEX", "PROTEIN COMPLEX GROUP")


_RELEASE: dict = {}


def chembl_release(refresh: bool = False) -> str:
    """The ChEMBL release (e.g. "ChEMBL_36"), fetched once per process. "" if unreachable."""
    if refresh or "v" not in _RELEASE:
        try:
            st = http.get_json(f"{CHEMBL}/status.json", {"format": "json"}, retries=1, timeout=15) or {}
            v = str(st.get("chembl_db_version") or "")
        except Exception:
            return ""
        if not v:
            return ""
        _RELEASE["v"] = v
    return _RELEASE["v"]


def resolve_drug(name: str) -> dict:
    """Canonical lowercase drug name plus synonyms, salts stripped.

    Uses the ChEMBL molecule search. If it fails, the stripped input is the only name."""
    from ..evidence import strip_salts
    base = strip_salts(name)
    out = {"canonical": base, "synonyms": [], "chembl_id": ""}
    if not base:
        return out
    try:
        mols = (http.get_json(f"{CHEMBL}/molecule/search.json", {"q": base, "format": "json", "limit": 5})
                or {}).get("molecules") or []
    except Exception:
        return out

    def names(m):
        yield str(m.get("pref_name") or "")
        for sy in m.get("molecule_synonyms") or []:
            yield str(sy.get("molecule_synonym") or "")
    pick = next((m for m in mols if base in {strip_salts(n) for n in names(m)}), None)
    if pick is None:
        return out
    canon = strip_salts(pick.get("pref_name") or base)
    syn = []
    for n in names(pick):
        n = strip_salts(n)
        if n and n != canon and n not in syn:
            syn.append(n)
    if base != canon and base not in syn:
        syn.append(base)
    out.update(canonical=canon, synonyms=syn[:25], chembl_id=str(pick.get("molecule_chembl_id") or ""))
    return out


def _disease_terms(disease: str) -> list[str]:
    """The full name, then word stems, since ChEMBL spells diseases its own way."""
    d = " ".join(disease.replace("'s", "").replace("\u2019s", "").split())
    if not d:
        return []
    words = [w for w in re.findall(r"[A-Za-z]{5,}", d) if w.lower() not in ("disease", "disorder", "syndrome", "chronic", "severe")]
    return [d] + [w[:7] for w in words]

def register(reg: ToolRegistry) -> None:
    # ============================================ compound & activity lookup

    @reg.add(
        "chembl_target_search",
        category="compound_activity",
        roles=("chem", "target"),
        description=(
            "Find the ChEMBL target id for a gene or protein name. You need this id "
            "before you can pull bioactivity data. Filter to human unless you want "
            "orthologues — ChEMBL returns rodent targets with high scores too."
        ),
        parameters={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "gene symbol or protein name"},
                "organism": {
                    "type": "string",
                    "default": "Homo sapiens",
                    "description": "set to 'any' to disable filtering",
                },
                "limit": {"type": "integer", "default": 6, "minimum": 1, "maximum": 20},
            },
            "required": ["query"],
        },
    )
    def chembl_target_search(
        query: str, organism: str = "Homo sapiens", limit: int = 6
    ) -> ToolResult:
        data = http.get_json(
            f"{CHEMBL}/target/search", {"q": query, "format": "json", "limit": limit * 3}
        )
        targets = (data or {}).get("targets") or []
        if organism and organism.lower() != "any":
            filtered = [t for t in targets if (t.get("organism") or "") == organism]
            targets = filtered or targets
        targets = targets[:limit]
        if not targets:
            return ToolResult(ok=False, error=f"no ChEMBL target for {query!r}")
        rows = [
            {
                "chembl_id": t.get("target_chembl_id"),
                "name": t.get("pref_name"),
                "organism": t.get("organism"),
                "type": t.get("target_type"),
                "score": t.get("score"),
                "accessions": [
                    c.get("accession") for c in (t.get("target_components") or [])
                ],
            }
            for t in targets
        ]
        listing = "\n".join(
            f"  {r['chembl_id']}  {r['organism']:<14} {http.trunc(r['name'], 60)}"
            f"  [{', '.join(a for a in r['accessions'] if a) or '—'}]"
            for r in rows
        )
        return ToolResult(
            ok=True,
            empty=not rows,
            summary=f"ChEMBL targets for {query!r} (organism filter: {organism}):\n{listing}",
            data={"targets": rows},
            source="https://www.ebi.ac.uk/chembl/",
        )

    @reg.add(
        "chembl_drug_mechanisms",
        category="compound_activity",
        roles=("target", "clinical", "chem", "literature"),
        description=(
            "Which drugs act on a target, how, and how far each got. Also, given a "
            "disease, whether each drug is approved (phase 4) or in trials for it. "
            "Use this first for any 'is X a valid target for Y' question: it links "
            "drug names in papers and trials to the target."
        ),
        parameters={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "gene symbol or UniProt accession, e.g. TNF or P01375"},
                "disease": {"type": "string", "description": "optional, e.g. Crohn disease"},
            },
            "required": ["target"],
        },
    )
    def chembl_drug_mechanisms(target: str, disease: str = "") -> ToolResult:
        target = target.strip()
        if _ACCESSION.fullmatch(target.upper()):
            found = http.get_json(f"{CHEMBL}/target.json", {
                "target_components__accession": target.upper(), "target_type": "SINGLE PROTEIN",
                "format": "json"}).get("targets") or []
        else:
            hits = (http.get_json(f"{CHEMBL}/target/search", {
                "q": target, "format": "json", "limit": 20}) or {}).get("targets") or []
            found = [t for t in hits if t.get("organism") == "Homo sapiens"
                     and t.get("target_type") == "SINGLE PROTEIN"
                     and target.upper() in _gene_names(t)]
        if not found:
            return ToolResult(ok=False, error=f"no human single-protein ChEMBL target for {target!r}")
        tid, tname = found[0].get("target_chembl_id"), found[0].get("pref_name", "")
        page = f"https://www.ebi.ac.uk/chembl/explore/target/{tid}"
        # Many approved antibodies act on a complex the protein is part of (vedolizumab
        # on integrin alpha-4/beta-7, not on integrin beta-7 alone). Include the human
        # complexes that contain this protein; skip broad families.
        names_by_tid = {tid: tname}
        types_by_tid = {tid: "SINGLE PROTEIN"}
        accs = [c.get("accession") for c in found[0].get("target_components") or [] if c.get("accession")]
        if accs:
            for t in (http.get_json(f"{CHEMBL}/target.json", {
                    "target_components__accession": accs[0], "format": "json", "limit": 50}) or {}).get("targets") or []:
                if (t.get("organism") == "Homo sapiens" and t.get("target_type") in _COMPLEX_TYPES
                        and t.get("target_chembl_id")):
                    names_by_tid.setdefault(t["target_chembl_id"], t.get("pref_name", ""))
                    types_by_tid.setdefault(t["target_chembl_id"], t.get("target_type", ""))
        mech = []
        for t in names_by_tid:
            for m in (http.get_json(f"{CHEMBL}/mechanism.json", {
                    "target_chembl_id": t, "format": "json", "limit": 100}) or {}).get("mechanisms") or []:
                mech.append({**m, "_via": "" if t == tid else names_by_tid[t], "_tid": t})
        ids = sorted({m.get("molecule_chembl_id") for m in mech if m.get("molecule_chembl_id")})
        if not ids:
            return ToolResult(ok=True, empty=True, source=page, data={"hits": [], "target": tid},
                              summary=f"ChEMBL lists no drug mechanisms on {tname} ({tid}).")
        joined = ",".join(ids[:60])
        mols = (http.get_json(f"{CHEMBL}/molecule.json", {
            "molecule_chembl_id__in": joined, "format": "json", "limit": 100,
            "only": "molecule_chembl_id,pref_name,max_phase"}) or {}).get("molecules") or []
        names = {m["molecule_chembl_id"]: m.get("pref_name") or m["molecule_chembl_id"] for m in mols}
        phase = {m["molecule_chembl_id"]: _phase(m.get("max_phase")) for m in mols}
        indic: dict[str, list[tuple[str, int]]] = {}
        term = ""
        for term in _disease_terms(disease):
            rows = (http.get_json(f"{CHEMBL}/drug_indication.json", {
                "molecule_chembl_id__in": joined, "efo_term__icontains": term,
                "format": "json", "limit": 100}) or {}).get("drug_indications") or []
            for r in rows:
                indic.setdefault(r.get("molecule_chembl_id"), []).append(
                    (r.get("efo_term") or "", _phase(r.get("max_phase_for_ind"))))
            if rows:
                break
        hits = []
        for m in mech:
            mid = m.get("molecule_chembl_id")
            if not mid or any(h["chembl_id"] == mid for h in hits):
                continue
            best = max(indic.get(mid, []), key=lambda x: x[1], default=None)
            hits.append({
                "chembl_id": mid, "title": names.get(mid, mid),
                "mechanism": m.get("mechanism_of_action") or "", "action": m.get("action_type") or "",
                "via": m.get("_via", ""), "target_chembl_id": m.get("_tid", tid),
                "target_name": names_by_tid.get(m.get("_tid", tid), tname),
                "target_type": types_by_tid.get(m.get("_tid", tid), ""),
                "max_phase": phase.get(mid, _phase(m.get("max_phase"))),
                "indication": best[0] if best else "", "indication_phase": best[1] if best else None,
                "url": f"https://www.ebi.ac.uk/chembl/explore/compound/{mid}",
            })
        hits.sort(key=lambda h: (-(h["indication_phase"] or 0), -h["max_phase"], h["title"]))
        lines = [f"  {h['title']} ({h['chembl_id']}): {h['mechanism'] or h['action']}"
                 + (f" (acts on the complex {h['via']})" if h["via"] else "") + "; "
                 f"highest phase {_phase_label(h['max_phase'])}"
                 + (f"; for {h['indication']}: {_phase_label(h['indication_phase'])}" if h["indication"] else "")
                 for h in hits[:20]]
        approved = [f"{h['title']} ({h['indication']})" for h in hits if h["indication_phase"] == 4]
        via = sorted({h["via"] for h in hits if h["via"]})
        head = (f"ChEMBL: {len(hits)} drugs with a recorded mechanism on {tname} ({tid})"
                + (f" or a complex containing it ({'; '.join(via)})" if via else "") + "."
                + (f" Approved for an indication matching {disease!r}: {', '.join(approved)}."
                   if approved else
                   f" None is recorded as approved for an indication matching {disease!r}."
                   if disease else ""))
        from ..evidence import mechanism_record
        release = chembl_release()
        records = [r.to_dict() for r in (mechanism_record(h, release) for h in hits[:20]) if r]
        return ToolResult(ok=True, summary=head + "\n" + "\n".join(lines), source=page,
                          data={"hits": hits, "target": tid, "disease_term": term, "records": records})

    @reg.add(
        "chembl_activities",
        category="compound_activity",
        roles=("chem",),
        description=(
            "Measured bioactivity for a ChEMBL target: IC50/Ki/EC50 values with the "
            "compound SMILES. This is REAL experimental data, which makes it the single "
            "most valuable tool here — a known active is worth more than a generated "
            "molecule. pChEMBL is -log10(molar activity); 8 means 10 nM, 6 means 1 uM."
        ),
        parameters={
            "type": "object",
            "properties": {
                "target_chembl_id": {"type": "string", "description": "e.g. CHEMBL1075104"},
                "activity_type": {
                    "type": "string",
                    "enum": ["IC50", "Ki", "EC50", "Kd", "any"],
                    "default": "IC50",
                },
                "max_nm": {
                    "type": "number",
                    "default": 1000.0,
                    "description": "only return compounds at or below this potency in nM",
                },
                "limit": {"type": "integer", "default": 15, "minimum": 1, "maximum": 50},
            },
            "required": ["target_chembl_id"],
        },
    )
    def chembl_activities(
        target_chembl_id: str,
        activity_type: str = "IC50",
        max_nm: float = 1000.0,
        limit: int = 15,
    ) -> ToolResult:
        params: dict = {
            "target_chembl_id": target_chembl_id.strip().upper(),
            "format": "json",
            "limit": min(200, limit * 8),
            "standard_units": "nM",
        }
        if activity_type != "any":
            params["standard_type"] = activity_type
        data = http.get_json(f"{CHEMBL}/activity", params)
        acts = (data or {}).get("activities") or []
        rows = []
        for a in acts:
            try:
                val = float(a.get("standard_value"))
            except (TypeError, ValueError):
                continue
            if val > max_nm:
                continue
            rows.append(
                {
                    "molecule": a.get("molecule_chembl_id"),
                    "smiles": a.get("canonical_smiles") or "",
                    "type": a.get("standard_type"),
                    "value_nm": val,
                    "pchembl": a.get("pchembl_value"),
                    "assay": http.trunc(a.get("assay_description"), 110),
                }
            )
        rows.sort(key=lambda r: r["value_nm"])
        # one row per molecule, keeping its best measurement
        seen, uniq = set(), []
        for r in rows:
            if r["molecule"] in seen:
                continue
            seen.add(r["molecule"])
            uniq.append(r)
            if len(uniq) >= limit:
                break

        if not uniq:
            tid = target_chembl_id.strip().upper()
            if not re.fullmatch(r"CHEMBL\d+", tid):
                return ToolResult(
                    ok=False,
                    error=(
                        f"{tid!r} is not a ChEMBL target id. Ids look like 'CHEMBL1075104'. "
                        f"Run chembl_target_search first to get one."
                    ),
                )
            if not acts:
                return ToolResult(
                    ok=False,
                    error=(
                        f"ChEMBL returned no activity records at all for {tid}. Either the "
                        f"id is not a target id, or the target has no measured activity. "
                        f"Confirm it with chembl_target_search."
                    ),
                )
            return ToolResult(
                ok=True,
                empty=True,
                summary=(
                    f"{len(acts)} activity records exist for {tid}, but none with "
                    f"{activity_type} at or below {max_nm} nM. Raise max_nm or widen "
                    f"activity_type to see what is there."
                ),
                data={"actives": [], "records_checked": len(acts)},
                source=f"https://www.ebi.ac.uk/chembl/target_report_card/{tid}/",
            )

        listing = "\n".join(
            f"  {r['molecule']}  {r['type']} {r['value_nm']:>9.2f} nM"
            f"  pChEMBL {r['pchembl'] or '—'}\n      {r['smiles'][:100]}"
            for r in uniq
        )
        best = uniq[0]
        matching = ((data or {}).get("page_meta") or {}).get("total_count")
        matching_text = (f"ChEMBL has {matching} {activity_type} record(s) in nM for "
                         f"{target_chembl_id}; " if matching is not None else "")
        return ToolResult(
            ok=True,
            empty=not uniq,
            summary=(
                f"{matching_text}{len(uniq)} distinct compounds with {activity_type} <= {max_nm} nM "
                f"against {target_chembl_id}. Best: {best['molecule']} at "
                f"{best['value_nm']:.2f} nM.\n{listing}"
            ),
            data={"actives": uniq, "target": target_chembl_id,
                  "matching_records": int(matching) if str(matching or "").isdigit() else matching},
            source=f"https://www.ebi.ac.uk/chembl/target_report_card/{target_chembl_id}/",
        )

    @reg.add(
        "pubchem_properties",
        category="property_prediction",
        roles=("chem",),
        description=(
            "Authoritative physicochemical properties for a compound by name, CID or "
            "SMILES: MW, XLogP, TPSA, H-bond donors/acceptors, rotatable bonds. Use "
            "this rather than guessing numbers. Feeds lipinski_filter."
        ),
        parameters={
            "type": "object",
            "properties": {
                "identifier": {"type": "string", "description": "compound name, CID, or SMILES"},
                "id_type": {
                    "type": "string",
                    "enum": ["name", "cid", "smiles"],
                    "default": "name",
                },
            },
            "required": ["identifier"],
        },
    )
    def pubchem_properties(identifier: str, id_type: str = "name") -> ToolResult:
        props = (
            "MolecularFormula,MolecularWeight,CanonicalSMILES,XLogP,TPSA,"
            "HBondDonorCount,HBondAcceptorCount,RotatableBondCount,HeavyAtomCount,Charge"
        )
        ident = identifier.strip()
        import urllib.parse as _u

        url = f"{PUG}/{id_type}/{_u.quote(ident, safe='')}/property/{props}/JSON"
        data = http.get_json(url)
        rows = ((data or {}).get("PropertyTable") or {}).get("Properties") or []
        if not rows:
            return ToolResult(ok=False, error=f"PubChem has no record for {ident!r} as {id_type}")
        r = rows[0]
        # PubChem renamed CanonicalSMILES to ConnectivitySMILES; accept either.
        smiles = _props_key(r, "CanonicalSMILES", "ConnectivitySMILES", "SMILES") or ""
        try:
            mw = float(r.get("MolecularWeight"))
        except (TypeError, ValueError):
            mw = None
        out = {
            "cid": r.get("CID"),
            "formula": r.get("MolecularFormula"),
            "mw": mw,
            "smiles": smiles,
            "xlogp": r.get("XLogP"),
            "tpsa": r.get("TPSA"),
            "hbd": r.get("HBondDonorCount"),
            "hba": r.get("HBondAcceptorCount"),
            "rotb": r.get("RotatableBondCount"),
            "heavy_atoms": r.get("HeavyAtomCount"),
        }
        return ToolResult(
            ok=True,
            summary=(
                f"CID {out['cid']}  {out['formula']}  MW {out['mw']}\n"
                f"  SMILES: {out['smiles']}\n"
                f"  XLogP {out['xlogp']}  TPSA {out['tpsa']}  HBD {out['hbd']}  "
                f"HBA {out['hba']}  RotB {out['rotb']}  heavy atoms {out['heavy_atoms']}"
            ),
            data=out,
            source=f"https://pubchem.ncbi.nlm.nih.gov/compound/{out['cid']}",
        )

    # ==================================================== cheminformatics

    @reg.add(
        "smiles_analyse",
        category="cheminformatics",
        roles=("chem",),
        description=(
            "Validate a SMILES string and compute exact structural counts (heavy atoms, "
            "aromatic atoms, rings, halogens, formal charges). ALWAYS run this on any "
            "SMILES you generate or receive before using it — malformed SMILES are the "
            "most common silent failure in a generation loop."
        ),
        parameters={
            "type": "object",
            "properties": {"smiles": {"type": "string"}},
            "required": ["smiles"],
        },
    )
    def smiles_analyse(smiles: str) -> ToolResult:
        ok, why = smiles_plausible(smiles)
        if not ok:
            return ToolResult(ok=False, error=f"invalid SMILES {smiles!r}: {why}")
        counts = smiles_counts(smiles)
        extra = {}
        if HAVE_RDKIT:
            mol = Chem.MolFromSmiles(smiles)
            if mol is not None:
                extra = {
                    "mw": round(Descriptors.MolWt(mol), 2),
                    "clogp": round(Crippen.MolLogP(mol), 2),
                    "tpsa": round(Descriptors.TPSA(mol), 2),
                    "qed": round(QED.qed(mol), 3),
                    "rings": Descriptors.RingCount(mol),
                    "rotatable_bonds": Descriptors.NumRotatableBonds(mol),
                    "scaffold": MurckoScaffold.MurckoScaffoldSmiles(mol=mol),
                }
        lines = [
            f"SMILES valid ({why}).",
            f"  heavy atoms {counts['heavy_atoms']}"
            f"  ring closures {counts['ring_closures']}  halogens {counts['halogens']}"
            f"  lowercase-aromatic atoms {counts['aromatic_notation_atoms']}"
            f" (0 is normal for Kekulé SMILES)",
            f"  elements: {counts['elements']}",
        ]
        if extra:
            lines.append(
                f"  RDKit: MW {extra['mw']}  cLogP {extra['clogp']}  TPSA {extra['tpsa']}"
                f"  QED {extra['qed']}  rings {extra['rings']}  rotB {extra['rotatable_bonds']}"
            )
            lines.append(f"  Murcko scaffold: {extra['scaffold']}")
        else:
            lines.append(
                "  RDKit not installed: no MW/cLogP/TPSA/QED here. Use pubchem_properties "
                "for authoritative values, or `pip install rdkit`."
            )
        return ToolResult(
            ok=True,
            summary="\n".join(lines),
            data={"smiles": smiles, **counts, **extra, "rdkit": HAVE_RDKIT},
        )

    @reg.add(
        "lipinski_filter",
        category="property_prediction",
        roles=("chem",),
        description=(
            "Score a compound against Lipinski's rule of five plus Veber's rotatable-bond "
            "and TPSA criteria for oral bioavailability. Pass the numbers from "
            "pubchem_properties or smiles_analyse. Rule of five is a crude heuristic, "
            "not a verdict: plenty of approved oral drugs break it."
        ),
        parameters={
            "type": "object",
            "properties": {
                "mw": {"type": "number"},
                "logp": {"type": "number"},
                "hbd": {"type": "integer"},
                "hba": {"type": "integer"},
                "tpsa": {"type": "number"},
                "rotatable_bonds": {"type": "integer"},
            },
            "required": ["mw", "logp"],
        },
    )
    def lipinski_filter(
        mw: float,
        logp: float,
        hbd: int = 0,
        hba: int = 0,
        tpsa: float = 0.0,
        rotatable_bonds: int = 0,
    ) -> ToolResult:
        checks = [
            ("MW <= 500", mw <= 500, f"{mw:.1f}"),
            ("cLogP <= 5", logp <= 5, f"{logp:.2f}"),
            ("HBD <= 5", hbd <= 5, str(hbd)),
            ("HBA <= 10", hba <= 10, str(hba)),
        ]
        veber = [
            ("rotatable bonds <= 10", rotatable_bonds <= 10, str(rotatable_bonds)),
            ("TPSA <= 140", tpsa <= 140, f"{tpsa:.1f}"),
        ]
        lip_fail = [c for c in checks if not c[1]]
        veb_fail = [c for c in veber if not c[1]]
        lines = [f"  {'PASS' if ok else 'FAIL'}  {name} = {val}" for name, ok, val in checks + veber]
        verdict = (
            "drug-like by both heuristics"
            if not lip_fail and not veb_fail
            else f"{len(lip_fail)} Lipinski violation(s), {len(veb_fail)} Veber violation(s)"
        )
        return ToolResult(
            ok=True,
            summary=f"{verdict}\n" + "\n".join(lines)
            + "\n  (Ro5 permits one violation by convention; it is a guideline, not a gate.)",
            data={
                "lipinski_violations": len(lip_fail),
                "veber_violations": len(veb_fail),
                "drug_like": not lip_fail and not veb_fail,
                "failed": [c[0] for c in lip_fail + veb_fail],
            },
        )

    @reg.add(
        "structural_alerts",
        category="property_prediction",
        roles=("chem", "redteam"),
        description=(
            "Screen a SMILES for reactive and assay-interfering substructures (nitro, "
            "azide, acyl halide, Michael acceptor, free thiol and similar). Run this "
            "before promoting any candidate: a reactive compound will look like a potent "
            "hit in every assay and fail for the wrong reason."
        ),
        parameters={
            "type": "object",
            "properties": {"smiles": {"type": "string"}},
            "required": ["smiles"],
        },
    )
    def structural_alerts(smiles: str) -> ToolResult:
        ok, why = smiles_plausible(smiles)
        if not ok:
            return ToolResult(ok=False, error=f"invalid SMILES: {why}")
        fired = [
            {"alert": name, "note": note}
            for name, pat, note in _ALERTS
            if re.search(pat, smiles)
        ]
        method = (
            "RDKit present, but this tool runs the literal pre-screen only; "
            "wire RDKit FilterCatalog for the full PAINS/Brenk catalogues"
            if HAVE_RDKIT
            else "literal pattern pre-screen (RDKit not installed, so the full "
            "PAINS/Brenk SMARTS catalogues were NOT run)"
        )
        if not fired:
            return ToolResult(
                ok=True,
                summary=f"no alerts fired.\n  method: {method}\n  "
                f"This is a weak clearance, not a clean bill of health.",
                data={"alerts": [], "clean": True, "method": method},
            )
        return ToolResult(
            ok=True,
            summary=f"{len(fired)} alert(s) fired:\n"
            + "\n".join(f"  - {f['alert']}: {f['note']}" for f in fired)
            + f"\n  method: {method}",
            data={"alerts": fired, "clean": False, "method": method},
        )
