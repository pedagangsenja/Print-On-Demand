"""100 bilik pandangan jauh cahaya keemasan (F001-F100, 28 Dis 2026): gaya E01-E10 ("cntik style macam ni"), 25 bilik setiap sasaran pembeli.

Sasaran (tab Pembeli): bilik anak, bilik sendiri / dorm wanita muda, meja kerja / pejabat, bilik kaunselor / kelas.
Susun atur ditulis untuk tingkap di KIRI (penjuru bilik = x K); tingkap kanan = cermin (x, perkataan {L} / {R}).
Tinggi poster dikira daripada perabot di bawahnya. Dijana dan diukur dengan LENSA 2.1 (adegan_dekat diimport dahulu).
Elak: buku bertulang (tulisan palsu), jam, cermin, laptop, kepala katil, bunga tinggi, meja sisi di sebelah kerusi kulit, meja kaki tunggal.
"""
import math

import adegan_dekat  # noqa: F401  (LENSA 2.1)
import jauh
from jauh import BOUCLE, KRIM, LINEN, OAKG, PUTIH, RATTAN, WALNUT, almari, b, bakul, bangku, bantal, bulat, bunga, cawan, k, katil_sisi, kerusi, lampu, malas, meja, permaidani, pokok, sofa
from adegan_emas import EUKA, JARAK, LEMON, LUMUT, OREN, mangkuk
from adegan_kabus import CAHAYA, GAYA, KACA, LANTAI, SISI, TAN, TERA, TONA

jauh.WARNA.update({
    "rostua": ((188, 134, 124), "deep dusty rose plaster", "Pink"), "malva": ((160, 128, 132), "muted warm mauve", "Ungu"), "aprikot": ((222, 170, 128), "warm apricot plaster", "Pic"),
    "birudebu": ((120, 140, 146), "muted dusty blue", "Biru"), "zaitunpudar": ((166, 168, 128), "soft olive sage", "Hijau"),
})
LABEL = {"webster": "Hijau", "hutan": "Hijau gelap", "zaitun": "Hijau", "lumut": "Hijau", "zaitunpudar": "Hijau", "terakota": "Terakota", "gading": "Krim", "madu": "Coklat muda", "oker": "Kuning", "mocha": "Coklat gelap",
         "rostua": "Pink", "malva": "Ungu", "aprikot": "Pic", "birudebu": "Biru"}
KAIN = {"karat": ((166, 92, 60), "rust coloured"), "krim": (KRIM, "cream"), "lumut": (LUMUT, "moss green"), "karamel": ((190, 132, 84), "caramel"), "ros": ((222, 160, 150), "dusty pink"), "kuning": ((222, 172, 84), "mustard yellow"),
        "biru": ((134, 156, 168), "dusty blue"), "oat": ((214, 204, 184), "oatmeal"), "tera": ((196, 128, 98), "soft terracotta"), "linen": (LINEN, "natural linen"), "malva": ((176, 142, 146), "muted mauve")}
KERANGKA = {"C": "kayu cerah", "H": "hitam", "G": "kayu gelap"}
SAIZ = {24: "24x36", 18: "18x24", 16: "16x20"}
LUAS = {24: .148, 18: .118, 16: .095}
LANTAI_T = ["Aged warm wooden plank floor.", "Old honey coloured wooden plank floor.", "Worn wide oak plank floor."]
W_, T_ = (lambda c: KAIN[c][0]), (lambda c: KAIN[c][1])
KAYU3 = {"oak": (OAKG, "rustic oak"), "walnut": (WALNUT, "walnut"), "krim": ((236, 226, 206), "cream painted wood"), "hijau": ((122, 134, 106), "sage green painted wood"), "muda": ((214, 187, 150), "pale oak")}
Y_, YT = (lambda c: KAYU3[c][0]), (lambda c: KAYU3[c][1])


# ---------------------------------------------------------------- barang kecil


def beruang(x, z, y, s=1., w=(178, 130, 88)):
    m = tuple(int(v * 1.14) for v in w)
    return (bulat(x - 6 * s, y + 3.6 * s, z + 5, 4.4 * s, 3.6 * s, w) + bulat(x + 6 * s, y + 3.6 * s, z + 5, 4.4 * s, 3.6 * s, w) + bulat(x, y + 9 * s, z, 8 * s, 9 * s, w) + bulat(x - 5.6 * s, y + 27 * s, z, 2.8 * s, 2.8 * s, w)
            + bulat(x + 5.6 * s, y + 27 * s, z, 2.8 * s, 2.8 * s, w) + bulat(x, y + 21.5 * s, z + 1, 7 * s, 6.4 * s, w) + bulat(x, y + 19.6 * s, z + 2, 3 * s, 2.4 * s, m))


