"""Mockup general (27 Dis 2026): bingkai bersandar di lantai pada dinding kosong. Melintang atau menegak; dinding kelabu cahaya lembut atau cahaya matahari serong.
Guna enjin jauh.py (lakaran 3D cm + kunci bingkai); saiz kanvas ditukar setiap gambar.
  python umum.py lakaran            semua lakaran -> lakaran/*.jpg + geo.json (penjuru kertas)
  python umum.py jana G01 11 G02 11 ...
"""
import sys, os, json, math, random, time, gc

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import jauh
KAN = {"4:3": (1408, 1056), "3:2": (1440, 960), "2:3": (960, 1440)}
RUJ = {"4:3": 704, "3:2": 720, "2:3": 480}
C, H_, G = "kayu cerah", "hitam", "kayu gelap"
DIND = {"kelabu": ((222, 220, 217), "smooth plain light neutral grey plaster", (212, 210, 207)), "kelabu2": ((207, 206, 204), "smooth plain soft mid grey plaster", (198, 197, 195)),
        "krim": ((240, 230, 213), "smooth plain warm cream", (244, 238, 228)), "putih": ((244, 240, 234), "smooth plain warm white", (248, 246, 242)), "greige": ((224, 212, 196), "smooth plain warm beige", (234, 226, 214))}
LANT = {"konkrit": ((196, 192, 186), "a smooth pale grey polished concrete floor"), "oak": ((222, 190, 148), "a light oak plank floor with the planks running towards the camera"), "oakp": ((206, 190, 168), "a pale washed oak plank floor")}
# id: kanvas, saiz, bingkai, dinding, lantai, cahaya, arah (1 dari kiri), yaw, luas, py
S = {
 "G01": ("2:3", "18x24", H_, "kelabu2", "konkrit", "lembut", 1, 0, .33, .55),
 "G02": ("2:3", "24x36", C, "krim", "oak", "serong", -1, 0, .30, .53),
 "G03": ("2:3", "24x36", H_, "kelabu", "oakp", "lembut", -1, 0, .32, .53),
 "G04": ("2:3", "18x24", C, "kelabu", "konkrit", "lembut", -1, 0, .31, .56),
 "G05": ("2:3", "24x36", H_, "putih", "oak", "serong", 1, 0, .30, .53),
 "G06": ("2:3", "16x20", G, "greige", "oak", "serong", -1, 0, .29, .57),
 "G07": ("2:3", "24x36", C, "kelabu", "konkrit", "lembut", 1, 16, .30, .53),
 "G08": ("2:3", "18x24", H_, "kelabu", "konkrit", "lembut", -1, 0, .32, .55),
 "G09": ("2:3", "24x36", C, "kelabu2", "oakp", "lembut", 1, 0, .32, .52),
 "G10": ("2:3", "16x20", G, "kelabu", "konkrit", "lembut", -1, -15, .29, .56),
}
ASAL = jauh.topeng
NAMA = {C: "A slim light oak poster frame", H_: "A slim matte black poster frame", G: "A slim walnut wood poster frame"}


def set_kanvas(k):
    jauh.W, jauh.H = KAN[k]


class Kam(jauh.Kamera):
    def __init__(self, x):
        kv, saiz, bk, dd, ln, ch, ke, yaw, luas, py = x
        set_kanvas(kv); jauh.LENSA[saiz] = 1.55 * 960 / jauh.W * (1.35 if kv == "2:3" else 1.7)
        w, h = jauh.CM[saiz]; t = jauh.NIPIS[saiz]
        super().__init__(saiz, luas, t, yaw, .5, py, 62. if h > 70 else 50., 0)
        a = math.radians(4.2); self.gap = h * math.sin(a)
        self.kertas = np.array([[-w / 2, t + h * math.cos(a), 2.2], [w / 2, t + h * math.cos(a), 2.2], [w / 2, t, 2.2 + self.gap], [-w / 2, t, 2.2 + self.gap]])


