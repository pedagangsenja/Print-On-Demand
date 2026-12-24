"""Poster akhir v2 daripada imej lettering AI yang lulus QC (hitam putih).
v2 (23 Dis 2026): v1 MEMUTAR blok 8 darjah, jadi strok tegak ikut berpusing ke kiri dan huruf hilang condong (12 lawan 16
darjah pada rujukan). Kini blok dinaikkan dengan RICIH MENEGAK (garis dasar naik, strok kekal arah) dan baki condong
diisi RICIH MENDATAR sehingga puncak condong strok = sasaran rujukan.
Guna: python3 -I poster_ai2.py <imej.png> <keluar.jpg> [naik=9.6] [condong=16] [lebar=0.84] [tebal=0]
tebal = sasaran tebal strok skrip / lebar blok (rujukan 0.032; 0 = asal). Caps kecil tidak ditebalkan."""
import sys
import cv2
import numpy as np
from PIL import Image

W, H, LATAR, DAKWAT = 2400, 3600, (13, 13, 13), (231, 231, 229)
CAPS = 9.0   # condong caps kecil (darjah), dianggar daripada batang T dan Y pada STAY rujukan
CELAH_DALAM = 5   # celah / lubang huruf minimum selepas ditebalkan (piksel pada imej 768 lebar)
CELAH = 7     # jarak minimum caps ke skrip (piksel pada imej 768 lebar)


