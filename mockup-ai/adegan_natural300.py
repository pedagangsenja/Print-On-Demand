"""R001-R300 = 300 bilik natural dalam 4 gaya pilihan Azim (29 Dis 2026): papan kayu, retro 70-an, sofa pink, papan hijau pudar (75 setiap gaya).

Cara natural = adegan_natural.py: bingkai rata dalam lakaran, arahan "unretouched real photograph", cahaya siang biasa.
benih < 500 = tiada kunci (pilihan: percubaan 29 Dis, bingkai kekal kayu sebenar dan jarak perabot betul); benih >= 500 = kunci satu langkah (bingkai kedua / bingkai di depan sofa, ~40% gagal).
Setiap bilik = susun atur x dinding x fabrik x barang x bingkai x saiz x sudut x cahaya, tanpa gabungan berulang.
Jarak dikira: barang dianjak / bingkai dinaikkan sehingga tiada benda bertindih dengan bingkai dalam lakaran.
Elak (QC lama): buku (tulisan palsu), ranting, balang berlabel, laptop, piano, kerusi berkaki banyak, corak bayang tingkap yang sama.
"""
import random

import numpy as np

import adegan_natural as N
import adegan_popular as A
import jauh
from adegan_jauh import bangku_kayu
from jauh import BOUCLE, KRIM, LINEN, OAKG, PUTIH, RATTAN, WALNUT, almari, bakul, bangku, bulat, bunga, cawan, k, katil_sisi, lampu, malas, pasu, permaidani, pokok, sofa

jauh.WARNA.update({
    "pinemadu": ((196, 134, 76), "", "Coklat"), "pinecerah": ((222, 188, 142), "", "Coklat muda"), "pineamber": ((178, 108, 58), "", "Coklat"), "pinegelap": ((122, 80, 52), "", "Coklat gelap"),
    "rkrim": ((244, 234, 220), "", "Krim"), "roker": ((216, 168, 96), "", "Kuning"), "rtera": ((206, 140, 106), "", "Terakota"), "rzaitun": ((168, 164, 118), "", "Hijau"), "rpasir": ((226, 206, 176), "", "Coklat muda"),
    "skrim": ((246, 238, 226), "", "Krim"), "spink": ((246, 222, 216), "", "Pink"), "smentega": ((246, 232, 192), "", "Kuning"), "ssage": ((208, 216, 196), "", "Hijau"),
    "hmint": ((190, 210, 196), "", "Hijau"), "hsage": ((166, 184, 160), "", "Hijau"), "hcerah": ((212, 226, 214), "", "Hijau"), "hteal": ((150, 178, 172), "", "Hijau")})

PINE = "wall of {} vertical tongue and groove boards with natural knots and grain"
BEAD = "wall of narrow vertical wooden beadboard painted in {}"
DINDING = {
    "K": [("pinemadu", PINE.format("warm honey coloured pine,")), ("pinemadu", PINE.format("golden honey pine,")), ("pinemadu", PINE.format("aged honey pine,")), ("pinecerah", PINE.format("pale blonde pine,")), ("pineamber", PINE.format("old amber coloured pine,")), ("pinegelap", PINE.format("dark brown stained pine,"))],
    "T": [("rkrim", "smooth warm white plaster wall"), ("roker", "golden ochre plaster wall"), ("rtera", "muted terracotta plaster wall"), ("rzaitun", "muted olive plaster wall"), ("rpasir", "warm sand coloured plaster wall")],
    "P": [("skrim", "soft creamy white wall"), ("skrim", "creamy white wall with simple classic panel moulding"), ("spink", "soft blush pink plaster wall"), ("smentega", "pale butter yellow wall"), ("ssage", "pale sage green wall")],
    "H": [("hmint", BEAD.format("soft faded sage mint green")), ("hmint", BEAD.format("faded mint green")), ("hsage", BEAD.format("muted sage green")), ("hcerah", BEAD.format("very pale mint green")), ("hteal", BEAD.format("dusty blue green"))]}
