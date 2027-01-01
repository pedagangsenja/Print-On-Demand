"""N01-N12 = bilik H01-H12 (adegan_popular) versi natural (Azim 29 Dis 2:03 PM: "macam tak real, tak nampak natural").

Beza: bingkai dalam lakaran rata tanpa urat dan garis penjuru (model yang buat kayu sebenar), bingkai tidak dikunci atau dikunci satu langkah sahaja
supaya dinding rapat ke bingkai, bayang tingkap lembut, warna siang biasa. Bingkai kuning -> kayu cerah (N10) dan hitam (N12).
benih < 500 = tiada kunci; benih >= 500 = kunci langkah pertama. Nisbah dibetulkan selepas jana (regangan seluruh gambar, biasanya < 3%).
"""
import contextlib

import numpy as np

import adegan_popular as A
import jauh

TUKAR = {"H10": "kayu cerah", "H12": "hitam"}
JERIJI = ("H01", "H03", "H06", "H12")
BENDA = {"kayu cerah": "a slim solid oak picture frame", "hitam": "a slim black stained wooden picture frame", "kayu gelap": "a slim solid walnut picture frame"}


def _baru(i, x):
    x = dict(x)
    lama = x["bingkai"]
    x["bingkai"] = TUKAR.get(i, lama)
    p = x["p"]
    a, z = p.index(jauh.NAMA[lama]), p.index("Warm golden late morning sun")
    isi = p[a:z].replace(jauh.NAMA[lama], BENDA[x["bingkai"]].capitalize()).replace("that glows softly ", "").replace("glossy ", "")
    sisi = "left" if x["ke"] == 1 else "right"
    if i in JERIJI:
        sinar = f"Ordinary late morning daylight from a window on the {sisi}, outside the picture, with one faint, blurred patch of sun and window shadow falling across the wall and the frame."
    else:
        sinar = f"Ordinary soft daylight from a window on the {sisi}, outside the picture: gentle falloff across the wall, no hard sun patches and no window pattern."
        x["sinar"] = "lembut"
    x["p"] = ("Turn this rough layout sketch into an unretouched real photograph of somebody's home. Keep the picture frame at the same place, size, angle and proportions as in the sketch, and keep the furniture where it stands. " + isi + sinar +
              f" The frame is a real object: real wood with subtle uneven grain, softly rounded edges, tight mitred corners, a visible thickness, a slightly darker inner lip, and a natural contact shadow. The wall and floor stay sharp and detailed right up to the edge of the frame. "
              f"Inside the frame is one blank flat sheet of matte white paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in {jauh.NISBAH[x['saiz']]} proportions. "
              "All four corners of the frame are fully visible and nothing stands in front of it. No text, no logos and no other pictures. "
              "Natural true to life colours, neutral white balance, modest contrast, real materials with small imperfections and light wear, fine photographic grain. Shot by an interior photographer on a full frame camera, 50mm lens, f/5.6.")
    x["tona"] = ((.95, .945, .935), (1.03, 1.015, .985))
    return x


def _jarak(i, x):
    """perabot / daun dijauhkan dari bingkai (pusingan pertama: katil, kerusi dan ranting menutup penjuru bingkai)"""
    x, p = dict(x), x["p"]
    if i in ("H01", "H09"):
        geser = 12 if i == "H01" else 14
        x["benda"] = [(o[0], (o[1][0] + geser, o[1][1] + geser, *o[1][2:]), *o[2:]) if o[0] == "k" else o for o in x["benda"]]
        p = p.replace("partly outside the picture.", "partly outside the picture, with a wide empty gap of floor and wall between the armchair and the frame.")
        p = p.replace("falls in soft folds to the floor.", "falls in soft folds to the floor. There is a wide empty gap of wall and floor between the bed and the frame.")
    if i == "H10":
        x["benda"] = []
        p = p.replace("Fresh leafy green branches with tiny yellow flowers rise from the lower left corner of the picture, well below the frame.", "Nothing else is on the wall.")
        assert "Nothing else is on the wall" in p
    x["p"] = p
    return x


S = {i.replace("H", "N"): _baru(i, _jarak(i, x)) for i, x in A.S.items()}
A.S.update(S)


def _tekstur(saiz, bingkai, r, ppc=14):
    """bingkai rata: satu warna, tepi dalam sedikit gelap"""
    w, h = jauh.CM[saiz]
    t = jauh.NIPIS[saiz]
    lw, lh, tb = round((w + 2 * t) * ppc), round((h + 2 * t) * ppc), round(t * ppc)
    a = np.full((lh, lw, 3), np.float32(jauh.KAYU[bingkai][0]) * .97, np.float32)
    a[tb - 3:lh - tb + 3, tb - 3:lw - tb + 3] = np.float32(jauh.KAYU[bingkai][1]) * .7
    a[tb:lh - tb, tb:lw - tb] = (244, 242, 238)
    return a, t


@contextlib.contextmanager
def _rata():
    lama, jauh.tekstur = jauh.tekstur, _tekstur
    try:
        yield
    finally:
        jauh.tekstur = lama


kamera = A.kamera


def lakaran(no, benih=1, s=2):
    with _rata():
        return A.lakaran(no, benih, s)


def arahan(no):
    return S[no]["p"]


def jana(p, emb, no, benih):
    lama = jauh.topeng
    jauh.topeng = lambda q, ql, pg=(), luar=10, dalam=None: A.ASAL(q, ql, pg, 0)
    try:
        return jauh.jana(p, emb, lakaran(no, benih), benih, int(benih >= 500), 4, 480)
    finally:
        jauh.topeng = lama


if __name__ == "__main__":
    import sys
    from PIL import Image
    o = Image.new("RGB", (6 * 324, 2 * 484), "white")
    for n, i in enumerate(S):
        o.paste(lakaran(i)[0].resize((320, 480)), (n % 6 * 324, n // 6 * 484))
    o.save(sys.argv[1], quality=90)
