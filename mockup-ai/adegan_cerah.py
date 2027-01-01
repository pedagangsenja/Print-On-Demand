"""C001-C100 = 100 mockup cerah untuk kegunaan umum (Azim 1 Jan 2027: "recreate mockup style mcm ni. 100 style tapi bukan utk budak. untuk general usage").

Rujukan rasa = 6 screenshot bilik anak (krim, oak cerah, tekstur lembut, cahaya pagi, tumbuhan di tepi gambar) tetapi ruang dewasa, SATU bingkai.
10 gaya x 10 tempat; setiap satu ayat sendiri. Lakaran 3D berskala cm (jauh.py) + lakaran bingkai rata (adegan_natural.py), tanpa kunci (benih < 500).
baris S_: (tempat, s, yaw, saiz, bingkai, warna {w utama, a aksen, m kayu, t tumbuhan, b bekas}, ayat). s = +1 perabot utama di kanan; {R} {L} ikut s.
"""
import random

import numpy as np

import adegan_natural as N
import adegan_popular as A
import jauh
from adegan_jauh import bangku_kayu
from jauh import BOUCLE, HIJAU, KRIM, LINEN, OAK, OAKG, PUTIH, RATTAN, WALNUT, almari, bakul, bantal, bulat, bunga, cawan, k, katil, katil_sisi, kerusi, lampu, malas, meja, pasu, permaidani, pokok, sofa

SAGE, ZAITUN, BLUSH, ROS, TERA, MENTEGA, MUSTARD, BIRU, ARANG, KELABU, LAV, PIC, LEMON = (178, 190, 164), (134, 138, 92), (240, 208, 202), (214, 164, 158), (206, 140, 108), (244, 224, 168), (216, 170, 84), (176, 196, 212), (78, 76, 74), (200, 196, 190), (208, 198, 222), (242, 200, 170), (240, 212, 96)
ABU = (226, 206, 178)
jauh.WARNA.update({"c_krim": ((244, 236, 222), "", "Krim"), "c_putih": ((246, 242, 234), "", "Putih"), "c_greige": ((230, 220, 204), "", "Coklat muda"), "c_biru": ((218, 227, 232), "", "Biru"), "c_kuning": ((248, 236, 204), "", "Kuning"),
                   "c_pic": ((244, 218, 198), "", "Pic"), "c_blush": ((246, 224, 217), "", "Pink"), "c_sage": ((214, 221, 202), "", "Hijau"), "c_pasir": ((238, 222, 196), "", "Coklat muda")})
LO, LA, LT, LP, LM = (222, 194, 154), (230, 212, 186), (214, 158, 124), (240, 236, 228), (206, 168, 122)
# gaya: nama, dinding [(kod, ayat)], lantai (rgb, ayat), palet
GAYA = {
    1: ("Krim dan oak", [("c_krim", "smooth warm cream wall"), ("c_krim", "creamy white plaster wall")], (LO, "light oak floor"), "cream, oat, honey oak, natural rattan and a little sage green"),
    2: ("Japandi", [("c_greige", "pale oat limewash wall"), ("c_krim", "soft warm white plaster wall")], (LA, "pale ash wood floor"), "warm white, oat, pale ash wood, stone grey and a touch of charcoal"),
    3: ("Pantai lembut", [("c_putih", "warm white wall of wide painted horizontal boards"), ("c_biru", "very pale powder blue wall")], (LA, "bleached oak floor"), "warm white, sand, natural jute, bleached wood and soft sea blue"),
    4: ("Kotej bunga", [("c_kuning", "pale butter yellow wall"), ("c_krim", "cream painted wooden beadboard wall")], (LM, "old honey coloured wooden floor"), "cream, butter yellow, soft meadow green and old honey pine"),
    5: ("Boho cerah", [("c_putih", "warm white hand finished plaster wall"), ("c_pic", "soft pale peach limewash wall")], (LO, "light oak floor"), "warm white, sand, rattan, soft terracotta and a little olive green"),
    6: ("Blush lembut", [("c_blush", "very pale blush pink wall"), ("c_krim", "warm cream wall")], (LO, "light oak floor"), "cream, soft blush pink, dusty rose, pale oak and a hint of brass"),
    7: ("Paris klasik", [("c_krim", "creamy white wall with simple classic panel moulding"), ("c_putih", "warm white wall with delicate French panel moulding")], (LO, "light oak herringbone parquet floor"), "creamy white, linen, pale oak, soft brass and white marble"),
    8: ("Mediterranean", [("c_putih", "softly uneven white lime plaster wall"), ("c_pasir", "pale sand coloured lime plaster wall")], (LT, "pale terracotta tile floor"), "chalky white, sand, terracotta, olive green and fresh lemon yellow"),
    9: ("Botanik sage", [("c_sage", "very pale sage green wall"), ("c_krim", "warm cream wall")], (LO, "light oak floor"), "soft sage, cream, fresh leaf green, natural cane and pale oak"),
    10: ("Retro cerah", [("c_putih", "smooth warm white wall"), ("c_pasir", "pale warm sand coloured wall")], (LM, "honey oak floor"), "warm white, honey walnut, soft mustard, olive green and a little caramel")}
TEMPAT = {"kerusi": "Sudut baca", "sofa": "Ruang tamu", "katil": "Bilik tidur", "meja": "Ruang kerja", "makan": "Ruang makan", "dapur": "Dapur", "lorong": "Lorong masuk", "lantai": "Sandar di lantai", "atas": "Atas almari", "sudut": "Sudut tenang"}


# ---------------------------------------------------------------- lakaran tempat: c = warna, s = sisi -> dict(bawah perabot di bawah bingkai, sisi = di kiri / kanan bingkai, ...)
def kerusi_(c, s):
    x = sorted((s * 2, s * 80))
    return dict(cara="gantung", luas=.215, dx=-.015, jarak=75, atas=72, depan=permaidani(-120, 120, 50, 260, KRIM) + malas(*x, 10, 84, c["w"], 68) + bantal(s * 41 - 15, s * 41 + 15, 42, 22, 28, c["a"]) + k(*sorted((-s * 20, -s * 52)), 40, 44, 24, 54, c["m"]) + k(-s * 36 - 2, -s * 36 + 2, 0, 40, 36, 40, c["m"]) + cawan(-s * 30, 40, 44),
                tepi=pokok(-s * 62, 18, 30, 9, 30, c["t"], c["b"], 24))


def sofa_(c, s):
    return dict(cara="gantung", luas=.21, jarak=75, atas=70, depan=sofa(-150, 150, c["w"], 66, ((s * 20 - 16, s * 20 + 16, 24, c["a"]), (s * 46 - 15, s * 46 + 15, 22, c["m"]))) + permaidani(-150, 150, 100, 260, KRIM), tepi=pokok(-s * 66, 40, 50, 9, 26, c["t"], c["b"], 20))


def katil_(c, s):
    return dict(cara="gantung", luas=.20, jarak=75, atas=98, depan=katil(-76, 76, 92, c["m"], PUTIH, c["w"], c["a"]))


def meja_(c, s):
    return dict(cara="gantung", luas=.205, jarak=70, atas=92, depan=meja(-85, 85, c["m"]) + jauh.jurnal(-s * 4, 32, 74, c["a"], 26) + cawan(-s * 26, 32, 74) + bunga(s * 40, 24, 74, c["f"], 5, 9, c["b"], 8, 5) + kerusi(s * 8, 74, c["w"], c["m"], 84))


