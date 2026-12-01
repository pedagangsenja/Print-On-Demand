"""SK16 Lengkung baris pertama (Standard Lettering, langkah 5b, SEBELUM SK01). Versi 1.0, 1 Dis 2026.

Sebab (keputusan pengguna 1 Dis 2026): IMG_5775 'SUCCESS' disusun atas garis melengkung ke atas. Frasa prompt
(kamus LK, ujian v13-k55r-lk) menghasilkan lengkung pada 9/9 imej tetapi lebih landai (+1.0 hingga +4.8) daripada
rujukan (+6.9). Skrip ini menambah baki lengkung pada BARIS PERTAMA sahaja, selepas jana.

Cara:
  1. Topeng dakwat (beza kecerahan daripada latar). Baris pertama = bentuk besar yang bermula di aras teratas blok
     (bentuk kecil seperti kilau dan bintik tidak dikira; bentuk yang bercantum dengan baris kedua tidak dikira).
  2. Lengkung = tepi atas baris itu dalam 7 lajur: (purata dua hujung - tengah) / lebar baris x 100.
     Positif = tengah lebih tinggi. Ukuran ini tidak berubah oleh condong / ricih (sebutan lurus terbatal).
  3. Jika lengkung imej kurang daripada rujukan melebihi HAD, piksel baris pertama sahaja dianjak ke atas mengikut
     parabola (0 di hujung, paling besar di tengah). Baris lain tidak disentuh. Huruf ikut lengkung, jadi strok tegak
     huruf di hujung condong sedikit ("imej melengkung", bukan susun semula huruf).
Had: tiga bentuk atau lebih perlu ada dalam baris pertama; jika tidak, SK16 tidak jalan. Tirus (huruf mengecil ke kanan)
tidak dibuat di sini.

Guna: python3 SK16_lengkung.py <imej> [<imej> ...] --ukur        (ukur lengkung baris pertama sahaja)
"""
import sys

import cv2
import numpy as np

ID = "SK16"
LANGKAH = "5b (sebelum SK01)"
VERSI = "SK16 v1.0 (1 Dis 2026)"  # dahulu SK13 dalam sesi serene-carson; dinomborkan semula bila cawangan digabung (SK13 = tekstur)
HAD = 1.0          # mata peratus: beza dengan rujukan dalam had ini -> tidak jalan
MAKS = 8.0         # mata peratus: tambahan paling besar dalam satu kali (elak huruf rosak bila ukuran tersasar)


def topeng(rgb):
    L = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.int16)
    tepi = np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]])
    return (np.abs(L - int(np.median(tepi))) > 60).astype(np.uint8)


def baris1(m):
    """Bentuk baris pertama: senarai indeks komponen + jadual komponen. None jika kurang 3 bentuk."""
    n, lb, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n < 4:
        return None
    luas = st[1:, cv2.CC_STAT_AREA]
    besar = [i + 1 for i in range(n - 1) if luas[i] >= 0.1 * luas.max()]
    if not besar:
        return None
    awal = min(besar, key=lambda i: st[i, cv2.CC_STAT_TOP])
    t1, h1 = st[awal, cv2.CC_STAT_TOP], st[awal, cv2.CC_STAT_HEIGHT]
    pilih = [i for i in besar if st[i, cv2.CC_STAT_TOP] < t1 + 0.5 * h1
             and st[i, cv2.CC_STAT_TOP] + st[i, cv2.CC_STAT_HEIGHT] < t1 + 1.6 * h1]
    return (pilih, lb, st) if len(pilih) >= 3 else None


