"""SK15 Stensil semburan (Standard Lettering v1.3, langkah 6 kemasan). Versi 1.0, 1 Dis 2026.

Sebab: kod kamus STN (stensil), TSB (semburan) dan TTS (titisan) ada dalam prompt K58, tetapi MOSS, ERNIE dan
FLUX 3 Image Klein tidak melukisnya pada 18/18 imej (v13-k58, v13-k58b). Keputusan pengguna 1 Dis 2026: AI lukis
huruf, skrip ini tambah kesan stensil + semburan + karat.

Langkah (imej hitam putih selepas 5b, huruf cerah atas latar gelap):
  1. Kumpul komponen huruf ikut baris (pertindihan menegak). Baris yang tingginya < KECIL x baris terbesar
     (tagline) dikekalkan bersih, tanpa stensil / semburan (rujukan IMG_5891: tagline bersih).
  2. Celah stensil pada huruf besar: celah tegak di atas dan di bawah setiap kaunter (O, A, R, D),
     dan celah tegak sejurus selepas tiang kiri jika ada lengan (L, E, K, R, B, D, P, H).
  3. Titisan pendek di dasar beberapa huruf (TTS).
  4. Semburan: tepi kabur berbijian + kabus bintik overspray di sekeliling huruf (TSB).
  5. Karat / kotor (hitam putih): tompok dan bintik gelap di dalam huruf. Warna karat = Warna v1, bukan di sini.
Semakan: ejaan dibaca semula dengan SK12 (OCR); stensil boleh menyukarkan OCR, jadi hasil bukan "lulus auto"
dicatat sebagai amaran (semak mata), bukan gagal. Gagal hanya jika tiada huruf besar dikesan.
Had (bukti lemah): bentuk celah ikut peraturan mudah, bukan font stensil sebenar; S, T, W tanpa celah.

Guna: python3 SK15_stensil.py --kad K58x --keluar final/<larian> <imej> [...] [--seed 7]
Hasil: <keluar>/<model>_<nama>/<model>_<nama>.png + <keluar>/peranan/log_6.jsonl (skrip SK15, versi, gagal, amaran).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

ID, VERSI = "SK15", "SK15 v1.0 (1 Dis 2026)"
LANGKAH = "6"
KECIL = 0.8        # baris lebih rendah daripada ini x baris terbesar = tagline, kekal bersih
GAP = 0.035        # lebar celah stensil = GAP x tinggi huruf terbesar
TITIS = (5, 9)     # bilangan titisan (min, maks)
KARAT = 0.27       # ambang tompok karat (lebih tinggi = lebih banyak tompok)
BINTIK = 0.02      # pecahan piksel huruf jadi bintik gelap
KABUS = 0.12       # ketumpatan kabus overspray


def baris_komponen(lab, n):
    objs = nd.find_objects(lab)
    kotak = sorted([(o[0].start, o[0].stop, i + 1) for i, o in enumerate(objs) if o is not None])
    garis = []
    for a, b, i in kotak:
        if garis and a < garis[-1][1] - 0.3 * (b - a):
            g = garis[-1]
            g[1] = max(g[1], b)
            g[2].append(i)
        else:
            garis.append([a, b, [i]])
    return garis, objs


def stensil(g, rng):
    H, W = g.shape
    m = g > 128
    lab, n = nd.label(m)
    if n == 0:
        return None, {}
    garis, objs = baris_komponen(lab, n)
    tinggi = [max(objs[i - 1][0].stop - objs[i - 1][0].start for i in ids) for _, _, ids in garis]
    hmax = max(tinggi)
    besar, kecil, cut = np.zeros_like(m), np.zeros_like(m), np.zeros_like(m)
    gap = max(3, int(round(hmax * GAP)))
    celah = 0
    for (_, _, ids), t in zip(garis, tinggi):
        for i in ids:
            sl = objs[i - 1]
            c = lab[sl] == i
            if t < hmax * KECIL or (sl[0].stop - sl[0].start) < t * 0.5:   # tagline, atau titik / koma
                (kecil if t < hmax * KECIL else besar)[sl] |= c
                continue
            besar[sl] |= c
            h, w = c.shape
            holes = nd.binary_fill_holes(c) & ~c
            hl, hn = nd.label(holes)
            for j, hs in enumerate(nd.find_objects(hl), 1):
                if hs is None or (hl[hs] == j).sum() < h * w * 0.01:
                    continue
                cx = (hs[1].start + hs[1].stop) // 2
                cut[sl][:hs[0].start, cx - gap // 2:cx + gap // 2 + 1] |= True
                cut[sl][hs[0].stop:, cx - gap // 2:cx + gap // 2 + 1] |= True
                celah += 2
            fill = c.mean(0)
            stem = np.where(fill > 0.85)[0]
            if len(stem) and stem[0] < w * 0.35 and (stem < w * 0.45).any():
                x = stem[stem < w * 0.45].max() + 1
                if x < w - 3 and c[:, x + gap:].any():
                    cut[sl][:, x:x + gap] |= True
                    celah += 1
    m2 = besar & ~cut
    # titisan di dasar huruf besar
    mask = Image.fromarray((m2 * 255).astype("uint8"))
    d = ImageDraw.Draw(mask)
    ys, xs = np.nonzero(m2)
    titis = 0
    if len(xs):
        for _ in range(int(rng.integers(*TITIS))):
            x = int(rng.integers(xs.min() + 5, xs.max() - 5))
            col = np.where(m2[:, x])[0]
            if len(col) == 0:
                continue
            dasar = col[np.r_[np.diff(col) > 1, True]]
            y0 = int(rng.choice(dasar))
            L = int(rng.integers(int(hmax * 0.05), int(hmax * 0.18) + 2))
            wd = max(2, int(hmax * rng.uniform(0.012, 0.025)))
            d.polygon([(x - wd, y0), (x + wd, y0), (x + 1, y0 + L), (x - 1, y0 + L)], fill=255)
            d.ellipse([x - wd // 2 - 1, y0 + L - wd // 2, x + wd // 2 + 1, y0 + L + wd // 2], fill=255)
            titis += 1
    m3 = np.asarray(mask) > 127
    s = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(1.5, hmax / 70)))).astype(float) / 255
    ink = s > rng.random((H, W)) * 0.9 + 0.05
    far = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(6, hmax / 12)))).astype(float) / 255
    ink |= rng.random((H, W)) < far * KABUS
    k = Image.fromarray((rng.random((max(2, H // 10), max(2, W // 10))) * 255).astype("uint8"))
    k = np.asarray(k.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))).astype(float) / 255
    ink[(k < KARAT) & (rng.random((H, W)) < 0.5) & m3] = False
    ink[(rng.random((H, W)) < BINTIK) & m3] = False
    ink |= kecil
    out = (ink * 238).astype("uint8")
    return out, dict(tinggi_huruf=hmax, baris=len(garis), baris_kecil=sum(t < hmax * KECIL for t in tinggi),
                     celah=celah, titisan=titis, lebar_celah=gap)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kad", required=True)
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("imej", nargs="+")
    a = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).parent))
    sys.path.insert(0, str(Path(__file__).parent.parent))
    import kad as K
    import SK12_ejaan
    kid, aid = a.kad[:-1], a.kad[-1]
    ay = K.AYAT[aid]
    keluar = Path(a.keluar)
    (keluar / "peranan").mkdir(parents=True, exist_ok=True)
    log = keluar / "peranan" / "log_6.jsonl"
    with open(log, "a") as f:
        for p in map(Path, a.imej):
            model = p.parent.name
            nama = f"{model}_{p.stem}"
            rng = np.random.default_rng(a.seed)
            g = np.asarray(Image.open(p).convert("L"))
            out, info = stensil(g, rng)
            gagal, amaran = [], []
            if out is None:
                gagal.append("Tiada huruf dikesan")
            else:
                (keluar / nama).mkdir(exist_ok=True)
                hasil = keluar / nama / f"{nama}.png"
                Image.fromarray(out).convert("RGB").save(hasil)
                e = SK12_ejaan.semak(str(hasil), ay["ayat"], [b for b, _ in ay["baris"]])
                if (e or {}).get("hasil") != "lulus auto":
                    amaran.append(f"Ejaan OCR selepas stensil: {e.get('hasil')}; hilang {e.get('hilang')}, tambahan {e.get('tambahan')} (semak mata)")
                if info["celah"] == 0:
                    amaran.append("Tiada celah stensil dipotong")
            r = dict(nama=nama, imej=str(p), kad=kid, ayat=aid, skrip=ID, versi=VERSI, lulus=not gagal,
                     gagal=gagal, amaran=amaran, seed=a.seed, **(info or {}))
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(nama, "lulus" if not gagal else "GAGAL", info, amaran)


if __name__ == "__main__":
    main()
