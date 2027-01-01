"""pasang.py [--tulis]: audit perempuan 28 Dis -> My mockup (26 ganti, 13 baiki, 2 kosong, 328 cerah)"""
import sys,os,json,shutil,datetime,collections
sys.path[:0]=['/mnt/project-files/mockup-ai/my-mockup/kerja/daftar-241','/root/ad2']; sys.dont_write_bytecode=True
from concurrent.futures import ThreadPoolExecutor
import daftar_alat as A, ukurq1
P=A.P; NB='/mnt/project-files/mockup-ai/mockup-general/300/'
src=open('/root/ad2/siapkan.py').read(); G=dict(z.split(':') for z in src.split("for z in '")[1].split("'")[0].split()); BAIKI=src.split("BAIKI='")[1].split("'")[0].split(); KOSONG=['M0610','M0267']; CER=json.load(open('/root/ad2/cerah.json')); QB=json.load(open('/root/ad2/q-baharu.json'))
d=open(A.__file__.replace('daftar_alat','daftar')).read(); WN={}; exec(d[d.index('WN={}'):d.index('XMP=')])
N={x['id']:x for x in json.load(open(NB+'senarai.json'))}; L=json.load(open(P+'senarai.json')); S={x['id']:x for x in L}; assert len(S)==1715
T=set(G)|set(BAIKI)|set(KOSONG)|set(CER); assert len(T)==363 and all(os.path.getsize(f'/root/ad2/akhir/{m}.jpg')>50000 and os.path.getsize(f'/root/ad2/w/{m}.webp')>6000 for m in T)
t=(datetime.datetime.utcnow()+datetime.timedelta(hours=8)).strftime('%Y-%m-%d %H:%M'); B=[]
os.makedirs('/root/ad2/q1/keluar',exist_ok=True); Q1={}
for m,n in G.items():
    r=N[n]; json.dump(dict(Q=r['Q'],ralat=r['lari'],garis=r['garis']),open(f'/root/ad2/q1/keluar/{n}.json','w')); shutil.copyfile(NB+f'bilik/{n}.jpg',f'/root/ad2/q1/keluar/{n}-kosong.jpg'); Q1[n]=ukurq1.f(('/root/ad2/q1',n,False))[1]['q1']
print('QC1',sorted(Q1.values()))
for m in sorted(T):
    x=S[m]; y=dict(x)
    if m in G:
        r=N[G[m]]; assert abs(r['lari'])<=1.5 and not r['halangan'] and r['saiz']==x['saiz'] and r['bingkai'].capitalize()==x['bingkai']
        ms=(datetime.datetime.utcfromtimestamp(os.path.getmtime(NB+f"bilik/{r['id']}.jpg"))+datetime.timedelta(hours=8)).strftime('%Y-%m-%d %H:%M')
        y=dict(id=m,nama=r['nama'],saiz=r['saiz'],bingkai=x['bingkai'],sudut='Lurus' if r['sudut']=='Lurus' else 'Senget',tempat='general-'+{'gantung':'dinding'}.get(r['letak'],r['letak']),cahaya={'jeriji':'jendela'}.get(r['cahaya'],r['cahaya']),reka=x['reka'],q1=Q1[r['id']],q2='Lulus',q3=r['q3'],laman='1:1',masa=ms,Q=r['Q'],lari=r['lari'],halangan=False,had=7.0,bilik='General',jarak='Biasa',dinding=WN[r['warna']],general=r['id'],untuk=r['untuk'],ganti='audit perempuan 28 Dis')
        B.append(dict(x,sebab='audit perempuan 28 Dis: bayang daun nampak macam cop komputer',dibuang=t))
    elif m in BAIKI: y['baiki']='audit perempuan 28 Dis'
    if m in QB: y['Q']=[[round(v,2) for v in p] for p in QB[m]]; y.pop('dekat',None)
    if m in CER: y['cerah']=.86
    y['adunan']='28 Dis'; S[m]=y
I=set(os.listdir(P+'induk')); J=[]
for m in sorted(T):
    if m in G: J.append((NB+f'bilik/{G[m]}.jpg',P+f'bilik/{m}.jpg',b'trainedAlgorithmicMedia'))
    elif m in BAIKI: J.append((f'/root/ad2/bilik/{m}.jpg',P+f'bilik/{m}.jpg',b'trainedAlgorithmicMedia'))
    if m+'.jpg' in I or m in G or m in KOSONG: J.append((f'/root/ad2/akhir/{m}.jpg',P+f'induk/{m}.jpg',b'compositeWithTrainedAlgorithmicMedia'))
print(len(T),'fail',len(J),'induk',sum('/induk/' in j[1] for j in J),collections.Counter(S[m]['dinding'] for m in G)); print(S['M1439']); print(S['M1317'])
if '--tulis' in sys.argv:
    def arkib(m):
        o=next(x for x in L if x['id']==m)
        for a,e in(('bilik','jpg'),('induk','jpg'),('halangan','png')):
            f=P+f'{a}/{m}.{e}'; k=P+f"dibuang/{a}/{m}_{o['nama']}.{e}"
            if a!='bilik' and m not in G: continue
            if os.path.exists(f): os.makedirs(os.path.dirname(k),exist_ok=True); shutil.copyfile(f,k); assert os.path.getsize(f)==os.path.getsize(k); (a=='halangan') and os.remove(f)
        if m in G: os.makedirs(P+'dibuang/webp',exist_ok=True); w=next(f'/root/au/{z}/{m}.webp' for z in('w','lw') if os.path.exists(f'/root/au/{z}/{m}.webp')); shutil.copyfile(w,P+f"dibuang/webp/{m}_{o['nama']}.webp")
    with ThreadPoolExecutor(16) as p: list(p.map(arkib,list(G)+BAIKI)); list(p.map(lambda j:A.salin(*j),J))
    L2=json.load(open(P+'senarai.json')); assert L2==L,'senarai berubah'
    D=json.load(open(P+'dibuang/senarai.json'))+B
    for f,v in((P+'dibuang/senarai.json',D),(P+'senarai.json',[S[i] for i in sorted(S)])): open(f+'.t','w').write(json.dumps(v,ensure_ascii=False)); os.replace(f+'.t',f)
    print('siap',len(D))
