#!/usr/bin/env python3
"""Pintu gambar produk: laman TIDAK dibina jika ada gambar yang bukan dari mockup lulus QC.

  python3 semak_gambar.py                      semak (dipanggil oleh bina.sh; exit 1 = gagal)
  python3 semak_gambar.py daftar <slug> <id QC> <fail poster rata>
                                               daftar gambar <slug>-mockup.webp + <slug>-flat.webp
  python3 semak_gambar.py daftar-saiz <slug> <imej saiz .jpg> <folder cetak>
                                               salin + daftar <slug>-saiz.webp (imej "Available sizes" dari
                                               imej_saiz_flat.py; log .log.json mesti LULUS)
  python3 semak_gambar.py daftar-saiz-5 <slug>       jana + daftar 5 thumbnail <slug>-saiz-<saiz>.webp (satu setiap
                                               saiz jualan, dari 5 fail cetak Printify yang sama dengan imej saiz;
                                               dipakai oleh pratonton saiz hidup di bawah pemilih saiz)
  python3 semak_gambar.py daftar-mockup <slug> <n> <id QC>
                                               daftar mockup ke-n (1 = gambar utama <slug>-mockup.webp,
                                               2-7 = <slug>-mockup-<n>.webp)

Peraturan:
- Setiap fail dalam persediaan/img/ mesti ada dalam gambar-sumber.json dengan sha256 yang sama.
- Mockup mesti ada rekod QC: auto, mata_1, mata_2 = LULUS (log di /mnt/project-files/qc/log-mockup/).
- Setiap mockup mesti ada gambar rata (flat) design yang sama: tanpa bingkai, tanpa mockup, nisbah 2:3,
  lebar tepat 1200 px: tulisan kecil masih terbaca bila dizum (peraturan Azim 11 Dis 2026), tetapi tidak cukup
  untuk dicetak percuma (Audit Web 5, Azim "A ya" 25 Dis 2026; dahulu 2000 px).
- Setiap produk ada 3 hingga 7 mockup (pemilik 19 Dis 2026: 3 dahulu = gambar utama dekat + dekat bilik lain + bilik
  pandangan jauh; 4 lagi hanya bila produk dapat jualan pertama atau masuk 10 teratas lawatan bulanan). Gambar utama mesti templat
  "Imej utama" (crop, ID templat berakhir -C). Tiada mockup berulang dalam satu produk (Azim 11 Dis 2026).
- Setiap produk WAJIB ada SATU imej semua saiz (<slug>-saiz.webp) yang dijana daripada 5 fail cetak Printify
  sendiri (peraturan Azim 11 Dis 2026: saiz dalam imej WAJIB sama dengan yang dicetak). Log skrip mesti LULUS,
  design sama dengan gambar rata, dan sha256 fail cetak semasa mesti sama dengan log (fail cetak berubah ->
  jana semula imej saiz).
- Setiap produk WAJIB ada 5 thumbnail saiz (<slug>-saiz-<saiz>.webp, jenis saiz5), satu setiap saiz jualan, dijana
  daripada fail cetak yang sama (sha256 dalam log imej saiz). Ia mengisi carta saiz di bawah pemilih saiz
  (pratonton saiz hidup, keputusan Azim 14 Dis 2026). Fail cetak berubah -> jana semula.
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
RATA_LEBAR = 1200  # px; cukup untuk zum, tidak cukup untuk cetak percuma
JUMLAH_MOCKUP = 7      # paling banyak: 1 Imej utama + 6
MIN_MOCKUP = 3         # keputusan pemilik 19 Dis 2026 10:07 AM: 3 dahulu (Imej utama dekat + dekat bilik lain + bilik pandangan jauh; 3 gambar untuk pin); 4 lagi bila produk ada trafik
POLA_MOCKUP = re.compile(r'^(.+)-mockup(?:-([2-7]))?\.webp$')
SAIZ5 = ('8x10', '11x14', '16x20', '18x24', '24x36')  # mesti sama dengan f11_sizes() tema
POLA_SAIZ5 = re.compile(r'^(.+)-saiz-(\d+x\d+)\.webp$')
SAIZ5_PX_INCI = 14  # piksel thumbnail setiap inci: 24x36 = 336x504 (carta 460 px: kotak 24x36 ~114 px, cukup 3x retina)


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


def cari_qc(qc_id, sumber=None):
    """Rekod TERBAHARU bagi id ini dalam log QC (None jika tiada).
    Jika `sumber` (laluan fail mockup) diberi, rekod yang medan `mockup`-nya = sumber diutamakan: ID QC boleh
    berulang antara versi design (cth. SD019 v1 dan v2 kedua-dua "SD019-S01-T240-94"), jadi rekod disemak mesti
    rekod fail yang sama yang dipakai di laman (14 Dis 2026)."""
    jumpa = padan = None
    for f in sorted(glob.glob(LOG + 'log-*.json'), key=os.path.getmtime):
        try:
            rows = json.load(open(f))
        except Exception:
            continue
        for r in rows if isinstance(rows, list) else []:
            if isinstance(r, dict) and r.get('id') == qc_id:
                jumpa = (os.path.basename(f), r)
                if sumber and r.get('mockup') == sumber:
                    padan = jumpa
    return padan or jumpa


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


def daftar_saiz5(slug):
    """5 thumbnail saiz dari fail cetak yang didaftar untuk imej saiz produk ini (bleed dibuang, skala ikut inci)."""
    from PIL import Image
    d = muat()
    e = d.get(slug + '-saiz.webp')
    if not e:
        sys.exit('GAGAL: daftar imej saiz (daftar-saiz) dahulu untuk %s' % slug)
    lg = json.load(open(e['sumber'] + '.log.json'))
    if not lg.get('lulus') or [z['saiz'] for z in lg['saiz']] != list(SAIZ5):
        sys.exit('GAGAL: log imej saiz tidak LULUS atau saiz bukan %s' % (SAIZ5,))
    for z in lg['saiz']:
        f = os.path.join(e['cetak'], z['fail'])
        if not os.path.exists(f) or sha(f) != z['sha256']:
            sys.exit('GAGAL: fail cetak %s tiada atau berubah sejak imej saiz dijana' % f)
        w_in, h_in = (int(v) for v in z['saiz'].split('x'))
        with Image.open(f) as im:
            bw, bh = (im.width - w_in * 300) // 2, (im.height - h_in * 300) // 2  # bleed (0 atau 9 px)
            if bw < 0 or bh < 0 or im.width - 2 * bw != w_in * 300 or im.height - 2 * bh != h_in * 300:
                sys.exit('GAGAL: %s bukan %dx%d in pada 300 DPI' % (z['fail'], w_in, h_in))
            t = im.convert('RGB').crop((bw, bh, im.width - bw, im.height - bh)).resize((w_in * SAIZ5_PX_INCI, h_in * SAIZ5_PX_INCI), Image.LANCZOS)
        fail = '%s-saiz-%s.webp' % (slug, z['saiz'])
        p = os.path.join(IMG, fail)
        t.save(p, 'WEBP', quality=82, method=6)
        d[fail] = {'jenis': 'saiz5', 'saiz': z['saiz'], 'design': e['design'], 'sumber': f, 'sha256_sumber': z['sha256'], 'sha256': sha(p), 'px': list(t.size)}
        print('didaftar:', fail, t.size)
    json.dump(d, open(DAFTAR, 'w'), indent=1, sort_keys=True)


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
                j = cari_qc(e['qc_id'], e.get('sumber'))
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
        elif e['jenis'] == 'saiz5':
            m = POLA_SAIZ5.match(f)
            if not m or m.group(2) != e.get('saiz') or m.group(2) not in SAIZ5:
                ralat.append('%s: nama thumbnail saiz tidak sah' % f)
                continue
            if d.get(m.group(1) + '-flat.webp', {}).get('design') != e['design']:
                ralat.append('%s: design tidak sama dengan gambar rata produk ini' % f)
            w_in, h_in = (int(v) for v in m.group(2).split('x'))
            w, h = saiz(os.path.join(IMG, f))
            if abs((w / h) / (w_in / h_in) - 1) > 0.005:
                ralat.append('%s: nisbah %.4f bukan %s' % (f, w / h, m.group(2)))
            if langsung:
                sz = d.get(m.group(1) + '-saiz.webp', {})
                lp = sz.get('sumber', '') + '.log.json'
                lg = json.load(open(lp)) if os.path.exists(lp) else {}
                if e['sha256_sumber'] not in {z['sha256'] for z in lg.get('saiz', [])}:
                    ralat.append('%s: fail cetak bukan fail dalam log imej saiz (imej saiz dan thumbnail mesti dari fail sama)' % f)
        else:
            m = f.replace('-flat.webp', '-mockup.webp')
            if m in d and d[m]['design'] != e['design']:
                ralat.append('%s: design tidak sama dengan mockup pasangannya' % f)
            if '/poster/' not in e['sumber']:
                ralat.append('%s: sumber bukan fail poster rata (%s)' % (f, e['sumber']))
            w, h = saiz(os.path.join(IMG, f))
            if w != RATA_LEBAR:
                ralat.append('%s: lebar %d px, mesti %d px (zum jelas, tidak boleh cetak percuma)' % (f, w, RATA_LEBAR))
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
        if not MIN_MOCKUP <= len(mk) <= JUMLAH_MOCKUP:
            ralat.append('%s: %d mockup, mesti %d hingga %d (1 Imej utama + sekurang-kurangnya 2 lagi)' % (slug, len(mk), MIN_MOCKUP, JUMLAH_MOCKUP))
        if len({e.get('qc_id') for e in mk}) != len(mk):
            ralat.append('%s: ada mockup berulang' % slug)
        if slug + '-saiz.webp' not in ada:
            ralat.append('%s: tiada imej semua saiz (%s-saiz.webp), WAJIB setiap produk' % (slug, slug))
        kurang = [k for k in SAIZ5 if '%s-saiz-%s.webp' % (slug, k) not in ada]
        if kurang:
            ralat.append('%s: tiada thumbnail saiz %s (daftar-saiz-5), WAJIB setiap produk' % (slug, ', '.join(kurang)))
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
    elif len(sys.argv) == 3 and sys.argv[1] == 'daftar-saiz-5':
        daftar_saiz5(sys.argv[2])
    elif len(sys.argv) == 5 and sys.argv[1] == 'daftar-mockup':
        daftar_mockup(*sys.argv[2:])
    else:
        semak()
