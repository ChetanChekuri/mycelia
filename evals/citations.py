"""Citation extraction and existence checks for eval answers. Stdlib only.

Extracts PMIDs, NCT ids, ChEMBL ids and DOIs from text, and checks that each id
exists in a public database. Existence is NOT support: whether a source says what
the answer claims needs a model or a human. Each checked citation carries a
`support` field, left null, and verify_support() is the hook for a later verifier.

check_exists(ids, fetch=...) takes an injectable fetch(url) -> (http_status, parsed
json or None). An exception or a status other than 200/404 is a failed lookup and
gives exists=None (never False). Only true/false answers are cached.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PMID_RE = re.compile(r"\bPMID:?\s*(\d{5,9})\b", re.I)
PUBMED_URL_RE = re.compile(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d{5,9})\b", re.I)
NCT_RE = re.compile(r"\bNCT(\d{8})\b", re.I)
CHEMBL_RE = re.compile(r"\bCHEMBL(\d+)\b", re.I)
DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s\"'<>]+", re.I)

KINDS = ("pmid", "nct", "chembl", "doi")


def citation_key(kind: str, value: str) -> str:
    return f"{kind}:{value}"


def extract_ids(text: str) -> list[str]:
    """Unique citation keys in order of appearance: pmid:123456, nct:NCT01234567,
    chembl:CHEMBL25, doi:10.1000/xyz (lower case)."""
    found: list[tuple[int, str]] = []
    for m in PMID_RE.finditer(text or ""):
        found.append((m.start(), citation_key("pmid", m.group(1))))
    for m in PUBMED_URL_RE.finditer(text or ""):
        found.append((m.start(), citation_key("pmid", m.group(1))))
    for m in NCT_RE.finditer(text or ""):
        found.append((m.start(), citation_key("nct", "NCT" + m.group(1))))
    for m in CHEMBL_RE.finditer(text or ""):
        found.append((m.start(), citation_key("chembl", "CHEMBL" + m.group(1))))
    for m in DOI_RE.finditer(text or ""):
        doi = m.group(0).rstrip(".,;:)]}")
        found.append((m.start(), citation_key("doi", doi.lower())))
    out: list[str] = []
    for _, key in sorted(found):
        if key not in out:
            out.append(key)
    return out


def extract_from_texts(texts: list[str]) -> list[str]:
    out: list[str] = []
    for t in texts:
        for key in extract_ids(t):
            if key not in out:
                out.append(key)
    return out


def split_key(key: str) -> tuple[str, str]:
    kind, _, value = key.partition(":")
    return kind, value


# ---- lookups --------------------------------------------------------------

def lookup_url(kind: str, value: str) -> str | None:
    if kind == "pmid":
        return ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed"
                f"&retmode=json&id={value}")
    if kind == "nct":
        return f"https://clinicaltrials.gov/api/v2/studies/{value}"
    if kind == "chembl":
        # chembl_id_lookup answers for molecules, targets and other entity types.
        return f"https://www.ebi.ac.uk/chembl/api/data/chembl_id_lookup/{value}.json"
    if kind == "doi":
        return "https://doi.org/api/handles/" + urllib.parse.quote(value, safe="/")
    return None


def default_fetch(url: str, timeout: int = 30) -> tuple[int, object]:
    """GET url as JSON. Returns (status, data); data is None when the body is not JSON.
    Network errors raise. Uses the same verifying TLS context as the tools."""
    root = str(Path(__file__).resolve().parent.parent)
    if root not in sys.path:
        sys.path.insert(0, root)
    from mycelia.tools import http
    time.sleep(0.4)  # stay under NCBI's 3 requests a second without a key
    req = urllib.request.Request(url, headers={"User-Agent": http.USER_AGENT,
                                               "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=http.ssl_context()) as resp:
            raw = resp.read().decode("utf-8", "replace")
            status = resp.status
    except urllib.error.HTTPError as exc:
        status, raw = exc.code, ""
        exc.close()
    try:
        return status, json.loads(raw) if raw else None
    except json.JSONDecodeError:
        return status, None


def _interpret(kind: str, value: str, status: int, data) -> bool | None:
    if kind == "pmid":
        if status != 200 or not isinstance(data, dict):
            return None
        entry = (data.get("result") or {}).get(value)
        if not isinstance(entry, dict):
            return False
        return "error" not in entry
    if kind == "doi":
        if status == 404:
            return False
        if status == 200 and isinstance(data, dict):
            return data.get("responseCode") == 1
        return None
    if status == 200:
        return True
    if status == 404:
        return False
    return None


def load_cache(path: Path | None) -> dict:
    if path is None:
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_cache(path: Path | None, cache: dict) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(cache, fh, indent=2, sort_keys=True)
    os.replace(tmp, path)


def check_exists(ids: list[str], fetch=None, cache_path: Path | None = None) -> dict[str, dict]:
    """key -> {"kind", "id", "exists": True|False|None, "support": None}."""
    fetch = fetch or default_fetch
    cache = load_cache(cache_path)
    dirty = False
    out: dict[str, dict] = {}
    for key in ids:
        kind, value = split_key(key)
        exists = cache.get(key)
        if exists is None:
            url = lookup_url(kind, value)
            try:
                if url is None:
                    raise ValueError(f"unknown citation kind {kind!r}")
                status, data = fetch(url)
                exists = _interpret(kind, value, status, data)
            except Exception as exc:  # noqa: BLE001 (any lookup failure means unknown)
                print(f"citation lookup failed for {key}: {type(exc).__name__}", file=sys.stderr)
                exists = None
            if exists is not None:
                cache[key] = exists
                dirty = True
        out[key] = {"kind": kind, "id": value, "exists": exists, "support": None}
    if dirty:
        save_cache(cache_path, cache)
    return out


def verify_support(citation: dict, claim: str, source_text: str | None = None) -> bool | None:
    """Hook for a later verifier: does the cited source support the claim?

    Not implemented. Returns None (unknown) always. A real verifier needs the
    source's text (abstract or record) and a model or human judgment; fill
    citation["support"] from it. Existence checks never set support.
    """
    return None


def summarise(details: dict[str, dict], unidentified: int = 0) -> dict:
    vals = [d["exists"] for d in details.values()]
    return {"citations_total": len(vals),
            "citations_found": sum(1 for v in vals if v is True),
            "citations_missing": sum(1 for v in vals if v is False),
            "citations_unchecked": sum(1 for v in vals if v is None),
            "citations_unidentified": unidentified}
