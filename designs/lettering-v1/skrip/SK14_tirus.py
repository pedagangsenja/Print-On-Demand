"""SK14 Tirus baris pertama (Standard Lettering, langkah 5b, SEBELUM SK13 dan SK01). Versi 1.0, 1 Dis 2026.

Sebab (keputusan pengguna 1 Dis 2026): IMG_5775 'SUCCESS' mengecil ke kanan (SK09 garis: tirus -29%). Frasa kamus TR
('letters getting smaller toward the right') tiada kesan pada 9/9 imej (ujian v13-k55r-lk).

Cara:
  1. Baris pertama dicari dengan cara SK13 (bentuk besar di aras teratas blok).
  2. Tirus diukur dengan garis_kata.ukur (cara yang sama seperti SK09; lulus ujian jawapan diketahui 288 / 288):
     beza tinggi huruf hujung kanan - hujung kiri, % tinggi huruf.
  3. Jika tirus imej jauh daripada rujukan (lebih HAD mata), piksel baris pertama sahaja diskala menegak sekitar garis
     dasarnya: skala lurus mengikut x (kiri lebih tinggi, kanan lebih rendah bagi tirus negatif), dinormalkan supaya
     tinggi di tengah tidak berubah. Baris lain tidak disentuh. Lebar huruf tidak berubah.
Had: perlu 3 bentuk atau lebih dan ukuran garis_kata berjaya ("huruf"); jika tidak, SK14 tidak jalan.

Guna: python3 SK14_tirus.py <imej> [<imej> ...]        (ukur tirus baris pertama sahaja)
"""
import sys

import cv2
import numpy as np

import garis_kata as G
import SK13_lengkung as S13

ID = "SK14"
LANGKAH = "5b (sebelum SK13)"
VERSI = "SK14 v1.0 (1 Dis 2026)"
HAD = 6.0          # mata peratus: beza dengan rujukan dalam had ini -> tidak jalan (ujian sintetik: ralat tirus <= 8)
MAKS = 40.0        # mata peratus: ubahan paling besar dalam satu kali


def ukur(rgb):
    m = S13.topeng(rgb)
    b = S13.baris1(m)
    if b is None:
        return None
    pilih, lb, st = b
    L1 = np.isin(lb, pilih)
    ys, xs = np.nonzero(L1)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    g = G.ukur(L1[y0:y1, x0:x1].astype(np.uint8), n_huruf=len(pilih))
    if not g or g.get("cara") != "huruf" or g.get("tirus_pct") is None:
        return dict(tirus_pct=None, _L1=L1, x0=int(x0), x1=int(x1), sebab=(g or {}).get("sebab", "tiada ukuran"))
    # garis dasar setiap lajur: bawah dakwat baris pertama, dilicinkan; lajur kosong diisi interpolasi
    kol = L1.any(axis=0)
    bawah = np.where(kol, L1.shape[0] - 1 - np.argmax(L1[::-1], axis=0), -1).astype(np.float32)
    xx = np.arange(L1.shape[1])
    ada = bawah >= 0
    dasar = np.interp(xx, xx[ada], bawah[ada]).astype(np.float32)
    k = max(3, int((x1 - x0) / 12)) | 1
    dasar = cv2.blur(dasar[None, :], (k, 1))[0]
    return dict(tirus_pct=float(g["tirus_pct"]), tinggi_px=float(g["tinggi_huruf_px"]), _L1=L1, x0=int(x0), x1=int(x1),
                _dasar=dasar)


def tirus(rgb, sasaran_pct, had=HAD):
    """Pulang (imej, catatan). sasaran_pct = tirus rujukan (SK09 garis kata pertama, atau ukur() pada upload)."""
    u = ukur(rgb)
    if u is None or u.get("tirus_pct") is None:
        return rgb, dict(jalan=False, sebab="tirus baris pertama tidak dapat diukur" + (": " + u["sebab"] if u else ""))
    beza = sasaran_pct - u["tirus_pct"]
    if abs(beza) <= had:
        return rgb, dict(jalan=False, sebab="dalam had: tirus %.1f, sasaran %.1f" % (u["tirus_pct"], sasaran_pct))
    t = float(np.clip(beza, -MAKS, MAKS)) / 100.0
    h, w = rgb.shape[:2]
    xc, lebar = (u["x0"] + u["x1"]) / 2.0, float(u["x1"] - u["x0"])
    s = (1 + t * np.clip((np.arange(w) - xc) / lebar, -0.5, 0.5)).astype(np.float32)   # skala tinggi setiap lajur
    yb = u["_dasar"]
    mx, my = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    my = yb[None, :] - (yb[None, :] - my) / s[None, :]       # piksel keluar (x, y) diambil dari tinggi asal / skala
    alfa = cv2.GaussianBlur(cv2.dilate(u["_L1"].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (3, 3), 0)
    latar = np.median(np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]), axis=0).astype(np.float32)
    asal = rgb.astype(np.float32)
    kosong = asal * (1 - alfa[..., None]) + latar * alfa[..., None]
    baru = cv2.remap(asal, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a2 = cv2.remap(alfa, mx, my, cv2.INTER_LINEAR, borderValue=0)[..., None]
    hasil = np.clip(kosong * (1 - a2) + baru * a2, 0, 255).astype(np.uint8)
    u2 = ukur(hasil)
    return hasil, dict(jalan=True, tirus_sebelum=round(u["tirus_pct"], 1), sasaran=sasaran_pct, ubah_pct=round(t * 100, 1),
                       tirus_selepas=None if not u2 or u2.get("tirus_pct") is None else round(u2["tirus_pct"], 1), versi=VERSI)


if __name__ == "__main__":
    from PIL import Image
    for f in sys.argv[1:]:
        r = ukur(np.array(Image.open(f).convert("RGB")))
        print(f, "tiada baris pertama" if r is None else
              ("tirus %s%%" % (None if r["tirus_pct"] is None else round(r["tirus_pct"], 1)) + ("" if r["tirus_pct"] is not None else " (" + r["sebab"] + ")")))
