"""Lakaran susun atur ringkas (bingkai nisbah jualan, perspektif sebenar) sebagai GAMBAR RUJUKAN FLUX.2 klein.

FLUX klein suka membuat bingkai terlalu tinggi; lakaran memberitahunya saiz, tempat dan sudut bingkai.
Cara lama (lakaran + hingar sebagai laten permulaan) memberi bingkai patah pada 1 daripada 3 gambar, jadi dibuang.
"""
import math
import random
import re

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
    """lebihan nisbah lakaran: sudut tiga suku keluar ~4% terlalu tirus (median 173 gambar pada 1.0), pada 1.1 pula ~7% terlalu lebar"""
    return {"kiri": 1.05, "kanan": 1.05, "rendah": 1.02}.get(x["sudut"], 1.0) + (0.03 if x["saiz"] == "24x36" and x["sudut"] in ("kiri", "kanan", "rendah") else 0)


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
    dinding, lantai, paras = x.get("warna") or WARNA.get(x["tempat"], (KRIM, OAK, .84))
    s, sisi = x["sudut"], -1 if re.search(r"angle (near the floor )?from the left side", x["p"]) else 1  # "streams in from the left side" = cahaya, bukan kamera
    yaw = pitch = roll = 0
    if s in ("kiri", "kanan"):
        yaw, pitch = sisi * r.uniform(16, 23), r.uniform(-3, -1)
    elif s == "rendah":
        yaw, pitch = sisi * r.uniform(14, 20), r.uniform(-5, -3)
    elif s == "rata-putar":
        roll = (-1 if "counter-clockwise" in x["p"] else 1) * (12 if "twelve" in x["p"] else 8)
    elif s == "lurus":
        pitch = -2
    if x.get("pusing"):  # sudut khas gaya.py
        yaw, pitch, roll = x["pusing"]
    tepi = .028
    q = penjuru(NISBAH[x["saiz"]] * lebih, w, h, yaw, pitch, roll, luas, x.get("cy") or (.5 if s.startswith("rata") else .46), paras and paras - .02 if paras and paras < .9 else None)
    im = Image.new("RGB", (w, h), dinding)
    if paras:
        c, u = (q[2] + q[3]) / 2, q[2] - q[3]
        g = u[1] / u[0] if (roll or yaw) and not s.startswith("rata") else 0  # garis lantai selari dengan bingkai (titik lenyap sama / kamera miring)
        y = c[1] - .02 * h if g else paras * h
        if yaw and not roll:
            a = (q[1] - q[0])[1] / (q[1] - q[0])[0]
            vx = c[0] + (c[1] - (q[0] + q[1])[1] / 2) / (a - g) if abs(a - g) > .01 else 1e6
            g = (c[1] + g * (vx - c[0]) - y) / (vx - c[0])
        ImageDraw.Draw(im).polygon([(0, y - g * c[0]), (w, y + g * (w - c[0])), (w, h), (0, h)], fill=lantai)
    im = im.filter(ImageFilter.GaussianBlur(w * .02))
    if x.get("tingkap"):  # tingkap putih berjeriji nampak sebahagian di tepi
        d, kiri = ImageDraw.Draw(im), x["tingkap"] == "left"
        X = lambda a: a * w if kiri else (1 - a) * w
        d.polygon([(X(0), .02 * h), (X(.125), .07 * h), (X(.125), .60 * h), (X(0), .66 * h)], fill=(250, 250, 248))
        for a, b in ((.17, .19), (.32, .33), (.47, .46)):
            d.line([(X(0), a * h), (X(.125), b * h)], fill=(206, 204, 200), width=int(w * .008))
        d.line([(X(.065), .045 * h), (X(.065), .63 * h)], fill=(206, 204, 200), width=int(w * .008))
        d.line([(X(.128), .07 * h), (X(.128), .60 * h)], fill=(222, 220, 214), width=int(w * .014))
    if x.get("corak") and x["corak"] not in ("jendela", "matahari"):
        im = corak(im, x["corak"], q.mean(0), r)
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
    if x.get("corak") == "jendela":  # cahaya tingkap jatuh pada dinding DAN poster
        return jendela(im, r), q
    if x.get("corak") == "matahari":  # rumah hangat: kontras kuat, putih hangat
        return jendela(im, r, (.79, .755, .715), (1.06, 1.02, .95), 1 if x["tingkap"] == "left" else -1), q
    return im if x.get("corak") else cahaya(im, r), q


