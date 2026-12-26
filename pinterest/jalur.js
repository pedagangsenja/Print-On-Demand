// Lukis pin berjalur teks dengan Chromium: node jalur.js kerja.json   (kerja = [{html, png}]; __TS__ = saiz tajuk, dikecilkan sehingga muat)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const fail = path.resolve(process.argv[2]);
  const kerja = JSON.parse(fs.readFileSync(fail));
  const sementara = path.join(path.dirname(fail), '_t.html');
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 1000, height: 1500 }, deviceScaleFactor: 1 });
  const hasil = [];
  for (const k of kerja) {
    let ok = false, ts;
    for (ts of [104, 96, 88, 80, 72]) {
      fs.writeFileSync(sementara, k.html.replace('__TS__', ts));
      await pg.goto('file://' + sementara);
      ok = await pg.evaluate(async () => {
        await document.fonts.ready;
        await Promise.all([...document.images].map((i) => i.decode()));
        const b = document.querySelector('.b');
        return [...document.querySelectorAll('.t,.f')].every((e) => e.scrollWidth <= e.clientWidth) && b.scrollHeight <= b.clientHeight
          && document.fonts.check('600 20px Jost') && document.fonts.check('500 20px Inst');
      });
      if (ok) break;
    }
    await pg.screenshot({ path: k.png });
    hasil.push([path.basename(k.png), ts, ok]);
  }
  await br.close();
  fs.unlinkSync(sementara);
  console.log(JSON.stringify(hasil));
})();
