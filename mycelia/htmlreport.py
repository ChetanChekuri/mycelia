"""report.html: one self-contained file next to report.md.

Inline CSS, no JavaScript, no external assets. Everything that came from a
tool, a model or the operator is untrusted text and is HTML-escaped. Links are
built only for http(s) URLs and for identifiers recognised by `source_links`,
which maps them onto fixed public record URLs.
"""

from __future__ import annotations

import json
import re
import time
from html import escape
from urllib.parse import quote, urlsplit

_DOI = re.compile(r"10\.\d{4,9}/[^\s<>\"'|]+")
_NCT = re.compile(r"NCT\d{8}")
_CHEMBL = re.compile(r"CHEMBL\d+", re.I)
_PMC = re.compile(r"PMC\d+", re.I)
_UNIPROT = re.compile(r"(?:[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9](?:[A-Z][A-Z0-9]{2}[0-9]){1,2})")
_PDB = re.compile(r"[1-9][A-Za-z0-9]{3}")
_ENSG = re.compile(r"ENSG\d{11}")
_DISEASE = re.compile(r"(?:EFO|MONDO|HP|Orphanet)_\d+")
_ALPHAFOLD = re.compile(r"AF-([A-Z0-9]+)-F\d+", re.I)
_LABEL = re.compile(r"^\s*([A-Za-z][A-Za-z ._-]{1,20}?)\s*[:=#]\s*(\S.*?)\s*$")


def safe_url(url: str) -> str | None:
    """Return the URL if it is a plain http(s) URL, else None."""
    url = url.strip()
    if not url or any(ord(c) < 33 or ord(c) == 127 for c in url):
        return None
    try:
        parts = urlsplit(url)
    except ValueError:
        return None
    if parts.scheme.lower() not in ("http", "https") or not parts.netloc or not parts.hostname:
        return None
    return url


def _trim_doi(doi: str) -> str:
    doi = doi.rstrip(".,;:]")
    while doi.endswith(")") and doi.count(")") > doi.count("("):
        doi = doi[:-1].rstrip(".,;:]")
    return doi


def _doi_url(doi: str) -> str:
    return "https://doi.org/" + quote(_trim_doi(doi), safe="/:()-._;~")


