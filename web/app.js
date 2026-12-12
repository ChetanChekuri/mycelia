const get = id => document.getElementById(id);
const motionPreference = matchMedia('(prefers-reduced-motion: reduce)');
const reveal = new IntersectionObserver(entries=>{
  for (const entry of entries) {
    if (!entry.isIntersecting) continue;
    entry.target.classList.remove('waiting');
    reveal.unobserve(entry.target);
  }
},{rootMargin:'0px 0px -4% 0px'});
document.querySelectorAll('.reveal').forEach(el=>{
  if (!motionPreference.matches) el.classList.add('waiting');
  reveal.observe(el);
});
// The walkthrough, evidence dialogs and mock console all use these same
// illustrative records. No medical claims or external services are involved.
const cases = [
  {
    title:'Citations', role:'literature', agent:'Literature', source:'PubMed', tool:'pubmed_search',
    question:'Do the cited articles discuss this target in Crohn’s disease?',
    summary:'Two cited reviews in the sample index discuss this target in Crohn’s disease.',
    verdict:'admit', reason:'Both citations match the retrieved records. The reviews alone cannot establish a clinical effect.'
  },
  {
    title:'Protein link', role:'target', agent:'Targets', source:'UniProt', tool:'uniprot_entry',
    question:'Does the protein identifier in the proposed link match a retrieved record?',
    summary:'The proposed link names a protein, but its identifier did not match the retrieved entry.',
    verdict:'reject', reason:'There is no matching source for the claim. It stays out of the next planning cycle.'
  },
  {
    title:'Trial outcomes', role:'clinical', agent:'Clinical trials', source:'ClinicalTrials.gov', tool:'clinicaltrials_search',
    question:'Has the study posted its results?',
    summary:'The registry entry describes the study design and lists planned outcomes.',
    verdict:'defer', reason:'The record contains no observed results. The agent can check for an update in a later cycle.'
  }
];
const dialog=get('detail');
function showDetail(label,title,description,notes) {
  get('detail-link').querySelector('span').textContent='Try the console';
  get('detail-link').onclick=()=>dialog.close();
  get('detail-type').textContent=label;
  get('detail-heading').textContent=title;
  get('detail-text').textContent=description;
  get('detail-extra').replaceChildren(...notes.flatMap(([name,body])=>[
    element('strong',name),element('p',body)
  ]));
  dialog.showModal();
}
function inspectCase(index,report) {
  const c=cases[index];
  const notes=[['Sample record · '+c.source,c.summary]];
  if (report) notes.push([({admit:'Admitted',defer:'Deferred',reject:'Rejected'})[c.verdict],c.reason]);
  showDetail('Simulation / '+c.agent,c.title,c.question,notes);
  const link=get('detail-link');
  link.querySelector('span').textContent='Inspect in console';
  link.onclick=()=>{
    dialog.close();
    researchConsole.submit('/findings '+c.verdict);
  };
}
document.querySelectorAll('.agent').forEach((agent,i)=>agent.onclick=()=>inspectCase(i,false));
document.querySelectorAll('[data-result]').forEach(row=>row.onclick=()=>inspectCase(row.dataset.result,true));
get('access-button').onclick=()=>showDetail('Private preview','Access to Mycelia',
  'The full research environment is available by invitation. If you already have access, use your team’s setup instructions.',
  [['Explore without an account','Follow a simulated search and try commands in the mock console. The demo runs entirely in your browser.']]);
get('close-detail').onclick=()=>dialog.close();
dialog.addEventListener('click',e=>{
  if(e.target!==dialog) return;
  const r=dialog.getBoundingClientRect();
  if (e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom) dialog.close();
});
if (location.hash==='#access') get('access').open=true;


function element(tag,text,style='') {
  const el=document.createElement(tag);
  el.textContent=text;
  el.className=style;
  return el;
}
