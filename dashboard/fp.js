// Tab Fon Poster: senarai fon (fp_fonts) dan poster ujian tipografi (fp_posters); data dari scripts/build_fon_poster.py.
(() => {
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const rowsOf = (id) => { const d = dash.data(id); return d.status === 'ok' && Array.isArray(d.data) ? d.data : null; };

  dash.draw('fp-fon-body', (tb) => {
    tb.replaceChildren();
    const rows = rowsOf('fp_fonts');
    if (!rows) { POD.emptyRow(tb, 9, POD.statusMsg('fp_fonts')); return; }
    rows.forEach((r) => {
      const tr = el('tr'); tr.dataset.key = POD.enc(r.fon);
      const td = el('td'); const a = POD.link(r.url, r.fon);
      if (a) td.appendChild(a); else td.textContent = r.fon || '—';
      if (r.pilihan === 'Ya') { td.append(' '); td.appendChild(POD.pill('Pilihan', null, 'ok')); }
      tr.appendChild(td);
      POD.cell(tr, r.peranan); POD.cell(tr, r.pereka); POD.cell(tr, r.lesen);
      const j = el('td'); j.appendChild(POD.pill(String(r.boleh_jual || '—'), null, String(r.boleh_jual).startsWith('Ya') ? 'ok' : 'warn'));
      tr.appendChild(j);
      POD.cell(tr, r.sumber_lesen, 'pod-wide'); POD.cell(tr, r.bil_poster, 'pod-num');
      POD.cell(tr, r.poster); POD.cell(tr, r.catatan, 'pod-wide');
      tb.appendChild(tr);
    });
  });

  dash.draw('fp-galeri', (box) => {
    box.replaceChildren();
    const rows = rowsOf('fp_posters');
    if (!rows) { box.textContent = POD.statusMsg('fp_posters'); return; }
    rows.forEach((r) => {
      const fig = el('figure', 'fp-card');
      const src = POD.blob(r.img);
      if (src) {
        const img = el('img'); img.src = src; img.loading = 'lazy'; img.alt = `Poster ${r.id}: ${r.ayat}`; fig.appendChild(img);
        if (POD.likeOn) POD.likeOn(fig, src, { cap: `Fon ${r.id}: ${r.ayat}`, teks: r.ayat });
      }
      const cap = el('figcaption');
      cap.append(el('div', 'fp-id', `${r.id} · ${r.tarikh} ${r.masa} · latar ${String(r.latar).toLowerCase()}`),
        el('div', 'fp-ayat', r.ayat),
        el('div', 'fp-fon', `Tajuk: ${r.fon_tajuk} (${r.berat_tajuk})`),
        el('div', 'fp-fon', `Perenggan: ${r.fon_perenggan}`));
      fig.appendChild(cap); box.appendChild(fig);
    });
  });
})();
