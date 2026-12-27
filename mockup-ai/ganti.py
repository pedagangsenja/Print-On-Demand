"""Ganti 80 mockup yang ditolak dalam QC semula (24 Dis 2026, 9:35 PM): gaya, bingkai dan sudut sama, punca pelik dibuang.

bina() -> {"G6001".."G6105": baris seperti variasi.bina() + "asal" (arahan asal) + "ganti" (nombor M yang diganti)}.
Punca yang dibaiki: perabot rumit -> papan lurus merentas gambar; jubin lukisan tangan -> jubin polos sewarna; klip rambut,
mutiara, balang, croissant -> bunga atau cawan ringkas; dahan -> tulip pendek; 24x36 dengan benda kecil -> saiz kecil;
pandangan atas ikut jam: benda di kiri atas dan kanan bawah (penjuru yang lapang).
"""
import re

import arahan
import gaya
import hangat
import variasi
import varian
from gaya import LURUS

SAIZ = {"8x10": "4:5", "11x14": "4:5", "16x20": "4:5", "18x24": "3:4", "24x36": "2:3"}
PAPAN = "with one straight level front edge that runs across the whole picture from left to right"
TULIP = "a short full bunch of white tulips"
SELA = "partly cut off by the picture edge, with a wide empty gap between it and the frame"
SUDUT = re.compile(r"Photographed from a (low )?three-quarter angle[^.]*\.")
CAWAN = (r"A cream ceramic cup stands at the far bottom right corner, away from the frame\.",
         "One cream ceramic cup is mostly cut off by the far lower right corner of the picture, with a wide empty strip of linen between it and the frame.")
TAMBAH = " (?=The frame holds )"

