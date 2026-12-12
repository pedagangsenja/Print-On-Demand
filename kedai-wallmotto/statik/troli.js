const { chromium, devices } = require('playwright');const B='http://127.0.0.1:9400';const O='/tmp/statik/troli/';
(async()=>{const b=await chromium.launch();
for (const [nm,opt] of [['telefon',{...devices['iPhone 13']}],['desktop',{viewport:{width:1280,height:800},deviceScaleFactor:1}]]){
 const c=await b.newContext(opt);await c.addCookies([{name:'playground_auto_login_already_happened',value:'1',url:B}]);const p=await c.newPage();
 for (const [slug,fmt] of [['courage-definition','unframed'],['start-where-you-are','digital']]){
  await p.goto(B+'/product/'+slug+'/',{waitUntil:'networkidle'});
  await p.locator('label.f11-chip:has(input[value='+fmt+'])').click();await p.waitForTimeout(300);
  if(fmt==='unframed'){const s=p.locator('[data-f11-buy] input[name*=size]:not(:checked)').first(); if(await s.count()===0){} }
  await p.locator('[data-f11-submit]').click();await p.getByText('Added to your cart').first().waitFor({timeout:20000});
  if(slug==='start-where-you-are'){await p.waitForTimeout(800);await p.screenshot({path:O+nm+'-laci.png'});}
 }
 await p.goto(B+'/cart/',{waitUntil:'networkidle'});await p.waitForTimeout(1500);await p.screenshot({path:O+nm+'-troli.png',fullPage:true});console.log(nm,'troli',await p.$eval('#colophon',e=>e.getBoundingClientRect().top+scrollY).catch(()=>0));
 await p.goto(B+'/checkout/',{waitUntil:'networkidle'});await p.waitForTimeout(2000);await p.screenshot({path:O+nm+'-checkout.png',fullPage:true});console.log(nm,'checkout',await p.evaluate(()=>{const f=document.querySelector('footer,#colophon');return f?f.getBoundingClientRect().top+scrollY:0}));
 await c.close();}
await b.close();})();