def makan_(c, s):
    o = k(-5, 5, 0, 70, 50, 60, c["m"]) + k(-22, 22, 0, 4, 34, 76, c["m"], 6) + k(-56, 56, 70, 74, 14, 96, c["m"], 9) + bunga(s * 12, 50, 74, c["f"], 6, 9, c["b"], 9, 5) + jauh.b(-s * 20, 74, 56, [(-6, 0), (6, 0), (12, 8), (-12, 8)], c["a"])
    for v in (-1, 1):  # kerusi di kiri dan kanan, separuh di bawah meja
        x = sorted((v * 40, v * 78))
        o += k(*x, 42, 48, 34, 78, c["w"], 4) + k(v * 76 - 2, v * 76 + 2, 46, 86, 34, 78, c["w"], 4) + k(v * 74 - 2, v * 74 + 2, 0, 42, 36, 40, c["m"]) + k(v * 74 - 2, v * 74 + 2, 0, 42, 72, 76, c["m"])
    return dict(cara="gantung", luas=.19, jarak=70, atas=98, depan=o)


def dapur_(c, s):
    o1 = pasu(-36, 26, 92, 6, 17, c["b"]) + cawan(-32, 44, 92)
    o2 = jauh.b(36, 92, 30, [(-5, 0), (5, 0), (10, 8), (-10, 8)], c["a"])
    o = (o1, o2) if s > 0 else ([(t, *v) for t, *v in cermin(o2)], [(t, *v) for t, *v in cermin(o1)])
    return dict(cara="atas", luas=.235, h=92, belakang=k(-200, 200, 0, 88, 2, 62, c["w"]) + k(-202, 202, 88, 92, 0, 64, c["m"]), tepi2=o)


def lorong_(c, s):
    return dict(cara="gantung", luas=.205, jarak=75, atas=56, depan=bangku_kayu(-62, 62, 46, 8, 46, c["m"]) + bakul(-s * 32, 28, 17, 27, RATTAN) + k(*sorted((s * 10, s * 46)), 30, 49, 6, 50, c["a"], 6) + k(s * 20 - 8, s * 20 + 8, 0, 9, 20, 44, c["w"], 4) + permaidani(-110, 110, 56, 200, KRIM),
                tepi=pokok(-s * 64, 22, 20, 8, 34, c["t"], c["b"], 24))


def lantai_(c, s):
    return dict(cara="lantai", luas=.265, anjak=.08, tepi=k(40, 74, 40, 44, 14, 46, c["m"]) + k(43, 47, 0, 40, 18, 22, c["m"]) + k(67, 71, 0, 40, 18, 22, c["m"]) + bunga(57, 30, 44, c["f"], 5, 9, c["b"], 8, 6), depan=permaidani(-60, 190, 52, 240, KRIM) + bantal(s * 40 - 20, s * 40 + 20, 0, 14, 78, c["a"], 30))


def atas_(c, s):
    o1, o2 = lampu(-36, 24, 76, 38, c["b"], r=10), bunga(35, 24, 76, c["f"], 6, 11, c["a"], 8, 7)
    if s < 0:
        o1, o2 = cermin(o2), cermin(o1)
    return dict(cara="atas", luas=.25, h=76, belakang=almari(-150, 150, 76, c["m"], 48, 4, 1, 14), tepi2=(o1, o2), depan=[])


def cermin(o):
    h = []
    for t, p, *l in o:
        h.append((t, (-p[1], -p[0], *p[2:]), *l) if t == "k" else (t, (-p[0], *p[1:]), [(-u, v) for u, v in l[0]], *l[1:]) if t == "b" else (t, (-p[0], *p[1:]), *l))
    return h


# sudut tenang: setiap gaya benda lain
def sudut_(c, s):
    j = c["j"]
    o, tepi, atas = [], pokok(-s * 62, 22, 24, 9, 30, c["t"], c["b"], 24), 60
    tikar = permaidani(-120, 120, 50, 260, KRIM)
    if j == "jendela":  # bangku empuk panjang
        o = k(-150, 150, 0, 42, 2, 56, c["m"]) + k(-150, 150, 42, 50, 2, 58, c["w"], 6) + bantal(s * 20 - 17, s * 20 + 17, 49, 24, 12, c["a"]) + bantal(s * 46 - 15, s * 46 + 15, 49, 20, 14, KRIM)
        tepi, atas = [], 76
    elif j == "yoga":
        o = tikar + k(-34, 34, 1, 2.5, 60, 240, c["a"]) + bantal(s * 20 - 22, s * 20 + 22, 2, 15, 40, c["w"], 30) + jauh.b(-s * 30, 1, 50, [(-4, 0), (4, 0), (4, 10), (-4, 10)], KRIM)
        atas = 34
    elif j == "mandi":  # tab mandi berdiri
        o = k(-78, 78, 4, 58, 14, 84, PUTIH, 26) + k(*sorted((s * 10, s * 42)), 36, 60, 80, 86, c["a"], 4)
        atas = 62
    elif j == "solek":  # meja solek + bangku
        o = meja(-60, 60, c["m"], 74, 42) + lampu(-s * 40, 22, 74, 24, c["b"], r=8) + bunga(s * 36, 22, 74, c["f"], 5, 8, c["b"], 8, 5) + jauh.bangku(0, 66, c["w"], 46, 24)
        tepi, atas = [], 98
    elif j == "kucing":
        x = sorted((s * 2, s * 80))
        o = tikar + malas(*x, 10, 84, c["w"], 66) + jauh.b(s * 41, 47, 62, [(-15, 0), (15, 0), (12, 11), (-10, 12)], (222, 176, 128))
        atas = 70
    elif j == "muzik":  # kabinet rendah + pemain piring hitam
        o = almari(-95, 95, 56, c["m"], 44, 3, 1) + k(s * 14 - 20, s * 14 + 20, 56, 64, 8, 40, c["a"]) + jauh.b(-s * 34, 56, 24, [(-5, 0), (5, 0), (10, 7), (-10, 7)], KRIM)
        atas = 68
    elif j == "kraf":  # meja kraf
        o = meja(-85, 85, c["m"]) + bakul(0, 30, 1, 1) + jauh.b(-s * 34, 74, 30, [(-12, 0), (12, 0), (14, 11), (-14, 11)], RATTAN) + bulat(-s * 38, 86, 30, 5, 5, c["a"]) + bulat(-s * 29, 86, 30, 5, 5, c["w"]) + k(*sorted((s * 8, s * 44)), 74, 80, 14, 44, c["a"], 4) + jauh.bangku(s * 6, 74, c["w"], 48, 20)
        tepi, atas = [], 94
    elif j == "gim":
        o = tikar + k(-40, 40, 1, 2.5, 60, 240, c["a"]) + jauh.dumbel(s * 26, 34, c["w"], 1, 1.1) + jauh.dumbel(s * 52, 36, c["w"], 1, 1.1) + bulat(-s * 30, 24, 40, 23, 23, c["m"])
        tepi, atas = [], 54
    elif j == "anjing":
        o = tikar + k(-44, 44, 1, 16, 40, 92, c["w"], 10) + jauh.b(0, 12, 70, [(-26, 0), (26, 0), (22, 17), (-18, 18)], (226, 190, 140))
        atas = 40
    elif j == "troli":  # troli minuman dua tingkat
        o = k(-40, 40, 70, 73, 10, 48, c["m"]) + k(-40, 40, 24, 27, 10, 48, c["m"]) + k(-40, -37, 0, 78, 44, 48, c["a"]) + k(37, 40, 0, 78, 44, 48, c["a"]) + bunga(-s * 22, 28, 73, c["f"], 5, 8, c["b"], 8, 5) + jauh.b(s * 16, 73, 30, [(-5, 0), (5, 0), (11, 8), (-11, 8)], LEMON) + cawan(s * 2, 36, 73) + bakul(0, 30, 1, 1)
        atas = 96
    return dict(cara="gantung", luas=.205, jarak=70, atas=atas, depan=o, tepi=tepi)


