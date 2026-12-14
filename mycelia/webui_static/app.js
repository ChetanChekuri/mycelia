"use strict";
(() => {
  const meta = (name) => (document.querySelector(`meta[name="${name}"]`) || {}).content || "";
  const TOKEN = meta("mycelia-token");
  const REPLAY = meta("mycelia-mode") === "replay";
  const replay = window.MyceliaReplay;
  const $ = (id) => document.getElementById(id);

  // ---------------------------------------------------------------- theme
  // playful: yellow, bouncy, full mascot. serious: dark, muted, still mascot.
  const PALETTES = {
    playful: { sun: "#ffd020", ink: "#11120f", mint: "#87e5a9", cream: "#f6f3e8", red: "#f0625e", mute: "#8d8c82", line: "#2c2d27", node: "#26271f", nodeDone: "#2f3a2f", edge: "#44453c", bin: "#1c1d19" },
    serious: { sun: "#d9b44a", ink: "#0b0c09", mint: "#7fbf96", cream: "#e7e4d8", red: "#cf6a60", mute: "#7c7b72", line: "#23241d", node: "#1a1b15", nodeDone: "#1d241f", edge: "#33342b", bin: "#0e0f0b" },
  };
  const C = {}, VC = {};
  let THEME = "playful";
  function setTheme(name, save) {
    THEME = PALETTES[name] ? name : "playful";
    Object.assign(C, PALETTES[THEME]);
    Object.assign(VC, { admit: C.mint, defer: C.sun, reject: C.red });
    document.documentElement.dataset.theme = THEME;
    if ($("theme")) $("theme").textContent = THEME === "serious" ? "Playful" : "Serious";
    if (save) try { localStorage.setItem("mycelia-theme", THEME); } catch (e) { /* storage off */ }
    if (typeof drawScores === "function" && $("run").hidden === false) { drawScores(); drawCycles(); drawGauge(lastBudget, lastState); }
  }
  let saved = null;
  try { saved = localStorage.getItem("mycelia-theme"); } catch (e) { /* storage off */ }
  const fromUrl = new URLSearchParams(location.search).get("theme");
  let lastBudget = null, lastState = null;
  // The serious version is fixed: no switch, no saved or URL override.
  const LOCKED = meta("mycelia-theme") === "serious";
  setTheme(LOCKED ? "serious" : (fromUrl || saved || meta("mycelia-theme")), false);
  if (LOCKED) $("theme").remove();
  else $("theme").addEventListener("click", () => setTheme(THEME === "serious" ? "playful" : "serious", true));
  const ROLES = ["literature", "clinical", "target", "structure", "chem", "compute"];
  const GRID = ["....YYYYYY....", "....YYYYYY....", "..YYWWYYYYYY..", "..YYWWYYYYYY..",
    ".YYYYYYYYWWYY.", ".YYYYYYYYWWYY.", "YYYYYYYYYYYYYY", "YYYYYYYYYYYYYY",
    "...WWKWWKWW...", "...WWKWWKWW...", "....WWWWWW....", "....WWWWWW...."];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ------------------------------------------------------------------ api
  async function api(path, body) {
    if (REPLAY) return replay.api(path, body);
    const opt = { headers: { "X-Mycelia-Token": TOKEN } };
    if (body) { opt.method = "POST"; opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(body); }
    const r = await fetch(path, opt);
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.error || r.statusText);
    return data;
  }

  // ---------------------------------------------------------------- state
  let since = 0, polling = null, live = false, runName = null, cycle = 0;
  let verdicts = [];                 // {verdict, score, cycle}
  let findingsDue = false;

  function setStatus(state, text) { $("status").dataset.state = state; $("status-text").textContent = text; }

  // ----------------------------------------------------------- transcript
  // The serious theme shows the run as a transcript with a prompt at the bottom.
  function line(cls, text, extra) {
    const box = $("log");
    const stick = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
    const d = document.createElement("div");
    d.className = cls;
    if (extra && extra.bold) { const b = document.createElement("b"); b.textContent = extra.bold; d.append(b, " "); }
    d.append(text);
    if (extra && extra.link) { d.append(" "); const a = document.createElement("a"); a.href = extra.link; a.target = "_blank"; a.rel = "noopener"; a.textContent = extra.linkText; d.append(a); }
    box.append(d);
    while (box.children.length > 1500) box.children[1].remove();
    if (stick) box.scrollTop = box.scrollHeight;
    return d;
  }
  const said = (t) => line("u", t);
  const note = (t) => line("s", t);
  let lastToolJob = null;

  const NICE = { codex: "ChatGPT (Codex)", mock: "Mock model", ollama: "Ollama (local)" };
  const nice = (p) => NICE[p] || p[0].toUpperCase() + p.slice(1);
  // ChatGPT model and effort chosen in the picker. Remembered on this device.
  let CODEX = null;
  const choice = { model: "", effort: "" };
  try { Object.assign(choice, JSON.parse(localStorage.getItem("mycelia-model") || "{}")); } catch (_) {}
  const saveChoice = () => { try { localStorage.setItem("mycelia-model", JSON.stringify(choice)); } catch (_) {} };
  const modelName = (id) => ((CODEX && CODEX.models.find((m) => m.id === id)) || { name: id }).name;
  const effortsFor = (id) => ((CODEX && CODEX.models.find((m) => m.id === id)) || { efforts: ["low", "medium", "high", "xhigh", "max", "ultra"] }).efforts;
  function modelLabel(p) {
    if (p !== "codex") return nice(p);
    return `ChatGPT · ${modelName(choice.model)} · ${choice.effort} effort`;
  }
  function showModel() {
    const p = $("provider").value || "mock";
    $("welcome-model").textContent = REPLAY ? "Recorded run · ChatGPT" : `Model: ${modelLabel(p)} · /model to change`;
    if (!live) $("prompt-tag").textContent = REPLAY ? "replay" : (p === "codex" ? modelName(choice.model) : nice(p));
    $("model-btn").textContent = p === "codex" ? `${modelName(choice.model)} · ${choice.effort}` : "Model";
    $("model-btn").hidden = REPLAY;
  }

  // ------------------------------------------------------------ /model picker
  // Like Claude Code: a list with the current choice ticked. ↑ ↓ move,
  // ← → change effort, Enter chooses, Esc closes. Rows are also clickable.
  let picker = null;
  function pickerRows() {
    const rows = [];
    if (CODEX && $("provider").querySelector('option[value="codex"]:not([disabled])'))
      for (const m of CODEX.models) rows.push({ provider: "codex", model: m.id, title: m.name, sub: m.note ? `${m.id} · ${m.note}` : m.id, about: m.about });
    for (const o of $("provider").options)
      if (o.value !== "codex" && !o.disabled) rows.push({ provider: o.value, model: "", title: nice(o.value), sub: o.value === "mock" ? "simulated, no account" : "" });
    return rows;
  }
  function closePicker() { if (picker) { picker.el.remove(); picker = null; } }
  function openPicker() {
    if (REPLAY) return note("The preview replays a recorded run. Install Mycelia to choose a model.");
    closePicker();
    const rows = pickerRows();
    if (!rows.length) return note("No model is ready. Set one up first.");
    const cur = $("provider").value;
    let at = Math.max(0, rows.findIndex((r) => r.provider === cur && (cur !== "codex" || r.model === choice.model)));
    const el = document.createElement("div");
    el.className = "picker"; el.setAttribute("role", "listbox"); el.setAttribute("aria-label", "Select model");
    picker = { el, rows, at, effort: choice.effort };
    renderPicker();
    if (THEME === "serious") { $("log").append(el); $("prompt-text").focus(); }
    else { $("ask").after(el); el.tabIndex = -1; el.focus(); }
    el.scrollIntoView({ block: "nearest" });
  }
  function renderPicker() {
    const { el, rows, at } = picker;
    el.textContent = "";
    const h = document.createElement("div"); h.className = "picker-head";
    h.textContent = live ? "Select model · applies from the next model call" : "Select model";
    el.append(h);
    rows.forEach((r, i) => {
      const row = document.createElement("div");
      const current = r.provider === $("provider").value && (r.provider !== "codex" || r.model === choice.model);
      row.className = "picker-row" + (i === at ? " on" : "");
      row.setAttribute("role", "option"); row.setAttribute("aria-selected", String(i === at));
      const n = document.createElement("span"); n.className = "n"; n.textContent = `${i === at ? "❯" : " "} ${i + 1}.`;
      const t = document.createElement("span"); t.className = "t"; t.textContent = r.title;
      const sub = document.createElement("span"); sub.className = "sub"; sub.textContent = r.sub;
      if (r.about) row.title = r.about;
      const tick = document.createElement("span"); tick.className = "tick"; tick.textContent = current ? "✓" : "";
      row.append(n, t, sub, tick);
      row.addEventListener("click", () => { picker.at = i; choosePicker(); });
      el.append(row);
    });
    const r = rows[at];
    const foot = document.createElement("div"); foot.className = "picker-foot";
    if (r.provider === "codex") {
      const levels = effortsFor(r.model);
      if (!levels.includes(picker.effort)) picker.effort = levels.includes("high") ? "high" : levels[0];
      const lab = document.createElement("span"); lab.textContent = "Effort ";
      foot.append(lab);
      levels.forEach((lv) => {
        const b = document.createElement("button"); b.type = "button";
        b.className = "effort" + (lv === picker.effort ? " on" : ""); b.textContent = lv;
        b.addEventListener("click", () => { picker.effort = lv; renderPicker(); });
        foot.append(b);
      });
      const k = document.createElement("span"); k.className = "keys"; k.textContent = "← → effort · ↑ ↓ model · Enter choose · Esc close";
      foot.append(k);
    } else {
      foot.textContent = "↑ ↓ choose · Enter confirm · Esc close";
    }
    el.append(foot);
  }
  async function choosePicker() {
    const r = picker.rows[picker.at], effort = picker.effort;
    closePicker();
    await applyModel(r.provider, r.model, r.provider === "codex" ? effort : "");
  }
  async function applyModel(provider, model, effort) {
    if (live) {
      if (provider !== $("provider").value) return note("Stop the run to switch provider. You can change ChatGPT model and effort while it runs.");
      try {
        if (model && model !== choice.model) note((await api("/api/control", { action: "model", text: model })).message);
        if (effort && effort !== choice.effort) note((await api("/api/control", { action: "effort", text: effort })).message);
      } catch (e) { return note(e.message); }
    }
    $("provider").value = provider;
    if (provider === "codex") { if (model) choice.model = model; if (effort) choice.effort = effort; saveChoice(); }
    showModel();
    if (!live) note(`Model set to ${modelLabel(provider)}.`);
  }
  document.addEventListener("keydown", (e) => {
    if (!picker) return;
    const n = picker.rows.length, r = picker.rows[picker.at];
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { picker.at = (picker.at + (e.key === "ArrowDown" ? 1 : n - 1)) % n; renderPicker(); }
    else if ((e.key === "ArrowLeft" || e.key === "ArrowRight") && r.provider === "codex") {
      const lv = effortsFor(r.model), i = lv.indexOf(picker.effort);
      picker.effort = lv[Math.max(0, Math.min(lv.length - 1, i + (e.key === "ArrowRight" ? 1 : -1)))]; renderPicker();
    }
    else if (e.key === "Enter" && !(e.target.value || "").trim()) { choosePicker(); }
    else if (e.key === "Escape") { closePicker(); }
    else return;
    e.preventDefault(); e.stopPropagation();
  }, true);
  $("welcome-model").addEventListener("click", () => openPicker());
  $("model-btn").addEventListener("click", () => (picker ? closePicker() : openPicker()));

  const HELP = [
    "/demo          offline demo, no account needed",
    "/sample        three records checked with ChatGPT",
    "/model         pick the model and effort (↑ ↓ ← →)",
    "/model NAME    switch directly: " , "",
    "/effort LEVEL  ChatGPT effort: low, medium, high, xhigh, max, ultra",
    "/pause /resume /stop   control a run",
    "/report        open the latest report",
    "/new           clear and ask a new question",
    "/theme         switch to the playful look",
  ].filter((h) => !(LOCKED && h.startsWith("/theme")));
  async function command(text) {
    const [cmd, ...rest] = text.slice(1).split(/\s+/);
    const arg = rest.join(" ").trim();
    switch (cmd.toLowerCase()) {
      case "help": case "?": {
        const names = [...$("provider").options].filter((o) => !o.disabled).map((o) => o.value).join(", ");
        HELP.forEach((h) => h && note(h.endsWith(": ") ? h + (names || "none ready") : h));
        return;
      }
      case "demo": if (REPLAY) return note("The preview replays a recorded run. Press Enter to play it."); return start({ mode: "demo" });
      case "sample": if (REPLAY) return note("The preview replays a recorded run. Press Enter to play it."); return start({ mode: "sample" });
      case "model": {
        if (!arg) return openPicker();
        const rows = pickerRows();
        const want = arg.toLowerCase();
        const row = /^\d+$/.test(want) ? rows[+want - 1]
          : rows.find((r) => r.model.toLowerCase() === want || r.title.toLowerCase() === want || (!r.model && r.provider === want))
            || (want === "codex" || want === "chatgpt" ? rows.find((r) => r.provider === "codex") : null);
        if (!row) {
          const opt = [...$("provider").options].find((o) => o.value === want);
          if (opt && opt.disabled) return note(`${nice(opt.value)} needs setup first: ${opt.textContent.split(" · ")[1]}.`);
          return note(`Unknown model ${arg}. Type /model to see the list.`);
        }
        return applyModel(row.provider, row.model || (row.provider === "codex" ? choice.model : ""), row.provider === "codex" ? choice.effort : "");
      }
      case "effort": {
        if ($("provider").value !== "codex") return note("Effort applies to ChatGPT only. Choose it with /model.");
        const levels = effortsFor(choice.model);
        if (!arg) return note(`Effort: ${choice.effort}. Options: ${levels.join(", ")}. Higher is slower and uses more of your plan.`);
        if (!levels.includes(arg.toLowerCase())) return note(`${modelName(choice.model)} supports ${levels.join(", ")}.`);
        return applyModel("codex", choice.model, arg.toLowerCase());
      }
      case "pause": case "resume": case "stop":
        if (!live) return note("No run in progress.");
        return control(cmd.toLowerCase()).then(() => note($("steer-msg").textContent));
      case "report":
        if (!$("report").hidden) { window.open($("report").href, "_blank", "noopener"); return note("Report opened in a new tab."); }
        return note(live ? "The report is written when the run finishes." : "No report yet.");
      case "new": {
        if (live) return note("Stop the current run first: /stop");
        [...$("log").children].slice(1).forEach((n) => n.remove());
        $("new").click(); return;
      }
      case "theme": if (LOCKED) break; setTheme(THEME === "serious" ? "playful" : "serious", true); return;
      default: note(`Unknown command /${cmd}. Type /help.`);
    }
  }

  $("prompt").addEventListener("submit", (e) => {
    e.preventDefault();
    const input = $("prompt-text");
    const text = input.value.trim();
    if (!text && !REPLAY) return;
    input.value = "";
    if (text.startsWith("/")) { said(text); command(text); return; }
    if (live) {
      said(text);
      control("steer", text).then(() => note($("steer-msg").textContent));
      net.burst();
      return;
    }
    if (REPLAY) { start({ mode: "live", goal: $("goal").value }); return; }
    start({ mode: "live", goal: text, provider: $("provider").value });
  });

  // ---------------------------------------------------------------- start
  async function loadState() {
    const s = await api("/api/state");
    const sel = $("provider");
    sel.textContent = "";
    let pick = null;
    for (const p of s.providers) {
      const o = document.createElement("option");
      o.value = p.name;
      const nice = { codex: "ChatGPT (Codex)", mock: "Mock model", ollama: "Ollama (local)" }[p.name] || p.name[0].toUpperCase() + p.name.slice(1);
      o.textContent = p.ready ? nice : `${nice} · ${p.needs}`;
      o.disabled = !p.ready;
      sel.append(o);
      if (p.ready && !pick && p.name !== "mock" && p.name !== "ollama") pick = p.name;
    }
    sel.value = pick || "mock";
    CODEX = s.providers.find((p) => p.name === "codex") || null;
    if (CODEX) {
      CODEX.models = CODEX.models || [];
      if (!CODEX.models.some((m) => m.id === choice.model)) choice.model = CODEX.default_model;
      if (!effortsFor(choice.model).includes(choice.effort)) choice.effort = CODEX.default_effort;
    }
    sel.onchange = showModel;
    showModel();
    const ul = $("runs");
    ul.textContent = "";
    for (const r of s.runs.slice(0, 8)) {
      const li = document.createElement("li");
      const span = document.createElement("span");
      span.textContent = r.goal || r.name;
      li.append(span);
      if (r.report) {
        const a = document.createElement("a");
        a.href = `/runs/${encodeURIComponent(r.name)}/report.html`; a.target = "_blank"; a.rel = "noopener";
        a.textContent = "Report";
        li.append(a);
      }
      ul.append(li);
    }
    $("past").hidden = !s.runs.length;
  }

  async function start(body) {
    if (body.mode === "live" && body.provider === "codex") Object.assign(body, { model: choice.model, effort: choice.effort });
    closePicker();
    $("start-err").textContent = "";
    $("go").disabled = true;
    try {
      const r = await api("/api/run", body);
      openRun(r, body);
    } catch (e) {
      $("start-err").textContent = e.message;
    } finally { $("go").disabled = false; }
  }

  $("ask").addEventListener("submit", (e) => {
    e.preventDefault();
    const goal = $("goal").value.trim();
    if (!goal) { $("start-err").textContent = "Type a question, or try the demo."; $("goal").focus(); return; }
    start({ mode: "live", goal, provider: $("provider").value });
  });
  $("demo").addEventListener("click", () => start({ mode: "demo" }));
  $("sample").addEventListener("click", () => start({ mode: "sample" }));

  function openRun(r, body) {
    if (REPLAY) replay.reset();
    said(r.goal);
    line("m", { demo: "Offline demo with sample records.", sample: "ChatGPT sample: three records.", live: REPLAY ? "Replaying a recorded run." : `Working on it with ${modelLabel(body.provider || "mock")}.` }[body.mode] || "Started.");
    lastToolJob = null;
    $("prompt-tag").textContent = "running";
    $("prompt-hint").textContent = "Type to steer the agents · /pause · /stop · /help";
    $("prompt-text").placeholder = REPLAY ? "This is a recording: steering works in the installed app" : "Steer the agents, e.g. focus on phase 3 trials";
    runName = r.run; since = 0; live = true; cycle = 0; verdicts = [];
    net.reset(); flow.reset();
    $("run-goal").textContent = r.goal;
    $("run-meta").textContent = REPLAY ? "Recorded run · replay" : { demo: "Offline demo", sample: "ChatGPT sample", live: "Live run", replay: "Live run" }[body.mode] || "Run";
    $("findings").innerHTML = '<p class="empty">Evidence cards appear as the critic reviews them.</p>';
    ["n-admit", "n-defer", "n-reject"].forEach((id) => { $(id).textContent = "0"; });
    $("total").textContent = "0 reviewed";
    $("ticker").textContent = "";
    $("steer-msg").textContent = "";
    $("start").hidden = true; $("past").hidden = true; $("run").hidden = false;
    $("report").hidden = true; $("new").hidden = true;
    $("pause").hidden = false; $("stop").hidden = false; $("pause").textContent = "Pause";
    $("steer").hidden = false;
    setStatus("running", "Running");
    drawScores(); drawCycles(); drawGauge({ spent_usd: 0, budget_usd: 5, calls: 0 }, null);
    clearInterval(polling);
    polling = setInterval(poll, 450);
    poll();
  }

  $("new").addEventListener("click", () => {
    $("run").hidden = true; $("start").hidden = false;
    setStatus("idle", "Ready");
    $("prompt-hint").textContent = "Enter to ask · / for commands";
    loadState().catch(() => {});
    $("goal").focus();
  });

  // -------------------------------------------------------------- control
  async function control(action, text) {
    try {
      const r = await api("/api/control", { action, text });
      $("steer-msg").textContent = r.message;
    } catch (e) { $("steer-msg").textContent = e.message; }
  }
  $("pause").addEventListener("click", () => {
    const paused = $("pause").textContent === "Resume";
    control(paused ? "resume" : "pause");
  });
  $("stop").addEventListener("click", () => { control("stop"); $("stop").disabled = true; });
  $("steer").addEventListener("submit", (e) => {
    e.preventDefault();
    const t = $("steer-text").value.trim();
    if (!t) return;
    control("steer", t).then(() => { $("steer-text").value = ""; });
    net.burst();
  });

  // ----------------------------------------------------------------- poll
  let busy = false;
  async function poll() {
    if (busy) return;
    busy = true;
    try {
      const d = await api(`/api/events?since=${since}`);
      since = d.next;
      for (const ev of d.events) handle(ev);
      if (d.state) update(d);
      if (findingsDue) { findingsDue = false; loadFindings(); }
    } catch (e) { /* server busy or stopped; try again next tick */ }
    busy = false;
  }

  const tick = [];
  function say(text) {
    tick.push(text); while (tick.length > 2) tick.shift();
    $("ticker").textContent = tick.join("\n");
  }

  function transcript(ev) {
    const role = ev.job && ev.job.role;
    switch (ev.kind) {
      case "seeded": line("m", ev.text, { bold: "Questions" }); break;
      case "cycle": line("m work", "", { bold: `Cycle ${ev.text.replace(/\D+/g, "")}` }); break;
      case "plan": line("m", "", { bold: "Plan" }); note(ev.text); break;
      case "job_start": line("m work", ev.job.objective, { bold: role }); lastToolJob = ev.job.id; break;
      case "job_tool": {
        const d = note(ev.text.split("(")[0] + (lastToolJob === ev.job.id ? "" : `   ${role} · ${ev.job.id}`));
        d.classList.add("tight"); lastToolJob = ev.job.id; break;
      }
      case "job_done": line("m ok", ev.text, { bold: `${role} done` }); lastToolJob = null; break;
      case "job_fail": case "job_cancelled": line("m err", ev.text, { bold: `${role} ${ev.kind === "job_fail" ? "failed" : "cancelled"}` }); break;
      case "verdict": {
        const v = ev.data || {};
        const name = { admit: "Admitted", defer: "Deferred", reject: "Rejected" }[v.verdict] || v.verdict;
        line(`m ${v.verdict}`, `${v.title}  ${(+v.score || 0).toFixed(2)}`, { bold: name });
        if (v.reason) note(v.reason);
        break;
      }
      case "steer_applied": case "focus": line("m work", ev.text, { bold: "Direction applied" }); break;
      case "ask_answer": line("m", ev.text, { bold: "Answer" }); break;
      case "error": line("m err", ev.text, { bold: "Problem" }); break;
      case "cycle_done": line("m ok", ev.text); break;
      case "conclusion": {
        const d = ev.data || {};
        const label = { supported: "Supported", not_supported: "Not supported", not_applicable: "Not a yes/no question" }[d.answer] || "Unclear";
        const cls = d.answer === "supported" ? "m ok" : d.answer === "not_supported" ? "m err" : "m";
        line(cls, d.statement || d.reason || "", { bold: `Conclusion: ${label}` });
        if (d.status === "downgraded") note(`Proposed ${d.proposed}, downgraded: ${d.reason}`);
        break;
      }
      case "model_change": line("m", ev.text, { bold: "Model" }); break;
      case "stopped": line("m", ev.text, { bold: "Stopped" }); break;
    }
  }

  function handle(ev) {
    transcript(ev);
    const role = ev.job && ev.job.role;
    switch (ev.kind) {
      case "cycle": cycle = parseInt(ev.text.replace(/\D+/g, ""), 10) || cycle + 1; net.pulse(); say(`Cycle ${cycle} started`); break;
      case "plan": say("Plan: " + ev.text); net.pulse(); break;
      case "seeded": say(ev.text); net.pulse(); break;
      case "job_start": net.start(ev.job); say(`${role}: ${ev.job.objective}`); break;
      case "job_tool": net.tool(ev.job, ev.text.split("(")[0]); break;
      case "job_done": net.done(ev.job, true); break;
      case "job_fail": case "job_cancelled": net.done(ev.job, false); break;
      case "verdict": {
        const v = ev.data || {};
        verdicts.push({ verdict: v.verdict, score: +v.score || 0, cycle, title: v.title });
        flow.drop(v.verdict);
        bump(`n-${v.verdict}`, verdicts.filter((x) => x.verdict === v.verdict).length);
        $("total").textContent = `${verdicts.length} reviewed`;
        say(`${{ admit: "Admitted", defer: "Deferred", reject: "Rejected" }[v.verdict] || v.verdict}: ${v.title}`);
        drawScores(); drawCycles();
        findingsDue = true;
        break;
      }
      case "steer_applied": case "focus": say("Direction applied: " + ev.text); net.burst(); break;
      case "ask_answer": say("Answer: " + ev.text); break;
      case "error": say("Problem: " + ev.text); break;
      case "stopped": say("Stopped: " + ev.text); break;
    }
  }

  function bump(id, value) {
    const el = $(id);
    el.textContent = value;
    el.classList.remove("bump"); void el.offsetWidth; el.classList.add("bump");
  }

  function update(d) {
    const s = d.state;
    $("phase").textContent = s.running ? (s.paused ? "paused" : s.phase) : "finished";
    $("cycle-label").textContent = s.max_cycles ? `cycle ${s.cycle} of ${s.max_cycles}` : `cycle ${s.cycle}`;
    $("pause").textContent = s.paused ? "Resume" : "Pause";
    lastBudget = s.budget; lastState = s;
    drawGauge(s.budget, s);
    if (s.running) {
      setStatus(s.paused ? "paused" : "running", s.paused ? "Paused" : `Running · cycle ${s.cycle}`);
    } else if (live) {
      live = false;
      clearInterval(polling); polling = null;
      setStatus(s.failed ? "failed" : "done", s.failed ? "Stopped with a problem" : "Done");
      $("pause").hidden = true; $("stop").hidden = true; $("stop").disabled = false;
      $("steer").hidden = true; $("new").hidden = false;
      if (s.report) {
        $("report").href = `/runs/${encodeURIComponent(d.run)}/report.html`; $("report").hidden = false;
        const v = s.verdicts || {};
        line("m ok", `${v.admit || 0} admitted · ${v.defer || 0} deferred · ${v.reject || 0} rejected.`, { bold: "Done.", link: $("report").href, linkText: "Open the report" });
      }
      $("prompt-tag").textContent = "done";
      $("prompt-hint").textContent = REPLAY ? "/report opens the report · Enter to replay again" : "Ask another question · /report · /help";
      $("prompt-text").placeholder = REPLAY ? "Press Enter to replay again" : "Ask another question";
      net.idle();
      loadFindings();
    }
  }

  // ------------------------------------------------------------- findings
  async function loadFindings() {
    let list;
    try { list = (await api("/api/findings")).findings; } catch (e) { return; }
    const box = $("findings");
    const order = { admit: 0, defer: 1, reject: 2 };
    list.sort((a, b) => order[a.verdict] - order[b.verdict] || b.score - a.score);
    if (list.length) box.querySelector(".empty")?.remove();
    const frag = document.createDocumentFragment();
    for (const f of list) {
      let card = box.querySelector(`.find[data-id="${CSS.escape(f.id)}"]`);
      if (!card) card = makeCard(f);
      frag.append(card);
    }
    if (list.length) { box.textContent = ""; box.append(frag); }
  }

  function makeCard(f) {
    const card = document.createElement("article");
    card.className = `find ${f.verdict}`;
    card.dataset.id = f.id;
    const stamp = document.createElement("span");
    stamp.className = "stamp";
    stamp.textContent = { admit: "✓ Admitted", defer: "— Deferred", reject: "✕ Rejected" }[f.verdict];
    const h = document.createElement("h4"); h.textContent = f.title;
    const p = document.createElement("p"); p.textContent = f.summary.length > 220 ? f.summary.slice(0, 217) + "…" : f.summary;
    const meter = document.createElement("div"); meter.className = "meter";
    const bar = document.createElement("i"); bar.style.width = `${Math.round(f.score * 100)}%`; meter.append(bar);
    const src = /^https?:\/\//i.test(f.source) ? document.createElement("a") : document.createElement("span");
    src.className = "src";
    src.textContent = `${Math.round(f.score * 100)}% · ${f.tool || "tool"}${f.source ? " · " + f.source.replace(/^https?:\/\//, "") : ""}`;
    if (src.tagName === "A") { src.href = f.source; src.target = "_blank"; src.rel = "noopener noreferrer"; }
    card.append(stamp, h, p, meter, src);
    return card;
  }

  // ------------------------------------------------------------------ svg
  const NS = "http://www.w3.org/2000/svg";
  function el(tag, attrs, parent) {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.append(n);
    return n;
  }
  function text(parent, x, y, s, attrs = {}) {
    const t = el("text", { x, y, fill: C.mute, "font-size": 10, "font-family": "ui-monospace, Menlo, monospace", ...attrs }, parent);
    t.textContent = s; return t;
  }

  function drawScores() {
    const svg = $("scores"); svg.textContent = "";
    const x0 = 64, x1 = 390, rows = ["admit", "defer", "reject"], names = ["admitted", "deferred", "rejected"];
    rows.forEach((r, i) => {
      const y = 22 + i * 32;
      el("line", { x1: x0, x2: x1, y1: y, y2: y, stroke: C.line, "stroke-width": 1 }, svg);
      text(svg, 0, y + 4, names[i]);
    });
    const lo = verdicts.length && Math.min(...verdicts.map((v) => v.score)) >= 0.5 ? 0.5 : 0;
    const X = (v) => x0 + (Math.max(lo, Math.min(1, v)) - lo) / (1 - lo) * (x1 - x0);
    [lo, (lo + 1) / 2, 1].forEach((v) => text(svg, X(v), 118, v.toFixed(v === 1 || v === 0 ? 1 : 2), { "text-anchor": "middle" }));
    verdicts.forEach((v, k) => {
      const row = rows.indexOf(v.verdict); if (row < 0) return;
      const jitter = ((k * 7919) % 13 - 6) * 1.1;
      const c = el("circle", { cx: X(v.score), cy: 22 + row * 32 + jitter, r: 5, fill: VC[v.verdict], "fill-opacity": .9, stroke: C.ink, "stroke-width": 1.5 }, svg);
      const t = el("title", {}, c); t.textContent = `${v.title} · ${v.score.toFixed(2)}`;
    });
  }

  function drawCycles() {
    const svg = $("cycles"); svg.textContent = "";
    const by = {};
    for (const v of verdicts) { const k = v.cycle || 1; (by[k] ||= { admit: 0, defer: 0, reject: 0 })[v.verdict]++; }
    const keys = Object.keys(by).map(Number).sort((a, b) => a - b);
    const n = Math.max(keys.length, 4), max = Math.max(4, ...keys.map((k) => by[k].admit + by[k].defer + by[k].reject));
    const w = 380 / n, base = 100;
    el("line", { x1: 10, x2: 390, y1: base, y2: base, stroke: C.line }, svg);
    keys.forEach((k, i) => {
      let y = base;
      for (const r of ["admit", "defer", "reject"]) {
        const h = by[k][r] / max * 88;
        if (h > 0) { el("rect", { x: 14 + i * w, y: y - h, width: Math.max(8, w - 14), height: h, fill: VC[r], rx: 2 }, svg); y -= h; }
      }
      text(svg, 14 + i * w + (w - 14) / 2, 115, `C${k}`, { "text-anchor": "middle" });
    });
    if (!keys.length) text(svg, 200, 60, "waiting for the first review", { "text-anchor": "middle" });
  }

  function drawGauge(b, s) {
    const svg = $("gauge"); svg.textContent = "";
    const sub = !!(b && b.subscription);
    let frac, big, title, note;
    if (sub || !b) {
      const max = s && s.max_cycles;
      frac = max ? Math.min(1, ((s.cycle || 0) - (s.running ? 0.5 : 0)) / max) : 0;
      big = String(b ? b.calls : 0); title = "Model calls";
      note = "on your ChatGPT plan";
    } else {
      frac = b.budget_usd ? Math.min(1, b.spent_usd / b.budget_usd) : 0;
      big = "$" + (b.spent_usd || 0).toFixed(b.spent_usd < 1 ? 3 : 2); title = "Spend";
      note = `of $${(+b.budget_usd).toFixed(2)} budget · ${b.calls} calls`;
    }
    $("gauge-title").textContent = title;
    $("gauge-sub").textContent = note;
    const r = 48, L = 2 * Math.PI * r;
    el("circle", { cx: 60, cy: 60, r, fill: "none", stroke: C.line, "stroke-width": 12 }, svg);
    el("circle", { cx: 60, cy: 60, r, fill: "none", stroke: frac > .85 && !sub ? C.red : C.sun, "stroke-width": 12,
      "stroke-dasharray": `${Math.max(0.001, frac) * L} ${L}`, "stroke-linecap": "round", transform: "rotate(-90 60 60)" }, svg);
    text(svg, 60, 66, big, { fill: C.cream, "font-size": big.length > 6 ? 15 : 20, "font-weight": 700, "text-anchor": "middle" });
  }

  // ------------------------------------------------------------- canvases
  function fit(canvas) {
    const dpr = window.devicePixelRatio || 1;
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (canvas.width !== Math.round(w * dpr)) { canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return [ctx, w, h];
  }

  function drawShroom(ctx, cx, cy, s, t) {
    const colors = { Y: C.sun, W: C.cream, K: C.ink };
    const ox = cx - 7 * s, oy = cy - 6 * s + Math.sin(t * 3) * 1.5;
    GRID.forEach((row, j) => [...row].forEach((ch, i) => {
      if (ch === ".") return;
      ctx.fillStyle = colors[ch];
      ctx.fillRect(Math.round(ox + i * s), Math.round(oy + j * s), Math.ceil(s), Math.ceil(s));
    }));
  }

  // Agent network: planner in the middle, one node per worker role, tools as satellites.
  const net = (() => {
    const canvas = $("net");
    let nodes, sparks, jobs, glow, t0 = performance.now(), idle = false;
    function reset() {
      nodes = {}; ROLES.forEach((r, i) => { nodes[r] = { role: r, i, active: 0, done: 0, failed: 0, tools: [], heat: 0 }; });
      sparks = []; jobs = {}; glow = 0; idle = false;
    }
    function layout(w, h) {
      const cx = w / 2, cy = h / 2, R = Math.min(w, h) * 0.34;
      for (const r of ROLES) {
        const n = nodes[r], a = -Math.PI / 2 + n.i * (2 * Math.PI / ROLES.length);
        n.x = cx + Math.cos(a) * Math.min(R * 1.12, w / 2 - 70); n.y = cy + Math.sin(a) * R; n.a = a;
      }
      return [cx, cy, R];
    }
    function node(role) { return nodes[role] || nodes[ROLES[0]]; }
    function spark(from, to, color, size = 3, speed = 1) {
      if (reduced) return;
      sparks.push({ from, to, color, size, t: 0, speed: speed * (0.7 + Math.random() * 0.5), bend: (Math.random() - .5) * 60 });
    }
    const center = { center: true };
    function start(job) { const n = node(job.role); n.active++; n.heat = 1; jobs[job.id] = job.role; spark(center, n, C.sun, 4); }
    function tool(job, name) {
      const n = node(job.role); n.heat = 1;
      let tl = n.tools.find((x) => x.name === name);
      if (!tl) { tl = { name, hits: 0, heat: 0 }; n.tools.push(tl); if (n.tools.length > 4) n.tools.shift(); }
      tl.hits++; tl.heat = 1;
      spark(n, { tool: tl, node: n }, C.cream, 2.5, 1.6);
      spark({ tool: tl, node: n }, n, C.mint, 2.5, 1.2);
    }
    function done(job, ok) {
      const n = node(job.role); n.active = Math.max(0, n.active - 1);
      ok ? n.done++ : n.failed++;
      spark(n, center, ok ? C.mint : C.red, 4);
    }
    function pulse() { glow = 1; }
    function burst() { glow = 1; for (const r of ROLES) spark(center, nodes[r], C.sun, 3, 1.4); }
    function pos(p, cx, cy) {
      if (p.center) return [cx, cy];
      if (p.tool) {
        const n = p.node, k = n.tools.indexOf(p.tool), m = n.tools.length;
        const a = n.a + (k - (m - 1) / 2) * 0.42, d = 58;
        return [n.x + Math.cos(a) * d, n.y + Math.sin(a) * d];
      }
      return [p.x, p.y];
    }
    function frame(now) {
      const [ctx, w, h] = fit(canvas);
      const t = (now - t0) / 1000;
      const [cx, cy] = layout(w, h);
      ctx.clearRect(0, 0, w, h);
      // mycelium threads
      for (const r of ROLES) {
        const n = nodes[r];
        ctx.strokeStyle = n.active ? (THEME === "serious" ? "rgba(217,180,74,.45)" : "rgba(255,208,32,.55)") : "rgba(141,140,130,.22)";
        ctx.lineWidth = n.active ? 2 : 1;
        ctx.setLineDash(n.active ? [6, 6] : []);
        ctx.lineDashOffset = -t * 30;
        ctx.beginPath(); ctx.moveTo(cx, cy);
        ctx.quadraticCurveTo((cx + n.x) / 2 + Math.cos(n.a + 1.4) * 18, (cy + n.y) / 2 + Math.sin(n.a + 1.4) * 18, n.x, n.y);
        ctx.stroke();
        ctx.setLineDash([]);
        for (const tl of n.tools) {
          const [tx, ty] = pos({ tool: tl, node: n }, cx, cy);
          ctx.strokeStyle = `rgba(246,243,232,${0.12 + tl.heat * 0.5})`; ctx.lineWidth = 1;
          ctx.beginPath(); ctx.moveTo(n.x, n.y); ctx.lineTo(tx, ty); ctx.stroke();
          ctx.fillStyle = tl.heat > .05 ? C.cream : C.mute;
          ctx.beginPath(); ctx.arc(tx, ty, 3 + Math.min(4, tl.hits * 0.6), 0, 7); ctx.fill();
          ctx.font = "10px ui-monospace, Menlo, monospace";
          ctx.textAlign = tx < n.x - 4 ? "right" : tx > n.x + 4 ? "left" : "center";
          ctx.fillStyle = `rgba(246,243,232,${0.45 + tl.heat * 0.55})`;
          const label = tl.name.length > 22 ? tl.name.slice(0, 21) + "…" : tl.name;
          let lx = tx + (ctx.textAlign === "right" ? -8 : ctx.textAlign === "left" ? 8 : 0);
          let ly = ty + (ctx.textAlign === "center" ? (ty < n.y ? -9 : 15) : 3);
          const lw = ctx.measureText(label).width;
          // keep labels inside the panel: flip to the other side, or tuck under the dot
          if (ctx.textAlign === "left" && lx + lw > w - 4) {   // no room on the right: label above the dot
            ctx.textAlign = "center"; lx = tx; ly = ty - 9 - (n.tools.indexOf(tl) % 2) * 11;
          }
          if (ctx.textAlign === "right" && lx - lw < 4) { ctx.textAlign = "left"; lx = Math.min(tx + 8, w - 4 - lw); }
          if (ctx.textAlign === "center") lx = Math.max(4 + lw / 2, Math.min(w - 4 - lw / 2, lx));
          ctx.fillText(label, lx, ly);
          tl.heat *= 0.97;
        }
      }
      // sparks
      sparks = sparks.filter((s) => s.t < 1);
      for (const s of sparks) {
        s.t += 0.018 * s.speed;
        const [ax, ay] = pos(s.from, cx, cy), [bx, by] = pos(s.to, cx, cy);
        const mx = (ax + bx) / 2 + s.bend * Math.sin(Math.atan2(by - ay, bx - ax)), my = (ay + by) / 2 - s.bend * Math.cos(Math.atan2(by - ay, bx - ax));
        const u = s.t, x = (1 - u) * (1 - u) * ax + 2 * (1 - u) * u * mx + u * u * bx, y = (1 - u) * (1 - u) * ay + 2 * (1 - u) * u * my + u * u * by;
        ctx.fillStyle = s.color; ctx.globalAlpha = Math.sin(Math.PI * u) * .9 + .1;
        ctx.fillRect(x - s.size / 2, y - s.size / 2, s.size, s.size);
      }
      ctx.globalAlpha = 1;
      // role nodes
      for (const r of ROLES) {
        const n = nodes[r];
        const rad = 22 + n.heat * 4;
        if (n.active) {
          ctx.strokeStyle = C.sun; ctx.lineWidth = 2; ctx.globalAlpha = .35 + .35 * Math.sin(t * 6 + n.i);
          ctx.beginPath(); ctx.arc(n.x, n.y, rad + 8, 0, 7); ctx.stroke(); ctx.globalAlpha = 1;
        }
        ctx.fillStyle = n.active ? C.sun : n.done ? C.nodeDone : C.node;
        ctx.strokeStyle = n.active ? C.sun : n.done ? C.mint : C.edge; ctx.lineWidth = THEME === "serious" ? 1.5 : 2;
        ctx.beginPath(); ctx.arc(n.x, n.y, rad, 0, 7); ctx.fill(); ctx.stroke();
        ctx.fillStyle = n.active ? C.ink : C.cream;
        ctx.font = "700 18px ui-monospace, Menlo, monospace"; ctx.textAlign = "center";
        ctx.fillText(String(n.done + n.active), n.x, n.y + 6);
        ctx.font = "600 11px ui-monospace, Menlo, monospace";
        ctx.fillStyle = n.active ? C.sun : C.mute;
        // labels sit on the inner side; tool satellites fan out on the outer side
        ctx.fillText(r, n.x, n.y + (n.y < cy - 2 ? rad + 16 : n.y > cy + 2 ? -rad - 8 : rad + 16));
        n.heat *= 0.95;
      }
      // planner
      const serious = THEME === "serious";
      const pr = 40 + glow * (serious ? 4 : 10);
      ctx.fillStyle = (serious ? "rgba(217,180,74," : "rgba(255,208,32,") + ((serious ? 0.05 : 0.08) + glow * (serious ? 0.1 : 0.2)) + ")";
      ctx.beginPath(); ctx.arc(cx, cy, pr, 0, 7); ctx.fill();
      drawShroom(ctx, cx, cy, serious ? 3.6 : 4.4, idle || serious ? 0 : t);
      ctx.font = "600 11px ui-monospace, Menlo, monospace"; ctx.fillStyle = C.sun; ctx.textAlign = "center";
      ctx.fillText("planner", cx, cy + 44);
      glow *= 0.94;
      requestAnimationFrame(frame);
    }
    reset();
    requestAnimationFrame(frame);
    return { reset, start, tool, done, pulse, burst, idle: () => { idle = true; } };
  })();

  // Verdict flow: each reviewed finding falls as a pixel block into its bin.
  const flow = (() => {
    const canvas = $("flow");
    let piles, falling;
    const KEYS = ["admit", "defer", "reject"];
    function reset() { piles = { admit: 0, defer: 0, reject: 0 }; falling = []; }
    function drop(v) {
      if (!(v in piles)) return;
      falling.push({ v, y: -10, vy: 0, slot: piles[v]++, x: Math.random() });
    }
    function frame() {
      const [ctx, w, h] = fit(canvas);
      ctx.clearRect(0, 0, w, h);
      const serious = THEME === "serious";
      const col = w / 3, cell = falling.length > 90 ? 10 : 18, per = Math.max(1, Math.floor((col - 24) / cell));
      KEYS.forEach((k, i) => {
        ctx.fillStyle = C.bin;
        ctx.fillRect(i * col + 6, 0, col - 12, h);
        ctx.fillStyle = VC[k]; ctx.globalAlpha = .18;
        ctx.fillRect(i * col + 6, h - 3, col - 12, 3); ctx.globalAlpha = 1;
      });
      const landed = { admit: 0, defer: 0, reject: 0 };
      for (const f of falling) {
        const i = KEYS.indexOf(f.v);
        const rowsMax = Math.floor((h - 6) / cell);
        const slot = f.slot % (per * rowsMax);
        const tx = i * col + 12 + (slot % per) * cell, ty = h - 6 - (Math.floor(slot / per) + 1) * cell;
        if (f.y < ty) { f.vy += serious ? 0.35 : 0.6; f.y = Math.min(ty, f.y + f.vy); f.xx = f.xx ?? (i * col + 12 + f.x * (col - 36)); f.xx += (tx - f.xx) * 0.12; }
        else { f.y = ty; f.xx = tx; landed[f.v]++; }
        ctx.fillStyle = VC[f.v];
        ctx.globalAlpha = serious ? .85 : 1;
        ctx.fillRect(Math.round(f.xx), Math.round(f.y), cell - 2, cell - 2);
        ctx.globalAlpha = 1;
        if (!serious) { ctx.fillStyle = "rgba(0,0,0,.25)"; ctx.fillRect(Math.round(f.xx), Math.round(f.y) + cell - 4, cell - 2, 2); }
      }
      requestAnimationFrame(frame);
    }
    reset();
    requestAnimationFrame(frame);
    return { reset, drop };
  })();

  async function boot() {
    await loadState();
    if (THEME === "serious") $("prompt-text").focus();
    if (REPLAY) return replay.intro();
    // A reload while a run is in progress re-attaches to it.
    const d = await api("/api/events?since=0");
    if (d.run && d.state && d.state.running) openRun({ run: d.run, goal: d.goal }, { mode: d.mode || "live" });
  }
  boot().catch((e) => { $("start-err").textContent = "Cannot reach Mycelia: " + e.message; });
})();
