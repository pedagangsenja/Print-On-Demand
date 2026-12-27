"""Varian 14 gaya pilihan pemilik (24 Dis 2026): 30 bilik setiap gaya, semuanya kombinasi berbeza.

bina() -> {"G<no gaya 2 digit><varian 2 digit>": baris seperti gaya.bina()}, cth. G0301 = gaya no 3 varian 1.
"""
import itertools
import random

import arahan
from gaya import GAYA, JAM, KANAN, KIRI, LAWAN, LURUS, PEPENJURU_JAM, PEPENJURU_LAWAN, SAIZ_GAMBAR, TEPI_KIRI, TINGKAP

RENDAH_KIRI, RENDAH_KANAN = (arahan.SUDUT[4][1].format(S=s) for s in ("left", "right"))
TEPI_KANAN = TEPI_KIRI.replace("from the left side", "from the right side")
# sudut: (kod, ayat, sisi benda, pusing)
SENGET = [("kiri", KIRI, "right", None), ("kanan", KANAN, "left", None), ("rendah", RENDAH_KIRI, "right", None), ("rendah", RENDAH_KANAN, "left", None), ("lurus", LURUS, "right", None)]
TEPI = [("kiri", TEPI_KIRI, "right", (-33, -5, 0)), ("kanan", TEPI_KANAN, "left", (33, -5, 0)), ("kiri", KIRI, "right", None), ("kanan", KANAN, "left", None)]
RATA = [("rata-putar", JAM, "", None), ("rata-putar", LAWAN, "", None), ("rata-putar", PEPENJURU_JAM, "", (0, 0, 17)), ("rata-putar", PEPENJURU_LAWAN, "", (0, 0, -17))]
TEGAK = [("lurus", LURUS, "right", None), ("lurus", LURUS, "left", None)]
LAMPU = [("kanan", KANAN, "left", None), ("rendah", RENDAH_KANAN, "left", None), ("lurus", LURUS, "left", None)]
KRIM, PUTIH, PINK = ("warm cream", (244, 232, 212)), ("warm white", (246, 240, 230)), ("soft blush pink", (238, 200, 194))
PEACH, APRIKOT, SAGE, KUNING = ("soft peach", (246, 212, 188)), ("warm apricot", (244, 208, 172)), ("very pale sage green", (214, 220, 198)), ("pale butter yellow", (248, 234, 194))
OAK, BATU, MEJA, MARMAR = ("light oak floor", (214, 184, 144)), ("pale limestone floor", (230, 220, 202)), ("smooth white table", (246, 240, 232)), ("long white marble counter", (242, 238, 232))
KOSONG = "The rest of the scene is empty."
TEPI_B = " at the far {sisi} edge of the picture, with a wide empty gap between {itu} and the frame."


def _b(teks, itu="it"):
    return teks + TEPI_B.replace("{itu}", itu)


