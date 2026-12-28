import json,cv2,numpy as np,os,sys
from multiprocessing import Pool
cv2.setNumThreads(1); S={x['id']:x for x in json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'))}
def c(m):
    x=S[m]; B=cv2.imread(f'b/{m}.jpg'); N=cv2.imread(f'akhir/{m}.jpg'); L=cv2.imread(f'lw/{m}.webp'); W=cv2.imread(f'w/{m}.webp'); q=np.array(x['Q'],np.float32)
    if B.shape!=N.shape: return m,'saiz',B.shape,N.shape
    M=np.zeros(B.shape[:2],np.uint8); cv2.fillConvexPoly(M,np.int32(q.round()),255); D=cv2.absdiff(B,N).max(2); luar=cv2.dilate(M,np.ones((13,13)))==0
    k=640/B.shape[1]; w=360; h=int(w*np.linalg.norm(q[3]-q[0])/max(1,np.linalg.norm(q[1]-q[0]))); d=np.float32([[0,0],[w,0],[w,h],[0,h]]); f=lambda I,s:cv2.cvtColor(cv2.warpPerspective(I,cv2.getPerspectiveTransform(q*s,d),(w,h)),cv2.COLOR_BGR2GRAY).astype(np.float32)
    a,b=f(L,k),f(W,k); g=lambda z:(z-cv2.GaussianBlur(z,(0,0),12))[12:-12,12:-12].ravel(); a1,b1=g(a),g(b); r=float(np.corrcoef(a1,b1)[0,1])
    # tepi: jalur gelap / cerah 3 px dalam tepi berbanding 12 px dalam
    F=f(N,1); e=[float(np.median(F[2:5,40:-40])-np.median(F[10:16,40:-40])),float(np.median(F[-5:-2,40:-40])-np.median(F[-16:-10,40:-40])),float(np.median(F[40:-40,2:5])-np.median(F[40:-40,10:16])),float(np.median(F[40:-40,-5:-2])-np.median(F[40:-40,-16:-10]))]
    return m,round(r,3),float(np.percentile(D[luar],99.95)),round(float(D[luar].mean()),2),[round(z) for z in e]
if __name__=='__main__':
    K=json.load(open('klas.json')); LAMA={r[0] for r in json.load(open('cek.json'))} if os.path.exists('cek.json') and len(sys.argv)<2 else set(); M=[m for m in sorted(K['A']+K['B']+K['C']) if os.path.exists(f'w/{m}.webp') and m not in LAMA]
    with Pool(4) as p: R=p.map(c,M)
    json.dump(R,open('cek.json','w')); print(len(R),'saiz lari',[r for r in R if r[1]=='saiz'])
    R=[r for r in R if r[1]!='saiz']; print('korelasi terendah',sorted(R,key=lambda r:r[1])[:25]); print('luar terbesar',sorted(R,key=lambda r:-r[2])[:8]); print('tepi',sorted(R,key=lambda r:-max(map(abs,r[4])))[:20])
