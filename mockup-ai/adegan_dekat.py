"""300 mockup DEKAT cahaya keemasan berkabus (D001-D300, 28 Dis 2026): poster ~46% gambar, matahari rendah, hutan berkabus di tingkap sisi.

Azim 28 Dis 1:13 PM: "create yang mockup yang kira kira 46% dari gambar, perlu 300 lagi, jangan lupa QC". Gaya = K01-K06 (adegan_kabus.py).
Setiap baris = warna dinding x tapak x barang x cahaya x sisi tingkap yang tidak berulang. Lakaran disemak: barang tidak boleh menutup bingkai.
  python adegan_dekat.py bina            susun semula dekat300.json
  python adegan_dekat.py D001,D002 f.jpg helaian lakaran
"""
import collections
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import jauh
from jauh import BOUCLE, KRIM, LINEN, OAK, OAKG, PUTIH, WALNUT, almari, b, bantal, bulat, bunga, cawan, k, malas, meja, pasu, sofa

C, H_, G = "kayu cerah", "hitam", "kayu gelap"
jauh.LENSA.update({z: 2.1 for z in jauh.LENSA})
DINDING = {  # rgb, nama Inggeris, label, kuota
    "gading": ((232, 214, 182), "warm ivory plaster", "Krim", 30), "madu": ((214, 180, 132), "warm honey beige plaster", "Coklat muda", 26), "krim": ((238, 224, 198), "soft cream limewash", "Krim", 24),
    "linen": ((214, 201, 180), "natural linen beige", "Coklat muda", 20), "hutan": ((66, 86, 68), "deep forest green", "Hijau", 34), "lumut": ((116, 118, 80), "muted moss green", "Hijau", 28),
    "zaitun": ((140, 141, 100), "soft olive green", "Hijau", 22), "webster": ((104, 130, 100), "classic medium green", "Hijau", 18), "sage": ((178, 188, 160), "soft sage green", "Hijau", 22),
    "celery": ((214, 214, 168), "pale celery green", "Hijau", 10), "terakota": ((204, 144, 114), "faded terracotta plaster", "Terakota", 20), "aprikot": ((226, 176, 138), "muted apricot plaster", "Pic", 14),
    "tan": ((190, 152, 114), "warm tan plaster", "Coklat muda", 14), "mocha": ((134, 106, 84), "warm mocha brown", "Coklat", 10), "ros": ((210, 168, 154), "dusty rose plaster", "Pink", 8),
}
assert sum(v[3] for v in DINDING.values()) == 300
SAIZ = {"24x36": 96, "18x24": 86, "16x20": 72, "11x14": 28, "8x10": 18}
CAHAYA = {"jeriji": 130, "arka": 60, "jalur": 60, "senja": 50}
LUAS = {"24x36": .46, "18x24": .46, "16x20": .46, "11x14": .45, "8x10": .44}
TONA = ((.80, .79, .74), (1.10, 1.02, .86))
KACA = [(38, 60, 42), (66, 92, 60), (122, 134, 82), (218, 190, 118)]
TERA, TAN, ZAITUN, KARAT, DAUN, EUKA = (176, 112, 78), (168, 112, 72), (112, 124, 84), (166, 92, 60), (70, 98, 58), (138, 152, 104)
BATU, LEMON, OREN, TEMBAGA = (190, 160, 124), (236, 200, 88), (222, 142, 78), (196, 154, 92)

# ---------------------------------------------------------------- tapak: (benda, ayat) ; y = tinggi permukaan, L = separuh lebar nampak (cm)


