"""Pangkalan data ujian tempatan: fail live (files/), dataset live (datasets.json live) + tab ini. guna: uji_db.py <folder live> <keluar.json>"""
import json,glob,os,sys
from edits import E
H=os.path.dirname(os.path.abspath(__file__))+'/'; L,OUT=sys.argv[1:3]; D={'dash/meta':{'title':'Riset POD Typography','lang':'ms'}}
for f in glob.glob(L+'/files/*'): D['files/'+os.path.basename(f)]={'text':open(f).read()}
t=D['files/index.html']['text']
for a,b in E: assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
D['files/index.html']['text']=t; print('index',len(json.dumps({'text':t},ensure_ascii=False).encode()),'daripada 262144')
json.dump({'text':t},open(L+'/index_baharu.json','w'),ensure_ascii=False)
for f in('pembeli.js','pembeli.css'): D['files/'+f]={'text':open(H+f).read()}; json.dump({'text':open(H+f).read()},open(L+'/'+f+'.json','w'),ensure_ascii=False)
for k,v in json.load(open(H+'datasets.json')).items(): D['datasets/'+k]=v; json.dump(v,open(L+'/ds_'+k+'.json','w'),ensure_ascii=False)
for c in('pek','gambar'):
    for f in glob.glob(H+'stor/'+c+'/*.json'): D['data/pembeli/'+c+'/'+os.path.basename(f)[:-5]]=json.load(open(f))
for f in glob.glob('/mnt/project-files/personality/tab/stor/*/*.json'): D['data/personality/'+'/'.join(f[:-5].split('/')[-2:])]=json.load(open(f))
ds=json.load(open(L+'/datasets.json'))
for k in('prs_pek','prs_gambar','prs_pin_pek','pelan_tertangguh'): D['datasets/'+k]=ds[k]
for l in open(L+'/tertangguh.jsonl'):
    x=json.loads(l); D['data/pelan/tertangguh/'+x['id']]=x['data']
json.dump(D,open(OUT,'w'),ensure_ascii=False)
