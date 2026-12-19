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