def tapak(nama, y, L, r):
    j = L * 1.6
    if nama == "kabinet walnut":
        return almari(-j, j, y, WALNUT, 38, 4, 1, kaki=max(2, y * .15)), "a low walnut sideboard. All drawers and doors are plain without text", 38
    if nama == "kabinet oak":
        return almari(-j, j, y, OAKG, 38, 4, 1, kaki=max(2, y * .15)), "a low light oak sideboard. All drawers and doors are plain without text", 38
    if nama == "meja kayu":
        return meja(-j, j, OAKG, y, 44), "a simple rustic oak table with a thick worn wooden top", 44
    if nama == "meja walnut":
        return meja(-j, j, WALNUT, y, 42), "a simple walnut table with one straight front edge", 42
    if nama == "bangku":
        return k(-j, j, y - 6, y, 0, 38, OAKG) + k(-j + 6, -j + 14, 0, y - 6, 4, 34, OAKG) + k(j - 14, j - 6, 0, y - 6, 4, 34, OAKG), "a long rustic oak bench with a thick worn wooden seat", 38
    if nama == "kaunter":
        return k(-j, j, 0, y - 4, 0, 44, (150, 160, 128)) + k(-j, j, y - 4, y, 0, 46, OAK), "a light oak kitchen counter with plain sage green cabinets below", 46
    if nama == "rak":
        return k(-j, j, y - 3.4, y, 0, 20, OAKG), "one long thick rustic oak wall shelf with one straight level front edge", 20
    if nama == "tebing":
        return k(-j, j, 0, y, 0, 24, (236, 226, 206)), "a plain cream plaster ledge that runs level across the whole picture", 24
    raise KeyError(nama)


RATA = {"kabinet walnut": "a plain walnut sideboard top", "kabinet oak": "a plain light oak sideboard top", "meja kayu": "a thick worn rustic oak table top", "meja walnut": "a smooth walnut table top", "bangku": "a thick worn oak bench seat",
        "kaunter": "a plain light oak kitchen counter top", "rak": "a deep thick rustic oak shelf"}