FN = {"kerusi": kerusi_, "sofa": sofa_, "katil": katil_, "meja": meja_, "makan": makan_, "dapur": dapur_, "lorong": lorong_, "lantai": lantai_, "atas": atas_, "sudut": sudut_}
O_, W_, B_ = "kayu cerah", "kayu gelap", "hitam"
L, M = "24x36", "18x24"
H = "{F} hangs flat on a {D} "
ST = "{F} stands on a {E} and leans back against a {D}. "
AT = "{F} stands on top of "
KET = {  # gaya -> [(tempat, s, yaw, saiz, bingkai, warna, ayat)]
    1: [("kerusi", 1, 0, L, O_, dict(w=BOUCLE, a=SAGE), H + "above a small rounded cream boucle armchair with short oak legs and a sage green linen cushion, standing on the {R}. On the {L} a small round oak side table holds a cream cup, and the leafy branches of an olive tree reach in from the {L} edge. A thick cream wool rug lies on a {E}."),
        ("sofa", -1, 0, L, O_, dict(w=(240, 232, 218), a=SAGE, m=(226, 204, 170)), H + "above a deep low cream linen sofa with one sage green cushion and one oat coloured cushion and a chunky knit throw over one arm. A leafy olive tree in a woven basket stands at the {L} edge of the picture. Thick cream wool rug in front."),
        ("katil", 1, 0, L, O_, dict(w=LINEN, a=SAGE), H + "above a bed with a simple rounded pale oak headboard, puffy white pillows, a rumpled oat linen duvet and one small sage green cushion. The bed is seen from its foot end."),
        ("meja", 1, 0, L, O_, dict(w=BOUCLE, a=KRIM), H + "above a slim light oak desk with a cream boucle desk chair. On the desk lie one closed plain cream linen notebook, a speckled stoneware mug and a round cream vase with a few short white flowers."),
        ("makan", 1, 0, L, O_, dict(w=(226, 200, 160), a=KRIM), H + "above a round light oak dining table with two oak chairs with woven cane seats. On the table stand a cream ceramic vase with a short bunch of white flowers and a low cream bowl of pears."),
        ("dapur", 1, 0, M, O_, dict(w=(240, 232, 218), a=(196, 206, 140)), AT + "a light oak kitchen counter and leans back against a {D}. Far to the left of the frame stand a tall round cream stoneware jar with wooden spoons and a speckled mug, and far to the right a low cream bowl of green pears. The cabinets below are painted warm cream."),
        ("lorong", 1, 12, L, O_, dict(w=(206, 180, 146), a=(236, 226, 208)), H + "in a bright entryway above a simple light oak bench. A cream knitted blanket is folded on the {R} side of the bench, a round woven rattan basket stands under the {L} side next to a pair of tan suede slippers. Olive branches reach in from the {L} edge."),
        ("lantai", 1, 12, L, O_, dict(a=SAGE), ST + "On the {R} a small round oak stool holds a cream ceramic vase with eucalyptus and white flowers. A big sage green linen floor cushion lies in front on a thick cream wool rug."),
        ("atas", 1, 0, M, O_, dict(a=KRIM), AT + "a long light oak sideboard and leans back against a {D}. Far to the left stands a table lamp with a cream ceramic base and a pleated linen shade, far to the right a round cream vase with short eucalyptus stems."),
        ("sudut", 1, 0, L, O_, dict(j="jendela", w=LINEN, a=SAGE), H + "above a long built-in oak window bench with a thick oat linen seat cushion, one sage green cushion and one cream boucle cushion, a cosy quiet reading nook.")],
    2: [("kerusi", -1, 0, L, O_, dict(w=(232, 224, 210), a=ARANG, m=ABU), H + "above a low Japanese style lounge chair in pale ash wood with thick oat linen cushions and one small charcoal cushion, on the {R}. On the {L} a small round ash wood side table holds a dark stoneware tea cup, and a slender green maple tree in a round stone pot stands at the {L} edge. A flat woven oat wool rug lies on a {E}."),
        ("sofa", 1, 0, L, B_, dict(w=(230, 222, 208), a=(150, 142, 130), m=KRIM), H + "above a low minimalist sofa in warm oat linen on a pale ash wood base with one stone grey cushion and one cream cushion. A slender green tree in a matte stone pot stands at the {L} edge. Flat woven cream rug in front."),
        ("katil", 1, 0, L, O_, dict(w=(222, 212, 196), a=(150, 142, 130), m=ABU), H + "above a low Japanese platform bed with a plain pale ash wood headboard, simple white pillows, a washed oat linen duvet and one small stone grey cushion. The bed is seen from its foot end."),
        ("meja", -1, 0, L, O_, dict(w=(226, 206, 178), a=(208, 202, 192), m=ABU, b=(150, 142, 130), f=(214, 222, 196)), H + "above a slim pale ash wood desk with a light wooden spindle back chair. On the desk lie one closed plain grey linen notebook, a handmade dark tea cup and a small round stone vase with one short green sprig."),
        ("makan", -1, 0, L, B_, dict(w=(226, 206, 178), a=(120, 112, 104), m=ABU, f=(196, 208, 176)), H + "above a round pale ash wood table with two light wooden wishbone chairs with woven paper cord seats. On the table stand a matte stoneware vase with short green sprigs and a low dark ceramic bowl."),
        ("dapur", -1, 0, M, B_, dict(w=(226, 206, 178), a=(236, 228, 214), m=(232, 226, 216), b=(150, 142, 130)), AT + "a pale stone kitchen counter and leans back against a {D}. Far to the right of the frame stand a matte grey stoneware tea pot and a small tea cup, and far to the left a low handmade cream bowl. The cabinets below are plain pale ash wood."),
        ("lorong", -1, 0, L, O_, dict(w=(90, 86, 80), a=(226, 216, 200), m=ABU), H + "in a calm bright entryway above a low pale ash wood bench. A folded oat wool blanket lies on the {R} side of the bench, a round woven seagrass basket stands under the {L} side next to a pair of charcoal felt slippers. Slender green maple branches reach in from the {L} edge."),
        ("lantai", -1, -12, L, B_, dict(a=(226, 216, 200), m=ABU, b=(150, 142, 130), f=(196, 208, 176)), ST + "On the {R} a small square ash wood stool holds a round stone vase with one short leafy branch. A flat oat linen floor cushion lies in front on a woven cream rug."),
        ("atas", -1, 0, M, O_, dict(a=(150, 142, 130), m=ABU, f=(214, 222, 196)), AT + "a long low pale ash wood sideboard with slatted doors and leans back against a {D}. Far to the right stands a small round table lamp with a white paper lantern shade, far to the left a matte stone vase with short green sprigs."),
        ("sudut", 1, 0, L, O_, dict(j="yoga", w=KRIM, a=(200, 206, 186), m=ABU), H + "above a calm empty corner for yoga. A sage green yoga mat lies unrolled on the floor towards the camera, a round cream meditation cushion rests against the wall on the {R}, one thick cream candle stands on the floor on the {L}, and a slender green tree in a stone pot stands at the {L} edge.")],
    3: [("kerusi", 1, 12, L, O_, dict(w=(246, 242, 234), a=BIRU, m=ABU), H + "above a relaxed white slipcovered armchair with one soft sea blue linen cushion on the {R}. On the {L} a small round bleached wood side table holds a white cup, and the green fronds of a small palm reach in from the {L} edge. A natural jute rug lies on a {E}."),
        ("sofa", -1, 0, L, O_, dict(w=(246, 242, 234), a=BIRU, m=(232, 216, 190)), H + "above a slouchy white linen sofa with one faded blue striped cushion and one sand coloured cushion. A small green palm in a woven basket stands at the {L} edge. Natural jute rug in front."),
        ("katil", -1, 0, L, O_, dict(w=(214, 226, 234), a=(232, 216, 190), m=RATTAN), H + "above a bed with a light woven rattan headboard, crisp white pillows, a soft pale blue linen duvet and one small sand coloured cushion. The bed is seen from its foot end."),
        ("meja", 1, 0, L, O_, dict(w=RATTAN, a=BIRU, m=(240, 236, 228), f=(250, 246, 238)), H + "above a white painted wooden desk with a light rattan chair. On the desk lie one closed plain pale blue notebook, a white mug and a round white vase with a few short white daisies."),
        ("makan", 1, 0, L, O_, dict(w=(240, 236, 228), a=BIRU, m=ABU), H + "above a round bleached oak table with two white painted wooden chairs. On the table stand a white jug with short white hydrangeas and a low soft blue ceramic bowl."),
        ("dapur", -1, 0, M, O_, dict(w=(206, 218, 226), a=LEMON, m=(236, 230, 220), b=PUTIH), AT + "a pale stone kitchen counter and leans back against a {D}. Far to the right of the frame stand a white ceramic jug and a blue and white cup, and far to the left a low white bowl of lemons. The cabinets below are painted soft sea blue."),
        ("lorong", 1, 0, L, O_, dict(w=(222, 200, 166), a=BIRU, m=ABU), H + "in a bright beach house entryway above a bleached wood bench. A soft blue and white striped towel is folded on the {R} side of the bench, a round seagrass basket stands under the {L} side next to a pair of woven sandals. Green palm fronds reach in from the {L} edge."),
        ("lantai", -1, 0, L, O_, dict(a=BIRU, m=ABU, b=PUTIH), ST + "On the {R} a small bleached wood stool holds a white jug with short white hydrangeas. A big faded blue linen floor cushion lies in front on a natural jute rug."),
        ("atas", 1, 0, M, O_, dict(a=(206, 218, 226), m=(240, 236, 228), b=(214, 226, 234)), AT + "a long white painted wooden sideboard and leans back against a {D}. Far to the left stands a table lamp with a pale blue ceramic base and a linen shade, far to the right a round soft blue vase with short white flowers."),
        ("sudut", -1, 0, L, O_, dict(j="mandi", a=(206, 218, 226)), H + "in a bright bathroom above a smooth freestanding white bathtub. A soft pale blue towel hangs over the {R} side of the tub and a small green palm in a woven basket stands at the {L} edge.")],
    4: [("kerusi", -1, 0, L, O_, dict(w=(240, 226, 190), a=(196, 206, 166), m=(214, 176, 124)), H + "above a cosy cottage armchair in pale butter yellow linen with a soft green cushion on the {R}. On the {L} a small round old pine side table holds a flowered tea cup, and leafy green branches with tiny white blossoms reach in from the {L} edge. A cream rag rug lies on an {E}."),
        ("sofa", 1, 0, L, O_, dict(w=(244, 236, 220), a=MENTEGA, m=(206, 216, 180)), H + "above a soft cream slipcovered cottage sofa with one butter yellow cushion and one pale green cushion and a white crochet blanket over the back corner. A leafy green plant with small white flowers stands at the {L} edge. Cream rag rug in front."),
        ("katil", 1, 0, L, O_, dict(w=(250, 240, 214), a=(206, 216, 180), m=(240, 232, 216)), H + "above a bed with a cream painted wooden headboard, white pillows, a light patchwork quilt in cream, butter yellow and pale green and one small green cushion. The bed is seen from its foot end."),
        ("meja", -1, 0, L, O_, dict(w=(240, 232, 216), a=MENTEGA, m=(214, 176, 124), f=(246, 214, 120)), H + "above an old honey pine writing desk with a cream painted wooden chair. On the desk lie one closed plain butter yellow notebook, a cream tea cup and a small cream jug with short yellow and white wildflowers."),
        ("makan", 1, 0, L, O_, dict(w=(240, 232, 216), a=(246, 226, 150), m=(214, 176, 124), f=(250, 246, 238)), H + "above a round old honey pine table with two cream painted farmhouse chairs. On the table stand a cream enamel jug with short white daisies and a low pale yellow bowl."),
        ("dapur", 1, 0, M, O_, dict(w=(206, 216, 186), a=(232, 150, 110), m=(214, 176, 124), b=KRIM), AT + "a honey coloured butcher block kitchen counter and leans back against a {D}. Far to the left of the frame stand a cream stoneware jug with wooden spoons and a flowered cup, and far to the right a low cream bowl of ripe peaches. The cottage cabinets below are painted soft meadow green."),
        ("lorong", -1, -12, L, O_, dict(w=(150, 168, 130), a=(250, 240, 214), m=(214, 176, 124)), H + "in a bright cottage hallway above an old honey pine bench. A light cream and yellow quilt is folded on the {R} side of the bench, a round wicker basket stands under the {L} side next to a pair of green garden boots. Leafy branches with white blossoms reach in from the {L} edge."),
        ("lantai", 1, 0, L, O_, dict(a=(250, 232, 180), m=(214, 176, 124), f=(246, 214, 120)), "{F} stands on an {E} and leans back against a {D}. On the {R} a small old pine stool holds a cream jug full of short yellow and white wildflowers. A soft butter yellow floor cushion lies in front on a cream rag rug."),
        ("atas", -1, 0, M, O_, dict(a=(244, 236, 220), m=(214, 176, 124), f=(246, 226, 226)), AT + "an old honey pine chest of drawers and leans back against a {D}. Far to the right stands a small table lamp with a cream ceramic base and a pleated cream shade, far to the left a cream jug with short pink and white garden flowers."),
        ("sudut", 1, 0, L, O_, dict(j="kucing", w=(244, 236, 220), m=(214, 176, 124)), H + "above a soft cream cottage armchair on the {R} with one small ginger cat sleeping curled up on the seat. Leafy green branches with tiny white blossoms reach in from the {L} edge. A cream rag rug lies on an {E}.")],
    5: [("kerusi", 1, 0, L, O_, dict(w=RATTAN, a=TERA), H + "above a rounded natural rattan armchair with a thick cream seat cushion and one soft terracotta cushion on the {R}. On the {L} a small round wooden side table holds a terracotta cup, and big green banana leaves reach in from the {L} edge. A cream wool rug with a few thin tan lines lies on a {E}."),
        ("sofa", -1, 12, L, O_, dict(w=(242, 232, 214), a=TERA, m=(228, 200, 160)), H + "above a low cream cotton sofa with one terracotta cushion and one sand coloured tufted cushion. A big leafy green plant in a woven basket stands at the {L} edge. Cream tufted rug in front."),
        ("katil", 1, 0, L, O_, dict(w=(244, 232, 212), a=TERA, m=RATTAN), H + "above a bed with a round woven rattan headboard, white pillows, a rumpled cream cotton duvet and one small terracotta cushion. The bed is seen from its foot end."),
        ("meja", 1, 0, L, W_, dict(w=RATTAN, a=(228, 200, 160), b=TERA, f=(240, 222, 196)), H + "above a simple light wooden desk with a round backed rattan chair. On the desk lie one closed plain sand coloured notebook, a speckled mug and a small terracotta vase with a short bunch of cream dried flowers."),
        ("makan", -1, 0, L, O_, dict(w=RATTAN, a=(240, 226, 204), b=TERA, f=(232, 166, 130)), H + "above a round light wooden table with two woven rattan chairs. On the table stand a terracotta vase with short peach coloured flowers and a low cream bowl of oranges."),
        ("dapur", 1, 0, M, W_, dict(w=(236, 206, 180), a=(232, 160, 90), m=(222, 194, 154), b=TERA), AT + "a light wooden kitchen counter and leans back against a {D}. Far to the left of the frame stand a tall terracotta jar with wooden spoons and a speckled cup, and far to the right a low cream bowl of oranges. The cabinets below are painted soft clay peach."),
        ("lorong", -1, 0, L, O_, dict(w=(198, 150, 108), a=(232, 196, 166)), H + "in a sunny entryway above a simple wooden bench with a woven seat. A soft peach cotton throw with short tassels is folded on the {R} side of the bench, a round rattan basket stands under the {L} side next to a pair of tan leather sandals. Big green leaves reach in from the {L} edge."),
        ("lantai", 1, 12, L, W_, dict(a=(232, 180, 146), m=RATTAN, b=TERA, f=(240, 222, 196)), ST + "On the {R} a small round rattan stool holds a terracotta vase with a short bunch of cream dried flowers. A soft clay coloured floor cushion lies in front on a cream tufted rug."),
        ("atas", 1, 0, M, O_, dict(a=TERA, b=(240, 226, 204)), AT + "a long light wooden sideboard with woven cane doors and leans back against a {D}. Far to the left stands a table lamp with a cream ceramic base and a woven rattan shade, far to the right a round terracotta vase with short cream dried flowers."),
        ("sudut", -1, 0, L, O_, dict(j="kraf", w=RATTAN, a=TERA), H + "above a light wooden craft table. A shallow woven basket with balls of terracotta and cream yarn stands on the {L} side of the table, a neatly folded soft clay coloured knitted blanket lies on the {R} side, and a round rattan stool is tucked in front.")],
    6: [("kerusi", -1, 0, L, O_, dict(w=BLUSH, a=KRIM), H + "above a small curved blush pink boucle armchair with a cream cushion on the {R}. On the {L} a small round pale oak side table holds a white cup, and soft green eucalyptus branches reach in from the {L} edge. A thick cream wool rug lies on a {E}."),
        ("sofa", 1, 0, L, O_, dict(w=(244, 218, 212), a=(250, 240, 232), m=ROS), H + "above a low rounded sofa in pale blush pink velvet with one cream boucle cushion and one dusty rose cushion. A leafy olive tree in a cream pot stands at the {L} edge. Thick cream wool rug in front."),
        ("katil", -1, 0, L, O_, dict(w=(248, 230, 224), a=ROS, m=(244, 226, 218)), H + "above a bed with a soft scalloped cream upholstered headboard, fluffy white pillows, a pale blush linen duvet and one small dusty rose velvet cushion. The bed is seen from its foot end."),
        ("meja", 1, 0, L, O_, dict(w=BLUSH, a=(250, 240, 232), m=(240, 232, 220), f=(240, 180, 176)), H + "above a slim cream painted desk with a small blush pink velvet chair. On the desk lie one closed plain white linen notebook, a white cup and a round cream vase with a short bunch of pink ranunculus."),
        ("makan", 1, 0, L, O_, dict(w=(244, 218, 212), a=PUTIH, m=(244, 240, 234), f=(246, 196, 190)), H + "above a round white table with two curved blush pink upholstered chairs. On the table stand a white vase with short pink peonies and a low white bowl of strawberries."),
        ("dapur", -1, 0, M, O_, dict(w=(244, 220, 212), a=(236, 120, 116), m=(244, 240, 234), b=KRIM), AT + "a white marble kitchen counter with soft grey veins and leans back against a {D}. Far to the right of the frame stand a cream ceramic pitcher and a pink cup, and far to the left a low white bowl of strawberries. The cabinets below are painted pale blush."),
        ("lorong", 1, 0, L, O_, dict(w=(244, 226, 218), a=(238, 196, 190)), H + "in a bright feminine entryway above a pale oak bench. A soft dusty pink wool throw is folded on the {R} side of the bench, a round cream woven basket stands under the {L} side next to a pair of cream ballet flats. Eucalyptus branches reach in from the {L} edge."),
        ("lantai", -1, -12, L, O_, dict(a=(242, 210, 204), f=(246, 190, 186)), ST + "On the {R} a small round pale oak stool holds a cream vase full of short pink peonies. A soft blush pink velvet floor cushion lies in front on a thick cream wool rug."),
        ("atas", 1, 0, M, O_, dict(a=(244, 222, 214), f=(246, 196, 190), m=(240, 232, 220)), AT + "a long cream painted dresser and leans back against a {D}. Far to the left stands a table lamp with a soft pink ceramic base and a pleated cream shade, far to the right a round blush vase with short pink and cream ranunculus."),
        ("sudut", 1, 0, L, O_, dict(j="solek", w=BLUSH, f=(246, 196, 190), m=(240, 232, 220)), H + "above a slim cream dressing table with a round blush pink velvet stool in front of it. On the {L} side of the table stands a tiny lamp with a pleated cream shade and on the {R} side a small cream vase with short pink roses.")],
    7: [("kerusi", 1, 0, L, O_, dict(w=(240, 232, 218), a=(214, 200, 176)), H + "above a classic French armchair with a carved pale oak frame and cream linen upholstery on the {R}. On the {L} a small round white marble side table with a slim brass leg holds a white porcelain cup, and olive branches reach in from the {L} edge. A cream wool rug lies on a {E}."),
        ("sofa", -1, 0, L, O_, dict(w=(238, 228, 212), a=(206, 196, 178), m=(246, 240, 230)), H + "above an elegant low linen sofa with a single long seat cushion, one taupe velvet cushion and one cream cushion. An olive tree in a pale stone urn stands at the {L} edge. Cream wool rug in front."),
        ("katil", 1, 0, L, O_, dict(w=(244, 238, 228), a=(206, 196, 178), m=(236, 226, 210)), H + "above a bed with a gently arched cream linen headboard, white pillows, a white cotton bedspread with soft folds and one small taupe velvet cushion. The bed is seen from its foot end."),
        ("meja", -1, 0, L, B_, dict(w=(240, 232, 218), a=(214, 200, 176), f=(250, 246, 238)), H + "above a slim French writing desk in pale oak with curved legs and a round backed cream linen chair. On the desk lie one closed plain taupe linen notebook, a white porcelain cup and a small white vase with a short bunch of white roses."),
        ("makan", -1, 0, L, O_, dict(w=(232, 214, 186), a=PUTIH, m=(246, 242, 236), f=(250, 244, 232)), H + "above a round white marble bistro table with two classic French cafe chairs in natural woven rattan. On the table stand a white porcelain vase with short cream roses and a low white footed bowl."),
        ("dapur", 1, 0, M, B_, dict(w=(238, 230, 216), a=(206, 180, 150), m=(244, 240, 234), b=PUTIH), AT + "a white marble kitchen counter with soft grey veins and leans back against a {D}. Far to the left of the frame stand a white porcelain coffee pot and a small white cup, and far to the right a low woven bread basket with two golden croissants. The classic cabinets below are painted warm cream."),
        ("lorong", 1, 0, L, O_, dict(w=(214, 190, 160), a=(236, 226, 208)), H + "in a bright Paris apartment hallway above a pale oak bench with slim turned legs. A cream wool blanket is folded on the {R} side of the bench, a round wicker basket stands under the {L} side next to a pair of beige ballet flats. Olive branches reach in from the {L} edge."),
        ("lantai", 1, 0, L, O_, dict(a=(232, 222, 204), b=PUTIH, f=(250, 244, 232)), ST + "On the {R} a small round marble topped stool with brass legs holds a white porcelain vase with short cream roses. A cream linen floor cushion with a narrow edge trim lies in front on a pale wool rug."),
        ("atas", -1, 0, M, O_, dict(a=(244, 240, 232), m=(244, 240, 234), b=(214, 180, 120), f=(250, 244, 232)), AT + "a white marble mantelpiece and leans back against a {D}. Far to the right stands a small table lamp with a slim brass base and a pleated cream shade, far to the left a white porcelain vase with a short bunch of white peonies."),
        ("sudut", -1, 0, L, O_, dict(j="troli", a=(214, 180, 120), m=(244, 240, 234), b=PUTIH, f=(250, 244, 232)), H + "above a slim two tier brass serving cart with white marble shelves. On top stand a small white vase with short cream roses on the {L}, one white porcelain cup in the middle and a low white bowl of lemons on the {R}. The lower shelf holds one folded linen cloth.")],
    8: [("kerusi", -1, 12, L, O_, dict(w=(244, 238, 226), a=(206, 196, 120), b=TERA), H + "above a chunky rounded white linen armchair with one muted olive yellow cushion on the {R}. On the {L} a small rustic wooden side table holds a terracotta cup, and a leafy olive tree in a big terracotta pot stands at the {L} edge. A flat woven cream rug lies on a {E}."),
        ("sofa", 1, 0, L, O_, dict(w=(244, 238, 226), a=TERA, m=(206, 196, 150), b=TERA), H + "above a built-in white plaster bench sofa with thick cream linen cushions, one terracotta cushion and one olive cushion. A leafy olive tree in a terracotta pot stands at the {L} edge. Flat woven cream rug in front."),
        ("katil", -1, 0, L, O_, dict(w=(246, 238, 222), a=TERA, m=(198, 158, 112)), H + "above a bed with a rustic light chestnut wood headboard, white pillows, a washed cream linen duvet and one small terracotta cushion. The bed is seen from its foot end."),
        ("meja", 1, 0, L, O_, dict(w=(222, 190, 140), a=(244, 232, 200), m=(198, 158, 112), b=TERA, f=(250, 246, 238)), H + "above a rustic light wooden desk with a simple woven rush seat chair. On the desk lie one closed plain cream notebook, a terracotta cup and a small terracotta vase with a short bunch of white flowers."),
        ("makan", 1, 0, L, O_, dict(w=(222, 190, 140), a=LEMON, m=(198, 158, 112), f=(214, 222, 180)), H + "above a round rustic wooden table with two simple woven rush seat chairs. On the table stand a chalky white jug with short olive branches and a low white bowl of fresh lemons."),
        ("dapur", -1, 0, M, O_, dict(w=(244, 236, 222), a=LEMON, m=(206, 166, 118), b=TERA), AT + "a thick rustic wooden kitchen counter and leans back against a {D}. Far to the right of the frame stand a round terracotta jug and a small white cup, and far to the left a chalky white bowl of fresh lemons with green leaves. The base below is white plaster."),
        ("lorong", -1, 0, L, O_, dict(w=(206, 172, 128), a=(226, 206, 160), m=(198, 158, 112), b=TERA), H + "in a sunny villa entrance above a rustic light wooden bench. A soft sand and olive striped cotton throw is folded on the {R} side of the bench, a round straw basket stands under the {L} side next to a pair of woven espadrilles. A leafy olive tree in a terracotta pot stands at the {L} edge."),
        ("lantai", -1, 0, L, O_, dict(a=(206, 196, 150), m=(198, 158, 112), b=TERA, f=(214, 222, 180)), ST + "On the {R} a small rustic wooden stool holds a terracotta jug with short olive branches. A muted olive green linen floor cushion lies in front on a flat woven cream rug."),
        ("atas", 1, 0, M, W_, dict(a=TERA, m=(244, 238, 228), b=(244, 236, 222), f=(244, 214, 120)), AT + "a thick white plaster shelf and leans back against a {D}. Far to the left stands a table lamp with a chalky white clay base and a natural linen shade, far to the right a round terracotta vase with short yellow mimosa."),
        ("sudut", 1, 0, L, O_, dict(j="jendela", w=(244, 236, 222), a=TERA, m=(244, 238, 228)), H + "above a long built-in white plaster bench with a thick cream linen seat cushion, one terracotta cushion and one cream cushion, in a sunny villa corner.")],
    9: [("kerusi", 1, 0, L, O_, dict(w=(186, 198, 168), a=KRIM), H + "above a small rounded sage green linen armchair with a cream boucle cushion on the {R}. On the {L} a small round oak side table holds a cream cup, and a lush green fern on a plant stand reaches in from the {L} edge. A thick cream wool rug lies on a {E}."),
        ("sofa", -1, 0, L, O_, dict(w=(238, 230, 214), a=(160, 178, 142), m=(206, 214, 190)), H + "above a soft cream linen sofa with one leaf green velvet cushion and one pale sage cushion. A big lush green monstera in a woven basket stands at the {L} edge. Thick cream wool rug in front."),
        ("katil", 1, 0, L, O_, dict(w=(206, 214, 190), a=(250, 244, 232), m=RATTAN), H + "above a bed with a natural cane and oak headboard, white pillows, a washed sage green linen duvet and one small cream cushion. The bed is seen from its foot end."),
        ("meja", -1, 12, L, O_, dict(w=RATTAN, a=(196, 206, 176), b=KRIM, f=(150, 176, 126)), H + "above a light oak desk with a cane back chair. On the desk lie one closed plain sage green notebook, a cream mug and a small round cream pot with a short leafy green plant."),
        ("makan", -1, 0, L, O_, dict(w=RATTAN, a=(196, 206, 150), f=(190, 210, 160)), H + "above a round light oak table with two cane back chairs. On the table stand a cream vase with short fresh green branches and a low cream bowl of green apples."),
        ("dapur", 1, 0, M, O_, dict(w=(190, 202, 174), a=(150, 176, 110), m=(222, 194, 154), b=KRIM), AT + "a light oak kitchen counter and leans back against a {D}. Far to the left of the frame stand a cream stoneware jar with wooden spoons and a sage green cup, and far to the right a small cream pot of fresh green basil. The cabinets below are painted soft sage green."),
        ("lorong", 1, -12, L, W_, dict(w=(196, 170, 130), a=(196, 206, 176)), H + "in a bright entryway above a light oak bench. A soft sage green knitted blanket is folded on the {R} side of the bench, a round rattan basket stands under the {L} side next to a pair of tan clogs. Lush green leaves reach in from the {L} edge."),
        ("lantai", 1, 0, L, O_, dict(a=(186, 198, 168), f=(150, 176, 126), b=KRIM), ST + "On the {R} a small round oak stool holds a cream pot with a small lush green fern. A sage green linen floor cushion lies in front on a thick cream wool rug."),
        ("atas", -1, 0, M, O_, dict(a=(196, 206, 176), f=(170, 192, 140), b=KRIM), AT + "a long light oak sideboard with natural cane doors and leans back against a {D}. Far to the right stands a table lamp with a cream ceramic base and a linen shade, far to the left a round sage green vase with short fresh green branches."),
        ("sudut", -1, 0, L, O_, dict(j="mandi", a=(196, 206, 176)), H + "in a bright bathroom above a smooth freestanding white bathtub. A soft sage green towel hangs over the {R} side of the tub and a lush green fern in a woven basket stands at the {L} edge.")],
    10: [("kerusi", -1, 0, L, W_, dict(w=(222, 184, 112), a=KRIM, m=(176, 122, 80)), H + "above a mid-century lounge chair with honey walnut arms, tapered legs and soft mustard wool cushions on the {R}. On the {L} a small round walnut side table holds a cream cup, and a leafy rubber plant reaches in from the {L} edge. A cream wool rug lies on a {E}."),
        ("sofa", 1, 0, L, W_, dict(w=(238, 228, 208), a=MUSTARD, m=ZAITUN), H + "above a low mid-century sofa in cream wool with slim tapered walnut legs, one mustard cushion and one olive green cushion. A leafy green rubber plant in a cream pot stands at the {L} edge. Cream wool rug in front."),
        ("katil", -1, 0, L, W_, dict(w=(244, 234, 214), a=MUSTARD, m=(176, 122, 80)), H + "above a bed with a simple slatted honey walnut headboard, white pillows, a cream cotton duvet and one small mustard cushion. The bed is seen from its foot end."),
        ("meja", 1, 0, L, W_, dict(w=(238, 228, 208), a=(206, 196, 150), m=(176, 122, 80), b=MUSTARD, f=(250, 246, 238)), H + "above a slim mid-century walnut desk with tapered legs and a cream upholstered chair. On the desk lie one closed plain olive notebook, a cream mug and a small mustard yellow vase with a few short white daisies."),
        ("makan", 1, 0, L, B_, dict(w=(238, 228, 208), a=(232, 160, 80), m=(176, 122, 80), f=(246, 214, 120)), H + "above a round walnut table with two cream upholstered mid-century chairs. On the table stand a cream ceramic vase with short yellow flowers and a low cream bowl of oranges."),
        ("dapur", -1, 0, M, W_, dict(w=(232, 206, 150), a=(232, 160, 80), m=(240, 234, 224), b=(206, 196, 150)), AT + "a pale stone kitchen counter and leans back against a {D}. Far to the right of the frame stand an olive green ceramic coffee pot and a cream cup, and far to the left a low cream bowl of oranges. The cabinets below are painted soft mustard."),
        ("lorong", 1, 0, L, W_, dict(w=(176, 122, 80), a=(232, 200, 130), m=(176, 122, 80)), H + "in a bright entryway above a slim walnut bench with tapered legs. A soft mustard wool blanket is folded on the {R} side of the bench, a round woven basket stands under the {L} side next to a pair of tan leather loafers. Leafy rubber plant branches reach in from the {L} edge."),
        ("lantai", -1, 12, L, W_, dict(a=(222, 190, 126), m=(176, 122, 80), f=(246, 214, 120)), ST + "On the {R} a small round walnut stool with tapered legs holds a cream vase with short yellow flowers. A soft mustard wool floor cushion lies in front on a cream wool rug."),
        ("atas", 1, 0, M, W_, dict(a=(190, 190, 140), b=(222, 184, 112), m=(176, 122, 80), f=(250, 246, 238)), AT + "a long low walnut sideboard and leans back against a {D}. Far to the left stands a table lamp with a mustard ceramic base and a cream drum shade, far to the right a round olive green vase with short white flowers."),
        ("sudut", 1, 0, L, W_, dict(j="muzik", a=(198, 150, 100), m=(176, 122, 80)), H + "above a low honey walnut cabinet with tapered legs. A wooden record player with its lid closed stands on the {R} side of the cabinet, a low cream ceramic bowl stands on the {L} side, and a leafy rubber plant reaches in from the {L} edge.")]}
