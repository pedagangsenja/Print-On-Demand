import sys,json,cv2,numpy as np
sys.path[:0]=['/root/ad2']; import siapkan as K
from siapkan import *
import os
def g(m):
    cv2.setNumThreads(1); x=S[m]
    if m in G: B=cv2.imread(NB+G[m]+'.jpg'); q=N[G[m]]['Q']; had=N[G[m]]['had']
    elif m in BAIKI: B=cv2.imread(SAH+f'bilik/{m}.jpg'); q=QB.get(m,x['Q']); had=x.get('had',9.)
    else: B=cv2.imread(f'/root/au/b/{m}.jpg'); q=x['Q']; had=x.get('had',9.)
    Q=np.array(q,float); w,h={'2x3':(1200,1800),'3x4':(1350,1800),'4x5':(1440,1800)}.get(NF.get(x['saiz']),(1386,1800))
    D=np.zeros((h,w,3),np.uint8)+np.uint8([32,26,22]); cv2.putText(D,m,(200,900),0,6,(200,200,200),16)
    H=cv2.imread(f'/root/au/h/{m}.png',0) if x.get('halangan') and m not in G else None
    o=adun(B,Q,D,had=had,H=H,kuat=1.12,sisi='rata' if x['sudut']=='Pandangan atas' else None,benih=1)
    L=cv2.cvtColor(o,cv2.COLOR_BGR2LAB).astype(int); r=[]
    for e in range(4):
        a,b=Q[e],Q[(e+1)%4];d=b-a;Ln=np.hypot(*d);d=d/Ln;nn=np.array([-d[1],d[0]]);nn=nn if np.dot(nn,Q.mean(0)-(a+b)/2)>0 else -nn;t=np.linspace(.02,.98,400)*Ln;u=np.arange(-16,10);X=np.clip((a[0]+t[:,None]*d[0]+u*nn[0]).round().astype(int),0,1919);Y=np.clip((a[1]+t[:,None]*d[1]+u*nn[1]).round().astype(int),0,2879);z=L[Y,X];w_=(z[...,0]>120)&(np.hypot(z[...,1]-128,z[...,2]-128)<9);run=w_.sum(1);r.append(round(float((run>=3).mean()),2))
    a,b=np.maximum(Q.min(0)-90,0).astype(int),(Q.max(0)+90).astype(int); C=o[a[1]:b[1],a[0]:b[0]]; s=min(400/C.shape[1],580/C.shape[0]); C=cv2.resize(C,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); Z=np.full((584,404,3),255,np.uint8); Z[:C.shape[0],:C.shape[1]]=C
    # 4 penjuru zum
    P=[]
    for c in Q:
        cx,cy=np.clip(c,[60,60],[1860,2820]).astype(int); P.append(cv2.resize(o[cy-50:cy+50,cx-50:cx+50],(200,200),interpolation=cv2.INTER_CUBIC))
    return m,max(r),r,Z,np.vstack([np.hstack([P[0],P[1]]),np.hstack([P[3],P[2]])])
if __name__=='__main__':
    M=sorted(G)+['M1317','M0697','M0610','M0267','M1209','M1566']
    with Pool(4) as p: R=p.map(g,M,chunksize=2)
    for r in sorted(R,key=lambda r:-r[1])[:14]: print(r[0],r[2])
    for k in range(0,len(R),8):
        T=[np.vstack([r[3],np.pad(r[4],((0,4),(0,4),(0,0)),constant_values=255)]) for r in R[k:k+8]]; T+= [np.full_like(T[0],255)]*(8-len(T))
        cv2.imwrite(f'/root/ad2/cuba/gelap{k//8}.jpg',np.vstack([np.hstack(T[:4]),np.hstack(T[4:])]),[1,90])