def pelangi(x, z, y, r=13):
    o = []
    for i, w in enumerate(((186, 104, 74), (222, 172, 84), (132, 146, 108), (238, 226, 204), (150, 112, 78))):
        a = r * (1 - .19 * i)
        o += b(x, y, z + i * .2, [(a * math.cos(t), a * math.sin(t)) for t in [math.pi * j / 20 for j in range(21)]], w)
    return o


def balok(x, z, y, s=5.):
    o = []
    for i, (dx, dy, w) in enumerate(((-1.3, 0, "karat"), (0, 0, "kuning"), (1.3, 0, "lumut"), (-.6, 1, "krim"))):
        o += k(x + dx * s - s / 2, x + dx * s + s / 2, y + dy * s, y + dy * s + s, z, z + s, W_(w))
    return o


def rak_buka(x0, x1, h, w, lajur=3, baris=1, z=34, isi=RATTAN):
    """rak rendah terbuka; setiap petak ada bakul anyam"""
    o = k(x0, x1, 4, h, 2, z - 3, tuple(int(v * .62) for v in w))
    for i in range(lajur):
        for j in range(baris):
            a, c = x0 + (x1 - x0) * i / lajur + 4, x0 + (x1 - x0) * (i + 1) / lajur - 4
            y = 7 + (h - 9) * j / baris
            o += k(a, c, y, y + (h - 9) / baris * .62, z - 4, z - 1, isi, 2)
    for i in range(lajur + 1):
        a = x0 + (x1 - x0) * i / lajur
        o += k(a - 1.2, a + 1.2, 0, h, z - 2, z, w)
    for j in range(baris + 1):
        y = 4 + (h - 6) * j / baris
        o += k(x0 - 1, x1 + 1, y, y + 2.4, z - 2, z + .5, w)
    return o + k(x0 - 1, x1 + 1, h - 2.4, h, 1, z + .5, w)


def pensel(x, z, y):
    o = []
    for dx, dy, w in ((-2.2, 15, "karat"), (-.6, 17, "kuning"), (1., 14.5, "lumut"), (2.4, 16, "biru")):
        o += b(x, y, z - 1, [(dx * .6 - .6, 4), (dx * .6 + .6, 4), (dx + .6, dy), (dx - .6, dy)], W_(w))
    return o + cawan(x, z, y, KRIM, 4, 9)


def tisu(x, z, y, w):
    return k(x - 11, x + 11, y, y + 9, z - 6, z + 6, w, 1.5) + b(x, y + 9, z, [(-4, 0), (4, 0), (5, 5), (0, 8), (-5, 4)], PUTIH)


def lilin(x, z, y):
    return cawan(x, z, y, KRIM, 4.2, 7) + bulat(x, y + 9.4, z, .9, 2., (255, 214, 130))


def pouf(x, z, r, h, w):
    return k(x - r, x + r, 1, h, z - r, z + r, w, 11)


def meja_bulat(x, z, r, h, w):
    o = []
    for dx, dz in ((-.62, -.62), (.62, -.62), (-.62, .62), (.62, .62)):
        o += k(x + dx * r - 2, x + dx * r + 2, 0, h - 3, z + dz * r - 2, z + dz * r + 2, w)
    return o + k(x - r, x + r, h - 3.5, h, z - r, z + r, w, 9)


def bangku_kayu(x0, x1, w, h=44, z0=6, z1=44):
    return k(x0 + 4, x0 + 9, 0, h - 5, z0 + 3, z1 - 3, w) + k(x1 - 9, x1 - 4, 0, h - 5, z0 + 3, z1 - 3, w) + k(x0, x1, h - 5, h, z0, z1, w)