def ukur(rgb):
    """Lengkung tepi atas baris pertama (% lebar baris) + bahan untuk lenturan."""
    m = topeng(rgb)
    b = baris1(m)
    if b is None:
        return None
    pilih, lb, st = b
    L1 = np.isin(lb, pilih)
    x0 = min(st[i, cv2.CC_STAT_LEFT] for i in pilih)
    x1 = max(st[i, cv2.CC_STAT_LEFT] + st[i, cv2.CC_STAT_WIDTH] for i in pilih)
    kol = L1.any(axis=0)
    atas = np.where(kol, L1.argmax(axis=0), -1)
    sp = np.linspace(x0, x1, 8).astype(int)
    t = []
    for a, c in zip(sp[:-1], sp[1:]):
        v = atas[a:c][atas[a:c] >= 0]
        t.append(float(np.median(v)) if len(v) else np.nan)
    if np.isnan([t[0], t[3], t[6]]).any():
        return None
    lebar = float(x1 - x0)
    return dict(lengkung_pct=round(((t[0] + t[6]) / 2 - t[3]) / lebar * 100, 2), x0=int(x0), x1=int(x1), lebar=lebar,
                n_bentuk=len(pilih), _L1=L1)


def lentur(rgb, sasaran_pct, had=HAD, ulang=3):
    """Pulang (imej, catatan). sasaran_pct = lengkung rujukan (ukur() pada gambar upload). Lenturan diulang paling
    banyak 'ulang' kali: satu lenturan memberi kira-kira 60% tambahan yang diminta (tepi atas huruf di hujung baris
    turut naik sedikit)."""
    hasil, cat = _lentur1(rgb, sasaran_pct, had)
    for _ in range(ulang - 1):
        if not cat.get("jalan") or cat.get("lengkung_selepas") is None:
            break
        h2, c2 = _lentur1(hasil, sasaran_pct, had)
        if not c2.get("jalan"):
            break
        hasil = h2
        cat.update(lengkung_selepas=c2["lengkung_selepas"], anjak_tengah_px=round(cat["anjak_tengah_px"] + c2["anjak_tengah_px"], 1),
                   kali=cat.get("kali", 1) + 1)
    return hasil, cat


def _lentur1(rgb, sasaran_pct, had=HAD):
    u = ukur(rgb)
    if u is None:
        return rgb, dict(jalan=False, sebab="baris pertama tidak ditemui (kurang 3 bentuk)")
    beza = sasaran_pct - u["lengkung_pct"]
    if beza <= had:
        return rgb, dict(jalan=False, sebab="dalam had: lengkung %.1f, sasaran %.1f" % (u["lengkung_pct"], sasaran_pct))
    tambah = min(beza, MAKS)
    d = tambah / 100.0 * u["lebar"]                        # anjakan di tengah (piksel)
    h, w = rgb.shape[:2]
    xc, hw = (u["x0"] + u["x1"]) / 2.0, u["lebar"] / 2.0
    uu = np.clip((np.arange(w) - xc) / hw, -1, 1)
    s = (d * (1 - uu ** 2)).astype(np.float32)             # anjakan ke atas bagi setiap lajur
    mx, my = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    my = my + s[None, :]
    alfa = cv2.GaussianBlur(cv2.dilate(u["_L1"].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (3, 3), 0)
    latar = np.median(np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]), axis=0).astype(np.float32)
    asal = rgb.astype(np.float32)
    kosong = asal * (1 - alfa[..., None]) + latar * alfa[..., None]           # baris pertama dibuang
    lentur_rgb = cv2.remap(asal, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a2 = cv2.remap(alfa, mx, my, cv2.INTER_LINEAR, borderValue=0)[..., None]
    hasil = np.clip(kosong * (1 - a2) + lentur_rgb * a2, 0, 255).astype(np.uint8)
    u2 = ukur(hasil)
    return hasil, dict(jalan=True, lengkung_sebelum=u["lengkung_pct"], sasaran=sasaran_pct, tambah_pct=round(tambah, 2),
                       anjak_tengah_px=round(d, 1), lengkung_selepas=u2["lengkung_pct"] if u2 else None, versi=VERSI)


if __name__ == "__main__":
    from PIL import Image
    for f in [a for a in sys.argv[1:] if not a.startswith("--")]:
        r = ukur(np.array(Image.open(f).convert("RGB")))
        print(f, "tiada baris pertama" if r is None else "lengkung %.2f%% | %d bentuk | lebar %d px" %
              (r["lengkung_pct"], r["n_bentuk"], r["lebar"]))
