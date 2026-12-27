"""Pilih arahan ganti bagi 115 mockup yang ditanda dalam audit 28 Dis 2026: arahan mockup yang sudah bersih, saiz + warna bingkai sama, dua calon setiap nombor M."""
import json,collections,random,sys
sys.path.insert(0,'.')
import arahan,gaya,varian,hangat,segar,variasi,ganti
A={**arahan.bina(),**gaya.bina(),**varian.bina(),**hangat.bina(),**segar.bina(),**variasi.bina(),**ganti.bina()}
S=json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'));P={x['id']:[x['keputusan'],x['sebab']] for x in json.load(open('/mnt/project-files/mockup-ai/audit-28dis/audit.json'))['senarai']};Z={m['id']:m for m in S}
T=collections.Counter(m['tempat'] for m in S);F=collections.Counter(Z[i]['tempat'] for i in P)
kadar=lambda t:F[t]/T[t]
ELAK={'buku','kafe','lemon','sutera','kerusi-kayu','kerusi-rotan','tangga','jendela-dapur','pelangi','ceruk','ceruk-pink','rata-batu','rata-plaster','basikal','piano-putih','kristal','intai'}
sud=lambda s:'rata' if 'atas' in s else 'lurus' if s=='Lurus' else 'senget'
C=[m for m in S if m['id'] not in P and m['nama'].split('_')[0] in A and A[m['nama'].split('_')[0]]['saiz']==m['saiz'] and m['tempat'] not in ELAK and kadar(m['tempat'])<.07 and T[m['tempat']]>=4 and m['q3']>=80]
print('calon',len(C),collections.Counter((m['saiz'],m['bingkai']) for m in C))
random.seed(115);guna=collections.Counter();nt=collections.Counter();K={}
for pus in (0,1):
    L=sorted(P,key=lambda i:(P[i][0],sum(m['saiz']==Z[i]['saiz'] and m['bingkai']==Z[i]['bingkai'] for m in C)))
    for i in L:
        z=Z[i];B=[m for m in C if guna[m['nama'].split('_')[0]]<=pus*1 and m['nama'].split('_')[0] not in [x['id'] for x in K.get(i,[])] and m['bingkai']==z['bingkai'] and m['saiz']==z['saiz']] or [m for m in C if guna[m['nama'].split('_')[0]]<=pus*1 and m['nama'].split('_')[0] not in [x['id'] for x in K.get(i,[])] and m['saiz']==z['saiz'] and sud(m['sudut'])==sud(z['sudut'])]
        if not B:print('tiada',i,z['saiz'],z['bingkai']);continue
        b=min(B,key=lambda m:(sud(m['sudut'])!=sud(z['sudut']))*2+(0 if m['tempat']==z['tempat'] and pus==0 else 1)+guna[m['nama'].split('_')[0]]+.35*nt[m['tempat']]+(m['tempat'] in [x['tempat'] for x in K.get(i,[])])+random.random()*.5)
        k=b['nama'].split('_')[0];guna[k]+=1;nt[b['tempat']]+=1;K.setdefault(i,[]).append(dict(id=k,tempat=b['tempat'],dari=b['id'],sudut=b['sudut'],bingkai=b['bingkai']))
kerja=[[K[i][p]['id'],12000+100*p+n%100] for p in (0,1) for n,i in enumerate(sorted(K)) if len(K[i])>p]
json.dump(K,open('/root/a/pilih115.json','w'),indent=0);json.dump({'bahagian':20,'kerja':kerja},open('pusingan.json','w'));print(len(kerja),nt)
json.dump({k:{**v} for k,v in A.items()},open('/root/a/A.json','w'),ensure_ascii=False,default=list)
