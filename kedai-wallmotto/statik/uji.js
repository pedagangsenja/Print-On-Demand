const { chromium, devices } = require('playwright');const B='http://127.0.0.1:8800/';const fs=require('fs');
const pages=fs.readdirSync('/tmp/statik/out').filter(f=>f.endsWith('.html')).sort();
(async()=>{const b=await chromium.launch();const bad=[];
for (const [nm,opt] of [['telefon',{...devices['iPhone 13']}],['desktop',{viewport:{width:1440,height:900}}]]){
 const c=await b.newContext(opt);const p=await c.newPage();const errs=[];
 p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});p.on('pageerror',e=>errs.push('JS '+e.message));
 p.on('requestfailed',r=>errs.push('FAIL '+r.url()));p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url())});
 for(const f of pages){errs.length=0;const t0=Date.now();await p.goto(B+f,{waitUntil:'load'});const tl=Date.now()-t0;
  await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}});await p.waitForTimeout(400);
  const r=await p.evaluate(()=>({ov:document.documentElement.scrollWidth-innerWidth,broken:[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.currentSrc).map(i=>i.currentSrc.split('/').pop()),bar:!!document.querySelector('.statik-bar')}));
  // pautan: tiada alamat akar (/contact/), setiap sasaran .html wujud; troli/checkout mesti papar gambar sendiri (regresi v0.8.0)
  const lk=await p.evaluate(()=>[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')));
  const mati=lk.filter(h=>/^\/(?!\/)/.test(h)||(/^[^:#?]+\.html/.test(h)&&!pages.includes(h.split('#')[0].split('?')[0]))).filter(h=>true);
  let isi='';if(f==='cart.html'||f==='checkout.html'){const k=await p.evaluate(()=>({h1:(document.querySelector('#main h1')||{}).innerText||'',img:[...document.querySelectorAll('.statik-shot img')].filter(i=>i.naturalWidth>300).length,semasa:[...document.querySelectorAll('.f11-doc__nav [aria-current]')].map(a=>a.textContent)}));
   if(k.h1!==(f==='cart.html'?'Your cart':'Checkout')||k.img<1||k.semasa.length)isi=' ISI SALAH '+JSON.stringify(k);}
  const line=`${nm} ${f} load ${tl}ms ov ${r.ov} bar ${r.bar} broken ${r.broken.length} errs ${errs.length} pautan mati ${mati.length}${isi}`;console.log(line);
  if(r.ov>0||r.broken.length||errs.length||!r.bar||mati.length||isi)bad.push(line+' '+JSON.stringify([r.broken.slice(0,3),errs.slice(0,3),mati.slice(0,5)]));}
 // ujian sekatan troli
 await p.goto(B+'p-courage-definition.html',{waitUntil:'load'});const reqs=[];p.on('request',r=>reqs.push(r.url()));
 await p.locator('[data-f11-submit]').click();await p.waitForTimeout(400);const nudge=await p.locator('dialog.statik-dlg[open]').count();
 await p.locator('label.f11-chip:has(input[value=digital])').click();await p.waitForTimeout(300);await p.locator('[data-f11-submit]').click();await p.waitForTimeout(400);
 const dl=await p.locator('dialog.statik-dlg[open]').count();await p.screenshot({path:'/tmp/statik/'+nm+'-dialog.png'});
 console.log(nm,'dialog sebelum pilih (patut 0):',nudge,'dialog selepas pilih (patut 1):',dl,'permintaan api:',reqs.filter(u=>/wp-json|store|statik-off/.test(u)).length);
 await c.close();}
console.log('MASALAH',bad.length);bad.forEach(x=>console.log(x));await b.close();})();
