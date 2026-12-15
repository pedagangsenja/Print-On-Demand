#!/usr/bin/env python3
"""Enjin Periodik v1.0 (15 Dis 2026): poster "The Periodic Table of X".

Satu fail topik (JSON: judul + kumpulan + unsur) -> poster landskap 3:2 dan potret 2:3
dalam mana-mana tema warna. Grid, font, saiz dan warna TETAP dalam enjin; topik hanya
membawa kandungan. Enjin tidak meneka: kandungan di luar had = DITOLAK (kod keluar 2).

  python3 periodik.py semak topik/coffee.json
  python3 periodik.py jana  topik/coffee.json --keluar <folder> [--tema cerah,gelap,boho]
                            [--susun L,P] [--sisi 2400]

--sisi = piksel sisi PENDEK (2400 = sampel; 7200 = fail cetak 24x36 in pada 300 DPI).
Font: OFL di $PERIODIK_FONT (lalai /mnt/project-files/fonts). Font tidak disimpan dalam repo.
"""
import argparse, json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageCms

VERSI = "1.0"
FONT_DIR = os.environ.get("PERIODIK_FONT", "/mnt/project-files/fonts")
INTER = "Sans/ofl/inter/Inter[opsz,wght].ttf"
FON = {  # peranan -> (fail, paksi variable)
    "judul": (INTER, {"opsz": 32, "wght": 800}),
    "kicker": (INTER, {"opsz": 14, "wght": 600}),
    "slogan": (INTER, {"opsz": 14, "wght": 450}),
    "simbol": (INTER, {"opsz": 32, "wght": 700}),
    "nama": (INTER, {"opsz": 14, "wght": 550}),
    "nombor": (INTER, {"opsz": 14, "wght": 550}),
    "legenda": (INTER, {"opsz": 14, "wght": 500}),
}

# Tema: latar, dakwat (judul/legenda), teks dalam petak, 7+ warna kumpulan (ikut urutan kumpulan).
TEMA = {
    "cerah": {"latar": "#FAFAF7", "dakwat": "#1F2328", "petak_teks": "#FFFFFF",
              "kumpulan": ["#B4472F", "#96680F", "#4A7A49", "#1C7783", "#35609F", "#6C4E9A", "#343941", "#8A3F66"]},
    "gelap": {"latar": "#16181B", "dakwat": "#F3EFE7", "petak_teks": "#14161A",
              "kumpulan": ["#F0826C", "#F2B94D", "#8FCC80", "#5FC9C9", "#82AAF2", "#B79DF2", "#CDD1D7", "#F29CC3"]},
    "boho": {"latar": "#F3EBDD", "dakwat": "#3B2F28", "petak_teks": "#FBF6EC",
             "kumpulan": ["#A64B31", "#8F651A", "#666B3C", "#4A7363", "#506C88", "#7C546D", "#4B3B32", "#9A5F4F"]},
}

# Susunan. Unit = sisi pendek (S). kawasan = senarai blok petak (lajur, baris) ikut URUTAN ISI;
# kumpulan mengisi petak berturut-turut. Baris "D" = baris terasing di bawah.
def _susun_L():
    k = [[(0, r) for r in range(5)] + [(1, r) for r in range(5)]]
    k += [[(c, r) for c in (a, a + 1) for r in range(1, 5)] for a in (2, 4, 6, 8)]
    k += [[(10, r) for r in range(5)] + [(11, r) for r in range(5)]]
    k += [[(c, "D") for c in range(4, 12)]]
    return {"W": 1.5, "H": 1.0, "lajur": 12, "baris": 5, "jidar_x": 0.085, "nisbah_petak": 1.0,
            "jidar_bawah": 0.085, "jidar_atas": 0.085, "kawasan": k, "judul_cap": 0.100,
            "legenda": "kiri"}

def _susun_P():
    blok = lambda c0: [(c0 if c0 == 0 else 6, 0), (1 if c0 == 0 else 7, 0)] + \
        [(c, r) for r in (1, 2) for c in range(c0, c0 + 4)]
    k = [blok(0)] + [[(c, r) for c in range(8)] for r in (3, 4, 5, 6)] + [blok(4)]
    k += [[(c, "D") for c in range(8)]]
    return {"W": 1.0, "H": 1.5, "lajur": 8, "baris": 7, "jidar_x": 0.07, "nisbah_petak": 1.12,
            "jidar_bawah": 0.085, "jidar_atas": 0.085, "kawasan": k, "judul_cap": 0.092,
            "legenda": "bawah"}

SUSUN = {"L": _susun_L(), "P": _susun_P()}
SELA = 0.0055        # sela antara petak
SELA_D = 0.032       # sela sebelum baris terasing
KONTRAS_MIN = 4.5    # WCAG AA teks kecil (nama unsur dalam petak)


