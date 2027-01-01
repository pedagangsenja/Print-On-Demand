"""tukar1.py semak | tukar | undur: gambar kedua circle-back-never v4 (733) -> v5 (kertas dicerahkan)"""
import os,json,sys,base64,urllib.request
from PIL import Image
A=base64.b64encode((os.environ['WP_USER']+':'+os.environ['WP_APP_PASSWORD']).encode()).decode()
D='/mnt/project-files/kedai-web/kertas-29dis/';S='circle-back-never';G=S+'-poster-framed-v5-2';LAMA=733
def api(m,p,body=None,h=None):
    d=body if isinstance(body,bytes) else json.dumps(body).encode() if body is not None else None
    r=urllib.request.Request('https://wallmotto.com/wp-json'+p,method=m,data=d,headers={'Authorization':'Basic '+A,'Content-Type':'application/json','User-Agent':'wallmotto-tools',**(h or {})})
    return json.load(urllib.request.urlopen(r,timeout=120))
p=api('GET',f'/wc/v3/products?slug={S}')[0];kini=[x['id'] for x in p['images']];o=api('GET',f'/wp/v2/media/{LAMA}?context=edit&_fields=id,slug,alt_text,title,source_url')
print(p['id'],p['status'],kini,o['slug'],o['alt_text'],o['source_url'])
k=sys.argv[1]
if k=='semak':
    json.dump(p,open(D+'produk-sebelum.json','w'),ensure_ascii=False)
    r=urllib.request.Request(o['source_url'],headers={'User-Agent':'wallmotto-tools'});open(D+'lama.webp','wb').write(urllib.request.urlopen(r,timeout=60).read())
    Image.open('/mnt/project-files/mockup-ai/audit-perempuan-28dis/laman/circle-back-never-2.png').convert('RGB').resize((1536,1536),Image.LANCZOS).save(D+G+'.webp','WEBP',quality=82,method=6)
    a,b=Image.open(D+'lama.webp').convert('RGB'),Image.open(D+G+'.webp').convert('RGB');print(a.size,b.size,os.path.getsize(D+'lama.webp'),os.path.getsize(D+G+'.webp'))
    w=Image.new('RGB',(1810,900),'white');w.paste(a.resize((900,900)),(0,0));w.paste(b.resize((900,900)),(910,0));w.save(D+'lama-baharu.jpg',quality=90);sys.exit()
r=api('GET',f'/wp/v2/media?slug={G}')
if k=='tukar':
    assert kini[1]==LAMA,'galeri sudah diubah'
    m=r[0] if r else api('POST',f"/wp/v2/media?post={p['id']}",open(D+G+'.webp','rb').read(),{'Content-Type':'image/webp','Content-Disposition':f'attachment; filename="{G}.webp"'})
    m=api('POST',f"/wp/v2/media/{m['id']}",{'alt_text':o['alt_text'],'title':o['title']['raw'],'post':p['id']});baru=m['id'];print('media',baru,m['source_url'],m['alt_text']);mahu=[baru if x==LAMA else x for x in kini]
else: mahu=[LAMA if r and x==r[0]['id'] else x for x in kini]
q=api('PUT',f"/wc/v3/products/{p['id']}",{'images':[{'id':x} for x in mahu]});d=[x['id'] for x in q['images']]
print(d,'OK' if d==mahu else 'SALAH',q['status'],api('POST',f"/wp/v2/product/{p['id']}",{'status':'publish'}).get('modified'))
