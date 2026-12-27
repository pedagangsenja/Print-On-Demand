"""300 gaya mockup general (28 Dis 2026): dinding kosong, tiada barang, menegak 2:3. N001-N150 untuk design GELAP (dinding cerah), N151-N300 untuk design CERAH (dinding sederhana / gelap).
Setiap gaya = warna x jenis dinding x cahaya x letak bingkai yang tidak berulang. Lakaran 3D dalam cm (enjin jauh.py), kertas + bingkai dikunci 3 langkah.
  python g300.py senarai | lakaran N001,N002 fail.jpg"""
import math, os, random, sys, json, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import jauh, umum, gaya_lain
from warna import W as WARNA
C, H_, G = "kayu cerah", "hitam", "kayu gelap"
rgb = lambda k: tuple(int(WARNA[k][0][i:i + 2], 16) for i in (0, 2, 4))


def lab(c):
    v = [(x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c]
    X, Y, Z = (sum(a * b for a, b in zip(r, v)) for r in ((.4124, .3576, .1805), (.2126, .7152, .0722), (.0193, .1192, .9505)))
    f = [(t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116) for t in (X / .9505, Y, Z / 1.089)]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


# berapa kali setiap warna dipakai (ikut ujian 60 warna 27 Dis: skor pelawat simulasi + beza cerah dengan poster + trend 2027)
GELAP = dict(gading=9, pic=9, oat=9, linen=8, krim=9, greige=8, pasir=7, cendawan=6, celery=6, sage1=8, sage=6, mentega=7, terakota1=7, aprikot=6, blush=7, pink1=6, ros=5, pudina=5, tan=4, putih=6, kelabu1=4, kelabu2=3, biru1=3, langit=2)
CERAH = dict(sage=8, webster=9, zaitun1=7, zaitun=8, lumut=6, pasir=5, cendawan=6, taupe=7, tan=6, mocha=7, terakota1=6, terakota=8, ros=6, karamel=6, kayumanis=6, karat=5, bata=4, coklat=6, hutan=8, arang=5, navy=6, botol=3, denim=4, slate=3, teal=2, oker=3)
assert sum(GELAP.values()) == 150 and sum(CERAH.values()) == 150
KEMAS = dict(licin=26, kapur=30, simen=14, bata=14, kumai=18, tegak=14, lintang=10, dua=12, lengkung=16, linen=10, kayu=8)
SINAR = dict(lembut=30, serong=28, jeriji=30, daun=16, arka=22, bidai=16, tirai=14, lampu=16, senja=14)
LETAK = dict(lantai=66, gantung=52, rak=22, tebing=20)
LANTAI = {"konkrit": ((196, 192, 186), "a smooth pale grey polished concrete floor"), "oak": ((222, 190, 148), "a light oak plank floor with the planks running towards the camera"), "oakp": ((206, 190, 168), "a pale washed oak plank floor"),
          "tulang": ((212, 178, 134), "a warm oak herringbone parquet floor"), "walnut": ((122, 88, 64), "a dark walnut plank floor with the planks running towards the camera"), "karpet": ((228, 218, 202), "a soft cream wool carpet floor"), "mikro": ((214, 205, 192), "a seamless warm beige microcement floor")}
KAYU_OK = ("tan", "karamel", "kayumanis", "coklat", "mocha", "pasir")


def bina():
    r = random.Random(300); S = {}; pakai = collections.Counter(); guna = set()
    for mula, T, jenis in ((1, GELAP, "gelap"), (151, CERAH, "cerah")):
        w = [k for k, n in T.items() for _ in range(n)]; r.shuffle(w)
        kum = {}
        for nama, D in (("kemas", KEMAS), ("sinar", SINAR), ("letak", LETAK)):  # kuota tepat 150 bagi setiap paksi
            j = sum(D.values()); a = [k for k, n in D.items() for _ in range(round(n * 150 / j))]
            while len(a) < 150: a.append(r.choice(list(D)))
            r.shuffle(a); kum[nama] = a[:150]
        for i in range(150):
            k = w[i]; terbaik = None
            for cuba in range(400):  # pilih gabungan paling jarang dipakai daripada baki kuota
                a, b, c = (r.randrange(len(kum[z])) for z in ("kemas", "sinar", "letak")); km, sn, lt = kum["kemas"][a], kum["sinar"][b], kum["letak"][c]
                if km == "kayu" and k not in KAYU_OK: continue
                if (k, km, sn, lt) in guna: continue
                if km in ("lintang", "tegak", "kayu", "bata") and sn in ("bidai",): continue  # dua set garis = serabut
                n = 3 * pakai[(k, km)] + 3 * pakai[(k, sn)] + 2 * pakai[(km, sn, lt)] + pakai[(k, lt)] + 2 * (sn == "daun" and km in ("bata", "kumai", "kayu"))
                if terbaik is None or n < terbaik[0]: terbaik = (n, a, b, c, km, sn, lt)
            if terbaik is None: a, b, c = 0, 0, 0; km, sn, lt = "licin", kum["sinar"][0], kum["letak"][0]
            else: _, a, b, c, km, sn, lt = terbaik; kum["kemas"].pop(a)
            kum["sinar"].pop(b); kum["letak"].pop(c); guna.add((k, km, sn, lt)); pakai.update([(k, km), (k, sn), (km, sn, lt), (k, lt)])
            L = lab(rgb(k)); beza = lambda f: math.dist(L, lab(jauh.KAYU[f][0])); boleh = [f for f in (C, C, C, C, C, H_, H_, H_, G) if beza(f) >= (12 if f == C else 26)] or [H_]
            if L[0] < 45: boleh = [C]
            saiz = r.choice(("24x36", "24x36", "24x36", "18x24", "18x24", "18x24", "16x20", "16x20", "11x14")) if lt != "lantai" else r.choice(("24x36", "24x36", "18x24", "18x24", "16x20"))
            yaw = r.choice((0, 0, 0, 13, -13)) if lt in ("lantai", "gantung") and km not in ("lengkung",) else 0
            S[f"N{mula + i:03d}"] = dict(untuk=jenis, warna=k, kemas=km, sinar=sn, letak=lt, bingkai=r.choice(boleh), saiz=saiz, yaw=yaw, ke=r.choice((1, -1)), lantai=r.choice(list(LANTAI)) if lt == "lantai" else "")
    return S


S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gaya300.json"))) if "bina" not in sys.argv else bina()  # senarai dibekukan; `python g300.py bina` = susun semula
umum.set_kanvas("2:3")


class Kam(jauh.Kamera):
    def __init__(self, x):
        umum.set_kanvas("2:3"); sz = x["saiz"]; w, h = jauh.CM[sz]; t = jauh.NIPIS[sz]; lt = x["letak"]; jauh.LENSA[sz] = 1.55 * 1.35
        if lt == "gantung": super().__init__(sz, .32, 125 - h / 2, x["yaw"], .5, .50, 125., 0); self.gap = 0; return
        super().__init__(sz, .31, t, x["yaw"], .5, .54 if lt == "lantai" else .49, (62. if h > 70 else 50.) if lt == "lantai" else h * .85, 0)
        a = math.radians(4.2); self.gap = h * math.sin(a)
        self.kertas = np.array([[-w / 2, t + h * math.cos(a), 2.2], [w / 2, t + h * math.cos(a), 2.2], [w / 2, t, 2.2 + self.gap], [-w / 2, t, 2.2 + self.gap]])


def warna2(x):
    """(warna atas, warna bawah / lengkung) bagi dinding dua warna dan lengkung cat"""
    w = rgb(x["warna"])
    if x["kemas"] == "dua": return (tuple(round(.45 * a + .55 * b) for a, b in zip(w, (247, 242, 233))), w) if x["untuk"] == "gelap" else (w, jauh.cerah(w, .70))
    if x["kemas"] == "lengkung": return (246, 241, 232) if x["warna"] not in ("putih", "krim", "gading") else (226, 210, 188), w
    return w, w


def dinding(im, kam, x, s, r):
    d = ImageDraw.Draw(im); w0, w1 = warna2(x); km = x["kemas"]; px = kam.f / kam.z0 * s; P = lambda p: kam.poli(p, s); c = kam.kertas.mean(0); lb = 960 * kam.z0 / kam.f; w, h = jauh.CM[x["saiz"]]
    if km == "bata":
        for i in range(-2, 45):
            y = 8 + i * 7.5; d.line(P([(-300, y, 0), (300, y, 0)]), fill=jauh.cerah(w0, .88), width=max(2, round(.8 * px)))
            for j in range(-13, 13): a = j * 22. + (11 if i % 2 else 0); d.line(P([(a, y, 0), (a, y + 7.5, 0)]), fill=jauh.cerah(w0, .90), width=max(2, round(.7 * px)))
    elif km == "kumai":
        a = w * .80; g = lb * .06; y1, y0 = c[1] + h * .78, max(c[1] - h * .95, 16 if x["letak"] == "lantai" else -99)
        for p0, p1 in ((-a, a), (-3 * a - g, -a - g), (a + g, 3 * a + g)):
            for t, f, o in ((2.4, .93, 0), (.7, .82, .9), (.7, 1.06, -.9)):
                p = P([(p0 - o, y1 + o, 0), (p1 + o, y1 + o, 0), (p1 + o, y0 - o, 0), (p0 - o, y0 - o, 0)]); d.line(p + p[:1], fill=jauh.cerah(w0, f), width=max(2, round(t * px)))
    elif km in ("tegak", "kayu"):
        j = 9. if km == "tegak" else 4.6
        for i in range(-70, 70):
            d.line(P([(i * j, -50, 0), (i * j, 400, 0)]), fill=jauh.cerah(w0, .84 if km == "tegak" else .55), width=max(2, round((.6 if km == "tegak" else 1.3) * px)))
    elif km == "lintang":
        for i in range(-4, 28): d.line(P([(-300, i * 14., 0), (300, i * 14., 0)]), fill=jauh.cerah(w0, .84), width=max(2, round(.6 * px)))
    elif km == "dua":
        y = c[1] - h * .08; d.polygon(P([(-400, y, 0), (400, y, 0), (400, -200, 0), (-400, -200, 0)]), fill=w1)
    elif km == "lengkung":
        a = w * .5 + lb * .115; y = c[1] + h * .5 - w * .10; t = np.linspace(0, math.pi, 60)
        d.polygon(P([(a * math.cos(u), y + a * math.sin(u), 0) for u in t] + [(-a, -200, 0), (a, -200, 0)]), fill=w1)
    if km in ("kapur", "simen"):
        g = np.random.default_rng(r.randrange(1 << 30)); k = 1 if km == "kapur" else .6
        n = sum(np.asarray(Image.fromarray(g.normal(size=(a, a * 2 // 3)).astype(np.float32)).resize(im.size, Image.BICUBIC)) * v for a, v in ((5, .030), (12, .022), (34, .012))) * k
        im.paste(Image.fromarray((np.asarray(im, np.float32) * (1 + n[..., None])).clip(0, 255).astype(np.uint8)))


def sinar(kam, x, r, s):
    """topeng cahaya 0..1 + (faktor teduh, faktor terang)"""
    W, H = jauh.W, jauh.H; ke, sn = x["ke"], x["sinar"]; c = kam.kertas.mean(0); lb = W * kam.z0 / kam.f; px = kam.f / kam.z0 * s; P = lambda p: kam.poli(p, s)
    hangat = (.82, .785, .74), (1.06, 1.015, .945)
    if sn == "jeriji": return np.asarray(jauh.cahaya(kam, dict(ke=ke, sinar="jeriji"), r, s), np.float32) / 255, *hangat
    if sn == "daun": return 1 - np.asarray(gaya_lain.daun(kam, ke, r, s), np.float32) / 255, (.80, .775, .74), (1.04, 1.01, .955)
    if sn == "lembut":
        a = np.linspace(1, 0, W * s) if ke == 1 else np.linspace(0, 1, W * s); return np.tile(a.astype(np.float32), (H * s, 1)), (.92, .92, .925), (1.03, 1.03, 1.025)
    m = Image.new("L", (W * s, H * s), 0); d = ImageDraw.Draw(m); co = ke * r.uniform(.28, .42); g = lambda v: -co * (v - c[0]); q = lambda pts: P([(a, y + g(a), 0) for a, y in pts])
    if sn == "serong":
        for a0, tb in ((.30, .34), (-.42, .20)):
            y0 = c[1] + a0 * lb + r.uniform(-.03, .03) * lb; f = lambda v: y0 - ke * .62 * v
            d.polygon(P([(-lb, f(-lb), 0), (lb, f(lb), 0), (lb, f(lb) - tb * lb, 0), (-lb, f(-lb) - tb * lb, 0)]), fill=255)
        kb = 2.2
    elif sn == "arka":  # tingkap lengkung
        a = lb * .33; x0 = c[0] + ke * r.uniform(-.08, .08) * lb; y0 = c[1] + .22 * lb; pg = lb * .011; t = np.linspace(0, math.pi, 40)
        d.polygon(q([(x0 + a * math.cos(u), y0 + a * math.sin(u)) for u in t] + [(x0 - a, y0 - .80 * lb), (x0 + a, y0 - .80 * lb)]), fill=255)
        for v in (-a / 3, a / 3): d.polygon(q([(x0 + v - pg, y0 + 2 * a), (x0 + v + pg, y0 + 2 * a), (x0 + v + pg, y0 - lb), (x0 + v - pg, y0 - lb)]), fill=0)
        for v in (0, -.27 * lb, -.54 * lb): d.polygon(q([(x0 - a * 1.1, y0 + v + pg), (x0 + a * 1.1, y0 + v + pg), (x0 + a * 1.1, y0 + v - pg), (x0 - a * 1.1, y0 + v - pg)]), fill=0)
        kb = .012 * lb
    elif sn == "bidai":
        a = lb * .40; x0 = c[0] + ke * r.uniform(-.05, .05) * lb; j = lb * .078
        for i in range(-9, 10): y = c[1] + i * j; d.polygon(q([(x0 - a, y + j * .30), (x0 + a, y + j * .30), (x0 + a, y - j * .30), (x0 - a, y - j * .30)]), fill=255)
        kb = .009 * lb
    elif sn == "tirai":
        v = -.62 * lb
        while v < .7 * lb:
            t = r.uniform(.07, .17) * lb; d.polygon(P([(c[0] + v + ke * .25 * lb, c[1] + 1.2 * lb, 0), (c[0] + v + t + ke * .25 * lb, c[1] + 1.2 * lb, 0), (c[0] + v + t - ke * .25 * lb, c[1] - 1.2 * lb, 0), (c[0] + v - ke * .25 * lb, c[1] - 1.2 * lb, 0)]), fill=round(r.uniform(150, 255))); v += t + r.uniform(.05, .12) * lb
        kb = .022 * lb
    elif sn == "senja":
        a = lb * .42; x0 = c[0] - ke * .06 * lb; d.polygon(q([(x0 - a, c[1] + .50 * lb), (x0 + a, c[1] + .50 * lb), (x0 + a, c[1] - .42 * lb), (x0 - a, c[1] - .42 * lb)]), fill=255); kb = .03 * lb; hangat = (.78, .74, .70), (1.07, 1.01, .925)
    elif sn == "lampu":
        yy, xx = np.mgrid[0:H * s:4, 0:W * s:4].astype(np.float32); y1 = kam.poli([(c[0], c[1] + jauh.CM[x["saiz"]][1] * .55, 0), (0, 0, 0), (1, 1, 0)], s)[1][1] if 0 else H * s * .16
        z = np.exp(-(((xx - W * s / 2) / (W * s * .42)) ** 2 + ((yy - y1) / (H * s * .52)) ** 2)); return np.asarray(Image.fromarray(z.astype(np.float32)).resize((W * s, H * s), Image.BILINEAR)), ((.74, .715, .685) if x["untuk"] == "cerah" else (.87, .85, .825)), (1.09, 1.04, .955)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(kb * px)), np.float32) / 255, *hangat


def lakaran(no, benih=1, s=2):
    x = S[no]; r = random.Random(f"{no}{benih}"); kam = Kam(x); W, H = jauh.W, jauh.H; px = kam.f / kam.z0 * s; P = lambda p: kam.poli(p, s); lt, ke, yaw, bk, sz = x["letak"], x["ke"], x["yaw"], x["bingkai"], x["saiz"]
    w0, w1 = warna2(x); im = Image.new("RGB", (W * s, H * s), w0); dinding(im, kam, x, s, r); kp = kam.kertas; u = lambda v: v / np.linalg.norm(v); ex, ey = u(kp[1] - kp[0]), u(kp[0] - kp[3]); t = jauh.NIPIS[sz]
    luar = kp + t * np.array([ey - ex, ey + ex, ex - ey, -ex - ey]); q, ql = kam(kp), kam(luar); g = kam.gap; wb = w1 if x["kemas"] == "dua" else w0

    def gelap(im, poli, f, kabur):
        z = Image.new("L", im.size, 0); dz = ImageDraw.Draw(z)
        for p in poli: dz.polygon(P(p), fill=255)
        z = np.asarray(z.filter(ImageFilter.GaussianBlur(kabur * px)), np.float32)[..., None] / 255
        return Image.fromarray((np.asarray(im, np.float32) * (1 - (1 - f) * z)).clip(0, 255).astype(np.uint8))
    tajam = x["sinar"] not in ("lembut", "tirai", "lampu"); d = ImageDraw.Draw(im)
    if lt == "lantai":
        ln = x["lantai"]; c = LANTAI[ln][0]; d.polygon(P([(-900, 0, 0), (900, 0, 0), (900, 0, 900), (-900, 0, 900)]), fill=c); d.polygon(P([(-900, 0, 1.2), (900, 0, 1.2), (900, 8, 1.2), (-900, 8, 1.2)]), fill=jauh.cerah(wb, 1.02))
        if ln in ("oak", "oakp", "walnut"):
            for i in range(-60, 60): d.line(P([(i * 16., 0, 1.3), (i * 16., 0, 600)]), fill=jauh.cerah(c, .86), width=2 * s)
    elif lt in ("rak", "tebing"):
        D, T = (13., 2.6) if lt == "rak" else (17., 90.); c = (226, 200, 162) if lt == "rak" else jauh.cerah(wb, 1.0)
        if lt == "rak": im = gelap(im, [[(-300, -T, 0), (300, -T, 0), (300, -T - 7, 0), (-300, -T - 7, 0)]], .74, 2.0); d = ImageDraw.Draw(im)
        d.polygon(P([(-300, 0, 0), (300, 0, 0), (300, 0, D), (-300, 0, D)]), fill=jauh.cerah(c, 1.05)); d.polygon(P([(-300, 0, D), (300, 0, D), (300, -T, D), (-300, -T, D)]), fill=jauh.cerah(c, .86))
    if lt == "gantung":
        w2 = luar.copy(); w2[:, 2] = .1; im = gelap(im, [w2 + np.array([ke * 1.8, -2.2, 0])], .60 if tajam else .72, 1.3 if tajam else 2.2)
    else:
        k = 1.5 if tajam and lt == "lantai" else 1.; o = np.array([[ke * 2, -1, 0], [ke * 2, -1, 0], [ke * (2 + g * k), 0, 0], [ke * (2 + g * k), 0, 0]]); w2 = luar.copy(); w2[:, 2] = .2
        im = gelap(im, [w2 + o, [(luar[3][0] + ke * 3, 0, 0), (luar[2][0] + ke * (3 + g * k), 0, 0), (luar[2][0] + ke, 0, g + 2.6), (luar[3][0] + ke, 0, g + 2.6)]], .66, 1.2 if tajam else 2.4)
        im = gelap(im, [[(luar[3][0], 0, g), (luar[2][0], 0, g), (luar[2][0], 0, g + 3.), (luar[3][0], 0, g + 3.)]], .38, .35)
    if yaw:
        n = u(np.cross(ex, ey)); i, j = ((1, 2) if kam.c[0] > 0 else (0, 3)); jauh.poligon_halus(im, P([luar[i], luar[j], luar[j] - 2.2 * n, luar[i] - 2.2 * n]), jauh.cerah(jauh.KAYU[bk][1], .8))
    tek, _ = jauh.tekstur(sz, bk, r); jauh.tampal_petak(im, tek, ql * s); m, teduh, terang = sinar(kam, x, r, s); m = m[..., None]
    if x["sinar"] != "lembut":
        z = Image.new("L", m.shape[1::-1], 0); ImageDraw.Draw(z).polygon([tuple(v) for v in ql * s], fill=255); z = np.asarray(z, np.float32)[..., None] / 255; m = 1 - (1 - m) * (1 - (.68 if x['sinar'] in ('bidai', 'tirai', 'daun') else .5) * z)
    a = np.asarray(im, np.float32) * (np.array(teduh, np.float32) * (1 - m) + np.array(terang, np.float32) * m)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS), q, ql, []


def arahan(no):
    x = S[no]; en = WARNA[x["warna"]][2]; km, sn, lt, yaw = x["kemas"], x["sinar"], x["letak"], x["yaw"]; ke = x["ke"]; sisi, balas = ("left", "right") if ke == 1 else ("right", "left"); L = lab(rgb(x["warna"]))[0]
    dd = {"licin": f"smooth plain {en} painted wall", "kapur": f"{en} limewash plaster wall with soft cloudy brush marks", "simen": f"{en} microcement wall with a fine smooth mineral texture",
          "bata": f"old brick wall painted matte {en}, with real uneven bricks and mortar lines running straight and level behind the frame", "kumai": f"{en} wall with simple classic rectangular moulding panels in the same colour",
          "tegak": f"{en} painted vertical beadboard wall with thin straight vertical grooves", "lintang": f"{en} painted shiplap wall with thin straight level horizontal grooves",
          "dua": (f"two tone wall: the upper part is a very light {en} tint and the lower part is {en}, meeting in one straight level line behind the frame" if x["untuk"] == "gelap" else f"two tone wall: the upper part is {en} and the lower part is a darker shade of the same colour, meeting in one straight level line behind the frame"),
          "lengkung": f"warm cream wall with one large smooth {en} arch shape painted flat on the wall directly behind the frame, clearly darker than the cream wall around it, made of one perfect half circle on top of two perfectly straight vertical sides", "linen": f"{en} wall covered in fine plain linen textured wallpaper", "kayu": f"wall of slim vertical {en} wood slats with narrow dark gaps"}[km]
    tempat = {"gantung": f"hangs flat on a completely empty {dd}. Only the wall is visible, no floor and no ceiling.", "rak": f"stands on a long thin light oak wall shelf and leans gently back against a completely empty {dd}. The shelf is one plain thin board that runs level across the whole picture with one straight level front edge, and nothing else is on it.",
              "tebing": f"stands on a plain built-in plaster ledge in the same colour as the wall and leans gently back against a completely empty {dd}. The ledge runs level across the whole picture with one straight level front edge, and nothing else is on it.",
              "lantai": f"stands on {LANTAI[x['lantai'] or 'oak'][1]} and leans gently back against a completely empty {dd}, with a simple low skirting board in the same colour as the wall."}[lt]
    cahaya = {"lembut": f"Soft even diffused daylight from the {sisi}, no sunbeams and no window pattern, only a soft shadow of the frame on the wall to its {balas}.",
              "serong": f"Low warm golden sunlight from the {sisi} falls in broad soft diagonal bands across the bare wall and lightly over the frame, with calm shade between the bands.",
              "jeriji": f"Warm golden morning sunlight coming from outside the picture on the {sisi} casts a large soft window-grid pattern of light diagonally across the wall and lightly over the poster; the window itself is not visible.",
              "daun": f"Warm sunlight from the {sisi} casts soft blurred shadows of olive branches and leaves across the wall and lightly over the poster; the tree itself is not visible, only its shadow.",
              "arka": f"Warm sunlight from the {sisi} projects the soft bright shape of one tall arched paned window across the wall and lightly over the poster; the window itself is not visible.",
              "bidai": f"Warm sunlight from the {sisi} through a window blind casts a soft pattern of thin parallel light stripes across the wall and lightly over the poster; the blind itself is not visible.",
              "tirai": f"Gentle sunlight from the {sisi} filtered through a sheer curtain makes soft blurred vertical bands of light and shade on the wall; the curtain itself is not visible.",
              "lampu": ("Bright airy daylight room with one extra warm gallery spotlight from above that makes a soft gentle glow on the wall around the frame; the wall stays light everywhere; the lamp itself is not visible." if x["untuk"] == "gelap" else "One warm gallery spotlight from above makes a wide soft pool of light on the wall around the frame that fades gently into shade at the edges of the picture; the lamp itself is not visible."),
              "senja": f"Low golden hour sunlight from the {sisi} throws one large soft glowing patch of light on the wall and lightly over the poster, with calm shade around it."}[sn]
    sudut = "Photographed perfectly straight on, frame edges vertical." if not yaw else f"Photographed from a gentle three-quarter angle from the {'right' if yaw > 0 else 'left'}, vertical lines stay vertical."
    return " ".join(["Turn the simple layout sketch into a real photograph. Keep the poster frame exactly where it is in the sketch, with the same size, the same angle and the same width to height proportions.", f"{umum.NAMA[x['bingkai']]} {tempat}", sudut,
        cahaya + (" The wall colour stays deep and rich, the same colour everywhere, only lighter in the light." if L < 50 else ""), f"The frame casts a small soft shadow on the wall to its {balas}.",
        f"The frame holds one blank, flat, matte pure white sheet of paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in {jauh.NISBAH[x['saiz']]} proportions, very thin slim frame profile.",
        "The background is one single flat wall that fills the whole width of the picture: no room corner, no side wall, no window, no window frame, no curtain and no door in view. The scene is completely minimal, with calm empty space on both sides. No furniture, no plants, no vase, no objects, no other pictures, no text, no logos. All four corners of the frame are fully visible and nothing stands in front of it.",
        "Clean minimal editorial interior photograph, natural light, real wall texture, 50mm lens, crisp detail."])


def jana(p, emb, no, benih):
    ASAL = jauh.topeng if not hasattr(jauh, "_asal") else jauh._asal; jauh._asal = ASAL
    lk = lakaran(no, benih); jauh.topeng = lambda q, ql, pg=(), luar=10, dalam=None: ASAL(q, ql, pg, 14 if luar == 56 else 4)
    return jauh.jana(p, emb, lk, benih, 3, 4, 480)


if __name__ == "__main__":
    if sys.argv[1] == "bina": json.dump(S, open("gaya300.json", "w"), indent=0)
    elif sys.argv[1] == "senarai":
        for k in ("warna", "kemas", "sinar", "letak", "bingkai", "saiz", "yaw", "lantai"): print(k, dict(collections.Counter((x["untuk"][0], x[k]) if k in ("bingkai",) else x[k] for x in S.values()).most_common()))
        print("unik", len({(x["untuk"], x["warna"], x["kemas"], x["sinar"], x["letak"]) for x in S.values()}), "tanpa warna", len({(x["kemas"], x["sinar"], x["letak"]) for x in S.values()}))
    else:
        L = sys.argv[2].split(","); T = Image.new("RGB", (8 * 246, -(-len(L) // 8) * 386), "white"); d = ImageDraw.Draw(T)
        for i, n in enumerate(L):
            im = lakaran(n, 1, 1)[0]; im.thumbnail((240, 360)); x = S[n]; T.paste(im, (i % 8 * 246, i // 8 * 386)); d.text((i % 8 * 246 + 3, i // 8 * 386 + 364), f"{n} {x['warna']} {x['kemas']} {x['sinar']} {x['letak']}", fill="black")
        T.save(sys.argv[3], quality=88)