HIAS = {  # barang atas perabot: (lukisan(x, z, y), ayat)
    "beruang": (lambda x, z, y: beruang(x, z, y, .82), "a small soft brown teddy bear"), "pelangi": (pelangi, "a simple wooden rainbow stacking toy"), "balok": (balok, "a few plain coloured wooden building blocks without letters"),
    "euka": (lambda x, z, y: bunga(x, z, y, EUKA, 5.5, 9, KRIM, 10, 6), "a round cream ceramic vase with short fresh green eucalyptus stems"), "tulip": (lambda x, z, y: bunga(x, z, y, (232, 170, 164), 5, 10, KRIM, 8, 6), "a small cream vase with a short bunch of pink tulips"),
    "daisi": (lambda x, z, y: bunga(x, z, y, (250, 244, 226), 5, 9, (190, 160, 124), 8, 6), "a small stoneware vase with a short bunch of white daisies"), "kering": (lambda x, z, y: bunga(x, z, y, (206, 170, 118), 5, 10, (176, 112, 78), 8, 7), "a small terracotta vase with short dried golden grasses"),
    "cawan": (lambda x, z, y: cawan(x, z, y, KRIM, 4.6, 8), "one cream ceramic cup"), "cawanbatu": (lambda x, z, y: cawan(x, z, y, (190, 160, 124), 4.6, 8), "one stoneware cup"), "lilin": (lilin, "a small lit candle in a cream ceramic holder"),
    "tisu": (lambda x, z, y: tisu(x, z, y, W_("oat")), "a plain oatmeal fabric tissue box cover with one white tissue"), "pensel": (pensel, "a cream cup of plain coloured pencils"), "epal": (lambda x, z, y: bulat(x, y + 4, z, 4.2, 4., (178, 62, 46)), "one red apple"),
    "lemon": (lambda x, z, y: mangkuk(x, z, y, LEMON, OAKG), "a wooden bowl of lemons"), "oren": (lambda x, z, y: mangkuk(x, z, y, OREN, KRIM), "a cream ceramic bowl of oranges"),
    "pakis": (lambda x, z, y: pokok(x, z, y, 11, 8, (78, 106, 62), TERA, 11), "a small leafy fern in a terracotta pot"), "sukulen": (lambda x, z, y: pokok(x, z, y, 8, 5, (120, 142, 100), KRIM, 9), "a small green succulent in a cream pot"),
    "lampu": (lambda x, z, y: lampu(x, z, y, 29, KRIM, (250, 236, 208), 10), "a small cream ceramic table lamp with a linen shade"), "nota": (lambda x, z, y: k(x - 14, x + 14, y, y + 2.6, z - 10, z + 10, LINEN), "one large closed plain linen notebook without any text"),
    "dulang": (lambda x, z, y: k(x - 16, x + 16, y, y + 3, z - 11, z + 11, OAKG, 1) + cawan(x - 5, z, y + 3, KRIM, 4.4, 8) + cawan(x + 7, z, y + 3, (190, 160, 124), 4.4, 8), "a small wooden tray with two ceramic cups"),
    "bekas": (lambda x, z, y: cawan(x, z, y, W_("ros"), 5, 5) + b(x, y + 5, z, [(-5.4, 0), (5.4, 0), (4, 2), (-4, 2)], (236, 190, 182)), "a small round pink ceramic jar with a lid"),
}


def atas_(h, t, K, d1, d2, z=24):
    """dua barang di atas perabot setinggi t: kiri dan kanan"""
    if h[0] == "lampu":  # lampu tinggi: sentiasa di luar tepi bingkai
        h = h[::-1]
    a, c = HIAS[h[0]], HIAS[h[1]]
    u = min(1., -K / 55)  # saiz kecil = pandangan lebih sempit
    d1, d2 = d1 * u, (d2 + (12 if h[1] == "lampu" else 0)) * u
    return a[0](K + d1, z, t) + c[0](K + d2, z, t), f"{a[1]} on the {{L}} and {c[1]} on the {{R}}"


# ---------------------------------------------------------------- susun atur: f(K, w = tiga kain, h = dua hiasan, y = kayu) -> (benda, ayat, tinggi perabot di bawah bingkai)


def daybed(K, w, h, y):
    return (katil_sisi(K + 22, K + 170, W_(w[0]), ((K + 30, K + 68), W_(w[1])), ((K + 92, K + 128, 31, W_(w[2])), (K + 62, K + 92, 26, W_("krim" if w[2] != "krim" else "oat"))), 40),
            f"the long side of a low simple {T_(w[0])} linen daybed. One {T_(w[2])} and one light linen cushion lean against the wall and a chunky {T_(w[1])} wool throw hangs over the near end of the daybed. The daybed has no headboard and {JARAK}", 62)


def katil_budak(K, w, h, y):
    return (k(K + 18, K + 22, 0, 46, 2, 92, Y_(y)) + katil_sisi(K + 22, K + 160, W_(w[0]), ((K + 84, K + 128), W_(w[1])), ((K + 26, K + 60, 28, W_(w[2])),), 36) + beruang(K + 72, 30, 36, .86),
            f"the long side of a small low child's bed made of {YT(y)} with {T_(w[0])} bedding. One {T_(w[2])} cushion and a small soft brown teddy bear sit on the bed against the wall and a quilted {T_(w[1])} blanket lies over the bed. The bed has no headboard and {JARAK}", 60)


def rak_mainan(K, w, h, y):
    a, t = atas_(h, 54, K, 34, 82, 18)
    return rak_buka(K + 12, K + 118, 54, Y_(y), 3) + a, f"a low open {YT(y)} toy shelf with three woven baskets in it. On top of the shelf: {t}. The shelf {JARAK}", 78 if "beruang" in h else 70


def meja_budak(K, w, h, y):
    a, t = atas_(h, 50, K, 38, 74, 40)
    return meja(K + 16, K + 104, Y_(y), 50, 56) + a + bangku(K + 42, 92, Y_(y), 28, 14, Y_(y)) + bangku(K + 88, 92, Y_(y), 28, 14, Y_(y)), \
        f"a small low {YT(y)} children's table with four straight legs and two tiny identical wooden stools with four legs in front of it. On the table: {t}. The table {JARAK}", 70