# tempat: [(corak regex, ganti)]; dipakai pada semua nombor tempat itu
TEMPAT = {
    "kerusi-kayu": [("the seat of a simple light wood chair", "the wide flat seat of one single simple light wood chair with a plain straight back and straight legs"),
                    (r"A white vase with tulips stands on the floor[^.]*\.|The floor around the chair is empty\.", "The chair stands alone in an empty room: no table, no second chair and no flowers. The whole bottom edge of the frame rests on the seat.")],
    "kerusi-rotan": [("the seat of a light rattan chair", "the wide flat seat of one single light rattan chair with a simple rounded back"),
                     (TAMBAH, " The chair stands alone in an empty room, complete and symmetrical, no second chair. The whole bottom edge of the frame rests on the seat. ")],
    "kerusi-boucle": [(r"leaning back on the soft backrest", "standing upright and level against the soft backrest"), (r"The room is calm and bright with nothing else on the chair\.", "The room is calm and bright, with nothing else on the chair.")],
    "meja-tulis": [("a light wood writing desk", "a plain light wood table top " + PAPAN), (r"A cream ceramic cup stands at the far (left|right) edge, away from the frame\.", rf"A small round white vase with {TULIP} stands at the far \1 edge of the picture, {SELA}.")],
    "dinding-batu": [(r"hangs on a pale", "hangs flat and close on a pale"), (TAMBAH, " The frame is very shallow, only two centimetres deep. ")],
    "tangga": [("a step of a pale oak staircase", "the wide lower step of a simple straight pale oak staircase"), (r"The other steps are clean and empty\.", "Only three plain straight level steps are visible, all parallel, clean and empty, with a bare wall: no railing and no window.")],
    "lemon": [(r"hand-painted (?:cream|white) and (?:soft |pale )?(terracotta|blue|olive green|yellow) Mediterranean floor tiles", lambda m: "large plain square " + {"terracotta": "pale terracotta", "blue": "pale powder blue", "olive green": "pale sage green", "yellow": "pale butter cream"}[m[1]] + " stone floor tiles with straight narrow cream grout lines, every tile the same plain even colour, no painted pattern, no stains and no cracks"),
              ("Three ripe peaches lie", "Two fresh lemons with green leaves lie")],
    "konsol-oak": [("a light oak console table", "a plain light oak table top " + PAPAN)],
    "meja-solek": [("a white dressing table", f"a plain smooth white table top {PAPAN}, no drawers visible"), (r"stands at the far left edge, away from the frame\.", f"stands at the far left edge of the picture, {SELA}.")],
    "rak-sage": [("a floating light oak shelf", "a thick plain light oak shelf board " + PAPAN)],
    "rak-dinding": [("a floating light oak shelf", "a thick plain light oak shelf board " + PAPAN)],
    "hangat-almari": [("a white painted sideboard", f"a plain white painted sideboard {PAPAN}, smooth front with no doors and no handles visible"), ("a light oak chest of drawers", f"a plain light oak sideboard {PAPAN}, smooth front with no doors and no handles visible"),
                      ("A clear glass vase with green leafy branches", f"A small white ceramic vase with {TULIP}, lower than the middle of the frame,"), ("A white vase with cream pampas grass", "A small white vase with a short bunch of cream dried flowers, lower than the middle of the frame,"),
                      ("with a clear gap from the frame", "partly cut off by the picture edge, with a wide empty gap from the frame")],
    "hangat-panel": [("A white vase with blossom branches", f"A tall white floor vase with {TULIP}, lower than the middle of the frame,"), ("A tall leafy plant in a white pot", "A small round leafy plant in a white pot, lower than the middle of the frame,"),
                     ("with a clear gap from the frame", "partly cut off by the picture edge, with a wide empty gap from the frame and no leaf in front of it")],
    "intai": [(r"Large lilac sweet pea flowers are strongly[^.]*\.", "A few soft lilac flowers are strongly out of focus in the near foreground, only in the far lower left and far lower right corners of the picture, with a wide empty gap between them and the frame, so the whole frame is clear.")],
    "rata-katil": [(r"A few pale pink tulips lie at the far bottom left corner, away from the frame\.", "Two pale pink tulips are mostly cut off by the far lower left corner of the picture, with a wide empty strip of duvet between them and the frame.")],
    "rata-linen": [CAWAN],
    "kafe": [("One golden croissant on a small white plate sits at the far right edge of the picture,", "A small cup of latte on a white saucer sits at the far right edge of the picture, partly cut off by the picture edge,")],
    "sutera": [("A pearl hair clip lies", "One small white ranunculus bloom lies"), ("A strand of small pearls lies", "One small white ranunculus bloom lies"), (r"both well away from the frame", "both mostly cut off by the picture edges and well away from the frame")],
    "pelangi": [(r"Small soft rainbow light spots from a crystal suncatcher are scattered over the wall\.", "A few soft blurred rainbow light spots lie flat on the wall. Nothing hangs in the air and no crystal is visible.")],
    "kaca": [("throws soft patches of", "throws large soft blurred patches of"), (TAMBAH, " The patches are only flat light: the wall is smooth and plain, with no window, no glass and no drawing on it. ")],
    "buku": [("large closed plain books", "wide closed plain thick books")],
    "meja-sisi": [("a cream bedside table", "a plain cream bedside table top " + PAPAN)],
    "teres": [("hang down only in the far upper right corner of the picture and a few fallen petals lie on the ground, away from the frame", "with leafy green stems hang down from outside the picture only in the far upper right corner, connected to their stems, and the ground is clean and empty")],
    "lampurotan": [("a light wood sideboard", "a plain light wood table top " + PAPAN), ("A wide bell shaped woven rattan table lamp glows at the far left edge of the picture,", "One simple dome shaped woven rattan table lamp on a plain wooden base glows at the far left edge of the picture,"), (TAMBAH, " Nothing else stands on the table. ")],
    "kedaibunga": [(r"Metal buckets of peach ranunculus[^.]*\.", "One metal bucket of peach ranunculus at the far left edge and one metal bucket of white daisies at the far right edge are partly cut off by the picture edges, all flowers lower than the middle of the frame, with wide empty gaps between them and the frame.")],
    "hangat-dapur": [(r"Two glass jars with wooden lids stand at the far (left|right) edge of the picture, with a clear gap from the frame", rf"A plain white ceramic jug with {TULIP} stands at the far \1 edge of the picture, {SELA}"), (r"on a (light oak dining table|white kitchen counter)", rf"on a plain \1 {PAPAN}")],
    "ceruk-pink": [(r"The niche is otherwise empty\.", "The niche is otherwise empty and the plaster is smooth and even everywhere.")],
    "rama-rama": [(r"a smooth white shelf|a light oak shelf", lambda m: f"a thick plain {'white' if 'white' in m[0] else 'light oak'} shelf board {PAPAN}")],
    "kapas-sulam": [("One small bunch of white lilac blossoms lies", "One small sprig of white lilac lies")],
    "selimut-rajut": [("One small mug of hot chocolate with foam", "One small cream mug of milky tea"), ("One small cream mug of latte", "One small cream mug of milky tea")],
    "dinding-bunga": [(r"completely covered with real ([^.]*)\.", r"completely covered with hundreds of small real \1, all fully open, with green leaves between them and nothing else, no fruit."), (r"Warm golden sunlight falls diagonally over the flowers and the frame\.", "Soft bright golden daylight glows evenly over the flowers.")],
    "piano-putih": [(r"the closed top of a glossy (white|cream) upright piano", rf"the flat closed top of a plain glossy \1 upright piano, seen from close so that only the smooth top board {PAPAN} is visible and no keys")],
    "pintu-pastel": [("panelled front door of a white townhouse", "front door with simple symmetrical classic panels, set in a white townhouse"), (r"No signs and no house number\.", "No glass, no letterbox, no handle, no signs and no house number.")],
    "lantai-biru": [(r"A cream ceramic vase with dried branches stands at the far (left|right) edge, away from the frame\.", rf"A tall cream ceramic vase with {TULIP}, lower than the middle of the frame, stands at the far \1 edge of the picture, {SELA}.")],
    "bayang-dahan": [(r"The room is empty\. Only soft blurred shadows are visible on the wall\.", "The room is empty."), (r"Golden sunlight throws one large soft blurred dark shadow of[^.]*\.", "Golden sunlight throws a large soft blurred window shadow with faint blurred leaf shadows diagonally across the wall and lightly over the frame.")],
}

