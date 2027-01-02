"""QC SAMA: susunan baris poster dalam mockup dan fail cetak / digital mesti SAMA dengan design (Azim 31 Dis 2026: "sama tak design dengan mockup").
Membanding GAMBAR, bukan rekod. Tidak mengubah design; keputusan ditulis ke gudang/produk/<SEED>/_semakan/sama.json.

guna: python3 sama_susunan.py SD059B [--keluar hasil.json] [--id SD059B-0004 ...]     semua di gudang: 7 fail induk (tar) + mockup
      python3 sama_susunan.py --banding design.png lain1.png [lain2.jpg ...]         gambar rata: raw nisbah atau fail cetak lawan design 2:3
      python3 sama_susunan.py --mockup M1234 raw_4x5.png mockup.png                  mockup petak lawan raw nisbah bilik itu
Dua langkah: (1) setiap nisbah lawan design 2:3: SAMA jika setiap baris mengandungi kata yang sama DAN saiz relatif antara baris kekal
(beza <= 5%); saiz seluruh blok, jarak antara baris dan ruang kosong boleh berbeza;
(2) mockup lawan fail nisbah bilik itu, tahan bayang dan barang di hadapan poster. GAGAL = buka gambar itu. Kod keluar 1 jika ada GAGAL."""
import sys,os,json,glob,shutil,tarfile,time,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
G='/mnt/project-files/gudang/produk';MM='/mnt/project-files/mockup-ai/my-mockup'
LB,TB,HAD=192,220,0.97  # diukur SD059B 31 Dis: 53 mockup sama 0.998-1.000, 43 berbeza 0.778-0.952
def gelap(g):b=np.r_[g[:8].ravel(),g[-8:].ravel(),g[:,:8].ravel(),g[:,-8:].ravel()];return np.median(b)<128
def dakwat(im,lb=600):
    """peta dakwat 0..1 daripada poster penuh (BGR), tahan bayang dan cahaya bilik"""
    im=cv2.resize(im,(lb,round(im.shape[0]*lb/im.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32)
    g=im.min(2) if not gelap(im.mean(2)) else im.max(2)
    k=np.ones((int(lb*.27)|1,)*2,np.uint8);p=cv2.copyMakeBorder(g,90,90,90,90,cv2.BORDER_REPLICATE)
    b=cv2.morphologyEx(p,cv2.MORPH_OPEN if gelap(im.mean(2)) else cv2.MORPH_CLOSE,k);b=cv2.GaussianBlur(b,(0,0),25)[90:-90,90:-90]
    d=np.abs(g-b)/np.maximum(b if not gelap(im.mean(2)) else 255-b,40);m=round(lb*.035);d[:m]=0;d[-m:]=0;d[:,:m]=0;d[:,-m:]=0
    return d/max(np.percentile(d,97),.08)
def kotak(b):
    b=cv2.morphologyEx(b.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8));n,l,s,_=cv2.connectedComponentsWithStats(b,connectivity=8)
    k=s[:,4]>=14;k[0]=False;b=k[l].astype(np.uint8)
    y=np.where(b.any(1))[0];x=np.where(b.any(0))[0]
    return None if len(y)<20 or len(x)<20 else b[y[0]:y[-1]+1,x[0]:x[-1]+1]
def ciri(d,t):
    b=kotak(d>t)
    if b is None:return None
    r=cv2.resize(b.astype(np.float32),(LB,TB),interpolation=cv2.INTER_AREA);r=cv2.GaussianBlur(r,(0,0),1.5,sigmaY=.01);return r
def skor(A,B):
    na=np.linalg.norm(A,axis=1);nb=np.linalg.norm(B,axis=1);ka=na<.6;kb=nb<.6
    C=1-(A/np.maximum(na,1e-6)[:,None])@(B/np.maximum(nb,1e-6)[:,None]).T;C[ka[:,None]&kb[None]]=0;C[ka[:,None]^kb[None]]=1
    n,m=C.shape;D=np.full((n+1,m+1),1e9);D[0,0]=0
    for s in range(2,n+m+1):
        i=np.arange(max(1,s-m),min(n,s-1)+1);j=s-i;D[i,j]=C[i-1,j-1]*1.0+np.minimum(np.minimum(D[i-1,j],D[i,j-1]),D[i-1,j-1])
    i,j,w=n,m,[]
    while i and j:
        if not(ka[i-1] and kb[j-1]):w.append(C[i-1,j-1])
        q=min(((D[i-1,j-1],0),(D[i-1,j],1),(D[i,j-1],2)));i,j=(i-1,j-1) if q[1]==0 else (i-1,j) if q[1]==1 else (i,j-1)
    return 1-float(np.mean(w)) if w else 0.
T0=(.3,.45,.6)
def banding(a,b):
    da,db=dakwat(a),dakwat(b);s=0
    for t in T0:
        A=ciri(da,t)
        if A is None:continue
        for u in (t-.1,t,t+.1):
            B=ciri(db,u)
            if B is not None:s=max(s,skor(A,B))
    return round(s,3)
def jalur(d):
    b=(d>.5).astype(np.uint8);b=kotak(b)
    if b is None:return []
    y=b.sum(1)>0;R=[];i=0
    while i<len(y):
        if y[i]:
            j=i
            while j<len(y) and y[j]:j+=1
            R.append([i,j]);i=j
        else:i+=1
    h=np.median([j-i for i,j in R]);M=[]
    for r in R:                                     # titik huruf i / j, koma: gabung dengan baris terdekat
        if M and (r[1]-r[0]<h*.35 or M[-1][1]-M[-1][0]<h*.35) and r[0]-M[-1][1]<h*.4:M[-1][1]=r[1]
        else:M.append(r[:])
    o=[];L=b.shape[1]
    for i,j in M:
        q=b[i:j];x=np.where(q.any(0))[0];q=q[:,x[0]:x[-1]+1];o.append((cv2.GaussianBlur(cv2.resize(q.astype(np.float32),(384,32),interpolation=cv2.INTER_AREA),(0,0),1.6),q.shape[1]/L,q.shape[0]/L))
    return o
def kumpulan(im,W=1200):
    """kumpulan baris yang dipisah ruang besar: kotak dakwat setiap kumpulan (skrip nipis di atas huruf besar kekal satu kumpulan)"""
    im=cv2.resize(im,(W,round(W*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2);b=np.median(im);d=np.abs(im-b)
    m=round(W*.035);d[:m]=0;d[-m:]=0;d[:,:m]=0;d[:,-m:]=0;q=(d>40)
    y=np.where(q.sum(1)>1)[0]
    if len(y)<20:return []
    G=[];i=y[0];p=i
    for v in y[1:]:
        if v-p>W*.07:G.append((i,p));i=v
        p=v
    G.append((i,p));o=[]
    for i,j in G:
        x=np.where(q[i:j+1].any(0))[0];o.append((d[i:j+1,x[0]:x[-1]+1],x[-1]-x[0]+1,j-i+1))
    return o
def blok(a,b):
    """(padanan jalur terendah, beza saiz tertinggi) dua gambar RATA: gambar sama yang dikecilkan sekata.
    Untuk gaya skrip nipis bertindih huruf besar (SD018A), di mana potongan baris oleh jalur() tidak stabil"""
    A,B=kumpulan(a),kumpulan(b)
    if not A or len(A)!=len(B):return 0.,9.
    k=[q[1]/p[1] for p,q in zip(A,B)]+[q[2]/p[2] for p,q in zip(A,B)];d=max(k)/min(k)-1;v=1.
    for p,q in zip(A,B):
        w=700;h=round(700*p[2]/p[1]);f=lambda z:cv2.GaussianBlur(cv2.resize(z,(w,h),interpolation=cv2.INTER_AREA),(0,0),1.5)
        P,Q=f(p[0]),cv2.copyMakeBorder(f(q[0]),4,4,4,4,cv2.BORDER_CONSTANT)
        for y in range(0,max(h-40,1),40):   # jalur demi jalur: satu baris yang lain tidak boleh tersembunyi dalam blok besar
            T=P[y:y+80]
            if T.max()>40:v=min(v,float(cv2.matchTemplate(Q[y:y+len(T)+8],T,cv2.TM_CCOEFF_NORMED).max()))
    return round(v,3),round(float(d),3)
BLOK=(.93,.03)  # diukur SD018A 31 Dis: 456 pasangan sama 0.945-1.0 (beza <= 0.019); pasangan berbeza <= 0.912
BEZA=.05
def rapi_baris(a,b):
    """(sama?, sebab, skor DTW, skor baris, beza saiz) dua gambar RATA bersih.
    'baris' = kata berpindah baris; 'saiz' = kata sama tetapi saiz relatif antara baris berubah (A besar B kecil mesti kekal, Azim 31 Dis 2026)"""
    v=None;A,B=jalur(dakwat(a,1000)),jalur(dakwat(b,1000));w=0.
    if A and len(A)==len(B):w=min(float(cv2.matchTemplate(p[0],q[0],cv2.TM_CCOEFF_NORMED)[0,0]) for p,q in zip(A,B))
    if w>=.60:
        d=max(max(abs(p[1]/q[1]-1) if min(p[1],q[1])>.04 else 0,abs(p[2]/q[2]-1)*.6 if min(p[2],q[2])>.02 else 0) for p,q in zip(A,B));return d<=BEZA,'' if d<=BEZA else 'saiz',v,round(w,2),round(d,3)
    v=banding(a,b);return v>=HAD,'' if v>=HAD else 'baris',v,round(w,2),None
def rapi(a,b):
    r=rapi_baris(a,b)
    if r[0]:return r
    v,d=blok(a,b);return (True,'',r[2],v,d) if v>=BLOK[0] and d<=BLOK[1] else r
def latar_baris(im):
    """(latar setiap baris piksel, jalur penuh). Jalur warna yang sampai ke KEDUA-DUA tepi poster (SD043A, 1 Jan 2027) ialah latar, bukan dakwat:
    lebarnya ikut kertas, jadi tidak boleh dibanding sebagai baris teks. Teks di dalam jalur tetap dibanding. Poster tanpa jalur penuh: tiada perubahan"""
    bg=np.median(im[:60].reshape(-1,3),0);l=np.median(im[:,:6],1);r=np.median(im[:,-6:],1);sama=np.abs(l-r).max(1)<=12;b=np.broadcast_to(bg,l.shape).copy();p=sama&(np.abs(l-bg).max(1)>60);J=[]
    if p.any():
        q=sama&(np.abs(l-bg).max(1)>12);b[q]=(l[q]+r[q])/2;i=0;n=len(l)
        while i<n:
            if p[i]:
                j=i
                while j+1<n and p[j+1] and np.abs(l[j+1]-l[j]).max()<=8:j+=1
                if j-i>3:J.append((i,j-i+1,np.median(l[i:j+1],0)))
                i=j+1
            else:i+=1
    return b[:,None],J
def jalur_sama(a,b,s,W=1200):
    """jalur penuh: bilangan, warna dan tinggi (ikut skala huruf s) mesti sama"""
    f=lambda i:latar_baris(cv2.resize(i,(W,round(W*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32))[1]
    A,B=f(a),f(b);return len(A)==len(B) and all(np.abs(p[2]-q[2]).max()<=12 and abs(q[1]-p[1]*s)<=max(3,BEZA*p[1]*s) for p,q in zip(A,B))
def ciri_sift(im,W=1200):
    im=cv2.resize(im,(W,round(W*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA if im.shape[1]>W else cv2.INTER_CUBIC).astype(np.float32);d=np.abs(im-latar_baris(im)[0]).max(2)
    d=np.clip(d*255/max(np.percentile(d,99.5),60),0,255).astype(np.uint8);k,f=cv2.SIFT_create(6000,contrastThreshold=.02).detectAndCompute(d,None);return d,np.float32([q.pt for q in k]).reshape(-1,2),f
def baris_y(d):
    y=(d>60).sum(1)>1;R=[];i=0
    while i<len(y):
        if y[i]:
            j=i
            while j<len(y) and y[j]:j+=1
            if j-i>.006*d.shape[1]:R.append((i,j))
            i=j
        else:i+=1
    return R
def skala_baris(A,B):
    """[skala setiap baris design] daripada titik padanan huruf (None = tidak dapat diukur, cth garisan). Skala semua baris mesti sama.
    Ditambah 31 Dis 2026: banding() mengecilkan setiap baris kepada saiz sama, jadi teks kecil yang 20% lebih besar (SD045A-0071 11x14) terlepas"""
    d,PA,da=A;dB,PB,db=B;R,RB=baris_y(d),baris_y(dB);o=[]
    def padan(q,p):
        if len(q)<6 or len(p)<6:return 0,None
        m=[x[0] for x in cv2.BFMatcher().knnMatch(da[q],db[p],k=2) if len(x)==2 and x[0].distance<.85*x[1].distance]
        if len(m)<6:return 0,None
        T,n=cv2.estimateAffinePartial2D(PA[q][[x.queryIdx for x in m]],PB[p][[x.trainIdx for x in m]],ransacReprojThreshold=3,maxIters=4000,confidence=.999)
        return (int(n.sum()),round(float(np.hypot(T[0,0],T[1,0])),4)) if n is not None and n.sum()>=max(8,.35*len(m)) else (0,None)
    dalam=lambda P,r:np.where((P[:,1]>=r[0]-3)&(P[:,1]<=r[1]+3))[0]
    for i,r in enumerate(R):   # baris yang sama DAN seluruh gambar, ambil titik terbanyak: kata berulang (SD059B-0072 REST) atau garisan yang hilang (SD044A-0043) boleh tersilap padan
        q=dalam(PA,r);s=padan(q,dalam(PB,RB[i])) if len(R)==len(RB) else (0,None);w=padan(q,np.arange(len(PB)));o.append((s if s[0]>=w[0] else w)[1])
    return o
def beza_skala(o):s=[x for x in o if x];return round(max(s)/min(s)-1,3) if len(s)>1 else None
def pj(im,W=1200):
    im=cv2.resize(im,(W,round(W*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32);d=np.abs(im-latar_baris(im)[0]).max(2);return np.clip(d*255/max(np.percentile(d,99.5),60),0,255).astype(np.float32)
def baris_t(d):
    y=(d>60).sum(1)>0;R=[];i=0
    while i<len(y):
        if y[i]:
            j=i
            while j<len(y) and y[j]:j+=1
            R.append([i,j]);i=j
        else:i+=1
    return [r for r in R if r[1]-r[0]>5]
def cari(C,I,T):
    if T.shape[1]>C.shape[1] or T.shape[0]>C.shape[0]:return -1.,(0,0)
    r=cv2.matchTemplate(C,T,cv2.TM_CCOEFF_NORMED);H,W=T.shape   # kawasan kosong memberi 1 palsu: tapis ikut dakwat
    e=I[H:,W:]-I[:-H,W:]-I[H:,:-W]+I[:-H,:-W];r[e<.5*T.sum()]=-1;_,v,_,q=cv2.minMaxLoc(r);return float(v),q
def lebih(C,T,q,w):
    """beza dakwat tertinggi dalam petak kecil w x w (0..1): satu kata pendek ("a", "is") yang berpindah baris nampak di sini walaupun padanan keseluruhan tinggi"""
    P=C[q[1]:q[1]+T.shape[0],q[0]:q[0]+T.shape[1]];b=lambda x:cv2.blur(x,(w,w))
    return float(np.abs(b(P)-b(T)).max()/255)
def tiap(a,b,s,BAIK=.975):
    """[(y, tinggi, padanan, skala baris, beza petak)] setiap baris design dicari terus dalam b, dengan ruang kosong kiri-kanan (kata tambah / hilang dikesan)"""
    A,B=pj(a),pj(b);o=[];P=130;K={}
    def kanvas(g):                            # huruf besar dibanding pada saiz kecil (laju); perenggan kecil pada saiz penuh
        if g not in K:c=cv2.GaussianBlur(cv2.copyMakeBorder(cv2.resize(B,None,fx=g,fy=g,interpolation=cv2.INTER_AREA) if g<1 else B,P,P,P,P,cv2.BORDER_CONSTANT),(0,0),1);K[g]=(c,cv2.integral(c.astype(np.float64)))
        return K[g]
    for y0,y1 in baris_t(A):
        h=y1-y0
        if h<=10:continue                     # garisan hiasan
        g=1 if h<=130 else .25;C,I=kanvas(g)
        x=np.where((A[y0:y1]>60).any(0))[0];R=cv2.copyMakeBorder(A[y0:y1,x[0]:x[-1]+1],2,2,0,0,cv2.BORDER_CONSTANT);m=min(round(1.5*h),60) if h<=130 else 3;v=(-1.,0);M={}
        def uji(e):
            f=s*(1+e)*g;T=cv2.resize(R,(max(4,round(R.shape[1]*f)),max(4,round(R.shape[0]*f))),interpolation=cv2.INTER_AREA);T=cv2.GaussianBlur(cv2.copyMakeBorder(T,0,0,m,m,cv2.BORDER_CONSTANT),(0,0),1);n,q=cari(C,I,T);M[e]=(T,q);return n,e
        for e in (0,.004,-.004,.01,-.01,.02,-.02,.03,-.03,.04,-.04,.05,-.05):
            v=max(v,uji(e))
            if v[0]>=BAIK:break
        if .8<v[0]<.985:                      # haluskan sekitar padanan terbaik
            c=v[1]
            for e in (c+.0025,c-.0025,c+.005,c-.005):v=max(v,uji(round(e,4)))
        w=max(5,round((min(h,34)*.4 if h<=130 else h*.12)*g))
        o.append((y0,h,round(v[0],3),v[1],round(lebih(C,*M[v[1]],w),3)))
    return o
BARIS=.95;PETAK=(.25,.5)  # beza petak maksimum: teks kecil (tinggi <= 130 px pada lebar 1200), huruf besar. Diukur 31 Dis: sama <= 0.09 / 0.363; kata 'a' atau 'is' berpindah baris >= 0.54
luar=lambda q:q[4]>PETAK[q[1]>130]
def semua(D,SD,x):
    """keputusan satu nisbah lawan design: [lulus, sebab, beza skala (huruf), padanan baris terendah, beza petak tertinggi, julat skala baris].
    SETIAP baris design dicari terus dalam gambar lain dan sebaliknya. Diuji 31 Dis pada 503 pasangan yang ditanda cara lama: 479 salah ditangkap, 24 lagi dilihat dengan mata = sama.
    rapi() (cara lama) terlepas perenggan kecil yang dipecah lain (46 draf SD044A, 5x7 dan A) dan teks kecil yang tidak mengecil bersama tajuk (21 draf SD045A)"""
    S=[q for q in skala_baris(SD,ciri_sift(x)) if q];v=beza_skala(S);s=float(np.median(S)) if S else 1.
    def dua(s):return tiap(D,x,s),tiap(x,D,1/s)
    T,U=dua(s);s0=s
    if min([q[2] for q in T+U],default=0.)<BARIS:   # tekstur rawak (SD039A-0202) menipu titik huruf: cuba skala daripada lebar dakwat, ambil yang lebih padan
        L=[np.where((pj(i)>60).any(0))[0] for i in (D,x)]
        if all(len(i) for i in L):
            w=(L[1][-1]-L[1][0])/max(L[0][-1]-L[0][0],1);V=dua(w)
            if min([q[2] for q in V[0]+V[1]],default=0.)>min([q[2] for q in T+U],default=0.):T,U=V;s0=w;v=v if abs(w/s-1)<BEZA else None
    if not T or not U:return [False,'kosong',v,0.,1.,None]
    m=min(q[2] for q in T+U);e=round(max(max(q[3] for q in V)-min(q[3] for q in V) for V in (T,U)),4)
    b='baris' if m<BARIS or any(map(luar,T+U)) else 'saiz' if e>BEZA+.003 or (v is not None and v>BEZA) else ''
    if not b and not jalur_sama(D,x,float(np.median([1+q[3] for q in T]))*s0):b='jalur'
    return [not b,b,v,m,max(q[4] for q in T+U),e]
def tapis(g):g=np.log(g.astype(np.float32)+12);g=g-cv2.GaussianBlur(g,(0,0),9);return g/np.sqrt(cv2.GaussianBlur(g*g,(0,0),22)+2e-4)
def lekat(ind,mk):
    """bahagian petak berdakwat dalam mockup (rata) yang sepadan dengan fail induk nisbah yang sama"""
    W=640;H=round(W*ind.shape[0]/ind.shape[1]);A=cv2.resize(ind,(W,H),interpolation=cv2.INTER_AREA).mean(2);B=cv2.resize(mk,(W,H),interpolation=cv2.INTER_AREA).mean(2);A=cv2.GaussianBlur(A,(0,0),.8)
    d=np.abs(A-np.median(A));a,b=tapis(A),tapis(B);n=0;ok=0;S=40
    for y in range(24,H-24-S,S):
        for x in range(24,W-24-S,S):
            if d[y:y+S,x:x+S].max()<60:continue
            t=a[y:y+S,x:x+S]
            if t.std()<.25:continue
            n+=1;ok+=cv2.matchTemplate(b[y-12:y+S+12,x-12:x+S+12],t,cv2.TM_CCOEFF_NORMED).max()>.55
    return round(ok/max(n,1),3)
LEKAT=.90  # diukur SD059B: 96 mockup betul = 1.00, 43 mockup silap <= 0.805
_S={}
def rata(im,m):
    """poster diluruskan daripada mockup petak"""
    if not _S:_S.update({x['id']:x for x in json.load(open(MM+'/senarai.json'))});sys.path.insert(0,MM+'/alat-tampal')
    from tampal import kotak_petak
    x=_S[m];a,b,c,d=kotak_petak(x);Q=(np.array(x['Q'],np.float32)-[a,b])*[im.shape[1]/(c-a),im.shape[0]/(d-b)]
    w,h=map(int,x['saiz'].split('x'));W,H=900,round(900*h/w)
    return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(Q),np.float32([[0,0],[W,0],[W,H],[0,H]])),(W,H),flags=cv2.INTER_AREA)
def tempatan(f):
    """salin tar ke cakera tempatan dahulu: cakera kongsi perlahan"""
    d='/tmp/sama_tar/';os.makedirs(d,exist_ok=True);o=d+os.path.basename(os.path.dirname(f))+'-'+os.path.basename(f)
    if not os.path.exists(o) or os.path.getsize(o)!=os.path.getsize(f) or os.path.getmtime(o)<os.path.getmtime(f):shutil.copyfile(f,o)
    return o
def slugmap(s):
    d=json.load(open('/mnt/project-files/gudang/daftar/design.json'));L=d if isinstance(d,list) else next(v for v in d.values() if isinstance(v,list));o={}
    for x in L:
        if x['id'].startswith(s):
            for q in {(x.get('kedai') or {}).get('slug'),str(x.get('fail_induk','')).split('ind/')[-1].split('/')[0]}:
                if q:o[q]=x['id']
    return o
NZ={'8x10':'4x5','16x20':'4x5','11x14':'11x14','18x24':'3x4','24x36':'2x3'};CK='/tmp/sama_kecil'
def kecil(a):
    f,off,n,k,z=a;o=f'{CK}/{k}_{z}.png'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f):return
    os.makedirs(CK,exist_ok=True);h=open(f,'rb');h.seek(off);im=cv2.imdecode(np.frombuffer(h.read(n),np.uint8),cv2.IMREAD_COLOR);t=o[:-4]+f'.{os.getpid()}.png';cv2.imwrite(t,cv2.resize(im,(1200,round(1200*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA));os.replace(t,o)
def satu(k):
    R={'nisbah':{},'mockup':{}};D=cv2.imread(f'{CK}/{k}_2x3.png')
    if D is None:return k,{'ralat':'tiada fail induk 2x3'}
    SD=ciri_sift(D)
    for z in ('3x4','4x5','5x7','11x14','letter','a'):
        x=cv2.imread(f'{CK}/{k}_{z}.png');R['nisbah'][z]=[False,'tiada fail'] if x is None else semua(D,SD,x)
    for p in sorted(glob.glob(f'{G}/{k.split('-')[0]}/{k}/{k}-M*.webp')):
        m=p[-10:-5];r=rata(cv2.imread(p),m);z=NZ[_S[m]['saiz']];v=lekat(cv2.imread(f'{CK}/{k}_{z}.png'),r);n=z=='2x3' or R['nisbah'][z][0];R['mockup'][m]=[v>=LEKAT and n,z,v]
    q=cv2.imread(f'{G}/{k.split('-')[0]}/{k}/{k}-design.webp');R['design']=q is not None and semua(D,SD,q)[0]
    return k,R
def main():
    a=sys.argv[1:]
    if not a:sys.exit(__doc__)
    if a[0]=='--banding':
        D=cv2.imread(a[1]);g=0
        for p in a[2:]:r=semua(D,ciri_sift(D),cv2.imread(p));g+=not r[0];print('LULUS' if r[0] else 'GAGAL',*r[1:],p)
        sys.exit(bool(g))
    if a[0]=='--mockup':v=lekat(cv2.imread(a[2]),rata(cv2.imread(a[3]),a[1]));print('LULUS' if v>=LEKAT else 'GAGAL',v);sys.exit(v<LEKAT)
    s=a[0];ids=[x for x in a[a.index('--id')+1:] if x.startswith(s+'-')] if '--id' in a else sorted(os.path.basename(p) for p in glob.glob(f'{G}/{s}/{s}-[0-9]*') if os.path.isdir(p));S=slugmap(s);J=[]
    for t in map(tempatan,sorted(glob.glob(f'{G}/{s}/induk-digital-*.tar'))):
        for x in tarfile.open(t):
            q=x.name.split('/')
            if x.name.endswith('.png') and len(q)>1 and (S.get(q[-2]) or q[-2]) in ids:J.append((t,x.offset_data,x.size,S.get(q[-2]) or q[-2],q[-1][:-4]))
    with ProcessPoolExecutor(int(os.environ.get('N',4))) as e:list(e.map(kecil,J,chunksize=4));H=dict(e.map(satu,ids,chunksize=2))
    f=f'{G}/{s}/_semakan/sama.json';os.makedirs(os.path.dirname(f),exist_ok=True);o=json.load(open(f)) if os.path.exists(f) else {}   # rekod: tambah_produk.py terbit menolak jika tiada / gagal
    for k,r in H.items():o[k]={'lulus':'ralat' not in r and len(r['mockup'])>0 and r['design'] and all(v[0] for v in r['nisbah'].values()) and all(v[0] for v in r['mockup'].values()),'tarikh':time.strftime('%Y-%m-%d'),**r}
    json.dump(o,open(f+'.tmp','w'),ensure_ascii=False,indent=0);os.replace(f+'.tmp',f)
    if '--keluar' in a:json.dump(H,open(a[a.index('--keluar')+1],'w'),indent=0)
    g=0;gn=0;gm=0
    for k,r in H.items():
        if 'ralat' in r:print('RALAT',k,r['ralat']);g+=1;continue
        n=[f'{z}={v[1]}' for z,v in r['nisbah'].items() if not v[0]];m=[f'{m}({v[1]} {v[2]})' for m,v in r['mockup'].items() if not v[0]];gn+=bool(n);gm+=len(m)
        if n or m or not r['design']:g+=1;print('GAGAL',k,'nisbah:',','.join(n) or '-','mockup:',' '.join(m) or '-','' if r['design'] else 'design.webp BERBEZA')
    gb=sum(any(v[1]=='baris' for v in r.get('nisbah',{}).values()) for r in H.values());print(f"{s}: {len(H)} design; {g} GAGAL ({gb} susunan baris berubah, {gn-gb} saiz relatif sahaja) ({gn} berbeza antara nisbah, {gm} daripada {sum(len(r.get('mockup',{})) for r in H.values())} mockup)");sys.exit(bool(g))
if __name__=='__main__':main()
