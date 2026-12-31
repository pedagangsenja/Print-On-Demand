"""adun_umum.py: tampal design supaya sebati dengan cahaya bilik, untuk SEMUA mockup My mockup (28 Dis 2026, Azim: "gambar design macam tak naturally blend").
Beza dengan tampal.py: warna cahaya bilik dikekalkan (poster putih jadi putih hangat di bawah matahari), terang ikut kertas asal, dakwat gelap memantul sedikit cahaya
supaya bayang tingkap nampak pada poster hitam, ada bayang bibir bingkai, ketajaman dan butir seperti gambar.
setia=True (31 Dis 2026, cara biasa): cahaya bilik hanya mengubah TERANG; rona kertas naik paling banyak +1.6 b* (sentiasa sedikit hangat, tidak pernah kebiruan),
pantulan pada tinta gelap .004 ikut rona tinta itu sendiri, dan kertas dicerahkan supaya tengah poster tidak kelabu."""
import cv2,numpy as np
from tampal import LL,srg,jalur
W3=np.float32([.0722,.7152,.2126])
def _tona(v,kuat,had=None):
    """warna cahaya (BGR linear) -> pekali terang 1; hanya paksi hangat / sejuk, tiada kehijauan"""
    k=np.clip(srg(v/(v@W3)*.8),0,1).astype(np.float32); lab=cv2.cvtColor(k[None,None],cv2.COLOR_BGR2LAB)[0,0]; b=float(np.clip(lab[2]*kuat,-3,4.5)); a=float(np.clip(lab[1]*kuat,.1*b,.45*b+.5)) if b>0 else 0.
    if had is not None: b=float(np.clip(b*had[1]/4.5,*had)); a=.25*b   # setia: warna kertas ikut design, bukan ikut bilik
    o=cv2.cvtColor(np.float32([[[lab[0],a,b]]]),cv2.COLOR_LAB2BGR)[0,0]; o=np.where(o<=.04045,o/12.92,((o+.055)/1.055)**2.4); return np.float32(o/(o@W3))
def adun(B,Q,D,had=9.,H=None,sisi=None,kembang=1.6,kuat=1.12,warna=1.2,lantai=.013,bibir=.32,kabur=.55,butir=.004,benih=1,skala=1.,emas=None,cerah=None,setia=True):
    """B = bilik kertas kosong (BGR uint8); Q = 4 penjuru; D = design rata; H = topeng benda di hadapan; sisi = 'kiri' / 'kanan' (arah tingkap) atau None; skala = .5 jika B separuh saiz"""
    had_w=(1.,1.6) if setia else None
    if setia: lantai=min(lantai,.004); cerah=max(cerah or 0,.90)
    Q=np.array(Q,float); q=[]
    for i in range(4):
        u=(Q[i]-Q[(i+1)%4]);v=(Q[i]-Q[(i-1)%4]);q.append(Q[i]+kembang*(u/np.hypot(*u)+v/np.hypot(*v)))
    q=np.array(q);x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-24,0);x1,y1=np.ceil(q.max(0)).astype(int)+25;R=B[y0:y1,x0:x1];h,w=R.shape[:2];p=q-[x0,y0]
    t=np.hypot(*(p[3]-p[0]));D=cv2.resize(D,None,fx=t/D.shape[0],fy=t/D.shape[0],interpolation=cv2.INTER_AREA) if t<D.shape[0] else D;dh,dw=D.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[-.5,-.5],[dw-.5,-.5],[dw-.5,dh-.5],[-.5,dh-.5]]),p.astype(np.float32));P=LL[cv2.warpPerspective(D,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)]
    if kabur: P=cv2.GaussianBlur(P,(0,0),kabur*max(skala,.6))
    m=np.zeros((h,w),np.uint8);cv2.fillConvexPoly(m,np.round(p*16).astype(np.int32),255,cv2.LINE_AA,4);dalam=cv2.erode((m>252).astype(np.uint8),np.ones((9,9),np.uint8))>0
    m=np.maximum(m,jalur(R,p,had))
    h1=None
    if H is not None: h1=H[y0:y1,x0:x1]; m=(m*(1-cv2.GaussianBlur(h1,(0,0),1.1*skala)/255.)).astype(np.uint8); dalam&=cv2.dilate(h1,np.ones((9,9),np.uint8))<20
    L=LL[R]; lum=L@W3; px=L[dalam][::5]; l=px@W3; a,b=np.percentile(l,[25,75]); ref=float(np.percentile(l,85)); c=np.clip(lum/ref,.02,1.08)
    if emas is not None: siangw,teduhw=np.float32(emas[0]),np.float32(emas[1]); had0,had1=.5,.92
    else: siangw=_tona(np.median(px[l>=b],0),warna,had_w); teduhw=_tona(np.median(px[l<=a],0),warna,had_w); had0,had1=a/ref,max(b/ref,a/ref+.05)
    s=np.clip((cv2.GaussianBlur(c,(0,0),3*skala)-had0)/(had1-had0),0,1)[...,None]; s=s*s*(3-2*s); lembut=1.
    if kuat>1.12:                            # kuatkan bayang lembut sahaja (bukan garis tepi bingkai): purata kabur di dalam kertas
        wt=cv2.erode(dalam.astype(np.uint8),np.ones((13,13),np.uint8)).astype(np.float32); g=9*skala; gw=cv2.GaussianBlur(wt,(0,0),g); lembut=cv2.GaussianBlur(c*wt,(0,0),g)/np.maximum(gw,1e-3); lembut=np.where(gw>.02,np.clip(lembut,.02,1.02),1.)**(kuat-1.12)
    C=(np.power(c,min(kuat,1.12))*lembut)[...,None]*(teduhw*(1-s)+siangw*s)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); g0=t/91.; bb=np.ones((h,w),np.float32); A=[1.,.35,.25,.35]
    if sisi=='kiri': A[3]=1.
    elif sisi=='kanan': A[1]=1.
    elif sisi=='rata': A=[.5]*4
    for i in range(4):
        u=p[(i+1)%4]-p[i]; u=u/np.hypot(*u); z=np.clip((xx-p[i][0])*-u[1]+(yy-p[i][1])*u[0],0,None); bb*=1-bibir*(.45+.55*A[i])*np.exp(-(z/(g0*(.35+.75*A[i])))**1.5)
    e=float(np.clip(ref,.92 if setia else .80,.96 if setia else .95))
    if cerah:                                # kertas kusam: naikkan terang tengah poster ke `cerah` (0-1); bayang kekal nampak, warna kelabu jambu dibuang
        z=cv2.erode(dalam.astype(np.uint8),np.ones((13,13),np.uint8))>0; k=(C@W3); me=float(np.median(k[z])); e=max(e,.97); g=float(np.clip(np.log(cerah/e)/np.log(min(me,.985)),.35,1.)) if me*e<cerah else 1.
        n1=C/np.maximum(k,1e-3)[...,None]; C=(np.clip(k,.02,1.08)**g)[...,None]*(1+(n1-1)*(1. if setia else .55))
    kilat=(P+.002)/((P+.002)@W3)[...,None] if setia else 1.   # setia: pantulan ikut rona dakwat sendiri supaya navy kekal navy
    O=(P*e+lantai*kilat*(1-P))*C*bb[...,None]
    r=np.random.default_rng(benih); n=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),.9); n/=n.std()
    O=srg(np.clip(O,0,1))+(n*butir)[...,None]; m=(m/255.).astype(np.float32)[...,None]; o=B.copy(); o[y0:y1,x0:x1]=(np.clip(O*m+(R/255.)*(1-m),0,1)*255+.5).astype(np.uint8); return o
