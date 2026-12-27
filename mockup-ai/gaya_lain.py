"""Gaya general lain (27 Dis 2026): H01-H08, menegak 2:3, tiada barang. Tambahan kepada umum.py (enjin sama).
  python gaya.py lakaran | jana H01 31 H02 31 ...
ln "tiada" = tergantung di dinding; "rak" = duduk atas papan nipis; selain itu bersandar di lantai (umum.lakaran)"""
import sys, os, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import umum, jauh
from umum import C, H_, G, DIND, LANT
DIND.update({"bata": ((243, 240, 235), "white painted brick", (246, 243, 238)), "panel": ((236, 229, 217), "warm cream wall with simple classic raised picture-frame moulding panels, a", (236, 229, 217)),
    "sage": ((190, 201, 176), "smooth plain soft sage green", (194, 204, 181)), "ros": ((222, 186, 170), "soft dusty terracotta pink limewash plaster", (222, 188, 172)),
    "arang": ((92, 92, 92), "smooth plain charcoal grey", (88, 88, 88))})
DIND.update({"biru": ((52, 64, 84), "smooth plain deep navy blue", (50, 61, 80)), "hijau": ((58, 74, 62), "smooth plain deep forest green", (55, 71, 59)), "coklat": ((92, 70, 58), "smooth plain deep chocolate brown", (88, 67, 55)),
    "panelh": ((60, 76, 65), "deep forest green wall with simple classic raised picture-frame moulding panels, a", (60, 76, 65)), "bataa": ((88, 88, 89), "charcoal painted brick", (84, 84, 85))})
GELAP = ("arang", "biru", "hijau", "coklat", "panelh", "bataa")
LANT.update({"rak": ((226, 200, 162), "a long thin light oak wall shelf"), "tiada": ((0, 0, 0), "")})
BARU = {
 "H01": ("2:3", "24x36", H_, "putih", "tiada", "jeriji", 1, 0, .33, .50),
 "H02": ("2:3", "18x24", C, "krim", "tiada", "daun", -1, 0, .32, .50),
 "H03": ("2:3", "24x36", H_, "bata", "oakp", "lembut", 1, 0, .32, .53),
 "H04": ("2:3", "24x36", C, "panel", "oak", "lembut", -1, 0, .30, .54),
 "H05": ("2:3", "18x24", C, "sage", "oak", "lembut", 1, 0, .31, .56),
 "H06": ("2:3", "16x20", G, "ros", "konkrit", "serong", -1, 0, .29, .56),
 "H07": ("2:3", "24x36", C, "arang", "konkrit", "lembut", -1, 0, .32, .53),
 "H08": ("2:3", "16x20", C, "greige", "rak", "jeriji", -1, 0, .32, .50),
}
BARU.update({  # variasi G17: dinding gelap, bingkai kayu cerah
 "K01": ("2:3", "18x24", C, "arang", "konkrit", "lembut", 1, 16, .30, .55),
 "K02": ("2:3", "24x36", C, "biru", "oak", "lembut", -1, 0, .32, .53),
 "K03": ("2:3", "18x24", C, "biru", "tiada", "jeriji", 1, 0, .32, .50),
 "K04": ("2:3", "24x36", C, "hijau", "oak", "serong", -1, 0, .31, .53),
 "K05": ("2:3", "16x20", C, "hijau", "rak", "jeriji", -1, 0, .32, .50),
 "K06": ("2:3", "24x36", C, "coklat", "oakp", "lembut", 1, 0, .32, .53),
 "K07": ("2:3", "18x24", C, "coklat", "konkrit", "lembut", -1, -15, .30, .55),
 "K08": ("2:3", "24x36", C, "arang", "tiada", "jeriji", -1, 0, .33, .50),
 "K09": ("2:3", "24x36", C, "panelh", "oak", "lembut", 1, 0, .30, .54),
 "K10": ("2:3", "18x24", C, "bataa", "oakp", "lembut", -1, 0, .31, .56),
})
umum.S.update(BARU); K0, L0, A0 = umum.Kam, umum.lakaran, umum.arahan


