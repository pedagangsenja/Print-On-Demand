"""12 sampel gaya popular pilihan Azim (H01-H12, 29 Dis 2026): dinding papan kayu, retro 70-an, sofa pink, papan hijau pudar.

Gaya sahaja; gambar penjual lain tidak diberi kepada model dan susunan bilik kita sendiri. Poster besar (~28-33% gambar) kerana itu yang Azim pilih.
belakang = perabot di belakang bingkai (dilukis dahulu); depan = perabot biasa (dilukis selepas bingkai, tidak boleh menutupnya).
diri = cm: bingkai berdiri dan bersandar pada jarak itu dari dinding (0 = pada dinding); None = tergantung.
"""
import math

import numpy as np

import jauh
from jauh import BOUCLE, KRIM, LINEN, OAKG, PUTIH, WALNUT, almari, b, bantal, bulat, bunga, cawan, k, katil_sisi, permaidani, pokok, sofa
from adegan_jauh import C, G, H_, bangku_kayu

KUN = "kayu kuning"
jauh.KAYU[KUN] = ((240, 192, 62), (226, 172, 44))
jauh.NAMA[KUN] = "A thin sunny yellow painted wood poster frame"
PINE, MINT, OREN, ZAITUN, MERAH, PINKS, KARAT, PAKIS = (196, 134, 76), (190, 210, 196), (206, 104, 44), (112, 112, 52), (150, 36, 34), (242, 190, 186), (172, 90, 56), (96, 124, 72)
jauh.WARNA.update({"pine": (PINE, "", "Coklat"), "mint": (MINT, "", "Hijau"), "putihhangat": ((244, 234, 220), "", "Putih"), "oker2": ((216, 168, 96), "", "Kuning"), "pinklembut": ((246, 222, 216), "", "Pink")})
PAPAN = "wall of warm honey pine planks, vertical tongue and groove boards with natural knots and grain"
BEAD = "wall of narrow vertical wooden beadboard painted in soft faded sage mint green"
LK, LO, LP = (150, 100, 62), (222, 194, 154), (240, 236, 228)
FILEM = "Warm editorial interior photograph shot on film, golden natural sunlight, rich honey and cream tones, soft real shadows, real material texture, 35mm lens, crisp detail."
CERIA = "Bright cheerful editorial home photograph, warm golden sunlight, fresh soft colours, airy and lovely, soft real shadows, real material texture, 35mm lens, crisp detail."


def papan(lebar, y1=300, y0=9):
    return tuple((x, x + lebar, y0, y1) for x in np.arange(-240, 240, lebar))


def cendawan(x, z, y, w, h=38, r=17):
    """lampu cendawan: tapak + kubah"""
    kubah = [(r * math.cos(t), h * .52 + h * .46 * math.sin(t)) for t in np.linspace(0, math.pi, 20)]
    return b(x, y, z, [(-r * .45, 0), (r * .45, 0), (r * .22, h * .55), (-r * .22, h * .55)], w) + b(x, y, z, kubah, w)


def buku_(x, z, y, w, l=22):
    return jauh.buku(x, z, y, w, l)


