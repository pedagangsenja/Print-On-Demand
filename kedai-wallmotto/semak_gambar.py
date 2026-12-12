#!/usr/bin/env python3
"""Pintu gambar produk: laman TIDAK dibina jika ada gambar yang bukan dari mockup lulus QC.

  python3 semak_gambar.py                      semak (dipanggil oleh bina.sh; exit 1 = gagal)
  python3 semak_gambar.py daftar <slug> <id QC> <fail poster rata>
                                               daftar gambar <slug>-mockup.webp + <slug>-flat.webp
  python3 semak_gambar.py daftar-saiz <slug> <imej saiz .jpg> <folder cetak>
                                               salin + daftar <slug>-saiz.webp (imej "Available sizes" dari
                                               imej_saiz_flat.py; log .log.json mesti LULUS)
  python3 semak_gambar.py daftar-mockup <slug> <n> <id QC>
                                               daftar mockup ke-n (1 = gambar utama <slug>-mockup.webp,
                                               2-7 = <slug>-mockup-<n>.webp)

Peraturan:
- Setiap fail dalam persediaan/img/ mesti ada dalam gambar-sumber.json dengan sha256 yang sama.
- Mockup mesti ada rekod QC: auto, mata_1, mata_2 = LULUS (log di /mnt/project-files/qc/log-mockup/).
- Setiap mockup mesti ada gambar rata (flat) design yang sama: tanpa bingkai, tanpa mockup, nisbah 2:3,
  lebar sekurang-kurangnya 1800 px supaya tulisan kecil terbaca bila dizum (peraturan Azim 11 Dis 2026).
- Setiap produk ada 7 mockup: 1 gambar utama + 6 lagi (2-4 dekat, 5-7 jauh). Gambar utama mesti templat
  "Imej utama" (crop, ID templat berakhir -C). Tiada mockup berulang dalam satu produk (Azim 11 Dis 2026).
- Setiap produk WAJIB ada SATU imej semua saiz (<slug>-saiz.webp) yang dijana daripada 5 fail cetak Printify
  sendiri (peraturan Azim 11 Dis 2026: saiz dalam imej WAJIB sama dengan yang dicetak). Log skrip mesti LULUS,
  design sama dengan gambar rata, dan sha256 fail cetak semasa mesti sama dengan log (fail cetak berubah ->
  jana semula imej saiz).
- Jika folder projek ada, log QC dan fail sumber disemak semula secara langsung.
Gambar pratonton gaya / papan reka bentuk TIDAK boleh didaftar: ia tiada dalam log QC.
"""
import glob
import hashlib
import json
import os
import re
import sys

SINI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(SINI, 'persediaan', 'img')
DAFTAR = os.path.join(SINI, 'gambar-sumber.json')
LOG = '/mnt/project-files/qc/log-mockup/'
LAPIS = ('auto', 'mata_1', 'mata_2')
RATA_LEBAR_MIN = 1800  # px; design rata mesti boleh dizum
JUMLAH_MOCKUP = 7      # 1 Imej utama + 6
POLA_MOCKUP = re.compile(r'^(.+)-mockup(?:-([2-7]))?\.webp$')


def saiz(p):
    from PIL import Image
    with Image.open(p) as im:
        return im.size


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def keputusan(v):
    return v.get('keputusan') if isinstance(v, dict) else v


def cari_qc(qc_id):
    """Rekod TERBAHARU bagi id ini dalam log QC (None jika tiada)."""
    jumpa = None
    for f in sorted(glob.glob(LOG + 'log-*.json'), key=os.path.getmtime):
        try:
            rows = json.load(open(f))
        except Exception:
            continue
        for r in rows if isinstance(rows, list) else []:
            if isinstance(r, dict) and r.get('id') == qc_id:
                jumpa = (os.path.basename(f), r)
    return jumpa


def muat():
    return json.load(open(DAFTAR)) if os.path.exists(DAFTAR) else {}


