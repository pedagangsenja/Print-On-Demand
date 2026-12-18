#!/usr/bin/env python3
"""Pindah kedai demo Wallmotto ke wallmotto.com melalui REST (tanpa jalankan PHP di pelayan).
Ikut persediaan/setup*.php; boleh diulang (keadaan disimpan dalam KEADAAN).
Guna: pindah.py tetapan | media | produk | halaman | tema   (atau: semua)
"""
import json, os, re, sys, time, mimetypes
import requests

U = os.environ['WP_URL'].rstrip('/') + '/wp-json/'
S = requests.Session()
S.auth = (os.environ['WP_USER'], os.environ['WP_APP_PASSWORD'])
S.headers['User-Agent'] = 'wallmotto-pindah/1.0'
R = '/home/user/Print-On-Demand/kedai-wallmotto/'
IMG = R + 'persediaan/img/'
CONTENT = R + 'tema/kedai-fable11/content/'
KEADAAN = '/mnt/project-files/kedai-web/laman-sebenar/keadaan.json'
st = json.load(open(KEADAAN)) if os.path.exists(KEADAAN) else {'media': {}, 'produk': {}, 'atribut': {}, 'kategori': {}, 'halaman': {}}


def simpan():
    json.dump(st, open(KEADAAN, 'w'), indent=1, ensure_ascii=False)


def api(m, path, **kw):
    for cuba in range(4):
        r = S.request(m, U + path, timeout=120, **kw)
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(3 * (cuba + 1)); continue
        break
    if r.status_code >= 400:
        raise SystemExit(f'{m} {path} -> {r.status_code} {r.text[:400]}')
    return r.json()


def tetapan():
    groups = {
        'general': {'woocommerce_allowed_countries': 'all_except', 'woocommerce_all_except_countries': ['CU', 'IR', 'KP', 'RU', 'UA'],
                    'woocommerce_specific_allowed_countries': [], 'woocommerce_ship_to_countries': '', 'woocommerce_default_customer_address': 'base',
                    'woocommerce_calc_taxes': 'no', 'woocommerce_currency': 'USD', 'woocommerce_enable_coupons': 'no'},
        'products': {'woocommerce_enable_reviews': 'no', 'woocommerce_weight_unit': 'oz', 'woocommerce_dimension_unit': 'in',
                     'woocommerce_file_download_method': 'force', 'woocommerce_downloads_require_login': 'no',
                     'woocommerce_downloads_grant_access_after_payment': 'yes', 'woocommerce_downloads_add_hash_to_filename': 'no',
                     'woocommerce_downloads_count_partial': 'no', 'woocommerce_attribute_lookup_enabled': 'no'},
        'account': {'woocommerce_enable_guest_checkout': 'yes', 'woocommerce_enable_checkout_login_reminder': 'no',
                    'woocommerce_enable_signup_and_login_from_checkout': 'no'},
        'shipping': {'woocommerce_shipping_cost_requires_address': 'no', 'woocommerce_enable_shipping_calc': 'yes'},
        'advanced': {'woocommerce_allow_tracking': 'no', 'woocommerce_show_marketplace_suggestions': 'no'},
    }
    for g, d in groups.items():
        r = api('POST', f'wc/v3/settings/{g}/batch', json={'update': [{'id': k, 'value': v} for k, v in d.items()]})
        bad = [x for x in r.get('update', []) if 'error' in x]
        print(g, len(d), 'ralat:', bad)
    api('POST', 'wc-admin/options', json={'woocommerce_task_list_hidden': 'yes'})
    api('POST', 'wp/v2/settings', json={'title': 'Wallmotto', 'description': 'Typography posters, printed to order',
                                        'default_comment_status': 'closed', 'default_ping_status': 'closed'})
    print('tetapan WP ok')


