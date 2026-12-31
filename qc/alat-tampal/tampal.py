"""Tampal design pada mockup AI (M0001 dan seterusnya) dengan sudut, bayang dan cahaya asal.

guna:  python tampal.py M0339 design.jpg keluar.jpg            satu gambar
       python tampal.py senarai.txt folder_keluar              banyak; setiap baris: M0339<TAB>design.jpg[<TAB>nama.jpg]
       python tampal.py --dekat ...                            hasil dipotong dekat (kotak "dekat" dalam senarai.json; poster >= 40% gambar)
       python tampal.py --petak ...                            hasil segi empat sama 1920x1920 untuk galeri laman; ditolak jika bingkai terpotong di telefon atau kad kedai
       python tampal.py --lama ...                             cara tampal sebelum 28 Dis 2026 (817 gambar My mockup yang tidak ditukar dibuat dengan cara ini)
       python tampal.py --adun-28dis ...                       adunan 28 Dis (kertas diwarnakan cahaya bilik); JANGAN guna untuk produk: warna mockup lari daripada design
Setia warna (31 Dis 2026, pemilik: "mockup kena follow design seed. warna, perkataan, susunan"): cara biasa. Bayang tingkap kekal, tetapi rona kertas dan tinta ikut design,
bukan ikut bilik. Semak hasil dengan qc/skrip/sama_warna.py.
Adunan (28 Dis 2026): cahaya, bayang dan warna bilik jatuh ke atas design (adun_umum.py; bilik cahaya keemasan "emas" guna adun.py). Kedua-dua fail mesti berada di sebelah fail ini.
Perlu: opencv-python, numpy. Folder mockup (senarai.json + bilik/) = MOCKUP_DIR atau folder induk fail ini.

senarai.json: Q = 4 penjuru kertas (kiri atas, kanan atas, kanan bawah, kiri bawah), saiz = saiz bingkai yang dijual,
had = lebar jalur tepi (px, jika berbeza daripada 9), kuat = kekuatan bayang lembut pada poster (biasa 1.12; 2.4 bagi 45 bilik yang bayangnya putus di bingkai), rupa = "kecil" jika poster nampak lebih kecil daripada saiznya.
halangan/M....png = topeng bunga, daun atau kain yang berada di hadapan poster (putih); benda itu kekal di hadapan design.
Nisbah design mesti padan dengan saiz bingkai (beza <=1.5%); jika tidak, kerja itu ditolak supaya design tidak teregang.
"""
import json
import os
import sys

import cv2
import numpy as np

NIS = {"8x10": 4 / 5, "16x20": 4 / 5, "11x14": 11 / 14, "18x24": 3 / 4, "24x36": 2 / 3}
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
srg = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
LL = lin(np.arange(256, dtype=np.float32) / 255).astype(np.float32)


