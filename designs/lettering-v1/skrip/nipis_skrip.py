"""Nipiskan skrip sahaja (caps kecil kekal) supaya tebal strok = sasaran x lebar blok. Untuk imej AI yang skripnya lebih tebal daripada seed.
Guna: python3 -I nipis_skrip.py <poster.jpg> <keluar.jpg> [sasaran=0.033] [buang_nipis=0]
buang_nipis=1: buang sapuan hiasan nipis yang berasingan (lebar strok < 0.02 lebar blok)."""
import sys, cv2, numpy as np
from PIL import Image
masuk, keluar = sys.argv[1:3]; sas = float(sys.argv[3]) if len(sys.argv) > 3 else .033; buang = len(sys.argv) > 4 and sys.argv[4] == '1'
im = Image.open(masuk).convert('RGB'); a = np.array(im); g = a[..., 0]
H, W = g.shape; b = (g > 122).astype(np.uint8)
def lebar(m):
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5); r = (d >= cv2.dilate(d, np.ones((5, 5)))) & (d > 6)
    return float(np.median(2 * d[r])) if r.any() else 0.
x = np.nonzero(b.any(0))[0]; L = x[-1] - x[0]
n, lab, st, _ = cv2.connectedComponentsWithStats(b, connectivity=4)
caps = np.zeros_like(b); skrip = np.zeros_like(b); nc = 0
for i in range(1, n):
    w, h, luas = st[i, 2:5]
    if luas < 60: continue
    m = (lab == i).astype(np.uint8)
    if .035 * H < h < .10 * H and w < .16 * W and luas / (w * h) > .28 and lebar(m) < .034 * L and luas > 5000: caps |= m; nc += 1; continue
    if buang and w > 60 and lebar(m) < .02 * L: print('  buang sapuan', st[i].tolist()); continue
    skrip |= m
t0 = lebar(skrip); d = max(0., (t0 - sas * L) / 2)
dt = lambda m: cv2.distanceTransform(m, cv2.DIST_L2, 5)
s = np.clip(dt(skrip) - dt(1 - skrip) - d + .5, 0, 1)
s = cv2.GaussianBlur(s.astype(np.float32), (0, 0), .8)
c = cv2.dilate(caps, np.ones((5, 5), np.uint8)) * np.where(cv2.dilate(skrip, np.ones((5, 5), np.uint8)) > 0, caps, 1)
warna = np.median(a[b > 0], 0); latar = a[5, 5].astype(float)
o = np.maximum(latar * (1 - s[..., None]) + warna * s[..., None], np.where(c[..., None] > 0, a, latar))
o = o.round().astype(np.uint8); q = (o[..., 0] > 122)
y, x = np.nonzero(q.any(1))[0], np.nonzero(q.any(0))[0]; L2 = x[-1] - x[0]; f = .84 * W / L2
A = np.float32([[f, 0, W / 2 - f * (x[0] + x[-1]) / 2], [0, f, H / 2 - f * (y[0] + y[-1]) / 2]])
o = cv2.warpAffine(o, A, (W, H), flags=cv2.INTER_CUBIC, borderValue=tuple(int(v) for v in latar))
Image.fromarray(o).save(keluar, quality=95, subsampling=0, dpi=(300, 300), icc_profile=im.info.get('icc_profile'))
print(keluar.split('/')[-1], 'caps', nc, 'strok %.4f -> %.4f' % (t0 / L, lebar((q & (cv2.dilate(caps, np.ones((5, 5), np.uint8)) == 0)).astype(np.uint8)) / L2), 'nipis %.1f px sesisi' % d, 'skala %.3f' % f)