# barang: (lebar jejari cm, tinggi cm, benda(x, z, y), ayat)
BARANG = {
    "pakis": (13, 25, lambda x, z, y: b(x, y, z, [(-4.6, 0), (4.6, 0), (6, 10), (-6, 10)], TERA) + [("d", (x, y + 17, z), (12, 8), DAUN)], "a small leafy fern in a terracotta pot"),
    "euka": (10, 32, lambda x, z, y: bunga(x, z, y, EUKA, 5, 14, KRIM, 9, 9), "a cream ceramic vase with fresh green eucalyptus stems"),
    "zaitun": (10, 33, lambda x, z, y: bunga(x, z, y, (120, 132, 92), 5, 15, BATU, 9, 9), "a rough stoneware vase with a few olive branches"),
    "mawar": (8, 24, lambda x, z, y: bunga(x, z, y, (248, 240, 226), 4.4, 11, PUTIH, 7.5, 6.5), "a white ceramic vase with a short full bunch of white roses"),
    "tulip": (8, 24, lambda x, z, y: bunga(x, z, y, (240, 190, 150), 4.4, 11, KRIM, 7.5, 6.5), "a cream ceramic vase with a short full bunch of peach tulips"),
    "herba": (6, 15, lambda x, z, y: b(x, y, z, [(-3, 0), (3, 0), (3.8, 6.5), (-3.8, 6.5)], TERA) + [("d", (x, y + 10, z), (5.4, 4.2), DAUN)], "a very small green herb plant in a terracotta pot"),
    "cawan": (5, 8, lambda x, z, y: cawan(x, z, y, KRIM, 4.4, 8), "one cream ceramic cup"),
    "teko": (9, 14, lambda x, z, y: b(x, y, z, [(-7, 0), (7, 0), (6, 11), (-6, 11)], BATU) + bulat(x, y + 12, z, 1.6, 1.4, BATU), "a small stoneware teapot"),
    "buku": (13, 3, lambda x, z, y: k(x - 12, x + 12, y, y + 2.6, z - 8, z + 8, LINEN), "one large closed plain linen notebook without any text"),
    "lilin": (4, 9, lambda x, z, y: b(x, y, z, [(-3.4, 0), (3.4, 0), (3.4, 8.4), (-3.4, 8.4)], KRIM), "one plain cream pillar candle"),
    "lemon": (11, 11, lambda x, z, y: sum((bulat(x + d, y + 7.5 + e, z, 3.6, 3.2, LEMON) for d, e in ((-5, 0), (4.6, 0), (0, 1.8))), []) + b(x, y, z, [(-5, 0), (5, 0), (10, 7.4), (-10, 7.4)], OAKG), "a small wooden bowl of lemons"),
    "oren": (11, 11, lambda x, z, y: sum((bulat(x + d, y + 7.5 + e, z, 3.8, 3.5, OREN) for d, e in ((-5, 0), (4.6, 0), (0, 1.8))), []) + b(x, y, z, [(-5, 0), (5, 0), (10, 7.4), (-10, 7.4)], KRIM), "a cream ceramic bowl of oranges"),
    "pasu": (6, 15, lambda x, z, y: pasu(x, z, y, 5.4, 15, BATU), "one small empty stoneware vase"),
    "mangkuk": (7, 6, lambda x, z, y: b(x, y, z, [(-3.4, 0), (3.4, 0), (6.6, 6), (-6.6, 6)], KRIM), "one small empty cream ceramic bowl"),
    "lampu": (10, 34, lambda x, z, y: jauh.lampu(x, z, y, 34, KRIM, (246, 228, 190), 9.5), "a small cream ceramic table lamp with a linen shade"),
    "tuala": (12, 7, lambda x, z, y: k(x - 11, x + 11, y, y + 6, z - 8, z + 8, LINEN, 3), "a neatly folded natural linen cloth"),
    "cawan tera": (5, 8, lambda x, z, y: cawan(x, z, y, TERA, 4.4, 8), "one terracotta cup"),
    "cawan hijau": (5, 8, lambda x, z, y: cawan(x, z, y, ZAITUN, 4.4, 8), "one moss green glazed ceramic cup"),
    "mangkuk kayu": (7, 5, lambda x, z, y: b(x, y, z, [(-4, 0), (4, 0), (6.6, 5), (-6.6, 5)], OAKG), "one small empty wooden bowl"),
    "pir": (7, 9, lambda x, z, y: sum((bulat(x + d, y + 3.6, z, 3.4, 3.6, (188, 176, 92)) + bulat(x + d, y + 7.4, z, 1.7, 2., (188, 176, 92)) for d in (-3.7, 3.7)), []), "two ripe green pears side by side"),
    "kon": (7, 6, lambda x, z, y: sum((bulat(x + d, y + 3., z, 3.2, 3., (120, 84, 56)) for d in (-3.6, 3.6)), []), "two brown pine cones side by side"),
    "botol": (3, 12, lambda x, z, y: b(x, y, z, [(-2.8, 0), (2.8, 0), (2.8, 8), (1.1, 9.6), (1.1, 12), (-1.1, 12), (-1.1, 9.6), (-2.8, 8)], (150, 92, 40)), "one small empty amber glass bottle"),
    "tealight": (4, 7, lambda x, z, y: b(x, y, z, [(-3.4, 0), (3.4, 0), (3.6, 6.5), (-3.6, 6.5)], (206, 142, 66)), "one small amber glass candle holder with a lit tealight"),
}
TAPAK_BARANG = {  # barang yang masuk akal bagi setiap tapak
    "kabinet walnut": "pakis euka zaitun mawar tulip cawan buku lilin pasu mangkuk lampu", "kabinet oak": "pakis euka zaitun mawar tulip cawan buku lilin pasu mangkuk lampu",
    "meja kayu": "pakis euka zaitun mawar tulip cawan teko buku lilin oren pasu lampu", "meja walnut": "euka zaitun mawar tulip cawan teko buku lilin pasu mangkuk lampu",
    "bangku": "pakis euka zaitun buku cawan tuala", "kaunter": "herba euka cawan teko lemon oren mangkuk tuala", "rak": "herba pakis zaitun cawan pasu lilin mangkuk", "tebing": "pakis euka zaitun mawar pasu lilin mangkuk herba",
}
KECIL = "|cawan tera|cawan hijau|mangkuk kayu|pir|kon|botol|tealight"  # tambahan supaya bilik dekat tidak semua cawan krim
TAPAK_BARANG = {k_: v.replace(" ", "|") + KECIL for k_, v in TAPAK_BARANG.items()}
SOFA = {"linen": (LINEN, "natural linen"), "tan": (TAN, "tan leather"), "zaitun": (ZAITUN, "olive green velvet"), "boucle": (BOUCLE, "cream boucle"), "karat": (KARAT, "rust coloured velvet")}
KUSYEN = {"krim": (KRIM, "cream linen"), "lumut": (ZAITUN, "moss green linen"), "karamel": ((190, 132, 84), "caramel linen"), "terakota": (TERA, "soft terracotta linen")}


