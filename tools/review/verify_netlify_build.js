// Verifica la carpeta publicable (dist/netlify) como la vería Netlify, incluido un sitio PRIVADO (cookie de acceso).
// Registro, consentimiento, validaciones y confirmaciones en ES y EN; responsive; sin solicitudes externas.
// Uso: node tools/review/verify_netlify_build.js [dist/netlify] [carpeta_evidencia]
// No publica nada. El servidor local imita Netlify Forms (POST / urlencoded) y exige la cookie como un sitio privado.
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const OUT = path.resolve(process.argv[2] || path.join(ROOT, 'dist/netlify'));
const EV = path.resolve(process.argv[3] || path.join(ROOT, 'docs/evidence/netlify-fix'));
const T = { '.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml','.pdf':'application/pdf','.txt':'text/plain' };
const posts = []; const results = []; let fails = 0;
const check = (name, ok, detail = '') => { results.push({ name, ok: !!ok, detail }); if (!ok) fails++; };
const srv = http.createServer((q, r) => {
  if (!(q.headers.cookie || '').includes('nf_access=1')) { r.writeHead(401); return r.end('Unauthorized'); }
  if (q.method === 'POST') { let b=''; q.on('data',c=>b+=c); q.on('end',()=>{ posts.push(Object.fromEntries(new URLSearchParams(b))); r.writeHead(200,{'Content-Type':'text/html'}); r.end('ok'); }); return; }
  const u = decodeURIComponent(q.url.split('?')[0]); const f = path.join(OUT, u === '/' ? 'index.html' : u);
  if (!f.startsWith(OUT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {'Content-Type': T[path.extname(f)] || 'application/octet-stream'}); fs.createReadStream(f).pipe(r);
});
(async () => {
  fs.mkdirSync(EV, { recursive: true });
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const base = `http://127.0.0.1:${srv.address().port}`;
  const b = await chromium.launch();
  const html = fs.readFileSync(path.join(OUT, 'index.html'), 'utf8'); const cfg = fs.readFileSync(path.join(OUT, 'config.js'), 'utf8');
  check('build: formulario estático beta-padres con honeypot', /<form name="beta-padres" data-netlify="true" netlify-honeypot="bot-field" hidden>/.test(html));
  check('build: reserva desactivada (reservationUrl null)', /reservationUrl: null/.test(cfg));
  check('build: responsable = playlittlemexico', /controller: "playlittlemexico"/.test(cfg));
  check('build: correo oficial', /contactEmail: "playlittlemexico@gmail.com"/.test(cfg));
  for (const lang of ['es', 'en']) for (const [vn, vp] of [['movil', { width: 390, height: 844 }], ['tablet', { width: 820, height: 1180 }], ['escritorio', { width: 1366, height: 900 }]]) {
    const ctx = await b.newContext({ viewport: vp }); await ctx.addCookies([{ name: 'nf_access', value: '1', url: base }]);
    const p = await ctx.newPage(); const ext = [], errs = [];
    p.on('request', x => { if (!x.url().startsWith(base)) ext.push(x.url()); }); p.on('pageerror', e => errs.push(e.message));
    await p.goto(`${base}/?lang=${lang}&msg=spanish&offer=single&utm_campaign=lm_la14_B_espanol&utm_content=LA14-B-reel`);
    await p.waitForLoadState('networkidle');
    const tag = `${lang}/${vn}`;
    check(`${tag}: sin desbordamiento horizontal`, await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1));
    check(`${tag}: 0 solicitudes externas y 0 errores JS`, ext.length === 0 && errs.length === 0, ext.concat(errs).join(' | '));
    check(`${tag}: aviso «en desarrollo» visible`, /desarrollo|development/i.test(await p.textContent('main')));
    check(`${tag}: aviso de privacidad con responsable y correo`, /playlittlemexico\..*playlittlemexico@gmail\.com/s.test(await p.textContent('[data-i18n=priv_1]')));
    check(`${tag}: reserva oculta`, await p.isHidden('#reserva'));
    if (vn !== 'movil') { await ctx.close(); continue; }
    // Validaciones
    await p.click('#submit');
    check(`${tag}: correo vacío → error visible`, await p.isVisible('#email-err'));
    await p.fill('#email', 'no-es-correo'); await p.click('#submit');
    check(`${tag}: correo inválido → error`, await p.isVisible('#email-err'));
    await p.fill('#email', `verifica-${lang}@example.com`); await p.click('#submit');
    check(`${tag}: sin 18+ ni privacidad → error de consentimiento`, await p.isVisible('#consent-err'));
    await p.check('#adult'); await p.click('#submit');
    check(`${tag}: sin aceptar privacidad → sigue el error`, await p.isVisible('#consent-err'));
    const picks = p.locator('#world-picks input[type=checkbox]'); const n = await picks.count();
    for (let i = 0; i < Math.min(4, n); i++) await picks.nth(i).check().catch(() => {});
    await p.check('#privacy');
    const n0 = posts.length; await p.click('#submit'); await p.waitForTimeout(300);
    check(`${tag}: 4 mundos → error «máximo 3» y no se envía`, (await p.isVisible('#worlds-err')) && posts.length === n0);
    await picks.nth(3).uncheck();
    check(`${tag}: con 3 mundos el error desaparece`, await p.isHidden('#worlds-err'));
    check(`${tag}: casilla de novedades oculta en live (sin doble opt-in)`, await p.locator('#news').evaluate(e => e.closest('label').hidden));
    const before = posts.length; await p.click('#submit'); await p.waitForSelector('#ok-p', { state: 'visible', timeout: 5000 }).catch(() => {});
    const okText = await p.textContent('#ok-p');
    check(`${tag}: confirmación tras envío`, (lang === 'es' ? /Recibimos tu registro/ : /We got your sign-up/).test(okText), okText);
    const sent = posts[before] || {};
    check(`${tag}: envío a Netlify con form-name, consentimiento y atribución`, sent['form-name'] === 'beta-padres' && sent.adult === 'true' && sent.privacy === 'true' && sent.utm_content === 'LA14-B-reel' && sent.lang === lang && sent.news === 'false' && sent.worlds.split(',').length === 3);
    check(`${tag}: el envío no lleva campos de menores`, Object.keys(sent).every(k => !/child|kid|niñ|hijo|age|edad|birth|name|nombre|phone/.test(k) || k === 'form-name'), Object.keys(sent).join(','));
    await p.screenshot({ path: path.join(EV, `confirmacion-${lang}-movil.png`) });
    await ctx.close();
  }
  await b.close(); srv.close();
  const md = ['# Verificación de la build de Netlify', '', `Fecha: ${new Date().toISOString().slice(0, 10)} · carpeta: \`${path.relative(ROOT, OUT)}\` · servidor local que imita un sitio PRIVADO de Netlify (exige cookie) + Netlify Forms`, '',
    `**Resultado: ${results.length - fails}/${results.length} comprobaciones OK**`, '', '| Comprobación | Resultado |', '|---|---|',
    ...results.map(r => `| ${r.name} | ${r.ok ? '✅' : '❌ ' + r.detail} |`)];
  fs.writeFileSync(path.join(EV, 'verificacion.md'), md.join('\n') + '\n');
  console.log(`${results.length - fails}/${results.length} OK · ${path.relative(ROOT, EV)}/verificacion.md`);
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
