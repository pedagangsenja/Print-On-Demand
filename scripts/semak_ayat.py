"""Semak bukti pembeli bagi calon ayat poster SEBELUM ia dijadikan design (G2, 28 Dis 2026).

guna: python3 scripts/semak_ayat.py [--data FOLDER] "ayat satu" "ayat dua" ...
      python3 scripts/semak_ayat.py --fail senarai.txt        (satu ayat setiap baris)

Sumber (tiada panggilan API; data kajian "pencetus beli" 28 Dis, 161 kedai Etsy pakar poster ayat):
  listing-161-kedai.json.gz   127,113 listing aktif (tajuk, kedai, lawatan, tarikh cipta)
  ulasan-161-kedai.json.gz    145,326 ulasan pembeli, 36 bulan (ulasan = bukti beli)
  ayat-248-prestasi.json      248 ayat yang sudah dikira dengan kawalan penuh (lajur "kajian")
Lalai FOLDER: /mnt/project-files/riset-pasaran/pencetus-beli/data

Cara baca:
  listing / kedai   berapa poster dan kedai yang tajuknya mengandungi ayat itu (penawaran)
  ulasan 12 bln     ulasan pada poster itu dalam 12 bulan terakhir data (permintaan)
  kena              peratus poster berumur >= 12 bulan yang dapat >= 1 ulasan setahun (asas semua listing dicetak di atas)
  nisbah            ulasan sebenar / ulasan dijangka jika poster itu jual seperti purata kedainya sendiri (kasar:
                    tiada kawalan umur atau jenis; "kecil" = dijangka < 5 ulasan atau < 10 poster, jangan percaya)
  kajian            nisbah daripada kajian penuh (dengan selang 95%) jika ayat itu antara 248 yang dikod
Ini bukti dari Etsy, bukan jumlah carian Google. Carian Google sendiri: laporan Isnin (Search Console, "carian pembeli")."""
import gzip, json, os, re, statistics, sys
from collections import Counter, defaultdict

DATA = '/mnt/project-files/riset-pasaran/pencetus-beli/data'
TAHUN = 365 * 86400


def norma(s):
    s = s.lower().replace('’', "'").replace('‘', "'").replace('&', ' and ')
    s = re.sub(r"'", '', s)
    return ' ' + ' '.join(re.sub(r'[^a-z0-9]+', ' ', s).split()) + ' '


def muat(folder):
    d = json.load(gzip.open(os.path.join(folder, 'listing-161-kedai.json.gz'), 'rt', encoding='utf-8'))
    u = json.load(gzip.open(os.path.join(folder, 'ulasan-161-kedai.json.gz'), 'rt', encoding='utf-8'))
    kini, ulasan = d['now'], Counter()
    for senarai in u.values():
        for r in senarai:
            if r['t'] >= kini - TAHUN:
                ulasan[r['l']] += 1
    baris = [(norma(x['t']), x['shop'], ulasan.get(x['id'], 0), x.get('views') or 0, kini - x['oc'] >= TAHUN) for x in d['rows']]
    kedai = defaultdict(lambda: [0, 0])  # kedai -> [poster >= 12 bulan, ulasan padanya]
    for _, s, r, _, lama in baris:
        if lama:
            kedai[s][0] += 1
            kedai[s][1] += r
    purata = {s: (v[1] / v[0] if v[0] else 0.0) for s, v in kedai.items()}
    lama = [b for b in baris if b[4]]
    asas = sum(1 for b in lama if b[2]) / len(lama)
    try:
        kajian = {norma(a['q']): a for a in json.load(open(os.path.join(folder, 'ayat-248-prestasi.json'), encoding='utf-8'))}
    except FileNotFoundError:
        kajian = {}
    return baris, purata, asas, kajian


def semak(ayat, baris, purata, kajian):
    q = norma(ayat)
    kena = [b for b in baris if q in b[0]]
    lama = [b for b in kena if b[4]]
    o = sum(b[2] for b in lama)
    e = sum(purata.get(b[1], 0.0) for b in lama)
    k = kajian.get(q)
    return {
        'ayat': ayat.strip(), 'listing': len(kena), 'kedai': len({b[1] for b in kena}), 'ulasan': sum(b[2] for b in kena),
        'kena': (sum(1 for b in lama if b[2]) / len(lama)) if lama else None,
        'nisbah': (o / e) if e > 0 else None, 'kecil': e < 5 or len(lama) < 10,
        'lawatan': int(statistics.median(b[3] for b in kena)) if kena else 0,
        'kajian': f"x{k['smr']:.2f} [{k['lo']:.2f}-{k['hi']:.2f}]" if k else '-',
    }


def main(argv):
    folder, ayat = DATA, []
    while argv:
        a = argv.pop(0)
        if a == '--data':
            folder = argv.pop(0)
        elif a == '--fail':
            ayat += [x.strip() for x in open(argv.pop(0), encoding='utf-8') if x.strip() and not x.startswith('#')]
        else:
            ayat.append(a)
    if not ayat:
        sys.exit(__doc__)
    baris, purata, asas, kajian = muat(folder)
    print(f'Asas: {len(baris):,} listing, {len(purata)} kedai; {asas:.1%} poster berumur >= 12 bulan dapat >= 1 ulasan setahun.')
    print(f"{'ayat':<34}{'listing':>8}{'kedai':>6}{'ulasan 12 bln':>14}{'kena':>7}{'nisbah':>13}{'lawatan median':>15}  kajian")
    for a in ayat:
        r = semak(a, baris, purata, kajian)
        kena = '-' if r['kena'] is None else f"{r['kena']:.0%}"
        nis = '-' if r['nisbah'] is None else f"x{r['nisbah']:.2f}" + (' kecil' if r['kecil'] else '')
        print(f"{r['ayat'][:33]:<34}{r['listing']:>8}{r['kedai']:>6}{r['ulasan']:>14}{kena:>7}{nis:>13}{r['lawatan']:>15}  {r['kajian']}")


if __name__ == '__main__':
    main(sys.argv[1:])
