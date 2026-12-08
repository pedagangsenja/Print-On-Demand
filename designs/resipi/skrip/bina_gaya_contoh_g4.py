# 4 gaya caps tebal daripada contoh Azim 8 Dis 2026 5:06 PM (Etsy: Discipline today / Discipline builds freedom /
# The ceiling is higher / In Italy). Ukuran: /home/user/g4 (ukur4.py, susun.py). Font: keluarga Winner Sans (berbayar,
# Creative Market) dipilih dengan ukuran lebar/strok lawan 4 contoh; perenggan serif = EB Garamond (OFL; koleksi tiada Garamond).
# Jalankan: python3 bina_g4.py [CT-G,G1,...]
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bina_gaya_contoh import *  # pembantu: kata, terus, garis, slot, resipi_, kanvas, su_lebar, su_caps, em, xh_em, resipi, O, R
WS = 'Sans/creative-market/winner-sans/WinnerSans-'
GAR = 'Serif/ofl/eb-garamond/EBGaramond-Regular.ttf'; GARI = 'Serif/ofl/eb-garamond/EBGaramond-Italic.ttf'
G4, D4 = {}, []
def kv(**x):
    k = kanvas(**{a: b for a, b in x.items() if a != 'kiri_x'})
    if 'kiri_x' in x: k['kiri_x'] = x['kiri_x']
    return k

# G. Hitam, label jarang + 4 baris caps sangat sempit + 2 baris kecil + garis (contoh "DISCIPLINE TODAY SUCCESS TOMORROW")
# Contoh (W = lebar poster): caps 18.3%W, pitch 1.13 caps, jidar kiri 8.6%; label 2.0%W track 0.45 em; garis 81.5%W;
# teks kecil 1.75%W track 0.18, pitch 4.0%W; kaki 1.25%W. Jurang: label>garis 2.0, garis>judul 7.1, judul>teks 8.1, teks>garis 4.8, garis>kaki 2.9 (%W).
hG = 18.3; UG = hG
G4['CT-G'] = resipi_('CT-G', 'Caps sempit atas hitam', 'Discipline today success tomorrow',
  'Caps sangat sempit tebal (Winner Sans UltraComp Bold: lebar/caps 3.50 lawan contoh 3.55, strok 0.144 lawan 0.143), satu-dua perkataan sebaris, jajar kiri; label kecil jarang + garis kelabu di atas; dua baris kecil jarang + garis + kaki di bawah (Winner Sans Medium). Latar hitam.',
  'judul', dict(label=kata(WS + 'SemiBold.otf' if os.path.exists(R + WS + 'SemiBold.otf') else WS + 'Bold.otf', 2.0, 1.4, 0.84, 'besar', track=0.45),
                garis=garis(0.815, round(0.35 / UG, 4), '#8A8A8A'),
                judul=kata(WS + 'UltraCompBold.otf', hG, 0.22, 0.84, 'besar'),
                teks=kata(WS + 'Medium.otf', 1.75, 1.0, 0.84, 'besar', track=0.18),
                kaki=kata(WS + 'Bold.otf', 1.25, 1.5, 0.84, 'besar', track=0.18)),
  [slot('label', 'label', 1, 1, 2), slot('garis1', 'garis', 1, 1), slot('judul', 'judul', 2, 5, 2),
   slot('teks', 'teks', 1, 2), slot('garis2', 'garis', 1, 1), slot('kaki', 'kaki', 1, 1)],
  {'label>garis': {'gap': round(2.0 / UG, 3)}, 'garis>judul': {'gap': round(7.1 / UG, 3)}, 'judul>judul': {'pitch': 1.13},
   'judul>teks': {'gap': round(8.1 / UG, 3)}, 'teks>teks': {'pitch': round(4.0 / UG, 3)}, 'teks>garis': {'gap': round(4.8 / UG, 3)},
   'garis>kaki': {'gap': round(2.9 / UG, 3)}},
  ['Label: 1-2 perkataan.', 'Judul: 2-5 baris, maks 2 perkataan pendek sebaris (muat 0.84 lebar).', 'Teks: 1-2 baris ayat penerang.',
   'Kaki: 3 perkataan pendek dengan titik.'], kv(latar='#151515', dakwat='#F2F0EB', cy=0.51, hl=0.84, ht=0.80, smin=0.75), 'kiri')
D4 += [dict(id='G1', resipi='CT-G', teks=dict(label='MINDSET', garis1=[''], judul=['START', 'BEFORE', 'YOU FEEL', 'READY'],
            teks=['THE FIRST STEP NEVER FEELS PERFECT.', 'TAKE IT ANYWAY.'], garis2=[''], kaki='BEGIN. LEARN. IMPROVE.')),
       dict(id='G2', resipi='CT-G', teks=dict(label='FOCUS', garis1=[''], judul=['QUIET', 'WORK', 'LOUD', 'RESULTS'],
            teks=['KEEP YOUR HEAD DOWN', 'AND YOUR STANDARDS HIGH.'], garis2=[''], kaki='PLAN. BUILD. REPEAT.'))]

