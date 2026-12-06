const {chromium}=require('playwright');const fs=require('fs');
const F='<link href="https://fonts.googleapis.com/css2?family=Anton&family=Archivo:wdth,wght@62..125,100..900&family=Inter:wght@400;500;600&family=Playfair+Display:ital,wght@0,700;0,800;1,500&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=block" rel="stylesheet">';
const base='*{box-sizing:border-box;margin:0}body{width:800px;height:1200px;overflow:hidden}.p{width:800px;height:1200px;display:flex;flex-direction:column;position:relative}.sm{font-family:Inter,sans-serif;font-weight:500;letter-spacing:.28em;text-transform:uppercase;font-size:16px}';
const bold=(o)=>`<div class="p" style="background:${o.bg};color:${o.fg};padding:${o.pad||'110px 96px'};justify-content:${o.j||'center'}">
${o.top?`<div class="sm" style="margin-bottom:22px">${o.top}</div><div style="height:2px;background:${o.fg};opacity:.7;margin-bottom:44px"></div>`:''}
<div style="font-family:${o.ff};font-weight:${o.w||400};font-size:${o.fs}px;line-height:${o.lh||1.02};text-transform:uppercase;letter-spacing:${o.ls||'0'};${o.stretch?'font-stretch:'+o.stretch+';':''}">${o.t}</div>
${o.rule?`<div style="width:${o.rule};height:${o.rh||3}px;background:${o.fg};margin:44px 0 26px"></div>`:'<div style="height:34px"></div>'}
${o.sub?`<div class="sm" style="line-height:1.9;${o.subs||''}">${o.sub}</div>`:''}
${o.para?`<div style="font-family:'Source Serif 4',serif;font-size:17px;line-height:1.5;max-width:560px">${o.para}</div>`:''}
${o.foot?`<div class="sm" style="position:absolute;left:96px;right:96px;bottom:84px;font-size:12px;border-top:2px solid ${o.fg};padding-top:20px;opacity:.85">${o.foot}</div>`:''}</div>`;
const def=(o)=>`<div class="p" style="background:${o.bg||'#FBFAF7'};color:#161616;padding:0 ${o.px||90}px;justify-content:center;${o.center?'align-items:center;text-align:center;':''}">
<div style="font-family:${o.ff};font-weight:${o.w};font-size:${Math.round(o.fs*1.25)}px;line-height:1.04;letter-spacing:-.01em">${o.t}</div>
<div style="font-family:${o.ff2||o.ff};font-size:${o.ps||32}px;margin-top:26px">${o.pron}</div>
<div style="width:${o.rule||'290px'};height:2px;background:#161616;margin:30px 0 28px"></div>
<div style="font-family:${o.ff2||o.ff};font-weight:400;font-size:${o.ds||30}px;line-height:1.5;max-width:${o.mw||600}px">${o.d}</div></div>`;
const AN="Anton,sans-serif",AR="Archivo,sans-serif",PF="'Playfair Display',serif",SS="'Source Serif 4',serif";
const L={
T1_showup:bold({bg:'#141414',fg:'#F4F1EA',ff:AN,fs:124,top:'Mindset',t:'Show up<br>even when<br>it’s hard',sub:'Small efforts. Every single day.',foot:'Start. Stay. Finish.'}),
T2_done:bold({bg:'#F1EBDD',fg:'#111',ff:AR,w:900,stretch:'75%',fs:148,lh:.92,ls:'-.01em',t:'Done<br>beats<br>perfect.',rule:'110px',sub:'Start.<br>Ship.<br>Learn.<br>Repeat.'}),
T3_tired:bold({bg:'#141414',fg:'#F4F1EA',ff:AR,w:900,stretch:'75%',fs:230,lh:.88,t:'Do it<br>tired.',rule:'100%',rh:2,sub:'You will thank yourself later',j:'flex-end',pad:'110px 96px 150px'}),
T4_dayone:bold({bg:'#FBFAF7',fg:'#111',ff:AN,fs:176,t:'One day<br>or<br>day one.',rule:'90px',sub:'You decide.'}),
T5_happen:bold({bg:'#E9E2D3',fg:'#111',ff:AR,w:900,stretch:'100%',fs:128,lh:.92,ls:'-.03em',t:'Make<br>it<br>happen.',rule:'110px',sub:'No shortcuts. Just work.'}),
T6_progress:bold({bg:'#FBFAF7',fg:'#111',ff:AR,w:800,stretch:'75%',fs:104,lh:.98,t:'Progress<br>is quiet.<br>Keep going<br>anyway.',rule:'100%',rh:2,para:'Most of the work happens where nobody is watching. The early mornings, the second drafts, the days you almost quit and did not. None of it is wasted. It is all adding up to something you cannot see yet.'}),
D1_minutes:def({ff:SS,w:600,fs:84,t:'five more<br>minutes',pron:'phrase &nbsp;•&nbsp; English',d:'a hopeful promise made to an alarm clock; very rarely kept.'}),
D2_coffee:def({ff:PF,w:800,fs:120,t:'coffee',pron:'[kaw-fee] <i style="font-weight:500">noun</i>',ff2:PF,ds:29,d:'a warm hug in a mug; the reason anything gets done before noon.'}),
D3_homebody:def({ff:PF,w:800,fs:88,t:'homebody',pron:'[hohm-bod-ee] <i style="font-weight:500">noun</i>',ff2:PF,ds:29,d:'a person whose favourite plans are no plans at all.',center:1,rule:'120px'}),
D4_weekend:def({ff:SS,w:600,fs:104,t:'weekend',pron:'noun &nbsp;•&nbsp; English',d:'two days that pass faster than a single Monday meeting.'}),
D5_mama:def({ff:PF,w:800,fs:140,t:'mama',pron:'[mah-mah] <i style="font-weight:500">noun</i>',ff2:PF,ds:29,d:'the heart of the home; finder of all lost things and keeper of every story.',bg:'#F6F1EA'}),
D6_email:def({ff:SS,w:600,fs:80,t:'per my<br>last email',pron:'phrase &nbsp;•&nbsp; Office English',d:'a polite way of saying “please read it properly this time.”'}),
};
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:800,height:1200},deviceScaleFactor:2});const p=await c.newPage();
for(const [k,h] of Object.entries(L)){await p.setContent('<!doctype html><html><head><meta charset="utf-8">'+F+'<style>'+base+'</style></head><body>'+h+'</body></html>',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:k+'.png'});}
console.log(await p.evaluate(()=>[...document.fonts].filter(f=>f.status=='loaded').length));await b.close();})();
