"""Variasi 16 gaya segar pilihan pemilik (24 Dis 2026, 7:09 PM): 20 bilik setiap gaya, warna, benda, cahaya dan sudut berbeza.

bina() -> {"G<40..55><varian 2 digit>": baris seperti segar.bina()}, cth. G4001 = gaya segar no 1 varian 1.
Pengajaran: gaya 1 jangan sebut bunga (FLUX melukis bunga sebenar terapung di atas bayang); benda kecil hanya untuk saiz kecil; benda di tepi gambar dan terpotong oleh tepi; pandangan atas = benda di dua
penjuru yang lapang (bingkai ikut jam: kiri atas + kanan bawah; lawan jam: kanan atas + kiri bawah).
"""
import itertools
import random

import arahan
from gaya import GAYA, H, JAM, K, KANAN, KIRI, LAWAN, LURUS, PEPENJURU_JAM, PEPENJURU_LAWAN, RENDAH, SAIZ_GAMBAR, W

REN, REN2 = RENDAH.format(S="left"), RENDAH.format(S="right")
# sudut: (kod, ayat, tepi benda)
SENGET = [("kiri", KIRI, "right"), ("kanan", KANAN, "left"), ("rendah", REN, "right"), ("lurus", LURUS, "left"), ("rendah", REN2, "left"), ("lurus", LURUS, "right")]
LANDAI = [("lurus", LURUS, "left"), ("rendah", REN, "right"), ("lurus", LURUS, "right"), ("rendah", REN2, "left")]
TEGAK = [("lurus", LURUS, "left"), ("lurus", LURUS, "right")]
RATA = [("rata-putar", LAWAN, ("upper right", "lower left")), ("rata-putar", JAM, ("upper left", "lower right")),
        ("rata-putar", PEPENJURU_LAWAN, ("upper right", "lower left")), ("rata-putar", PEPENJURU_JAM, ("upper left", "lower right"))]
KECIL, SEDERHANA, LANTAI, BESAR = ("8x10", "11x14"), ("8x10", "11x14", "16x20"), ("16x20", "18x24", "24x36"), ("18x24", "24x36")
KRIM, PUTIH, PINK, PEACH = ("warm cream", (244, 232, 212)), ("warm white", (246, 240, 230)), ("soft blush pink", (240, 210, 202)), ("soft peach", (246, 214, 192))
SAGE, KUNING, BIRU, LILAC = ("very pale sage green", (216, 222, 202)), ("pale butter yellow", (248, 236, 200)), ("pale powder blue", (208, 220, 226)), ("soft pale lilac", (226, 214, 226))
OAK, HERING, BATU, RATAK = ("pale oak floor", (214, 184, 144)), ("light herringbone wood floor", (208, 176, 136)), ("pale limestone floor", (230, 220, 202)), ("smooth cream terrazzo floor", (240, 230, 216))
MATAHARI = ["Low warm golden morning sunlight falls diagonally across the wall and over the frame, and the frame casts a long soft shadow on the wall.",
            "Warm late afternoon sun falls softly across the wall and over the frame, romantic and glowing."]
CAHAYA_RATA = ["Soft golden window light falls diagonally across the scene.", "Warm sunlight with a soft window shadow falls across the scene.", "Low golden morning light stretches softly across the scene."]
KOSONG = "The rest of the scene is empty."
JAUH = "partly cut off by the picture edge, with a wide empty gap between {itu} and the frame."


def _b(teks, itu="it"):
    return f"{teks} at the far {{sisi}} edge of the picture, " + JAUH.format(itu=itu)


def _k(bekas, bunga):
    """bekas bunga kecil: pusingan 10 bunga besar menyentuh sisi bingkai pada separuh gambar piano dan desa"""
    return f"One small slim {bekas} with a short small bunch of {bunga} stands half outside the picture at the far {{sisi}} edge. The flowers are lower than the middle of the frame and far from it, with a wide strip of empty wall between the flowers and the frame."


def _r(satu, dua):
    """dua benda di penjuru pandangan atas"""
    return f"{satu} partly cut off by the far {{a}} corner of the picture and {dua} at the far {{b}} corner, both well away from the frame."


