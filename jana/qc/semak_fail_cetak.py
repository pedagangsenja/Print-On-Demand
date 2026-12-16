#!/usr/bin/env python3
"""QC fail cetak (Piawai QC, section Cetakan, pra-cetak C6-C12). Thread Jabatan 10 QC, 9 Dis 2026.

Semak SETIAP fail sebelum dihantar ke Printify:
  C6  dimensi piksel = placeholder Printify bagi saiz + pembekal (jadual qc/printify-placeholder.json, API rasmi)
  C7  DPI metadata = 300 (PNG simpan piksel/meter: 299.9994 dikira 300)
  C8  DPI berkesan pada saiz cetak >= 300 (fail tidak dibesarkan)
  C9  warna: RGB 8-bit + profil ICC sRGB terbenam (bukan L/CMYK, bukan tanpa profil)
  C10 fail: JPG/PNG, < 100 MB, JPG kualiti >= 90
  C11 ketajaman tepi huruf pada 100% (lebar tepi median, piksel)
  C12 tepi luar 3% bersih (bleed Printify boleh potong ~9 px setiap sisi)
  Z   helaian zum 100% (4 petak 400 px) untuk mata: wajib bila C11 ragu/gagal, sampel 5%, resipi baharu

Guna:
  python3 semak_fail_cetak.py --fail POSTER.png --saiz 18x24 --bp 282/450 [--zum DIR] [--log LOG.json] [--id ID]
  python3 semak_fail_cetak.py --fail POSTER.png --semua-saiz --bp 282/450      (saiz mana fail ini layak)
  python3 semak_fail_cetak.py --manifest M.json --zum DIR --log LOG.json        (M = [{id,fail,saiz,bp}])
Keluar kod 1 jika ada GAGAL.
"""
import argparse, json, os, sys, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageCms
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
SINI = os.path.dirname(os.path.abspath(__file__))
JADUAL = os.path.join(SINI, 'printify-placeholder.json')
SAIZ5 = ['8x10', '11x14', '16x20', '18x24', '24x36']
# had C11 (ditentukur 9 Dis: fail asli vs fail sama dikecil+dibesar semula; lihat qc-piawai)
TAJAM_LULUS, TAJAM_RAGU = 1.5, 2.0  # asli 1.00-1.12; dibesar 1.5x 1.77-1.96; 2x 2.36


def jadual():
    return json.load(open(JADUAL))['bp']


def dpi_meta(im):
    d = im.info.get('dpi')
    return (round(float(d[0]), 4), round(float(d[1]), 4)) if d else None


def icc_nama(im):
    p = im.info.get('icc_profile')
    if not p:
        return None
    try:
        import io
        return ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(p))).strip()
    except Exception:
        return 'tidak terbaca'


def jpg_kualiti(im):
    q = getattr(im, 'quantization', None)
    if not q:
        return None
    t = q[0]
    sk = (sum(t) / len(t)) / 57.625 * 100  # skala libjpeg berbanding jadual luma asas (purata 57.625)
    return int(round(min(100, (200 - sk) / 2 if sk <= 100 else 5000 / sk)))


def ketajaman(g):
    """g = uint8 kelabu. Pulang (median lebar tepi px, p90, bil tepi, peta skor petak)."""
    H, W = g.shape
    lebar = []
    petak = {}
    T = 400
    for y0 in range(0, H, 1200):
        y1 = min(H, y0 + 1206)
        s = g[y0:y1].astype(np.float32)
        dx = np.abs(np.diff(s, axis=1, append=s[:, -1:]))
        dy = np.abs(np.diff(s, axis=0, append=s[-1:, :]))
        gr = np.maximum(dx, dy)
        kon = ndimage.maximum_filter(s, 9) - ndimage.minimum_filter(s, 9)
        puncak = (gr == ndimage.maximum_filter(gr, 9)) & (kon >= 60) & (gr >= 12)
        puncak[min(1200, y1 - y0):] = False
        ys, xs = np.nonzero(puncak)
        if len(ys):
            w = kon[ys, xs] / gr[ys, xs]
            if len(w) > 200000:
                w = w[np.random.default_rng(0).choice(len(w), 200000, replace=False)]
            lebar.append(w)
            ty = (ys + y0) // T
            tx = xs // T
            for (a, b), n in zip(*np.unique(np.stack([ty, tx], 1), axis=0, return_counts=True)):
                petak[(int(a), int(b))] = petak.get((int(a), int(b)), 0) + int(n)
    if not lebar:
        return None, None, 0, petak
    w = np.concatenate(lebar)
    return float(np.median(w)), float(np.percentile(w, 90)), int(len(w)), petak


def tepi_bersih(g):
    H, W = g.shape
    b = max(1, int(round(min(H, W) * 0.03)))
    jalur = np.concatenate([g[:b].ravel(), g[-b:].ravel(), g[:, :b].ravel(), g[:, -b:].ravel()])
    latar = int(np.median(jalur))
    beza = float(np.mean(np.abs(jalur.astype(np.int16) - latar) > 40))
    return beza, latar