def atribut():
    have = {a['slug']: a['id'] for a in api('GET', 'wc/v3/products/attributes')}
    spec = [('Format', 'format', [('digital-download', 'Digital download'), ('unframed-print', 'Unframed print')]),
            ('Size', 'size', [('5-files', '5 files, 8×10 to 24×36 in'), ('8x10', '8×10 in'), ('11x14', '11×14 in'), ('16x20', '16×20 in'),
                              ('18x24', '18×24 in'), ('24x36', '24×36 in')]),
            ('Poster colour', 'colour', [('black', 'Black'), ('cream', 'Cream'), ('white', 'White')]),
            ('Lettering', 'lettering', [('bold-capitals', 'Bold capitals'), ('definition', 'Definition'),
                                        ('script-and-capitals', 'Script and capitals'), ('typewriter', 'Typewriter')])]
    for label, slug, terms in spec:
        aid = have.get('pa_' + slug)
        if not aid:
            aid = api('POST', 'wc/v3/products/attributes', json={'name': label, 'slug': slug, 'type': 'select', 'order_by': 'menu_order', 'has_archives': False})['id']
        tid = {t['slug']: t['id'] for t in api('GET', f'wc/v3/products/attributes/{aid}/terms', params={'per_page': 100})}
        for i, (s, n) in enumerate(terms):
            if s in tid:
                api('PUT', f'wc/v3/products/attributes/{aid}/terms/{tid[s]}', json={'menu_order': i})
            else:
                api('POST', f'wc/v3/products/attributes/{aid}/terms', json={'name': n, 'slug': s, 'menu_order': i})
        st['atribut'][slug] = aid
    cats = {c['name']: c['id'] for c in api('GET', 'wc/v3/products/categories', params={'per_page': 100})}
    for n in ('Motivation', 'Office', 'Gym'):
        st['kategori'][n] = cats.get(n) or api('POST', 'wc/v3/products/categories', json={'name': n})['id']
    simpan(); print('atribut', st['atribut'], 'kategori', st['kategori'])


def media(src, name, alt, caption=''):
    if src in st['media']:
        return st['media'][src]
    with open(IMG + src, 'rb') as f:
        data = f.read()
    r = api('POST', 'wp/v2/media', data=data, headers={'Content-Disposition': f'attachment; filename="{name}"',
                                                       'Content-Type': mimetypes.guess_type(name)[0] or 'image/webp'})
    api('POST', f'wp/v2/media/{r["id"]}', json={'alt_text': alt, 'title': alt, 'caption': caption})
    st['media'][src] = r['id']; simpan()
    print('  media', r['id'], name, r.get('source_url', '')[-60:])
    return r['id']


def senarai_produk():
    """Baca $list daripada setup.php supaya teks sama dengan demo."""
    php = open(R + 'persediaan/setup.php').read()
    blok = php[php.index('$list   = array('):php.index('$ids = array();')]
    rows = re.findall(r"array\( '([^']+)', '([^']+)', array\(([^)]*)\), '([^']+)', (true|false),\s*'((?:[^'\\]|\\.)*)',\s*'((?:[^'\\]|\\.)*)' \)", blok)
    out = []
    for slug, name, cats, kind, pick, words, about in rows:
        out.append(dict(slug=slug, name=name, cats=re.findall(r"'([^']+)'", cats), kind=kind, pick=pick == 'true', words=words, about=about))
    assert len(out) == 8, len(out)
    return out


ATTR_MAP = {'its-not-luck': ('black', 'bold-capitals'), 'do-it-for-future-you': ('black', 'bold-capitals'),
            'courage-definition': ('cream', 'definition'), 'hope-is-a-small-light': ('white', 'script-and-capitals'),
            'circle-back-never': ('cream', 'bold-capitals'), 'start-where-you-are': ('black', 'bold-capitals'),
            'ambition-definition': ('black', 'definition'), 'show-up-early-manifesto': ('white', 'bold-capitals')}
PRICES = [('8x10', '27.90'), ('11x14', '29.90'), ('16x20', '34.90'), ('18x24', '37.90'), ('24x36', '49.90')]
ORDER = list(ATTR_MAP)


