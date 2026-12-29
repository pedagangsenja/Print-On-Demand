"""10 contoh pandangan JAUH cahaya keemasan (E01-E10, 28 Dis 2026), ikut bilik ujian K05 yang Azim suka ("macam lawa pula").

Yang dikekalkan daripada K05: sudut bilik dengan tingkap besar di sisi, hutan berkabus emas, dinding pekat, kain bertekstur, lantai kayu.
Cahaya dan ayat gaya = adegan_kabus.py. Perabot rendah: jalur dinding kosong di bawah bingkai.
Pusingan 1 (benih 91, 92): bangku di sebelah kerusi kulit menjadi kulit juga, jadi E03 kini tanpa bangku.
Dijana dengan LENSA 2.1 (adegan_dekat diimport dahulu dalam jana_g.py); ukur dengan kamera yang sama.
"""
import jauh
from jauh import BOUCLE, KRIM, LINEN, OAKG, RATTAN, WALNUT, almari, b, bakul, bangku, bantal, bulat, bunga, cawan, k, katil_sisi, malas, meja, permaidani, sofa
from adegan_jauh import C, G, H_, bangku_kayu
from adegan_kabus import CAHAYA, GAYA, KACA, KAYU, LANTAI, SISI, TAN, TERA, TONA

jauh.WARNA.update({
    "terakota": ((186, 116, 88), "deep warm terracotta plaster", "Terakota"), "webster": ((92, 116, 92), "rich medium green", "Hijau"), "mocha": ((124, 98, 78), "warm mocha brown", "Coklat"),
    "zaitun": ((122, 124, 86), "deep olive green", "Hijau"), "oker": ((204, 160, 100), "warm golden ochre plaster", "Kuning"),
})
LUAS_E = {"24x36": .150, "18x24": .140}
KARAT, LUMUT, KARAMEL, EUKA, BATU, LEMON, OREN = (166, 92, 60), (112, 124, 84), (190, 132, 84), (138, 152, 104), (190, 160, 124), (236, 200, 88), (222, 142, 78)
R, L_ = {"tepi": .75, "px": .40}, {"tepi": .25, "px": .60}  # tingkap di kanan / kiri
JARAK = "stays well below the frame, with a wide band of empty wall between them"


def mangkuk(x, z, y, isi, w):
    return sum((bulat(x + d, y + 8.5 + e, z, 4.2, 3.9, isi) for d, e in ((-6, 0), (5.4, 0), (0, 2.4))), []) + b(x, y, z, [(-6, 0), (6, 0), (12, 8.4), (-12, 8.4)], w)