def sudut_lantai(K, w, h, y):
    return (permaidani(K + 6, K + 150, 8, 104, W_("oat")) + k(K + 22, K + 72, 1.5, 15, 14, 62, W_(w[0]), 8) + k(K + 28, K + 60, 15, 40, 12, 24, W_(w[1]), 10) + pouf(K + 104, 34, 20, 27, W_(w[2])) + beruang(K + 84, 74, 2, .95),
            f"a soft reading corner on the floor: one large thick {T_(w[0])} linen floor cushion with one {T_(w[1])} cushion leaning against the wall, one round knitted {T_(w[2])} pouf on the {{R}}, a soft brown teddy bear sitting on the rug and a natural wool rug", 40)


def bangku_simpan(K, w, h, y):
    return (rak_buka(K + 14, K + 122, 42, Y_(y), 3, 1, 40) + k(K + 15, K + 121, 42, 48, 3, 41, W_(w[0]), 3) + bantal(K + 24, K + 54, 48, 28, 8, W_(w[1])) + k(K + 84, K + 112, 30, 50, 8, 43, W_(w[2]), 6),
            f"a low {YT(y)} storage bench with three woven baskets underneath and a {T_(w[0])} seat pad. One {T_(w[1])} cushion leans against the wall and a {T_(w[2])} wool throw hangs over the {{R}} side of the bench. The bench {JARAK}", 70)


def laci(K, w, h, y):
    a, t = atas_(h, 66, K, 34, 84, 24)
    return almari(K + 12, K + 116, 66, Y_(y), 44, 2, 2) + a, f"a low {YT(y)} chest of drawers with four equal drawers in two rows of two, and exactly one small round knob in the middle of each drawer. On top: {t}. All drawers are plain without text. The chest {JARAK}", 88 if "beruang" in h else 84


def peti(K, w, h, y):
    return (k(K + 26, K + 104, 0, 40, 6, 48, Y_(y), 1.5) + k(K + 25, K + 105, 38, 42, 5, 49, Y_(y), 1) + beruang(K + 46, 26, 42, .86) + k(K + 72, K + 98, 24, 45, 8, 51, W_(w[0]), 6) + permaidani(K + 10, K + 150, 56, 120, W_("oat")) + pelangi(K + 98, 78, 1.5, 12) + balok(K + 64, 80, 1.5),
            f"a simple closed {YT(y)} toy chest. A soft brown teddy bear sits on the {{L}} side of the chest and a {T_(w[0])} wool throw hangs over the {{R}} side. On a natural wool rug in front of it lie a wooden rainbow stacking toy and a few plain wooden building blocks without letters. The chest {JARAK}", 66)


def kerusi_budak(K, w, h, y):
    return (malas(K + 34, K + 100, 14, 74, W_(w[0]), 60) + bantal(K + 52, K + 80, 38, 22, 30, W_(w[1])) + k(K + 88, K + 104, 28, 52, 22, 76, W_(w[2]), 6) + bakul(K + 16, 34, 14, 27, RATTAN) + beruang(K + 16, 34, 22, .62),
            f"one small low {T_(w[0])} boucle children's armchair. One {T_(w[1])} cushion lies on it and a {T_(w[2])} wool throw hangs over one armrest. A round woven basket with a small teddy bear in it stands on the floor on the {{L}}. The armchair {JARAK}", 62)


def katil_lantai(K, w, h, y):
    return (k(K + 14, K + 160, 0, 12, 2, 96, Y_(y)) + katil_sisi(K + 17, K + 157, W_(w[0]), ((K + 78, K + 124), W_(w[1])), ((K + 22, K + 56, 28, W_(w[2])), (K + 50, K + 76, 23, W_("krim" if w[2] != "krim" else "oat"))), 28),
            f"a low {YT(y)} Montessori floor bed with a thick mattress and {T_(w[0])} bedding. One {T_(w[2])} and one light cushion lean against the wall and a soft {T_(w[1])} quilt lies over the bed. The bed has no headboard and {JARAK}", 50)


def meja_solek(K, w, h, y):
    a, t = atas_(h, 74, K, 36, 84, 26)
    return meja(K + 14, K + 104, Y_(y), 74, 44, 34) + a + bangku(K + 60, 76, W_(w[0]), 44, 21), f"a slim {YT(y)} dressing table with four straight legs and one small drawer. On the table: {t}. A round {T_(w[0])} boucle stool stands in front of it. There is no mirror. The table {JARAK}", 90


def meja_tulis(K, w, h, y):
    a, t = atas_(h, 74, K, 42, 82, 28)
    return meja(K + 8, K + 116, Y_(y), 74, 56) + a + bangku(K + 64, 88, Y_(y), 46, 18, Y_(y)), f"a simple {YT(y)} writing desk with four straight legs. On the desk: {t}. A simple round wooden stool stands in front of it. The desk {JARAK}", 88


