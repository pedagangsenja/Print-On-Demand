// Semakan halaman sebelum pautan diberi: setiap halaman produk, telefon + desktop.
// 1) Kesan gambar terpotong: mana-mana gambar yang kotaknya menyorok > HAD bahagian gambar = GAGAL.
// 2) Simpan gambar skrin galeri + "In your space" untuk disemak dengan mata.
// Guna: node uji/semak_halaman.js [url asas] [folder keluaran]   (lalai http://127.0.0.1:9400 ./uji/keluaran)
const { chromium } = require('playwright');
const fs = require('fs');
const HAD = 0.40, AMARAN = 0.25; // bahagian gambar tersorok: > HAD gagal; antara = amaran, mesti disemak mata (poster mesti nampak penuh)
(async () => {
  const base = process.argv[2] || 'http://127.0.0.1:9400';
  const out = process.argv[3] || __dirname + '/keluaran';
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const gagal = [], amaran = [];
  let slugs = [];
  for (const [mod, vp] of [['telefon', { width: 390, height: 844 }], ['desktop', { width: 1440, height: 900 }]]) {
    const p = await b.newPage({ viewport: vp });
    await p.goto(base + '/shop/', { waitUntil: 'networkidle' });
    if (!slugs.length) slugs = [...new Set(await p.$$eval('a[href*="/product/"]', a => a.map(x => x.href.split('/product/')[1].split('/')[0])))];
    for (const u of ['/', '/shop/', ...slugs.map(s => '/product/' + s + '/')]) {
      const r = await p.goto(base + u, { waitUntil: 'networkidle' });
      if (r.status() !== 200) gagal.push(`${mod} ${u}: HTTP ${r.status()}`);
      await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } scrollTo(0, 0); });
      await p.waitForTimeout(400);
      const rows = await p.$$eval('main img, .f11 img', imgs => imgs.map(i => {
        const c = getComputedStyle(i), w = i.clientWidth, h = i.clientHeight;
        if (!w || !h) return null;
        if (!i.naturalWidth) return { src: i.currentSrc.split('/').pop(), rosak: true };
        if (c.objectFit !== 'cover') return null;
        const ka = w / h, ga = i.naturalWidth / i.naturalHeight;
        return { src: i.currentSrc.split('/').pop(), sorok: 1 - Math.min(ka / ga, ga / ka) };
      }).filter(Boolean));
      for (const x of rows) {
        if (x.rosak) gagal.push(`${mod} ${u}: gambar tidak dimuat ${x.src}`);
        else if (x.sorok > AMARAN) (x.sorok > HAD ? gagal : amaran).push(`${mod} ${u}: ${x.src} terpotong ${(x.sorok * 100).toFixed(0)}%`);
      }
      if (u.startsWith('/product/')) {
        const nama = u.split('/')[2];
        await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(250); await p.screenshot({ path: `${out}/${mod}-${nama}-atas.png` });
        const sp = await p.$('#f11-space');
        if (sp) { await sp.scrollIntoViewIfNeeded(); await p.waitForTimeout(300); await sp.screenshot({ path: `${out}/${mod}-${nama}-ruang.png` }); }
      } else await p.screenshot({ path: `${out}/${mod}-${u === '/' ? 'utama' : 'kedai'}.png`, fullPage: true });
    }
    await p.close();
  }
  await b.close();
  console.log(`produk: ${slugs.length}; gambar skrin di ${out}`);
  if (amaran.length) { console.log('AMARAN (semak mata: poster mesti nampak penuh):'); amaran.forEach(g => console.log(' - ' + g)); }
  if (gagal.length) { console.log('SEMAK HALAMAN: GAGAL'); gagal.forEach(g => console.log(' - ' + g)); process.exit(1); }
  console.log('SEMAK HALAMAN: LULUS (tiada gambar terpotong > ' + HAD * 100 + '%). Tengok gambar skrin sebelum beri pautan.');
})();
