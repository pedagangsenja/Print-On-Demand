#!/usr/bin/env python3
"""Jana pukal satu seed: ayat -> design -> 5 fail cetak + pakej digital + imej saiz + design rata + 6 mockup + listing.

Guna:
  python3 jana/jana.py --seed jana/seed/SD040 --ayat jana/seed/SD040/ayat.json --aset ASET --keluar OUT [--mula 1 --akhir 100]

ASET = folder aset yang dinyahsulit (font/ + templat/); TIDAK ada dalam repo (repo awam; lesen font + bundle mockup).
Nombor design = kedudukan ayat dalam fail (1 = SD040-001). Keluaran:
  OUT/<SEED>/<ID>/cetak/   5 fail cetak (placeholder Printify bp 282/450: inci x 300 + 9 px bleed), JPG q95, sRGB, 300 DPI
  OUT/<SEED>/<ID>/digital/ <ID>-digital.zip (24x36, 18x24, 16x20, 11x14, A1; tanpa bleed)
  OUT/<SEED>/<ID>/web/     <ID>-flat.webp (2000x3000, zum), <ID>_saiz-semua.jpg (+ .log.json sha256), 6 mockup
  OUT/<SEED>/<ID>/produk.json  listing (tajuk, huraian, tag, alt, SKU, harga)
  OUT/<SEED>/_laporan/     laporan-<mula>-<akhir>.json, produk-<mula>-<akhir>.csv, helaian-*.jpg (untuk QC sampel Claude)
"""
import argparse, csv, io, json, os, subprocess, sys, time, zipfile
from multiprocessing import Pool
from PIL import Image, ImageCms, ImageDraw

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SINI)
sys.path.insert(0, os.path.join(SINI, 'qc'))
from enjin.zt import Enjin, semak_ayat  # noqa: E402
from mockup import Templat  # noqa: E402
import listing  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
# (nama, w in, h in, kod fail) - SATU sumber, sama dengan qc/imej_saiz_flat.py
CETAK = [('8x10', 8, 10, '4x5_8x10'), ('11x14', 11, 14, '11x14'), ('16x20', 16, 20, '4x5_16x20'),
         ('18x24', 18, 24, '3x4'), ('24x36', 24, 36, '2x3')]
DIGITAL = ['24x36', '18x24', '16x20', '11x14']   # + A1
A1 = (7016, 9933)

G = {}


def init(seed_dir, aset, keluar):
    r = json.load(open(os.path.join(seed_dir, 'resipi.json')))
    G.update(r=r, aset=aset, keluar=keluar, enjin=Enjin(os.path.join(aset, r['font'])))


def simpan_jpg(im, path, q):
    im.convert('RGB').save(path, format='JPEG', quality=q, dpi=(300, 300), icc_profile=SRGB, subsampling=0)


