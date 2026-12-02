// Jana poster tipografi simple dengan fon sebenar (bukan AI): HTML + Chromium (Playwright).
// Guna: node scripts/fon_poster_render.js [input.json] [folder_output]
//   input.json lalai = data/export/fon_poster/posters.json (lajur: id, ayat, perenggan, fon_tajuk, berat_tajuk, fon_perenggan, latar)
// Fon dimuat turun sekali ke data/fon_poster/fonts/ (tidak dikomit). Output PNG 1200×1800 (2:3).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execSync } = require('child_process');
const ROOT = path.resolve(__dirname, '..');
const IN = process.argv[2] || path.join(ROOT, 'data/export/fon_poster/posters.json');
const OUT = path.resolve(process.argv[3] || path.join(ROOT, 'data/fon_poster/out'));
const CACHE = path.join(ROOT, 'data/fon_poster/fonts');
const GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/';
// nama fon -> [fail, url atau 'deb' (TeX Gyre dari pakej apt fonts-texgyre)]
const FONTS = {
  'Plus Jakarta Sans': ['PlusJakartaSans[wght].ttf', GF + 'plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf'],
  'Figtree': ['Figtree[wght].ttf', GF + 'figtree/Figtree%5Bwght%5D.ttf'],
  'Outfit': ['Outfit[wght].ttf', GF + 'outfit/Outfit%5Bwght%5D.ttf'],
  'DM Sans': ['DMSans[opsz,wght].ttf', GF + 'dmsans/DMSans%5Bopsz%2Cwght%5D.ttf'],
  'Poppins': ['Poppins-SemiBold.ttf', GF + 'poppins/Poppins-SemiBold.ttf'],
  'Inter': ['Inter[opsz,wght].ttf', GF + 'inter/Inter%5Bopsz%2Cwght%5D.ttf'],
  'EB Garamond': ['EBGaramond[wght].ttf', GF + 'ebgaramond/EBGaramond%5Bwght%5D.ttf'],
  'Libre Baskerville': ['LibreBaskerville[wght].ttf', GF + 'librebaskerville/LibreBaskerville%5Bwght%5D.ttf'],
  'Crimson Pro': ['CrimsonPro[wght].ttf', GF + 'crimsonpro/CrimsonPro%5Bwght%5D.ttf'],
  'TeX Gyre Heros': ['texgyreheros-bold.otf', 'deb'],
  'TeX Gyre Heros Regular': ['texgyreheros-regular.otf', 'deb'],
};
const get = (name) => {
  const [file, url] = FONTS[name] || (() => { throw new Error('Fon tiada dalam senarai: ' + name); })();
  const dest = path.join(CACHE, file);
  if (fs.existsSync(dest)) return dest;
  fs.mkdirSync(CACHE, { recursive: true });
  if (url === 'deb') {
    const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'tgx-'));
    execSync('apt-get download fonts-texgyre', { cwd: tmp, stdio: 'ignore' });
    execSync(`dpkg-deb -x ${fs.readdirSync(tmp).find((f) => f.endsWith('.deb'))} x`, { cwd: tmp });
    const dir = path.join(tmp, 'x/usr/share/texmf/fonts/opentype/public/tex-gyre');
    ['texgyreheros-bold.otf', 'texgyreheros-regular.otf'].forEach((f) => fs.copyFileSync(path.join(dir, f), path.join(CACHE, f)));
  } else execSync(`curl -sfL -m 60 -o "${dest}" "${url}"`);
  return dest;
};
(async () => {
  const posters = JSON.parse(fs.readFileSync(IN, 'utf8'));
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1200, height: 1800 }, deviceScaleFactor: 1 });
  for (const r of posters) {
    const body = r.fon_perenggan === 'TeX Gyre Heros' ? 'TeX Gyre Heros Regular' : r.fon_perenggan;
    const hf = 'file://' + get(r.fon_tajuk), bf = 'file://' + get(body);
    const dark = String(r.latar).toLowerCase() === 'gelap';
    const bg = dark ? '#1f1d1b' : '#f6f3ee', fg = dark ? '#efeae2' : '#1a1a1a';
    const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
    const title = esc(r.ayat).replace(/\.$/, '<span style="margin-left:-.06em">.</span>');
    const html = `<html><head><style>
@font-face{font-family:H;src:url('${hf}');font-weight:100 900}
@font-face{font-family:B;src:url('${bf}');font-weight:100 900}
html,body{margin:0;width:1200px;height:1800px;background:${bg};color:${fg}}
.w{position:absolute;left:150px;right:150px;top:50%;transform:translateY(-50%)}
h1{font-family:H;font-weight:${r.berat_tajuk || 800};font-size:150px;line-height:.98;letter-spacing:-.035em;margin:0 0 56px}
hr{border:0;border-top:2px solid ${fg};opacity:.85;margin:0 0 30px}
p{font-family:B;font-weight:400;font-size:30px;line-height:1.45;margin:0;opacity:.9}
</style></head><body><div class="w"><h1>${title}</h1><hr><p>${esc(r.perenggan || '')}</p></div></body></html>`;
    const f = path.join(OUT, `${r.id}.html`); fs.writeFileSync(f, html);
    await pg.goto('file://' + f); await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(OUT, `${r.id}.png`) }); fs.unlinkSync(f);
    console.log(r.id, r.fon_tajuk, '+', r.fon_perenggan);
  }
  await b.close();
})();