def produk():
    a = st['atribut']
    for p in senarai_produk():
        s, n = p['slug'], p['name']
        print(s)
        main = media(f'{s}-mockup.webp', f'{s}-poster-framed.webp', f'{n} poster shown in a frame')
        gal = [media(f'{s}-flat.webp', f'{s}-poster-design.webp', f'Full view of the {n} poster design')]
        for k in range(2, 8):
            if os.path.exists(IMG + f'{s}-mockup-{k}.webp'):
                v = 'close view' if k <= 4 else 'room view'
                gal.append(media(f'{s}-mockup-{k}.webp', f'{s}-poster-framed-{k}.webp', f'{n} poster in a frame, {v} {k - 1 if k <= 4 else k - 4}'))
        if os.path.exists(IMG + f'{s}-saiz.webp'):
            gal.append(media(f'{s}-saiz.webp', f'{s}-poster-sizes.webp', f'All five sizes of the {n} poster, shown to scale'))
        for z, _ in PRICES:
            if os.path.exists(IMG + f'{s}-saiz-{z}.webp'):
                media(f'{s}-saiz-{z}.webp', f'{s}-poster-size-{z}.webp', f'{n} poster at {z.replace("x", "×")} inches')
        col, let = ATTR_MAP[s]
        body = {
            'name': n.replace("\\'", "'"), 'slug': s, 'type': 'variable', 'status': 'publish', 'catalog_visibility': 'visible',
            'featured': p['pick'], 'menu_order': ORDER.index(s), 'reviews_allowed': False,
            'short_description': p['about'].replace("\\'", "'") + ' Digital download or matte print, made to order.',
            'description': p['about'].replace("\\'", "'") + '\n\n' + p['words'].replace("\\'", "'"),
            'categories': [{'id': st['kategori'][c]} for c in p['cats']],
            'images': [{'id': i} for i in [main] + gal],
            'attributes': [
                {'id': a['format'], 'position': 0, 'visible': False, 'variation': True, 'options': ['Digital download', 'Unframed print']},
                {'id': a['size'], 'position': 1, 'visible': False, 'variation': True,
                 'options': ['5 files, 8×10 to 24×36 in', '8×10 in', '11×14 in', '16×20 in', '18×24 in', '24×36 in']},
                {'id': a['colour'], 'position': 2, 'visible': False, 'variation': False, 'options': [col.capitalize()]},
                {'id': a['lettering'], 'position': 3, 'visible': False, 'variation': False,
                 'options': [dict(zip(['bold-capitals', 'definition', 'script-and-capitals'], ['Bold capitals', 'Definition', 'Script and capitals']))[let]]},
            ],
            'meta_data': [{'key': '_f11_kind', 'value': p['kind']}, {'key': '_f11_words', 'value': p['words'].replace("\\'", "'")}],
        }
        pid = st['produk'].get(s)
        if pid:
            api('PUT', f'wc/v3/products/{pid}', json=body)
        else:
            pid = api('POST', 'wc/v3/products', json=body)['id']
            st['produk'][s] = pid; simpan()
            want = [('Digital download', '5 files, 8×10 to 24×36 in', '9.90', True)] + \
                   [('Unframed print', z.replace('x', '×') + ' in', pr, False) for z, pr in PRICES]
            create = [{'regular_price': pr, 'status': 'publish', 'virtual': d, 'downloadable': d,
                       'attributes': [{'id': a['format'], 'option': f}, {'id': a['size'], 'option': sz}]} for f, sz, pr, d in want]
            r = api('POST', f'wc/v3/products/{pid}/variations/batch', json={'create': create})
            print('  variasi', len([x for x in r['create'] if 'id' in x and x['id']]), [x.get('error') for x in r['create'] if x.get('error')])
    first = st['produk']['its-not-luck']
    api('PUT', f'wc/v3/products/{first}', json={'cross_sell_ids': [st['produk'][x] for x in ('do-it-for-future-you', 'start-where-you-are', 'show-up-early-manifesto', 'courage-definition')]})
    print('produk', len(st['produk']))


