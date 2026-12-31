"""Muat naik fail induk ke kedai dan tukar variasi digital supaya JPG + ZIP dijana selepas bayaran.
guna: naik_induk.py <folder induk> naik|pasang <slug>=<produk>/<variasi> ...
'naik' = fail induk sahaja. 'pasang' = tukar alamat muat turun variasi (id muat turun kekal; sandaran ditulis dahulu ke <folder induk>/../sandaran-var/)."""
import sys,os,json,hashlib,subprocess,glob,time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import giliran  # noqa: E402  giliran antara thread
A=os.environ['WP_USER']+':'+os.environ['WP_APP_PASSWORD'];B=os.environ['WP_URL'].rstrip('/')+'/wp-json/'
def api(m,p,badan=None,fail=None):
    a=['curl','-s','-m','180','-u',A,'-X',m,B+p]
    if fail: a+=['-H','Content-Type: application/octet-stream','-H','X-Sha256: '+hashlib.sha256(open(fail,'rb').read()).hexdigest(),'--data-binary','@'+fail]
    elif badan is not None: a+=['-H','Content-Type: application/json','--data-binary','@-']
    giliran.ambil(); time.sleep(max(float(os.environ.get('JEDA_KEDAI','1.5')),api.rehat)); t=time.time()
    o=subprocess.run(a,input=json.dumps(badan) if badan is not None else None,capture_output=True,text=True).stdout; giliran.siap(); api.rehat=min(60,2*(time.time()-t))
    if 'Bot Verification' in o: giliran.tanda_sekat(); sys.exit('BERHENTI: Hostinger menyekat (Bot Verification). Tunggu sekurang-kurangnya 30 minit.')
    return json.loads(o)
api.rehat=0  # rehat 2 x masa permintaan tadi: pelayan sibuk paling banyak 1/3 masa
def satu(s): return api('GET','f11/v1/digital?slug='+s)['design'][s]  # satu design sahaja, sha256 penuh (tema v0.11.82)
def naik(F,s):
    fs=sorted(glob.glob(f'{F}/{s}/*'),key=lambda f:f.endswith('.json'))  # rekod.json terakhir
    for f in fs:
        r=api('PUT',f'f11/v1/digital/{s}/{os.path.basename(f)}',fail=f)
        assert r.get('bait')==os.path.getsize(f),(f,r)
    rosak=satu(s)['rosak']; print(s,'naik',len(fs),'fail; rosak:',rosak,flush=True); assert not rosak,(s,rosak)
def pasang(F,s,p,v):
    url={os.path.basename(u):u for u in satu(s)['url']}
    lama=api('GET',f'wc/v3/products/{p}/variations/{v}'); os.makedirs(f'{F}/../sandaran-var',exist_ok=True)
    json.dump(lama,open(f'{F}/../sandaran-var/var-{v}.json','w'),ensure_ascii=False)
    dl=[]
    for d in lama['downloads']:
        n=os.path.basename(d['file'])
        if n.endswith('.pdf'): dl.append(d); continue
        c=[u for k,u in url.items() if (k.endswith('.zip') and n.endswith('.zip')) or (k.endswith('.jpg') and k[len(s)+1:-4] in n)]
        assert len(c)==1,(n,c); dl.append(dict(d,file=c[0]))
    assert len(dl)==9 and len({d['file'] for d in dl})==9
    r=api('PUT',f'wc/v3/products/{p}/variations/{v}',{'downloads':dl})
    ok=[(d['id'],d['name'],d['file']) for d in r.get('downloads',[])]==[(d['id'],d['name'],d['file']) for d in dl]
    print(s,'pasang',ok,r.get('price'),r.get('message',''),flush=True); assert ok
if __name__=='__main__':
    for x in sys.argv[3:]:
        s,_,pv=x.partition('=')
        naik(sys.argv[1],s) if sys.argv[2]=='naik' else pasang(sys.argv[1],s,*pv.split('/'))
