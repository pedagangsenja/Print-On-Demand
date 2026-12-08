#!/usr/bin/env python3
"""Enjin Resipi v1.2 (8 Dis 2026; v1.1 7 Dis): peraturan gaya tetap (resipi) + ayat (design) -> poster dalam 5 nisbah.

DUA jenis fail:
  gaya/<ID>.json    RESIPI = peraturan tetap satu gaya: font setiap peranan, kesan (senget, distress, tebal),
                    huruf besar/kecil, saiz, jarak huruf / kata / baris, jidar, jajaran, susunan slot, had.
  contoh/<ID>.json  DESIGN = ayat sahaja, diletak ke dalam slot resipi. Gaya TIDAK boleh diubah di sini.

Prinsip (kehendak pemilik, 7 Dis 2026):
  1. Peraturan diikat pada TEMPAT (slot / peranan), bukan pada perkataan. Tukar ayat, gaya kekal.
  2. Enjin tidak meneka: nilai yang tiada dalam resipi = RALAT.
  3. Ayat di luar had slot DITOLAK untuk resipi itu; enjin tidak mengubah gaya supaya muat.
  4. Semua ukuran ialah nisbah (bukan piksel). Unit asas = tinggi huruf besar (capH) peranan `unit`,
     ditetapkan sebagai % lebar poster. Jadi satu resipi menjana semua nisbah.

Guna:
  python3 resipi.py jana  <design.json> --keluar <folder> [--nisbah 2:3,4:5] [--skala 0.25] [--png]
  python3 resipi.py semak <design.json>
  python3 resipi.py helaian <design.json> [...] --keluar <fail.jpg>

Tambahan v1.2 (semua pilihan; resipi v1.1 menghasilkan piksel yang sama):
  - peranan `campur`: teks di antara *...* dalam satu baris memakai peranan lain (cth. italik dalam
    baris sebutan definisi). Hanya untuk susun 'terus'. Warna boleh berbeza.
  - peranan jenis 'hiasan': satu glyph (font simbol) sebagai baris sendiri, cth. garis sapuan / hati.
    Medan wajib: font, aksara, warna, putar_darjah, dan SATU daripada saiz_unit / lebar_W.
  - slot `hujung`: {peranan (hiasan), jarak_unit, naik_unit} = hiasan selepas kata terakhir slot.
  - v1.3: hiasan boleh ada `tebal` (pilihan; nisbah saiz font, sama seperti teks).
  - v1.4: kanvas `kiri_x` (pilihan) = blok bermula pada jidar kiri ini (gaya editorial jajar kiri).
  - v1.4: slot boleh ada `jajar` sendiri: kiri / tengah / kanan (dalam lebar blok), cth. perenggan atau nama penulis jajar kanan.
  - slot `geser_W`: anjakan mendatar baris slot (nombor, atau senarai ikut baris) = susunan berperingkat.
  - slot `jarak_masuk`: {gap} atau {pitch} untuk baris pertama slot (ganti jarak peranan>peranan).
  - garis `putar_darjah`: garis condong.
  - kanvas `bawah_y` (ganti pusat_y): blok dijangkar pada bawah (gaya definisi: hujung blok tetap, ayat panjang naik ke atas).
  - jarak `{"dasar": x}`: garis dasar ke garis dasar (x unit), sesuai untuk skrip yang ekornya tidak sekata.

Font TIDAK disimpan dalam repo. Laluan font dalam resipi adalah relatif kepada folder font
(lalai /mnt/project-files/fonts/, atau pemboleh ubah POD_FONTS).
"""
import argparse, hashlib, json, math, os, sys, zlib
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageCms

VERSI = "1.2"
FONTS = os.environ.get("POD_FONTS", "/mnt/project-files/fonts/")
FEAT = ["-liga", "-calt", "-dlig"]
# nisbah -> (lebar px, tinggi px, saiz cetak diwakili) pada 300 DPI
NISBAH = {
    "2:3": (7200, 10800, "24x36 in"),
    "3:4": (5400, 7200, "18x24 in"),
    "4:5": (4800, 6000, "16x20 in (juga 8x10)"),
    "11:14": (3300, 4200, "11x14 in"),
    "A": (7016, 9933, "A1 (siri A, digital)"),
}
TANDA = ".,;:!?"


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def fon(laluan, saiz):
    p = laluan if os.path.isabs(laluan) else os.path.join(FONTS, laluan)
    return ImageFont.truetype(p, saiz)