def petak(d, w, h, r, warna, ke=None):
    """petak cahaya tingkap berjeriji pada kanvas d"""
    lajur, baris, arah = r.choice((2, 3)), r.choice((3, 4)), ke or r.choice((-1, 1))
    lw, lh, palang = w * .92 / lajur, h * .62 / baris, w * .03
    x0, y0, condong = w * r.uniform(-.06, .10), h * r.uniform(-.04, .08), arah * r.uniform(.28, .42)
    for i in range(lajur):
        for j in range(baris):
            a, b = x0 + i * lw + palang / 2, x0 + (i + 1) * lw - palang / 2
            c0, c1 = y0 + j * lh + palang / 2, y0 + (j + 1) * lh - palang / 2
            g = lambda x: condong * (x - w / 2)
            d.polygon([(a, c0 + g(a)), (b, c0 + g(b)), (b, c1 + g(b)), (a, c1 + g(a))], fill=warna)


def jendela(im, r, teduh=(.86, .84, .82), terang=(1.05, 1.0, .93), ke=None):
    """cahaya tingkap berjeriji yang jatuh pada seluruh gambar, termasuk kertas"""
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    petak(ImageDraw.Draw(m), w, h, r, 255, ke)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(w * .008)), np.float32)[..., None] / 255
    k = np.array(teduh) * (1 - m) + np.array(terang) * m
    return Image.fromarray((np.asarray(im, np.float32) * k).clip(0, 255).astype(np.uint8))


