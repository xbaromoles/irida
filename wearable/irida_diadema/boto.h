// Pàgina amb el botó gran per escanejar des del mòbil.
// Va en un fitxer a part perquè l'Arduino no es confongui amb el codi web.
#pragma once
const char BOTO_HTML[] = R"IRIDA(<!doctype html><html lang="ca"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#050505">
<title>IRIDA · Escanejar</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&family=Geist+Mono:wght@400;500&display=swap">
<style>
html,body{margin:0;height:100%;background:#050505;color:#f5f5f2;overscroll-behavior:none;overflow:hidden}
body{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px;font-family:"Geist Mono",monospace;padding:24px;box-sizing:border-box;text-align:center}
.k{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#8d8d89}
h1{font-family:"Archivo",sans-serif;font-variation-settings:"wdth" 125;font-weight:800;letter-spacing:.06em;font-size:22px;margin:0}
button{width:min(62vw,260px);aspect-ratio:1;border-radius:50%;border:2px solid #3FBF85;background:radial-gradient(circle,#0E3B2C 0 34%,#050505 35%);color:#f5f5f2;
 font:800 18px "Archivo",sans-serif;font-variation-settings:"wdth" 125;letter-spacing:.06em;text-transform:uppercase;box-shadow:0 0 40px rgba(63,191,133,.25);cursor:pointer}
button:active{transform:scale(.97)}button[disabled]{opacity:.4}
#st{min-height:1.4em;font-size:13px;color:#8FD1B0}
a{color:#8d8d89;font-size:12px}
</style></head><body>
<span class="k">IRIDA · Tercer ull</span><h1>Diadema a punt</h1>
<button id="b" type="button">Escanejar</button>
<div id="st">Apunta a la persona i prem el botó.</div>
<a href="/">Veure l'última lectura</a>
<script>
const b=document.getElementById('b'),st=document.getElementById('st');
async function last(){try{const r=await fetch('/info',{cache:'no-store'});return await r.json()}catch(e){return null}}
b.addEventListener('click',async()=>{
  b.disabled=true;st.textContent='Escanejant…';
  const abans=await last();const ultim=abans?abans.last:0;
  try{await fetch('/escaneja',{method:'POST'})}catch(e){}
  for(let i=0;i<40;i++){await new Promise(r=>setTimeout(r,500));const j=await last();
    if(j&&j.last&&j.last!==ultim){const f=(j.fotos||[]).find(x=>x.id===j.last)||{};
      location.href='/?id='+j.last+'&n='+encodeURIComponent(f.n||'')+'&e='+encodeURIComponent(f.e||'');return}}
  st.textContent='No ha respost. Torna-ho a provar.';b.disabled=false;
});
</script></body></html>)IRIDA";