def _by_id(label: str, value: str, tool: str) -> tuple[str, str] | None:
    """Map one labelled or bare identifier onto its public record."""
    label, value = label.lower().replace(" ", "").replace("_", "").replace("-", ""), value.strip()
    tool = tool.lower()
    if label in ("pmid", "pubmed") or (not label and value.isdigit() and "pubmed" in tool):
        m = re.fullmatch(r"\d{1,9}", value)
        return (f"PMID {value}", f"https://pubmed.ncbi.nlm.nih.gov/{value}/") if m else None
    if label in ("pmc", "pmcid", "europepmc", "epmc") or (not label and _PMC.fullmatch(value)):
        m = _PMC.search(value)
        if m:
            return (m.group(0).upper(), f"https://europepmc.org/article/PMC/{m.group(0).upper()}")
        if value.isdigit() and label in ("europepmc", "epmc"):
            return (f"Europe PMC MED:{value}", f"https://europepmc.org/article/MED/{value}")
        return None
    if label in ("doi",) or (not label and _DOI.fullmatch(value)):
        m = _DOI.search(value)
        return (f"DOI {_trim_doi(m.group(0))}", _doi_url(m.group(0))) if m else None
    if label in ("biorxiv", "medrxiv"):
        m = _DOI.search(value)
        if m:
            host = "medrxiv" if label == "medrxiv" else "biorxiv"
            doi = _trim_doi(m.group(0))
            return (f"{host} {doi}", f"https://www.{host}.org/content/" + quote(doi, safe="/:()-._;~"))
        return None
    if label in ("nct", "clinicaltrials", "clinicaltrialsgov", "trial") or (not label and _NCT.fullmatch(value)):
        m = _NCT.search(value.upper() if label else value)
        return (m.group(0), f"https://clinicaltrials.gov/study/{m.group(0)}") if m else None
    if label in ("chembl", "chemblid") or (not label and _CHEMBL.fullmatch(value)):
        m = _CHEMBL.fullmatch(value) or (_CHEMBL.search(value) if label else None)
        if not m:
            return None
        cid = m.group(0).upper()
        card = "target_report_card" if "target" in tool else "compound_report_card"
        return (cid, f"https://www.ebi.ac.uk/chembl/{card}/{cid}/")
    if label in ("uniprot", "swissprot", "accession") or (not label and _UNIPROT.fullmatch(value)):
        m = _UNIPROT.fullmatch(value.upper())
        return (f"UniProt {m.group(0)}", f"https://www.uniprot.org/uniprotkb/{m.group(0)}") if m else None
    if label in ("pdb", "rcsb") or (not label and "pdb" in tool and _PDB.fullmatch(value)):
        m = _PDB.fullmatch(value)
        return (f"PDB {value.upper()}", f"https://www.rcsb.org/structure/{value.upper()}") if m else None
    if label in ("pubchem", "cid", "pubchemcid") or (not label and value.isdigit() and "pubchem" in tool):
        return (f"PubChem CID {value}", f"https://pubchem.ncbi.nlm.nih.gov/compound/{value}") if value.isdigit() else None
    if label in ("opentargets", "ot", "ensembl") or (not label and (_ENSG.fullmatch(value) or _DISEASE.fullmatch(value))):
        if _ENSG.fullmatch(value):
            return (value, f"https://platform.opentargets.org/target/{value}")
        if _DISEASE.fullmatch(value):
            return (value, f"https://platform.opentargets.org/disease/{value}")
        return None
    if label in ("alphafold", "af", "afdb") or (not label and _ALPHAFOLD.fullmatch(value)):
        m = _ALPHAFOLD.fullmatch(value)
        acc = (m.group(1) if m else value).upper()
        return (f"AlphaFold {acc}", f"https://alphafold.ebi.ac.uk/entry/{acc}") if _UNIPROT.fullmatch(acc) else None
    return None


def source_links(source: str, tool: str = "") -> list[tuple[str, str]]:
    """(label, url) pairs for a provenance source. Empty when nothing is safe to link.

    A source is linked as-is when it is an http(s) URL. Otherwise it must be a
    single identifier, optionally labelled ("PMID: 123", "doi:10.1/x"), or a
    list of those separated by ; , or whitespace. Bare numbers are only
    interpreted when the tool name says what they are.
    """
    source = (source or "").strip()
    if not source:
        return []
    url = safe_url(source)
    if url:
        return [(url, url)]
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", source) and not _LABEL.match(source):
        return []
    found = []
    labelled = _LABEL.match(source)
    if labelled:
        link = _by_id(labelled.group(1), labelled.group(2), tool)
        if link:
            return [link]
        if labelled.group(1).lower().replace(" ", "") in ("http", "https", "javascript", "data", "file", "vbscript"):
            return []
    for token in re.split(r"[;,\s]+", source):
        if not token:
            continue
        if safe_url(token):
            found.append((token, token))
            continue
        link = _by_id("", token, tool)
        if link:
            found.append(link)
    return found[:8]


# ---------------------------------------------------------------- rendering