GAYA = {"K": "Papan kayu", "T": "Retro 70-an", "P": "Sofa pink", "H": "Papan hijau"}
LK, LO, LP, LG = (150, 100, 62), (222, 194, 154), (240, 236, 228), (112, 74, 48)
LANTAI = {"K": [(LK, "old warm wooden plank floor"), (LG, "worn dark wooden plank floor"), (LO, "pale oak floor")], "T": [(LK, "warm wooden parquet floor"), (LG, "dark walnut plank floor"), (LO, "honey oak floor")],
          "P": [(LO, "pale oak floor"), (LO, "light herringbone oak floor"), (LP, "white painted wooden plank floor")], "H": [(LP, "white painted wooden plank floor"), (LO, "pale oak floor"), (LK, "old warm wooden plank floor")]}
KAIN = {"krim": (KRIM, "creamy white linen"), "linen": (LINEN, "natural oat linen"), "karat": ((172, 90, 56), "rust coloured linen"), "zaitun": ((122, 124, 74), "olive green linen"), "oker": ((214, 164, 74), "mustard yellow linen"),
        "coklat": ((132, 88, 62), "brown wool"), "pinkd": ((236, 190, 184), "dusty pink linen"), "biru": ((140, 160, 172), "faded blue linen"), "sage": ((172, 184, 154), "sage green linen"), "putih": (PUTIH, "white cotton")}
FAB = {"K": ("krim", "linen", "karat", "zaitun", "coklat", "biru", "oker"), "T": ("karat", "oker", "krim", "zaitun", "coklat"), "P": ("krim", "putih", "pinkd", "linen", "karat"), "H": ("krim", "linen", "oker", "sage", "putih", "biru")}
KY = {"walnut": (WALNUT, "dark walnut"), "oak": (OAKG, "rustic oak"), "krim": ((236, 226, 206), "cream painted wooden"), "oren": ((206, 104, 44), "burnt orange lacquered"), "putih": (PUTIH, "white painted wooden"), "pine": ((198, 146, 92), "old pine")}
KAYU = {"K": ("walnut", "oak", "krim"), "T": ("walnut", "oren", "oak", "walnut"), "P": ("krim", "oak", "putih"), "H": ("oak", "krim", "pine", "putih")}
SOFA = {"T": [((112, 112, 52), "olive green velvet"), ((206, 156, 62), "mustard yellow velvet"), ((172, 90, 56), "rust coloured corduroy"), ((150, 96, 62), "worn caramel leather"), ((132, 88, 62), "chocolate brown corduroy")],
        "P": [((242, 190, 186), "blush pink boucle"), ((226, 160, 158), "dusty rose velvet"), ((246, 206, 200), "pale pink linen"), ((236, 172, 164), "soft salmon pink corduroy")],
        "K": [(LINEN, "natural linen"), ((150, 96, 62), "worn caramel leather"), ((122, 124, 74), "olive green cotton")], "H": [(KRIM, "creamy white linen"), ((214, 164, 74), "mustard yellow linen"), ((236, 190, 184), "faded pink linen")]}


# ---------------------------------------------------------------- barang kecil: (benda pada x, z, y), ayat; semua < 24 cm supaya jauh di bawah bingkai
BUNGA = {"K": [((250, 246, 238), "white daisies"), ((232, 190, 90), "yellow chamomile"), ((206, 130, 100), "dried rust coloured flowers")], "T": [((240, 226, 190), "cream dried flowers"), ((222, 140, 60), "orange marigolds"), ((236, 196, 96), "yellow daisies")],
         "P": [((250, 240, 232), "white ranunculus"), ((240, 170, 170), "pink ranunculus"), ((248, 226, 200), "cream roses")], "H": [((244, 206, 90), "yellow wildflowers"), ((250, 246, 238), "white daisies"), ((240, 180, 170), "pink cosmos")]}
BEKAS = [(KRIM, "small round cream ceramic vase"), (PUTIH, "small white enamel pot"), ((150, 112, 84), "small brown stoneware jug"), ((112, 124, 84), "small olive green ceramic vase"), ((206, 140, 106), "small terracotta pot")]
CAWAN = [(KRIM, "cream ceramic cup"), ((190, 160, 128), "speckled stoneware mug"), (PUTIH, "white ceramic cup"), ((196, 124, 90), "terracotta cup")]
MANGKUK = [(KRIM, "a low cream ceramic bowl"), (OAKG, "a low wooden bowl"), ((240, 206, 88), "a low white bowl of fresh lemons"), ((226, 150, 110), "a low cream bowl of peaches")]


