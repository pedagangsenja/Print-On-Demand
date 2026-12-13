import re, os, glob
OUT='/tmp/statik/out'; os.chdir(OUT)
KEEP={150,200,580,600,1024}
def wof(u):
    m=re.search(r'-(\d+)x(\d+)\.\w+$',u); return int(m.group(1)) if m else 99999
def fix_img(tag):
    m=re.search(r'\ssrcset="([^"]*)"',tag)
    if not m: return tag
    cands=[c.strip().split(' ') for c in m.group(1).split(',') if c.strip()]
    keep=[c for c in cands if wof(c[0]) in KEEP] or [min(cands,key=lambda c:wof(c[0]))]
    tag=tag.replace(m.group(0),' srcset="'+', '.join(' '.join(c) for c in keep)+'"')
    best=max(keep,key=lambda c:wof(c[0]) if wof(c[0])<=768 else -1)
    s=re.search(r'\ssrc="([^"]*)"',tag)
    if s and wof(s.group(1)) not in KEEP: tag=tag.replace(s.group(0),' src="'+best[0]+'"')
    return tag
CSS=open('/tmp/statik/skrip/statik.css').read(); JS=open('/tmp/statik/skrip/statik.js').read()
BAR=('<div class="statik-bar" role="note"><strong>Versi statik (pratonton pantas).</strong> '
     '<strong>Troli dan checkout tidak berfungsi</strong> di sini.<span class="statik-l"> Halaman lain semua boleh dibuka.</span> '
     '<a href="cart.html">Gambar troli</a> · <a href="checkout.html">Gambar checkout</a></div>')
SEARCH=('<meta name="claude:search" content="Static preview of the Wallmotto typography poster shop: home, shop, '
        'eight product pages, about and help pages, opened as plain HTML so it loads fast. Browse the pages and '
        'product galleries; cart and checkout are shown as screenshots only. A clean white storefront in the style '
        'of an online wall art store.">')
def proses(h, f):
    h=re.sub(r'<img\b[^>]*>',lambda m:fix_img(m.group(0)),h)
    h=re.sub(r'href="https://www\.pinterest\.com/pin/create/[^"]*"','href="#statik-off"',h)
    h=h.replace('</head>','<style>'+CSS+'</style><script>'+JS+'</script></head>',1)
    h=re.sub(r'(<body[^>]*>)',lambda m:m.group(1)+BAR,h,count=1)
    if f=='index.html': h=re.sub(r'(</title>)',r'\1'+SEARCH,h,count=1)
    return h
pages=[f for f in glob.glob('*.html') if f not in ('cart.html','checkout.html')]
src={f:open(f).read() for f in pages}
def ganti_utama(h, inner):
    """Ganti <div class="f11-doc__main" id="main">...</div> (div seimbang). Gagal kuat jika tiada: sejak v0.8.0 blok ini <div>, bukan <main>."""
    a='<div class="f11-doc__main" id="main">'; i=h.find(a)
    assert i>=0 and h.count(a)==1, 'blok utama templat about.html tidak dijumpai'
    d=0
    for m in re.finditer(r'<(/?)div\b',h[i:]):
        d+=-1 if m.group(1) else 1
        if d==0:
            j=i+h[i:].find('>',m.start())+1; return h[:i]+inner+h[j:]
    raise AssertionError('div utama tidak ditutup')
# troli + checkout dari templat about.html
tpl=src['about.html']
def gambar(n, judul, ket):
    return (f'<figure class="statik-shot"><figcaption>{ket}</figcaption><picture>'
            f'<source media="(min-width:760px)" srcset="statik/desktop-{n}.webp">'
            f'<img src="statik/telefon-{n}.webp" alt="{judul}" loading="lazy" decoding="async"></picture></figure>')
for f,judul,body in [
  ('cart.html','Your cart', gambar('laci','Drawer after Add to cart','1. Selepas tekan Add to cart: laci troli muncul.')+gambar('troli','Cart page','2. Halaman troli (contoh: 1 cetakan + 1 digital, jumlah $34.37).')),
  ('checkout.html','Checkout', gambar('checkout','Checkout page','Halaman checkout (Test payment sahaja dalam demo).'))]:
    inner=(f'<div class="f11-doc__main" id="main"><div class="statik-page"><h1>{judul}</h1>'
           '<p class="statik-note"><strong>Ini gambar sahaja.</strong> Troli dan checkout tidak berfungsi dalam versi statik. '
           'Gambar ini diambil dari demo WordPress yang sama, telefon dan desktop. Untuk cuba beli, guna demo Playground.</p>'
           + body + '<p><a href="shop.html">Kembali ke kedai</a></p></div></div>')
    h=ganti_utama(tpl,inner)
    h=h.replace('<a href="index.html">Home</a> / <span>Our studio</span>','<a href="index.html">Home</a> / <span>'+judul+'</span>',1)
    h=re.sub(r'<title>.*?</title>',f'<title>{judul} (gambar) &#8211; Wallmotto</title>',h,count=1,flags=re.S)
    assert h.count(' aria-current="page">Our studio<')==1, f+': tanda halaman semasa templat About tidak dijumpai'
    h=h.replace(' aria-current="page">Our studio<','>Our studio<')  # troli/checkout bukan halaman About: tiada item menu sisi yang semasa
    assert 'statik-shot' in h and 'Our studio</h1>' not in h and 'aria-current="page">Our studio' not in h and f'<span>{judul}</span>' in h, f+': isi halaman bukan gambar troli/checkout'
    src[f]=h
for f,h in src.items(): open(f,'w').write(proses(h,f))
# buang aset yang tidak dirujuk
ref=set()
for f in src:
    h=open(f).read()
    for u in re.findall(r'(?:src|href)="([^"#?]+)',h): ref.add(os.path.normpath(u))
    for s in re.findall(r'srcset="([^"]*)"',h):
        for c in s.split(','): ref.add(os.path.normpath(c.strip().split(' ')[0]))
    for u in re.findall(r"href='([^'#?]+)",h): ref.add(os.path.normpath(u))
    for u in re.findall(r'url\(\s*[\'"]?([^\'")?#]+)',h): ref.add(os.path.normpath(u))
for c in glob.glob('wp-content/**/*.css',recursive=True):
    for u in re.findall(r'url\(\s*[\'"]?([^\'")?#]+)',open(c).read()):
        if not u.startswith('data:'): ref.add(os.path.normpath(os.path.join(os.path.dirname(c),u)))
n=0
for p in glob.glob('wp-content/**/*',recursive=True):
    if os.path.isfile(p) and os.path.normpath(p) not in ref: os.remove(p); n+=1
missing=[r for r in ref if not r.startswith(('http','mailto','tel','data')) and not os.path.exists(r) and '.' in os.path.basename(r)]
print('dibuang',n,'hilang',missing[:20])
