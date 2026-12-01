"""Ukur garis setiap KATA (pembantu SK09 v1.6, 30 Nov 2026). Dipakai oleh SK09_decode.ukur_kata dan uji_garis.py.

Sebab: SK09 dahulu hanya ada SATU sudut untuk seluruh blok. Pada IMG_5775 (ditemui pengguna) kata 'SUCCESS' melengkung
dan mengecil ke kanan, 'END' lurus tetapi diricih: satu sudut blok tidak boleh menerangkan kedua-duanya.

Ukuran dibuat pada topeng kata dalam bingkai GAMBAR ASAL (tidak diputar), supaya sudut dibaca terus:
  titik dasar = piksel paling bawah setiap huruf, titik atas = piksel paling atas setiap huruf (kedudukan x sebenar titik itu,
  bukan tengah huruf, supaya huruf yang diricih tidak menggeser ukuran). Kemudian garis lurus dan lengkung (kuadratik)
  dipadankan pada titik-titik itu.
Dua cara:
  "huruf"  = huruf terasing (3 bentuk atau lebih): satu titik bagi setiap huruf. Keyakinan tinggi / sederhana.
  "sampul" = kata dalam label pejal: tepi label dihiris menegak, satu titik bagi setiap hirisan.
  "unjuran" = kata bersambung (skrip): tiada huruf untuk dikira, jadi dicari sudut dan lengkung yang menjadikan unjuran
             baris paling tajam selepas kata diluruskan. Keyakinan rendah (ekor huruf dan huruf tinggi mengganggu).
Arah strok (ricih lawan putar) = ricih mendatar yang menjadikan unjuran LAJUR paling tajam (condong_unjur). Ukuran lama
(arah kecerunan tepi) tertarik ke 0 darjah pada putaran kecil: ujian jawapan diketahui, putar 7 darjah terbaca 2.5-4.5.
Gambar kecil: topeng LEMBUT (0..1) dibesarkan dahulu supaya tepi tidak bertangga (sedia()).
Semua sudut: positif = naik ke kanan. Lengkung: positif = tengah lebih TINGGI daripada hujung (melengkung ke atas),
dalam peratus tinggi huruf. Tirus: positif = huruf membesar ke kanan, dalam peratus tinggi huruf.
v1.7 (1 Dis 2026): cara "bulatan" bagi teks lencana (pusat huruf dipadankan pada bulatan; huruf diputar ikut
lengkung = putar). Had: perlu sekurang-kurangnya 3 titik; dengan 3 titik lengkung tidak boleh dibezakan daripada hingar (keyakinan sederhana).
"""
import cv2
import numpy as np

AMBANG_LENGKUNG = 4.0     # % tinggi huruf: sagitta di bawah nilai ini dikira lurus
AMBANG_TIRUS = 12.0       # % tinggi huruf: beza tinggi kiri-kanan di bawah nilai ini dikira sama
AMBANG_LANTUN = 0.35      # bahagian titik yang tidak mengikut garis terpilih: melebihi ini = garis dasar tidak sekata


