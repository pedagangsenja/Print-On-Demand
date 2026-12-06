const {chromium}=require('playwright');
const F='<link href="https://fonts.googleapis.com/css2?family=Anton&family=Archivo+Black&family=League+Gothic&family=Inter:wght@500;600&family=Playfair+Display:ital,wght@0,700;0,800;1,500&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=block" rel="stylesheet">';
const base='*{box-sizing:border-box;margin:0}body{width:800px;height:1200px;overflow:hidden}.p{width:800px;height:1200px;display:flex;flex-direction:column;position:relative}.fit{white-space:nowrap;display:inline-block;align-self:flex-start}.sm{font-family:Inter,sans-serif;font-weight:600;letter-spacing:.24em;text-transform:uppercase;font-size:19px;line-height:1.9}';
// bold: headline auto-fitted to W px wide
const bold=(o)=>`<div class="p" style="background:${o.bg};color:${o.fg};padding:0 ${o.px||80}px;justify-content:${o.j||'center'}">
${o.top?`<div class="sm" style="margin-bottom:18px">${o.top}</div><div style="height:3px;background:${o.fg};margin-bottom:34px"></div>`:''}
<div class="fit" data-w="${o.W||640}" style="font-family:${o.ff};font-size:100px;line-height:${o.lh||1.0};text-transform:uppercase;letter-spacing:${o.ls||'0'}">${o.t}</div>
${o.rule?`<div style="width:${o.rule};height:${o.rh||6}px;background:${o.fg};margin:40px 0 28px"></div>`:'<div style="height:38px"></div>'}
${o.sub?`<div class="sm">${o.sub}</div>`:''}
${o.para?`<div style="font-family:'Source Serif 4',serif;font-size:23px;line-height:1.45">${o.para}</div>`:''}
${o.foot?`<div style="height:3px;background:${o.fg};margin:34px 0 18px"></div><div class="sm" style="font-size:16px">${o.foot}</div>`:''}</div>`;
const def=(o)=>`<div class="p" style="background:${o.bg||'#FBFAF7'};color:#141414;padding:0 ${o.px||72}px;justify-content:center">
<div class="fit" data-w="${Math.round((o.W||500)*1.14)}" style="font-family:${o.ff};font-weight:${o.w};font-size:100px;line-height:1.02;letter-spacing:-.01em">${o.t}</div>
<div style="font-family:${o.ff};font-size:${o.ps||46}px;margin-top:22px">${o.pron}</div>
<div style="width:360px;height:4px;background:#141414;margin:34px 0 32px"></div>
<div style="font-family:${o.ff};font-weight:400;font-size:${o.ds||43}px;line-height:1.36">${o.d}</div></div>`;
const AN="Anton,sans-serif",AB="'Archivo Black',sans-serif",LG="'League Gothic',sans-serif",PF="'Playfair Display',serif",SS="'Source Serif 4',serif";
const L={
T1_showup:bold({bg:'#121212',fg:'#F4F1EA',ff:AN,top:'Mindset',t:'Show up<br>even when<br>it’s hard',sub:'Small efforts. Every single day.',foot:'Start. Stay. Finish.',W:600,lh:1.08}),
T2_done:bold({bg:'#F1EBDD',fg:'#0E0E0E',ff:AB,lh:.9,ls:'-.04em',t:'Done<br>beats<br>perfect.',rule:'130px',sub:'Start.<br>Ship.<br>Learn.<br>Repeat.',W:650}),
T3_tired:bold({bg:'#121212',fg:'#F4F1EA',ff:LG,lh:.86,t:'Do it<br>tired.',rule:'100%',rh:3,sub:'You will thank yourself later',W:640}),
T4_dayone:bold({bg:'#FBFAF7',fg:'#0E0E0E',ff:AN,lh:1.06,t:'One day<br>or<br>day one.',rule:'130px',sub:'You decide.',W:640}),
T5_happen:bold({bg:'#E9E2D3',fg:'#0E0E0E',ff:AB,lh:.9,ls:'-.04em',t:'Make<br>it<br>happen.',rule:'130px',sub:'No shortcuts.<br>Just work.',W:650}),
T6_progress:bold({bg:'#FBFAF7',fg:'#0E0E0E',ff:LG,lh:.9,t:'Progress<br>is quiet.<br>Keep going<br>anyway.',rule:'100%',rh:3,para:'Most of the work happens where nobody is watching. The early mornings, the second drafts, the days you almost quit and did not. None of it is wasted. It is all adding up to something you cannot see yet.',W:640}),
D1_minutes:def({ff:SS,w:600,t:'five more<br>minutes',pron:'phrase &nbsp;•&nbsp; English',d:'a hopeful promise made to an alarm clock; very rarely kept.',W:470}),
D2_coffee:def({ff:PF,w:800,t:'coffee',pron:'[kaw-fee] <i style="font-weight:500">noun</i>',d:'a warm hug in a mug; the reason anything gets done before noon.',W:440}),
D3_homebody:def({ff:PF,w:800,t:'homebody',pron:'[hohm-bod-ee] <i style="font-weight:500">noun</i>',d:'a person whose favourite plans are no plans at all.',W:590}),
D4_weekend:def({ff:SS,w:600,t:'weekend',pron:'noun &nbsp;•&nbsp; English',d:'two days that pass faster than a single Monday meeting.',W:520}),
D5_mama:def({ff:PF,w:800,t:'mama',pron:'[mah-mah] <i style="font-weight:500">noun</i>',d:'the heart of the home; finder of all lost things and keeper of every story.',bg:'#F6F1EA',W:430}),
D6_email:def({ff:SS,w:600,t:'per my<br>last email',pron:'phrase &nbsp;•&nbsp; Office English',d:'a polite way of saying “please read it properly this time.”',W:520}),
};
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:800,height:1200},deviceScaleFactor:3});const p=await c.newPage();
for(const [k,h] of Object.entries(L)){await p.setContent('<!doctype html><html><head><meta charset="utf-8">'+F+'<style>'+base+'</style></head><body>'+h+'</body></html>',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.evaluate(()=>{document.querySelectorAll('.fit').forEach(e=>{const w=+e.dataset.w;e.style.fontSize=(100*w/e.getBoundingClientRect().width)+'px';});});
await p.screenshot({path:'v2/'+k+'.png'});}
await b.close();})();
