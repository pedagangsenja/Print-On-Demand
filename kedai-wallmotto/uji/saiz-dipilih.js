const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const [,,slug,...w]=process.argv;
await Promise.all(w.map(async W=>{W=+W;const c=await b.newContext({viewport:{width:W,height:W<600?844:1000},deviceScaleFactor:1});const p=await c.newPage();const er=[];p.on('pageerror',e=>er.push(e.message));
await p.route(/cdn-cgi|google|pinterest|clarity/,r=>r.abort());
await p.goto('http://127.0.0.1:8080/product/'+slug+'/',{waitUntil:'domcontentloaded'});
await p.evaluate(()=>{const k=document.getElementById('f11-ck');if(k)k.remove()});
const pick=(n,v)=>p.evaluate(([n,v])=>{const i=document.querySelector(`input[name="${n}"][value="${v}"]`);i.click()},[n,v]);
const m=()=>p.evaluate(()=>{const q=s=>document.querySelector(s),r=e=>{const x=e.getBoundingClientRect();return [Math.round(x.width),Math.round(x.height)]};const i=q('[data-f11-sv-i]'),bx=q('.f11-sizeprev');const [w,h]=r(i);return {box:r(bx),img:[w,h,(w/h).toFixed(3)],nat:(i.naturalWidth/i.naturalHeight).toFixed(3),hid:q('[data-f11-sv]').hidden,cap:q('[data-f11-sizecap]').textContent,dim:q('[data-f11-sv-w]').textContent+'|'+q('[data-f11-sv-h]').textContent,flat:(q('.f11-gal__slide--fit img').getAttribute('src')||'').split('/').pop(),of:document.documentElement.scrollWidth-innerWidth,chipTop:Math.round(q('.f11-chips--size').getBoundingClientRect().top+scrollY)}});
await pick('f11_format','unframed-print').catch(()=>pick('f11_format','unframed'));await p.waitForTimeout(500);
console.log(W,'tiada saiz',JSON.stringify(await m()));
await (await p.$('.f11-sizeprev')).screenshot({path:`ss/${slug}-${W}-0.png`});
for(const z of ['8x10','11x14','16x20','18x24','24x36']){await pick('f11_size',z);await p.waitForTimeout(350);console.log(W,z,JSON.stringify(await m()));await (await p.$('.f11-sizeprev')).screenshot({path:`ss/${slug}-${W}-${z}.png`});}
await p.click('[data-f11-u-set="cm"]');console.log(W,'cm',JSON.stringify(await m()));await (await p.$('.f11-sizeprev')).screenshot({path:`ss/${slug}-${W}-cm.png`});
await p.evaluate(()=>document.querySelector('[data-f11-sv-a]').click());await p.waitForTimeout(400);console.log(W,'zum',await p.evaluate(()=>[document.querySelector('.f11-zb').open,document.querySelector('.f11-zb__img').src.split('/').pop()]));
await p.evaluate(()=>document.querySelector('.f11-zb__x').click());await pick('f11_format','digital');await p.waitForTimeout(200);console.log(W,'digital',JSON.stringify(await m()),'ralat',er);
await c.close();}));await b.close();})();
