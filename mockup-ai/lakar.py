"""Lakaran susun atur ringkas (bingkai nisbah jualan, perspektif sebenar) sebagai GAMBAR RUJUKAN FLUX.2 klein.

FLUX klein suka membuat bingkai terlalu tinggi; lakaran memberitahunya saiz, tempat dan sudut bingkai.
Cara lama (lakaran + hingar sebagai laten permulaan) memberi bingkai patah pada 1 daripada 3 gambar, jadi dibuang.
"""
import math
import random

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFilter

NISBAH = {"8x10": 0.8, "11x14": 11 / 14, "16x20": 0.8, "18x24": 0.75, "24x36": 2 / 3}
BINGKAI = {"kayu cerah": (212, 176, 128), "hitam": (30, 28, 27), "kayu gelap": (104, 66, 42)}
KRIM, PINK, OAK, PUTIH = (238, 224, 200), (232, 196, 184), (208, 176, 136), (242, 238, 230)
# tempat: (dinding, permukaan, paras permukaan 0..1; None = tiada permukaan / kain penuh)
WARNA = {
    "lantai-pink": (PINK, OAK, .84), "lantai-linen": ((226, 210, 184), OAK, .84), "lantai-terakota": ((240, 206, 178), OAK, .84), "lantai-sage": ((214, 218, 196), OAK, .84),
    "lantai-permaidani": (KRIM, (236, 226, 208), .84), "lantai-lavender": ((226, 216, 226), OAK, .84), "lantai-kuning": ((244, 224, 164), OAK, .84), "lantai-biru": ((214, 222, 228), OAK, .84),
    "ceruk-pink": (PINK, PINK, .86), "ceruk": (KRIM, KRIM, .86), "konsol-putih": (PINK, PUTIH, .84), "konsol-travertin": (KRIM, (226, 212, 190), .84), "rak-sage": ((214, 218, 196), OAK, .86),
    "bangku-boucle": (KRIM, PUTIH, .82), "kerusi-boucle": (KRIM, PUTIH, .80), "kerusi-pink": (KRIM, PINK, .80), "meja-solek": ((240, 206, 178), PUTIH, .84), "meja-sisi": (KRIM, PUTIH, .84),
    "dapur": (PUTIH, (236, 232, 226), .84), "perapian": (KRIM, PUTIH, .84), "dinding-krim": (KRIM, PUTIH, .96), "dinding-pink": (PINK, PINK, None), "dinding-katil": (KRIM, PUTIH, .94), "dinding-batu": ((228, 218, 200), KRIM, None), "dinding-sage": ((214, 218, 196), PUTIH, None),
    "rata-linen": (PUTIH, PUTIH, None), "rata-batu": ((230, 218, 196), KRIM, None), "rata-pink": (PINK, PINK, None), "rata-kayu": (OAK, OAK, None), "rata-katil": ((246, 242, 236), PUTIH, None), "rata-boucle": (PUTIH, PUTIH, None),
}


AWAL = ("Turn the simple layout sketch into a real photograph. Keep the poster frame exactly where it is in the sketch, "
        "with the same size, the same angle and the same width to height proportions. ")


def tetapan(x):
    """lebihan nisbah lakaran bagi satu arahan"""
    return 1.0


def penjuru(nisbah, w, h, yaw, pitch, roll, luas, cy, dasar, f=1.4):
    """4 penjuru kertas (px); f = lensa 35 mm (1.4 x lebar gambar)."""
    y, p, r = (math.radians(v) for v in (yaw, pitch, roll))
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    t = np.array([[-nisbah, -1, 0], [nisbah, -1, 0], [nisbah, 1, 0], [-nisbah, 1, 0]]) / 2 @ (rz @ rx @ ry).T
    z = 3.0
    for _ in range(25):
        q = t[:, :2] * f * w / (t[:, 2:] + z)
        a = abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(4))) / 2
        z *= math.sqrt(a / (luas * w * h))
    q = t[:, :2] * f * w / (t[:, 2:] + z)
    q -= (q.min(0) + q.max(0)) / 2
    q += [w / 2, cy * h]
    if dasar:
        q[:, 1] += dasar * h - q[:, 1].max()
    return q


