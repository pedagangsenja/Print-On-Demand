"""Teks dan halaman koleksi wallmotto.com (G2, 28 Dis 2026). Sumber: koleksi.json di sebelah fail ini.

guna: python3 koleksi.py semak            banding koleksi.json dengan laman (tiada apa ditulis)
      python3 koleksi.py hantar           hantar teks; cipta kategori baharu jika rekodnya ada "nama" + "produk"
      python3 koleksi.py alih DARI KE     tetapkan pengganti bagi alamat lama (301), cth. alih /product/lama/ /product/baharu/
      python3 koleksi.py alih             senarai alihan sedia ada

Koleksi baharu = satu rekod dalam koleksi.json dengan kunci slug, "nama" (nama kategori), "produk" (senarai slug produk)
dan empat teks. Ia ditolak jika produknya kurang daripada "min_produk" (halaman nipis tidak membantu carian).
Persekitaran: WP_URL, WP_USER, WP_APP_PASSWORD. Perlu tema v0.11.70 atau lebih baharu."""
import base64, json, os, sys, urllib.error, urllib.parse, urllib.request

SINI = os.path.dirname(os.path.abspath(__file__))
HAD = {'intro': 140, 'tajuk': 60, 'about': 900, 'meta': 158}
NP = urllib.request.build_opener(urllib.request.ProxyHandler({})) if '127.0.0.1' in os.environ.get('WP_URL', '') else None


def wp(laluan, badan=None, kaedah=None):
    a = 'Basic ' + base64.b64encode(f"{os.environ['WP_USER']}:{os.environ['WP_APP_PASSWORD']}".encode()).decode()
    r = urllib.request.Request(os.environ['WP_URL'].rstrip('/') + '/wp-json/' + laluan, method=kaedah,
                               data=None if badan is None else json.dumps(badan).encode(),
                               headers={'User-Agent': 'curl/8', 'Authorization': a, 'Content-Type': 'application/json'})
    try:
        with (NP.open(r, timeout=90) if NP else urllib.request.urlopen(r, timeout=90)) as f:
            return json.load(f)
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code} {laluan}: {e.read().decode()[:400]}')


def status(url):
    """Kod HTTP dan alamat Location tanpa mengikut alihan."""
    class Diam(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    o = urllib.request.build_opener(Diam, *([urllib.request.ProxyHandler({})] if NP else []))
    try:
        with o.open(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 koleksi.py'}), timeout=60) as f:
            return f.status, ''
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('Location', '')


def muat():
    d = json.load(open(os.path.join(SINI, 'koleksi.json'), encoding='utf-8'))
    silap = []
    for k, r in d['koleksi'].items():
        for m, h in HAD.items():
            n = len(r.get(m, ''))
            if not n or n > h:
                silap.append(f'{k}.{m}: {n} aksara (had {h}, wajib diisi)')
    if silap:
        sys.exit('koleksi.json tidak sah:\n  ' + '\n  '.join(silap))
    return d


def kategori():
    return {c['slug']: c for c in wp('wc/v3/products/categories?per_page=100&_fields=id,name,slug,count')}


def semak():
    d, kat, live = muat(), kategori(), wp('f11/v1/koleksi')['koleksi']
    for k, r in d['koleksi'].items():
        n = '-' if k == 'shop' else (kat[k]['count'] if k in kat else 'TIADA KATEGORI')
        sama = all(live.get(k, {}).get(m, '') == r[m] for m in HAD)
        nipis = isinstance(n, int) and n < d['min_produk']
        print(f"{k:<16} produk {n!s:<4} teks di laman: {'sama' if sama else 'BERBEZA / belum dihantar'}"
              f"{'  (kurang daripada ' + str(d['min_produk']) + ' produk)' if nipis else ''}")
    for k in kat:
        if k not in d['koleksi'] and kat[k]['count']:
            print(f"{k:<16} produk {kat[k]['count']:<4} TIADA TEKS dalam koleksi.json")
    for k in live:
        if k not in d['koleksi']:
            print(f'{k:<16} ada di laman tetapi tiada dalam koleksi.json')


def hantar():
    d, kat = muat(), kategori()
    for k, r in d['koleksi'].items():
        if k == 'shop' or k in kat:
            continue
        slugs = r.get('produk') or []
        if not r.get('nama') or len(slugs) < d['min_produk']:
            sys.exit(f"{k}: kategori belum wujud. Koleksi baharu perlu \"nama\" dan sekurang-kurangnya {d['min_produk']} slug dalam \"produk\" (ada {len(slugs)}).")
        produk = []
        for s in slugs:
            p = wp('wc/v3/products?status=publish&_fields=id,slug,categories&slug=' + urllib.parse.quote(s))
            if not p:
                sys.exit(f'{k}: produk terbit "{s}" tidak ditemui; tiada apa dicipta.')
            produk.append(p[0])
        c = wp('wc/v3/products/categories', {'name': r['nama'], 'slug': k}, 'POST')
        for p in produk:
            wp(f"wc/v3/products/{p['id']}", {'categories': [{'id': x['id']} for x in p['categories']] + [{'id': c['id']}]}, 'PUT')
        print(f"{k}: kategori {c['id']} dicipta, {len(produk)} produk dimasukkan")
    res = wp('f11/v1/koleksi', {'koleksi': {k: {m: r[m] for m in HAD} for k, r in d['koleksi'].items()}}, 'POST')
    print('disimpan:', ', '.join(res['disimpan']), '| ralat:', res['ralat'] or 'tiada')
    if res['ralat']:
        sys.exit(1)


def alih(dari=None, ke=None):
    if not dari:
        for d, r in sorted(wp('f11/v1/alih')['peta'].items()):
            print(f"{d}  ->  {r['ke']}  ({r['jenis']})")
        return
    asas = os.environ['WP_URL'].rstrip('/')
    kod, _ = status(asas + ke)
    if kod != 200:
        sys.exit(f'Sasaran {ke} memberi HTTP {kod}, bukan 200. Tiada apa disimpan.')
    res = wp('f11/v1/alih', {'dari': dari, 'ke': ke}, 'POST')
    if res['ralat']:
        sys.exit('Ditolak: ' + '; '.join(res['ralat']))
    r = res['ditambah'][0]
    if r['hidup_sekarang']:
        print(f"Disimpan: {r['dari']} -> {r['ke']}. Halaman lama masih hidup; alihan mula berjalan selepas ia dibuang.")
        return
    kod, lok = status(asas + r['dari'])
    print(f"Disimpan: {r['dari']} -> {r['ke']}. Semakan: HTTP {kod}, Location {lok or '-'}")
    if kod != 301 or not lok.rstrip('/').endswith(r['ke'].rstrip('/')):
        sys.exit('AMARAN: alamat lama belum memberi 301 ke sasaran (cache 404 boleh kekal sehingga sejam).')


if __name__ == '__main__':
    kerja = sys.argv[1] if len(sys.argv) > 1 else 'semak'
    {'semak': semak, 'hantar': hantar, 'alih': lambda: alih(*sys.argv[2:4])}.get(kerja, lambda: sys.exit(__doc__))()
