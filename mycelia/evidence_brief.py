"""The evidence brief: what a scientist reviews at the end of a run.

Built from a run's event log (so any finished or stopped run can be turned
into one), never from a live model call. One dict, ``build()``, feeds every
export: printable HTML (print to PDF from the browser), Markdown, CSV and
JSON. Every claim in the brief cites an evidence id; every id has an entry
in the appendix with its source link.

Sections:
- decision: the checked answer, in one short paragraph, with its status
- evidence for and against: the cited records and findings, strongest first
- review status: whether a person has reviewed this version, and their notes
- gaps: what the run could not find or look up
- would change the conclusion: the decisive missing fact and the strongest
  opposing evidence
- appendix: every evidence record and admitted finding, searchable by id
"""

from __future__ import annotations

import csv
import html
import io
import json
import time
from pathlib import Path

from .blackboard import conclusion_view

SCHEMA = "evidence-brief-v1"

MODES = {
    "demo": "Mock demo: simulated reasoning and verdicts. Not evidence.",
    "sample": "Recorded sample run, replayed. Not a new search.",
    "live": "Live research run.",
    "mock": "Live tools with the mock model: simulated reasoning and verdicts. Not evidence.",
}

CSV_FIELDS = ["id", "kind", "cited", "source_type", "title", "citation", "url", "date", "stance",
              "excerpt", "scope_flags", "review"]


def guided_goal(target: str, disease: str) -> str:
    """The question the guided entry asks, in the form the research brief reads best."""
    target = " ".join(str(target or "").split())[:80]
    disease = " ".join(str(disease or "").split())[:120]
    if not target or not disease:
        raise ValueError("a guided question needs both a target and a disease")
    return f"Is {target} a valid drug target for {disease}?"


# ------------------------------------------------------------------ build

def _record_item(rec) -> dict:
    d = rec.to_dict() if hasattr(rec, "to_dict") else dict(rec)
    date = d.get("completed") or d.get("registered") or d.get("version") or d.get("source_version") or ""
    return {"id": d.get("id", ""), "kind": "record", "source_type": d.get("source_type", ""),
            "title": d.get("citation", "") or d.get("id", ""), "citation": d.get("citation", ""),
            "url": d.get("url", ""), "date": str(date), "stance": d.get("stance", ""),
            "stance_basis": d.get("stance_basis", ""), "excerpt": d.get("excerpt", ""),
            "scope_flags": list(d.get("scope_flags") or []), "licence": d.get("licence", ""),
            "same_study": list(d.get("same_study") or []), "review": "retrieved by code"}


def _finding_item(art) -> dict:
    from .htmlreport import source_links
    links = source_links(art.provenance.source, art.provenance.tool)
    summary = str((art.data or {}).get("summary") or "")
    return {"id": art.id, "kind": "finding", "source_type": art.provenance.tool or "model",
            "title": art.title, "citation": art.provenance.source, "url": links[0][1] if links else "",
            "date": time.strftime("%Y-%m-%d", time.gmtime(art.provenance.at)) if art.provenance.at else "",
            "stance": "", "stance_basis": "", "excerpt": summary[:600], "scope_flags": [],
            "licence": "", "same_study": [],
            "review": f"{art.verdict}: {art.verdict_reason}".strip(": ")}


