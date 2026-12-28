"""lama | baharu, 24 pasang setiap helaian (6x4)"""
import json,cv2,os,sys,numpy as np,re
from multiprocessing import Pool
src=open('siapkan.py').read(); G=dict(re.findall(r'(M\d{4}):(N\d{3})',src)); BA=re.search(r"BAIKI='([^']+)'",src)[1].split()+['M0610','M0267']; C=json.load(open('cerah.json'))
def lama(m): p=f'/root/au/w/{m}.webp'; return cv2.imread(p if os.path.exists(p) else f'/root/au/lw/{m}.webp')
w,h=200,300
def buat(a):
    k,n,L=a; W=np.full((4*(h+4),5*(2*w+10),3),255,np.uint8)
    for j,m in enumerate(L):
        y,x=j//5*(h+4),j%5*(2*w+10)
        for i,I in enumerate((lama(m),cv2.imread(f'w/{m}.webp'))): W[y:y+h,x+i*(w+2):x+i*(w+2)+w]=cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA)
        cv2.rectangle(W,(x,y),(x+48,y+13),(255,255,255),-1); cv2.putText(W,m,(x+2,y+10),0,.36,(0,0,200),1,cv2.LINE_AA)
    cv2.imwrite(f'cuba/ban_{k}{n:02d}.jpg',W,[1,90]); return k,n
if __name__=='__main__':
    J=[]
    for k,L in (('g',sorted(G)+BA),('c',[m for m in C if m not in BA])): J+=[(k,i//20,L[i:i+20]) for i in range(0,len(L),20)]
    with Pool(4) as p: print(p.map(buat,J))