def daftar(slug, qc_id, rata):
    j = cari_qc(qc_id)
    if not j:
        sys.exit('GAGAL: %s tiada dalam log QC mockup. Gambar ini tidak boleh masuk laman.' % qc_id)
    log, r = j
    qc = {k: keputusan(r.get(k)) for k in LAPIS}
    if any(v != 'LULUS' for v in qc.values()):
        sys.exit('GAGAL: %s belum lulus 3 lapis: %s' % (qc_id, qc))
    reka = qc_id.rsplit('-T', 1)[0]
    if reka not in os.path.basename(rata):
        sys.exit('GAGAL: poster rata %s bukan design %s' % (os.path.basename(rata), reka))
    d = muat()
    for jenis, sumber in (('mockup', r['mockup']), ('flat', rata)):
        fail = '%s-%s.webp' % (slug, jenis)
        p = os.path.join(IMG, fail)
        if not os.path.exists(p) or not os.path.exists(sumber):
            sys.exit('GAGAL: fail tiada: %s atau %s' % (p, sumber))
        e = {'jenis': jenis, 'design': reka, 'sumber': sumber, 'sha256_sumber': sha(sumber), 'sha256': sha(p)}
        if jenis == 'mockup':
            e.update({'qc_id': qc_id, 'templat': r.get('templat'), 'qc': qc, 'log': log})
        d[fail] = e
    json.dump(d, open(DAFTAR, 'w'), indent=1, sort_keys=True)
    print('didaftar:', slug, qc_id)


def daftar_saiz(slug, jpg, cetak):
    from PIL import Image
    lp = jpg + '.log.json'
    if not os.path.exists(jpg) or not os.path.exists(lp):
        sys.exit('GAGAL: imej saiz atau log tiada: %s' % jpg)
    lg = json.load(open(lp))
    if not lg.get('lulus') or len(lg.get('saiz', [])) != 5:
        sys.exit('GAGAL: log imej saiz tidak LULUS: %s' % lg.get('sebab'))
    d = muat()
    rata = d.get(slug + '-flat.webp')
    if not rata or rata['design'] != lg['id']:
        sys.exit('GAGAL: imej saiz %s bukan design gambar rata %s' % (lg['id'], rata and rata['design']))
    for z in lg['saiz']:
        f = os.path.join(cetak, z['fail'])
        if not os.path.exists(f) or sha(f) != z['sha256']:
            sys.exit('GAGAL: fail cetak %s tiada atau berubah sejak imej saiz dijana' % f)
    fail = slug + '-saiz.webp'
    p = os.path.join(IMG, fail)
    Image.open(jpg).convert('RGB').save(p, 'WEBP', quality=86, method=6)
    d[fail] = {'jenis': 'saiz', 'design': lg['id'], 'sumber': jpg, 'sha256_sumber': sha(jpg), 'sha256': sha(p), 'cetak': cetak}
    json.dump(d, open(DAFTAR, 'w'), indent=1, sort_keys=True)
    print('didaftar:', fail, lg['id'])


def daftar_mockup(slug, n, qc_id):
    n = int(n)
    if not 1 <= n <= JUMLAH_MOCKUP:
        sys.exit('GAGAL: n mesti 1-%d' % JUMLAH_MOCKUP)
    j = cari_qc(qc_id)
    if not j:
        sys.exit('GAGAL: %s tiada dalam log QC mockup. Gambar ini tidak boleh masuk laman.' % qc_id)
    log, r = j
    qc = {k: keputusan(r.get(k)) for k in LAPIS}
    if any(v != 'LULUS' for v in qc.values()):
        sys.exit('GAGAL: %s belum lulus 3 lapis: %s' % (qc_id, qc))
    if n == 1 and not str(r.get('templat', '')).endswith('-C'):
        sys.exit('GAGAL: gambar utama mesti templat Imej utama (-C), bukan %s' % r.get('templat'))
    fail = '%s-mockup%s.webp' % (slug, '' if n == 1 else '-%d' % n)
    p = os.path.join(IMG, fail)
    if not os.path.exists(p) or not os.path.exists(r['mockup']):
        sys.exit('GAGAL: fail tiada: %s atau %s' % (p, r['mockup']))
    d = muat()
    d[fail] = {'jenis': 'mockup', 'design': qc_id.rsplit('-T', 1)[0], 'sumber': r['mockup'], 'sha256_sumber': sha(r['mockup']),
               'sha256': sha(p), 'qc_id': qc_id, 'templat': r.get('templat'), 'qc': qc, 'log': log}
    json.dump(d, open(DAFTAR, 'w'), indent=1, sort_keys=True)
    print('didaftar:', fail, qc_id)


