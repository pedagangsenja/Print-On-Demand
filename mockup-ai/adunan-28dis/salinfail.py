import sys,os,json,hashlib
sys.path.insert(0,'/mnt/project-files/mockup-ai/my-mockup/kerja/daftar-241/')
from concurrent.futures import ThreadPoolExecutor
import daftar_alat as A
P='/mnt/project-files/mockup-ai/my-mockup/'; K=json.load(open('klas.json')); I=set(os.listdir(P+'induk')); T=[m for m in sorted(K['A']+K['B']+K['C']) if m+'.jpg' in I]; E=[f'M{i}' for i in range(1606,1716)]
Q='/mnt/project-files/mockup-ai/cahaya-keemasan/adunan/bilik-penuh/'
J=[(f'akhir/{m}.jpg',P+f'induk/{m}.jpg',b'compositeWithTrainedAlgorithmicMedia') for m in T]+[(f'/root/w/adun/{m}.jpg',P+f'induk/{m}.jpg',b'compositeWithTrainedAlgorithmicMedia') for m in E]+[(Q+f'{m}.jpg',P+f'bilik/{m}.jpg',b'trainedAlgorithmicMedia') for m in E]
assert all(os.path.exists(a) and os.path.exists(b) for a,b,_ in J),'ada fail tiada'
with ThreadPoolExecutor(16) as p: list(p.map(lambda j:A.salin(*j),J))
print(len(J))
