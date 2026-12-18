"""Fail cetak (paip.py langkah cetak): PNG render -> JPG +9 px bleed warna latar, 300 dpi, sRGB, q95.
guna: bleed.py <png_dir> <out_dir> <bg_hex> <design_id>"""
import sys,os,glob,json
from PIL import Image,ImageCms
Image.MAX_IMAGE_PIXELS=None
src,out,bg,did=sys.argv[1:5]
T={'4x5_8x10':(2400,3000,'8x10'),'11x14':(3300,4200,'11x14'),'4x5_16x20':(4800,6000,'16x20'),'3x4':(5400,7200,'18x24'),'2x3':(7200,10800,'24x36')}
icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
os.makedirs(out,exist_ok=True); man=[]
for f in sorted(glob.glob(f'{src}/{did}_*.png')):
    im=Image.open(f).convert('RGB'); c=im.getpixel((0,0)) if bg=='auto' else tuple(int(bg.lstrip('#')[i:i+2],16) for i in (0,2,4)); n=os.path.basename(f)[:-4]; key=n.split('_',1)[1].rsplit('_',1)[0]; W,H,sz=T[key]
    if im.size==(W+18,H+18):
        o=f'{out}/{n.rsplit("_",1)[0]}_{W+18}x{H+18}.jpg'; im.save(o,quality=95,dpi=(300,300),icc_profile=icc); man.append({'id':f'{did}_{sz}','fail':o,'saiz':sz,'bp':'282/450'}); continue
    assert abs(im.width-W)<=2 and abs(im.height-H)<=2,(f,im.size)
    e=Image.new('RGB',(W+18,H+18),c); e.paste(im,(9+(W-im.width)//2,9+(H-im.height)//2))
    o=f'{out}/{n.rsplit("_",1)[0]}_{W+18}x{H+18}.jpg'; e.save(o,quality=95,dpi=(300,300),icc_profile=icc)
    man.append({'id':f'{did}_{sz}','fail':o,'saiz':sz,'bp':'282/450'})
json.dump(man,open(f'{out}/manifest-cetak.json','w'),indent=1); print(did,len(man))
