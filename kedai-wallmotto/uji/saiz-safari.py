import sys,time,os,subprocess,socket,json
from selenium import webdriver
from selenium.webdriver.webkitgtk.options import Options
B,out,W,S=sys.argv[1:5];W=[int(x) for x in W.split(',')];HT=900
o=Options();o.binary_location='/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser';o.add_argument('--automation')
k=socket.socket();k.bind(('127.0.0.1',0));PT=k.getsockname()[1];k.close()
V=subprocess.Popen(['/usr/bin/WebKitWebDriver',f'--port={PT}']);time.sleep(1)
d=webdriver.Remote(command_executor=f'http://127.0.0.1:{PT}',options=o);d.set_script_timeout(60)
G="""return [...document.querySelectorAll('iframe')].map(f=>{const D=f.contentDocument,q=s=>D.querySelector(s),v=e=>!!e&&e.getClientRects().length>0,r=e=>{const x=e.getBoundingClientRect();return{l:x.left,r:x.right,t:x.top,b:x.bottom,w:x.width,h:x.height}};const bx=r(q('.f11-sizeprev')),sv=v(q('[data-f11-sv]'));const o={W:f.clientWidth,sv,carta:v(q('.f11-sizeprev > .f11-sc')),sel:(q('input[name="f11_size"]:checked')||{}).value||null,btn:q('[data-f11-submit-t]').textContent,of:D.documentElement.scrollWidth-f.contentWindow.innerWidth,E:f.contentWindow.__E};if(sv){const a=r(q('[data-f11-sv-a]')),i=q('[data-f11-sv-i]'),s=r(q('.f11-sv__r svg')),rc=r(q('[data-f11-sv-o]'));o.ar=a.w/a.h;o.iw=Math.abs(r(i).w-a.w)+Math.abs(r(i).h-a.h);o.nat=i.naturalWidth/i.naturalHeight;o.gap=s.l-a.r;o.rw=rc.w/s.w*88;o.lab=q('[data-f11-sv-w]').textContent+'|'+q('[data-f11-sv-h]').textContent;o.keluar=['[data-f11-sv-a]','.f11-sv__r svg','.f11-sv__rt','.f11-sv__h','.f11-sv__w','.f11-sizeprev__why','[data-f11-sv-all]'].filter(z=>{const x=r(q(z));return !(x.l>=bx.l-.5&&x.r<=bx.r+.5&&x.t>=bx.t-.5&&x.b<=bx.b+.5)})}return o})"""
def js(b,w=.6): d.execute_script("[...document.querySelectorAll('iframe')].forEach(f=>{const D=f.contentDocument,w=f.contentWindow;%s})"%b);time.sleep(w)
SZ={'8x10':.8,'11x14':11/14,'16x20':.8,'18x24':.75,'24x36':2/3};n=0;bad=[]
def need(c,t):
    global n;n+=1
    if not c:bad.append(t)
try:
    d.set_window_rect(0,0,sum(W)+10*len(W)+40,HT+140);d.get(B+'/robots.txt')
    d.execute_async_script("""const[u,W,HT,cb]=arguments;try{localStorage.setItem('f11consent','no');sessionStorage.removeItem('f11unit')}catch(e){}document.documentElement.innerHTML='<head></head><body style="margin:0;background:#c33;display:flex;gap:10px"></body>';let n=0;W.forEach(w=>{const f=document.createElement('iframe');f.style.cssText='flex:none;border:0;background:#fff;height:'+HT+'px;width:'+w+'px';f.onload=()=>{f.contentWindow.__E=[];f.contentWindow.addEventListener('error',e=>f.contentWindow.__E.push(e.message));if(++n===W.length)setTimeout(cb,1200)};f.src=u;document.body.appendChild(f)})""",B+'/product/'+S+'/',W,HT)
    js("D.querySelector('input[value=unframed]').click();const k=D.getElementById('f11-ck');if(k)k.remove()")
    for g in d.execute_script(G): need(g['carta'] and not g['sv'] and g['of']<=0,f'awal {g}')
    for z,r in SZ.items():
        js("D.querySelector('input[name=f11_size][value=\"%s\"]').click();D.documentElement.style.scrollBehavior='auto';const e=D.querySelector('.f11-chips--size');w.scrollTo(0,e.getBoundingClientRect().top+w.scrollY-90)"%z,.9)
        for g in d.execute_script(G):
            w,h=z.split('x');t=f"{g['W']} {z} "
            need(g['sv'] and not g['carta'] and g['sel']==z and g['of']<=0 and not g['E'],t+str(g))
            need(abs(g['ar']/r-1)<.01 and abs(g['nat']/r-1)<.005 and g['iw']<1.5 and abs(g['rw']-int(w))<1,t+'nisbah '+str(g))
            need(not g['keluar'] and g['gap']>=8 and g['lab']==f'{w} in|{h} in',t+'susun '+str(g))
        if z in('8x10','24x36'):d.save_screenshot(f'{out}/wk-{S}-{W[0]}-{z}.png')
    js("D.querySelector('.f11-fs [data-f11-u-set=cm]').click()")
    for g in d.execute_script(G): need(g['lab']=='61.0 cm|91.4 cm' and not g['keluar'] and g['of']<=0,'cm '+str(g))
    js("D.querySelector('.f11-fs [data-f11-u-set=in]').click()");js("D.querySelector('input[name=f11_size][value=\"24x36\"]').click()")
    for g in d.execute_script(G): need(g['carta'] and not g['sv'] and not g['sel'] and g['btn']=='Choose a size','lepas '+str(g))
    d.save_screenshot(f'{out}/wk-{S}-{W[0]}-lepas.png')
    js("D.querySelector('input[name=f11_size][value=\"11x14\"]').click()");js("D.querySelector('[data-f11-sv-all]').click()")
    for g in d.execute_script(G): need(g['carta'] and not g['sel'],'compare '+str(g))
finally:
    d.quit();V.kill()
print(S,W,n,'semakan',len(bad),'gagal');[print(b[:420]) for b in bad[:8]]