_A = [
    ("Ruang tamu", "24x36", C, "webster", -18, 100, "jeriji", -1,
     sofa(-104, 44, LINEN, 70, ((-66, -30, 32, KARAT), (-36, -4, 28, KRIM))) + k(12, 40, 38, 62, 24, 96, KARAMEL, 8),
     f"{{F}} hangs flat on a {{D}} wall above a low natural linen sofa in a quiet living room. One rust coloured cushion and one cream cushion lean on the sofa and a chunky caramel wool throw falls in soft folds over the arm of the sofa. The sofa {JARAK}. {SISI} {KAYU}", R),
    ("Bilik tidur", "24x36", G, "terakota", 18, 98, "jeriji", 1,
     katil_sisi(-30, 104, LINEN, ((-22, 18), LUMUT), ((38, 74, 31, KRIM), (8, 38, 26, KARAT)), 40),
     f"{{F}} hangs flat on a {{D}} wall above the long side of a low simple cream linen daybed in a calm bedroom corner. One cream and one rust linen cushion lean against the wall and a folded moss green wool throw hangs over the near end of the daybed. The daybed has no headboard and {JARAK}. {SISI} {KAYU}", L_),
    ("Sudut baca", "24x36", C, "hutan", 18, 108, "jeriji", 1,
     malas(-22, 58, 14, 92, TAN, 72) + bantal(-2, 36, 46, 25, 32, KRIM) + k(34, 56, 40, 63, 20, 94, LUMUT, 8),
     f"{{F}} hangs flat on a {{D}} wall above a low worn tan leather armchair in a peaceful reading corner. One cream linen cushion lies on the armchair and a moss green wool throw hangs over one armrest. Nothing else stands beside the armchair, only the empty wooden floor. The armchair {JARAK}. {SISI} {KAYU}", {"mata": 130., **L_}),
    ("Pejabat", "18x24", C, "zaitun", -18, 102, "jeriji", -1,
     meja(-66, 46, WALNUT, 74, 54) + k(-30, 0, 74, 76.6, 16, 38, LINEN) + cawan(20, 26, 74, KRIM, 4.6, 8) + bangku(-6, 84, OAKG, 46, 19),
     f"{{F}} hangs flat on a {{D}} wall above a simple walnut writing desk with four straight legs in a quiet study. One large closed plain linen notebook without any text and one cream ceramic cup are on the desk and a simple round wooden stool stands in front of it. {SISI} {KAYU}", R),
    ("Dapur", "18x24", C, "gading", 18, 112, "jeriji", 1,
     k(-60, 100, 6, 86, 2, 54, (110, 124, 96)) + k(-62, 102, 86, 90, 0, 57, OAKG) + mangkuk(-16, 34, 90, LEMON, OAKG) + cawan(26, 30, 90, KRIM, 4.6, 8),
     f"{{F}} hangs flat on a {{D}} wall above a kitchen counter with plain moss green cabinets and a thick oak worktop. A wooden bowl of lemons and one cream ceramic cup stand on the worktop. All cabinet doors are plain. {SISI} {KAYU}", L_),
    ("Ruang makan", "24x36", H_, "oker", -18, 102, "jeriji", -1,
     meja(-86, 48, OAKG, 74, 70) + k(-40, -8, 56, 75, 8, 73, LINEN, 3) + mangkuk(-24, 40, 75, OREN, KRIM),
     f"{{F}} hangs flat on a {{D}} wall above a long rustic oak dining table in a quiet farmhouse dining corner. A natural linen runner hangs over the table with a cream ceramic bowl of oranges on it. {SISI} {KAYU}", R),
    ("Lorong masuk", "24x36", G, "gading", 18, 82, "jeriji", 1,
     bangku_kayu(-42, 74, 44, 6, 44, OAKG) + k(28, 60, 26, 47, 8, 47, KARAT, 6) + bakul(-64, 28, 16, 28, RATTAN),
     f"{{F}} hangs flat on a {{D}} wall above a simple rustic oak bench in a calm entryway. A rust coloured wool throw is draped over the right side of the bench and a round woven basket stands on the floor at the left end of the bench. {SISI} {KAYU}", L_),
    ("Ruang tamu", "24x36", C, "mocha", -18, 102, "jeriji", -1,
     almari(-86, 46, 66, WALNUT, 44, 3, 1) + bunga(-46, 26, 66, EUKA, 6, 11, KRIM, 12, 8) + cawan(14, 26, 66, BATU, 4.6, 8),
     f"{{F}} hangs flat on a {{D}} wall above a low walnut sideboard in a calm living room. A round cream ceramic vase with short fresh green eucalyptus stems stands on the left and one stoneware cup stands on the right. All drawers and doors are plain without text. {SISI} {KAYU}", R),
    ("Sudut tenang", "24x36", C, "lumut", 18, 62, "jeriji", 1,
     permaidani(-58, 80, 8, 96, (222, 208, 184)) + k(-34, 18, 1.5, 15, 16, 62, KRIM, 8) + k(28, 64, 1.5, 28, 14, 50, KARAMEL, 11) + k(-30, 0, 13, 18, 18, 64, KARAT, 5),
     f"{{F}} hangs flat on a {{D}} wall in a quiet meditation corner. On the floor below it lie one large thick cream linen floor cushion with a folded rust wool throw on it, one round caramel knitted pouf on the right and a soft natural wool rug. {SISI} {KAYU}", {"mata": 104., "tingkap": (10, 150, 60, 226), **L_}),
    ("Bilik tidur", "24x36", H_, "gading", -18, 98, "jeriji", -1,
     katil_sisi(-104, 32, (214, 204, 184), ((-14, 26), LUMUT), ((-76, -38, 31, KRIM), (-42, -10, 26, KARAMEL)), 40),
     f"{{F}} hangs flat on a {{D}} wall above the long side of a low simple oatmeal linen daybed in a sunlit bedroom corner. One cream and one caramel linen cushion lean against the wall and a chunky moss green wool throw falls over one end of the daybed. The daybed has no headboard and {JARAK}. {SISI} {KAYU}", R),
]


def _satu(i, r):
    pil = {"luas": LUAS_E[r[1]], "py": .35, "lantai": LANTAI, "tingkap": (10, 150, 84, 250), **r[10]}
    x = jauh._bilik(f"E{i:02d}", *r[:10], pil)
    p = x["p"].replace(jauh.SINAR["jeriji", r[7]], CAHAYA[r[7]]).replace(jauh.GAYA.replace("{L}", "35mm"), GAYA)
    p = p.replace("stays small in the picture, exactly", "keeps its size in the picture, exactly")
    assert GAYA in p and CAHAYA[r[7]] in p
    x.update(p=p, tona=TONA, kaca=KACA)
    return x


S = {f"E{i:02d}": _satu(i, r) for i, r in enumerate(_A, 1)}


def arahan(no):
    return S[no]["p"]


def jana(p, emb, no, benih):
    return jauh.jana(p, emb, jauh.lakaran(S[no], benih), benih, 3, 4, 480)


if __name__ == "__main__":
    import sys
    from PIL import Image
    T_ = Image.new("RGB", (5 * 324, 2 * 484), "white")
    for i, n in enumerate(S):
        T_.paste(jauh.lakaran(S[n], 1, 1)[0].resize((320, 480)), (i % 5 * 324, i // 5 * 484))
    T_.save(sys.argv[1], quality=88)
