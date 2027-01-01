"""ukur.py: ukur keserasian cahaya kertas dengan bilik bagi setiap mockup (separuh resolusi)
gelap  = aras cahaya kertas asal (0-1, bahagian terang) ; lebih = .9/gelap = berapa kali poster dicerahkan oleh tampal.py
warna  = beza warna (a*,b*) kertas asal lawan neutral yang dipapar
bd,bk  = kekuatan bayang (sisihan log) sepanjang dinding di luar bingkai dan sepanjang kertas di dalam; r = korelasi; nis = bk/bd"""
import cv2,json,numpy as np,sys
from multiprocessing import Pool
cv2.setNumThreads(1)
S={x['id']:x for x in json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'))}
lin=lambda x: np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); LL=lin(np.arange(256)/255).astype(np.float32); W=np.float32([.0722,.7152,.2126])
def satu(m):
    x=S[m]; p=f'b/{m}.jpg'; B=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_2); q=np.array(x['Q'],float)/2; h,w=B.shape[:2]; L=LL[B]; lum=cv2.GaussianBlur(L@W,(0,0),2.5)
    M=np.zeros((h,w),np.uint8); cv2.fillConvexPoly(M,np.round(q).astype(np.int32),255); M=cv2.erode(M,np.ones((11,11),np.uint8))
    if x.get('halangan'):
        H=cv2.imread(f'h/{m}.png',0)
        if H is not None: M[cv2.dilate(cv2.resize(H,(w,h)),np.ones((15,15),np.uint8))>20]=0
    px=L[M>0]; l=px@W; t=np.percentile(l,70); ref=np.median(px[l>t],0); rl=float(ref@W); nk=ref/ref.max()
    lab=cv2.cvtColor((np.clip(np.where(nk<=.0031308,nk*12.92,1.055*nk**(1/2.4)-.055),0,1)[None,None]).astype(np.float32),cv2.COLOR_BGR2LAB)[0,0]
    c=q.mean(0); D,K,R=[],[],[]; t0=np.hypot(*(q[3]-q[0])); lebar=np.hypot(*(q[1]-q[0]))
    for i in range(4):
        a,b=q[i],q[(i+1)%4]; d=(b-a)/np.hypot(*(b-a)); n=np.array([d[1],-d[0]]); n=n if (c-a)@n<0 else -n; s=np.linspace(.08,.92,90)[:,None]; P=a+s*(b-a)
        def ambil(o): X=(P+n*o).astype(np.float32); return cv2.remap(lum,X[None,:,0],X[None,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=np.nan)[0]
        din=np.nanmedian([ambil(o) for o in np.linspace(.085*lebar,.14*lebar,4)],0); ker=np.nanmedian([ambil(-o) for o in np.linspace(.03*lebar,.07*lebar,4)],0)
        if np.isnan(din).mean()>.2: continue
        ld=np.log(np.maximum(din,1e-3)); lk=np.log(np.maximum(ker,1e-3)); z=np.linspace(-1,1,90); ok=~np.isnan(ld)
        ld=ld[ok]-np.polyval(np.polyfit(z[ok],ld[ok],1),z[ok]); lk=lk[ok]-np.polyval(np.polyfit(z[ok],lk[ok],1),z[ok])
        D.append(ld.std()); K.append(lk.std()); R.append(float(np.corrcoef(ld,lk)[0,1]) if ld.std()>1e-4 and lk.std()>1e-4 else 0)
    pl=np.log(np.maximum(l,1e-3))
    luar=np.zeros((h,w),np.uint8); cv2.fillConvexPoly(luar,np.round(c+(q-c)*1.45).astype(np.int32),255); cv2.fillConvexPoly(luar,np.round(c+(q-c)*1.17).astype(np.int32),0); dn=float(np.median((L@W)[luar>0])) if (luar>0).any() else 0
    return dict(id=m,ref=round(rl,3),warna=[round(float(lab[1]),1),round(float(lab[2]),1)],dinding=round(dn,3),bd=[round(float(v),3) for v in D],bk=[round(float(v),3) for v in K],r=[round(v,2) for v in R],dalam=round(float(np.percentile(pl,95)-np.percentile(pl,5)),3))
if __name__=='__main__':
    with Pool(4) as p: v=p.map(satu,sys.argv[1:] or [f'M{i:04d}' for i in range(1,1606)],chunksize=10)
    json.dump(v,open('ukur.json','w'))
    r=np.array([z['ref'] for z in v]); b=np.array([z['warna'][1] for z in v]); d=np.array([max(z['bd'] or [0]) for z in v]); k=np.array([max(z['bk'] or [0]) for z in v]); e=np.array([z['dalam'] for z in v])
    for n,z in(('ref',r),('b*',b),('bayang dinding',d),('bayang kertas',k),('dalam',e)): print(n,np.percentile(z,[2,10,25,50,75,90,98]).round(3))
