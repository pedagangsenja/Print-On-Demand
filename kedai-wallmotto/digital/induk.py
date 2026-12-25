"""PNG enjin -> fail induk tanpa kehilangan + rekod.json. guna: induk.py <slug> <folder keluar>"""
import sys,os,json,hashlib,glob,zipfile
slug,OUT=sys.argv[1],sys.argv[2]
src=open('/mnt/project-files/digital-nilai/skrip/akhir.py').read().rsplit('main(sys.argv[1])',1)[0]
exec(src)
from PIL import ImageChops
sd,sub,m=D[slug]; c='dark' if m=='d' else 'light'; o=f'{OUT}/{slug}'; os.makedirs(o,exist_ok=True)
rek={'design':slug,'enjin':'enjin-7-nisbah','fail':{},'zip':f'{slug}-all-7-files.zip','panduan':'2026/12/Wallmotto-print-guide.pdf'}
for k,(w,h,suf) in SZ.items():
    nama=f'{slug}-{suf}.jpg'
    if slug=='ambition-definition':  # bertekstur: PNG lebih besar daripada JPG jualan, simpan JPG jualan yang lulus QC
        f=f'{k.lower()}.jpg'; open(f'{o}/{f}','wb').write(open(f'/tmp/u/z/{slug}/{slug}-{c}-{suf}.jpg','rb').read())
    else:
        im=Image.open(cari(sd,sub,k)).convert('RGB'); im,_=pas(im,w,h,im.getpixel((3,3))); f=f'{k.lower()}.png'
        cl=im.getcolors(256)
        if cl:
            a=np.asarray(im).astype(np.uint32); v=(a[...,0]<<16)|(a[...,1]<<8)|a[...,2]
            pal=np.array(sorted(r<<16|g<<8|b for _,(r,g,b) in cl),np.uint32); q=Image.fromarray(np.searchsorted(pal,v).astype(np.uint8),'P')
            q.putpalette([int(x) for p in pal for x in(p>>16,p>>8&255,p&255)]); q.save(f'{o}/{f}',compress_level=9)
        else: im.save(f'{o}/{f}',compress_level=9)
        assert ImageChops.difference(Image.open(f'{o}/{f}').convert('RGB'),im).getbbox() is None,f
    b=open(f'{o}/{f}','rb').read(); rek['fail'][nama]=dict(induk=f,sha256=hashlib.sha256(b).hexdigest(),w=w,h=h)
json.dump(rek,open(f'{o}/rekod.json','w'),indent=1)
print(slug,sum(os.path.getsize(x) for x in glob.glob(o+'/*'))//1000,'KB',flush=True)