def jalur(B,q,had=9.):
    """topeng tambahan (uint8, saiz B) di luar q yang masih berwarna kertas"""
    lab=cv2.cvtColor(B.astype(np.float32)/255,cv2.COLOR_BGR2LAB);s=np.arange(-9.,20.01,.5);N=240;m=np.zeros(B.shape[:2],np.uint8);hu=[]
    for i in range(4):
        a,b=q[i],q[(i+1)%4];l=np.hypot(*(b-a));d=(b-a)/l;n=np.array([d[1],-d[0]]);p=a+np.linspace(0,l,N)[:,None]*d;XY=(p[:,None]+s[None,:,None]*n).astype(np.float32)
        V=cv2.blur(cv2.remap(lab,XY[...,0],XY[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),(1,5));t=np.full(N,np.nan)
        K=np.median(V[:,s<-3],1);F=np.median(V[:,(s>11)&(s<19)],1);g=np.array([.36,1.69,1.69]);u=F-K;w=(u*u*g).sum(1);Z=((V-K[:,None])*g*u[:,None]).sum(2)/(w[:,None]+1e-6)
        for k in range(N):
            if w[k]<144:continue
            j=np.where((Z[k]<.55)&(s<had))[0]
            if len(j)==0:t[k]=0;continue
            j=j[-1]
            if Z[k][j+1:j+9].mean()<.7:continue
            l0=V[k,:,0];c=np.where((s>=-3)&(s<=s[j]))[0]        # garis gelap = tepi bingkai; bibir cerah selepasnya bukan kertas
            for z in c:
                if l0[z]<=l0[max(z-2,0):z+3].min()+.01 and l0[z:z+11].max()-l0[z]>7 and l0[:z+1].max()-l0[z]>5:j=z;break
            t[k]=max(0,s[j]+.75)
        ok=~np.isnan(t)
        if ok.mean()<.3:hu.append((p[0],p[-1],n,0,0));continue
        t=np.interp(np.arange(N),np.where(ok)[0],t[ok]);f=np.array([np.median(t[max(0,k-7):k+8]) for k in range(N)]);
        if np.median(w)<1200:                 # kayu cerah hampir sewarna kertas: lengkung licin (darjah 2) sahaja
            x=np.linspace(-1,1,N);w1=np.ones(N)
            for _ in range(6):g1=np.polyfit(x,f,2,w=w1);w1=1/np.maximum(abs(f-np.polyval(g1,x)),.7)
            f=np.clip(np.polyval(g1,x),0,had)
        f=np.minimum(f,had);f=cv2.blur(f[None].astype(np.float32),(25,1))[0]
        o=p+f[:,None]*n;e=p-3*n;cv2.fillPoly(m,[np.round(np.r_[e,o[::-1]]*16).astype(np.int32)],255,cv2.LINE_AA,4);hu.append((p[0],p[-1],n,f[0],f[-1]))
    for i in range(4):                       # penjuru antara tepi i-1 (hujung) dan i (mula); titik putih kecil di penjuru bulat
        c=q[i];n0,n1=hu[i-1][2],hu[i][2];t0,t1=hu[i-1][4],hu[i][3];P=np.array([c-3*n0-3*n1,c+n0*t0-3*n1,c+n0*t0+n1*t1,c+n1*t1-3*n0]);cv2.fillPoly(m,[np.round(P*16).astype(np.int32)],255,cv2.LINE_AA,4)
        x0,y0=np.maximum(np.round(c).astype(int)-14,0);x1,y1=x0+29,y0+29;z=lab[y0:y1,x0:x1];yy,xx=np.mgrid[y0:y0+z.shape[0],x0:x0+z.shape[1]];e=np.stack([xx,yy],-1)-c;v0,v1=e@n0,e@n1
        dl=(v0<-3)&(v1<-3);lu=((v0>6)|(v1>6))&(v0<13)&(v1<13)
        if dl.sum()<10 or lu.sum()<10:continue
        K=np.median(z[dl],0);F=np.median(z[lu],0);u=F-K;w=(u*u*[.36,1.69,1.69]).sum()
        if w<1200:continue
        r=((z-K)*[.36,1.69,1.69]*u).sum(2)/w;h=((r<.38)&(np.maximum(v0,v1)>-3)&(v0<t0+3)&(v1<t1+3)).astype(np.uint8);h=h*255;h=cv2.GaussianBlur(h,(3,3),0);m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],h)
    return m
