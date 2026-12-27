// Tab "FLUX" (Kedai, 28 Dis 2026): kajian FLUX 3 untuk poster ayat: cara prompt, tukar ayat, gaya, had, model lain, versi, fail cetak.
// Data: stor data/flux/pek (satu baris = satu jadual, JSON dalam medan baris) + aset flux_gambar. Dijana oleh lettering-tangan/tab-flux/bina.py.
(() => {
  const mk = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = String(x); return e; };
  const baca = (v) => { try { return typeof v === 'string' ? JSON.parse(v) : v || []; } catch (e) { return []; } };
  const punca = (e, id, f, w) => { e.dataset.source = id; if (f) e.dataset.field = f; if (w) e.dataset.where = w; return e; };
  const isi = (id, r, f, c, t) => punca(mk('span', c, t == null ? r[f] : t), 'flx_' + id, f, 'id=' + r.id);
  const ambil = (id) => { const d = dash.data(id); return d.status === 'loading' ? null : d.status === 'ok' && Array.isArray(d.data) ? d.data.slice().sort((a, b) => (a.no || 0) - (b.no || 0)) : []; };

  Object.entries({
    angka: ['FLUX: angka ringkas', 'Ejaan betul pada cubaan pertama (dibaca dengan mata) dalam tiga ujian 25 dan 26 Dis 2026, masa lukis segambar di CPU, dan kos model.'],
    ukur: ['FLUX: ukuran 15 gambar ujian prompt', 'Ayat dan arahan gaya yang sama ditulis dalam empat panjang, benih 42 dan 7, 16 langkah. dakwat = peratus kertas yang hitam; naik = darjah baris mendaki (satu bacaan gagal, dikosongkan). Diukur dengan ukur_tangga.py.'],
    panjang: ['FLUX: empat panjang prompt', 'Bilangan patah kata prompt, hasil dan bila guna. Penilaian mata Claude atas 15 gambar ujian.'],
    prompt: ['FLUX: tiga prompt siap', 'Prompt yang dipakai dalam ujian; bahagian dalam [kurungan] diganti dengan ayat sendiri.'],
    gaya: ['FLUX: 11 gaya huruf', 'Langkah, masa segambar di CPU, cara, dan ejaan betul pada cubaan pertama setiap gaya (ujian 100 ayat 25 Dis dan 14 ayat comel 26 Dis 2026).'],
    kata: ['FLUX: had perkataan', 'Satu cubaan setiap bilangan perkataan, 4 langkah, 25 Dis 2026. betul = ejaan dan baris betul.'],
    silap: ['FLUX: silap dan cara elak', 'Kesilapan yang benar-benar berlaku dalam ujian kita dan pembaikannya.'],
    model: ['FLUX lawan model lain', 'Masa segambar di CPU, boleh dijual atau tidak, dan penilaian mata Claude (1 hingga 3 gambar setiap model, 25 dan 26 Dis 2026).'],
    versi: ['FLUX: versi dan lesen', 'Senarai rasmi Black Forest Labs di Hugging Face, disemak 28 Dis 2026. Harga API daripada OpenRouter.'],
    cetak: ['FLUX: fail cetak 24x36 inci', 'Lebar tepi huruf dalam piksel pada 300 DPI (had lulus 1.5), diukur dengan semak_fail_cetak.py pada 25 dan 26 Dis 2026.'],
    belum: ['FLUX: belum selesai', 'Perkara yang belum dibuat pada 28 Dis 2026.'],
  }).forEach(([k, [title, description]]) => dash.calc('flx_' + k, { inputs: ['flux_pek'], title, description, fn: (pek) => { const r = (pek || []).find((x) => x.id === k); return r ? (typeof r.baris === 'string' ? JSON.parse(r.baris) : r.baris) : []; } }));

  // <dialog> asli: sentiasa penuh skrin (tidak ikut transform induk), Esc dan fokus diurus pelayar.
  let over = null;
  const tutup = () => { if (over && over.open) over.close(); };
  const besar = (g, dari) => {
    tutup(); const el = mk('dialog', 'flx-over'); el.setAttribute('aria-label', g.alt);
    const i = mk('img'); i.src = g.src; i.alt = g.alt; const b = mk('button', 'flx-tutup', 'Tutup'); b.type = 'button'; b.addEventListener('click', tutup); el.append(i, mk('p', null, g.alt), b);
    el.addEventListener('click', (e) => { if (e.target === el || e.target === i) tutup(); });
    el.addEventListener('close', () => { el.remove(); if (over === el) over = null; if (dari && dari.isConnected) dari.focus({ preventScroll: true }); });
    (document.getElementById('dash-root') || document.body).append(el); over = el; el.showModal();
  };
  const salin = async (teks, kotak, b) => {
    let ok = false; try { await navigator.clipboard.writeText(teks); ok = true; } catch (e) { kotak.focus(); kotak.select(); try { ok = document.execCommand('copy'); } catch (x) { ok = false; } }
    b.textContent = ok ? 'Sudah disalin' : 'Teks dipilih, tekan Salin'; setTimeout(() => { b.textContent = 'Salin prompt'; }, 2200);
  };

  dash.draw('flx-root', (el) => {
    const P = {}; ['angka', 'ukur', 'panjang', 'prompt', 'gaya', 'kata', 'silap', 'model', 'versi', 'cetak', 'belum'].forEach((k) => { P[k] = ambil('flx_' + k); }); const IM = ambil('flux_gambar');
    if (dash.data('flux_pek').status === 'loading' || Object.values(P).some((x) => x === null)) { el.replaceChildren(mk('p', 'pod-muted', 'Memuatkan…')); return; }
    if (!P.angka.length || !P.gaya.length) { el.replaceChildren(mk('p', null, 'Kajian FLUX tidak dapat dimuatkan. Cuba muat semula halaman.')); return; }
    tutup(); const A = Object.fromEntries(P.angka.map((r) => [r.id, r])); const G = Object.fromEntries((IM || []).map((r) => [r.id, r])); const kump = (k) => (IM || []).filter((r) => r.kump === k);
    const utama = mk('div', 'flx');
    const foto = (g, kapsyen, c) => {
      const f = mk('figure', 'flx-foto' + (c ? ' ' + c : '')); if (!g) { f.append(mk('div', 'flx-kosong', IM === null ? 'Memuatkan…' : 'Tiada gambar')); } else {
        const b = mk('button'); b.type = 'button'; b.setAttribute('aria-label', 'Besarkan ' + g.alt); const i = mk('img'); i.loading = 'lazy'; i.decoding = 'async'; i.width = g.w; i.height = g.h; i.alt = g.alt; if (/^data:image\/webp;base64,/.test(g.src || '')) i.src = g.src; b.append(i); b.addEventListener('click', () => besar(g, b)); f.append(b);
      }
      if (kapsyen) { const cp = mk('figcaption'); [].concat(kapsyen).forEach((x) => cp.append(x)); f.append(cp); } return f;
    };
    const petak = (c, anak) => { const d = punca(mk('div', 'flx-petak ' + c), 'flux_gambar'); anak.forEach((x) => d.append(x)); return d; };
    const nav = mk('nav', 'pod-nav'); nav.setAttribute('aria-label', 'Bahagian kajian FLUX');
    const sek = (id, pendek, tajuk, nota) => { const s = mk('section', 'pod-section'); s.id = 'flx-' + id; const h = mk('h2'); [].concat(tajuk).forEach((x) => h.append(x)); s.append(h); if (nota) { const p = mk('p', 'flx-nota'); [].concat(nota).forEach((x) => p.append(x)); s.append(p); } utama.append(s); const a = mk('a', null, pendek); a.href = '#flx-' + id; a.addEventListener('click', (e) => { e.preventDefault(); s.scrollIntoView({ block: 'start' }); }); nav.append(a); return s; };
    const jadual = (k, lajur, rs) => {
      const w = mk('div', 'pod-table-wrap flx-jad'); const t = punca(mk('table'), 'flx_' + k); t.dataset.rowKey = 'id'; const h = mk('tr'); lajur.forEach(([n, f, , c]) => { const th = mk('th', c, n); th.scope = 'col'; th.dataset.field = f; h.append(th); }); const hd = mk('thead'); hd.append(h); const tb = mk('tbody');
      rs.forEach((r) => { const tr = mk('tr'); tr.dataset.key = encodeURIComponent(r.id); lajur.forEach(([n, f, fn, c]) => { const td = mk('td', c); td.dataset.label = n; const v = fn ? fn(r) : r[f]; td.append(v instanceof Node ? v : v == null ? '–' : String(v)); tr.append(td); }); tb.append(tr); }); t.append(hd, tb); w.append(t); return w;
    };
    const pil = (t, tona) => { const s = mk('span', 'pod-pill', t); if (tona) s.dataset.tone = tona; return s; };

    const kp = mk('header', 'flx-kepala'); kp.append(mk('h2', 'flx-tajuk', 'Kajian FLUX untuk poster ayat'));
    const lead = mk('p', 'flx-lead'); lead.append('FLUX 3 Klein ialah model utama kita untuk melukis huruf. Percuma, boleh dijual, dan mengeja betul pada cubaan pertama dalam ', isi('angka', A.seratus, 'betul', 'flx-kuat'), ' daripada ', isi('angka', A.seratus, 'semua'), ' ayat.'); kp.append(lead, punca(mk('p', 'pod-muted', 'Dikemas kini ' + A.kemas.betul), 'flx_angka')); utama.append(kp, nav);
    kp.append(petak('flx-mock', kump('mockup').length ? kump('mockup').map((g) => foto(g)) : [foto(null)]));
    kp.append(mk('p', 'pod-muted', 'Huruf dilukis FLUX 3 Klein, bilik daripada My mockup (FLUX.2 klein). Tekan gambar untuk besarkan.'));
    const kpi = mk('div', 'flx-kpi'); [[[isi('angka', A.tukar, 'betul'), '/', isi('angka', A.tukar, 'semua')], 'ejaan betul bila tukar ayat'], [[isi('angka', A.comel, 'betul'), '/', isi('angka', A.comel, 'semua')], 'ejaan betul gaya comel'], [[isi('angka', A.masa, 'betul'), ' hingga ', isi('angka', A.masa, 'semua')], 'minit segambar'], [['RM', isi('angka', A.kos, 'betul')], 'kos model']].forEach(([n, l]) => { const d = mk('div'); const b = mk('b'); n.forEach((x) => b.append(x)); d.append(b, mk('span', null, l)); kpi.append(d); }); kp.append(kpi);

    // prompt
    const pj = Object.fromEntries(P.panjang.map((r) => [r.id, r])); let s = sek('prompt', 'Prompt', 'Prompt panjang dengan kotak paling dekat dengan contoh', 'Ayat yang sama, empat cara tulis prompt. "Kotak" bermaksud kita beritahu FLUX kedudukan setiap perkataan.');
    s.append(petak('flx-empat', P.panjang.map((r) => { const g = foto(G['pj-' + r.id], [isi('panjang', r, 'nama', 'flx-kuat'), ' ', isi('panjang', r, 'patah'), ' patah', mk('br'), isi('panjang', r, 'hasil', 'flx-pudar'), mk('br'), isi('panjang', r, 'guna', 'flx-guna')]); return g; })));
    const gr = mk('div', 'flx-graf'); punca(gr, 'flx_ukur'); gr.append(mk('h3', null, 'Berapa tebal huruf'), mk('p', 'pod-muted', 'Peratus kertas yang hitam. Garis putus = poster contoh, 9.5%. Setiap titik = satu gambar.'));
    const MN = 6; const MX = 20; const X = (v) => (v - MN) / (MX - MN) * 100; const tip = mk('div', 'pod-tip'); tip.hidden = true; const rel = mk('div', 'flx-rel'); rel.setAttribute('role', 'img'); rel.setAttribute('aria-label', P.panjang.map((r) => r.nama + ': ' + P.ukur.filter((u) => u.jenis === r.id).map((u) => u.dakwat + '%').join(', ')).join('. ') + '. Contoh 9.5%.');
    P.panjang.forEach((r) => { const b = mk('div', 'flx-brs'); const tr = mk('div', 'flx-trek'); const c = mk('i', 'flx-had'); c.style.left = X(9.5) + '%'; tr.append(c); P.ukur.filter((u) => u.jenis === r.id).forEach((u) => { const d = mk('i', 'flx-titik'); d.style.left = X(u.dakwat) + '%'; d.style.background = dash.colors[0]; const buka = () => { tip.replaceChildren(mk('strong', null, r.nama)); [['Hitam', u.dakwat + '%'], ['Baris mendaki', u.naik == null ? 'tidak terbaca' : u.naik + '°'], ['Ayat', u.ayat === 'cool' ? 'ayat contoh' : 'ayat kita'], ['Benih', u.benih]].forEach(([k, v]) => { const q = mk('div', 'pod-tip-row'); q.append(mk('span', null, k), mk('span', null, v)); tip.append(q); }); tip.hidden = false; const R = rel.getBoundingClientRect(); const D = d.getBoundingClientRect(); tip.style.left = Math.max(0, Math.min(D.left - R.left + 12, R.width - tip.offsetWidth)) + 'px'; tip.style.top = D.bottom - R.top + 8 + 'px'; }; d.addEventListener('pointerenter', buka); d.addEventListener('click', buka); d.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') tip.hidden = true; }); tr.append(d); }); b.append(mk('span', 'flx-lab', r.nama), tr); rel.append(b); });
    const ax = mk('div', 'flx-brs flx-paksi'); const at = mk('div', 'flx-trek'); [6, 10, 15, 20].forEach((v) => { const q = mk('span', null, v + '%'); q.style.left = X(v) + '%'; at.append(q); }); ax.append(mk('span'), at); rel.append(ax, tip); gr.append(rel); s.append(gr);
    s.append(mk('h3', null, 'Tiga prompt siap')); const pr = mk('div', 'flx-prompt'); P.prompt.forEach((r) => { const d = mk('details'); const sm = mk('summary'); sm.append(isi('prompt', r, 'nama', 'flx-kuat'), mk('br'), isi('prompt', r, 'bila', 'flx-pudar')); const t = mk('textarea'); t.readOnly = true; t.rows = 9; t.value = r.teks; t.setAttribute('aria-label', 'Prompt ' + r.nama); const b = mk('button', 'flx-btn', 'Salin prompt'); b.type = 'button'; b.addEventListener('click', () => salin(r.teks, t, b)); d.append(sm, t, b); pr.append(d); }); s.append(pr);

    // tukar ayat
    s = sek('tukar', 'Tukar ayat', 'Satu poster boleh jadi banyak ayat, gaya huruf kekal', 'Beri poster siap kepada FLUX 3, kemudian sebut baris mana ditukar kepada apa.');
    const ps = (a, b, l) => { const d = mk('div', 'flx-pasang'); d.append(foto(G[a], 'Asal'), mk('span', 'flx-anak', '→'), foto(G[b], l)); return d; }; s.append(petak('flx-pasangan', [ps('tk-brave', 'tk-satu', 'Tukar satu perkataan'), ps('tk-brave', 'tk-penuh', 'Tukar semua'), ps('tk-brave', 'tk-panjang', 'Perkataan lebih panjang'), ps('tk-mula0', 'tk-mula', 'Gaya lain pun boleh')]));
    const h3 = mk('h3'); h3.append(isi('angka', A.tukar, 'semua'), ' ayat daripada satu poster (seed SD051)'); s.append(h3, petak('flx-kecil', kump('duapuluh').map((g) => foto(g))), mk('p', 'pod-muted', 'Empat yang salah eja sudah dibaiki. Kira-kira 11 minit segambar.'));

    // gaya
    const teruk = P.gaya.filter((r) => r.betul / r.semua < 0.8).map((r) => r.nama.toLowerCase()); s = sek('gaya', 'Gaya', [isi('angka', { id: 'x' }, 'x', null, P.gaya.length), ' gaya huruf sudah dicuba'], teruk.length ? 'Paling kerap salah eja: ' + teruk.join(' dan ') + '. Semua sudah dibaiki dengan jana semula.' : null); s.querySelector('h2 span').removeAttribute('data-source'); punca(s.querySelector('h2'), 'flx_gaya');
    const gg = mk('div', 'flx-gaya'); const baring = (r) => { const x = (IM || []).find((i) => i.gaya === r.id); return r.id === 'comel' ? 2 : x && x.w > x.h ? 1 : 0; }; P.gaya.slice().sort((x, y) => baring(x) - baring(y)).forEach((r) => { const k = mk('article', 'flx-kad'); const ga = r.id === 'comel' ? kump('comel') : (IM || []).filter((x) => x.gaya === r.id); if (r.id === 'comel') k.classList.add('flx-lebar'); if (ga[0] && ga[0].w > ga[0].h) k.classList.add('flx-baring'); const w = punca(mk('div', 'flx-dua'), 'flux_gambar'); (ga.length ? ga : [null]).forEach((x) => w.append(foto(x))); const t = mk('p'); t.append(isi('gaya', r, 'nama', 'flx-kuat'), mk('br')); const e = mk('span', r.betul / r.semua < 0.8 ? 'flx-awas' : null); e.append(isi('gaya', r, 'betul'), '/', isi('gaya', r, 'semua'), ' betul'); t.append(e, ' · ', isi('gaya', r, 'minit'), ' min · ', isi('gaya', r, 'langkah'), ' langkah', mk('br'), isi('gaya', r, 'cara', 'flx-pudar')); k.append(w, t); gg.append(k); }); s.append(gg);

    // had
    s = sek('had', 'Had ayat', '3 hingga 12 perkataan paling sesuai untuk dijual', 'FLUX masih boleh mengeja ayat panjang, tetapi 40 perkataan mula berulang dan susah dibaca dari jauh.');
    s.append(petak('flx-enam', P.kata.map((r) => foto(G['kt' + r.patah], [isi('kata', r, 'patah', 'flx-kuat'), ' perkataan', mk('br'), isi('kata', r, 'nota', r.betul === 'ya' ? 'flx-pudar' : 'flx-awas')]))));

    s = sek('silap', 'Silap', 'Silap yang pernah berlaku dan cara elak'); s.append(jadual('silap', [['Silap', 'silap'], ['Cara elak', 'elak']], P.silap));

    // model
    s = sek('model', 'Model lain', 'FLUX 3 kekal pilihan pertama, MOSS-Image pilihan kedua', 'Ayat dan arahan sama, satu cubaan setiap model.'); s.append(petak('flx-tujuh', kump('model').map((g) => foto(g, mk('span', 'flx-kuat', g.teks)))));
    s.append(jadual('model', [['Model', 'nama', (r) => mk('b', null, r.nama)], ['Masa segambar', 'masa'], ['Boleh jual', 'jual'], ['Hasil', 'hasil']], P.model));

    // versi
    s = sek('versi', 'Versi', 'Versi mana boleh dijual'); s.append(jadual('versi', [['Versi', 'nama', (r) => { const d = mk('span'); d.append(mk('b', null, r.nama), mk('br'), mk('span', 'flx-pudar', r.keluar)); return d; }], ['Jualan', 'jual', (r) => pil(r.jual, r.tona)], ['Catatan', 'guna', (r) => { const d = mk('span'); d.append(r.guna + ' '); if (/^https:\/\//.test(r.url || '')) { const a = mk('a', 'pod-link', 'Sumber (' + String(r.bukti).toLowerCase() + ')'); a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; d.append(a); } return d; }]], P.versi));

    // cetak
    s = sek('cetak', 'Fail cetak', 'Fail cetak 24x36 lulus jika garis dijadikan vektor', 'Tepi huruf mesti 1.5 piksel atau kurang supaya tajam. Bar pendek = lebih tajam.'); const ct = punca(mk('div', 'flx-cetak'), 'flx_cetak'); const mx = Math.max(...P.cetak.map((r) => r.tepi));
    P.cetak.forEach((r) => { const d = mk('div', 'flx-cbar'); const k = mk('span', 'flx-lab'); k.append(isi('cetak', r, 'cara', 'flx-kuat'), mk('br'), isi('cetak', r, 'nota', 'flx-pudar'), ' ', mk('span', 'flx-pudar', '· ' + r.masa)); const t = mk('div', 'flx-trek2'); const b = mk('i', r.lulus === 'ya' ? null : 'flx-gagal'); b.style.width = r.tepi / mx * 100 + '%'; if (r.lulus === 'ya') b.style.background = dash.colors[0]; const h = mk('i', 'flx-had'); h.style.left = 1.5 / mx * 100 + '%'; t.append(b, h); const n = mk('span', 'flx-nil'); n.append(isi('cetak', r, 'tepi'), ' px ', mk('b', r.lulus === 'ya' ? 'flx-ok' : 'flx-awas', r.lulus === 'ya' ? 'Lulus' : 'Gagal')); d.append(k, t, n); ct.append(d); }); s.append(ct);

    s = sek('belum', 'Belum siap', 'Belum selesai'); s.append(jadual('belum', [['Perkara', 'perkara'], ['Siapa', 'siapa']], P.belum));
    utama.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse' && !e.target.closest('.flx-titik')) tip.hidden = true; });
    el.replaceChildren(utama); if (window.POD && POD.stickyTops) POD.stickyTops(); if (window.POD && POD.spy) POD.spy();
  });
})();
