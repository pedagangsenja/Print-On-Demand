"""akhir.py [M...]: 788 mockup lama yang ditanda (klas.json A,B,C) ditampal semula pada saiz penuh -> akhir/<M>.jpg + w/<M>.webp 640 px"""
import sys,json,os,cv2,numpy as np; sys.path[:0]=['/root/kj']
from adun_umum import adun
from multiprocessing import Pool
from PIL import Image
cv2.setNumThreads(1); S={x['id']:x for x in json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'))}; K=json.load(open('klas.json')); KC=set(K['C'])
RT={'11x14':'11x14-ratio-up-to-22x28in','16x20':'4x5-ratio-up-to-24x30in','8x10':'4x5-ratio-up-to-24x30in','18x24':'3x4-ratio-up-to-18x24in','24x36':'2x3-ratio-up-to-24x36in'}; C={}
def reka(x):
    g=x['reka'].endswith('-dark'); n=x['reka'].removesuffix('-dark'); k=(n,x['saiz'],g)
    if k not in C:
        if len(C)>12: C.clear()
        I=cv2.imread(f'/home/user/alat/d19/{n}-light-{RT[x["saiz"]]}.jpg'); assert I is not None,k; I=cv2.resize(I,None,fx=1800/I.shape[1],fy=1800/I.shape[1],interpolation=cv2.INTER_AREA)
        if g: y=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype(np.float32); a,b=np.percentile(y,1),np.percentile(y,95); t=((y-a)/(b-a)).clip(0,1)[...,None]; I=(np.array((236,240,244))*(1-t)+np.array((34,34,34))*t).astype(np.uint8)
        C[k]=I
    return C[k]
def satu(m):
    x=S[m]; B=cv2.imread(f'b/{m}.jpg'); q=np.array(x['Q'],float); H=cv2.imread(f'h/{m}.png',0) if x.get('halangan') else None; assert not x.get('halangan') or H is not None,m
    if H is not None and H.shape!=B.shape[:2]: H=cv2.resize(H,(B.shape[1],B.shape[0]))
    o=adun(B,q,reka(x),had=x.get('had',9.),H=H,kuat=2.4 if m in KC else 1.12,sisi='rata' if x['sudut']=='Pandangan atas' else None,benih=int(m[1:])); cv2.imwrite(f'akhir/{m}.jpg',o,[1,93])
    Image.fromarray(o[...,::-1]).resize((640,960),Image.LANCZOS).save(f'w/{m}.webp','WEBP',quality=80,method=6); return m
if __name__=='__main__':
    os.makedirs('akhir',exist_ok=True); os.makedirs('w',exist_ok=True); M=sys.argv[1:] or sorted(K['A']+K['B']+K['C'],key=lambda m:(S[m]['reka'],S[m]['saiz'],m))
    with Pool(4) as p: print(len(p.map(satu,M,chunksize=12)))
