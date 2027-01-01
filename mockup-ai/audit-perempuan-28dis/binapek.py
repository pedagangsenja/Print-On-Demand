import json,base64,os,hashlib,sys
sys.dont_write_bytecode=True; sys.path.insert(0,'/mnt/project-files/mockup-ai/my-mockup/kerja/daftar-241'); import pek
w={f[:5] for f in os.listdir('/root/ad2/w')}; assert len(w)==363; H={}; tk=sm=0; META={m for m,x in pek.S.items() if x.get('ganti')=='audit perempuan 28 Dis' or x.get('baiki')}
for n in range(1,36):
    L=json.loads(open(f'/home/user/naik/baru/mm_{n:02d}.json').read()); N=[]; c=0
    for x in L:
        if x['id'] in w: b=open(f"/root/ad2/w/{x['id']}.webp",'rb').read(); assert b[:4]==b'RIFF'; s='data:image/webp;base64,'+base64.b64encode(b).decode(); assert s!=x['src'],x['id']; N.append({'id':x['id'],'src':s}); c+=1
        else: N.append(x); sm+=1
    tk+=c; ids=[x['id'] for x in N]; assert ids==[f'M{i:04d}' for i in range((n-1)*50+1,(n-1)*50+1+len(N))]
    if c: o=json.dumps(N,separators=(',',':')).encode(); open(f'/root/ad2/naik/baru/mm_{n:02d}.json','wb').write(o); H[f'{n:02d}']=[hashlib.sha256(o).hexdigest(),len(o),c]
    if META&set(ids): json.dump(dict(pek=f'mm_{n:02d}',senarai=[pek.baris(pek.S[i]) for i in ids]),open(f'/root/ad2/naik/pek/{n:02d}.json','w'),ensure_ascii=False)
json.dump(H,open('/root/ad2/naik/sha.json','w')); print('tukar',tk,'kekal',sm,'pek',len(H),{k:v[2] for k,v in H.items()},'MB',round(sum(v[1] for v in H.values())/1e6,1),'terbesar',max(v[1] for v in H.values())); print('meta',sorted(os.listdir('/root/ad2/naik/pek')),len(META))
