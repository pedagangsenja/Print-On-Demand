"""Bilik pandangan jauh (26 Dis 2026): poster 7-12% gambar, perabot ikut saiz sebenar (cm), nisbah bingkai dikunci.

Lakaran = kotak 3D berskala cm dilihat lensa 35 mm (garis menegak kekal tegak), supaya saiz poster berbanding perabot betul.
Kunci  = selepas setiap langkah awal, laten kertas + bingkai diganti dengan laten lakaran pada hingar yang sama; langkah
akhir bebas supaya rupa foto kekal. Tanpa kunci, nisbah bingkai kecil lari 2 hingga 9% (ujian 26 Dis: -8.9% menjadi 0.0%).
Bilik: 3 langkah dikunci (ralat <= 0.8%); 2 langkah lari sehingga 3.8% bagi bilik senget kecil.
Pandangan atas (kain): 0 langkah. Kunci meninggalkan kawasan licin di sekeliling bingkai; nisbah dibetulkan selepas ukur (tarik <= 4%).

bina() -> {"J01": {"p": arahan, "saiz", "bingkai", "sudut", "tempat", "kumpulan", "dinding", "cahaya", ...}}
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 960, 1440
LENSA = {"8x10": 3.0, "11x14": 2.3, "16x20": 1.75, "18x24": 1.55, "24x36": 1.4}  # x lebar gambar (75 / 57 / 43 / 38 / 35 mm): kamera sentiasa ~2 m dari dinding
CM = {"8x10": (20.32, 25.4), "11x14": (27.94, 35.56), "16x20": (40.64, 50.8), "18x24": (45.72, 60.96), "24x36": (60.96, 91.44)}
LUAS = {"8x10": .075, "11x14": .085, "16x20": .10, "18x24": .11, "24x36": .115}
NIPIS = {"8x10": 1.3, "11x14": 1.4, "16x20": 1.6, "18x24": 1.7, "24x36": 1.9}  # lebar muka bingkai (cm)
KAYU = {"kayu cerah": ((214, 187, 150), (194, 162, 120)), "kayu gelap": ((116, 80, 55), (86, 57, 38)), "hitam": ((40, 38, 37), (32, 30, 29))}
WARNA = {  # dinding: (rgb, nama dalam arahan, label dashboard)
    "putih": ((245, 241, 234), "warm white", "Putih"), "krim": ((241, 230, 211), "soft cream", "Krim"), "pink": ((237, 208, 200), "soft blush pink", "Pink"),
    "sage": ((206, 213, 192), "soft sage green", "Hijau"), "biru": ((206, 217, 226), "pale powder blue", "Biru"), "pic": ((244, 214, 191), "warm peach", "Pic"),
    "kuning": ((246, 230, 182), "pale butter yellow", "Kuning"), "lavender": ((227, 218, 233), "pale lavender", "Ungu"), "greige": ((226, 215, 199), "warm greige", "Coklat muda"),
    "teduh": ((150, 163, 138), "muted olive green", "Hijau"), "ros": ((211, 168, 157), "dusty rose", "Pink"),
}
OAK, OAKG, WALNUT, PUTIH, KRIM, BOUCLE, HITAM = (221, 194, 156), (205, 172, 130), (128, 90, 64), (249, 247, 243), (243, 234, 218), (240, 232, 219), (46, 44, 43)
PINK, SAGE, HIJAU, RATTAN, TERA, KELABU, LINEN, KUNING = (238, 200, 194), (178, 190, 164), (104, 138, 88), (214, 180, 130), (214, 154, 122), (196, 196, 197), (233, 222, 204), (240, 214, 150)

# ---------------------------------------------------------------- perabot (cm; x = 0 di tengah poster, y = tinggi dari lantai, z = jarak dari dinding)


def k(x0, x1, y0, y1, z0, z1, w, r=0):
    return [("k", (x0, x1, y0, y1, z0, z1), w, r)]


def b(x, y, z, titik, w, r=0):
    """bentuk rata yang sentiasa menghadap kamera (pasu, lampu, bola)"""
    return [("b", (x, y, z), titik, w, r)]


def bulat(x, y, z, rx, ry, w):
    return b(x, y, z, [(rx * math.cos(t), ry * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 36)], w)


def meja(x0, x1, w=OAK, h=74, z=56, laci=0, kaki=None):
    o = []
    for zz in (4, z - 8):
        for x in (x0 + 2, x1 - 6):
            o += k(x, x + 4, 0, h - 3, zz, zz + 4, kaki or w)
    if laci:
        o += k(x1 - laci - 3, x1 - 3, h - 17, h - 3, 4, z - 2, w)
    return o + k(x0, x1, h - 3.5, h, 0, z, w)


def kerusi(x, z, w=BOUCLE, kaki=OAKG, h=82):
    """kerusi meja, belakangnya menghadap kamera"""
    o = []
    for zz in (z - 20, z + 18):
        for a in (x - 21, x + 18):
            o += k(a, a + 3, 0, 42, zz, zz + 3, kaki)
    return o + k(x - 24, x + 24, 41, 50, z - 23, z + 23, w, 4) + k(x - 24, x + 24, 50, h, z + 17, z + 25, w, 7)


def bangku(x, z, w=BOUCLE, h=45, r=20, kaki=OAKG):
    return k(x - r + 4, x - r + 7, 0, h - 9, z, z + 3, kaki) + k(x + r - 7, x + r - 4, 0, h - 9, z, z + 3, kaki) + k(x - r, x + r, h - 11, h, z - r, z + r, w, 5)


def malas(x0, x1, z0=12, z1=92, w=BOUCLE, h=84):
    """kerusi santai menghadap kamera"""
    return k(x0 + 6, x0 + 10, 0, 14, z1 - 12, z1 - 8, OAKG) + k(x1 - 10, x1 - 6, 0, 14, z1 - 12, z1 - 8, OAKG) + k(x0, x1, 42, h, z0, z0 + 20, w, 12) + k(x0, x1, 13, 42, z0, z1, w, 8) + \
        k(x0 + 13, x1 - 13, 40, 49, z0 + 18, z1 + 1, w, 6) + k(x0, x0 + 14, 40, 60, z0 + 4, z1, w, 8) + k(x1 - 14, x1, 40, 60, z0 + 4, z1, w, 8)


def bantal(x0, x1, y, h, z, w, t=14):
    return k(x0, x1, y, y + h, z, z + t, w, 11)


def katil(x0, x1, kepala, wk, tilam=PUTIH, selimut=PUTIH, kecil=PINK, hias=None):
    """katil dilihat dari kaki katil; kepala katil di dinding"""
    m = (x0 + x1) / 2
    o = k(x0 - 5, x1 + 5, 0, kepala, 1, 9, wk, 8) + k(x0, x1, 18, 56, 9, 200, tilam, 6) + bantal(x0 + 7, m - 3, 54, 38, 11, PUTIH, 18) + bantal(m + 3, x1 - 7, 54, 38, 11, PUTIH, 18)
    o += bantal(m - 26, m + 26, 54, 28, 31, kecil) + k(x0 - 6, x1 + 6, 24, 61, 72, 202, selimut, 9)
    return o + (k(x0 - 7, x1 + 7, 26, 63, 112, 150, hias, 7) if hias else [])


def katil_sisi(x0, x1, tilam, selimut, kecil, h=52):
    """katil bujang / daybed rapat ke dinding, dilihat dari sisi"""
    o = k(x0, x1, 10, h, 3, 98, tilam, 8)
    for i, (a, c, t, w) in enumerate(kecil):
        o += bantal(a, c, h - 2, t, 5 + 7 * (i % 2), w)
    return o + (k(*selimut[0], h - 26, h + 4, 20, 101, selimut[1], 8) if selimut else [])


def sofa(x0, x1, w=BOUCLE, h=78, kusyen=()):
    o = k(x0, x1, 42, h, 5, 28, w, 10) + k(x0, x1, 8, 44, 5, 92, w, 8) + k(x0, x0 + 17, 40, 60, 5, 92, w, 9) + k(x1 - 17, x1, 40, 60, 5, 92, w, 9)
    for a, c, t, wk in kusyen:
        o += bantal(a, c, 43, t, 28, wk)
    return o


def almari(x0, x1, h, w=OAK, z=44, lajur=2, baris=1, kaki=12, tombol=OAKG):
    """almari laci / kabinet rendah"""
    o = k(x0 + 3, x0 + 7, 0, kaki, z - 8, z - 4, w) + k(x1 - 7, x1 - 3, 0, kaki, z - 8, z - 4, w) + k(x0, x1, kaki, h, 2, z, w) + k(x0 - 1, x1 + 1, h - 2, h, 1, z + 1, w)
    gelap = tuple(int(v * .82) for v in w)
    for i in range(lajur):
        for j in range(baris):
            a, c = x0 + (x1 - x0) * i / lajur, x0 + (x1 - x0) * (i + 1) / lajur
            y0, y1 = kaki + (h - 3 - kaki) * j / baris, kaki + (h - 3 - kaki) * (j + 1) / baris
            o += k(a + 1, c - 1, y0 + .6, y0 + 1.2, z, z + .3, gelap) + (k(c - 1, c - .4, y0 + 1, y1, z, z + .3, gelap) if i < lajur - 1 else [])
            o += bulat((a + c) / 2, y0 + (y1 - y0) * .62, z + 2, 1.5, 1.5, tombol)
    return o


def rak(x0, x1, y, w=OAK, z=20):
    return k(x0, x1, y - 3, y, 0, z, w)


def lampu(x, z, y, h=42, tapak=PUTIH, teduh=(250, 240, 218), r=14):
    """lampu meja teduh kain, tapak seramik bulat"""
    return bulat(x, y + (h - 20) / 2, z, r * .55, (h - 20) / 2, tapak) + b(x, y + h - 20, z, [(-1, -2), (1, -2), (1, 4), (-1, 4)], OAKG) + \
        b(x, y + h - 18, z, [(-r, 0), (r, 0), (r * .68, 18), (-r * .68, 18)], teduh)


def lampu_belajar(x, z, y, w=PUTIH, h=44, arah=1):
    return b(x, y, z, [(-8, 0), (8, 0), (8, 1.6), (-8, 1.6)], w) + b(x, y, z, [(-1, 1), (1, 1), (1, h - 8), (-1, h - 8)], w) + \
        b(x, y + h - 9, z, [(-3, 0), (arah * 14, -8), (arah * 19, 1), (arah * 4, 9)], w)


def lampu_lantai(x, z, h=158, teduh=(250, 240, 218), kaki=OAKG):
    return b(x, 0, z, [(-13, 0), (13, 0), (13, 2), (-13, 2)], kaki) + b(x, 0, z, [(-1.2, 1), (1.2, 1), (1.2, h - 20), (-1.2, h - 20)], kaki) + b(x, h - 26, z, [(-19, 0), (19, 0), (14, 26), (-14, 26)], teduh)


def pasu(x, z, y, r=5, h=16, w=PUTIH):
    return b(x, y, z, [(-r * .7, 0), (r * .7, 0), (r, h * .35), (r * .95, h * .6), (r * .5, h * .85), (r * .55, h), (-r * .55, h), (-r * .5, h * .85), (-r * .95, h * .6), (-r, h * .35)], w)


def pokok(x, z, y, rx=11, ry=13, w=HIJAU, bekas=PUTIH, hb=13):
    return b(x, y, z, [(-rx * .5, 0), (rx * .5, 0), (rx * .62, hb), (-rx * .62, hb)], bekas) + [("d", (x, y + hb + ry * .8, z), (rx, ry), w)]


def bunga(x, z, y, w=(250, 246, 238), r=5, h=16, bekas=PUTIH, rx=9, ry=8):
    return [("d", (x, y + h + ry * .7, z), (rx, ry), (126, 154, 104)), ("d", (x, y + h + ry * 1.5, z), (rx, ry * .7), w)] + pasu(x, z, y, r, h, bekas)


def buku(x, z, y, w, l=22):
    o = []
    for i, c in enumerate(w):
        o += k(x - l / 2 + i, x + l / 2 - i * .6, y + i * 2.6, y + i * 2.6 + 2.4, z - 8, z + 8, c)
    return o


def cawan(x, z, y, w=KRIM, r=4.2, h=8):
    return b(x, y, z, [(-r * .8, 0), (r * .8, 0), (r, h), (-r, h)], w)


def jurnal(x, z, y, w=LINEN, l=28):
    """satu buku nota besar tertutup (ganti laptop: model melukis logo jenama pada laptop)"""
    return k(x - l / 2, x + l / 2, y, y + 2.4, z - 10, z + 10, w)


def bakul(x, z, r=20, h=34, w=RATTAN):
    return b(x, 0, z, [(-r * .85, 0), (r * .85, 0), (r, h), (-r, h)], w)


def tikar(x0, x1, z0, z1, w=SAGE):
    return k(x0, x1, 0, 1, z0, z1, w)


def dumbel(x, z, w=HITAM, y=0, s=1):
    return k(x - 11 * s, x - 5 * s, y, y + 10 * s, z, z + 10 * s, w, 3) + k(x - 5 * s, x + 5 * s, y + 3.5 * s, y + 6.5 * s, z + 3, z + 7, KELABU) + k(x + 5 * s, x + 11 * s, y, y + 10 * s, z, z + 10 * s, w, 3)


def tuala(x, z, y, w=(PUTIH, PINK), l=30):
    o = []
    for i, c in enumerate(w):
        o += k(x - l / 2, x + l / 2, y + i * 6, y + i * 6 + 5.6, z - 12, z + 12, c, 3)
    return o


def botol(x, z, y, w=SAGE, r=3.6, h=24):
    return b(x, y, z, [(-r, 0), (r, 0), (r, h * .8), (r * .6, h * .88), (r * .6, h), (-r * .6, h), (-r * .6, h * .88), (-r, h * .8)], w)


def permaidani(x0, x1, z0, z1, w=KRIM):
    return k(x0, x1, 0, 1.5, z0, z1, w)


# ---------------------------------------------------------------- kamera + lukisan


class Kamera:
    """melihat dinding (z = 0) dengan sudut yaw; pusat poster jatuh di (px, py) gambar dan meliputi `luas` gambar"""

    def __init__(self, saiz, luas, bawah, yaw=0., px=.5, py=.36, mata=125., pusing=0.):
        w, h = CM[saiz]
        F = self.f = LENSA[saiz] * W
        t = math.radians(yaw)
        self.r, self.d = np.array([math.cos(t), 0, -math.sin(t)]), np.array([-math.sin(t), 0, -math.cos(t)])
        p0, z0 = np.array([0, bawah + h / 2, 0.]), 250.
        self.kertas = np.array([[-w / 2, bawah + h, 2.], [w / 2, bawah + h, 2.], [w / 2, bawah, 2.], [-w / 2, bawah, 2.]])
        if pusing:  # bingkai diletak serong sedikit (pandangan atas)
            a = math.radians(pusing)
            self.kertas = p0 * [1, 1, 0] + (self.kertas - p0) @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
        for _ in range(40):
            c = p0 - z0 * self.d - (px - .5) * W * z0 / F * self.r
            self.c = np.array([c[0], mata, c[2]])
            self.gy = py * H - (H / 2 - F * (p0[1] - mata) / z0)
            q = self(self.kertas)
            a = abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(4))) / 2
            z0 *= math.sqrt(a / (luas * W * H))
        self.z0 = float(z0)

    def ruang(self, p):
        v = np.asarray(p, float) - self.c
        return np.stack([v @ self.r, v[..., 1], v @ self.d], -1)

    def __call__(self, p, s=1):
        v, F = self.ruang(p), self.f
        return np.stack([W / 2 + F * v[..., 0] / v[..., 2], H / 2 - F * v[..., 1] / v[..., 2] + self.gy], -1) * s

    def poli(self, p, s=1):
        """poligon 3D -> titik gambar, dipotong pada satah dekat kamera"""
        v, o, n, F = self.ruang(p), [], 12., self.f
        for i in range(len(v)):
            a, c = v[i - 1], v[i]
            if (a[2] >= n) != (c[2] >= n):
                o.append(a + (c - a) * (n - a[2]) / (c[2] - a[2]))
            if c[2] >= n:
                o.append(c)
        return [((W / 2 + F * x / z) * s, (H / 2 - F * y / z + self.gy) * s) for x, y, z in o]


def cerah(w, f):
    return tuple(int(min(255, max(0, v * f))) for v in w)


def muka(kam, kt):
    """muka kotak yang menghadap kamera: [(4 titik 3D, faktor cahaya)]"""
    x0, x1, y0, y1, z0, z1 = kt
    c, o = kam.c, []
    if c[0] < x0:
        o.append(([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], .87))
    if c[0] > x1:
        o.append(([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], .87))
    if c[1] > y1:
        o.append(([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], 1.05))
    if c[1] < y0:
        o.append(([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], .66))
    return o + [([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], .97)]


def tekstur(saiz, bingkai, r, ppc=14):
    """bingkai + kertas dilihat lurus (RGBA besar): urat kayu, sambungan 45 darjah, bibir dalam dan bayang nipis atas kertas"""
    w, h = CM[saiz]
    t = NIPIS[saiz] if bingkai != "tiada" else 0
    lw, lh, tb = round((w + 2 * t) * ppc), round((h + 2 * t) * ppc), round(t * ppc)
    a = np.full((lh, lw, 3), (250, 248, 244), np.float32)
    g = np.linspace(0, 1, lh)[:, None, None]
    a *= 1.0 - .03 * g
    if not tb:
        return a, 0
    g = np.random.default_rng(r.randrange(1 << 30))
    asas, urat = (np.array(v, np.float32) for v in KAYU[bingkai])

    def papan(n):  # satu bilah: urat memanjang
        z = g.normal(size=(tb, max(4, n // (ppc * 9)))).astype(np.float32)
        z = np.asarray(Image.fromarray(z).resize((n, tb), Image.BICUBIC))
        z2 = np.asarray(Image.fromarray(g.normal(size=(max(3, tb // 5), max(3, n // (ppc * 25)))).astype(np.float32)).resize((n, tb), Image.BICUBIC))
        m = np.clip(.42 + .20 * z + .22 * z2, 0, 1)[..., None]
        c = asas * (1 - m) + urat * m
        y = np.linspace(0, 1, tb)[:, None, None]
        return c * (1 + .07 * np.exp(-((y - .12) / .10) ** 2) - .16 * np.exp(-((y - 1) / .10) ** 2))
    atas, bawah, kiri, kanan = papan(lw) * 1.05, papan(lw)[::-1] * .97, papan(lh), papan(lh)[::-1] * .93
    yy, xx = np.mgrid[0:lh, 0:lw]
    dx, dy = np.minimum(xx, lw - 1 - xx), np.minimum(yy, lh - 1 - yy)
    for bil, m, i, j in ((atas, (yy < tb) & (dy <= dx), yy, xx), (bawah, (yy >= lh - tb) & (dy <= dx), yy - (lh - tb), xx),
                         (kiri.transpose(1, 0, 2), (xx < tb) & (dx < dy), yy, xx), (kanan.transpose(1, 0, 2), (xx >= lw - tb) & (dx < dy), yy, xx - (lw - tb))):
        a[m] = bil[i[m], j[m]]
    sambung = (np.abs(dx - dy) < ppc * .07) & (np.minimum(dx, dy) < tb)
    a[sambung] *= .80
    # bayang bibir bingkai atas kertas (atas dan kiri lebih jelas)
    for jarak, kuat in ((yy - tb, .20), (xx - tb, .13), (lw - tb - 1 - xx, .07), (lh - tb - 1 - yy, .05)):
        dalam = (yy >= tb) & (yy < lh - tb) & (xx >= tb) & (xx < lw - tb)
        a *= np.where(dalam, 1 - kuat * np.exp(-np.maximum(jarak, 0) / (ppc * .35)), 1)[..., None]
    return a, t


def topeng_halus(saiz, p, n=5):
    """topeng poligon bertepi halus (n kali lebih besar kemudian dikecilkan) -> (topeng, x0, y0)"""
    x0, y0 = max(0, int(min(v[0] for v in p)) - 2), max(0, int(min(v[1] for v in p)) - 2)
    x1, y1 = min(saiz[0], int(max(v[0] for v in p)) + 3), min(saiz[1], int(max(v[1] for v in p)) + 3)
    m = Image.new("L", (max(1, x1 - x0) * n, max(1, y1 - y0) * n), 0)
    ImageDraw.Draw(m).polygon([((x - x0) * n, (y - y0) * n) for x, y in p], fill=255)
    return m.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.BOX), x0, y0


def poligon_halus(im, p, w):
    m, x0, y0 = topeng_halus(im.size, p)
    im.paste(Image.new("RGB", m.size, w), (x0, y0), m)


def tampal_petak(im, tek, q):
    """letak tekstur (penuh) pada segi empat q (px imej besar)"""
    h, w = tek.shape[:2]
    tek = np.pad(tek, ((6, 6), (6, 6), (0, 0)), mode="edge")
    a, bb = [], []
    for (x, y), (u, v) in zip(q, ((6, 6), (w + 6, 6), (w + 6, h + 6), (6, h + 6))):
        a += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        bb += [u, v]
    kf = np.linalg.solve(np.array(a, float), np.array(bb, float))
    t = Image.fromarray(tek.clip(0, 255).astype(np.uint8))
    o = t.transform(im.size, Image.PERSPECTIVE, tuple(kf), Image.BICUBIC)
    m, x0, y0 = topeng_halus(im.size, [tuple(p) for p in q])
    im.paste(o.crop((x0, y0, x0 + m.size[0], y0 + m.size[1])), (x0, y0), m)


def cahaya(kam, x, r, s):
    """topeng cahaya tingkap (petak berjeriji) atau jalur lembut pada satah dinding, 0..1"""
    m = Image.new("L", (W * s, H * s), 0)
    d = ImageDraw.Draw(m)
    arah = x["ke"]
    lebar = W * kam.z0 / kam.f  # cm dinding yang nampak
    c = kam.kertas.mean(0)
    if x["sinar"] == "jeriji":
        lj, br = r.choice((2, 3, 3)), r.choice((3, 4))
        lw, lh, pg, co = min(40, lebar * (.36 if lj == 2 else .27)), min(42, lebar * .30), max(2.2, lebar * .022), arah * r.uniform(.30, .44)
        x0, y1 = c[0] - lj * lw / 2 + r.uniform(-.07, .05) * lebar * arah, c[1] + br * lh / 2 + r.uniform(-.03, .09) * lebar
        for i in range(lj):
            for j in range(br):
                a, e, y, z = x0 + i * lw + pg / 2, x0 + (i + 1) * lw - pg / 2, y1 - j * lh - pg / 2, y1 - (j + 1) * lh + pg / 2
                g = lambda v: -co * (v - c[0])
                d.polygon(kam.poli([(a, y + g(a), 0), (e, y + g(e), 0), (e, z + g(e), 0), (a, z + g(a), 0)], s), fill=255)
        kabur = .9
    else:
        for y0, t in ((c[1] + r.uniform(20, 50), 60), (c[1] - r.uniform(40, 70), 44)):
            a, e = c[0] - lebar, c[0] + lebar
            g = lambda v: -arah * .42 * (v - c[0])
            d.polygon(kam.poli([(a, y0 + g(a), 0), (e, y0 + g(e), 0), (e, y0 - t + g(e), 0), (a, y0 - t + g(a), 0)], s), fill=255)
        kabur = 5.5
    return m.filter(ImageFilter.GaussianBlur(kabur * kam.f / kam.z0 * s))


def lakaran(x, benih=1, s=2):
    """x = satu baris bina() -> (PIL RGB 960x1440, penjuru kertas px, penjuru luar bingkai px, poligon klip / pita)"""
    r = random.Random(f"{x['id']}{benih}")
    kam = Kamera(x["saiz"], x["luas"], x["bawah"], x["yaw"], x["px"], x["py"], x["mata"], x.get("pusing", 0))
    dinding, lantai = x.get("rgb") or WARNA[x["dinding"]][0], x["lantai"]
    im = Image.new("RGB", (W * s, H * s), dinding)
    d = ImageDraw.Draw(im)
    if lantai:  # None = pandangan atas: satu permukaan sahaja
        d.polygon(kam.poli([(-900, 0, 0), (900, 0, 0), (900, 0, 900), (-900, 0, 900)], s), fill=lantai)
        d.polygon(kam.poli([(-900, 0, 1), (900, 0, 1), (900, 9, 1), (-900, 9, 1)], s), fill=cerah(PUTIH, .97))
    if x["sisi"]:  # dinding sisi dengan tingkap berjeriji
        xs, z0, z1, y0, y1 = x["sisi"]
        d.polygon(kam.poli([(xs, 0, 0), (xs, 0, 900), (xs, 420, 900), (xs, 420, 0)], s), fill=cerah(dinding, .95))
        d.polygon(kam.poli([(xs, 0, 0), (xs, 0, 900), (xs, 9, 900), (xs, 9, 0)], s), fill=cerah(PUTIH, .92))
        d.polygon(kam.poli([(xs, y0 - 5, z0 - 5), (xs, y0 - 5, z1 + 5), (xs, y1 + 5, z1 + 5), (xs, y1 + 5, z0 - 5)], s), fill=(238, 235, 229))
        nl, nb = 2, 4
        for i in range(nl):
            for j in range(nb):
                a, e = z0 + (z1 - z0) * i / nl + 1.5, z0 + (z1 - z0) * (i + 1) / nl - 1.5
                f, g = y0 + (y1 - y0) * j / nb + 1.5, y0 + (y1 - y0) * (j + 1) / nb - 1.5
                d.polygon(kam.poli([(xs, f, a), (xs, f, e), (xs, g, e), (xs, g, a)], s), fill=x["kaca"][j] if x.get("kaca") else (255, 254, 249))
    for a, c, y0, y1 in x["panel"]:  # kumai dinding
        for w, o in ((cerah(dinding, .86), 1.1), (cerah(dinding, 1.04), 0)):
            p = kam.poli([(a, y1 - o, .5), (c, y1 - o, .5), (c, y0 - o, .5), (a, y0 - o, .5)], s)
            d.line(p + p[:1], fill=w, width=max(2, round(.7 * kam.f / kam.z0 * s)))
    # bayang lembut perabot di dinding dan lantai
    b1 = im.copy()
    db = ImageDraw.Draw(b1)
    geser = x["ke"] * 7
    for o in x["benda"]:
        if o[0] == "k":
            x0, x1, y0, y1, z0, z1 = o[1]
            if z0 < 16 and y1 - y0 > 6:
                db.polygon(kam.poli([(x0 + geser, y0 - 4, 0), (x1 + geser, y0 - 4, 0), (x1 + geser, y1 - 4, 0), (x0 + geser, y1 - 4, 0)], s), fill=cerah(dinding, .80))
            if lantai and y0 < 20 and x1 - x0 > 8:
                db.polygon(kam.poli([(x0 - 4 + geser, 0, max(0, z0 - 4)), (x1 + 4 + geser, 0, max(0, z0 - 4)), (x1 + 4 + geser, 0, z1 + 7), (x0 - 4 + geser, 0, z1 + 7)], s), fill=cerah(lantai, .74))
    im = Image.blend(im, b1.filter(ImageFilter.GaussianBlur(4 * kam.f / kam.z0 * s)), .7)
    # bingkai: bayang di dinding, kemudian tekstur
    tek, t = tekstur(x["saiz"], x["bingkai"], r)
    kp = kam.kertas
    ex, ey = (kp[1] - kp[0]) / np.linalg.norm(kp[1] - kp[0]), (kp[0] - kp[3]) / np.linalg.norm(kp[0] - kp[3])
    luar3 = kp + t * np.array([ey - ex, ey + ex, ex - ey, -ex - ey])
    q, ql = kam(kp), kam(luar3)
    b2 = im.copy()
    db = ImageDraw.Draw(b2)
    j = np.array([x["ke"] * (1.6 if t else .5), -1.8 if t else -.7, -2.])
    db.polygon(kam.poli(luar3 + j, s), fill=cerah(dinding, .62))
    im = Image.blend(im, b2.filter(ImageFilter.GaussianBlur((1.5 if t else .6) * kam.f / kam.z0 * s)), .62)
    if t:  # sisi bingkai (tebal 2 cm)
        d = ImageDraw.Draw(im)
        for p, f in muka(kam, (luar3[0][0], luar3[1][0], luar3[2][1], luar3[0][1], 0, 2)):
            if f == .87:  # sisi menegak sahaja; atas dan bawah terlalu nipis
                poligon_halus(im, kam.poli(p, s), cerah(KAYU[x["bingkai"]][1], .8))
    tampal_petak(im, tek, ql * s)
    # cahaya jatuh pada dinding dan poster
    m = np.asarray(cahaya(kam, x, r, s), np.float32)[..., None] / 255
    teduh, terang = x["tona"] if x.get("tona") else ((.925, .91, .89), (1.05, 1.02, .965)) if x["sinar"] == "jeriji" else ((.955, .945, .935), (1.03, 1.01, .98))
    a = np.asarray(im, np.float32) * (np.array(teduh, np.float32) * (1 - m) + np.array(terang, np.float32) * m)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    pg = pegang(im, kam, x, s)
    # perabot
    for o in x["benda"]:
        lukis(im, kam, o, r, s)
    return im.resize((W, H), Image.LANCZOS), q, ql, pg


def pegang(im, kam, x, s):
    """klip hitam / pita washi yang memegang kertas tanpa bingkai -> poligon (px gambar) untuk kunci dan topeng"""
    kp, o = kam.kertas, []
    w, a, y = kp[1][0] - kp[0][0], kp[0][0], kp[0][1]
    u = 1.0 if w < 35 else 1.35
    if x["gantung"] == "klip":
        d = ImageDraw.Draw(im)
        for f in (.2, .8):
            c = a + w * f
            for p, warna in (([(c - 1.6 * u, y - 1.1 * u), (c + 1.6 * u, y - 1.1 * u), (c + 1.3 * u, y + .9 * u), (c - 1.3 * u, y + .9 * u)], (36, 35, 36)),
                             ([(c - .5 * u, y + .8 * u), (c + .5 * u, y + .8 * u), (c + .35 * u, y + 2.4 * u), (c - .35 * u, y + 2.4 * u)], (58, 57, 58))):
                p = kam.poli([(e, g, 2.4) for e, g in p], s)
                d.polygon(p, fill=warna)
                o.append(np.array(p) / s)
    elif x["gantung"] == "pita":
        warna = {"pink": (214, 222, 200), "krim": (238, 196, 186), "putih": (240, 204, 190)}.get(x["dinding"], (240, 204, 190))
        lapis = im.copy()
        d = ImageDraw.Draw(lapis)
        for c, arah in ((a, 1), (a + w, -1)):
            t = math.radians(40)
            e, n = np.array([math.cos(t), arah * math.sin(t)]) * 2.9 * u, np.array([-arah * math.sin(t), math.cos(t)]) * .85 * u
            p = kam.poli([(c + v[0], y + v[1], 2.4) for v in (e + n, e - n, -e - n, -e + n)], s)
            d.polygon(p, fill=warna)
            o.append(np.array(p) / s)
        im.paste(Image.blend(im, lapis, .9))
    return o


def lukis(im, kam, o, r, s):
    lap = []
    if o[0] == "k":
        lap = [(kam.poli(p, s), cerah(o[2], f)) for p, f in muka(kam, o[1])]
        jejari = float(o[3] * kam.f / max(20, kam.ruang(((o[1][0] + o[1][1]) / 2, (o[1][2] + o[1][3]) / 2, o[1][5]))[2]) * s)
    elif o[0] == "b":
        (x, y, z), titik, w, _ = o[1:]
        lap = [(kam.poli([np.array([x, y, z]) + kam.r * a + np.array([0, c, 0]) for a, c in titik], s), w)]
        jejari = 0
    else:  # daun / bunga: kelompok bujur kecil
        (x, y, z), (rx, ry), w = o[1:]
        d = ImageDraw.Draw(im)
        for _ in range(60 if rx < 15 else 190):
            a, e = r.uniform(0, 2 * math.pi), math.sqrt(r.random())
            p = kam(np.array([x, y, z]) + kam.r * (e * rx * math.cos(a)) + np.array([0, e * ry * math.sin(a), 0]), s)
            u = r.uniform(1.0, 1.9) * (1 if rx < 15 else 1.7) * kam.f / kam.z0 * s
            d.ellipse((p[0] - u, p[1] - u * .75, p[0] + u, p[1] + u * .75), fill=cerah(w, r.uniform(.78, 1.16)))
        return
    lap = [(p, w) for p, w in lap if len(p) > 2]
    if not lap:
        return
    if jejari < 2:
        d = ImageDraw.Draw(im)
        for p, w in lap:
            d.polygon(p, fill=w)
        return
    # benda lembut: bucu dibulatkan, sempadan antara muka dikaburkan
    xs, ys = [v[0] for p, _ in lap for v in p], [v[1] for p, _ in lap for v in p]
    x0, y0, x1, y1 = (int(v) for v in (max(-300, min(xs)) - 60, max(-300, min(ys)) - 60, min(W * s + 300, max(xs)) + 60, min(H * s + 300, max(ys)) + 60))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    lapis, m = Image.new("RGB", (x1 - x0, y1 - y0), lap[-1][1]), Image.new("L", (x1 - x0, y1 - y0), 0)
    dl, dm = ImageDraw.Draw(lapis), ImageDraw.Draw(m)
    for p, w in lap:
        p = [(a - x0, c - y0) for a, c in p]
        dl.polygon(p, fill=w)
        dm.polygon(p, fill=255)
    jejari = min(jejari, 90)
    m = m.filter(ImageFilter.GaussianBlur(jejari * .55)).point(lambda v: 255 if v > 127 else 0).filter(ImageFilter.GaussianBlur(1.6))
    im.paste(lapis.filter(ImageFilter.GaussianBlur(jejari * .30)), (x0, y0), m)


# ---------------------------------------------------------------- arahan

NAMA = {"kayu cerah": "A thin light oak poster frame", "hitam": "A thin matte black poster frame", "kayu gelap": "A thin walnut wood poster frame"}
GANTUNG = {"klip": "held at its top edge by two small black metal bulldog clips on tiny nails", "pita": "held at its two top corners by two short strips of pale washi tape",
           "polos": "fixed perfectly flat to the wall with hidden adhesive"}
NISBAH = {"8x10": "4:5", "11x14": "4:5", "16x20": "4:5", "18x24": "3:4", "24x36": "2:3"}
MATA = {"8x10": 114., "11x14": 118., "16x20": 122., "18x24": 125., "24x36": 128.}
AWAL = ("Turn the simple layout sketch into a real photograph. Keep the poster {X} exactly where it is in the sketch, with the same size, the same angle and the same width to height proportions. "
        "The flat colour blocks show where the furniture stands and how big it really is: turn them into real furniture with natural detail and keep their size. ")
SINAR = {("jeriji", 1): "Warm golden morning sunlight streams in from a tall paned window on the left and casts a large soft window-grid shadow diagonally across the wall and over the poster.",
         ("jeriji", -1): "Warm golden morning sunlight streams in from a tall paned window on the right and casts a large soft window-grid shadow diagonally across the wall and over the poster.",
         ("lembut", 1): "Soft bright morning daylight comes from a window on the left and falls gently across the wall and the poster.",
         ("lembut", -1): "Soft bright morning daylight comes from a window on the right and falls gently across the wall and the poster."}
JAUH = ("Wide view of a real room: {P} hangs flat on the wall and stays small in the picture, exactly as tall and as wide as in the sketch, with the furniture below it and calm empty wall around it. "
        "All four corners of the {X} are fully visible, nothing stands in front of it and nothing touches it. No text, no logos and no other pictures anywhere in the room.")
GAYA = "Warm inviting editorial home photograph, golden natural light, cosy creamy whites, airy fresh colours, soft natural shadows, real material texture, {L} lens, crisp detail."


SINAR_ATAS = {1: "Warm golden morning sunlight from the left casts a large soft window-grid shadow diagonally across the {K} and over the frame.",
              -1: "Warm golden morning sunlight from the right casts a large soft window-grid shadow diagonally across the {K} and over the frame."}
ATAS = "Flat lay seen from directly above, camera perfectly level. All four corners of the frame are fully visible, nothing lies on the frame and nothing touches it. No text, no logos and no other pictures anywhere."


def bina_ganti():
    """24 mockup lemah (audit 26 Dis) dijana semula di bawah nombor M yang sama: saiz dan bingkai sama, permukaan polos"""
    from adegan_ganti import ATAS24, BILIK
    o = {}
    for i, (m, saiz, bk, alas, rgb, kain, ke, pusing, benda, isi) in enumerate(ATAS24, 1):
        h = CM[saiz][1]
        p = " ".join([AWAL.strip().replace("{X}", "frame").replace("where the furniture stands and how big it really is: turn them into real furniture with natural detail and keep their size.", "where the small objects lie and how big they really are: turn them into real objects with natural detail and keep their size."),
                      f"{NAMA[bk]} lies flat on {alas}. {isi}", "Frame edges are perfectly straight.", SINAR_ATAS[ke].replace("{K}", kain),
                      "The frame holds one blank, flat, matte pure white sheet of paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in 4:5 proportions, very thin slim frame profile.", ATAS, GAYA.replace("{L}", "50mm")])
        o[f"P{i:02d}"] = {"id": f"P{i:02d}", "ganti": m, "p": p, "kumpulan": "Pandangan atas", "tempat": "rata-" + kain.split()[-1], "saiz": saiz, "bingkai": bk, "dinding": None, "rgb": rgb, "yaw": 0, "bawah": -h / 2, "sinar": "jeriji", "ke": ke, "benda": benda,
                          "sudut": "rata", "luas": .30, "px": .5, "py": .5, "mata": 0., "lantai": None, "panel": (), "gantung": None, "sisi": None, "pusing": pusing}
    for i, (m, *baris) in enumerate(BILIK, len(ATAS24) + 1):
        o[f"P{i:02d}"] = dict(_bilik(f"P{i:02d}", *baris), ganti=m)
    return o


def bina():
    from adegan_jauh import ADEGAN
    o = {f"J{i:02d}": _bilik(f"J{i:02d}", *baris) for i, baris in enumerate(ADEGAN, 1)}
    return {**o, **bina_ganti()}


def _bilik(no, kump, saiz, bk, dd, yaw, bawah, sinar, ke, benda, isi, pil=None):
    """satu baris adegan -> butiran lakaran + arahan"""
    pil = pil or {}
    tiada = bk == "tiada"
    benda_x, kertas = ("paper", "the poster paper") if tiada else ("frame", "the framed poster")
    f = "One unframed poster print, a single sheet of thick matte white paper " + GANTUNG[pil["gantung"]] + "," if tiada else NAMA[bk]
    sudut = ("Photographed perfectly straight on, camera level, {X} edges vertical and parallel to the picture edges." if not yaw else
             "Photographed from a gentle three-quarter angle: the camera stands to the %s and looks %s, so the wall recedes slightly while all vertical lines stay vertical. Part of the %s wall with a tall white paned window is visible at the picture edge."
             % (("right", "left", "left") if yaw > 0 else ("left", "right", "right"))).replace("{X}", benda_x)
    kosong = ("The paper is completely blank, flat, matte pure white: no text, no picture, no border. Its bare edges are crisp and cast a very thin soft shadow on the wall. Tall portrait paper in %s proportions." if tiada else
              "The frame holds one blank, flat, matte pure white sheet of paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in %s proportions, very thin slim frame profile.") % NISBAH[saiz]
    lensa = {"8x10": "85mm", "11x14": "50mm"}.get(saiz, "35mm")
    p = " ".join([AWAL.strip().replace("{X}", benda_x), isi.format(F=f, D=WARNA[dd][1]), sudut, SINAR[sinar, ke], kosong, JAUH.replace("{P}", kertas).replace("{X}", benda_x), GAYA.replace("{L}", lensa)])
    x = {"id": no, "p": p, "kumpulan": kump, "tempat": "jauh-" + kump.lower().replace(" ", "-"), "saiz": saiz, "bingkai": bk, "dinding": dd, "yaw": yaw, "bawah": bawah, "sinar": sinar, "ke": ke,
         "benda": benda, "sudut": "lurus" if not yaw else "kanan" if yaw > 0 else "kiri", "luas": pil.get("luas", LUAS[saiz]), "px": pil.get("px", .5), "py": pil.get("py", .36), "mata": pil.get("mata", MATA[saiz]),
         "lantai": pil.get("lantai", (222, 198, 164)), "panel": pil.get("panel", ()), "gantung": pil.get("gantung"), "sisi": None}
    if yaw:  # dinding sisi bertingkap: kelihatan ~12% di tepi gambar
        kam = Kamera(saiz, x["luas"], bawah, yaw, x["px"], x["py"], x["mata"])
        a = (pil.get("tepi", .12 if yaw > 0 else .88) - .5) * W / kam.f
        v = kam.r * a + kam.d
        x["sisi"] = (float(kam.c[0] - kam.c[2] / v[2] * v[0]), *pil.get("tingkap", (22, 120, 78, 236)))
    return x


# ---------------------------------------------------------------- kunci bingkai


def topeng(q, ql, pg=(), luar=10, dalam=None):
    """token 16 px = 1 bagi bingkai + kertas (dalam=None) atau jalur bingkai sahaja (dalam = px ke dalam kertas); luar = px dinding di sekeliling"""
    def besar(p, e):
        o = []
        for i in range(4):
            u, v = p[i] - p[(i + 1) % 4], p[i] - p[i - 1]
            o.append(tuple(p[i] + e * (u / np.hypot(*u) + v / np.hypot(*v))))
        return o
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    d.polygon(besar(ql, luar), fill=255)
    if dalam is not None:
        d.polygon(besar(q, -dalam), fill=0)
    for p in pg:
        d.polygon([tuple(v) for v in p], fill=255)
    return (np.asarray(m, np.float32) / 255).reshape(H // 16, 16, W // 16, 16).mean((1, 3)) > .12


def jana(p, emb, lk, benih, kunci=2, langkah=4, lebar=480):
    """p = Flux2KleinPipeline; lk = lakaran(); kunci = bilangan langkah awal yang dikunci"""
    import torch
    sk, q, ql, pg = lk
    g = torch.Generator().manual_seed(benih)
    hingar = torch.randn((1, p.transformer.config.in_channels, H // 16, W // 16), generator=g, dtype=torch.float32)
    n0 = p._pack_latents(hingar)
    with torch.no_grad():
        x0 = p._pack_latents(p._encode_vae_image(p.image_processor.preprocess(sk).to(torch.bfloat16), None)).float()
    # langkah 1: kertas, bingkai dan 56 px dinding sekelilingnya (elak bingkai kedua); langkah 2: kertas + bingkai sahaja
    topengan = [torch.from_numpy(topeng(q, ql, pg, u).astype(np.float32)).reshape(1, -1, 1) for u in (56, 10)]

    def tukar(pipa, i, t, kw):
        if i < kunci:
            s, m = float(pipa.scheduler.sigmas[i + 1]), topengan[min(i, 1)]
            z = kw["latents"]
            kw["latents"] = (z.float() * (1 - m) + ((1 - s) * x0 + s * n0) * m).to(z.dtype)
        return kw
    return p(image=sk.resize((lebar, lebar * H // W)), prompt_embeds=emb, width=W, height=H, num_inference_steps=langkah, guidance_scale=1.0,
             latents=hingar.to(torch.bfloat16), callback_on_step_end=tukar, callback_on_step_end_tensor_inputs=["latents"]).images[0]
