"""Tukar poster dalam mockup 3D siap (M3D-<tid>.jpg) tanpa LaMa/SAM: latar + bingkai diambil dari M3D, hanya kertas dikira semula.
Objek di depan (topi) = tempat M3D tidak sama dengan ramalan komposit poster lama."""
import sys,json,numpy as np,cv2,hasil,komposit as K
K.buang=lambda bg,m:bg
W=K.W
C={}
def sedia(t):
    if t in C: return C[t]
    s,w,p=hasil.KERJA[t];T=K.templat(t,s,w);lama=K.jadi(T,p).astype(np.float32)
    m=cv2.imread(f'/mnt/project-files/mockup-3d/M3D-{t}.jpg')[...,::-1].astype(np.float32)
    mk=T['Mk'][...,0]
    e=cv2.GaussianBlur(np.abs(m-lama).max(2),(0,0),4)
    print(t,'ralat ramalan kertas p50/p99',np.percentile(e[mk>.99],[50,99]).round(1),flush=True)
    C[t]=(T,m,mk,e);return C[t]
def buat(t,poster,out):
    T,m,mk,e=sedia(t);n=K.jadi(T,poster).astype(np.float32)
    a=cv2.GaussianBlur(cv2.dilate(mk,np.ones((3,3))),(0,0),.7)
    occ=((e>28)&(mk>.5)).astype(np.uint8);occ=cv2.morphologyEx(occ,cv2.MORPH_OPEN,np.ones((9,9)))
    print(t,'px terlindung',int(occ.sum()))
    a=(a*(1-cv2.GaussianBlur(occ.astype(np.float32),(0,0),1.5)))[...,None]
    o=(m*(1-a)+n*a).clip(0,255).astype(np.uint8);cv2.imwrite(out,o[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
P0={'start34':'/mnt/project-files/printify/cetak/SD013F02-S04/SD013F02-S04_3x4_5418x7218.jpg'}
R='/mnt/project-files/resipi/seed/sampel/'
P={'show':R+'etsy-10dis/SD024/SD024/poster/SD024-S02_2x3_7200x10800.jpg','circle':R+'etsy-10dis/SD019/SD019/poster/SD019-S01_2x3_7200x10800.jpg',
'hope':R+'SD027/SD027/poster/SD027-S02_2x3_7200x10800.jpg','ambition':R+'etsy-10dis/SD022/SD022/poster/SD022-S03_2x3_7200x10800.jpg',
'start':R+'SD013/font/SD013F02/poster/SD013F02-S04_2x3_7200x10800.jpg','courage':R+'etsy-10dis/SD018/SD018/poster/SD018-S01_2x3_7200x10800.jpg',
'future':R+'SD013/font/SD013F02/poster/SD013F02-S03_2x3_7200x10800.jpg','luck':R+'etsy-10dis/SD026/SD026/poster/SD026-S01_2x3_7200x10800.jpg'}
P.update(P0)
if __name__=='__main__':
    for j in sys.argv[1:]:
        t,p=j.split(':');buat(t,P[p],f'{p}__{t}.jpg')
