// Run the actual browser scripts against just the DOM and timer APIs they use.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const read = name => fs.readFileSync(path.join(__dirname, '../web-noir', name), 'utf8');
const html = read('index.html');

function setup(reduced = false) {
  const timers = new Set();
  const make = () => ({
    textContent: '', value: '', children: [], dataset: {},
    addEventListener(type, handler) { this['on' + type] = handler; },
    append(item) { this.children.push(item); },
    prepend(item) { this.children.unshift(item); },
    replaceChildren(...items) { this.children = items; },
    get childElementCount() { return this.children.length; }
  });
  const elements = new Map([...html.matchAll(/\bid="([^"]+)"/g)].map(m => [m[1], make()]));
  const get = id => elements.get(id);
  get('question').textContent = html.match(/id="question">([^<]+)/)[1];
  get('shortcuts').querySelectorAll = () => [get('term-pause')];
  const decisions = [...html.matchAll(/data-verdict="([^"]+)"/g)].map(([, verdict]) => {
    const count = make();
    return { dataset: { verdict }, querySelector: () => count };
  });
  const context = vm.createContext({
    document: {
      getElementById: get, createElement: make,
      querySelectorAll: selector => selector === '[data-verdict]' ? decisions : []
    },
    location: { hash: '' }, IntersectionObserver: class {},
    matchMedia: () => ({ matches: reduced }),
    setTimeout(fn) { timers.add(fn); return fn; },
    clearTimeout(fn) { timers.delete(fn); }
  });
  vm.runInContext(read('app.js'), context);
  vm.runInContext(read('console.js'), context);
  const terminal = vm.runInContext('researchConsole', context);
  function finish() {
    for (let i = 0; timers.size; i++) {
      assert.ok(i < 30, 'simulation must terminate');
      const [fn] = timers;
      timers.delete(fn);
      fn();
    }
  }
  terminal.enter();
  return { get, decisions, finish, terminal, timers };
}

for (const reduced of [false, true]) {
  test('automatic follow-up finishes without duplicate evidence, reduced motion ' + reduced, () => {
    const { get, decisions, finish, terminal, timers } = setup(reduced);
    if (reduced) assert.equal(timers.size, 0);
    finish();
    assert.equal(get('run-state').textContent, 'Complete');
    assert.equal(get('term-cycle').textContent, '02');
    assert.equal(get('term-workers').textContent, '0/3');
    assert.equal(get('term-pause').textContent, '/replay');
    assert.match(get('output').children.at(-1).textContent, /stays open/);
    terminal.submit('trial results');
    finish();
    assert.equal(get('term-cycle').textContent, '03');
    assert.deepEqual(decisions.map(b => b.querySelector('b').textContent), [1, 1, 1]);
    decisions.find(b => b.dataset.verdict === 'defer').onclick();
    const record = get('output').children.flatMap(row => row.children).find(el => el.className === 'record');
    record.onclick();
    assert.match(get('output').children.at(-1).textContent, /clinicaltrials_search/);
  });
}

test('pause, resume, stop and replay share one timeline', () => {
  const { get, finish, terminal, timers } = setup();
  const control = get('term-pause');
  control.onclick();
  assert.equal(timers.size, 0);
  assert.equal(control.textContent, '/resume');
  terminal.submit('/findings');
  assert.match(get('output').children.at(-1).textContent, /No matching records/);
  terminal.submit('citations');
  control.onclick();
  finish();
  assert.equal(get('term-cycle').textContent, '03');
  control.onclick();
  assert.equal(get('term-cycle').textContent, '01');
  terminal.submit('/quit');
  finish();
  assert.equal(get('run-state').textContent, 'Stopped');
  control.onclick();
  finish();
  assert.equal(get('run-state').textContent, 'Complete');
  assert.equal(get('term-cycle').textContent, '02');
});