def lukis(x, benih, w, h, lebih=1.0, luas=.30):
    """x = satu baris arahan.py -> (lakaran PIL RGB, penjuru kertas yang diminta)."""
    r = random.Random(f"{x['tempat']}{x['p']}{benih}")
    dinding, lantai, paras = WARNA.get(x["tempat"], (KRIM, OAK, .84))
    s, sisi = x["sudut"], -1 if "from the left side" in x["p"] or "the left side, looking" in x["p"] else 1
    yaw = pitch = roll = 0
    if s in ("kiri", "kanan"):
        yaw, pitch = sisi * r.uniform(17, 25), r.uniform(-6, -3)
    elif s == "rendah":
        yaw, pitch = sisi * r.uniform(14, 21), r.uniform(-11, -7)
    elif s == "rata-putar":
        roll = (-1 if "counter-clockwise" in x["p"] else 1) * (12 if "twelve" in x["p"] else 8)
    elif s == "lurus":
        pitch = -2
    tepi = .028
    q = penjuru(NISBAH[x["saiz"]] * lebih, w, h, yaw, pitch, roll, luas, .5 if s.startswith("rata") else .46, paras and paras - .02 if paras and paras < .9 else None)
    im = Image.new("RGB", (w, h), dinding)
    if paras:
        ImageDraw.Draw(im).rectangle((0, paras * h, w, h), fill=lantai)
    im = im.filter(ImageFilter.GaussianBlur(w * .02))
    t = float(tepi * np.hypot(*(q[1] - q[0]))) + 2
    luar = []
    for i in range(4):
        u, v = q[i] - q[(i + 1) % 4], q[i] - q[i - 1]
        luar.append(q[i] + t * (u / np.hypot(*u) + v / np.hypot(*v)))
    bayang = im.copy()
    ImageDraw.Draw(bayang).polygon([(a + t * 1.6, b + t) for a, b in luar], fill=tuple(int(c * .72) for c in dinding))
    im = Image.blend(im, bayang.filter(ImageFilter.GaussianBlur(t)), .7)
    d = ImageDraw.Draw(im)
    d.polygon([tuple(a) for a in luar], fill=BINGKAI[x["bingkai"]])
    d.polygon([tuple(a) for a in q], fill=(246, 243, 238))
    return cahaya(im, r), q


def cahaya(im, r):
    """jalur cahaya tingkap hangat yang kabur, supaya lakaran tidak menarik gambar menjadi rata"""
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    arah, y = r.choice((-1, 1)), r.uniform(-.15, .15) * h
    for tinggi, geser in ((.30, 0), (.22, .42)):
        a, b = y + geser * h, y + (geser + tinggi) * h
        x0, x1 = (0, w) if arah > 0 else (w, 0)
        d.polygon([(x0, a), (x1, a + .45 * h), (x1, b + .45 * h), (x0, b)], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(w * .035)), np.float32)[..., None] / 255
    k = np.array([.84, .83, .83]) * (1 - m) + np.array([1.06, 1.0, .92]) * m
    return Image.fromarray((np.asarray(im, np.float32) * k).clip(0, 255).astype(np.uint8))


def jana(p, emb, sk, benih, langkah=4, lebar=480):
    """p = Flux2KleinPipeline; emb = arahan yang bermula dengan AWAL; sk = lakaran (dikecilkan supaya laju)."""
    w, h = sk.size
    return p(image=sk.resize((lebar, lebar * h // w)), prompt_embeds=emb, width=w, height=h, num_inference_steps=langkah, guidance_scale=1.0,
             generator=torch.Generator().manual_seed(benih)).images[0]
