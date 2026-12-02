"""SK09 Decode (Standard Lettering v1.2, langkah 1: decode gambar upload). Versi 1.8, 2 Dis 2026.
v1.8 (2 Dis 2026, gabung cawangan, keputusan pengguna): dua v1.7 selari digabung (v1.7a laughing-einstein + v1.7b gracious-darwin).
v1.7a (1 Dis 2026, ditemui pengguna pada IMG_5846: teks lencana bulat dibaca salah): garis_kata cara "bulatan" (pusat huruf
      dipadankan pada bulatan, RANSAC); huruf yang diputar ikut bulatan = putar (tilt), bukan condong.
v1.7b (1 Dis 2026, semakan pengguna IMG_5775): 'lebar_setiap_huruf' kini lebar kata / bilangan huruf / tinggi huruf garis
      (cara huruf, bukan kata dalam label: lebar label lebih besar daripada hurufnya); dahulu dibahagi tinggi kotak kata, yang membesar bila kata naik atau melengkung (SUCCESS 0.38 -> 0.52).
      Nilai lama disimpan sebagai 'lebar_setiap_huruf_kotak'. Kata skrip (cara unjuran) tidak berubah. Tirus TIDAK diubah:
      cara baharu (tinggi kotak setiap huruf) dicuba dan gagal ujian jawapan diketahui (lengkung + ricih memberi tirus
      palsu -11 hingga -17%); cara lama lulus 288 / 288.
v1.6 (30 Nov 2026, ditemui pengguna pada IMG_5775: 'SUCCESS' melengkung, decode tidak mengukurnya): GARIS SETIAP KATA.
      Dahulu hanya ada satu sudut untuk seluruh blok. Kini setiap kata ada kumpulan 'garis' (garis_kata.py): sudut garis
      dasar, lengkung (% tinggi huruf), tirus (huruf mengecil / membesar ke kanan), ricih lawan putar bagi kata itu,
      kata dalam label, dan keyakinan (tinggi / sederhana / rendah). Ukuran dibuat pada topeng LEMBUT yang dibesarkan
      (tepi tidak bertangga) dan, bila gambar berwarna, hanya pada warna utama kata itu (dakwat kata jiran dibuang).
      Arah strok ('condong_asal_darjah') kini cara unjuran lajur: ukuran lama tertarik ke 0 pada putaran kecil.
      BORANG MATA: setiap kata dalam mata/<nama>.json boleh membawa "mata": {arah, garis_dasar, condong, saiz, bekas};
      rekod mendapat kumpulan 'semakan' (padan / CANGGAH bagi setiap medan). Gambar semakan baharu melukis garis yang
      diukur di atas gambar upload. Diuji: uji_garis.py (jawapan diketahui) dan 11 gambar upload.
v1.5 (30 Nov 2026, ditemui pengguna pada IMG_5775): 'jenis_condong' kini memakai medan baharu setiap kata,
      'condong_asal_darjah' = condong strok diukur terus pada topeng GAMBAR ASAL (tidak diputar). Dahulu ia dikira
      sebagai (condong selepas topeng diputar NEAREST) - sudut; pada gambar kecil putaran NEAREST menghasilkan tepi
      bertangga yang menarik arah tepi ke 0 darjah (END diputar 7.4 darjah terbaca 3.5), jadi strok tegak dalam bingkai
      asal dikira -4.9 darjah dan rujukan RICIH tersilap ditanda PUTAR. 'condong_huruf_darjah' (untuk frasa) tidak diubah.
      Keputusan ricih kini memakai MEDIAN condong asal kata bukan skrip (dahulu: mana-mana satu kata hampir tegak), supaya
      satu kata kecil yang tersalah ukur tidak menukar design italik (IMG_5761) menjadi ricih. Bagi ricih, bentuk blok
      diukur selepas ricih dibuang (dahulu selepas diputar: blok segi empat yang diricih terbaca "bujur / membulat").
      Diuji pada 11 gambar upload yang ada gambarnya: hanya IMG_5775 berubah (putar -> ricih, disahkan dengan mata:
      strok tegak E, N, D pada END tegak, garis dasar naik); ricih sedia ada (5776, 5819, 5845) kekal; frasa tidak berubah.
v1.1: design LETTERING (huruf bertaut, baris bertindih, ekor huruf merentas baris). Ujian pada 12 gambar lettering:
      pecahan baris betul hanya pada sebahagian, dan gagal pada 3 (seluruh blok jadi satu baris). Jadi ditambah:
      (1) kumpulan 'seluruh' = ciri huruf diukur pada SELURUH blok, tidak bergantung pada pecahan baris;
      (2) 'jenis_susunan' = "baris lurus" atau "lettering bertaut"; bila bertaut, medan 'baris' hanya anggaran;
      (3) hiasan warna lain mesti kecil (dahulu perkataan warna kedua tersilap dikira hiasan).
v1.4 (29 Nov 2026, ditemui pengguna pada IMG_5845): 'jenis_condong' membezakan PUTAR (tilt: seluruh blok diputar,
      strok tegak ikut condong) daripada RICIH (skew: garis dasar naik tetapi strok tegak kekal tegak). Dahulu kedua-duanya
      dibaca sebagai putar. Ukuran: condong strok dalam bingkai asal = condong strok selepas diluruskan - sudut garis dasar.
v1.3: indeks tebal setiap kata diukur selepas bintik tekstur ditutup (dahulu huruf pekat bertekstur, cth. IMG_5776,
      terbaca "ringan").
v1.2: kumpulan 'kata'. Claude menanda kotak setiap kata dengan mata (mata/<nama>.json, medan "kata": teks,
      kotak [x0, y0, x1, y1] dalam % gambar, peranan); skrip mengukur ciri huruf DI DALAM kotak itu. Untuk
      lettering bertaut, di mana skrip tidak boleh mengasingkan kata sendiri. Kotak boleh bertindih; bahagian
      kata jiran yang kecil dibuang, tetapi ukuran kata yang bertaut rapat tetap anggaran.

Tugas: baca SATU gambar dan tulis SATU rekod decode (JSON) dengan lima kumpulan: susunan, baris (huruf), elemen,
       warna, tekstur. Rekod ini disimpan SEBELUM prompt ditulis; Kad Gaya diisi daripada rekod, bukan ditaip tangan.
Dipakai dua cara:
  1. Langkah 1: decode GAMBAR UPLOAD (rujukan)           -> decode/<nama>.json
  2. Langkah 5 (QC bahagian B): decode IMEJ JANA yang sama cara, kemudian SK10 membanding dua rekod itu.
Setiap medan bertanda sumbernya: semua medan di sini = "diukur skrip"; medan "mata" = diisi Claude dengan mata
(decode/mata/<nama>.json: nama gaya, kelas huruf, teks, hiasan) kerana skrip tidak boleh menamakan font.
Diuji pada: 4 gambar upload saiz penuh (IMG_5796, IMG_5797, IMG_5804, IMG_5810). Satu ujian sahaja: bukti lemah.
Had: latar mesti hampir satu warna. Baris yang bertindih rapat boleh tergabung (lihat 'amaran'). Kelas huruf
     (sans / serif / skrip) ialah anggaran daripada bentuk; nama font TIDAK boleh dikenal pasti oleh skrip ini.
     Gambar bawah 600 piksel lebar ditanda 'ukuran kasar'.

Guna: python3 SK09_decode.py <gambar> [...] [--keluar DIR] [--semak] [--teks "ayat pada gambar"]
      --keluar DIR  folder rekod (lalai: ../decode);  --semak = simpan gambar semakan (kotak baris dan elemen)
      --teks        ayat pada gambar (untuk imej jana); gambar upload: diambil daripada mata/<nama>.json
      --kad K24t    imej jana: ayat dan peranan setiap baris daripada kad.AYAT (kumpulan 'kata' diisi sendiri)
"""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SK05_ukur import _skor  # noqa: E402
import garis_kata as G  # noqa: E402

VERSI = "SK09 v1.8"
HERE = Path(__file__).resolve().parent
KELUAR = HERE.parent / "decode"


def muat(path):
    return np.array(Image.open(path).convert("RGB"))


def lab(rgb):
    """CIELAB sebenar (L 0-100) supaya jarak warna = Delta E."""
    return cv2.cvtColor(rgb.astype(np.float32) / 255.0, cv2.COLOR_RGB2LAB)


def hexa(v):
    return "#%02x%02x%02x" % tuple(int(round(x)) for x in v)


def tepi_piksel(a):
    h, w = a.shape[:2]
    t = max(2, int(min(h, w) * 0.03))
    return np.concatenate([a[:t].reshape(-1, 3), a[-t:].reshape(-1, 3), a[:, :t].reshape(-1, 3),
                           a[:, -t:].reshape(-1, 3)])