def tampal(B,Q,D,kembang=1.6,had=9.,H=None):
    """sama seperti kedai.tampal tetapi topeng = 4 penjuru + jalur kertas yang masih nampak"""
    c=Q.mean(0);q=[]
    for i in range(4):
        u=(Q[i]-Q[(i+1)%4]);v=(Q[i]-Q[(i-1)%4]);q.append(Q[i]+kembang*(u/np.hypot(*u)+v/np.hypot(*v)))
    q=np.array(q);x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-24,0);x1,y1=np.ceil(q.max(0)).astype(int)+25;R=B[y0:y1,x0:x1];h,w=R.shape[:2];p=q-[x0,y0]
    t=np.hypot(*(p[3]-p[0]));D=cv2.resize(D,None,fx=t/D.shape[0],fy=t/D.shape[0],interpolation=cv2.INTER_AREA) if t<D.shape[0] else D;dh,dw=D.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[-.5,-.5],[dw-.5,-.5],[dw-.5,dh-.5],[-.5,dh-.5]]),p.astype(np.float32));P=cv2.warpPerspective(D,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    m=np.zeros((h,w),np.uint8);cv2.fillConvexPoly(m,np.round(p*16).astype(np.int32),255,cv2.LINE_AA,4);L=LL[R];px=L[m>252][::7];lum=px@np.float32([.0722,.7152,.2126]);ref=np.median(px[lum>np.percentile(lum,70)],0)
    m=np.maximum(m,jalur(R,p,had))
    if H is not None:m=(m*(1-cv2.GaussianBlur(H[y0:y1,x0:x1],(0,0),1.1)/255.)).astype(np.uint8)   # benda di hadapan poster kekal di hadapan
    C=np.clip(L/ref,0,1.12);C=.6*C+.4*(C@np.float32([.0722,.7152,.2126]))[...,None];a=(m/255.).astype(np.float32)[...,None]
    O=srg((LL[P]*C*.9+.010*C)*a+L*(1-a));o=B.copy();o[y0:y1,x0:x1]=(np.clip(O,0,1)*255+.5).astype(np.uint8);return o,q


def sebati(x, B, D, H=None, setia=True):
    """design ditampal bersama cahaya bilik; setia = warna kertas dan tinta ikut design (cara biasa sejak 31 Dis 2026)"""
    q, n, had = np.array(x["Q"], float), int(x["id"][1:]), x.get("had", 9.0)
    if setia and x.get("emas"):
        x = dict(x, kuat=1.25)
    elif x.get("emas"):  # bilik cahaya keemasan M1606-M1715; tingkap di sisi yang condong
        from adun import adun

        return adun(B, q, D, kiri=bool((q[2] - q[1])[1] > (q[3] - q[0])[1]), had=had, H=H, benih=n)
    from adun_umum import adun

    return adun(B, q, D, had=had, H=H, kuat=x.get("kuat", 1.12), sisi="rata" if x.get("sudut") == "Pandangan atas" else None, benih=n, cerah=x.get("cerah"), setia=setia)


def kotak_petak(x, w=1920, h=2880):
    """potongan segi empat sama untuk galeri laman: seluruh lebar bilik, poster penuh di dalam. Bilik jauh: poster di bahagian atas supaya perabot nampak."""
    y = [v[1] for v in x["Q"]]
    y0 = min(y) - .09 * w if x.get("jarak") == "Jauh" else (min(y) + max(y)) / 2 - w / 2
    y0 = int(round(min(max(y0, 0), h - w)))
    return 0, y0, w, y0 + w


def jidar_galeri(x):
    """Jidar terkecil dari tepi kertas ke tepi gambar (pecahan lebar petak) selepas laman memotong petak itu:
    galeri telefon = nisbah 390:368 pada kedudukan 42% (2.4% atas, 3.3% bawah hilang); kad kedai = 4:5 (10% setiap sisi hilang).
    Bingkai mengambil kira-kira 1.5% di luar kertas, jadi < .03 bermaksud bingkai menyentuh atau melepasi tepi."""
    a, b, c, _ = kotak_petak(x)
    w = c - a
    X, Y = [(v[0] - a) / w for v in x["Q"]], [(v[1] - b) / w for v in x["Q"]]
    hilang = 1 - 368 / 390
    return min(min(Y) - .42 * hilang, 1 - .58 * hilang - max(Y), min(X) - .1, .9 - max(X))


def satu(x, design, keluar, folder, dekat=False, petak=False, lama=False, setia=True):
    if dekat and not x.get("dekat"):
        return "GAGAL: mockup ini tiada potongan dekat"
    if petak and jidar_galeri(x) < .03:
        return "GAGAL: bingkai terpotong dalam galeri telefon; pilih mockup lain"
    D = cv2.imread(design)
    if D is None:
        return "GAGAL: design tidak boleh dibuka"
    beza = D.shape[1] / D.shape[0] / NIS[x["saiz"]] - 1
    if abs(beza) > .015:
        return f"GAGAL: nisbah design {beza * 100:+.1f}% daripada bingkai {x['saiz']}; guna fail design untuk saiz itu"
    h = os.path.join(folder, "halangan", x["id"] + ".png")
    H = cv2.imread(h, 0) if os.path.exists(h) else None  # benda di hadapan poster
    B = cv2.imread(os.path.join(folder, "bilik", x["id"] + ".jpg"))
    o = tampal(B, np.array(x["Q"], float), D, had=x.get("had", 9.0), H=H)[0] if lama else sebati(x, B, D, H, setia)
    if dekat or petak:
        x0, y0, x1, y1 = x["dekat"] if dekat else kotak_petak(x)
        o = o[y0:y1, x0:x1]
    os.makedirs(os.path.dirname(os.path.abspath(keluar)), exist_ok=True)
    cv2.imwrite(keluar, o, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return "SIAP"


if __name__ == "__main__":
    F = os.environ.get("MOCKUP_DIR") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    S = {x["id"]: x for x in json.load(open(os.path.join(F, "senarai.json")))}
    A = [a for a in sys.argv[1:] if a not in ("--dekat", "--petak", "--lama", "--adun-28dis")]
    if len(A) == 3:
        K = [tuple(A)]
    elif len(A) == 2:
        K = []
        for b in open(A[0]).read().splitlines():
            if b.strip():
                c = b.split("\t")
                K.append((c[0], c[1], os.path.join(A[1], c[2] if len(c) > 2 else f"{c[0]}-{os.path.splitext(os.path.basename(c[1]))[0]}.jpg")))
    else:
        raise SystemExit(__doc__)
    gagal = 0
    for m, d, k in K:
        r = satu(S[m], d, k, F, "--dekat" in sys.argv, "--petak" in sys.argv, "--lama" in sys.argv, "--adun-28dis" not in sys.argv)
        gagal += r != "SIAP"
        print(m, r, k, flush=True)
    raise SystemExit(1 if gagal else 0)
