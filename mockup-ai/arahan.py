"""Bina 1,000 arahan gambar mockup (40 tempat x 5 cahaya x 5 sudut) -> arahan.json.

Setiap arahan = bilik + bingkai nipis berisi kertas putih kosong; poster sebenar ditampal kemudian.
"""
import json
import random

# (kod, kumpulan saiz, permukaan, latar, benda tepi [2-3 pilihan]); {F} = bingkai
TEGAK = [
    ("lantai-herringbone", "besar", "{F} stands on a pale oak herringbone floor and leans back on a warm white wall", ["a cream ceramic vase with dried pampas stands on the floor at the far {S} edge", "a small round white vase with pale pink tulips stands on the floor at the far {S} edge", ""]),
    ("lantai-pink", "besar", "{F} stands on a pale oak floor and leans back on a soft blush pink plaster wall", ["a small round white vase with pale pink tulips stands on the floor at the far {S} edge", "a cream ceramic vase with one dried stem stands at the far {S} edge", ""]),
    ("lantai-linen", "besar", "{F} stands on a light wood floor and leans back on a smooth oat-beige wall", ["part of a cream boucle armchair is visible at the far {S} edge", "a woven basket with a soft cream throw sits at the far {S} edge", ""]),
    ("lantai-terakota", "besar", "{F} stands on a pale limewashed floor and leans back on a pale peach plaster wall", ["a white pitcher with fresh daisies stands at the far {S} edge", "a peach ceramic vase with dried grass stands at the far {S} edge", ""]),
    ("lantai-sage", "besar", "{F} stands on a light oak floor and leans back on a very pale sage green wall", ["a cream vase with white ranunculus stands at the far {S} edge", "a small olive tree in a cream pot is partly visible at the far {S} edge", ""]),
    ("lantai-permaidani", "besar", "{F} stands on a cream wool rug and leans back on a warm white wall", ["a round cream floor cushion is partly visible at the far {S} edge", "a cream ceramic vase with dried branches stands at the far {S} edge", ""]),
    ("lantai-panel", "besar", "{F} stands on a pale oak floor and leans back on a cream wall with simple classic panel moulding", ["a bunch of pink peonies in a glass vase stands on the floor at the far {S} edge", "part of a cream linen armchair is visible at the far {S} edge", ""]),
    ("lantai-lavender", "besar", "{F} stands on a pale wood floor and leans back on a very pale lavender wall", ["a white vase with dried lavender stands at the far {S} edge", "a cream ceramic vase with white tulips stands at the far {S} edge", ""]),
    ("lantai-kuning", "besar", "{F} stands on a light oak floor and leans back on a soft butter yellow wall", ["a white pitcher with small white daisies stands at the far {S} edge", "a cream vase with yellow mimosa stands at the far {S} edge", ""]),
    ("lantai-biru", "besar", "{F} stands on a pale oak floor and leans back on a very pale powder blue wall", ["a white vase with cream roses stands at the far {S} edge", "a cream ceramic vase with dried branches stands at the far {S} edge", ""]),
    ("tangga", "besar", "{F} stands on a step of a pale oak staircase and leans back on a warm cream wall beside the stairs", ["the other steps are clean and empty", ""]),
    ("ceruk", "besar", "{F} stands inside a wide arched niche in a smooth cream plaster wall, leaning back on the plaster", ["a small cream ceramic vase with one dried stem stands at the far {S} edge of the niche", "the niche is otherwise empty"]),
    ("ceruk-pink", "besar", "{F} stands inside a wide arched niche in a smooth blush pink plaster wall, leaning back on the plaster", ["a small white vase with one pink flower stands at the far {S} edge of the niche", "the niche is otherwise empty"]),
    ("bangku-kayu", "sederhana", "{F} stands on a simple light wood bench, leaning back on a warm white wall", ["a small cream vase with dried flowers stands at the far {S} end of the bench", "a folded cream linen throw lies at the far {S} end of the bench"]),
    ("bangku-boucle", "sederhana", "{F} stands on a low cream boucle bench, leaning back on a warm cream wall", ["a small round vase with pink ranunculus stands on the floor at the far {S} edge", ""]),
    ("kerusi-kayu", "sederhana", "{F} stands on the seat of a simple light wood chair, leaning back on a warm white wall", ["the floor around the chair is empty", "a white vase with tulips stands on the floor at the far {S} edge"]),
    ("kerusi-boucle", "sederhana", "{F} stands on the seat of a rounded cream boucle armchair, leaning back on the soft backrest, with a warm cream wall behind", ["the room is calm and bright with nothing else on the chair", ""]),
    ("kerusi-rotan", "sederhana", "{F} stands on the seat of a light rattan chair, leaning back on a soft white wall", ["a cream vase with dried grass stands on the floor at the far {S} edge", ""]),
    ("kerusi-pink", "sederhana", "{F} stands on the seat of a rounded blush pink velvet armchair, leaning back on the backrest, with a warm white wall behind", ["the room is calm and bright with nothing else on the chair", ""]),
    ("konsol-oak", "kecil", "{F} stands on a light oak console table, leaning on a warm white wall", ["a small cream mushroom lamp stands at the far {S} edge", "a round cream vase with white tulips stands at the far {S} edge"]),
    ("konsol-putih", "kecil", "{F} stands on a smooth white console table, leaning on a soft blush pink wall", ["a glass vase with pink peonies stands at the far {S} edge", "a small stack of two plain cream books lies at the far {S} edge"]),
    ("konsol-travertin", "kecil", "{F} stands on a travertine stone console, leaning on a cream limewash wall", ["a round cream vase with one dried stem stands at the far {S} edge", "a small cream candle stands at the far {S} edge"]),
    ("rak-dinding", "kecil", "{F} stands on a floating light oak shelf, leaning on a warm white wall", ["a small white vase with dried flowers stands at the far {S} edge", "a small trailing plant in a cream pot stands at the far {S} edge"]),
    ("rak-sage", "kecil", "{F} stands on a floating light oak shelf, leaning on a very pale sage green wall", ["a small cream vase with white daisies stands at the far {S} edge", "a small cream candle stands at the far {S} edge"]),
    ("meja-tulis", "kecil", "{F} stands on a light wood writing desk, leaning on a warm cream wall", ["a small vase with pink ranunculus stands at the far {S} edge", "a cream ceramic cup stands at the far {S} edge"]),
    ("meja-solek", "kecil", "{F} stands on a white dressing table, leaning on a pale peach wall", ["a small glass vase with one pink rose stands at the far {S} edge", "a small round gold tray with a cream candle stands at the far {S} edge"]),
    ("meja-sisi", "kecil", "{F} stands on a cream bedside table, leaning on a warm white wall", ["a small round vase with white tulips stands at the far {S} edge", "a small cream lamp stands at the far {S} edge"]),
    ("dapur", "kecil", "{F} stands on a pale marble kitchen counter, leaning on soft cream square tiles", ["a white pitcher with fresh daisies stands at the far {S} edge", "a small wooden bowl with peaches stands at the far {S} edge"]),
    ("perapian", "kecil", "{F} stands on a white fireplace mantel, leaning on a warm cream wall", ["a round cream vase with dried flowers stands at the far {S} edge", "two cream candles stand at the far {S} edge"]),
    ("dinding-krim", "besar", "{F} hangs on a clean warm cream plaster wall", ["the rounded top of a cream boucle sofa is visible at the very bottom", "a few soft dried branches reach in from the far {S} edge"]),
    ("dinding-pink", "besar", "{F} hangs on a soft blush pink plaster wall", ["a small light wood table with white tulips is partly visible at the bottom {S} corner", "a few pink blossoms reach in from the far {S} edge"]),
    ("dinding-katil", "besar", "{F} hangs on a warm white wall above a bed", ["soft cream linen pillows are visible at the very bottom", "soft blush pink linen pillows are visible at the very bottom"]),
    ("dinding-batu", "besar", "{F} hangs on a pale limewash wall with gentle texture", ["a small olive tree is partly visible at the far {S} edge", "a light oak chair back is partly visible at the bottom {S} corner"]),
    ("dinding-sage", "besar", "{F} hangs on a very pale sage green wall", ["a cream armchair is partly visible at the bottom {S} corner", "a few soft green branches reach in from the far {S} edge"]),
]
RATA = [
    ("rata-linen", "sederhana", "{F} lies flat on softly wrinkled cream linen fabric", ["a few small dried flowers lie at the far top {S} corner", "a cream ceramic cup stands at the far bottom {S} corner"]),
    ("rata-batu", "sederhana", "{F} lies flat on a smooth pale cream limestone surface", ["a few white ranunculus flowers lie at the far bottom {S} corner", "a few eucalyptus leaves lie at the far top {S} corner"]),
    ("rata-pink", "sederhana", "{F} lies flat on a soft blush pink linen cloth", ["a few pink peony petals lie at the far bottom {S} corner", "a white silk ribbon lies at the far top {S} corner"]),
    ("rata-kayu", "kecil", "{F} lies flat on a pale light oak table", ["a small bunch of white daisies lies at the far top {S} corner", "a cream ceramic cup stands at the far bottom {S} corner"]),
    ("rata-katil", "sederhana", "{F} lies flat on a soft white cotton duvet", ["a few pale pink tulips lie at the far bottom {S} corner", "a small folded cream knit lies at the far top {S} corner"]),
    ("rata-boucle", "sederhana", "{F} lies flat on a cream boucle blanket", ["a few dried lavender stems lie at the far top {S} corner", "a few pale pink roses lie at the far bottom {S} corner"]),
]
CAHAYA = [
    ("tingkap", "Bright golden morning sun with crisp window-pane shadows"),
    ("daun", "Warm morning sunlight with soft leaf shadows"),
    ("senja", "Golden hour sunlight with a long soft diagonal light beam"),
    ("palma", "Warm golden sunlight with one large soft palm-leaf shadow"),
    ("lembut", "Soft bright glowing daylight with a faint window shadow"),
]
LURUS = "Photographed perfectly straight on, camera level, frame edges vertical and parallel to the picture edges."
SUDUT = [
    ("lurus", LURUS),
    ("kiri", "Photographed from a three-quarter angle from the left side, so the frame is seen in perspective with its thin side edge visible."),
    ("lurus", LURUS),
    ("kanan", "Photographed from a three-quarter angle from the right side, so the frame is seen in perspective with its thin side edge visible."),
    ("rendah", "Photographed from a low three-quarter angle from the {S} side, looking slightly up, so the frame is seen in perspective with its thin side edge visible."),
]
SUDUT_RATA = [
    ("rata-lurus", "Photographed from directly above, frame edges parallel to the picture edges."),
    ("rata-putar", "Photographed from directly above, the frame rotated about twelve degrees clockwise so it sits diagonally in the picture."),
    ("rata-putar", "Photographed from directly above, the frame rotated about twelve degrees counter-clockwise so it sits diagonally in the picture."),
    ("rata-putar", "Photographed from directly above, the frame rotated about eight degrees clockwise so it sits diagonally in the picture."),
    ("rata-putar", "Photographed from directly above, the frame rotated about eight degrees counter-clockwise so it sits diagonally in the picture."),
]
BINGKAI = {"kayu cerah": "A thin light oak poster frame", "hitam": "A thin matte black poster frame", "kayu gelap": "A thin walnut wood poster frame"}
SAIZ = {"8x10": ("kecil", "4:5"), "11x14": ("kecil", "4:5"), "16x20": ("sederhana", "4:5"), "18x24": ("besar", "3:4"), "24x36": ("besar", "2:3")}
KERTAS = "The frame holds one blank, flat, matte pure white sheet of paper that reaches the frame on all four sides: no mat, no border, no text, no picture."
SAIZ_GAMBAR = "The frame is large and fills about two thirds of the picture height, with a calm strip of the room still visible on every side. All four corners fully visible, nothing in front of it and nothing touching it."
GAYA = "Dreamy, inviting, feminine editorial home photograph, warm golden natural light, airy bright colours, soft contrast, 35mm lens, crisp detail."


