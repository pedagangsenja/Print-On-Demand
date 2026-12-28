"""Teks khusus setiap produk + peraturan satu ayat satu halaman (pemilik "2. ya", 28 Dis 2026). Sumber: teks.json di sebelah.

guna: python3 teks.py semak [slug ...]    semak teks.json dan ayat semua produk terbit (tiada apa ditulis)
      python3 teks.py hantar [slug ...]   semak, kemudian tulis meta _f11_tentang

teks.json: slug -> [[tajuk, perenggan], [tajuk, perenggan]]. Bahasa Inggeris, betul bagi cetakan dan juga fail digital
(jangan sebut cetakan, muat turun atau pos), dan hanya perkara yang benar-benar nampak pada design.
Gaya (pemilik 28 Dis 2026, "kena ada mcm personal touch", "tak perlu sampai I'm"): bercakap terus dengan pembeli ("you"),
macam kawan, dengan saat kecil yang dikenali. Tiada "I", tiada gaya katalog, tiada cerita pemilik atau pelanggan yang direka.
Peraturan: sekurang-kurangnya MIN_KATA perkataan; tidak mengulang teks produk lain; ayat poster yang sama tidak boleh
ada dua halaman (warna lain = pilihan dalam halaman yang sama). Had 120 perkataan ialah anggaran, bukan angka Google.
Persekitaran: WP_URL, WP_USER, WP_APP_PASSWORD. Perlu tema v0.11.75 atau lebih baharu."""
import base64, json, os, re, sys, urllib.request

MIN_KATA = 120
HAD_ULANG = 0.05   # bahagian urutan 5 perkataan yang juga ada dalam teks satu produk lain
HAD_AYAT = 0.8     # persamaan perkataan antara dua ayat poster yang dikira ayat yang sama
LARANG = re.compile(r'\b(print(s|ed|ing|able)?|download\w*|ship(s|ped|ping)?|matte|unframed|PDF|JPE?G)\b|\u2014', re.I)


def baca():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'teks.json'), encoding='utf-8') as f:
        return json.load(f)


def kata(teks):
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", teks.lower().replace('’', "'"))


def urutan(teks, n=5):
    k = kata(teks)
    return {tuple(k[i:i + n]) for i in range(len(k) - n + 1)}


def isi(blok):
    return ' '.join(p for _, p in blok)


def semak_teks(slug, semua):
    """Senarai masalah teks satu produk; kosong = boleh dipakai."""
    b = semua.get(slug)
    if not b:
        return [f'{slug}: tiada teks khusus dalam teks.json']
    if len(b) != 2 or any(len(x) != 2 or not all(x) for x in b):
        return [f'{slug}: mesti dua bahagian [tajuk, perenggan]']
    bad, n, u = [], len(kata(isi(b))), urutan(isi(b))
    if n < MIN_KATA:
        bad.append(f'{slug}: {n} perkataan, perlu {MIN_KATA}')
    m = LARANG.search(' '.join(t + ' ' + p for t, p in b))
    if m:
        bad.append(f'{slug}: "{m.group(0)}" tidak sesuai bagi kedua-dua format')
    for s, c in semua.items():
        if s == slug:
            continue
        if {t.lower() for t, _ in b} & {t.lower() for t, _ in c}:
            bad.append(f'{slug}: tajuk sama dengan {s}')
        r = len(u & urutan(isi(c))) / max(1, len(u))
        if r > HAD_ULANG:
            bad.append(f'{slug}: {r:.0%} teks sama dengan {s}')
    return bad


def semak_ayat(slug, ayat, lain):
    """Ayat poster yang sudah ada halamannya. lain: slug -> ayat produk lain."""
    a = set(kata(ayat))
    return [f'{slug}: ayat sama dengan {s}; tambah warna dalam halaman itu, jangan buat halaman baharu'
            for s, y in lain.items() if s != slug and a and len(a & set(kata(y))) / len(a | set(kata(y))) >= HAD_AYAT]


def wp(laluan, badan=None, kaedah=None):
    a = 'Basic ' + base64.b64encode(f"{os.environ['WP_USER']}:{os.environ['WP_APP_PASSWORD']}".encode()).decode()
    r = urllib.request.Request(os.environ['WP_URL'].rstrip('/') + '/wp-json/' + laluan, method=kaedah,
                               data=None if badan is None else json.dumps(badan).encode(),
                               headers={'User-Agent': 'curl/8', 'Authorization': a, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=90) as f:
        return json.load(f)


def produk():
    """Semua produk terbit: slug -> {id, ayat, teks}."""
    out, hal = {}, 1
    while True:
        d = wp(f'wc/v3/products?per_page=100&page={hal}&status=publish&_fields=id,slug,meta_data')
        for p in d:
            m = {x['key']: x['value'] for x in p['meta_data']}
            out[p['slug']] = {'id': p['id'], 'ayat': m.get('_f11_words', ''), 'teks': m.get('_f11_tentang', '')}
        if len(d) < 100:
            return out
        hal += 1


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('semak', 'hantar'):
        sys.exit(__doc__)
    semua, ada = baca(), produk()
    pilih = sys.argv[2:] or list(ada)
    hilang = [s for s in pilih if s not in ada]
    if hilang:
        sys.exit('tiada produk terbit: ' + ', '.join(hilang))
    ayat = {s: v['ayat'] for s, v in ada.items()}
    bad = [x for s in pilih for x in semak_teks(s, semua) + semak_ayat(s, ayat[s], ayat)]
    if bad:
        sys.exit('\n'.join(bad))
    ditulis = False
    for s in pilih:
        baharu = json.dumps(semua[s], ensure_ascii=False)
        sama = ada[s]['teks'] == baharu
        if sys.argv[1] == 'hantar' and not sama:
            wp(f"wc/v3/products/{ada[s]['id']}", {'meta_data': [{'key': '_f11_tentang', 'value': baharu}]}, 'PUT')
            sama, ditulis = 'ditulis', True
        print(f"{s}: {len(kata(isi(semua[s])))} perkataan, laman {'sama' if sama is True else sama or 'BELUM SAMA'}")
    if ditulis:  # meta sahaja tidak membuang cache LiteSpeed (7 hari); koleksi kosong = tiada teks berubah, cache dibuang
        wp('f11/v1/koleksi', {'koleksi': {}}, 'POST')
        print('cache laman dibuang')


if __name__ == '__main__':
    main()
