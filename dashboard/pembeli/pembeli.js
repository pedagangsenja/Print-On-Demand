// Tab "Pembeli" (Kedai, 28 Dis 2026): tiga kajian dalam satu cerita: siapa beli, apa mereka suka, kenapa mereka beli, dan 4 sasaran.
// Data: stor data/pembeli/pek (satu baris = satu jadual, JSON dalam medan baris) + data/pembeli/gambar. Dijana oleh pembeli-tab/bina.py.
// 12 gaya dibaca terus daripada kajian Personality (prs_pek); soalan menunggu dibaca terus daripada Aliran kerja (pelan_tertangguh).
(() => {
  const mk = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = String(x); return e; };
  const punca = (e, id, f, w) => { e.dataset.source = id; if (f) e.dataset.field = f; if (w) e.dataset.where = w; return e; };
  const isi = (id, r, f, c, t, tag) => punca(mk(tag || 'span', c, t == null ? r[f] : t), 'pbl_' + id, f, 'id=' + r.id);
  const ambil = (id) => { const d = dash.data(id); return d.status === 'loading' ? null : d.status === 'ok' && Array.isArray(d.data) ? d.data.slice().sort((a, b) => (a.no || 0) - (b.no || 0)) : []; };
  const TAHAP = { 3: ['Kukuh', 'Boleh dipakai sekarang'], 2: ['Sederhana', 'Boleh dipakai, dengan hati-hati'], 1: ['Masih awal', 'Jangan buat keputusan besar dahulu'] };
  const SOALAN = ['t117', 't118', 't114', 't115'];
  let mod = 'm';

  const JAD = {
    kemas: ['Pembeli: tarikh kemas kini', 'Bila tab ini dikemas kini dan apa yang akan ditambah.'],
    ringkas: ['Pembeli: tiga jawapan ringkas', 'Rumusan tiga kajian: jenis pembeli, personality dan pencetus beli.'],
    untuk: ['Pembeli: beli untuk siapa', 'Peratus ulasan Etsy yang menyebut untuk siapa poster dibeli. m = poster motivasi (14,884 ulasan), s = semua poster ayat tanpa nama (74,395 ulasan). Kira-kira 27% ulasan memberi petunjuk.'],
    tempat: ['Pembeli: di mana poster digantung', 'Peratus ulasan Etsy yang menyebut tempat. m = poster motivasi (2,654 ulasan), s = semua poster ayat.'],
    premis: ['Pembeli: pemilik premis', 'Bilangan pembeli yang menyebut premis itu dalam ulasan poster Etsy (74,395 ulasan). Bawah 20 pembeli = bukti lemah.'],
    gaya4: ['Personality: empat contoh gaya', 'Ayat yang sama dalam empat gaya, dibuat sendiri pada 27 Dis 2026.'],
    fakta: ['Personality: tiga perkara penting', 'Daripada 5,308 pembeli Etsy, 1,140 gabungan poster dan bilik (model gambar CLIP), dan 636 poster popular Etsy.'],
    pencetus: ['Pencetus beli: empat perkara', 'Kesan ayat, warna, mockup dan font pada jualan. 1 = jualan biasa di kedai yang sama. Laporan pertama 28 Dis 2026.'],
    jenisayat: ['Pencetus beli: jenis ayat', 'Menenangkan 1.39, harapan 1.31 dan lucu 1.20 kali lebih kerap membeli bagi setiap lawatan; arahan 0.50 dan lirik atau filem 0.59 kali jualan. Dibanding dalam kedai yang sama.'],
    ayat: ['Pencetus beli: 10 contoh ayat', 'Ulasan 12 bulan setiap ayat berbanding jangkaan kedai yang sama (1 = biasa). lo dan hi = julat yakin 95%. Daripada 248 ayat di 161 kedai.'],
    tukar: ['Contoh tukar ayat', 'Contoh yang ditulis Claude. Belum diuji.'],
    sasaran: ['Empat sasaran pembeli (cadangan)', 'Gabungan tiga kajian. Gaya setiap sasaran ialah padanan Claude dan belum diuji. Bilangan seed dan mockup disemak 28 Dis 2026.'],
    yakin: ['Berapa yakin setiap dapatan', 'Tahap 3 = kukuh, 2 = sederhana, 1 = masih awal.'],
    jenis: ['30 jenis pembeli', 'Contoh ialah gambaran, bukan orang sebenar. Padan = penilaian Claude. Bulan = puncak carian Pinterest Amerika 2026.'],
    kumpremis: ['Pemilik premis ikut kumpulan', 'Bilangan pembeli yang menyebut premis dalam ulasan poster Etsy.'],
    sumber: ['Sumber tiga kajian', 'Dari mana setiap kajian mengambil data.'],
  };
  Object.entries(JAD).forEach(([k, [title, description]]) => dash.calc('pbl_' + k, { inputs: ['pbl_pek'], title, description, fn: (pek) => { const r = (pek || []).find((x) => x.id === k); return r ? (typeof r.baris === 'string' ? JSON.parse(r.baris) : r.baris) : []; } }));
  dash.calc('pbl_gaya', { inputs: ['prs_pek'], title: '12 gaya: peminat dan stok kita', description: 'Daripada tab Personality. minat = carian hiasan bilik di Pinterest Amerika (paling tinggi = 100), yoy = naik turun setahun (anggaran), seed dan bilik = yang kita ada pada 26 Dis 2026.',
    fn: (pek) => { const r = (pek || []).find((x) => x.id === 'gaya'); const b = r ? (typeof r.baris === 'string' ? JSON.parse(r.baris) : r.baris) : []; return b.map((x) => ({ id: x.id, no: x.no, nama: x.nama, huraian: x.huraian, minat: x.minat, yoy: x.yoy, seed: x.seed, bilik: x.bilik })); } });

  dash.draw('pbl-root', (el) => {
    const P = {}; Object.keys(JAD).forEach((k) => { P[k] = ambil('pbl_' + k); }); const GY = ambil('pbl_gaya'); const IM = ambil('pbl_gambar'); const ST = ambil('pelan_tertangguh');
    if (dash.data('pbl_pek').status === 'loading' || Object.values(P).some((x) => x === null)) { el.replaceChildren(mk('p', 'pod-muted', 'Memuatkan…')); return; }
    if (!P.ringkas.length || !P.sasaran.length) { el.replaceChildren(mk('p', null, 'Kajian pembeli tidak dapat dimuatkan. Cuba muat semula halaman.')); return; }
    const G = Object.fromEntries((IM || []).map((r) => [r.id, r])); const utama = mk('div', 'pbl');
    const foto = (id) => { const g = G[id]; if (!g) return mk('div', 'pbl-kosong', IM === null ? 'Memuatkan…' : 'Tiada gambar'); const i = mk('img'); i.loading = 'lazy'; i.decoding = 'async'; i.width = g.w; i.height = g.h; i.alt = g.alt; if (/^data:image\/webp;base64,/.test(g.src || '')) i.src = g.src; return punca(i, 'pbl_gambar'); };
    const tahap = (n) => { const s = mk('span', 'pbl-tahap'); s.dataset.n = n; const t = mk('i'); t.setAttribute('aria-hidden', 'true'); [1, 2, 3].forEach((k) => t.append(mk('b', k <= n ? 'on' : null))); s.append(t, TAHAP[n][0]); return s; };
    const nav = mk('nav', 'pod-nav'); nav.setAttribute('aria-label', 'Bahagian kajian pembeli');
    const sek = (id, pendek, tajuk, nota) => { const s = mk('section', 'pod-section'); s.id = 'pbl-' + id; s.append(mk('h2', null, tajuk)); if (nota) s.append(mk('p', 'pbl-nota', nota)); utama.append(s); const a = mk('a', null, pendek); a.href = '#pbl-' + id; a.addEventListener('click', (e) => { e.preventDefault(); s.scrollIntoView({ block: 'start' }); }); nav.append(a); return s; };

    // petua: satu kotak setiap graf
    const petua = (box) => { box.classList.add('pbl-rel'); const tip = mk('div', 'pod-tip'); tip.hidden = true; box.append(tip); return (e, t, rs) => {
      const buka = () => { tip.replaceChildren(mk('strong', null, t)); rs.forEach(([k, v]) => { const q = mk('div', 'pod-tip-row'); q.append(mk('span', null, k), mk('span', null, v)); tip.append(q); }); tip.hidden = false; const B = box.getBoundingClientRect(); const R = e.getBoundingClientRect(); tip.style.left = Math.max(0, Math.min(R.left - B.left + 24, B.width - tip.offsetWidth)) + 'px'; tip.style.top = R.bottom - B.top + 4 + 'px'; };
      e.addEventListener('pointerenter', (v) => { if (v.pointerType === 'mouse') buka(); }); e.addEventListener('click', buka); e.addEventListener('pointerleave', (v) => { if (v.pointerType === 'mouse') tip.hidden = true; });
      box.addEventListener('pointerdown', (v) => { if (v.pointerType !== 'mouse') tip.hidden = true; }); }; };
    // satu baris bar: nama | bar | nilai
    const bar = (o) => { const d = mk('div', 'pbl-bar' + (o.c ? ' ' + o.c : '')); const l = mk('div', 'pbl-bar-n'); [].concat(o.nama).forEach((x) => l.append(x)); const t = mk('div', 'pbl-trek'); const b = mk('i'); b.style.width = Math.max(o.v / o.max * 100, o.v > 0 ? 0.6 : 0) + '%'; if (!o.pudar) b.style.background = dash.colors[0]; t.append(b); if (o.garis != null) { const g = mk('em'); g.style.left = o.garis / o.max * 100 + '%'; t.append(g); } const n = mk('div', 'pbl-bar-v'); n.append(o.nilai); d.append(l, t, n); return d; };

    // ===== 1. Ringkas
    const kp = mk('header', 'pbl-kepala'); kp.append(mk('h2', 'pbl-tajuk', 'Siapa beli poster ayat, dan kenapa'), mk('p', 'pbl-lead', 'Tiga kajian digabung jadi satu. Kalau sibuk, baca tiga jawapan ini sahaja.'));
    const tiga = mk('ol', 'pbl-tiga'); P.ringkas.forEach((r) => { const li = mk('li'); li.append(isi('ringkas', r, 'soal', 'pbl-soal', null, 'p'), isi('ringkas', r, 'jawab', 'pbl-jawab', null, 'p'), isi('ringkas', r, 'nota', 'pbl-pudar', null, 'p'), tahap(r.yakin)); tiga.append(li); }); kp.append(tiga);
    const f = mk('div', 'pbl-formula'); f.append(mk('p', 'pbl-kuat', 'Jadi, setiap poster perlu ada empat perkara yang sepadan')); const fl = mk('ol'); ['Satu jenis pembeli', 'Satu gaya', 'Ayat pernyataan, bukan arahan', 'Bilik yang sama rasa'].forEach((x) => fl.append(mk('li', null, x))); f.append(fl); kp.append(f);
    const k0 = P.kemas[0]; if (k0) { const p = mk('p', 'pbl-kecil'); p.append('Dikemas kini ', isi('kemas', k0, 'teks'), '. ', isi('kemas', k0, 'nota')); kp.append(p); }
    utama.append(kp, nav);

    // ===== 2. Siapa
    let s = sek('siapa', '1. Siapa beli', '1. Paling ramai beli untuk diri sendiri', 'Kita baca ulasan pembeli di Etsy dan kira untuk siapa mereka beli.');
    const pil = mk('div', 'pbl-pilih'); pil.setAttribute('role', 'group'); pil.setAttribute('aria-label', 'Pilih jenis poster'); const dua = mk('div', 'pbl-dua'); const lukis = () => {
      pil.replaceChildren(...[['m', 'Poster motivasi (yang kita jual)'], ['s', 'Semua poster ayat']].map(([k, t]) => { const b = mk('button', null, t); b.type = 'button'; b.setAttribute('aria-pressed', String(mod === k)); b.addEventListener('click', () => { mod = k; lukis(); [...pil.children].find((x) => x.getAttribute('aria-pressed') === 'true').focus({ preventScroll: true }); }); return b; }));
      const graf = (id, tj, nt) => { const w = punca(mk('div', 'pbl-graf'), 'pbl_' + id); w.append(mk('h3', null, tj), mk('p', 'pbl-kecil', nt)); const rs = P[id].filter((r) => r[mod] != null).sort((a, b) => b[mod] - a[mod]); const mx = Math.max(...rs.map((r) => r[mod])); rs.forEach((r) => w.append(bar({ nama: isi(id, r, 'nama'), v: r[mod], max: mx, nilai: isi(id, r, mod, null, r[mod] + '%') }))); return w; };
      dua.replaceChildren(graf('untuk', 'Beli untuk siapa?', 'Daripada setiap 100 pembeli yang beritahu'), graf('tempat', 'Digantung di mana?', mod === 'm' ? 'Lima tempat paling kerap disebut' : 'Lapan tempat paling kerap disebut'));
    }; lukis(); s.append(pil, dua);
    const pr = punca(mk('div', 'pbl-graf'), 'pbl_premis'); pr.append(mk('h3', null, 'Bagaimana dengan pemilik premis?'), mk('p', 'pbl-nota', 'Cikgu dan terapis memang ramai. Pemilik gym, kedai kopi dan kedai makan hampir tiada, sebab poster jenis itu dibeli orang untuk rumah sendiri.')); const pm = Math.max(...P.premis.map((r) => r.n)); P.premis.forEach((r) => pr.append(bar({ c: 'pbl-dgnota', nama: [isi('premis', r, 'nama', 'pbl-kuat'), isi('premis', r, 'beli', 'pbl-pudar')], v: r.n, max: pm, nilai: isi('premis', r, 'n') }))); pr.append(mk('p', 'pbl-kecil', 'Nombor = bilangan pembeli yang sebut premis itu dalam ulasan.')); s.append(pr);

    // ===== 3. Gaya
    s = sek('gaya', '2. Apa mereka suka', '2. Orang pilih gaya, bukan ayat sahaja', 'Gaya (personality) ialah rasa sebuah poster. Tengok empat poster ini: ayatnya sama, rasanya lain.');
    const g4 = mk('div', 'pbl-empat'); P.gaya4.forEach((r) => { const x = mk('figure'); const c = mk('figcaption'); c.append(isi('gaya4', r, 'nama', 'pbl-kuat'), isi('gaya4', r, 'rasa', 'pbl-pudar')); x.append(foto(r.id), c); g4.append(x); }); s.append(g4);
    const fk = mk('div', 'pbl-fakta'); P.fakta.forEach((r) => { const d = mk('div'); d.append(isi('fakta', r, 'besar', 'pbl-besar', null, 'p'), isi('fakta', r, 'teks', null, null, 'p')); const b = mk('p', 'pbl-buat'); b.append(isi('fakta', r, 'buat')); d.append(b); fk.append(d); }); s.append(fk);
    if (GY && GY.length) { const w = punca(mk('div', 'pbl-graf'), 'pbl_gaya'); w.append(mk('h3', null, 'Gaya mana ramai peminat, dan kita ada berapa?'), mk('p', 'pbl-nota', 'Bar panjang = ramai cari hiasan gaya itu di Pinterest. Tulisan merah = kita belum ada seed.'));
      const lagi = mk('details', 'pbl-lagi'); lagi.append(mk('summary', null, 'Tengok 6 gaya lagi')); GY.slice().sort((a, b) => b.minat - a.minat).forEach((r, n) => { const st = mk('span', 'pbl-stok'); const y = Number(r.yoy); st.append(r.seed > 0 ? isi('gaya', r, 'seed', null, r.seed + ' seed') : isi('gaya', r, 'seed', 'pbl-merah', 'Tiada seed'), ' · ', isi('gaya', r, 'bilik', null, r.bilik > 0 ? r.bilik + ' bilik' : 'tiada bilik'), ' · ', isi('gaya', r, 'yoy', null, y > 3 ? 'peminat naik ' + y + '%' : y < -3 ? 'peminat turun ' + Math.abs(y) + '%' : 'peminat sama')); (n < 6 ? w : lagi).append(bar({ c: 'pbl-dgnota', nama: [isi('gaya', r, 'nama', 'pbl-kuat'), isi('gaya', r, 'huraian', 'pbl-pudar'), st], v: r.minat, max: 100, nilai: isi('gaya', r, 'minat') })); }); if (GY.length > 6) w.append(lagi);
      const p = mk('p', 'pbl-kecil', 'Paling ramai peminat = 100. Naik dan turun ialah anggaran setahun. Bilik = mockup yang sudah ada pada 26 Dis. '); const b = mk('button', 'pbl-pautan', 'Buka tab Personality'); b.type = 'button'; b.addEventListener('click', () => { const x = document.getElementById('btn-prs'); if (x) x.click(); }); p.append(b); w.append(p); s.append(w); }

    // ===== 4. Kenapa
    s = sek('kenapa', '3. Kenapa mereka beli', '3. Ayat paling kuat mencetuskan pembelian', '"Laku 2 kali" bermaksud dua kali ganda jualan poster biasa di kedai yang sama.');
    const pc = mk('ol', 'pbl-cetus'); P.pencetus.forEach((r) => { const li = mk('li'); const h = mk('div', 'pbl-cetus-h'); h.append(isi('pencetus', r, 'nama', null, null, 'h3'), isi('pencetus', r, 'kesan', 'pbl-pudar'), tahap(r.yakin)); const b = mk('p', 'pbl-buat'); b.append(isi('pencetus', r, 'buat')); li.append(h, isi('pencetus', r, 'dapat', null, null, 'p'), b); pc.append(li); }); s.append(pc);
    s.append(mk('h3', null, 'Ayat macam mana?')); const yt = mk('div', 'pbl-yatidak'); [['ya', 'Buat lebih'], ['tidak', 'Kurangkan']].forEach(([k, t]) => { const d = mk('div'); d.dataset.k = k; d.append(mk('p', 'pbl-kuat', t)); const ul = mk('ul'); P.jenisayat.filter((r) => r.kump === k).forEach((r) => { const li = mk('li'); li.append(isi('jenisayat', r, 'nama', 'pbl-kuat'), isi('jenisayat', r, 'kesan')); if (r.contoh) { const c = isi('jenisayat', r, 'contoh', 'pbl-pudar'); c.lang = 'en'; li.append(c); } ul.append(li); }); d.append(ul); yt.append(d); }); s.append(yt);
    const ay = punca(mk('div', 'pbl-graf'), 'pbl_ayat'); ay.append(mk('h3', null, 'Contoh sebenar di Etsy'), mk('p', 'pbl-kecil', 'Berapa kali ganda jualan biasa. Garis putus = jualan biasa (1).')); const ikat = petua(ay); const am = Math.max(...P.ayat.map((r) => r.kali)); const kali = (v) => (v >= 1 ? v.toFixed(1) : v.toFixed(2)) + ' kali';
    P.ayat.slice().sort((a, b) => b.kali - a.kali).forEach((r) => { const q = isi('ayat', r, 'ayat', 'pbl-kuat'); q.lang = 'en'; const b = bar({ c: 'pbl-dgnota', nama: [q, isi('ayat', r, 'jenis', 'pbl-pudar')], v: r.kali, max: am, garis: 1, pudar: r.kali < 1, nilai: isi('ayat', r, 'kali', null, kali(r.kali)) }); ikat(b, r.ayat, [['Berbanding biasa', kali(r.kali)], ['Julat yakin', r.lo + ' hingga ' + r.hi], ['Poster dibanding', r.poster + ' di ' + r.kedai + ' kedai']]); ay.append(b); }); ay.append(mk('p', 'pbl-kecil', 'Ini contoh corak, bukan ayat untuk ditiru terus. Setiap ayat mesti disemak hak cipta dan tanda dagangan dahulu.')); s.append(ay);
    const tk = mk('div', 'pbl-graf'); tk.append(mk('h3', null, 'Cara tukar ayat'), mk('p', 'pbl-nota', 'Daripada menyuruh, kepada menyatakan. Contoh tulisan Claude, belum diuji.')); const td = mk('div', 'pbl-tukar'); P.tukar.forEach((r) => { const d = mk('div'); const a = isi('tukar', r, 'dari', 'pbl-dari'); const b = isi('tukar', r, 'ke', 'pbl-kuat'); a.lang = b.lang = 'en'; const n = mk('span', 'pbl-anak', '→'); n.setAttribute('aria-label', 'jadi'); d.append(a, n, b); td.append(d); }); tk.append(td); s.append(tk);

    // ===== 5. Sasaran
    s = sek('sasaran', '4. Buat untuk siapa', '4. Empat pembeli yang patut kita sasar', 'Di sini tiga kajian bertemu. Ini cadangan, belum keputusan. Gambar ialah contoh daripada poster dan bilik kita sendiri.');
    const kd = mk('div', 'pbl-kad4'); P.sasaran.forEach((r, n) => { const a = mk('article'); const t = mk('div', 'pbl-kad-t'); t.append(isi('sasaran', r, 'nama', null, (n + 1) + '. ' + r.nama, 'h3')); const dl = mk('dl'); [['Siapa', 'siapa'], ['Gaya', 'gaya'], ['Ayat', 'ayat'], ['Bilik dalam mockup', 'bilik'], ['Cara beli', 'bentuk'], ['Masa puncak', 'masa']].forEach(([l, k]) => { const d = mk('div'); d.append(mk('dt', null, l), isi('sasaran', r, k, null, null, 'dd')); dl.append(d); }); const ku = mk('p', 'pbl-kurang'); ku.append(mk('span', 'pbl-kuat', 'Yang kurang: '), isi('sasaran', r, 'kurang')); const de = mk('details'); de.append(mk('summary', null, 'Kenapa sasaran ini?'), isi('sasaran', r, 'sebab', null, null, 'p')); t.append(dl, ku, de); a.append(foto(r.id), t); kd.append(a); }); s.append(kd);

    // ===== 6. Yakin
    s = sek('yakin', 'Pasti atau belum', 'Mana yang pasti, mana yang belum', 'Semua ini tentang pembeli Etsy dan pencari Pinterest di Amerika, bukan pembeli Wallmotto. Bila kedai kita ada jualan, semak semula.');
    const yk = mk('div', 'pbl-yakin'); [3, 2, 1].forEach((n) => { const d = mk('div'); d.append(tahap(n), mk('p', 'pbl-kecil', TAHAP[n][1])); const ul = mk('ul'); P.yakin.filter((r) => r.tahap === n).forEach((r) => { const li = mk('li'); li.append(isi('yakin', r, 'dapat', 'pbl-kuat'), isi('yakin', r, 'sebab', 'pbl-pudar')); ul.append(li); }); d.append(ul); yk.append(d); }); s.append(yk);

    // ===== 7. Keputusan (terus daripada Aliran kerja)
    const so = SOALAN.map((id) => (ST || []).find((r) => r.id === id)).filter(Boolean); if (so.length) { const buka = so.filter((r) => r.status !== 'Selesai').length; s = sek('keputusan', 'Keputusan anda', buka ? 'Keputusan yang menunggu anda' : 'Semua keputusan sudah dijawab', buka ? 'Jawab dalam chat dengan kod, contohnya "A61 ya".' : null);
      const ol = mk('ul', 'pbl-putus'); so.forEach((r) => { const li = mk('li'); const q = (f, c) => punca(mk('span', c, r[f]), 'pelan_tertangguh', f, 'id=' + r.id); const t = mk('p'); t.append(q('kod', 'pbl-kod'), ' ', q('perkara', 'pbl-kuat')); const j = mk('p', 'pbl-pudar'); if (r.status === 'Selesai') j.append('Selesai. ', r.jawapan ? q('jawapan') : ''); else j.append('Cadangan Claude: ', q('cadangan')); li.append(t, j); ol.append(li); }); s.append(ol); }

    // ===== 8. Butiran
    s = sek('butiran', 'Senarai penuh', 'Senarai penuh, bila perlu'); const lipat = (t, ...x) => { const d = mk('details', 'pbl-lipat'); d.append(mk('summary', null, t), ...x); s.append(d); };
    const jad = (k, lajur, rs) => { const w = mk('div', 'pod-table-wrap pbl-jad'); const t = punca(mk('table'), 'pbl_' + k); t.dataset.rowKey = 'id'; const h = mk('tr'); lajur.forEach(([n, fd]) => { const th = mk('th', null, n); th.scope = 'col'; th.dataset.field = fd; h.append(th); }); const hd = mk('thead'); hd.append(h); const tb = mk('tbody'); rs.forEach((r) => { const tr = mk('tr'); tr.dataset.key = encodeURIComponent(r.id); lajur.forEach(([n, fd]) => { const c = mk('td', null, r[fd] == null ? '–' : r[fd]); c.dataset.label = n; tr.append(c); }); tb.append(tr); }); t.append(hd, tb); w.append(t); return w; };
    lipat('30 jenis pembeli', mk('p', 'pbl-kecil', 'Contoh ialah gambaran, bukan orang sebenar. Padan = sesuai atau tidak dengan Wallmotto, penilaian Claude.'), jad('jenis', [['Jenis pembeli', 'nama'], ['Kumpulan', 'kump'], ['Contoh', 'contoh'], ['Padan', 'padan'], ['Bulan puncak', 'masa']], P.jenis));
    lipat('Pemilik premis ikut kumpulan', jad('kumpremis', [['Kumpulan', 'nama'], ['Pembeli', 'n'], ['Siapa', 'siapa']], P.kumpremis));
    lipat('Dari mana data ini', jad('sumber', [['Kajian', 'nama'], ['Data', 'apa']], P.sumber));

    const lama = [...el.querySelectorAll('details')].map((d) => d.open); utama.querySelectorAll('details').forEach((d, n) => { if (lama[n]) d.open = true; });
    el.replaceChildren(utama); if (window.POD && POD.stickyTops) POD.stickyTops(); if (window.POD && POD.spy) POD.spy();
  });
})();