def lakaran(no, benih=1, s=2):
    x = S[no]; kv, saiz, bk, dd, ln, ch, ke, yaw, luas, py = x
    r = random.Random(f"{no}{benih}"); kam = Kam(x); W, H = jauh.W, jauh.H
    dinding, _, kaki = DIND[dd]; lantai = LANT[ln][0]
    im = Image.new("RGB", (W * s, H * s), dinding); d = ImageDraw.Draw(im); P = lambda p: kam.poli(p, s)
    d.polygon(P([(-900, 0, 0), (900, 0, 0), (900, 0, 900), (-900, 0, 900)]), fill=lantai)
    d.polygon(P([(-900, 0, 1.2), (900, 0, 1.2), (900, 8, 1.2), (-900, 8, 1.2)]), fill=kaki)
    if ln != "konkrit":
        for i in range(-60, 60):
            d.line(P([(i * 16., 0, 1.3), (i * 16., 0, 600)]), fill=jauh.cerah(lantai, .86), width=2 * s)
    kp = kam.kertas; u = lambda v: v / np.linalg.norm(v); ex, ey = u(kp[1] - kp[0]), u(kp[0] - kp[3]); t = jauh.NIPIS[saiz]
    luar = kp + t * np.array([ey - ex, ey + ex, ex - ey, -ex - ey]); q, ql = kam(kp), kam(luar); px = kam.f / kam.z0 * s
    # bayang bingkai sandar: sempit di atas, lebar di bawah
    g = kam.gap; kuat = 1.5 if ch == "serong" else 1.0
    def gelap(im, poli, f, kabur):  # darab bayang sahaja; garis dinding / lantai kekal tajam
        z = Image.new("L", im.size, 0); dz = ImageDraw.Draw(z)
        for p in poli: dz.polygon(P(p), fill=255)
        z = np.asarray(z.filter(ImageFilter.GaussianBlur(kabur * px)), np.float32)[..., None] / 255
        return Image.fromarray((np.asarray(im, np.float32) * (1 - (1 - f) * z)).clip(0, 255).astype(np.uint8))
    o = np.array([[ke * 2, -1, 0], [ke * 2, -1, 0], [ke * (2 + g * kuat), 0, 0], [ke * (2 + g * kuat), 0, 0]]); w0 = luar.copy(); w0[:, 2] = .2
    lt = [(luar[3][0] + ke * 3, 0, 0), (luar[2][0] + ke * (3 + g * kuat), 0, 0), (luar[2][0] + ke * 1, 0, g + 2.6), (luar[3][0] + ke * 1, 0, g + 2.6)]
    im = gelap(im, [w0 + o, lt], .66, 1.2 if ch == "serong" else 2.4)
    im = gelap(im, [[(luar[3][0], 0, g), (luar[2][0], 0, g), (luar[2][0], 0, g + 3.), (luar[3][0], 0, g + 3.)]], .38, .35)  # garis sentuh
    if yaw:  # sisi tebal bingkai yang nampak
        n = u(np.cross(ex, ey)); i, j = ((1, 2) if kam.c[0] > 0 else (0, 3))
        jauh.poligon_halus(im, P([luar[i], luar[j], luar[j] - 2.2 * n, luar[i] - 2.2 * n]), jauh.cerah(jauh.KAYU[bk][1], .8))
    tek, _ = jauh.tekstur(saiz, bk, r); jauh.tampal_petak(im, tek, ql * s)
    # cahaya
    m = Image.new("L", (W * s, H * s), 0); d = ImageDraw.Draw(m); lb = W * kam.z0 / kam.f; cy = kp[:, 1].mean()
    if ch == "serong":
        for a0, tb in ((.30, .34), (-.42, .20)):
            y0 = cy + a0 * lb + r.uniform(-.03, .03) * lb; sl = -ke * .62; f = lambda v: y0 + sl * v
            d.polygon(P([(-lb, f(-lb), 0), (lb, f(lb), 0), (lb, f(lb) - tb * lb, 0), (-lb, f(-lb) - tb * lb, 0)]), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(2.2 * px)); teduh, terang = (.80, .765, .72), (1.05, 1.01, .94)
    else:
        a = np.linspace(1, 0, W * s) if ke == 1 else np.linspace(0, 1, W * s); m = Image.fromarray(np.tile((a * 255).astype(np.uint8), (H * s, 1))); teduh, terang = (.93, .93, .935), (1.03, 1.03, 1.03)
    m = np.asarray(m, np.float32)[..., None] / 255
    if ch == "serong":  # teduh lebih ringan atas poster supaya teks jelas
        z = Image.new("L", m.shape[1::-1], 0); ImageDraw.Draw(z).polygon([tuple(v) for v in ql * s], fill=255); z = np.asarray(z, np.float32)[..., None] / 255; m = 1 - (1 - m) * (1 - .55 * z)
    a = np.asarray(im, np.float32) * (np.array(teduh, np.float32) * (1 - m) + np.array(terang, np.float32) * m)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS), q, ql, []