def semak():
    d, ralat = muat(), []
    ada = sorted(os.path.basename(p) for p in glob.glob(os.path.join(IMG, '*')) if os.path.isfile(p))
    langsung = os.path.isdir(LOG)
    for f in ada:
        e = d.get(f)
        if not e:
            ralat.append('%s: TIADA dalam gambar-sumber.json (bukan dari senarai lulus QC)' % f)
            continue
        if sha(os.path.join(IMG, f)) != e['sha256']:
            ralat.append('%s: fail berubah selepas didaftar' % f)
        if e['jenis'] == 'mockup':
            if any(e.get('qc', {}).get(k) != 'LULUS' for k in LAPIS):
                ralat.append('%s: rekod QC tidak lulus 3 lapis' % f)
            m = POLA_MOCKUP.match(f)
            if not m:
                ralat.append('%s: nama fail mockup tidak sah' % f)
                continue
            if m.group(1) + '-flat.webp' not in ada:
                ralat.append('%s: tiada gambar rata pasangannya' % f)
            elif d.get(m.group(1) + '-flat.webp', {}).get('design') != e['design']:
                ralat.append('%s: design tidak sama dengan gambar rata produk ini' % f)
            if not m.group(2) and not str(e.get('templat', '')).endswith('-C'):
                ralat.append('%s: gambar utama bukan templat Imej utama (%s)' % (f, e.get('templat')))
            if langsung:
                j = cari_qc(e['qc_id'])
                if not j or any(keputusan(j[1].get(k)) != 'LULUS' for k in LAPIS):
                    ralat.append('%s: log QC semasa tidak lagi LULUS untuk %s' % (f, e['qc_id']))
        elif e['jenis'] == 'saiz':
            if d.get(f.replace('-saiz.webp', '-flat.webp'), {}).get('design') != e['design']:
                ralat.append('%s: design tidak sama dengan gambar rata produk ini' % f)
            if langsung:
                lp = e['sumber'] + '.log.json'
                lg = json.load(open(lp)) if os.path.exists(lp) else {}
                if not lg.get('lulus') or lg.get('id') != e['design']:
                    ralat.append('%s: log imej saiz tiada atau tidak LULUS' % f)
                for z in lg.get('saiz', []):
                    c = os.path.join(e.get('cetak', ''), z['fail'])
                    if not os.path.exists(c) or sha(c) != z['sha256']:
                        ralat.append('%s: fail cetak %s berubah/tiada: jana semula imej saiz' % (f, z['fail']))
        else:
            m = f.replace('-flat.webp', '-mockup.webp')
            if m in d and d[m]['design'] != e['design']:
                ralat.append('%s: design tidak sama dengan mockup pasangannya' % f)
            if '/poster/' not in e['sumber']:
                ralat.append('%s: sumber bukan fail poster rata (%s)' % (f, e['sumber']))
            w, h = saiz(os.path.join(IMG, f))
            if w < RATA_LEBAR_MIN:
                ralat.append('%s: lebar %d px < %d px (tidak cukup untuk zum)' % (f, w, RATA_LEBAR_MIN))
            if abs(w / h - 2 / 3) > 0.01:
                ralat.append('%s: nisbah %.3f bukan 2:3' % (f, w / h))
        if langsung and (not os.path.exists(e['sumber']) or sha(e['sumber']) != e['sha256_sumber']):
            ralat.append('%s: fail sumber hilang atau berubah (%s)' % (f, e['sumber']))
    for f in d:
        if f not in ada:
            ralat.append('%s: didaftar tetapi fail tiada' % f)
    for rata in [f for f in ada if f.endswith('-flat.webp')]:
        slug = rata[:-len('-flat.webp')]
        mk = [d[f] for f in ada if f in d and POLA_MOCKUP.match(f) and POLA_MOCKUP.match(f).group(1) == slug]
        if len(mk) != JUMLAH_MOCKUP:
            ralat.append('%s: %d mockup, mesti %d (1 Imej utama + 6)' % (slug, len(mk), JUMLAH_MOCKUP))
        if len({e.get('qc_id') for e in mk}) != len(mk):
            ralat.append('%s: ada mockup berulang' % slug)
        if slug + '-saiz.webp' not in ada:
            ralat.append('%s: tiada imej semua saiz (%s-saiz.webp), WAJIB setiap produk' % (slug, slug))
    if ralat:
        print('SEMAK GAMBAR: GAGAL (%d)' % len(ralat))
        for r in ralat:
            print(' -', r)
        sys.exit(1)
    print('SEMAK GAMBAR: LULUS, %d gambar (%s)' % (len(ada), 'log QC disemak langsung' if langsung else 'rekod dalam repo sahaja'))


if __name__ == '__main__':
    if len(sys.argv) == 5 and sys.argv[1] == 'daftar':
        daftar(*sys.argv[2:])
    elif len(sys.argv) == 5 and sys.argv[1] == 'daftar-saiz':
        daftar_saiz(*sys.argv[2:])
    elif len(sys.argv) == 5 and sys.argv[1] == 'daftar-mockup':
        daftar_mockup(*sys.argv[2:])
    else:
        semak()
