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
  // Notes that outlive a reload of this tab: the run the person closed with
  // "New", and the project a refresh in progress will be saved to.
  const recall = (k) => { try { return sessionStorage.getItem(k) || ""; } catch (_) { return ""; } };
  const remember = (k, v) => { try { v ? sessionStorage.setItem(k, v) : sessionStorage.removeItem(k); } catch (_) { /* storage off */ } };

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

  const NICE = { codex: "ChatGPT (Codex)", claude: "Claude (your plan)", anthropic: "Anthropic API", openai: "OpenAI API", openrouter: "OpenRouter", deepseek: "DeepSeek", mock: "Mock model", ollama: "Ollama (local)" };
  const nice = (p) => NICE[p] || p[0].toUpperCase() + p.slice(1);
  // Model and effort chosen in the picker, per provider. Remembered on this device.
  let PROVIDERS = [];
  const MODELS = {};             // provider -> { models, problem, loading }
  let choices = {};
  try { choices = JSON.parse(localStorage.getItem("mycelia-models") || "{}") || {}; } catch (_) { choices = {}; }
  try {                          // carry over the earlier ChatGPT-only choice
    const old = JSON.parse(localStorage.getItem("mycelia-model") || "null");
    if (old && old.model && !choices.codex) choices.codex = old;
  } catch (_) {}
  const saveChoice = () => { try { localStorage.setItem("mycelia-models", JSON.stringify(choices)); } catch (_) {} };
  const prov = (p) => PROVIDERS.find((x) => x.name === p) || { name: p, efforts: [], default_model: "" };
  const choiceFor = (p) => (choices[p] = choices[p] || { model: prov(p).default_model || "", effort: p === "codex" ? (prov(p).default_effort || "high") : "" });
  const modelInfo = (p, id) => ((MODELS[p] && MODELS[p].models) || []).find((m) => m.id === id);
  const modelName = (p, id) => (modelInfo(p, id) || { name: id }).name || id;
  // Effort levels a model takes. "" (auto) lets an API provider decide; ChatGPT always has one.
  const effortsFor = (p, id) => {
    const m = modelInfo(p, id);
    const levels = (m && m.efforts && m.efforts.length ? m.efforts : prov(p).efforts) || [];
    return p === "codex" || !levels.length ? levels : ["", ...levels];
  };
  const effortName = (e) => e || "auto";
  function modelLabel(p) {
    if (p === "mock") return nice(p);
    const c = choiceFor(p);
    return `${nice(p)} · ${modelName(p, c.model)}` + (c.effort ? ` · ${c.effort} effort` : "");
  }
  function showModel() {
    const p = $("provider").value || "mock";
    $("welcome-model").textContent = REPLAY ? "Recorded run · ChatGPT" : `Model: ${modelLabel(p)} · /model to change`;
    if (!live) $("prompt-tag").textContent = REPLAY ? "replay" : (p === "mock" ? nice(p) : modelName(p, choiceFor(p).model));
    const c = choiceFor(p);
    $("model-btn").textContent = p === "mock" ? "Model" : `${modelName(p, c.model)}` + (c.effort ? ` · ${c.effort}` : "");
    $("model-btn").hidden = REPLAY;
  }
  async function loadModels(p) {
    if (MODELS[p] && (MODELS[p].models.length || MODELS[p].loading)) return;
    MODELS[p] = { models: [], problem: "", loading: true };
    try {
      const r = await api(`/api/models?provider=${encodeURIComponent(p)}`);
      MODELS[p] = { models: r.models || [], problem: r.problem || "", loading: false };
    } catch (e) { MODELS[p] = { models: [], problem: e.message, loading: false }; }
    if (picker) renderPicker();
    showModel();
  }

  // ------------------------------------------------------------ /model picker
  // Like Claude Code: a list with the current choice ticked. Type to filter,
  // ↑ ↓ move, ← → change effort, Enter chooses, Esc closes. Rows are clickable.
  let picker = null;
  const PER_PROVIDER = 12;
  function readyProviders() {
    return [...$("provider").options].filter((o) => !o.disabled).map((o) => o.value);
  }
  function pickerRows() {
    const rows = [], filter = picker ? picker.filter.toLowerCase() : "";
    for (const p of readyProviders()) {
      const info = MODELS[p] || { models: [], problem: "", loading: true };
      let list = info.models.map((m) => ({ provider: p, model: m.id, title: m.name || m.id,
        sub: [m.name && m.name !== m.id ? m.id : "", m.note || ""].filter(Boolean).join(" · "), about: m.about || "" }));
      const cur = choiceFor(p).model;
      if (cur && !list.some((r) => r.model === cur)) list.unshift({ provider: p, model: cur, title: cur, sub: "typed id" });
      if (filter) list = list.filter((r) => `${p} ${nice(p)} ${r.model} ${r.title}`.toLowerCase().includes(filter));
      let more = 0;
      if (!filter && list.length > PER_PROVIDER) {
        const keep = list.slice(0, PER_PROVIDER);
        const mine = list.find((r) => r.model === cur);
        if (mine && !keep.includes(mine)) keep[PER_PROVIDER - 1] = mine;
        more = list.length - keep.length; list = keep;
      }
      if (!list.length && filter) continue;
      rows.push({ header: true, title: nice(p),
        sub: info.loading ? "loading models…" : info.problem ? `${info.problem} · type /model <id>` : more ? `${more} more · type to filter` : "" });
      rows.push(...list);
    }
    return rows;
  }
  const selectable = () => picker.rows.map((r, i) => (r.header ? -1 : i)).filter((i) => i >= 0);
  function closePicker() {
    if (!picker) return;
    // Focus inside the list would be lost when it is removed: give it back to the Model button.
    const hadFocus = picker.el.contains(document.activeElement);
    picker.el.remove(); picker = null;
    if (hadFocus && !$("model-btn").hidden) $("model-btn").focus();
  }
  function openPicker() {
    if (REPLAY) return note("The preview replays a recorded run. Install Mycelia to choose a model.");
    closePicker();
    for (const p of readyProviders()) loadModels(p);
    const el = document.createElement("div");
    el.className = "picker"; el.setAttribute("role", "listbox"); el.setAttribute("aria-label", "Select model");
    picker = { el, rows: [], at: -1, effort: null, filter: "" };
    renderPicker(true);
    if (THEME === "serious") { $("log").append(el); $("prompt-text").focus(); }
    else { $("ask").after(el); el.tabIndex = -1; el.focus(); }
    el.scrollIntoView({ block: "nearest" });
  }
  function renderPicker(first) {
    const { el } = picker;
    const prevRow = picker.rows[picker.at];
    picker.rows = pickerRows();
    const sel = selectable();
    if (first || !prevRow) {
      const p = $("provider").value, cur = choiceFor(p).model;
      picker.at = picker.rows.findIndex((r) => !r.header && r.provider === p && r.model === cur);
    } else {
      picker.at = picker.rows.findIndex((r) => !r.header && r.provider === prevRow.provider && r.model === prevRow.model);
    }
    if (picker.at < 0) picker.at = sel.length ? sel[0] : -1;
    el.textContent = "";
    const h = document.createElement("div"); h.className = "picker-head";
    h.textContent = (live ? "Select model · applies from the next model call" : "Select model") + (picker.filter ? `  ·  filter: ${picker.filter}` : "");
    el.append(h);
    let n = 0;
    picker.rows.forEach((r, i) => {
      const row = document.createElement("div");
      if (r.header) {
        row.className = "picker-group";
        row.textContent = r.title;
        if (r.sub) { const s = document.createElement("span"); s.className = "sub"; s.textContent = `  ${r.sub}`; row.append(s); }
        el.append(row); return;
      }
      n++;
      const current = r.provider === $("provider").value && r.model === choiceFor(r.provider).model;
      row.className = "picker-row" + (i === picker.at ? " on" : "");
      row.setAttribute("role", "option"); row.setAttribute("aria-selected", String(i === picker.at));
      if (r.about) row.title = r.about;
      const num = document.createElement("span"); num.className = "n"; num.textContent = `${i === picker.at ? "❯" : " "} ${n}.`;
      const t = document.createElement("span"); t.className = "t"; t.textContent = r.title;
      const sub = document.createElement("span"); sub.className = "sub"; sub.textContent = r.sub;
      const tick = document.createElement("span"); tick.className = "tick"; tick.textContent = current ? "✓" : "";
      row.append(num, t, sub, tick);
      row.addEventListener("click", () => { picker.at = i; choosePicker(); });
      el.append(row);
    });
    const foot = document.createElement("div"); foot.className = "picker-foot";
    const r = picker.rows[picker.at];
    const levels = r ? effortsFor(r.provider, r.model) : [];
    if (r && levels.length) {
      if (picker.effort === null || picker.effortFor !== r.provider + r.model) {
        const mine = choiceFor(r.provider).effort;
        picker.effort = levels.includes(mine) ? mine : levels.includes("high") && r.provider === "codex" ? "high" : levels[0];
        picker.effortFor = r.provider + r.model;
      }
      const lab = document.createElement("span"); lab.textContent = "Effort ";
      foot.append(lab);
      levels.forEach((lv) => {
        const b = document.createElement("button"); b.type = "button";
        b.className = "effort" + (lv === picker.effort ? " on" : ""); b.textContent = effortName(lv);
        b.addEventListener("click", () => { picker.effort = lv; renderPicker(); });
        foot.append(b);
      });
    }
    const k = document.createElement("span"); k.className = "keys";
    k.textContent = (levels.length ? "← → effort · " : "") + "↑ ↓ model · type to filter · Enter choose · Esc close";
    foot.append(k);
    el.append(foot);
  }
  async function choosePicker() {
    const r = picker.rows[picker.at];
    if (!r || r.header) return;
    const effort = effortsFor(r.provider, r.model).length ? picker.effort : "";
    closePicker();
    $("prompt-text").value = "";
    await applyModel(r.provider, r.model, effort);
  }
  async function applyModel(provider, model, effort) {
    const c = choiceFor(provider);
    if (live) {
      if (provider !== $("provider").value) return note("Stop the run to switch provider. Model and effort can change while it runs.");
      try {
        if (model && model !== c.model) note((await api("/api/control", { action: "model", text: model })).message);
        if (effort !== undefined && effort !== c.effort) note((await api("/api/control", { action: "effort", text: effort || "auto" })).message);
      } catch (e) { return note(e.message); }
    }
    $("provider").value = provider;
    if (model) c.model = model;
    if (effort !== undefined) c.effort = effort || "";
    saveChoice();
    showModel();
    if (!live) note(`Model set to ${modelLabel(provider)}.`);
  }
  document.addEventListener("keydown", (e) => {
    if (!picker) return;
    const sel = selectable(), r = picker.rows[picker.at];
    const pos = sel.indexOf(picker.at);
    if ((e.key === "ArrowDown" || e.key === "ArrowUp") && sel.length) {
      picker.at = sel[(pos + (e.key === "ArrowDown" ? 1 : sel.length - 1)) % sel.length]; picker.effort = null; renderPicker();
    } else if ((e.key === "ArrowLeft" || e.key === "ArrowRight") && r && effortsFor(r.provider, r.model).length) {
      const lv = effortsFor(r.provider, r.model), i = lv.indexOf(picker.effort);
      picker.effort = lv[Math.max(0, Math.min(lv.length - 1, i + (e.key === "ArrowRight" ? 1 : -1)))]; renderPicker();
    } else if (e.key === "Enter" && !(e.target.value || "").trim().startsWith("/")) { choosePicker(); }
    else if (e.key === "Escape") { closePicker(); }
    else return;
    e.preventDefault(); e.stopPropagation();
  }, true);
  $("prompt-text").addEventListener("input", (e) => {
    if (!picker) return;
    const v = e.target.value;
    if (v.startsWith("/")) return;
    picker.filter = v.trim(); picker.effort = null; renderPicker();
  });
  $("welcome-model").addEventListener("click", () => openPicker());
  $("model-btn").addEventListener("click", () => (picker ? closePicker() : openPicker()));

  const HELP = [
    "/demo          offline demo, no account needed",
    "/sample        three records checked with ChatGPT",
    "/guided T | D  ask by target and disease, e.g. /guided IL23R | Crohn's disease",
    "/projects      local project history and saved briefs",
    "/brief         evidence brief of the latest run",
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
      case "guided": {
        if (REPLAY) return note("The preview replays a recorded run. Press Enter to play it.");
        if (live) return note("A run is in progress. Stop it first: /stop");
        const m = arg.split("|").length === 2 ? arg.split("|") : (arg.match(/^(.+?)\s+(?:in|for)\s+(.+)$/i) || []).slice(1);
        if (m.length !== 2 || !m[0].trim() || !m[1].trim()) return note("Use /guided TARGET | DISEASE, for example /guided IL23R | Crohn's disease.");
        return startGuided(m[0], m[1]);
      }
      case "projects": if (REPLAY) return note("Projects are available in the installed app."); return showProjects();
      case "brief":
        if (REPLAY) return note("Briefs are available in the installed app.");
        if (!lastRun) return note("No finished run yet. /projects lists saved briefs.");
        return openBrief({ run: lastRun });
      case "model": {
        if (!arg) return openPicker();
        const want = arg.toLowerCase().replace(/^chatgpt$/, "codex");
        const opt = [...$("provider").options].find((o) => o.value === want);
        if (opt) {                                   // /model anthropic: switch provider
          if (opt.disabled) return note(`${nice(opt.value)} needs setup first: ${opt.textContent.split(" · ")[1]}.`);
          return applyModel(want, choiceFor(want).model, undefined);
        }
        const p = $("provider").value;
        const rows = (MODELS[p] && MODELS[p].models) || [];
        const hit = /^\d+$/.test(want) ? rows[+want - 1] : rows.find((m) => m.id.toLowerCase() === want || (m.name || "").toLowerCase() === want);
        if (/^\d+$/.test(want) && !hit) return note("Type /model to see the numbered list.");
        if (!hit && !/^[\w.:\/-]{1,80}$/.test(arg)) return note(`Not a model id: ${arg}`);
        return applyModel(p, hit ? hit.id : arg, undefined);
      }
      case "effort": {
        const p = $("provider").value, c = choiceFor(p);
        const levels = effortsFor(p, c.model);
        if (!levels.length) return note(`${nice(p)} has no effort setting.`);
        if (!arg) return note(`Effort: ${effortName(c.effort)}. Options: ${levels.map(effortName).join(", ")}. Higher is slower and costs more.`);
        const lv = arg.toLowerCase() === "auto" ? "" : arg.toLowerCase();
        if (!levels.includes(lv)) return note(`${modelName(p, c.model)} supports ${levels.map(effortName).join(", ")}.`);
        return applyModel(p, c.model, lv);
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
      const nice = { codex: "ChatGPT (Codex)", claude: "Claude (your plan)", anthropic: "Anthropic API", openai: "OpenAI API", openrouter: "OpenRouter", deepseek: "DeepSeek", mock: "Mock model", ollama: "Ollama (local)" }[p.name] || p.name[0].toUpperCase() + p.name.slice(1);
      o.textContent = p.ready ? nice : `${nice} · ${p.needs}`;
      o.disabled = !p.ready;
      sel.append(o);
      if (p.ready && !pick && p.name !== "mock" && p.name !== "ollama") pick = p.name;
    }
    sel.value = pick || "mock";
    PROVIDERS = s.providers;
    syncWorkers();
    const cx = prov("codex");
    if (cx.models) {
      MODELS.codex = { models: cx.models, problem: cx.models.length ? "" : "no model list yet", loading: false };
      const c = choiceFor("codex");
      if (cx.models.length && !cx.models.some((m) => m.id === c.model)) c.model = cx.default_model;
      if (!effortsFor("codex", c.model).includes(c.effort)) c.effort = cx.default_effort || "high";
    }
    sel.onchange = showModel;
    showModel();
    pastRuns = s.runs || [];
    runList($("runs"), pastRuns.slice(0, 8));
    $("past").hidden = !(curView === "start" && pastRuns.length);
  }

  // Worker slider: -1 Auto, 0 Solo, then 1..the provider's maximum.
  const workerLabel = (v) => (v < 0 ? "Auto" : v === 0 ? "Solo" : String(v));
  function syncWorkers() {
    const el = $("workers");
    if (!el) return;
    const max = (prov($("provider").value).workers_max) || 6;
    el.max = String(max);
    if (Number(el.value) > max) el.value = String(max);
    const text = workerLabel(Number(el.value));
    $("workers-out").textContent = text;
    el.setAttribute("aria-valuetext", text === "Auto" ? "Auto" : text === "Solo" ? "Solo, one at a time" : `${text} workers`);
  }
  if ($("workers")) {
    $("workers").addEventListener("input", syncWorkers);
    $("provider").addEventListener("change", syncWorkers);
  }

  async function start(body) {
    const project = body._project;
    delete body._project;
    if (body.mode === "live" && body.provider !== "mock") {
      const c = choiceFor(body.provider);
      Object.assign(body, { model: c.model, effort: c.effort || "auto" });
    }
    if (body.mode === "live" && $("workers")) {
      const v = Number($("workers").value);
      body.workers = v < 0 ? "auto" : v === 0 ? "solo" : String(v);
    }
    closePicker();
    $("start-err").textContent = "";
    $("go").disabled = true;
    try {
      const r = await api("/api/run", body);
      if (project) runProject[r.run] = project;
      remember("mycelia-save", project ? `${r.run}\n${project}` : "");
      openRun(r, body);
      return true;
    } catch (e) {
      fail(e.message);
      return false;
    } finally { $("go").disabled = false; }
  }

  $("ask").addEventListener("submit", (e) => {
    e.preventDefault();
    if (entry === "guided") return startGuided($("g-target").value, $("g-disease").value);
    const goal = $("goal").value.trim();
    if (!goal) { $("start-err").textContent = "Type a question, or try the demo."; $("goal").focus(); return; }
    start({ mode: "live", goal, provider: $("provider").value });
  });
  $("demo").addEventListener("click", () => start({ mode: "demo" }));
  $("sample").addEventListener("click", () => start({ mode: "sample" }));

  // reattaching: the server's run state when a reload reopens its session.
  function openRun(r, body, reattaching) {
    const ended = !!(reattaching && reattaching.ended);     // a finished run is never shown as running
    if (REPLAY) replay.reset();
    said(r.goal);
    const startLine = { demo: "Offline demo with sample records.", sample: "ChatGPT sample: three records.", live: REPLAY ? "Replaying a recorded run." : `Working on it with ${modelLabel(body.provider || "mock")}.` }[body.mode] || "Started.";
    const reattachLine = { demo: "Offline demo with sample records.", sample: "ChatGPT sample: three records." }[body.mode] || "Reattached to this run.";
    line("m", reattaching ? reattachLine : startLine);
    lastToolJob = null;
    $("prompt-tag").textContent = ended ? "loading" : "running";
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
    // The start form is about to be hidden: keep keyboard focus on the page.
    const focusLost = $("start").contains(document.activeElement) || document.activeElement === document.body;
    // Reattaching must not pull the person out of Projects or a brief.
    if (!reattaching || curView === "start") showView("run", focusLost && THEME !== "serious");
    $("report").hidden = true; $("new").hidden = true; $("brief-btn").hidden = true;
    $("pause").hidden = ended; $("stop").hidden = ended; $("pause").textContent = "Pause";
    $("steer").hidden = ended;
    if (ended) setStatus("idle", "Opening the last run"); else setStatus("running", "Running");
    drawScores(); drawCycles(); drawGauge({ spent_usd: 0, budget_usd: 5, calls: 0 }, null);
    clearInterval(polling);
    polling = setInterval(poll, 450);
    poll();
  }

  $("new").addEventListener("click", () => {
    remember("mycelia-closed", runName);
    showView("start");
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
  // The server hands out at most this many events per request (webui.py).
  const EVENT_PAGE = 400;
  let busy = false, catchUp = 0;
  async function poll() {
    if (busy) return;
    busy = true;
    let backlog = false;
    const mine = runName;
    try {
      const d = await api(`/api/events?since=${since}`);
      if (mine !== runName) { busy = false; return; }       // another run was opened meanwhile
      since = d.next;
      for (const ev of d.events) handle(ev);
      if (d.state) update(d);
      if (findingsDue) { findingsDue = false; loadFindings(); }
      backlog = d.events.length >= EVENT_PAGE;
    } catch (e) { /* server busy or stopped; try again next tick */ }
    busy = false;
    // Reopening the page replays the run from its first event. Waiting out
    // the tick between pages would leave the agents panel filling in for
    // seconds, so a full page is followed at once.
    if (backlog && live && ++catchUp < 40) poll();
    else catchUp = 0;
  }

  const tick = [];
  function say(text) {
    tick.push(text); while (tick.length > 2) tick.shift();
    $("ticker").textContent = tick.join("\n");
  }

  function transcript(ev) {
    const role = ev.job && ev.job.role;
    switch (ev.kind) {
      case "brief": {
        const d = ev.data || {};
        const names = { decision: "Decision", target: "Target", drug: "Drug", disease: "Disease", population: "Population",
          mechanism: "Mechanism", comparison: "Comparison", region: "Region", evidence_cutoff: "Evidence up to" };
        const how = (d.path || "").startsWith("template:") ? `read by the ${d.path.slice(9).replace(/_/g, " ")} template (no planner call)`
          : d.path === "planner" ? "read by the model planner" : "planner reply unreadable";
        line("m", d.question || "", { bold: "How the question was read" });
        note(how + (d.version ? ` · ${d.version}` : ""));
        for (const [k, label] of Object.entries(names)) {
          const v = (d.values || {})[k];
          if (v) note(`${label}: ${v}` + (((d.sources || {})[k] || "assumption") === "question" ? "" : ` (${(d.sources || {})[k] || "assumption"})`));
        }
        for (const c of d.required_checks || []) note("Check: " + c);
        break;
      }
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
      case "followup": line("m work", ev.text, { bold: "Follow-up" }); break;
      case "conclusion": {
        // label and note come from the harness (conclusion_view), so every view says the same thing
        const d = ev.data || {};
        const label = d.label || { supported: "Supported", not_supported: "Not supported", not_applicable: "Not a yes/no question" }[d.answer] || "Unclear";
        const cls = d.answer === "supported" ? "m ok" : d.answer === "not_supported" ? "m err" : "m";
        line(cls, d.statement || d.note || d.reason || "", { bold: `Conclusion: ${label}` });
        if ((d.for || []).length) note("Evidence for: " + d.for.join(", "));
        if ((d.against || []).length) note("Evidence against: " + d.against.join(", "));
        if (d.blocking) note("Blocking problem: " + d.blocking);
        const n = d.note || (d.status === "downgraded" ? `Proposed ${d.proposed}, downgraded to Unclear: ${d.reason}` : "");
        if (n && d.statement) note(n);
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
    // "running" stays true until every event is delivered; "ended" says the run itself is over.
    const active = s.running && !s.ended;
    $("phase").textContent = active ? (s.paused ? "paused" : s.phase) : "finished";
    $("cycle-label").textContent = s.max_cycles ? `cycle ${s.cycle} of ${s.max_cycles}` : `cycle ${s.cycle}`;
    $("pause").textContent = s.paused ? "Resume" : "Pause";
    lastBudget = s.budget; lastState = s;
    drawGauge(s.budget, s);
    if (s.running) {
      if (active) setStatus(s.paused ? "paused" : "running", s.paused ? "Paused" : `Running · cycle ${s.cycle}`);
    } else if (live) {
      live = false;
      clearInterval(polling); polling = null;
      setStatus(s.failed ? "failed" : "done", s.failed ? "Stopped with a problem" : "Done");
      // Pause, Stop and the steer box disappear: move focus off them if it was there.
      const focusLost = ["pause", "stop", "steer"].some((id) => $(id).contains(document.activeElement));
      $("pause").hidden = true; $("stop").hidden = true; $("stop").disabled = false;
      $("steer").hidden = true; $("new").hidden = false;
      if (focusLost) $("new").focus();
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
      onRunFinished(d.run, s);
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

  // ------------------------------------------------------- connections
  // What this computer can reach. Built with textContent only: every string
  // here comes from a provider or a local CLI.
  const conn = (() => {
    let loading = false, showAll = false, rows = [];
    function row(c) {
      const li = document.createElement("li");
      li.className = "conn-row " + c.state;
      const dot = document.createElement("span");
      dot.className = "conn-dot";
      const body = document.createElement("span");
      const name = document.createElement("span");
      name.className = "conn-name";
      name.textContent = c.label;
      const kind = document.createElement("span");
      kind.className = "conn-kind";
      kind.textContent = c.kind;
      body.append(name, kind);
      for (const line of [c.detail, c.limits]) {
        if (!line) continue;
        const p = document.createElement("span");
        p.className = "conn-detail";
        p.textContent = line;
        body.append(p);
      }
      li.append(dot, body);
      li.title = `${c.label}: ${c.state}`;
      return li;
    }
    async function load(probe) {
      if (REPLAY) { $("conn-sum").textContent = "Recorded run: connections are not checked."; return; }
      if (loading) return;
      loading = true;
      const btn = $("conn-refresh");
      if (btn) btn.disabled = true;
      try {
        const d = await api("/api/connections" + (probe ? "" : "?probe=0"));
        rows = d.connections || [];
        $("conn-sum").textContent = d.summary || "";
        paint();
      } catch (err) {
        $("conn-sum").textContent = "Could not read the connections: " + err.message;
      } finally {
        loading = false;
        if (btn) btn.disabled = false;
      }
    }
    // Only what is connected, unless the person asks for the rest. The
    // unused providers are the long part of the list and say the same thing.
    function paint() {
      const list = $("conn-list");
      list.textContent = "";
      const ready = rows.filter((c) => c.state === "ready");
      const rest = rows.filter((c) => c.state !== "ready");
      for (const c of showAll ? rows : ready) list.append(row(c));
      if (!rest.length) return;
      const li = document.createElement("li");
      li.className = "conn-more";
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "conn-refresh";
      btn.textContent = showAll
        ? "Hide the " + rest.length + " not set up"
        : "Show " + rest.length + " not set up";
      btn.addEventListener("click", () => { showAll = !showAll; paint(); });
      li.append(btn);
      list.append(li);
    }

    return { load };
  })();

  function drawGauge(b, s) {
    const svg = $("gauge"); svg.textContent = "";
    const sub = !!(b && b.subscription);
    let frac, big, title, note;
    if (sub || !b) {
      const max = s && s.max_cycles;
      frac = max ? Math.min(1, ((s.cycle || 0) - (s.running ? 0.5 : 0)) / max) : 0;
      big = String(b ? b.calls : 0); title = "Model calls";
      note = `on your ${(b && b.plan) || "ChatGPT plan"}`;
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
    // Layout uses a fixed radius, not the live one: a node swells while it
    // works, and labels placed off the live radius jitter once a frame.
    const RAD = 26, TOOLS_SHOWN = 3, LINE = 12;
    let nodes, sparks, jobs, glow, t0 = performance.now(), idle = false;
    function roleLabelY(n, cy) {
      return n.y + (n.y < cy - 2 ? RAD + 16 : n.y > cy + 2 ? -RAD - 8 : RAD + 16);
    }
    function overlaps(a, b) {
      return a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1;
    }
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
      if (!tl) { tl = { name, hits: 0, heat: 0 }; n.tools.push(tl); if (n.tools.length > TOOLS_SHOWN) n.tools.shift(); }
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
    function pos(p, cx, cy, w, h) {
      if (p.center) return [cx, cy];
      if (p.tool) {
        const n = p.node, k = n.tools.indexOf(p.tool), m = n.tools.length;
        const a = n.a + (k - (m - 1) / 2) * 0.42, d = 58;
        // A satellite outside the canvas is cut off, and with it the only
        // sign that the tool ran, so each one is kept on the panel.
        return [Math.max(12, Math.min(w - 12, n.x + Math.cos(a) * d)),
                Math.max(12, Math.min(h - 12, n.y + Math.sin(a) * d))];
      }
      return [p.x, p.y];
    }
    function frame(now) {
      const [ctx, w, h] = fit(canvas);
      const t = (now - t0) / 1000;
      const [cx, cy] = layout(w, h);
      ctx.clearRect(0, 0, w, h);
      // A label may not cover a node, a role's name or the planner, and no
      // two labels may cover each other. Both lists are filled in the order
      // the roles are drawn, so a label keeps its place from frame to frame.
      const labels = [], taken = [];
      for (const r of ROLES) {
        const n = nodes[r], ry = roleLabelY(n, cy);
        taken.push({ x0: n.x - RAD - 3, x1: n.x + RAD + 3, y0: n.y - RAD - 3, y1: n.y + RAD + 3 },
                   { x0: n.x - 38, x1: n.x + 38, y0: ry - 11, y1: ry + 4 });
      }
      taken.push({ x0: cx - 48, x1: cx + 48, y0: cy - 48, y1: cy + 54 });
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
          const [tx, ty] = pos({ tool: tl, node: n }, cx, cy, w, h);
          ctx.strokeStyle = `rgba(246,243,232,${0.12 + tl.heat * 0.5})`; ctx.lineWidth = 1;
          ctx.beginPath(); ctx.moveTo(n.x, n.y); ctx.lineTo(tx, ty); ctx.stroke();
          ctx.fillStyle = tl.heat > .05 ? C.cream : C.mute;
          ctx.beginPath(); ctx.arc(tx, ty, 3 + Math.min(4, tl.hits * 0.6), 0, 7); ctx.fill();
          // The label is only noted here. They are all placed together at the
          // end of the frame, where each one can see the others.
          labels.push({ text: tl.name.length > 20 ? tl.name.slice(0, 19) + "…" : tl.name,
                        tx, ty, heat: tl.heat,
                        align: tx < n.x - 4 ? "right" : tx > n.x + 4 ? "left" : "center" });
          tl.heat *= 0.97;
        }
      }
      // sparks
      sparks = sparks.filter((s) => s.t < 1);
      for (const s of sparks) {
        s.t += 0.018 * s.speed;
        const [ax, ay] = pos(s.from, cx, cy, w, h), [bx, by] = pos(s.to, cx, cy, w, h);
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
        ctx.fillText(r, n.x, roleLabelY(n, cy));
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

      // Tool labels, last and on top. Each starts beside its dot and steps up
      // and down until it finds room that nothing else has taken. A label
      // that finds none is left out: the dot still shows the tool ran, and a
      // word printed over another word says less than no word at all.
      ctx.font = "10px ui-monospace, Menlo, monospace";
      for (const L of labels) {
        const lw = ctx.measureText(L.text).width;
        let x = L.tx + (L.align === "right" ? -8 : L.align === "left" ? 8 : 0);
        if (L.align === "left" && x + lw > w - 4) x = w - 4 - lw;
        if (L.align === "right" && x - lw < 4) x = 4 + lw;
        if (L.align === "center") x = Math.max(4 + lw / 2, Math.min(w - 4 - lw / 2, x));
        const left = L.align === "right" ? x - lw : L.align === "center" ? x - lw / 2 : x;
        const home = L.ty + 3;
        let y = null, box = null;
        for (let step = 0; step <= 9 && y === null; step++) {
          for (const dir of step === 0 ? [1] : [-1, 1]) {
            const cand = home + dir * step * LINE;
            if (cand < 11 || cand > h - 4) continue;
            const b = { x0: left - 3, x1: left + lw + 3, y0: cand - 9, y1: cand + 3 };
            if (taken.some((t) => overlaps(t, b))) continue;
            y = cand; box = b; break;
          }
        }
        if (y === null) continue;
        taken.push(box);
        if (Math.abs(y - home) > 6) {           // moved: a hair line back to its dot
          ctx.strokeStyle = C.edge; ctx.lineWidth = 1;
          ctx.beginPath(); ctx.moveTo(L.tx, L.ty); ctx.lineTo(left + lw / 2, y - 3); ctx.stroke();
        }
        ctx.globalAlpha = .82; ctx.fillStyle = C.bin;
        ctx.fillRect(box.x0, box.y0, lw + 6, LINE);
        ctx.globalAlpha = 0.5 + L.heat * 0.5; ctx.fillStyle = C.cream;
        ctx.textAlign = L.align;
        ctx.fillText(L.text, x, y);
        ctx.globalAlpha = 1;
      }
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

  // ------------------------------------------------- views, brief and projects
  // Everything below builds DOM with textContent only. Server text is never
  // parsed as markup, and links are only made for http and https URLs.
  const MODE_LABEL = { demo: "Mock demo", sample: "Recorded sample", mock: "Mock model", live: "Live research" };
  const ANSWER_LABEL = { supported: "Supported", not_supported: "Not supported", unclear: "Unclear", not_applicable: "Not a yes/no question", none: "No conclusion" };
  const REVIEW_STATES = ["not reviewed", "in review", "reviewed", "needs changes"];
  const runProject = {};         // run name -> project id, for runs started from the guided entry or a refresh
  let pastRuns = [];
  let curView = "start", briefCtx = null, briefPrev = "start", lastRun = null, projectOpen = null;

  function h(tag, props, ...kids) {
    const n = document.createElement(tag);
    for (const k in props || {}) {
      const v = props[k];
      if (v == null || v === false) continue;
      if (k === "class") n.className = v;
      else if (k === "text") n.textContent = v;
      else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v === true ? "" : String(v));
    }
    for (const kid of kids.flat()) if (kid != null && kid !== false) n.append(kid);
    return n;
  }
  const httpUrl = (u) => { try { const x = new URL(String(u || "")); return x.protocol === "http:" || x.protocol === "https:" ? x.href : ""; } catch (_) { return ""; } };
  const fmtDate = (s) => { const d = new Date(s); return s && !isNaN(d) ? d.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" }) : String(s || ""); };
  const enc = encodeURIComponent;
  const modeLabel = (m) => MODE_LABEL[m] || m || "";

  async function apiText(path) {
    const r = await fetch(path, { headers: { "X-Mycelia-Token": TOKEN } });
    const t = await r.text();
    if (!r.ok) { let m = r.statusText; try { m = JSON.parse(t).error || m; } catch (_) { /* not JSON */ } throw new Error(m); }
    return t;
  }
  function download(name, text, mime) {
    const url = URL.createObjectURL(new Blob([text], { type: mime }));
    const a = h("a", { href: url, download: name });
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }

  function showView(name, focusHeading) {
    curView = name;
    $("start").hidden = name !== "start";
    $("run").hidden = name !== "run";
    $("projects").hidden = name !== "projects";
    $("brief").hidden = name !== "brief";
    $("past").hidden = !(name === "start" && pastRuns.length);
    document.querySelector("main").classList.toggle("viewing", name === "projects" || name === "brief");
    $("nav").hidden = REPLAY;
    $("nav-ask").setAttribute("aria-pressed", String(name === "start" || name === "run"));
    $("nav-projects").setAttribute("aria-pressed", String(name === "projects"));
    $("nav-brief").setAttribute("aria-pressed", String(name === "brief"));
    $("nav-brief").hidden = REPLAY || !(lastRun || briefCtx);
    if (focusHeading) {
      const t = { projects: $("projects-title"), brief: $("brief-title"), run: $("run-goal") }[name];
      if (t) { t.tabIndex = -1; t.focus(); }
    }
  }
  $("nav-ask").addEventListener("click", () => { showView(live ? "run" : "start", true); if (!live && THEME !== "serious") $("goal").focus(); });
  $("nav-projects").addEventListener("click", () => showProjects());
  $("nav-brief").addEventListener("click", () => { if (briefCtx && curView !== "brief") openBrief(briefCtx); else if (lastRun) openBrief({ run: lastRun }); });
  $("brief-btn").addEventListener("click", () => { if (lastRun) openBrief({ run: lastRun }); });
  $("brief-back").addEventListener("click", () => {
    if (briefCtx && briefCtx.project && briefPrev !== "run") return openProject(briefCtx.project);
    if (briefPrev === "projects") return showProjects();
    showView(briefPrev === "run" ? "run" : "start", true);
  });
  $("projects-back").addEventListener("click", () => showProjects());

  // ---- guided entry
  let entry = "free";
  function setEntry(mode) {
    entry = mode;
    $("goal").hidden = mode !== "free";
    $("guided-fields").hidden = mode !== "guided";
    $("guided-hint").hidden = mode !== "guided";
    $("entry-free").setAttribute("aria-pressed", String(mode === "free"));
    $("entry-guided").setAttribute("aria-pressed", String(mode === "guided"));
    $("start-err").textContent = "";
  }
  $("entry-free").addEventListener("click", () => { setEntry("free"); $("goal").focus(); });
  $("entry-guided").addEventListener("click", () => { setEntry("guided"); $("g-target").focus(); });
  if (REPLAY) $("entry-switch").hidden = true;

  async function startGuided(target, disease, provider) {
    target = target.trim(); disease = disease.trim();
    if (!target || !disease) { fail("Type both a target and a disease."); return; }
    let p;
    try { p = await api("/api/project", { target, disease }); } catch (e) { fail(e.message); return; }
    return start({ mode: "live", target, disease, provider: provider || $("provider").value, _project: p.id });
  }
  function fail(msg) {
    $("start-err").textContent = msg;
    if (curView === "projects") $("projects-err").textContent = msg;
    if (curView === "brief") $("brief-status").textContent = msg;
    if (THEME === "serious") note(msg);
  }

  // ---- brief view
  async function openBrief(ctx, keepScroll) {
    if (curView !== "brief") briefPrev = curView;
    const y = keepScroll ? window.scrollY : 0;
    briefCtx = ctx;
    showView("brief", !keepScroll);
    $("brief-status").textContent = "Loading the evidence brief…";
    if (!keepScroll) $("brief-body").textContent = "";
    const q = ctx.project ? `project=${enc(ctx.project)}&v=${enc(ctx.version || "")}` : `run=${enc(ctx.run)}`;
    let b;
    try { b = await api(`/api/brief?${q}`); } catch (e) { $("brief-status").textContent = `Cannot open the brief: ${e.message}`; return; }
    ctx.brief = b;
    if (ctx.project && !ctx.version) ctx.version = b.version;
    $("brief-status").textContent = "";
    renderBrief(b, ctx);
    if (keepScroll) window.scrollTo(0, y);
  }

  function idLinks(ids, jump) {
    const out = [];
    ids.forEach((id, i) => { if (i) out.push(", "); out.push(jump(id)); });
    return out;
  }
  function renderBrief(b, ctx) {
    const body = $("brief-body");
    body.textContent = "";
    const rows = new Map();
    let filter, count;
    const appendixIds = new Set(b.appendix.map((e) => e.id));
    const reducedNow = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
    function jumpTo(id) {
      const row = rows.get(id);
      if (!row) return;
      if (row.hidden) { filter.value = ""; filter.dispatchEvent(new Event("input")); }
      body.querySelectorAll("tr.hit").forEach((r) => r.classList.remove("hit"));
      row.classList.add("hit");
      row.scrollIntoView({ block: "center", behavior: reducedNow() ? "auto" : "smooth" });
      row.focus({ preventScroll: true });
    }
    const link = (id) => (appendixIds.has(id)
      ? h("a", { href: `#ev-${enc(id)}`, class: "ev-link", text: id, onclick: (e) => { e.preventDefault(); jumpTo(id); } })
      : h("span", { class: "ev-id", text: id }));

    const printUrl = ctx.project ? `/projects/${enc(ctx.project)}/v${enc(ctx.version)}.html` : `/runs/${enc(b.run)}/brief.html`;
    const stem = ctx.project ? `${ctx.project}-v${ctx.version}` : b.run;
    const exportBtn = (fmt, label, mime) => h("button", { type: "button", class: "btn", text: label, onclick: async (e) => {
      const btn = e.currentTarget; btn.disabled = true;
      try {
        const q = ctx.project ? `project=${enc(ctx.project)}&v=${enc(ctx.version)}` : `run=${enc(b.run)}`;
        download(`brief-${stem.replace(/[^\w.-]+/g, "_")}.${fmt}`, await apiText(`/api/brief/export?${q}&format=${fmt}`), mime);
        $("brief-status").textContent = `${label} downloaded.`;
      } catch (err) { $("brief-status").textContent = `Export failed: ${err.message}`; }
      btn.disabled = false;
    } });

    // Mode banner first: a mock demo or a replay must never be mistaken for research.
    body.append(h("p", { class: `mode-banner mode-${b.mode}`, role: "note" }, h("strong", { text: `${modeLabel(b.mode)}. ` }), b.mode_text));
    body.append(h("h3", { class: "b-goal", text: b.goal }));
    body.append(h("p", { class: "b-meta" },
      `Run `, h("code", { text: b.run }), ` · ${fmtDate(b.made_at)}`, b.provider ? ` · ${nice(b.provider)}` : "",
      ctx.project ? ` · project version ${ctx.version}` : ""));

    const bar = h("div", { class: "b-actions no-print", role: "group", "aria-label": "Export and save" },
      h("a", { class: "btn primary", href: printUrl, target: "_blank", rel: "noopener", text: "Print / PDF" }),
      exportBtn("md", "Markdown", "text/markdown"), exportBtn("csv", "CSV", "text/csv"), exportBtn("json", "JSON", "application/json"));
    if (ctx.project) bar.append(h("button", { type: "button", class: "btn", text: "Open project", onclick: () => openProject(ctx.project) }));
    else bar.append(h("button", { type: "button", class: "btn", text: "Save to project", onclick: (e) => saveRunToProject(b, e.currentTarget) }));
    body.append(bar);

    const d = b.decision;
    body.append(sec("Decision",
      h("p", { class: `b-answer ans-${d.answer}`, text: d.label }),
      h("p", { text: d.statement }),
      d.evidence_status_text && h("p", { class: "b-muted", text: `Evidence status: ${d.evidence_status_text}` }),
      d.blocking && d.blocking.toLowerCase() !== "none" && h("p", { class: "b-muted", text: `Blocking problem: ${d.blocking}` }),
      d.note && h("p", { class: "b-muted", text: d.note })));

    const side = (title, list) => sec(title, list.length ? h("ul", { class: "b-list" }, list.map((e) => h("li", null,
      link(e.id), " ", e.title && e.title !== e.id ? e.title : "",
      e.strongest && h("span", { class: "b-tag", text: "strongest" }),
      !e.found && h("span", { class: "b-tag warn", text: "not in the record" })))) : h("p", { class: "b-muted", text: "None cited." }));
    body.append(side("Main evidence", b.evidence_for), side("Counterevidence", b.evidence_against));

    const notes = (b.review && b.review.notes) || [];
    body.append(sec("Review status", h("p", null, h("span", { class: "b-tag", text: (b.review && b.review.status) || "not reviewed" })),
      notes.length ? h("ul", { class: "b-list", "aria-label": "Reviewer notes" }, notes.map((n) => h("li", null,
        h("span", { class: "b-muted", text: `${fmtDate(n.at)} · ${n.author || "reviewer"}` }),
        n.evidence_id ? [" on ", link(n.evidence_id)] : "", ": ", n.text || "",
        n.status && h("span", { class: "b-tag", text: n.status })))) : h("p", { class: "b-muted", text: ctx.project ? "No reviewer notes on this version yet." : "Save this brief to a project to add reviewer notes." })));

    const plain = (title, xs, empty) => sec(title, xs.length ? h("ul", { class: "b-list" }, xs.map((x) => h("li", { text: x }))) : h("p", { class: "b-muted", text: empty }));
    body.append(plain("Gaps", b.gaps, "None recorded."), plain("What would change the conclusion", b.would_change, "Nothing named."));

    if (b.changes) {
      const c = b.changes, items = [];
      if (c.alerts && c.alerts.length) {
        for (const a of c.alerts) items.push(h("li", { text: `${a.severity === "high" ? "Important: " : ""}${a.text}` }));
      } else {
        if (c.answer) items.push(h("li", { text: `Answer changed from ${ANSWER_LABEL[c.answer.from] || c.answer.from} to ${ANSWER_LABEL[c.answer.to] || c.answer.to}.` }));
        if (c.added.length) items.push(h("li", null, "New evidence: ", idLinks(c.added, link)));
        if (c.removed.length) items.push(h("li", { text: `No longer found: ${c.removed.join(", ")}` }));
        for (const x of c.changed) items.push(h("li", null, link(x.id), ` changed: ${x.fields.join(", ")}`));
      }
      body.append(sec("Changes since the last version", h("ul", { class: "b-list" }, items.length ? items : h("li", { text: "No evidence changed." }))));
    }

    // Appendix: every id above lands on one of these rows, and each row opens its source.
    filter = h("input", { id: "b-q", type: "search", class: "b-search", autocomplete: "off", "aria-describedby": "b-count" });
    count = h("p", { id: "b-count", class: "b-muted no-print", "aria-live": "polite", text: `${b.appendix.length} items` });
    const noteField = () => body.querySelector("#n-ev");
    const tbody = h("tbody");
    b.appendix.forEach((e, i) => {
      const url = httpUrl(e.url), label = e.citation || e.title || e.source_type || e.id;
      const tr = h("tr", { id: `ev-row-${i}`, tabindex: "-1" },
        h("td", { class: "id", text: e.id }),
        h("td", null, e.kind, e.cited ? h("span", { class: `b-tag cite-${e.cited}`, text: e.cited === "for" ? "cited for" : "cited against" }) : ""),
        h("td", null, url ? h("a", { href: url, target: "_blank", rel: "noopener noreferrer", text: label }) : h("span", { text: label }),
          h("div", { class: "b-muted", text: url ? e.source_type : `${e.source_type || ""} (no link)`.trim() })),
        h("td", { text: e.date || "" }),
        h("td", null, e.excerpt || "", (e.scope_flags || []).map((f) => h("span", { class: "b-tag warn", text: f }))),
        h("td", { text: e.review || "" }),
        ctx.project ? h("td", { class: "no-print" }, h("button", { type: "button", class: "link", text: "Note", "aria-label": `Add a note on ${e.id}`, onclick: () => {
          const sel = noteField(); if (!sel) return;
          sel.value = e.id; $("n-text").focus(); $("n-text").scrollIntoView({ block: "center", behavior: reducedNow() ? "auto" : "smooth" });
        } })) : null);
      tr.dataset.search = [e.id, e.kind, e.cited, e.citation, e.title, e.source_type, e.date, e.excerpt, (e.scope_flags || []).join(" "), e.review, e.url].join(" ").toLowerCase();
      rows.set(e.id, tr); tbody.append(tr);
    });
    filter.addEventListener("input", () => {
      const t = filter.value.trim().toLowerCase();
      let n = 0;
      for (const tr of rows.values()) { const hit = !t || tr.dataset.search.includes(t); tr.hidden = !hit; if (hit) n++; }
      count.textContent = `${n} of ${b.appendix.length} shown`;
    });
    const th = (t, cls) => h("th", { scope: "col", text: t, class: cls });
    body.append(sec("Evidence appendix",
      h("label", { class: "b-searchlabel no-print", for: "b-q" }, h("span", { text: "Search the evidence" }), filter), count,
      h("div", { class: "tablewrap", role: "region", "aria-label": "Evidence appendix table", tabindex: "0" },
        h("table", { class: "b-table" }, h("thead", null, h("tr", null, th("Id"), th("Kind"), th("Source"), th("Date"), th("Excerpt and scope flags"), th("Review"), ctx.project ? th("Note", "no-print") : null)), tbody))));

    if (ctx.project) body.append(noteForm(b, ctx));
  }
  function sec(title, ...kids) {
    const id = `b-h-${title.toLowerCase().replace(/\W+/g, "-")}`;
    return h("section", { class: "b-sec", "aria-labelledby": id }, h("h3", { id, text: title }), ...kids);
  }

  function noteForm(b, ctx) {
    let author = ""; try { author = localStorage.getItem("mycelia-author") || ""; } catch (_) { /* storage off */ }
    const msg = h("p", { class: "b-muted", role: "status", "aria-live": "polite" });
    const sel = (id, opts) => h("select", { id }, opts.map(([v, t]) => h("option", { value: v, text: t })));
    const ev = sel("n-ev", [["", "No specific evidence"], ...b.appendix.map((e) => [e.id, e.id])]);
    const st = sel("n-status", [["", "Leave unchanged"], ...REVIEW_STATES.map((s) => [s, s])]);
    const form = h("form", { class: "note-form no-print", autocomplete: "off" },
      h("label", { for: "n-text" }, h("span", { text: "Reviewer note" }), h("textarea", { id: "n-text", rows: "3", maxlength: "4000" })),
      h("div", { class: "note-row" },
        h("label", { for: "n-ev" }, h("span", { text: "About evidence (optional)" }), ev),
        h("label", { for: "n-status" }, h("span", { text: "Review status (optional)" }), st),
        h("label", { for: "n-author" }, h("span", { text: "Your name (optional)" }), h("input", { id: "n-author", maxlength: "80", value: author }))),
      h("div", { class: "note-row" }, h("button", { type: "submit", class: "btn primary", text: "Add note" }), msg));
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const text = $("n-text").value.trim(), status = st.value;
      if (!text && !status) { msg.textContent = "Type a note or choose a review status."; return; }
      const a = $("n-author").value.trim();
      try { localStorage.setItem("mycelia-author", a); } catch (_) { /* storage off */ }
      try {
        await api("/api/project/note", { id: ctx.project, text, version: ctx.version, evidence_id: ev.value, author: a, status });
        await openBrief(ctx, true);
        $("brief-status").textContent = "Note saved.";
        // The brief was redrawn: put focus back in the note box, ready for the next note.
        if ($("n-text")) $("n-text").focus();
      } catch (err) { msg.textContent = err.message; }
    });
    return h("section", { class: "b-sec no-print", "aria-labelledby": "b-h-notes" }, h("h3", { id: "b-h-notes", text: "Add a reviewer note" }), form);
  }

  async function saveRunToProject(b, btn) {
    if (btn) btn.disabled = true;
    try {
      let id = runProject[b.run];
      if (!id) id = (await api("/api/project", { goal: b.goal })).id;
      const v = await api("/api/project/save", { id, run: b.run });
      $("brief-status").textContent = `Saved as version ${v.v}.`;
      runProject[b.run] = id;
      await openBrief({ project: id, version: v.v });
      $("brief-status").textContent = `Saved as version ${v.v} of this project.`;
    } catch (e) { $("brief-status").textContent = `Not saved: ${e.message}`; if (btn) btn.disabled = false; }
  }

  // ---- when a run finishes
  async function onRunFinished(run, s) {
    if (REPLAY) return;
    lastRun = run;
    $("brief-btn").hidden = false;
    $("nav-brief").hidden = false;
    lineAction("m ok", "Evidence brief.", "Decision, evidence for and against, gaps and a searchable appendix.", "Open the brief", () => openBrief({ run }));
    const pid = runProject[run];
    remember("mycelia-save", "");
    if (!pid) return;
    if (s.failed) return note("The run stopped with a problem, so it was not saved to the project.");
    try {
      const v = await api("/api/project/save", { id: pid, run });
      note(`Saved as version ${v.v} of the project.`);
      setStatus("done", `Saved as version ${v.v}`);
      if (curView === "run") openBrief({ project: pid, version: v.v });
      else lineAction("m ok", "Saved.", `Version ${v.v} of the project.`, "Open it", () => openBrief({ project: pid, version: v.v }));
    } catch (e) { note(`Could not save to the project: ${e.message}`); }
  }
  function lineAction(cls, bold, text, label, fn) {
    const d = line(cls, text, { bold });
    d.append(" ", h("button", { type: "button", class: "link", text: label, onclick: fn }));
    return d;
  }

  // ---- projects
  const answerText = (a) => ANSWER_LABEL[a] || a || "";
  const changeSummary = (c) => {
    if (!c) return "First version";
    if (c.summary) return c.summary.length > 180 ? c.summary.slice(0, 177) + "..." : c.summary;
    const bits = [];
    if (c.answer) bits.push(`answer ${answerText(c.answer.from)} to ${answerText(c.answer.to)}`);
    if (c.added.length) bits.push(`${c.added.length} new`);
    if (c.removed.length) bits.push(`${c.removed.length} gone`);
    if (c.changed.length) bits.push(`${c.changed.length} changed`);
    return bits.join(", ") || "No change";
  };
  async function refreshRuns() {
    try { pastRuns = (await api("/api/state")).runs || []; } catch (_) { /* keep the old list */ }
  }
  function runList(ul, list) {
    ul.textContent = "";
    for (const r of list) {
      const li = h("li", null, h("span", { text: r.goal || r.name }));
      const acts = h("div", { class: "run-acts" });
      acts.append(h("button", { type: "button", class: "link", text: "Brief", "aria-label": `Evidence brief for ${r.goal || r.name}`, onclick: () => openBrief({ run: r.name }) }));
      if (r.report) acts.append(" ", h("a", { href: `/runs/${enc(r.name)}/report.html`, target: "_blank", rel: "noopener", text: "Report" }));
      li.append(acts); ul.append(li);
    }
  }
  async function showProjects() {
    projectOpen = null;
    showView("projects", true);
    $("projects-back").hidden = true;
    $("projects-title").textContent = "Projects";
    $("projects-err").textContent = "";
    $("projects-note").textContent = "Local history on this computer. Each project keeps versions of an evidence brief and your review notes.";
    const box = $("projects-body");
    box.textContent = "Loading…";
    let data;
    try { data = await api("/api/projects"); await refreshRuns(); } catch (e) { box.textContent = ""; $("projects-err").textContent = e.message; return; }
    box.textContent = "";
    if (!data.projects.length) box.append(h("p", { class: "empty", text: "No projects yet. Ask by target and disease, or open a past run's brief and save it to a project." }));
    else box.append(h("div", { class: "tablewrap", role: "region", "aria-label": "Projects", tabindex: "0" }, h("table", { class: "b-table" },
      h("thead", null, h("tr", null, ["Project", "Versions", "Answer", "Watch", "Review", "Updated"].map((t) => h("th", { scope: "col", text: t })))),
      h("tbody", null, data.projects.map((p) => {
        const w = p.watch || {};
        const watchText = w.enabled === false ? "off" : (p.due ? "due now" : (w.next_due ? `next ${fmtDate(w.next_due)}` : "not checked"));
        return h("tr", null,
          h("td", null, h("button", { type: "button", class: "link", text: p.title || p.id, onclick: () => openProject(p.id) }),
            p.goal && p.goal !== p.title ? h("div", { class: "b-muted", text: p.goal }) : null,
            p.change_summary ? h("div", { class: "b-muted", text: `Latest change: ${p.change_summary}` }) : null),
          h("td", { text: String(p.versions) }), h("td", { text: answerText(p.answer) }),
          h("td", null, h("span", { class: "b-tag", text: watchText }),
            w.interval_days ? h("div", { class: "b-muted", text: `every ${w.interval_days}d` }) : null),
          h("td", { text: p.reviewed }), h("td", { text: fmtDate(p.updated) }));
      })))));
    box.append(h("h3", { class: "past-title", id: "pr-title", text: "Past runs" }));
    const ul = h("ul", { class: "runlist", "aria-labelledby": "pr-title" });
    runList(ul, pastRuns.slice(0, 15));
    box.append(pastRuns.length ? ul : h("p", { class: "empty", text: "No past runs yet." }));
    box.append(h("p", { class: "b-muted", text: `Saved in ${data.root}` }));
  }
  async function openProject(id) {
    projectOpen = id;
    showView("projects", true);
    $("projects-err").textContent = "";
    const box = $("projects-body");
    box.textContent = "Loading…";
    let p;
    try { p = await api(`/api/project?id=${enc(id)}`); } catch (e) { box.textContent = ""; $("projects-err").textContent = e.message; return; }
    $("projects-title").textContent = p.title || p.id;
    $("projects-back").hidden = false;
    $("projects-note").textContent = p.goal;
    box.textContent = "";
    const msg = h("p", { class: "b-muted", role: "status", "aria-live": "polite" });
    const provName = () => $("provider").value || "mock";
    box.append(h("div", { class: "b-actions" },
      h("button", { type: "button", class: "btn primary", text: "Refresh (new live run)", onclick: async (e) => {
        if (live) { msg.textContent = "A run is already in progress."; return; }
        e.currentTarget.disabled = true;
        msg.textContent = `Starting a new live run with ${nice(provName())}. When it stops, it is saved here as the next version.`;
        const r = await start({ mode: "live", goal: p.goal, provider: provName(), _project: p.id });
        if (!r) { e.currentTarget.disabled = false; msg.textContent = $("projects-err").textContent; }
      } }), msg));
    box.append(h("p", { class: "b-muted", text: `Refresh uses the model and workers chosen on the Ask page (now ${nice(provName())}${provName() === "mock" ? ": a mock model gives simulated results" : ""}).` }));
    if (p.target || p.disease) box.append(h("p", { class: "b-muted", text: `Target: ${p.target || "n/a"} · Disease: ${p.disease || "n/a"}` }));
    const w = p.watch || {};
    const watchMsg = h("span", { class: "b-muted", role: "status", "aria-live": "polite" });
    const daysInput = h("input", { type: "number", min: "1", max: "365", value: String(w.interval_days || 7), "aria-label": "Watch interval in days", style: "width:5.5em" });
    box.append(h("div", { class: "b-actions" },
      h("span", { class: "b-muted", text: "Watch every " }), daysInput, h("span", { class: "b-muted", text: " days" }),
      h("button", { type: "button", class: "btn", text: "Save watch", onclick: async () => {
        try {
          const r = await api("/api/project/watch", { id: p.id, interval_days: Number(daysInput.value), enabled: true });
          watchMsg.textContent = `Watch saved: every ${r.watch.interval_days} days, next due ${fmtDate(r.watch.next_due)}.`;
        } catch (e) { watchMsg.textContent = e.message; }
      } }), watchMsg));
    box.append(h("p", { class: "b-muted", text: `Watch: ${w.enabled === false ? "off" : `every ${w.interval_days || 7} days`} · last checked ${w.last_checked ? fmtDate(w.last_checked) : "never"} · ${p.due ? "due now" : `next due ${w.next_due ? fmtDate(w.next_due) : "not scheduled"}`}` }));
    const vs = [...p.versions].reverse();
    if (p.versions && p.versions.length) {
      const latest = p.versions[p.versions.length - 1];
      if (latest.changes && latest.changes.summary) box.append(h("p", { class: "b-muted", role: "status", text: `Latest change: ${latest.changes.summary}` }));
    }
    box.append(h("h3", { class: "past-title", id: "v-title", text: "Versions" }));
    box.append(vs.length ? h("div", { class: "tablewrap", role: "region", "aria-label": "Versions", tabindex: "0" }, h("table", { class: "b-table" },
      h("thead", null, h("tr", null, ["Version", "Made", "Kind", "Answer", "Review", "Changes", ""].map((t) => h("th", { scope: "col", text: t })))),
      h("tbody", null, vs.map((v) => h("tr", null,
        h("td", { text: `v${v.v}` }), h("td", { text: fmtDate(v.made_at) }), h("td", null, h("span", { class: `b-tag mode-tag-${v.mode}`, text: modeLabel(v.mode) })),
        h("td", { text: answerText(v.answer) }), h("td", { text: v.review_status }), h("td", { text: changeSummary(v.changes) }),
        h("td", null, h("button", { type: "button", class: "btn", text: "View brief", "aria-label": `View brief for version ${v.v}`, onclick: () => openBrief({ project: p.id, version: v.v }) }))))))
    ) : h("p", { class: "empty", text: "No saved version yet. Run the question, then save the run." }));
    if (p.notes.length) {
      box.append(h("h3", { class: "past-title", text: "Reviewer notes" }), h("ul", { class: "b-list" }, [...p.notes].reverse().map((n) => h("li", null,
        h("span", { class: "b-muted", text: `${fmtDate(n.at)} · ${n.author || "reviewer"} · v${n.version}${n.evidence_id ? ` · ${n.evidence_id}` : ""}` }), ": ", n.text, n.status && h("span", { class: "b-tag", text: n.status })))));
    }
  }

  async function boot() {
    await loadState();
    // Keep the view if the person already opened Projects or a brief while the page loaded.
    if (curView === "start") showView("start");
    if (THEME === "serious") $("prompt-text").focus();
    const refresh = $("conn-refresh");
    if (refresh) refresh.addEventListener("click", () => conn.load(true));
    conn.load(true);
    if (REPLAY) return replay.intro();
    // A reload re-attaches to the server's session: a run still in progress or
    // the last finished run, so its transcript, report and brief stay reachable.
    const d = await api("/api/events?since=0");
    if (runName) return;                       // a run was started while the page loaded
    if (d.run && d.state) {
      if (d.state.ended && recall("mycelia-closed") === d.run) {      // closed with "New": stay on the start page
        lastRun = d.run; $("nav-brief").hidden = false;
        return;
      }
      const [run, project] = recall("mycelia-save").split("\n");
      if (project && run === d.run) runProject[run] = project;
      openRun({ run: d.run, goal: d.goal }, { mode: d.mode || "live", provider: d.provider }, d.state);
    }
  }
  boot().catch((e) => { $("start-err").textContent = "Cannot reach Mycelia: " + e.message; });
})();