def caph(f):
    b = f.getbbox("H")
    return b[3] - b[1]


def ink(text, f, track=0, sw=0):
    im = Image.new("L", (int(f.getlength(text) + track * len(text) + f.size * 2), f.size * 3), 0)
    d = ImageDraw.Draw(im)
    x = f.size // 2
    if not track:
        d.text((x, f.size), text, font=f, fill=255, stroke_width=sw, stroke_fill=255, features=FEAT)
    else:
        for c in text:
            d.text((x, f.size), c, font=f, fill=255, stroke_width=sw, stroke_fill=255)
            x += f.getlength(c) + track
    return im


def _kata(text, f, track, sw):
    ws = [ink(w, f, track, sw) for w in text.split()]
    return ws, [w.getbbox() for w in ws]


def lebar_asal(text, f, track, wsp, sw):
    ws, bb = _kata(text, f, track, sw)
    return sum(b[2] - b[0] for b in bb) + wsp * (len(ws) - 1)


def baris_kata(text, f, track, wsp, sw, lebar=None, jmax=1.0):
    """Satu baris disusun kata demi kata (jarak huruf + jarak kata tetap). Justify jika `lebar` diberi."""
    ws, bb = _kata(text, f, track, sw)
    wds = [b[2] - b[0] for b in bb]
    top = min(b[1] for b in bb)
    bot = max(b[3] for b in bb)
    gap = wsp
    if lebar and len(ws) > 1:
        g = (lebar - sum(wds)) / (len(ws) - 1)
        if wsp <= g <= wsp * (1 + jmax):
            gap = g
    tot = int(round(sum(wds) + gap * (len(ws) - 1)))
    im = Image.new("L", (tot, bot - top), 0)
    x = 0
    for w, b, wd in zip(ws, bb, wds):
        im.paste(w.crop((b[0], top, b[2], bot)), (int(round(x)), 0))
        x += wd + gap
    return im


def bahagi_campur(t):
    """'a *b* c' -> [('a ', 0), ('b', 1), (' c', 0)]: 0 = peranan asal, 1 = peranan campur."""
    return [(x, i % 2) for i, x in enumerate(t.split("*")) if x]


def ink_campur(runs, fonts, sws):
    """Satu baris beberapa font, garis dasar sama. Pulangkan (gabungan, [lapisan setiap font], garis dasar)."""
    big = max(f.size for f in fonts)
    wc = int(sum(fonts[i].getlength(t, features=FEAT) for t, i in runs) + big * 2)
    lap = [Image.new("L", (wc, big * 3), 0) for _ in fonts]
    x, base = big // 2, big * 2
    for t, i in runs:
        ImageDraw.Draw(lap[i]).text((x, base), t, font=fonts[i], fill=255, anchor="ls",
                                    stroke_width=sws[i], stroke_fill=255, features=FEAT)
        x += fonts[i].getlength(t, features=FEAT)
    g = lap[0]
    for m in lap[1:]:
        g = ImageChops.lighter(g, m)
    b = g.getbbox()
    return g.crop(b), [m.crop(b) for m in lap], base - b[1]


def ink_hiasan(p, U, W):
    """Satu glyph hiasan, saiz ikut tinggi dakwat (saiz_unit x U) atau lebar (lebar_W x W)."""
    im = ink(p["aksara"], fon(p["font"], 400))
    b = im.getbbox()
    k = W * p["lebar_W"] / (b[2] - b[0]) if "lebar_W" in p else U * p["saiz_unit"] / (b[3] - b[1])
    sz = max(8, int(400 * k))
    im = ink(p["aksara"], fon(p["font"], sz), sw=max(1, int(sz * p["tebal"])) if p.get("tebal") else 0)  # v1.3: tebal pilihan
    im = im.crop(im.getbbox())
    if p["putar_darjah"]:
        im = im.rotate(p["putar_darjah"], resample=Image.BICUBIC, expand=True)
        im = im.crop(im.getbbox())
    return im


class Tolak(Exception):
    """Ayat tidak mematuhi had resipi (design ditolak untuk resipi ini)."""


class RalatResipi(Exception):
    """Resipi tidak lengkap atau tidak sah."""


SINI = os.path.dirname(os.path.abspath(__file__))
W_KANVAS = ["latar", "dakwat", "pusat_y", "had_lebar", "had_tinggi", "skala_muat_min"]
W_TEKS = ["font", "huruf", "susun", "tebal", "senget_darjah", "distress", "warna"]


