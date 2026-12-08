# 6 gaya daripada contoh Azim (8 Dis 2026, 2:29 AM): setiap gaya = RESIPI tetap ikut slot + 2 DESIGN ayat asli.
# Ukuran diambil daripada gambar contoh (lebar/kedudukan relatif) dan ditentukur kepada font koleksi Azim.
# Enjin: Resipi v1.2 (designs/resipi/resipi.py). Jalankan: python3 -I bina.py [CT-A,CT-B]
import sys, json, os
sys.path.insert(0, '/home/user/rs/designs/resipi')
import resipi
from PIL import Image, ImageFont
O = '/mnt/project-files/resipi/gaya-contoh-azim/'
for d in ('gaya', 'contoh', 'poster'): os.makedirs(O + d, exist_ok=True)
R = resipi.FONTS
MAG = 'Serif/designbundles/Magnolia Plantation/MagnoliaPlantation.otf'
RAD = 'Serif/little big bundle/Radka/Radka Regular.ttf'; RADI = 'Serif/little big bundle/Radka/Radka Italic.ttf'
AMB = 'Display/ambrosine.otf'; OM = 'Script/creative-market/ocean-magic/Ocean Magic.otf'
SIH = 'Script/designbundles/Sihaloho Script/Sihalohoserif-Regular.otf'
CAL = 'Script/dealjumbo/Callison/Callison.otf'  # CT-E sejak 8 Dis 8 AM: paling hampir baju contoh (444 font diukur)
MAT = 'Script/designbundles/Wild Ones/Wild Ones.otf'  # MathilaScript diuji: huruf besar berbelit, baris berlanggar
HAR = 'Script/dealjumbo/Harmony king/Harmonyking-Regular.otf'
MSU = 'Script/designbundles/Mostly Sunshine/MostlySunshine-Regular.otf'
STY = 'Script/designbundles/Styledeep Brush Typeface/Styledeep Brush Typeface.otf'
PFB = 'Serif/ofl/playfair-display/PlayfairDisplay-Black.ttf'   # OFL percuma (8 Dis: Azim kata font A-D buruk; Magnolia/Radka/Sihaloho diganti)
GAR = 'Serif/ofl/eb-garamond/EBGaramond-Regular.ttf'; GARI = 'Serif/ofl/eb-garamond/EBGaramond-Italic.ttf'
GARM = 'Serif/ofl/eb-garamond/EBGaramond-Medium.ttf'
PFX = 'Serif/ofl/playfair-display/PlayfairDisplay-ExtraBold.ttf'  # caps C: berat paling hampir contoh
CK = 'Dingbat/country_kitchen_extras.otf'; HARO = 'Script/dealjumbo/Harmony king/Harmonykingornaments-Regular.otf'

def em(font, text):  # (lebar dakwat, tinggi caps) per em
    f = ImageFont.truetype(R + font, 1000); b = resipi.ink(text, f).getbbox()
    return (b[2] - b[0]) / 1000, resipi.caph(f) / 1000
def caps_lebar(font, text, lw):  # tinggi caps %W supaya `text` = lw x W
    w, c = em(font, text); return round(lw * c / w * 100, 2)
def su_lebar(font, text, lw, U):  # saiz em (unit) supaya `text` = lw x W
    return round(lw / em(font, text)[0] / U, 3)
def xh_em(font):  # x-height per em
    f = ImageFont.truetype(R + font, 1000); b = resipi.ink('x', f).getbbox(); return (b[3] - b[1]) / 1000
def su_caps(font, capsU):  # saiz em (unit) supaya tinggi caps = capsU x U
    return round(capsU / em(font, 'H')[1], 3)

def kata(font, h, wsp, lebar, huruf='asal', track=0.0, tebal=0, warna='dakwat'):
    return dict(font=font, huruf=huruf, susun='kata', tinggi_caps_pctW=h, track_em=track, jarak_kata_capH=wsp,
                justify=False, lebar_maks_W=lebar, tebal=tebal, senget_darjah=0, distress=None, warna=warna)
def terus(font, su, hl, kmin, huruf='asal', tebal=0, warna='dakwat', **x):
    return dict(font=font, huruf=huruf, susun='terus', saiz_unit=su, had_lebar_W=hl, kecil_min=kmin,
                tebal=tebal, senget_darjah=0, distress=None, warna=warna, **x)