def build(state, *, made_at: float | None = None) -> dict:
    """The brief for a loaded run (``resume.load(run_dir)``)."""
    mode = ("demo" if state.demo else "sample" if state.sample
            else "mock" if state.provider == "mock" else "live")
    view = conclusion_view(state.conclusion) if state.conclusion else None
    appendix: dict[str, dict] = {}
    for rec in (state.evidence or {}).values():
        item = _record_item(rec)
        appendix[item["id"]] = item
    for art in (state.artifacts or {}).values():
        if art.kind == "finding" and art.verdict == "admit":
            appendix[art.id] = _finding_item(art)
    cited_for = view["for"] if view else []
    cited_against = view["against"] if view else []
    for i in cited_for:
        if i in appendix:
            appendix[i]["cited"] = "for"
    for i in cited_against:
        if i in appendix:
            appendix[i]["cited"] = "against"
    for item in appendix.values():
        item.setdefault("cited", "")

    def side(ids: list[str], strongest: str) -> list[dict]:
        order = [strongest] if strongest in ids else []
        order += [i for i in ids if i != strongest]
        return [{"id": i, "title": appendix[i]["title"] if i in appendix else "",
                 "found": i in appendix, "strongest": i == strongest} for i in order]

    gaps = list(view["missing"]) if view else []
    unknown = [i for i in cited_for + cited_against if i not in appendix]
    if unknown:
        gaps.append("cited but not in the record: " + ", ".join(unknown))
    would_change: list[str] = []
    c = state.conclusion or {}
    fu = c.get("followup") or {}
    gap = c.get("decisive_gap") or fu.get("gap")
    if gap:
        would_change.append(f"The answer to: {gap}"
                            + (" (a follow-up searched for it)" if fu.get("ran") else ""))
    if view and view["blocking"] and view["blocking"].lower() != "none":
        would_change.append(f"Resolving the blocking problem: {view['blocking']}")
    if view and view["strongest_against"] and view["answer"] == "supported":
        would_change.append(f"Stronger evidence like {view['strongest_against']}, which points the other way")
    if view and view["answer"] == "unclear" and not would_change:
        would_change.append("A completed trial with posted results in this disease")

    budget = state.budget or {}
    return {
        "schema": SCHEMA,
        "goal": state.goal,
        "run": Path(state.run_dir).name,
        "made_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(made_at or time.time())),
        "mode": mode, "mode_text": MODES[mode], "provider": state.provider,
        "question_brief": state.brief or None,
        "decision": ({k: view[k] for k in ("answer", "label", "statement", "blocking", "status", "note",
                                            "evidence_status", "evidence_status_text")}
                     if view else {"answer": "none", "label": "No conclusion",
                                   "statement": "This run ended without a conclusion.", "blocking": "",
                                   "status": "missing", "note": state.last_stop or "",
                                   "evidence_status": "", "evidence_status_text": ""}),
        "evidence_for": side(cited_for, view["strongest_for"] if view else ""),
        "evidence_against": side(cited_against, view["strongest_against"] if view else ""),
        "review": {"status": "not reviewed", "notes": []},
        "gaps": gaps,
        "would_change": would_change,
        "appendix": sorted(appendix.values(), key=lambda x: ({"for": 0, "against": 1}.get(x["cited"], 2),
                                                            x["kind"] != "record", x["id"])),
        "usage": {k: budget.get(k) for k in ("calls", "tool_calls", "spent_usd", "seconds") if k in budget},
        "stop_reason": state.last_stop,
    }


def from_run(run_dir: Path) -> dict:
    from .resume import load
    return build(load(Path(run_dir)))


# ---------------------------------------------------------------- exports

def to_json(b: dict) -> str:
    return json.dumps(b, ensure_ascii=False, indent=2)


def to_csv(b: dict) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=CSV_FIELDS, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for item in b["appendix"]:
        w.writerow({**item, "scope_flags": "; ".join(item.get("scope_flags") or [])})
    return buf.getvalue()


def _md(text) -> str:
    return " ".join(str(text or "").split()).replace("|", "\\|")


def to_markdown(b: dict) -> str:
    d = b["decision"]
    out = [f"# Evidence brief: {_md(b['goal'])}", "",
           f"> {b['mode_text']} Run `{b['run']}`, made {b['made_at']}.", "",
           "## Decision", "", f"**{d['label']}.** {_md(d['statement'])}", ""]
    if d.get("evidence_status_text"):
        out += [f"Evidence status: {_md(d['evidence_status_text'])}", ""]
    if d.get("note"):
        out += [f"Note: {_md(d['note'])}", ""]
    for title, key in (("Main evidence", "evidence_for"), ("Counterevidence", "evidence_against")):
        out += [f"## {title}", ""]
        rows = b[key]
        out += [f"- [{e['id']}](#{e['id']}) {_md(e['title'])}" + (" (strongest)" if e["strongest"] else "")
                for e in rows] or ["- None cited."]
        out.append("")
    r = b["review"]
    out += ["## Review status", "", f"{_md(r['status'])}.", ""]
    out += [f"- {_md(n.get('at', ''))} {_md(n.get('author') or 'reviewer')}"
            + (f" on [{n['evidence_id']}](#{n['evidence_id']})" if n.get("evidence_id") else "")
            + f": {_md(n.get('text'))}" for n in r["notes"]]
    out += ["", "## Gaps", ""] + ([f"- {_md(g)}" for g in b["gaps"]] or ["- None recorded."])
    out += ["", "## What would change the conclusion", ""] + ([f"- {_md(w)}" for w in b["would_change"]]
                                                             or ["- Nothing named."])
    if b.get("changes"):
        out += ["", "## Changes since the last version", ""] + [f"- {_md(x)}" for x in change_lines(b["changes"])]
    out += ["", "## Evidence appendix", "", "| Id | Kind | Cited | Source | Date | Excerpt |",
            "|---|---|---|---|---|---|"]
    for e in b["appendix"]:
        src = f"[{_md(e['citation'] or e['source_type'])}]({e['url']})" if e["url"] else _md(e["citation"] or e["source_type"])
        out.append(f"| <a id=\"{e['id']}\"></a>{e['id']} | {e['kind']} | {e['cited']} | {src} | {_md(e['date'])} | "
                   f"{_md(e['excerpt'])[:300]} |")
    return "\n".join(out) + "\n"


