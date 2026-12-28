import cv2,json,os,collections
P='/mnt/project-files/mockup-ai/my-mockup/'
from concurrent.futures import ThreadPoolExecutor as X
K=json.load(open('/root/au/klas.json')); I=set(os.listdir(P+'induk')); T=[m for m in sorted(K['A']+K['B']+K['C']) if m+'.jpg' in I]; E=[f'M{i}' for i in range(1606,1716)]
def f(j):
    k,a,b=j; A=cv2.imread(a); C=cv2.imread(b)
    if A is None or C is None: return k,'tiada'
    if A.shape!=C.shape: return k,'saiz'
    d=cv2.absdiff(A,C); x=b'ns.adobe.com/xap' in open(b,'rb').read(5000); return k,('beza' if d.any() else 'ok')+('' if x else ' tanpa-xmp')
J=[('lama',f'/root/au/akhir/{m}.jpg',P+f'induk/{m}.jpg') for m in T]+[('emas',f'/root/w/adun/{m}.jpg',P+f'induk/{m}.jpg') for m in E]+[('bilik',f'/mnt/project-files/mockup-ai/cahaya-keemasan/adunan/bilik-penuh/{m}.jpg',P+f'bilik/{m}.jpg') for m in E]
with X(8) as p: r=list(p.map(f,J))
print(collections.Counter(r)); print([j[2][-15:] for j,z in zip(J,r) if z[1]!='ok'][:6])
