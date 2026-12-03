// Tab "Font saya": font berlesen yang dibeli (dataset font_saya). Pratonton = gambar PNG (lesen desktop tidak benarkan @font-face).
(() => {
  let grp = 'Semua'; let host = null;
  const enc = (v) => encodeURIComponent(String(v));
  const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = String(txt); return e; };
  const big = (src, alt) => {
    const o = mk('div', 'fs-over'); o.setAttribute('role', 'dialog'); o.setAttribute('aria-label', alt);
    const i = document.createElement('img'); i.src = src; i.alt = alt; o.appendChild(i);
    const close = () => { o.remove(); document.removeEventListener('keydown', esc); };
    const esc = (e) => { if (e.key === 'Escape') close(); };
    o.addEventListener('click', close); document.addEventListener('keydown', esc);
    (document.getElementById('dash-root') || document.body).appendChild(o);
  };
  const render = () => {
    if (!host) return;
    host.replaceChildren();
    const d = dash.data('font_saya');
    if (d.status !== 'ok') { host.appendChild(mk('p', 'pod-muted', POD.statusMsg('font_saya'))); return; }
    const rows = d.data;
    const groups = ['Semua', ...[...new Set(rows.map((r) => r.kumpulan))].sort()];
    const bar = mk('div', 'fs-bar'); bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', 'Tapis kumpulan');
    groups.forEach((g) => {
      const n = g === 'Semua' ? rows.length : rows.filter((r) => r.kumpulan === g).length;
      const b = mk('button', 'fs-chip', `${g} (${n})`); b.type = 'button';
      b.setAttribute('aria-pressed', g === grp ? 'true' : 'false');
      b.addEventListener('click', () => { grp = g; render(); });
      bar.appendChild(b);
    });
    host.appendChild(bar);
    const grid = mk('div', 'fs-grid');
    rows.filter((r) => grp === 'Semua' || r.kumpulan === grp).forEach((r) => {
      const w = `nama=${enc(r.nama)}`;
      const fig = mk('figure', 'fs-card');
      const box = mk('div', 'fs-img');
      const img = document.createElement('img'); img.loading = 'lazy'; img.alt = `Contoh font ${r.nama}: ${r.contoh}`;
      if (POD.blob ? POD.blob(r.img) : /^\/_blob\//.test(r.img)) img.src = r.img;
      img.style.cursor = 'zoom-in'; img.addEventListener('click', () => big(img.src, img.alt));
      box.appendChild(img); fig.appendChild(box);
      if (POD.likeOn) POD.likeOn(box, r.img, { cap: `Font ${r.nama}`, teks: r.contoh });
      const cap = mk('figcaption');
      const t = mk('b', null, r.nama); Object.assign(t.dataset, { source: 'font_saya', field: 'nama', where: w }); cap.appendChild(t);
      const meta = mk('span', 'pod-muted');
      [['kumpulan', r.kumpulan], ['huruf', r.huruf], ['pereka', r.pereka], ['lesen', r.lesen]].forEach(([f, v], i) => {
        if (!v) return; if (i) meta.appendChild(document.createTextNode(' · '));
        const s = mk('span', null, v); Object.assign(s.dataset, { source: 'font_saya', field: f, where: w }); meta.appendChild(s);
      });
      cap.appendChild(meta);
      if (r.sumber) {
        const s = mk('span', 'fs-src', 'Sumber: ');
        const ok = /^https:\/\//.test(String(r.sumber_url || ''));
        const a = mk(ok ? 'a' : 'span', null, r.sumber); if (ok) { a.href = r.sumber_url; a.target = '_blank'; a.rel = 'noopener'; }
        Object.assign(a.dataset, { source: 'font_saya', field: 'sumber', where: w }); s.appendChild(a);
        if (r.sumber_bukti && r.sumber_bukti !== 'disemak') s.appendChild(mk('span', 'pod-muted', ` (pautan ${r.sumber_bukti})`));
        cap.appendChild(s);
      }
      const p = mk('span', 'fs-path', r.fail); Object.assign(p.dataset, { source: 'font_saya', field: 'fail', where: w }); cap.appendChild(p);
      fig.appendChild(cap); grid.appendChild(fig);
    });
    host.appendChild(grid);
  };
  dash.draw('fs-grid', (el) => { host = el; render(); });
})();
