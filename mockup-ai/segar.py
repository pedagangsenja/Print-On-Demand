"""30 gaya segar yang belum pernah dicuba (24 Dis 2026, selepas 1,000 mockup): cahaya, bilik perempuan, tempat cantik, pandangan atas.

bina() -> {"G0046": {nama, tempat, bingkai, saiz, sudut, cahaya, p, warna, cy, pusing, corak}}
Pengajaran pusingan lama: benda kecil hanya di hujung tepi gambar (tidak menyentuh bingkai), benda meja hanya untuk saiz kecil,
tiada lilin, awan atau latar luar rumah yang kabur, tiada buku bertulisan.
"""
import arahan
from gaya import GAYA, H, JAM, K, KANAN, KIRI, LAWAN, LURUS, PEPENJURU_JAM, PEPENJURU_LAWAN, RENDAH, SAIZ_GAMBAR, W

REN = RENDAH.format(S="left")
REN2 = RENDAH.format(S="right")
JAUH = "with a clear gap from the frame"
MATAHARI = "Low warm golden morning sunlight falls diagonally across the wall and over the frame, and the frame casts a long soft shadow on the wall."
OAK, HERINGBONE, MARMAR = (214, 184, 144), (208, 176, 136), (242, 238, 232)
# id: nama, bingkai, saiz, sudut, ayat sudut, tempat + benda, cahaya, (dinding, lantai, paras), corak, cy
G = {
    # bermain dengan cahaya dan bayang
    "G0046": ("Bayang dahan bunga", K, "18x24", "lurus", LURUS, "{F} stands on a pale oak floor and leans back on a soft blush pink plaster wall. The room is otherwise empty, there are no real flowers in the picture.",
              "Golden sunlight throws a large soft shadow of a blossoming cherry branch diagonally across the wall and lightly over the frame.", ((236, 206, 196), OAK, .84), "dahan", None),
    "G0047": ("Cahaya tingkap melengkung", K, "24x36", "kiri", KIRI, "{F} stands on a pale limestone floor and leans back on a warm cream plaster wall. The room is otherwise empty.",
              "Low golden sun projects the bright shape of one tall arched window with thin bars onto the wall and over the frame, like a glowing arch.", ((238, 220, 194), (228, 214, 194), .84), "lengkung", None),
    "G0048": ("Bayang kerawang", H, "18x24", "kanan", KANAN, "{F} stands on a smooth pale plaster ledge and leans back on a soft peach plaster wall. The ledge is otherwise empty.",
              "Warm sunlight through a carved wooden lattice screen throws a delicate pattern of small star shaped light spots over the whole wall.", ((244, 212, 188), (240, 226, 208), .84), "kerawang", None),
    "G0049": ("Kilauan gelas kristal", K, "8x10", "kiri", KIRI, f"{{F}} stands on a smooth white table and leans back on a warm cream wall. One small cut crystal glass of pink rose water stands at the far right edge of the picture, partly cut off by the picture edge, with a wide empty gap between the glass and the frame.",
              "Low sun shines through the crystal glasses and throws glowing golden ripples and tiny sparkles of light across the table and the wall.", ((244, 230, 208), (248, 244, 238), .84), "riak", None),
    "G0050": ("Cahaya candelier", K, "24x36", "rendah", REN, "{F} stands on a light herringbone wood floor and leans back on a cream wall with elegant classic panel moulding. The room is otherwise empty.",
              "Sunlight through a crystal chandelier outside the picture scatters many soft warm sparkles of light over the wall.", ((244, 234, 216), HERINGBONE, .85), "disko", None),
    "G0051": ("Langsir ditiup angin", K, "16x20", "kanan", KANAN, f"{{F}} stands on a pale oak floor and leans back on a warm white wall. A long sheer white curtain billows gently in the breeze at the far left edge of the picture, {JAUH}.",
              "Bright morning sun glows through the moving sheer curtain and makes soft wavy folds of light and shadow on the wall.", ((246, 240, 228), OAK, .85), "jendela", None),
    "G0052": ("Depan langsir bercahaya", H, "18x24", "lurus", LURUS, "{F} stands upright on a pale oak floor in front of long sheer cream linen curtains that fill the whole background. The curtains stay behind the frame.",
              "Golden backlight glows softly through the sheer curtains and a warm rim of light falls on the floor.", ((250, 238, 216), OAK, .85), None, None),
    "G0053": ("Dusty rose, cahaya keemasan", W, "24x36", "kiri", KIRI, "{F} stands on a warm honey oak floor and leans back on a soft light dusty rose plaster wall in a bright airy sunlit room. The room is otherwise empty.",
              "One bright golden beam of late sun crosses the dusty rose wall and lights the frame, romantic and glowing.", ((226, 182, 174), (206, 166, 126), .85), "jendela", None),
    # bilik perempuan
    "G0054": ("Cermin emas Paris", K, "24x36", "kanan", KANAN, f"{{F}} stands on a light herringbone wood floor and leans back on a creamy white Parisian wall with classic panel moulding. A tall antique gold mirror with an ornate carved arched top is partly visible at the far left edge of the picture, {JAUH}.",
              MATAHARI, ((244, 236, 222), HERINGBONE, .85), "jendela", None),
    "G0055": ("Kertas dinding bunga halus", K, "11x14", "lurus", LURUS, f"{{F}} stands on a cream painted cottage dresser and leans back on a wall with vintage cream wallpaper printed with tiny faded pink roses. A small white jug of garden roses stands at the far left edge of the picture, {JAUH}.",
              MATAHARI, ((244, 228, 212), (246, 240, 228), .84), "jendela", None),
    "G0056": ("Kepala katil kerang baldu", K, "18x24", "lurus", LURUS, "{F} hangs flat on a warm cream wall above a bed. The rounded top of a scalloped shell shaped blush pink velvet headboard is visible along the very bottom of the picture, below the frame.",
              MATAHARI, ((244, 230, 210), (244, 230, 210), None), None, .43),
    "G0057": ("Kanopi tulle", K, "16x20", "lurus", LURUS, "{F} hangs flat on a soft blush cream wall above a bed. Sheer white tulle canopy drapes hang down only along the far left and far right edges of the picture, and fluffy cream pillows are visible at the very bottom, below the frame.",
              "Soft golden morning light glows through the tulle and falls across the wall.", ((246, 226, 214), (246, 226, 214), None), None, .45),
    "G0058": ("Bilik pakaian", H, "24x36", "kiri", KIRI, f"{{F}} stands on a cream carpet and leans back on a warm white wall in an elegant dressing room. Soft silk dresses in blush, cream and champagne hang on a slim gold rail at the far right edge of the picture, {JAUH}.",
              MATAHARI, ((246, 236, 222), (238, 226, 208), .86), "jendela", None),
    "G0059": ("Meja solek, botol minyak wangi", K, "8x10", "kanan", KANAN, f"{{F}} stands on a white marble vanity table and leans back on a soft blush wall. Three small vintage glass perfume bottles without labels stand on a gold tray at the far left edge of the picture, {JAUH}.",
              "Morning sun passes through the perfume bottles and throws soft amber and pink glints on the marble and the wall.", ((240, 212, 202), MARMAR, .84), None, None),
    "G0060": ("Kerusi Perancis antik", K, "16x20", "lurus", LURUS, "{F} stands on the seat of an antique French armchair with a carved cream wood frame and blush pink linen upholstery, leaning back on its upholstered backrest. Behind the chair is a plain warm white wall.",
              MATAHARI, ((246, 236, 222), (238, 210, 200), .74), None, .42),
    "G0061": ("Atas piano putih", K, "11x14", "kiri", KIRI, f"{{F}} stands on the closed top of a glossy white upright piano and leans back on a warm cream wall. A clear glass vase with pale pink peonies stands at the far right edge of the picture, {JAUH}.",
              MATAHARI, ((244, 232, 212), (250, 248, 244), .84), "jendela", None),
    "G0062": ("Sudut membaca, kerusi baldu", H, "24x36", "rendah", REN2, f"{{F}} stands on a pale oak floor and leans back on a warm cream wall. The side of a curved dusty pink velvet armchair with a cream knitted throw is partly visible at the far right edge of the picture, {JAUH}.",
              MATAHARI, ((244, 230, 208), OAK, .86), "jendela", None),
    "G0063": ("Desa Perancis, hydrangea biru", K, "16x20", "kanan", KANAN, f"{{F}} stands on a rustic limewashed wood sideboard and leans back on a pale powder blue panelled wall. A cream enamel jug full of soft blue hydrangeas stands at the far left edge of the picture, {JAUH}.",
              MATAHARI, ((208, 220, 226), (228, 212, 190), .84), None, None),
    # tempat cantik
    "G0064": ("Studio balet", K, "24x36", "rendah", REN, f"{{F}} stands on a pale wooden ballet studio floor and leans back on a soft white wall. One long slim round wooden ballet barre on small brackets runs straight across the whole wall, high above the frame. A small pair of blush satin pointe shoes with ribbons rests on the floor at the far right edge of the picture, partly cut off by the picture edge, with a wide empty gap between the shoes and the frame.",
              MATAHARI, ((246, 238, 228), OAK, .85), "jendela", None),
    "G0065": ("Butik baju pastel", K, "24x36", "kiri", KIRI, f"{{F}} stands on a polished cream terrazzo floor and leans back on a soft pink curved wall in a small elegant boutique. A slim brass rail with a few pastel dresses is partly visible at the far right edge of the picture, {JAUH}.",
              "Warm sunlight from the shop window falls diagonally over the wall and the floor.", ((240, 208, 200), (240, 230, 216), .85), "lengkung", None),
    "G0066": ("Patiseri pink", K, "8x10", "lurus", LURUS, f"{{F}} stands on a white marble pastry shop counter and leans back on a glossy blush pink tiled wall. A white cake stand with one small strawberry cream cake stands at the far right edge of the picture, {JAUH}.",
              "Soft golden morning light with gentle reflections on the pink tiles.", ((240, 204, 198), MARMAR, .84), "jendela", None),
    "G0067": ("Basikal bakul bunga", H, "24x36", "lurus", LURUS, f"{{F}} stands on a pale stone pavement and leans back on a plain sunlit pastel peach street wall. The front wheel and wicker basket of a cream vintage bicycle, filled with pink and white flowers, are visible at the far left edge of the picture, {JAUH}.",
              MATAHARI, ((246, 212, 186), (224, 212, 196), .85), None, None),
    "G0068": ("Pintu pink di jalan bunga", K, "24x36", "lurus", LURUS, f"{{F}} stands on a wide clean stone doorstep and leans back on a pastel pink panelled front door of a white townhouse. A round terracotta pot of white and pink roses stands at the far right edge of the picture, {JAUH}. No signs and no house number.",
              "Warm golden morning sun with soft leaf shadows falls across the door.", ((240, 200, 196), (226, 216, 202), .86), None, None),
    "G0069": ("Dinding bunga ros", H, "18x24", "lurus", LURUS, "{F} stands on a smooth white plaster ledge in front of a wall completely covered with real blush pink, cream and white roses. All flowers stay behind the frame and no flower overlaps it.",
              "Soft bright golden daylight glows over the roses.", ((240, 212, 206), (248, 244, 238), .85), None, None),
    "G0070": ("Rama-rama kertas", K, "11x14", "kiri", KIRI, "{F} stands on a smooth white shelf and leans back on a soft cream wall. A few small white and blush paper butterflies are fixed on the wall in a gentle rising curve only in the far upper right corner of the picture, away from the frame.",
              MATAHARI, ((244, 230, 210), (250, 246, 240), .84), "jendela", None),
    # pandangan atas
    "G0071": ("Teh petang, alas renda", K, "8x10", "rata-putar", LAWAN, "Top-down flat lay photograph. {F} lies flat on a cream lace tablecloth. One small vintage porcelain teacup with tiny painted roses on its saucer is partly cut off by the far upper right corner of the picture and a few loose pink rose petals lie at the far lower left corner, both well away from the frame.",
              "Soft golden window light falls diagonally across the lace.", ((244, 236, 222), (244, 236, 222), None), None, None),
    "G0072": ("Tulle pink dan reben balet", H, "11x14", "rata-putar", JAM, "Top-down flat lay photograph. {F} lies flat on layers of soft blush pink tulle fabric. One loose cream satin ballet ribbon curls at the far upper left corner of the picture and three small white ranunculus flowers lie at the far lower right corner, both well away from the frame.",
              "Soft bright window light glides across the airy tulle.", ((242, 212, 208), (242, 212, 208), None), None, None),
    "G0073": ("Kapas sulam dan hydrangea", K, "16x20", "rata-putar", PEPENJURU_LAWAN, "Top-down flat lay photograph. {F} lies flat on white embroidered cotton eyelet fabric with gentle folds. One large pale pink hydrangea bloom lies at the far upper left corner of the picture, well away from the frame.",
              "Warm sunlight with a soft window shadow falls across the cotton.", ((248, 244, 236), (248, 244, 236), None), "jendela", None),
    "G0074": ("Selimut rajut tebal", K, "11x14", "rata-putar", PEPENJURU_JAM, "Top-down flat lay photograph. {F} lies flat on a chunky hand knitted cream wool blanket. A small mug of hot chocolate with foam stands at the far lower left corner of the picture and a few cotton stems lie at the far upper right corner, both well away from the frame.",
              "Low golden morning light stretches softly across the knitted wool.", ((242, 230, 210), (242, 230, 210), None), None, None),
    "G0075": ("Marmar pink dan bunga kering", H, "8x10", "rata-putar", LAWAN, "Top-down flat lay photograph. {F} lies flat on a smooth pale pink marble surface. Delicate pressed wildflowers and small fern leaves are arranged at the far upper right and far lower left corners of the picture, well away from the frame.",
              "Crisp warm sunlight with one long soft window shadow falls across the marble.", ((242, 216, 210), (242, 216, 210), None), "jendela", None),
}


def bina():
    semua = {}
    for k, (nama, b, s, sudut, ayat, isi, sinar, warna, corak, cy) in G.items():
        p = " ".join([isi.format(F=arahan.BINGKAI[b]), ayat, sinar, arahan.KERTAS, f"Tall portrait frame in {arahan.SAIZ[s][1]} proportions, very thin slim frame profile.", SAIZ_GAMBAR, GAYA])
        semua[k] = dict(nama=nama, tempat=f"segar-{k}", bingkai=b, saiz=s, sudut=sudut, cahaya=sinar, p=p, warna=warna, cy=cy, pusing=None, corak=corak)
    return semua
