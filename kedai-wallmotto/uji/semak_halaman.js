// Semakan halaman sebelum pautan diberi: setiap halaman produk, telefon + desktop.
// 1) Kesan gambar terpotong: mana-mana gambar yang kotaknya menyorok > HAD bahagian gambar = GAGAL.
// 2) Simpan gambar skrin galeri + "In your space" untuk disemak dengan mata.
// 3) Setiap produk WAJIB ada design rata (tanpa bingkai/mockup) yang boleh dizum: fail >= 1200 px lebar, zum berfungsi.
// 4) Maklumat produk ikut format: bila Digital dipilih tiada item cetakan/pos kelihatan, dan sebaliknya.
// 5) Galeri setiap produk: 3 hingga 7 mockup (gambar utama = Imej utama; keputusan pemilik 19 Dis: 3 dahulu, 4 lagi bila produk ada trafik) + design rata + carta saiz; semua slaid dimuat.
// 6) Pratonton saiz hidup (14 Dis): di bawah pemilih saiz ada carta skala dengan 5 design (satu setiap saiz) yang dimuat,
//    kotak saiz dipilih diserlahkan (is-on), kapsyen "Shown: <saiz> in (<cm> cm)" ikut saiz yang diklik, pautan zum imej semua saiz.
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
        if (!i.naturalWidth && i.loading === 'lazy' && !i.complete) return null; // belum diminta (slaid galeri jauh di kanan): disemak dalam semakan 5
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
        // 5) Galeri: 7 mockup (gambar utama dahulu) + design rata + carta saiz; setiap slaid dimuat dan thumbnailnya boleh dicapai.
        const g = await p.evaluate(async () => {
          const tr = document.querySelector('[data-f11-track]'), sl = [...document.querySelectorAll('.f11-gal__slide')], th = [...document.querySelectorAll('[data-f11-slide]')];
          const mk = sl.filter(e => !e.classList.contains('f11-gal__slide--fit') && !e.classList.contains('f11-gal__slide--chart'));
          const r = { slaid: sl.length, mockup: mk.length, thumb: th.length, utama: (sl[0].querySelector('img') || {}).currentSrc || '', rosak: [], thTakNampak: [] };
          tr.style.scrollBehavior = 'auto';
          for (let i = 0; i < sl.length; i++) {
            tr.scrollLeft = sl[i].offsetLeft - sl[0].offsetLeft; /* slaid telefon 80% lebar sejak v0.8.0: ikut kedudukan slaid, bukan lebar trek */ await new Promise(x => setTimeout(x, 350));
            const im = sl[i].querySelector('img'); if (im) { im.loading = 'eager'; try { await im.decode(); } catch (e) {} if (!im.naturalWidth) r.rosak.push(i); }
            const b = th[i].getBoundingClientRect(), pb = th[i].parentNode.getBoundingClientRect();
            if (!th[i].classList.contains('is-on') || b.left < pb.left - 1 || b.right > pb.right + 1) r.thTakNampak.push(i);
          }
          tr.scrollLeft = 0; return r;
        });
        if (g.mockup < 3 || g.mockup > 7) gagal.push(`${mod} ${u}: ${g.mockup} mockup dalam galeri, mesti 3 hingga 7`); // 19 Dis: 3 mockup wajib (dekat, dekat bilik lain, bilik jauh); 4 lagi hanya untuk produk yang ada trafik
        if (!/poster-framed(-\d+x\d+)?\.webp/.test(g.utama)) gagal.push(`${mod} ${u}: slaid pertama bukan gambar utama (${g.utama})`);
        if (g.rosak.length) gagal.push(`${mod} ${u}: slaid tidak dimuat ${g.rosak}`);
        if (g.thTakNampak.length) gagal.push(`${mod} ${u}: thumbnail tidak ikut / terkeluar ${g.thTakNampak}`);
        if (g.thumb !== g.slaid) gagal.push(`${mod} ${u}: ${g.thumb} thumbnail lawan ${g.slaid} slaid`);
        await p.waitForTimeout(300);
        // 2b) nota ilustrasi WAJIB setiap produk (Azim 12 Dis): mesti NAMPAK pada skrin ini (telefon atau desktop)
        const nota = await p.evaluate(() => [...document.querySelectorAll('.f11-gal__note')].filter(x => x.offsetParent !== null && /computer-generated|for illustration/i.test(x.textContent)).length);
        if (nota !== 1) gagal.push(`${mod} ${u}: nota ilustrasi nampak ${nota} kali (mesti 1)`);
        // 3) design rata boleh zum
        const z = await p.evaluate(async () => {
          const a = document.querySelector('a[data-f11-zoom]'); if (!a) return { tiada: true };
          a.click(); const dlg = document.querySelector('dialog.f11-zb'); if (!dlg || !dlg.open) return { takBuka: true };
          const im = dlg.querySelector('img'); if (!im.complete) await new Promise(r => { im.onload = im.onerror = r; });
          const muat = im.offsetWidth; im.click(); await new Promise(r => setTimeout(r, 150));
          return { nw: im.naturalWidth, nh: im.naturalHeight, muat, zum: im.offsetWidth, in: dlg.classList.contains('is-in') };
        });
        if (z.tiada) gagal.push(`${mod} ${u}: TIADA design rata boleh zum`);
        else if (z.takBuka) gagal.push(`${mod} ${u}: zum tidak terbuka`);
        else {
          if (z.nw < 1200) gagal.push(`${mod} ${u}: design rata hanya ${z.nw} px lebar (< 1200)`);
          if (Math.abs(z.nw / z.nh - 2 / 3) > 0.01) gagal.push(`${mod} ${u}: design rata bukan 2:3`);
          if (!z.in || z.zum < Math.min(1200, 2.5 * vp.width)) gagal.push(`${mod} ${u}: zum masuk gagal (${z.muat} -> ${z.zum} px)`);
          await p.screenshot({ path: `${out}/${mod}-${nama}-zum.png` });
          await p.evaluate(() => document.querySelector('dialog.f11-zb .f11-zb__x').click());
        }
        // 4) maklumat ikut format
        for (const f of ['digital', 'unframed']) {
          const r4 = await p.evaluate(async f => {
            const i = document.querySelector(`input[name="f11_format"][value="${f}"]`); if (!i) return null;
            i.click(); await new Promise(r => setTimeout(r, 200));
            const vis = [...document.querySelectorAll('.f11-acc__i')].filter(x => !x.hidden && x.offsetParent !== null);
            return { salah: vis.filter(x => !x.dataset.f11Show.split(' ').includes(f)).map(x => x.querySelector('summary').innerText.trim()), tajuk: vis.map(x => x.querySelector('summary').innerText.trim()), teks: vis.map(x => x.textContent).join(' ') };
          }, f);
          if (!r4) continue;
          if (r4.salah.length) gagal.push(`${mod} ${u}: format ${f} masih papar ${r4.salah.join(', ')}`);
          if (r4.tajuk.length < 4) gagal.push(`${mod} ${u}: format ${f} hanya ${r4.tajuk.length} item maklumat`);
          if (f === 'digital' && /protective tube|ships for|We ship/i.test(r4.teks)) gagal.push(`${mod} ${u}: Digital masih sebut penghantaran poster`);
          if (f === 'unframed' && /Instant download|JPG files/i.test(r4.teks)) gagal.push(`${mod} ${u}: Unframed masih sebut muat turun`);
          const acc = await p.$('.f11-acc'); if (acc) { await acc.scrollIntoViewIfNeeded(); await acc.screenshot({ path: `${out}/${mod}-${nama}-maklumat-${f}.png` }); }
        }
        // 6) pratonton saiz hidup di bawah pemilih saiz (format Unframed masih dipilih dari semakan 4)
        const r6 = await p.evaluate(async () => {
          const box = document.querySelector('[data-f11-sizeprev]'); if (!box || box.offsetParent === null) return { tiada: true };
          const ims = [...box.querySelectorAll('svg image[data-size]')];
          const muat = await Promise.all(ims.map(im => new Promise(r => { const t = new Image(); t.onload = () => r(t.naturalWidth > 0); t.onerror = () => r(false); t.src = im.getAttribute('href'); })));
          const out = { n: ims.length, rosak: ims.filter((im, i) => !muat[i]).map(im => im.getAttribute('data-size')), langkah: [], zum: !!box.querySelector('a[data-f11-zoom]') };
          for (const k of ['24x36', '8x10']) {
            const i = document.querySelector(`input[name="f11_size"][value="${k}"]`); if (!i) { out.langkah.push(k + ': tiada chip'); continue; }
            i.click(); await new Promise(r => setTimeout(r, 200));
            const on = [...box.querySelectorAll('[data-size].is-on')].map(e => e.getAttribute('data-size'));
            const cap = (box.querySelector('[data-f11-sizecap]') || {}).textContent || '';
            if (!on.length || on.some(v => v !== k)) out.langkah.push(k + ': kotak diserlah ' + JSON.stringify(on));
            if (!cap.includes(k.replace('x', '×') + ' in') || !/\d cm\)/.test(cap)) out.langkah.push(k + ': kapsyen "' + cap + '"');
          }
          return out;
        });
        if (r6.tiada) gagal.push(`${mod} ${u}: TIADA pratonton saiz hidup di bawah pemilih saiz`);
        else {
          if (r6.n !== 5) gagal.push(`${mod} ${u}: pratonton saiz ada ${r6.n} design, mesti 5`);
          if (r6.rosak.length) gagal.push(`${mod} ${u}: design saiz tidak dimuat ${r6.rosak}`);
          if (!r6.zum) gagal.push(`${mod} ${u}: pratonton saiz tiada pautan zum imej semua saiz`);
          r6.langkah.forEach(x => gagal.push(`${mod} ${u}: pratonton saiz ${x}`));
          const pv = await p.$('[data-f11-sizeprev]'); if (pv) { await pv.scrollIntoViewIfNeeded(); await p.waitForTimeout(250); await pv.screenshot({ path: `${out}/${mod}-${nama}-saiz-hidup.png` }); }
        }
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