PINK_MEJA = [("a light oak console table", "a plain light oak table top " + PAPAN), ("a warm white wall", "a soft blush pink wall")]
# nombor M: (arahan asal, saiz, {perubahan khas})
GANTI = {
    "M0004": ("A0004", "16x20"), "M0006": ("A0044", "11x14"), "M0008": ("A0012", "16x20"), "M0010": ("A0113", "24x36"), "M0017": ("A0048", "18x24", {"lurus": 1}), "M0018": ("A0116", "18x24"),
    "M0043": ("A0251", "24x36"), "M0061": ("G2402", "11x14"), "M0068": ("A0386", "11x14"), "M0077": ("A0815", "16x20"), "M0111": ("A0150", "16x20"), "M0145": ("A0947", "11x14"),
    "M0155": ("A0577", "8x10"), "M0161": ("A0321", "18x24"), "M0184": ("G0033", "16x20"), "M0210": ("A0115", "24x36", {"tukar": [(r"A cream ceramic vase with dried pampas stands on the floor at the far left edge, away from the frame\.", f"A tall white floor vase with {TULIP}, lower than the middle of the frame, stands at the far left edge of the picture, {SELA}.")]}),
    "M0227": ("A0040", "18x24", {"tukar": [(r"A cream ceramic cup stands at the far bottom left corner, away from the frame\.", "One cream ceramic cup is mostly cut off by the far lower left corner of the picture, with a wide empty strip of linen between it and the frame.")]}),
    "M0230": ("A0386", "18x24", {"tukar": PINK_MEJA + [(r"A small cream mushroom lamp stands at the far left edge, away from the frame\.", f"A round white vase with a short bunch of pale pink tulips stands at the far left edge of the picture, {SELA}.")], "warna": ((238, 200, 194), (214, 184, 144), .84)}),
    "M0244": ("G3502", "16x20"), "M0249": ("G2304", "18x24"), "M0252": ("G2404", "16x20"), "M0262": ("A0066", "11x14"), "M0275": ("G3009", "16x20"), "M0278": ("G3003", "16x20"),
    "M0283": ("G3517", "24x36"), "M0298": ("G3505", "24x36"), "M0328": ("G1721", "11x14"), "M0334": ("G3716", "18x24"), "M0355": ("G0527", "18x24"), "M0356": ("G0329", "18x24"),
    "M0361": ("G1730", "16x20"), "M0374": ("G2213", "11x14"), "M0400": ("A0306", "16x20"), "M0401": ("G3511", "16x20"), "M0411": ("G2205", "16x20"), "M0466": ("A0172", "8x10"),
    "M0474": ("G0501", "18x24"), "M0499": ("G1722", "8x10"), "M0526": ("G2413", "11x14"), "M0539": ("A0062", "16x20"), "M0572": ("A0205", "8x10"), "M0590": ("G3716", "24x36"),
    "M0597": ("G3516", "11x14"), "M0614": ("G2122", "8x10", {"lurus": 1}), "M0622": ("G2103", "16x20"), "M0631": ("G0305", "24x36"), "M0647": ("G1725", "16x20"), "M0663": ("G2110", "8x10"),
    "M0673": ("A0168", "11x14"), "M0676": ("G2425", "16x20"), "M0779": ("G0618", "11x14"), "M0862": ("G2613", "24x36"), "M0879": ("G3602", "11x14"), "M0898": ("A0223", "18x24"),
    "M0915": ("A0241", "8x10"), "M0923": ("G3603", "18x24"), "M0938": ("G0516", "11x14"), "M0941": ("G3718", "18x24"), "M0943": ("G1708", "11x14"), "M0965": ("G3701", "18x24"),
    "M0984": ("G3722", "18x24"), "M1017": ("G4901", "8x10"), "M1046": ("G5311", "11x14"), "M1055": ("G5411", "11x14"), "M1059": ("G5016", "24x36"), "M1070": ("G4417", "11x14"),
    "M1116": ("G4817", "24x36"), "M1153": ("G4913", "8x10"), "M1169": ("G4814", "24x36"), "M1183": ("G4405", "16x20"), "M1185": ("G5019", "16x20"), "M1241": ("G4006", "16x20", {"corak": "jendela"}),
    "M1253": ("G4403", "16x20"), "M1124": ("G5003", "24x36"), "M1162": ("G5009", "11x14"), "M1198": ("G4410", "8x10"), "M1123": ("G4418", "11x14"), "M0978": ("G3627", "11x14"),
    "M1204": ("G5405", "16x20"), "M0584": ("G2414", "8x10"),
}
# QC mata pusingan kedua (24 Dis, 9:45 PM): 14 lagi; senarai ini hanya ditambah di hujung supaya nombor G60xx tidak berubah
TAMBAHAN = [("M0065", "A0281", "8x10"), ("M0131", "A0250", "8x10"), ("M0243", "G3708", "18x24"), ("M0284", "G2403", "16x20"), ("M0358", "A0289", "18x24"),
            ("M0441", "G2423", "16x20"), ("M0451", "G1728", "16x20"), ("M0462", "G3530", "18x24"), ("M0479", "A0203", "8x10"), ("M0540", "G3714", "8x10"),
            ("M0596", "G1706", "11x14"), ("M0720", "A0336", "8x10"), ("M0892", "G2408", "18x24"), ("M0918", "G2411", "16x20")]
