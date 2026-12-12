// Get started: operating-system tabs and copy buttons.
(() => {
  const tabs = [...document.querySelectorAll('.os-tabs [role="tab"]')];
  if (!tabs.length) return;
  function show(os) {
    tabs.forEach(t => {
      const on = t.dataset.os === os;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
    });
    document.querySelectorAll('.steps [data-for]').forEach(el => { el.hidden = el.dataset.for !== os; });
  }
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => show(t.dataset.os));
    t.addEventListener('keydown', e => {
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      const next = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
      next.focus(); show(next.dataset.os);
    });
  });
  // Open on the visitor's own system.
  if (/Win/.test(navigator.userAgentData?.platform || navigator.platform || '')) show('win');

  document.querySelectorAll('.cmd .copy-btn').forEach(button => {
    button.addEventListener('click', async () => {
      const text = button.parentElement.querySelector('code').textContent;
      try { await navigator.clipboard.writeText(text); button.textContent = 'Copied'; }
      catch { button.textContent = 'Select'; }
      setTimeout(() => { button.textContent = 'Copy'; }, 1600);
    });
  });
})();