// The live site's console (web/), driven through its form like a visitor would.
function site() {
  const web = name => fs.readFileSync(path.join(__dirname, '../web', name), 'utf8');
  const timers = [];
  const make = () => {
    let text = '';
    return {
      value: '', className: '', dataset: {}, style: { setProperty() {} }, children: [], attrs: {}, on: {},
      get textContent() { return text + this.children.map(c => c.textContent).join(' '); },
      set textContent(v) { text = String(v); this.children = []; },
      append(...items) { this.children.push(...items); },
      setAttribute(k, v) { this.attrs[k] = v; },
      getAttribute(k) { return this.attrs[k]; },
      removeAttribute(k) { delete this.attrs[k]; },
      addEventListener(type, handler) { this.on[type] = handler; },
      focus() {}
    };
  };
  const elements = new Map([...web('index.html').matchAll(/\bid="([^"]+)"/g)].map(m => [m[1], make()]));
  const get = id => elements.get(id);
  get('palette').hidden = true;
  vm.runInNewContext(web('fun.js'), {
    document: { getElementById: get, createElement: make, querySelectorAll: () => [] },
    IntersectionObserver: class { observe() {} unobserve() {} },
    matchMedia: () => ({ matches: false }),
    setTimeout: (fn, ms) => { if (ms >= 450) timers.push(fn); }
  });
  const settle = () => new Promise(resolve => setImmediate(resolve));
  // The hero typing loop also waits, so step a fixed number of times.
  const step = async n => { for (let i = 0; i < n; i++) { const fn = timers.shift(); if (fn) fn(); await settle(); } };
  const submit = async text => { get('cmd').value = text; get('prompt').on.submit({ preventDefault() {} }); await settle(); };
  const key = name => get('cmd').on.keydown({ key: name, preventDefault() {} });
  const type = text => { get('cmd').value = text; get('cmd').on.input(); };
  return { get, step, submit, key, type, log: () => get('log').textContent, state: () => get('state').textContent };
}
const times = (text, part) => text.split(part).length - 1;

test('site console: the sample finishes with matching counts', async () => {
  const s = site();
  await s.submit('');
  await s.step(2);
  await s.submit('/status');
  assert.match(s.log(), /running/);
  assert.equal(s.state(), 'Working');
  await s.step(30);
  assert.equal(s.state(), 'Done');
  assert.equal(times(s.log(), '3 artifacts · 1 admitted · 1 deferred · 1 rejected'), 1);
  await s.submit('/status');
  assert.match(s.log(), /done\s+Jobs sent 3\/3 · reviewed 3\/3/);
});

test('site console: asking for findings mid-run skips ahead once', async () => {
  const s = site();
  await s.submit('/findings');
  assert.equal(s.state(), 'Done');
  const before = s.log();
  assert.match(before, /find-0004/);
  await s.step(30);
  assert.equal(s.log(), before);
});

test('site console: clear cancels a run, and a new recheck replaces the old one', async () => {
  const s = site();
  await s.submit('');
  await s.submit('/clear');
  await s.step(30);
  assert.equal(s.log(), '');
  assert.equal(s.state(), 'Ready');
  await s.submit('/findings');
  assert.match(s.log(), /No findings yet/);
  await s.submit('/replay');
  await s.step(30);
  assert.equal(s.state(), 'Done');
  await s.submit('citations');
  assert.equal(s.state(), 'Working');
  await s.submit('trial results');
  await s.step(30);
  assert.equal(s.state(), 'Done');
  assert.equal(times(s.log(), 'unchanged.'), 1);
  assert.match(s.log(), /clinical unchanged/);
});

test('site console: the command menu works from the keyboard', () => {
  const s = site();
  const input = s.get('cmd'), palette = s.get('palette');
  s.type('/');
  assert.equal(palette.hidden, false);
  assert.equal(input.attrs['aria-expanded'], 'true');
  s.key('ArrowDown');
  assert.equal(input.attrs['aria-activedescendant'], 'palette-opt-1');
  s.key('Enter');
  assert.equal(input.value, '/inspect ');
  assert.equal(palette.hidden, true);
  s.type('/');
  s.key('Escape');
  assert.equal(palette.hidden, true);
  assert.equal(input.attrs['aria-expanded'], 'false');
});
