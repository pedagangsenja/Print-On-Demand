"""60 bilik pandangan jauh, siri kedua (V01-V60, 28 Dis 2026): ruang tamu 20, dapur dan kopi 16, meja solek 14, lorong masuk 6, bilik tidur 4.

Baris sama seperti adegan_jauh.py: (bilik, saiz, bingkai, dinding, yaw, cm bawah poster dari lantai, sinar, arah cahaya, perabot, ayat, pilihan)
Ruang kosong >= 35 cm antara poster dengan perabot rendah di bawahnya; barang tinggi mesti di luar lebar poster.
"""
import jauh
from jauh import (BOUCLE, KRIM, LINEN, OAK, OAKG, PINK, PUTIH, SAGE, TERA, WALNUT, almari, b, bakul, bangku, bantal, buku, bulat, bunga, cawan, jurnal, k, katil, kerusi, lampu,
                  lampu_lantai, malas, meja, permaidani, pokok, rak, tuala)
from adegan_jauh import C, G, H_, LAMPU, NOTA, T, TULIP_P, TULIP_W, bangku_kayu, bekas, kabinet, mesin

jauh.WARNA.update({
    "terakota": ((212, 156, 130), "faded terracotta", "Terakota"), "celery": ((219, 221, 172), "pale celery yellow green", "Hijau"), "zaitun": ((140, 141, 100), "muted olive green", "Hijau"),
    "webster": ((118, 145, 112), "classic medium green", "Hijau"), "tan": ((196, 160, 122), "warm tan", "Coklat muda"), "hutan": ((58, 82, 68), "deep forest green", "Hijau"), "linen": ((214, 201, 180), "natural linen beige", "Coklat muda"),
    "aprikot": ((229, 178, 142), "muted apricot", "Pic"),
})
LUAS2 = {"24x36": .074, "18x24": .080, "16x20": .080, "11x14": .075, "8x10": .070}  # lebih jauh daripada siri pertama: perabot penuh + lantai nampak
TAN, HIJ, DENIM, KARAT, MOCHA = (190, 138, 96), (122, 142, 108), (124, 146, 168), (176, 96, 66), (150, 122, 102)
LEMON = (238, 208, 92)
OAKF, WALF, STOK = "Pale oak floor.", "Warm walnut plank floor.", "All drawers and doors are plain without text."
ROSE_W = "a cream ceramic vase with a short full bunch of white roses"
DAUN = "a rounded white vase with fresh green eucalyptus stems"


def sofa(x0, x1, w, h, kusyen):
    """sofa dua tempat duduk (skala .82 daripada ukuran baris) supaya kedua-dua lengan nampak"""
    f = .82
    return jauh.sofa(x0 * f, x1 * f, w, h, tuple((a * f, c * f, t * .92, wk) for a, c, t, wk in kusyen))


def meja_kopi(x0, x1, w=OAK, z0=104, z1=150, h=34):
    return k(x0 + 6, x0 + 11, 0, h - 4, z0 + 6, z0 + 11, w) + k(x1 - 11, x1 - 6, 0, h - 4, z0 + 6, z0 + 11, w) + k(x0, x1, h - 5, h, z0, z1, w, 9)


def daun(x, z, y, r=6, h=20, bekas_=PUTIH, rx=14, ry=17):
    return bunga(x, z, y, (138, 162, 122), r, h, bekas_, rx, ry)


def meja_depan(x0, x1, h=74, z0=62, z1=118, w=OAK):
    """meja empat kaki di hadapan bangku"""
    return sum((k(x, x + 5, 0, h - 3, z, z + 5, w) for z in (z0 + 3, z1 - 8) for x in (x0 + 3, x1 - 8)), []) + k(x0, x1, h - 4, h, z0, z1, w)


def perapian(x0, x1, h=104, w=PUTIH):
    """perapian putih (rak di atas pada h)"""
    m = (x0 + x1) / 2
    return k(x0 + 6, x1 - 6, 0, h - 6, 0, 16, w) + k(m - 40, m + 40, 0, 70, 16, 17, (92, 82, 74)) + k(x0, x1, h - 6, h, 0, 22, w)


def mangkuk(x, z, y, w=PUTIH, isi=LEMON, r=14):
    return sum((bulat(x + d, y + 10 + e, z, 4.6, 4, isi) for d, e in ((-7, 0), (6, 0), (0, 3))), []) + b(x, y, z, [(-r * .5, 0), (r * .5, 0), (r, 9), (-r, 9)], w)


def papan(x, y, w=OAKG, l=20, h=30):
    return k(x - l / 2, x + l / 2, y, y + h, 1, 3, w, 5)


def balang(x, z, y, w=KRIM, r=6, h=15, n=1):
    return sum((k(x - r + i * (2 * r + 3), x + r + i * (2 * r + 3), y, y + h - i * 3, z - r, z + r, w, 3) + k(x - r + i * (2 * r + 3) + .5, x + r + i * (2 * r + 3) - .5, y + h - i * 3, y + h + 2 - i * 3, z - r, z + r, OAK) for i in range(n)), [])


