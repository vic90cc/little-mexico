// Uso: node tools/landing/measure_mobile.js <raíz del repo> [es|en] [captura.png]  (evidencia CRO móvil, D-029)
// Mide la landing móvil (390×844): altura total y posición de los elementos clave.
const {chromium}=require('playwright');const path=require('path');
const root=process.argv[2], lang=process.argv[3]||'es', shot=process.argv[4];
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:shot?2:1});const p=await c.newPage();
await p.goto('file://'+path.join(root,'apps/landing/index.html')+'?lang='+lang);await p.waitForTimeout(400);
const r=await p.evaluate(()=>{const y=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return Math.round(b.top+scrollY)};
 const vis=s=>{const e=document.querySelector(s);if(!e)return false;const b=e.getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight};
 return {altura_total:document.documentElement.scrollHeight,encabezado_alto:Math.round(document.querySelector('.top').getBoundingClientRect().bottom),
 h1:y('h1'),cta_principal:y('#cta-hero'),aviso_desarrollo:y('.honest'),beneficios:y('.benefits'),actividades:y('#demo'),estado:y('.status'),mundos:y('#mundos'),precios:y('#precios'),formulario:y('#beta'),
 en_primera_pantalla:{badge:vis('.badge'),h1:vis('h1'),lead:vis('.lead'),cta:vis('#cta-hero'),aviso:vis('.honest')}}});
console.log(JSON.stringify(r));if(shot)await p.screenshot({path:shot});await b.close()})();
