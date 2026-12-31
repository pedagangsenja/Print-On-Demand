"""Printify 1 (18 Dis 2026): 8 produk demo Wallmotto -> kedai Printify (saluran WooCommerce) + SKU variasi Woo.
Peraturan: K5c/K10b = 8x10-18x24 AS Today's Graphics (234); 24x36 + luar AS Printify Choice (99). Blueprint 282 poster matte.
Setiap design = 2 produk Printify TIDAK diterbit (TG + Choice, 5 saiz). Woo SKU: 8x10-18x24 = SKU TG, 24x36 = SKU Choice.
Fail cetak: /mnt/project-files/printify/cetak/<ID>/ (+9 px bleed = placeholder TG); Choice = potong bleed (inci x 300 tepat).
guna: python3 printify_bina.py potong|muat|cipta|sku|semak   (keadaan: /mnt/project-files/printify/keadaan.json)
Token: PRINTIFY_API_TOKEN, WP_URL/WP_USER/WP_APP_PASSWORD (persekitaran)."""
import os,sys,json,glob,base64,threading,urllib.request,urllib.error,time
from PIL import Image,ImageCms
Image.MAX_IMAGE_PIXELS=None
SHOP=30179103; BP=282; TG=234; CH=99
ROOT='/mnt/project-files/printify'; KEAD=f'{ROOT}/keadaan.json'
D={'its-not-luck':('SD026-S01',28),'do-it-for-future-you':('SD013F02-S03',49),'courage-definition':('SD018-S01',70),
   'hope-is-a-small-light':('SD027-S02',91),'circle-back-never':('SD019-S01',112),'start-where-you-are':('SD013F02-S04',133),
   'ambition-definition':('SD022-S03',154),'show-up-early-manifesto':('SD024-S02',175)}
SZ={'8x10':('4x5_8x10',114557,2790),'11x14':('11x14',43135,2990),'16x20':('4x5_16x20',43141,3490),'18x24':('3x4',43144,3790),'24x36':('2x3',43150,4990)}
WOO_SZ={'8×10 in':'8x10','11×14 in':'11x14','16×20 in':'16x20','18×24 in':'18x24','24×36 in':'24x36'}
UA={'User-Agent':'curl/8'}
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import giliran  # noqa: E402  giliran antara thread
class Giliran:
    """Satu permintaan ke wallmotto.com pada satu masa + jeda (Hostinger menyekat laman 31 Dis 2026 kerana muat naik selari). Printify tidak terjejas."""
    kunci,akhir,mula,rehat,JEDA=threading.Lock(),0.0,0.0,0.0,float(os.environ.get('JEDA_KEDAI','1.5'))  # rehat = 2 x masa permintaan tadi: pelayan sibuk paling banyak 1/3 masa
    def __enter__(s):
        s.kunci.acquire()
        try: giliran.ambil(); time.sleep(max(0,Giliran.akhir+max(s.JEDA,Giliran.rehat)-time.time())); Giliran.mula=time.time()
        except BaseException: s.kunci.release(); raise
    def __exit__(s,*_):
        Giliran.akhir=time.time(); Giliran.rehat=min(60,2*(Giliran.akhir-Giliran.mula)); giliran.siap(); s.kunci.release()
def disekat(kod,badan):
    """Halaman captcha Hostinger = pelayan terbeban. Hentikan SEMUA kerja; jangan ulang dan jangan pintas."""
    if kod==403 and 'Bot Verification' in badan:
        print('BERHENTI: Hostinger menyekat (Bot Verification). Tunggu sekurang-kurangnya 30 minit.',file=sys.stderr,flush=True); giliran.tanda_sekat(); os._exit(3)
def req(url,data=None,method=None,auth=None):
    h=dict(UA,**({'Content-Type':'application/json'} if data is not None else {}))
    if auth: h['Authorization']=auth
    r=urllib.request.Request(url,data=json.dumps(data).encode() if data is not None else None,headers=h,method=method)
    for i in range(4):
        try:
            with urllib.request.urlopen(r,timeout=300) as f: return json.loads(f.read() or b'null')
        except urllib.error.HTTPError as e:
            b=e.read().decode()[:600]; disekat(e.code,b)
            if e.code in (429,500,502,503) and i<3: time.sleep(5*(i+1)); continue
            sys.exit(f'HTTP {e.code} {url}: {b}')
def pf(path,data=None,method=None): return req('https://api.printify.com/v1/'+path,data,method,'Bearer '+os.environ['PRINTIFY_API_TOKEN'])
def woo(path,data=None,method=None):
    a='Basic '+base64.b64encode(f"{os.environ['WP_USER']}:{os.environ['WP_APP_PASSWORD']}".encode()).decode()
    with Giliran(): return req(os.environ['WP_URL'].rstrip('/')+'/wp-json/wc/v3/'+path,data,method,a)
def muat_k(): return json.load(open(KEAD)) if os.path.exists(KEAD) else {}
def simpan_k(k): json.dump(k,open(KEAD,'w'),indent=1,ensure_ascii=False)
def fail(did,sz,pp):
    d=f'{ROOT}/cetak/{did}' if pp==TG else f'{ROOT}/cetak-choice/{did}'
    return glob.glob(f'{d}/{did}_{SZ[sz][0]}_*.jpg')[0]