def topeng(L, bg):
    """Dakwat = piksel yang jauh daripada warna latar (Delta E). Ambang dicari sendiri (Otsu), dihadkan 18-45."""
    d = np.sqrt(((L - bg) ** 2).sum(axis=2))
    d8 = np.clip(d * 2, 0, 255).astype(np.uint8)
    otsu, _ = cv2.threshold(d8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    amb = float(np.clip(otsu / 2 * 0.6, 18, 45))
    m = (d > amb).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(m, 8)
    simpan = np.zeros(n, bool)
    simpan[1:] = st[1:, cv2.CC_STAT_AREA] >= 0.00005 * m.size      # buang butir latar yang sangat kecil
    return simpan[lb].astype(np.uint8), d, round(amb, 1)


def palet(rgb, L, k=6):
    """Warna utama gambar: k-means dalam Lab, kelompok yang hampir sama (Delta E < 12) digabung."""
    s = 220 / max(rgb.shape[:2])
    kecil = cv2.resize(L, None, fx=s, fy=s, interpolation=cv2.INTER_AREA).reshape(-1, 3).astype(np.float32)
    cv2.setRNGSeed(7)
    _, lbl, pusat = cv2.kmeans(kecil, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5), 4,
                               cv2.KMEANS_PP_CENTERS)
    kira = np.bincount(lbl.ravel(), minlength=k).astype(float)
    kump = [dict(lab=pusat[i], n=kira[i]) for i in np.argsort(-kira) if kira[i] > 0]
    gab = []
    for c in kump:
        for g in gab:
            if np.linalg.norm(g["lab"] - c["lab"]) < 12:
                g["lab"] = (g["lab"] * g["n"] + c["lab"] * c["n"]) / (g["n"] + c["n"])
                g["n"] += c["n"]
                break
        else:
            gab.append(dict(lab=c["lab"].copy(), n=c["n"]))
    gab = [g for g in gab if g["n"] / kira.sum() >= 0.004]
    pusat = np.array([g["lab"] for g in gab], np.float32)
    peta = np.argmin(((L[:, :, None, :] - pusat[None, None]) ** 2).sum(axis=3), axis=2)
    return pusat, peta


def lab_ke_rgb(v):
    return cv2.cvtColor(np.float32([[v]]), cv2.COLOR_LAB2RGB)[0, 0] * 255


def condong(blok, julat=30):
    """Sudut garis dasar baris (darjah, positif = naik ke kanan). Kaedah SK05, julat diluaskan ke +-30."""
    s = 400 / blok.shape[1]
    m = cv2.resize(blok * 255, None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32)
    pad = int(max(m.shape) * 0.2)
    m = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    a0 = max(np.arange(-julat, julat + 0.01, 1.0), key=lambda a: _skor(m, a))
    a1 = max(np.arange(a0 - 1, a0 + 1.01, 0.2), key=lambda a: _skor(m, a))
    return round(-float(a1), 1)