def _bunga(r, g, x, z, y):
    (w, nw), (v, nv) = r.choice(BUNGA[g]), r.choice(BEKAS)
    return bunga(x, z, y, w, 5, 7, v, 7, 3.5), f"a {nv} with a short compact bunch of {nw}"


def _cawan(r, g, x, z, y):
    w, n = r.choice(CAWAN)
    return cawan(x, z, y, w, 4.4, 7.5), f"a {n}"


def _mangkuk(r, g, x, z, y):
    w, n = r.choice(MANGKUK)
    return jauh.b(x, y, z, [(-5, 0), (5, 0), (10, 7), (-10, 7)], w), n


def _lilin(r, g, x, z, y):
    return jauh.b(x, y, z, [(-3.5, 0), (3.5, 0), (3.5, 8), (-3.5, 8)], (244, 236, 220)), "one short thick cream candle on a small brass dish"


def _cendawan(r, g, x, z, y):
    w, n = r.choice((((150, 36, 34), "dark red"), ((244, 232, 208), "milky white glass"), ((222, 128, 52), "orange"), ((206, 170, 96), "amber")))
    return A.cendawan(x, z, y, w, 20, 8.5), f"a small {n} mushroom shaped table lamp that is switched on"


def _lampu(r, g, x, z, y):
    return lampu(x, z, y, 27, r.choice((KRIM, (150, 112, 84), (172, 184, 154))), r=9), "a small ceramic table lamp with a plain linen shade"


KECIL = {"K": (_bunga, _cawan, _mangkuk, _lilin, _bunga), "T": (_cendawan, _bunga, _mangkuk, _cawan, _cendawan), "P": (_bunga, _cawan, _lilin, _mangkuk, _bunga), "H": (_bunga, _cawan, _mangkuk, _bunga, _lilin)}


def dua(r, g, y, z=22, dx=(-24, 22)):
    """dua barang berlainan jenis di atas perabot"""
    a, c = r.sample([f for i, f in enumerate(KECIL[g]) if f not in KECIL[g][:i]], 2)
    (o1, n1), (o2, n2) = a(r, g, dx[0] + r.uniform(-3, 3), z, y), c(r, g, dx[1] + r.uniform(-3, 3), z, y)
    return o1 + o2, f"{n1.capitalize()} stands on the left and {n2} stands on the right, and nothing else is on it."


# ---------------------------------------------------------------- susun atur: r, g -> dict(cara, belakang, depan, atas, isi). s = sisi barang (+1 kanan)
JAUHB = " The {o} is well below the frame, with a clear strip of bare wall between them."
RENGGANG = " There is a wide empty gap of wall and floor between the {o} and the frame."


def _kain(r, g, bukan=()):
    return KAIN[r.choice([c for c in FAB[g] if c not in bukan])]


def g_bangku(r, g, s):
    kw, kn = KY[r.choice(KAYU[g])]
    fw, fn = _kain(r, g)
    kecil, n = r.choice((_bunga, _cawan, _mangkuk, _bunga))(r, g, -s * 24, 24, 44)
    lip = k(*((8, 34) if s > 0 else (-34, -8)), 28, 47, 5, 48, fw, 6)
    return dict(cara="gantung", luas=-.025, py=.36, jarak=85, atas=47, depan=bangku_kayu(-70, 70, 44, 6, 44, kw) + lip + kecil,
                isi=f"{{F}} hangs flat on a {{D}} above a simple {kn} bench. A {fn} throw is draped loosely over the {{R}} side of the bench and {n} stands on the {{L}} side." + JAUHB.format(o="bench"))