def satu(arg):
    no, spec = arg
    r = G['r']; E = G['enjin']
    did = '%s-%03d' % (r['seed'], no)
    t0 = time.time()
    rec = dict(id=did, no=no, ayat=spec)
    sebab = semak_ayat(spec, r['had'])
    if sebab:
        rec.update(status='DITOLAK', sebab=sebab)
        return rec
    base = os.path.join(G['keluar'], r['seed'], did)
    dc, dd, dw = (os.path.join(base, x) for x in ('cetak', 'digital', 'web'))
    for d in (dc, dd, dw):
        os.makedirs(d, exist_ok=True)
    b = r['cetak']['bleed_px']; q = r['cetak']['kualiti']
    ukur = {}
    renders = {}
    for nama, w, h, kod in CETAK:
        im, u = E.render(spec, w * 300, h * 300, rule=r['rule'], latar=r['latar'], dakwat=r['dakwat'])
        ukur[nama] = u
        renders[nama] = im
        pad = Image.new('L', (im.width + 2 * b, im.height + 2 * b), r['latar'])
        pad.paste(im, (b, b))
        simpan_jpg(pad, os.path.join(dc, f'{did}_{kod}_{pad.width}x{pad.height}.jpg'), q)
    im, ukur['A1'] = E.render(spec, *A1, rule=r['rule'], latar=r['latar'], dakwat=r['dakwat'])
    renders['A1'] = im
    # pakej digital: zip (JPG sudah mampat -> simpan tanpa mampat)
    zp = os.path.join(dd, f'{did}-digital.zip')
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_STORED) as z:
        for nama in DIGITAL + ['A1']:
            bio = io.BytesIO()
            simpan_jpg(renders[nama], bio, q)
            label = f'{nama}in' if nama != 'A1' else 'A1-594x841mm'
            z.writestr(f'{did}_{label}_{renders[nama].width}x{renders[nama].height}.jpg', bio.getvalue())
        z.writestr('README.txt', listing.readme_digital(did))
    renders.clear()
    # design rata 2:3 untuk zum + poster mockup
    pw, ph = r['mockup']['poster_px']
    flat, ukur['mockup'] = E.render(spec, pw, ph, rule=r['rule'], latar=r['latar'], dakwat=r['dakwat'])
    flat.convert('RGB').save(os.path.join(dw, f'{did}-flat.webp'), quality=82)
    flat.save(os.path.join(dw, f'_{did}-poster.png'))  # sementara, untuk mockup; dipadam selepas mockup
    # imej saiz (skrip WAJIB 11 Dis, sha256 fail cetak dalam log)
    env = dict(os.environ, FONT_INTER=os.path.join(G['aset'], r['font_label']))
    p = subprocess.run([sys.executable, os.path.join(SINI, 'qc', 'imej_saiz_flat.py'), dc, did,
                        os.path.join(dw, f'{did}_saiz-semua.jpg')], env=env, capture_output=True, text=True)
    rec['imej_saiz'] = 'LULUS' if p.returncode == 0 else 'GAGAL ' + p.stdout.strip()[-300:]
    # QC cetak C6-C12
    import semak_fail_cetak as S
    J = S.jadual()
    qc = {}
    for nama, w, h, kod in CETAK:
        f = [x for x in os.listdir(dc) if f'_{kod}_' in x][0]
        h_ = S.semak({'id': f, 'fail': os.path.join(dc, f), 'saiz': nama, 'bp': r['cetak']['bp']}, J)
        qc[nama] = h_['keputusan'] if h_['keputusan'] == 'LULUS' else {k: v for k, v in h_['semakan'].items() if v[0] != 'Lulus'}
    S._CACHE.clear()
    rec['qc_cetak'] = qc
    rec['ukur'] = ukur
    prod = listing.produk(did, spec, r)
    json.dump(prod, open(os.path.join(base, 'produk.json'), 'w'), indent=1, ensure_ascii=False)
    ok = rec['imej_saiz'] == 'LULUS' and all(v == 'LULUS' for v in qc.values())
    rec.update(status='LULUS' if ok else 'GAGAL', saat=round(time.time() - t0, 1))
    print(did, rec['status'], rec['saat'], 's', flush=True)
    return rec


def mockups(recs, r, aset, keluar):
    m = r['mockup']
    ok = [x for x in recs if x['status'] != 'DITOLAK']
    for i, t in enumerate(m['templat']):
        t0 = time.time()
        T = Templat(os.path.join(aset, t['fail']), t['Q'], tuple(m['poster_px']), W=m['W'], ss=m['ss'])
        for x in ok:
            dw = os.path.join(keluar, r['seed'], x['id'], 'web')
            src = os.path.join(dw, f"_{x['id']}-poster.png")
            T.tampal(Image.open(src), os.path.join(dw, f"{x['id']}_M{i+1}_{t['id']}.jpg"), m['kualiti'])
        print('mockup', t['id'], len(ok), round(time.time() - t0, 1), 's', flush=True)
        del T
    for x in ok:
        os.remove(os.path.join(keluar, r['seed'], x['id'], 'web', f"_{x['id']}-poster.png"))