def potong():
    icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes(); man=[]
    for did,_ in D.values():
        os.makedirs(f'{ROOT}/cetak-choice/{did}',exist_ok=True)
        for sz in SZ:
            im=Image.open(fail(did,sz,TG)); W,H=im.width-18,im.height-18
            o=f'{ROOT}/cetak-choice/{did}/{did}_{SZ[sz][0]}_{W}x{H}.jpg'
            im.crop((9,9,9+W,9+H)).save(o,quality=95,dpi=(300,300),icc_profile=icc); man.append({'id':f'{did}_{sz}','fail':o,'saiz':sz,'bp':'282/99'})
    json.dump(man,open(f'{ROOT}/cetak-choice/manifest-cetak-choice.json','w'),indent=1); print('potong',len(man))
def muat():
    k=muat_k(); u=k.setdefault('imej',{})
    for did,_ in D.values():
        for sz in SZ:
            for pp in (TG,CH):
                f=fail(did,sz,pp); n=os.path.basename(f)
                if n in u: continue
                r=pf('uploads/images.json',{'file_name':n,'contents':base64.b64encode(open(f,'rb').read()).decode()})
                u[n]={'id':r['id'],'w':r['width'],'h':r['height']}; simpan_k(k); print('muat',n,r['id'],r['width'],r['height'])
def cipta():
    k=muat_k(); p=k.setdefault('produk',{})
    for slug,(did,wid) in D.items():
        nama=woo(f'products/{wid}')['name']
        for pp,lab in ((TG,'US · Today\'s Graphics'),(CH,'Intl + 24x36 · Printify Choice')):
            key=f'{slug}|{pp}'
            if key in p: continue
            areas=[]
            for sz,(_,vid,_) in SZ.items():
                im=k['imej'][os.path.basename(fail(did,sz,pp))]
                areas.append({'variant_ids':[vid],'placeholders':[{'position':'front','images':[{'id':im['id'],'x':0.5,'y':0.5,'scale':1,'angle':0}]}]})
            body={'title':f'{nama} [{did}] ({lab})','description':f'Wallmotto {nama}. Woo produk {wid}. Jangan terbit dari Printify (produk Woo sudah wujud).',
                  'blueprint_id':BP,'print_provider_id':pp,'variants':[{'id':vid,'price':c,'is_enabled':True} for _,vid,c in SZ.values()],'print_areas':areas}
            r=pf(f'shops/{SHOP}/products.json',body); r=pf(f"shops/{SHOP}/products/{r['id']}.json")  # SKU kosong dalam respons cipta; baca semula
            assert all(v['sku'] for v in r['variants'] if v['is_enabled']),key
            p[key]={'id':r['id'],'sku':{v['id']:v['sku'] for v in r['variants'] if v['is_enabled']}}
            simpan_k(k); print('cipta',key,r['id'])
def sku():
    k=muat_k()
    for key,p in k['produk'].items():  # SKU sebenar dari Printify (respons cipta kosong)
        r=pf(f"shops/{SHOP}/products/{p['id']}.json"); p['sku']={str(v['id']):v['sku'] for v in r['variants'] if v['is_enabled']}; assert all(p['sku'].values()),key
    vm={v:s for s,(_,v,_) in SZ.items()}; out=k.setdefault('woo_sku',{})
    for slug,(did,wid) in D.items():
        tg={vm[int(v)]:s for v,s in k['produk'][f'{slug}|{TG}']['sku'].items() if int(v) in vm}
        ch={vm[int(v)]:s for v,s in k['produk'][f'{slug}|{CH}']['sku'].items() if int(v) in vm}
        upd=[]
        for v in woo(f'products/{wid}/variations?per_page=20'):
            a={x['name']:x['option'] for x in v['attributes']}
            if a.get('Format')!='Unframed print': continue
            sz=WOO_SZ[a['Size']]; s=ch[sz] if sz=='24x36' else tg[sz]
            upd.append({'id':v['id'],'sku':s}); out[f'{slug}|{sz}']={'woo_variasi':v['id'],'sku':s,'pembekal':'Printify Choice' if sz=='24x36' else "Today's Graphics",'sku_choice':ch[sz]}
        r=woo(f'products/{wid}/variations/batch',{'update':upd})
        bad=[x for x in r.get('update',[]) if 'error' in x]; print(slug,len(upd),'ralat' if bad else 'ok',bad[:1])
    simpan_k(k)
def semak():
    k=muat_k(); n=0
    for slug,(did,wid) in D.items():
        for v in woo(f'products/{wid}/variations?per_page=20'):
            a={x['name']:x['option'] for x in v['attributes']}
            if a.get('Format')!='Unframed print': continue
            e=k['woo_sku'][f"{slug}|{WOO_SZ[a['Size']]}"]; ok=v['sku']==e['sku']; n+=ok
            if not ok: print('BEZA',slug,a['Size'],v['sku'],e['sku'])
    for key,p in k['produk'].items():
        r=pf(f"shops/{SHOP}/products/{p['id']}.json"); assert {str(v['id']):v['sku'] for v in r['variants'] if v['is_enabled']}=={str(a):b for a,b in p['sku'].items()},key
    print('SKU Woo sepadan',n,'/ 40; produk Printify',len(k['produk']))
if __name__=='__main__': globals()[sys.argv[1]]()
