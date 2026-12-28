"""pembetulan kecil pada bilik (penuh 1920x2880): tombol, tompok kertas, tingkap, potongan"""
import cv2,numpy as np,json
B='/mnt/project-files/mockup-ai/my-mockup/bilik/'; S={x['id']:x for x in json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'))}
baca=lambda m:cv2.imread(B+m+'.jpg'); simpan=lambda m,I:cv2.imwrite(f'bilik/{m}.jpg',I,[1,95])
def klon(I,src,dst,saiz,asal=None):
    """src, dst = pusat; saiz = (kiri, atas, kanan, bawah)"""
    a,b,c,d=map(int,saiz); sx,sy=map(int,map(round,src)); dx,dy=map(int,map(round,dst)); P=(I if asal is None else asal)[sy-b:sy+d,sx-a:sx+c]; m=np.full(P.shape[:2],255,np.uint8)
    return cv2.seamlessClone(P,I,m,(dx-a+P.shape[1]//2,dy-b+P.shape[0]//2),cv2.NORMAL_CLONE)
def zon(a,b,c,d): return a,b,960/max(c-a,(d-b)*1.6)
def P(z,x,y): return z[0]+x/z[2],z[1]+y/z[2]
def cahaya(I,J,p,r,f):
    """lembutkan bayang tombol yang disalin (tombol sendiri kekal)"""
    h,w=I.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); t=np.clip((np.hypot((xx-p[0])/r[0],(yy-p[1])/r[1])-1)/.25,0,1)[...,None]; return np.clip(J*(1-t)+(J*f+I.astype(np.float32)*(1-f))*t+.5,0,255).astype(np.uint8)
# tombol
z=zon(150,2150,1800,2750); I=baca('M1704'); k=1/z[2]; J=klon(I,P(z,335,102),P(z,690,134),(20*k,24*k,66*k,62*k)); simpan('M1704',cahaya(I,J,P(z,690,134),(14*k,18*k),.5))
z=zon(50,1900,1700,2800); I=baca('M1676'); k=1/z[2]; simpan('M1676',klon(I,P(z,498,223),P(z,605,212),(13*k,18*k,14*k,20*k)))
z=zon(350,1900,1920,2750); I=baca('M1686'); k=1/z[2]; J=klon(I,P(z,230,240),P(z,598,290),(18*k,22*k,64*k,80*k)); simpan('M1686',cahaya(I,J,P(z,598,290),(13*k,15*k),.5))
z=zon(0,1650,1920,2800); I=baca('M1566'); k=1/z[2]; A=I.copy(); I=klon(I,P(z,510,250),P(z,510,150),(30*k,38*k,56*k,38*k),A); I=klon(I,P(z,802,121),P(z,330,121),(42*k,24*k,92*k,48*k),A); gx=int(P(z,330,0)[0]); I[:,gx-9:gx+9]=np.minimum(I[:,gx-9:gx+9],A[:,gx-9:gx+9]); simpan('M1566',I)
z=zon(0,2100,1920,2880); I=baca('M1576'); k=1/z[2]; A=I.copy(); simpan('M1576',klon(I,P(z,473,290),P(z,473,157),(34*k,34*k,150*k,62*k),A))
# tompok kertas
def kotak(m):
    q=np.array(S[m]['Q']); a=np.maximum(q.min(0)-120,0).astype(int); b=(q.max(0)+120).astype(int); s=min(480/(b-a)[0],700/(b-a)[1]); return q,a,s
def dalamkertas(I,q,e=0):
    k=np.zeros(I.shape[:2],np.uint8); cv2.fillPoly(k,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4); return k
def cermin(m,x0,s,sisi,lembut=10):
    I=baca(m); q,a,k=kotak(m); X0=a[0]+x0/k; h,w=I.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); d=np.abs(xx-X0); arah=1 if sisi=='kiri' else -1
    mx=X0+arah*d; my=yy-2*s*d if sisi=='kiri' else yy+2*s*d; t0,t1=q[:,1].min()+16,q[:,1].max()-16; my=np.where(my<t0,2*t0-my,my); my=np.where(my>t1,2*t1-my,my); J=cv2.remap(cv2.bilateralFilter(I,9,8,5),mx.astype(np.float32),np.clip(my,q[:,1].min()+14,q[:,1].max()-14).astype(np.float32),cv2.INTER_LINEAR)
    al=np.clip(((X0-xx) if sisi=='kiri' else (xx-X0))/lembut,0,1)*(dalamkertas(I,q)/255.); simpan(m,(I*(1-al[...,None])+J*al[...,None]+.5).astype(np.uint8))
cermin('M1209',74,.68,'kiri'); cermin('M1230',112,-.5,'kiri'); cermin('M1228',92,.7,'kiri'); cermin('M1030',416,.5,'kanan')
# M0088: bayang bentuk burung
I=baca('M0088'); q,a,k=kotak('M0088'); x0,x1,y0,y1=[int(v) for v in (a[0]+334/k,a[0]+404/k,a[1]+66/k,a[1]+124/k)]; mk=np.zeros(I.shape[:2],np.uint8); mk[y0:y1,x0:x1]=255; pad=60; C=I[y0-pad:y1+pad,x0-pad:x1+pad]; r=8; c=cv2.resize(C,None,fx=1/r,fy=1/r,interpolation=cv2.INTER_AREA); mc=(cv2.resize(mk[y0-pad:y1+pad,x0-pad:x1+pad],c.shape[1::-1],interpolation=cv2.INTER_AREA)>0).astype(np.uint8)*255
f=cv2.GaussianBlur(cv2.inpaint(c,mc,5,cv2.INPAINT_NS),(0,0),1.5); f=cv2.resize(f,C.shape[1::-1],interpolation=cv2.INTER_CUBIC).astype(np.float32)+np.random.default_rng(1).normal(0,1.1,C.shape[:2])[...,None]; al=cv2.GaussianBlur(mk,(0,0),7)[y0-pad:y1+pad,x0-pad:x1+pad,None]/255.; I[y0-pad:y1+pad,x0-pad:x1+pad]=np.clip(C*(1-al)+f*al+.5,0,255).astype(np.uint8); simpan('M0088',I)
# M0994: tanda bersegi, guna petak tingkap sebelah (satu jarak tiang tingkap)
I=baca('M0994'); q,a,k=kotak('M0994'); dx,dy=-193/k,58/k; J=cv2.warpAffine(I,np.float32([[1,0,-dx],[0,1,-dy]]),I.shape[1::-1],flags=cv2.INTER_LINEAR); al=np.zeros(I.shape[:2],np.uint8); cv2.fillPoly(al,[np.int32([[a[0]+x/k,a[1]+y/k] for x,y in ((362,60),(480,60),(480,243),(362,262))])],255); al=(cv2.GaussianBlur(al,(0,0),14)/255.)*(dalamkertas(I,q)/255.); simpan('M0994',(I*(1-al[...,None])+J*al[...,None]+.5).astype(np.uint8))
# M0697: bawah tingkap serong
I=baca('M0697'); h,w=I.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); x0,k,ya,yb=1668.,.74,1250.,2090.; d=np.clip(xx-x0,0,None); ys=1722+.18*d      # ambang tingkap: cerun .92 -> .18 (sejajar dengan garis kaki dinding)
wt=np.where(yy<ys,(yy-ya)/(ys-ya),(yb-yy)/(yb-ys)).clip(0,1); I=cv2.remap(I,xx,(yy+k*d*wt).astype(np.float32),cv2.INTER_CUBIC); simpan('M0697',I); cv2.imwrite('cuba/t0697a.jpg',I[900:2400,1400:])
# M1317: potong supaya kerusi bercantum tiada dalam gambar
x=S['M1317']; I=baca('M1317'); W=1408; H=2112; x0,y0=0,40; C=I[y0:y0+H,x0:x0+W]; C=cv2.resize(C,(1920,2880),interpolation=cv2.INTER_LANCZOS4); bl=cv2.GaussianBlur(C,(0,0),1.6); C=cv2.addWeighted(C,1.45,bl,-.45,0); simpan('M1317',C); f=1920/W; json.dump({'M1317':[[ (u-x0)*f,(v-y0)*f] for u,v in x['Q']]},open('q-baharu.json','w'))
def pot(m,a,b,c,d):
    A=[baca(m)[b:d,a:c],cv2.imread(f'bilik/{m}.jpg')[b:d,a:c]]; o=[]
    for C in A: s=min(480/C.shape[1],560/C.shape[0]); C=cv2.resize(C,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); Z=np.full((570,484,3),255,np.uint8); Z[:C.shape[0],:C.shape[1]]=C; o.append(Z)
    cv2.putText(o[0],m,(5,560),0,.6,(0,0,200),2); return np.hstack(o)
V=[('M1704',150,2150,1800,2750),('M1566',0,1650,1920,2800),('M1576',0,2100,1920,2880),('M1676',50,1900,1700,2800),('M1686',350,1900,1920,2750)]+[(m,*kotak(m)[1],*(kotak(m)[0].max(0)+120).astype(int)) for m in ('M1209','M1230','M1228','M1030','M0088','M0994')]+[('M1317',0,0,1920,2880)]
T=[pot(*v) for v in V]; cv2.imwrite('cuba/bb1.jpg',np.vstack([np.hstack(T[i:i+2]) for i in (0,2,4)]),[1,92]); cv2.imwrite('cuba/bb2.jpg',np.vstack([np.hstack(T[i:i+2]) for i in (6,8,10)]),[1,92])