def _e(v) -> str:
    return html.escape(str(v or ""), quote=True)


def _safe(url: str) -> str:
    from .htmlreport import safe_url
    return safe_url(url) or ""


CSS = """
:root{--ink:#1d1a14;--paper:#fffdf6;--muted:#5e584c;--line:#d9d2c0;--for:#1f6b3a;--against:#9a2d1f}
*{box-sizing:border-box}body{margin:0;font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:var(--paper)}
main{max-width:860px;margin:0 auto;padding:32px 20px 64px}h1{font-size:26px;line-height:1.25;margin:0 0 8px}
h2{font-size:18px;margin:32px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
.mode{border:1px solid var(--line);padding:8px 12px;border-radius:6px;font-size:14px;color:var(--muted)}
.mode.demo,.mode.sample,.mode.mock{border-color:var(--against);color:var(--against)}
.answer{font-size:20px;font-weight:700}.muted{color:var(--muted);font-size:14px}
ul{padding-left:20px}a{color:inherit}a:focus-visible,input:focus-visible{outline:3px solid #f2c200;outline-offset:2px}
.tag{font-size:12px;border:1px solid var(--line);border-radius:4px;padding:0 4px;margin-left:4px}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;vertical-align:top;padding:6px;border-bottom:1px solid var(--line)}
tr:target{background:#fff3b0}td.id{white-space:nowrap;font-family:ui-monospace,Menlo,monospace;font-size:13px}
.for{color:var(--for)}.against{color:var(--against)}
.search{margin:8px 0;width:100%;max-width:360px;padding:6px 8px;font:inherit;border:1px solid var(--line);border-radius:4px}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important;animation:none!important}}
@media print{.search,.noprint{display:none}body{background:#fff;font-size:11pt}main{padding:0;max-width:none}
a{text-decoration:none}td a[href^="http"]::after{content:" (" attr(href) ")";font-size:9pt;color:var(--muted);word-break:break-all}
tr{break-inside:avoid}h2{break-after:avoid}}
"""

SEARCH_JS = """
(function(){var q=document.getElementById('q');if(!q)return;var rows=[].slice.call(document.querySelectorAll('#appendix tbody tr'));
var out=document.getElementById('q-count');q.addEventListener('input',function(){var t=q.value.toLowerCase();var n=0;
rows.forEach(function(r){var hit=!t||r.textContent.toLowerCase().indexOf(t)>=0;r.hidden=!hit;if(hit)n++;});
out.textContent=n+' of '+rows.length+' shown';});})();
"""


def to_html(b: dict) -> str:
    d = b["decision"]

    def side(rows):
        if not rows:
            return "<p class=muted>None cited.</p>"
        return "<ul>" + "".join(
            f'<li><a href="#{_e(e["id"])}">{_e(e["id"])}</a> {_e(e["title"])}'
            + ('<span class=tag>strongest</span>' if e["strongest"] else "")
            + ("" if e["found"] else '<span class=tag>not in the record</span>') + "</li>" for e in rows) + "</ul>"

    def items(xs, empty):
        return "<ul>" + "".join(f"<li>{_e(x)}</li>" for x in xs) + "</ul>" if xs else f"<p class=muted>{empty}</p>"

    notes = "".join(
        f"<li>{_e(n.get('at'))} {_e(n.get('author') or 'reviewer')}"
        + (f' on <a href="#{_e(n["evidence_id"])}">{_e(n["evidence_id"])}</a>' if n.get("evidence_id") else "")
        + f": {_e(n.get('text'))}</li>" for n in b["review"]["notes"])
    rows = []
    for e in b["appendix"]:
        url = _safe(e["url"])
        src = (f'<a href="{_e(url)}" rel="noopener noreferrer" target="_blank">{_e(e["citation"] or e["source_type"])}</a>'
               if url else _e(e["citation"] or e["source_type"]))
        cited = f'<span class="{_e(e["cited"])}">{_e(e["cited"])}</span>' if e["cited"] else ""
        flags = "".join(f'<div class=against>{_e(f)}</div>' for f in e["scope_flags"])
        rows.append(f'<tr id="{_e(e["id"])}"><td class=id>{_e(e["id"])}</td><td>{_e(e["kind"])}<br>{cited}</td>'
                    f"<td>{src}<div class=muted>{_e(e['source_type'])} {_e(e['date'])}</div></td>"
                    f"<td>{_e(e['excerpt'])}{flags}<div class=muted>{_e(e['review'])}</div></td></tr>")
    changes = ""
    if b.get("changes"):
        changes = "<h2>Changes since the last version</h2>" + items(change_lines(b["changes"]), "")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Evidence brief: {_e(b['goal'])}</title><style>{CSS}</style></head>