def arahan(no):
    kv, saiz, bk, dd, ln, ch, ke, yaw, luas, py = S[no]; sisi = "left" if ke == 1 else "right"; balas = "right" if ke == 1 else "left"
    sudut = ("Photographed perfectly straight on, camera level and low, frame edges vertical." if not yaw else f"Photographed from a gentle three-quarter angle from the {'right' if yaw > 0 else 'left'}, camera level and low, vertical lines stay vertical.")
    sinar = (f"Soft even diffused daylight from the {sisi}, neutral white balance, no sunbeams and no window pattern, only a soft shadow of the leaning frame on the wall to its {balas}, wider near the floor." if ch == "lembut" else
             f"Low warm golden sunlight from the {sisi} falls in broad soft diagonal bands across the bare wall and lightly over the frame, with calm shade between the bands, and the leaning frame casts a soft shadow on the wall to its {balas}.")
    gaya = "Clean minimal editorial product photograph, calm neutral grey tones, real plaster and floor texture, 50mm lens, crisp detail." if ch == "lembut" else "Clean minimal editorial interior photograph, warm natural light, real plaster and wood texture, 50mm lens, crisp detail."
    return " ".join(["Turn the simple layout sketch into a real photograph. Keep the poster frame exactly where it is in the sketch, with the same size, the same angle and the same width to height proportions.",
        f"{NAMA[bk]} stands on {LANT[ln][1]} and leans gently back against a completely empty {DIND[dd][1]} wall with a simple low skirting board in the same colour as the wall.", sudut, sinar,
        f"The frame holds one blank, flat, matte pure white sheet of paper that reaches the frame on all four sides: no mat, no border, no text, no picture. Tall portrait frame in {jauh.NISBAH[saiz]} proportions, very thin slim frame profile.",
        "The scene is completely minimal: only the bare wall, the skirting board, the floor and the one frame, with calm empty space on both sides. No furniture, no plants, no vase, no objects, no visible window, no other pictures, no text, no logos. All four corners of the frame are fully visible and nothing stands in front of it.", gaya])


def jana(senarai):
    import torch
    from diffusers import Flux2KleinPipeline
    torch.set_num_threads(4); M = "/home/user/g/model"; ids = sorted({a for a, _ in senarai})
    p = Flux2KleinPipeline.from_pretrained(M, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.no_grad():
        emb = {k: p.encode_prompt(arahan(k))[0] for k in ids}
    del p; gc.collect(); print("arahan dibaca", flush=True)
    p = Flux2KleinPipeline.from_pretrained(M, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); p.set_progress_bar_config(disable=True)
    for k, b in senarai:
        t = time.time(); f = f"/home/user/g/keluar/{k}_{b}.png"
        if os.path.exists(f): continue
        lk = lakaran(k, b); jauh.topeng = lambda q, ql, pg=(), luar=10, dalam=None: ASAL(q, ql, pg, 14 if luar == 56 else 4)  # jidar kunci kecil: lantai dan dinding rapat bingkai kekal bertekstur
        im = jauh.jana(p, emb[k], lk, b, 3, 4, RUJ[S[k][0]]); im.save(f); print(k, b, im.size, round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "lakaran":
        os.makedirs("/home/user/g/lakaran", exist_ok=True); L = []
        for k in S:
            im, q, ql, _ = lakaran(k); im.save(f"/home/user/g/lakaran/{k}.jpg", quality=92); L.append(im); w, h = im.size
            A = abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(4))) / 2 / w / h
            print(k, S[k][:6], "luas", round(A, 3), "bawah", round((h - ql[:, 1].max()) / h, 3), "atas", round(ql[:, 1].min() / h, 3))
        T = Image.new("RGB", (5 * 400, 2 * 610), "white")
        for i, im in enumerate(L):
            im.thumbnail((390, 600)); T.paste(im, (i % 5 * 400, i // 5 * 610))
        T.save("/home/user/g/lakaran.jpg")
    else:
        a = sys.argv[2:]; jana([(a[i], int(a[i + 1])) for i in range(0, len(a), 2)])