def meja_kerusi(K, w, h, y):
    a, t = atas_(h, 74, K, 30, 84, 26)
    return meja(K + 8, K + 122, Y_(y), 74, 60) + a + kerusi(K + 62, 78, W_(w[0]), Y_(y), 78), f"a simple {YT(y)} desk with four straight legs. On the desk: {t}. One {T_(w[0])} upholstered desk chair is tucked in front of the desk, seen from behind. The desk {JARAK}", 88


def meja_laci(K, w, h, y):
    a, t = atas_(h, 74, K, 36, 90, 26)
    return meja(K + 6, K + 118, Y_(y), 74, 58) + almari(K + 82, K + 115, 70, Y_(y), 54, 1, 3, 2) + a + bakul(K + 44, 66, 14, 27, RATTAN), f"a solid {YT(y)} desk with a block of three plain drawers on the {{R}}. On the desk: {t}. A round woven basket stands on the floor under the desk. The desk {JARAK}", 88


def kerusi_rehat(K, w, h, y):
    kain = "worn tan leather" if y == "kulit" else f"{T_(w[0])} boucle"
    return (malas(K + 30, K + 112, 14, 92, TAN if y == "kulit" else W_(w[0]), 72) + bantal(K + 54, K + 88, 46, 25, 32, W_(w[1])) + k(K + 90, K + 116, 40, 63, 20, 94, W_(w[2]), 8),
            f"one low {kain} armchair. One {T_(w[1])} linen cushion lies on the armchair and a {T_(w[2])} wool throw hangs over one armrest. Nothing else stands beside the armchair, only the empty wooden floor. The armchair {JARAK}", 76)


def sofa_kecil(K, w, h, y):
    return (sofa(K + 14, K + 166, W_(w[0]), 70, ((K + 34, K + 68, 31, W_(w[1])), (K + 62, K + 92, 26, W_("krim" if w[1] != "krim" else "oat")))) + k(K + 10, K + 33, 38, 62, 22, 96, W_(w[2]), 8),
            f"a low {T_(w[0])} linen sofa. One {T_(w[1])} and one light cushion lean on the sofa and a chunky {T_(w[2])} wool throw falls in soft folds over the {{L}} arm of the sofa. The sofa {JARAK}", 74)


def sofa_kanan(K, w, h, y):
    return (sofa(K + 24, K + 136, W_(w[0]), 70, ((K + 88, K + 120, 30, W_(w[1])),)) + k(K + 46, K + 82, 34, 73, 4, 94, W_(w[2]), 6),
            f"a small low {T_(w[0])} two-seater sofa. One {T_(w[1])} cushion lies on the {{R}} side and a soft {T_(w[2])} wool throw is spread over the middle of the backrest and the seat. The sofa {JARAK}", 76)


def kabinet(K, w, h, y):
    a, t = atas_(h, 66, K, 36, 86, 26)
    return almari(K + 10, K + 142, 66, Y_(y), 44, 3, 1) + a, f"a low {YT(y)} sideboard. On top: {t}. All doors are plain without text. The sideboard {JARAK}", 84


def bangku_masuk(K, w, h, y):
    return (bangku_kayu(K + 14, K + 128, Y_(y)) + bantal(K + 24, K + 56, 44, 28, 9, W_(w[0])) + k(K + 84, K + 114, 26, 47, 8, 47, W_(w[1]), 6) + bakul(K + 66, 28, 15, 27, RATTAN),
            f"a simple {YT(y)} bench. One {T_(w[0])} linen cushion leans against the wall on the bench, a {T_(w[1])} wool throw is draped over the {{R}} side and a round woven basket stands on the floor under the bench. The bench {JARAK}", 72)


def meja_dua(K, w, h, y):
    a, t = atas_(h, 70, K, 50, 78, 44)
    return meja(K + 16, K + 116, Y_(y), 70, 74) + a + kerusi(K + 38, 98, W_(w[0]), Y_(y), 74) + kerusi(K + 96, 98, W_(w[0]), Y_(y), 74), \
        f"a small {YT(y)} meeting table with four straight legs. On the table: {t}. Two identical {T_(w[0])} upholstered chairs without armrests stand side by side in front of the table, seen from behind. The table {JARAK}", 82


def rak_pejabat(K, w, h, y):
    a, t = atas_(h, 72, K, 36, 86, 20)
    return rak_buka(K + 12, K + 130, 72, Y_(y), 3, 2) + a, f"a low open {YT(y)} shelf with six plain woven baskets in it. On top of the shelf: {t}. The shelf {JARAK}", 88


