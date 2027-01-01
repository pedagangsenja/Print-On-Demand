import json,cv2,numpy as np
from multiprocessing import Pool
cv2.setNumThreads(1); S={x['id']:x for x in json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'))}
def c(m):
    B=cv2.imread(f'b/{m}.jpg',0); N=cv2.imread(f'akhir/{m}.jpg',0); q=np.array(S[m]['Q'],np.float32); w=int(np.linalg.norm(q[1]-q[0])); h=int(np.linalg.norm(q[3]-q[0])); d=np.float32([[0,0],[w,0],[w,h],[0,h]]); T=cv2.getPerspectiveTransform(q,d); o=[]
    for I in(B,N):
        F=cv2.warpPerspective(I,T,(w,h)).astype(np.float32); g=lambda A:[float(np.median(A[k:k+3,60:-60])) for k in(2,5,8,12,18,30)]; o.append([g(F),g(F[::-1]),g(F.T),g(F.T[::-1])])
    o=np.array(o); r=(o[...,:]-o[...,-1:])/np.maximum(o[...,-1:],8)   # relatif kepada 30 px dalam
    return m,[round(float(z),2) for z in (r[1]-r[0]).min(1)],[round(float(z),2) for z in (r[1]-r[0]).max(1)]
if __name__=='__main__':
    K=json.load(open('klas.json')); M=sorted(K['A']+K['B']+K['C'])
    with Pool(4) as p: R=p.map(c,M,chunksize=8)
    json.dump(R,open('tepi.json','w')); print('lebih gelap',[(r[0],r[1]) for r in sorted(R,key=lambda r:min(r[1]))[:40]]); print('lebih cerah',[(r[0],r[2]) for r in sorted(R,key=lambda r:-max(r[2]))[:20]]); print(np.percentile([min(r[1]) for r in R],[1,5,50]))
