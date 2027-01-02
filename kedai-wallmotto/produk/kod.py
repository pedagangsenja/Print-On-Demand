"""Isi kod produk kita (SEED-BARIS, cth SD013A-0007) pada produk WooCommerce, dilihat dalam wp-admin sahaja (tema inc/kod.php, v0.11.87).

Kod datang daripada gudang/daftar/design.json (id + kedai.slug / kedai.woo) dan produk berstatus live dalam gudang/excel/SD045A.xlsx.
Tiada kod direka: produk tanpa rekod disenaraikan. SKU ikut kod (SD045A-0023-PST-1824, 2 Jan 2027), ditulis sekali dengan kod.
Produk baharu mendapat kod terus daripada tambah_produk.py; skrip ini untuk pembetulan atau produk lama.
guna: python3 kod.py semak              baca sahaja (1 permintaan)
      python3 kod.py isi [bilangan]     isi yang belum betul, satu permintaan POST (paling banyak 3 permintaan)"""
import base64, glob, json, os, re, sys, time, urllib.error, urllib.request
import openpyxl

ARG = sys.argv[1:]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'printify'))
from printify_bina import Giliran, disekat  # noqa: E402

GUDANG = '/mnt/project-files/gudang'
SAH = re.compile(r'SD\d{3}[A-Z]-(\d{4}|S\d{2})')


def wp(badan=None):
    a = base64.b64encode(f"{os.environ['WP_USER']}:{os.environ['WP_APP_PASSWORD']}".encode()).decode()
    r = urllib.request.Request(os.environ['WP_URL'].rstrip('/') + '/wp-json/f11/v1/kod', data=json.dumps(badan).encode() if badan else None,
                               headers={'User-Agent': 'curl/8', 'Authorization': 'Basic ' + a, 'Content-Type': 'application/json'})
    try:
        with Giliran():
            t = time.time()
            with urllib.request.urlopen(r, timeout=180) as f:
                d = json.loads(f.read())
            print('POST' if badan else 'GET', f'{time.time() - t:.1f} s', flush=True)
            return d
    except urllib.error.HTTPError as e:
        b = e.read().decode()[:900]
        disekat(e.code, b)
        sys.exit(f'HTTP {e.code}: {b}')


def rekod():
    """slug -> (kod, ID Woo dalam rekod atau None)."""
    out = {}

    def tambah(slug, kod, woo):
        assert SAH.fullmatch(kod), (slug, kod)
        assert out.get(slug, (kod,))[0] == kod, f'{slug}: dua kod, {out[slug][0]} dan {kod}'
        out[slug] = (kod, woo or out.get(slug, (0, None))[1])
    for x in json.load(open(GUDANG + '/daftar/design.json', encoding='utf-8'))['baris']:
        if x.get('kedai', {}).get('woo'):
            tambah(x['kedai']['slug'], x['id'], x['kedai']['woo'])
    for f in sorted(glob.glob(GUDANG + '/excel/SD????.xlsx')):
        b = openpyxl.load_workbook(f, read_only=True, data_only=True)
        for r in list(b['Ayat'].iter_rows(min_row=2, max_col=7, values_only=True)) if 'Ayat' in b.sheetnames else []:
            if r and r[0] and str(r[2]).strip().lower() == 'live' and len(r) > 6 and r[4]:
                m = re.search(r'Woo (?:produk )?(\d+)', str(r[6]))
                tambah(r[4], r[0], int(m[1]) if m else None)
    for s, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'set-28dis.json'), encoding='utf-8')).items():
        if '-S' in v['did']:  # contoh awal yang live tanpa baris Excel
            tambah(s, v['did'], None)
    kod = [k for k, _ in out.values()]
    assert len(set(kod)) == len(kod), 'satu kod pada dua produk'
    return out


def banding(d, r):
    """Baris yang perlu ditulis, dan masalah: tiada rekod, ID tidak sepadan, kod dalam kedai berbeza."""
    ada, perlu, salah = {b['slug']: b for b in d['baris']}, [], []
    for b in d['baris']:
        if b['slug'] not in r:
            salah.append(f"tiada kod: {b['id']} {b['slug']} ({b['status']})" + (f", kedai {b['kod']}" if b['kod'] else ''))
        elif r[b['slug']][1] not in (None, b['id']):
            salah.append(f"ID berbeza: {b['slug']} kedai {b['id']}, rekod {r[b['slug']][1]}")
        elif b['kod'] != r[b['slug']][0]:
            perlu.append({'id': b['id'], 'slug': b['slug'], 'kod': r[b['slug']][0]})
    salah += [f'tiada dalam kedai: {s} {k[0]}' for s, k in r.items() if s not in ada]
    return perlu, salah


def ringkas(d):
    st = {}
    for b in d['baris']:
        k = (b['status'], 'ada kod' if b['kod'] else 'TIADA kod')
        st[k] = st.get(k, 0) + 1
    print(len(d['baris']), 'produk', st, '| SKU', d['sku']['bilangan'], d['sku']['sha256'][:16])


if __name__ == '__main__':
    r = rekod(); print(len(r), 'kod dalam rekod')
    d = wp(); ringkas(d)
    perlu, salah = banding(d, r)
    print(len(perlu), 'perlu ditulis;', len(salah), 'masalah'); print('\n'.join(salah))
    if ARG[:1] == ['isi'] and perlu:
        perlu = perlu[:int(ARG[1])] if len(ARG) > 1 else perlu
        print(wp({'baris': perlu, 'sku': True}))
        s = wp(); ringkas(s)
        k = {b['id']: b['kod'] for b in s['baris']}
        assert all(k[b['id']] == b['kod'] for b in perlu), 'kod tidak tersimpan'
        assert [(b['id'], b['slug'], b['status']) for b in s['baris']] == [(b['id'], b['slug'], b['status']) for b in d['baris']], 'produk atau status berubah'
        print('BETUL: kod + SKU tersimpan, status produk sama')