def helaian(recs, r, keluar, nama):
    """Helaian kecil untuk QC sampel: setiap design = design rata + mockup M1, 20 design satu helaian."""
    ok = [x for x in recs if x['status'] != 'DITOLAK']
    out = []
    for k in range(0, len(ok), 20):
        grp = ok[k:k + 20]
        cw, ch = 380, 300
        c = Image.new('RGB', (cw * 5, ch * ((len(grp) + 4) // 5)), 'white')
        d = ImageDraw.Draw(c)
        for j, x in enumerate(grp):
            dw = os.path.join(keluar, r['seed'], x['id'], 'web')
            f = Image.open(os.path.join(dw, f"{x['id']}-flat.webp")).convert('RGB'); f.thumbnail((180, 270))
            mk = sorted(y for y in os.listdir(dw) if '_M1_' in y)
            X, Y = (j % 5) * cw, (j // 5) * ch
            c.paste(f, (X + 5, Y + 20))
            if mk:
                m = Image.open(os.path.join(dw, mk[0])); m.thumbnail((185, 270)); c.paste(m, (X + 190, Y + 20))
            d.text((X + 5, Y + 3), f"{x['id']} {x['status']}", fill='black')
        p = os.path.join(keluar, r['seed'], '_laporan', f'helaian-{nama}-{k//20+1:02d}.jpg')
        c.save(p, quality=80)
        out.append(p)
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--seed', required=True); a.add_argument('--ayat', required=True)
    a.add_argument('--aset', required=True); a.add_argument('--keluar', required=True)
    a.add_argument('--mula', type=int, default=1); a.add_argument('--akhir', type=int, default=10**6)
    a.add_argument('--proses', type=int, default=os.cpu_count())
    a.add_argument('--tanpa-mockup', action='store_true')
    a.add_argument('--tanpa-cetak', action='store_true', help='padam fail cetak selepas QC + imej saiz (boleh jana semula: enjin tetap)')
    a.add_argument('--tanpa-digital', action='store_true', help='padam zip digital selepas dijana')
    o = a.parse_args()
    r = json.load(open(os.path.join(o.seed, 'resipi.json')))
    ayat = json.load(open(o.ayat))
    kerja = [(i + 1, s) for i, s in enumerate(ayat) if o.mula <= i + 1 <= o.akhir]
    t0 = time.time()
    with Pool(o.proses, initializer=init, initargs=(o.seed, o.aset, o.keluar)) as P:
        recs = P.map(satu, kerja, chunksize=1)
    t1 = time.time()
    if not o.tanpa_mockup:
        mockups(recs, r, o.aset, o.keluar)
    t2 = time.time()
    import shutil
    for x in recs:
        for k, d in (('cetak', 'cetak'), ('digital', 'digital')):
            if getattr(o, 'tanpa_' + k) and x['status'] != 'DITOLAK':
                shutil.rmtree(os.path.join(o.keluar, r['seed'], x['id'], d), ignore_errors=True)
    lap = os.path.join(o.keluar, r['seed'], '_laporan'); os.makedirs(lap, exist_ok=True)
    nama = f'{kerja[0][0]:03d}-{kerja[-1][0]:03d}' if kerja else 'kosong'
    hel = helaian(recs, r, o.keluar, nama)
    with open(os.path.join(lap, f'produk-{nama}.csv'), 'w', newline='') as f:
        w = None
        for x in recs:
            if x['status'] == 'DITOLAK':
                continue
            p = json.load(open(os.path.join(o.keluar, r['seed'], x['id'], 'produk.json')))
            row = listing.baris_csv(p)
            if w is None:
                w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader()
            w.writerow(row)
    ring = dict(seed=r['seed'], julat=nama, jumlah=len(recs),
                lulus=sum(x['status'] == 'LULUS' for x in recs), gagal=[x['id'] for x in recs if x['status'] == 'GAGAL'],
                ditolak=[{'id': x['id'], 'sebab': x['sebab']} for x in recs if x['status'] == 'DITOLAK'],
                saat_design=round(t1 - t0, 1), saat_mockup=round(t2 - t1, 1), helaian=[os.path.basename(h) for h in hel])
    json.dump(dict(ringkasan=ring, design=recs), open(os.path.join(lap, f'laporan-{nama}.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(ring, ensure_ascii=False))
    sys.exit(1 if ring['gagal'] else 0)


if __name__ == '__main__':
    main()