_CSS = """
:root{color-scheme:light dark;--bg:#fbfaf7;--fg:#1c1b19;--mut:#6b6860;--card:#fff;--line:#dedad0;
--link:#1a5fb4;--ok:#1b7a43;--okbg:#e3f4e9;--warn:#8a5a00;--warnbg:#fdf0d5;--bad:#a8281f;--badbg:#fbe3e0;
--pend:#555;--pendbg:#ececec;--code:#f1efe9}
@media (prefers-color-scheme:dark){:root{--bg:#161614;--fg:#e8e6df;--mut:#9b978c;--card:#1f1f1c;--line:#34332e;
--link:#7db3ff;--ok:#6fd49a;--okbg:#17321f;--warn:#f0c36a;--warnbg:#3a2e12;--bad:#ff8f84;--badbg:#3d1a17;
--pend:#bbb;--pendbg:#2c2c29;--code:#2a2a26}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:56rem;margin:0 auto;padding:2rem 1.25rem 4rem}
h1{font-size:1.6rem;margin:0 0 .25rem}h2{font-size:1.2rem;margin:2.2rem 0 .8rem;border-bottom:1px solid var(--line);padding-bottom:.3rem}
h3{font-size:1.05rem;margin:0}
a{color:var(--link);overflow-wrap:anywhere}
.goal{font-size:1.05rem;margin:.2rem 0 1rem}.mut{color:var(--mut)}
.banner{border:1px solid var(--warn);background:var(--warnbg);color:var(--warn);padding:.6rem .9rem;border-radius:.4rem;margin:1rem 0;font-weight:600}
.stats{display:flex;flex-wrap:wrap;gap:.5rem 1.4rem;margin:1rem 0;font-size:.92rem}
.stats b{display:block;font-size:1.25rem}
.finding{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--line);border-radius:.4rem;padding:.9rem 1rem;margin:.9rem 0;break-inside:avoid}
.finding.admit{border-left-color:var(--ok)}.finding.defer{border-left-color:var(--warn)}.finding.reject{border-left-color:var(--bad)}
.head{display:flex;flex-wrap:wrap;gap:.4rem .7rem;align-items:baseline;justify-content:space-between}
.badge{font-size:.78rem;font-weight:700;text-transform:uppercase;letter-spacing:.04em;padding:.1rem .5rem;border-radius:1rem;white-space:nowrap}
.badge.admit{background:var(--okbg);color:var(--ok)}.badge.defer{background:var(--warnbg);color:var(--warn)}
.badge.reject{background:var(--badbg);color:var(--bad)}.badge.pending{background:var(--pendbg);color:var(--pend)}
.badge.ungrounded{background:var(--badbg);color:var(--bad)}
.id{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.82rem;color:var(--mut)}
.body{margin:.5rem 0;overflow-wrap:anywhere;white-space:pre-wrap}
dl{display:grid;grid-template-columns:max-content 1fr;gap:.15rem .9rem;margin:.6rem 0 0;font-size:.9rem}
dt{color:var(--mut)}dd{margin:0;overflow-wrap:anywhere}
code,pre{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.84rem;background:var(--code);border-radius:.25rem}
code{padding:.05rem .3rem}pre{padding:.6rem;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere}
details{margin-top:.5rem;font-size:.9rem}summary{cursor:pointer;color:var(--mut)}
table{border-collapse:collapse;width:100%;font-size:.9rem}th,td{border:1px solid var(--line);padding:.3rem .5rem;text-align:left;overflow-wrap:anywhere}
.caveats{border-top:1px solid var(--line);margin-top:2.5rem;padding-top:1rem;color:var(--mut);font-size:.92rem}
@media print{:root{--bg:#fff;--fg:#000;--card:#fff;--link:#000;--mut:#444}body{font-size:11pt}main{max-width:none;padding:0}
a{text-decoration:underline}}
"""

_CSP = "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"


def _e(value) -> str:
    return escape("" if value is None else str(value), quote=True)


def _links(source: str, tool: str) -> str:
    links = source_links(source, tool)
    if not links:
        return _e(source) if source else '<span class="mut">none</span>'
    out = [f'<a href="{_e(url)}" rel="noopener noreferrer" target="_blank">{_e(label)}</a>'
           for label, url in links]
    if len(links) == 1 and links[0][0] == source.strip():
        return out[0]
    return " · ".join(out) + f' <span class="mut">({_e(source)})</span>'


def _when(ts) -> str:
    try:
        return time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(float(ts)))
    except (TypeError, ValueError, OverflowError, OSError):
        return ""