def karung(K, w, h, y):
    return (permaidani(K + 6, K + 150, 8, 104, W_("oat")) + k(K + 24, K + 86, 1.5, 40, 14, 78, W_(w[0]), 17) + k(K + 28, K + 80, 30, 62, 12, 36, W_(w[0]), 17) + pouf(K + 112, 40, 17, 26, W_(w[1])) + bakul(K + 12, 22, 11, 22, RATTAN),
            f"a calm corner on the floor: one big soft {T_(w[0])} linen bean bag chair, one round knitted {T_(w[1])} pouf on the {{R}}, a small round woven basket in the corner and a natural wool rug. The bean bag {JARAK}", 62)


def sudut_kelas(K, w, h, y):
    a, t = atas_(h, 52, K, 32, 92, 18)
    return rak_buka(K + 12, K + 130, 52, Y_(y), 4) + a + k(K + 26, K + 70, 0, 12, 52, 94, W_(w[0]), 7) + k(K + 76, K + 120, 0, 12, 56, 98, W_(w[1]), 7), \
        f"a classroom reading corner with a low open {YT(y)} shelf with four woven baskets in it. On top of the shelf: {t}. One {T_(w[0])} and one {T_(w[1])} round floor cushion lie on the wooden floor in front of the shelf. The shelf {JARAK}", 70


def meja_kelas(K, w, h, y):
    a, t = atas_(h, 58, K, 48, 80, 44)
    return meja_bulat(K + 66, 46, 44, 58, Y_(y)) + a + bangku(K + 32, 88, Y_(y), 33, 15, Y_(y)) + bangku(K + 92, 96, Y_(y), 33, 15, Y_(y)), \
        f"a small round {YT(y)} classroom table with exactly four straight legs, one leg under each corner, and two low wooden stools. On the table: {t}. The table {JARAK}", 76


def pouf_dua(K, w, h, y):
    return (permaidani(K + 4, K + 150, 6, 108, W_("oat")) + pouf(K + 40, 36, 23, 34, W_(w[0])) + pouf(K + 98, 32, 22, 32, W_(w[1])) + k(K + 58, K + 84, 1.5, 16, 70, 92, OAKG, 1) + lilin(K + 71, 81, 16),
            f"a quiet talking corner: two round knitted poufs, one {T_(w[0])} on the {{L}} and one {T_(w[1])} on the {{R}}, on one large rectangular natural wool rug that lies under both poufs, with a small low wooden tray and one lit candle in a cream holder on the floor between them. The poufs {JARAK.replace('stays', 'stay')}", 38)


def lantai_dewasa(K, w, h, y):
    return (permaidani(K + 4, K + 150, 8, 100, W_("oat")) + k(K + 22, K + 74, 1.5, 15, 16, 64, W_(w[0]), 8) + k(K + 26, K + 56, 13, 18, 18, 66, W_(w[1]), 5) + pouf(K + 104, 34, 20, 27, W_(w[2])),
            f"a quiet corner on the floor: one large thick {T_(w[0])} linen floor cushion with a folded {T_(w[1])} wool throw on it, one round knitted {T_(w[2])} pouf on the {{R}} and a soft natural wool rug", 30)


BILIK = {"A": ("Bilik anak", "a cosy child's bedroom corner"), "M": ("Bilik anak", "a calm children's playroom corner"), "B": ("Bilik tidur", "a young woman's cosy bedroom corner"), "D": ("Dorm", "a cosy first apartment studio corner"),
         "P": ("Pejabat", "a quiet home office corner"), "O": ("Pejabat", "a calm small office corner"), "K": ("Bilik kaunselor", "a calm counselling room corner"), "L": ("Kelas", "a warm primary school classroom corner")}