class Kam(K0):
    def __init__(self, x):
        if x[4] in LANT and x[4] not in ("rak", "tiada"): super().__init__(x); return
        kv, saiz, bk, dd, ln, ch, ke, yaw, luas, py = x; umum.set_kanvas(kv); jauh.LENSA[saiz] = 1.55 * 1.35; w, h = jauh.CM[saiz]; t = jauh.NIPIS[saiz]
        if ln == "tiada": jauh.Kamera.__init__(self, saiz, luas, 125 - h / 2, yaw, .5, py, 125., 0); self.gap = 0; return
        jauh.Kamera.__init__(self, saiz, luas, t, yaw, .5, py, h * .85, 0); a = math.radians(4.2); self.gap = h * math.sin(a)
        self.kertas = np.array([[-w / 2, t + h * math.cos(a), 2.2], [w / 2, t + h * math.cos(a), 2.2], [w / 2, t, 2.2 + self.gap], [-w / 2, t, 2.2 + self.gap]])


def daun(kam, ke, r, s):
    """topeng bayang dahan zaitun (0..1), kabur lembut"""
    W, H = jauh.W, jauh.H; m = Image.new("L", (W * s, H * s), 0); d = ImageDraw.Draw(m); lb = W * kam.z0 / kam.f; c = kam.kertas.mean(0); u = lb / 100
    for x0, y0, a, n in ((.60, .74, 218, 17), (.62, .36, 200, 13), (.20, .80, 246, 10), (.62, -.12, 206, 10), (.60, -.48, 176, 8)):
        p = np.array([c[0] - ke * x0 * lb, c[1] + y0 * lb]); t = math.radians(180 - a) if ke == 1 else math.radians(a)
        for i in range(n):
            q = p + 5.4 * u * np.array([math.cos(t), math.sin(t)]); d.line(kam.poli([(*p, 0), (*q, 0)], s), fill=255, width=max(2, round(.7 * u * kam.f / kam.z0 * s)))
            for g in (-1, 1):
                b = t + g * r.uniform(.5, 1.0); l, w = r.uniform(8, 12) * u, r.uniform(1.5, 2.1) * u; e, f = np.array([math.cos(b), math.sin(b)]), np.array([-math.sin(b), math.cos(b)])
                d.polygon(kam.poli([(*(p + e * l * v + f * w * math.sin(math.pi * v) * z), 0) for z, vs in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9))) for v in vs], s), fill=255)
            p = q; t += r.uniform(-.13, .13)
    return m.filter(ImageFilter.GaussianBlur(1.0 * u * kam.f / kam.z0 * s))


