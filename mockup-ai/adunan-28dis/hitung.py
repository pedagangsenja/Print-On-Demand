import json,cv2,numpy as np,os,collections as C
S={x['id']:x for x in json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'))}; U={z['id']:z for z in json.load(open('ukur.json'))}
GELAP={'start-where-you-are','do-it-for-future-you','ambition-definition'}
def gelap(m): r=S[m]['reka']; return r in GELAP or r.endswith('-dark')
G=[m for m in U if gelap(m)]; print('poster gelap',len(G),'ada corak cahaya pada kertas (dalam>.2)',sum(U[m]['dalam']>.2 for m in G))
T=[m for m in U if not gelap(m)]; b=np.array([U[m]['warna'][1] for m in T]); print('poster cerah',len(T),{t:int((b>=t).sum()) for t in(3,4,5,6,8)})
def rata(m):
    z=U[m]; d=np.array(z['bd']); k=np.array(z['bk'])
    return z['dalam']<.16 and len(d)>1 and np.sort(d)[-2]>.12
R=[m for m in U if rata(m)]; print('dinding berbayang, kertas rata',len(R),C.Counter(S[m]['bilik'] for m in R).most_common(6)); print(R[:80])
json.dump(dict(gelap=G,cerah=T,rata=R),open('kump.json','w'))