# bilik | susun atur | dinding | tingkap (L / R) | kain | hiasan | kayu | bingkai + saiz
JADUAL = """
A katil_budak webster R oat,kuning,krim - oak C24
M rak_mainan gading L - beruang,pelangi muda C24
A daybed birudebu R krim,karat,kuning - - H24
M meja_budak gading L - pensel,balok oak C24
A sudut_lantai terakota R krim,kuning,lumut - - C24
M bangku_simpan zaitunpudar L oat,kuning,karat - muda G24
A laci terakota R - beruang,tulip krim C24
M peti zaitunpudar L kuning - oak C24
A kerusi_budak oker R krim,karat,lumut - - G24
A katil_lantai gading L oat,lumut,karat - muda C24
A katil_budak mocha L krim,ros,oat - krim C24
M rak_mainan hutan R - pelangi,sukulen oak G24
M meja_budak birudebu R - balok,pensel muda C24
A sudut_lantai zaitun L oat,karat,karamel - - H24
A laci aprikot L - beruang,daisi hijau C18
M bangku_simpan terakota R krim,lumut,oat - oak C24
A kerusi_budak webster L oat,kuning,karat - - C24
M peti gading R karat - hijau H24
A katil_lantai birudebu R krim,kuning,tera - oak C24
M rak_mainan oker R - balok,beruang krim C18
A katil_budak gading R krim,karat,kuning - walnut G24
A laci gading R - beruang,lampu muda C18
A sudut_lantai rostua R oat,ros,krim - - C24
M rak_mainan terakota L - beruang,kering oak H18
A daybed aprikot L oat,lumut,karat - - C24
B daybed rostua R krim,ros,karat - - C24
B meja_solek gading L ros tulip,bekas krim C24
D meja_kerusi aprikot R krim tulip,nota muda C18
B kerusi_rehat malva L krim,ros,oat - boucle G24
D sofa_kecil terakota R krim,ros,oat - - C24
B lantai_dewasa rostua L krim,karat,ros - - C24
B laci zaitunpudar R - daisi,lilin krim C24
D bangku_masuk aprikot L ros,krim - oak C24
D meja_tulis webster R - tulip,cawan oak H18
B daybed malva L oat,krim,ros - - H24
B meja_solek terakota R krim daisi,lilin walnut G18
D sofa_kanan rostua L oat,krim,ros - - C24
B kerusi_rehat aprikot R ros,krim,oat - boucle C24
D rak_pejabat gading R - tulip,lampu muda C18
B daybed zaitun R krim,ros,tera - - C24
D karung rostua R krim,ros - - C24
B laci malva L - tulip,bekas muda C18
D meja_kerusi rostua L ros nota,lilin krim G24
D sofa_kecil hutan L ros,krim,oat - - C24
B lantai_dewasa aprikot R oat,ros,karamel - - G24
B meja_solek webster L krim tulip,lilin oak C16
D bangku_masuk terakota R oat,ros - walnut H24
B daybed gading L ros,oat,karat - - C24
D kabinet mocha R - tulip,lilin oak C24
B kerusi_rehat webster L krim,ros,karat - boucle C24
P meja_tulis hutan R - nota,cawan walnut C24
O kabinet webster L - euka,cawanbatu walnut C24
P meja_kerusi gading R karamel euka,nota oak H24
P meja_laci terakota L - lampu,nota walnut C24
O kerusi_rehat zaitun R krim,oat,karat - kulit C24
O meja_dua madu L linen euka,cawan oak G24
P rak_pejabat mocha R - pakis,cawan oak C18
O sofa_kecil hutan R linen,karat,karamel - - G24
P meja_tulis oker L - pensel,nota oak H18
P meja_kerusi webster L krim lampu,cawan walnut C24
O kabinet terakota R - sukulen,oren oak H24
P meja_laci zaitun R - euka,nota oak C18
O kerusi_rehat mocha L lumut,krim,karamel - boucle C24
O meja_dua webster R karamel lemon,cawan walnut C18
P rak_pejabat hutan L - kering,cawanbatu walnut G24
P meja_kerusi terakota R oat nota,cawanbatu walnut C18
O sofa_kanan gading L lumut,karat,krim - - C24
P meja_tulis mocha L - euka,cawan oak C24
P meja_laci birudebu L - pakis,nota walnut H24
O bangku_masuk hutan R karat,krim - oak C24
O kabinet madu L - lampu,kering walnut G18
P meja_kerusi zaitunpudar R linen sukulen,nota muda C16
O kerusi_rehat terakota R krim,krim,lumut - kulit H24
P meja_tulis gading R - oren,cawan walnut G24
O meja_dua lumut L oat nota,sukulen oak C24
K kerusi_rehat zaitunpudar L oat,krim,karamel - boucle C24
K sofa_kecil webster R linen,krim,lumut - - C24
L sudut_kelas gading L lumut,karat euka,pensel oak C24
K kabinet lumut R - tisu,euka oak G24
L karung terakota L krim,lumut - - C24
K pouf_dua hutan R karamel,krim - - C24
L meja_kelas webster L - pensel,epal oak H24
K daybed birudebu L oat,karamel,krim - - C24
K kerusi_rehat aprikot L lumut,krim,oat - boucle G24
L sudut_kelas zaitun R krim,karamel pakis,balok muda C24
K sofa_kanan mocha R oat,karat,lumut - - C24
L rak_pejabat oker L - pensel,pakis oak C24
K bangku_masuk webster R krim,karamel - oak H24
K kabinet gading L - tisu,lilin walnut C18
L meja_tulis terakota L - epal,pensel oak C24
K lantai_dewasa zaitunpudar R krim,lumut,karamel - - C24
K kerusi_rehat hutan R oat,krim,karat - boucle C24
L karung birudebu R oat,kuning - - H24
K sofa_kecil terakota L oat,krim,lumut - - G24
L meja_budak aprikot R - pensel,sukulen muda C18
K pouf_dua gading L lumut,oat - - C24
L sudut_kelas zaitunpudar L kuning,krim sukulen,pensel oak G18
K kabinet rostua R - daisi,tisu oak C24
K meja_dua zaitun L oat tisu,cawan walnut C24
L laci oker R - epal,euka hijau H18
""".strip().split("\n")