def g_katil(r, g, s):
    (sw, sn), (a, an), (c, cn) = _kain(r, g, ("karat", "coklat", "zaitun", "oker")), _kain(r, g), _kain(r, g)
    return dict(cara="gantung", luas=-.03, py=.355, jarak=105, atas=50, depan=katil_sisi(-125, 125, sw, None, ((-44, -12, 14, a), (-14, 16, 12, c)) if s < 0 else ((-16, 14, 12, c), (12, 44, 14, a)), 34),
                isi=f"{{F}} hangs flat on a {{D}} above the long side of a low daybed with softly rumpled {sn} bedding. One small low {an} cushion and one small low {cn} cushion lie on the daybed." + JAUHB.format(o="daybed"))


def g_almari(r, g, s):
    kw, kn = KY[r.choice(KAYU[g])]
    h = r.choice((58, 64, 70))
    o, n = dua(r, g, h)
    return dict(cara="gantung", luas=-.045, py=.35, jarak=80, atas=h + 10, depan=almari(-130, 130, h, kw, 42, 4, 1) + o, isi=f"{{F}} hangs flat on a {{D}} above a low {kn} sideboard with plain smooth fronts. {n}" + JAUHB.format(o="sideboard"))


def g_rak(r, g, s):
    kw, kn = KY[r.choice(("oak", "walnut", "pine"))]
    o, n = dua(r, g, 78, 19, (-20, 17))
    return dict(cara="gantung", luas=-.03, py=.36, jarak=75, atas=88, depan=k(-130, 130, 74, 78, 2, 34, kw) + o, saiz=("16x20", "18x24", "18x24"), isi=f"{{F}} hangs flat on a {{D}} above one thick {kn} shelf that runs straight and level across the whole picture. {n}" + JAUHB.format(o="shelf"))


def g_sofa(r, g, s):
    sw, sn = r.choice(SOFA[g])
    (a, an), bentuk = _kain(r, g), r.choice(("low soft rounded", "low deep", "low vintage channel tufted" if g in "TP" else "low slipcovered"))
    return dict(cara="gantung", luas=-.045, py=.345, jarak=115, atas=70, depan=sofa(-140, 140, sw, 66, ((10, 42, 24, a),) if s > 0 else ((-42, -10, 24, a),)), isi=f"{{F}} hangs flat on a {{D}} above a {bentuk} {sn} sofa with one small {an} cushion on it." + JAUHB.format(o="sofa"))


def g_sofameja(r, g, s):
    sw, sn = r.choice(SOFA[g])
    kw, kn = KY[r.choice(("walnut", "oak"))]
    kecil, n = r.choice((_cendawan, _lampu, _bunga) if g in "TK" else (_bunga, _lampu, _cawan))(r, g, -s * 36, 24, 46)
    m = k(*sorted((-s * 19, -s * 54)), 42, 46, 6, 40, kw) + k(*sorted((-s * 34, -s * 39)), 0, 42, 20, 26, kw)
    return dict(cara="gantung", luas=-.05, py=.34, jarak=95, atas=74, depan=sofa(*sorted((-s * 15, s * 170)), sw, 66, ()) + m + kecil, geserx=.09 * -s, isi=f"{{F}} hangs flat on a {{D}} above a low {sn} sofa. On the {{L}} stands a small round {kn} side table with {n} on it." + JAUHB.format(o="sofa"))


def g_kosong(r, g, s):
    w, n = r.choice((((98, 126, 74), "a leafy green houseplant"), ((128, 142, 88), "a small olive green houseplant")))
    return dict(cara="gantung", atas=96, depan=pokok(s * 32, 26, 60, 11, 10, w, KRIM, 9) + k(*sorted((s * 14, s * 60)), 56, 60, 6, 40, KY[r.choice(("oak", "walnut"))][0]), jarak=70,
                isi=f"{{F}} hangs flat on a {{D}}. Only the top of {n} in a plain pot on a small wooden stool shows in the lower {{R}} corner of the picture, far below the frame, and the rest of the wall is empty.")


def l_katil(r, g, s):
    fw, fn = KAIN[r.choice([c for c in FAB[g] if c not in ("coklat", "karat", "zaitun")])]
    return dict(cara="lantai", luas=-0.01, anjak=0.08, tepi=katil_sisi(40, 230, fw, None, (), 44), isi=f"{{F}} stands on {{E}} and leans back against a {{D}}. Beside it on the {{R}} is the low end of a bed with loose {fn} bedding that falls in soft folds to the floor." + RENGGANG.format(o="bed"))


