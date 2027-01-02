"""Tambah produk poster baharu ke wallmotto.com + Printify daripada satu fail set (28 Dis 2026, U3).

Setiap langkah boleh diulang: apa yang sudah siap direkod dalam fail keadaan dan dilangkau.
guna: python3 tambah_produk.py <set.json> <folder kerja> <langkah> [slug ...]
  muat    fail cetak (cetak/<ID>/ + cetak-choice/<ID>/) ke Printify
  cipta   dua produk Printify setiap design (Today's Graphics + Printify Choice), TIDAK diterbit
  media   5 gambar galeri (naik/<slug>-poster-*.webp) ke WordPress, dengan alt text; semua gambar satu seed dalam
          satu folder di Hostinger, uploads/seed/SD045A/ (pemilik 30 Dis 2026; perlu tema v0.11.88)
  woo     produk WooCommerce (draf), 5 variasi cetak + 1 variasi digital; SKU kita sendiri, sama dalam Printify (SD045A-0023-PST-1824, 2 Jan 2027); teks khusus dari teks.json wajib
  terbit  draf -> publish
  woo dan terbit menolak jika QC SAMA (qc/skrip/sama_susunan.py) atau QC WARNA (qc/skrip/sama_warna.py) belum lulus (31 Dis 2026)
  semak   banding harga, SKU, muat turun dan gambar dengan set
Fail induk digital dimuat naik dahulu dengan ../digital/naik_induk.py (langkah woo perlu alamatnya).
Token: PRINTIFY_API_TOKEN, WP_URL, WP_USER, WP_APP_PASSWORD (persekitaran). Selepas woo: POST f11/v1/printify-hantar {"peta":true}."""
import base64, concurrent.futures as cf, fcntl, glob, json, os, re, sys, threading, urllib.error, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'printify'))
import teks  # noqa: E402
from printify_bina import BP, CH, Giliran, SHOP, SZ, TG, disekat, muat_k, pf, simpan_k, woo  # noqa: E402

HARGA = {'8x10': '27.90', '11x14': '29.90', '16x20': '34.90', '18x24': '37.90', '24x36': '49.90'}
HARGA_DIGITAL = '9.90'
SAIZ = {k: k.replace('x', '×') + ' in' for k in HARGA}
KATEGORI = {'motivation': 32, 'office': 33, 'gym': 34}
JENAMA = 36
FAIL = [('2x3-', '2:3 ratio, up to 24×36 in'), ('3x4-', '3:4 ratio, up to 18×24 in'), ('4x5-', '4:5 ratio, up to 24×30 in'),
        ('5x7-', '5:7 ratio, up to 20×28 in and 50×70 cm'), ('11x14-', '11:14 ratio, up to 22×28 in'),
        ('us-letter-', 'US Letter, 8.5×11 in'), ('a-sizes-', 'A sizes, up to A1'), ('all-7-files', 'All files in one ZIP')]
PANDUAN = 'https://wallmotto.com/wp-content/uploads/2026/12/Wallmotto-print-guide.pdf'
GAMBAR = ['framed-v3-1', 'framed-v3-2', 'framed-v3-3', 'design-v2', 'sizes']

SET = json.load(open(sys.argv[1], encoding='utf-8'))
KERJA, LANGKAH = sys.argv[2], sys.argv[3]
PILIH = sys.argv[4:] or list(SET)
K = muat_k()
KUNCI = threading.Lock()


def rekod(bahagian, kunci, nilai):
    """Baca semula fail keadaan sebelum menulis: dua langkah boleh berjalan serentak tanpa memadam rekod satu sama lain."""
    with KUNCI, open('/tmp/tambah_produk.lock', 'w') as kunci_fail:
        fcntl.flock(kunci_fail, fcntl.LOCK_EX)
        for b, isi in muat_k().items():
            K.setdefault(b, {}).update(isi)
        K.setdefault(bahagian, {})[kunci] = nilai
        simpan_k(K)


def sku_cetak(did, z):
    """SKU kita (2 Jan 2027, pemilik: SKU ikut kod seed): SD045A-0023-PST-1824, sama untuk dua pembekal dan WooCommerce."""
    return f"{did}-PST-{''.join(x.zfill(2) for x in z.split('x'))}"


def selari(fungsi, kerja, n=3):
    with cf.ThreadPoolExecutor(n) as ex:
        for f in [ex.submit(fungsi, *k) for k in kerja]:
            print(f.result(), flush=True)


def fail_cetak(did, saiz, pembekal):
    return glob.glob(f"{KERJA}/{'cetak' if pembekal == TG else 'cetak-choice'}/{did}/{did}_{SZ[saiz][0]}_*.jpg")[0]


