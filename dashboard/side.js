(() => {
  const side = document.getElementById('pod-side');
  if (!side || !window.POD || !POD.openTab) return;
  const gbtns = [...side.querySelectorAll('.pod-side-btn')];
  const sub = [...document.querySelectorAll('.pod-tab-btn')];
  const bar = document.querySelector('.pod-tabbar');
  const last = {};
  const sync = () => {
    const open = document.querySelector('.pod-tab:not([hidden])');
    const ob = open && sub.find((b) => b.dataset.tab === open.id);
    const g = ob ? ob.dataset.group : (gbtns[0] && gbtns[0].dataset.group);
    if (ob) last[g] = ob.dataset.tab;
    let n = 0;
    sub.forEach((b) => { const on = b.dataset.group === g; b.hidden = !on; if (on) n += 1; });
    if (bar) bar.hidden = n < 2;
    gbtns.forEach((b) => b.setAttribute('aria-current', b.dataset.group === g ? 'page' : 'false'));
    if (POD.stickyTops) requestAnimationFrame(() => POD.stickyTops());
  };
  const orig = POD.openTab;
  POD.openTab = (id, link) => { const r = orig(id, link); if (r) sync(); return r; };
  gbtns.forEach((b) => b.addEventListener('click', () => {
    const g = b.dataset.group;
    const first = sub.find((x) => x.dataset.group === g);
    const id = last[g] || (first && first.dataset.tab);
    if (id) POD.openTab(id, true);
  }));
  window.addEventListener('afterprint', () => requestAnimationFrame(sync));
  sync();
})();