BK = (KRIM, LINEN, (198, 120, 78), KRIM, (150, 150, 110))
_A = [  # gaya, saiz, bingkai, dinding, panel, ayat dinding, lantai, yaw, bawah, diri, ke, luas, px, py, mata, belakang, depan, ayat, gaya foto
    ("Papan kayu", "24x36", C, "pine", papan(13), PAPAN, LK, 14, 2, 0, 1, .33, .46, .50, 88, [], katil_sisi(37, 220, PUTIH, None, (), 46),
     "{F} stands on an old warm wooden plank floor and leans back against a {D}. Beside it on the right is the low end of a bed with loose creamy white linen bedding that falls in soft folds to the floor.", FILEM),
    ("Papan kayu", "18x24", H_, "pine", papan(13), PAPAN, LK, 0, 66, None, -1, .28, .5, .40, 92, [], bangku_kayu(-70, 70, 44, 6, 44, WALNUT) + k(8, 36, 30, 47, 5, 47, PUTIH, 6) + bunga(-26, 24, 44, (250, 246, 238), 5, 8, KRIM, 8, 4),
     "{F} hangs flat on a {D}, centred above a simple dark wooden bench. A creamy white linen throw is draped over the right side of the bench and a small round cream ceramic vase with a few short white daisies stands on the left.", FILEM),
    ("Papan kayu", "24x36", C, "pine", papan(13), PAPAN, LK, -14, 62, None, -1, .30, .5, .38, 96, [], katil_sisi(-120, 120, LINEN, None, ((-46, -12, 15, KARAT), (-14, 18, 13, KRIM)), 34),
     "{F} hangs flat on a {D}, above the long side of a low daybed with rumpled natural linen bedding. One small low rust coloured linen cushion and one small low cream cushion lie on the daybed, with a clear strip of bare planks between the cushions and the frame.", FILEM),
    ("Retro 70-an", "24x36", G, "putihhangat", (), "smooth warm white plaster wall", LK, 0, 78, None, 1, .30, .47, .39, 100, [], almari(-130, 130, 56, OREN, 42, 4, 1) + buku_(-36, 22, 56, BK[:4], 26) + buku_(-6, 22, 56, BK[1:4], 24) + k(47, 90, 0, 300, 4, 16, (224, 138, 40), 6),
     "{F} hangs flat on a {D} above a low vintage 1970s sideboard with a glossy burnt orange front. Two low stacks of plain cloth covered books without any text lie on the sideboard and nothing else stands on it, with a clear strip of bare wall between the books and the frame, and the edge of a long marigold orange linen curtain hangs at the right side of the picture.", FILEM),
    ("Retro 70-an", "18x24", G, "putihhangat", (), "smooth warm cream plaster wall", LK, 0, 84, None, -1, .28, .60, .39, 104, [], sofa(-17, 170, ZAITUN, 72, ()) + k(-54, -19, 42, 46, 6, 40, WALNUT) + k(-39, -34, 0, 42, 20, 26, WALNUT) + cendawan(-37, 24, 46, MERAH, 32, 11),
     "{F} hangs flat on a {D} above a low tufted olive green velvet sofa from the 1970s. On the left stands a small round walnut side table with a glossy dark red mushroom shaped table lamp that is switched on and glows softly.", FILEM),
    ("Retro 70-an", "18x24", C, "oker2", (), "smooth warm golden ochre plaster wall", LK, 14, 71.5, 0, 1, .30, .47, .42, 104, almari(-130, 130, 70, WALNUT, 46, 4, 1, 16), cendawan(-35, 26, 70, (244, 232, 208), 30, 9) + bunga(36, 26, 70, (240, 226, 190), 6, 13, (92, 104, 60), 7, 5),
     "{F} stands on top of a low walnut mid-century sideboard and leans back against a {D}. A creamy white glass mushroom lamp that glows softly stands on the left, and a round olive green ceramic vase with short cream dried flowers stands on the right.", FILEM),
    ("Sofa pink", "24x36", C, "putihhangat", (), "soft creamy white wall", LO, 0, 2, 118, 1, .32, .5, .53, 82, sofa(-150, 150, PINKS, 70, ()) + k(-150, 150, 0, 9, 5, 93, PINKS), [],
     "{F} stands upright on a pale oak floor in front of a big soft rounded blush pink boucle sofa and leans lightly against the seat of the sofa. The sofa is upholstered all the way down and sits directly on the floor, without legs and without any gap under it. Behind the sofa is a {D} with nothing on it.", CERIA),
    ("Sofa pink", "18x24", C, "pinklembut", (), "smooth soft blush pink plaster wall", LO, -14, 80, None, -1, .29, .5, .38, 100, [], sofa(-140, 120, PINKS, 68, ((8, 42, 28, (250, 240, 226)),)),
     "{F} hangs flat on a {D} above a low soft rounded blush pink boucle sofa with one round creamy white cushion on it.", CERIA),
    ("Sofa pink", "24x36", C, "putihhangat", tuple((x, x + 74, 16, 190) for x in (-200, -118, -36, 46, 128)), "creamy white wall with simple classic panel moulding", LO, 14, 2, 0, 1, .31, .43, .50, 84, [], k(39, 130, 6, 42, 10, 80, PINKS, 12) + k(42, 130, 40, 74, 10, 30, PINKS, 12),
     "{F} stands on a pale oak floor and leans back against a {D}. Beside it on the right stands a small rounded blush pink boucle armchair, partly outside the picture.", CERIA),
    ("Papan hijau", "18x24", KUN, "mint", papan(6), BEAD, None, 0, 120, None, -1, .36, .5, .47, 150, [], [("d", (-34, 96, 6), (14, 11), PAKIS), ("d", (-24, 90, 6), (12, 7), (150, 160, 84))],
     "{F} hangs flat on a {D}. Fresh leafy green branches with tiny yellow flowers rise from the lower left corner of the picture, well below the frame.", CERIA),
    ("Papan hijau", "16x20", C, "mint", papan(6), BEAD, None, 0, 92, None, 1, .28, .5, .41, 112, [], k(-120, 120, 74, 78, 2, 34, OAKG) + bunga(-18, 20, 78, (244, 206, 90), 5, 5, PUTIH, 8, 3) + cawan(14, 20, 78, KRIM, 4.4, 7),
     "{F} hangs flat on a {D} above a thick rustic oak shelf. A small white enamel pot with a few short yellow wildflowers and one cream ceramic cup stand on the shelf, well below the frame.", CERIA),
    ("Papan hijau", "24x36", KUN, "mint", papan(6), BEAD, LP, -14, 2, 0, -1, .32, .54, .50, 86, [], pokok(-54, 30, 0, 13, 20, PAKIS, (206, 128, 88), 24),
     "{F} stands on a white painted wooden plank floor and leans back against a {D}. A leafy green plant with small yellow flowers in a terracotta pot stands on the floor at the left, not touching the frame.", CERIA),
]


