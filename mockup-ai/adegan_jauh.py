"""60 adegan bilik pandangan jauh (J01-J60): 12 setiap saiz jualan. Dipanggil oleh jauh.bina().

Baris: (kumpulan, saiz, bingkai, dinding, yaw, cm bawah poster dari lantai, sinar, arah cahaya, perabot, ayat, pilihan)
kumpulan ikut segmen pembeli: pejabat 14, bilik tidur 12, dorm 10, sudut baca 8, gim 6, ruang tamu 4, sudut kopi 3, meja solek 3.
yaw > 0 = kamera di kanan melihat ke kiri; arah cahaya 1 = datang dari kiri, -1 = dari kanan.
"""
from jauh import (BOUCLE, HITAM, KELABU, KRIM, KUNING, LINEN, OAK, OAKG, PINK, PUTIH, RATTAN, SAGE, TERA, WALNUT, almari, b, bakul, bangku, bantal, botol, buku, bulat, bunga, cawan,
                  dumbel, jurnal, k, katil, katil_sisi, kerusi, lampu, lampu_belajar, lampu_lantai, malas, meja, permaidani, pokok, rak, sofa, tikar, tuala)

C, H_, G, T = "kayu cerah", "hitam", "kayu gelap", "tiada"
KAIN = ((226, 206, 214), (214, 222, 206), (246, 226, 196))
ROSE = (240, 176, 170)
TULIP_P = "a white ceramic vase with a short full bunch of pink tulips"
TULIP_W = "a white ceramic vase with a short full bunch of white tulips"
LAMPU = "a small cream ceramic table lamp with a linen shade"
NOTA = "plain notebooks without any text"


def gulung(x, z, h, w, r=6.5):
    return b(x, 0, z, [(-r, 0), (r, 0), (r, h), (-r, h)], w) + bulat(x, h, z, r, 1.8, tuple(int(v * .9) for v in w))


def kabinet(x0, x1, h, w, atas, z=62):
    o = k(x0, x1, 0, h, 0, z, w)
    for a in range(int(x0) + 45, int(x1), 45):
        o += k(a, a + .6, 6, h - 4, z, z + .3, tuple(int(v * .84) for v in w))
    return o + k(x0, x1, h, h + 4, 0, z + 2, atas)


def mesin(x, z, y, w=KRIM):
    """mesin espresso kecil"""
    return k(x - 13, x + 13, y, y + 5, z - 14, z + 16, w, 2) + k(x - 13, x + 13, y + 5, y + 24, z - 14, z, w, 2) + k(x - 13, x + 13, y + 22, y + 33, z - 14, z + 14, w, 3) + k(x - 3, x + 3, y + 17, y + 22, z + 5, z + 12, KELABU)


def bekas(x, z, y, w=PINK, r=4.6, h=8):
    """bekas seramik kecil bertutup (ganti botol minyak wangi: botol selalu dapat tulisan palsu)"""
    return b(x, y, z, [(-r * .92, 0), (r * .92, 0), (r, h * .7), (-r, h * .7)], w) + b(x, y + h * .7, z, [(-r * 1.04, 0), (r * 1.04, 0), (r * .8, h * .24), (-r * .8, h * .24)], tuple(int(v * .95) for v in w)) + bulat(x, y + h * 1.02, z, r * .2, h * .11, w)


