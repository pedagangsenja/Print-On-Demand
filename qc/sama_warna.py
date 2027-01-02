"""QC WARNA + KATA: warna kertas, warna tinta dan setiap perkataan dalam mockup mesti SAMA dengan design seed
(Azim 31 Dis 2026: "mockup kena follow design seed. warna, perkataan, susunan perkataan ... agar customer tak complain, tunjuk kaler lain, yang datang kaler lain").
Pasangan sama_susunan.py (susunan + saiz baris). Membanding GAMBAR SIAP, bukan rekod. Keputusan: gudang/produk/<SEED>/_semakan/warna.json; tambah_produk.py woo / terbit menolak jika gagal / tiada.

guna: python3 sama_warna.py SD059B [--id SD059B-0004 ...] [--keluar hasil.json]     semua di gudang: 7 fail induk (tar) + design.webp + mockup
      python3 sama_warna.py --mockup M1234 raw_4x5.png mockup.webp                 satu mockup petak lawan fail nisbah bilik itu
      python3 sama_warna.py --rata design.png lain1.png [lain2.jpg ...]            gambar rata: fail cetak / digital / gambar design (mesti tepat)
Apa diukur (CIELAB; L = terang, a/b = rona). Cahaya bilik boleh mengubah TERANG (bayang tingkap), tetapi tidak boleh mengubah RONA kertas atau tinta:
  kertas  rona kertas di tempat terang, dan di tempat teduh, lawan kertas design
  kebiruan kertas cerah jadi lebih sejuk daripada design (mata sangat peka dalam bilik hangat; ini aduan asal Azim pada calm-be-still)
  gelap   kertas keseluruhan terlalu gelap / kelabu berbanding design
  tinta   setiap warna tinta selepas bayang bilik ditolak (hitam jadi kelabu, navy jadi kelabu biru, merah pudar)
  kata    setiap perkataan dibanding satu-satu di tempatnya; perkataan hilang, bertukar atau beralih = gagal
Had diukur, bukan diteka: lihat HAD di bawah."""
import sys,os,json,glob,time,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
cv2.setNumThreads(1)
G='/mnt/project-files/gudang/produk';MM=os.environ.get('MOCKUP_DIR','/mnt/project-files/mockup-ai/my-mockup')
NZ={'8x10':'4x5','16x20':'4x5','11x14':'11x14','18x24':'3x4','24x36':'2x3'}
HAD={'kertas':2.6,'teduh':3.5,'gelap':-9.,'sejuk':-.5,'tinta':10.,'rona_tinta':4.,'nipis':22.,'kata':.80,'coret':.26,'rata':2.,'tinta_rata':5.,'coret_rata':.35}
W=900;Y3=np.float32([.0722,.7152,.2126])
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).astype(np.float32)
srg=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055).astype(np.float32)
LUT=lin(np.arange(256)/255.)
lab=lambda im:cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
labl=lambda x:cv2.cvtColor(srg(np.clip(x,0,1)),cv2.COLOR_BGR2LAB)
ab=lambda v:float(np.hypot(v[1],v[2]))
_S={}
def bilik(m):
    if not _S:_S.update({x['id']:x for x in json.load(open(MM+'/senarai.json'))})
    return _S[m]
def petak(x,w=1920,h=2880):                       # sama seperti kotak_petak dalam tampal.py
    y=[v[1] for v in x['Q']];y0=min(y)-.09*w if x.get('jarak')=='Jauh' else (min(y)+max(y))/2-w/2;y0=int(round(min(max(y0,0),h-w)));return 0,y0,w,y0+w