SINAR_DIRI = ("Warm golden late morning sun from a window on the {}, outside the picture, casts a large soft window-grid shadow diagonally across the wall and lightly over the frame.",
              "Warm golden late morning sun from a window on the {}, outside the picture, lays bright pools of sunlight with soft window-grid shadows over the sofa, the floor and lightly over the frame.")


class Sandar(jauh.Kamera):
    """bingkai berdiri: condong 4 darjah ke belakang, tepi bawah di hadapan"""
    def __init__(self, diri, saiz, *a):
        super().__init__(saiz, *a)
        w, h = jauh.CM[saiz]
        t, y = math.radians(4), float(self.kertas[2][1])
        g = h * math.sin(t)
        self.c = self.c + np.array([0, 0, float(diri)])
        self.kertas = np.array([[-w / 2, y + h * math.cos(t), diri + 2.], [w / 2, y + h * math.cos(t), diri + 2.], [w / 2, y, diri + 2 + g], [-w / 2, y, diri + 2 + g]])


def _satu(i, r):
    gaya, saiz, bk, dd, panel, ayatd, lantai, yaw, bawah, diri, ke, luas, px, py, mata, blk, dpn, isi, foto = r
    x = jauh._bilik(f"H{i:02d}", gaya, saiz, bk, dd, yaw, bawah, "jeriji", ke, dpn, "", {"luas": luas, "px": px, "py": py, "mata": float(mata), "lantai": lantai, "panel": panel})
    sisi = "left" if ke == 1 else "right"
    sudut = ("Photographed perfectly straight on, camera level, frame edges vertical and parallel to the picture edges." if not yaw else
             f"Photographed from a gentle three-quarter angle: the camera stands to the {'right' if yaw > 0 else 'left'} and looks slightly {'left' if yaw > 0 else 'right'}, so the wall recedes slightly while all vertical lines stay vertical.")
    p = " ".join([jauh.AWAL.strip().replace("{X}", "frame"), isi.replace("{F}", jauh.NAMA[bk]).replace("{D}", ayatd), sudut,
                  SINAR_DIRI[0].format(sisi),
                  f"The frame holds one blank, flat, matte pure white sheet of paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in {jauh.NISBAH[saiz]} proportions, very thin slim frame profile.",
                  "The frame is the clear hero of the picture. All four corners of the frame are fully visible, nothing stands in front of it and nothing touches it. No text, no logos and no other pictures anywhere.", foto])
    if diri:  # bingkai jauh di hadapan dinding: bayang tingkap pada dinding tidak kena dengan kertas
        p = p.replace(SINAR_DIRI[0].format(sisi), SINAR_DIRI[1].format(sisi))
        assert "pools of sunlight" in p
        x["tona"] = ((1., .99, .97),) * 2
    x.update(p=p, sisi=None, belakang=blk, diri=diri, tempat="popular-" + gaya.lower().replace(" ", "-"))
    return x


LENSA = {"16x20": 1.75, "18x24": 1.55, "24x36": 1.4}
S = {f"H{i:02d}": _satu(i, r) for i, r in enumerate(_A, 1)}


def kamera(x):
    a = (x["saiz"], x["luas"], x["bawah"], x["yaw"], x["px"], x["py"], x["mata"], 0)
    lama = dict(jauh.LENSA)
    jauh.LENSA.update(LENSA)  # adegan_dekat menukar LENSA global kepada 2.1
    try:
        return jauh.Kamera(*a) if x["diri"] is None else Sandar(x["diri"], *a)
    finally:
        jauh.LENSA.update(lama)


def lakaran(no, benih=1, s=2):
    x = S[no]
    K0, T0 = jauh.Kamera, jauh.tampal_petak
    kam = kamera(x)

    def tampal(im, tek, q):
        import random
        for o in x["belakang"]:
            jauh.lukis(im, kam, o, random.Random(1), s)
        T0(im, tek, q)
    try:
        jauh.Kamera, jauh.tampal_petak = (lambda *a: kam), tampal
        return jauh.lakaran(x, benih, s)
    finally:
        jauh.Kamera, jauh.tampal_petak = K0, T0


def arahan(no):
    return S[no]["p"]


ASAL = jauh.topeng


def jana(p, emb, no, benih):
    jauh.topeng = lambda q, ql, pg=(), luar=10, dalam=None: ASAL(q, ql, pg, 16 if luar == 56 else 5)  # jidar kunci kecil: papan dan lantai rapat bingkai kekal bertekstur
    try:
        return jauh.jana(p, emb, lakaran(no, benih), benih, 3, 4, 480)
    finally:
        jauh.topeng = ASAL


if __name__ == "__main__":
    import sys
    from PIL import Image
    T_ = Image.new("RGB", (6 * 324, 2 * 484), "white")
    for i, n in enumerate(S):
        T_.paste(lakaran(n, 1, 1)[0].resize((320, 480)), (i % 6 * 324, i // 6 * 484))
    T_.save(sys.argv[1], quality=88)
