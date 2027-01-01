import sys,json,os,cv2,numpy as np; sys.path[:0]=['/root/ad2','/root/kj']; os.chdir('/root/au')
from adun_umum import adun
import adun as emasm
src=open('/root/au/akhir.py').read().split("def satu")[0].replace("sys.path[:0]=['/root/kj']","pass"); exec(src); C2=C
G=dict(z.split(':') for z in 'M1439:N067 M1441:N016 M1485:N200 M1402:N141 M1414:N138 M1475:N206 M1408:N041 M1431:N066 M1378:N095 M1469:N157 M1520:N211 M1522:N261 M1358:N284 M1503:N208 M1472:N250 M1396:N098 M1420:N089 M1509:N184 M1516:N242 M1498:N212 M1446:N009 M1458:N101 M1433:N092 M1487:N190 M1499:N189 M1417:N010'.split())
N={x['id']:x for x in json.load(open('/mnt/project-files/mockup-ai/mockup-general/300/senarai.json'))}; NB='/mnt/project-files/mockup-ai/mockup-general/300/bilik/'; QB=json.load(open('/root/ad2/q-baharu.json')); SAH='/root/ad2/'
CER=set(json.load(open('/root/ad2/cerah.json'))); BAIKI='M1704 M1676 M1686 M1566 M1576 M1209 M1230 M1228 M1030 M0088 M0994 M0697 M1317'.split(); KOSONG=['M0610','M0267']; NF={'24x36':'2x3','18x24':'3x4','16x20':'4x5'}
def satu(m):
    x=dict(S[m]); had=x.get('had',9.); kuat=x.get('kuat',1.12); q=x['Q']
    if m in G: r=N[G[m]]; assert r['saiz']==x['saiz'] and r['bingkai'].capitalize()==x['bingkai'],m; B=cv2.imread(NB+r['id']+'.jpg'); q=r['Q']; had=r['had']; kuat=1.12
    elif m in BAIKI: B=cv2.imread(SAH+f'bilik/{m}.jpg'); q=QB.get(m,q)
    else: B=cv2.imread(f'b/{m}.jpg')
    q=np.array(q,float); assert B.shape==(2880,1920,3),m
    if x.get('emas') and m not in G:
        D=cv2.imread(f"/root/d/{x['reka']}/{NF[x['saiz']]}.png"); D=cv2.resize(D,None,fx=1600/D.shape[1],fy=1600/D.shape[1],interpolation=cv2.INTER_AREA); o=emasm.adun(B,q,D,kiri=bool((q[2]-q[1])[1]>(q[3]-q[0])[1]),had=had,benih=int(m[1:]))
    else:
        H=cv2.imread(f'h/{m}.png',0) if x.get('halangan') and m not in G else None; assert not x.get('halangan') or H is not None or m in G,m
        if H is not None and H.shape!=B.shape[:2]: H=cv2.resize(H,(B.shape[1],B.shape[0]))
        o=adun(B,q,reka(x),had=had,H=H,kuat=kuat,sisi='rata' if x['sudut']=='Pandangan atas' else None,benih=int(m[1:]),cerah=.86 if m in CER else None)
    cv2.imwrite(SAH+f'akhir/{m}.jpg',o,[1,93]); Image.fromarray(o[...,::-1]).resize((640,960),Image.LANCZOS).save(SAH+f'w/{m}.webp','WEBP',quality=80,method=6); return m
if __name__=='__main__':
    M=sys.argv[1:] or sorted(set(G)|set(BAIKI)|set(KOSONG)|CER,key=lambda m:(S[m]['reka'],S[m]['saiz'],m))
    with Pool(4) as p: print(len(p.map(satu,M,chunksize=8)))