def bina():
    r = random.Random(24)
    baris = []
    for senarai, sudut in ((TEGAK, SUDUT), (RATA, SUDUT_RATA)):
        for kod, kump, tempat, benda in senarai:
            for ci, (ck, cahaya) in enumerate(CAHAYA):
                for si, (sk, sudutnya) in enumerate(sudut):
                    baris.append(dict(tempat=kod, kump=kump, cahaya=ck, sudut=sk, _t=tempat, _b=benda[(ci + (0, 1, 1, 2, 0)[si]) % len(benda)], _c=cahaya, _s=sudutnya, _r=senarai is RATA))
    # bingkai: 50% kayu cerah, 35% hitam, 15% kayu gelap
    b = ["kayu cerah"] * 500 + ["hitam"] * 350 + ["kayu gelap"] * 150
    r.shuffle(b)
    # saiz: 200 setiap satu, saiz kecil di meja / rak, saiz besar di lantai / dinding
    urutan = {"kecil": 0, "sederhana": 1, "besar": 2}
    idx = sorted(range(1000), key=lambda i: (urutan[baris[i]["kump"]] + r.uniform(-.6, .6)))
    for p, i in enumerate(idx):
        baris[i]["saiz"] = list(SAIZ)[p // 200]
    for i, x in enumerate(baris):
        s = "left" if r.random() < .5 else "right"
        lawan = "right" if s == "left" else "left"
        x["bingkai"] = b[i]
        ayat = [x.pop("_t").format(F=BINGKAI[b[i]]) + ".", x.pop("_s").format(S=lawan), x.pop("_c") + (" across the surface." if x["_r"] else " on the wall.")]
        e = x.pop("_b").format(S=s)
        if e:
            ayat.append(e[0].upper() + e[1:] + ", away from the frame." if "far" in e else e[0].upper() + e[1:] + ".")
        if x.pop("_r"):
            ayat.insert(0, "Top-down flat lay photograph.")
        x["p"] = " ".join(ayat + [KERTAS, f"Tall portrait frame in {SAIZ[x['saiz']][1]} proportions, very thin slim frame profile.", SAIZ_GAMBAR, GAYA])
    r.shuffle(baris)
    return {f"A{i + 1:04d}": x for i, x in enumerate(baris)}


if __name__ == "__main__":
    from collections import Counter
    A = bina()
    json.dump(A, open("arahan.json", "w"), indent=0)
    for m in ("saiz", "bingkai", "sudut", "cahaya"):
        print(m, dict(Counter(x[m] for x in A.values())))
    print("unik", len({x["p"] for x in A.values()}), len(A))
    print(A["A0001"]["p"])
