"""24 mockup lemah dalam My mockup (audit 26 Dis 2026) yang dijana semula di bawah nombor M yang sama.

Punca lama: kain bersulam berbintik (7), jubin lukisan bertompok (10), renda berlubang (5), bilik sama dengan nombor lain (2).
Pembaikan: permukaan polos (kapas, linen krim / pink / sage / biru, plaster krim) dengan tema benda yang sama. Saiz dan warna bingkai tidak berubah.
ATAS24: (nombor M, saiz, bingkai, permukaan, warna, nama kain dalam ayat cahaya, arah cahaya, pusingan darjah, benda, ayat)
"""
from jauh import CM, KRIM, OAK, PUTIH, b, bulat, bunga, buku, cawan, k, meja

C, H_ = "kayu cerah", "hitam"
KAPAS = ("a smooth plain white cotton bedspread with a few soft natural folds", (248, 244, 238), "white cotton")
LINEN = ("a smooth plain cream linen tablecloth with a few soft natural creases", (241, 231, 212), "cream linen")
KRIMP = ("a perfectly plain smooth warm cream plaster surface in one even colour, without veins, specks or spots", (237, 226, 207), "cream plaster")
SAGEL = ("a smooth plain pale sage green linen tablecloth with a few soft natural creases", (208, 215, 192), "sage linen")
BIRUL = ("a smooth plain pale powder blue linen tablecloth with a few soft natural creases", (208, 221, 230), "blue linen")
PINK = ("a smooth plain blush pink linen cloth with a few soft natural creases", (241, 213, 205), "blush linen")
SUDUT = {"ka": (-1, 1, "top left"), "kb": (-1, -1, "bottom left"), "na": (1, 1, "top right"), "nb": (1, -1, "bottom right")}


def _titik(saiz, sudut):
    """pusat benda di penjuru gambar (cm dari pusat poster), sebahagian terpotong tepi"""
    w, h = CM[saiz]
    sx, sy, nama = SUDUT[sudut]
    return sx * (w / 2 + .5), sy * (h / 2 + (9.5 if saiz == "8x10" else 11.5)), nama


def teh(saiz, sudut):
    x, y, n = _titik(saiz, sudut)
    return bulat(x, y, 1, 7.6, 7.6, (250, 248, 244)) + bulat(x, y, 1.5, 6.4, 6.4, (238, 234, 227)) + bulat(x, y, 6, 4.4, 4.4, (252, 250, 246)) + bulat(x, y, 6, 3.7, 3.7, (196, 138, 88)), \
        f"One plain white porcelain cup of tea on a saucer stands in the {n} corner, partly cut off by the picture edge."


def lemon(saiz, sudut):
    x, y, n = _titik(saiz, sudut)
    return [("d", (x - 2, y + 1, 1), (6, 3), (120, 150, 92))] + bulat(x - 1.5, y, 2, 3.9, 3.1, (247, 218, 100)) + bulat(x + 5, y + (2.5 if y > 0 else -2.5), 2, 3.7, 3.0, (250, 224, 118)), \
        f"Two whole yellow lemons with a few green leaves lie in the {n} corner."


def pic(saiz, sudut):
    x, y, n = _titik(saiz, sudut)
    return bulat(x - 2, y, 2, 3.8, 3.7, (246, 184, 146)) + bulat(x + 5.2, y + (2 if y > 0 else -2), 2, 3.6, 3.5, (243, 170, 138)), f"Two ripe peaches lie in the {n} corner."


def tulip(saiz, sudut, warna="white", rgb=(252, 249, 242)):
    x, y, n = _titik(saiz, sudut)
    sx = 1 if x > 0 else -1
    o = []
    for i in range(5):
        o += b(x + sx * 2, y, 1, [(-sx * 5, -1.6 + i * .8), (sx * 12, -4 + i * 2), (sx * 12, -3.3 + i * 2), (-sx * 5, -1.2 + i * .8)], (134, 160, 108))
    return o + [("d", (x - sx * 4, y, 2), (4.6, 3.6), rgb), ("d", (x + sx * 3, y, 1.5), (5, 3.4), (128, 156, 104))], f"A short bunch of fresh {warna} tulips lies in the {n} corner, its stems cut off by the picture edge."