class Ditolak(Exception):
    pass


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lum(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (f(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def kontras(a, b):
    la, lb = sorted((_lum(hex2rgb(a)), _lum(hex2rgb(b))), reverse=True)
    return (la + 0.05) / (lb + 0.05)


_cap = {}


def fon(peranan, cap_px):
    """Font bagi peranan dengan tinggi huruf besar = cap_px."""
    fail, paksi = FON[peranan]
    p = os.path.join(FONT_DIR, fail)
    def buat(saiz):
        f = ImageFont.truetype(p, saiz)
        try:
            ax = f.get_variation_axes()
            f.set_variation_by_axes([paksi.get(_tag(a), a["default"]) for a in ax])
        except OSError:
            pass
        return f
    if peranan not in _cap:
        f = buat(1000)
        _cap[peranan] = -f.getbbox("H", anchor="ls")[1] / 1000
    return buat(max(4, round(cap_px / _cap[peranan])))


def _tag(a):
    n = a.get("name", b"")
    n = n.decode() if isinstance(n, bytes) else n
    return {"optical size": "opsz", "weight": "wght"}.get(n.lower(), n)


def lebar(f, s, jarak=0.0):
    return sum(f.getlength(ch) for ch in s) + jarak * (len(s) - 1) if jarak else f.getlength(s)


def tulis(d, x, y, s, f, warna, jarak=0.0, jajar="l"):
    """Tulis pada garis dasar y. jajar l/m/r; jarak = tambahan antara huruf (px)."""
    w = lebar(f, s, jarak)
    x0 = x - (w / 2 if jajar == "m" else w if jajar == "r" else 0)
    if not jarak:
        d.text((x0, y), s, font=f, fill=warna, anchor="ls")
        return w
    for ch in s:
        d.text((x0, y), ch, font=f, fill=warna, anchor="ls")
        x0 += f.getlength(ch) + jarak
    return w


def semak(t):
    """Semak kandungan topik. Pulang (ralat, amaran)."""
    ralat, amaran = [], []
    un = [(g["nama"], u) for g in t["kumpulan"] for u in g["unsur"]]
    for kod, s in SUSUN.items():
        n = sum(len(b) for b in s["kawasan"])
        if len(un) != n:
            ralat.append(f"bilangan unsur {len(un)} != {n} petak susunan {kod}")
    if len(t["kumpulan"]) > min(len(v["kumpulan"]) for v in TEMA.values()):
        ralat.append("kumpulan melebihi bilangan warna tema")
    sim, nama = {}, {}
    for g, (s, n) in un:
        if not (1 <= len(s) <= 2 and s[0].isupper() and s[1:].islower() and s.isalpha()):
            ralat.append(f"simbol '{s}' ({n}) bukan 1-2 huruf Xx")
        if s in sim:
            ralat.append(f"simbol pendua '{s}': {sim[s]} / {n}")
        if n.lower() in nama:
            ralat.append(f"nama pendua '{n}'")
        sim[s] = n
        nama[n.lower()] = 1
        huruf = [c for c in n.lower() if c.isalpha()]
        awal = {w[0].lower() for w in n.replace("-", " ").split() if w[0].isalpha()}
        i = 0
        for c in s.lower():
            try:
                i = huruf.index(c, i) + 1
            except ValueError:
                ralat.append(f"simbol '{s}' bukan dari huruf nama '{n}'")
                break
        if s[0].lower() not in awal:
            amaran.append(f"simbol '{s}' tidak bermula dengan huruf awal perkataan '{n}'")
    for k, v in TEMA.items():
        for i, c in enumerate(v["kumpulan"][:len(t["kumpulan"])]):
            r = kontras(c, v["petak_teks"])
            if r < KONTRAS_MIN:
                ralat.append(f"tema {k} warna {i + 1} kontras {r:.2f} < {KONTRAS_MIN}")
            if kontras(c, v["latar"]) < 1.5:
                ralat.append(f"tema {k} warna {i + 1} terlalu hampir dengan latar")
    return ralat, amaran


def bahagi_nama(f, nama, maks):
    """Nama unsur -> 1 atau 2 baris yang muat dalam maks px; jika tidak, DITOLAK."""
    if f.getlength(nama) <= maks:
        return [nama]
    kata = nama.split(" ")
    pilihan = [(" ".join(kata[:i]), " ".join(kata[i:])) for i in range(1, len(kata))]
    pilihan = [p for p in pilihan if max(f.getlength(p[0]), f.getlength(p[1])) <= maks]
    if not pilihan:
        raise Ditolak(f"nama '{nama}' tidak muat dalam petak (2 baris)")
    return list(min(pilihan, key=lambda p: max(f.getlength(p[0]), f.getlength(p[1]))))


def lukis(t, kod_susun, kod_tema, sisi):
    s, tm = SUSUN[kod_susun], TEMA[kod_tema]
    S = sisi
    W, H = round(s["W"] * S), round(s["H"] * S)
    im = Image.new("RGB", (W, H), hex2rgb(tm["latar"]))
    d = ImageDraw.Draw(im)
    dakwat, pteks = hex2rgb(tm["dakwat"]), hex2rgb(tm["petak_teks"])

    sela = max(2, round(SELA * S))
    pic = int((W - 2 * s["jidar_x"] * S + sela) // s["lajur"])          # pic lajur (px, integer)
    pw = pic - sela
    ph = round(pw * s["nisbah_petak"])
    picy = ph + sela
    gx = (W - (pic * s["lajur"] - sela)) // 2
    gw = pic * s["lajur"] - sela
    selad = round(SELA_D * S)
    lg_h = round(0.075 * S) if s["legenda"] == "bawah" else 0
    lg_sela = round(0.04 * S) if lg_h else 0
    tinggi_grid = picy * s["baris"] - sela + selad + ph
    gy = H - round(s["jidar_bawah"] * S) - lg_h - lg_sela - tinggi_grid
    yD = gy + picy * s["baris"] - sela + selad

    def kotak(c, r):
        x = gx + c * pic
        y = yD if r == "D" else gy + r * picy
        return x, y

    # petak: topeng bucu bulat (AA 4x), satu untuk semua
    rad = round(pw * 0.045)
    m4 = Image.new("L", (pw * 4, ph * 4), 0)
    ImageDraw.Draw(m4).rounded_rectangle([0, 0, pw * 4 - 1, ph * 4 - 1], rad * 4, fill=255)
    topeng = m4.resize((pw, ph), Image.LANCZOS)

    f_sim = fon("simbol", pw * 0.285)
    f_nama = fon("nama", pw * 0.092)
    f_no = fon("nombor", pw * 0.082)
    pad = round(pw * 0.095)
    y_no = round(ph * 0.185)
    y_sim = round(ph * 0.59) if s["nisbah_petak"] > 1 else round(ph * 0.57)
    y_n1 = y_sim + round(pw * 0.205)
    langkah = round(pw * 0.122)

    # kedudukan: petak ikut urutan isi -> unsur; nombor ikut urutan baca (baris, lajur)
    petak = [p for blok in s["kawasan"] for p in sorted(blok, key=lambda p: (99 if p[1] == "D" else p[1], p[0]))]
    unsur = [(gi, u) for gi, g in enumerate(t["kumpulan"]) for u in g["unsur"]]
    susun_baca = sorted(petak, key=lambda p: (99 if p[1] == "D" else p[1], p[0]))
    no = {p: i + 1 for i, p in enumerate(susun_baca)}
    rekod = []
    for p, (gi, (sim, nama)) in zip(petak, unsur):
        x, y = kotak(*p)
        warna = hex2rgb(tm["kumpulan"][gi])
        im.paste(Image.new("RGB", (pw, ph), warna), (x, y), topeng)
        redup = tuple(round(a * 0.72 + b * 0.28) for a, b in zip(pteks, warna))
        tulis(d, x + pad, y + y_no, str(no[p]), f_no, redup)
        tulis(d, x + pad - round(pw * 0.012), y + y_sim, sim, f_sim, pteks)
        baris_nama = bahagi_nama(f_nama, nama, pw - 2 * pad)
        for i, baris in enumerate(baris_nama):
            tulis(d, x + pad, y + y_n1 + i * langkah, baris, f_nama, pteks)
        rekod.append({"no": no[p], "simbol": sim, "nama": nama, "kumpulan": t["kumpulan"][gi]["nama"],
                      "baris": len(baris_nama)})

    # judul: kicker + judul + slogan, di tengah zon atas
    cx = W / 2
    if kod_susun == "L":
        zon_w = pic * 8 - sela - round(0.07 * S)
        zon_atas, zon_bawah = round(s["jidar_atas"] * S), gy + ph - round(0.03 * S)
    else:
        zon_w = gw
        zon_atas, zon_bawah = round(s["jidar_atas"] * S), gy - round(0.035 * S)
    cap_k = round(0.0165 * S)
    f_k = fon("kicker", cap_k)
    cap_j = s["judul_cap"] * S
    judul = t["judul"].upper()
    while True:
        f_j = fon("judul", cap_j)
        jr = cap_j * 0.035
        if lebar(f_j, judul, jr) <= zon_w:
            break
        cap_j *= 0.97
        if cap_j < s["judul_cap"] * S * 0.6:
            raise Ditolak(f"judul '{judul}' terlalu panjang untuk susunan {kod_susun}")
    cap_j = round(cap_j)
    slogan = t.get("slogan", "")
    cap_s = round(0.0125 * S)
    f_s = fon("slogan", cap_s)
    sela_kj = round(0.034 * S)
    sela_js = round(0.036 * S)
    if kod_susun == "L":
        blok = cap_k + sela_kj + cap_j + (sela_js + cap_s if slogan else 0)
        y0 = zon_atas + (zon_bawah - zon_atas - blok) // 2
        y_s = y0 + cap_k + sela_kj + cap_j + sela_js + cap_s
    else:
        blok = cap_k + sela_kj + cap_j
        y0 = zon_atas + (zon_bawah - zon_atas - blok) // 2
        y_s = gy + (ph + cap_s) // 2      # slogan dalam ruang kosong baris pertama
    tulis(d, cx, y0 + cap_k, t["kicker"].upper(), f_k, dakwat, jarak=cap_k * 0.42, jajar="m")
    tulis(d, cx, y0 + cap_k + sela_kj + cap_j, judul, f_j, dakwat, jarak=jr, jajar="m")
    if slogan:
        if kod_susun == "P" and lebar(f_s, slogan.upper(), cap_s * 0.30) > pic * 4 - sela - 0.012 * S:
            raise Ditolak(f"slogan terlalu panjang untuk susunan P")
        tulis(d, cx, y_s, slogan.upper(), f_s, dakwat, jarak=cap_s * 0.30, jajar="m")

    # legenda
    cap_l = round(0.0112 * S)
    f_l = fon("legenda", cap_l)
    kot = round(cap_l * 1.35)
    nk = len(t["kumpulan"])
    if s["legenda"] == "kiri":
        lajur_l, baris_l = 2, -(-nk // 2)
        lx, lw = gx, pic * 4 - sela - round(0.02 * S)
        pic_l = ph / baris_l
        ly = yD + (pic_l - kot) / 2
    else:
        lajur_l, baris_l = 4, -(-nk // 4)
        lx, lw = gx, gw
        pic_l = lg_h / baris_l
        ly = yD + ph + lg_sela + (pic_l - kot) / 2
    for i, g in enumerate(t["kumpulan"]):
        if s["legenda"] == "kiri":
            c, r = divmod(i, baris_l)
        else:
            r, c = divmod(i, lajur_l)
        x = lx + c * lw / lajur_l
        y = round(ly + r * pic_l)
        d.rounded_rectangle([x, y, x + kot, y + kot], round(kot * 0.12), fill=hex2rgb(tm["kumpulan"][i]))
        w = tulis(d, x + kot * 1.55, y + (kot + cap_l) / 2, g["nama"], f_l, dakwat)
        if kot * 1.55 + w > lw / lajur_l - kot * 0.3:
            raise Ditolak(f"nama kumpulan '{g['nama']}' terlalu panjang untuk legenda {kod_susun}")
    return im, rekod


def muat(p):
    with open(p, encoding="utf-8") as f:
        t = json.load(f)
    for g in t["kumpulan"]:
        g["unsur"] = [tuple(u) for u in g["unsur"]]
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arahan", choices=["semak", "jana"])
    ap.add_argument("topik")
    ap.add_argument("--keluar", default=".")
    ap.add_argument("--tema", default="cerah,gelap,boho")
    ap.add_argument("--susun", default="L,P")
    ap.add_argument("--sisi", type=int, default=2400)
    a = ap.parse_args()
    t = muat(a.topik)
    ralat, amaran = semak(t)
    for x in amaran:
        print("AMARAN:", x)
    for x in ralat:
        print("GAGAL:", x)
    if ralat:
        return 1
    print(f"semak LULUS: {t['id']} {sum(len(g['unsur']) for g in t['kumpulan'])} unsur, {len(t['kumpulan'])} kumpulan")
    if a.arahan == "semak":
        try:
            for k in SUSUN:
                lukis(t, k, "cerah", 1200)
        except Ditolak as e:
            print("DITOLAK:", e)
            return 2
        return 0
    os.makedirs(a.keluar, exist_ok=True)
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    try:
        hasil = [(k, tm, lukis(t, k, tm, a.sisi)) for k in a.susun.split(",") for tm in a.tema.split(",")]
    except Ditolak as e:
        print("DITOLAK:", e)
        return 2
    for k, tm, (im, rekod) in hasil:
        nama = f"{t['id']}-{k}-{tm}.jpg"
        im.save(os.path.join(a.keluar, nama), quality=95, subsampling=0, dpi=(300, 300), icc_profile=icc)
        print("tulis", nama, im.size)
    with open(os.path.join(a.keluar, f"{t['id']}.rekod.json"), "w", encoding="utf-8") as f:
        json.dump({"enjin": VERSI, "id": t["id"], "judul": t["judul"], "sisi": a.sisi,
                   "susun": {k: sorted(r, key=lambda x: x["no"]) for k, tm, (im, r) in hasil}}, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