def cerek(x, z, y, w=KRIM):
    return b(x, y, z, [(-9, 0), (9, 0), (7, 15), (-7, 15)], w) + bulat(x, y + 16, z, 2, 1.6, w) + b(x, y, z, [(9, 4), (14, 5), (14, 13), (8, 14), (8, 12), (12, 11), (12, 7), (9, 6)], w)


def pinggan(x, z, y, n=4, r=12, w=PUTIH):
    return sum((k(x - r, x + r, y + i * 1.6, y + i * 1.6 + 1.2, z - r, z + r, w, 2) for i in range(n)), [])


def cermin(x, z, y, r=13, w=(214, 180, 120)):
    return b(x, y, z, [(-6, 0), (6, 0), (6, 1.4), (-6, 1.4)], w) + b(x, y, z, [(-.9, 0), (.9, 0), (.9, 8), (-.9, 8)], w) + bulat(x, y + 7 + r, z, r, r, w) + bulat(x, y + 7 + r, z, r - 1.2, r - 1.2, (236, 236, 232))


def lilin(x, z, y, w=PUTIH, r=3.6, h=8):
    return b(x, y, z, [(-r, 0), (r, 0), (r, h), (-r, h)], w)


def bar(x, z, w=OAK, h=66):
    return k(x - 17, x - 14, 0, h - 4, z - 12, z - 9, w) + k(x + 14, x + 17, 0, h - 4, z - 12, z - 9, w) + k(x - 16, x + 16, 22, 24, z - 12, z - 10, w) + k(x - 19, x + 19, h - 5, h, z - 18, z + 18, w, 6)


def kerusi_makan(x, z, w=OAKG, h=82):
    return k(x - 21, x - 18, 0, 44, z + 16, z + 19, w) + k(x + 18, x + 21, 0, 44, z + 16, z + 19, w) + k(x - 22, x + 22, 43, 47, z - 20, z + 20, w, 4) + k(x - 22, x + 22, 66, h, z + 16, z + 20, w, 6) + k(x - 21, x - 18, 46, h - 4, z + 16, z + 19, w) + k(x + 18, x + 21, 46, h - 4, z + 16, z + 19, w)


