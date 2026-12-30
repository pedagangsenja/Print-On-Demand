"""Teks khusus setiap produk + peraturan satu ayat satu halaman (pemilik "2. ya", 28 Dis 2026). Sumber: teks.json di sebelah.

guna: python3 teks.py semak [slug ...]    semak teks.json dan ayat semua produk terbit (tiada apa ditulis)
      python3 teks.py hantar [slug ...]   semak, kemudian tulis meta _f11_tentang

teks.json, produk BAHARU: slug -> {"bentuk": "A".."F", "fakta": "...", "blok": [[tajuk, perenggan], ...]}
          18 produk pertama (LAMA): slug -> [[tajuk, perenggan], [tajuk, perenggan]]
WAJIB bagi setiap produk baharu (pemilik 30 Dis 2026, "peraturan google ini wajib difollow utk next product"):
  1. bentuk bergilir: BENTUK di bawah; bentuk yang sama tidak boleh dipakai semula dalam JARAK produk baharu berikutnya
  2. fakta: frasa dalam teks itu sendiri yang hanya benar bagi poster itu (warna, huruf, susunan). Buka gambar design dahulu, jangan teka
  3. semakan automatik ini mesti lulus: teks, pembuka dan fakta tidak mengulang produk lain; tiada ayat iklan lapuk (LAPUK)
  4. ulasan dan gambar pembeli hanya yang sebenar; jangan reka
Bahasa Inggeris, betul bagi cetakan dan juga fail digital
(jangan sebut cetakan, muat turun atau pos), dan hanya perkara yang benar-benar nampak pada design.
Gaya (pemilik 28 Dis 2026, "kena ada mcm personal touch", "tak perlu sampai I'm"): bercakap terus dengan pembeli ("you"),
macam kawan, dengan saat kecil yang dikenali. Tiada "I", tiada gaya katalog, tiada cerita pemilik atau pelanggan yang direka.
Peraturan LAMA: sekurang-kurangnya MIN_KATA perkataan. Semua produk: tidak mengulang teks produk lain; ayat poster yang sama tidak boleh
ada dua halaman (warna lain = pilihan dalam halaman yang sama). Semua had angka di sini anggaran, bukan angka Google.
Persekitaran: WP_URL, WP_USER, WP_APP_PASSWORD. Perlu tema v0.11.75 atau lebih baharu."""
import base64, json, os, re, sys, urllib.request

MIN_KATA = 120
HAD_ULANG = 0.05   # bahagian urutan 5 perkataan yang juga ada dalam teks satu produk lain
HAD_SEMUA = 0.08   # sama, tetapi dibanding dengan gabungan semua produk lain
HAD_AYAT = 0.8     # persamaan perkataan antara dua ayat poster yang dikira ayat yang sama
LARANG = re.compile(r'\b(print(s|ed|ing|able)?|download\w*|ship(s|ped|ping)?|matte|unframed|PDF|JPE?G)\b|\u2014', re.I)

LAMA = {'its-not-luck', 'do-it-for-future-you', 'courage-definition', 'hope-is-a-small-light', 'circle-back-never', 'start-where-you-are',
        'ambition-definition', 'show-up-early-manifesto', 'slow-progress-still-progress', 'small-joys-big-wins', 'let-today-be-kinder',
        'take-up-more-space', 'you-are-allowed-to-rest', 'good-things-take-time', 'small-steps-every-day', 'gratitude-definition',
        'calm-be-still', 'monday-again-really'}  # ditulis sebelum 30 Dis 2026; JANGAN tambah slug di sini
JARAK = 2
# bentuk -> (isi, bilangan blok, perkataan min, maks, boleh cadang tempat gantung, boleh cadang hadiah)
BENTUK = {
    'A': ('satu saat yang dikenali, kemudian tempat gantung', (2, 2), 110, 160, True, False),
    'B': ('satu perenggan pendek, terus kepada maksud', (1, 1), 60, 90, False, False),
    'C': ('mula dengan apa yang nampak pada design dan sebabnya', (2, 2), 90, 140, False, False),
    'D': ('tiga bahagian pendek', (3, 3), 130, 200, True, True),
    'E': ('untuk siapa poster ini dihadiahkan', (1, 2), 80, 150, False, True),
    'F': ('baca ayat poster itu baris demi baris', (1, 2), 120, 200, False, False),
}
GANTUNG = re.compile(r"\b(hang|hung|hangs|put it (where|behind|on|in|by|over|above|near)|keep it (near|by|over|above|in)|right where|near the \w+ where|"
                     r"(by|over|above|beside|next to|across from|behind) the (bed|mirror|door|piano|desk|dresser|mat|machine|sofa|couch|table|kettle|crib|laptop|wardrobe|stove|sink|\w+ rack|good \w+|dining \w+)|"
                     r"for the (wall|room|one room)|your (own )?walls?|the hallway|(end|top|bottom) of (a|the) (hallway|stairs))\b", re.I)
HADIAH = re.compile(r"\b(gifts?|birthday|friends?|sister|brother|daughter|son|mom|dad|mother|father|teacher|neighbou?r|cowork\w+|(someone|somebody|anyone|anybody) (you|who)|"
                    r"you know a \w+ who|give (this|them)|give it to|send this|wrap it)\b", re.I)
LAPUK = re.compile(r"\b(elevate|timeless|stunning|vibrant|curated|crafted|must-have|testament|unlock|embrace|nestled|delve|seamless\w*|effortless\w*|statement piece|"
                   r"perfect (for|addition|gift)|whether you|not just|more than (just )?an?|look no further|add a touch|in a world)\b", re.I)