def l_kerusi(r, g, s):
    sw, sn = r.choice(SOFA[g])
    return dict(cara="lantai", luas=-0.02, anjak=0.09, tepi=k(40, 128, 6, 40, 10, 78, sw, 12) + k(43, 128, 38, 70, 10, 30, sw, 12), isi=f"{{F}} stands on {{E}} and leans back against a {{D}}. Beside it on the {{R}} is a low rounded {sn} armchair, partly outside the picture." + RENGGANG.format(o="armchair"))


def l_bakul(r, g, s):
    fw, fn = _kain(r, g)
    return dict(cara="lantai", luas=-0.045, anjak=0.12, tepi=bakul(52, 34, 17, 26) + k(40, 64, 24, 32, 26, 42, fw, 6), isi=f"{{F}} stands on {{E}} and leans back against a {{D}}. On the floor on the {{R}} stands a low round woven basket with a folded {fn} blanket in it." + RENGGANG.format(o="basket"))


def l_bangku(r, g, s):
    kw, kn = KY[r.choice(KAYU[g])]
    kecil, n = r.choice((_bunga, _cawan, _bunga))(r, g, 56, 30, 38)
    return dict(cara="lantai", luas=-0.045, anjak=0.12, tepi=k(40, 74, 34, 38, 14, 46, kw) + k(42, 46, 0, 34, 16, 20, kw) + k(68, 72, 0, 34, 16, 20, kw) + k(42, 46, 0, 34, 40, 44, kw) + k(68, 72, 0, 34, 40, 44, kw) + kecil,
                isi=f"{{F}} stands on {{E}} and leans back against a {{D}}. On the {{R}} stands a small sturdy {kn} stool with {n} on it." + RENGGANG.format(o="stool"))


def l_pokok(r, g, s):
    w = r.choice(((98, 126, 74), (128, 142, 88), (84, 112, 78)))
    v, n = r.choice((((206, 128, 88), "terracotta pot"), (KRIM, "cream ceramic pot"), (RATTAN, "woven basket")))
    return dict(cara="lantai", luas=-0.045, anjak=0.12, tepi=pokok(50, 30, 0, 13, 15, w, v, 22), isi=f"{{F}} stands on {{E}} and leans back against a {{D}}. A low bushy green houseplant in a {n} stands on the floor on the {{R}}, away from the frame." + RENGGANG.format(o="plant"))


def l_puf(r, g, s):
    sw, sn = r.choice(SOFA[g])
    pw, pn = r.choice(((KRIM, "cream wool"), ((214, 190, 152), "natural jute")))
    return dict(cara="lantai", luas=-0.035, anjak=0.11, tepi=k(40, 90, 2, 32, 16, 66, sw, 14), depan=permaidani(-10, 160, 46, 200, pw), isi=f"{{F}} stands on {{E}} and leans back against a {{D}}. On the {{R}} is a low round {sn} pouf, and the edge of a flat {pn} rug lies on the floor in front." + RENGGANG.format(o="pouf"))


def l_sofa(r, g, s):
    sw, sn = r.choice(SOFA[g])
    return dict(cara="depansofa", belakang=sofa(-150, 150, sw, 70, ()) + k(-150, 150, 0, 9, 5, 93, sw), saiz=("24x36",),
                isi=f"{{F}} stands upright on {{E}} in front of a big soft rounded {sn} sofa and leans lightly against the seat of the sofa. The sofa is upholstered all the way down and sits directly on the floor, without legs and without any gap under it. Behind the sofa is a {{D}} with nothing on it.")


