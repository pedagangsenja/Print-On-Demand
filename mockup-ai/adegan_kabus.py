"""Ujian gaya cahaya keemasan berkabus (K01-K06, 28 Dis 2026): matahari rendah dari sisi, kabus nipis, emas hangat, hijau tua.

Gaya cahaya sahaja; tiada gambar rujukan sesiapa diberi kepada model. Kabus berada di luar tingkap dan pada latar bilik,
bukan di hadapan poster. Baris sama seperti adegan_jauh.py; poster 13-17% gambar supaya tajuk masih terbaca.
"""
import jauh
from jauh import BOUCLE, HIJAU, KRIM, LINEN, OAK, OAKG, PUTIH, WALNUT, almari, bangku, bantal, bunga, cawan, k, katil_sisi, malas, meja, pokok
from adegan_jauh import C, G, H_, NOTA, bangku_kayu

jauh.WARNA.update({
    "hutan": ((66, 86, 68), "deep forest green", "Hijau"), "lumut": ((116, 118, 80), "muted moss green", "Hijau"),
    "madu": ((214, 180, 132), "warm honey beige plaster", "Coklat muda"), "gading": ((232, 214, 182), "warm ivory plaster", "Krim"),
})
TERA, TAN, PAKIS = (176, 112, 78), (168, 112, 72), (70, 98, 58)
KAYU = "Aged warm wooden plank floor."
LANTAI = (150, 108, 72)
KACA = [(38, 60, 42), (66, 92, 60), (122, 134, 82), (218, 190, 118)]  # bawah ke atas: pokok hijau tua -> kabus emas
LUAS = {"24x36": .165, "18x24": .150, "16x20": .130}
TONA = ((.80, .79, .74), (1.10, 1.02, .86))  # bilik teduh, jalur matahari emas
SISI = "Outside the window stands a dense forest of dark deep green trees, layer behind layer, fading into glowing golden morning mist, with soft sun rays slanting between the trunks."
CAHAYA = {
    1: "Very low golden early morning sun comes from the left side. Wide soft sunbeams are clearly visible in a thin golden haze in the corner and along the floor of the room, and the light lays one long warm amber window patch across the wall, the poster and the furniture.",
    -1: "Very low golden early morning sun comes from the right side. Wide soft sunbeams are clearly visible in a thin golden haze in the corner and along the floor of the room, and the light lays one long warm amber window patch across the wall, the poster and the furniture.",
}
GAYA = ("Cinematic fine art interior photograph that feels like a living painting: rich deep greens, amber gold sunlight, long soft shadows, luminous misty depth, gentle contrast, real material texture. "
        "The air in front of the poster is perfectly clear, so the white paper stays bright, clean and sharp. 35mm lens, crisp detail.")