def garis(lw, t, warna='dakwat', putar=0):
    g = dict(jenis='garis', lebar_W=lw, tebal_unit=t, warna=warna)
    if putar: g['putar_darjah'] = putar
    return g
def hiasan(font, aksara, warna, putar=0, su=None, lw=None, tebal=0):
    h = dict(jenis='hiasan', font=font, aksara=aksara, warna=warna, putar_darjah=putar)
    if tebal: h['tebal'] = tebal
    h.update({'saiz_unit': su} if su else {'lebar_W': lw}); return h
def slot(nama, peranan, a, b, kmax=None, **x):
    s = dict(slot=nama, peranan=peranan, baris_min=a, baris_maks=b, **x)
    if kmax: s['kata_maks'] = kmax
    return s
def resipi_(id, nama, contoh, sebab, unit, peranan, susunan, jarak, peraturan, kanvas, jajar):
    return dict(id=id, nama=nama, versi=1, sumber=f'8 Dis 2026, ikut contoh Azim: {contoh}. ' + sebab,
                kanvas=kanvas, unit=unit, optik=True, jajar=jajar, nisbah_wajib=['2:3', '3:4', '4:5', '11:14', 'A'],
                peranan=peranan, jarak=jarak, susunan=susunan, peraturan_kata=peraturan)
def kanvas(latar='#FFFFFF', dakwat='#141414', cy=0.5, hl=0.84, ht=0.74, smin=1.0, bawah=None):
    k = dict(latar=latar, dakwat=dakwat, pusat_y=cy, had_lebar=hl, had_tinggi=ht, skala_muat_min=smin)
    if bawah: k.pop('pusat_y'); k['bawah_y'] = bawah  # blok dijangkar pada bawah
    return k

G = {}  # resipi
D = []  # design
# v2 (8 Dis 3 AM, selepas Azim "recheck betul betul dan compare"): ukuran diambil semula daripada gambar contoh
# dengan profil baris dakwat (ukur.py / banding.py) dan dibanding dengan poster kita yang guna AYAT SAMA.
# Contoh ialah poster nisbah ~1.41 (siri A). Jidar contoh definisi ~2% (bibir bingkai); kita guna 6% -> k = 0.951.
k = 0.88 / 0.925
def U_(h): return h / 100

# A. Definisi kamus (contoh "washing machine"): ukuran contoh dalam %W, didarab k
hA = caps_lebar(PFB, 'machine', 0.53 * k * 0.995); UA = U_(hA)   # lebar kata masukan sama dengan contoh
SA = round(su_lebar(GAR, '[wosh-ing muh-sheen] noun • English', 0.864 * k, UA), 3)
TA = round(su_lebar(GAR, 'where socks go to disappear', 0.488 * k, UA), 3)
G['CT-A'] = resipi_('CT-A', 'Definisi kamus', 'washing machine',
  'Kata masukan serif tebal huruf kecil (Playfair Display Black); sebutan + jenis kata EB Garamond dengan bahasa dalam EB Garamond Italic; garis kelabu nipis; takrif EB Garamond kecil. Jajar kiri; blok dijangkar di bawah (hujung takrif 88% tinggi) seperti contoh.',
  'kata', dict(kata=kata(PFB, hA, 0.30, 0.88, 'kecil'),
               sebut=terus(GAR, SA, 0.88, 0.85, 'asal', campur='italik'),
               italik=terus(GARI, SA, 0.88, 0.85),
               garis=garis(0.88, 0.02, '#7A7A7A'),
               takrif=terus(GAR, TA, 0.88, 0.85, 'kecil')),
  [slot('kata', 'kata', 1, 2, 1), slot('sebut', 'sebut', 1, 1), slot('garis', 'garis', 1, 1), slot('takrif', 'takrif', 1, 2)],
  {'kata>kata': {'dasar': round(13.6 * k / hA, 3)}, 'kata>sebut': {'dasar': round(9.2 * k / hA, 3)},
   'sebut>garis': {'dasar': round(7.1 * k / hA, 3)}, 'garis>takrif': {'dasar': round(6.6 * k / hA, 3)},
   'takrif>takrif': {'dasar': round(TA * 1.4, 3)}},
  ['Kata masukan: 1-2 baris, satu perkataan sebaris, huruf kecil.',
   'Sebutan: [bunyi] jenis kata • *Bahasa* (bahasa dalam *...* = italik).', 'Takrif: 1-2 baris pendek, lucu atau mesra; huruf kecil.'],
  kanvas(bawah=0.883, hl=0.90), 'kiri')