CAHAYA = ["Soft warm morning sunlight from a window on the {}, outside the picture, with gentle blurred leaf shadows low on the wall, never on the white paper.",
          "Bright airy morning daylight from a window on the {}, outside the picture, falls softly across the wall, with a gentle glow and soft natural shadows, no window pattern on the white paper.",
          "Warm soft sunlight from a window on the {}, outside the picture, lays one faint blurred patch of light low on the wall beside the furniture, never on the white paper."]


LENSA = 2.9  # kamera ~3.5 m dari dinding: perabot tidak terpotong seperti lensa lebar


def kamera(x):
    lama = dict(A.LENSA)
    A.LENSA.update({z: LENSA for z in lama})
    try:
        return ASAL_KAM(x)
    finally:
        A.LENSA.update(lama)


ASAL_KAM = A.kamera
UBAH = {5: {"jarak": 45}, 6: {"sisi": 45}, 75: {"jarak": 75}, 85: {"jarak": 75}, 115: {"jarak": 75}, 139: {"sisi": 50}, 140: {"sisi": 60}, 141: {"luas": -.015}, 148: {"luas": -.01}, 178: {"luas": -.01},
        229: {"sisi": 75}, 263: {"jarak": 65}, 267: {"luas": -.015}, 269: {"jarak": 65}, 122: {"luas": -.015, "jidar": .04}, 172: {"luas": -.015, "jidar": .04}, 131: {"sisi": 50}, 256: {"sisi": 80}, 200: {"jarak": 75}, 283: {"jarak": 65}, 127: {"yaw": 8},
        **{n: {"luas": -.02, "jidar": .05} for n in (276, 277, 282, 288)}}  # no -> {"luas", "saiz", "yaw", "jarak"} untuk pusingan semula