NAMPAK = re.compile(r"\b(black|white|cream|navy|blue|green|red|pink|brown|gr[ae]y|yellow|orange|beige|letters?|words?|lines?|script|capitals|lowercase|serif|italics?|"
                    r"handwriting|headline|paragraph|corner|edge|margin|background|top|bottom|middle|small|big|tiny|tall|wide|period|comma)\b", re.I)


def blok(nilai):
    """Senarai [tajuk, perenggan] daripada nilai teks.json, format lama atau baharu."""
    return nilai.get('blok', []) if isinstance(nilai, dict) else nilai


def baca():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'teks.json'), encoding='utf-8') as f:
        return json.load(f)


def kata(teks):
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", teks.lower().replace('’', "'"))


def urutan(teks, n=5):
    k = kata(teks)
    return {tuple(k[i:i + n]) for i in range(len(k) - n + 1)}


def isi(nilai):
    return ' '.join(p for _, p in blok(nilai))


def semak_baharu(slug, semua):
    """Peraturan wajib produk baharu (30 Dis 2026)."""
    v = semua[slug]
    if not isinstance(v, dict) or v.get('bentuk') not in BENTUK:
        return [f'{slug}: produk baharu mesti {{"bentuk": A-F, "fakta": ..., "blok": [...]}}']
    bad, t, n = [], isi(v), len(kata(isi(v)))
    _, (b0, b1), n0, n1, gantung, hadiah = BENTUK[v['bentuk']]
    if not b0 <= len(blok(v)) <= b1:
        bad.append(f"{slug}: bentuk {v['bentuk']} perlu {b0}-{b1} bahagian, ada {len(blok(v))}")
    if not n0 <= n <= n1:
        bad.append(f"{slug}: {n} perkataan, bentuk {v['bentuk']} perlu {n0}-{n1}")
    for boleh, pola, nama in ((gantung, GANTUNG, 'tempat gantung'), (hadiah, HADIAH, 'hadiah / orang lain')):
        m = pola.search(' '.join(a + ' ' + p for a, p in blok(v)))
        if m and not boleh:
            bad.append(f"{slug}: bentuk {v['bentuk']} tidak menyebut {nama} (\"{m.group(0)}\")")
    baharu = [s for s in semua if s not in LAMA or isinstance(semua[s], dict)]
    i = baharu.index(slug)
    sama = [s for s in baharu[max(0, i - JARAK):i] if isinstance(semua[s], dict) and semua[s].get('bentuk') == v['bentuk']]
    if sama:
        bad.append(f"{slug}: bentuk {v['bentuk']} baru dipakai oleh {', '.join(sama)}; pilih bentuk lain")
    fakta = v.get('fakta') or ''
    if len(kata(fakta)) < 6 or fakta not in t:
        bad.append(f'{slug}: "fakta" mesti frasa >= 6 perkataan yang disalin tepat daripada teks')
    elif not NAMPAK.search(fakta):
        bad.append(f'{slug}: "fakta" mesti perkara yang nampak pada design (warna, huruf, susunan)')
    elif [s for s in semua if s != slug and ' '.join(kata(fakta)) in ' '.join(kata(isi(semua[s])))]:
        bad.append(f'{slug}: "fakta" sudah ada dalam teks produk lain')
    m = LAPUK.search(' '.join(a + ' ' + p for a, p in blok(v)))
    if m:
        bad.append(f'{slug}: ayat iklan lapuk "{m.group(0)}"')
    if not re.search(r"\byou", t, re.I):
        bad.append(f'{slug}: teks mesti bercakap terus dengan pembeli ("you")')
    awal = kata(t)[:3]
    bad += [f'{slug}: tiga perkataan pertama sama dengan {s}' for s in semua if s != slug and kata(isi(semua[s]))[:3] == awal]
    gabung = set().union(*(urutan(isi(c)) for s, c in semua.items() if s != slug))
    r = len(urutan(t) & gabung) / max(1, len(urutan(t)))
    if r > HAD_SEMUA:
        bad.append(f'{slug}: {r:.0%} teks sudah ada dalam gabungan produk lain')
    return bad


def semak_teks(slug, semua):
    """Senarai masalah teks satu produk; kosong = boleh dipakai."""
    b = blok(semua.get(slug) or [])
    if not b:
        return [f'{slug}: tiada teks khusus dalam teks.json']
    lama = slug in LAMA and not isinstance(semua[slug], dict)
    if (lama and len(b) != 2) or any(len(x) != 2 or not all(x) for x in b):
        return [f'{slug}: mesti senarai [tajuk, perenggan]' + (', dua bahagian' if lama else '')]
    bad, n, u = [] if lama else semak_baharu(slug, semua), len(kata(isi(b))), urutan(isi(b))
    if lama and n < MIN_KATA:
        bad.append(f'{slug}: {n} perkataan, perlu {MIN_KATA}')
    m = LARANG.search(' '.join(t + ' ' + p for t, p in b))
    if m:
        bad.append(f'{slug}: "{m.group(0)}" tidak sesuai bagi kedua-dua format')
    for s, c in semua.items():
        if s == slug:
            continue
        if {t.lower() for t, _ in b} & {t.lower() for t, _ in blok(c)}:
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
        baharu = json.dumps(blok(semua[s]), ensure_ascii=False)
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