# H. Krim editorial: label kecil + garis pendek, caps ultra sempit, garis, perenggan serif, kaki italik (contoh "DISCIPLINE BUILDS FREEDOM.")
# Contoh: caps 18.5%W, pitch 1.16, jidar kiri 7.8%W; garis bawah judul 57%W; perenggan baris 3.6%W (em 2.7%W), lebar <= 0.50W.
hH = 18.5; UH = hH
G4['CT-H'] = resipi_('CT-H', 'Editorial caps ultra sempit + perenggan', 'Discipline builds freedom',
  'Caps ultra sempit (Highrise Condensed: lebar/caps 2.57 lawan contoh 2.80, strok 0.105 lawan 0.094; dipilih selepas banding kata sama saiz kerana bentuk bulat lebih hampir daripada Winner Sans UltraComp Regular) bertimbun jajar kiri; label kecil bernombor + garis pendek di atas; garis nipis; perenggan serif buku (EB Garamond) 9-12 baris; kaki italik. Tulisan Jepun, cop merah dan label menegak contoh TIDAK ditiru.',
  'judul', dict(label=kata(GAR, 1.25, 1.0, 0.6, 'besar', track=0.14), garis=garis(0.03, round(0.25 / UH, 4), '#333333'),
                judul=kata('Sans/creative-market/highrise/HighriseFont-Condensed.otf', hH, 0.22, 0.84, 'besar'),
                garisp=garis(0.57, round(0.22 / UH, 4), '#333333'),
                perenggan=terus(GAR, round(2.7 / UH, 3), 0.52, 1.0), kaki=terus(GARI, round(2.6 / UH, 3), 0.52, 1.0)),
  [slot('label', 'label', 1, 1, 6), slot('garis1', 'garis', 1, 1), slot('judul', 'judul', 2, 4, 2), slot('garis2', 'garisp', 1, 1),
   slot('perenggan', 'perenggan', 6, 13), slot('kaki', 'kaki', 1, 1)],
  {'label>garis': {'gap': round(1.2 / UH, 3)}, 'garis>judul': {'gap': round(11.0 / UH, 3)}, 'judul>judul': {'pitch': 1.16},
   'judul>garisp': {'gap': round(5.0 / UH, 3)}, 'garisp>perenggan': {'gap': round(5.5 / UH, 3)},
   'perenggan>perenggan': {'dasar': round(3.6 / UH, 3)}, 'perenggan>kaki': {'gap': round(14.0 / UH, 3)}},
  ['Label: siri + nombor.', 'Judul: 2-4 baris, maks 2 perkataan sebaris; titik di hujung.', 'Perenggan: 6-13 baris pendek (pecah sendiri, muat 0.52 lebar).',
   'Kaki: satu ayat italik pendek.'], kv(latar='#ECE7DE', dakwat='#1C1C1C', cy=0.5, hl=0.84, ht=0.86, smin=0.75, kiri_x=0.08), 'kiri')
D4 += [dict(id='H1', resipi='CT-H', teks=dict(label='NOTES ON GROWTH   001', garis1=[''], judul=['SMALL', 'STEPS', 'MATTER.'], garis2=[''],
            perenggan=['Big change rarely arrives all at once.', 'It is built quietly, one ordinary day', 'at a time: the early alarm you keep,',
                       'the page you read, the walk you take', 'when staying in would be easier.', 'Nobody claps for these moments,',
                       'and that is exactly why they count.', 'Do the small thing again tomorrow,', 'then again the day after that.',
                       'One day you will look back and see', 'how far the little steps carried you.'],
            kaki='Little by little, every day.')),
       dict(id='H2', resipi='CT-H', teks=dict(label='NOTES ON CALM   002', garis1=[''], judul=['REST IS', 'PART OF', 'THE WORK.'], garis2=[''],
            perenggan=['Rest is not a reward you earn', 'after everything else is done.', 'It is how you keep going at all.',
                       'A clear mind makes better choices,', 'a rested body keeps its promises,', 'and a quiet hour can solve',
                       'what a busy week could not.', 'Close the laptop. Take the walk.', 'Sleep without guilt tonight.',
                       'The work will still be there,', 'and so will a better you.'],
            kaki='Breathe first, then begin.'))]

# I. Hitam, caps grotesk sangat tebal + perenggan serif jajar kanan (contoh "THE CEILING IS HIGHER THAN YOU THINK.")
# Contoh: caps 10.9%W, pitch 1.35 caps, jidar kiri 7%; perenggan baris 4.1%W (em ~3.0%W), jajar kanan pada tepi kanan blok, jurang 6.4%W.
hI = 10.9; UI = hI
G4['CT-I'] = resipi_('CT-I', 'Caps grotesk tebal + perenggan kanan', 'The ceiling is higher than you think',
  'Caps grotesk sangat tebal lebar biasa (Winner Sans Black: lebar/caps 5.17 lawan contoh 5.06, strok 0.26 lawan 0.25) jajar kiri, baris pendek; perenggan serif (EB Garamond) jajar KANAN di bawah. Latar hitam.',
  'judul', dict(judul=kata(WS + 'Black.otf', hI, 0.40, 0.86, 'besar'), perenggan=terus(GAR, round(3.0 / UI, 3), 0.62, 1.0)),
  [slot('judul', 'judul', 3, 5, 2), slot('perenggan', 'perenggan', 5, 9, jajar='kanan')],
  {'judul>judul': {'pitch': 1.35}, 'judul>perenggan': {'gap': round(6.4 / UI, 3)}, 'perenggan>perenggan': {'dasar': round(4.1 / UI, 3)}},
  ['Judul: 3-5 baris, 1-2 perkataan sebaris (muat 0.86 lebar); titik di hujung.', 'Perenggan: 5-9 baris (pecah sendiri, muat 0.62 lebar), jajar kanan.'],
  kv(latar='#141414', dakwat='#ECECEC', cy=0.5, hl=0.86, ht=0.84, smin=0.75), 'kiri')
