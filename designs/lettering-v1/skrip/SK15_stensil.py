"""SK15 Stensil semburan (Standard Lettering v1.3, langkah 6 kemasan). Versi 1.0, 1 Dis 2026.

Sebab: kod kamus STN (stensil), SMB (semburan) dan TTS (titisan) ada dalam prompt K58, tetapi MOSS, ERNIE dan
FLUX 3 Image Klein tidak melukisnya pada 18/18 imej (v13-k58, v13-k58b). Keputusan pengguna 1 Dis 2026: AI lukis
huruf, skrip ini tambah kesan stensil + semburan + karat.

Langkah (imej hitam putih selepas 5b, huruf cerah atas latar gelap):
  1. Kumpul komponen huruf ikut baris (pertindihan menegak). Baris yang tingginya < KECIL x baris terbesar
     (tagline) dikekalkan bersih, tanpa stensil / semburan (rujukan IMG_5891: tagline bersih).
  2. Celah stensil pada huruf besar: celah tegak di atas dan di bawah setiap kaunter (O, A, R, D),
     dan celah tegak sejurus selepas tiang kiri jika ada lengan (L, E, K, R, B, D, P, H).
  3. Titisan pendek di dasar beberapa huruf (TTS).
  4. Semburan: tepi kabur berbijian + kabus bintik overspray di sekeliling huruf (SMB).
  5. Bijian halus dalam huruf. v1.0 ada tompok karat; v1.1 dibuang kerana upload tiada tompok (zoom kedua pengguna).
Semakan: ejaan dibaca semula dengan SK12 (OCR); stensil boleh menyukarkan OCR, jadi hasil bukan "lulus auto"
dicatat sebagai amaran (semak mata), bukan gagal. Gagal hanya jika tiada huruf besar dikesan.
v1.2: langkah 0 = susun semula (blok ke lebar 71%, tagline 11% tinggi huruf, jarak lebar, pada 92% tinggi).
Had (bukti lemah): bentuk celah ikut peraturan mudah, bukan font stensil sebenar; T, W, V, K (pepenjuru) tanpa celah.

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

ID, VERSI = "SK15", "SK15 v1.2 (1 Dis 2026)"  # v1.2: susun semula tagline (kecil, jarak lebar, dekat tepi bawah) + blok huruf ikut lebar upload, kerana 9/9 imej v13-k58c abai prompt tagline
# v1.1:  # v1.1: ikut zoom kedua IMG_5891 (pengguna): tiada tompok karat, titisan nipis banyak, celah O/C/S/U/A dan tiang kanan, kabus lebih luas
LANGKAH = "6"
SASAR = 2048       # tinggi kerja (px); imej lebih kecil dibesarkan dahulu
KECIL = 0.8        # baris lebih rendah daripada ini x baris terbesar = tagline, kekal bersih
GAP = 0.035        # lebar celah stensil = GAP x tinggi huruf terbesar (v1.2: 0.025 -> 0.035, celah upload lebih tebal)
TITIS = (14, 22)     # bilangan titisan (min, maks)
BINTIK = 0.012     # pecahan piksel huruf jadi bintik gelap
KABUS = 0.22       # ketumpatan kabus overspray
BLOK_W = 0.71      # baris terlebar = 71% lebar poster (ukuran IMG_5891, zoom kedua)
BLOK_H = (0.10, 0.80)  # had atas / bawah blok huruf (pecahan tinggi)
TAG_H = 0.11       # tinggi tagline = 11% tinggi huruf besar (upload: kira-kira 1/10)
TAG_Y = 0.92       # pusat tagline pada 92% tinggi poster
TAG_JARAK = 0.9    # jarak tambahan antara huruf tagline = 0.9 x tinggi tagline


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


def _potong_pusat(c, cut, gap, h):
    """v1.1: celah tegak pada strok mendatar nipis di tengah huruf, bahagian atas / bawah (O, C, S, U, A, G, Q)."""
    w = c.shape[1]
    cx = w // 2
    col = c[:, cx]
    y, n = 0, 0
    while y < h:
        if col[y]:
            s0 = y
            while y < h and col[y]:
                y += 1
            if y - s0 < h * 0.3 and (s0 < h * 0.3 or y > h * 0.7):
                cut[s0:y, cx - gap // 2:cx + gap // 2 + 1] = True
                n += 1
        y += 1
    return n


def _ruang_asas(m):
    on = m.any(0)
    seg, x = [], 0
    while x < len(on):
        if on[x]:
            x0 = x
            while x < len(on) and on[x]:
                x += 1
            seg.append((x0, x))
        x += 1
    return seg


def _ruang(m):
    """Pecah topeng tagline kepada huruf: senarai (x0, x1, topeng huruf) ikut lajur kosong.
    Huruf bercantum (cth. LY) dipotong pada lajur paling nipis; serpihan kecil di belahan kanan
    (hujung kaki L) dikembalikan ke huruf kiri supaya tiada titik terapung."""
    seg = [(a, b, m[:, a:b]) for a, b in _ruang_asas(m)]
    if len(seg) <= 2:
        return seg
    med = np.median([b - a for a, b, _ in seg])
    out = []
    for a, b, t in seg:
        if b - a <= 1.6 * med:
            out.append((a, b, t))
            continue
        cols = t.sum(0)
        lo, hi = int(t.shape[1] * 0.3), int(t.shape[1] * 0.7)
        x = lo + int(np.argmin(cols[lo:hi]))
        kiri, kanan = t.copy(), t.copy()
        kiri[:, x:] = False
        kanan[:, :x] = False
        lab, n = nd.label(kanan)
        if n > 1:
            luas = nd.sum(kanan, lab, range(1, n + 1))
            for i, l in enumerate(luas, 1):
                if l < 0.15 * luas.max():
                    kiri |= lab == i
                    kanan &= lab != i
        for h in (kiri, kanan):
            c = np.where(h.any(0))[0]
            if len(c):
                out.append((a + c[0], a + c[-1] + 1, h[:, c[0]:c[-1] + 1]))
    return out


def susun(g, kata=None):
    """v1.2: susun semula ikut IMG_5891 - blok huruf besar dibesarkan ke lebar BLOK_W, tagline dikecilkan,
    jarak huruf dilebarkan dan diletak dekat tepi bawah. Tiada baris kecil = hanya blok disusun."""
    H, W = g.shape
    m = g > 128
    lab, n = nd.label(m)
    if n == 0:
        return g, {}
    garis, objs = baris_komponen(lab, n)
    tinggi = [max(objs[i - 1][0].stop - objs[i - 1][0].start for i in ids) for _, _, ids in garis]
    hmax = max(tinggi)
    besar, tag = np.zeros_like(m), np.zeros_like(m)
    for (a, b, ids), t in zip(garis, tinggi):
        dst = tag if t < hmax * KECIL else besar
        for i in ids:
            dst |= lab == i
    out = Image.new("L", (W, H), 0)
    r, c = np.where(besar.any(1))[0], np.where(besar.any(0))[0]
    blok = Image.fromarray((besar[r[0]:r[-1] + 1, c[0]:c[-1] + 1] * 255).astype("uint8"))
    k = min(BLOK_W * W / blok.width, (BLOK_H[1] - BLOK_H[0]) * H / blok.height)
    blok = blok.resize((round(blok.width * k), round(blok.height * k)), Image.LANCZOS)
    y0 = int(BLOK_H[0] * H + ((BLOK_H[1] - BLOK_H[0]) * H - blok.height) / 2)
    out.paste(blok, ((W - blok.width) // 2, y0))
    info = dict(skala_blok=round(k, 3))
    if tag.any():
        r = np.where(tag.any(1))[0]
        t = tag[r[0]:r[-1] + 1]
        th = max(6, round(hmax * k * TAG_H))
        kt = th / t.shape[0]
        seg = _ruang(t)
        jurang = [seg[j + 1][0] - seg[j][1] for j in range(len(seg) - 1)]
        biasa = np.median(jurang) if jurang else 0
        lebar = [round((x1 - x0) * kt) for x0, x1, _ in seg]
        if kata and sum(kata) == len(seg):                         # sempadan perkataan ikut teks kad (cth. DO IT DAILY = 2, 2, 5)
            hujung = set(np.cumsum(kata)[:-1] - 1)
            antara = [j in hujung for j in range(len(jurang))]
        else:
            antara = [j > 2 * biasa for j in jurang]
        sela = [round(th * TAG_JARAK * (2.5 if a else 1)) for a in antara]
        jum = sum(lebar) + sum(sela)
        x = (W - jum) // 2
        yt = int(TAG_Y * H - th / 2)
        for j, (x0, x1, th_m) in enumerate(seg):
            h = Image.fromarray((th_m * 255).astype("uint8")).resize((max(1, lebar[j]), th), Image.LANCZOS)
            out.paste(h, (x, yt), h)
            x += lebar[j] + (sela[j] if j < len(sela) else 0)
        info.update(tagline_disusun=True, tinggi_tagline=th)
    return np.asarray(out), info


def stensil(g, rng, kata=None):
    if g.shape[0] < SASAR:                                         # v1.1: besarkan dahulu supaya bijian halus seperti upload
        k = SASAR / g.shape[0]
        g = np.asarray(Image.fromarray(g).resize((round(g.shape[1] * k), SASAR), Image.LANCZOS))
    g, info_s = susun(g, kata)
    H, W = g.shape
    m = g > 128
    lab, n = nd.label(m)
    if n == 0:
        return None, {}
    garis, objs = baris_komponen(lab, n)
    tinggi = [max(objs[i - 1][0].stop - objs[i - 1][0].start for i in ids) for _, _, ids in garis]
    hmax = max(tinggi)
    besar, kecil, cut = np.zeros_like(m), np.zeros_like(m), np.zeros_like(m)
    gap = max(2, int(round(hmax * GAP)))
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
            fill = c.mean(0)
            stem = np.where(fill > 0.85)[0]
            kiri = stem[stem < w * 0.45] if len(stem) else stem
            kanan = stem[stem > w * 0.55] if len(stem) else stem
            bulat = len(kiri) and len(kanan) and not c[h // 2, w // 2]      # v1.2: O / D / Q - celah atas + bawah sahaja
            if bulat:
                celah += _potong_pusat(c, cut[sl], gap, h)
                continue
            if len(kiri) and kiri[0] < w * 0.35:                    # tiang kiri + lengan (L, E, K, R, B, D, P, H, F)
                x = kiri.max() + 1
                if x < w - 3 and c[:, x + gap:].any():
                    cut[sl][:, x:x + gap] |= True
                    celah += 1
            if len(kanan) and kanan[-1] > w * 0.65 and len(kiri):    # tiang kanan (H, N, M)
                x = kanan.min() - gap
                if x > kiri.max() + gap:
                    cut[sl][:, x:x + gap] |= True
                    celah += 1
            if not len(kiri):                                       # huruf bulat / tanpa tiang kiri: O, C, S, U, A, G
                celah += _potong_pusat(c, cut[sl], gap, h)
    m2 = besar & ~cut
    mask = Image.fromarray((m2 * 255).astype("uint8"))
    d = ImageDraw.Draw(mask)
    titis = 0
    # titisan nipis seperti rambut dari dasar huruf (rujukan: lebar 1-3 px pada 1024 px, panjang pendek)
    ys, xs = np.nonzero(m2)
    if len(xs):
        for _ in range(int(rng.integers(*TITIS))):
            x = int(rng.integers(xs.min() + 3, xs.max() - 3))
            col = np.where(m2[:, x])[0]
            if len(col) == 0:
                continue
            dasar = col[np.r_[np.diff(col) > 1, True]]
            y0 = int(rng.choice(dasar))
            L = int(hmax * rng.uniform(0.04, 0.16))
            wd = max(1, int(round(hmax * rng.uniform(0.006, 0.014))))
            d.line([(x, y0), (x, y0 + L)], fill=255, width=wd)
            titis += 1
    m3 = np.asarray(mask) > 127
    s = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(1.5, hmax / 110)))).astype(float) / 255
    ink = s > rng.random((H, W)) * 0.9 + 0.05
    dekat = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(3, hmax / 30)))).astype(float) / 255
    far = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(6, hmax / 8)))).astype(float) / 255
    ink |= rng.random((H, W)) < dekat * KABUS + far * KABUS * 0.8
    ink[(rng.random((H, W)) < BINTIK) & m3] = False                # bijian halus dalam huruf (tiada tompok karat)
    ink |= kecil
    out = (ink * 238).astype("uint8")
    return out, dict(tinggi_huruf=hmax, baris=len(garis), baris_kecil=sum(t < hmax * KECIL for t in tinggi),
                     celah=celah, titisan=titis, lebar_celah=gap, **info_s)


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
            tag = [b for b, p in ay["baris"] if p == "penyambung"]
            kata = [len(w) for w in tag[-1].split()] if tag else None
            out, info = stensil(g, rng, kata)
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