def kamera(x):
    return jauh.Kamera(x["saiz"], x["luas"], x["bawah"], x["yaw"], x["px"], x["py"], x["mata"], 0)


def adegan(x):
    """baris json -> butiran penuh untuk jauh.lakaran"""
    w, h = jauh.CM[x["saiz"]]
    W_ = (LUAS[x["saiz"]] * w * h) ** .5 / LUAS[x["saiz"]] / 1.5 ** .5  # lebar dinding yang nampak (cm)
    V, L, t, r = W_ * 1.5, W_ / 2, jauh.NIPIS[x["saiz"]], random.Random(x["id"])
    letak, benda, ayat = x["letak"], [], ""
    jarak = x["ruang"] * V
    if letak == "gantung":
        if x["tapak"] in ("sofa", "kerusi"):
            atas = 76.
            bawah = atas + jarak + t
            wn, en = SOFA[x["kain"]]
            isi = []
            if x["tapak"] == "sofa":
                benda = sofa(-L * 1.7, L * 1.7, wn, atas)
                for i, kk in enumerate(x["kusyen"]):
                    a = (-1 if i == 0 else 1) * L * .52 * x["cermin"]
                    benda += bantal(a - 19, a + 19, atas - 33, 32, 28, KUSYEN[kk][0])
                    isi.append(f"one {KUSYEN[kk][1]} cushion")
                ayat = f"above the back of a low {en} sofa with {' and '.join(isi)} on it. Only the top of the sofa is visible at the bottom of the picture"
            else:
                c = -L * .15 * x["cermin"]
                benda = malas(c - 38, c + 38, 12, 86, wn, atas) + bantal(c - 17, c + 17, atas - 31, 29, 32, KUSYEN[x["kusyen"][0]][0])
                ayat = f"above a low {en} armchair with one {KUSYEN[x['kusyen'][0]][1]} cushion on it. Only the top of the armchair is visible at the bottom of the picture"
        else:
            y = {"bangku": 46., "rak": 100., "kaunter": 90., "tebing": 84.}.get(x["tapak"], 74.)
            bawah = y + jarak + t
    elif letak == "tapak":  # poster berdiri di atas permukaan
        y = {"bangku": 46., "rak": 100., "kaunter": 90., "tebing": 84.}.get(x["tapak"], 74.)
        bawah = y + t
    else:  # lantai
        y, bawah = 0., t
    if x["tapak"] not in ("sofa", "kerusi"):
        dalam = 40
        if letak == "lantai":
            ayat = "a warm worn wooden plank floor"
        else:
            benda, ayat, dalam = tapak(x["tapak"], y, L, r)
        kata = []
        for nama, sisi, f, *zz in x["barang"]:
            jj, tt, buat, en = BARANG[nama]
            benda = benda + buat(sisi * f * L, dalam * (zz[0] if zz else .5 if letak == "gantung" else .62), y)
            kata.append(f"{en[0].upper() + en[1:]} stands on the {'left' if sisi < 0 else 'right'}" if tt > 4 else f"{en[0].upper() + en[1:]} lies on the {'left' if sisi < 0 else 'right'}")
        ayat = {"gantung": "above ", "tapak": "", "lantai": ""}[letak] + ayat + ". " + (". ".join(kata) or "Nothing else stands there")
    if letak == "tapak":  # permukaan bermula di muka bingkai supaya bingkai tidak tertutup
        benda = [(o[0], (*o[1][:4], max(o[1][4], 2.4), max(o[1][5], 3.)), *o[2:]) if o[0] == "k" else o for o in benda]
    q = dict(id=x["id"], saiz=x["saiz"], bingkai=x["bingkai"], luas=LUAS[x["saiz"]], bawah=bawah, yaw=x["yaw"], px=.5 + (.07 if x["yaw"] > 0 else -.07 if x["yaw"] < 0 else 0), py=.455 if letak == "gantung" else .47,
             mata=bawah + h * .52, sinar=x["sinar"], ke=x["ke"], benda=benda, dinding=x["dinding"], rgb=DINDING[x["dinding"]][0], lantai=(150, 108, 72), panel=(), gantung=None, sisi=None, tona=TONA, kaca=KACA)
    if x["yaw"]:
        kam = kamera(q)
        a = ((.13 if x["yaw"] > 0 else .87) - .5) * jauh.W / kam.f
        v = kam.r * a + kam.d
        q["sisi"] = (float(kam.c[0] - kam.c[2] / v[2] * v[0]), 5, 150, bawah - .02 * V, bawah + h + .7 * V)
    if letak != "lantai" and x["tapak"] in RATA:  # tepi depan permukaan di luar gambar: jangan sebut laci / pintu (D008, D010, D014 pusingan 81 = kabinet naik ke belakang bingkai)
        kam = kamera(q)
        if min(kam(np.array([(a, y, dalam)]))[0][1] for a in (-L * .8, L * .8)) > jauh.H - 40:
            ayat = ayat.replace(tapak(x["tapak"], y, L, r)[1], RATA[x["tapak"]] + ". Its flat horizontal top is seen from slightly above and fills the whole bottom of the picture: no front, no drawers and no doors are visible")
    q["p"] = arahan_(x, ayat)
    return q