def wp(laluan, badan=None, kaedah=None, kepala=None):
    a = 'Basic ' + base64.b64encode(f"{os.environ['WP_USER']}:{os.environ['WP_APP_PASSWORD']}".encode()).decode()
    r = urllib.request.Request(os.environ['WP_URL'].rstrip('/') + '/wp-json/' + laluan, data=badan, method=kaedah,
                               headers=dict({'User-Agent': 'curl/8', 'Authorization': a}, **(kepala or {})))
    try:
        with Giliran(), urllib.request.urlopen(r, timeout=180) as f:
            return json.loads(f.read())
    except urllib.error.HTTPError as e:
        b = e.read().decode()[:600]
        disekat(e.code, b)
        raise RuntimeError(f'HTTP {e.code} {laluan}: {b[:400]}')


def muat():
    def satu(f):
        n = os.path.basename(f)
        if n in K.get('imej', {}):
            return n + ' (sudah)'
        r = pf('uploads/images.json', {'file_name': n, 'contents': base64.b64encode(open(f, 'rb').read()).decode()})
        w, h = map(int, n[:-4].rsplit('_', 1)[1].split('x'))
        assert (r['width'], r['height']) == (w, h), (n, r)
        rekod('imej', n, {'id': r['id'], 'w': w, 'h': h})
        return n
    selari(satu, [(fail_cetak(SET[s]['did'], z, p),) for s in PILIH for z in SZ for p in (TG, CH)])


def cipta():
    def satu(slug, pembekal, label):
        kunci, d = f'{slug}|{pembekal}', SET[slug]
        if kunci in K.get('produk', {}):
            return kunci + ' (sudah)'
        kawasan = [{'variant_ids': [vid], 'placeholders': [{'position': 'front', 'images': [
            {'id': K['imej'][os.path.basename(fail_cetak(d['did'], z, pembekal))]['id'], 'x': 0.5, 'y': 0.5, 'scale': 1, 'angle': 0}]}]}
            for z, (_, vid, _) in SZ.items()]
        var = [{'id': vid, 'price': c, 'is_enabled': True, 'sku': sku_cetak(d['did'], z)} for z, (_, vid, c) in SZ.items()]
        r = pf(f'shops/{SHOP}/products.json', {
            'title': f"{d['nama']} [{d['did']}] ({label})",
            'description': f"Wallmotto {d['nama']}. Jangan terbit dari Printify (produk Woo dibuat berasingan).",
            'blueprint_id': BP, 'print_provider_id': pembekal,
            'variants': var, 'print_areas': kawasan})
        mahu = {str(v['id']): v['sku'] for v in var}
        for i in range(2):
            r = pf(f"shops/{SHOP}/products/{r['id']}.json")  # SKU kosong dalam respons cipta; baca semula
            if {str(v['id']): v['sku'] for v in r['variants'] if v['is_enabled']} == mahu:
                break
            if not i:  # Printify beri SKU rawak semasa cipta: tetapkan SKU kita
                pf(f"shops/{SHOP}/products/{r['id']}.json", {'variants': var}, 'PUT')
        sku = {str(v['id']): v['sku'] for v in r['variants'] if v['is_enabled']}
        assert len(sku) == 5 and sku == mahu, f'{kunci}: SKU Printify {sku}'
        rekod('produk', kunci, {'id': r['id'], 'sku': sku})
        return f"{kunci} {r['id']}"
    selari(satu, [(s, p, l) for s in PILIH for p, l in ((TG, "US · Today's Graphics"), (CH, 'Intl + 24x36 · Printify Choice'))])


def alt(slug):
    d = SET[slug]
    n = d['nama']
    return [f'{n} poster {a}' for a in d['alt']] + [f'{n} poster design, the full artwork without a frame', f'{n} poster in five print sizes from 8×10 to 24×36 inches, shown to scale']


def media():
    def satu(slug, g, teks):
        n = f'{slug}-poster-{g}.webp'
        if n in K.get('media', {}):
            return n + ' (sudah)'
        seed = re.match(r'SD\d{3}[A-Z](?=-)', SET[slug]['did']).group(0)
        r = wp(f'wp/v2/media?f11_seed={seed}', open(f'{KERJA}/naik/{n}', 'rb').read(), 'POST', {'Content-Type': 'image/webp', 'Content-Disposition': f'attachment; filename="{n}"'})
        assert r['source_url'].endswith(f'/uploads/seed/{seed}/{n}'), r['source_url']  # nama bertindih = WordPress tambah -1
        wp(f"wp/v2/media/{r['id']}", json.dumps({'alt_text': teks, 'title': teks}).encode(), 'POST', {'Content-Type': 'application/json'})
        rekod('media', n, r['id'])
        return f"{n} {r['id']}"
    selari(satu, [(s, g, t) for s in PILIH for g, t in zip(GAMBAR, alt(s))])


