import json,cv2,os,collections,numpy as np
from concurrent.futures import ThreadPoolExecutor as X
P='/mnt/project-files/mockup-ai/my-mockup/'; src=open('/root/ad2/siapkan.py').read(); G=dict(z.split(':') for z in src.split("for z in '")[1].split("'")[0].split()); B=src.split("BAIKI='")[1].split("'")[0].split()
S={x['id']:x for x in json.load(open(P+'senarai.json'))}; T=sorted(f[:5] for f in os.listdir('/root/ad2/w')); I=set(os.listdir(P+'induk')); NB='/mnt/project-files/mockup-ai/mockup-general/300/bilik/'
J=[('bilik',NB+f'{n}.jpg',P+f'bilik/{m}.jpg') for m,n in G.items()]+[('baiki',f'/root/ad2/bilik/{m}.jpg',P+f'bilik/{m}.jpg') for m in B]+[('induk',f'/root/ad2/akhir/{m}.jpg',P+f'induk/{m}.jpg') for m in T if m+'.jpg' in I]
def f(j):
    A,C=cv2.imread(j[1]),cv2.imread(j[2]); return j[0],'ok' if A.shape==C.shape and not cv2.absdiff(A,C).any() and b'ns.adobe.com/xap' in open(j[2],'rb').read(9000) else 'BEZA '+j[2][-9:]
with X(8) as p: print(collections.Counter(p.map(f,J)))
print(len(S),sum('cerah' in x for x in S.values()),sum(x.get('ganti')=='audit perempuan 28 Dis' for x in S.values()),sum('baiki' in x for x in S.values()))
L='M0582 M1049 M1289 M0210 M0639 M1293 M0920 M0813 M1292 M0546 M0033 M1287 M0355 M0162 M1296 M0869 M0132 M1294 M0223 M0110 M1288 M0536 M0505 M1295'.split(); print('produk',[m for m in L if m in T])
D=json.load(open(P+'dibuang/senarai.json'))[-26:]; print(all(os.path.exists(P+f"dibuang/bilik/{x['id']}_{x['nama']}.jpg") for x in D))
# sebelum | selepas
V=['M0033','M0355','M0793','M1441','M1469','M1509','M1317','M0610']; r=[]
def w(m,z):
    f=next(q for q in ([f'/root/au/w/{m}.webp',f'/root/au/lw/{m}.webp'] if z else [f'/root/ad2/w/{m}.webp']) if os.path.exists(q)); return cv2.resize(cv2.imread(f),(440,660),interpolation=cv2.INTER_AREA)
for m in V:
    a=np.hstack([w(m,1),np.full((660,8,3),255,np.uint8),w(m,0)]); k=np.full((64,a.shape[1],3),255,np.uint8); cv2.putText(k,m+'  sebelum',(8,44),0,1.0,(60,60,60),2,16); cv2.putText(k,'selepas',(456,44),0,1.0,(40,120,40),2,16); r.append(cv2.copyMakeBorder(np.vstack([k,a]),0,16,0,32,cv2.BORDER_CONSTANT,value=(255,255,255)))
cv2.imwrite('/root/ad2/cuba/sebelum-selepas.jpg',np.vstack([np.hstack(r[i:i+2]) for i in range(0,8,2)]),[1,90])