def arahan_(x, ayat):
    sisi, balas = ("left", "right") if x["ke"] == 1 else ("right", "left")
    D = DINDING[x["dinding"]][1]
    letak = {"gantung": f"hangs flat on a {D} wall, centred {ayat}.", "tapak": f"stands upright on {ayat.replace('. ', ', close against a ' + D + ' wall. ', 1)}.", "lantai": f"stands upright on {ayat.replace('. ', ', close against a ' + D + ' wall with a simple low skirting board. ', 1)}."}[x["letak"]]
    sudut = ("Photographed perfectly straight on, camera level, frame edges vertical and parallel to the picture edges." if not x["yaw"] else
             f"Photographed from a gentle three-quarter angle, all vertical lines stay vertical. At the {sisi} picture edge a narrow part of the side wall with a tall white paned window is visible. Outside the window stands a dense forest of dark deep green trees, layer behind layer, fading into glowing golden morning mist.")
    bentuk = {"jeriji": "one long warm amber window-grid patch", "arka": "the soft glowing shape of one tall arched paned window", "jalur": "one broad soft diagonal beam of warm amber light", "senja": "one large soft glowing patch of amber light"}[x["sinar"]]
    return " ".join([
        "Turn the simple layout sketch into a real photograph. Keep the poster frame exactly where it is in the sketch, with the same size, the same angle and the same width to height proportions. The flat colour blocks show where the furniture and objects stand and how big they really are: turn them into real things with natural detail and keep their size and place.",
        jauh.NAMA[x["bingkai"]], letak, sudut,
        f"Very low golden early morning sun comes from the {sisi} side. Soft sunbeams glow in a very thin golden haze at the edges of the room, and the light lays {bentuk} across the wall and lightly over the poster. The frame casts a soft shadow on the wall to its {balas}.",
        f"The frame holds one blank, flat, matte pure white sheet of paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in {jauh.NISBAH[x['saiz']]} proportions, very thin slim frame profile.",
        "Close view: the framed poster fills most of the picture. All four corners of the frame are fully visible, nothing stands in front of it and nothing touches it from the sides. No text, no logos and no other pictures anywhere.",
        "Cinematic fine art interior photograph that feels like a living painting: rich deep greens, amber gold sunlight, long soft shadows, luminous misty depth, gentle contrast, real material texture. The air in front of the poster is perfectly clear, so the white paper stays bright, clean and sharp. 50mm lens, crisp detail."])


# ---------------------------------------------------------------- cahaya tambahan