def helaian_zum(im, petak, laluan, label):
    T = 400
    pilih = []
    for (a, b), n in sorted(petak.items(), key=lambda kv: -kv[1]):
        if all(abs(a - p) + abs(b - q) >= 3 for p, q in pilih):
            pilih.append((a, b))
        if len(pilih) == 4:
            break
    sh = Image.new('RGB', (2 * T + 6, 2 * T + 30), 'white')
    for i, (a, b) in enumerate(pilih):
        c = im.crop((b * T, a * T, b * T + T, a * T + T)).convert('RGB')
        sh.paste(c, ((i % 2) * (T + 6), 30 + (i // 2) * (T + 6)))
    ImageDraw.Draw(sh).text((4, 8), (label + ' | 100% | petak ' + ' '.join(f'{b*T},{a*T}' for a, b in pilih))[:120], fill='black')
    sh.save(laluan, quality=90)
    return laluan


_CACHE = {}
_ZUM = {}


def semak(item, J, zum=None):
    f = item['fail']
    hasil = {'id': item.get('id', os.path.basename(f)), 'fail': f, 'saiz': item.get('saiz'), 'bp': item.get('bp'),
             'semakan': {}, 'tarikh': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%dT%H:%M+08:00')}
    S = hasil['semakan']
    im = Image.open(f)
    W, H = im.size
    mb = os.path.getsize(f) / 1e6
    fmt = im.format
    # C10 fail
    q = jpg_kualiti(im) if fmt == 'JPEG' else None
    c10 = fmt in ('JPEG', 'PNG') and mb < 100 and (q is None or q >= 90)
    S['C10'] = ['Lulus' if c10 else 'Gagal', f'{fmt}, {mb:.1f} MB' + (f', kualiti ~{q}' if q else '')]
    # C7 DPI meta
    d = dpi_meta(im)
    S['C7'] = ['Lulus' if d and round(d[0]) == 300 and round(d[1]) == 300 else 'Gagal', f'dpi={d}']
    # C9 warna
    icc = icc_nama(im)
    mod_ok = im.mode in ('RGB', 'RGBA')
    S['C9'] = ['Lulus' if mod_ok and icc and 'srgb' in icc.lower() else 'Gagal', f'mod={im.mode}, icc={icc}']
    # C6 + C8 dimensi
    saiz, bp = item.get('saiz'), item.get('bp')
    if saiz and bp:
        pw, ph = J[bp][saiz]
        iw, ih = map(int, saiz.split('x'))
        nisbah_f, nisbah_p = W / H, pw / ph
        beza_n = abs(nisbah_f / nisbah_p - 1)
        skala = max(pw / W, ph / H)
        if (W, H) == (pw, ph):
            S['C6'] = ['Lulus', f'{W}x{H} = placeholder {pw}x{ph}']
        elif beza_n <= 0.005 and 0.995 <= skala <= 1.005:
            S['C6'] = ['Lulus', f'{W}x{H} lawan {pw}x{ph}: skala {skala:.4f} (bleed pembekal; jidar selamat V4 tampung)']
        elif beza_n > 0.01:
            S['C6'] = ['Gagal', f'{W}x{H} nisbah {nisbah_f:.4f} lawan {saiz} {nisbah_p:.4f}: susun atur salah nisbah (V5)']
        else:
            S['C6'] = ['Gagal', f'{W}x{H} lawan placeholder {pw}x{ph}']
        dpi_e = min(W / iw, H / ih)
        S['C8'] = ['Lulus' if dpi_e >= 299.5 else 'Gagal', f'DPI berkesan {dpi_e:.0f} pada {saiz}']
    # C11 + C12 (kelabu 100%)
    if f not in _CACHE:
        g = np.asarray(im.convert('L'))
        _CACHE[f] = (ketajaman(g), tepi_bersih(g))
    (med, p90, n, petak), (beza, latar) = _CACHE[f]
    if med is None:
        S['C11'] = ['Rujuk Azim', 'tiada tepi teks dikesan']
    else:
        k = 'Lulus' if med <= TAJAM_LULUS else ('Rujuk mata' if med <= TAJAM_RAGU else 'Gagal')
        S['C11'] = [k, f'lebar tepi median {med:.2f} px, p90 {p90:.2f}, {n} tepi']
    S['C12'] = ['Lulus' if beza < 0.0005 else 'Rujuk mata', f'tepi 3%: {beza*100:.3f}% piksel berbeza daripada latar {latar}']
    if zum and f not in _ZUM:
        os.makedirs(zum, exist_ok=True)
        _ZUM[f] = [helaian_zum(im, petak, os.path.join(zum, f"zum_{os.path.splitext(os.path.basename(f))[0]}.jpg"), f"{os.path.basename(f)} {W}x{H}")]
    if zum:
        hasil['zum'] = _ZUM[f][0]
    ks = [v[0] for v in S.values()]
    hasil['keputusan'] = 'GAGAL' if 'Gagal' in ks else ('RUJUK' if any(k.startswith('Rujuk') for k in ks) else 'LULUS')
    hasil['mata_1'] = hasil['mata_2'] = None
    return hasil


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--fail'); a.add_argument('--id'); a.add_argument('--saiz'); a.add_argument('--bp', default='282/450')
    a.add_argument('--semua-saiz', action='store_true'); a.add_argument('--manifest'); a.add_argument('--zum'); a.add_argument('--log')
    o = a.parse_args()
    J = jadual()
    if o.manifest:
        item = json.load(open(o.manifest))
    elif o.semua_saiz:
        item = [{'id': f"{o.id or os.path.splitext(os.path.basename(o.fail))[0]}-{s}", 'fail': o.fail, 'saiz': s, 'bp': o.bp} for s in SAIZ5]
    else:
        item = [{'id': o.id or os.path.splitext(os.path.basename(o.fail))[0], 'fail': o.fail, 'saiz': o.saiz, 'bp': o.bp}]
    out = [semak(x, J, o.zum) for x in item]
    for h in out:
        print(h['id'], h['keputusan'], '|', '; '.join(f"{k} {v[0]}: {v[1]}" for k, v in sorted(h['semakan'].items())))
    if o.log:
        os.makedirs(os.path.dirname(os.path.abspath(o.log)), exist_ok=True)
        json.dump(out, open(o.log, 'w'), indent=1, ensure_ascii=False)
    sys.exit(1 if any(h['keputusan'] == 'GAGAL' for h in out) else 0)


if __name__ == '__main__':
    main()
