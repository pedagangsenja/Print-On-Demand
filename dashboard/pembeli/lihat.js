// guna: node lihat.js <db.json> <lebar> <tinggi> <tema light|dark> <awalan keluar> '<json langkah>'
// langkah: [["klik","css"],["tunggu",ms],["gambar","nama"],["penuh","nama"],["js","kod"],["skrol","css"]]
const PW='/opt/node-tools/node_modules/playwright-core'; const {chromium}=require(PW+'/index.js');
const {spawn}=require('node:child_process'); const readline=require('node:readline');
const S='/opt/frame-emulator/sets/9a0cce8c7a0f6ad414f383d761e151ba9f701bbe17e132040f476f6ac139c974';
const [,,DB,W,H,TEMA,OUT,LANGKAH]=process.argv; const T='/opt/frame-emulator/run/type-qf6uco2w'; const fs=require('fs');
process.env.NO_PROXY='127.0.0.1,localhost';
(async()=>{
  const mt=fs.mkdtempSync('/opt/frame-emulator/run/proj-');
  const sv=spawn('/usr/local/bin/frame-emulator',['serve',T,'--project',mt,'--contract','0.2.67','--caps-from-meta','--shell-dir',S+'/shell','--runtime-dir',S+'/runtime','--db',DB],{stdio:['ignore','pipe','inherit']});
  const rl=readline.createInterface({input:sv.stdout}); const line=await new Promise((r,j)=>{rl.once('line',r); sv.once('exit',c=>j(new Error('serve tamat '+c)));});
  const rd=JSON.parse(line); const br=await chromium.connectOverCDP(rd.cdp); const pg=await br.contexts()[0].newPage(); const ral=[];
  pg.on('console',m=>{ if(m.type()==='error'&&!/Content-Security-Policy|ERR_TUNNEL|404/.test(m.text())) ral.push(m.text().slice(0,300)); }); pg.on('pageerror',e=>ral.push('uncaught '+String(e.stack||e).slice(0,500)));
  await pg.setViewportSize({width:+W,height:+H}); await pg.emulateMedia({colorScheme:TEMA});
  let u=rd.shellUrl; u+=(u.includes('?')?'&':'?')+'m='+TEMA; await pg.goto(u);
  try{ await pg.waitForFunction(()=>((window.__frameEmulator?.diag()?.marks)??[]).some(m=>m.ev==='ready'),null,{timeout:20000}); }catch(e){ ral.push('tiada ready'); }
  await pg.waitForTimeout(1500);
  const f=()=>pg.frames().find(x=>x.url().startsWith(rd.contentOrigin+'/_f/'));
  for(const [a,b] of JSON.parse(LANGKAH)){
    try{
      if(a==='klik'){ await f().locator(b).first().click({timeout:6000}); await pg.waitForTimeout(700); }
      else if(a==='tunggu') await pg.waitForTimeout(b);
      else if(a==='skrol'){ await f().locator(b).first().evaluate(e=>e.scrollIntoView({block:'start'})); await pg.waitForTimeout(400); }
      else if(a==='gambar') await pg.screenshot({path:OUT+b+'.png'});
      else if(a==='elemen') { const [css,n]=b; await f().locator(css).first().screenshot({path:OUT+n+'.png',timeout:20000}); }
      else if(a==='atas'){ const v=await pg.evaluate(b); console.log('ATAS',typeof v==='string'?v:JSON.stringify(v)); }
      else if(a==='tetikus'){ await pg.mouse.click(b[0],b[1]); await pg.waitForTimeout(500); }
      else if(a==='js'){ const v=await f().evaluate(b); console.log(typeof v==='string'?v:JSON.stringify(v)); }
    }catch(e){ console.log('GAGAL',a,JSON.stringify(b).slice(0,120),String(e).slice(0,300)); }
  }
  console.log('RALAT',JSON.stringify(ral.slice(0,12))); sv.kill('SIGTERM'); setTimeout(()=>process.exit(0),800);
})().catch(e=>{console.error(String(e)); process.exit(1);});