# gagal dua kali dengan arahan pembaikan: guna arahan lain yang sudah terbukti lulus (asli=1: ayat asal, tanpa TEMPAT)
CUBA3 = [("M0004", "A0262", "16x20", 1), ("M0006", "A0234", "11x14", 1), ("M0077", "A0479", "16x20", 1), ("M0111", "A0065", "16x20", 1), ("M0018", "A0256", "11x14", 0),
         ("M0043", "A0305", "18x24", 1), ("M0184", "G2424", "16x20", 0), ("M0249", "G3429", "18x24", 1), ("M0614", "G2101", "8x10", 0), ("M0663", "G2102", "11x14", 0), ("M0862", "G2609", "24x36", 1)]
# Cubaan 4 (24 Dis 10:20 PM): lemon, buku dan piano gagal lagi dengan ayat yang diubah, jadi guna arahan mockup lain yang sudah lulus QC mata
CUBA3 += [("M0252", "G2406", "11x14", 1), ("M0262", "A0046", "11x14", 1), ("M0275", "G3029", "16x20", 1), ("M0374", "G2223", "18x24", 1), ("M0411", "G2229", "18x24", 1),
          ("M0466", "A0224", "8x10", 1), ("M0499", "G1701", "8x10", 1), ("M0526", "G2401", "8x10", 1), ("M0898", "A0080", "18x24", 1), ("M0938", "G0519", "11x14", 1),
          ("M1070", "G4409", "11x14", 1), ("M1183", "G4411", "11x14", 1), ("M1253", "G4412", "16x20", 1), ("M1198", "G4406", "8x10", 1), ("M1123", "G4404", "11x14", 1),
          ("M0284", "G2407", "16x20", 1), ("M0441", "G2422", "8x10", 1), ("M0892", "G2416", "18x24", 1), ("M0918", "G2428", "16x20", 1)]
