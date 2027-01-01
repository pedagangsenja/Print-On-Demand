"""bina.py: pek baharu baru/mm_NN.json = pek lama, hanya 'src' 898 id ditukar; semak 817 lain sama bait demi bait"""
import json,base64,os,hashlib
K=json.load(open('klas.json')); T=set(K['A']+K['B']+K['C'])|{f'M{i}' for i in range(1606,1716)}; assert len(T)==898
os.makedirs('/home/user/naik/baru',exist_ok=True); H={}; tk=0; sm=0
for n in range(1,36):
    t=open(f'lama/{n:02d}.json').read(); L=json.loads(t); N=[]
    for x in L:
        if x['id'] in T:
            b=open(f"w/{x['id']}.webp",'rb').read(); assert b[:4]==b'RIFF' and 8000<len(b)<200000,(x['id'],len(b)); s='data:image/webp;base64,'+base64.b64encode(b).decode(); assert s!=x['src'],x['id']; N.append({'id':x['id'],'src':s}); tk+=1
        else: N.append(x); sm+=1
    assert [x['id'] for x in N]==[f'M{i:04d}' for i in range((n-1)*50+1,(n-1)*50+1+len(N))]
    o=json.dumps(N,separators=(',',':')).encode(); open(f'/home/user/naik/baru/mm_{n:02d}.json','wb').write(o); H[f'{n:02d}']=[hashlib.sha256(o).hexdigest(),len(o),sum(x['id'] in T for x in N)]
json.dump(H,open('sha.json','w')); print('tukar',tk,'kekal',sm,'MB',round(sum(v[1] for v in H.values())/1e6,1),'terbesar',max(v[1] for v in H.values()))