def a_almari(r, g, s):
    kw, kn = KY[r.choice(KAYU[g])]
    h = r.choice((66, 70, 76))
    f1, f2 = r.sample((_bunga, _cawan, _lilin, _mangkuk, _cendawan if g == "T" else _lampu), 2)
    (o1, n1), (o2, n2) = f1(r, g, -40, 28, h), f2(r, g, 40, 28, h)
    return dict(cara="atas", luas=-.05, h=h, belakang=almari(-140, 140, h, kw, 48, 4, 1, 14), tepi2=(o1, o2), isi=f"{{F}} stands on top of a low {kn} sideboard and leans back against a {{D}}. {n1.capitalize()} stands far to the left of the frame and {n2} stands far to the right of the frame, both clearly apart from the frame, with empty tabletop between them and the frame.")


SUSUN = {
    "K": [(g_bangku, 11), (g_katil, 11), (g_almari, 9), (l_katil, 10), (l_kerusi, 7), (l_bakul, 6), (l_bangku, 6), (a_almari, 8), (g_rak, 4), (g_sofa, 3)],
    "T": [(g_almari, 14), (g_sofameja, 10), (g_sofa, 9), (a_almari, 14), (l_kerusi, 9), (l_puf, 7), (l_bangku, 5), (l_pokok, 4), (l_sofa, 3)],
    "P": [(l_sofa, 14), (g_sofa, 18), (g_sofameja, 10), (l_kerusi, 14), (l_puf, 8), (g_katil, 4), (a_almari, 4), (l_katil, 3)],
    "H": [(g_rak, 13), (g_bangku, 11), (g_almari, 9), (g_katil, 8), (l_pokok, 9), (l_bakul, 6), (l_bangku, 6), (a_almari, 9), (g_kosong, 4)]}
SAIZG = ("24x36", "18x24", "24x36", "18x24", "16x20")
SAIZL = ("24x36", "24x36", "24x36", "18x24")
LUAS = {"24x36": (.29, .325), "18x24": (.27, .30), "16x20": (.26, .28)}
SINAR = [("lembut", 5, "Ordinary soft daylight from a window on the {}, outside the picture: gentle falloff across the wall, no hard sun patches and no window pattern."),
         ("lembut", 3, "Quiet overcast daylight from a window on the {}, outside the picture: even, soft and slightly cool, with soft natural shadows, no sun patches and no window pattern."),
         ("lembut", 2, "Low afternoon daylight from a window on the {}, outside the picture, brightens one side of the wall and fades softly towards the other side, no window pattern."),
         ("lembut", 2, "Ordinary late morning daylight from a window on the {}, outside the picture, with one faint, blurred patch of sun falling across the wall.")]


def cermin(o):
    """tukar kiri-kanan (x -> -x)"""
    h = []
    for t, p, *l in o:
        if t == "k":
            h.append((t, (-p[1], -p[0], *p[2:]), *l))
        elif t == "b":
            h.append((t, (-p[0], *p[1:]), [(-u, v) for u, v in l[0]], *l[1:]))
        else:
            h.append((t, (-p[0], *p[1:]), *l))
    return h


def geser(o, dx):
    return [(t, (p[0] + dx, p[1] + dx, *p[2:]) if t == "k" else (p[0] + dx, *p[1:]), *l) for t, p, *l in o]


def titik(kam, o):
    """titik gambar (px) sudut benda"""
    t, p = o[0], o[1]
    if t == "k":
        c = [(x, y, z) for x in p[:2] for y in p[2:4] for z in p[4:6]]
    elif t == "b":
        c = [np.array(p) + kam.r * u + np.array([0, v, 0]) for u, v in o[2]]
    else:
        rx, ry = o[2]
        c = [np.array(p) + kam.r * u + np.array([0, v, 0]) for u in (-rx, rx) for v in (-ry, ry)]
    c = [v for v in c if kam.ruang(np.array(v, float))[2] > 15]
    return kam(np.array(c, float))


# bilik yang gagal QC pusingan 402 kerana barang menutup penjuru: jarak tambahan (px) dari bingkai untuk pusingan semula
LEBIH = {9: 60, 26: 80, 30: 60, 187: 50, 27: 50, 33: 50, 34: 90, 35: 50, 36: 50, 37: 90, 60: 80, 77: 60, 98: 90, 117: 55, 184: 90, 295: 40}


