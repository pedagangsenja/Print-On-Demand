"""Ujian jawapan diketahui untuk garis_kata.py (SK09 v1.6, 30 Nov 2026).

Kata dilukis dengan font biasa, kemudian dikenakan lengkung, ricih, putar dan tirus pada nilai yang DITETAPKAN.
Skrip ukur mesti mendapat balik nilai itu. Ini satu-satunya ujian yang ada jawapan sebenar: pada gambar upload,
jawapan hanya datang daripada mata.

Guna: python3 uji_garis.py [--senarai]     (--senarai = cetak setiap kes yang gagal)
Had toleransi: sudut +-1.5 darjah, lengkung +-3 mata peratus, tirus +-8 mata peratus; kategori mesti betul.
Kata bersambung (cara 'sampul'): sudut +-2.5, lengkung +-4.
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import SK09_decode as S9      # noqa: E402
import garis_kata as G        # noqa: E402

FONT = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
        "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"]
KATA = ["SUCCESS", "END", "HUSTLE", "DREAMS", "WORK", "COURAGE"]
# (nama, ricih, putar, lengkung %, tirus %)
KES = [("lurus", 0, 0, 0, 0), ("ricih 7", 7, 0, 0, 0), ("ricih -5", -5, 0, 0, 0), ("putar 7", 0, 7, 0, 0),
       ("putar -6", 0, -6, 0, 0), ("lengkung atas 10", 0, 0, 10, 0), ("lengkung bawah 8", 0, 0, -8, 0),
       ("lengkung 10 + ricih 5", 5, 0, 10, 0), ("tirus -28 + lengkung 10 + ricih 5", 5, 0, 10, -28),
       ("tirus 20", 0, 0, 0, 20), ("lengkung 6", 0, 0, 6, 0), ("lengkung 2 (bawah ambang)", 0, 0, 2, 0)]
LEBAR = [600, 150]            # lebar kata selepas dikecilkan (150 = seperti gambar upload kecil)


def lukis(kata, font, jarak=0.08, sambung=False, bekas=False, H=220):
    """Kata pada kanvas besar. Pulang (topeng, garis dasar y, tinggi huruf besar, x0, x1)."""
    f = ImageFont.truetype(font, int(H * 1.38))
    cap = f.getbbox("H", anchor="ls")
    hcap = -cap[1]
    f = ImageFont.truetype(font, int(H * 1.38 * H / hcap))
    hcap = hcap0 = -f.getbbox("H", anchor="ls")[1]
    pad = int(H * 1.6)
    lebar = [f.getlength(ch) for ch in kata]
    W = int(sum(lebar) + jarak * H * (len(kata) - 1)) + 2 * pad
    im = Image.new("L", (W, H + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    x, yb = pad, pad + H
    for ch, lw in zip(kata, lebar):
        d.text((x, yb), ch, fill=255, font=f, anchor="ls")
        x += lw + (-0.06 * H if sambung else jarak * H)
    m = (np.array(im) > 127).astype(np.uint8)
    if sambung:                                # garis penyambung di aras tengah huruf kecil, seperti skrip bersambung
        xs_ = np.nonzero(m.any(axis=0))[0]
        t = max(3, int(0.09 * H))
        yx = int(yb - 0.30 * H)
        m[yx - t:yx + t, xs_.min():xs_.max()] = 1
    xs = np.nonzero(m.any(axis=0))[0]
    x0, x1 = int(xs.min()), int(xs.max())
    if bekas:                                  # label pejal, huruf jadi lubang
        lab = np.zeros_like(m)
        t = int(0.28 * H)
        lab[yb - hcap - t:yb + t, x0 - t:x1 + t] = 1
        m = lab & (1 - m)
        x0, x1 = x0 - t, x1 + t
        hcap = hcap + 2 * t
        yb = yb + t
    nx = 1.0 if kata.isupper() else -f.getbbox("x", anchor="ls")[1] / float(hcap0)    # tinggi x / tinggi huruf besar
    return m, yb, hcap, x0, x1, nx


def ubah(m, yb, H, x0, x1, ricih, putar, lengkung, tirus):
    """Lengkung, tirus dan ricih = anjakan menegak fungsi x (huruf kekal tegak); putar = putaran sebenar."""
    h, w = m.shape
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    xc, W = (x0 + x1) / 2, float(x1 - x0)
    u = (xx - xc) / (W / 2)
    s = 1 + tirus / 100 * (xx - xc) / W                      # skala tinggi huruf, sekitar garis dasar
    naik = lengkung / 100 * H * (1 - u ** 2) + (xx - xc) * np.tan(np.radians(ricih))
    ysrc = yb + (yy + naik - yb) / s
    out = cv2.remap(m.astype(np.float32), xx, ysrc.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    if putar:
        M = cv2.getRotationMatrix2D((xc, yb - H / 2), putar, 1)
        out = cv2.warpAffine(out, M, (w, h), flags=cv2.INTER_LINEAR)
    return out


def kecil(out, x0, x1, lebar):
    s = lebar / float(x1 - x0)
    k = cv2.resize(out, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    if lebar < 300:
        k = cv2.GaussianBlur(k, (0, 0), 0.6)                 # gambar kecil: tepi kabur seperti JPEG
    ys, xs = np.nonzero(k > 0.5)
    lembut = np.ascontiguousarray(k[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3])
    return G.sedia(lembut)[0]                                # topeng lembut dibesarkan, seperti dalam SK09 v1.6


def jangka(ricih, putar, lengkung, tirus):
    sudut = ricih + putar
    jenis = "tiada" if abs(sudut) < 3 else ("ricih (skew)" if ricih else "putar (tilt)")
    garis = "lurus" if abs(lengkung) < G.AMBANG_LENGKUNG else ("melengkung ke atas" if lengkung > 0 else "melengkung ke bawah")
    saiz = "sama" if abs(tirus) < G.AMBANG_TIRUS else ("mengecil ke kanan" if tirus < 0 else "membesar ke kanan")
    return sudut, jenis, garis, saiz


def jalan(senarai=False):
    kira = {}
    gagal = []

    def rekod(kump, nama, ok, butir):
        k = kira.setdefault(kump, {}).setdefault(nama, [0, 0])
        k[1] += 1
        k[0] += bool(ok)
        if not ok:
            gagal.append((kump, nama, butir))

    for mod in ("huruf", "huruf kecil", "bersambung", "label"):
        kata_mod = {"huruf": KATA, "huruf kecil": ["hungry", "making", "Trying", "people"],
                    "bersambung": ["success", "hungry", "making"], "label": ["WHERE", "FROM", "AND"]}[mod]
        font_mod = FONT if mod in ("huruf", "label") else FONT[:2]
        tol_s, tol_l = (1.5, 3.0) if mod in ("huruf", "label") else (2.5, 4.0)
        for font in font_mod:
            for kata in kata_mod:
                m, yb, H, x0, x1, nx = lukis(kata, font, sambung=(mod == "bersambung"), bekas=(mod == "label"))
                for nama, ricih, putar, lengkung, tirus in KES:
                    if mod != "huruf" and tirus:
                        continue
                    for lebar in LEBAR:
                        c = kecil(ubah(m, yb, H, x0, x1, ricih, putar, lengkung, tirus), x0, x1, lebar)
                        r = G.ukur(c, bekas=(mod == "label"), n_huruf=(len(kata) if mod in ("huruf", "huruf kecil") else None),
                                   skrip=(mod == "bersambung"))
                        kump = "%s %d px" % (mod, lebar)
                        butir = "%s %s %s" % (Path(font).stem, kata, nama)
                        if not r or r.get("garis_dasar") == "tidak diukur":
                            for n in ("sudut", "lengkung", "kategori garis"):
                                rekod(kump, n, False, butir + " | tidak diukur")
                            continue
                        js, jj, jg, jz = jangka(ricih, putar, lengkung / nx, tirus)
                        # tirus sekitar garis dasar tidak mengubah sudut dasar; sudut dibanding pada garis dasar
                        rekod(kump, "sudut", abs(r["sudut_dasar_darjah"] - js) <= tol_s,
                              butir + " | sudut %.1f, jangka %.1f" % (r["sudut_dasar_darjah"], js))
                        lj = lengkung / nx          # huruf kecil: peratus diukur atas tinggi x, bukan tinggi huruf besar
                        rekod(kump, "lengkung", abs(r["lengkung_dasar_pct"] - lj) <= tol_l,
                              butir + " | lengkung %.1f, jangka %.1f" % (r["lengkung_dasar_pct"], lj))
                        rekod(kump, "kategori garis", r["garis_dasar"] == jg,
                              butir + " | %s, jangka %s (lengkung %.1f, sisa %.1f / %.1f)" % (
                                  r["garis_dasar"], jg, r["lengkung_dasar_pct"], r.get("sisa_lurus_pct", -1), r.get("sisa_lengkung_pct", -1)))
                        if mod == "huruf":
                            rekod(kump, "tirus", abs(r["tirus_pct"] - tirus) <= 8,
                                  butir + " | tirus %.1f, jangka %.1f" % (r["tirus_pct"], tirus))
                            rekod(kump, "kategori saiz", r["saiz_huruf"] == jz, butir + " | %s, jangka %s" % (r["saiz_huruf"], jz))
                            ca = G.condong_unjur(c)
                            jc = G.jenis_condong(r["sudut_dasar_darjah"], ca)
                            rekod(kump, "ricih / putar", jc == jj, butir + " | %s, jangka %s (strok %.1f)" % (jc, jj, ca))
    print("Ujian jawapan diketahui (garis_kata.py): lulus / jumlah")
    for kump in kira:
        print("  %-14s " % kump + " | ".join("%s %d/%d" % (n, a, b) for n, (a, b) in kira[kump].items()))
    if senarai:
        for g in gagal:
            print("  GAGAL", *g)
    return kira, gagal


if __name__ == "__main__":
    jalan("--senarai" in sys.argv)