D += [dict(id='A1', resipi='CT-A', teks=dict(kata=['laundry', 'basket'], sebut='[lawn-dree bas-kit] noun • *English*', garis=[''],
                                             takrif='the only basket in the house that is never empty')),
      dict(id='A2', resipi='CT-A', teks=dict(kata=['couch'], sebut='[kowch] noun • *English*', garis=[''],
                                             takrif='where weekend plans quietly turn into naps'))]

# B. Definisi senarai (contoh "laundry room"): templat sama dengan A; nisbah diukur pada contoh B (x-height kata masukan = xh)
hB = hA; UB = UA
xhB = 6.5 * k  # x-height kata masukan contoh (%W), sama seperti contoh A
SB = round(0.34 * xhB / xh_em(GAR) / hB, 3)   # saiz ikut x-height EB Garamond
IB = round(0.23 * xhB / xh_em(GAR) / hB, 3)
indent = round(ImageFont.truetype(R + GAR, 1000).getlength('1. ') / 1000 * IB * UB, 4)
G['CT-B'] = resipi_('CT-B', 'Definisi senarai bernombor', 'laundry room',
  'Sama keluarga dengan CT-A; takrif = 2-4 perkara bernombor, baris sambungan diinden. Jarak diukur pada contoh: kata>sebut 1.40 xh, sebut>garis 1.14, garis>perkara 0.93, baris dalam perkara 0.80, antara perkara 1.22 (xh = x-height kata masukan).',
  'kata', dict(kata=kata(PFB, hB, 0.30, 0.88, 'kecil'),
               sebut=terus(GAR, SB, 0.88, 0.85, campur='italik'), italik=terus(GARI, SB, 0.88, 0.85),
               garis=garis(0.88, 0.02, '#7A7A7A'),
               item=terus(GAR, IB, 0.88, 1.0, 'kecil')),
  [slot('kata', 'kata', 1, 1, 2), slot('sebut', 'sebut', 1, 1), slot('garis', 'garis', 1, 1),
   slot('t1', 'item', 1, 3, geser_W=[0, indent]), slot('t2', 'item', 1, 3, geser_W=[0, indent], jarak_masuk={'dasar': round(1.22 * xhB / hB, 3)}),
   slot('t3', 'item', 0, 3, geser_W=[0, indent], jarak_masuk={'dasar': round(1.22 * xhB / hB, 3)}),
   slot('t4', 'item', 0, 3, geser_W=[0, indent], jarak_masuk={'dasar': round(1.22 * xhB / hB, 3)})],
  {'kata>sebut': {'dasar': round(1.40 * xhB / hB, 3)}, 'sebut>garis': {'dasar': round(1.14 * xhB / hB, 3)},
   'garis>item': {'dasar': round(0.93 * xhB / hB, 3)}, 'item>item': {'dasar': round(0.80 * xhB / hB, 3)}},
  ['Kata masukan: 1 baris, maks 2 perkataan, huruf kecil.', 'Perkara: mula dengan "1. ", "2. "...; baris sambungan tanpa nombor (diinden automatik).',
   'Setiap baris mesti muat 0.88 lebar tanpa dikecilkan; jika tidak, pecah baris dahulu.'], kanvas(bawah=0.913, hl=0.90), 'kiri')
D += [dict(id='B1', resipi='CT-B', teks=dict(kata='laundry room', sebut='[lawn-dree room] noun • *English*', garis=[''],
            t1=['1. a small room with a very big job'], t2=['2. where clean clothes wait patiently', 'to be folded and put away'],
            t3=['3. the only room where the work', 'starts again the moment it ends'], t4=['4. proof that this family is busy,', 'a little messy and very much loved'])),
      dict(id='B2', resipi='CT-B', teks=dict(kata='kitchen', sebut='[kich-uhn] noun • *English*', garis=[''],
            t1=['1. the heart of the home'], t2=['2. where everyone gathers, even when', 'there are plenty of other rooms'],
            t3=['3. a place for long stories, warm', 'snacks and the last slice of cake']))]