def muat_turun(slug, digital):
    url = {os.path.basename(u)[len(slug) + 1:]: u for u in digital[slug]['url']}
    dl = [{'name': nama, 'file': next(u for k, u in url.items() if k.startswith(awal))} for awal, nama in FAIL]
    assert len({d['file'] for d in dl}) == 8, slug
    return dl + [{'name': 'Printing guide (PDF)', 'file': PANDUAN}]


def sku_ikut_saiz(slug):
    tg, ch = K['produk'][f'{slug}|{TG}']['sku'], K['produk'][f'{slug}|{CH}']['sku']
    return {z: (ch if z == '24x36' else tg)[str(SZ[z][1])] for z in SZ}


def semua_produk(medan='id,slug,status,menu_order'):
    """Semua produk WooCommerce (draf juga), semua halaman: satu halaman paling banyak 100."""
    out, hal = [], 1
    while True:
        d = woo(f'products?per_page=100&page={hal}&status=any&_fields={medan}')
        out += d
        if len(d) < 100:
            return out
        hal += 1


DAFTAR_SEED = json.load(open('/mnt/project-files/gudang/daftar/peta-kod-seed.json', encoding='utf-8'))['seed']


def buat_woo():
    digital = wp('f11/v1/digital')['design']
    khusus, ayat = teks.baca(), {s: v['ayat'] for s, v in teks.produk().items()}
    ayat.update({s: SET[s]['ayat'] for s in PILIH})
    salah = [x for s in PILIH for x in teks.semak_teks(s, khusus) + teks.semak_ayat(s, SET[s]['ayat'], ayat)] + semak_sama()
    if salah:  # peraturan 28 + 30 Dis 2026: satu ayat satu halaman, teks khusus ikut peraturan wajib dalam teks.py
        sys.exit('\n'.join(salah))
    n0 = max(p['menu_order'] for p in semua_produk('menu_order'))

    def satu(i, slug):
        d = SET[slug]
        if slug in K.get('woo', {}):
            return slug + ' (sudah)'
        assert not woo(f'products?slug={slug}&status=any&_fields=id'), slug + ' sudah wujud'
        assert re.fullmatch(r'SD\d{3}[A-Z]-\d{4}', d['did']), f"{slug}: kod {d['did']} mesti SEED-BARIS, cth SD045A-0023"
        assert d['did'][5] in DAFTAR_SEED.get(d['did'][:5], {}).get('warna', {}), f"{slug}: {d['did'][:6]} tiada dalam gudang/daftar/peta-kod-seed.json"
        g = [K['media'][f'{slug}-poster-{x}.webp'] for x in GAMBAR]
        sku, dl = sku_ikut_saiz(slug), muat_turun(slug, digital)
        p = woo('products', {
            'name': d['nama'], 'slug': slug, 'type': 'variable', 'status': 'draft', 'sku': d['did'], 'menu_order': n0 + 1 + i,
            'description': f"<p>{d['huraian']}</p>\n<p>{d['ayat']}</p>", 'short_description': f"<p>{d['huraian']} Digital download or matte print, made to order.</p>",
            'categories': [{'id': KATEGORI[k]} for k in d['kat']], 'brands': [{'id': JENAMA}], 'images': [{'id': x} for x in g],
            'attributes': [{'id': 1, 'position': 0, 'visible': False, 'variation': True, 'options': ['Digital file', 'Printed poster']},
                           {'id': 2, 'position': 1, 'visible': False, 'variation': True, 'options': ['26 sizes'] + list(SAIZ.values())},
                           {'id': 3, 'position': 2, 'visible': False, 'variation': False, 'options': [d['warna']]},
                           {'id': 4, 'position': 3, 'visible': False, 'variation': False, 'options': [d['huruf']]}],
            'meta_data': [{'key': '_f11_kind', 'value': d['jenis']}, {'key': '_f11_words', 'value': d['ayat']},
                          {'key': '_f11_kod', 'value': d['did']},  # kod kita, dalam wp-admin sahaja (tema inc/kod.php)
                          {'key': '_f11_tentang', 'value': json.dumps(teks.blok(khusus[slug]), ensure_ascii=False)}]})
        rekod('woo', slug, p['id'])
        var = [{'regular_price': HARGA_DIGITAL, 'sku': d['did'] + '-DIG', 'virtual': True, 'downloadable': True, 'downloads': dl, 'download_limit': -1, 'download_expiry': -1, 'image': {'id': g[0]},
                'attributes': [{'id': 1, 'option': 'Digital file'}, {'id': 2, 'option': '26 sizes'}]}]
        var += [{'regular_price': HARGA[z], 'sku': sku[z], 'image': {'id': g[0]}, 'attributes': [{'id': 1, 'option': 'Printed poster'}, {'id': 2, 'option': SAIZ[z]}]} for z in SZ]
        r = woo(f"products/{p['id']}/variations/batch", {'create': var})
        assert not [x for x in r['create'] if 'error' in x], r
        return f"{slug} {p['id']} {[x['id'] for x in r['create']]}"
    selari(satu, list(enumerate(PILIH)), 2)