_A = [
    # ================================================================ RUANG TAMU (20)
    ("Ruang tamu", "24x36", C, "terakota", 0, 116, "jeriji", 1, sofa(-104, 104, LINEN, 76, ((-68, -24, 38, KRIM), (-38, -2, 32, KARAT), (34, 74, 36, KRIM))) + permaidani(-130, 130, 104, 200),
     f"{{F}} hangs flat on a {{D}} wall centred above a low natural linen sofa in a warm modern living room. Two cream cushions and one rust cushion lie on the sofa. A cream wool rug covers the floor. {OAKF}"),
    ("Ruang tamu", "24x36", H_, "krim", 0, 116, "jeriji", -1, sofa(-108, 108, TAN, 76, ((-74, -32, 36, KRIM), (30, 72, 36, SAGE))) + permaidani(-130, 130, 104, 200) + meja_kopi(-46, 46, OAKG),
     f"{{F}} hangs flat on a {{D}} wall centred above a low tan leather sofa in a relaxed living room. One cream and one sage cushion lie on the sofa and a low round-edged oak coffee table with nothing on it stands on a cream rug in front. {OAKF}"),
    ("Ruang tamu", "24x36", G, "linen", 0, 116, "jeriji", 1, sofa(-104, 104, HIJ, 76, ((-68, -26, 36, KRIM), (28, 70, 36, TAN))) + permaidani(-130, 130, 104, 200),
     f"{{F}} hangs flat on a {{D}} wall centred above a low olive green velvet sofa in an elegant calm living room. One cream and one tan cushion lie on the sofa and a cream wool rug covers the floor. {WALF}", {"lantai": (170, 126, 92)}),
    ("Ruang tamu", "24x36", C, "sage", 0, 118, "lembut", 1, sofa(-104, 104, PUTIH, 76, ((-70, -28, 38, SAGE), (30, 70, 36, LINEN))) + permaidani(-130, 130, 104, 200),
     f"{{F}} hangs flat on a {{D}} wall centred above a low white slipcovered sofa in a fresh airy living room. One sage and one linen cushion lie on the sofa and a natural jute rug covers the floor. {OAKF}"),
    ("Ruang tamu", "24x36", C, "putih", 16, 112, "jeriji", 1, almari(-70, 80, 70, WALNUT, 42, 4, 1) + daun(-48, 22, 70) + buku(6, 24, 70, (LINEN, KRIM, TERA), 28) + lampu(56, 22, 70, 46, r=16),
     f"{{F}} hangs flat on a {{D}} wall centred above a low walnut sideboard in a mid century living room. {DAUN.capitalize()}, three {NOTA} and a ceramic lamp with a linen shade stand on the sideboard. {STOK} {OAKF}"),
    ("Ruang tamu", "24x36", H_, "tan", 0, 146, "jeriji", 1, perapian(-86, 86) + bunga(-64, 11, 104, r=6, h=16, rx=11, ry=9) + lilin(56, 11, 104, KRIM, 4, 16) + lilin(68, 11, 104, KRIM, 4, 11) + permaidani(-130, 130, 70, 180),
     f"{{F}} hangs flat on a {{D}} wall centred above a simple white fireplace mantel in a warm cosy living room. {TULIP_W.capitalize()} stands at the left end of the mantel and two plain cream pillar candles stand at the right end. The fireplace is clean and unlit and a cream rug lies in front. {OAKF}", {"mata": 140.}),
    ("Ruang tamu", "24x36", G, "celery", -15, 112, "jeriji", -1, malas(-78, -4, 14, 92, KRIM) + bantal(-58, -22, 48, 32, 32, HIJ) + bangku(24, 46, OAK, 50, 17) + cawan(24, 46, 50) + pokok(66, 28, 0, 24, 40, (96, 132, 84), PUTIH, 32),
     f"{{F}} hangs flat on a {{D}} wall above a cream linen armchair in a sunny corner of a living room. An olive cushion lies on the armchair, a small round oak side table with one cream cup stands beside it and a tall leafy plant in a white pot stands on the right. {OAKF}"),
    ("Ruang tamu", "24x36", C, "zaitun", 0, 116, "jeriji", 1, sofa(-106, 106, BOUCLE, 76, ((-72, -30, 38, TAN), (-44, -10, 30, KRIM), (32, 72, 36, KRIM))) + permaidani(-130, 130, 104, 200),
     f"{{F}} hangs flat on a {{D}} wall centred above a low cream boucle sofa in a cosy living room. One tan and two cream cushions lie on the sofa and a cream wool rug covers the floor. {OAKF}"),
    ("Ruang tamu", "24x36", H_, "aprikot", 0, 118, "jeriji", -1, malas(-94, -22, 14, 90, BOUCLE) + malas(22, 94, 14, 90, BOUCLE) + bangku(0, 50, OAK, 46, 16) + cawan(0, 50, 46) + permaidani(-130, 130, 60, 190),
     f"{{F}} hangs flat on a {{D}} wall centred above two matching round cream boucle armchairs in a bright living room. A small round oak side table with one cream cup stands between the armchairs, on a cream rug. {OAKF}"),
    ("Ruang tamu", "24x36", T, "greige", 0, 114, "lembut", -1, sofa(-104, 104, (222, 206, 190), 74, ((-68, -26, 36, PUTIH), (26, 68, 36, PINK))) + permaidani(-130, 130, 104, 200),
     f"{{F}} hangs flat on a {{D}} wall centred above a low oat coloured linen sofa in a soft minimal living room. One white and one blush cushion lie on the sofa and a cream wool rug covers the floor. {OAKF}", {"gantung": "polos"}),
    ("Ruang tamu", "18x24", C, "pic", 0, 110, "jeriji", 1, almari(-60, 60, 72, OAK, 40, 3, 1) + bunga(-42, 20, 72, (240, 176, 170), r=5.5, h=16, rx=11, ry=9) + buku(34, 22, 72, (KRIM, SAGE), 24) + cawan(34, 22, 77.2),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak sideboard in a sunny living room. {TULIP_P.capitalize()} and two {NOTA} with a cream cup on top stand on the sideboard. {STOK} {OAKF}"),
    ("Ruang tamu", "18x24", H_, "webster", 0, 112, "jeriji", 1, meja(-62, 62, OAK, 78, 34) + lampu(-46, 18, 78, 42, r=13) + daun(46, 17, 78, 5, 15, KRIM, 11, 12) + bakul(-28, 26, 17, 32) + bakul(14, 26, 17, 32),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim light oak console table in a living room. {LAMPU.capitalize()} stands on the left, a cream vase with fresh green stems stands on the right, and two round rattan baskets stand on the floor under the table. {OAKF}"),
    ("Ruang tamu", "18x24", C, "putih", -16, 110, "jeriji", -1, malas(-40, 34, 14, 88, KARAT) + bantal(-20, 16, 48, 32, 32, KRIM) + lampu_lantai(56, 26, 150),
     f"{{F}} hangs flat on a {{D}} wall above a rust coloured velvet armchair in a cheerful living room corner. A cream cushion lies on the armchair and a slim wooden floor lamp with a linen shade stands on the right, well away from the frame. {OAKF}", {"px": .47}),
    ("Ruang tamu", "18x24", G, "krim", 0, 112, "jeriji", 1, sofa(-98, 98, DENIM, 74, ((-54, -18, 34, PUTIH), (20, 54, 32, KRIM))),
     f"{{F}} hangs flat on a {{D}} wall centred above a low dusty blue linen sofa in a calm coastal living room. One white and one cream cushion lie on the sofa. {OAKF}"),
    ("Ruang tamu", "18x24", C, "hutan", 0, 112, "jeriji", -1, sofa(-98, 98, BOUCLE, 74, ((-54, -18, 34, TAN), (18, 54, 34, KRIM))),
     f"{{F}} hangs flat on a {{D}} wall centred above a low cream boucle sofa in a rich moody living room. One tan and one cream cushion lie on the sofa. {OAKF}"),
    ("Ruang tamu", "18x24", H_, "kuning", 15, 108, "jeriji", 1, k(-60, 60, 0, 42, 6, 46, PUTIH) + k(-58, 58, 42, 48, 7, 45, LINEN, 4) + bantal(-52, -18, 47, 32, 9, PUTIH) + bantal(-24, 6, 47, 26, 16, SAGE),
     f"{{F}} hangs flat on a {{D}} wall above a low built-in white bench with a linen seat pad in a sunny living room nook. One white and one sage cushion lean against the wall. {OAKF}"),
    ("Ruang tamu", "16x20", C, "terakota", 0, 112, "jeriji", -1, almari(-56, 56, 70, PUTIH, 40, 2, 1) + lampu(-38, 20, 70, 38, r=11) + buku(32, 22, 70, (KRIM, TERA), 22),
     f"{{F}} hangs flat on a {{D}} wall centred above a low white sideboard in a warm living room. {LAMPU.capitalize()} stands on the left and two {NOTA} lie on the right. {STOK} {OAKF}"),
    ("Ruang tamu", "16x20", G, "sage", 0, 112, "jeriji", 1, malas(-37, 37, 14, 88, TAN) + bantal(-18, 18, 48, 32, 32, KRIM),
     f"{{F}} hangs flat on a {{D}} wall centred above a tan leather armchair in a quiet corner of a living room. One cream linen cushion lies on the armchair. {WALF}", {"lantai": (170, 126, 92)}),
    ("Ruang tamu", "16x20", H_, "pink", 0, 112, "jeriji", 1, sofa(-92, 92, PUTIH, 74, ((-48, -14, 32, PINK), (18, 50, 30, KRIM))),
     f"{{F}} hangs flat on a {{D}} wall centred above a low white boucle sofa in a sweet feminine living room. One dusty pink and one cream cushion lie on the sofa. {OAKF}"),
    ("Ruang tamu", "11x14", C, "linen", 0, 112, "jeriji", 1, almari(-50, 50, 72, OAK, 40, 2, 1) + bunga(-29, 18, 72, r=4, h=12, rx=8, ry=7) + buku(26, 20, 72, (KRIM, PINK), 20),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak cabinet in a calm living room. {TULIP_W.capitalize()} stands on the left and two small {NOTA} lie on the right. {STOK}"),
    # ================================================================ DAPUR DAN KOPI (16)
    ("Dapur dan kopi", "24x36", C, "putih", 0, 134, "jeriji", 1, kabinet(-120, 120, 88, SAGE, OAK) + balang(-86, 24, 92, KRIM, 6, 17, 2) + mangkuk(58, 32, 92) + daun(84, 20, 92, 5, 14, PUTIH, 10, 11),
     f"{{F}} hangs flat on a {{D}} wall centred above a kitchen counter in a sunny cottage kitchen. Sage green cabinets with small wooden knobs carry a light oak worktop. Two plain cream ceramic jars with wooden lids stand at the far left, a white bowl of lemons and {DAUN} stand at the right. {OAKF}", {"mata": 138.}),
    ("Dapur dan kopi", "24x36", H_, "krim", 0, 118, "jeriji", 1, meja(-70, 70, OAK, 75, 84) + bunga(-2, 44, 75, r=5, h=11, rx=11, ry=7) + kerusi_makan(-34, 98) + kerusi_makan(34, 98),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak dining table in a bright dining corner. A short cream vase with a low bunch of white flowers stands in the middle of the table and two simple oak chairs with woven seats stand in front of it. {OAKF}", {"mata": 138.}),
    ("Dapur dan kopi", "24x36", C, "sage", 15, 116, "jeriji", 1, meja(-58, 58, PUTIH, 75, 80) + mangkuk(0, 40, 75, OAKG, (226, 150, 92), 13) + kerusi_makan(-28, 96, OAKG) + kerusi_makan(34, 92, OAKG),
     f"{{F}} hangs flat on a {{D}} wall above a simple rectangular white dining table with four straight legs in a sunny breakfast nook. A wooden bowl of oranges stands on the table and two light wood chairs stand at the table. {OAKF}", {"mata": 138.}),
    ("Dapur dan kopi", "24x36", G, "terakota", 0, 118, "jeriji", -1, k(-104, 104, 0, 44, 4, 48, OAKG) + k(-102, 102, 44, 50, 5, 47, KRIM, 4) + bantal(-92, -56, 48, 32, 9, KRIM) + bantal(58, 94, 48, 32, 9, KARAT) + meja_depan(-50, 50) + cawan(-16, 84, 74) + cawan(12, 88, 74),
     f"{{F}} hangs flat on a {{D}} wall centred above a wooden dining bench with a cream seat pad in a warm breakfast nook. One cream and one rust cushion lean against the wall at the ends of the bench. A simple rectangular light oak table with four straight legs, one at each corner, stands in front of the bench with two cream cups on it. {OAKF}", {"mata": 138.}),
    ("Dapur dan kopi", "18x24", C, "krim", 0, 132, "jeriji", 1, kabinet(-90, 90, 88, OAK, PUTIH) + mesin(-54, 28, 92) + cawan(44, 30, 92, PUTIH, 4.5, 8) + cawan(56, 32, 92, KRIM, 4.5, 8),
     f"{{F}} hangs flat on a {{D}} wall centred above a white stone kitchen counter in a sunny coffee corner. A small plain cream espresso machine stands at the far left, well below and to the left of the frame, and two ceramic cups stand on the right. Light oak cabinets are below the counter.", {"mata": 134.}),
    ("Dapur dan kopi", "18x24", H_, "webster", 0, 132, "jeriji", -1, kabinet(-90, 90, 88, PUTIH, OAK) + cerek(-48, 28, 92) + balang(40, 26, 92, KRIM, 6, 14, 2),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak kitchen counter. A plain cream kettle stands on the left and two plain cream ceramic jars with wooden lids stand on the right. White cabinets with small wooden knobs are below the counter.", {"mata": 134.}),
    ("Dapur dan kopi", "18x24", G, "celery", 0, 132, "jeriji", 1, kabinet(-90, 90, 88, (236, 226, 208), OAKG) + mangkuk(-44, 30, 92, PUTIH, LEMON, 13) + daun(48, 24, 92, 5, 13, PUTIH, 10, 11),
     f"{{F}} hangs flat on a {{D}} wall centred above an oak kitchen counter in a cheerful sunny kitchen. A white bowl of lemons stands on the left and {DAUN} stands on the right. Cream cabinets are below the counter.", {"mata": 134.}),
    ("Dapur dan kopi", "18x24", T, "aprikot", 0, 130, "jeriji", 1, kabinet(-90, 90, 88, PUTIH, PUTIH) + pinggan(-44, 30, 92, 4, 12, KRIM) + cawan(-44, 30, 99, KRIM) + bunga(46, 24, 92, r=5, h=13, rx=10, ry=8),
     f"{{F}} hangs flat on a {{D}} wall centred above a white kitchen counter. A small stack of cream plates with one cup on top stands on the left and {TULIP_W} stands on the right. White cabinets are below the counter.", {"gantung": "pita", "mata": 134.}),
    ("Dapur dan kopi", "16x20", C, "pink", 0, 130, "jeriji", 1, kabinet(-86, 86, 88, PUTIH, OAK) + mesin(-46, 28, 92, PINK) + cawan(34, 30, 92, PUTIH) + cawan(45, 32, 92, PINK),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak kitchen counter in a sweet coffee corner. A small plain blush pink espresso machine stands at the far left, well below the frame, and one white and one pink cup stand on the right. White cabinets are below the counter.", {"mata": 132.}),
    ("Dapur dan kopi", "16x20", H_, "putih", 0, 112, "jeriji", -1, meja(-50, 50, OAK, 75, 70) + mangkuk(0, 36, 75, PUTIH, LEMON, 11) + kerusi_makan(-2, 90),
     f"{{F}} hangs flat on a {{D}} wall centred above a small light oak kitchen table. One white bowl of lemons stands on the table and one simple oak chair stands in front of it. {OAKF}", {"mata": 130.}),
    ("Dapur dan kopi", "16x20", G, "linen", 0, 130, "jeriji", 1, kabinet(-86, 86, 88, HIJ, PUTIH) + cerek(-40, 28, 92, PUTIH) + cawan(32, 30, 92, KRIM) + cawan(43, 32, 92, PUTIH),
     f"{{F}} hangs flat on a {{D}} wall centred above a white stone kitchen counter. A plain white kettle stands on the left and two ceramic cups stand on the right. Olive green cabinets with small brass knobs are below the counter.", {"mata": 132.}),
    ("Dapur dan kopi", "16x20", C, "biru", -15, 130, "jeriji", -1, kabinet(-80, 80, 88, OAK, PUTIH) + daun(-38, 24, 92, 5, 13, PUTIH, 9, 10) + pinggan(34, 28, 92, 4, 11) + cawan(34, 28, 99, PUTIH),
     f"{{F}} hangs flat on a {{D}} wall above a white kitchen counter in a fresh bright kitchen. {DAUN.capitalize()} stands on the left and a small stack of white plates with one white cup on top stands on the right. Light oak cabinets are below the counter.", {"mata": 132.}),
    ("Dapur dan kopi", "11x14", C, "sage", 0, 128, "jeriji", 1, kabinet(-70, 70, 88, PUTIH, OAK) + cawan(-30, 28, 92, KRIM) + cawan(-20, 32, 92, PUTIH) + bunga(29, 22, 92, r=4, h=11, rx=8, ry=7),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak kitchen counter. Two ceramic cups stand on the left and {TULIP_W} stands on the right. White cabinets are below the counter.", {"mata": 126.}),
    ("Dapur dan kopi", "11x14", H_, "krim", 0, 128, "jeriji", -1, kabinet(-70, 70, 88, SAGE, PUTIH) + mangkuk(-28, 28, 92, OAKG, LEMON, 11) + cawan(27, 26, 92, PUTIH),
     f"{{F}} hangs flat on a {{D}} wall centred above a white kitchen counter. A small wooden bowl of lemons stands on the left and one white cup stands on the right. Sage green cabinets are below the counter.", {"mata": 126.}),
    ("Dapur dan kopi", "11x14", C, "terakota", 0, 126, "jeriji", 1, rak(-46, 46, 88, OAK, 22) + cawan(-32, 11, 88, KRIM) + cawan(-22, 11, 88, PUTIH) + balang(24, 11, 88, KRIM, 5, 12, 1),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak floating shelf in a warm coffee corner. Two ceramic cups stand on the left of the shelf and one plain cream ceramic jar with a wooden lid stands on the right.", {"mata": 124.}),
    ("Dapur dan kopi", "8x10", G, "putih", 0, 128, "jeriji", 1, kabinet(-60, 60, 88, OAK, PUTIH) + cawan(-20, 26, 92, KRIM) + daun(22, 22, 92, 3.6, 10, PUTIH, 7, 7),
     f"{{F}} hangs flat on a {{D}} wall centred above a white kitchen counter. One cream cup stands on the left and a small white vase with green stems stands on the right. Light oak cabinets are below the counter.", {"mata": 122.}),
    # ================================================================ MEJA SOLEK (14)
    ("Meja solek", "24x36", C, "pink", 0, 114, "jeriji", 1, meja(-62, 62, PUTIH, 76, 46, laci=118) + lampu(-46, 20, 76, 40, r=12) + bunga(46, 20, 76, (244, 190, 184), r=5, h=14, rx=11, ry=9) + bekas(24, 24, 76, KRIM, 5, 9) + bangku(0, 70, PINK, 46, 21) + permaidani(-110, 110, 40, 170),
     f"{{F}} hangs flat on a {{D}} wall centred above a white vanity table with one long drawer in a romantic feminine bedroom. {LAMPU.capitalize()} stands on the left, a small round cream ceramic jar and a vase with pink roses stand on the right, and a round blush velvet stool stands in front on a cream rug. {OAKF}"),
    ("Meja solek", "24x36", G, "krim", 16, 114, "jeriji", 1, meja(-60, 60, WALNUT, 76, 46, laci=112) + bunga(-44, 20, 76, r=5, h=15, rx=11, ry=9) + cermin(42, 18, 76, 12) + bangku(0, 70, BOUCLE, 46, 21),
     f"{{F}} hangs flat on a {{D}} wall above a walnut vanity table in an elegant bedroom. {ROSE_W.capitalize()} stands on the left, a small round tabletop mirror with a thin brass rim stands on the right, and a round cream boucle stool stands in front. {OAKF}"),
    ("Meja solek", "24x36", C, "terakota", 0, 114, "jeriji", -1, meja(-60, 60, OAK, 76, 46) + daun(-44, 20, 76, 5, 14, KRIM, 11, 12) + bekas(30, 22, 76, KRIM, 5.4, 10) + lilin(46, 20, 76, PUTIH, 4, 8) + kerusi(0, 74, KRIM),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak vanity table in a sunny warm bedroom. A cream vase with fresh green stems stands on the left, a round cream ceramic jar with a lid and one plain white candle stand on the right, and a simple cream linen upholstered dining chair with four light wood legs, seen from behind, is tucked under the table. {OAKF}"),
    ("Meja solek", "18x24", C, "putih", 0, 112, "jeriji", 1, meja(-52, 52, PUTIH, 76, 44, laci=98) + bunga(-36, 20, 76, (244, 190, 184), r=5, h=14, rx=10, ry=8) + bekas(26, 22, 76, PINK, 5, 9) + lilin(40, 20, 76, KRIM) + bangku(0, 68, PINK, 46, 20),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim white vanity table in a soft romantic bedroom. A white vase with pink roses stands on the left, a small round blush ceramic jar and one plain cream candle stand on the right, and a blush velvet stool stands in front. {OAKF}"),
    ("Meja solek", "18x24", H_, "sage", 0, 112, "jeriji", 1, meja(-52, 52, OAK, 76, 44, laci=98) + lampu(-36, 20, 76, 36, r=11) + bekas(28, 22, 76, KRIM, 5, 9) + cawan(41, 20, 76, PUTIH) + bangku(0, 68, BOUCLE, 46, 20),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak vanity table in a calm bedroom. {LAMPU.capitalize()} stands on the left, a small round cream ceramic jar and one white cup stand on the right, and a round cream boucle stool stands in front. {OAKF}"),
    ("Meja solek", "18x24", G, "ros", -15, 112, "jeriji", -1, meja(-52, 50, PUTIH, 76, 44) + cermin(-36, 18, 76, 11) + bunga(36, 20, 76, r=5, h=13, rx=10, ry=8),
     f"{{F}} hangs flat on a {{D}} wall above a slim white vanity table in a feminine bedroom. A small round tabletop mirror with a thin brass rim stands on the left, {TULIP_W} stands on the right. Nothing stands in front of the table. {OAKF}"),
    ("Meja solek", "16x20", C, "pic", 0, 110, "jeriji", 1, meja(-48, 48, PUTIH, 76, 44) + bunga(-32, 20, 76, r=4.6, h=13, rx=9, ry=8) + bekas(28, 22, 76, PINK, 5, 9) + bangku(0, 66, BOUCLE, 46, 19),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim white vanity table in a sunny bedroom. {ROSE_W.capitalize()} stands on the left, a small round blush ceramic jar with a lid stands on the right, and a round cream boucle stool stands in front."),
    ("Meja solek", "16x20", G, "greige", 0, 110, "lembut", 1, meja(-48, 48, WALNUT, 76, 44) + lampu(-33, 20, 76, 34, r=10) + bekas(24, 22, 76, KRIM, 4.6, 8) + lilin(36, 20, 76) + bangku(0, 66, KRIM, 46, 19),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim walnut vanity table in a quiet elegant bedroom. {LAMPU.capitalize()} stands on the left, a small round cream ceramic jar and one plain white candle stand on the right, and a cream stool stands in front."),
    ("Meja solek", "16x20", T, "lavender", 0, 108, "jeriji", 1, meja(-48, 48, PUTIH, 76, 44) + bunga(-32, 20, 76, (216, 196, 226), r=4.6, h=13, rx=9, ry=8) + bekas(28, 22, 76, KRIM, 5, 9) + bangku(0, 66, PUTIH, 46, 19),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim white vanity table in a dreamy bedroom. A white vase with soft lilac flowers stands on the left, a small round cream ceramic jar stands on the right, and a white boucle stool stands in front.", {"gantung": "pita"}),
    ("Meja solek", "11x14", C, "ros", 0, 108, "jeriji", 1, meja(-60, 60, PUTIH, 76, 44) + bunga(-29, 20, 76, r=4, h=11, rx=8, ry=7) + bekas(26, 22, 76, KRIM, 4.6, 8),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim white vanity table in a romantic bedroom. {ROSE_W.capitalize()} stands on the left and one small round cream ceramic jar with a lid stands on the right."),
    ("Meja solek", "11x14", H_, "krim", 0, 108, "jeriji", -1, meja(-60, 60, OAK, 76, 44) + lampu(-31, 18, 76, 30, r=8.5) + bekas(25, 22, 76, PINK, 4.4, 8) + lilin(35, 20, 76, PUTIH, 3, 6),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak vanity table. {LAMPU.capitalize()} stands on the left and one small round blush ceramic jar and a small plain white candle stand on the right."),
    ("Meja solek", "11x14", G, "celery", 0, 108, "jeriji", 1, meja(-60, 60, PUTIH, 76, 44) + bekas(-26, 22, 76, KRIM, 5, 9) + bunga(28, 20, 76, (244, 190, 184), r=4, h=11, rx=8, ry=7),
     f"{{F}} hangs flat on a {{D}} wall centred above a white vanity table in a fresh sunny bedroom. One small round cream ceramic jar with a lid stands on the left and a white vase with pink roses stands on the right."),
    ("Meja solek", "8x10", C, "pink", 0, 106, "jeriji", 1, meja(-50, 50, OAK, 76, 44) + bekas(-19, 21, 76, KRIM, 4.4, 8) + bunga(22, 20, 76, r=3.6, h=9, rx=6, ry=5),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak vanity table. One small round cream ceramic jar with a lid stands on the left and a small white vase with white roses stands on the right."),
    ("Meja solek", "8x10", G, "putih", 0, 106, "jeriji", -1, meja(-50, 50, PUTIH, 76, 44) + bunga(-22, 20, 76, (244, 190, 184), r=3.6, h=9, rx=6, ry=5) + lilin(16, 22, 76, KRIM, 3.4, 7) + bekas(26, 20, 76, PINK, 3.6, 6),
     f"{{F}} hangs flat on a {{D}} wall centred above a white vanity table. A small white vase with pink roses stands on the left, and one plain cream candle and one very small round blush ceramic jar stand on the right."),
    # ================================================================ LORONG MASUK (6)
    ("Lorong masuk", "24x36", H_, "putih", 0, 114, "jeriji", 1, meja(-62, 62, OAK, 78, 34) + lampu(-46, 18, 78, 42, r=13) + mangkuk(44, 17, 78, PUTIH, PUTIH, 10)[-1:] + bakul(-26, 26, 18, 34) + bakul(20, 26, 18, 34),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim light oak console table in a bright welcoming entryway. {LAMPU.capitalize()} stands on the left, one small empty white ceramic bowl stands on the right, and two round rattan baskets stand on the floor under the table. {OAKF}"),
    ("Lorong masuk", "24x36", C, "webster", 0, 112, "jeriji", -1, bangku_kayu(-64, 64, 45, 6, 44) + bantal(-54, -18, 45, 32, 9, KRIM) + bantal(22, 56, 45, 30, 9, TAN) + bakul(88, 26, 16, 38),
     f"{{F}} hangs flat on a {{D}} wall centred above a simple light oak bench in a welcoming entryway. One cream and one tan cushion lean against the wall on the bench and a tall round rattan basket stands on the floor on the right. {OAKF}"),
    ("Lorong masuk", "18x24", G, "terakota", 0, 112, "jeriji", 1, meja(-54, 54, WALNUT, 78, 34) + bunga(-40, 17, 78, r=5, h=15, rx=10, ry=8) + buku(32, 17, 78, (KRIM, LINEN), 22),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim walnut console table in a warm entryway. {TULIP_W.capitalize()} stands on the left and two {NOTA} lie on the right. {OAKF}"),
    ("Lorong masuk", "18x24", C, "krim", 16, 112, "jeriji", 1, almari(-46, 46, 76, PUTIH, 34, 2, 1) + daun(-30, 17, 76, 5, 14, KRIM, 10, 11) + lilin(28, 17, 76, PUTIH, 3.6, 8),
     f"{{F}} hangs flat on a {{D}} wall above a small white cabinet with two doors in a sunny entryway. A cream vase with fresh green stems stands on the left and one plain white candle stands on the right. {STOK} {OAKF}"),
    ("Lorong masuk", "16x20", H_, "tan", 0, 112, "jeriji", 1, meja(-48, 48, OAK, 78, 34) + lampu(-33, 17, 78, 36, r=10.5) + bunga(34, 17, 78, r=4.6, h=13, rx=9, ry=8),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim light oak console table in a warm entryway. {LAMPU.capitalize()} stands on the left and {TULIP_W} stands on the right. {OAKF}"),
    ("Lorong masuk", "16x20", C, "zaitun", 0, 108, "jeriji", -1, bangku_kayu(-52, 52, 45, 6, 42) + bantal(-44, -12, 45, 30, 9, KRIM) + k(16, 44, 45, 54, 12, 38, LINEN, 4),
     f"{{F}} hangs flat on a {{D}} wall centred above a simple light oak bench in an entryway. One cream cushion leans against the wall on the left and a folded beige linen blanket lies on the right. {OAKF}"),
    # ================================================================ BILIK TIDUR (4)
    ("Bilik tidur", "24x36", C, "terakota", 0, 138, "jeriji", 1, katil(-84, 84, 94, LINEN, PUTIH, PUTIH, TERA, LINEN),
     "{F} hangs flat on a {D} wall centred high above a bed with a very low linen headboard, with a wide band of empty wall between the headboard and the frame, crisp white bedding, two white pillows, one terracotta cushion and a beige linen throw, seen straight on from the foot of the bed.", {"mata": 138.}),
    ("Bilik tidur", "24x36", G, "celery", 0, 138, "jeriji", -1, katil(-84, 84, 92, OAK, PUTIH, KRIM, SAGE, None),
     "{F} hangs flat on a {D} wall centred high above a bed with a very low light oak headboard, with a wide band of empty wall between the headboard and the frame, fluffy cream linen bedding, two white pillows and one sage cushion, seen straight on from the foot of the bed.", {"mata": 138.}),
    ("Bilik tidur", "18x24", H_, "linen", 0, 114, "jeriji", 1, almari(-56, 56, 78, OAK, 44, 2, 3) + bunga(-40, 20, 78, r=5, h=14, rx=10, ry=8) + bekas(34, 22, 78, KRIM, 5, 9),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak chest of drawers in a calm sunny bedroom. {TULIP_W.capitalize()} stands on the left and one round cream ceramic jar with a lid stands on the right. {STOK}"),
    ("Bilik tidur", "16x20", C, "sage", 0, 112, "jeriji", -1, almari(-52, 52, 76, PUTIH, 44, 2, 3) + lampu(-34, 20, 76, 34, r=10) + buku(30, 22, 76, (KRIM, PINK), 22),
     f"{{F}} hangs flat on a {{D}} wall centred above a white chest of drawers with small wooden knobs in a fresh bedroom. {LAMPU.capitalize()} stands on the left and two {NOTA} lie on the right. {STOK}"),
]
S = {f"V{i:02d}": jauh._bilik(f"V{i:02d}", *r[:10], {"luas": LUAS2[r[1]], "py": .34, **(r[10] if len(r) > 10 else {})}) for i, r in enumerate(_A, 1)}
assert len(S) == 60


def arahan(no):
    return S[no]["p"]


def jana(p, emb, no, benih):
    return jauh.jana(p, emb, jauh.lakaran(S[no], benih), benih, 3, 4, 480)


if __name__ == "__main__":
    import collections
    import sys
    from PIL import Image, ImageDraw
    for f in ("kumpulan", "saiz", "bingkai", "dinding", "yaw"):
        print(f, dict(collections.Counter(x[f] for x in S.values())))
    L = list(S) if sys.argv[1] == "semua" else sys.argv[1].split(",")
    T_ = Image.new("RGB", (10 * 196, -(-len(L) // 10) * 306), "white")
    d = ImageDraw.Draw(T_)
    for i, n in enumerate(L):
        im = jauh.lakaran(S[n], 1, 1)[0].resize((192, 288))
        T_.paste(im, (i % 10 * 196, i // 10 * 306 + 14))
        d.text((i % 10 * 196 + 3, i // 10 * 306 + 1), f"{n} {S[n]['saiz']} {S[n]['dinding']}", fill="black")
    T_.save(sys.argv[2], quality=88)
