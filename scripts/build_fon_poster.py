"""Tab Fon Poster: senarai fon dan poster ujian tipografi (dijana dengan fon sebenar, bukan AI).
Output: data/export/fon_poster/fonts.json, posters.json. Gambar = aset dashboard (data/fon_poster/blobs.txt)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
GF = 'https://github.com/google/fonts/blob/main/ofl/{}/OFL.txt'
SRC_GF = 'Rasmi: METADATA.pb + OFL.txt repo google/fonts (semak 2 Dis 2026)'
# fon, peranan, pereka, lesen, boleh_jual, sumber, url, catatan
FONTS = [
 ('Plus Jakarta Sans', 'Tajuk', 'Tokotype', 'SIL OFL 1.1', 'Ya', SRC_GF, GF.format('plusjakartasans'), 'PILIHAN AKHIR (2 Dis 2026): poster lembut / lovely. Paling mirip rujukan.'),
 ('Figtree', 'Tajuk', 'Erik Kennedy', 'SIL OFL 1.1', 'Ya', SRC_GF, GF.format('figtree'), 'Mesra dan mudah dibaca.'),
 ('Outfit', 'Tajuk', 'Smartsheet Inc, Rodrigo Fuenzalida', 'SIL OFL 1.1', 'Ya', SRC_GF, GF.format('outfit'), 'Geometrik bulat, moden.'),
 ('DM Sans', 'Tajuk', 'Colophon Foundry', 'SIL OFL 1.1', 'Ya', SRC_GF, GF.format('dmsans'), 'Lebih tegas; sesuai latar gelap.'),
 ('Poppins', 'Tajuk', 'Indian Type Foundry, Jonny Pinhorn, Ninad Kale', 'SIL OFL 1.1', 'Ya', SRC_GF, GF.format('poppins'), 'Kemas tetapi terlalu biasa.'),
 ('Inter', 'Tajuk / perenggan', 'Rasmus Andersson', 'SIL OFL 1.1', 'Ya', SRC_GF, GF.format('inter'), 'Neutral macam Helvetica; kurang lembut.'),
 ('TeX Gyre Heros', 'Tajuk / perenggan', 'B. Jackowski, J. M. Nowacki (GUST e-foundry)', 'GUST Font License', 'Ya (tafsiran Claude)', 'Rasmi: fail copyright pakej Debian fonts-texgyre', 'https://www.gust.org.pl/projects/e-foundry/tex-gyre/heros', 'PILIHAN AKHIR (2 Dis 2026): poster motivasi tegas. Klon percuma Helvetica.'),
 ('EB Garamond', 'Perenggan', 'Georg Duffner, Octavio Pardo', 'SIL OFL 1.1', 'Ya', SRC_GF, GF.format('ebgaramond'), 'PILIHAN AKHIR perenggan (bersama Plus Jakarta Sans dan Heros). Serif klasik.'),
 ('Libre Baskerville', 'Perenggan', 'Impallari Type', 'SIL OFL 1.1 (nama dikhaskan)', 'Ya', SRC_GF, GF.format('librebaskerville'), 'Paling jelas saiz kecil. Nama tidak boleh dikekal jika fail fon diubah suai.'),
 ('Crimson Pro', 'Perenggan', 'Jacques Le Bailly', 'SIL OFL 1.1', 'Ya', SRC_GF, GF.format('crimsonpro'), 'Serif lembut dan nipis.'),
 ('Helvetica', 'Tajuk', 'Max Miedinger (Linotype/Monotype)', 'Komersial (Monotype)', 'Perlu beli lesen', 'Lemah: harga dan syarat lesen belum disahkan', None, 'Tidak digunakan; ganti dengan TeX Gyre Heros.'),
]
# versi, no, ayat, fon_tajuk, berat, fon_perenggan, latar, masa (MYT)
BODY = {'slow mornings are a love language.': 'Make the coffee a little slower. Let the light find the room before the to-do list does. The quiet hours are not wasted; they are where you come back to yourself.',
 'your pace is still progress.': 'Not every season is for running. Some are for walking, some for resting, some for simply staying. Moving gently forward still counts as moving forward.',
 'rest is part of the work.': 'You do not have to earn a pause. Stepping back is how the mind makes room for what comes next. Breathe, recharge, and return with a fuller heart.',
 'be gentle with yourself today.': 'You are carrying more than anyone can see. Speak to yourself the way you would speak to someone you love, with patience, with kindness, with time.',
 'you are allowed to begin again.': 'Yesterday does not get the final word. Every morning offers a clean page and a softer start. Begin small, begin honest, and let that be enough.',
 'home is where your heart slows down.': 'Leave the noise at the door. Here, the kettle hums, the light settles, and nothing needs to be rushed. This is the place where you get to simply be.',
 'small joys count too.': 'A warm cup, a kind message, a song you forgot you loved. Life is not only the big moments; it is built quietly from the little ones you choose to notice.',
 'you are doing better than you think.': 'Look how far you have come, even on the days it felt like standing still. Growth is often quiet. Give yourself credit for every step you took.',
 'softness is a kind of strength.': 'Choosing kindness when it would be easier to harden takes courage. Stay open, stay warm, and let your gentleness be the thing that carries you.',
 'make room for what makes you glow.': 'Protect your time, your energy and your peace. Say yes to the people and places that light you up, and let go of what only dims you.',
 'the best is still unfolding.': 'Not every chapter makes sense while you are living it. Keep turning the pages with an open heart. The good parts are often the ones you never saw coming.',
 'keep showing up.': 'Motivation fades, but habits stay. Show up on the slow days, the tired days, the days nobody is watching. That is where the real progress is made.',
 'peace looks good on you.': 'Let go of what drains you and hold close what calms you. A quiet mind, a soft home and a gentle routine are worth more than any rush.',
 'done is better than perfect.': 'Waiting for the perfect moment only keeps you still. Start with what you have, learn as you go, and let progress be the goal, not perfection.'}
POSTERS = [
 ('v1','01','slow mornings are a love language.','Plus Jakarta Sans',800,'EB Garamond','Putih','14:07'),
 ('v1','02','your pace is still progress.','Figtree',800,'Crimson Pro','Putih','14:07'),
 ('v1','03','rest is part of the work.','Outfit',700,'Libre Baskerville','Putih','14:07'),
 ('v1','04','be gentle with yourself today.','DM Sans',800,'EB Garamond','Gelap','14:07'),
 ('v1','05','you are allowed to begin again.','Poppins',600,'Crimson Pro','Putih','14:07'),
 ('v2','01','home is where your heart slows down.','Plus Jakarta Sans',800,'EB Garamond','Putih','14:37'),
 ('v2','02','small joys count too.','Figtree',800,'Crimson Pro','Putih','14:37'),
 ('v2','03','you are doing better than you think.','Outfit',700,'Libre Baskerville','Putih','14:37'),
 ('v2','04','softness is a kind of strength.','DM Sans',800,'EB Garamond','Gelap','14:37'),
 ('v2','05','make room for what makes you glow.','Poppins',600,'Crimson Pro','Putih','14:37'),
 ('v3','01','the best is still unfolding.','Inter',800,'EB Garamond','Putih','16:58'),
 ('v3','02','keep showing up.','Inter',800,'Inter','Gelap','16:58'),
 ('v3','03','peace looks good on you.','TeX Gyre Heros',700,'EB Garamond','Putih','16:58'),
 ('v3','04','done is better than perfect.','TeX Gyre Heros',700,'TeX Gyre Heros','Gelap','16:58'),
]
blobs = dict(l.split() for l in (R / 'data/fon_poster/blobs.txt').read_text().splitlines() if l.strip())
use = {}
for v, n, _, h, _, b, _, _ in POSTERS:
    for f in {h, b}: use.setdefault(f, []).append(f'{v}-{n}')
fonts = [dict(pilihan='Ya' if c.startswith('PILIHAN AKHIR') else '', fon=f, peranan=p, pereka=d, lesen=l, boleh_jual=j, sumber_lesen=s, url=u, catatan=c,
              poster=', '.join(use.get(f, [])) or '—', bil_poster=len(use.get(f, []))) for f, p, d, l, j, s, u, c in FONTS]
posters = [dict(id=f'{v}-{n}', versi=v, ayat=a, perenggan=BODY[a], fon_tajuk=h, berat_tajuk=w, fon_perenggan=b, latar=bg,
                tarikh='2026-12-02', masa=m, saiz='1200×1800 (2:3)', kaedah='HTML + Chromium, fon sebenar (bukan AI)',
                img=blobs[f'{v}-{n}']) for v, n, a, h, w, b, bg, m in POSTERS]
posters.sort(key=lambda r: (r['tarikh'], r['masa'], r['id']), reverse=True)
out = R / 'data/export/fon_poster'; out.mkdir(parents=True, exist_ok=True)
for name, rows in (('fonts', fonts), ('posters', posters)):
    (out / f'{name}.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1))
print(len(fonts), 'fon,', len(posters), 'poster')