# no gaya segar: (kod, nama, tempat, corak, saiz, sudut, ayat, dinding / kain, lantai / meja, benda, cahaya, cy, berat bingkai kayu cerah : hitam : kayu gelap)
V = {
    1: ("40", "Bayang dahan bunga", "bayang-dahan", "dahan", LANTAI, SENGET, "{F} stands on a {l} and leans back on a completely bare {d} plaster wall. The room is empty. Only soft blurred shadows are visible on the wall.",
        [PINK, PEACH, KRIM, LILAC, SAGE], [OAK, BATU, HERING], [""],
        ["Golden sunlight throws one large soft blurred dark shadow of a %s, which stands outside the picture, diagonally across the wall and lightly over the frame." % x for x in ("tree branch with small round leaves", "slender olive tree branch", "tree branch with wide leaves", "thin eucalyptus branch")], None, (11, 6, 3)),
    6: ("41", "Langsir ditiup angin", "langsir-angin", "jendela", LANTAI, SENGET, "{F} stands on a {l} and leans back on a {d} wall. {b}",
        [PUTIH, KRIM, PINK, PEACH], [OAK, HERING, BATU], [_b("A long sheer %s curtain billows gently in the breeze" % x) for x in ("white", "cream linen", "pale blush")],
        ["Bright morning sun glows through the moving sheer curtain and makes soft wavy folds of light and shadow on the wall.", "Golden sun glows through the sheer curtain and a soft window shadow falls over the wall."], None, (11, 6, 3)),
    8: ("42", "Dusty rose, cahaya keemasan", "dusty-rose", "jendela", LANTAI, SENGET, "{F} stands on a {l} and leans back on a {d} plaster wall in a bright airy sunlit room. The room is otherwise empty.",
        [("soft light dusty rose", (226, 182, 174)), ("light rose pink", (236, 190, 186)), ("warm pale terracotta pink", (232, 188, 168)), ("soft light mauve rose", (222, 188, 190)), ("pale coral pink", (240, 194, 180))],
        [("warm honey oak floor", (206, 166, 126)), HERING, RATAK], [""],
        ["One bright golden beam of late sun crosses the wall and lights the frame, romantic and glowing.", "Bright golden window light with thin crossed bars falls diagonally across the wall and the frame."], None, (9, 4, 7)),
    10: ("43", "Kertas dinding bunga halus", "kertas-dinding", "jendela", SEDERHANA, SENGET, "{F} stands on a {l} and leans back on a wall with {d}. {b}",
         [("vintage cream wallpaper printed with tiny faded pink roses", (244, 228, 212)), ("pale sage wallpaper printed with tiny white daisies", (222, 226, 208)), ("pale blue wallpaper printed with small cream blossoms", (214, 224, 228)),
          ("soft blush wallpaper printed with tiny ivory flowers", (242, 216, 208)), ("ivory wallpaper printed with delicate green leaves and tiny peach buds", (244, 236, 218))],
         [("cream painted cottage dresser", (246, 240, 228)), ("light oak sideboard", (214, 184, 144)), ("white painted wooden shelf", (248, 244, 238))],
         [KOSONG, _b("A small white jug of garden roses stands"), _b("A small cream vase with three pale tulips stands"), _b("A small glass vase with white baby's breath stands")], MATAHARI, None, (12, 5, 3)),
    16: ("44", "Atas piano putih", "piano-putih", "jendela", SEDERHANA, SENGET, "{F} stands on the closed top of a glossy {l} upright piano and leans back on a {d} wall. {b}",
         [KRIM, PUTIH, PINK, PEACH, SAGE], [("white", (250, 248, 244)), ("cream", (244, 236, 220))],
         [_k("clear glass vase", x) for x in ("pale pink peonies", "white tulips", "blush garden roses", "white hydrangeas", "lilac sweet peas")], MATAHARI, None, (12, 5, 3)),
    17: ("45", "Sudut membaca, kerusi baldu", "kerusi-baldu", "jendela", BESAR, SENGET, "{F} stands on a {l} and leans back on a {d} wall. {b}",
         [KRIM, PUTIH, PINK, PEACH], [OAK, HERING, ("soft cream carpet", (238, 228, 210))],
         [_b("The side of a curved %s is visible" % x, "the chair") for x in ("dusty pink velvet armchair with a cream knitted throw", "pale sage velvet armchair with a cream throw", "cream boucle armchair with a blush cushion", "soft caramel velvet armchair with an ivory throw", "powder blue velvet armchair with a cream knitted throw")],
         MATAHARI, None, (9, 8, 3)),
    18: ("46", "Desa Perancis, bunga dalam jag", "desa-perancis", None, SEDERHANA, SENGET, "{F} stands on a {l} and leans back on a {d} panelled wall. {b}",
         [BIRU, SAGE, PUTIH, LILAC, KRIM], [("rustic limewashed wood sideboard", (228, 212, 190)), ("weathered cream wooden bench", (238, 226, 206))],
         [_k("cream enamel jug", x) for x in ("soft blue hydrangeas", "white hydrangeas", "fresh lavender", "pale pink garden roses", "white and lilac sweet peas")], MATAHARI, None, (12, 5, 3)),
    22: ("47", "Basikal bakul bunga", "basikal", None, BESAR, LANDAI, "{F} stands on a pale stone pavement and leans back on a plain sunlit {d} street wall. {b}",
         [PEACH, PINK, KRIM, KUNING, SAGE], [("", (224, 212, 196))],
         ["Only the front edge of the wheel and half of the wicker basket of a %s vintage bicycle, filled with %s, enter the picture at the far {sisi} edge; the rest of the bicycle is cut off, and the wheel stays well away from the frame with empty pavement between them." % x for x in (("cream", "pink and white flowers"), ("pale mint", "white daisies and roses"), ("soft pink", "peach and cream roses"), ("powder blue", "pink tulips"), ("cream", "lavender and white flowers"))], MATAHARI, None, (9, 8, 3)),
    23: ("48", "Pintu pastel di jalan bunga", "pintu-pastel", None, BESAR, TEGAK, "{F} stands on a wide clean stone doorstep and leans back on a {d} panelled front door of a white townhouse. {b} No signs and no house number.",
         [("pastel pink", (240, 200, 196)), ("pale powder blue", (200, 216, 226)), ("soft sage green", (204, 214, 190)), ("pale butter yellow", (246, 230, 184)), ("soft lilac", (220, 206, 224))], [("", (226, 216, 202))],
         [_b("A round terracotta pot of %s stands" % x) for x in ("white and pink roses", "blue hydrangeas", "white daisies", "lavender", "pink geraniums")],
         ["Warm golden morning sun with soft leaf shadows falls across the door.", "Warm golden sun falls diagonally across the door and the doorstep."], None, (11, 6, 3)),
    25: ("49", "Rama-rama kertas", "rama-rama", "jendela", SEDERHANA, SENGET, "{F} stands on a {l} and leans back on a {d} wall. {b}",
         [KRIM, PINK, SAGE, BIRU, LILAC], [("smooth white shelf", (250, 246, 240)), ("light oak shelf", (214, 184, 144)), ("smooth cream table", (244, 236, 222))],
         ["A few small %s paper butterflies are fixed on the wall in a gentle rising curve only in the far upper {sisi} corner of the picture, away from the frame." % x for x in ("white and blush", "peach and cream", "lilac and white", "pale blue and white", "gold and ivory")], MATAHARI, None, (12, 5, 3)),
    24: ("50", "Dinding penuh bunga", "dinding-bunga", None, LANTAI, TEGAK, "{F} stands on a smooth {l} ledge in front of a wall completely covered with real {d}. All flowers stay behind the frame and no flower overlaps it.",
         [("blush pink, cream and white roses", (240, 212, 206)), ("white and ivory roses", (244, 238, 226)), ("peach and apricot roses", (246, 212, 188)), ("pale pink and white peonies", (242, 214, 212)), ("pale blue and white hydrangeas", (212, 222, 232)), ("lilac and white hydrangeas", (224, 212, 230))],
         [("white plaster", (248, 244, 238)), ("cream stone", (238, 230, 214))], [""], ["Soft bright golden daylight glows over the flowers.", "Warm golden sunlight falls diagonally over the flowers and the frame."], None, (9, 9, 2)),
    26: ("51", "Teh petang, alas renda", "teh-petang", None, KECIL, RATA, "Top-down flat lay photograph. {F} lies flat on a {d}. {b}",
         [("cream lace tablecloth", (244, 236, 222)), ("white crochet lace tablecloth", (248, 244, 238)), ("blush pink linen tablecloth with a lace edge", (240, 214, 206)), ("pale sage linen tablecloth with cream lace", (220, 226, 208))], [None],
         [_r(*x) for x in (("One small vintage porcelain teacup with tiny painted roses on its saucer is", "a few loose pink rose petals lie"), ("One small white teacup with a thin gold rim on its saucer is", "one small cream rose lies"),
                           ("One small pale blue porcelain teacup on its saucer is", "a few white daisies lie"), ("One small blush pink teacup on its saucer is", "a sprig of white baby's breath lies"))], CAHAYA_RATA, None, (13, 4, 3)),
    27: ("52", "Tulle dan reben balet", "tulle", None, SEDERHANA, RATA, "Top-down flat lay photograph. {F} lies flat on layers of soft {d} tulle fabric. {b}",
         [("blush pink", (242, 212, 208)), ("champagne", (242, 226, 204)), ("pale lilac", (228, 216, 230)), ("ivory", (248, 242, 230)), ("pale peach", (248, 218, 198))], [None],
         [_r(*x) for x in (("One loose cream satin ballet ribbon curls,", "three small white ranunculus flowers lie"), ("One loose blush satin ribbon curls,", "two small pale pink roses lie"), ("One loose ivory silk ribbon curls,", "a small bunch of white sweet peas lies"), ("One loose champagne satin ribbon curls,", "one small pale pink rose lies"))],
         CAHAYA_RATA, None, (9, 9, 2)),
    28: ("53", "Kapas sulam dan bunga", "kapas-sulam", "jendela", SEDERHANA, RATA, "Top-down flat lay photograph. {F} lies flat on {d} with gentle folds. {b}",
         [("white embroidered cotton eyelet fabric", (248, 244, 236)), ("cream embroidered cotton eyelet fabric", (246, 236, 218)), ("pale blush embroidered cotton fabric", (244, 220, 212)), ("natural white washed linen fabric", (242, 234, 220))], [None],
         ["One small %s mostly cut off by the far {a} corner of the picture, with a wide empty strip of fabric between it and the frame. The other corners are empty." % x for x in ("pale pink hydrangea bloom lies", "soft blue hydrangea bloom lies", "white peony bloom lies", "blush pink peony bloom lies", "bunch of white lilac blossoms lies")],
         ["Warm sunlight with a soft window shadow falls across the cotton."], None, (13, 4, 3)),
    29: ("54", "Selimut rajut tebal", "selimut-rajut", None, SEDERHANA, RATA, "Top-down flat lay photograph. {F} lies flat on a chunky hand knitted {d} wool blanket. {b}",
         [("cream", (242, 230, 210)), ("soft blush pink", (240, 212, 204)), ("warm oatmeal", (230, 214, 190)), ("ivory white", (246, 240, 228))], [None],
         [_r(*x) for x in (("One small mug of hot chocolate with foam is", "a few cotton stems lie"), ("One small cream mug of latte is", "a small bunch of dried white flowers lies"), ("One small blush mug of milky tea is", "a few sprigs of eucalyptus lie"), ("One small white mug of cocoa is", "a few soft pampas stems lie"))], CAHAYA_RATA, None, (12, 5, 3)),
    30: ("55", "Marmar dan bunga kering", "marmar-bunga", "jendela", SEDERHANA, RATA, "Top-down flat lay photograph. {F} lies flat on a smooth {d} surface. {b}",
         [("pale pink marble", (242, 216, 210)), ("white marble with soft gold veins", (246, 242, 234)), ("pale peach marble", (246, 222, 204)), ("cream travertine stone", (238, 226, 206))], [None],
         [_r(*x) for x in (("Delicate pressed wildflowers are", "small fern leaves lie"), ("Small dried pink roses are", "a few loose petals lie"), ("Dried white daisies are", "a sprig of dried lavender lies"), ("Dried baby's breath stems are", "small pressed pink blossoms lie"))],
         ["Crisp warm sunlight with one long soft window shadow falls across the marble."], None, (9, 9, 2)),
}