# C. Caps timbun + skrip penutup (contoh "THIS HOME IS FILLED ... laundry")
# Contoh: caps 13.4%W, pitch 1.14 caps, kiri 7.8%W, skrip 'laundry' lebar 0.755W, jurang caps>skrip 0.29 caps, blok 5%-98% tinggi.
hC = min(13.4, caps_lebar(PFX, 'LOVE AND', 0.847 * k)); UC = U_(hC)  # lebar baris terlebar contoh
G['CT-C'] = resipi_('CT-C', 'Caps serif tebal bertimbun + skrip penutup', 'This home is filled ... laundry',
  'Caps serif tebal (Playfair Display ExtraBold, Didone seperti contoh; pitch diukur 1.135 tinggi caps; saiz ikut lebar baris terlebar contoh) bertimbun sangat rapat (pitch 1.14), jajar kiri, memenuhi poster; perkataan terakhir = skrip monoline lebar (Mostly Sunshine, paling hampir dengan contoh).',
  'caps', dict(caps=kata(PFX, hC, 0.28, 0.88, 'besar'),
               skrip=terus(MSU, su_lebar(MSU, 'laundry', 0.755, UC), 0.80, 0.7, 'asal')),
  [slot('ayat', 'caps', 3, 7, 2), slot('penutup', 'skrip', 1, 1, 2)],
  {'caps>caps': {'pitch': 1.19}, 'caps>skrip': {'gap': 0.29}},
  ['Caps: 3-7 baris, 1-2 perkataan pendek sebaris (muat 0.88 lebar), pecah ikut frasa.', 'Penutup skrip: 1-2 perkataan = punchline.'],
  kanvas(cy=0.515, hl=0.88, ht=0.90, smin=0.85), 'kiri')
D += [dict(id='C1', resipi='CT-C', teks=dict(ayat=['OUR', 'HOME', 'RUNS ON', 'COFFEE,', 'HUGS AND', 'CLEAN'], penutup='laundry')),
      dict(id='C2', resipi='CT-C', teks=dict(ayat=['IN THIS', 'HOUSE WE', 'DO HUGS,', 'NAPS AND', 'LAZY'], penutup='Sundays'))]

# D. Papan tanda klasik (contoh "OPEN 24 HOURS / THE LAUNDRY ROOM")
# Contoh: LAUNDRY 0.823W (caps 12.3%W), atas 0.41 caps, garis 0.645W; teks tanpa ikon berpusat 45% tinggi.
hD = caps_lebar(GARM, 'LAUNDRY', 0.823); UD = U_(hD)
G['CT-D'] = resipi_('CT-D', 'Papan tanda serif klasik', 'Open 24 hours / The laundry room',
  'Satu serif klasik (EB Garamond Medium) dalam 3 saiz: baris atas kecil berjarak, tajuk besar bertimbun, senarai kecil dengan titik; italik nipis (EB Garamond Italic) sebagai suara kedua; dua garis kelabu membingkai tajuk. Ikon contoh tidak ditiru.',
  'judul', dict(atas=kata(GARM, round(hD * 0.41, 2), 0.55, 0.72, 'besar', track=0.08),
                italik=terus(GARI, su_lebar(GARI, 'self service', 0.298, UD), 0.60, 0.8, 'kecil'),
                garis=garis(0.645, 0.016, '#8C8C8C'),
                judul=kata(GARM, hD, 0.32, 0.86, 'besar'),
                senarai=terus(GARM, su_lebar(GARM, 'WASH • DRY • FOLD • IRON', 0.645, UD), 0.70, 0.8, 'besar', campur='titik'),
                titik=terus(GAR, su_lebar(GARM, 'WASH • DRY • FOLD • IRON', 0.645, UD), 0.70, 0.8)),
  [slot('atas', 'atas', 1, 1, 3), slot('italik', 'italik', 1, 1, 4), slot('garis1', 'garis', 1, 1),
   slot('judul', 'judul', 1, 3, 1), slot('garis2', 'garis', 1, 1), slot('senarai', 'senarai', 1, 1)],
  {'atas>italik': {'gap': 0.17}, 'italik>garis': {'gap': 0.80}, 'garis>judul': {'gap': 0.62}, 'judul>judul': {'pitch': 1.14},
   'judul>garis': {'gap': 0.62}, 'garis>senarai': {'gap': 0.72}},
  ['Atas: maks 3 perkataan caps (muat 0.72 lebar).', 'Italik: 2-4 perkataan huruf kecil.', 'Tajuk: 1-3 baris, SATU perkataan sebaris.',
   'Senarai: 3-4 perkataan dipisah *•*.'], kanvas(cy=0.45), 'tengah')
