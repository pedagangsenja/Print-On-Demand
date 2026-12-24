"""Turunkan swash bawah (komponen berasingan paling rendah) supaya ada celah jelas dengan huruf di atasnya.
Guna: python3 -I turun_swash.py <poster.jpg> <keluar.jpg> <piksel>"""
import sys, cv2, numpy as np
from PIL import Image
masuk, keluar, dy = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = Image.open(masuk).convert('RGB'); a = np.array(im); g = a[..., 0]
n, lab, st, _ = cv2.connectedComponentsWithStats((g > 127).astype(np.uint8), connectivity=4)
besar = [i for i in range(1, n) if st[i, 4] > 5000]
i = max(besar, key=lambda k: st[k, 1] + st[k, 3])
print('swash', st[i].tolist(), 'daripada', len(besar), 'komponen')
if st[i, 2] < 3 * st[i, 3] and st[i, 3] > 700: sys.exit('swash bercantum dengan huruf, tidak diubah')
latar = a[5, 5].copy(); k = np.ones((5, 5), np.uint8)
m = lab == i
lain = cv2.dilate(((lab != i) & (lab > 0)).astype(np.uint8), k) > 0
tepi = (cv2.dilate(m.astype(np.uint8), k) > 0) & ~((lab != i) & (lab > 0))
# swash dilicinkan supaya tiada bonjol di tempat celah asal
s = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 9); s = (s > .5).astype(np.uint8)
s = cv2.GaussianBlur(s * 255, (0, 0), 1.0)
b = a.copy(); b[tepi & ~(lain & (g > 60) & ~m)] = latar; b[m] = latar
s = np.roll(s, dy, 0)[..., None] / 255.
warna = np.median(a[m], 0)
b = np.maximum(b, (latar * (1 - s) + warna * s)).round().astype(np.uint8)
z = cv2.connectedComponents((b[..., 0] > 127).astype(np.uint8), connectivity=4)[0]
Image.fromarray(b).save(keluar, quality=95, subsampling=0, dpi=(300, 300), icc_profile=im.info.get('icc_profile'))
print('siap', b.shape, 'komponen', n, z)