def gabung(asas, tindih):
    """Gabung kamus secara mendalam (tindihan peraturan ikut nisbah, ditulis dalam resipi)."""
    out = dict(asas)
    for k, v in (tindih or {}).items():
        out[k] = gabung(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def sahkan(r):
    """Resipi mesti lengkap. Tiada nilai lalai: apa-apa yang tiada = ralat."""
    e = []
    for k in ["id", "nama", "versi", "kanvas", "unit", "optik", "jajar", "peranan", "jarak", "susunan",
              "peraturan_kata", "nisbah_wajib"]:
        if k not in r:
            e.append(f"medan '{k}' tiada")
    if e:
        raise RalatResipi("; ".join(e))
    e += [f"kanvas.{k} tiada" for k in W_KANVAS if k not in r["kanvas"] and not (k == "pusat_y" and "bawah_y" in r["kanvas"])]
    if r["jajar"] not in ("tengah", "kiri"):
        e.append("jajar mesti 'tengah' atau 'kiri'")
    for n, p in r["peranan"].items():
        if p.get("jenis") == "garis":
            e += [f"peranan {n}: '{k}' tiada" for k in ["lebar_W", "tebal_unit", "warna"] if k not in p]
            continue
        if p.get("jenis") == "hiasan":
            e += [f"peranan {n}: '{k}' tiada" for k in ["font", "aksara", "warna", "putar_darjah"] if k not in p]
            if ("saiz_unit" in p) == ("lebar_W" in p):
                e.append(f"peranan {n}: hiasan perlu SATU sahaja: saiz_unit atau lebar_W")
            continue
        if "campur" in p and (p["campur"] not in r["peranan"] or p.get("susun") != "terus"):
            e.append(f"peranan {n}: campur mesti nama peranan, dan hanya untuk susun 'terus'")
        e += [f"peranan {n}: '{k}' tiada" for k in W_TEKS if k not in p]
        if ("tinggi_caps_pctW" in p) == ("saiz_unit" in p):
            e.append(f"peranan {n}: beri SATU sahaja: tinggi_caps_pctW atau saiz_unit")
        if p.get("huruf") not in ("besar", "kecil", "asal"):
            e.append(f"peranan {n}: huruf mesti besar / kecil / asal")
        if p.get("susun") == "kata":
            e += [f"peranan {n}: '{k}' tiada" for k in ["track_em", "jarak_kata_capH", "justify", "lebar_maks_W"] if k not in p]
        elif p.get("susun") == "terus":
            e += [f"peranan {n}: '{k}' tiada" for k in ["had_lebar_W", "kecil_min"] if k not in p]
        else:
            e.append(f"peranan {n}: susun mesti 'kata' atau 'terus'")
        d = p.get("distress")
        if d is not None:
            e += [f"peranan {n}: distress.{k} tiada" for k in ["kekuatan", "butir_unit"] if k not in d]
    if r["unit"] not in r["peranan"] or "tinggi_caps_pctW" not in r["peranan"].get(r["unit"], {}):
        e.append("unit mesti nama peranan yang ada tinggi_caps_pctW")
    slot = set()
    for sl in r["susunan"]:
        e += [f"slot: '{k}' tiada" for k in ["slot", "peranan", "baris_min", "baris_maks"] if k not in sl]
        if sl.get("peranan") not in r["peranan"]:
            e.append(f"slot {sl.get('slot')}: peranan tidak dikenali")
        if "hujung" in sl and r["peranan"].get(sl["hujung"].get("peranan"), {}).get("jenis") != "hiasan":
            e.append(f"slot {sl.get('slot')}: hujung.peranan mesti peranan jenis hiasan")
        if "hujung" in sl:
            e += [f"slot {sl.get('slot')}: hujung.{k} tiada" for k in ["jarak_unit", "naik_unit"] if k not in sl["hujung"]]
        if sl.get("jajar", "kiri") not in ("kiri", "tengah", "kanan"):
            e.append(f"slot {sl.get('slot')}: jajar mesti kiri / tengah / kanan")
        if sl.get("slot") in slot:
            e.append(f"slot {sl.get('slot')} berulang")
        slot.add(sl.get("slot"))
    for n in r["nisbah_wajib"]:
        if n not in NISBAH:
            e.append(f"nisbah_wajib: '{n}' tidak dikenali")
    if e:
        raise RalatResipi(f"resipi {r.get('id')}: " + "; ".join(e))


def muat(laluan_design):
    """Baca design + resipinya. Pulangkan (design, resipi)."""
    d = json.load(open(laluan_design))
    for k in ["id", "resipi", "teks"]:
        if k not in d:
            raise RalatResipi(f"design: medan '{k}' tiada")
    for asas in [os.path.dirname(os.path.abspath(laluan_design)), os.path.join(SINI, "gaya")]:
        for p in [os.path.join(asas, d["resipi"] + ".json"), os.path.join(asas, "..", "gaya", d["resipi"] + ".json")]:
            if os.path.exists(p):
                r = json.load(open(p))
                sahkan(r)
                return d, r
    raise RalatResipi(f"resipi '{d['resipi']}' tidak dijumpai")


def cap_resipi(r):
    return hashlib.sha1(json.dumps(r, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def susun_baris(r, teks):
    """Letak ayat ke dalam slot ikut susunan resipi. Pulangkan [(peranan, teks, slot)]."""
    lebih = set(teks) - {sl["slot"] for sl in r["susunan"]}
    if lebih:
        raise Tolak(f"slot tidak wujud dalam resipi: {sorted(lebih)}")
    out = []
    for sl in r["susunan"]:
        L = teks.get(sl["slot"], [])
        if isinstance(L, str):
            L = [L]
        if not sl["baris_min"] <= len(L) <= sl["baris_maks"]:
            raise Tolak(f"slot '{sl['slot']}': {len(L)} baris, resipi benarkan {sl['baris_min']}-{sl['baris_maks']}")
        p = r["peranan"][sl["peranan"]]
        for t in L:
            if p.get("jenis") in ("garis", "hiasan"):
                out.append((sl["peranan"], "", sl["slot"]))
                continue
            if not t.strip():
                raise Tolak(f"slot '{sl['slot']}': baris kosong")
            if "kata_maks" in sl and len(t.replace("*", "").split()) > sl["kata_maks"]:
                raise Tolak(f"slot '{sl['slot']}': '{t}' = {len(t.split())} perkataan, had {sl['kata_maks']}")
            t = t.upper() if p["huruf"] == "besar" else t.lower() if p["huruf"] == "kecil" else t
            out.append((sl["peranan"], t, sl["slot"]))
    return out


_BUTIR = {}


def kesan_distress(im, U, d, benih):
    """Hakis dakwat dengan butiran rawak tetap (benih sama = corak sama pada semua nisbah)."""
    import numpy as np
    if benih not in _BUTIR:
        _BUTIR[benih] = np.random.default_rng(benih).random((400, 1200))
    sel = max(1.0, U * d["butir_unit"])
    h, w = min(400, int(im.height / sel) + 2), min(1200, int(im.width / sel) + 2)
    g = Image.fromarray((_BUTIR[benih][:h, :w] * 255).astype("uint8"))
    g = g.resize((int(w * sel), int(h * sel)), Image.BICUBIC).crop((0, 0, im.width, im.height))
    had = int(255 * d["kekuatan"])
    return ImageChops.multiply(im, g.point(lambda v: 255 if v >= had else 0))


def kesan_senget(im, darjah):
    k = math.tan(math.radians(darjah))
    nw = im.width + int(abs(k) * im.height)
    return im.transform((nw, im.height), Image.AFFINE, (1, k, -k * im.height if k > 0 else 0, 0, 1, 0), Image.BICUBIC)


def render(r, design, W, H, nisbah=None):
    """Pulangkan (gambar RGB, rekod ukuran). Naikkan Tolak jika ayat melanggar had resipi."""
    r = gabung(r, (r.get("nisbah") or {}).get(nisbah)) if nisbah else r
    kv, P, J = r["kanvas"], r["peranan"], r["jarak"]
    latar, dakwat = kv["latar"], kv["dakwat"]
    baris = susun_baris(r, design["teks"])

    def saiz_caps(p):
        return int(round(400 * p["tinggi_caps_pctW"] / 100 * W / caph(fon(p["font"], 400))))

    U = caph(fon(P[r["unit"]]["font"], saiz_caps(P[r["unit"]])))  # unit asas (px)

    # 1. saiz font setiap peranan
    F = {}
    for k, p in P.items():
        if p.get("jenis") in ("garis", "hiasan"):
            continue
        kecil = 1.0
        if "tinggi_caps_pctW" in p:
            sz = saiz_caps(p)
        else:
            sz0 = sz = int(U * p["saiz_unit"])
            f0 = fon(p["font"], 400)
            for kk, t, _ in baris:
                if kk == k:
                    bb = ink(t.replace("*", ""), f0).getbbox()
                    sz = min(sz, int(400 * W * p["had_lebar_W"] / (bb[2] - bb[0])))
            kecil = sz / sz0
            if kecil < p["kecil_min"]:
                raise Tolak(f"peranan '{k}': teks terlalu panjang, perlu dikecilkan ke {kecil:.2f} "
                            f"(had resipi {p['kecil_min']})")
        f = fon(p["font"], sz)
        F[k] = dict(f=f, sz=sz, sw=max(1, int(sz * p["tebal"])) if p["tebal"] else 0, kata=p["susun"] == "kata",
                    track=int(sz * p["track_em"]) if p["susun"] == "kata" else 0,
                    wsp=int(caph(f) * p["jarak_kata_capH"]) if p["susun"] == "kata" else 0, kecil=round(kecil, 3))

    # 2. gambar setiap baris + kesan
    jw = {k: max(lebar_asal(t, F[k]["f"], F[k]["track"], F[k]["wsp"], F[k]["sw"]) for kk, t, _ in baris if kk == k)
          for k, p in P.items() if p.get("justify") and any(kk == k for kk, _, _ in baris)}
    def warna(k):
        return dakwat if P[k]["warna"] == "dakwat" else P[k]["warna"]

    rows, lapis, dasar = [], [], []  # lapis: None atau {warna: topeng}; dasar: garis dasar (campur sahaja)
    for i, (k, t, sl) in enumerate(baris):
        p = P[k]
        lapis.append(None)
        dasar.append(None)
        if p.get("jenis") == "garis":
            im = Image.new("L", (int(W * p["lebar_W"]), max(1, int(round(U * p["tebal_unit"])))), 255)
            if p.get("putar_darjah"):
                im = im.rotate(p["putar_darjah"], resample=Image.BICUBIC, expand=True)
                im = im.crop(im.getbbox())
            rows.append(im)
            dasar[-1] = im.height
            continue
        if p.get("jenis") == "hiasan":
            rows.append(ink_hiasan(p, U, W))
            dasar[-1] = rows[-1].height
            continue
        lp = None
        if "campur" in p and "*" in t:
            k2 = p["campur"]
            im, lp, dasar[-1] = ink_campur(bahagi_campur(t), [F[k]["f"], F[k2]["f"]], [F[k]["sw"], F[k2]["sw"]])
            lp = list(zip([warna(k), warna(k2)], lp))
        elif F[k]["kata"]:
            im = baris_kata(t, F[k]["f"], F[k]["track"], F[k]["wsp"], F[k]["sw"], jw.get(k), p.get("jmax", 1.0))
            f = F[k]["f"]
            dasar[-1] = f.size + f.getmetrics()[0] - min(b[1] for b in _kata(t, f, F[k]["track"], F[k]["sw"])[1])
            if im.width > W * p["lebar_maks_W"]:
                raise Tolak(f"slot '{sl}': baris '{t}' = {im.width / W:.2f} lebar poster, had {p['lebar_maks_W']}")
        else:
            im = ink(t, F[k]["f"], 0, F[k]["sw"])
            b = im.getbbox()
            im = im.crop(b)
            dasar[-1] = F[k]["f"].size + F[k]["f"].getmetrics()[0] - b[1]
        if p["senget_darjah"]:
            im = kesan_senget(im, p["senget_darjah"])
            lp = lp and [(c, kesan_senget(m, p["senget_darjah"])) for c, m in lp]
        if p["distress"]:
            benih = zlib.crc32(f"{design['id']}|{i}".encode())
            im = kesan_distress(im, U, p["distress"], benih)
            lp = lp and [(c, kesan_distress(m, U, p["distress"], benih)) for c, m in lp]
        if lp:
            d_ = {}
            for c, m in lp:
                d_[c] = ImageChops.lighter(d_[c], m) if c in d_ else m
            lapis[-1] = d_
        rows.append(im)

    # 2b. hiasan hujung slot (cth. hati selepas kata terakhir); baris asal kekal sebagai kotak jarak
    S = {sl["slot"]: sl for sl in r["susunan"]}
    atas = [0] * len(rows)  # piksel hiasan yang naik melebihi bahagian atas baris asal
    tinggi = [im.height for im in rows]
    for i, (k, t, sl) in enumerate(baris):
        h = S[sl].get("hujung")
        if not h or (i + 1 < len(baris) and baris[i + 1][2] == sl):
            continue
        im, bl = rows[i], dasar[i]
        o = ink_hiasan(P[h["peranan"]], U, W)
        ox_, oy_ = im.width + int(U * h["jarak_unit"]), int(bl - U * h["naik_unit"] - o.height)
        sh = max(0, -oy_)
        nw, nh = ox_ + o.width, max(im.height, oy_ + o.height) + sh
        lay = {}
        for c, m in (lapis[i] or {warna(k): im}).items():
            lay.setdefault(c, Image.new("L", (nw, nh), 0)).paste(m, (0, sh))
        c2 = warna(h["peranan"])
        lay.setdefault(c2, Image.new("L", (nw, nh), 0))
        lay[c2] = ImageChops.lighter(lay[c2], Image.new("L", (nw, nh), 0))
        lay[c2].paste(255, (ox_, oy_ + sh), o)
        g = Image.new("L", (nw, nh), 0)
        for m in lay.values():
            g = ImageChops.lighter(g, m)
        rows[i], lapis[i], atas[i] = g, lay, sh

    # 3. kedudukan menegak (pitch = atas ke atas; gap = bawah ke atas), dalam unit
    pos, y, prev, ptop = [], 0, None, 0
    for i, ((k, t, sl), im) in enumerate(zip(baris, rows)):
        if prev is None:
            top = 0
        else:
            j = J.get(prev + ">" + k)
            if "jarak_masuk" in S[sl] and baris[i - 1][2] != sl:
                j = S[sl]["jarak_masuk"]
            if j is None:
                raise RalatResipi(f"resipi {r['id']}: jarak '{prev}>{k}' tiada")
            if "dasar" in j:  # garis dasar ke garis dasar
                top = ptop + dasar[i - 1] + U * j["dasar"] - dasar[i]
            else:
                top = ptop + U * j["pitch"] if "pitch" in j else y + U * j["gap"]
        pos.append(top)
        ptop, y, prev = top, top + tinggi[i], k
    pos = [p_ - a for p_, a in zip(pos, atas)]
    ymin = min(0, min(pos))
    pos = [p_ - ymin for p_ in pos]
    bw, bh = max(im.width for im in rows), int(max(y - ymin, max(p_ + im.height for p_, im in zip(pos, rows))))

    # 4. anjakan optik + jajaran
    jajar, offs = r["jajar"], []
    for (k, t, _), im in zip(baris, rows):
        dx = 0
        if P[k].get("jenis") not in ("garis", "hiasan") and r["optik"] and jajar == "tengah":
            if F[k]["kata"] and t[-1] in TANDA:  # tanda baca tergantung
                dx = int((F[k]["f"].getlength(t[-1]) + F[k]["track"]) / 2)
            elif not F[k]["kata"]:  # tengah optik = purata kotak + pusat jisim dakwat
                import numpy as np
                a = np.asarray(im).astype(float)
                cx = (a.sum(0) * np.arange(im.width)).sum() / max(a.sum(), 1)
                dx = -int(round((cx - im.width / 2) * 0.5))
        offs.append(dx)
    nslot = {}
    for i, (k, t, sl) in enumerate(baris):
        g = S[sl].get("geser_W", 0)
        n_ = nslot[sl] = nslot.get(sl, -1) + 1
        offs[i] += int(round(W * (g[min(n_, len(g) - 1)] if isinstance(g, list) else g)))
    def _x(im, sl):  # v1.4: slot boleh ada `jajar` sendiri (kiri / tengah / kanan) dalam blok
        j_ = S[sl].get("jajar", jajar)
        return (bw - im.width) // 2 if j_ == "tengah" else (bw - im.width if j_ == "kanan" else 0)
    x0 = [_x(im, sl) + dx for im, dx, (_, _, sl) in zip(rows, offs, baris)]
    pad = -min(min(0, x) for x in x0)
    bw = max(bw, max(x + im.width for x, im in zip(x0, rows))) + pad

    # 5. blok (satu topeng setiap warna), semak muat, tampal
    topeng = {}
    for (k, t, _), im, x, p_, lp in zip(baris, rows, x0, pos, lapis):
        for c, m in (lp or {warna(k): im}).items():
            topeng.setdefault(c, Image.new("L", (bw, bh), 0)).paste(255, (x + pad, int(p_)), m)
    s = min(1, W * kv["had_lebar"] / bw, H * kv["had_tinggi"] / bh)
    if s < kv["skala_muat_min"]:
        raise Tolak(f"blok tidak muat: perlu dikecilkan ke {s:.2f} (had resipi {kv['skala_muat_min']}); "
                    f"blok {bw / W:.2f} lebar x {bh / H:.2f} tinggi poster")
    if s < 1:
        topeng = {c: m.resize((int(bw * s), int(bh * s)), Image.LANCZOS) for c, m in topeng.items()}
    Bw, Bh = next(iter(topeng.values())).size
    cv = Image.new("RGB", (W, H), rgb(latar))
    ox = int(W * kv["kiri_x"]) if "kiri_x" in kv else (W - Bw) // 2  # v1.4: kiri_x = blok dijangkar pada jidar kiri
    oy = (int(H * kv["bawah_y"]) - Bh if "bawah_y" in kv else int(H * kv["pusat_y"]) - Bh // 2)
    for c, m in topeng.items():
        cv.paste(rgb(c), (ox, oy), m)

    rekod = dict(
        px=[W, H], skala_muat=round(s, 3), unit_px=round(U * s, 1),
        blok=dict(lebar_W=round(Bw / W, 3), tinggi_H=round(Bh / H, 3),
                  jidar_kiri_kanan_W=round(ox / W, 3), jidar_atas_H=round(oy / H, 3),
                  jidar_bawah_H=round((H - oy - Bh) / H, 3), **({"jidar_kanan_W": round((W - ox - Bw) / W, 3)} if "kiri_x" in kv else {})),
        font={k: dict(font=P[k]["font"], saiz_px=round(v["sz"] * s), saiz_pt=round(v["sz"] * s / 300 * 72, 1),
                      tinggi_caps_pctW=round(caph(v["f"]) * s / W * 100, 2), tebal_px=v["sw"],
                      dikecilkan=v["kecil"]) for k, v in F.items()},
        hiasan={k: dict(font=p["font"], aksara=p["aksara"]) for k, p in P.items() if p.get("jenis") == "hiasan"},
        baris=[[sl, k, t] for k, t, sl in baris],
    )
    return cv, rekod


def semak(r, design, rekod_nisbah):
    """Semakan automatik selepas jana. Pulangkan senarai (tahap, mesej); tahap = GAGAL / AMARAN / OK."""
    out = []
    baris = susun_baris(r, design["teks"])
    P = r["peranan"]
    for k, p in P.items():
        if p.get("jenis") in ("garis", "hiasan"):
            continue
        f = fon(p["font"], 200)
        tiada = bytes(f.getmask("￿"))
        teks = "".join(x for kk, t, _ in baris if kk == k for x, j in bahagi_campur(t) if j == 0)
        teks += "".join(x for kk, t, _ in baris if P[kk].get("campur") == k for x, j in bahagi_campur(t) if j == 1)
        hilang = sorted({c for c in teks if not c.isspace() and
                         (f.getmask(c).getbbox() is None or bytes(f.getmask(c)) == tiada)})
        if hilang:
            out.append(("GAGAL", f"peranan '{k}': font tiada huruf {hilang}"))
    for n, rk in rekod_nisbah.items():
        b = rk["blok"]
        if min(b["jidar_kiri_kanan_W"], b["jidar_atas_H"], b["jidar_bawah_H"]) < 0.05:
            out.append(("GAGAL", f"{n}: jidar kurang 5%"))
        if rk["skala_muat"] < 1:
            out.append(("AMARAN", f"{n}: blok dikecilkan ke {rk['skala_muat']} (dalam had resipi)"))
        kecil = min(v["tinggi_caps_pctW"] for v in rk["font"].values())
        if kecil * 3.75 < 6:  # tinggi huruf besar pada skrin telefon lebar 375 px
            out.append(("AMARAN", f"{n}: huruf terkecil hanya {kecil * 3.75:.1f} px pada skrin 375 px"))
    return out or [("OK", "semua semakan lulus")]


def _srgb():
    return ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()


def nama_fail(rid, n, W, H, ext):
    return f"{rid}_{n.replace(':', 'x')}_{W}x{H}.{ext}"


def jana(design, r, keluar, nisbah=None, skala=1.0, png=False):
    """Jana semua nisbah wajib. Jika SATU nisbah ditolak, seluruh design ditolak (tiada fail ditulis)."""
    hasil = {}
    for n in nisbah or r["nisbah_wajib"]:
        W, H, cetak = NISBAH[n]
        W, H = int(W * skala), int(H * skala)
        im, rk = render(r, design, W, H, n)
        rk["saiz_cetak"] = cetak
        hasil[n] = (im, rk, W, H)
    os.makedirs(keluar, exist_ok=True)
    rek = {}
    for n, (im, rk, W, H) in hasil.items():
        fail = nama_fail(design["id"], n, W, H, "png" if png else "jpg")
        kw = dict(dpi=(300 * skala, 300 * skala), icc_profile=_srgb())
        if not png:
            kw.update(quality=95, subsampling=0)
        im.save(os.path.join(keluar, fail), **kw)
        rk["fail"] = fail
        rek[n] = rk
    out = dict(id=design["id"], resipi=r["id"], resipi_versi=r["versi"], resipi_cap=cap_resipi(r),
               gaya=r["nama"], teks=design["teks"], enjin="resipi v" + VERSI, nisbah=rek,
               semakan=[list(x) for x in semak(r, design, rek)])
    json.dump(out, open(os.path.join(keluar, design["id"] + ".rekod.json"), "w"), indent=1, ensure_ascii=False)
    return out


def helaian(pasangan, keluar, tinggi=700):
    """Satu gambar banding: setiap baris = satu design, setiap lajur = satu nisbah (skala kecil)."""
    baris = []
    for d, r in pasangan:
        ims = []
        for n in r["nisbah_wajib"]:
            W, H, _ = NISBAH[n]
            k = tinggi * 2 / H  # jana pada 2x kemudian kecilkan
            try:
                im = render(r, d, int(W * k), int(H * k), n)[0].resize((int(W * k / 2), tinggi), Image.LANCZOS)
            except Tolak as e:
                im = Image.new("RGB", (int(W * k / 2), tinggi), "#f3d6d6")
                ImageDraw.Draw(im).multiline_text((20, 20), "DITOLAK\n" + "\n".join(
                    str(e)[i:i + 34] for i in range(0, len(str(e)), 34)), fill="#a00", font=ImageFont.load_default(22))
            ims.append((n, im))
        baris.append((d["id"] + "  [" + r["id"] + "]", ims))
    g, lab = 30, 46
    lw = max(sum(im.width for _, im in ims) + g * (len(ims) + 1) for _, ims in baris)
    sh = Image.new("RGB", (lw, (tinggi + lab + g) * len(baris) + g), "#d9d4cc")
    d_ = ImageDraw.Draw(sh)
    lf = ImageFont.load_default(24)
    y = g
    for rid, ims in baris:
        x = g
        for n, im in ims:
            d_.text((x, y), f"{rid}  {n}", fill="#222", font=lf)
            sh.paste(im, (x, y + lab))
            x += im.width + g
        y += tinggi + lab + g
    sh.save(keluar, quality=90)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("jana"); a.add_argument("design"); a.add_argument("--keluar", required=True)
    a.add_argument("--nisbah"); a.add_argument("--skala", type=float, default=1.0); a.add_argument("--png", action="store_true")
    b = sp.add_parser("semak"); b.add_argument("design")
    c = sp.add_parser("helaian"); c.add_argument("design", nargs="+"); c.add_argument("--keluar", required=True)
    g = ap.parse_args()
    try:
        if g.cmd == "helaian":
            helaian([muat(p) for p in g.design], g.keluar)
            return
        d, r = muat(g.design)
        if g.cmd == "jana":
            sem = jana(d, r, g.keluar, g.nisbah.split(",") if g.nisbah else None, g.skala, g.png)["semakan"]
        else:
            sem = semak(r, d, {n: render(r, d, NISBAH[n][0] // 8, NISBAH[n][1] // 8, n)[1] for n in r["nisbah_wajib"]})
    except Tolak as e:
        print("DITOLAK", e)
        sys.exit(2)
    except RalatResipi as e:
        print("RALAT RESIPI", e)
        sys.exit(3)
    for t, m in sem:
        print(t, m)
    if any(t == "GAGAL" for t, _ in sem):
        sys.exit(1)


if __name__ == "__main__":
    main()
