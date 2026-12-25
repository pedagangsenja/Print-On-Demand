"""Naikkan garis dasar dan condongkan huruf selepas jana, ikut ukuran 10 gambar contoh. Bukan AI, < 1 saat segambar.

guna: condong.py <folder masuk> <folder keluar> [had darjah]     (nama fail: <model>_<kod>.png)

Sebab: 10 contoh naik purata 12 darjah dan condong 20 darjah; hasil model naik 4 dan condong 8 darjah sahaja.
Ukuran = ricih yang memberi unjuran baris (garis dasar) atau lajur (batang huruf) paling tajam.
"""
import os
import sys
from multiprocessing import Pool

import cv2
import numpy as np

from arahan import AYAT

# gaya: (naik, condong) darjah; diukur daripada gambar contoh, dihadkan supaya huruf masih nampak semula jadi
SASAR = {
    "berus-kering": (7, 20), "berus-tebal": (16, 14), "potong-tebal": (14, 11), "logo-marker": (8, 30), "papan-tanda": (4, 30),
    "logo-berat": (13, 20), "marker-bersudut": (18, 14), "skrip-bulat": (6, 16), "satu-garis": (11, 22), "ikal-padat": (13, 16),
}


def dakwat(g):
    k = 420 / max(g.shape)
    g = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    b = cv2.threshold(g, 0, 255, cv2.THRESH_OTSU)[1]
    if np.concatenate([b[0], b[-1], b[:, 0], b[:, -1]]).mean() > 127:
        b = 255 - b
    n, label, s, _ = cv2.connectedComponentsWithStats(b)
    b[np.isin(label, [i for i in range(1, n) if s[i, 4] < 25])] = 0
    ys, xs = np.nonzero(b)
    return cv2.copyMakeBorder(b[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 160, 160, 160, 160, cv2.BORDER_CONSTANT)


def ukur(g):
    """(naik garis dasar, condong huruf) dalam darjah bagi gambar kelabu."""
    b = dakwat(g)
    h, w = b.shape

    def tajam(matriks, paksi):
        return np.square(np.diff(cv2.warpAffine(b, np.float32(matriks), (w, h)).sum(paksi) / 255.0)).sum()

    def baris(a):
        t = np.tan(np.radians(a))
        return tajam([[1, 0, 0], [t, 1, -t * w / 2]], 1)

    def batang(a):
        t = np.tan(np.radians(a))
        return tajam([[1, t, -t * h / 2], [0, 1, 0]], 0)

    return max(range(-6, 28), key=baris), max(range(-10, 40), key=batang)


def condong(g, sasar, had=12):
    """Ricih gambar BGR ke sasaran (paling banyak `had` darjah setiap arah), potong rapat, tepi 6%."""
    naik, serong = ukur(cv2.cvtColor(g, cv2.COLOR_BGR2GRAY))
    m, n = (np.tan(np.radians(np.clip(s - a, 0, had))) for s, a in zip(sasar, (naik, serong)))
    h, w = g.shape[:2]
    latar = np.median(np.concatenate([g[0], g[-1], g[:, 0], g[:, -1]]), 0)
    t = np.array([[1, -n, 0], [0, 1, 0], [0, 0, 1.0]]) @ np.array([[1, 0, 0], [-m, 1, 0], [0, 0, 1.0]]) @ np.diag([2, 2, 1.0])
    p = (t @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.0]]))[:2]
    t[:2, 2] -= p.min(1)
    warna = tuple(map(float, latar))
    d = np.abs(g.astype(np.float32) - np.float32(latar)).max(2, keepdims=True)
    g = np.uint8(latar + (g - latar) * np.clip((d - 20) / 30, 0, 1))  # latar rata: tiada garis sempadan selepas diricih
    o = cv2.warpAffine(g, t[:2], tuple(int(v) for v in np.ceil(np.ptp(p, 1))), flags=cv2.INTER_CUBIC, borderValue=warna)
    ys, xs = np.nonzero(np.abs(o.astype(int) - latar.astype(int)).max(2) > 90)
    o = o[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    q = int(max(o.shape[:2]) * 0.06)
    return cv2.copyMakeBorder(o, q, q, q, q, cv2.BORDER_CONSTANT, value=warna)


def satu(kerja):
    masuk, keluar, sasar, had = kerja
    cv2.imwrite(keluar, condong(cv2.imread(masuk), sasar, had))


if __name__ == "__main__":
    masuk, keluar = sys.argv[1:3]
    had = float(sys.argv[3]) if len(sys.argv) > 3 else 12
    os.makedirs(keluar, exist_ok=True)
    kerja = [(os.path.join(masuk, f), os.path.join(keluar, f), SASAR[AYAT[f[:-4].split("_")[-1].split("@")[0]][0]], had)
             for f in sorted(os.listdir(masuk)) if f.endswith(".png")]
    with Pool(4) as p:
        p.map(satu, kerja)
    print(len(kerja), "gambar siap")