def sedia(lembut, sasaran=110, had=6):
    """Topeng lembut (0..1) satu kata -> topeng 0/1 yang dibesarkan supaya tinggi kata kira-kira `sasaran` piksel.
    Pulang (topeng, faktor). Tepi yang dibesarkan daripada nilai lembut tidak bertangga seperti topeng 0/1."""
    lembut = np.asarray(lembut, np.float32)
    ys, xs = np.nonzero(lembut > 0.5)
    if len(ys) == 0:
        return (lembut > 0.5).astype(np.uint8), 1
    f = int(np.clip(np.ceil(sasaran / max(1.0, ys.max() - ys.min() + 1)), 1, had))
    if f == 1:
        return (lembut > 0.5).astype(np.uint8), 1
    besar = cv2.resize(lembut, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    return (besar > 0.5).astype(np.uint8), f


def _kecil_ke(c, tinggi=120):
    """Kata dipotong rapat dan diubah saiz supaya tingginya `tinggi` piksel (nilai 0..1, tepi lembut)."""
    ys, xs = np.nonzero(c)
    c = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
    s = tinggi / c.shape[0]
    m = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    return cv2.GaussianBlur(m, (0, 0), 1.0), s


def condong_unjur(c):
    """Arah strok tegak satu kata (darjah, positif = rebah ke kanan): ricih mendatar yang menjadikan unjuran lajur
    paling tajam. Tidak tertarik ke 0 seperti ukuran arah kecerunan tepi."""
    c = (np.asarray(c) > 0).astype(np.uint8)
    if c.sum() < 30:
        return None
    m, _ = _kecil_ke(c)
    h = m.shape[0]
    m = cv2.copyMakeBorder(m, 0, 0, h, h, cv2.BORDER_CONSTANT, value=0)

    def skor(a):
        k = np.tan(np.radians(a))
        M = np.float32([[1, k, -k * h / 2], [0, 1, 0]])
        return float((cv2.warpAffine(m, M, (m.shape[1], h), flags=cv2.INTER_LINEAR).sum(axis=0) ** 2).sum())

    a0 = max(np.arange(-40, 40.01, 2.0), key=skor)
    a1 = max(np.arange(a0 - 2, a0 + 2.01, 0.5), key=skor)
    return round(float(a1), 1)


def unjur(c):
    """Sudut dan lengkung garis kata TANPA mengasingkan huruf: cari (sudut, sagitta) yang menjadikan unjuran baris
    paling tajam selepas kata diluruskan. Pulang dict(sudut, lengkung_pct, tinggi_px) atau None."""
    c = (np.asarray(c) > 0).astype(np.uint8)
    if c.sum() < 30:
        return None
    m, s = _kecil_ke(c, 96)
    h, w = m.shape
    pad = int(0.6 * h)
    m = cv2.copyMakeBorder(m, pad, pad, 0, 0, cv2.BORDER_CONSTANT, value=0)
    H = m.shape[0]
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(H, dtype=np.float32))
    xc = (w - 1) / 2.0
    u2 = 1 - ((xx - xc) / max(1.0, w / 2.0)) ** 2

    ys0, xs0 = np.nonzero(c)
    y_off, x_off = float(ys0.min()), float(xs0.min())

    def lurus(sudut, sag):                     # sag = sagitta dalam piksel (positif = tengah lebih tinggi)
        naik = np.tan(np.radians(sudut)) * (xx - xc) + sag * u2
        return cv2.remap(m, xx, (yy - naik).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)

    def skor(p):
        r = lurus(*p).sum(axis=1)
        return float((np.diff(r) ** 2).sum())  # tepi atas dan dasar jalur huruf paling curam bila lurus

    had_s = float(np.degrees(np.arctan(0.9 * h / w))) if w > h else 25.0
    grid_s = np.arange(-min(25.0, had_s), min(25.0, had_s) + 0.01, 1.0)
    grid_l = np.arange(-0.3 * h, 0.3 * h + 0.01, 0.03 * h)
    p0 = max(((a, b) for a in grid_s for b in grid_l), key=skor)
    p1 = max(((a, b) for a in np.arange(p0[0] - 1, p0[0] + 1.01, 0.25)
              for b in np.arange(p0[1] - 0.03 * h, p0[1] + 0.031 * h, 0.01 * h)), key=skor)
    r = lurus(*p1).sum(axis=1)
    k = np.cumsum(r) / max(1e-6, r.sum())
    tinggi = float(np.searchsorted(k, 0.93) - np.searchsorted(k, 0.07) + 1)
    yb = float(np.searchsorted(k, 0.93))
    xl = np.linspace(0, w - 1, 24)
    naik = np.tan(np.radians(p1[0])) * (xl - xc) + p1[1] * (1 - ((xl - xc) / max(1.0, w / 2.0)) ** 2)
    garis = [(float(x / s + x_off), float((yb - n_ - pad) / s + y_off)) for x, n_ in zip(xl, naik)]
    return dict(sudut=round(float(p1[0]), 1), lengkung_pct=round(float(p1[1] / tinggi * 100), 1),
                tinggi_px=round(tinggi / s, 1), garis=garis)