PALMA = (("a tall lush green palm", "a small leafy green plant"),)
UBAH.update({75: {"jarak": 95, "ganti": (("a chalky white jug with short olive branches", "a small chalky white bud vase with one tiny olive sprig"),)}, 131: {"sisi": 90, "ganti": PALMA}, 140: {"sisi": 100, "ganti": PALMA},
             187: {"buang": 9}, 200: {"jarak": 110, "ganti": (("a white vase with short yellow tulips", "a small low white cup holding three tiny yellow flowers"),)}, 229: {"sisi": 130, "ganti": (("a mid-century lounge chair with honey walnut arms, tapered legs and soft mustard wool cushions", "a compact round fully upholstered mustard wool tub chair, a clear step away from the frame,"),)}, 244: {"lebar": .09, "sisi": 60},
             263: {"jarak": 95, "ganti": (("a matte stone vase with a few short green sprigs", "a small round stone pot with a low green succulent"),)},
             269: {"jarak": 95, "ganti": (("a terracotta vase with a short bunch of cream dried flowers", "a small round terracotta pot with a low green succulent"),)},
             276: {"luas": -.03, "jidar": .07}, 288: {"luas": -.03, "jidar": .07}})


def titik(kam, o):
    t, p = o[0], o[1]
    if t == "k":
        c = [(x, y, z) for x in p[:2] for y in p[2:4] for z in p[4:6]]
    elif t == "b":
        c = [np.array(p) + kam.r * u + np.array([0, v, 0]) for u, v in o[2]]
    else:
        rx, ry = o[2]
        c = [np.array(p) + kam.r * u + np.array([0, v, 0]) for u in (-rx, rx) for v in (-ry, ry)]
    c = [v for v in c if kam.ruang(np.array(v, float))[2] > 15]
    return kam(np.array(c, float)) if c else np.array([[-1e4, 1e4]])