def putar(a, sudut, nearest=False):
    h, w = a.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -sudut, 1)
    return cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_NEAREST if nearest else cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def isi_lubang(m):
    """Isi lubang dalam setiap bentuk (kaunter huruf, teks tembus dalam kotak)."""
    h, w = m.shape
    f = cv2.copyMakeBorder((1 - m).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
    cv2.floodFill(f, None, (0, 0), 2)
    return (f[1:-1, 1:-1] != 2).astype(np.uint8)


def jalur(m, peta_d):
    """Pecah blok kepada jalur baris: (1) lembah unjuran baris, (2) pertukaran warna dakwat utama."""
    H = m.shape[0]
    p = isi_lubang(m).sum(axis=1).astype(float)
    k = max(3, int(H * 0.006)) | 1
    ps = np.convolve(p, np.ones(k) / k, mode="same")
    ada = ps > 0.06 * ps.max()
    seg, mula = [], None
    for y, v in enumerate(list(ada) + [False]):
        if v and mula is None:
            mula = y
        elif not v and mula is not None:
            seg.append([mula, y])
            mula = None

    def belah(a, b, dalam=0):
        if dalam > 6 or b - a < 0.06 * H:
            return [[a, b]]
        q = ps[a:b]
        pin = max(2, int((b - a) * 0.18))
        best, by = None, None
        for y in range(pin, len(q) - pin):
            kiri, kanan = q[:y].max(), q[y:].max()
            nis = q[y] / max(1e-6, min(kiri, kanan))
            if nis < 0.42 and (best is None or nis < best):
                best, by = nis, y
        if by is None:
            return [[a, b]]
        return belah(a, a + by, dalam + 1) + belah(a + by, b, dalam + 1)

    seg = [s for a, b in seg for s in belah(a, b)]
    # pertukaran warna: label dakwat paling banyak pada setiap baris piksel
    keluar = []
    for a, b in seg:
        dom = []
        for y in range(a, b):
            v = peta_d[y][m[y] > 0]
            dom.append(np.bincount(v).argmax() if len(v) else -1)
        dom = np.array(dom)
        minr = max(3, int(0.03 * H))
        potong, y0 = [], 0
        for y in range(1, len(dom) + 1):
            if y == len(dom) or dom[y] != dom[y0]:
                potong.append([y0, y, dom[y0]])
                y0 = y
        besar = [r for r in potong if r[1] - r[0] >= minr]
        if len(besar) >= 2:
            sempadan = [a] + [a + (besar[i][1] + besar[i + 1][0]) // 2 for i in range(len(besar) - 1)
                              if besar[i][2] != besar[i + 1][2]] + [b]
            keluar += [[sempadan[i], sempadan[i + 1]] for i in range(len(sempadan) - 1)]
        else:
            keluar.append([a, b])
    return keluar


def condong_huruf(t):
    """Condong italik huruf dalam satu baris (darjah, positif = huruf rebah ke kanan): ricih yang menjadikan
    unjuran lajur paling tajam."""
    h, w = t.shape
    s = min(1.0, 160 / max(1, h))
    m = cv2.resize(t * 255, None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32)
    h, w = m.shape
    m = cv2.copyMakeBorder(m, 0, 0, 2 * h, 2 * h, cv2.BORDER_CONSTANT, value=0)

    def skor(a):
        k = np.tan(np.radians(a))
        M = np.float32([[1, k, -k * h / 2], [0, 1, 0]])
        c = cv2.warpAffine(m, M, (m.shape[1], h)).sum(axis=0)
        return float((c ** 2).sum())

    a0 = max(np.arange(-45, 45.01, 2.5), key=skor)
    a1 = max(np.arange(a0 - 2.5, a0 + 2.51, 0.5), key=skor)
    return round(float(a1), 1)


def ukur_baris(t, blok_w, blok_h, x_blok):
    """Ciri huruf satu baris daripada topeng teks 't' (1 = huruf). Semua nisbah dibanding tinggi baris."""
    ys, xs = np.nonzero(t)
    if len(xs) < 20:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    c = np.ascontiguousarray(t[y0:y1, x0:x1])
    hh, ww = c.shape
    n, lb, st, _ = cv2.connectedComponentsWithStats(c, 8)
    besar = [i for i in range(1, n) if st[i, cv2.CC_STAT_HEIGHT] >= 0.45 * hh]
    dt = cv2.distanceTransform(c, cv2.DIST_L2, 5)
    rabung = dt[(dt >= cv2.dilate(dt, np.ones((3, 3), np.uint8)) - 1e-6) & (dt >= 1.0)]
    tebal = float(2 * np.median(rabung)) if len(rabung) else 0.0
    kontras = float(np.percentile(rabung, 90) / max(1e-6, np.percentile(rabung, 25))) if len(rabung) else 0.0
    kb = max(3, int(hh * 0.03)) | 1
    licin = (cv2.medianBlur(c * 255, kb) > 127).astype(np.uint8)
    per = lambda a: sum(cv2.arcLength(k, True) for k in cv2.findContours(a, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0])
    kasar = per(c) / max(1.0, per(licin)) - 1
    tutup = cv2.morphologyEx(c, cv2.MORPH_CLOSE, np.ones((kb, kb), np.uint8))
    pecah = 1 - c.sum() / max(1, tutup.sum())
    jangka = ww / (0.62 * hh)                                    # anggaran bilangan huruf jika tidak bersambung
    sambung = len(besar) < 0.5 * jangka and ww > 1.5 * hh
    tinggi = np.array([st[i, cv2.CC_STAT_HEIGHT] for i in besar], float)
    seragam = float(tinggi.std() / tinggi.mean()) if len(tinggi) >= 2 else None
    nl = float(np.median([st[i, cv2.CC_STAT_WIDTH] / st[i, cv2.CC_STAT_HEIGHT] for i in besar])) \
        if besar and not sambung else None
    slant = condong_huruf(c)
    tp = tebal / hh * 100
    if sambung or (abs(slant) >= 8 and ((seragam or 0) > 0.12 or len(besar) < 0.75 * jangka)):
        kelas = "skrip / tulisan sambung"
    elif abs(slant) >= 8:
        kelas = "blok condong (italik)"
    elif tp >= 15:
        kelas = "blok pekat"
    elif tp >= 8:
        kelas = "blok sederhana"
    else:
        kelas = "nipis"
    return dict(
        kotak_blok_pct=[round((x0 - x_blok) / blok_w * 100, 1), round((x1 - x_blok) / blok_w * 100, 1)],
        tinggi_px=int(hh), lebar_px=int(ww), ukuran_kasar=bool(hh < 40),
        lebar_pct=round(ww / blok_w * 100, 1),
        tebal_strok_pct=round(tp, 1), kontras_strok=round(kontras, 2), isian_pct=round(c.mean() * 100, 1),
        condong_huruf_darjah=slant, komponen=int(n - 1), komponen_besar=len(besar), bersambung=bool(sambung),
        nisbah_lebar_huruf=None if nl is None else round(nl, 2),
        beza_tinggi_huruf=None if seragam is None else round(seragam, 3),
        huruf=("tidak pasti" if seragam is None else "HURUF BESAR (tinggi seragam)" if seragam < 0.09
               else "huruf campur (tinggi tidak seragam)"),
        tepi_kasar_pct=round(kasar * 100, 1), pecah_pct=round(pecah * 100, 1), kelas_anggaran=kelas)


def condong_strok(c):
    """Condong huruf daripada arah tepi strok (darjah, positif = rebah ke kanan). Tidak perlu pecahan baris:
    histogram arah kecerunan, puncak dalam julat +-45 darjah daripada tegak."""
    s = min(1.0, 500 / max(c.shape))
    m = cv2.GaussianBlur(cv2.resize(c * 255, None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32),
                         (0, 0), 1.5)
    gx, gy = cv2.Sobel(m, cv2.CV_32F, 1, 0), cv2.Sobel(m, cv2.CV_32F, 0, 1)
    mag = np.hypot(gx, gy)
    a = np.degrees(np.arctan2(gy, gx))
    a = (a + 90) % 180 - 90                      # arah normal tepi, -90..90; 0 = strok tegak
    ok = (mag > 0.25 * mag.max()) & (np.abs(a) <= 45)
    if ok.sum() < 50:
        return 0.0
    h, e = np.histogram(a[ok], bins=90, range=(-45, 45), weights=mag[ok])
    h = np.convolve(h, np.ones(5) / 5, mode="same")
    return round(float((e[h.argmax()] + e[h.argmax() + 1]) / 2), 1)


def ukur_seluruh(mr, n_huruf=None):
    """Ciri huruf pada SELURUH blok (tidak perlu pecahan baris): untuk lettering yang hurufnya bertaut."""
    ys, xs = np.nonzero(mr)
    c = np.ascontiguousarray(mr[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    hh, ww = c.shape
    dakwat = float(c.sum())
    n, lb, st, _ = cv2.connectedComponentsWithStats(c, 8)
    luas = st[1:, cv2.CC_STAT_AREA].astype(float)
    kt = max(3, int(hh * 0.005)) | 1                   # tutup bintik tekstur dalam huruf sebelum ukur strok
    dt = cv2.distanceTransform(cv2.morphologyEx(c, cv2.MORPH_CLOSE, np.ones((kt, kt), np.uint8)), cv2.DIST_L2, 5)
    rabung = dt[(dt >= cv2.dilate(dt, np.ones((3, 3), np.uint8)) - 1e-6) & (dt >= 1.0)]
    tebal = float(2 * np.percentile(rabung, 75)) if len(rabung) else 0.0      # strok utama (tidak ditarik oleh ekor nipis)
    kontras = float(np.percentile(rabung, 90) / max(1e-6, np.percentile(rabung, 20))) if len(rabung) else 0.0
    nipis = float((2 * rabung < 0.4 * tebal).mean() * 100) if len(rabung) else 0.0
    kon, hier = cv2.findContours(c, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    luar = [k for k, h in zip(kon, hier[0]) if h[3] < 0]
    gelung = sum(1 for k, h in zip(kon, hier[0]) if h[3] >= 0 and cv2.contourArea(k) >= max(12.0, 0.15 * tebal * tebal))
    hull = cv2.convexHull(np.vstack(luar))
    lh = float(cv2.contourArea(hull))
    nb = lh / float(ww * hh)
    kb = max(3, int(tebal * 0.25)) | 1
    licin = (cv2.medianBlur(c * 255, kb) > 127).astype(np.uint8)
    per = lambda a: sum(cv2.arcLength(k, True) for k in cv2.findContours(a, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0])
    kasar = per(c) / max(1.0, per(licin)) - 1
    kecil = int((luas < 0.6 * tebal * tebal).sum())                     # bintik, percikan, titik huruf
    r = dict(
        tebal_strok_px=round(tebal, 1), kontras_strok=round(kontras, 2), strok_nipis_pct=round(nipis, 1),
        condong_huruf_darjah=condong_strok(c), komponen=int(n - 1), komponen_kecil=kecil,
        kongsi_komponen_terbesar=round(float(luas.max() / dakwat), 2), gelung=int(gelung),
        bentuk_blok=("segi empat" if nb > 0.86 else "bujur / membulat" if nb > 0.7 else "tidak sekata"),
        hull_per_kotak=round(nb, 2), kepadatan_blok_pct=round(dakwat / lh * 100, 1),
        tepi_kasar_pct=round(kasar * 100, 1), bil_huruf=n_huruf)
    if n_huruf:
        # indeks tebal: tebal strok berbanding saiz purata satu huruf; bebas daripada bilangan baris dan panjang ayat
        r["indeks_tebal"] = round(tebal / float(np.sqrt(dakwat / n_huruf)), 3)
        r["gelung_setiap_huruf"] = round(gelung / n_huruf, 2)
    return r


KATA_BEKAS = ("label", "kotak", "reben", "sepanduk", "banner")


def _pejal(mask):
    """Bentuk terbesar selepas lubang diisi, dan betapa pejal / cembung ia (0..1)."""
    penuh = isi_lubang(mask)
    n_, lb_, st_, _ = cv2.connectedComponentsWithStats(penuh, 8)
    if n_ < 2:
        return penuh, 0.0, 0.0
    besar = 1 + int(np.argmax(st_[1:, cv2.CC_STAT_AREA]))
    bentuk = (lb_ == besar).astype(np.uint8)
    kon = cv2.findContours(bentuk, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    hull = float(cv2.contourArea(cv2.convexHull(np.vstack(kon)))) if kon else 0.0
    return bentuk, float(bentuk.sum()) / max(1.0, hull), float(bentuk.sum()) / max(1.0, float(penuh.sum()))


def _garis_kata(m, pilih, lembut, peta, ibg, pusat, kelas_mata, kongsi, teks=None):
    """v1.6: garis satu kata dalam bingkai gambar asal. pilih = topeng pilihan kata (sudah dikembangkan).
    Kata dalam label pejal: HURUF yang diukur (lubang label, atau dakwat warna lain di dalam label); tepi label
    dilapor berasingan (tepi label berus tidak sekata dan bukan garis dasar huruf).
    Pulang (garis untuk rekod, bahan lukisan, arah strok) atau (None, None, None)."""
    sel = (pilih > 0) & (m > 0)
    if sel.sum() < 30:
        return None, None, None
    h, w = m.shape
    ys, xs = np.nonzero(sel)
    y0, y1, x0, x1 = max(0, ys.min() - 2), min(h, ys.max() + 3), max(0, xs.min() - 2), min(w, xs.max() + 3)
    lem_penuh = lembut if lembut is not None else m.astype(np.float32)
    potong = lambda topeng: (lem_penuh * cv2.dilate(topeng.astype(np.uint8), np.ones((3, 3), np.uint8)))[y0:y1, x0:x1]
    mu, f = G.sedia(potong(sel))
    if mu.sum() < 30:
        return None, None, None
    naik = lambda a: cv2.resize(a.astype(np.uint8), (mu.shape[1], mu.shape[0]), interpolation=cv2.INTER_NEAREST)
    # warna utama kata + rona yang hampir (Delta E < 22)
    sel_w = None
    if peta is not None:
        idx = peta[sel]
        idx = idx[idx != ibg]
        if len(idx):
            dom = int(np.bincount(idx, minlength=len(pusat)).argmax())
            serupa = [i for i in range(len(pusat)) if np.linalg.norm(pusat[i] - pusat[dom]) < 22 and i != ibg]
            s2 = sel & np.isin(peta, serupa)
            if 0.2 * sel.sum() <= s2.sum() < 0.97 * sel.sum():
                sel_w = cv2.morphologyEx(s2.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
    # ---- kata dalam label pejal?
    bentuk, pejal, kongsi_bentuk = _pejal(mu)
    bekas, huruf, tapis, cara_bekas = False, mu, False, None
    if pejal > 0.80 and kongsi_bentuk > 0.8:
        lubang = (bentuk > 0) & (mu == 0)
        nis_l = float(lubang.sum()) / max(1.0, float(bentuk.sum()))
        if 0.06 < nis_l < 0.65:                               # huruf = lubang (warna latar) dalam label
            bekas, huruf, cara_bekas = True, lubang.astype(np.uint8), "huruf tembus"
        elif sel_w is not None:                               # huruf = dakwat warna lain di atas label
            a_ = naik(sel_w[y0:y1, x0:x1]) & mu
            b_ = mu & (1 - a_)
            tepi = bentuk - cv2.erode(bentuk, np.ones((5, 5), np.uint8))
            dalam = a_ if (a_ * tepi).sum() < (b_ * tepi).sum() else b_      # warna yang TIDAK di tepi = huruf
            nis = float(dalam.sum()) / max(1.0, float(bentuk.sum()))
            if 0.06 < nis < 0.65:
                bekas, huruf, cara_bekas = True, dalam.astype(np.uint8), "huruf warna lain"
    if not bekas and sel_w is not None and sel_w.sum() >= 0.55 * sel.sum():
        # bukan label: buang dakwat warna lain (kata jiran, bayang) supaya huruf kata ini terasing
        mu2, f2 = G.sedia(potong(sel_w))
        if mu2.sum() >= 30:
            mu, f, huruf, tapis = mu2, f2, mu2, True
    n_huruf = sum(ch.isalnum() for ch in teks) if teks else None
    g = G.ukur(huruf, bekas=False, faktor=f, n_huruf=n_huruf, skrip="skrip" in (kelas_mata or "").lower())
    asal = G.condong_unjur(huruf)
    tepi_label = G.ukur(bentuk, bekas=True, faktor=f) if bekas else None
    if not g or g.get("garis_dasar") == "tidak diukur":
        r = dict(cara=(g or {}).get("cara", "tiada"), garis_dasar="tidak diukur", keyakinan="tiada",
                 sebab=(g or {}).get("sebab", "terlalu sedikit dakwat"), bekas_skrip=bool(bekas))
        if g and "sudut_kasar_darjah" in g:
            r["sudut_kasar_darjah"] = g["sudut_kasar_darjah"]
        return r, None, asal
    ke_asal = lambda pts: [[round(float(x) / f + x0, 1), round(float(y) / f + y0, 1)] for x, y in pts]
    lukis = dict(titik=ke_asal(g.get("_titik_bawah", []) + g.get("_titik_atas", [])))
    for nama, kunci in (("dasar", "_dasar"), ("atas", "_atas")):
        gg = g.get(kunci)
        if gg:
            xl = np.linspace(gg["julat_x"][0], gg["julat_x"][1], 24)
            lukis[nama] = ke_asal(zip(xl, np.polyval(gg["p2"], xl)))
    if g.get("_garis_lukis"):
        lukis["dasar"] = ke_asal(g["_garis_lukis"])
    garis = {k: v for k, v in g.items() if not k.startswith("_")}
    garis["tinggi_huruf_px"] = round(g["tinggi_huruf_px"] / f, 1)
    garis.update(bekas_skrip=bool(bekas), tapis_warna=tapis, pembesaran=f,
                 jenis_condong=("putar (tilt)" if g.get("ikut_bulatan") else G.jenis_condong(g.get("sudut_dasar_darjah"), asal)))
    if bekas:
        garis["bekas_cara"] = cara_bekas
        if tepi_label and tepi_label.get("garis_dasar") != "tidak diukur":
            garis["tepi_label"] = dict(sudut_bawah=tepi_label.get("sudut_dasar_darjah"), sudut_atas=tepi_label.get("sudut_atas_darjah"),
                                       lengkung_bawah_pct=tepi_label.get("lengkung_dasar_pct"),
                                       lengkung_atas_pct=tepi_label.get("lengkung_atas_pct"))
    if kongsi > 25 and not tapis and not bekas and garis["keyakinan"] not in ("rendah", "tiada"):
        garis["keyakinan"] = "sederhana" if garis["keyakinan"] == "tinggi" else "rendah"
        garis["sebab"] = (garis.get("sebab") + "; " if garis.get("sebab") else "") + \
            "kata bertindih dengan baris lain (%d%% dakwat dikongsi)" % kongsi
    lukis["pusat"] = [round((x0 + x1) / 2.0, 1), round((y0 + y1) / 2.0, 1)]
    lukis["tinggi"] = float(y1 - y0)
    return garis, lukis, asal


def ukur_kata(m, kata, sudut, blok_h, lembut=None, peta=None, ibg=None, pusat=None):
    """Ukur ciri huruf dalam setiap kotak kata yang ditanda dengan mata. m = topeng dakwat gambar asal."""
    h, w = m.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -sudut, 1)
    mr = cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_NEAREST)
    Mi = cv2.invertAffineTransform(M)                    # v1.5: bentuk terpilih dibawa balik ke bingkai asal
    n, lb, st, _ = cv2.connectedComponentsWithStats(mr, 8)
    keluar = []
    for k in kata:
        x0, y0, x1, y1 = [v / 100 for v in k["kotak"]]
        bucu = np.float32([[x0 * w, y0 * h], [x1 * w, y0 * h], [x1 * w, y1 * h], [x0 * w, y1 * h]])
        pb = cv2.transform(bucu[None], M)[0]                       # kotak dalam bingkai yang sudah diluruskan
        a0, b0 = np.clip(pb.min(axis=0), 0, [w - 1, h - 1]).astype(int)
        a1, b1 = np.clip(pb.max(axis=0), 1, [w, h]).astype(int)
        poli = np.zeros((h, w), np.uint8)
        cv2.fillConvexPoly(poli, pb.astype(np.int32), 1)
        dalam = (mr > 0) & (poli > 0)
        jum = max(1, int(dalam.sum()))
        t = np.zeros((h, w), np.uint8)
        separa = 0
        for i in np.unique(lb[dalam]):
            if i == 0:
                continue
            bah = dalam & (lb == i)
            # simpan bentuk yang kebanyakannya di dalam kotak, atau yang menjadi sebahagian besar dakwat kotak
            if bah.sum() >= 0.5 * st[i, cv2.CC_STAT_AREA] or bah.sum() >= 0.15 * jum:
                t[bah] = 1
                if bah.sum() < 0.8 * st[i, cv2.CC_STAT_AREA]:      # bentuk yang berkongsi dengan kata / baris lain
                    separa += int(bah.sum())
        c = t[b0:b1, a0:a1]
        u = ukur_baris(c, 1, 1, 0) if c.sum() >= 20 else None
        r = dict(teks=k["teks"], peranan=k.get("peranan"), kelas_mata=k.get("kelas"), kotak=k["kotak"])
        if k.get("auto_baris"):
            r["auto_baris"] = True                      # kotak daripada pecahan baris skrip, bukan ditanda mata
        if k.get("mata"):
            r["borang_mata"] = k["mata"]
        if k.get("putusan"):
            r["putusan"] = k["putusan"]
        if u:
            ys, xs = np.nonzero(c)
            cc = np.ascontiguousarray(c[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
            pilih = cv2.dilate(cv2.warpAffine(t, Mi, (w, h), flags=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8))
            ya, xa = np.nonzero(pilih)
            ca = np.ascontiguousarray((m * pilih)[ya.min():ya.max() + 1, xa.min():xa.max() + 1])
            garis, lukis, asal = _garis_kata(m, pilih, lembut, peta, ibg, pusat, k.get("kelas"),
                                             round(100.0 * separa / max(1, int(t.sum()))), k.get("teks"))
            # v1.6: arah strok cara unjuran lajur (ukuran v1.5, arah kecerunan tepi, tertarik ke 0 pada putaran kecil)
            condong_asal = asal if asal is not None else condong_strok(ca)
            nh = sum(ch.isalnum() for ch in k["teks"]) or 1
            kt = max(3, int(cc.shape[0] * 0.03)) | 1          # v1.3: tutup bintik tekstur dahulu (dakwat grunge)
            dtk = cv2.distanceTransform(cv2.morphologyEx(cc, cv2.MORPH_CLOSE, np.ones((kt, kt), np.uint8)), cv2.DIST_L2, 5)
            rb = dtk[(dtk >= cv2.dilate(dtk, np.ones((3, 3), np.uint8)) - 1e-6) & (dtk >= 1.0)]
            tebal = float(2 * np.percentile(rb, 75)) if len(rb) else 0.0
            r.update(tinggi_pct=round(u["tinggi_px"] / blok_h * 100, 1), tinggi_px=u["tinggi_px"],
                     lebar_px=u["lebar_px"], indeks_tebal=round(tebal / float(np.sqrt(cc.sum() / nh)), 3),
                     tebal_strok_pct=round(tebal / u["tinggi_px"] * 100, 1), kontras_strok=u["kontras_strok"],
                     condong_huruf_darjah=condong_strok(cc), condong_asal_darjah=condong_asal, bersambung=u["bersambung"],
                     lebar_setiap_huruf=round(u["lebar_px"] / nh / u["tinggi_px"], 2),
                     tepi_kasar_pct=u["tepi_kasar_pct"], ukuran_kasar=u["ukuran_kasar"])
            if garis:
                r["garis"] = garis
                # v1.7 (1 Dis 2026): lebar setiap huruf dibahagi TINGGI HURUF garis (cara huruf), bukan tinggi kotak kata.
                # Kotak kata yang naik / melengkung lebih tinggi daripada hurufnya (IMG_5775 SUCCESS: kotak 62 px, huruf
                # 45.5 px), jadi nilai lama terlalu kecil bagi kata condong dan tidak boleh dibanding dengan imej jana.
                if garis.get("cara") == "huruf" and garis.get("tinggi_huruf_px") and not garis.get("bekas_skrip"):
                    r["lebar_setiap_huruf_kotak"] = r["lebar_setiap_huruf"]
                    r["lebar_setiap_huruf"] = round(u["lebar_px"] / nh / garis["tinggi_huruf_px"], 2)
            if lukis:
                r["_lukis"] = lukis
        keluar.append(r)
    return keluar


def spec_kad(kod):
    """'K24t' -> (ayat penuh, [(teks baris, peranan), ...]) daripada kad.AYAT: Spesifikasi Teks imej jana."""
    sys.path.insert(0, str(HERE.parent))
    import kad
    a = kad.AYAT[kod[-1]]
    return a["ayat"], [(t, r) for t, r in a["baris"]]


def decode(path, semak=None, teks=None, kata=None, spec=None):
    """spec = [(teks baris, peranan)] untuk IMEJ JANA: jika bilangan baris yang dikesan sama dengan Spesifikasi
    Teks, setiap baris dijadikan satu 'kata' dengan peranannya (tiada kotak mata diperlukan)."""
    rgb = muat(path)
    h, w = rgb.shape[:2]
    L = lab(rgb)
    bg = np.median(tepi_piksel(L), axis=0)
    m, d, amb = topeng(L, bg)
    amaran = []
    if w < 600:
        amaran.append("gambar kecil (lebar %d px): ukuran kasar; upload semula saiz penuh" % w)
    if m.sum() == 0:
        return dict(versi=VERSI, fail=Path(path).name, kosong=True)
    pusat, peta = palet(rgb, L)
    ibg = int(np.argmin(((pusat - bg) ** 2).sum(axis=1)))

    # ---- susunan
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    sudut = condong(m)
    mr = putar(m, sudut, True)
    pr = putar((peta + 1).astype(np.uint8), sudut, True).astype(int) - 1      # -1 = luar gambar
    rr = putar(rgb, sudut)
    Lr = lab(rr)
    ysr, xsr = np.nonzero(mr)
    bx0, bx1, by0, by1 = int(xsr.min()), int(xsr.max()) + 1, int(ysr.min()), int(ysr.max()) + 1
    bw, bh = bx1 - bx0, by1 - by0

    n_huruf = sum(ch.isalnum() for ch in teks) if teks else None
    seluruh = ukur_seluruh(mr, n_huruf)

    # ---- baris
    baris, elemen = [], []
    for a, b in jalur(mr, pr):
        band = mr[a:b]
        yy, xx = np.nonzero(band)
        if len(xx) == 0:
            continue
        ax0, ax1, ay0, ay1 = xx.min(), xx.max() + 1, a + yy.min(), a + yy.max() + 1
        jh, jw = ay1 - ay0, ax1 - ax0
        kot = mr[ay0:ay1, ax0:ax1]
        lbl = pr[ay0:ay1, ax0:ax1]
        if jh < 0.012 * bh:
            continue
        n, lb, st, _ = cv2.connectedComponentsWithStats(kot, 8)
        v = lbl[kot > 0]
        v = v[v >= 0]
        dom = int(np.bincount(v).argmax())
        # sapuan / garis yang berdiri sebagai satu jalur (cth. garis bawah berus)
        if jw / jh >= 4 and n - 1 <= 2 and jh < 0.2 * bh:
            elemen.append(dict(jenis="garis / sapuan", kotak_pct=_kpct(ax0, ay0, ax1, ay1, bx0, by0, bw, bh),
                               warna=hexa(lab_ke_rgb(pusat[dom]))))
            continue
        # bekas (kotak / label): SATU bentuk pejal selebar jalur, dengan teks di dalamnya
        bekas, bekas_jenis = False, None
        if n > 1:
            i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            penuh = isi_lubang((lb == i).astype(np.uint8))
            pejal = penuh.sum() / float(jw * jh)
            if st[i, cv2.CC_STAT_WIDTH] >= 0.9 * jw and st[i, cv2.CC_STAT_HEIGHT] >= 0.9 * jh and pejal > 0.8:
                e = max(2, int(jh * 0.035))
                gelang = (penuh > 0) & (cv2.erode(penuh, np.ones((2 * e + 1, 2 * e + 1), np.uint8)) == 0) & (kot > 0)
                vb = lbl[gelang]
                vb = vb[vb >= 0]
                if len(vb):
                    domb = int(np.bincount(vb).argmax())
                    jarak = np.sqrt(((Lr[ay0:ay1, ax0:ax1] - pusat[domb]) ** 2).sum(axis=2))
                    dalam = cv2.erode(penuh, np.ones((2 * e + 1, 2 * e + 1), np.uint8))
                    t = ((jarak > 30) & (dalam > 0)).astype(np.uint8)
                    t = cv2.morphologyEx(t, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
                    # garis luar sahaja: tepat di dalam sempadan bukan warna sempadan, dan kawasan bukan-sempadan
                    # ialah SATU kawasan besar (latar dalam kotak), bukan beberapa huruf
                    k3 = np.ones((6 * e + 1, 6 * e + 1), np.uint8)
                    dalam_ring = (dalam > 0) & (cv2.erode(penuh, k3) == 0)
                    nt, lt, stt, _ = cv2.connectedComponentsWithStats(t, 8)
                    terbesar = stt[1:, cv2.CC_STAT_AREA].max() / max(1, t.sum()) if nt > 1 else 0
                    garis_luar = dalam_ring.any() and t[dalam_ring].mean() > 0.6 and terbesar > 0.8
                    if garis_luar:
                        bekas_jenis = "garis luar"
                        t2 = ((jarak <= 30) & (cv2.erode(penuh, k3) > 0)).astype(np.uint8)
                        if t2.sum() > 20:
                            kot = t2                      # teks = warna sempadan, di dalam garis luar
                    elif t.sum() > 0.1 * jw * jh:
                        bekas, dom, bekas_jenis = True, domb, "pejal"
                        vt = lbl[t > 0]
                        wt = int(np.bincount(vt[vt >= 0]).argmax()) if (vt >= 0).any() else ibg
        if not bekas:
            # hiasan sisi: komponen leper (garis), atau warna yang jauh berbeza daripada teks jalur itu
            t = kot.copy()
            if bekas_jenis == "garis luar":
                n, lb, st, _ = cv2.connectedComponentsWithStats(kot, 8)
                elemen.append(dict(jenis="bekas garis luar", kotak_pct=_kpct(ax0, ay0, ax1, ay1, bx0, by0, bw, bh),
                                   warna=hexa(lab_ke_rgb(pusat[dom])), baris=len(baris) + 1))
            for i in range(1, n):
                cw, ch = st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT]
                vv = lbl[lb == i]
                vv = vv[vv >= 0]
                li = int(np.bincount(vv).argmax()) if len(vv) else dom
                leper = cw / max(1, ch) >= 4 and ch <= 0.9 * jh and st[i, cv2.CC_STAT_AREA] / (cw * ch) > 0.4
                lain = (np.linalg.norm(pusat[li] - pusat[dom]) > 40 and st[i, cv2.CC_STAT_AREA] > 0.002 * jw * jh
                        and max(cw, ch) < 0.4 * jh)
                if leper or lain:
                    cx, cy = st[i, cv2.CC_STAT_LEFT], st[i, cv2.CC_STAT_TOP]
                    elemen.append(dict(jenis="garis" if leper else "hiasan warna lain",
                                       kotak_pct=_kpct(ax0 + cx, ay0 + cy, ax0 + cx + cw, ay0 + cy + ch,
                                                       bx0, by0, bw, bh),
                                       warna=hexa(lab_ke_rgb(pusat[li]))))
                    t[lb == i] = 0
            vt = lbl[t > 0]
            wt = int(np.bincount(vt[vt >= 0]).argmax()) if (vt >= 0).any() else dom
        u = ukur_baris(t, bw, bh, bx0 - ax0)
        if u is None:
            continue
        ty, _ = np.nonzero(t)
        rekod = dict(n=len(baris) + 1, atas_pct=round((ay0 - by0) / bh * 100, 1),
                     tinggi_pct=round((ty.max() + 1 - ty.min()) / bh * 100, 1),
                     jalur_tinggi_pct=round(jh / bh * 100, 1), warna_teks=hexa(lab_ke_rgb(pusat[wt])),
                     dalam_bekas=bekas, bekas=bekas_jenis, **u)
        if bekas:
            rekod["warna_bekas"] = hexa(lab_ke_rgb(pusat[dom]))
            rekod["bekas_lebar_pct"] = round(jw / bw * 100, 1)
            elemen.append(dict(jenis="bekas (kotak / label)", kotak_pct=_kpct(ax0, ay0, ax1, ay1, bx0, by0, bw, bh),
                               warna=rekod["warna_bekas"], baris=rekod["n"]))
        rekod["_y"] = [int(ay0), int(ay1)]
        rekod["_x"] = [int(ax0), int(ax1)]
        baris.append(rekod)

    kata_mata = bool(kata)
    if not kata and spec and len(baris) == len(spec):
        # kotak baris (bingkai diluruskan) -> kotak dalam gambar asal, dalam peratus
        Mi = cv2.invertAffineTransform(cv2.getRotationMatrix2D((w / 2, h / 2), -sudut, 1))
        kata = []
        for r, (tk, per) in zip(baris, spec):
            bucu = np.float32([[r["_x"][0], r["_y"][0]], [r["_x"][1], r["_y"][0]], [r["_x"][1], r["_y"][1]],
                               [r["_x"][0], r["_y"][1]]])
            q = cv2.transform(bucu[None], Mi)[0]
            kata.append(dict(teks=tk, peranan=per, kelas=None,
                             kotak=[round(float(np.clip(q[:, 0].min() / w * 100, 0, 100)), 1),
                                    round(float(np.clip(q[:, 1].min() / h * 100, 0, 100)), 1),
                                    round(float(np.clip(q[:, 0].max() / w * 100, 0, 100)), 1),
                                    round(float(np.clip(q[:, 1].max() / h * 100, 0, 100)), 1)]))

    lembut = np.clip((d - 0.5 * amb) / amb, 0, 1).astype(np.float32)     # 0.5 tepat di ambang topeng
    kata_ukur = ukur_kata(m, kata, sudut, bh, lembut, peta, ibg, pusat) if kata else []

    # ---- hierarki, jarak, penjajaran
    tg = [r["tinggi_pct"] for r in baris]
    utama = [r for r in baris if r["tinggi_pct"] >= 0.6 * max(tg)] if baris else []
    for r in baris:
        r["peranan_saiz"] = "utama" if r in utama else "kecil"
    sela = [round((baris[i + 1]["_y"][0] - baris[i]["_y"][1]) / bh * 100, 1) for i in range(len(baris) - 1)]
    jajar, serak = "satu baris", None
    if len(baris) >= 2:
        ki = np.array([r["kotak_blok_pct"][0] for r in baris])
        ka = np.array([r["kotak_blok_pct"][1] for r in baris])
        sd = dict(kiri=ki.std(), kanan=ka.std(), tengah=((ki + ka) / 2).std())
        if max(sd["kiri"], sd["kanan"]) < 4:
            jajar = "sama lebar (kiri dan kanan rata)"
        else:
            kecil = min(sd, key=sd.get)
            jajar = "rata " + kecil if kecil != "tengah" else "tengah"
        serak = round(float(min(sd.values())), 1)
    if len(baris) <= 1 and bh / h > 0.3:
        amaran.append("hanya %d baris dikesan pada blok tinggi: baris mungkin bertindih dan tergabung" % len(baris))
    # lettering bertaut: tiada sela sebenar antara baris, atau sebahagian besar dakwat ialah satu bentuk bersambung,
    # atau satu "baris" yang terlalu tinggi berbanding strok (beberapa baris tergabung)
    tinggi_strok = [r["tinggi_px"] / max(1.0, seluruh["tebal_strok_px"]) for r in baris]
    bertaut = (len(baris) <= 1 and bh / h > 0.3) or any(v <= 0 for v in sela) or \
        seluruh["kongsi_komponen_terbesar"] > 0.45 or (tinggi_strok and max(tinggi_strok) > 14)
    jenis_susunan = "lettering bertaut" if bertaut else "baris lurus"
    if bertaut:
        amaran.append("lettering bertaut: medan 'baris' hanya anggaran; guna kumpulan 'seluruh' dan medan 'mata'")

    # ---- jenis condong: putar (tilt) lawan ricih (skew)
    jenis_condong, tegak_asal = "tiada", None
    if abs(sudut) >= 3:
        if kata_ukur:
            cond = [k["condong_huruf_darjah"] for k in kata_ukur if k.get("condong_huruf_darjah") is not None]
            ka = [k for k in kata_ukur if k.get("condong_asal_darjah") is not None]
            bs = [k for k in ka if "skrip" not in (k.get("kelas_mata") or "")] or ka   # skrip memang condong
            asal = [float(np.median([k["condong_asal_darjah"] for k in bs]))] if bs else []
        else:
            cond = [r["condong_huruf_darjah"] for r in baris] or [seluruh["condong_huruf_darjah"]]
            asal = [c - sudut for c in cond]                  # tiada kotak kata: cara v1.4
        tegak_asal = round(float(min(asal, key=abs)), 1) if asal else None
        if kata_ukur and asal:
            # v1.6: hipotesis yang lebih hampir menang (ricih: strok 0; putar: strok = -sudut)
            jenis_condong = G.jenis_condong(sudut, asal[0])
            if jenis_condong.startswith("tidak pasti ("):
                jenis_condong = "tidak pasti (semua huruf condong)"
        elif asal and min(abs(v) for v in asal) <= 4:
            jenis_condong = "ricih (skew)"                    # ada huruf yang strok tegaknya kekal tegak
        elif cond and min(abs(c) for c in cond) <= 4:
            jenis_condong = "putar (tilt)"                    # strok tegak serenjang dengan garis dasar
        else:
            jenis_condong = "tidak pasti (semua huruf condong)"
    if jenis_condong == "ricih (skew)":
        # v1.5: bentuk blok bagi ricih diukur selepas RICIH dibuang (bukan selepas diputar): blok segi empat yang diricih,
        # bila diputar, menjadi jajaran genjang dan tersilap dibaca "bujur / membulat" (IMG_5775, IMG_5845).
        hh0, ww0 = m.shape
        Ms = np.float32([[1, 0, 0], [np.tan(np.radians(sudut)), 1, -np.tan(np.radians(sudut)) * ww0 / 2]])
        mu = cv2.warpAffine(m, Ms, (ww0, hh0), flags=cv2.INTER_NEAREST)
        su = ukur_seluruh(mu, n_huruf)
        seluruh.update(bentuk_blok=su["bentuk_blok"], hull_per_kotak=su["hull_per_kotak"],
                       bentuk_blok_cara="ricih dibuang")

    # ---- warna
    kong = np.bincount(peta.ravel(), minlength=len(pusat)) / peta.size * 100
    teks_hex = {r["warna_teks"] for r in baris}
    bekas_hex = {r.get("warna_bekas") for r in baris} - {None}
    pal = []
    for i in np.argsort(-kong):
        hx = hexa(lab_ke_rgb(pusat[i]))
        de = float(np.linalg.norm(pusat[i] - bg))
        if i == ibg:
            per = "latar"
        elif hx in bekas_hex:
            per = "bekas (kotak / label)"
        elif hx in teks_hex:
            per = "teks"
        elif de < 30:
            per = "ton latar (bayang atau tekstur latar)"
        else:
            per = "dakwat lain (hiasan, bayang atau tekstur huruf)"
        pal.append(dict(hex=hx, kongsi_pct=round(float(kong[i]), 1), peranan=per, beza_dari_latar=round(de, 1)))
    for p in pal:
        if p["peranan"].startswith("dakwat lain") and p["kongsi_pct"] < 1.5:
            p["peranan"] = "peralihan tepi (antialias)"
    # dakwat = warna teks / bekas; ton yang sama (beza a,b < 25) dikira SATU dakwat bertekstur
    hx2i = {hexa(lab_ke_rgb(pusat[i])): i for i in range(len(pusat))}
    kump = []
    for p in pal:
        if p["peranan"] in ("teks", "bekas (kotak / label)") or p["peranan"].startswith("dakwat lain"):
            i = hx2i[p["hex"]]
            if i == ibg:
                continue
            for g in kump:
                if np.linalg.norm(pusat[g["ahli"][0]][1:] - pusat[i][1:]) < 25 and \
                        abs(pusat[g["ahli"][0]][0] - pusat[i][0]) < 45:
                    g["ahli"].append(i)
                    g["kongsi_pct"] = round(g["kongsi_pct"] + p["kongsi_pct"], 1)
                    break
            else:
                if not p["peranan"].startswith("dakwat lain"):
                    kump.append(dict(hex=p["hex"], kongsi_pct=p["kongsi_pct"], peranan=p["peranan"], ahli=[i]))
    bil_dakwat = len(kump)

    # ---- tekstur
    luar = cv2.erode(1 - m, np.ones((9, 9), np.uint8)) > 0
    dlm = cv2.erode(m, np.ones((5, 5), np.uint8)) > 0
    sd_latar = float(L[..., 0][luar].std()) if luar.any() else 0.0
    sds, berat = [], []
    for g in kump:
        px = L[..., 0][dlm & np.isin(peta, g["ahli"])]
        if len(px) > 50:
            sds.append(float(px.std()))
            berat.append(len(px))
        g["ton"] = len(g["ahli"])
        del g["ahli"]
    sd_dakwat = float(np.average(sds, weights=berat)) if sds else 0.0
    antara = float(((d > amb * 0.45) & (d <= amb) & (cv2.dilate(m, np.ones((15, 15), np.uint8)) > 0) &
                    (cv2.dilate(m, np.ones((3, 3), np.uint8)) == 0)).mean() * 100)
    kelas_t = lambda s: "rata" if s < 2.5 else "berbutir halus" if s < 6 else "kasar / grunge"
    pecah_utama = float(np.mean([r["pecah_pct"] for r in utama])) if utama else 0.0

    rekod = dict(
        versi=VERSI, fail=Path(path).name, sha1=hashlib.sha1(Path(path).read_bytes()).hexdigest()[:12],
        tarikh=str(date.today()), sumber_medan="diukur skrip (kecuali kumpulan 'mata' = mata Claude)",
        kanvas=dict(w=w, h=h, nisbah=round(w / h, 3)), amaran=amaran,
        susunan=dict(
            condong_darjah=sudut, jenis_condong=jenis_condong, strok_tegak_asal_darjah=tegak_asal, kotak_blok=[x0, y0, x1, y1],
            tepi_pct=dict(kiri=round(x0 / w * 100, 1), kanan=round((w - x1) / w * 100, 1),
                          atas=round(y0 / h * 100, 1), bawah=round((h - y1) / h * 100, 1)),
            tepi_min_pct=round(min(x0, w - x1) / w * 100 if min(x0, w - x1) / w < min(y0, h - y1) / h
                               else min(y0, h - y1) / h * 100, 1),
            pusat_dx_pct=round(((x0 + x1) / 2 - w / 2) / w * 100, 1),
            pusat_dy_pct=round(((y0 + y1) / 2 - h / 2) / h * 100, 1),
            nisbah_blok=round((x1 - x0) / (y1 - y0), 3), liputan_dakwat_pct=round(float(m.mean()) * 100, 1),
            isian_blok_pct=round(float(m[y0:y1, x0:x1].mean()) * 100, 1),
            jenis_susunan=jenis_susunan, bil_baris=len(baris), penjajaran=jajar, serakan_penjajaran_pct=serak, sela_baris_pct=sela,
            hierarki_nisbah=round(max(tg) / min(tg), 2) if tg else None,
            baris_tertinggi=int(np.argmax(tg)) + 1 if tg else None, ambang_dakwat=amb),
        seluruh=seluruh,
        kata=kata_ukur,
        kata_sumber=("kotak mata Claude" if kata_mata else "baris dikesan = Spesifikasi Teks" if kata else None),
        baris=[{k: v for k, v in r.items() if not k.startswith("_")} for r in baris],
        elemen=elemen,
        warna=dict(latar=hexa(lab_ke_rgb(bg)), bil_dakwat=bil_dakwat, dakwat=kump, palet=pal),
        tekstur=dict(latar_sd=round(sd_latar, 2), latar=kelas_t(sd_latar), dakwat_sd=round(sd_dakwat, 2),
                     dakwat=kelas_t(sd_dakwat), huruf_pecah_pct=round(pecah_utama, 1),
                     bayang_lembut_pct=round(antara, 2)),
        mata={})
    if kata_ukur:
        rekod["semakan"] = semak_mata(kata_ukur)
    if semak:
        if any(k.get("_lukis") for k in kata_ukur):
            _lukis_semak_kata(rgb, kata_ukur, rekod.get("semakan"), rekod, semak)
        else:
            _lukis_semak(rr, baris, elemen, (bx0, by0, bw, bh), semak)
    for k in kata_ukur:
        k.pop("_lukis", None)
    return rekod


MEDAN_MATA = dict(arah=("mendatar", "naik ke kanan", "turun ke kanan"), garis_dasar=("lurus", "melengkung ke atas", "melengkung ke bawah", "tidak sekata"),
                  condong=("tiada", "ricih", "putar"), saiz=("sama", "mengecil ke kanan", "membesar ke kanan"),
                  bekas=("ya", "tidak"))


def _nilai_skrip(k):
    """Empat medan borang mata, dibaca daripada ukuran skrip. None = skrip tidak dapat mengukur / tidak pasti."""
    g = k.get("garis") or {}
    jc = g.get("jenis_condong")
    sd = g.get("sudut_dasar_darjah")
    return dict(arah=None if sd is None else ("naik ke kanan" if sd >= 3 else "turun ke kanan" if sd <= -3 else "mendatar"),
                garis_dasar=g.get("garis_dasar") if g.get("garis_dasar") in MEDAN_MATA["garis_dasar"] else None,
                condong={"tiada": "tiada", "ricih (skew)": "ricih", "putar (tilt)": "putar"}.get(jc),
                saiz=g.get("saiz_huruf"),
                bekas=("ya" if g.get("bekas_skrip") else "tidak") if g else None)


def _serasi(medan, vm, g):
    """Nilai mata serasi dengan ukuran skrip yang HAMPIR dengan ambang? (zon kelabu: kedua-dua jawapan diterima)"""
    sd, L, t = g.get("sudut_dasar_darjah"), g.get("lengkung_dasar_pct"), g.get("tirus_pct")
    if medan == "arah" and sd is not None and 1.5 <= abs(sd) < 5:
        return vm in ("mendatar", "naik ke kanan" if sd > 0 else "turun ke kanan")
    if medan == "garis_dasar" and L is not None and 2.5 <= abs(L) < 8 and g.get("garis_dasar") != "tidak sekata":
        return vm in ("lurus", "melengkung ke atas" if L > 0 else "melengkung ke bawah")
    if medan == "saiz" and t is not None and 7 <= abs(t) < 20:
        return vm in ("sama", "mengecil ke kanan" if t < 0 else "membesar ke kanan")
    return False


def semak_mata(kata_ukur):
    """Banding borang mata (diisi Claude SEBELUM melihat angka) dengan ukuran skrip, medan demi medan.
    Status: padan | padan (hampir ambang) | CANGGAH | mata sahaja (skrip tidak mengukur, atau keyakinan rendah) |
            diputuskan | mata belum isi.
    Nilai akhir = putusan > mata bila padan / hampir ambang / mata sahaja; CANGGAH tanpa putusan = None.
    CANGGAH hanya dikira bila keyakinan skrip sederhana atau tinggi: ukuran berkeyakinan rendah tidak boleh menolak mata."""
    butir = []
    kira = dict(padan=0, hampir_ambang=0, canggah=0, mata_sahaja=0, belum_isi=0, diputuskan=0)
    for i, k in enumerate(kata_ukur):
        mata, put, skrip = k.get("borang_mata") or {}, k.get("putusan") or {}, _nilai_skrip(k)
        g = k.get("garis") or {}
        rendah = g.get("keyakinan") in (None, "rendah", "tiada")
        akhir = {}
        for medan in MEDAN_MATA:
            vm, vs = mata.get(medan), skrip.get(medan)
            if vm is None:
                status = "mata belum isi"
            elif vs is None or vm == "tidak pasti" or (rendah and medan != "bekas"):
                status = "mata sahaja"
            elif vm == vs:
                status = "padan"
            elif _serasi(medan, vm, g):
                status = "padan (hampir ambang)"
            else:
                status = "CANGGAH"
            if medan in put and status in ("CANGGAH", "mata sahaja"):
                akhir[medan], status = put[medan], ("diputuskan" if status == "CANGGAH" else status)
            elif status in ("padan", "padan (hampir ambang)", "mata sahaja"):
                akhir[medan] = vm if vm not in (None, "tidak pasti") else vs
            else:
                akhir[medan] = None
            kira[{"padan": "padan", "padan (hampir ambang)": "hampir_ambang", "CANGGAH": "canggah",
                  "mata sahaja": "mata_sahaja", "mata belum isi": "belum_isi", "diputuskan": "diputuskan"}[status]] += 1
            butir.append(dict(n=i + 1, kata=k["teks"], medan=medan, mata=vm, skrip=vs, status=status,
                              keyakinan=g.get("keyakinan"), nilai_akhir=akhir[medan]))
        k["garis_akhir"] = akhir
    return dict(versi=VERSI, **kira, butir=butir,
                nota="Kad tidak boleh diluluskan selagi ada CANGGAH atau 'mata belum isi' (enjin.py lulus).")


def _lukis_semak_kata(rgb, kata_ukur, semakan, rekod, path):
    """Gambar semakan v1.6: gambar upload dibesarkan; garis dasar dan garis atas yang DIUKUR dilukis bagi setiap kata
    (hijau = lurus, jingga = melengkung, merah = tidak sekata), arah strok (biru), dan jadual mata lawan skrip."""
    from PIL import ImageDraw, ImageFont
    h, w = rgb.shape[:2]
    F = max(1.0, 1000.0 / w)
    im = cv2.resize(rgb, None, fx=F, fy=F, interpolation=cv2.INTER_CUBIC)
    im = (im * 0.55).astype(np.uint8)                       # digelapkan supaya garis jelas
    W = {"lurus": (60, 220, 90), "melengkung ke atas": (255, 165, 0), "melengkung ke bawah": (255, 165, 0),
         "tidak sekata": (255, 60, 60)}
    for i, k in enumerate(kata_ukur):
        lk, g = k.get("_lukis"), k.get("garis") or {}
        if not lk:
            continue
        col = W.get(g.get("garis_dasar"), (200, 200, 200))
        tebal = 4 if g.get("keyakinan") != "rendah" else 2
        for nama in ("dasar", "atas"):
            if lk.get(nama):
                pts = (np.array(lk[nama]) * F).astype(np.int32)
                cv2.polylines(im, [pts], False, col, tebal if nama == "dasar" else 2, cv2.LINE_AA)
        for x, y in lk.get("titik", []):
            cv2.circle(im, (int(x * F), int(y * F)), 5, (255, 255, 255), -1, cv2.LINE_AA)
        ca = k.get("condong_asal_darjah")
        if ca is not None:                                  # arah strok tegak kata itu
            cx, cy = lk["pusat"][0] * F, lk["pusat"][1] * F
            dy = 0.42 * lk["tinggi"] * F
            dx = dy * np.tan(np.radians(ca))
            cv2.line(im, (int(cx - dx), int(cy + dy)), (int(cx + dx), int(cy - dy)), (70, 150, 255), 3, cv2.LINE_AA)
        if lk.get("dasar"):
            x, y = lk["dasar"][0]
            cv2.circle(im, (int(x * F) - 26, int(y * F) - 8), 20, (0, 0, 0), -1, cv2.LINE_AA)
            cv2.putText(im, str(i + 1), (int(x * F) - 36, int(y * F)), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2,
                        cv2.LINE_AA)
    fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    fb = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    try:
        f1, f2 = ImageFont.truetype(fp, 22), ImageFont.truetype(fb, 22)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    baris = [("b", "%s | decode %s | blok: naik %.1f darjah, %s" % (
        rekod["fail"], VERSI, rekod["susunan"]["condong_darjah"], rekod["susunan"].get("jenis_condong"))),
        ("n", "Garis tebal = garis dasar diukur; garis nipis = garis atas. Hijau lurus, jingga melengkung, merah tidak sekata."),
        ("n", "Garis biru = arah strok tegak. Titik putih = titik huruf yang diukur. Garis nipis sahaja = keyakinan rendah."),
        ("n", "")]
    for i, k in enumerate(kata_ukur):
        g = k.get("garis") or {}
        if g.get("garis_dasar") in (None, "tidak diukur"):
            baris.append(("b", "%d  %s: garis tidak diukur (%s); strok %s\u00b0" % (
                i + 1, k["teks"], g.get("sebab", "tiada dakwat"), k.get("condong_asal_darjah"))))
            for b in (semakan or {}).get("butir", []):
                if b["n"] == i + 1:
                    baris.append(("n", "      %-12s skrip: %-20s mata: %-20s %s" % (b["medan"], b["skrip"], b["mata"], b["status"])))
            continue
        ukur = "naik %.1f\u00b0, lengkung %+.1f%%" % (g["sudut_dasar_darjah"], g["lengkung_dasar_pct"])
        if "tirus_pct" in g:
            ukur += ", tirus %+.0f%%" % g["tirus_pct"]
        ukur += ", strok %s\u00b0" % k.get("condong_asal_darjah")
        baris.append(("b", "%d  %s  [%s, yakin %s%s]  %s" % (
            i + 1, k["teks"], g["cara"], g["keyakinan"], ", label" if g.get("bekas_skrip") else "", ukur)))
        for b in (semakan or {}).get("butir", []):
            if b["n"] == i + 1:
                baris.append(("r" if b["status"] in ("CANGGAH", "mata belum isi") else "n",
                              "      %-12s skrip: %-20s mata: %-20s %s" % (b["medan"], b["skrip"], b["mata"], b["status"].upper()
                                                                         if b["status"] == "CANGGAH" else b["status"])))
        if g.get("sebab"):
            baris.append(("n", "      catatan: " + g["sebab"]))
    if semakan:
        baris.append(("n", ""))
        baris.append(("b", "Jumlah: padan %d | hampir ambang %d | CANGGAH %d | diputuskan %d | mata sahaja %d | mata belum isi %d" % (
            semakan["padan"], semakan["hampir_ambang"], semakan["canggah"], semakan["diputuskan"], semakan["mata_sahaja"],
            semakan["belum_isi"])))
    for am in rekod.get("amaran", []):
        baris.append(("r", "Amaran: " + am))
    lh = 30
    lebar = int(max([im.shape[1], 1000] + [(f2 if gy == "b" else f1).getlength(t) + 40 for gy, t in baris]))
    panel = Image.new("RGB", (lebar, lh * len(baris) + 30), (255, 255, 255))
    dr = ImageDraw.Draw(panel)
    for j, (gaya, t) in enumerate(baris):
        dr.text((16, 14 + j * lh), t, fill=(190, 30, 30) if gaya == "r" else (0, 0, 0), font=f2 if gaya == "b" else f1)
    out = Image.new("RGB", (lebar, im.shape[0] + panel.height), (255, 255, 255))
    out.paste(Image.fromarray(im), ((lebar - im.shape[1]) // 2, 0))
    out.paste(panel, (0, im.shape[0]))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    out.save(path, quality=88)


def _kpct(ax0, ay0, ax1, ay1, bx0, by0, bw, bh):
    return [round((ax0 - bx0) / bw * 100, 1), round((ay0 - by0) / bh * 100, 1),
            round((ax1 - bx0) / bw * 100, 1), round((ay1 - by0) / bh * 100, 1)]


def _lukis_semak(rr, baris, elemen, blok, path):
    bx0, by0, bw, bh = blok
    im = rr.copy()
    cv2.rectangle(im, (bx0, by0), (bx0 + bw, by0 + bh), (0, 160, 255), 2)
    for r in baris:
        col = (255, 0, 200) if r["dalam_bekas"] else (0, 200, 0)
        cv2.rectangle(im, (r["_x"][0], r["_y"][0]), (r["_x"][1], r["_y"][1]), col, 3)
        cv2.putText(im, "%d %s" % (r["n"], r["kelas_anggaran"][:10]), (r["_x"][0] + 4, r["_y"][0] + 26),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, col, 2)
    for e in elemen:
        if e["jenis"] != "bekas (kotak / label)":
            k = e["kotak_pct"]
            cv2.rectangle(im, (int(bx0 + k[0] * bw / 100), int(by0 + k[1] * bh / 100)),
                          (int(bx0 + k[2] * bw / 100), int(by0 + k[3] * bh / 100)), (255, 60, 60), 3)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(im).save(path, quality=85)


def gabung_mata(rekod, folder):
    f = Path(folder) / "mata" / (Path(rekod["fail"]).stem + ".json")
    if f.exists():
        rekod["mata"] = json.loads(f.read_text())
        rekod["mata"]["sumber"] = "mata Claude"
    return rekod


if __name__ == "__main__":
    a = sys.argv[1:]
    keluar = Path(a[a.index("--keluar") + 1]) if "--keluar" in a else KELUAR
    semak = "--semak" in a
    fail = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--keluar", "--teks", "--kad"))]
    if not fail:
        sys.exit(__doc__)
    keluar.mkdir(parents=True, exist_ok=True)
    teks_cli = a[a.index("--teks") + 1] if "--teks" in a else None
    spec = None
    if "--kad" in a:                                   # imej jana: Spesifikasi Teks daripada kad.AYAT
        teks_cli, spec = spec_kad(a[a.index("--kad") + 1])
    for f in fail:
        mf = keluar / "mata" / (Path(f).stem + ".json")
        mt = json.loads(mf.read_text()) if mf.exists() else {}
        teks = teks_cli or (" ".join(mt["teks_rujukan"]) if mt.get("teks_rujukan") else None)
        r = decode(f, keluar / "semak" / (Path(f).stem + ".jpg") if semak else None, teks, mt.get("kata"), spec)
        r = gabung_mata(r, keluar)
        (keluar / (Path(f).stem + ".json")).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
        s = r.get("susunan", {})
        print(json.dumps(dict(fail=r["fail"], jenis=s.get("jenis_susunan"), baris=s.get("bil_baris"), condong=s.get("condong_darjah"),
                              jajar=s.get("penjajaran"), dakwat=r.get("warna", {}).get("bil_dakwat"),
                              amaran=r.get("amaran")), ensure_ascii=False))