def _finding(a) -> str:
    p = a.provenance
    body = a.data.get("summary") or a.data.get("text") or json.dumps(a.data, default=str)
    claimed = a.data.get("claimed_confidence")
    conf = f"{a.score:.2f}" if a.verdict != "pending" else "not reviewed"
    stance = str(a.data.get("stance") or (
        "opposes" if str(p.agent or "").lower() == "redteam" else "supports"))
    rows = [("Stance", _e(stance)),
            ("Review", f"{_e(a.verdict)}: {_e(a.verdict_reason) or 'no reason recorded'}"),
            ("Confidence", f"{_e(conf)} (critic score)"
             + (f" · model-claimed {_e(claimed)}" if claimed not in (None, "") else "")),
            ("Agent", _e(p.agent or "—")),
            ("Tool", f"<code>{_e(p.tool)}</code>" if p.tool else "none"),
            ("Parameters", f"<code>{_e(json.dumps(p.params, default=str, sort_keys=True))}</code>" if p.params else "none"),
            ("Source", _links(p.source, p.tool)),
            *([("Records", " · ".join(_links(str(u), p.tool) for u in a.data["records"][:5]))]
              if isinstance(a.data.get("records"), list) and a.data["records"] else []),
            *([("Verified quote", f'<span class="quote">“{_e(a.data["quote"])}”</span> '
                                  '<span class="mut">found in cited tool result</span>')]
              if a.data.get("quote_verified") and a.data.get("quote") else []),
            *([("Unverified quote", f'<span class="quote">“{_e(a.data["quote"])}”</span> '
                                    '<span class="mut">NOT found in cited tool result</span>')]
              if a.data.get("quote") and a.data.get("quote_verified") is False else []),
            ("Recorded", _e(_when(p.at)))]
    # Workers set note to "job <id>", which the Job row already shows.
    if p.note and p.note != f"job {a.job_id}":
        rows.append(("Note", _e(p.note)))
    if p.result_hash:
        rows.append(("Result hash", f"<code>{_e(p.result_hash)}</code>"))
    if a.job_id:
        rows.append(("Job", f"<code>{_e(a.job_id)}</code>"))
    dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows)
    raw = json.dumps(a.data, indent=2, default=str, sort_keys=True)
    ungrounded = '<span class="badge ungrounded">ungrounded</span>' if not p.grounded else ""
    return (f'<article class="finding {_e(a.verdict)}" id="{_e(a.id)}"><div class="head">'
            f'<h3>{_e(a.title)} <span class="id">{_e(a.id)}</span></h3>'
            f'<span>{ungrounded} <span class="badge {_e(a.verdict)}">{_e(a.verdict)}</span></span></div>'
            f'<div class="body">{_e(body)}</div><dl>{dl}</dl>'
            f'<details><summary>Raw data</summary><pre>{_e(raw)}</pre></details></article>')