# Cubaan 5 (24 Dis 10:40 PM): jubin lukisan tangan sentiasa bertompok dan jubin biru polos gagal QC 3; yang lulus = jubin polos warna hangat (M0061). Rak + kerusi: arahan yang lulus.


def jubin(warna):
    return {"tukar": [("hand-painted .*? Mediterranean floor tiles", f"large plain square {warna} stone floor tiles with straight narrow cream grout lines, every tile the same plain even colour, no painted pattern, no stains and no cracks"),
                      ("Three ripe peaches lie", "Two fresh lemons with green leaves lie")], "warna": ((242, 224, 204), (242, 224, 204), None)}


CUBA3 += [("M0184", "G2402", "16x20", jubin("soft blush pink")), ("M0252", "G2424", "11x14", jubin("pale terracotta")), ("M0284", "G2403", "16x20", jubin("pale terracotta")),
          ("M0441", "G2423", "11x14", jubin("warm honey cream")), ("M0526", "G2404", "11x14", jubin("pale peach")), ("M0892", "G2408", "16x20", jubin("soft blush pink")),
          ("M0918", "G2411", "16x20", jubin("warm sandstone cream")), ("M0479", "A0183", "8x10", 1), ("M0720", "A0244", "8x10", 1), ("M0004", "A0346", "16x20", 1),
          ("M0006", "A0846", "11x14", 1), ("M0111", "A0939", "11x14", 1), ("M0275", "G3020", "11x14", 0), ("M0262", "A0129", "11x14", 1)]
# Cubaan 6 (24 Dis 10:42 PM): baki yang masih ditolak (piano, teres, buku, kerusi, ceruk), arahan yang lulus
CUBA3 += [("M0077", "A0105", "16x20", 1), ("M0411", "G2222", "8x10", 1), ("M0614", "G2125", "18x24", 1), ("M0663", "G2129", "18x24", 1), ("M0898", "A0098", "18x24", 1),
          ("M1253", "G4402", "11x14", 1), ("M1198", "G4408", "8x10", 1), ("M0077", "A0292", "16x20", 1), ("M1253", "G4417", "8x10", 0), ("M1198", "G4418", "8x10", 0)]


def satu(x, tempat, saiz, khas):
    p = x["p"]
    for a, b in khas.get("tukar") or TEMPAT[tempat]:
        p = re.sub(a, b, p, count=1)
    if x["sudut"] == "rata-putar" and "counter-clockwise" not in p and tempat == "sutera":  # penjuru lapang: kiri atas + kanan bawah
        p = p.replace("far lower left corner", "far lower right corner").replace("far upper right corner", "far upper left corner")
    p = re.sub(r"Tall portrait frame in \d:\d proportions", f"Tall portrait frame in {SAIZ[saiz]} proportions", p)
    y = dict(x, saiz=saiz)
    if khas.get("lurus"):
        p, y["sudut"] = SUDUT.sub(LURUS, p), "lurus"
    y.update({k: khas[k] for k in ("warna", "corak") if k in khas}, p=p)
    return y


def bina():
    semua = {**arahan.bina(), **gaya.bina(), **varian.bina(), **hangat.bina(), **variasi.bina()}
    return {f"G{6000 + n}": dict(satu(semua[a], semua[a]["tempat"], s, k[0] if k else {}), asal=a, ganti=m)
            for n, (m, (a, s, *k)) in enumerate(sorted(GANTI.items()) + [(m, (a, s)) for m, a, s in TAMBAHAN]
                                                    + [(m, (a, s, asli if isinstance(asli, dict) else {"tukar": [("$^", "")]} if asli else {})) for m, a, s, asli in CUBA3], 1)}