<body><main>
<p class="mode {_e(b['mode'])}" role="note">{_e(b['mode_text'])} Run <code>{_e(b['run'])}</code>, made {_e(b['made_at'])}{', version ' + _e(b['version']) if b.get('version') else ''}.</p>
<h1>{_e(b['goal'])}</h1>
<section aria-labelledby="h-decision"><h2 id="h-decision">Decision</h2>
<p class=answer>{_e(d['label'])}</p><p>{_e(d['statement'])}</p>
{f"<p class=muted>Evidence status: {_e(d['evidence_status_text'])}</p>" if d.get('evidence_status_text') else ''}
{f"<p class=muted>{_e(d['note'])}</p>" if d.get('note') else ''}</section>
<section aria-labelledby="h-for"><h2 id="h-for">Main evidence</h2>{side(b['evidence_for'])}</section>
<section aria-labelledby="h-against"><h2 id="h-against">Counterevidence</h2>{side(b['evidence_against'])}</section>
<section aria-labelledby="h-review"><h2 id="h-review">Review status</h2><p>{_e(b['review']['status'])}</p>{'<ul>' + notes + '</ul>' if notes else ''}</section>
<section aria-labelledby="h-gaps"><h2 id="h-gaps">Gaps</h2>{items(b['gaps'], 'None recorded.')}</section>
<section aria-labelledby="h-change"><h2 id="h-change">What would change the conclusion</h2>{items(b['would_change'], 'Nothing named.')}</section>
{changes}
<section aria-labelledby="h-app"><h2 id="h-app">Evidence appendix</h2>
<label class=noprint>Search the evidence <input id=q class=search type=search aria-describedby="q-count"></label>
<p id="q-count" class="muted noprint" aria-live="polite">{len(b['appendix'])} items</p>
<table id=appendix><thead><tr><th scope=col>Id</th><th scope=col>Kind</th><th scope=col>Source</th><th scope=col>Excerpt and review</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></section>
</main><script>{SEARCH_JS}</script></body></html>
"""


EXPORTS = {"html": (to_html, "text/html"), "md": (to_markdown, "text/markdown"),
           "csv": (to_csv, "text/csv"), "json": (to_json, "application/json")}


def export(b: dict, fmt: str) -> tuple[str, str]:
    """(text, content type) for one export format."""
    if fmt not in EXPORTS:
        raise ValueError(f"export format must be one of {', '.join(EXPORTS)}")
    fn, ctype = EXPORTS[fmt]
    return fn(b), ctype


# ------------------------------------------------------------- refresh diff

def diff(old: dict, new: dict) -> dict:
    """What changed between two briefs, by evidence id."""
    a = {e["id"]: e for e in old.get("appendix") or []}
    b = {e["id"]: e for e in new.get("appendix") or []}
    changed = []
    for i in sorted(a.keys() & b.keys()):
        fields = [k for k in ("stance", "cited", "date", "excerpt", "scope_flags") if a[i].get(k) != b[i].get(k)]
        if fields:
            changed.append({"id": i, "fields": fields})
    oa, na = (old.get("decision") or {}).get("answer"), (new.get("decision") or {}).get("answer")
    return {"added": sorted(b.keys() - a.keys()), "removed": sorted(a.keys() - b.keys()), "changed": changed,
            "answer": {"from": oa, "to": na} if oa != na else None}


def change_lines(ch: dict) -> list[str]:
    if ch.get("alerts"):
        return [a["text"] for a in ch["alerts"]]
    out = []
    if ch.get("answer"):
        out.append(f"Answer changed from {ch['answer']['from']} to {ch['answer']['to']}")
    if ch.get("added"):
        out.append("New evidence: " + ", ".join(ch["added"]))
    if ch.get("removed"):
        out.append("No longer found: " + ", ".join(ch["removed"]))
    out += [f"{c['id']} changed: {', '.join(c['fields'])}" for c in ch.get("changed") or []]
    return out or ["No evidence changed."]


def enrich_changes(old: dict, new: dict, d: dict | None = None) -> dict:
    """Attach deterministic, severity-ranked change alerts to an evidence diff.

    Keeps the raw diff keys (added/removed/changed/answer) for compatibility and
    adds ``alerts``, ``counts`` and a one-line ``summary`` for watchlists and briefs.
    """
    d = dict(d if d is not None else diff(old, new))
    old_items = {e.get("id"): e for e in (old.get("appendix") or []) if isinstance(e, dict)}
    new_items = {e.get("id"): e for e in (new.get("appendix") or []) if isinstance(e, dict)}
    alerts: list[dict] = []

    def alert(kind: str, severity: str, text: str, ids: list[str] | None = None) -> None:
        alerts.append({"kind": kind, "severity": severity, "text": text, "ids": list(ids or [])})

    if d.get("answer"):
        alert("decision_changed", "high",
              f"Decision changed from {d['answer'].get('from') or 'none'} to {d['answer'].get('to') or 'none'}")
    for iid in d.get("added") or []:
        e = new_items.get(iid, {})
        typ = str(e.get("source_type") or "").lower()
        stance = str(e.get("stance") or "").lower()
        title = str(e.get("title") or e.get("citation") or iid)
        text = (title + " " + str(e.get("excerpt") or "")).lower()
        if typ in ("safety_label", "label") and any(w in text for w in (
                "boxed", "warning", "adverse", "toxicit", "serious", "safety")):
            alert("new_safety_signal", "high", f"New safety / label warning: {title} ({iid})", [iid])
        elif "approval" in typ:
            alert("new_approval", "high", f"New approval record: {title} ({iid})", [iid])
        elif stance in ("against", "opposes"):
            alert("new_counter_evidence", "high", f"New counter-evidence: {title} ({iid})", [iid])
        elif "trial" in typ:
            alert("new_trial_result", "medium", f"New trial record: {title} ({iid})", [iid])
        elif stance in ("for", "supports"):
            alert("new_supporting_evidence", "medium", f"New supporting evidence: {title} ({iid})", [iid])
        else:
            alert("new_evidence", "low", f"New evidence: {title} ({iid})", [iid])
    for iid in d.get("removed") or []:
        e = old_items.get(iid, {})
        title = str(e.get("title") or e.get("citation") or iid)
        alert("evidence_removed", "medium", f"No longer found: {title} ({iid})", [iid])
    for ch in d.get("changed") or []:
        iid = ch.get("id")
        e = new_items.get(iid) or old_items.get(iid) or {}
        fields = list(ch.get("fields") or [])
        title = str(e.get("title") or e.get("citation") or iid)
        if "stance" in fields:
            alert("stance_changed", "high", f"Stance changed: {title} ({iid})", [iid])
        if any(f in fields for f in ("excerpt", "date", "scope_flags")):
            source = (str(e.get("source_type") or "") + " " + title).lower()
            if any(w in source for w in ("label", "safety")):
                alert("safety_signal_changed", "high",
                      f"Safety / label record updated ({', '.join(fields)}): {title} ({iid})", [iid])
            else:
                alert("record_updated", "medium",
                      f"Record updated ({', '.join(fields)}): {title} ({iid})", [iid])
        if "cited" in fields and "stance" not in fields and not any(
                f in fields for f in ("excerpt", "date", "scope_flags")):
            alert("citation_changed", "low",
                  f"Cited usage changed ({', '.join(fields)}): {title} ({iid})", [iid])
    order = {"high": 0, "medium": 1, "low": 2}
    alerts.sort(key=lambda a: order.get(a.get("severity"), 3))
    d["alerts"] = alerts
    d["counts"] = {"added": len(d.get("added") or []), "removed": len(d.get("removed") or []),
                   "changed": len(d.get("changed") or []), "alerts": len(alerts)}
    d["summary"] = ("; ".join(a["text"] for a in alerts[:3])
                    + (f" (+{len(alerts) - 3} more)" if len(alerts) > 3 else "")) if alerts else "No evidence changed."
    return d
