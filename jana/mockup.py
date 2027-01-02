# Tampal poster 2:3 ke templat mockup. Port mockup_rgb.py v6.1 (_susun: multiply + lapisan cahaya k=0.3,
# poster diluaskan 1.5 px pada lebar 2000, supersample 3x). Q tetap dari aset (sudah lulus QC 3 lapis + P2
# bagi seed ini), jadi tiada semakan P2 di sini. Topeng objek depan tidak disokong (templat seed: topeng=false).
# Cache setiap templat: latar, topeng Q dan peta cahaya dikira SEKALI, poster sahaja berubah.
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
K_CAHAYA = 0.3


def _coeffs(src, dst):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


def _isect(a1, a2, b1, b2):
    d1 = a2 - a1; d2 = b2 - b1
    t = np.linalg.solve(np.array([d1, -d2]).T, b1 - a1)
    return a1 + d1 * t[0]


class Templat:
    def __init__(self, fail, Q, poster_size, W=2000, ss=3):
        self.W = W
        Ws = W * ss
        bg = Image.open(fail).convert('RGB')
        s = Ws / bg.width
        bg = bg.resize((Ws, int(round(bg.height * s))), Image.LANCZOS)
        self.size = bg.size
        Qp = np.array([(x * bg.width, y * bg.height) for x, y in Q])
        lp = 1.5 * ss
        L = []
        for i in range(4):
            p0, p1 = Qp[i], Qp[(i + 1) % 4]
            d = p1 - p0
            n = np.array([-d[1], d[0]]) / np.hypot(*d)
            L.append((p0 - n * lp, p1 - n * lp))
        Qx = [tuple(_isect(*L[(i - 1) % 4], *L[i])) for i in range(4)]
        pw, ph = poster_size
        self.c = _coeffs([(0, 0), (pw, 0), (pw, ph), (0, ph)], Qx)
        self.poster_size = poster_size
        m = Image.new('L', (pw, ph), 255).transform(bg.size, Image.PERSPECTIVE, self.c, Image.BICUBIC, fillcolor=0)
        self.a1 = np.asarray(bg, np.float32) / 255
        k = np.asarray(m, np.float32)[..., None] / 255
        msk = k[..., 0] > 0.99
        Lm = self.a1.mean(2, keepdims=True)
        P = float(np.percentile(Lm[msk], 50)) if msk.any() else 1.0
        Hl = np.clip((Lm - P) / max(1 - P, 0.05), 0, 1)
        self.cahaya = 1 - K_CAHAYA * Hl          # faktor (1-out) didarab ini
        self.k = k
        self.latar = self.a1 * (1 - k)           # bahagian templat di luar poster

    def tampal(self, poster, out, kualiti=90):
        ps = poster.convert('RGB')
        assert ps.size == self.poster_size, (ps.size, self.poster_size)
        wp = ps.transform(self.size, Image.PERSPECTIVE, self.c, Image.BICUBIC, fillcolor=(255, 255, 255))
        p = np.asarray(wp, np.float32) / 255
        o = self.a1 * p
        o = 1 - (1 - o) * self.cahaya
        r = (self.latar + o * self.k) * 255
        im = Image.fromarray(np.clip(r, 0, 255).astype(np.uint8))
        im = im.resize((self.W, int(round(im.height * self.W / im.width))), Image.LANCZOS)
        im.save(out, quality=kualiti)
        return out
