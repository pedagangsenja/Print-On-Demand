"""adun.py: tampal design supaya sebati dengan cahaya bilik (28 Dis, Azim: "gambar design macam tak naturally blend")
Cahaya asal pada kertas kosong (warna + bayang tingkap) dikekalkan penuh dan didarab dengan warna design; dakwat gelap memantul sedikit cahaya;
bayang bibir bingkai; ketajaman dan butir sama seperti gambar bilik."""
import cv2,numpy as np
from tampal import LL,srg,jalur
W3=np.float32([.0722,.7152,.2126])
def adun(B,Q,D,kiri=None,had=7.,kembang=1.6,H=None,kuat=1.25,dedah=.93,lantai=.02,bibir=.42,kabur=.55,butir=.004,emas=(.80,.975,1.065),teduh=(1.02,1.,.985),benih=1):
    """B = bilik kertas kosong (cahaya penuh, BGR); D = design rata; kiri = True jika tingkap di kiri"""
    Q=np.array(Q,float); q=[]
    for i in range(4):
        u=(Q[i]-Q[(i+1)%4]);v=(Q[i]-Q[(i-1)%4]);q.append(Q[i]+kembang*(u/np.hypot(*u)+v/np.hypot(*v)))
    q=np.array(q);x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-24,0);x1,y1=np.ceil(q.max(0)).astype(int)+25;R=B[y0:y1,x0:x1];h,w=R.shape[:2];p=q-[x0,y0]
    t=np.hypot(*(p[3]-p[0]));D=cv2.resize(D,None,fx=t/D.shape[0],fy=t/D.shape[0],interpolation=cv2.INTER_AREA) if t<D.shape[0] else D;dh,dw=D.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[-.5,-.5],[dw-.5,-.5],[dw-.5,dh-.5],[-.5,dh-.5]]),p.astype(np.float32));P=LL[cv2.warpPerspective(D,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)]
    if kabur: P=cv2.GaussianBlur(P,(0,0),kabur)
    m=np.zeros((h,w),np.uint8);cv2.fillConvexPoly(m,np.round(p*16).astype(np.int32),255,cv2.LINE_AA,4);dalam=m>252
    m=np.maximum(m,jalur(R,p,had))
    if H is not None:m=(m*(1-cv2.GaussianBlur(H[y0:y1,x0:x1],(0,0),1.1)/255.)).astype(np.uint8)
    L=LL[R]; lum=L@W3; ref=np.percentile(lum[dalam],92); c=np.clip(lum/ref,.02,1.06)
    siang=np.clip((cv2.GaussianBlur(c,(0,0),2)-.5)/.42,0,1)[...,None]; siang=siang*siang*(3-2*siang)
    warna_c=np.float32(teduh)*(1-siang)+np.float32(emas)*siang      # cahaya matahari hangat, bayang neutral (BGR); warna kertas asal tak dipakai kerana merah terpotong (jadi hijau)
    C=(np.power(c,kuat))[...,None]*warna_c
    # bayang bibir bingkai pada tepi kertas: lebih lebar di sisi tingkap dan atas
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); s=np.ones((h,w),np.float32); lebar=t/91.
    for i,(a,b) in enumerate(((0,1),(1,2),(2,3),(3,0))):
        d=p[b]-p[a]; d=d/np.hypot(*d); z=np.clip((xx-p[a][0])*-d[1]+(yy-p[a][1])*d[0],0,None)
        arah={0:1.,1:(1. if kiri is False else .35),2:.25,3:(1. if kiri else .35)}[i]; g=lebar*(.35+.75*arah)
        s*=1-bibir*(.45+.55*arah)*np.exp(-(z/g)**1.5)
    O=P*C*dedah*s[...,None]+lantai*C*s[...,None]*(1-P)
    r=np.random.default_rng(benih); n=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),.9); n/=n.std()
    O=srg(np.clip(O,0,1))+ (n*butir)[...,None]
    a=(m/255.).astype(np.float32)[...,None]; o=B.copy(); o[y0:y1,x0:x1]=(np.clip(O*a+(R/255.)*(1-a),0,1)*255+.5).astype(np.uint8); return o