def _titik(c):
    """(x, y) piksel paling bawah dan paling atas satu bentuk (purata x pada 2 baris hujung)."""
    ys, xs = np.nonzero(c)
    yb, yt = ys.max(), ys.min()
    return (float(xs[ys >= yb - 1].mean()), float(yb)), (float(xs[ys <= yt + 1].mean()), float(yt))


def _rugi(p, x, y, tol):
    return float(np.minimum(((np.polyval(p, x) - y) / tol) ** 2, 1.0).sum())


def _terbaik(x, y, darjah, tol, had_sag):
    """Model (garis lurus atau lengkung) dengan kerugian terpangkas paling kecil: setiap pasangan / tiga titik dicuba.
    Kerugian satu titik = min((sisa / tol)^2, 1), jadi ekor huruf (g, y) dan huruf tinggi (h, k) tidak menarik garis."""
    from itertools import combinations
    n, lebar = len(x), max(1.0, np.ptp(x))
    terbaik = None
    for idx in combinations(range(n), darjah + 1):
        xi = x[list(idx)]
        if np.min(np.diff(np.sort(xi))) < (0.04 if darjah == 2 else 0.15) * lebar:
            continue
        p = np.polyfit(xi, y[list(idx)], darjah)
        if darjah == 2 and abs(p[0]) * (lebar / 2) ** 2 > had_sag:
            continue
        k = (_rugi(p, x, y, tol), abs(p[0]) if darjah == 2 else 0.0)
        if terbaik is None or k < terbaik[0]:
            terbaik = (k, p)
    if terbaik is None:
        return None
    p = terbaik[1]
    # padanan akhir pada SEMUA titik kecuali yang jauh (> 4 tol, kira-kira 12% tinggi huruf: ekor huruf, huruf tinggi).
    # Huruf yang sedikit lari daripada garis kekal dikira: ia huruf sebenar, bukan hingar.
    ok = np.abs(np.polyval(p, x) - y) <= 4 * tol
    if ok.sum() > darjah + 1:
        p = np.polyfit(x[ok], y[ok], darjah)
    return p, ok, _rugi(p, x, y, tol)


