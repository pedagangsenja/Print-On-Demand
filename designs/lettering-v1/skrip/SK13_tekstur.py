"""SK13 Decode tekstur (Design v1.3, langkah 1u). Versi 1.0, 1 Dis 2026. SK baharu (keputusan pengguna 1 Dis 2026).

Masalah yang diselesaikan: decode v1.3 merekod kod tekstur mata (cth. KSR grunge) sebagai "luar skop", jadi kad
tertulis "tekstur: tiada" dan rupa rustic gambar upload hilang (K57, IMG_5875). Keputusan pengguna: decode dipecah dua.
  1. BENTUK (susunan, huruf, bekas) -> prompt, seperti dahulu. AI menjana huruf bersih hitam putih.
  2. TEKSTUR -> "resipi tekstur" dalam kad (BUKAN prompt): jenis (kod kamus, mata), kekuatan dan tempat (skrip ini),
     sasaran lubang dakwat (SK06.ukur_lubang). Dipasang selepas jana oleh SK06 (langkah 6 / Cetak v1), jadi satu design
     hitam putih boleh dipakai dengan pelbagai gaya rustic.

Ukuran (pada saiz asal gambar; bintik grunge hanya 1-3 px, hilang jika dikecilkan):
  teras    = dakwat (beza warna dengan latar > 120) ditutup 5 px dan dihakis 9 px: dalam huruf / kotak, tanpa tepi.
  bintik   = piksel teras yang jatuh ke arah warna latar lebih 20% kontras berbanding median setempat 21 px.
  bintik_pct = bintik / teras. Tentukur 1 Dis 2026 pada 18 gambar upload (tiga set ambang dicuba; bukti lemah, mata Claude):
      bersih 0.0-0.2% (IMG_5845, 5810, 5796, 5817, 5852); skrip nipis / JPEG 2.0-3.6% (IMG_5899, 5727, 5846: hingar);
      grunge 8.4-12.3% (IMG_5875, IMG_5792 = K2 'grunge lusuh sederhana', IMG_5804 = K10 'sederhana');
      semburan kasar 23% (IMG_5791 = K54 'butir semburan kasar'). Huruf putih IMG_5875 sahaja (LATER): 4.9% (halus).
  Gambar berbilang warna dengan garis dalam (IMG_5838: 10.8%) memberi bacaan palsu: sebab itu JENIS datang daripada mata
  (kod kamus) dan skrip hanya mengukur kekuatan; mata dan skrip yang bercanggah ditanda AMARAN.
Kekuatan: tiada < 4% | halus 4-7% | sederhana 7-15% | kasar >= 15%.

Guna: python3 SK13_tekstur.py <gambar> [<gambar> ...]
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import SK06_finish as S6

ID, VERSI = "SK13", "SK13 v1.1 (1 Dis 2026)"  # v1.1: kekuatan berasingan huruf / kotak (keputusan pengguna)
LANGKAH = "1u"
TONG = [(4.0, "tiada"), (7.0, "halus"), (15.0, "sederhana"), (1e9, "kasar")]


def kekuatan(pct):
    return next(n for had, n in TONG if pct < had)


def _bg(rgb):
    return np.median(np.concatenate([rgb[:4].reshape(-1, 3), rgb[-4:].reshape(-1, 3), rgb[:, :4].reshape(-1, 3),
                                     rgb[:, -4:].reshape(-1, 3)]), 0)


def peta(rgb):
    """Pulang (teras, bintik) sebagai topeng boolean pada saiz asal."""
    rgb = rgb.astype(np.float32)
    g, bg = rgb.mean(-1), _bg(rgb)
    ink = (np.abs(rgb - bg).sum(-1) > 120).astype(np.uint8)
    teras = cv2.erode(cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((9, 9), np.uint8)).astype(bool)
    if not teras.any():
        return teras, teras
    gb = float(bg.mean())
    arah = 1.0 if gb > np.median(g[teras]) else -1.0
    lok = cv2.medianBlur(np.clip(g, 0, 255).astype(np.uint8), 21).astype(np.float32)
    k = np.abs(lok - gb)
    return teras, ((g - lok) * arah > 0.20 * k) & teras & (k > 60)


def _pct(teras, bintik):
    return round(100.0 * float(bintik.sum()) / max(1, int(teras.sum())), 2)


def ukur(fail, kata=None):
    """Ukuran tekstur satu gambar. kata = [{teks, kotak [x0,y0,x1,y1] %, bekas ya/tidak}] (fail mata) untuk tempat."""
    rgb = np.array(Image.open(fail).convert("RGB"))
    teras, bintik = peta(rgb)
    H, W = teras.shape
    pct = _pct(teras, bintik)
    terang = float(_bg(rgb.astype(np.float32)).mean()) > 128
    r = dict(versi=VERSI, fail=Path(fail).name, bintik_pct=pct, teras_pct=round(100.0 * float(teras.mean()), 1),
             kekuatan=kekuatan(pct), **S6.ukur_lubang(rgb, songsang=terang))
    if kata:
        per, bah = [], {"huruf": [0, 0], "kotak": [0, 0]}
        for k in kata:
            x0, y0, x1, y1 = [int(round(v / 100 * (W if i % 2 == 0 else H))) for i, v in enumerate(k["kotak"])]
            t, b = teras[y0:y1, x0:x1], bintik[y0:y1, x0:x1]
            p = _pct(t, b)
            jenis = "kotak" if (k.get("mata") or {}).get("bekas") == "ya" else "huruf"
            bah[jenis][0] += int(b.sum())
            bah[jenis][1] += int(t.sum())
            per.append(dict(teks=k["teks"], tempat=jenis, bintik_pct=p, kekuatan=kekuatan(p)))
        r["kata"] = per
        ada = [n for n, (b_, t_) in bah.items() if t_ and 100.0 * b_ / t_ >= TONG[0][0]]
        r["pada"] = " + ".join(ada) if ada else "tiada"
        r["tempat_pct"] = {n: round(100.0 * b_ / t_, 2) for n, (b_, t_) in bah.items() if t_}
    return r


def resipi(ukuran, kod_mata, kamus_entri):
    """Resipi tekstur untuk kad daripada kod mata (kamus, kumpulan 'kesan', laluan 'tekstur') + ukuran skrip.
    Pulang (resipi atau None, amaran[])."""
    amaran = []
    kod = [k for k in kod_mata if (kamus_entri("kesan", k) or {}).get("laluan") == "tekstur"]
    kuat = ukuran["kekuatan"]
    if not kod:
        if kuat in ("sederhana", "kasar"):
            amaran.append("skrip mengukur tekstur %s (bintik %.1f%%) tetapi borang mata tiada kod tekstur: semak gambar"
                          % (kuat, ukuran["bintik_pct"]))
        return None, amaran
    if kuat == "tiada":
        amaran.append("mata: %s, tetapi skrip tidak mengukur tekstur (bintik %.1f%% < %.0f%%): kekuatan diambil 'halus'"
                      % ("+".join(kod), ukuran["bintik_pct"], TONG[0][0]))
        kuat = "halus"
    e = kamus_entri("kesan", kod[0])
    jenis = e["sk06"]
    r = dict(kod=kod, nama=e["nama"], kad_teks="%s %s" % (e["kad"], kuat), kekuatan=kuat, pada=ukuran.get("pada"),
             bintik_pct=ukuran["bintik_pct"], sumber="%s pada %s" % (VERSI, ukuran["fail"]))
    if jenis == "grunge":                       # SK06 v1.10: sasaran bintik_pct (ukuran SK13 sendiri)
        r["sk06"] = dict(jenis="grunge", bintik_pct=ukuran["bintik_pct"], lebar_blok=ukuran["lebar_blok_lubang"],
                         tempat_pct=ukuran.get("tempat_pct") or {},
                         sumber=r["sumber"])
    elif jenis in ("semburan", "calar"):          # SK06 v1.4: lubang dijana pada skala rujukan ke sasaran lubang_dakwat
        r["sk06"] = dict(jenis=jenis, lubang_dakwat=ukuran["lubang_dakwat"], lebar_blok=ukuran["lebar_blok_lubang"],
                         sumber=r["sumber"] + " (SK06.ukur_lubang)")
    else:                                       # tekstur prosedur SK06 (worn / chalk / grain): kekuatan sahaja
        r["sk06"] = None
    return r, amaran


if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(json.dumps(ukur(f), ensure_ascii=False))