D += [dict(id='D1', resipi='CT-D', teks=dict(atas='OPEN EVERY DAY', italik='proudly family run', garis1=[''],
                                             judul=['THE', 'LAUNDRY', 'ROOM'], garis2=[''], senarai='SORT *•* WASH *•* DRY *•* FOLD')),
      dict(id='D2', resipi='CT-D', teks=dict(atas='FRESH EVERY DAY', italik='made with love', garis1=[''],
                                             judul=['THE', 'COFFEE', 'BAR'], garis2=[''], senarai='ESPRESSO *•* LATTE *•* MOCHA'))]

# E. Berus bertimbun + hati merah + sapuan (contoh "Positive Mind Good Vibes")
# Contoh baju (piksel potongan 830 lebar): 'Positive' 505 px; garis dasar ke garis dasar 0.34 x lebar 'Positive'; pusat Mind +0.036, Vibes +0.006;
# Jarak baris ikut x-height (contoh 3.25 xh; 2.9 supaya baris bertaut rapat seperti contoh) kerana Callison lebih sempit/tinggi daripada font contoh.
# hati 85 px, 20 px selepas kata akhir, bawah hati 85 px atas garis dasar; sapuan 0.5 x lebar 'Positive'.
LE = 0.50; hE = caps_lebar(CAL, 'Positive', LE); UE = hE / 100
G['CT-E'] = resipi_('CT-E', 'Skrip berus bertimbun + hati', 'Positive Mind Good Vibes',
  'Skrip berus tegak kasual (Callison) satu perkataan sebaris, susun berperingkat sedikit; hati garis merah (Country Kitchen Extras) selepas kata terakhir; sapuan (Harmony King Ornaments) di bawah. Latar gelap seperti baju contoh.',
  'kata', dict(kata=kata(CAL, hE, 0.12, 0.82, tebal=0.016),
               hati=hiasan(CK, 'S', '#D2452F', -10, su=0.62, tebal=0.02),
               sapuan=hiasan(HARO, 'G', 'dakwat', 0, lw=round(0.5 * LE, 3), tebal=0.012)),
  [slot('ayat', 'kata', 3, 4, 1, geser_W=[0, round(0.036 * LE, 3), 0, round(0.006 * LE, 3)], hujung=dict(peranan='hati', jarak_unit=0.40, naik_unit=0.05)),
   slot('sapuan', 'sapuan', 1, 1)],
  {'kata>kata': {'dasar': round(2.9 * xh_em(CAL) / em(CAL, 'H')[1], 3)}, 'kata>sapuan': {'gap': 0.06}},
  ['3-4 baris, SATU perkataan sebaris, huruf besar di awal setiap kata.', 'Hati merah sentiasa selepas kata terakhir; sapuan sentiasa di bawah.'],
  kanvas(latar='#1D1D1D', dakwat='#F3EFE7', cy=0.49, ht=0.78, smin=0.9), 'tengah')
D += [dict(id='E1', resipi='CT-E', teks=dict(ayat=['Clean', 'Clothes', 'Happy', 'Home'], sapuan=[''])),
      dict(id='E2', resipi='CT-E', teks=dict(ayat=['Good', 'Things', 'Take', 'Time'], sapuan=['']))]