def _garis(x, y, tinggi, julat=None, sisi=1):
    """Sudut (darjah, naik ke kanan positif), lengkung (% tinggi, atas positif) dan model yang dipilih.
    Lengkung hanya dipilih bila ia mengurangkan kerugian sekurang-kurangnya separuh berbanding garis lurus."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    if n < 3 or np.ptp(x) < 1:
        return None
    tol = max(1.5, 0.03 * tinggi)
    ml = _terbaik(x, y, 1, tol, None)
    mq = _terbaik(x, y, 2, tol, 0.8 * tinggi)
    if ml is None:
        return None
    lengkung = False
    if mq is not None:
        rl = np.minimum(((np.polyval(ml[0], x) - y) / tol) ** 2, 1.0)
        rq = np.minimum(((np.polyval(mq[0], x) - y) / tol) ** 2, 1.0)
        sama = float(((rl >= 1) & (rq >= 1)).sum())           # titik terpencil bagi kedua-dua model (ekor huruf dll.)
        lengkung = (ml[2] - mq[2]) >= max(0.75, 0.12 * n) and (mq[2] - sama) <= 0.5 * (ml[2] - sama)
    p, ok, rugi = mq if lengkung else ml
    # titik terpencil yang JAUH di sebelah ekor huruf (dasar: ke bawah; atas: ke atas) = ekor / huruf tinggi, bukan
    # garis tidak sekata; yang lain dikira berselerak
    sisa = (np.polyval(p, x) - y) * -sisi                      # positif = ke arah ekor (dasar: y lebih besar)
    ekor = sisa > 0.15 * tinggi
    rugi = float(np.minimum((sisa[~ekor] / tol) ** 2, 1.0).sum()) if (~ekor).any() else 0.0
    p2 = np.array(p if lengkung else [0.0, *p], float)
    if not lengkung and mq is not None:
        pq = np.polyfit(x[ok], y[ok], 2) if ok.sum() >= 3 else p2     # lengkung kecil yang masih ada, untuk dilapor
    else:
        pq = p2
    p1 = np.polyfit(x[ok], y[ok], 1) if ok.sum() >= 2 else np.array(p2[1:])
    # sagitta dikira pada LEBAR PENUH kata (julat), bukan hanya antara titik hujung
    xa, xb = julat if julat else (x[ok].min(), x[ok].max())
    xm = (xa + xb) / 2
    sag = (np.polyval(pq, xa) + np.polyval(pq, xb)) / 2 - np.polyval(pq, xm)
    return dict(sudut=round(-float(np.degrees(np.arctan(p1[0]))), 1), lengkung_pct=round(float(sag / tinggi * 100), 1),
                model="lengkung" if lengkung else "lurus", tidak_sekata=round(rugi / max(1, int((~ekor).sum())), 2),
                sisa_lurus_pct=round(float(np.sqrt(np.mean((np.polyval(ml[0], x[ml[1]]) - y[ml[1]]) ** 2))) / tinggi * 100, 1),
                sisa_lengkung_pct=round(float(np.sqrt(np.mean((np.polyval(p2, x[ok]) - y[ok]) ** 2))) / tinggi * 100, 1),
                n=int(ok.sum()), dibuang=int(n - ok.sum()), p2=[float(v) for v in p2], julat_x=[float(xa), float(xb)])


def _kelas(g, n):
    if g is None:
        return "tidak diukur"
    if g["model"] == "lengkung" and abs(g["lengkung_pct"]) >= AMBANG_LENGKUNG:
        return "melengkung ke atas" if g["lengkung_pct"] > 0 else "melengkung ke bawah"
    if g["tidak_sekata"] > AMBANG_LANTUN:
        return "tidak sekata"
    return "lurus"


def _bulatan(pts, tinggi, berat=None):
    """v1.7 (1 Dis 2026, IMG_5846 ditemui pengguna): teks yang mengikut BULATAN (lencana). Titik = pusat setiap huruf
    (pusat kekal pada bulatan sepusat walaupun huruf diputar ikut lengkung; titik paling bawah tidak). RANSAC tiga
    titik + padanan Kasa pada titik dalaman. Pulang dict(cx, cy, r, dalam, rms, span) atau None."""
    P = np.asarray(pts, float)
    n = len(P)
    if n < 6:
        return None
    tol = 0.28 * tinggi
    terbaik = None
    idx = range(n)
    import itertools
    for a, b, c in itertools.combinations(idx, 3):
        (x1, y1), (x2, y2), (x3, y3) = P[a], P[b], P[c]
        d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
        if abs(d) < 1e-6:
            continue
        s1, s2, s3 = x1 * x1 + y1 * y1, x2 * x2 + y2 * y2, x3 * x3 + y3 * y3
        cx = (s1 * (y2 - y3) + s2 * (y3 - y1) + s3 * (y1 - y2)) / d
        cy = (s1 * (x3 - x2) + s2 * (x1 - x3) + s3 * (x2 - x1)) / d
        r = np.hypot(x1 - cx, y1 - cy)
        if r > 25 * tinggi or r < 1.5 * tinggi:
            continue
        dalam = np.abs(np.hypot(P[:, 0] - cx, P[:, 1] - cy) - r) < tol
        sk = (int(dalam.sum()), -float(np.abs(np.hypot(P[dalam, 0] - cx, P[dalam, 1] - cy) - r).mean()))
        if terbaik is None or sk > terbaik[0]:
            terbaik = (sk, dalam)
    if terbaik is None:
        return None
    dalam = terbaik[1]
    Q = P[dalam]
    if len(Q) < max(6, 0.55 * n):
        return None
    A = np.c_[2 * Q[:, 0], 2 * Q[:, 1], np.ones(len(Q))]
    sol = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)[0]
    cx, cy = sol[0], sol[1]
    r = float(np.sqrt(sol[2] + cx * cx + cy * cy))
    rms = float(np.sqrt(np.mean((np.hypot(Q[:, 0] - cx, Q[:, 1] - cy) - r) ** 2)))
    sud = np.degrees(np.arctan2(Q[:, 1] - cy, Q[:, 0] - cx))
    sud = np.sort((sud - np.median(sud) + 180) % 360 - 180)
    span = float(sud[-1] - sud[0])
    if span < 60 or rms > 0.2 * tinggi:   # lengkung lembut (< 60 darjah): cara kuadratik lama lebih tepat
        return None
    return dict(cx=float(cx), cy=float(cy), r=r, dalam=dalam, rms=rms, span=span)


def ukur(c, bekas=False, faktor=1, n_huruf=None, skrip=False):
    """c = topeng satu kata (0/1) dalam bingkai gambar asal. bekas=True: kata dalam label pejal (ukur tepi label).
    faktor = pembesaran topeng (sedia()); keyakinan dinilai pada tinggi huruf dalam piksel gambar ASAL.
    n_huruf = bilangan huruf kata itu (daripada teks): jika bentuk yang ditemui jauh lebih sedikit, huruf bersambung dan
    cara "unjuran" dipakai. skrip=True (mata menanda kata itu skrip): terus cara "unjuran"."""
    c = (np.asarray(c) > 0).astype(np.uint8)
    if c.sum() < 30:
        return None
    n, lb, st, _ = cv2.connectedComponentsWithStats(c, 8)
    luas = st[1:, cv2.CC_STAT_AREA]
    tg = st[1:, cv2.CC_STAT_HEIGHT]
    h_ruj = float(np.percentile(tg[luas >= 0.05 * luas.max()], 75))
    huruf = [i + 1 for i in range(n - 1) if tg[i] >= 0.55 * h_ruj and luas[i] >= 0.08 * luas.max()]
    lebar = np.array([st[i, cv2.CC_STAT_WIDTH] for i in huruf], float)
    # huruf terasing: 3 bentuk atau lebih, tiada satu bentuk yang jauh lebih lebar daripada tingginya
    terasing = (not bekas) and (not skrip) and len(huruf) >= 3 and lebar.max() <= 2.2 * h_ruj \
        and (n_huruf is None or len(huruf) >= 0.75 * n_huruf)
    bawah, atas, tinggi_huruf = [], [], []
    if not bekas and n_huruf is not None and n_huruf <= 2:
        r = dict(cara="terlalu pendek", n_titik=len(huruf), garis_dasar="tidak diukur", keyakinan="tiada",
                 sebab="kata 1-2 huruf: garis dasar tidak boleh diukur")
        if len(huruf) == 2:                                    # dua huruf: sudut kasar daripada dua titik dasar
            (b0, _), (b1, _) = [_titik(lb == i) for i in sorted(huruf, key=lambda i: st[i, cv2.CC_STAT_LEFT])]
            if abs(b1[0] - b0[0]) > 2:
                r["sudut_kasar_darjah"] = round(-float(np.degrees(np.arctan((b1[1] - b0[1]) / (b1[0] - b0[0])))), 1)
        return r
    if not terasing and not bekas:
        u = unjur(c)
        if not u:
            return None
        L = u["lengkung_pct"]
        return dict(cara="unjuran", n_titik=0, tinggi_huruf_px=u["tinggi_px"], sudut_dasar_darjah=u["sudut"],
                    sudut_tengah_darjah=u["sudut"], lengkung_dasar_pct=L,
                    garis_dasar=("lurus" if abs(L) < AMBANG_LENGKUNG else
                                 "melengkung ke atas" if L > 0 else "melengkung ke bawah"),
                    keyakinan="rendah", sebab="kata bersambung: huruf tidak dapat diasingkan (cara unjuran)",
                    _garis_lukis=u["garis"])
    if (not bekas) and (not skrip) and len(huruf) >= 8:
        # v1.7: teks lencana (huruf mengikut bulatan, diputar ikut lengkung). Garis kuadratik dalam x gagal pada
        # lengkung curam (IMG_5846: 23 huruf, hanya 3 titik dipakai, arah dan lengkung terbalik).
        _, _, _, pus = cv2.connectedComponentsWithStats(c, 8)
        pts = [tuple(pus[i]) for i in huruf]
        bl = _bulatan(pts, h_ruj)
        if bl:
            Q = np.asarray(pts, float)[bl["dalam"]]
            atas_ = bl["cy"] > float(np.median(Q[:, 1]))          # pusat bulatan di BAWAH huruf = tengah lebih tinggi
            sag = bl["r"] * (1 - np.cos(np.radians(bl["span"] / 2)))
            L = round(float(sag / h_ruj * 100) * (1 if atas_ else -1), 1)
            o = Q[np.argsort(Q[:, 0])]
            sd = round(-float(np.degrees(np.arctan2(o[-1][1] - o[0][1], o[-1][0] - o[0][0]))), 1)
            sa = np.array([np.sqrt(st[i, cv2.CC_STAT_AREA]) for i in np.array(huruf)[bl["dalam"]]], float)[np.argsort(Q[:, 0])]
            k3 = max(1, len(sa) // 3)
            tir = round(float((np.median(sa[-k3:]) - np.median(sa[:k3])) / max(1.0, np.median(sa)) * 100), 1)
            t0 = np.degrees(np.arctan2(o[0][1] - bl["cy"], o[0][0] - bl["cx"]))
            t1 = np.degrees(np.arctan2(o[-1][1] - bl["cy"], o[-1][0] - bl["cx"]))
            if atas_ and t1 < t0:
                t1 += 360
            if (not atas_) and t1 > t0:
                t1 -= 360
            lk = [(bl["cx"] + (bl["r"] + (0.5 if atas_ else -0.5) * h_ruj) * np.cos(np.radians(t)),
                   bl["cy"] + (bl["r"] + (0.5 if atas_ else -0.5) * h_ruj) * np.sin(np.radians(t))) for t in np.linspace(t0, t1, 32)]
            n_in = int(bl["dalam"].sum())
            ta = h_ruj / faktor
            ky = "tinggi" if (n_in >= 8 and ta >= 24) else "sederhana"
            return dict(cara="bulatan", n_titik=n_in, tinggi_huruf_px=round(h_ruj, 1), sudut_dasar_darjah=sd,
                        sudut_tengah_darjah=sd, lengkung_dasar_pct=L, lengkung_darjah=round(bl["span"], 1),
                        jejari_tinggi=round(bl["r"] / h_ruj, 2), sisa_bulatan_pct=round(bl["rms"] / h_ruj * 100, 1),
                        garis_dasar="melengkung ke atas" if atas_ else "melengkung ke bawah", ikut_bulatan=True,
                        tirus_pct=tir, saiz_huruf=("mengecil ke kanan" if tir <= -AMBANG_TIRUS else
                                                   "membesar ke kanan" if tir >= AMBANG_TIRUS else "sama"),
                        keyakinan=ky, sebab="" if ky == "tinggi" else "huruf kecil atau titik sedikit",
                        _titik_bawah=[tuple(map(float, q)) for q in Q], _garis_lukis=lk)
    if terasing:
        cara = "huruf"
        for i in sorted(huruf, key=lambda i: st[i, cv2.CC_STAT_LEFT]):
            b, a = _titik(lb == i)
            bawah.append(b); atas.append(a); tinggi_huruf.append((b[0] + a[0]) / 2)
        tinggi = float(np.median([b[1] - a[1] for b, a in zip(bawah, atas)]))
        tinggi_kasar = True                                   # dibetulkan selepas padanan (huruf kecil: tinggi x)
    else:
        cara = "sampul"
        ys, xs = np.nonzero(c)
        x0, x1 = xs.min(), xs.max() + 1
        tinggi_blok = float(ys.max() - ys.min() + 1)
        kol = np.nonzero(c.any(axis=0))[0]
        yb_kol = np.array([np.nonzero(c[:, x])[0].max() for x in kol], float)
        yt_kol = np.array([np.nonzero(c[:, x])[0].min() for x in kol], float)
        # tinggi huruf anggaran: untuk label = tinggi label; untuk skrip = median tinggi lajur
        tinggi = float(np.median(yb_kol - yt_kol)) if bekas else float(np.median(yb_kol - yt_kol))
        tinggi = max(tinggi, 0.25 * tinggi_blok)
        lebar_hiris = max(3.0, (0.35 if bekas else 0.5) * tinggi)
        k = int(max(4, min(24, round((x1 - x0) / lebar_hiris))))
        tepi = np.linspace(x0, x1, k + 1)
        buang = 1 if (bekas and k >= 6) else 0                  # hujung label: bucu dan takuk
        for a_, b_ in list(zip(tepi[:-1], tepi[1:]))[buang:k - buang]:
            sel = (kol >= a_) & (kol < b_)
            if sel.sum() < 2:
                continue
            j = np.argmax(yb_kol[sel]); bawah.append((float(kol[sel][j]), float(yb_kol[sel][j])))
            j = np.argmin(yt_kol[sel]); atas.append((float(kol[sel][j]), float(yt_kol[sel][j])))
    if len(bawah) < 3:
        return dict(cara=cara, n_titik=len(bawah), garis_dasar="tidak diukur", keyakinan="tiada",
                    sebab="kurang daripada 3 titik")
    xs_ = np.nonzero(c.any(axis=0))[0]
    julat = (float(xs_.min()), float(xs_.max()))
    gb = _garis([p[0] for p in bawah], [p[1] for p in bawah], tinggi, julat)
    if gb is None:
        return dict(cara=cara, n_titik=len(bawah), garis_dasar="tidak diukur", keyakinan="tiada", sebab="titik terlalu rapat")
    ga = _garis([p[0] for p in atas], [p[1] for p in atas], tinggi, julat, -1) \
        if (cara == "huruf" or bekas) else None
    if cara == "huruf" and ga:
        # tinggi huruf sebenar = jarak antara dua lengkung di tengah kata (huruf kecil: tinggi x, bukan tinggi 'h' / 'g')
        xm = (julat[0] + julat[1]) / 2
        t2 = float(np.polyval(gb["p2"], xm) - np.polyval(ga["p2"], xm))
        if t2 > 4 and abs(t2 - tinggi) > 0.08 * tinggi:
            tinggi = t2
            gb = _garis([p[0] for p in bawah], [p[1] for p in bawah], tinggi, julat) or gb
            ga = _garis([p[0] for p in atas], [p[1] for p in atas], tinggi, julat, -1) or ga
    r = dict(cara=cara, n_titik=len(bawah), tinggi_huruf_px=round(tinggi, 1),
             sudut_dasar_darjah=gb["sudut"], lengkung_dasar_pct=gb["lengkung_pct"],
             sisa_lurus_pct=gb["sisa_lurus_pct"], sisa_lengkung_pct=gb["sisa_lengkung_pct"],
             garis_dasar=_kelas(gb, gb["n"]), _dasar=gb)
    if ga:
        r.update(sudut_atas_darjah=ga["sudut"], lengkung_atas_pct=ga["lengkung_pct"], garis_atas=_kelas(ga, ga["n"]),
                 sudut_tengah_darjah=round((gb["sudut"] + ga["sudut"]) / 2, 1), _atas=ga)
    else:
        r["sudut_tengah_darjah"] = gb["sudut"]
    if cara == "huruf":
        # tirus: tinggi huruf lawan kedudukan x (garis lurus), beza hujung kanan - hujung kiri, % tinggi median
        # tinggi huruf pada x yang SAMA = lengkung dasar tolak lengkung atas (titik atas dan dasar satu huruf berada
        # pada x berlainan bila huruf diricih, jadi beza terus memberi tirus palsu)
        hk = lambda x: float(np.polyval(gb["p2"], x) - np.polyval(ga["p2"], x))
        r["tirus_pct"] = round((hk(julat[1]) - hk(julat[0])) / tinggi * 100, 1)
        r["saiz_huruf"] = ("mengecil ke kanan" if r["tirus_pct"] <= -AMBANG_TIRUS else
                           "membesar ke kanan" if r["tirus_pct"] >= AMBANG_TIRUS else "sama")
    elif bekas and ga:
        # label: tirus daripada beza sudut tepi atas dan bawah
        dx = gb["julat_x"][1] - gb["julat_x"][0]
        r["tirus_pct"] = round(float((np.tan(np.radians(gb["sudut"])) - np.tan(np.radians(ga["sudut"]))) * dx / tinggi * -100), 1)
        r["saiz_huruf"] = ("mengecil ke kanan" if r["tirus_pct"] <= -AMBANG_TIRUS else
                           "membesar ke kanan" if r["tirus_pct"] >= AMBANG_TIRUS else "sama")
    # keyakinan (tinggi huruf dalam piksel gambar asal; ujian jawapan diketahui lulus pada huruf kira-kira 27 px)
    ta = tinggi / faktor
    if ta < 12:
        ky, sb = "rendah", "huruf kecil (%.0f px): ukuran kasar" % ta
    elif gb["n"] <= 3:
        ky, sb = "sederhana", "3 titik sahaja: lengkung tidak boleh dibezakan daripada hingar"
    elif r["garis_dasar"] == "tidak sekata":
        ky, sb = "sederhana", "titik huruf berselerak (%d%% tidak mengikut garis)" % round(gb["tidak_sekata"] * 100)
    elif abs(abs(gb["lengkung_pct"]) - AMBANG_LENGKUNG) < 1.5:
        ky, sb = "sederhana", "lengkung hampir dengan ambang %.0f%%" % AMBANG_LENGKUNG
    elif ta < 24:
        ky, sb = "sederhana", "huruf kecil (%.0f px)" % ta
    else:
        ky, sb = "tinggi", ""
    r.update(keyakinan=ky, sebab=sb, _titik_bawah=bawah, _titik_atas=atas)
    return r


def jenis_condong(sudut, condong_asal):
    """Ricih (skew) lawan putar (tilt) bagi SATU kata. sudut = sudut garis dasar (naik ke kanan positif);
    condong_asal = arah strok tegak dalam bingkai asal (rebah ke kanan positif).
    Ricih: strok kekal tegak (0). Putar: strok rebah ke kiri sebanyak sudut itu (-sudut). Hipotesis yang lebih hampir menang."""
    if sudut is None or abs(sudut) < 3:
        return "tiada"
    if condong_asal is None:
        return "tidak pasti"
    d_ricih, d_putar = abs(condong_asal), abs(condong_asal + sudut)
    if min(d_ricih, d_putar) > 4:
        return "tidak pasti (huruf condong)"
    if abs(d_ricih - d_putar) < 1.5:
        return "tidak pasti"
    return "ricih (skew)" if d_ricih < d_putar else "putar (tilt)"
