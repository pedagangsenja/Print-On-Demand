import re, os, urllib.request, urllib.parse, json, sys
H='http://127.0.0.1:9400'; OUT='/tmp/statik/out'; os.makedirs(OUT,exist_ok=True)
CK={'Cookie':'playground_auto_login_already_happened=1'}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=CK),timeout=60); return r.read()
def page_file(path,query):
    p=path.strip('/')
    if p=='' and not query: return 'index.html'
    if p=='shop':
        q=dict(urllib.parse.parse_qsl(query))
        if not q: return 'shop.html'
        if q=={'orderby':'date'}: return 'shop-new.html'
        if q=={'show':'digital'}: return 'shop-digital.html'
        if q=={'show':'picks'}: return 'shop-picks.html'
        return None
    if query: return None
    if p in ('cart','checkout'): return p+'.html'
    if re.match(r'^(wp-|feed|comments|my-account|xmlrpc)',p) or p.endswith('/feed'): return None
    if p.startswith('product/'): return 'p-'+p.split('/')[1]+'.html'
    if p.startswith('product-category/'): return 'c-'+p.split('/')[1]+'.html'
    if '/' in p: return None
    return p+'.html'
ASSET=re.compile(r'^/wp-content/|^/wp-includes/')
URLRE=re.compile(r'http://127\.0\.0\.1:9400(/[^"\'\s<>,)]*)?|http:\\/\\/127\.0\.0\.1:9400((?:\\/[^"\'\s<>,)\\]*)*)')
assets=set(); pages={}; queue=[('/','')]; seen=set()
DROP=[r'<script[^>]*id="sourcebuster-js-js"[^>]*></script>', r'<script[^>]*id="wc-order-attribution-js[^"]*"[^>]*>.*?</script>',
      r'<script type="speculationrules">.*?</script>', r'<script type="application/ld\+json">.*?</script>',
      r'<link rel=[\'"](?:alternate|EditURI|https://api\.w\.org/|shortlink|canonical|pingback|dns-prefetch|preconnect)[\'"][^>]*>',
      r'<meta name=[\'"]generator[\'"][^>]*>',
      r'<meta (?:property="(?:og|product):[^"]*"|name="twitter:[^"]*")[^>]*>']  # tag kongsi perlu URL penuh; tiada guna dalam artifact
while queue:
    path,query=queue.pop(0)
    f=page_file(path,query)
    if not f or f in seen or f in ('cart.html','checkout.html'): continue
    seen.add(f)
    html=get(H+path+('?'+query if query else '')).decode('utf-8')
    for d in DROP: html=re.sub(d,'',html,flags=re.S|re.I)
    def rep(m):
        if m.group(1) is not None or m.group(2) is None:
            raw=m.group(1) or '/'; esc=False
        else:
            raw=m.group(2).replace('\\/','/') or '/'; esc=True
        raw=raw.replace('&#038;','&').replace('&amp;','&')
        pu=urllib.parse.urlsplit(raw); path2=pu.path or '/'
        if ASSET.match(path2):
            assets.add(path2); out=path2.lstrip('/')
        else:
            pf=page_file(path2,pu.query)
            if pf:
                if pf not in seen and pf not in ('cart.html','checkout.html'): queue.append((path2,pu.query))
                out=pf+('#'+pu.fragment if pu.fragment else '')
            else:
                out='#statik-off'
        return out.replace('/','\\/') if esc else out
    html=URLRE.sub(rep,html)
    def rep_akar(m):  # pautan akar yang ditulis terus dalam kandungan halaman, cth. href="/faq/#change"
        pu=urllib.parse.urlsplit(m.group(2).replace('&#038;','&').replace('&amp;','&'))
        if ASSET.match(pu.path): assets.add(pu.path); return m.group(1)+pu.path.lstrip('/')+'"'
        pf=page_file(pu.path,pu.query)
        if not pf: return m.group(1)+'#statik-off"'
        if pf not in seen and pf not in ('cart.html','checkout.html'): queue.append((pu.path,pu.query))
        return m.group(1)+pf+('#'+pu.fragment if pu.fragment else '')+'"'
    html=re.sub(r'(\shref=")(/(?!/)[^"]*)"',rep_akar,html)
    pages[f]=html
for f,h in pages.items(): open(os.path.join(OUT,f),'w').write(h)
# aset + rujukan dalam CSS
cssref=re.compile(r'url\(\s*[\'"]?([^\'")]+)[\'"]?\s*\)')
done=set(); todo=list(assets)
while todo:
    a=todo.pop()
    if a in done: continue
    done.add(a)
    try: b=get(H+a)
    except Exception as e: print('GAGAL',a,e); continue
    dst=os.path.join(OUT,a.lstrip('/')); os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst,'wb').write(b)
    if a.endswith('.css'):
        for r in cssref.findall(b.decode('utf-8','ignore')):
            if r.startswith('data:') or r.startswith('http'): continue
            n=os.path.normpath(os.path.join(os.path.dirname(a),r.split('?')[0].split('#')[0]))
            todo.append(n)
print('halaman',len(pages),sorted(pages)); print('aset',len(done))