def condong_strok(g):
    """Median condong strok (darjah dari tegak, + = kanan)."""
    g = cv2.GaussianBlur(cv2.resize(g, (1000, int(g.shape[0] * 1000 / g.shape[1])), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 2)
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    m = np.hypot(gx, gy)
    a = (np.degrees(np.arctan2(gy, gx)) + 90) % 180 - 90
    return float(np.median(a[(m > m.max() * .4) & (abs(a) < 50)]))


def bersih(g):
    b = (cv2.GaussianBlur(g, (0, 0), 1.0) > 100).astype(np.uint8)
    n, L, S, _ = cv2.connectedComponentsWithStats(b, connectivity=8)          # bintik < 0.015% kanvas dibuang
    b = np.isin(L, [i for i in range(1, n) if S[i, 4] >= 0.00015 * g.size]).astype(np.uint8)
    n, L, S, _ = cv2.connectedComponentsWithStats(1 - b, connectivity=4)      # lubang tekstur kecil dalam strok ditutup
    for i in range(1, n):
        if S[i, 4] < 0.00004 * g.size:
            b[L == i] = 1
    f = np.where(cv2.dilate(b, np.ones((3, 3), np.uint8)) > 0, g, 0).astype(np.float32) / 255
    f[cv2.erode(b, np.ones((3, 3), np.uint8)) > 0] = 1.0                      # anti-alias asal kekal di tepi
    return b, f


def tebal_strok(b):
    """Median tebal strok skrip (piksel) pada garis tengah."""
    d = cv2.distanceTransform(b, cv2.DIST_L2, 5)
    return float(2 * np.median(d[(d >= cv2.dilate(d, np.ones((3, 3), np.float32))) & (d > 3)]))


def tebalkan(f, sasar):
    """Kembangkan strok sama rata (medan jarak, skala 4x). Celah dan lubang huruf dikekalkan sekurang-kurangnya CELAH_DALAM piksel."""
    z = 4
    g = cv2.GaussianBlur(cv2.resize(f, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC), (0, 0), z * 0.9)
    b = (g > 0.5).astype(np.uint8)
    t = max(0.0, (sasar * z - tebal_strok(b)) / 2)
    d = cv2.distanceTransform(1 - b, cv2.DIST_L2, 5)
    # separuh lebar celah setempat = jarak pada garis tengah celah, disebarkan ke piksel sekelilingnya
    r = int(np.ceil(t + CELAH_DALAM * z / 2)) + 1
    lok = cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    had = cv2.GaussianBlur(np.clip(lok - CELAH_DALAM * z / 2, 0, t).astype(np.float32), (0, 0), z * 1.5)
    out = np.clip((had - d) / z + 0.5, 0, 1).astype(np.float32)
    out[b > 0] = 1.0
    # celah serpihan (lebih sempit daripada ~3 piksel) ditutup terus supaya sambungan huruf bersih, bukan garis rambut
    k = int(round(1.6 * z)) * 2 + 1
    penuh = cv2.morphologyEx((out > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    n, L, S, _ = cv2.connectedComponentsWithStats(1 - penuh, connectivity=4)
    dalam = cv2.distanceTransform(1 - penuh, cv2.DIST_L2, 5)
    for i in range(1, n):
        x, y, bw, bh = S[i, :4]
        separuh = dalam[y:y + bh, x:x + bw][L[y:y + bh, x:x + bw] == i].max()
        if S[i, 4] < 26 * z * z or (S[i, 4] < 90 * z * z and separuh < 2.6 * z):                                              # lubang kecil yang nampak seperti kotoran
            penuh[L == i] = 1
    out = np.maximum(out, cv2.GaussianBlur(penuh.astype(np.float32), (0, 0), z * 0.4))
    return cv2.resize(cv2.GaussianBlur(out, (0, 0), z * 0.5), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_AREA), t / z


def condong_caps(b, f, tan, tebal=0.0):
    """Condongkan setiap huruf caps kecil (komponen setinggi 4-8.5% kanvas, bukan swash / titik i) pada pusatnya sendiri."""
    n, L, S, C = cv2.connectedComponentsWithStats(b, connectivity=8)
    h, w = b.shape
    fo, kira = f.copy(), 0
    pilih = [i for i in range(1, n) if 0.040 * h <= S[i, 3] <= 0.085 * h and S[i, 2] <= 1.7 * S[i, 3]
             and S[i, 4] >= 0.28 * S[i, 2] * S[i, 3]]
    tp = {i: cv2.dilate((L == i).astype(np.uint8), np.ones((3, 3), np.uint8)) for i in pilih}
    for i in pilih:
        fo[tp[i] > 0] = 0
    if tebal:
        x = np.nonzero(b.any(0))[0]
        fo, t = tebalkan(fo, tebal * (x[-1] - x[0]))
        print("  skrip ditebalkan %.1f piksel setiap sisi" % t)
    # baris caps = kumpulan huruf dengan pusat y berdekatan; setiap baris dianjak sedikit supaya tidak menyentuh skrip
    baris = []
    for i in sorted(pilih, key=lambda i: C[i][1]):
        if baris and C[i][1] - C[baris[-1][-1]][1] < 0.05 * h:
            baris[-1].append(i)
        else:
            baris.append([i])
    jarak = cv2.distanceTransform((fo < 0.4).astype(np.uint8), cv2.DIST_L2, 5)
    for grup in baris:
        lap = np.zeros_like(f)
        for i in grup:
            cy = S[i, 1] + S[i, 3] / 2
            A = np.float32([[1, -tan, tan * cy], [0, 1, 0]])
            lap = np.maximum(lap, np.clip(cv2.warpAffine((f * tp[i]).astype(np.float32), A, (w, h), flags=cv2.INTER_CUBIC), 0, 1))
        yy, xx = np.nonzero(lap > 0.4)
        calon = []
        for dx in range(-24, 25, 2):
            for dy in range(-20, 21, 2):
                d = float(jarak[np.clip(yy + dy, 0, h - 1), np.clip(xx + dx, 0, w - 1)].min())
                calon.append((min(d, CELAH) * 100 - np.hypot(dx, dy), d, dx, dy))
        _, d, dx, dy = max(calon)
        fo = np.maximum(fo, cv2.warpAffine(lap, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h)))
        kira += len(grup)
        print("  baris caps", len(grup), "huruf, anjak", dx, dy, "celah %.1f piksel" % d)
    return (fo > 0.5).astype(np.uint8), fo, kira


def lukis(b, f, naik, geser, lebar):
    """naik = garis dasar (darjah), geser = ricih mendatar tambahan (tan)."""
    ys, xs = np.nonzero(b)
    c = np.array([(xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2])
    R = np.array([[1, -geser], [0, 1]]) @ np.array([[1, 0], [-np.tan(np.radians(naik)), 1]])
    p = np.stack([xs - c[0], ys - c[1]]).T @ R.T
    lo, hi = p.min(0), p.max(0)
    k = min(lebar * W / (hi[0] - lo[0]), 0.80 * H / (hi[1] - lo[1]))
    A = np.hstack([k * R, (np.array([W / 2, H / 2]) - k * (R @ c + (lo + hi) / 2)).reshape(2, 1)])
    m = cv2.warpAffine(cv2.GaussianBlur(f, (0, 0), 1.9), A, (W, H), flags=cv2.INTER_CUBIC)
    return np.clip((cv2.GaussianBlur(m, (0, 0), k * 0.4) - 0.47) * k * 3.0 + 0.5, 0, 1)


if __name__ == "__main__":
    f, keluar = sys.argv[1:3]
    naik, sasar, lebar, tebal = (float(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((3, 9.6), (4, 16.0), (5, 0.84), (6, 0.0)))
    b, fl = bersih(cv2.imread(f, 0))
    geser = 0.0
    for _ in range(3):
        m = lukis(b, fl, naik, geser, lebar)
        s = condong_strok((m * 255).astype(np.uint8))
        if abs(s - sasar) < 0.7:
            break
        geser += np.tan(np.radians(sasar)) - np.tan(np.radians(s))
    b, fl, ncaps = condong_caps(b, fl, np.tan(np.radians(CAPS)) - geser, tebal)       # caps ikut condong ke kanan seperti rujukan
    m = lukis(b, fl, naik, geser, lebar)
    s = condong_strok((m * 255).astype(np.uint8))
    out = np.stack([(LATAR[i] + (DAKWAT[i] - LATAR[i]) * m).astype(np.uint8) for i in range(3)], -1)
    Image.fromarray(out).save(keluar, quality=95, dpi=(300, 300))
    yy, xx = np.nonzero(m > .5)
    print(keluar.split('/')[-1], 'condong %.1f geser %.3f huruf caps %d' % (s, geser, ncaps), 'jidar kiri %.3f kanan %.3f atas %.3f bawah %.3f' %
          (xx.min() / W, 1 - xx.max() / W, yy.min() / H, 1 - yy.max() / H))