def bina(setiap=20):
    semua = {}
    for no, (kod, nama, tempat, corak, saiz, sudut, ayat, dinding, lantai, benda, cahaya, cy, berat) in V.items():
        r = random.Random(4000 + no)
        b = [x for x, n in zip((K, H, W), berat) for _ in range(n)]
        r.shuffle(b)
        pakai, D, B, C, L = set(), dinding[:], benda[:], cahaya[:], lantai[:]
        for v in range(setiap):
            # warna dinding, benda, cahaya dan lantai berpusing pada kadar berlainan; kombinasi yang sudah dipakai dilangkau
            for g in itertools.count():
                i = (v % len(D), (v + v // len(D) + g) % len(B), (v + v // (len(D) * len(C)) + g // len(B)) % len(C), (v + v // len(L) + g // 7) % len(L), v % len(sudut))
                if i not in pakai or g > 200:
                    break
            pakai.add(i)
            d, isi, c, l, (kd, sk, sisi) = D[i[0]], B[i[1]], C[i[2]], L[i[3]], sudut[i[4]]
            isi = isi.format(a=sisi[0], b=sisi[1]) if isinstance(sisi, tuple) else isi.format(sisi=sisi)
            s = saiz[(v + v // len(saiz)) % len(saiz)]
            p = " ".join([ayat.format(F=arahan.BINGKAI[b[v]], d=d[0], l=l[0] if l else "", b=isi), sk, c, arahan.KERTAS,
                          f"Tall portrait frame in {arahan.SAIZ[s][1]} proportions, very thin slim frame profile.", SAIZ_GAMBAR, GAYA]).replace("  ", " ")
            paras = None if l is None else .85 if saiz in (BESAR, LANTAI) else .84
            semua[f"G{kod}{v + 1:02d}"] = dict(nama=nama, tempat=tempat, bingkai=b[v], saiz=s, sudut=kd, cahaya=c, p=p, warna=(d[1], l[1] if l else d[1], paras), cy=cy, pusing=None, corak=corak)
    return semua


if __name__ == "__main__":
    import collections
    S = bina()
    print(len(S), len({x["p"] for x in S.values()}), {k: dict(collections.Counter(x[k] for x in S.values())) for k in ("saiz", "bingkai", "sudut")})