D4 += [dict(id='I1', resipi='CT-I', teks=dict(judul=['YOU HAVE', 'COME', 'FURTHER', 'THAN YOU', 'THINK.'],
            perenggan=['Look back at where you started. The things', 'that once felt impossible are now part of', 'your ordinary days. Progress is easy to miss',
                       'when you live inside it every morning.', 'Give yourself the credit you would give', 'a friend. You have come a long way,', 'and you are not done yet.'])),
       dict(id='I2', resipi='CT-I', teks=dict(judul=['THE WORK', 'WILL', 'SPEAK', 'FOR YOU.'],
            perenggan=['You do not have to announce every plan', 'or explain every early morning. Keep', 'showing up. Keep getting better. Let the',
                       'results arrive in their own time and say', 'what needs to be said. Quiet effort has', 'a way of becoming impossible to ignore.']))]

# J. Krim, caps sempit tebal bertimbun rapat + nama kecil jajar kanan (contoh "IN ITALY, YOU MUST ALWAYS ...")
# Contoh: caps 11.2%W (jidar 3.4%; kita 6% -> 10.8%W), pitch 1.25 caps; nama 3.5%W jajar kanan, jurang 7.7%W.
hJ = 10.8; UJ = hJ
G4['CT-J'] = resipi_('CT-J', 'Petikan caps sempit + nama kanan', 'In Italy you must always wash your hands',
  'Petikan penuh caps sempit tebal (Winner Sans Comp ExtraBold: lebar/caps 7.68 lawan contoh 7.64, strok 0.179 lawan 0.170) bertimbun rapat jajar kiri hampir penuh lebar; nama kecil jajar kanan di bawah. Latar krim.',
  'judul', dict(judul=kata(WS + 'CompExtraBold.otf', hJ, 0.22, 0.88, 'besar'), nama=kata(WS + 'CompExtraBold.otf', 3.5, 0.25, 0.88, 'besar')),
  [slot('judul', 'judul', 4, 8, 4), slot('nama', 'nama', 1, 1, 3, jajar='kanan')],
  {'judul>judul': {'pitch': 1.25}, 'judul>nama': {'gap': round(7.7 / UJ, 3)}},
  ['Judul: 4-8 baris, maks ~17 aksara sebaris (muat 0.88 lebar), pecah ikut frasa.', 'Nama: 1-3 perkataan (bukan nama orang/watak terkenal).'],
  kv(latar='#EEECE7', dakwat='#161616', cy=0.5, hl=0.88, ht=0.84, smin=0.75), 'kiri')
D4 += [dict(id='J1', resipi='CT-J', teks=dict(judul=['IN THIS HOUSE,', 'WE WASH OUR', 'HANDS, PUT THE', 'SEAT DOWN AND', 'REPLACE THE ROLL.', 'IT IS CALLED', 'TEAMWORK.'],
            nama='THE MANAGEMENT')),
       dict(id='J2', resipi='CT-J', teks=dict(judul=['THE KITCHEN', 'IS NOW CLOSED.', 'THE CHEF HAS GONE', 'TO EAT SNACKS', 'ON THE COUCH.', 'PLEASE TRY AGAIN', 'TOMORROW.'],
            nama='THE MANAGEMENT'))]

if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None
    for d in D4:
        r = G4[d['resipi']]
        if only and r['id'] not in only and d['id'] not in only: continue
        json.dump(r, open(O + f"gaya/{r['id']}.json", 'w'), indent=1, ensure_ascii=False)
        json.dump(d, open(O + f"contoh/{d['id']}.json", 'w'), indent=1, ensure_ascii=False)
        try:
            resipi.sahkan(r)
            for n in r['nisbah_wajib']:
                W, H, _ = resipi.NISBAH[n]; resipi.render(r, d, W // 8, H // 8, n)
            im, rk = resipi.render(r, d, 4800, 7200, '2:3')
            im.save(O + f"poster/{d['id']}.png", dpi=(300, 300)); im.resize((800, 1200), Image.LANCZOS).save(O + f"poster/{d['id']}_kecil.png")
            print(d['id'], 'OK', rk['skala_muat'], rk['blok'], resipi.semak(r, d, {'2:3': rk}))
        except Exception as e:
            print(d['id'], 'GAGAL', type(e).__name__, e)