# F. Skrip berus kering + garis merah jambu condong (contoh "Take a seat sweet cheeks")
# Contoh (W = lebar kertas): 'Take a' 0.60W, 'cheeks' 0.67W, garis dasar ke garis dasar 0.216W, garis 0.567W condong 9.7 darjah,
# pusat baris berperingkat -0.023 / +0.056 / -0.037 / +0.023 W, hati 0.035W. Font: Styledeep Brush (15 skrip berus diuji; paling hampir).
hF = round(1.06 * (caps_lebar(STY, 'Take a', 0.60) + caps_lebar(STY, 'cheeks', 0.67)) / 2, 2); UF = U_(hF)  # x1.06: huruf contoh lebih tinggi (1.10 = F2 tidak muat)
gh = 0.567 * 0.1685 / 2 / UF  # separuh tinggi garis condong, dalam unit
G['CT-F'] = resipi_('CT-F', 'Skrip berus kering + garis tekanan', 'Take a seat sweet cheeks',
  'Skrip berus kering condong (Styledeep Brush) bertimbun rapat dan berperingkat; garis merah jambu nipis condong 9.7 darjah merentasi bawah kata yang ditekan; hati kecil selepas kata akhir. Latar krim, dakwat arang.',
  'kata', dict(kata=kata(STY, hF, 0.10, 0.88),
               garis=garis(0.567, 0.02, '#D9A3AB', 9.7),
               hati=hiasan(CK, 'h', 'dakwat', 0, lw=0.035)),
  [slot('ayat', 'kata', 1, 2, 2, geser_W=[-0.023, 0.056]), slot('tekan', 'kata', 1, 1, 1, geser_W=-0.037),
   slot('garis', 'garis', 1, 1), slot('akhir', 'kata', 1, 1, 2, geser_W=0.01, hujung=dict(peranan='hati', jarak_unit=0.05, naik_unit=0.15))],
  {'kata>kata': {'dasar': round(0.216 / UF, 3)}, 'kata>garis': {'dasar': round(-0.014 / UF + gh, 3)},
   'garis>kata': {'dasar': round(0.216 / UF + 0.014 / UF - gh, 3)}},
  ['Ayat: 1-2 baris pembuka.', 'Tekan: SATU perkataan yang ditekan (bergaris).', 'Akhir: 1-2 perkataan + hati.'],
  kanvas(latar='#F2EEE7', dakwat='#3A3A3D', cy=0.5, hl=0.88), 'tengah')
D += [dict(id='F1', resipi='CT-F', teks=dict(ayat=['Wash'], tekan='away', garis=[''], akhir='the day')),
      dict(id='F2', resipi='CT-F', teks=dict(ayat=['Sweet'], tekan='dreams', garis=[''], akhir='my love'))]

if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 else None
    hasil = {}
    for d in D:
        r = G[d['resipi']]
        if only and r['id'] not in only and d['id'] not in only: continue
        json.dump(r, open(O + f"gaya/{r['id']}.json", 'w'), indent=1, ensure_ascii=False)
        json.dump(d, open(O + f"contoh/{d['id']}.json", 'w'), indent=1, ensure_ascii=False)
        try:
            resipi.sahkan(r)
            for n in r['nisbah_wajib']:  # semua nisbah mesti lulus (skala kecil)
                W, H, _ = resipi.NISBAH[n]; resipi.render(r, d, W // 8, H // 8, n)
            im, rk = resipi.render(r, d, 4800, 7200, '2:3')
            im.save(O + f"poster/{d['id']}.png", dpi=(300, 300)); im.resize((800, 1200), Image.LANCZOS).save(O + f"poster/{d['id']}_kecil.png")
            sem = resipi.semak(r, d, {'2:3': rk})
            hasil[d['id']] = dict(resipi=r['id'], nama=r['nama'], blok=rk['blok'], semak=sem)
            print(d['id'], 'OK', rk['blok'], {a: b['dikecilkan'] for a, b in rk['font'].items()}, sem)
        except Exception as e:
            print(d['id'], 'GAGAL', type(e).__name__, e)
    f = O + 'poster/ringkasan.json'; old = json.load(open(f)) if os.path.exists(f) else {}
    old.update(hasil); json.dump(old, open(f, 'w'), indent=1, ensure_ascii=False)