def cermin(o):
    if o[0] == "k":
        x0, x1, *r = o[1]
        return ("k", (-x1, -x0, *r), *o[2:])
    if o[0] == "b":
        (x, *r), t, *s = o[1:]
        return ("b", (-x, *r), [(-a, c) for a, c in reversed(t)], *s)
    (x, *r), *s = o[1:]
    return ("d", (-x, *r), *s)


def _satu(i, baris, naik=0):
    bl, sa, dd, sisi, kain, hias, kayu, bk = baris.split()
    s, kiri = int(bk[1:]), sisi == "L"
    lebar = math.sqrt(jauh.CM[SAIZ[s]][0] * jauh.CM[SAIZ[s]][1] / LUAS[s] / 1.5)  # cm dinding yang nampak
    benda, ayat, t = globals()[sa](-.35 * lebar, kain.split(","), hias.split(","), kayu)
    bawah = max(58., t + 14. + (i * 7 % 5)) + naik
    if not kiri:
        benda = [cermin(o) for o in benda]
    ayat = ayat.replace("{L}", "left" if kiri else "right").replace("{R}", "right" if kiri else "left")
    kump, tempat = BILIK[bl]
    ke, yaw = (1, 17 + i % 3) if kiri else (-1, -17 - i % 3)
    isi = f"{{F}} hangs flat on a {{D}} wall in {tempat}, above {ayat}. {SISI} {LANTAI_T[i % 3]}"
    pil = {"luas": LUAS[s] + (i * 3 % 4 - 1.5) * .003, "py": .35, "lantai": LANTAI, "tingkap": (10, 150, 84 if bawah > 75 else 60, 250 if bawah > 75 else 226), "mata": min(130., 104 + (bawah - 62) * .63), "tepi": .25 if kiri else .75, "px": .60 if kiri else .40}
    x = jauh._bilik(f"F{i:03d}", kump, SAIZ[s], KERANGKA[bk[0]], dd, yaw, bawah, "jeriji", ke, benda, isi, pil)
    p = x["p"].replace(jauh.SINAR["jeriji", ke], CAHAYA[ke])
    for v in ("35mm", "50mm"):
        p = p.replace(jauh.GAYA.replace("{L}", v), GAYA)
    p = p.replace("stays small in the picture, exactly", "keeps its size in the picture, exactly")
    assert GAYA in p and CAHAYA[ke] in p and "{" not in p
    x.update(p=p, tona=TONA, kaca=KACA, susun=sa, label=LABEL[dd], sasaran=(i - 1) // 25 + 1)
    return _satu(i, baris, naik + 3) if semak(x) and naik < 21 else x


def semak(x):
    """perabot yang menutup atau hampir menyentuh bingkai (px lakaran 960)"""
    kam = jauh.Kamera(x["saiz"], x["luas"], x["bawah"], x["yaw"], x["px"], x["py"], x["mata"])
    q, o = kam(kam.kertas), []
    x0, x1, y1 = q[:, 0].min() - 26, q[:, 0].max() + 26, q[:, 1].max() + 22
    for e in x["benda"]:
        t = [p for m, _ in jauh.muka(kam, e[1]) for p in kam.poli(m)] if e[0] == "k" else [kam([e[1][0], e[1][1] + dy, e[1][2]] + kam.r * dx) for dx, dy in (e[2] if e[0] == "b" else ((-e[2][0], e[2][1]), (e[2][0], e[2][1])))]
        if min(v[1] for v in t) < y1 and max(v[0] for v in t) > x0 and min(v[0] for v in t) < x1:
            o.append((e[0], [round(float(v)) if not isinstance(v, (list, tuple)) else v for v in e[1]], round(float(y1 - min(v[1] for v in t)))))
    return o


S = {f"F{i:03d}": _satu(i, r) for i, r in enumerate(JADUAL, 1)}
assert len(S) == 100 and len(set(JADUAL)) == 100


def arahan(no):
    return S[no]["p"]


def jana(p, emb, no, benih):
    return jauh.jana(p, emb, jauh.lakaran(S[no], benih), benih, 3, 4, 480)


def _kecil(n):
    return jauh.lakaran(S[n], 1, 1)[0].resize((150, 225))


if __name__ == "__main__":
    import sys
    from concurrent.futures import ProcessPoolExecutor
    from PIL import Image, ImageDraw
    N = sys.argv[2:] or list(S)
    for n in N:
        if semak(S[n]):
            print(n, S[n]["susun"], S[n]["saiz"], semak(S[n])[:3])
    c = 13
    T = Image.new("RGB", (c * 154, -(-len(N) // c) * 240), "white")
    with ProcessPoolExecutor(4) as e:
        for i, im in enumerate(e.map(_kecil, N)):
            T.paste(im, (i % c * 154, i // c * 240 + 10))
            ImageDraw.Draw(T).text((i % c * 154 + 2, i // c * 240 - 1), N[i], fill="black")
    T.save(sys.argv[1], quality=88)
