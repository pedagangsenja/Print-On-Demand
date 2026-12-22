"""SK18 Buang garis luar pelekat (Standard Lettering v1.2, langkah 5b, sebelum SK01). Versi 1.0, 23 Dis 2026.

Tugas: MOSS kerap menambah garis luar nipis di sekeliling blok (gaya pelekat) walaupun prompt berkata "no outline"
(K55d, K641, K65). Garis itu terpisah daripada huruf, jadi ia boleh dibuang tanpa menyentuh huruf.
Garis luar = komponen putih terpisah yang NIPIS (tebal < HAD_NIPIS x strok paling tebal) DAN PANJANG (anggaran panjang
garis >= HAD_PANJANG x lebar blok). Diukur pada 8 imej v13-k65: garis luar 0.13-0.26 dan 0.51-5.20; huruf kecil, sengkang
dan swash pendek paling panjang 0.32, jadi kekal.
Diperlukan oleh: kad yang melarang garis luar (kad.BLOK 'tiada' mengandungi "outline"). Kad lain tidak disentuh.
Had: garis luar yang BERCANTUM dengan huruf tidak dikesan; swash nipis panjang yang terpisah akan turut dibuang.
Guna: python3 SK18_garis_luar.py <imej> <keluar.png>
"""
import sys

import cv2
import numpy as np

ID = "SK18"
HAD_NIPIS, HAD_PANJANG, HAD_LUAS = 0.30, 0.45, 60


def buang(rgb):
    """Pulang (imej, catatan). Imej tidak berubah jika tiada garis luar."""
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    b = (g > 110).astype(np.uint8)
    n, L, S, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
    if n < 2:
        return rgb, dict(jalan=False, sebab="tiada dakwat")
    dt = cv2.distanceTransform(b, cv2.DIST_L2, 5)
    x = np.where(b.any(0))[0]
    lebar = x[-1] - x[0] + 1
    komp = [(i, 2 * float(np.percentile(dt[L == i], 95)), int(S[i, 4])) for i in range(1, n) if S[i, 4] >= HAD_LUAS]
    if not komp:
        return rgb, dict(jalan=False, sebab="tiada komponen")
    paling = max(t for _, t, _ in komp)
    garis = [i for i, t, luas in komp if t < HAD_NIPIS * paling and luas / max(0.7 * t, 1) >= HAD_PANJANG * lebar]
    if not garis:
        return rgb, dict(jalan=False, sebab="tiada garis luar")
    # tepi kelabu garis turut dibuang, tetapi bukan piksel milik komponen lain
    topeng = np.isin(L, garis).astype(np.uint8)
    kembang = (cv2.dilate(topeng, np.ones((7, 7), np.uint8)) > 0) & ((L == 0) | (topeng > 0))
    dekat = cv2.dilate(((L > 0) & (topeng == 0)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    hasil = rgb.copy()
    hasil[kembang & ~dekat] = 0
    hasil[topeng > 0] = 0
    return hasil, dict(jalan=True, sebab="garis luar pelekat dibuang", komponen=len(garis), piksel=int(topeng.sum()))


if __name__ == "__main__":
    im = cv2.cvtColor(cv2.imread(sys.argv[1]), cv2.COLOR_BGR2RGB)
    h, c = buang(im)
    cv2.imwrite(sys.argv[2], cv2.cvtColor(h, cv2.COLOR_RGB2BGR))
    print(c)