_cahaya = jauh.cahaya


def cahaya(kam, x, r, s):
    if x["sinar"] == "jeriji":
        return _cahaya(kam, x, r, s)
    W, H, ke = jauh.W, jauh.H, x["ke"]
    m = Image.new("L", (W * s, H * s), 0)
    d, c, lb = ImageDraw.Draw(m), kam.kertas.mean(0), W * kam.z0 / kam.f
    co = ke * r.uniform(.28, .40)
    q = lambda t: [(v[0], v[1]) for v in kam.poli([(a, y - co * (a - c[0]), 0) for a, y in t], s)]
    if x["sinar"] == "arka":
        a, x0, y0, pg = lb * .36, c[0] + ke * r.uniform(-.06, .10) * lb, c[1] + .26 * lb, lb * .011
        d.polygon(q([(x0 + a * math.cos(u), y0 + a * math.sin(u)) for u in np.linspace(0, math.pi, 40)] + [(x0 - a, y0 - .9 * lb), (x0 + a, y0 - .9 * lb)]), fill=255)
        for v in (-a / 3, a / 3):
            d.polygon(q([(x0 + v - pg, y0 + 2 * a), (x0 + v + pg, y0 + 2 * a), (x0 + v + pg, y0 - lb), (x0 + v - pg, y0 - lb)]), fill=0)
        for v in (0, -.30 * lb, -.60 * lb):
            d.polygon(q([(x0 - a * 1.1, y0 + v + pg), (x0 + a * 1.1, y0 + v + pg), (x0 + a * 1.1, y0 + v - pg), (x0 - a * 1.1, y0 + v - pg)]), fill=0)
        kb = .012
    elif x["sinar"] == "jalur":
        for a0, tb in ((.42, .52), (-.40, .22)):
            y0 = c[1] + (a0 + r.uniform(-.05, .05)) * lb
            f = lambda v: y0 - ke * .62 * (v - c[0])
            d.polygon(kam.poli([(c[0] - lb, f(c[0] - lb), 0), (c[0] + lb, f(c[0] + lb), 0), (c[0] + lb, f(c[0] + lb) - tb * lb, 0), (c[0] - lb, f(c[0] - lb) - tb * lb, 0)], s), fill=255)
        kb = .022
    else:
        a, x0 = lb * .44, c[0] - ke * r.uniform(.0, .10) * lb
        d.polygon(q([(x0 - a, c[1] + .54 * lb), (x0 + a, c[1] + .54 * lb), (x0 + a, c[1] - .50 * lb), (x0 - a, c[1] - .50 * lb)]), fill=255)
        kb = .030
    return m.filter(ImageFilter.GaussianBlur(kb * lb * kam.f / kam.z0 * s))


jauh.cahaya = cahaya


