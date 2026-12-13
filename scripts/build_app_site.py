"""Build the hosted preview of `mycelia --ui`: a static page that replays a real run.

    python scripts/build_app_site.py RUN_DIR TRANSCRIPT

RUN_DIR is a finished run (events.jsonl, report.html). TRANSCRIPT is the
`--plain` terminal output of that same run; it supplies the tool calls, which
events.jsonl does not log. Writes web-app/playful and web-app/serious, one
Vercel project each.

What is replayed is real: the question, plan, jobs, every tool call in order,
every finding with its verdict, score and source, the model-call counts and
the report. Two things are reconstructed: tool calls carry no timestamps, so
they are spread evenly between the job timestamps around them, and the plan
line is the transcript's, which the terminal cut at its width.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "mycelia" / "webui_static"
OUT = ROOT / "web-app"

CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'none'; object-src 'none'")
REPORT_CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'"


def build_replay(run: Path, transcript: Path) -> dict:
    log = [json.loads(line) for line in (run / "events.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    lines = transcript.read_text(encoding="utf-8").splitlines()
    t0 = log[0]["at"]
    goal = log[0]["goal"]
    questions = {r["id"]: r["text"] for r in log if r["kind"] == "question_open"}
    jobs = {r["id"]: r for r in log if r["kind"] == "job_end"}
    cycle_start = next(r["at"] for r in log if r["kind"] == "cycle_start")
    plan = next((l.split("⎿ plan", 1)[1].strip() for l in lines if "⎿ plan" in l), "")
    seeds = [r for r in log if r["kind"] == "question_open" and r.get("origin") == "seed"]

    ev = []
    def add(at, kind, text="", job=None, data=None):
        rec = {"t": round(at - t0, 3), "kind": kind, "text": text, "job": job}
        if data is not None:
            rec["data"] = data
        ev.append(rec)

    def job_ref(jid):
        j = jobs[jid]
        return {"id": jid, "role": j["role"], "objective": questions.get(j.get("question"), "")}

    add(t0 + 0.2, "boot", "seeding frontier from goal")
    add(seeds[-1]["at"] if seeds else cycle_start, "seeded", f"{len(seeds)} opening questions")
    add(cycle_start, "cycle", "cycle 1")
    dispatch = cycle_start + 6.0
    add(dispatch - 0.5, "plan", plan + ("…" if plan and not plan.endswith(".") else ""))
    for k, jid in enumerate(sorted(jobs)):
        add(dispatch + 0.15 * k, "job_start", job_ref(jid)["objective"], job_ref(jid))

    # Tool calls, in transcript order, assigned to the open job of the same role
    # that still has calls left; anchored between the job completions around them.
    calls = {jid: int(re.search(r"(\d+) tool call", l).group(1))
             for l in lines for jid in [m.group(1) for m in [re.search(r"✓ (job-\d+)", l)] if m]}
    left = dict(calls)
    open_jobs = set(jobs)
    segment, anchor = [], dispatch + 0.8

    def flush(until):
        nonlocal anchor
        step = (until - anchor) / (len(segment) + 1)
        for i, (jid, tool) in enumerate(segment, 1):
            add(anchor + i * step, "job_tool", tool, job_ref(jid))
        segment.clear()
        anchor = until

    for l in lines:
        m = re.match(r"\s*↳ (\w+)\s+(\w+)\(", l)
        if m:
            role, tool = m.groups()
            cands = sorted((j for j in open_jobs if jobs[j]["role"] == role and left.get(j, 0) > 0),
                           key=lambda j: jobs[j]["at"])
            if cands:
                left[cands[0]] -= 1
                segment.append((cands[0], tool))
            continue
        m = re.search(r"✓ (job-\d+)", l)
        if m and m.group(1) in jobs:
            jid = m.group(1)
            flush(jobs[jid]["at"] - 0.3)
            open_jobs.discard(jid)
            j = jobs[jid]
            add(j["at"], "job_done", f"{len(j['artifacts'])} artifacts", job_ref(jid))
            add(j["at"] + 0.01, "_budget", data=j["budget"])

    arts = {r["id"]: r for r in log if r["kind"] == "artifact"}
    findings = []
    for r in log:
        if r["kind"] != "verdict":
            continue
        a = arts.get(r["id"], {})
        add(r["at"], "verdict", f"{r['id']} {r['verdict']}",
            data={"verdict": r["verdict"], "artifact": r["id"], "title": a.get("title", r["id"]),
                  "score": r["score"], "reason": r["reason"]})
        prov = a.get("provenance") or {}
        data = a.get("data") or {}
        findings.append({"t": round(r["at"] - t0, 3), "id": r["id"], "title": a.get("title", r["id"]),
                         "verdict": r["verdict"], "score": round(r["score"], 2), "reason": r["reason"],
                         "summary": str(data.get("summary") or data.get("text") or "")[:600],
                         "tool": prov.get("tool", ""), "source": prov.get("source", ""),
                         "role": prov.get("agent", "")})
    end = next(r for r in log if r["kind"] == "cycle_end")
    stop = next(r for r in log if r["kind"] == "run_stop")
    add(end["at"], "cycle_done", "cycle 1 complete")
    add(end["at"] + 0.01, "_budget", data=end["budget"])
    add(stop["at"], "report", "report.html")
    add(stop["at"] + 0.05, "stopped", stop.get("reason", "stopped"))
    ev.sort(key=lambda e: e["t"])
    return {"run": run.name, "goal": goal, "provider": "codex", "recorded": run.name[:8],
            "duration": ev[-1]["t"], "max_cycles": 1, "events": ev, "findings": findings}


def vercel_json() -> dict:
    common = [{"key": "X-Content-Type-Options", "value": "nosniff"},
              {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"}]
    return {"outputDirectory": ".", "cleanUrls": False,
            "headers": [
                {"source": "/(.*)", "headers": common + [{"key": "Content-Security-Policy", "value": CSP}]},
                {"source": "/runs/(.*)", "headers": common + [{"key": "Content-Security-Policy", "value": REPORT_CSP}]},
            ]}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    run, transcript = Path(argv[0]), Path(argv[1])
    data = build_replay(run, transcript)
    for theme in ("playful", "serious"):
        d = OUT / theme
        # Keep the Vercel project link (.vercel) and its .gitignore.
        if d.exists():
            for child in d.iterdir():
                if child.name not in (".vercel", ".gitignore"):
                    shutil.rmtree(child) if child.is_dir() else child.unlink()
        d.mkdir(parents=True, exist_ok=True)
        (d / ".gitignore").write_text(".vercel\n.env*.local\n", encoding="utf-8")
        (d / "static").mkdir(parents=True)
        (d / "runs" / data["run"]).mkdir(parents=True)
        for f in STATIC.iterdir():
            if f.name != "index.html":
                shutil.copy(f, d / "static" / f.name)
        page = (STATIC / "index.html").read_text(encoding="utf-8")
        page = page.replace("__TOKEN__", "").replace("__THEME__", theme)
        page = page.replace('<script src="/static/app.js" defer></script>',
                            '<meta name="mycelia-mode" content="replay">\n<meta name="robots" content="noindex">\n'
                            '<script src="/static/replay.js" defer></script>\n<script src="/static/app.js" defer></script>')
        (d / "index.html").write_text(page, encoding="utf-8")
        (d / "static" / "replay.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        shutil.copy(run / "report.html", d / "runs" / data["run"] / "report.html")
        (d / "vercel.json").write_text(json.dumps(vercel_json(), indent=2) + "\n", encoding="utf-8")
    print(f"{len(data['events'])} events, {len(data['findings'])} findings, {data['duration']:.0f} s recorded")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
