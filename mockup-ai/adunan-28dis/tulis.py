import json,datetime,os
B='''7ad73b8e05413f0081ffb02e96c90684 7f4f1e340bcd57488e48fcda6f394071 2adde7eafd09f11405471bde4d75850a a4925ba945d3aa626e71962f06e4d55e 6cf37c798719972fdf99fe3cb43a3d59 80da9dfc802e054f7c89fc5a3156c5dc 0687155a48c007dd9639a1f15a2ec8ff 1bacf4ae23182ba9e7524687cbc95b7b bef7705de32d9049fd9a6da97323c21b 9d6a0db9c024847e83257b8ca84b9f99 7200dd571a920b825c9cefdfe12865cb 178584e6068f26f260b6f46a4a594141 f3531f7fe5bea4589d43809e8e623b7d f2ee6d76c8c77e3161d4b9515337abe0 b2a4b33daddfb409380c8644c11ac350 b2d47aede11c66bc8c4fcf449dc2e979 0db5fd649cb2fe7813ec5cdd800b71e3 f929edcf8a081c38381d34c2632f9f78 06473b6a47d59fffca5f1827121ba7d7 593ba9dd3ecb0ad5659715ae4e368e0a e6271cdc12cbe34f784ced7b0cc3d908 6abe9455597304d6ea3d3af348101a5f fef8f74bfccc6de13cd89fc2da241f7e 1a5549e0fef789d0bd7bedb3bd84b057 d300585bfd0f5cace4c1fa502d8bf311 177c48d797d2fc87229a153fbdd61fa2 4b6805158f5bc0f1840a9e0e42eb131d c3142bd56409c4ac7ba765e3d4fed676 4d338f6992a07ccfc05d9437faf7a0c3 8ca51b1ce233d71a9571ef6288b53e2e 59e0889a61bcdad2a608651fb1b6b8c7 101c7e8c9628193c4cb05b7c678ed560 ff18674b4929b5a17fd2db3b1d255391 3b9aaeff251119f082e83b240d84b776 cd70010c403c63547a03723015a8e092'''.split()
assert len(set(B))==35
D={}
for l in open('/tmp/claude-tool-results/3add1cf2-3f4f-5852-b345-55b65b55baae/mcp-claude-artifacts-blob-1798461591823-ax21h7-c1a33bdd.txt'):
    l=l.strip()
    if l.startswith('{'):
        x=json.loads(l)
        if str(x.get('id','')).startswith('mm_'): D[x['id']]=x
print(len(D),{tuple(sorted(x['data'])) for x in D.values()},json.dumps(D['mm_05']['data'])[:500]); lama=json.load(open('dash.json'))['ds']
t=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'); F=[]; os.makedirs('/home/user/naik/ds',exist_ok=True)
for i,b in enumerate(B):
    k=f'mm_{i+1:02d}'; x=D[k]; assert x['version']==lama[k][0] and x['data']['source']['url']==lama[k][1],k
    s=dict(x['data']['source']); s['url']='/_blob/'+b; json.dump({'source':s,'updated':{**x['data'].get('updated',{}),'at':t,'by':'Claude'}},open(f'/home/user/naik/ds/{k}.json','w')); F.append({'op':'update','path':f'datasets/{k}','file_path':f'/home/user/naik/ds/{k}.json','ifVersion':x['version']})
json.dump({f'mm_{i+1:02d}':b for i,b in enumerate(B)},open('blob.json','w')); print(json.dumps(F))
