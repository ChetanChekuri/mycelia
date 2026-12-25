// Mycelia yellow mock. Everything here runs in the browser on three synthetic
// records; nothing is sent anywhere. waitlist.js (shared with the main site)
// expects a global get().
function get(id) { return document.getElementById(id); }

(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const wait = ms => new Promise(r => setTimeout(r, reduced ? 0 : ms));

  // ---------------------------------------------------------- hero typing
  const typed = get('hero-typed');
  const goals = ['Which claims in the Study 17 brief can we support?',
                 'Is there clinical evidence for this Crohn’s target?',
                 'Do the citations match the bibliography?'];
  (async () => {
    if (reduced) { typed.textContent = goals[0]; return; }
    for (let g = 0; ; g = (g + 1) % goals.length) {
      for (const ch of goals[g]) { typed.textContent += ch; await wait(38); }
      await wait(2200);
      while (typed.textContent) { typed.textContent = typed.textContent.slice(0, -1); await wait(14); }
      await wait(400);
    }
  })();

  // ---------------------------------------------------------- odometers
  // Each digit is a vertical strip 0-9 that rolls to its final value.
  document.querySelectorAll('.odo').forEach(el => {
    const value = el.dataset.value;
    el.setAttribute('role', 'img');
    el.setAttribute('aria-label', value);
    for (const ch of value) {
      const col = document.createElement('span');
      col.className = 'col';
      col.setAttribute('aria-hidden', 'true');
      if (/\d/.test(ch)) {
        const strip = document.createElement('span');
        strip.className = 'strip';
        const spins = 2 + Math.floor(Math.random() * 2);
        for (let i = 0; i <= spins * 10 + +ch; i++) {
          const d = document.createElement('span');
          d.textContent = i % 10;
          strip.append(d);
        }
        strip.dataset.stop = String(spins * 10 + +ch);
        col.append(strip);
      } else col.textContent = ch;
      el.append(col);
    }
  });
  function roll(card) {
    card.querySelectorAll('.strip').forEach(s => {
      s.style.transform = 'translateY(-' + s.dataset.stop + 'em)';
    });
  }

  // ---------------------------------------------------------- reveal on scroll
  document.querySelectorAll('.meter').forEach(m => m.style.setProperty('--fill', 0));
  const seen = new IntersectionObserver(entries => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      const el = e.target;
      el.classList.add('in');
      if (el.matches('.verdict')) roll(el);
      if (el.matches('.meter')) el.querySelector('i').parentElement.style.setProperty('--fill', el.dataset.to);
      if (el.id === 'console') startConsole();
      seen.unobserve(el);
    }
  }, { threshold: .35 });
  document.querySelectorAll('[data-reveal], .meter, #console').forEach(el => seen.observe(el));

  // ---------------------------------------------------------- console
  const log = get('log'), state = get('state'), form = get('prompt'), input = get('cmd');
  const palette = get('palette');
  const records = [
    { id: 'find-0006', verdict: 'admit', name: 'Citations', tool: 'read_literature',
      source: 'sample://study-17/literature', score: '0.90',
      note: 'The index lists both L-21 and L-34.',
      excerpt: 'Index entries L-21 and L-34 present. Both match the brief.' },
    { id: 'find-0005', verdict: 'defer', name: 'Trial outcomes', tool: 'read_clinical',
      source: 'sample://study-17/clinical', score: '0.50',
      note: 'Results are not posted; success is unestablished.',
      excerpt: 'Registry S-17. Status: complete. Primary endpoint listed. Results: not posted.' },
    { id: 'find-0004', verdict: 'reject', name: 'Record link', tool: 'read_target',
      source: 'sample://study-17/target', score: '0.10',
      note: 'The source lists T-421, not T-412.',
      excerpt: 'Record T-421. The brief cites T-412.' },
  ];
  const label = { admit: '✓ Admitted', defer: '— Deferred', reject: '✕ Rejected' };
  const commands = [
    ['/findings', 'Browse results and sources'],
    ['/inspect', 'Open one finding: /inspect find-0005'],
    ['/status', 'Progress of the sample run'],
    ['/replay', 'Run the sample again'],
    ['/clear', 'Clear the screen'],
    ['/help', 'List commands'],
  ];
  let started = false, running = false, rechecking = false, run = 0, assigned = 0, reviewed = 0;
  const history = []; let hIndex = 0;

  function line(text, cls = '') {
    const div = document.createElement('div');
    if (cls) div.className = cls;
    div.textContent = text;
    log.append(div);
    log.scrollTop = log.scrollHeight;
    return div;
  }
  function setState(s) { state.textContent = s; }

  // Every async task owns the generation it started. Incrementing `run`
  // invalidates whatever was in flight; stale tasks return without writing
  // to the log or the state label.
  function cancelTasks() {
    run++;
    running = false;
    rechecking = false;
  }

  async function sample() {
    const mine = ++run;
    running = true; rechecking = false; assigned = reviewed = 0;
    const alive = () => mine === run;
    log.textContent = '';
    setState('Planning');
    line('› Which claims in the Study 17 brief can we support?', 'y');
    await wait(500); if (!alive()) return;
    line('  3 opening questions', 'm');
    await wait(500); if (!alive()) return;
    line('● Cycle 1');
    line('  Check each claim against its source.', 'm');
    line('  3 jobs · 3 workers assigned', 'm');
    setState('Working');
    for (const r of records) {
      await wait(450); if (!alive()) return;
      line('  ↳ ' + r.tool.replace('read_', '').padEnd(11) + r.tool + '({})', 'm');
      assigned++;
    }
    await wait(700); if (!alive()) return;
    setState('Reviewing');
    for (const r of [...records].reverse()) {
      await wait(550); if (!alive()) return;
      line('  ' + label[r.verdict].padEnd(12) + r.name.padEnd(16) + r.note,
           r.verdict === 'admit' ? 'g' : r.verdict === 'defer' ? 'y' : 'r');
      reviewed++;
    }
    await wait(500); if (!alive()) return;
    summary();
  }
  // The end state of the sample, reached by playing it or by skipping ahead.
  function summary() {
    const count = verdict => records.filter(r => r.verdict === verdict).length;
    line('· Cycle 1 · ' + records.length + ' artifacts · ' + count('admit') + ' admitted · ' +
         count('defer') + ' deferred · ' + count('reject') + ' rejected · 6 simulated model calls', 'm');
    line('Type /findings to browse, or /inspect find-0005.', 'm');
    assigned = reviewed = records.length;
    running = false;
    setState('Done');
  }
  // Asking for results mid-run jumps to the end, so they are never shown
  // before they were reviewed and no late line lands inside them.
  function skipAhead() {
    if (!running) return;
    cancelTasks();
    line('  Skipped to the end of the sample.', 'm');
    summary();
  }
  function startConsole() { if (!started) { started = true; sample(); } }

  function findings() {
    if (!reviewed) { line('No findings yet. Type /replay to run the sample.', 'm'); return; }
    line('Evidence review', 'y');
    for (const r of records) {
      const row = document.createElement('div');
      row.className = 'row ' + r.verdict;
      const id = document.createElement('button');
      id.type = 'button'; id.className = 'link'; id.textContent = r.id;
      id.addEventListener('click', () => exec('/inspect ' + r.id));
      const name = document.createElement('span'); name.textContent = label[r.verdict] + '  ' + r.name;
      const note = document.createElement('span'); note.textContent = r.note;
      row.append(id, name, note);
      log.append(row);
    }
    log.scrollTop = log.scrollHeight;
  }
  function inspect(id) {
    if (!reviewed) { line('No findings yet. Type /replay to run the sample.', 'm'); return; }
    const r = records.find(x => x.id === id.trim()) || records.find(x => x.name.toLowerCase().includes(id.trim().toLowerCase()));
    if (!r) { line('No finding “' + id + '”. Try /findings.', 'r'); return; }
    line('  ' + label[r.verdict] + '  ' + r.name);
    for (const [k, v] of [['Review', r.note], ['Score', r.score], ['Source', r.source], ['Tool', r.tool], ['Excerpt', r.excerpt]])
      line('  ' + k.padEnd(9) + v, k === 'Excerpt' ? 'y' : 'm');
  }
  function status() {
    line('Study 17 sample · cycle 1 · ' + (running ? 'running' : reviewed ? 'done' : 'not running'), 'y');
    line('  Jobs sent ' + assigned + '/3 · reviewed ' + reviewed + '/3 · simulated, no real spend', 'm');
  }

  async function exec(raw) {
    const cmd = raw.trim();
    if (!cmd) return;
    history.push(cmd); hIndex = history.length;
    const [head, ...rest] = cmd.split(/\s+/);
    const name = head.toLowerCase();
    if (name === '/replay') { line('› ' + cmd, 'y'); return sample(); }
    if (name === '/clear') {
      // Clearing mid-run stops the run; a finished run keeps its findings.
      if (running) assigned = reviewed = 0;
      cancelTasks();
      log.textContent = '';
      setState(reviewed ? 'Done' : 'Ready');
      return;
    }
    line('› ' + cmd, 'y');
    switch (name) {
      case '/findings': skipAhead(); return findings();
      case '/inspect':
        if (!rest.length) return line('Usage: /inspect find-0005', 'm');
        skipAhead(); return inspect(rest.join(' '));
      case '/status': return status();
      case '/help': for (const [c, d] of commands) line('  ' + c.padEnd(11) + d, 'm'); return;
    }
    if (head.startsWith('/')) { line('Unknown command. Type /help.', 'r'); return; }
    // Plain text is a direction. Match it to a record and recheck that record.
    const r = /trial|clinical|outcome|registry|result/i.test(cmd) ? records[1]
            : /cit|paper|literature|pubmed|index/i.test(cmd) ? records[0]
            : /record|target|protein|uniprot|link|\bid\b/i.test(cmd) ? records[2] : null;
    if (!r) { line('Noted. The planner will take that into account next cycle.', 'm'); return; }
    skipAhead();
    if (!reviewed) { line('Nothing to recheck yet. Type /replay to run the sample.', 'm'); return; }
    if (rechecking) line('  Previous recheck replaced.', 'm');
    const mine = ++run;
    rechecking = true;
    setState('Working');
    line('  Rechecking ' + r.name.toLowerCase() + ' with ' + r.tool + '…', 'm');
    await wait(900);
    if (mine !== run) return;
    rechecking = false;
    line('  ' + r.source + ' unchanged. ' + label[r.verdict] + ': ' + r.note,
         r.verdict === 'admit' ? 'g' : r.verdict === 'defer' ? 'y' : 'r');
    setState('Done');
  }

  // Command palette, shown while the input starts with "/".
  let pick = 0, matches = [];
  function closePalette() {
    palette.hidden = true;
    palette.textContent = '';
    matches = [];
    input.setAttribute('aria-expanded', 'false');
    input.removeAttribute('aria-activedescendant');
  }
  function showPalette() {
    const v = input.value;
    matches = v.startsWith('/') && !v.includes(' ') ? commands.filter(([c]) => c.startsWith(v.toLowerCase())) : [];
    if (!matches.length) { closePalette(); return; }
    palette.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    palette.textContent = '';
    pick = Math.max(0, Math.min(pick, matches.length - 1));
    matches.forEach(([c, d], i) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.id = 'palette-opt-' + i;
      b.tabIndex = -1;
      b.setAttribute('role', 'option');
      b.setAttribute('aria-selected', String(i === pick));
      const name = document.createElement('b'); name.textContent = c;
      const desc = document.createElement('span'); desc.textContent = d;
      b.append(name, desc);
      let picked = false;
      const once = () => { if (picked) return; picked = true; choose(i); };
      b.addEventListener('mousedown', e => { e.preventDefault(); once(); });
      b.addEventListener('click', e => { e.preventDefault(); once(); });
      palette.append(b);
    });
    input.setAttribute('aria-activedescendant', 'palette-opt-' + pick);
  }
  function choose(i) {
    if (!matches[i]) return;
    const c = matches[i][0];
    input.value = c + (c === '/inspect' ? ' ' : '');
    pick = 0;
    closePalette();
    input.focus();
  }
  input.addEventListener('input', () => { pick = 0; showPalette(); });
  input.addEventListener('blur', () => { if (!palette.hidden) closePalette(); });
  input.addEventListener('keydown', e => {
    if (!palette.hidden && matches.length) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        pick = (pick + (e.key === 'ArrowDown' ? 1 : -1) + matches.length) % matches.length;
        showPalette(); return;
      }
      if (e.key === 'Enter' && input.value !== matches[pick][0]) { e.preventDefault(); choose(pick); return; }
      if (e.key === 'Escape') { e.preventDefault(); closePalette(); return; }
    }
    if (e.key === 'ArrowUp' && history.length) { e.preventDefault(); hIndex = Math.max(0, hIndex - 1); input.value = history[hIndex]; showPalette(); }
    if (e.key === 'ArrowDown' && history.length) { e.preventDefault(); hIndex = Math.min(history.length, hIndex + 1); input.value = history[hIndex] || ''; showPalette(); }
  });
  form.addEventListener('submit', e => {
    e.preventDefault();
    startConsole();
    const v = input.value; input.value = ''; closePalette();
    exec(v);
  });
  document.querySelectorAll('.quick [data-cmd]').forEach(b =>
    b.addEventListener('click', () => { startConsole(); exec(b.dataset.cmd); }));

  // ---------------------------------------------------------- film switch
  // Both cuts share one timeline, so switching keeps the playback position.
  const video = get('overview');
  const styleButtons = [...document.querySelectorAll('.video-style button')];
  styleButtons.forEach(b => b.addEventListener('click', () => {
    const style = b.dataset.style, src = 'media/overview-' + style + '.mp4';
    styleButtons.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    if (video.getAttribute('src') === src) return;
    const time = video.currentTime, playing = !video.paused && !video.ended;
    video.poster = 'media/overview-' + style + '.jpg';
    video.src = src;
    if (time > 0 || playing) {
      video.addEventListener('loadedmetadata', () => {
        video.currentTime = Math.min(time, video.duration || time);
        if (playing) video.play().catch(() => {});
      }, { once: true });
      video.load();
    }
  }));
})();
