"use strict";
// Hosted preview only: stands in for the local server and replays a recorded
// real run (static/replay.json) through the same page, sped up.
window.MyceliaReplay = (() => {
  const SPEED = Math.max(1, Math.min(20, +new URLSearchParams(location.search).get("speed") || 4));
  let data = null, clock = 0, last = 0, running = false, paused = false, started = false;
  const $ = (id) => document.getElementById(id);
  // The main site's access dialog. Mycelia is in private preview, so the
  // install command alone would not work for a visitor.
  const ACCESS_URL = "https://mycelia-livid.vercel.app/#access";

  async function load() {
    if (!data) data = await (await fetch("/static/replay.json")).json();
    return data;
  }
  function now() {
    if (running && !paused) { const t = performance.now(); clock += (t - last) / 1000 * SPEED; last = t; }
    return clock;
  }
  function reset() { clock = 0; last = performance.now(); running = true; paused = false; started = true; }

  function state(t) {
    const done = t >= data.duration;
    if (done) running = false;
    let budget = { calls: 0, subscription: true, spent_usd: 0, budget_usd: 5 }, active = {}, verdicts = { admit: 0, defer: 0, reject: 0 };
    for (const e of data.events) {
      if (e.t > t) break;
      if (e.kind === "_budget") budget = e.data;
      if (e.kind === "job_start") active[e.job.id] = e.job;
      if (e.kind === "job_done") delete active[e.job.id];
      if (e.kind === "verdict") verdicts[e.data.verdict]++;
    }
    return { cycle: 1, max_cycles: data.max_cycles, phase: done ? "finished" : Object.keys(active).length ? "working" : "reviewing",
      running: !done, paused, failed: false, active: Object.values(active), queued: 0, budget, verdicts,
      stop_reason: done ? "cycle limit reached" : "", report: done };
  }

  async function api(path, body) {
    await load();
    const url = new URL(path, location.href);
    if (url.pathname === "/api/state") return { providers: [], runs: [] };
    if (url.pathname === "/api/run") { reset(); return { run: data.run, goal: data.goal }; }
    if (url.pathname === "/api/events") {
      if (!started) return { run: null, events: [], next: 0 };
      const t = now(), since = +url.searchParams.get("since") || 0;
      const visible = data.events.filter((e) => e.t <= t);
      const events = visible.slice(since).filter((e) => !e.kind.startsWith("_"));
      return { run: data.run, goal: data.goal, mode: "replay", provider: data.provider,
        events, next: visible.length, state: state(t) };
    }
    if (url.pathname === "/api/findings") {
      const t = now();
      return { findings: data.findings.filter((f) => f.t <= t) };
    }
    if (url.pathname === "/api/control") {
      const a = body.action;
      if (a === "pause") { now(); paused = true; return { message: "Replay paused." }; }
      if (a === "resume") { last = performance.now(); paused = false; return { message: "Replay resumed." }; }
      if (a === "stop") { clock = data.duration; return { message: "Skipped to the end." }; }
      return { message: "This is a recording. Install Mycelia to steer a live run." };
    }
    throw new Error("not available in the preview");
  }

  // Start screen for the preview: the recorded question, a play button, and how to run your own.
  async function intro() {
    await load();
    $("goal").value = data.goal;
    $("prompt-text").placeholder = data.goal + "   (press Enter to replay)";
    $("goal").readOnly = true;
    $("provider").hidden = true;
    $("go").textContent = "Play";
    const d = data.recorded;
    const when = d && d.length === 8 ? new Date(+d.slice(0, 4), +d.slice(4, 6) - 1, +d.slice(6, 8))
      .toLocaleDateString(undefined, { day: "numeric", month: "long", year: "numeric" }) : "";
    const tryLine = document.querySelector(".try");
    tryLine.textContent = "";
    const p1 = document.createElement("span");
    p1.textContent = `A real run, recorded${when ? " on " + when : ""} with ChatGPT and live PubMed, ClinicalTrials.gov and Open Targets, replayed ${SPEED}× faster. Mycelia is in private preview: `;
    tryLine.append(p1, accessLink("request access to run your own questions"));
    tryLine.classList.add("replay-note");
    const r = document.querySelector(".welcome-r");
    if (r) {
      r.textContent = "";
      for (const [cls, t] of [["acc", "A recorded real run"], ["", `Recorded${when ? " " + when : ""} with ChatGPT and live`], ["", "PubMed, ClinicalTrials.gov and Open Targets."], ["", `Press Enter to replay it ${SPEED}× faster.`], ["acc", "Run your own"], ["", "Mycelia is in private preview."]]) {
        const sp = document.createElement("span"); if (cls) sp.className = cls; sp.textContent = t; r.append(sp);
      }
      const sp = document.createElement("span"); sp.append(accessLink("Request access ↗")); r.append(sp);
    }
    document.querySelector("footer").textContent = "Preview: a recorded run. Mycelia is in private preview.";
    $("ask").addEventListener("submit", () => { $("steer-text").placeholder = "Steering works in the installed app"; }, { once: true });
  }

  function accessLink(text) {
    const a = document.createElement("a");
    a.href = ACCESS_URL; a.target = "_blank"; a.rel = "noopener"; a.textContent = text;
    return a;
  }

  return { api, reset, intro };
})();