def tutup(x, jidar=14, s=.5):
    """bilangan px lakaran barang yang masuk ke dalam bingkai + jidar (0 = bersih)"""
    kam = kamera(x)
    kp, t = kam.kertas, jauh.NIPIS[x["saiz"]]
    luar = kp + t * np.array([[-1, 1, 0], [1, 1, 0], [1, -1, 0], [-1, -1, 0]])
    q = kam(luar)
    c = q.mean(0)
    besar = np.array([p + np.sign(p - c) * [jidar, jidar if x["py"] < .46 or p[1] < c[1] else -6] for p in q]) * s
    m = Image.new("L", (jauh.W // 2, jauh.H // 2), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in besar], fill=255)
    z = Image.new("RGB", (jauh.W // 2, jauh.H // 2), (0, 0, 0))
    for o in x["benda"]:
        jauh.lukis(z, kam, tuple([*o[:-1], (255, 255, 255)]) if o[0] == "d" else (*o[:2], (255, 255, 255), o[3]) if o[0] == "k" else (*o[:3], (255, 255, 255), o[4]), random.Random(1), s)
    a = (np.asarray(z.convert("L")) > 60) & (np.asarray(m) > 128)
    return int(a.sum()), q


def nampak(q, benda):
    """(bahagian lebar barang yang nampak, bahagian tinggi yang nampak)"""
    kam, P = kamera(q), []
    for o in benda:
        if o[0] == "k":
            x0, x1, y0, y1, z0, z1 = o[1]
            P += [(a, c, d) for a in (x0, x1) for c in (y0, y1) for d in (z0, z1)]
        elif o[0] == "b":
            P += [np.array(o[1]) + kam.r * a + np.array([0, c, 0]) for a, c in o[2]]
        else:
            P += [np.array(o[1]) + kam.r * a * o[2][0] + np.array([0, c * o[2][1], 0]) for a in (-1, 1) for c in (-1, 1)]
    v = kam(np.array(P, float))
    (a, c), (d, e) = v.min(0), v.max(0)
    return max(0, min(d, jauh.W) - max(a, 0)) / (d - a), max(0, min(e, jauh.H) - max(c, 0)) / (e - c)


def kemas(x, r):
    """susun semula barang supaya nampak hampir penuh dan tidak menyentuh bingkai; barang yang tidak muat diganti atau dibuang"""
    if x["tapak"] in ("sofa", "kerusi"):
        return x
    kosong = adegan({**x, "barang": []})
    n0, siap = len(kosong["benda"]), []
    for nama, sisi, f, *_ in x["barang"]:
        ada = [n for n in (TAPAK_BARANG.get(x["tapak"]) or "pakis|euka|zaitun").split("|") if n not in [b_[0] for b_ in x["barang"] + siap]]
        r.shuffle(ada)
        lain = [nama] + ada if nama not in ("cawan", "mangkuk") else ada + [nama]
        dapat = None
        for n in lain:
            for zz in (.5, .62, .75, .9, .36):
                for ff in sorted(np.arange(.34, 1.0, .06), key=lambda v: abs(v - f)):
                    q = adegan({**x, "barang": [(n, sisi, float(ff), zz)]})
                    bb = q["benda"][n0:]
                    a, c = nampak(q, bb)
                    if a < .97 or c < .9:
                        continue
                    if tutup({**q, "benda": bb, "py": .4}, 22)[0] == 0:
                        dapat = [n, sisi, round(float(ff), 2), zz]
                        break
                if dapat:
                    break
            if dapat:
                break
        if dapat:
            siap.append(dapat)
    return {**x, "barang": siap}


def bina():
    r = random.Random(46)
    bahagi = lambda T: [k_ for k_, n in T.items() for _ in range(n)]
    dd, sz, sn = bahagi({k_: v[3] for k_, v in DINDING.items()}), bahagi(SAIZ), bahagi(CAHAYA)
    for a in (dd, sz, sn):
        r.shuffle(a)
    guna, kira, S = set(), collections.Counter(), {}
    for i in range(300):
        no, D, z = f"D{i + 1:03d}", dd[i], sz[i]
        L = lab(DINDING[D][0])
        bk = [f for f in (C, C, C, C, C, H_, H_, H_, G, G) if math.dist(L, lab(jauh.KAYU[f][0])) >= (8 if f == C else 26)] or [C]
        terbaik = None
        for cuba in range(24 if z in ("24x36", "18x24", "16x20") else 90):
            besar = z in ("24x36", "18x24", "16x20")
            letak = r.choice(("gantung",) * 6 + ("tapak",) * 3 + ("lantai",) if besar else ("gantung", "tapak", "tapak"))
            tp = r.choice(("sofa", "kerusi", "bangku", "kabinet walnut", "kabinet oak", "meja kayu", "meja walnut", "kaunter", "rak") if letak == "gantung" and besar else
                          ("kabinet walnut", "kabinet oak", "meja kayu", "meja walnut", "rak", "kaunter") if letak == "gantung" else
                          ("lantai",) if letak == "lantai" else ("bangku", "kabinet walnut", "kabinet oak", "meja kayu", "tebing", "rak"))
            yaw = r.choice((0, 0, 0, 15, 16, -15, -16)) if letak != "lantai" else r.choice((0, 14, -14))
            ke = (1 if yaw > 0 else -1) if yaw else r.choice((1, -1))
            x = dict(id=no, dinding=D, saiz=z, sinar=sn[i], bingkai=r.choice(bk), letak=letak, tapak=tp, yaw=yaw, ke=ke, ruang=round(r.uniform(.085, .125), 3), cermin=r.choice((1, -1)), barang=[])
            if tp in ("sofa", "kerusi"):
                x["kain"], x["kusyen"] = r.choice(list(SOFA)), r.sample(list(KUSYEN), 2 if tp == "sofa" else 1)
                x["ruang"] = round(r.uniform(.05, .08), 3)
            else:
                ada = (TAPAK_BARANG.get(tp) or "pakis|euka|zaitun").split("|")
                s0 = r.choice((-1, 1))
                pilih = r.sample(ada, 2 if letak == "gantung" and r.random() < .75 else 1)
                x["barang"] = [(n, s0 * (1 if j == 0 else -1), round(r.uniform(.50, .98), 2)) for j, n in enumerate(pilih)]
            kunci = (D, tp, letak, x.get("kain"), tuple(sorted(n for n, *_ in x["barang"])), yaw > 0, yaw < 0)
            if kunci in guna:
                continue
            q = adegan(x)
            n, ql = tutup(q)
            if n or ql[:, 0].min() < 30 or ql[:, 0].max() > jauh.W - 30 or ql[:, 1].min() < 40 or ql[:, 1].max() > jauh.H - 60:
                continue
            nilai = 2 * kira[(D, tp)] + kira[(tp, letak)] * .08 + sum(kira[n_] for n_, *_ in x["barang"]) * .06 + (kira["yaw", bool(yaw)] * .01) + r.random() * .5 + (0 if x["barang"] or tp in ("sofa", "kerusi") else 2)
            if terbaik is None or nilai < terbaik[0]:
                terbaik = (nilai, x, kunci, tp, letak)
        if terbaik is None:
            print("TIADA", no, D, z)
            continue
        _, x, kunci, tp, letak = terbaik
        guna.add(kunci)
        kira.update([(x["dinding"], tp), (tp, letak), ("yaw", bool(x["yaw"]))] + [n_ for n_, *_ in x["barang"]])
        S[no] = x
    return S


def lab(c):
    v = [(a / 255 / 12.92 if a / 255 <= .04045 else ((a / 255 + .055) / 1.055) ** 2.4) for a in c]
    f = [(t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116) for t in (sum(p * q for p, q in zip(m, v)) / n for m, n in (((.4124, .3576, .1805), .9505), ((.2126, .7152, .0722), 1), ((.0193, .1192, .9505), 1.089)))]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


FAIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dekat300.json")
S = json.load(open(FAIL)) if os.path.exists(FAIL) and "bina" not in sys.argv else {}


def arahan(no):
    return adegan(S[no])["p"]


def jana(p, emb, no, benih):
    asal = getattr(jauh, "_topeng", None) or jauh.topeng
    jauh._topeng = asal
    jauh.topeng = lambda q, ql, pg=(), luar=10, dalam=None: asal(q, ql, pg, 14 if luar == 56 else 4)
    return jauh.jana(p, emb, jauh.lakaran(adegan(S[no]), benih), benih, 3, 4, 480)


if __name__ == "__main__":
    if sys.argv[1] == "bina":
        S = bina()
        json.dump(S, open(FAIL, "w"), indent=0)
        for f in ("saiz", "bingkai", "dinding", "letak", "tapak", "sinar", "yaw"):
            print(f, dict(collections.Counter(x[f] for x in S.values()).most_common()))
    else:
        N = sys.argv[1].split(",")
        T_ = Image.new("RGB", (10 * 194, -(-len(N) // 10) * 304), "white")
        for i, n in enumerate(N):
            T_.paste(jauh.lakaran(adegan(S[n]), 1, 1)[0].resize((190, 285)), (i % 10 * 194, i // 10 * 304 + 14))
            ImageDraw.Draw(T_).text((i % 10 * 194 + 2, i // 10 * 304), f"{n} {S[n]['tapak']} {S[n]['saiz']}", fill="black")
        T_.save(sys.argv[2], quality=88)
