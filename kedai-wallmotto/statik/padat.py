import os, re, shutil, glob
S='/tmp/statik/out'; W='/tmp/w'
shutil.rmtree(W,ignore_errors=True); os.makedirs(W+'/i')
slugs=sorted({re.sub(r'-poster-.*','',os.path.basename(f)) for f in glob.glob(S+'/wp-content/uploads/**/*-poster-*',recursive=True)})
code={s:'p%d'%(i+1) for i,s in enumerate(slugs)}
mp={}
for f in glob.glob(S+'/wp-content/**/*',recursive=True):
    if not os.path.isfile(f): continue
    rel=os.path.relpath(f,S)
    if rel.startswith('wp-content/uploads/'):
        b=os.path.basename(rel); m=re.match(r'(.+?)-poster-(framed|design|sizes)(?:-(\d+))?(?:-scaled)?(-\d+x\d+)?\.(\w+)$',b)
        if m: n='i/%s-poster-%s%s%s.%s'%(code[m.group(1)],m.group(2),'-'+m.group(3) if m.group(3) else '',m.group(4) or '',m.group(5))
        else: n='i/'+b
    elif rel.startswith('wp-content/themes/kedai-fable11/assets/'): n='t/'+rel[len('wp-content/themes/kedai-fable11/assets/'):]
    else: n='x/'+rel.replace('/','_')
    assert n not in mp.values(), (n,rel); mp[rel]=n
    os.makedirs(os.path.dirname(W+'/'+n),exist_ok=True); shutil.copy(f,W+'/'+n)
shutil.copytree(S+'/statik',W+'/statik')
keys=sorted(mp,key=len,reverse=True); rx=re.compile('|'.join(re.escape(k) for k in keys))
for f in glob.glob(S+'/*.html'):
    h=rx.sub(lambda m:mp[m.group(0)],open(f).read())
    assert 'wp-content/' not in h.replace('wp-content\\/','wp-content/') or print('BAKI',f,re.findall(r'.{30}wp-content/.{40}',h)[:2])
    open(W+'/'+os.path.basename(f),'w').write(h)
print(code); print('fail',sum(len(fs) for _,_,fs in os.walk(W)))
