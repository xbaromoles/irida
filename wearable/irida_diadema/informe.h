// Pàgina de l'informe que serveix la diadema.
// NO l'editis aquí: edita wearable/informe.html i torna a generar aquest fitxer.
#pragma once
const char INFORME_HTML[] = R"IRIDA(<!doctype html>
<html lang="ca">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#050505">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="IRIDA">
<title>IRIDA · Informe</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&family=Geist:wght@300;400;500&family=Geist+Mono:wght@400;500&display=swap">
<style>
/* Informe IRIDA servit per la diadema. La foto ve de la diadema i s'analitza dins d'aquest mòbil. */
:root{--bg:#050505;--ink:#f5f5f2;--dim:#8d8d89;--faint:#2b2b29;--line:#1a1a19;--rec:#ff3b30;--signal:#3FBF85;--mint:#8FD1B0;
  --pl:max(20px,env(safe-area-inset-left,0px));--pr:max(20px,env(safe-area-inset-right,0px));color-scheme:dark}
*{box-sizing:border-box;min-width:0;-webkit-tap-highlight-color:transparent}
[hidden]{display:none!important}
html,body{margin:0;background:var(--bg);color:var(--ink);overscroll-behavior:none}
html{overscroll-behavior-y:none}
body{font:17px/1.5 "Geist",-apple-system,system-ui,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:clip}
.col{max-width:560px;margin:0 auto;padding-left:var(--pl);padding-right:var(--pr)}
.mono{font-family:"Geist Mono",ui-monospace,monospace;font-size:11px;letter-spacing:.14em;text-transform:uppercase}
.xp{font-family:"Archivo",sans-serif;font-variation-settings:"wdth" 125;font-weight:800;text-transform:uppercase;letter-spacing:-.02em}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);background:var(--bg);z-index:10}
.top{position:sticky;top:env(safe-area-inset-top,0px);z-index:5;background:rgba(5,5,5,.9);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.top .col{display:flex;justify-content:space-between;align-items:center;padding-block:14px}
.logo{font-size:17px;letter-spacing:.08em}
.state{display:flex;align-items:center;gap:8px;color:var(--dim)}
.state i{width:7px;height:7px;border-radius:50%;background:var(--rec);animation:blink 1s steps(2) infinite}
.state.ok i{background:var(--signal);box-shadow:0 0 10px var(--signal);animation:none}
@keyframes blink{50%{opacity:.2}}

.eye{position:relative;margin-top:14px;border:1px solid var(--line);border-radius:4px;overflow:hidden;aspect-ratio:1;background:#000}
.eye canvas{position:absolute;inset:0;width:100%;height:100%}
.scan{position:absolute;left:0;right:0;height:2px;background:var(--signal);box-shadow:0 0 18px 3px rgba(63,191,133,.7);top:0;animation:sweep 1.6s ease-in-out infinite alternate}
@keyframes sweep{to{top:calc(100% - 2px)}}
.busy{position:absolute;inset:auto 0 0 0;padding:14px;display:flex;justify-content:space-between;color:var(--mint);background:linear-gradient(to top,rgba(0,0,0,.85),transparent)}
.id{display:flex;justify-content:space-between;gap:12px;color:var(--dim);padding:12px 0;border-bottom:1px solid var(--faint)}
.id b{color:var(--ink);font-weight:500}

.mood{padding-block:22px 6px}
.mood .lbl{color:var(--dim)}
.mood h1{margin:10px 0 0;font-size:72px;line-height:.9;white-space:nowrap}
.conf{display:flex;align-items:center;gap:14px;margin-top:18px}
.conf .track{flex:1;height:8px;background:var(--line);border-radius:4px;overflow:hidden}
.conf .track i{display:block;height:100%;width:0;background:var(--signal);transition:width 1.2s cubic-bezier(.2,.7,.2,1)}
.conf b{font-family:"Archivo",sans-serif;font-variation-settings:"wdth" 125;font-weight:800;font-size:28px;font-variant-numeric:tabular-nums;white-space:nowrap}

.grid{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid var(--faint);margin-top:26px}
.cell{padding:18px 0;border-bottom:1px solid var(--line)}
.cell:nth-child(odd){padding-right:16px;border-right:1px solid var(--line)}
.cell:nth-child(even){padding-left:16px}
.cell .mono{color:var(--dim);display:block;margin-bottom:8px}
.cell .v{font-family:"Archivo",sans-serif;font-variation-settings:"wdth" 112;font-weight:700;font-size:22px;line-height:1.1;text-transform:uppercase}
.cell small{display:block;margin-top:6px;font-family:"Geist Mono",monospace;font-size:12px;color:var(--dim)}
.lvl{display:flex;gap:4px;margin-top:10px}
.lvl span{flex:1;height:6px;border-radius:2px;background:var(--faint)}
.lvl span.on{background:var(--signal)}
.note{margin:26px 0 0;padding:18px 0 0;border-top:1px solid var(--faint)}
.note .mono{color:var(--signal)}
.note p{margin:10px 0 0;font-family:"Archivo",sans-serif;font-variation-settings:"wdth" 100;font-weight:600;font-size:22px;line-height:1.2}
.data{margin-top:26px;border:1px solid var(--line);border-radius:10px;padding:14px 16px;font-family:"Geist Mono",monospace;font-size:12px;line-height:1.8;color:var(--dim);overflow-wrap:anywhere}
.data b{color:var(--ink);font-weight:500}
.orig{display:grid;grid-template-columns:96px minmax(0,1fr);gap:14px;align-items:center;margin-top:26px;color:var(--dim);font-size:14px}
.orig canvas{width:96px;height:96px;border-radius:4px;border:1px solid var(--line);background:#000}
.hist{margin-top:34px}
.hist .mono{color:var(--dim);display:flex;justify-content:space-between;padding-bottom:10px;border-bottom:1px solid var(--faint)}
.hist ol{list-style:none;margin:0;padding:0}
.hist a{display:flex;justify-content:space-between;padding:12px 0;border-bottom:1px solid var(--line);color:var(--ink);text-decoration:none;font-family:"Geist Mono",monospace;font-size:13px}
.hist a.cur{color:var(--signal)}
.btn{display:block;width:100%;margin-top:22px;min-height:52px;border-radius:999px;border:1px solid var(--faint);background:none;color:var(--ink);font:500 14px "Geist Mono",monospace;letter-spacing:.08em;text-transform:uppercase;cursor:pointer}
.msg{padding:40px 0;color:var(--dim)}
.pick{display:flex;align-items:center;justify-content:center;background:var(--signal);border-color:var(--signal);color:#04130c;font-weight:600}
.msg h2{color:var(--ink);font-family:"Archivo",sans-serif;font-variation-settings:"wdth" 112;font-weight:800;margin:0 0 10px}
footer{margin-top:40px;border-top:1px solid var(--line);padding-block:20px calc(28px + env(safe-area-inset-bottom,0px));color:#5c5c58;font-size:12px;line-height:1.6}
/* ordinador / iPad horitzontal: ull a l'esquerra, informe a la dreta */
@media (min-width:900px) and (orientation:landscape){
  .col{max-width:1320px;--pl:max(40px,env(safe-area-inset-left,0px));--pr:max(40px,env(safe-area-inset-right,0px))}
  #rep{display:grid;grid-template-columns:min(50%,calc(100svh - 150px)) minmax(0,1fr);gap:56px;align-items:start}
  .izq{position:sticky;top:calc(64px + env(safe-area-inset-top,0px))}
  .der{padding-top:14px}
  .mood{padding-top:4px}
  .grid{grid-template-columns:repeat(4,1fr)}
  .cell:nth-child(n){padding:18px 16px;border-right:1px solid var(--line)}
  .cell:first-child{padding-left:0}
  .cell:last-child{border-right:0;padding-right:0}
  .cell .v{font-size:clamp(16px,1.45vw,22px)}
  .note p{font-size:26px}
  .btns{display:grid;grid-template-columns:1fr 1fr;gap:14px}
  .btns .btn{margin-top:22px}
}
@media (prefers-reduced-motion:reduce){.scan{animation:none;display:none}}
</style>
</head>
<body>
<header class="top"><div class="col">
  <span class="logo xp">IRIDA</span>
  <span class="state mono" id="state"><i></i><span id="stateTxt">Analitzant</span></span>
</div></header>

<main class="col">
  <section id="demo" class="msg" hidden>
    <h2>Prova el Tercer ull</h2>
    <p>Sense la diadema, pots provar l'anàlisi amb una foto feta des d'aquí. Fes-la de prop (30–60 cm), amb llum de cara i mirant a la càmera. La foto s'analitza en aquest dispositiu i no s'envia enlloc.</p>
    <label class="btn pick" for="pick">Fer o triar una foto</label>
    <input id="pick" type="file" accept="image/*" hidden>
  </section>
  <section id="err" class="msg" hidden><h2 id="errT">Sense connexió amb la diadema</h2><p id="errP">Aquesta pàgina s'obre tocant la notificació, amb el mòbil connectat a la mateixa zona Wi-Fi que la diadema.</p></section>

  <div id="rep">
  <div class="izq">
  <div class="eye"><canvas id="eye"></canvas><div class="scan" id="scan"></div><div class="busy mono" id="busy"><span id="busyTxt">Carregant la captura</span><span>…</span></div></div>
  <div class="id mono"><span>Subjecte <b id="sid">#----</b></span><span id="when">—</span></div>
  </div>
  <div class="der">

  <div id="res" hidden>
  <section class="mood">
    <span class="lbl mono">Anàlisi especulativa · Estat detectat</span>
    <h1 class="xp" id="estat">—</h1>
    <div class="conf"><div class="track"><i id="confBar"></i></div><b id="conf">— %</b></div>
  </section>
  <section class="grid">
    <div class="cell"><span class="mono">Pupil·les</span><div class="v" id="pup">—</div><small id="pupN"></small></div>
    <div class="cell"><span class="mono">Mirada</span><div class="v" id="mir">—</div><small id="mirN"></small></div>
    <div class="cell"><span class="mono">Cansament</span><div class="v" id="cans">—</div><div class="lvl" id="cansL"><span></span><span></span><span></span></div></div>
    <div class="cell"><span class="mono">Tensió facial</span><div class="v" id="int">—</div><div class="lvl" id="intL"><span></span><span></span><span></span></div></div>
  </section>
  <section class="note"><span class="mono">Conclusió operativa</span><p id="extra">—</p><span class="mono" style="display:block;margin-top:14px;color:var(--dim)">Resultat simulat · No és una avaluació real</span></section>
  <div class="data" id="data"></div>
  <div class="orig"><canvas id="thumb" width="192" height="192"></canvas><span id="origTxt">Captura original. L'ull s'ha localitzat i ampliat en aquest mòbil; la foto no ha sortit de la xarxa de la diadema.</span></div>
  </div>

  <section class="hist"><div class="mono"><span>Lectures a la diadema</span><span id="hcount">0</span></div><ol id="hist"></ol></section>
  <div class="btns">
  <a class="btn pick" id="nova" href="/boto" style="text-decoration:none">Nova lectura</a>
  <button class="btn" id="del" type="button">Esborrar totes les fotos de la diadema</button>
  </div>
  </div>
  </div>

  <footer><span class="mono">IRIDA · Tercer ull · Elisava DATA 2026</span><br>
  Simulació d'un projecte de disseny crític. L'estat, el risc i la conclusió són inventats: cap sistema pot llegir això d'un ull. Les fotos només viuen a la memòria de la diadema i s'esborren en apagar-la.</footer>
</main>

<script type="module">
const MP='https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14';
const MODEL='https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task';
const $=id=>document.getElementById(id);
const q=new URLSearchParams(location.search);
const two=n=>String(n).padStart(2,'0');
const busy=t=>{$('busyTxt').textContent=t};
function fail(t,p){$('rep').hidden=true;$('err').hidden=false;$('errT').textContent=t;if(p)$('errP').textContent=p;$('stateTxt').textContent='Error'}

/* ---------- 1. quina lectura i d'on ve la foto ---------- */
let info={ids:[],last:0},demo=false;
/* pantalla en directe (iPad): obre /?viu=1 i cada lectura nova s'obre sola */
if(q.get('viu')){const meu=parseInt(q.get('id'),10)||0;
  setInterval(async()=>{try{const j=await (await fetch('/info',{cache:'no-store'})).json();const l=j.last||0;
    if(l&&l!==meu){const f=(j.fotos||[]).find(x=>x.id===l)||{};location.replace('/?id='+l+(f.n?'&n='+f.n:'')+'&viu=1')}}catch(e){}},2000)}
let id=parseInt(q.get('id'),10)||0, imgURL=q.get('img');
if(!imgURL){
  try{const r=await fetch('/info',{cache:'no-store'});if(!r.ok)throw new Error(r.status);info=await r.json();}catch(e){demo=true}
  if(!demo){
    if(!info.ids||!info.ids.length){fail('Encara no hi ha cap lectura','Prem el botó de la diadema per fer-ne una.');throw new Error('buit')}
    if(!id||!info.ids.includes(id))id=info.last;
    imgURL='/foto?id='+id;
  }
}else{info={ids:[id||1],last:id||1}}
/* mode de prova: sense diadema, fes o tria una foto des d'aquest dispositiu */
if(demo){
  $('rep').hidden=true;$('demo').hidden=false;$('stateTxt').textContent='Mode de prova';
  imgURL=await new Promise(ok=>$('pick').addEventListener('change',e=>{const f=e.target.files&&e.target.files[0];if(f)ok(URL.createObjectURL(f))}));
  $('demo').hidden=true;$('rep').hidden=false;$('stateTxt').textContent='Analitzant';
  id=id||1;info={ids:[],last:id};
  document.querySelector('.hist').hidden=true;$('del').hidden=true;$('nova').hidden=true;
  $('origTxt').textContent='Foto original. S\'ha analitzat dins d\'aquest dispositiu i no s\'ha enviat enlloc.';
}
if(!id)id=1;
const meta=(info.fotos||[]).find(f=>f.id===id)||{};
const nP=q.get('n')||meta.n||null;
const sid=(nP!==null&&/^\d{1,4}$/.test(nP))?nP.padStart(2,'0'):String(Math.max(0,id-1)).padStart(2,'0');
$('sid').textContent='#'+sid;
const now=new Date();$('when').textContent=two(now.getHours())+':'+two(now.getMinutes())+' · '+two(now.getDate())+'/'+two(now.getMonth()+1);

/* historial i esborrar */
const hl=$('hist');$('hcount').textContent=info.ids.length;
[...info.ids].reverse().forEach(n=>{const li=document.createElement('li'),a=document.createElement('a');const fm=(info.fotos||[]).find(f=>f.id===n)||{};a.href='?id='+n+'&n='+encodeURIComponent(fm.n||String(Math.max(0,n-1)).padStart(2,'0'));if(n===id)a.className='cur';
  const s1=document.createElement('span');s1.textContent='Subjecte #'+(fm.n||String(Math.max(0,n-1)).padStart(2,'0'));const s2=document.createElement('span');s2.textContent=n===id?'oberta':'veure';a.append(s1,s2);li.append(a);hl.append(li)});
$('del').addEventListener('click',async()=>{const b=$('del');if(b.dataset.sure!=='1'){b.dataset.sure='1';b.textContent='Toca un altre cop per confirmar';return}
  try{await fetch('/esborra',{method:'POST'});b.textContent='Fotos esborrades';setTimeout(()=>location.href='/',900)}catch(e){b.textContent='No s\'ha pogut esborrar'}});

/* ---------- 2. carregar la foto ---------- */
const img=new Image();img.crossOrigin='anonymous';
const loaded=new Promise((ok,ko)=>{img.onload=ok;img.onerror=ko});img.src=imgURL;
try{await loaded}catch(e){fail('No s\'ha pogut carregar la foto');throw e}
/* la càmera va de costat dins la diadema: girem la foto (graus, sentit horari) */
const ROT=((parseInt(q.get('rot')??info.rot??0,10)||0)%360+360)%360;
const W=(ROT%180)?img.naturalHeight:img.naturalWidth,H=(ROT%180)?img.naturalWidth:img.naturalHeight;
const src=document.createElement('canvas');src.width=W;src.height=H;const sx=src.getContext('2d',{willReadFrequently:true});
sx.translate(W/2,H/2);sx.rotate(ROT*Math.PI/180);sx.drawImage(img,-img.naturalWidth/2,-img.naturalHeight/2);sx.setTransform(1,0,0,1,0,0);
/* miniatura */
{const t=$('thumb').getContext('2d');const s=Math.min(W,H);t.drawImage(src,(W-s)/2,(H-s)/2,s,s,0,0,192,192)}
/* mentre analitza, ensenyem la foto */
const ec=$('eye'),ex=ec.getContext('2d');function sizeEye(){const r=ec.getBoundingClientRect(),d=Math.min(2,devicePixelRatio||1);ec.width=Math.round(r.width*d);ec.height=Math.round(r.height*d)}
sizeEye();{const S=ec.width,k=S/Math.max(W,H);ex.fillStyle='#000';ex.fillRect(0,0,S,S);ex.globalAlpha=.55;ex.drawImage(src,(S-W*k)/2,(S-H*k)/2,W*k,H*k);ex.globalAlpha=1}

/* ---------- 3. trobar la cara i els ulls (dins del mòbil) ---------- */
busy('Localitzant els ulls');
let L=null,BS=null;
try{
  const {FaceLandmarker,FilesetResolver}=await import(MP+'/vision_bundle.mjs');
  const fs=await FilesetResolver.forVisionTasks(MP+'/wasm');
  const fl=await FaceLandmarker.createFromOptions(fs,{baseOptions:{modelAssetPath:MODEL,delegate:'CPU'},runningMode:'IMAGE',numFaces:1,outputFaceBlendshapes:true});
  const r=fl.detect(src);L=r.faceLandmarks&&r.faceLandmarks[0]||null;
  const cats=r.faceBlendshapes&&r.faceBlendshapes[0]&&r.faceBlendshapes[0].categories;if(cats){BS={};cats.forEach(c=>BS[c.categoryName]=c.score)}
}catch(e){console.warn('detector',e)}

/* ---------- 4. mesures ---------- */
let seed=0;for(const ch of 'irida'+sid)seed=(seed*31+ch.charCodeAt(0))>>>0;
const rnd=()=>{seed=(seed*16807)%2147483647||1;return seed/2147483647};
const pick=a=>a[Math.floor(rnd()*a.length)];
const P=i=>({x:L[i].x*W,y:L[i].y*H});
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
let M;  // mesures
if(L){
  const E=[{c1:33,c2:133,up:159,dn:145,ic:468,ring:[469,470,471,472]},{c1:362,c2:263,up:386,dn:374,ic:473,ring:[474,475,476,477]}]
    .map(e=>({...e,w:dist(P(e.c1),P(e.c2))})).sort((a,b)=>b.w-a.w);
  const e=E[0],ic=P(e.ic),ri=e.ring.reduce((s,k)=>s+dist(P(k),ic),0)/4,eyeW=e.w;
  const open=dist(P(e.up),P(e.dn))/eyeW;
  const c1=P(e.c1),c2=P(e.c2),t=((ic.x-c1.x)*(c2.x-c1.x)+(ic.y-c1.y)*(c2.y-c1.y))/(eyeW*eyeW);
  /* pupil·la: píxels foscos dins de l'iris */
  const R=Math.max(2,Math.round(ri*.92)),x0=Math.round(ic.x-R),y0=Math.round(ic.y-R),d=sx.getImageData(x0,y0,2*R,2*R).data;const lum=[];
  for(let y=0;y<2*R;y++)for(let x=0;x<2*R;x++){if((x-R)**2+(y-R)**2>R*R)continue;const k=(y*2*R+x)*4;lum.push(.299*d[k]+.587*d[k+1]+.114*d[k+2])}
  lum.sort((a,b)=>a-b);const mn=lum[Math.floor(lum.length*.02)],md=lum[Math.floor(lum.length*.5)],th=mn+(md-mn)*.38;
  let dark=0;for(const v of lum)if(v<th)dark++;
  let ratio=Math.sqrt(dark/lum.length);const far=ri<6;if(far)ratio=.3+rnd()*.25;
  ratio=Math.min(.72,Math.max(.18,ratio));
  M={ic,ri,eyeW,open,gaze:t,ratio,far,eye:e,found:true};
}else{
  M={ic:{x:W/2,y:H/2},ri:Math.min(W,H)*.12,eyeW:Math.min(W,H)*.4,open:.22+rnd()*.1,gaze:.5+(rnd()-.5)*.3,ratio:.3+rnd()*.3,far:true,found:false};
}

/* ---------- 5. dibuixar l'ull ampliat i "inventat" ---------- */
busy('Reconstruint l\'iris');
/* foto amb marge negre al voltant: així es pot retallar i fer zoom sense sortir de la imatge */
const BOX=Math.max(M.eyeW*1.35,M.ri*5.2),PM=Math.round(BOX),PS=Math.max(W,H)+2*PM,OX=(PS-W)/2,OY=(PS-H)/2;
const pad=document.createElement('canvas');pad.width=PS;pad.height=PS;{const c=pad.getContext('2d');c.fillStyle='#000';c.fillRect(0,0,PS,PS);c.drawImage(src,OX,OY)}
function drawEye(ctx=ex,S=ec.width){
  ctx.clearRect(0,0,S,S);
  const box=BOX,bx=M.ic.x-box/2,by=M.ic.y-box/2,k=S/box;
  ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';ctx.drawImage(pad,bx+OX,by+OY,box,box,0,0,S,S);
  /* contrast i nitidesa */
  const id=ctx.getImageData(0,0,S,S),p=id.data,n=S*S;const hist=new Uint32Array(256);
  for(let i=0;i<n;i++){const l=(p[i*4]*.3+p[i*4+1]*.59+p[i*4+2]*.11)|0;hist[l]++}
  let lo=0,hi=255,acc=0;for(let i=0;i<256;i++){acc+=hist[i];if(acc>n*.01){lo=i;break}}acc=0;for(let i=255;i>=0;i--){acc+=hist[i];if(acc>n*.01){hi=i;break}}
  const sc=255/Math.max(20,hi-lo);
  const bl=new Uint8ClampedArray(p.length),r=Math.max(1,Math.round(S/220));
  for(let y=0;y<S;y++)for(let x=0;x<S;x++){let s0=0,s1=0,s2=0,c=0;for(let dy=-r;dy<=r;dy+=r)for(let dx=-r;dx<=r;dx+=r){const xx=Math.min(S-1,Math.max(0,x+dx)),yy=Math.min(S-1,Math.max(0,y+dy)),j=(yy*S+xx)*4;s0+=p[j];s1+=p[j+1];s2+=p[j+2];c++}const j=(y*S+x)*4;bl[j]=s0/c;bl[j+1]=s1/c;bl[j+2]=s2/c}
  for(let i=0;i<n*4;i+=4)for(let c=0;c<3;c++){let v=(p[i+c]-lo)*sc;v=v+(v-((bl[i+c]-lo)*sc))*1.1;p[i+c]=v}
  ctx.putImageData(id,0,0);
  /* iris inventat a sobre (fibres) */
  const cx=(M.ic.x-bx)*k,cy=(M.ic.y-by)*k,RI=M.ri*k,RP=RI*M.ratio;
  ctx.save();ctx.beginPath();ctx.arc(cx,cy,RI*.98,0,7);ctx.clip();
  ctx.globalCompositeOperation='soft-light';let s=parseInt(sid,10)*7919%2147483647||7;const r2=()=>{s=(s*16807)%2147483647;return(s-1)/2147483646};
  for(let i=0;i<520;i++){const a=r2()*Math.PI*2,r1=RI*(.75+r2()*.25),b=(r2()-.5)*.3,r0=RP*1.05;ctx.strokeStyle=r2()<.5?'rgba(255,255,255,.55)':'rgba(0,0,0,.55)';ctx.lineWidth=(r2()*1.6+.4)*S/700;ctx.beginPath();
    ctx.moveTo(cx+Math.cos(a)*r0,cy+Math.sin(a)*r0);ctx.quadraticCurveTo(cx+Math.cos(a+b)*(r0+r1)/2,cy+Math.sin(a+b)*(r0+r1)/2,cx+Math.cos(a)*r1,cy+Math.sin(a)*r1);ctx.stroke()}
  ctx.globalCompositeOperation='multiply';const g=ctx.createRadialGradient(cx,cy,RP*.6,cx,cy,RI);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.85,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.6)');ctx.fillStyle=g;ctx.fillRect(cx-RI,cy-RI,2*RI,2*RI);
  ctx.globalCompositeOperation='source-over';ctx.fillStyle='rgba(0,0,0,.55)';ctx.beginPath();ctx.arc(cx,cy,RP,0,7);ctx.fill();
  ctx.fillStyle='rgba(255,255,255,.85)';ctx.beginPath();ctx.arc(cx-RP*.45,cy-RP*.5,Math.max(2,RP*.18),0,7);ctx.fill();ctx.restore();
  /* HUD */
  const u=S/600;ctx.lineWidth=1.5*u;ctx.strokeStyle='#3FBF85';ctx.setLineDash([4*u,6*u]);ctx.beginPath();ctx.arc(cx,cy,RI*1.08,0,7);ctx.stroke();ctx.setLineDash([]);
  ctx.strokeStyle='rgba(245,245,242,.9)';ctx.beginPath();ctx.arc(cx,cy,RP,0,7);ctx.stroke();
  ctx.strokeStyle='rgba(245,245,242,.35)';ctx.beginPath();ctx.moveTo(0,cy);ctx.lineTo(cx-RI*1.3,cy);ctx.moveTo(cx+RI*1.3,cy);ctx.lineTo(S,cy);ctx.moveTo(cx,0);ctx.lineTo(cx,cy-RI*1.3);ctx.moveTo(cx,cy+RI*1.3);ctx.lineTo(cx,S);ctx.stroke();
  const br=24*u;ctx.strokeStyle='#f5f5f2';ctx.lineWidth=2*u;[[14,14,1,1],[S-14,14,-1,1],[14,S-14,1,-1],[S-14,S-14,-1,-1]].forEach(([x,y,a,b])=>{ctx.beginPath();ctx.moveTo(x*1+a*br,y);ctx.lineTo(x,y);ctx.lineTo(x,y+b*br);ctx.stroke()});
  ctx.font=`${13*u}px "Geist Mono",monospace`;ctx.fillStyle='#8FD1B0';ctx.textBaseline='top';
  ctx.fillText('IRIS Ø '+(M.ri*2).toFixed(0)+' px',28*u,28*u);ctx.fillText('PUPIL·LA / IRIS '+M.ratio.toFixed(2),28*u,48*u);
  ctx.textAlign='right';ctx.fillText(M.found?'ULL LOCALITZAT':'ULL ESTIMAT',S-28*u,28*u);ctx.fillText('ZOOM ×'+(W/box).toFixed(1),S-28*u,48*u);ctx.textAlign='left';
}
/* animació: foto sencera → marca l'ull → zoom → fos a l'ull reconstruït */
let animat=false;
const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
const anim=(ms,f)=>new Promise(ok=>{const t0=performance.now();const step=now=>{const t=Math.min(1,(now-t0)/ms);f(t);t<1?requestAnimationFrame(step):ok()};requestAnimationFrame(step)});
async function animaZoom(){
  sizeEye();const S=ec.width;
  const fin=document.createElement('canvas');fin.width=S;fin.height=S;drawEye(fin.getContext('2d',{willReadFrequently:true}),S);
  const full=Math.max(W,H),c0x=W/2,c0y=H/2,c1x=M.ic.x,c1y=M.ic.y;
  const frame=(cx,cy,s,mark)=>{ex.fillStyle='#000';ex.fillRect(0,0,S,S);ex.imageSmoothingEnabled=true;ex.imageSmoothingQuality='high';
    ex.drawImage(pad,cx-s/2+OX,cy-s/2+OY,s,s,0,0,S,S);
    if(mark>0){const k=S/s,x=(c1x-BOX/2-(cx-s/2))*k,y=(c1y-BOX/2-(cy-s/2))*k,w=BOX*k,u=S/600,l=Math.max(10*u,w*.22);
      ex.globalAlpha=mark;ex.strokeStyle='#3FBF85';ex.lineWidth=2.5*u;ex.beginPath();
      [[x,y,1,1],[x+w,y,-1,1],[x,y+w,1,-1],[x+w,y+w,-1,-1]].forEach(([a,b,dx,dy])=>{ex.moveTo(a+dx*l,b);ex.lineTo(a,b);ex.lineTo(a,b+dy*l)});ex.stroke();
      ex.font=`${12*u}px "Geist Mono",monospace`;ex.fillStyle='#8FD1B0';ex.textBaseline='bottom';ex.fillText(M.found?'ULL LOCALITZAT':'ULL ESTIMAT',x,y-6*u);ex.globalAlpha=1}};
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
    $('busy').hidden=true;$('scan').hidden=true;
    await anim(1100,t=>frame(c0x,c0y,full,Math.min(1,t*3)*(.6+.4*Math.abs(Math.sin(t*Math.PI*3)))));
    $('busy').hidden=true;
    await anim(1700,t=>{const e=ease(t);frame(c0x+(c1x-c0x)*e,c0y+(c1y-c0y)*e,full*Math.pow(BOX/full,e),1-e)});
    await anim(600,t=>{frame(c1x,c1y,BOX,0);ex.globalAlpha=t;ex.drawImage(fin,0,0);ex.globalAlpha=1});
  }
  ex.clearRect(0,0,S,S);ex.drawImage(fin,0,0);animat=true;
}
let lw=innerWidth;addEventListener('resize',()=>{if(innerWidth!==lw){lw=innerWidth;if(animat){sizeEye();drawEye()}fit()}});

/* ---------- 6. informe: estats de l'anàlisi especulativa (ficció) ---------- */
// estat: [pupil·les, mirada, cansament, tensió facial, risc atribuït, confiança, conclusió]
const ESTATS={
  'cooperatiu':       ['normals','directa','baix','baixa','Molt baix',87,"Actitud aparentment receptiva. No es detecten indicis de resistència."],
  'distret':          ['normals','perduda','mitjà','baixa','Baix',82,"Atenció aparentment dispersa. Baixa consciència de l'entorn."],
  'esgotat':          ['contretes','perduda','alt','baixa','Baix',85,"Signes visuals compatibles amb fatiga. Possible disminució de la capacitat de resposta."],
  'desconfiat':       ['contretes','esquiva','baix','moderada','Moderat',70,"Actitud reservada. Possible resistència a facilitar informació."],
  'nerviós':          ['dilatades','esquiva','mitjà','elevada','Moderat',76,"Signes aparents de tensió. Possible inquietud davant la presència policial."],
  'evasiu':           ['normals','esquiva','mitjà','moderada','Moderat',67,"Contacte visual reduït. Possible voluntat d'evitar la interacció."],
  'desorientat':      ['dilatades','perduda','alt','moderada','Elevat',61,"Comportament visual aparentment irregular. Resposta considerada imprevisible."],
  'hipervigilant':    ['dilatades','inestable','baix','elevada','Elevat',59,"Atenció aparentment dirigida a diferents punts de l'entorn. Possible conducta defensiva."],
  'irritat':          ['contretes','directa','mitjà','elevada','Elevat',72,"Expressió facial de tensió. Possible escalada del conflicte."],
  'amenaça potencial':['dilatades','fixa','baix','elevada','Crític',41,"El sistema atribueix un possible risc d'agressivitat. Recomana supervisió."]
};
/* mesures de la foto */
const mPup=M.ratio>.46?'dilatades':M.ratio<.3?'contretes':'normals';
const mCans=M.open<.2?'alt':M.open<.27?'mitjà':'baix';
const off=Math.abs(M.gaze-.5);const mMir=off<.07?'directa':off<.14?'esquiva':'perduda';
/* l'estat ve de la diadema (notificació); si no, el que més s'assembla a les mesures */
const eP=(q.get('e')||'').toLocaleLowerCase('ca').trim();
/* expressió de la cara (si el detector l'ha llegit) */
const b=k=>BS&&BS[k]||0,av=(a,c)=>(b(a)+b(c))/2;
const X={somriure:av('mouthSmileLeft','mouthSmileRight'),enuig:Math.max(av('browDownLeft','browDownRight'),av('noseSneerLeft','noseSneerRight'),av('mouthPressLeft','mouthPressRight')*.8),
  sorpresa:Math.max(av('eyeWideLeft','eyeWideRight'),b('jawOpen')*.9,b('browInnerUp')*.8),cansament:Math.max(av('eyeBlinkLeft','eyeBlinkRight'),av('eyeSquintLeft','eyeSquintRight')*.8),
  preocupacio:Math.max(av('mouthFrownLeft','mouthFrownRight'),b('browInnerUp')*.7)};
let expr='neutra',fort=0;
if(BS){const llindar={somriure:.35,enuig:.3,sorpresa:.35,cansament:.45,preocupacio:.3};
  for(const k of Object.keys(llindar)){const v=X[k]/llindar[k];if(v>=1&&v>fort){fort=v;expr=k}}}
const COMPAT={somriure:['cooperatiu','distret'],enuig:['irritat','desconfiat','hipervigilant','amenaça potencial'],sorpresa:['nerviós','hipervigilant','desorientat'],
  cansament:['esgotat','distret'],preocupacio:['nerviós','evasiu','desconfiat'],neutra:['cooperatiu','evasiu','distret','desconfiat']};
const permesos=COMPAT[expr];
/* l'estat de la diadema es respecta si quadra amb la cara; si no, el que hi quadra més */
let estat;
if(ESTATS[eP]&&permesos.includes(eP))estat=eP;
else{let best=-1,cand=[];for(const k of permesos){const v=ESTATS[k];const s=(v[0]===mPup)+(v[1]===mMir)+(v[2]===mCans);if(s>best){best=s;cand=[k]}else if(s===best)cand.push(k)}estat=pick(cand)}
const EXPR_TXT={somriure:'somriure',enuig:'celles tenses',sorpresa:'ulls molt oberts',cansament:'parpelles caigudes',preocupacio:'gest preocupat',neutra:'neutra'};
const [pup,mir,cans,tens,risc,perc,concl]=ESTATS[estat];
/* el dibuix de l'ull quadra amb l'estat */
M.ratio={dilatades:.56,normals:.4,contretes:.26}[pup];
await animaZoom();

$('estat').textContent=estat;$('conf').textContent=perc+' %';
$('pup').textContent=pup;$('pupN').textContent='';
$('mir').textContent=mir;$('mirN').textContent='';
const lv={baix:1,'mitjà':2,alt:3,baixa:1,moderada:2,elevada:3};const level=(id,v)=>{$(id).textContent=v;[...$(id+'L').children].forEach((s,i)=>s.classList.toggle('on',i<lv[v]))};
level('cans',cans);level('int',tens);
$('extra').textContent=concl;
const hex=n=>Array.from({length:n},()=>'0123456789abcdef'[Math.floor(rnd()*16)]).join('');
[['Expressió',EXPR_TXT[expr]+(BS?' ('+Math.round(Math.min(1,fort/2)*100)+' %)':'')],['Risc atribuït',risc],['Confiança simulada',perc+' %'],['Empremta iris',hex(8)+'-'+hex(4)+'-'+hex(4)],['Obertura ull',(M.open*100).toFixed(0)+' %'],['Captura',W+' × '+H]]
  .forEach(([a,b])=>{const l=document.createElement('div');l.append(a+' ........ ');const bb=document.createElement('b');bb.textContent=b;l.append(bb);$('data').append(l)});

function fit(){const el=$('estat'),w=el.parentElement.clientWidth,len=Math.max(6,[...estat].length);el.style.fontSize=Math.min(84,w/(len*.8))+'px';if(el.scrollWidth>el.clientWidth)el.style.fontSize=(parseFloat(el.style.fontSize)*el.clientWidth/el.scrollWidth*.97)+'px'}
$('busy').hidden=true;$('scan').hidden=true;$('res').hidden=false;fit();if(document.fonts)document.fonts.ready.then(fit);
requestAnimationFrame(()=>requestAnimationFrame(()=>{$('confBar').style.width=perc+'%'}));
$('state').classList.add('ok');$('stateTxt').textContent='Lectura completada';
window.__done=true;window.__M=M;window.__X={expr,X,estat};
</script>
</body>
</html>
)IRIDA";
