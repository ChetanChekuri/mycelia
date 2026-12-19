// A finite, browser-only simulation of the three records in the film.
// There is no shell connection, database query or model request.
const researchConsole = (() => {
  const output=get('output'), input=get('command'), status=get('run-state');
  const goal=get('question').textContent.slice(1,-1);
  const decisions=[...document.querySelectorAll('[data-verdict]')];
  const history=[], frames=[], reviewed=new Set();
  const control=get('term-pause');
  let cycle=0, phase='Ready', workers=0, paused=false, timer;
  let historyIndex=0, draft='';

  function line(text,color='',lead='') {
    const row=element('div',text,color);
    if (lead) row.prepend(typeof lead==='string'?element('span',lead):lead);
    output.append(row);
    if (output.childElementCount>180) output.firstElementChild.remove();
    output.scrollTop=output.scrollHeight;
  }

  function displayStatus() {
    const label=paused?'Paused':phase;
    if (status.textContent!==label) status.textContent=label;
    status.dataset.phase=label;
    get('term-cycle').textContent=String(cycle).padStart(2,'0');
    get('term-workers').textContent=(paused?0:workers)+'/'+cases.length;
    control.textContent=paused?'/resume':frames.length?'/pause':'/replay';
    for (const button of decisions) {
      button.querySelector('b').textContent=cases.filter(c=>
        c.verdict===button.dataset.verdict && reviewed.has(c)).length;
    }
  }

  function match(topic) {
    if (/trial|clinical|outcome|registry|result/i.test(topic)) return cases[2];
    if (/protein|target|uniprot/i.test(topic)) return cases[1];
    if (/paper|article|citation|literature|pubmed|review/i.test(topic)) return cases[0];
  }

  function cycleTitle(title) {
    cycle++;
    line('Cycle '+String(cycle).padStart(2,'0')+'  ·  '+title,'cycle');
  }

  function recheck(c) {
    cycleTitle('Recheck '+c.title.toLowerCase());
    phase='Working';
    workers=1;
    line(c.question,'job','● '+c.role+'  ');
    frames.unshift(()=>{
      line(c.summary,'muted','  ↳  ');
      phase='Reviewing';
      workers=0;
    },()=>{
      line(c.reason,c.verdict,'  '+c.verdict+'  ');
      phase=frames.length?'Working':'Complete';
    });
  }

  // Only one timer may own the transcript. Pausing leaves the undisplayed
  // frames in place and replaying clears them before starting a fresh run.
  function play(instant=motionPreference.matches) {
    clearTimeout(timer);
    if (!paused) {
      while (frames.length) {
        frames.shift()();
        if (!instant) break;
      }
      if (frames.length) timer=setTimeout(play,730);
    }
    displayStatus();
  }

  function start() {
    frames.length=0;
    reviewed.clear();
    paused=false;
    cycle=0;
    output.replaceChildren();
    line(goal,'entry','❯ ');
    cycleTitle('Parallel search');
    phase='Working';
    workers=cases.length;
    for (const c of cases) {
      frames.push(()=>line(c.tool+'  ·  '+c.source,'job','● '+c.role.padEnd(12)));
    }
    for (const c of cases) {
      frames.push(()=>{
        workers=0;
        phase='Reviewing';
        reviewed.add(c);
        const mark={admit:'✓ ',defer:'… ',reject:'× '};
        line(c.title+'  ·  '+c.source,c.verdict,mark[c.verdict]+c.verdict.padEnd(12));
      });
    }
    // The missing trial outcomes prompt one automatic follow-up. No new
    // evidence or extra verdict is invented when a record is rechecked.
    frames.push(()=>{
      cycleTitle('Check for posted results');
      phase='Working';
      workers=1;
      line(cases[2].source+'  ·  '+cases[2].question,'job','● ');
    },()=>{
      phase='Reviewing';
      workers=0;
      line(cases[2].summary,'muted','  ↳  ');
    },()=>{
      phase=frames.length?'Working':'Complete';
      line('The citations match. The trial has no posted results, so the clinical question stays open.','conclusion','Summary  ');
    });
    play();
  }

  function enter() {
    if (!cycle) start();
  }

  function findings(filter='') {
    const records=cases.filter(c=>reviewed.has(c) && (!filter || c.verdict===filter));
    if (!records.length) return line('No matching records reviewed yet.','muted');
    for (const c of records) {
      const id='find-000'+(cases.indexOf(c)+1);
      const record=element('button',id,'record');
      record.onclick=()=>inspect(id);
      line('  '+c.title+' · '+c.verdict,'',record);
      line(c.reason,'muted','  ');
    }
  }

  function inspect(id) {
    const item=cases.find((c,i)=>id==='find-000'+(i+1));
    if (!item) return line('Choose a record ID from /findings.','muted');
    line(item.title+'  ·  '+id,'cycle');
    line(item.summary,'','Finding  ');
    line(item.reason,'','Review   ');
    line(item.source+' (simulated)','job','Source   ');
    line(item.tool,'job','Tool     ');
  }

  function submit(raw) {
    // Accept shortcuts from earlier versions of the walkthrough.
    const cmd=raw.trim().replace(/^\/review\b/i,'/findings').replace(/^\/focus\s+/i,'');
    if (!cmd) return;
    enter();
    history.push(cmd);
    if (history.length>100) history.shift();
    historyIndex=history.length;
    const [name,...rest]=cmd.split(/\s+/);
    const arg=rest.join(' ').toLowerCase();
    const action=name.toLowerCase();
    if (action==='/replay') return start();

    // Keep an inspection response in view instead of streaming over it.
    if (['/findings','/inspect','/board','/questions','/tools','/help','/h','/?'].includes(action)) play(true);
    line(cmd,'entry','❯ ');
    switch (action) {
      case '/findings': findings(arg); break;
      case '/inspect': inspect(arg); break;
      case '/status':
        line(status.textContent+'  ·  cycle '+cycle+'  ·  '+reviewed.size+'/'+cases.length+' reviewed','heading');
        line('Simulated spend $0.000','muted');
        break;
      case '/board': findings('admit'); break;
      case '/questions':
        for (const c of cases.filter(c=>c.verdict!=='admit')) line(c.question,'','◇ '+c.role+'  ');
        break;
      case '/tools':
        for (const c of cases) line(c.tool,'job',c.role.padEnd(12));
        break;
      case '/pause':
        if (frames.length) {
          paused=true;
          clearTimeout(timer);
          displayStatus();
        } else line('The simulation has ended. Use /replay to start again.','muted');
        break;
      case '/next': case '/resume':
        if (paused) {
          paused=false;
          play();
        }
        break;
      case '/quit':
        clearTimeout(timer);
        frames.length=0;
        phase='Stopped';
        paused=false;
        workers=0;
        displayStatus();
        break;
      case '/help': case '/h': case '/?':
        line('Use /findings to inspect records or /status for progress.','heading');
        line('Type “trial results”, “citations” or “protein link” to recheck a record.','muted');
        break;
      default: {
        const c=!cmd.startsWith('/') && match(cmd);
        if (!c) line('Try “trial results”, “citations” or “protein link”.','muted');
        else if (phase==='Stopped') line('Use /replay to restart the simulation.','muted');
        else {
          // A request made while paused stays queued until the user resumes.
          if (paused) line('Queued for /resume.','muted');
          frames.push(()=>recheck(c));
          if (!paused && frames.length===1) play();
        }
      }
    }
  }

  get('prompt').onsubmit=event=>{
    event.preventDefault();
    submit(input.value);
    input.value=draft='';
    hint();
  };
  get('shortcuts').querySelectorAll('button').forEach(button=>{
    button.onclick=()=>submit(button.textContent);
  });
  for (const button of decisions) {
    button.onclick=()=>submit('/findings '+button.dataset.verdict);
  }
  function suggestion() {
    const value=input.value.toLowerCase();
    if (!value.startsWith('/')) return;
    return ['/findings','/status',control.textContent].find(cmd=>cmd.startsWith(value) && cmd!==value);
  }
  function hint() {
    const command=suggestion();
    get('term-hint').textContent=command?'Tab  '+command:input.value?'':'↑ ↓ history';
  }
  input.addEventListener('input',hint);
  input.addEventListener('keydown',event=>{
    if (event.isComposing) return;
    if (event.key==='Tab' && !event.shiftKey && suggestion()) {
      event.preventDefault();
      input.value=suggestion()+' ';
      hint();
      return;
    }
    if (!['ArrowUp','ArrowDown'].includes(event.key)) return;
    event.preventDefault();
    if (historyIndex===history.length) draft=input.value;
    historyIndex=Math.max(0,Math.min(history.length,historyIndex+(event.key==='ArrowUp'?-1:1)));
    input.value=history[historyIndex] ?? draft;
    hint();
  });
  return {enter,submit};
})();