# pusingan semula 2: "saiz" = lakaran 18x24 kerana model memanjangkan bingkai ~9-12% (hasil hampir 24x36; label ikut ukuran sebenar dalam QC), "yaw" = sudut lebih lurus untuk bingkai yang keluar serong
UBAH = {206: {"yaw": 0}, 17: {"saiz": "18x24"}, 30: {"saiz": "18x24"}, 37: {"yaw": 0}, 51: {"saiz": "18x24"}, 193: {"saiz": "18x24"}, 208: {"saiz": "18x24"}, 225: {"yaw": 0}, 185: {"saiz": "18x24"}, 254: {"saiz": "18x24"},
        47: {"yaw": -9}, 117: {"luas": -.04}, 60: {"yaw": 0}, 127: {"yaw": 0}, 211: {"yaw": 0}}


def _satu(i, g, fn, r):
    s = r.choice((-1, 1))
    d = fn(r, g, s)
    cara = d["cara"]
    dd, ayatd = r.choice(DINDING[g])
    lw, ln = r.choice(LANTAI[g])
    saiz = r.choice(d.get("saiz") or (SAIZL if cara != "gantung" else SAIZG))
    bk = r.choice(("kayu cerah", "kayu cerah", "hitam", "kayu gelap") if dd not in ("pinegelap",) else ("kayu cerah", "hitam", "kayu cerah"))
    if cara == "lantai":
        yaw = s * r.choice((0, 9, 14, 14))
    elif cara == "depansofa":
        yaw = 0
    else:
        yaw = r.choice((0, 0, 0, -13, 13))
    saiz, yaw = UBAH.get(i, {}).get("saiz", saiz), UBAH.get(i, {}).get("yaw", yaw)
    ke = (1 if yaw > 0 else -1) if yaw else r.choice((-1, 1))
    sinar, _, ayats = r.choices(SINAR, [v[1] for v in SINAR])[0]
    luas = r.uniform(*LUAS[saiz]) + d.get("luas", 0) + UBAH.get(i, {}).get("luas", 0)
    w, h = jauh.CM[saiz]
    panel = A.papan(13) if g == "K" else A.papan(6) if g == "H" else tuple((x, x + 74, 16, 190) for x in (-200, -118, -36, 46, 128)) if "moulding" in ayatd else ()
    blk, dpn = d.get("belakang", []), d.get("depan", [])
    if s < 0 and cara == "lantai":
        dpn, d["tepi"] = cermin(dpn), cermin(d["tepi"])
    px = {"lantai": .5 - s * (d.get("anjak", 0) + r.uniform(-.01, .01)), "depansofa": .5}.get(cara, .5 + d.get("geserx", r.uniform(-.03, .03)))
    diri = {"gantung": None, "depansofa": 118}.get(cara, 0)
    bawah = {"lantai": 2, "depansofa": 2, "atas": d.get("h", 0) + 1.5}.get(cara, d.get("atas", 0) + 14)
    dx = 0
    for _ in range(40):
        tengah = bawah + h / 2
        mata = {"gantung": tengah - r.choice((8,)), "atas": tengah + 4}.get(cara, 86.)
        py = {"gantung": d.get("py", .385), "atas": .43}.get(cara, .51)
        depan = dpn + geser(d.get("tepi", []), s * dx)
        if "tepi2" in d:
            depan = depan + geser(d["tepi2"][0], -dx) + geser(d["tepi2"][1], dx)
        ayat = (d["isi"].replace("{F}", jauh.NAMA[bk]).replace("{D}", ayatd).replace("{E}", ("an " if ln[0] in "aeiou" else "a ") + ln).replace("{R}", "right" if s > 0 else "left").replace("{L}", "left" if s > 0 else "right"))
        x = A._satu(1, (GAYA[g], saiz, bk, dd, panel, ayatd, lw, yaw, bawah, diri, ke, luas, px, py, mata, blk, depan, "{F}", ""))
        kam = A.kamera(x)
        q = kam(kam.kertas)
        p = [titik(kam, o) for o in depan if o[0] != "k" or o[1][3] > 3]
        if cara == "gantung":  # benda di bawah tepi bawah bingkai: jarak 60 px
            if min(v[:, 1].min() for v in p) > q[:, 1].max() + d.get("jarak", 60) + LEBIH.get(i, 0):
                break
            bawah += 2
        elif cara == "depansofa":
            break
        else:  # benda di sisi: jarak 28 px dari bingkai
            kiri, kanan = q[:, 0].min() - 28 - LEBIH.get(i, 0), q[:, 0].max() + 28 + LEBIH.get(i, 0)
            if all(v[:, 0].max() < kiri or v[:, 0].min() > kanan for v in p):
                break
            dx += 2
    else:
        raise ValueError((i, fn.__name__, "tidak renggang"))
    sudut = ("Photographed straight on, camera level, frame edges vertical and parallel to the picture edges." if not yaw else
             f"Photographed from a gentle three-quarter angle: the camera stands to the {'right' if yaw > 0 else 'left'} and looks slightly {'left' if yaw > 0 else 'right'}, so the wall recedes slightly while all vertical lines stay vertical.")
    isi = ayat.replace(jauh.NAMA[bk], N.BENDA[bk].capitalize())
    x["p"] = ("Turn this rough layout sketch into an unretouched real photograph of somebody's home. Keep the picture frame at the same place, size, angle and proportions as in the sketch, and keep the furniture where it stands. " + isi + " " + sudut + " " + ayats.format("left" if ke == 1 else "right") +
              " The frame is a real object: real wood with subtle uneven grain, softly rounded edges, tight mitred corners, a visible thickness, a slightly darker inner lip, and a natural contact shadow. The wall and floor stay sharp and detailed right up to the edge of the frame. "
              f"Inside the frame is one blank flat sheet of matte white paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in {jauh.NISBAH[saiz]} proportions. "
              "All four corners of the frame are fully visible and nothing stands in front of it. No text, no logos and no other pictures. "
              "Natural true to life colours, neutral white balance, modest contrast, real materials with small imperfections and light wear, fine photographic grain. Shot by an interior photographer on a full frame camera, 50mm lens, f/5.6.")
    x.update(id=f"R{i:03d}", sinar=sinar, tona=((.95, .945, .935), (1.03, 1.015, .985)), susun=fn.__name__, gaya=GAYA[g], dindingnama=ayatd, isi=isi)
    return x