def rak_dumbel(x0, x1):
    o = []
    for x in (x0, x1 - 4):
        o += k(x, x + 4, 0, 66, 6, 12, HITAM) + k(x, x + 4, 0, 40, 34, 40, HITAM)
    for y, z in ((58, 14), (32, 30)):
        o += k(x0, x1, y - 4, y, z - 8, z + 12, HITAM)
        n = int((x1 - x0 - 10) // 26)
        for i in range(n):
            o += dumbel(x0 + 18 + i * (x1 - x0 - 36) / max(1, n - 1), z - 3, (150, 152, 154) if y > 40 else HITAM, y, .95)
    return o


def bangku_kayu(x0, x1, h=44, z0=12, z1=48, w=OAK):
    return k(x0 + 4, x0 + 9, 0, h - 5, z0 + 3, z1 - 3, w) + k(x1 - 9, x1 - 4, 0, h - 5, z0 + 3, z1 - 3, w) + k(x0, x1, h - 5, h, z0, z1, w)


ADEGAN = [
    # ---------------------------------------------------------------- 24x36
    ("Pejabat", "24x36", C, "putih", 0, 106, "jeriji", 1,
     meja(-80, 80) + bunga(-58, 26, 74, r=6, h=18, rx=11, ry=9) + jurnal(4, 30, 74) + buku(48, 28, 74, (PINK, KRIM), 24) + cawan(48, 28, 79) + kerusi(6, 72),
     f"{{F}} hangs flat on a {{D}} wall centred above a long light oak desk in a bright tidy home office. One large closed plain beige linen notebook, two smaller {NOTA} with a cream cup on top and {TULIP_W} are on the desk. A cream boucle desk chair is tucked in front of the desk. Pale oak floor."),
    ("Pejabat", "24x36", G, "sage", 17, 106, "jeriji", 1,
     meja(-62, 84, WALNUT) + lampu(-40, 26, 74, 46) + buku(38, 28, 74, (KRIM, SAGE, KRIM), 24) + pokok(66, 26, 74, 12, 14) + kerusi(14, 74, KRIM, HITAM),
     f"{{F}} hangs flat on a {{D}} wall above a slim walnut desk in a calm home office. {LAMPU.capitalize()}, three {NOTA} and a small green plant in a white pot are on the desk, and a cream upholstered chair stands at the desk. Pale oak floor."),
    ("Bilik tidur", "24x36", C, "krim", 0, 134, "jeriji", -1,
     katil(-84, 84, 94, BOUCLE, PUTIH, PUTIH, PINK, (246, 214, 194)),
     "{F} hangs flat on a {D} wall centred high above a bed with a very low curved cream boucle headboard, with a wide band of empty wall between the headboard and the frame, fluffy white linen bedding, two white pillows, one small blush cushion and a soft peach throw across the bed, seen straight on from the foot of the bed."),
    ("Bilik tidur", "24x36", H_, "putih", -16, 128, "jeriji", -1,
     almari(-124, -86, 50, OAK, 38, 1, 2) + lampu(-104, 20, 50, 44) + katil(-78, 72, 100, OAK, PUTIH, (250, 244, 236), PINK),
     "{F} hangs flat on a {D} wall centred above a bed with a simple light oak headboard, fluffy white and cream linen bedding, two white pillows and one small blush pink cushion. A small oak nightstand with a linen shade lamp stands beside the bed."),
    ("Bilik tidur", "24x36", G, "pink", 0, 132, "jeriji", 1,
     katil(-84, 84, 92, RATTAN, PUTIH, PUTIH, KRIM, LINEN),
     "{F} hangs flat on a {D} wall centred high above a bed with a very low woven rattan headboard, with a wide band of empty wall between the headboard and the frame, crisp white bedding, two white pillows, one cream cushion and a beige linen throw, seen straight on from the foot of the bed."),
    ("Ruang tamu", "24x36", H_, "putih", 0, 110, "jeriji", 1,
     sofa(-104, 104, BOUCLE, 78, ((-66, -22, 38, PINK), (30, 70, 36, LINEN))) + permaidani(-130, 130, 104, 200),
     "{F} hangs flat on a {D} wall centred above a low cream boucle sofa in a calm modern living room. One dusty pink cushion and one linen cushion lie on the sofa, and a cream wool rug covers the pale oak floor."),
    ("Ruang tamu", "24x36", C, "krim", 16, 108, "jeriji", 1,
     almari(-66, 84, 74, OAK, 42, 4, 1) + bunga(-44, 22, 74, r=7, h=22, rx=13, ry=11) + buku(10, 24, 74, (LINEN, KRIM), 28) + lampu(58, 22, 74, 50, r=17),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak sideboard in a sunny living room. A large cream vase with a full bunch of white tulips, two {NOTA} and a ceramic lamp with a linen shade stand on the sideboard. Pale oak floor."),
    ("Gim", "24x36", H_, "putih", 0, 108, "jeriji", 1,
     gulung(-64, 26, 66, PINK) + gulung(-50, 28, 60, SAGE) + bakul(-58, 34, 21, 36) + pokok(68, 28, 0, 26, 38, (96, 132, 84), PUTIH, 34) + tikar(-46, 50, 48, 104) + dumbel(-8, 66, (170, 172, 174), 1) + dumbel(24, 72, (170, 172, 174), 1),
     "{F} hangs flat on a {D} wall in a bright calm home workout corner. One smooth sage green yoga mat lies perfectly flat on the pale oak floor with two small light grey dumbbells on it. A round rattan basket with two rolled yoga mats stands against the wall on the left and a tall leafy plant in a white pot stands on the right.", {"luas": .095, "py": .31}),
    ("Gim", "24x36", C, "pic", -15, 108, "jeriji", -1,
     bangku_kayu(-62, 58) + tuala(-34, 30, 44, (PUTIH, PINK), 34) + botol(18, 30, 44) + dumbel(-20, 64, PUTIH) + dumbel(10, 68, PUTIH) + gulung(-80, 26, 64, SAGE),
     "{F} hangs flat on a {D} wall above a low simple light oak bench in a sunny home workout corner. Two neatly folded towels and one plain sage water bottle stand on the bench, a pair of small white dumbbells lies on the pale oak floor in front of it, and one rolled sage yoga mat leans against the wall beside it.", {"luas": .10, "py": .32}),
    ("Sudut baca", "24x36", C, "sage", 16, 112, "jeriji", 1,
     lampu_lantai(-58, 30, 160) + malas(-32, 46, 14, 92) + bantal(-12, 28, 48, 34, 34, PINK) + bangku(70, 50, OAK, 48, 17) + cawan(70, 50, 48),
     "{F} hangs flat on a {D} wall above a round cream boucle armchair in a cosy reading corner. A blush cushion lies on the armchair, a slim wooden floor lamp with a linen shade stands on the left, and a small round oak side table with one cream cup stands on the right. Pale oak floor."),
    ("Sudut baca", "24x36", T, "krim", 0, 106, "jeriji", 1,
     katil_sisi(-104, 104, LINEN, ((44, 96), (246, 214, 210)), ((-92, -46, 42, PUTIH), (-56, -16, 36, PINK), (8, 50, 38, KRIM)), 42),
     "{F} hangs flat on a {D} wall centred above a low linen daybed in a cosy sunny reading corner. White, cream and blush pink cushions lean against the wall and a soft pale pink knitted throw is folded over one end of the daybed.", {"gantung": "polos"}),
    ("Dorm", "24x36", T, "putih", 0, 112, "lembut", -1,
     katil_sisi(-108, 112, (246, 218, 214), ((40, 104), PUTIH), ((-98, -50, 44, PUTIH), (-60, -18, 36, ROSE), (-22, 14, 30, KUNING)), 56),
     "{F} hangs flat on a {D} wall above the long side of a cosy single bed in a pretty college dorm room. The bed has blush pink bedding, white, pink and butter yellow pillows and a white knitted throw. A short string of small warm fairy lights hangs along the very top of the wall, far above the poster.", {"gantung": "klip"}),
    # ---------------------------------------------------------------- 18x24
    ("Pejabat", "18x24", C, "krim", 0, 102, "jeriji", 1,
     meja(-60, 60) + lampu_belajar(-46, 22, 74) + buku(30, 26, 74, (KRIM, PINK), 22) + cawan(30, 26, 79) + pokok(49, 22, 74, 9, 11, hb=11) + kerusi(-4, 72),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak desk in a bright tidy home office. A slim white desk lamp, two {NOTA} with a cream cup on top and a small green plant in a white pot are on the desk. A cream boucle desk chair is tucked in front of the desk. Pale oak floor."),
    ("Pejabat", "18x24", H_, "biru", -17, 102, "jeriji", -1,
     meja(-62, 54, PUTIH, kaki=OAK) + lampu_belajar(-52, 22, 74, HITAM, 36) + jurnal(0, 30, 74, (244, 226, 222)) + bunga(36, 24, 74, ROSE, 5, 15) + kerusi(-4, 72, RATTAN, OAKG),
     f"{{F}} hangs flat on a {{D}} wall above a white desk with light oak legs in a fresh bright home office. A slim black desk lamp, one large closed plain blush notebook without any text and {TULIP_P} are on the desk, and a woven rattan chair stands at the desk. Pale oak floor."),
    ("Pejabat", "18x24", T, "pink", 0, 102, "jeriji", 1,
     meja(-54, 54, OAK, laci=34) + buku(-32, 26, 74, (KRIM, SAGE, PUTIH), 24) + cawan(2, 24, 74, PUTIH, 4.5, 10) + bunga(36, 24, 74, r=5.5, h=17, rx=10, ry=9) + kerusi(-6, 70, BOUCLE),
     f"{{F}} hangs flat on a {{D}} wall centred above a small light oak desk in a sweet bright study corner. Three {NOTA}, one white cup and {TULIP_W} are on the desk, and a cream boucle chair with light wood legs is tucked in front of it. Pale oak floor.", {"gantung": "pita"}),
    ("Bilik tidur", "18x24", C, "krim", 14, 104, "jeriji", 1,
     almari(-26, 26, 56, OAK, 40, 1, 2) + lampu(-12, 20, 56, 38, r=12) + bunga(13, 22, 56, r=4, h=12, rx=8, ry=7) + katil(44, 200, 100, LINEN, PUTIH, PUTIH, PINK),
     f"{{F}} hangs flat on a {{D}} wall above a light oak nightstand in a calm sunny bedroom. {LAMPU.capitalize()} and {TULIP_W} stand on the nightstand, and the near side of a bed with a linen headboard and white bedding is on the right."),
    ("Bilik tidur", "18x24", G, "sage", 0, 110, "jeriji", 1,
     almari(-62, 62, 84, WALNUT, 46, 2, 3, tombol=(214, 180, 120)) + bunga(-44, 22, 84, r=5, h=14, rx=10, ry=8) + buku(26, 24, 84, (KRIM, PINK), 26) + cawan(26, 24, 89),
     f"{{F}} hangs flat on a {{D}} wall centred above a walnut chest of drawers with small brass knobs in a calm bedroom. {TULIP_W.capitalize()} and two {NOTA} with a cream cup on top stand on the chest of drawers."),
    ("Dorm", "18x24", H_, "putih", 0, 100, "lembut", -1,
     katil_sisi(-78, 78, (246, 216, 212), ((26, 74), KRIM), ((-70, -32, 38, PUTIH), (-40, -8, 32, ROSE)), 54),
     "{F} hangs flat on a {D} wall above the long side of a cosy single bed in a pretty college dorm room. The bed has blush pink bedding, one white and one pink pillow and a cream knitted throw. A short string of small warm fairy lights hangs along the very top of the wall, far above the frame."),
    ("Dorm", "18x24", C, "lavender", -14, 102, "jeriji", -1,
     meja(-60, 52, PUTIH) + lampu(-46, 22, 74, 34, r=11) + buku(28, 26, 74, KAIN, 24) + cawan(0, 26, 74, PUTIH) + kerusi(-4, 70, PINK, PUTIH),
     f"{{F}} hangs flat on a {{D}} wall above a small white desk in a pretty college dorm room. {LAMPU.capitalize()}, one white cup and three {NOTA} in pastel colours are on the desk, and a soft pink velvet chair stands at the desk. Pale oak floor."),
    ("Sudut baca", "18x24", C, "krim", 0, 108, "jeriji", -1,
     lampu_lantai(-52, 24, 152) + malas(-36, 38, 12, 88, SAGE) + bantal(-19, 19, 48, 32, 32, KRIM) + bangku(57, 44, OAK, 48, 15) + cawan(57, 44, 48),
     "{F} hangs flat on a {D} wall centred above a sage green velvet armchair in a cosy reading corner. A cream cushion lies on the armchair, a slim wooden floor lamp with a linen shade stands on the left and a small round oak side table with one cream cup stands on the right. Pale oak floor.", {"px": .55, "luas": .10}),
    ("Sudut baca", "18x24", G, "kuning", 17, 106, "jeriji", 1,
     malas(-40, 34, 14, 86, RATTAN) + bantal(-22, 18, 48, 34, 34, PUTIH) + pokok(56, 34, 0, 20, 34, (96, 132, 84), PUTIH, 30),
     "{F} hangs flat on a {D} wall above a natural rattan armchair in a sunny reading corner. A white linen cushion lies on the armchair and a tall leafy plant in a white pot stands beside it. Pale oak floor."),
    ("Gim", "18x24", H_, "putih", 0, 100, "jeriji", 1,
     bangku_kayu(-62, 26) + tuala(-38, 30, 44, (PUTIH, PINK), 30) + dumbel(4, 32, (170, 172, 174), 44, .95) + gulung(42, 24, 66, SAGE),
     "{F} hangs flat on a {D} wall centred above a low simple light oak bench in a bright small home gym. Two neatly folded towels lie on the left of the bench and one small light grey dumbbell lies on the right. One rolled sage green yoga mat stands upright against the wall on the right beside the bench."),
    ("Gim", "18x24", T, "pic", 0, 90, "jeriji", 1,
     bulat(-34, 27, 50, 27, 27, PINK) + gulung(40, 24, 62, SAGE) + gulung(53, 26, 56, PUTIH) + bakul(46, 32, 18, 32) + tikar(-10, 80, 62, 108, SAGE),
     "{F} hangs flat on a {D} wall in a sunny pilates corner at home. One smooth matte pink exercise ball stands on the floor on the left, a round rattan basket with two rolled mats stands on the right, and a sage green mat lies perfectly flat on the pale oak floor.", {"gantung": "polos", "luas": .085, "py": .31}),
    ("Ruang tamu", "18x24", C, "greige", 0, 104, "jeriji", -1,
     meja(-62, 62, OAK, 78, 34) + lampu(-46, 18, 78, 42, r=13) + bunga(44, 17, 78, r=5, h=15, rx=10, ry=8) + buku(4, 18, 78, (KRIM, LINEN), 22),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim light oak console table in a warm living room. {LAMPU.capitalize()}, two {NOTA} and {TULIP_W} stand on the console table. Pale oak floor."),
    # ---------------------------------------------------------------- 16x20
    ("Pejabat", "16x20", C, "pink", 15, 100, "jeriji", 1,
     meja(-46, 56) + bunga(-26, 24, 74, r=5, h=15) + jurnal(14, 28, 74) + cawan(42, 28, 74) + bangku(8, 74, BOUCLE, 47, 20),
     f"{{F}} hangs flat on a {{D}} wall above a light oak desk in a sweet bright home office. {TULIP_W.capitalize()}, one large closed plain beige notebook without any text and one cream cup are on the desk, and a small round cream boucle stool stands in front of it. Pale oak floor."),
    ("Pejabat", "16x20", H_, "greige", 0, 100, "jeriji", 1,
     meja(-56, 56, OAKG, kaki=HITAM) + buku(-34, 26, 74, (KRIM, PUTIH), 24) + cawan(-34, 26, 79) + lampu_belajar(44, 22, 74, HITAM, arah=-1) + kerusi(2, 72, KRIM, HITAM),
     f"{{F}} hangs flat on a {{D}} wall centred above an oak desk with slim black legs in a calm home office. Two {NOTA} with a cream cup on top and a slim black desk lamp are on the desk, and a cream upholstered chair is tucked in front of it. Pale oak floor."),
    ("Pejabat", "16x20", T, "putih", 0, 100, "jeriji", 1,
     meja(-70, 70) + buku(-34, 26, 74, (PINK, (240, 214, 208)), 26) + bunga(36, 24, 74, (236, 214, 178), 5, 17, KRIM, 9, 8),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak desk. Two {NOTA} in blush pink lie on the left and a small cream vase with a few dried flowers stands on the right.", {"gantung": "klip"}),
    ("Bilik tidur", "16x20", G, "sage", 0, 100, "jeriji", 1,
     almari(-27, 23, 56, WALNUT, 40, 1, 2, tombol=(214, 180, 120)) + bulat(-12, 69, 20, 11, 11, (253, 246, 230)) + b(-12, 56, 20, [(-5, 0), (5, 0), (4, 4), (-4, 4)], (206, 172, 112)) + cawan(10, 22, 56) + katil(38, 190, 98, LINEN, PUTIH, PUTIH, SAGE),
     "{F} hangs flat on a {D} wall above a small walnut nightstand in a calm bedroom. A round frosted glass globe lamp on a small brass base and one cream cup stand on the nightstand, and the near side of a bed with a linen headboard and white bedding is on the right."),
    ("Bilik tidur", "16x20", C, "pic", -15, 106, "jeriji", -1,
     almari(-60, 50, 82, PUTIH, 46, 2, 3) + bunga(-46, 22, 82, ROSE, 5, 14, KRIM, 9, 8) + buku(14, 24, 82, (KRIM, PINK), 24) + cawan(14, 24, 87),
     f"{{F}} hangs flat on a {{D}} wall above a white chest of drawers with small wooden knobs in a sunny bedroom. A cream vase with a full bunch of pink tulips and two {NOTA} with a cream cup on top stand on the chest of drawers."),
    ("Dorm", "16x20", C, "putih", 0, 98, "jeriji", 1,
     katil_sisi(-72, 72, PUTIH, ((22, 66), (250, 226, 196)), ((-66, -30, 38, ROSE), (-38, -6, 32, KAIN[0]), (-12, 18, 28, KUNING)), 52),
     "{F} hangs flat on a {D} wall above the long side of a cosy single bed in a sunny college dorm room. The bed has white bedding, pink, lavender and butter yellow pillows and a soft peach knitted throw."),
    ("Dorm", "16x20", T, "krim", 0, 100, "jeriji", -1,
     meja(-52, 52, PUTIH) + lampu(-36, 22, 74, 38) + buku(8, 26, 74, KAIN, 22) + pokok(38, 22, 74, 8, 10, hb=10) + kerusi(0, 70, PINK, PUTIH),
     f"{{F}} hangs flat on a {{D}} wall centred above a small white desk in a pretty college dorm room. {LAMPU.capitalize()}, three {NOTA} in pastel colours and a small green plant in a white pot are on the desk, and a soft pink chair is tucked in front of it.", {"gantung": "pita"}),
    ("Sudut baca", "16x20", C, "pink", 0, 94, "jeriji", 1,
     bangku_kayu(-56, 56, 40, 6, 46) + k(-54, 54, 40, 46, 7, 46, KRIM, 4) + bantal(-50, -16, 45, 32, 9, PUTIH) + bantal(-24, 8, 45, 26, 16, (236, 200, 186)) + k(18, 48, 46, 56, 12, 40, LINEN, 4),
     "{F} hangs flat on a {D} wall centred above a low light oak bench in a cosy sunny reading corner. The bench has a cream seat pad, one white and one peach cushion lean against the wall, and a folded beige blanket lies on the right. Pale oak floor."),
    ("Sudut baca", "16x20", H_, "putih", 16, 104, "jeriji", 1,
     bangku(-34, 42, OAK, 50, 16) + cawan(-34, 42, 50) + malas(-12, 62, 12, 86) + bantal(6, 44, 48, 32, 32, SAGE),
     "{F} hangs flat on a {D} wall above a round cream boucle armchair in a cosy reading corner. A sage green cushion lies on the armchair and a small round oak side table with one cream cup stands beside it. Pale oak floor."),
    ("Gim", "16x20", C, "biru", 0, 118, "jeriji", 1,
     rak(-50, 50, 92, OAK, 26) + tuala(-26, 13, 92, (PUTIH, SAGE), 30) + botol(8, 13, 92, PINK, 3.4, 18) + dumbel(34, 8, (170, 172, 174), 92, .8) + gulung(-42, 24, 60, PINK) + gulung(-28, 26, 54, SAGE) + bakul(-35, 30, 18, 30),
     "{F} hangs flat on a {D} wall centred above a light oak wall shelf in a fresh bright home workout corner. Two neatly folded towels, one plain pink water bottle and a small light grey dumbbell are on the shelf. Below the shelf a round rattan basket with two rolled yoga mats stands on the floor."),
    ("Sudut kopi", "16x20", G, "krim", 0, 130, "jeriji", 1,
     kabinet(-90, 90, 88, OAK, PUTIH) + mesin(-48, 28, 92) + cawan(12, 30, 92, PUTIH, 4.5, 8) + cawan(24, 34, 92, PUTIH, 4.5, 8) + bunga(44, 26, 92, r=5, h=14),
     f"{{F}} hangs flat on a {{D}} wall above a kitchen coffee corner. A small low cream espresso machine stands at the far left of a white stone counter, well below and to the left of the frame, two white ceramic cups and {TULIP_W} stand on the right, and light oak cabinets are below the counter."),
    ("Meja solek", "16x20", C, "pink", 0, 102, "jeriji", -1,
     meja(-50, 50, PUTIH, 76, 44, laci=94) + bunga(-32, 20, 76, PUTIH, 5, 14) + bekas(18, 22, 76, (240, 200, 194), 5.4, 10) + cawan(35, 20, 76, PUTIH, 4, 9) + bangku(0, 66, PINK, 46, 20),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim white vanity table in a romantic feminine bedroom. {TULIP_W.capitalize()}, one small round blush ceramic jar with a lid and one white cup are on the table, and a soft pink velvet stool stands in front of it."),
    # ---------------------------------------------------------------- 11x14
    ("Pejabat", "11x14", C, "putih", 0, 98, "jeriji", 1,
     meja(-70, 70) + lampu(-34, 22, 74, 36, r=11) + buku(20, 26, 74, (PINK, KRIM), 22) + cawan(20, 26, 79),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak desk. {LAMPU.capitalize()} stands on the left and two {NOTA} with a cream cup on top lie on the right."),
    ("Pejabat", "11x14", H_, "sage", -16, 96, "jeriji", -1,
     meja(-70, 60, PUTIH) + jurnal(-10, 28, 74, (222, 226, 210)) + pokok(24, 22, 74, 8, 10, hb=10) + cawan(-32, 26, 74),
     "{F} hangs flat on a {D} wall above a white desk. One cream cup, one large closed plain sage notebook without any text and a small green plant in a white pot are on the desk."),
    ("Pejabat", "11x14", T, "pic", 0, 98, "jeriji", -1,
     rak(-46, 46, 80, OAK, 28) + bunga(-26, 14, 80, r=5, h=14) + buku(22, 15, 80, (KRIM, SAGE), 22) + bangku(4, 62, BOUCLE, 46, 18),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak floating desk shelf. {TULIP_W.capitalize()} stands on the left and two {NOTA} lie on the right, and a small round cream boucle stool stands below.", {"gantung": "polos"}),
    ("Bilik tidur", "11x14", G, "krim", 0, 104, "jeriji", 1,
     almari(-28, 22, 56, OAK, 40, 1, 2) + lampu(-14, 20, 56, 40, r=12) + buku(9, 24, 56, (KRIM, PINK), 18) + katil(34, 180, 96, BOUCLE, PUTIH, PUTIH, PINK),
     f"{{F}} hangs flat on a {{D}} wall above a light oak nightstand in a calm sunny bedroom. {LAMPU.capitalize()} and two small {NOTA} are on the nightstand, and the near side of a bed with a cream boucle headboard and white bedding is on the right."),
    ("Bilik tidur", "11x14", C, "lavender", 15, 100, "jeriji", 1,
     almari(-24, 30, 60, PUTIH, 40, 1, 2) + bunga(-6, 20, 60, ROSE, 5, 14, PUTIH, 9, 8) + cawan(17, 24, 60),
     f"{{F}} hangs flat on a {{D}} wall above a white nightstand with small wooden knobs in a dreamy bedroom. {TULIP_P.capitalize()} and one cream cup stand on the nightstand."),
    ("Dorm", "11x14", C, "pink", 0, 92, "jeriji", 1,
     katil_sisi(-64, 64, PUTIH, None, ((-46, -12, 34, PUTIH), (-20, 12, 28, ROSE), (12, 44, 34, KRIM)), 50),
     "{F} hangs flat on a {D} wall above the long side of a cosy single bed in a pretty college dorm room. The bed has white bedding and white, pink and cream pillows leaning against the wall."),
    ("Dorm", "11x14", T, "putih", 0, 96, "jeriji", 1,
     meja(-64, 64, PUTIH) + buku(-24, 26, 74, KAIN, 22) + cawan(6, 24, 74, PINK, 4.4, 10) + pokok(28, 22, 74, 8, 10, hb=10),
     f"{{F}} hangs flat on a {{D}} wall centred above a small white desk in a sunny college dorm room. Three {NOTA} in pastel colours, one pink cup and a small green plant in a white pot are on the desk.", {"gantung": "pita"}),
    ("Dorm", "11x14", H_, "kuning", 14, 100, "jeriji", 1,
     rak(-38, 44, 84, PUTIH, 22) + pokok(-22, 11, 84, 7, 9, hb=9) + buku(20, 11, 84, KAIN, 20) + cawan(3, 11, 84, PUTIH),
     f"{{F}} hangs flat on a {{D}} wall above a white wall shelf in a cheerful dorm room. A small green plant in a white pot, one white cup and three {NOTA} in pastel colours are on the shelf."),
    ("Sudut baca", "11x14", C, "greige", 0, 102, "jeriji", -1,
     lampu_lantai(-44, 24, 146) + malas(-18, 58, 12, 86) + bantal(4, 38, 48, 32, 32, PINK),
     "{F} hangs flat on a {D} wall above a round cream boucle armchair in a cosy reading corner. A blush cushion lies on the armchair and a slim wooden floor lamp with a linen shade stands on the left, well away from the frame.", {"px": .57}),
    ("Gim", "11x14", H_, "putih", 0, 94, "jeriji", 1,
     bangku_kayu(-60, 60, 72, 4, 40) + tuala(-22, 22, 72, (PUTIH, PINK), 28) + dumbel(8, 18, (170, 172, 174), 72, .85) + dumbel(28, 22, (170, 172, 174), 72, .85),
     "{F} hangs flat on a {D} wall centred above a simple light oak table in a bright home workout corner. Two neatly folded towels lie on the left and a pair of small light grey dumbbells lies on the right."),
    ("Sudut kopi", "11x14", C, "putih", 0, 116, "jeriji", 1,
     kabinet(-80, 80, 87, PUTIH, OAK) + mesin(-37, 26, 91) + cawan(8, 30, 91, PUTIH) + cawan(18, 34, 91, KRIM) + pokok(33, 22, 91, 7, 9, hb=9),
     "{F} hangs flat on a {D} wall above a sunny kitchen coffee corner. A small cream espresso machine stands on the left of a light oak counter, and two ceramic cups and a small green plant in a white pot stand on the right. White cabinets are below the counter."),
    ("Meja solek", "11x14", G, "pic", 0, 98, "jeriji", -1,
     meja(-60, 60, WALNUT, 76, 44) + bunga(-31, 20, 76, (250, 240, 228), 4.5, 11, KRIM, 8, 7) + bekas(14, 22, 76, (240, 204, 196), 4.8, 9) + cawan(30, 20, 76, KRIM, 3.8, 8),
     "{F} hangs flat on a {D} wall centred above a slim walnut vanity table in a romantic bedroom. A cream vase with a full bunch of white roses, one small round blush ceramic jar with a lid and one small cream cup are on the table."),
    # ---------------------------------------------------------------- 8x10
    ("Pejabat", "8x10", C, "krim", 0, 94, "jeriji", 1,
     meja(-70, 70) + buku(-20, 26, 74, (PINK, KRIM), 18) + cawan(-20, 26, 79) + bunga(23, 22, 74, r=3.6, h=9, rx=6, ry=5),
     f"{{F}} hangs flat on a {{D}} wall centred above a light oak desk. Two small {NOTA} with a cream cup on top lie on the left and a small white vase with white tulips stands on the right."),
    ("Pejabat", "8x10", H_, "putih", 15, 94, "jeriji", 1,
     meja(-50, 70) + cawan(-22, 22, 74, PUTIH) + jurnal(10, 26, 74, LINEN, 24),
     "{F} hangs flat on a {D} wall above a light oak desk. One white cup stands on the left and one closed plain beige notebook without any text lies on the desk."),
    ("Pejabat", "8x10", T, "sage", 0, 94, "jeriji", 1,
     meja(-70, 70, PUTIH) + pokok(-21, 22, 74, 7, 8, hb=8) + cawan(18, 24, 74),
     "{F} hangs flat on a {D} wall centred above a white desk. A small green plant in a white pot stands on the left and one cream cup stands on the right.", {"gantung": "klip"}),
    ("Bilik tidur", "8x10", C, "putih", 0, 86, "jeriji", -1,
     almari(-34, 34, 56, OAK, 40, 1, 2) + lampu(-26, 20, 56, 32, r=8.5) + cawan(18, 22, 56),
     f"{{F}} hangs flat on a {{D}} wall above a light oak nightstand in a calm sunny bedroom. {LAMPU.capitalize()} stands on the left beside the frame without touching it and one cream cup stands on the right."),
    ("Bilik tidur", "8x10", G, "pink", -15, 88, "jeriji", -1,
     almari(-32, 30, 58, WALNUT, 40, 1, 2, tombol=(214, 180, 120)) + bunga(-15, 20, 58, r=4, h=11, rx=7, ry=6) + buku(13, 23, 58, (KRIM, PUTIH), 18),
     f"{{F}} hangs flat on a {{D}} wall above a small walnut nightstand in a romantic bedroom. A small white vase with white tulips and two small {NOTA} are on the nightstand."),
    ("Bilik tidur", "8x10", H_, "biru", 0, 102, "jeriji", 1,
     almari(-60, 60, 82, PUTIH, 44, 2, 3) + bunga(-25, 20, 82, ROSE, 3.6, 9, PUTIH, 6, 5) + cawan(18, 22, 82, KRIM),
     "{F} hangs flat on a {D} wall centred above a white chest of drawers in a fresh bright bedroom. A small white vase with pink tulips stands on the left and one cream cup stands on the right."),
    ("Dorm", "8x10", C, "lavender", 0, 97, "jeriji", 1,
     meja(-44, 44, PUTIH) + bunga(-23, 20, 74, (250, 246, 238), 3.6, 9, PUTIH, 6, 5) + cawan(0, 26, 74, PUTIH, 3.8, 7) + buku(21, 22, 74, KAIN, 17),
     f"{{F}} hangs flat on a {{D}} wall centred above a small white desk in a bright pretty college dorm room full of morning light. A small white vase with fresh white tulips stands on the left, one white cup stands in the middle and three small {NOTA} in pastel colours lie on the right of the desk."),
    ("Dorm", "8x10", T, "pink", 0, 94, "jeriji", -1,
     rak(-32, 32, 78, OAK, 18) + pokok(-19, 9, 78, 6, 7, hb=7) + cawan(2, 9, 78, PUTIH, 3.6, 7) + buku(19, 9, 78, KAIN[:2], 14),
     f"{{F}} hangs flat on a {{D}} wall centred above a small light oak wall shelf in a pretty dorm room. A small green plant in a white pot, one white cup and two small {NOTA} in pastel colours are on the shelf.", {"gantung": "pita"}),
    ("Sudut baca", "8x10", C, "teduh", 15, 84, "jeriji", 1,
     bangku(-8, 30, OAK, 56, 18) + cawan(-8, 30, 56) + malas(20, 92, 12, 84),
     "{F} hangs flat on a {D} wall above a small round oak side table in a cosy reading corner. One cream cup stands on the side table and the arm of a round cream boucle armchair is on the right."),
    ("Sudut kopi", "8x10", G, "greige", 0, 112, "jeriji", 1,
     kabinet(-70, 70, 88, PUTIH, OAK) + cawan(-20, 28, 92, PUTIH, 4.2, 8) + cawan(-20, 28, 100, PUTIH, 4.2, 8) + bunga(24, 24, 92, r=3.6, h=9, rx=6, ry=5),
     "{F} hangs flat on a {D} wall centred above a light oak kitchen counter in a sunny coffee corner. Two stacked white ceramic cups stand on the left and a small white vase with white tulips stands on the right."),
    ("Meja solek", "8x10", C, "putih", 0, 96, "jeriji", -1,
     meja(-60, 60, PUTIH, 76, 44) + bunga(-24, 20, 76, ROSE, 3.6, 9, PUTIH, 6, 5) + bekas(17, 21, 76, (240, 204, 196), 4.4, 8),
     "{F} hangs flat on a {D} wall centred above a slim white vanity table in a romantic feminine bedroom. A small white vase with pink roses stands on the left and one small round blush ceramic jar with a lid stands on the right."),
    ("Ruang tamu", "8x10", H_, "krim", 0, 98, "jeriji", 1,
     meja(-60, 60, OAK, 78, 34) + buku(-18, 16, 78, (LINEN, KRIM, PINK), 20) + pokok(19, 15, 78, 7, 8, hb=8),
     f"{{F}} hangs flat on a {{D}} wall centred above a slim light oak console table. Three small {NOTA} lie on the left and a small green plant in a white pot stands on the right."),
]