_A = [
    ("Ruang tamu", "24x36", C, "gading", 18, 92, "jeriji", 1,
     bangku_kayu(-48, 58, 44, 6, 44, OAKG) + bantal(-40, -6, 44, 30, 9, (112, 124, 84)) + pokok(34, 24, 44, 14, 13, PAKIS, TERA, 14),
     f"{{F}} hangs flat on a {{D}} wall above a simple rustic oak bench in a quiet garden room. One moss green linen cushion leans against the wall on the bench and a small leafy fern in a terracotta pot stands on the right end of the bench. {SISI} {KAYU}", {"tepi": .25, "px": .60}),
    ("Ruang tamu", "18x24", H_, "hutan", 0, 112, "jeriji", 1,
     almari(-56, 56, 74, WALNUT, 42, 3, 1) + bunga(-40, 20, 74, (138, 152, 104), 6, 16, KRIM, 13, 13) + cawan(34, 22, 74, KRIM),
     f"{{F}} hangs flat on a {{D}} wall centred above a low walnut sideboard in a calm living room. A cream ceramic vase with fresh green eucalyptus stems stands on the left and one cream cup stands on the right. All drawers and doors are plain without text. {KAYU}"),
    ("Sudut baca", "24x36", G, "lumut", -18, 114, "jeriji", -1,
     malas(-50, 26, 14, 90, TAN, 74) + bantal(-28, 6, 46, 26, 32, KRIM) + bangku(50, 48, OAKG, 48, 16) + cawan(50, 48, 48, KRIM),
     f"{{F}} hangs flat on a {{D}} wall above a tan leather armchair in a peaceful reading corner. One cream linen cushion lies on the armchair and a small round wooden side table with one cream cup stands beside it. The armchair is low and stays well below the frame, with a wide band of empty wall between them. {SISI} {KAYU}", {"mata": 134., "tepi": .75, "px": .40}),
    ("Pejabat", "18x24", C, "madu", 18, 108, "jeriji", 1,
     meja(-50, 62, OAKG) + k(-24, 4, 74, 76.4, 16, 36, LINEN) + cawan(27, 24, 74, KRIM, 4.6, 8),
     f"{{F}} hangs flat on a {{D}} wall above a simple rustic oak desk with four straight legs in a quiet study. One large closed plain linen notebook without any text and one cream ceramic cup are on the desk. {SISI} {KAYU}", {"tepi": .25, "px": .60}),
    ("Bilik tidur", "24x36", C, "hutan", -18, 102, "jeriji", -1,
     katil_sisi(-100, 34, LINEN, ((-10, 30), TAN), ((-70, -30, 36, KRIM), (-38, -4, 30, (124, 132, 92))), 40),
     f"{{F}} hangs flat on a {{D}} wall above the long side of a low simple linen daybed in a calm bedroom corner. One cream and one olive green linen cushion lean against the wall and a folded caramel wool throw lies over one end of the daybed. The daybed has no headboard and stays well below the frame, with a band of empty wall between them. {SISI} {KAYU}", {"tepi": .75, "px": .40}),
    ("Dapur dan kopi", "16x20", H_, "gading", -18, 112, "jeriji", -1,
     meja(-56, 46, WALNUT, 76, 48) + cawan(8, 26, 76, KRIM, 4.6, 8) + bunga(-34, 20, 76, (138, 152, 104), 5, 14, (190, 160, 124), 10, 10),
     f"{{F}} hangs flat on a {{D}} wall above a simple walnut table with four straight legs in a quiet morning coffee corner. A stoneware vase with fresh green stems and one cream cup with coffee stand on the table. {SISI} {KAYU}", {"tepi": .75, "px": .40}),
]


def _satu(i, r):
    pil = {"luas": LUAS[r[1]], "py": .37, "lantai": LANTAI, "tingkap": (10, 150, 84, 250), **(r[10] if len(r) > 10 else {})}
    x = jauh._bilik(f"K{i:02d}", *r[:10], pil)
    p = x["p"].replace(jauh.SINAR["jeriji", r[7]], CAHAYA[r[7]]).replace(jauh.GAYA.replace("{L}", "35mm"), GAYA)
    p = p.replace("stays small in the picture, exactly", "keeps its size in the picture, exactly")
    assert GAYA in p and CAHAYA[r[7]] in p
    x.update(p=p, tona=TONA, kaca=KACA)
    return x


S = {f"K{i:02d}": _satu(i, r) for i, r in enumerate(_A, 1)}


def arahan(no):
    return S[no]["p"]


def jana(p, emb, no, benih):
    return jauh.jana(p, emb, jauh.lakaran(S[no], benih), benih, 3, 4, 480)


if __name__ == "__main__":
    import sys
    from PIL import Image
    T_ = Image.new("RGB", (6 * 324, 480), "white")
    for i, n in enumerate(S):
        T_.paste(jauh.lakaran(S[n], 1, 1)[0].resize((320, 480)), (i * 324, 0))
    T_.save(sys.argv[1], quality=88)