def corak(im, jenis, c, r):
    """cahaya istimewa pada dinding (gaya.py): matahari bulat, kaca warna, renda, riak air, bidai, jejari, hati, bintik pelangi / disko"""
    w, h = im.size
    m = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    d = ImageDraw.Draw(m)
    hangat, kabur = (255, 246, 222), .006
    if jenis == "bulat":
        for k, warna in ((.52, (255, 176, 140)), (.44, (255, 150, 104)), (.33, (255, 196, 120))):
            d.ellipse((c[0] - k * w, c[1] * .82 - k * w, c[0] + k * w, c[1] * .82 + k * w), fill=warna + (255,))
        kabur = .02
    elif jenis == "kaca":
        for i in range(-3, 9):
            for j in range(8):
                x0, y0 = (i + j * .55) * w * .17, j * h * .11
                d.polygon([(x0, y0), (x0 + w * .15, y0 + h * .03), (x0 + w * .22, y0 + h * .12), (x0 + w * .07, y0 + h * .09)],
                          fill=r.choice([(250, 170, 180), (255, 200, 150), (168, 218, 216), (252, 226, 150), (222, 186, 226)]) + (200,))
        kabur = .012
    elif jenis == "renda":
        for i in range(-1, 9):
            for j in range(-1, 13):
                x0, y0 = (i + .5 * (j % 2)) * w * .14, j * w * .13
                for s in range(6):
                    a = s * math.pi / 3
                    e, k = (x0 + math.cos(a) * w * .034, y0 + math.sin(a) * w * .034), w * .017
                    d.ellipse((e[0] - k, e[1] - k, e[0] + k, e[1] + k), fill=hangat + (235,))
                d.ellipse((x0 - w * .011, y0 - w * .011, x0 + w * .011, y0 + w * .011), fill=hangat + (235,))
        kabur = .004
    elif jenis == "riak":
        for j in range(-2, 30):
            p = [(i * w / 40, j * h * .035 + math.sin(i * .55 + j * 1.9) * h * .016 + math.sin(i * .21 + j) * h * .014) for i in range(42)]
            d.line(p, fill=hangat + (255,), width=int(w * .012))
        kabur = .005
    elif jenis == "bidai":
        for j in range(-8, 26):
            y = j * h * .05
            d.polygon([(0, y), (w, y + h * .22), (w, y + h * .245), (0, y + h * .025)], fill=hangat + (255,))
        kabur = .004
    elif jenis == "tingkap":  # petak cahaya tingkap berjeriji, condong ikut matahari
        petak(d, w, h, r, hangat + (255,))
        kabur = .008
    elif jenis == "jejari":
        for s in range(44):
            a = s * math.pi / 22
            d.polygon([(0, h * .72), (math.cos(a) * 2 * h, h * .72 + math.sin(a) * 2 * h), (math.cos(a + .07) * 2 * h, h * .72 + math.sin(a + .07) * 2 * h)], fill=hangat + (235,))
        kabur = .008
    elif jenis == "lengkung":  # cahaya satu tingkap melengkung berjeriji (segar.py)
        s, x0, y0 = r.choice((-1, 1)) * r.uniform(.22, .32), w * r.uniform(.14, .24), h * .30
        g = lambda x, y: (x, y + s * (x - w / 2))
        lw, tinggi = w * .62, h * .52
        bulat = [g(x0 + lw / 2 + lw / 2 * math.cos(a), y0 - lw / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
        d.polygon([g(x0 + lw, y0 + tinggi), *bulat, g(x0, y0 + tinggi)], fill=hangat + (255,))
        for i in (1 / 3, 2 / 3):
            d.line([g(x0 + lw * i, y0 - lw * .48), g(x0 + lw * i, y0 + tinggi)], fill=(255, 255, 255, 0), width=int(w * .022))
        for j in (0, .25, .5, .75):
            d.line([g(x0, y0 + tinggi * j), g(x0 + lw, y0 + tinggi * j)], fill=(255, 255, 255, 0), width=int(w * .022))
        kabur = .008
    elif jenis == "kerawang":  # bintang lapan bucu berulang (segar.py)
        for i in range(10):
            for j in range(15):
                x0, y0 = (i + .5 * (j % 2)) * w * .12, j * w * .105
                for a0 in (0, math.pi / 4):
                    d.polygon([(x0 + w * .036 * math.cos(a0 + k * math.pi / 2), y0 + w * .036 * math.sin(a0 + k * math.pi / 2)) for k in range(4)], fill=hangat + (240,))
        kabur = .004
    elif jenis == "dahan":  # cahaya penuh dengan bayang dahan berbunga (segar.py)
        dinding = im.getpixel((w // 2, h // 60))
        d.rectangle((0, 0, w, h * .81), fill=tuple((2 * a + b) // 3 for a, b in zip(dinding, hangat)) + (255,))
        teduh = tuple(int(c * .74) for c in dinding) + (255,)
        kiri = r.choice((True, False))
        X = lambda v: v if kiri else w - v
        for y0, y1, n in ((.10, .44, 9), (.02, .20, 7), (.30, .66, 6)):
            titik = [(X(w * t), h * (y0 + (y1 - y0) * t ** 1.3)) for t in np.linspace(0, .9, n)]
            d.line(titik, fill=teduh, width=int(w * .010))
            for x, y in titik[1:]:
                for _ in range(3):
                    cx, cy, k = x + r.uniform(-.05, .05) * w, y + r.uniform(-.04, .04) * h, w * r.uniform(.014, .022)
                    for t in range(5):
                        e = (cx + k * math.cos(t * 1.257), cy + k * math.sin(t * 1.257))
                        d.ellipse((e[0] - k * .7, e[1] - k * .7, e[0] + k * .7, e[1] + k * .7), fill=teduh)
        kabur = .006
    elif jenis == "hati":
        k, cx, cy = w * .030, c[0] - w * .1, h * .27
        d.polygon([(cx + k * 16 * math.sin(a) ** 3, cy - k * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 2 * math.pi, 90)], fill=hangat + (255,))
        kabur = .012
    else:  # pelangi / disko: bintik kecil bertaburan
        for _ in range(70):
            x0, y0, k = r.uniform(0, w), r.uniform(0, h * .82), w * r.uniform(.008, .016)
            if jenis == "disko":
                d.ellipse((x0 - k, y0 - k * .8, x0 + k, y0 + k * .8), fill=(255, 250, 236, 255))
            else:
                for n, warna in enumerate(((250, 150, 150), (253, 220, 140), (160, 222, 176), (150, 196, 240), (206, 170, 236))):
                    d.rectangle((x0 + n * k * .9, y0, x0 + (n + 1) * k * .9, y0 + k * 1.3), fill=warna + (220,))
        kabur = .003
    m = m.filter(ImageFilter.GaussianBlur(w * kabur))
    gelap = Image.blend(im, Image.new("RGB", (w, h), (150, 120, 104)), .16)
    return Image.composite(Image.blend(im, Image.merge("RGB", m.split()[:3]), .85), gelap, m.split()[3])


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