def bina():
    o, ada, i = {}, set(), 0
    for g, senarai in SUSUN.items():
        assert sum(n for _, n in senarai) == 75, (g, sum(n for _, n in senarai))
        for j, fn in enumerate(f for f, n in senarai for _ in range(n)):
            i += 1
            for cuba in range(400):
                x = _satu(i, g, fn, random.Random(f"natural300-{i}-{cuba}"))
                kunci = (x["susun"], x["dindingnama"], x["bingkai"], x["saiz"], x["yaw"])
                if kunci not in ada or cuba > 60 and x["isi"] not in {v["isi"] for v in o.values()}:
                    ada.add(kunci)
                    break
            o[x["id"]] = x
    return o


S = bina()


def lakaran(no, benih=1, s=2):
    A.S[no] = S[no]
    with N._rata():
        return A.lakaran(no, benih, s)


def arahan(no):
    return S[no]["p"]


kamera = A.kamera


def jana(p, emb, no, benih):
    lama = jauh.topeng
    jauh.topeng = lambda q, ql, pg=(), luar=10, dalam=None: A.ASAL(q, ql, pg, 0)
    try:
        return jauh.jana(p, emb, lakaran(no, benih), benih, int(benih >= 500), 4, 480)
    finally:
        jauh.topeng = lama


if __name__ == "__main__":  # helaian lakaran: python adegan_natural300.py keluar.jpg R001 R002 ...
    import sys
    from PIL import Image, ImageDraw
    n = sys.argv[2:]
    T = Image.new("RGB", (10 * 194, -(-len(n) // 10) * 304), "white")
    for j, no in enumerate(n):
        T.paste(lakaran(no, 1, 1)[0].resize((190, 285)), (j % 10 * 194, j // 10 * 304 + 16))
        ImageDraw.Draw(T).text((j % 10 * 194 + 2, j // 10 * 304 + 2), no + " " + S[no]["susun"], fill="black")
    T.save(sys.argv[1], quality=88)