INFO = [('about', 'Our studio'), ('contact', 'Contact us'), ('track-order', 'Track your order'), ('shipping-and-delivery', 'Shipping and delivery'),
        ('returns-and-replacements', 'Returns and replacements'), ('faq', 'Frequently asked questions'), ('size-guide', 'Size guide'),
        ('how-to-print', 'How to print a download'), ('license', 'Personal use license'), ('privacy', 'Privacy policy'),
        ('terms', 'Terms of sale'), ('accessibility', 'Accessibility')]


def halaman_by_slug(slug):
    r = api('GET', 'wp/v2/pages', params={'slug': slug, 'status': 'publish,draft,private', 'context': 'edit'})
    return r[0]['id'] if r else None


def halaman():
    for slug, title in INFO:
        html = open(CONTENT + slug + '.html').read()
        lead = ''
        m = re.match(r'^<!--\s*lead:\s*(.+?)\s*-->\s*', html, re.S)
        if m:
            lead, html = m.group(1), html[m.end():]
        body = {'slug': slug, 'title': title, 'excerpt': lead, 'status': 'publish', 'comment_status': 'closed', 'ping_status': 'closed',
                'content': '<!-- wp:html -->\n' + html.strip() + '\n<!-- /wp:html -->'}
        pid = halaman_by_slug(slug)
        pid = api('POST', f'wp/v2/pages/{pid}' if pid else 'wp/v2/pages', json=body)['id']
        st['halaman'][slug] = pid
    for slug, title in (('downloads', 'Your downloads'), ('home', 'Home')):
        pid = halaman_by_slug(slug) or api('POST', 'wp/v2/pages', json={'slug': slug, 'title': title, 'status': 'publish', 'content': '',
                                                                        'comment_status': 'closed', 'ping_status': 'closed'})['id']
        st['halaman'][slug] = pid
    # Troli + checkout: kandungan blok dijana semula daripada setup_pages.php oleh trolicheckout.php (lihat fail .json).
    tc = json.load(open('os.path.dirname(os.path.abspath(__file__)) + '/troli_checkout.json''))
    api('POST', 'wp/v2/pages/9', json={'content': tc['cart'], 'title': 'Your cart'})
    api('POST', 'wp/v2/pages/10', json={'content': tc['checkout'], 'title': 'Checkout'})
    api('POST', 'wp/v2/settings', json={'show_on_front': 'page', 'page_on_front': st['halaman']['home'], 'page_for_privacy_policy': st['halaman']['privacy']})
    api('POST', 'wc/v3/settings/advanced/woocommerce_terms_page_id', json={'value': str(st['halaman']['terms'])})
    simpan(); print('halaman', st['halaman'])


def tema():
    """Selepas tema kedai-fable11 aktif: tetapan tema, medan checkout, kaedah pos."""
    hero = st['media']['start-where-you-are-mockup-7.webp']
    api('POST', 'wp/v2/settings', json={'f11_eta_days': {'unframed': [4, 8], 'framed': [6, 11], 'intl': [12, 37]}, 'f11_hero_image': hero,
                                        'woocommerce_checkout_phone_field': 'hidden', 'woocommerce_checkout_company_field': 'hidden',
                                        'woocommerce_checkout_address_2_field': 'optional', 'woocommerce_enable_order_comments': 'no'})
    zones = api('GET', 'wc/v3/shipping/zones')
    us = next((z['id'] for z in zones if z['name'] == 'United States'), None)
    if not us:
        us = api('POST', 'wc/v3/shipping/zones', json={'name': 'United States', 'order': 0})['id']
        api('PUT', f'wc/v3/shipping/zones/{us}/locations', json=[{'code': 'US', 'type': 'country'}])
    for z in (us, 0):
        if not any(m['method_id'] == 'f11_table' for m in api('GET', f'wc/v3/shipping/zones/{z}/methods')):
            api('POST', f'wc/v3/shipping/zones/{z}/methods', json={'method_id': 'f11_table'})
    print('tema: tetapan + pos ok; zon', us)


if __name__ == '__main__':
    for step in (sys.argv[1:] or ['semua']):
        if step == 'semua':
            tetapan(); atribut(); produk(); halaman()
        else:
            {'tetapan': tetapan, 'atribut': atribut, 'produk': produk, 'halaman': halaman, 'tema': tema}[step]()
