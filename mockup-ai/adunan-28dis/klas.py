import json,numpy as np,collections as C
S={x['id']:x for x in json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'))}; U={z['id']:z for z in json.load(open('ukur.json'))}; K=json.load(open('kump.json')); G=set(K['gelap'])
bukan={m for m in K['rata'] if S[m]['bilik'] in('Pandangan atas','Lantai dan dinding','Luar rumah')}   # lipatan kain / dinding bunga, bukan bayang
C3=[m for m in K['rata'] if m not in bukan]
A=[m for m in G if U[m]['dalam']>.2 and m not in C3]; B=[m for m in U if m not in G and U[m]['warna'][1]>=5 and m not in C3]
D=[m for m in U if m not in set(A)|set(B)|set(C3)]
for n,v in(('A gelap hilang cahaya',A),('B putih hilang warna hangat',B),('C bayang putus di bingkai',C3),('D lain',D)): print(n,len(v),C.Counter(S[m]['bilik'] for m in v).most_common(5))
json.dump(dict(A=sorted(A),B=sorted(B),C=sorted(C3),D=sorted(D)),open('klas.json','w')); print(C3); print(sorted(bukan))