def render_html(bb, provider: str = "", budget: dict | None = None, reason: str = "") -> str:
    """Render the board. Called by Blackboard._write_report with its lock held."""
    st = bb.stats()
    state_label = "Run status" if reason in ("snapshot", "in progress") else "Stop reason"
    groups = [("Admitted findings", "admit", sorted(bb.by_verdict("admit"), key=lambda a: -a.score)),
              ("Deferred", "defer", bb.by_verdict("defer")),
              ("Rejected", "reject", bb.by_verdict("reject")),
              ("Not reviewed", "pending", bb.by_verdict("pending"))]
    parts = [
        "<!DOCTYPE html>", '<html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="color-scheme" content="light dark">',
        f'<meta http-equiv="Content-Security-Policy" content="{_e(_CSP)}">',
        '<meta name="referrer" content="no-referrer">',
        "<title>Mycelia run report</title>", f"<style>{_CSS}</style></head><body><main>",
        "<h1>Mycelia run report</h1>", f'<p class="goal"><b>Goal:</b> {_e(bb.goal)}</p>',
    ]
    if provider == "mock":
        parts.append('<div class="banner" role="note">Simulation. Mock reasoning and verdicts. '
                     "Do not use as evidence.</div>")
    elif provider == "public-snapshot":
        parts.append('<div class="banner" role="note">Curated public-record snapshot. Deterministic '
                     "extraction from bundled public records; no model reasoning. Re-query live "
                     "sources before acting.</div>")
    parts.append('<p><a href="dossier.html"><b>Open the decision dossier</b></a> — evidence posture, '
                 'readiness rubric, counter-evidence and next checks.</p>')
    meta = [f"Cycles {st['cycle']}", f"artifacts {st['artifacts']}", f"skills induced {st['skills']}",
            f"elapsed {st['elapsed_s']}s"]
    if bb.resumes:
        meta.append(f"resumed {bb.resumes}x")
    parts.append(f'<p class="mut">{_e(" · ".join(meta))}</p>')
    if budget:
        if budget.get("sample"):
            parts.append('<div class="banner" role="note">Synthetic records for demonstration only.</div>')
        usage = ("Curated public-record snapshot" if provider == "public-snapshot" else
                 "ChatGPT plan" if provider == "codex" else
                 f'estimated spend <b>${budget["spent_usd"]:.4f}</b>')
        parts.append(f'<p>Provider <b>{_e(provider)}</b> · {usage} · '
                     f'model calls <b>{_e(budget["calls"])}</b> · {_e(state_label)}: <b>{_e(reason)}</b></p>')
        if budget.get("estimated"):
            parts.append(f'<p class="mut">{_e(budget["estimated"])} model call(s) returned no token usage; '
                         'their cost is estimated from text length.</p>')
    parts.append(
        '<div class="stats">'
        + "".join(f"<div><b>{_e(v)}</b>{_e(k)}</div>" for k, v in [
            ("jobs completed", st["jobs_done"]), ("jobs failed", st["jobs_failed"]),
            ("jobs cancelled", st["jobs_cancelled"]), ("open questions", st["frontier_open"]),
            ("distinct results", st["distinct_results"]), ("repeats skipped", st["repeats"]),
            ("cycles since new data", st["stalled_cycles"])]) + "</div>")
    for title, key, arts in groups:
        if not arts and key != "admit":
            continue
        parts.append(f"<h2>{_e(title)} ({len(arts)})</h2>")
        parts += [_finding(a) for a in arts] or ['<p class="mut">None admitted.</p>']
    cands = bb.candidates()
    if cands:
        parts.append("<h2>Candidate molecules</h2><table><thead><tr><th>id</th><th>name</th><th>SMILES</th>"
                     "<th>score</th><th>verdict</th></tr></thead><tbody>")
        for c in cands[:40]:
            parts.append(f"<tr><td>{_e(c.id)}</td><td>{_e(c.data.get('name', '—'))}</td>"
                         f"<td><code>{_e(c.data.get('smiles', '—'))}</code></td>"
                         f"<td>{c.score:.2f}</td><td>{_e(c.verdict)}</td></tr>")
        parts.append("</tbody></table>")
    if bb.skills:
        parts.append("<h2>Induced skills</h2><ul>" + "".join(
            f"<li><b>{_e(s.get('name'))}</b>: when {_e(s.get('condition'))} &rarr; {_e(s.get('action'))}</li>"
            for s in bb.skills) + "</ul>")
    parts.append(
        '<div class="caveats"><h2>Caveats</h2><p>Every result here is a computational hypothesis. '
        "Database lookups are as reliable as their source; predicted properties are surrogate models "
        "with wide error bars; nothing here has been tested in a wet lab. Findings marked "
        "<b>ungrounded</b> came from a model assertion with no tool call behind them and should be "
        "treated as unverified. Source links point to public records and were built from the "
        "identifiers in each provenance record; they do not confirm the claim.</p></div>")
    parts.append("</main></body></html>")
    return "\n".join(parts)