def semak_sama():
    """QC SAMA + QC WARNA (pemilik 31 Dis 2026: "mockup kena follow design seed. warna, perkataan, susunan perkataan"): design, setiap mockup
    dan setiap fail mesti sama susunan baris, warna kertas, warna tinta dan perkataannya."""
    salah = []
    for s in PILIH:
        k = SET[s]['did']
        seed = k.split('-')[0]
        for nama, fail, skrip in (('SAMA', 'sama.json', 'sama_susunan.py'), ('WARNA', 'warna.json', 'sama_warna.py')):
            f = f'/mnt/project-files/gudang/produk/{seed}/_semakan/{fail}'
            r = (json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}).get(k)
            if not r or not r['lulus']:
                salah.append(f"{s}: QC {nama} {'GAGAL' if r else 'belum dibuat'}; python3 /mnt/project-files/qc/skrip/{skrip} {seed} --id {k}")
    return salah


def terbit():
    khusus = teks.baca()
    salah = [x for s in PILIH for x in teks.semak_teks(s, khusus)] + semak_sama()
    if salah:  # teks mungkin berubah selepas langkah woo
        sys.exit('\n'.join(salah))
    for s in PILIH:
        r = woo(f"products/{K['woo'][s]}", {'status': 'publish'}, 'PUT')
        print(s, r['status'], r['permalink'])


def semak():
    def satu(slug):
        d, salah = SET[slug], []
        p, var, sku = woo(f"products/{K['woo'][slug]}"), woo(f"products/{K['woo'][slug]}/variations?per_page=20"), sku_ikut_saiz(slug)
        v = {(a['Format'], a['Size']): x for x in var for a in [{b['name']: b['option'] for b in x['attributes']}]}
        if len(var) != 6 or len(p['images']) != 5 or p['slug'] != slug or [i['alt'] for i in p['images']] != alt(slug):
            salah.append('produk / gambar')
        if d['did'] not in [m['value'] for m in p['meta_data'] if m['key'] == '_f11_kod'] or p['sku'] != d['did'] or sku != {z: sku_cetak(d['did'], z) for z in SZ}:
            salah.append('kod produk')
        for z, n in SAIZ.items():
            x = v[('Printed poster', n)]
            if (x['regular_price'], x['sku'], x['virtual']) != (HARGA[z], sku[z], False):
                salah.append(z)
        x = v[('Digital file', '26 sizes')]
        if (x['regular_price'], x['sku'], len(x['downloads']), x['virtual'], x['downloadable'], x['download_limit']) != (HARGA_DIGITAL, d['did'] + '-DIG', 9, True, True, -1):
            salah.append('digital')
        for pp in (TG, CH):  # setiap saiz Printify memakai fail saiz itu sendiri
            q = pf(f"shops/{SHOP}/products/{K['produk'][f'{slug}|{pp}']['id']}.json")
            dijual = {v['id'] for v in q['variants'] if v['is_enabled']}  # Printify tambah saiz yang tidak dijual ke kawasan terakhir
            guna = {v: a['placeholders'][0]['images'][0]['id'] for a in q['print_areas'] for v in a['variant_ids'] if v in dijual}
            if guna != {SZ[z][1]: K['imej'][os.path.basename(fail_cetak(d['did'], z, pp))]['id'] for z in SZ} or f"[{d['did']}]" not in q['title']:
                salah.append(f'printify {pp}')
        return f"{slug} {p['status']} {'BETUL' if not salah else salah}"
    selari(satu, [(s,) for s in PILIH])


if __name__ == '__main__':
    {'muat': muat, 'cipta': cipta, 'media': media, 'woo': buat_woo, 'terbit': terbit, 'semak': semak}[LANGKAH]()
