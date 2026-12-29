import json,cv2,numpy as np,os,sys
from concurrent.futures import ProcessPoolExecutor
S=json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'))
def f(x):
    m=x['id'];p=f'/root/au/w/{m}.webp'
    if not os.path.exists(p): p=f'/root/au/lw/{m}.webp'
    I=cv2.imread(p); h,w=I.shape[:2]; Q=np.array(x['Q'],float)*w/1920
    lab=cv2.cvtColor(np.float32(I)/255,cv2.COLOR_BGR2LAB); L=lab[...,0]
    k=np.zeros((h,w),np.uint8); cv2.fillConvexPoly(k,Q.round().astype(int),255); d=int(max(3,.02*np.hypot(*(Q[1]-Q[0]))))
    dal=cv2.erode(k,np.ones((d*2+1,)*2))>0
    c=Q.mean(0); s1=c+(Q-c)*1.10; s2=c+(Q-c)*1.32; k1=np.zeros((h,w),np.uint8);k2=k1.copy(); cv2.fillConvexPoly(k1,s1.round().astype(int),255); cv2.fillConvexPoly(k2,s2.round().astype(int),255)
    luar=(k2>0)&(k1==0); yy=np.arange(h)[:,None]; luar&=(yy<Q[2:,1].mean())      # dinding di atas / sisi sahaja
    l=L[dal]; bg=np.percentile(l,60); dn=L[luar]; cer=l[l>np.percentile(l,40)]
    return dict(id=m,p50=float(np.median(l)),p20=float(np.percentile(l,20)),p85=float(np.percentile(l,85)),p95=float(np.percentile(l,95)),std=float(l.std()),hitam=float((l<55).mean()),b=float(np.median(lab[...,2][dal][l>bg-5])),dw50=float(np.median(dn)),dw85=float(np.percentile(dn,85)),g=float(cv2.Laplacian(np.float32(L),cv2.CV_32F)[dal].std()))
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e: R=list(e.map(f,S,chunksize=20))
    json.dump(R,open('/root/ad2/kecerahan.json','w'))
    print('kosong?',[(r['id'],round(r['g'],1)) for r in sorted(R,key=lambda r:r['g'])[:12]])
    c=[r for r in R if r['p85']>60]; print('cerah',len(c),'gelap',len(R)-len(c))
    for t in (78,80,82,84,86): print(t,sum(r['p50']<t for r in c), 'dan lebih gelap drp dinding', sum(r['p50']<t and r['p50']<r['dw50'] for r in c))