def geser(o, dx):
    return [(t, (p[0] + dx, p[1] + dx, *p[2:]) if t == "k" else (p[0] + dx, *p[1:]), *l) for t, p, *l in o]


def _satu(i, g, baris):
    tempat, s, yaw, saiz, bk, c, isi = baris
    r = random.Random(f"cerah-{i}")
    ub = UBAH.get(i, {})
    saiz, yaw = ub.get("saiz", saiz), ub.get("yaw", yaw)
    c = {**dict(w=BOUCLE, a=SAGE, m=OAK, t=(132, 152, 112), b=KRIM, f=(250, 246, 238)), **c}
    d = FN[tempat](c, s)
    for a_, b_ in ub.get("ganti", ()):  # barang tinggi diganti barang rendah
        assert a_ in isi, (i, a_)
        isi = isi.replace(a_, b_)
    if ub.get("buang"):  # buang kotak lakaran setinggi ini (cm)
        d["depan"] = [o for o in d["depan"] if not (o[0] == "k" and o[1][3] == ub["buang"])]
    nama, dd_, (lw, ln), palet = GAYA[g]
    dd, ayatd = dd_[(i + g) % 2]
    cara, luas = d["cara"], d["luas"] * (.97 if saiz == M and d["cara"] == "gantung" else 1) + r.uniform(-.008, .008) + ub.get("luas", 0)
    ke = (1 if yaw > 0 else -1) if yaw else -s  # cahaya dari sisi tumbuhan
    ke = {1: 1, -1: -1}[ke]
    w, h = jauh.CM[saiz]
    panel = tuple((x, x + 84, 14, 210) for x in (-226, -134, -42, 50, 142)) if "moulding" in ayatd else A.papan(7) if "beadboard" in ayatd else ()
    tepi = d.get("tepi", [])
    if s < 0 and cara == "lantai":
        tepi = cermin(tepi)
    px = .5 - s * d["anjak"] if cara == "lantai" else .5 + s * d.get("dx", 0) + r.uniform(-.012, .012)
    diri = {"gantung": None}.get(cara, 0)
    bawah = {"lantai": 2, "atas": d.get("h", 0) + 1.5}.get(cara, d.get("atas", 0) + 12)
    arah = s if cara == "lantai" else -s
    dx, jrk = 0, d.get("jarak", 60) + ub.get("jarak", 0)
    for _ in range(60):
        tengah = bawah + h / 2
        mata = {"gantung": tengah - 10, "atas": tengah + 6}.get(cara, 84.)
        if cara == "gantung":  # jidar atas ~7% gambar
            tinggi = (luas * jauh.W * jauh.H * h / w) ** .5
            py = .062 + ub.get("jidar", 0) + tinggi / 2 / jauh.H
        else:
            py = {"atas": .44}.get(cara, .47)
        t1 = geser(tepi, arah * dx)
        t2 = geser(d["tepi2"][0], -dx) + geser(d["tepi2"][1], dx) if "tepi2" in d else []
        depan = t1 + d.get("depan", []) + t2
        x = A._satu(1, (nama, saiz, bk, dd, panel, ayatd, lw, yaw, bawah, diri, ke, luas, px, py, mata, d.get("belakang", []), depan, "{F}", ""))
        kam = kamera(x)
        q = kam(kam.kertas)
        a1 = [titik(kam, o) for o in (d.get("depan", []) if cara == "gantung" else []) if o[0] != "k" or o[1][3] > 3]
        a2 = [titik(kam, o) for o in t1 + t2]
        if a1 and min(v[:, 1].min() for v in a1) <= q[:, 1].max() + jrk:
            bawah += 2
            continue
        ruang = 46 + ub.get("sisi", 0)
        if a2 and not all(v[:, 0].max() < q[:, 0].min() - ruang or v[:, 0].min() > q[:, 0].max() + ruang for v in a2):
            dx += 2
            continue
        break
    else:
        raise ValueError((i, tempat, "tidak renggang", bawah, dx))
    sudut = ("Photographed straight on, camera level, frame edges vertical and parallel to the picture edges." if not yaw else
             f"Photographed from a gentle three-quarter angle: the camera stands to the {'right' if yaw > 0 else 'left'} and looks slightly {'left' if yaw > 0 else 'right'}, so the wall recedes slightly while all vertical lines stay vertical.")
    ayat = isi.replace("{F}", N.BENDA[bk].replace("solid walnut", "dark brown walnut wood").capitalize()).replace("{D}", ayatd).replace("{E}", ln).replace("{R}", "right" if s > 0 else "left").replace("{L}", "left" if s > 0 else "right")
    renggang = (" A clear strip of bare wall separates the frame from everything below it." if cara == "gantung" else " There is a clear empty gap between the frame and everything beside it.")
    cahaya = CAHAYA[i % 3].format("left" if ke == 1 else "right")
    x["p"] = ("Turn this rough layout sketch into a real photograph of a lovely adult home. Keep the single picture frame at the same place, size, angle and proportions as in the sketch, and keep the furniture where it stands. It is the only frame in the room. " + ayat + renggang + " " + sudut + " " + cahaya +
              f" Palette of {palet}. Bright, airy, cosy and lovely, rich tactile textures, professional interior magazine photograph, realistic proportions, sharp focus, real materials with small natural imperfections. "
              "The frame is a real object: real wood with subtle grain, tight mitred corners, a visible thickness and a natural soft contact shadow. "
              f"Inside the frame is one blank flat sheet of matte white paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in {jauh.NISBAH[saiz]} proportions. "
              "All four corners of the frame are fully visible and nothing stands in front of it or touches it. No text, no logos, no people, no toys and no other pictures.")
    x.update(id=f"C{i:03d}", sinar="lembut", tona=((1., 1., 1.), (1., 1., 1.)), susun=tempat, gaya=nama, tempatnama=TEMPAT[tempat], dindingnama=ayatd, isi=ayat)
    return x


