// Waitlist. The endpoint lives in index.html (data-waitlist-endpoint). While it
// is empty the form is disabled and says so: nothing is ever silently dropped.
const waitlist=get('waitlist'), wlForm=get('waitlist-form'), wlStatus=get('waitlist-status');
const wlEndpoint=(waitlist.dataset.waitlistEndpoint||'').trim();
let wlOpener=null;
function openWaitlist(opener) {
  wlOpener=opener||null;
  waitlist.showModal();
  get(wlEndpoint?'wl-email':'close-waitlist').focus();
}
function closeWaitlist() {
  waitlist.close();
}
waitlist.addEventListener('close',()=>{
  if (wlOpener && wlOpener.isConnected) wlOpener.focus();
});
if (!wlEndpoint) {
  get('waitlist-note').hidden=false;
  get('waitlist-intro').hidden=true;
  wlForm.querySelectorAll('input,button').forEach(el=>el.disabled=true);
}
get('access-button').onclick=e=>openWaitlist(e.currentTarget);
document.querySelectorAll('[data-request-access]').forEach(b=>b.onclick=()=>openWaitlist(b));
get('close-waitlist').onclick=closeWaitlist;
waitlist.addEventListener('click',e=>{
  if (e.target===waitlist) closeWaitlist();
});
function wlMessage(text,kind) {
  wlStatus.textContent=text;
  wlStatus.dataset.kind=kind||'';
}
wlForm.addEventListener('submit',async e=>{
  e.preventDefault();
  if (!wlEndpoint) return;
  const email=get('wl-email');
  if (!email.value.trim() || !email.checkValidity()) {
    email.setAttribute('aria-invalid','true');
    wlMessage('Enter a valid email address.','error');
    email.focus();
    return;
  }
  email.removeAttribute('aria-invalid');
  const submit=get('waitlist-submit');
  submit.disabled=true;
  wlMessage('Sending…');
  try {
    const res=await fetch(wlEndpoint,{method:'POST',headers:{Accept:'application/json'},body:new FormData(wlForm)});
    if (!res.ok) throw new Error('HTTP '+res.status);
    wlForm.reset();
    wlMessage('Thank you. Your request is in. We will email you if a place opens.','success');
    submit.textContent='Sent';
  } catch {
    submit.disabled=false;
    wlMessage('Could not send your request. Check your connection and try again.','error');
  }
});
// Links from the demo sites arrive at #access: open that answer.
function showAccess() {
  if (location.hash==='#access') { const d=get('access'); if (d) { d.open=true; d.scrollIntoView({block:'center'}); } }
}
showAccess();
window.addEventListener('hashchange',showAccess);