def kertas_design(D):
    """warna kertas = warna paling banyak di jalur tepi (bukan seluruh gambar: huruf tebal boleh lebih luas daripada kertas)"""
    t=max(D.shape[1]//40,2);z=np.concatenate([D[:t].reshape(-1,3),D[-t:].reshape(-1,3),D[:,:t].reshape(-1,3),D[:,-t:].reshape(-1,3)]).astype(np.int32)[None];v,n=np.unique(z[...,0]<<16|z[...,1]<<8|z[...,2],return_counts=True);k=int(v[n.argmax()]);return np.array([k>>16,k>>8&255,k&255],np.uint8)
def rata(im,D,x):
    """(mockup diluruskan, design pada ketajaman mockup yang sama, topeng boleh dinilai)"""
    a,b,c,d=petak(x);s=im.shape[1]/(c-a);q=np.array(x['Q'],float);u=lambda i,j:(q[i]-q[j%4])/np.hypot(*(q[i]-q[j%4]))
    Q=np.float32((np.array([q[i]+1.6*(u(i,i+1)+u(i,i-1)) for i in range(4)])-[a,b])*s);H=round(W*D.shape[0]/D.shape[1])
    T=cv2.getPerspectiveTransform(Q,np.float32([[0,0],[W,0],[W,H],[0,H]]));R=cv2.warpPerspective(im,T,(W,H),flags=cv2.INTER_LINEAR)
    pw=int(max(np.hypot(*(Q[1]-Q[0])),np.hypot(*(Q[2]-Q[3]))));k=cv2.resize(D,(pw,round(pw*H/W)),interpolation=cv2.INTER_AREA)
    F=cv2.getPerspectiveTransform(np.float32([[0,0],[k.shape[1],0],[k.shape[1],k.shape[0]],[0,k.shape[0]]]),Q);m=cv2.warpPerspective(k,F,(im.shape[1],im.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    P=cv2.warpPerspective(cv2.GaussianBlur(m,(0,0),.65),T,(W,H),flags=cv2.INTER_LINEAR)
    ok=np.zeros((H,W),bool);t=round(W*.03);ok[t:-t,t:-t]=True;h=f"{MM}/halangan/{x['id']}.png"
    if os.path.exists(h):z=cv2.resize(cv2.imread(h,0)[b:d,a:c],im.shape[1::-1]);ok&=cv2.dilate(cv2.warpPerspective(z,T,(W,H)),np.ones((41,41)))<10
    return R,P,ok
def cahaya(R,P,ok,pc):
    """terang bilik di setiap titik (satu nombor, tiada rona), dibaca dari bahagian cerah design"""
    lr,lp=LUT[R]@Y3,LUT[P]@Y3;cerah=float(LUT[pc]@Y3)>.25;w=((lp>.9*float(LUT[pc]@Y3)) if cerah else (lp>.6*np.percentile(lp[ok],99.7)))&ok
    w=w.astype(np.float32);n=lr/np.maximum(lp,1e-3)*w;z8=(w.shape[1]//6,w.shape[0]//6);k=lambda v,g:cv2.resize(cv2.GaussianBlur(cv2.resize(v,z8,interpolation=cv2.INTER_AREA),(0,0),g/6),w.shape[::-1],interpolation=cv2.INTER_LINEAR)
    q,z=(cv2.GaussianBlur(n,(0,0),5),cv2.GaussianBlur(w,(0,0),5)) if cerah else (k(n,22),k(w,22));a,b=k(n,60),k(w,60);t=float(np.median(n[w>0])) if w.any() else 1.;a=(a+.02*t)/(b+.02);return np.where(z>.02,q/np.maximum(z,1e-4),a)     # jauh daripada tinta: anggaran luas, kemudian median
def lebih(A,B,ok,tahan=1):
    """[kuasa, x, y] coretan yang ada dalam satu gambar sahaja (huruf bertukar, hilang atau tambahan), tahan anjakan `tahan` px"""
    k=np.ones((2*tahan+1,)*2,np.uint8);best=[0.,0,0]
    for p,q in((A,B),(B,A)):
        d=np.where(ok,p-cv2.dilate(q,k),0);d=cv2.GaussianBlur(np.clip(d,0,1.2),(0,0),1.2);y,x=np.unravel_index(d.argmax(),d.shape)
        if d[y,x]>best[0]:best=[round(float(d[y,x]),3),int(x),int(y)]
    return best
def kata(R,P,C,ok,pc):
    """[(padanan, kotak)] setiap perkataan; dibaca pada gambar yang bayangnya sudah ditolak"""
    f=lambda x:cv2.cvtColor(np.clip(x*255,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)
    o,p=f(srg(LUT[R]/np.maximum(C,.02)[...,None])),f(P/255.);c=cv2.cvtColor(pc[None,None].astype(np.uint8),cv2.COLOR_BGR2LAB)[0,0].astype(np.float32)
    dp=np.linalg.norm(p-c,axis=2);u=np.median((p-c)[dp>.6*np.percentile(dp,99.5)],0);u/=np.linalg.norm(u)+1e-6;A,B=(p-c)@u,(o-c)@u          # paksi kertas -> tinta
    mx=np.percentile(A,99.7);b=(A>.3*mx).astype(np.uint8);H=b.shape[0];n,l,s,_=cv2.connectedComponentsWithStats(b)
    h=np.median([v[3] for v in s[1:] if v[4]>12]) if n>1 else 10;j=int(np.clip(h*.45,3,26));baki=lebih(A/mx,B/mx,ok);n,l,s,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((max(j//3,1),j),np.uint8)));o=[]
    for x,y,w,t,k in s[1:]:
        if k<30 or w<6 or t<4:continue
        g=2;y0,y1,x0,x1=max(y-g,0),min(y+t+g,H),max(x-g,0),min(x+w+g,W)
        if not ok[y0:y1,x0:x1].all():continue
        z=A[y0:y1,x0:x1];e=4;q=cv2.copyMakeBorder(B,e,e,e,e,cv2.BORDER_REPLICATE)[y0:y1+2*e,x0:x1+2*e]
        # jalur demi jalur: perkataan panjang dipotong supaya satu huruf yang lain tidak tersembunyi
        L=max(int(t*1.6),24)
        for a in range(0,max(w-L//2,1),L):
            zz=z[:,a:a+L+4]
            if zz.max()<.4*mx or zz.std()<2:continue
            o.append((round(float(cv2.matchTemplate(q[:,a:a+zz.shape[1]+2*e],zz,cv2.TM_CCOEFF_NORMED).max()),3),int(x0+a),int(y0),int(zz.shape[1]),int(t)))
    return o,baki
def tinta_design(D,pl):
    """[(Lab, peratus)] warna tinta sebenar dalam design (>= 3% daripada tinta)"""
    d=D[::2,::2].reshape(-1,3).astype(np.int32);k=(d[:,0]>>3)<<10|(d[:,1]>>3)<<5|d[:,2]>>3;u,i,n=np.unique(k,return_index=True,return_counts=True);v=lab(d[i][None].astype(np.uint8))[0];z=np.linalg.norm(v-pl,axis=1)>18;v,n=v[z],n[z];o=[];s=n.sum()
    for q in np.argsort(-n):
        if n[q]<.03*s or len(o)>=5:break
        if all(np.linalg.norm(v[q]-w)>14 for w,_ in o):o.append((v[q],float(n[q]/s)))
    return o
def ukur(im,D,x):
    R,P,ok=rata(im,D,x);pc=kertas_design(D);pl=lab(pc[None,None].astype(np.uint8))[0,0];r,p=lab(R),lab(P);K=np.linalg.norm(p-pl,axis=2)
    kt=(cv2.erode((K<1.5).astype(np.uint8),np.ones((9,9)))>0)&ok;X=r[kt];C=cahaya(R,P,ok,pc)
    if len(X)<500:return {'ralat':'kertas tidak nampak'}
    l=X[:,0];lo,hi=np.percentile(l,[25,60]);t,g=X[l>=hi].mean(0),X[l<=lo].mean(0)
    k=lambda v:v-pl*np.float32([1,1,1])*np.float32([1,(v[0]+16)/(pl[0]+16),(v[0]+16)/(pl[0]+16)]) if pl[0]>40 else v-pl     # rona mengecil bersama terang (kertas yang sama dalam bayang)
    o={'kertas':[round(float(q),1) for q in k(t)],'teduh':[round(float(q),1) for q in k(g)],'gelap':round(float(np.median(l)-pl[0]),1),'L':round(float(pl[0]),1)}
    M=labl(LUT[P]*C[...,None]);d=r-M;T=[]
    for v,peratus in tinta_design(D,pl):
        z=np.linalg.norm(p-v,axis=2);q=(cv2.erode((z<5).astype(np.uint8),np.ones((3,3)))>0)&ok;n=0
        if q.sum()<60:                              # huruf nipis dalam bilik jauh: tiada bahagian penuh; guna piksel paling hampir, terang dinilai longgar
            q=ok&(K>25);n=1
            if q.sum()<60:continue
            q&=z<=np.percentile(z[q],8)
            if z[q].max()>45:continue
        T.append([round(float(u),1) for u in np.r_[np.median(d[q],0),v,n]])
    o['tinta']=T
    if x.get('halangan'):                           # hujung bunga di tepi poster bukan huruf: nilai coretan di kawasan perkataan sahaja
        j=round(K.shape[1]*.02);y,z=(np.where((K>25).any(i))[0] for i in(1,0));q=np.zeros_like(ok);q[max(0,y[0]-j):y[-1]+j,max(0,z[0]-j):z[-1]+j]=True;ok=ok&q
    k,o['coret']=kata(R,P,C,ok,pc);o['kata']=sorted(k)[:3];return o
def nilai(o):
    if 'ralat' in o:return ['ralat']
    g=[]
    if ab(o['kertas'])>HAD['kertas']:g.append('kertas')
    if ab(o['teduh'])>HAD['teduh']:g.append('teduh')
    if o['L']>40 and min(o['kertas'][2],o['teduh'][2])<HAD['sejuk']:g.append('kebiruan')
    if o['gelap']<HAD['gelap'] or o['gelap']>HAD['tinta']:g.append('gelap')
    if any(ab(t)>HAD['rona_tinta'] or abs(t[0])>HAD['nipis' if t[6] else 'tinta'] for t in o['tinta']):g.append('tinta')
    if not o['kata'] or o['kata'][0][0]<HAD['kata'] or o['coret'][0]>HAD['coret']:g.append('kata')
    return g
def kelompok(im,pl,ruang,had=.45):
    """potongan dakwat (0..1) setiap kumpulan baris yang dipisah ruang kosong > `ruang` x lebar blok"""
    K=np.linalg.norm(lab(im)-pl,axis=2);K=K/max(np.percentile(K,99.5),20);q=K>had;H,W_=q.shape;t=round(W_*.012);q[:t]=q[-t:]=False;q[:,:t]=q[:,-t:]=False
    y=np.where(q.sum(1)>1)[0]
    if len(y)<8:return []
    x=np.where(q.any(0))[0];lebar=x[-1]-x[0];c=np.where(np.diff(y)>max(ruang*lebar,1))[0];o=[]
    for i,j in zip(np.r_[y[0],y[c+1]],np.r_[y[c],y[-1]]):
        x=np.where(q[i:j+1].any(0))[0];o.append(K[i:j+1,x[0]:x[-1]+1])
    return o
def kelompok2(A,B):
    """[kuasa, x, y] dakwat setiap kumpulan huruf A yang tiada dalam B dalam jarak 5% lebar blok; dua blok selebar 1000 px.
    Untuk baris yang tidak dapat dipisah dengan ruang kosong mendatar (ekor "y" di sebelah baris bawah, SD019A)."""
    A,B=(cv2.resize(np.clip(v,0,1).astype(np.float32),(1000,max(8,round(1000*v.shape[0]/v.shape[1]))),interpolation=cv2.INTER_AREA) for v in(A,B));j=50;k=np.ones((3,3),np.uint8)
    n,L,S,_=cv2.connectedComponentsWithStats(cv2.dilate((A>.2).astype(np.uint8),np.ones((3,25),np.uint8)));B=cv2.copyMakeBorder(B,j,j+max(0,A.shape[0]-B.shape[0]),j,j,cv2.BORDER_CONSTANT);best=[0.,0,0]
    for i in range(1,n):
        x,y,w,h,m=S[i]
        if m<60:continue
        p0=np.where(L[y:y+h,x:x+w]==i,A[y:y+h,x:x+w],0).astype(np.float32);d1=[9.,0,0]
        for s in(1.,.99,1.01,.98,1.02,.97,1.03,.96,1.04,.95,1.05):     # saiz relatif boleh lari 5% (had QC SAMA)
            p=p0 if s==1 else cv2.resize(p0,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);h,w=p.shape;W=B[y:y+h+2*j,x:x+w+2*j]
            if W.shape[0]<h or W.shape[1]<w:continue
            _,_,_,(u,v)=cv2.minMaxLoc(cv2.matchTemplate(W,p,cv2.TM_CCORR_NORMED));d=cv2.GaussianBlur(np.clip(p-cv2.dilate(W[v:v+h,u:u+w],k),0,1.2),(0,0),1.2);b,c=np.unravel_index(d.argmax(),d.shape)
            if d[b,c]<d1[0]:d1=[round(float(d[b,c]),3),int(x+c),int(y+b)]
            if d1[0]<.2:break
        if d1[0]>best[0]:best=d1
        if best[0]>HAD['coret_rata']:break
    return best
def rata_sama(a,b):
    """dua gambar rata (design, digital, cetak): [beza kertas, beza tinta terbesar, coret terbesar, x, y] - tiada cahaya bilik, jadi mesti tepat"""
    pa,pb=(lab(kertas_design(v)[None,None])[0,0] for v in(a,b));k=float(np.linalg.norm(pa-pb));A,B=tinta_design(a,pa),tinta_design(b,pb)
    t=max([min([float(np.linalg.norm(v-w)) for w,_ in B] or [99.]) for v,q in A if q>.1] or [99.]);best=[None,0,0]
    for had,ruang in((h,r) for h in(.45,.2) for r in(.0,.004,.008,.015,.03,.06,9.)):     # jarak antara baris boleh berbeza ikut nisbah: cari pembahagian yang sepadan; .2 = skrip pudar (SD018A)
        if had<.45 and best[0] is not None and best[0]<=HAD['coret_rata']:break
        x,y=kelompok(a,pa,ruang,had),kelompok(b,pb,ruang,had)
        if not x or len(x)!=len(y):continue
        c=[0.,0,0]
        for p,q in zip(x,y):
            if min(p.shape[1]/a.shape[1],q.shape[1]/b.shape[1])>.96:continue      # garisan dari tepi ke tepi (SD023A): panjangnya memang ikut nisbah
            h,w=min(p.shape[0],q.shape[0]),min(p.shape[1],q.shape[1]);f=lambda v:cv2.copyMakeBorder(np.clip(cv2.resize(v,(w,h),interpolation=cv2.INTER_AREA),0,1),6,6,6,6,cv2.BORDER_CONSTANT).astype(np.float32)
            # blok bersambung yang tinggi (SD039A: skrip di atas huruf gergasi): anjakan 5 px daripada 1200 bukan beza yang dilihat pembeli
            P,Q=f(p),f(q);_,_,_,(u,v)=cv2.minMaxLoc(cv2.matchTemplate(Q,P[4:-4,4:-4],cv2.TM_CCOEFF_NORMED));Q=cv2.warpAffine(Q,np.float32([[1,0,4-u],[0,1,4-v]]),Q.shape[::-1])
            d=lebih(P,Q,np.ones(P.shape,bool),5 if ruang<.01 and h>300 else 1);c=max(c,d,key=lambda v:v[0])
        if best[0] is None or c[0]<best[0]:best=c
        if best[0]<.2:break
    if best[0] is not None and best[0]>HAD['coret_rata']:
        x,y=kelompok(a,pa,9.),kelompok(b,pb,9.)
        if x and y:best=min(best,max(kelompok2(x[0],y[0]),kelompok2(y[0],x[0]),key=lambda v:v[0]),key=lambda v:v[0])
    return [round(k,2),round(t,2)]+best
def nilai_rata(v):return (['kertas'] if v[0]>HAD['rata'] else [])+(['tinta'] if v[1]>HAD['tinta_rata'] else [])+(['kata'] if v[2] is not None and v[2]>HAD['coret_rata'] else [])
def satu(k):
    from sama_susunan import CK
    r=lambda z:cv2.imread(f'{CK}/{k}_{z}.png');D=r('2x3');R={'rata':{},'mockup':{}}
    if D is None:return k,{'ralat':'tiada fail induk 2x3'}
    for z in('3x4','4x5','5x7','11x14','letter','a'):x=r(z);R['rata'][z]=[['tiada fail'],None] if x is None else (lambda v:[nilai_rata(v),v])(rata_sama(D,x))
    q=cv2.imread(f'{G}/{k.split('-')[0]}/{k}/{k}-design.webp');R['rata']['design']=[['tiada fail'],None] if q is None else (lambda v:[nilai_rata(v),v])(rata_sama(D,q))
    for p in sorted(glob.glob(f'{G}/{k.split('-')[0]}/{k}/{k}-M*.webp')):m=p[-10:-5];o=ukur(cv2.imread(p),r(NZ[bilik(m)['saiz']]),bilik(m));R['mockup'][m]=[nilai(o),o]
    return k,R
def main():
    a=sys.argv[1:]
    if not a:sys.exit(__doc__)
    if a[0]=='--mockup':o=ukur(cv2.imread(a[3]),cv2.imread(a[2]),bilik(a[1]));g=nilai(o);print('GAGAL '+', '.join(g) if g else 'LULUS',json.dumps(o));sys.exit(bool(g))
    if a[0]=='--rata':
        D=cv2.imread(a[1]);e=0;f=lambda x:cv2.resize(x,(1200,round(1200*x.shape[0]/x.shape[1])),interpolation=cv2.INTER_AREA)
        for p in a[2:]:v=rata_sama(f(D),f(cv2.imread(p)));g=nilai_rata(v);e+=bool(g);print('GAGAL '+', '.join(g) if g else 'LULUS',v,p)
        sys.exit(bool(e))
    import tarfile;from sama_susunan import tempatan,slugmap,kecil
    s=a[0];ids=[x for x in a[a.index('--id')+1:] if x.startswith(s+'-')] if '--id' in a else sorted(os.path.basename(p) for p in glob.glob(f'{G}/{s}/{s}-[0-9]*') if os.path.isdir(p));S=slugmap(s);J=[]
    for t in map(tempatan,sorted(glob.glob(f'{G}/{s}/induk-digital-*.tar'))):
        for x in tarfile.open(t):
            q=x.name.split('/')
            if x.name.endswith('.png') and len(q)>1 and (S.get(q[-2]) or q[-2]) in ids:J.append((t,x.offset_data,x.size,S.get(q[-2]) or q[-2],q[-1][:-4]))
    with ProcessPoolExecutor(int(os.environ.get('N',4))) as e:list(e.map(kecil,J,chunksize=4));H=dict(e.map(satu,ids,chunksize=2))
    f=f'{G}/{s}/_semakan/warna.json';os.makedirs(os.path.dirname(f),exist_ok=True);o=json.load(open(f)) if os.path.exists(f) else {}
    for k,r in H.items():o[k]={'lulus':'ralat' not in r and len(r['mockup'])>0 and not any(v[0] for d in('rata','mockup') for v in r[d].values()),'tarikh':time.strftime('%Y-%m-%d'),'had':HAD,**r}
    j=lambda v:v.item() if hasattr(v,'item') else str(v)
    json.dump(o,open(f+'.tmp','w'),ensure_ascii=False,indent=0,default=j);os.replace(f+'.tmp',f)
    if '--keluar' in a:json.dump(H,open(a[a.index('--keluar')+1],'w'),indent=0,default=j)
    import collections;g=gm=gr=0;c=collections.Counter()
    for k,r in H.items():
        if 'ralat' in r:print('RALAT',k,r['ralat']);g+=1;continue
        n=[f"{z}({','.join(v[0])})" for z,v in r['rata'].items() if v[0]];m=[f"{z}({','.join(v[0])})" for z,v in r['mockup'].items() if v[0]];gr+=len(n);gm+=len(m);c.update(y for v in r['mockup'].values() for y in v[0])
        if n or m:g+=1;print('GAGAL',k,'fail:',' '.join(n) or '-','| mockup:',' '.join(m) or '-')
    print(f"{s}: {len(H)} design; {g} GAGAL ({gr} fail digital / design berbeza, {gm} daripada {sum(len(r.get('mockup',{})) for r in H.values())} mockup) {dict(c)}");sys.exit(bool(g))
if __name__=='__main__':main()
