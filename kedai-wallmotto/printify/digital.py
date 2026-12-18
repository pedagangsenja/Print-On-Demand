"""Sumber pek digital 8 produk: 4 fail = fail cetak Choice (inci x 300 tepat) + A 7016x9933 (render baharu).
Keluar: /mnt/project-files/kedai-web/laman-sebenar/cetak/<slug>/<slug>-<suffix>.jpg (q95, 300 dpi, sRGB)."""
import glob,os,shutil,json
from PIL import Image,ImageCms
Image.MAX_IMAGE_PIXELS=None
icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
D={'its-not-luck':'SD026-S01','do-it-for-future-you':'SD013F02-S03','courage-definition':'SD018-S01','hope-is-a-small-light':'SD027-S02','circle-back-never':'SD019-S01','start-where-you-are':'SD013F02-S04','ambition-definition':'SD022-S03','show-up-early-manifesto':'SD024-S02'}
SUF={'2x3':'2x3-ratio-up-to-24x36in','3x4':'3x4-ratio-up-to-18x24in','4x5_16x20':'4x5-ratio-up-to-16x20in','11x14':'11x14in'}
R='/tmp/ct/rA'; O='/mnt/project-files/kedai-web/laman-sebenar/cetak'; man={}
def sumberA(did):
    sd=did.split('-')[0]
    b=glob.glob(f'{R}/{sd[:5]}*/bleed*/{did}_A_*.png') if sd in('SD022','SD024','SD026') else []
    b=[x for x in b if '/bleedT/' in x] or b
    if b: return Image.open(b[0]).convert('RGB').crop((9,9,9+7016,9+9933))
    p=glob.glob(f'{R}/**/{did}_A_7016x9933.png',recursive=True)[0]; return Image.open(p).convert('RGB')
for slug,did in D.items():
    os.makedirs(f'{O}/{slug}',exist_ok=True); man[slug]=[]
    for k,suf in SUF.items():
        src=glob.glob(f'/mnt/project-files/printify/cetak-choice/{did}/{did}_{k}_*.jpg')[0]; dst=f'{O}/{slug}/{slug}-{suf}.jpg'
        shutil.copyfile(src,dst); man[slug].append(os.path.basename(dst))
    im=sumberA(did); assert im.size==(7016,9933),(slug,im.size)
    dst=f'{O}/{slug}/{slug}-a-sizes-up-to-a1.jpg'; im.save(dst,quality=95,dpi=(300,300),icc_profile=icc); man[slug].append(os.path.basename(dst))
    print(slug,len(man[slug]))
json.dump(man,open(f'{O}/manifest.json','w'),indent=1)