S = {f"C{i:03d}": _satu(i, g, b_) for i, (g, b_) in enumerate(((g, b_) for g in KET for b_ in KET[g]), 1)}


def lakaran(no, benih=1, s=2):
    A.S[no] = S[no]
    A.kamera, cm = kamera, dict(jauh.CM)
    lb = 1.1 if S[no]["susun"].startswith("lantai") else 1.06 if S[no]["susun"] in ("atas", "dapur") else 1.04  # model memanjangkan bingkai ~4%; sandar lantai ~10% (diukur 10 bilik)
    lb += UBAH.get(int(no[1:]), {}).get("lebar", 0)
    jauh.CM.update({z: (cm[z][0] * lb, cm[z][1]) for z in cm})
    try:
        with N._rata():
            return A.lakaran(no, benih, s)
    finally:
        A.kamera = ASAL_KAM
        jauh.CM.update(cm)


def arahan(no):
    return S[no]["p"]




def jana(p, emb, no, benih):
    lama = jauh.topeng
    jauh.topeng = lambda q, ql, pg=(), luar=10, dalam=None: A.ASAL(q, ql, pg, 0)
    try:
        return jauh.jana(p, emb, lakaran(no, benih), benih, int(benih >= 500), 4, 480)
    finally:
        jauh.topeng = lama


if __name__ == "__main__":  # helaian lakaran: python adegan_cerah.py keluar.jpg [C001 ...]
    import sys
    from PIL import Image, ImageDraw
    n = sys.argv[2:] or list(S)
    T = Image.new("RGB", (10 * 194, -(-len(n) // 10) * 304), "white")
    for j, no in enumerate(n):
        T.paste(lakaran(no, 1, 1)[0].resize((190, 285)), (j % 10 * 194, j // 10 * 304 + 16))
        ImageDraw.Draw(T).text((j % 10 * 194 + 2, j // 10 * 304 + 2), no + " " + S[no]["susun"], fill="black")
    T.save(sys.argv[1], quality=88)