def corak(im, kam, dd, s, r):
    """bata / kumai / plaster kapur pada dinding"""
    W, H = jauh.W, jauh.H; d = ImageDraw.Draw(im); w0 = DIND[dd][0]; px = kam.f / kam.z0 * s
    if dd in ("bata", "bataa"):
        for i in range(0, 45):
            y = 8 + i * 7.5; d.line(kam.poli([(-200, y, 0), (200, y, 0)], s), fill=jauh.cerah(w0, .90), width=max(2, round(.8 * px)))
            for j in range(-10, 10): x = j * 22. + (11 if i % 2 else 0); d.line(kam.poli([(x, y, 0), (x, y + 7.5, 0)], s), fill=jauh.cerah(w0, .92), width=max(2, round(.7 * px)))
    elif dd in ("panel", "panelh"):
        for a, c in ((-46, 46), (-150, -58), (58, 150)):
            for lb, f, o in ((2.6, .93, 0), (.8, .82, .9), (.8, 1.05, -.9)):
                p = kam.poli([(a - o, 190 + o, 0), (c + o, 190 + o, 0), (c + o, 20 - o, 0), (a - o, 20 - o, 0)], s); d.line(p + p[:1], fill=jauh.cerah(w0, f), width=max(2, round(lb * px)))
    elif dd == "ros":
        g = np.random.default_rng(r.randrange(1 << 30)); n = sum(np.asarray(Image.fromarray(g.normal(size=(a, a * 2 // 3)).astype(np.float32)).resize(im.size, Image.BICUBIC)) * k for a, k in ((6, .022), (14, .016), (40, .01)))
        im.paste(Image.fromarray((np.asarray(im, np.float32) * (1 + n[..., None])).clip(0, 255).astype(np.uint8)))


def lakaran(no, benih=1, s=2):
    x = umum.S[no]
    if no not in BARU: return L0(no, benih, s)
    kv, saiz, bk, dd, ln, ch, ke, yaw, luas, py = x
    if ln not in ("rak", "tiada"):  # sandar lantai: guna lakaran asal, corak dilukis selepas dinding
        siap = [0]
        baru = Image.new
        def new(mode, size, color=0):
            i = baru(mode, size, color)
            if not siap[0] and mode == "RGB" and size == (jauh.W * s, jauh.H * s): siap[0] = 1; corak(i, Kam(x), dd, s, random.Random(no))
            return i
        Image.new = new
        try: return L0(no, benih, s)
        finally: Image.new = baru
    r = random.Random(f"{no}{benih}"); kam = Kam(x); W, H = jauh.W, jauh.H; px = kam.f / kam.z0 * s; w0 = DIND[dd][0]; P = lambda p: kam.poli(p, s)
    im = Image.new("RGB", (W * s, H * s), w0); kp = kam.kertas; u = lambda v: v / np.linalg.norm(v); ex, ey = u(kp[1] - kp[0]), u(kp[0] - kp[3]); t = jauh.NIPIS[saiz]
    luar = kp + t * np.array([ey - ex, ey + ex, ex - ey, -ex - ey]); q, ql = kam(kp), kam(luar)
    def gelap(im, poli, f, kabur):
        z = Image.new("L", im.size, 0); dz = ImageDraw.Draw(z)
        for p in poli: dz.polygon(P(p), fill=255)
        z = np.asarray(z.filter(ImageFilter.GaussianBlur(kabur * px)), np.float32)[..., None] / 255
        return Image.fromarray((np.asarray(im, np.float32) * (1 - (1 - f) * z)).clip(0, 255).astype(np.uint8))
    if ln == "rak":
        D, T = 13., 2.6; w1 = LANT["rak"][0]
        im = gelap(im, [[(-300, -T, 0), (300, -T, 0), (300, -T - 7, 0), (-300, -T - 7, 0)]], .74, 2.0); d = ImageDraw.Draw(im)
        d.polygon(P([(-300, 0, 0), (300, 0, 0), (300, 0, D), (-300, 0, D)]), fill=w1); d.polygon(P([(-300, 0, D), (300, 0, D), (300, -T, D), (-300, -T, D)]), fill=jauh.cerah(w1, .86))
        g = kam.gap; w2 = luar.copy(); w2[:, 2] = .2; o = np.array([[ke * 2, -1, 0], [ke * 2, -1, 0], [ke * (2 + g), 0, 0], [ke * (2 + g), 0, 0]])
        im = gelap(im, [w2 + o, [(luar[3][0] + ke * 3, 0, 0), (luar[2][0] + ke * (3 + g), 0, 0), (luar[2][0] + ke, 0, g + 2.6), (luar[3][0] + ke, 0, g + 2.6)]], .66, 1.4)
        im = gelap(im, [[(luar[3][0], 0, g), (luar[2][0], 0, g), (luar[2][0], 0, g + 2.6), (luar[3][0], 0, g + 2.6)]], .42, .3)
    else:
        w2 = luar.copy(); w2[:, 2] = .1; im = gelap(im, [w2 + np.array([ke * 1.8, -2.2, 0])], .60, 1.3)
    tek, _ = jauh.tekstur(saiz, bk, r); jauh.tampal_petak(im, tek, ql * s)
    if ch == "jeriji": m = jauh.cahaya(kam, {"ke": ke, "sinar": "jeriji"}, r, s); m = np.asarray(m, np.float32)[..., None] / 255; teduh, terang = (.84, .81, .775), (1.05, 1.015, .95)
    else: m = 1 - np.asarray(daun(kam, ke, r, s), np.float32)[..., None] / 255; teduh, terang = (.80, .775, .74), (1.04, 1.01, .955)
    z = Image.new("L", m.shape[1::-1], 0); ImageDraw.Draw(z).polygon([tuple(v) for v in ql * s], fill=255); z = np.asarray(z, np.float32)[..., None] / 255; m = 1 - (1 - m) * (1 - .5 * z)
    a = np.asarray(im, np.float32) * (np.array(teduh, np.float32) * (1 - m) + np.array(terang, np.float32) * m)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS), q, ql, []


def arahan(no):
    if no not in BARU: return A0(no)
    kv, saiz, bk, dd, ln, ch, ke, yaw, luas, py = umum.S[no]; sisi = "left" if ke == 1 else "right"; balas = "right" if ke == 1 else "left"
    if ln not in ("rak", "tiada"):
        t = A0(no).replace("calm neutral grey tones, ", "")
        if dd == "bata": t = t.replace("completely empty white painted brick wall", "completely empty old brick wall painted matte white, with real uneven bricks and mortar lines running straight and level behind the frame")
        if dd == "panel": t = t.replace("completely empty " + DIND[dd][1] + " wall with a simple", "completely empty warm cream wall with simple classic rectangular moulding panels, and a simple")
        if dd == "bataa": t = t.replace("completely empty charcoal painted brick wall", "completely empty old brick wall painted matte charcoal grey, with real uneven bricks and mortar lines running straight and level behind the frame")
        if dd == "panelh": t = t.replace("completely empty " + DIND[dd][1] + " wall with a simple", "completely empty deep forest green wall with simple classic rectangular moulding panels, and a simple")
        if dd in GELAP: t = t.replace("neutral white balance", "gentle moody contrast, neutral white balance")
        return t
    tempat = (f"{umum.NAMA[bk]} hangs flat on a completely empty {DIND[dd][1]} plaster wall. Only the wall is visible, no floor and no ceiling." if ln == "tiada" else
              f"{umum.NAMA[bk]} stands on {LANT[ln][1]} and leans gently back against a completely empty {DIND[dd][1]} wall. The shelf is one plain thin board that runs level across the whole picture, with nothing else on it.")
    sinar = (f"Warm golden morning sunlight from a tall paned window on the {sisi} casts a large soft window-grid pattern of light diagonally across the wall and lightly over the poster; the window itself is not visible." if ch == "jeriji" else
             f"Warm sunlight from the {sisi} casts soft blurred shadows of olive branches and leaves across the wall and lightly over the poster; the tree itself is not visible, only its shadow.")
    return " ".join(["Turn the simple layout sketch into a real photograph. Keep the poster frame exactly where it is in the sketch, with the same size, the same angle and the same width to height proportions.", tempat,
        "Photographed perfectly straight on, frame edges vertical.", sinar + (" The wall colour stays deep and dark." if dd in GELAP else ""), f"The frame casts a small soft shadow on the wall to its {balas}.",
        f"The frame holds one blank, flat, matte pure white sheet of paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in {jauh.NISBAH[saiz]} proportions, very thin slim frame profile.",
        "The scene is completely minimal, with calm empty space on both sides. No furniture, no plants, no vase, no objects, no other pictures, no text, no logos. All four corners of the frame are fully visible and nothing stands in front of it.",
        "Clean minimal editorial interior photograph, warm natural light, real plaster and wood texture, 50mm lens, crisp detail."])


umum.Kam, umum.lakaran, umum.arahan = Kam, lakaran, arahan
if __name__ == "__main__":
    if sys.argv[1] == "lakaran":
        T = Image.new("RGB", (5 * 400, 2 * 610), "white")
        for i, k in enumerate([k for k in BARU if k[0] == sys.argv[2]]):
            im, q, ql, _ = lakaran(k); im.save(f"lakaran/{k}.jpg", quality=92); print(k, "bawah", round(1 - ql[:, 1].max() / 1440, 3), "sisi", round(ql[:, 0].min() / 960, 3)); im.thumbnail((390, 600)); T.paste(im, (i % 5 * 400, i // 5 * 610))
        T.save("lakaran.jpg")
    else:
        a = sys.argv[2:]; umum.jana([(a[i], int(a[i + 1])) for i in range(0, len(a), 2)])
