""""Rumah hangat": bilik umum ikut 11 ciri 50 gambar bintang pemilik (24 Dis 2026).

Tingkap nampak di tepi, jeriji cahaya jatuh atas dinding DAN poster, dinding putih/beige, lantai kayu, perabot nampak separuh,
kontras kuat, putih hangat (hangat b sekitar 7 hingga 12, bukan kelabu dan bukan kuning pekat); tiada buku bertulisan. bina() -> {"G<31-37><varian>": baris seperti gaya.bina()}.
"""
import itertools
import random

import arahan
from gaya import KANAN, KIRI, LURUS, SAIZ_GAMBAR
from varian import RENDAH_KANAN, RENDAH_KIRI

GAYA = ("Lovely, inviting, feminine editorial interior photograph of a real lived-in home. Strong warm golden morning sunlight with bright highlights and soft warm shadows, "
        "cosy creamy whites, natural honey wood, 35mm lens, crisp detail.")
CAHAYA = ("Strong low sunlight streams in from the {t} side through a paned window and throws crisp diagonal window bar shadows across the wall and across the blank paper, "
          "with bright sunlit patches between them. The frame casts a long soft shadow on the wall.")
TINGKAP = " A tall white paned window with a thin sheer white curtain is partly visible at the far {t} edge of the picture."
PUTIH, HANGAT, PANEL, BEIGE, GREIGE, PINK = (("clean white", (243, 238, 229)), ("warm white", (243, 235, 222)), ("white wall with classic French panel moulding", (242, 236, 226)),
                                             ("light beige", (233, 219, 199)), ("warm pale greige", (229, 220, 207)), ("soft blush pink", (234, 206, 198)))
TULANG, PAPAN, PUCAT = ("light oak herringbone floor", (206, 172, 132)), ("light oak plank floor", (210, 178, 138)), ("pale wood plank floor", (222, 200, 172))
LANTAI = "{F} stands on the {l} and leans back on the {d}."
# no: nama, tempat, ayat, dinding, permukaan, benda di sisi {s} (bertentangan tingkap), tingkap nampak?, paras
V = {
    31: ("Ruang tamu hangat", "hangat-tamu", LANTAI, [PUTIH, HANGAT, PANEL, BEIGE, PINK], [TULANG, PAPAN, PUCAT],
         [x + " is partly visible at the far {s} edge of the picture, behind the frame, with a clear gap from it." for x in ("A cream linen sofa with a knitted throw", "A light armchair with a beige cushion", "A low rattan cabinet with a leafy plant on it", "A low round wooden table with a small white ceramic vase")], True, .85),
    32: ("Bilik tidur hangat", "hangat-tidur", LANTAI, [PUTIH, HANGAT, PANEL, GREIGE, PINK], [PAPAN, PUCAT, TULANG],
         [x + " is partly visible at the far {s} edge of the picture, behind the frame, with a clear gap from it." for x in ("The corner of a low bed with rumpled white linen bedding", "The corner of a bed with white bedding and a dusty pink knitted throw", "A small wooden bedside table with a ceramic lamp")], True, .85),
    33: ("Sudut kosong, cahaya tingkap", "hangat-kosong", LANTAI, [PUTIH, HANGAT, PANEL, BEIGE, GREIGE], [TULANG, PAPAN, PUCAT], ["The rest of the room is empty and calm.", "The edge of a soft cream wool rug lies flat on the floor at the very bottom of the picture."], True, .86),
    34: ("Bunga dan pokok di lantai", "hangat-bunga", LANTAI, [PUTIH, HANGAT, PANEL, BEIGE], [TULANG, PAPAN, PUCAT],
         [x + " at the far {s} edge of the picture, with a clear gap from the frame." for x in ("A glass vase of pink peonies stands on a small round wooden stool", "A leafy green plant in a terracotta pot stands on the floor", "A round white ceramic vase with pink peonies stands on the floor", "A tall ceramic vase with cream pampas grass stands on the floor", "A small olive tree in a woven basket stands on the floor")], True, .85),
    35: ("Atas almari dan konsol", "hangat-almari", "{F} stands on top of a {l} and leans back on the {d}.", [PUTIH, HANGAT, BEIGE, GREIGE], [("light oak chest of drawers", (212, 182, 144)), ("white painted sideboard", (240, 238, 234)), ("light wood console table", (214, 184, 148))],
         [x + " at the far {s} edge of the picture, with a clear gap from the frame." for x in ("A small ceramic vase with dried flowers stands", "A clear glass vase with green leafy branches stands", "A white vase with cream pampas grass stands", "A round ceramic table lamp with a linen shade stands")], True, .83),
    36: ("Dapur dan ruang makan", "hangat-dapur", "{F} stands on a {l} and leans back on the {d}.", [PUTIH, HANGAT], [("white kitchen counter", (240, 238, 234)), ("light oak dining table", (212, 178, 136)), ("white marble counter", (238, 236, 232))],
         [x + " at the far {s} edge of the picture, with a clear gap from the frame." for x in ("Two small white pots with green herbs stand", "A small ceramic jug with white wildflowers stands", "A wooden bowl of lemons stands", "Two glass jars with wooden lids stand")], True, .84),
    37: ("Dinding panel klasik, bunga", "hangat-panel", LANTAI, [PANEL], [TULANG, PUCAT],
         [x + " at the far {s} edge of the picture, with a clear gap from the frame." for x in ("A white ceramic vase of pale pink roses stands on a small wooden stool", "A white vase with blossom branches stands on the floor", "An elegant cream upholstered chair is partly visible", "A tall leafy plant in a white pot stands on the floor")], True, .85),
}
SUDUT = [("lurus", LURUS), ("kiri", KIRI), ("lurus", LURUS), ("kanan", KANAN), ("rendah", RENDAH_KIRI), ("rendah", RENDAH_KANAN)]


def bina(setiap=30):
    semua, saiz = {}, list(arahan.SAIZ)
    for no, (nama, tempat, ayat, dinding, permukaan, benda, nampak, paras) in V.items():
        r = random.Random(no)
        gab = list(itertools.product(dinding, permukaan, benda))
        r.shuffle(gab)
        b = ["kayu cerah"] * 19 + ["hitam"] * 7 + ["kayu gelap"] * 4
        r.shuffle(b)
        for v in range(setiap):
            d, l, isi = gab[v % len(gab)]
            kod, sk = SUDUT[(v + v // 6) % 6]
            s = saiz[(v + v // 5) % 5]
            # tingkap di sisi kamera menghadap; benda di sisi satu lagi
            t = "left" if kod == "kanan" or (kod == "rendah" and "right side" in sk) else "right" if kod != "lurus" else r.choice(("left", "right"))
            ds = d[0] if d[0].startswith("white wall") else d[0] + " wall"
            isi = isi.format(s="right" if t == "left" else "left")
            p = " ".join([ayat.format(F=arahan.BINGKAI[b[v]], l=l[0], d=ds) + TINGKAP.format(t=t), isi, sk, CAHAYA.format(t=t), arahan.KERTAS,
                          f"Tall portrait frame in {arahan.SAIZ[s][1]} proportions, very thin slim frame profile.", SAIZ_GAMBAR, GAYA])
            semua[f"G{no}{v + 1:02d}"] = dict(nama=nama, tempat=tempat, bingkai=b[v], saiz=s, sudut=kod, cahaya="jendela", p=p, warna=(d[1], l[1], paras), cy=None, pusing=None, corak="matahari", tingkap=t)
    return semua
