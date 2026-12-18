"""Banding fail cetak baharu dengan thumbnail saiz laman (dibuat dari fail cetak lama, 14 px/inci). guna: banding_saiz.py"""
import glob,os
from PIL import Image,ImageChops
Image.MAX_IMAGE_PIXELS=None
M={'its-not-luck':'SD026-S01','do-it-for-future-you':'SD013F02-S03','courage-definition':'SD018-S01','hope-is-a-small-light':'SD027-S02','circle-back-never':'SD019-S01','start-where-you-are':'SD013F02-S04','ambition-definition':'SD022-S03','show-up-early-manifesto':'SD024-S02'}
K={'8x10':'4x5_8x10','11x14':'11x14','16x20':'4x5_16x20','18x24':'3x4','24x36':'2x3'}
I='/home/user/Print-On-Demand/kedai-wallmotto/persediaan/img'; worst=0
for slug,did in M.items():
    r=[]
    for sz,k in K.items():
        t=Image.open(f'{I}/{slug}-saiz-{sz}.webp').convert('L')
        f=glob.glob(f'/mnt/project-files/printify/cetak/{did}/{did}_{k}_*.jpg')[0]
        a=Image.open(f); a=a.crop((9,9,a.width-9,a.height-9)).convert('L').resize(t.size,Image.LANCZOS)
        h=ImageChops.difference(a,t).histogram(); n=sum(h); m=sum(i*c for i,c in enumerate(h))/n; big=sum(h[60:])/n*100
        r.append(f'{sz} {m:.1f}/{big:.2f}%'); worst=max(worst,big)
    print(slug,did,' | '.join(r))
print('paling teruk % piksel beza>60:',round(worst,3))