# no: nama, tempat, corak lakaran, sudut, ayat {F} {d} {l} {b}, dinding, lantai, benda, cahaya, bingkai asal
V = {
    3: ("Kaca berwarna", "kaca", "kaca", SENGET, "{F} stands on a {l} and leans back on a smooth {d} plaster wall. {b}", [KRIM, PUTIH, PINK, PEACH], [BATU, OAK, MEJA],
        [KOSONG, _b("A slim cream ceramic vase with dried grasses stands"), _b("A small white vase with one pink peony stands"), _b("Two closed pastel books lie flat", "them")],
        ["Sunlight through a stained glass window throws soft patches of %s light over the wall." % c for c in ("pink, peach, aqua and yellow", "rose, lilac, mint and honey", "coral, amber and blush")]),
    4: ("Dinding pastel, bayang tingkap", "tingkap-pastel", "tingkap", SENGET, "{F} stands on a {l} and leans back on a {d} wall. {b}", [PINK, PEACH, KRIM, SAGE, KUNING], [MEJA, MEJA, OAK],
        [KOSONG, _b("A small glass vase with three white tulips stands"), _b("A small stack of two pastel books lies", "them"), _b("A round cream ceramic vase with one eucalyptus stem stands")], [TINGKAP]),
    5: ("Pelangi prisma", "pelangi", "pelangi", SENGET, "{F} stands on a smooth low white plinth and leans back on a clean {d} wall. Small soft rainbow light spots from a crystal that hangs outside the picture are scattered over the wall. {b}", [PUTIH, KRIM, PINK, PEACH], [MEJA],
        [_b("A clear glass vase with %s stands" % x) for x in ("one white sweet pea stem", "two white tulips", "one pale pink ranunculus", "small white daisies")], ["Bright morning sun with small rainbow prism reflections on the wall."]),
    6: ("Lampu rotan", "lampurotan", "jejari", LAMPU, "{F} stands on a light wood sideboard and leans back on a {d} wall. {b}", [PUTIH, KRIM, PINK, PEACH, SAGE], [("", (214, 184, 144))],
        [_b("A %s woven rattan table lamp glows" % x) for x in ("round", "tall cone shaped", "small dome shaped", "wide bell shaped")], ["The rattan lamp throws radiating lines of warm light and shadow over the wall."]),
    9: ("Bayang renda", "renda", "renda", TEGAK, "{F} stands perfectly upright and level on a {l} and leans back on a {d} wall. {b}", [PINK, PEACH, KRIM, SAGE], [MEJA, ("light oak shelf", (214, 184, 144)), MARMAR],
        [KOSONG, _b("A small glass vase with one pink rose stands"), _b("One small cream candle in a glass stands"), _b("A tiny white vase with baby's breath stands")],
        ["Sunlight through lace throws a delicate %s lace shadow pattern over the whole wall." % x for x in ("floral", "leafy", "daisy")]),
    13: ("Bidai matahari", "bidai", "bidai", TEPI, "{F} stands on a {l} and leans back on a {d} wall. {b}", [APRIKOT, PINK, KRIM, PEACH, SAGE], [OAK, BATU, ("smooth cream floor", (240, 230, 214))],
        [KOSONG, _b("A small green olive tree in a cream pot stands"), _b("A tall cream vase with pampas grass stands")], ["Thin diagonal stripes of golden sunlight from window blinds fall across the wall."]),
    17: ("Sutera dan mutiara", "sutera", None, RATA, "Top-down flat lay photograph. {F} lies flat on smooth {d} satin silk fabric with soft flowing folds. {b}",
         [("champagne", (238, 218, 194)), ("blush pink", (240, 206, 200)), ("ivory", (246, 238, 224)), ("pale peach", (246, 216, 196))], [None],
         ["%s lies at the far lower left corner of the picture and %s lies at the far upper right corner, both well away from the frame." % x for x in (("A strand of small pearls", "one open blush pink rose"), ("A strand of small pearls", "one white peony"), ("A loose cream satin ribbon", "one pale pink ranunculus"), ("A pearl hair clip", "a small bunch of white baby's breath"))],
         ["Soft warm window light glides across the silk."]),
    21: ("Teres bunga", "teres", None, SENGET, "{F} stands on a sunlit {l} and leans back on a {d} Mediterranean wall. {b}", [("whitewashed", (246, 240, 228)), ("cream plaster", (244, 232, 210)), ("pale peach plaster", (246, 214, 190))], [("whitewashed stone step", (238, 228, 212)), ("pale terracotta ledge", (228, 190, 160)), ("pale stone bench", (232, 222, 204))],
         ["%s hang down only in the far upper {sisi} corner of the picture and a few fallen petals lie on the ground, away from the frame." % x for x in ("Bright pink bougainvillea flowers", "Pale pink climbing roses", "White jasmine flowers", "Soft purple wisteria flowers", "Coral bougainvillea flowers")],
         ["Warm golden Mediterranean sun with soft leaf shadows on the wall."]),
    22: ("Susunan buku pastel", "buku", None, SENGET, "{F} stands on top of a neat low stack of large closed plain books in %s, on a white table, leaning back on a {d} wall. {b}", [KRIM, PINK, PEACH, SAGE], [("", (246, 240, 232))],
         [_b("A small bud vase with one %s stands" % x) for x in ("pink ranunculus", "white tulip", "peach peony", "yellow daffodil")], ["Warm window light with a soft window shadow falls on the wall."]),
    23: ("Intai celah bunga", "intai", None, TEGAK[:1], "{F} stands on a {l} and leans back on a {d} wall. {b}", [SAGE, KRIM, PINK, PEACH], [("pale wood floor", (214, 186, 148)), ("cream floor", (240, 230, 214))],
         ["Large %s are strongly out of focus in the near foreground, only along the far left and far right picture edges, leaving the whole frame clear." % x for x in ("pink cosmos flowers", "white daisies", "peach poppies", "pale pink tulips", "lilac sweet pea flowers")], ["Golden backlight glows through the blurred petals."]),
    24: ("Jubin Mediterranean", "lemon", None, RATA, "Top-down flat lay photograph. {F} lies flat on hand-painted {d} Mediterranean floor tiles. {b}", [("white and pale blue", (232, 236, 238)), ("cream and soft terracotta", (242, 224, 204)), ("white and pale olive green", (234, 236, 220)), ("cream and pale yellow", (248, 238, 210))], [None],
         ["%s lie at the far upper left corner of the picture and a folded cream linen napkin lies at the far lower right corner, both well away from the frame." % x for x in ("Two fresh lemons with green leaves", "Two fresh oranges with green leaves", "Three ripe peaches", "A small olive branch and one lemon")], ["Bright warm summer sunlight with soft leaf shadows falls across the tiles."]),
    26: ("Kedai bunga Paris", "kedaibunga", None, SENGET, "{F} stands on a pale stone pavement and leans back on the plain {d} painted wall of a small Paris flower shop with no signs. {b}", [KRIM, PINK, SAGE, PEACH], [("", (222, 210, 194))],
         ["Metal buckets of %s stand at the far left and far right edges of the picture, nothing stands in front of the frame." % x for x in ("pastel roses, peonies and tulips", "white and blush hydrangeas", "pale pink tulips", "peach ranunculus and white daisies")], ["Soft golden morning street light."]),
    27: ("Bola disko, cahaya tingkap", "tingkap-disko", "tingkap", SENGET, "{F} stands on a {l} and leans back on a {d} wall. {b}", [PINK, PEACH, KRIM, APRIKOT], [("pale cream floor", (232, 214, 196)), OAK, MEJA],
         [_b("One small silver mirror disco ball rests on the floor"), _b("One small rose gold mirror disco ball rests on the floor"), _b("Two very small silver mirror disco balls rest on the floor", "them")], [TINGKAP]),
    30: ("Kafe pagi", "kafe", None, SENGET, "{F} stands with its whole bottom edge resting on a {l} that fills the entire bottom of the picture from left to right, and leans back on a {d} plaster wall. {b}", [KRIM, PINK, SAGE, PEACH], [MARMAR, ("long light oak counter", (214, 184, 144))],
         [_b(x + " sits") for x in ("One golden croissant on a small white plate", "A small cup of latte on a white saucer", "A small plate with three pastel macarons", "A small slice of strawberry cake on a white plate")], ["Soft morning sun streams in from the side on the wall."]),
}
ASAL = {3: "kayu cerah", 4: "kayu cerah", 5: "hitam", 6: "kayu cerah", 9: "kayu cerah", 13: "hitam", 17: "hitam", 21: "kayu cerah", 22: "hitam", 23: "kayu cerah", 24: "kayu cerah", 26: "kayu cerah", 27: "hitam", 30: "hitam"}
BUKU = ["blush pink, cream and pale sage", "cream, peach and white", "lilac, cream and blush pink", "pale blue, cream and white"]