def napkin(saiz, sudut, warna="white", rgb=(251, 249, 245)):
    x, y, n = _titik(saiz, sudut)
    return b(x, y, .6, [(-8, -4), (7, -6.5), (9, 5), (-6, 7.5)], rgb) + b(x, y, .9, [(-7.4, -1.5), (7.8, -4), (8.6, 1), (-6.6, 3.6)], tuple(int(v * .97) for v in rgb)), \
        f"A folded plain {warna} linen napkin lies in the {n} corner, partly cut off by the picture edge."


def _baris(m, saiz, bk, alas, ke, pusing, *benda):
    o, ayat = [], []
    for f, sudut, *lain in benda:
        x, a = f(saiz, sudut, *lain)
        o += x
        ayat.append(a)
    return (m, saiz, bk, *alas, ke, pusing, o, " ".join(ayat))


P_ = ("pink", (244, 176, 170))
ATAS24 = [
    _baris("M1014", "8x10", C, LINEN, 1, 0, (pic, "ka"), (napkin, "nb")),
    _baris("M1031", "8x10", C, KAPAS, 1, 0, (tulip, "nb"),),
    _baris("M1073", "11x14", C, KAPAS, -1, 0, (teh, "ka"), (tulip, "nb", *P_)),
    _baris("M1201", "8x10", C, PINK, 1, 0, (tulip, "ka"),),
    _baris("M1220", "8x10", C, KAPAS, -1, 8, (tulip, "kb", *P_),),
    _baris("M1255", "8x10", H_, KAPAS, 1, 0, (teh, "nb"),),
    _baris("M1285", "8x10", C, LINEN, -1, 0, (tulip, "na"), (teh, "kb")),
    _baris("M0413", "11x14", C, BIRUL, 1, 0, (lemon, "ka"), (napkin, "nb")),
    _baris("M0433", "11x14", C, LINEN, -1, 0, (lemon, "nb"), (teh, "ka")),
    _baris("M0613", "8x10", C, BIRUL, -1, 0, (lemon, "na"),),
    _baris("M0719", "8x10", C, SAGEL, 1, 0, (lemon, "nb"), (napkin, "ka")),
    _baris("M0795", "8x10", C, KRIMP, 1, -8, (lemon, "ka"),),
    _baris("M0811", "11x14", C, KRIMP, -1, 0, (lemon, "kb"), (tulip, "na")),
    _baris("M0867", "8x10", C, LINEN, 1, 8, (lemon, "ka"),),
    _baris("M0905", "8x10", H_, KRIMP, -1, 0, (lemon, "kb"), (napkin, "na")),
    _baris("M0926", "8x10", H_, LINEN, 1, 0, (lemon, "nb"),),
    _baris("M0958", "11x14", C, SAGEL, -1, 8, (lemon, "ka"), (teh, "nb")),
    _baris("M1024", "11x14", C, LINEN, 1, 0, (teh, "nb"), (tulip, "ka")),
    _baris("M1076", "11x14", C, PINK, -1, 0, (teh, "ka"), (napkin, "nb")),
    _baris("M1167", "11x14", C, SAGEL, 1, 0, (teh, "nb"), (tulip, "ka", *P_)),
    _baris("M1213", "11x14", C, KAPAS, 1, -8, (teh, "na"), (tulip, "kb")),
    _baris("M1277", "11x14", H_, LINEN, -1, 0, (teh, "kb"), (tulip, "na", *P_)),
]
BILIK = [
    ("M0944", "Sudut baca", "16x20", C, "lavender", -17, 86, "jeriji", -1,
     meja(-70, 60, PUTIH, 74, 34) + bunga(-34, 16, 74, r=4.5, h=11, rx=8, ry=7) + buku(16, 18, 74, (KRIM, (240, 206, 198)), 20),
     "{F} hangs flat on a {D} wall just above a slim white console table in a dreamy sunny room. A small white vase with a full bunch of white tulips stands on the left and two small plain notebooks without any text lie flat on the table.", {"luas": .29, "py": .45}),
    ("M0959", "Sudut baca", "18x24", C, "biru", 17, 86, "jeriji", 1,
     meja(-60, 70, OAK, 74, 34) + bunga(38, 16, 74, (244, 176, 170), 4.5, 11, PUTIH, 8, 7) + buku(-8, 18, 74, (KRIM, (240, 206, 198)), 20),
     "{F} hangs flat on a {D} wall just above a slim light oak console table in a dreamy sunny room. Two small plain notebooks without any text lie on the table and a small white vase with a full bunch of pink tulips stands on the right.", {"luas": .29, "py": .45}),
]