def bina(setiap=30):
    semua, saiz = {}, list(arahan.SAIZ)
    for no, (nama, tempat, corak, sudut, ayat, dinding, lantai, benda, cahaya) in V.items():
        r = random.Random(no)
        gab = list(itertools.product(dinding, lantai, benda, cahaya))
        r.shuffle(gab)
        # bingkai asal gaya dahulu, kemudian campuran (kayu cerah 50%, hitam 35%, kayu gelap 15%)
        b = [ASAL[no]] * 6 + ["kayu cerah"] * 12 + ["hitam"] * 8 + ["kayu gelap"] * 4
        r.shuffle(b)
        for v in range(setiap):
            d, l, isi, c = gab[v % len(gab)]
            (kod, sk, sisi, pusing), s = sudut[(v + v // len(sudut)) % len(sudut)], saiz[(v + v // 5) % 5]
            t = ayat % BUKU[v % 4] if "%s" in ayat else ayat
            t = t.format(F=arahan.BINGKAI[b[v]], d=d[0], l=l[0] if l else "", b=isi.format(sisi=sisi))
            p = " ".join([t, sk, c, arahan.KERTAS, f"Tall portrait frame in {arahan.SAIZ[s][1]} proportions, very thin slim frame profile.", SAIZ_GAMBAR, GAYA])
            semua[f"G{no:02d}{v + 1:02d}"] = dict(nama=nama, tempat=tempat, bingkai=b[v], saiz=s, sudut=kod, cahaya=c, p=p, cy=None, pusing=pusing, corak=corak,
                                                   warna=(d[1], l[1] if l else d[1], None if l is None else .80 if no == 22 else .84))
    return semua
