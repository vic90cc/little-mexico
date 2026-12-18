// Verifica la versión PRIVADA de QA (dist/netlify-qa, D-038) y la página de gracias de la build pública.
// CTA aprobado ES/EN, términos, redirección al Payment Link de Stripe en modo TEST (interceptada: el navegador
// NO sale a Stripe), formulario separado beta-padres-qa, privacidad infantil, responsive y capturas.
// Uso: node tools/review/verify_qa_build.js [dist/netlify-qa] [dist/netlify] [carpeta_evidencia]
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const QA = path.resolve(process.argv[2] || path.join(ROOT, 'dist/netlify-qa'));
const PUB = path.resolve(process.argv[3] || path.join(ROOT, 'dist/netlify'));
const EV = path.resolve(process.argv[4] || path.join(ROOT, 'docs/evidence/stripe-sandbox'));
const LINK = JSON.parse(fs.readFileSync(path.join(ROOT, 'deploy/reservation.qa.json'), 'utf8')).payment_link;
const T = { '.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml','.pdf':'application/pdf','.txt':'text/plain' };
const results = []; let fails = 0; const posts = [];
const check = (name, ok, detail = '') => { results.push({ name, ok: !!ok, detail }); if (!ok) fails++; };
function serve(dir) {
  return http.createServer((q, r) => {
    if (!(q.headers.cookie || '').includes('nf_access=1')) { r.writeHead(401); return r.end('Unauthorized'); }
    if (q.method === 'POST') { let b=''; q.on('data',c=>b+=c); q.on('end',()=>{ posts.push(Object.fromEntries(new URLSearchParams(b))); r.writeHead(200); r.end('ok'); }); return; }
    const u = decodeURIComponent(q.url.split('?')[0]); const f = path.join(dir, u === '/' ? 'index.html' : u);
    if (!f.startsWith(dir) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, {'Content-Type': T[path.extname(f)] || 'application/octet-stream'}); fs.createReadStream(f).pipe(r);
  });
}
const listen = (s) => new Promise(r => s.listen(0, '127.0.0.1', () => r(`http://127.0.0.1:${s.address().port}`)));
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
const VIEWS = [['movil', { width: 390, height: 844 }], ['escritorio', { width: 1366, height: 900 }]];

(async () => {
  fs.mkdirSync(EV, { recursive: true });
  // 1. Build
  const cfg = fs.readFileSync(path.join(QA, 'config.js'), 'utf8'); const html = fs.readFileSync(path.join(QA, 'index.html'), 'utf8');
  check('build QA: Payment Link de modo TEST y bandera reservationQa', cfg.includes(`reservationUrl: "${LINK}", reservationQa: true`) && /\/test_/.test(LINK));
  check('build QA: sin enlaces live ni reservationLive', !/reservationLive/.test(cfg) && !/buy\.stripe\.com\/(?!test_)/.test(walk(QA).filter(f => /\.(html|js)$/.test(f)).map(f => fs.readFileSync(f, 'utf8')).join('\n')));
  check('build QA: formulario separado beta-padres-qa', /<form name="beta-padres-qa" data-netlify="true"/.test(html) && /formName: "beta-padres-qa"/.test(cfg));
  check('build QA: banner «QA PRIVADA», robots Disallow / y X-Robots-Tag', html.includes('QA PRIVADA') && /Disallow: \//.test(fs.readFileSync(path.join(QA, 'robots.txt'), 'utf8')) && /X-Robots-Tag: noindex, nofollow/.test(fs.readFileSync(path.join(QA, '_headers'), 'utf8')));
  const all = [QA, PUB].flatMap(walk).filter(f => /\.(html|js|txt|json|css)$|_headers$/.test(f)).map(f => fs.readFileSync(f, 'utf8')).join('\n');
  check('builds QA y pública: sin claves de Stripe (sk_/rk_/pk_/whsec_)', !/\b(sk|rk|pk)_(test|live)_[A-Za-z0-9]{6,}|whsec_[A-Za-z0-9]{6,}/.test(all));
  check('builds QA y pública: sin rastreadores (gtag, GTM, fbq, píxel de Meta, analytics)', !/googletagmanager|gtag\(|fbq\(|connect\.facebook\.net|google-analytics|plausible|hotjar|segment\.com/i.test(all));
  const pcfg = fs.readFileSync(path.join(PUB, 'config.js'), 'utf8');
  check('build PÚBLICA: checkout apagado (reservationUrl null)', /reservationUrl: null/.test(pcfg) && !/buy\.stripe\.com/.test(pcfg));

  const sQA = serve(QA), sPUB = serve(PUB); const bQA = await listen(sQA), bPUB = await listen(sPUB);
  const b = await chromium.launch();
  for (const lang of ['es', 'en']) for (const [vn, vp] of VIEWS) {
    const tag = `QA ${lang}/${vn}`;
    const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 2 }); await ctx.addCookies([{ name: 'nf_access', value: '1', url: bQA }]);
    const p = await ctx.newPage(); const ext = [], errs = []; let stripe = null;
    p.on('pageerror', e => errs.push(e.message));
    await ctx.route('**/*', r => { const u = r.request().url(); if (u.startsWith(bQA)) return r.continue(); if (u.startsWith('https://buy.stripe.com/')) { stripe = u; return r.fulfill({ status: 200, contentType: 'text/html', body: '<h1>Stripe (interceptado en la prueba)</h1>' }); } ext.push(u); return r.abort(); });
    await p.goto(`${bQA}/?lang=${lang}&msg=onetime&offer=single&utm_campaign=lm_la14_C_pago_unico&utm_content=LA14-C-reel`);
    await p.waitForLoadState('networkidle');
    check(`${tag}: sin desbordamiento horizontal`, await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1));
    check(`${tag}: reserva visible con aviso de sandbox`, (await p.isVisible('#reserva')) && (await p.isVisible('#res-qa')));
    const cta = (await p.textContent('#res-btn')).trim();
    check(`${tag}: CTA aprobado`, cta === (lang === 'es' ? 'Reserva tu acceso anticipado — $5 USD' : 'Reserve Early Access — $5'), cta);
    const box = await p.locator('#res-btn').boundingBox();
    check(`${tag}: CTA táctil ≥ 44 px de alto`, box && box.height >= 44, box && box.height);
    const res = await p.textContent('#reserva');
    check(`${tag}: precio US$5 visible y sin cobro recurrente`, /US\$5\b/.test(res) && !/\/\s?(mes|month)|mensual|monthly|per month|al mes|suscripción mensual/i.test(res));
    check(`${tag}: «en desarrollo» y sin fecha de lanzamiento`, lang === 'es' ? /en desarrollo y todavía no tiene fecha/.test(res) : /in development and has no launch date/.test(res));
    check(`${tag}: qué recibe, reembolso total, procedimiento y correo`, (lang === 'es' ? /lugar prioritario.*Reembolso total.*Cómo pedir tu reembolso: escribe a playlittlemexico@gmail\.com/s : /priority access.*Full refund.*How to get a refund: email playlittlemexico@gmail\.com/s).test(res));
    check(`${tag}: solo adultos (18+)`, /18/.test(res));
    await p.locator('#reserva').scrollIntoViewIfNeeded();
    await p.click('#res-btn'); await p.waitForTimeout(250);
    check(`${tag}: sin aceptar 18+ y términos no se va a Stripe`, stripe === null && await p.isVisible('#res-err'));
    await p.locator('#reserva').screenshot({ path: path.join(EV, `reserva-${lang}-${vn}.png`) });
    await p.check('#res-accept');
    await Promise.all([p.waitForURL(/buy\.stripe\.com/, { timeout: 5000 }).catch(() => {}), p.click('#res-btn')]);
    check(`${tag}: redirige al Payment Link TEST con client_reference_id <anuncio>__<idioma>`, stripe === `${LINK}?client_reference_id=LA14-C-reel__${lang}`, stripe);
    check(`${tag}: 0 solicitudes externas (fuera de Stripe) y 0 errores JS`, ext.length === 0 && errs.length === 0, ext.concat(errs).join(' | '));
    await ctx.close();
  }
  // 2. Regresión del formulario en QA (formulario separado) + enlace a la reserva tras registrarse
  for (const lang of ['es', 'en']) {
    const ctx = await b.newContext({ viewport: { width: 390, height: 844 } }); await ctx.addCookies([{ name: 'nf_access', value: '1', url: bQA }]);
    const p = await ctx.newPage(); await p.goto(`${bQA}/?lang=${lang}&utm_content=LA14-A-reel`);
    await p.fill('#email', `qa-${lang}@example.com`); await p.check('#adult'); await p.check('#privacy');
    const n0 = posts.length; await p.click('#submit'); await p.waitForSelector('#ok-p', { state: 'visible', timeout: 5000 }).catch(() => {});
    const sent = posts[n0] || {};
    check(`QA ${lang}: registro llega como form-name beta-padres-qa con consentimiento`, sent['form-name'] === 'beta-padres-qa' && sent.adult === 'true' && sent.privacy === 'true' && sent.lang === lang);
    check(`QA ${lang}: el registro no lleva campos de menores`, Object.keys(sent).every(k => !/child|kid|niñ|hijo|age|edad|birth|name|nombre|phone/.test(k) || k === 'form-name'));
    check(`QA ${lang}: tras registrarse se ofrece la reserva opcional`, await p.isVisible('#ok-res'));
    await ctx.close();
  }
  // 3. Página de gracias (After payment): QA y pública
  for (const [kind, base] of [['QA', bQA], ['pública', bPUB]]) for (const lang of ['es', 'en']) for (const [vn, vp] of VIEWS) {
    const tag = `gracias ${kind} ${lang}/${vn}`;
    const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 2, locale: lang === 'es' ? 'es-MX' : 'en-US' }); await ctx.addCookies([{ name: 'nf_access', value: '1', url: base }]);
    const p = await ctx.newPage(); const ext = [], errs = [], bad = [];
    p.on('request', x => { if (!x.url().startsWith(base)) ext.push(x.url()); }); p.on('pageerror', e => errs.push(e.message));
    p.on('response', x => { if (x.status() >= 400) bad.push(x.url()); });
    await p.goto(`${base}/gracias.html`);   // sin ?lang: el idioma sale del navegador (Stripe no conoce el idioma)
    await p.waitForLoadState('networkidle');
    const t = await p.textContent('main');
    check(`${tag}: idioma según el navegador`, lang === 'es' ? /¡Gracias por apoyar/.test(t) : /Thank you for supporting/.test(t));
    check(`${tag}: no confirma pagos (el recibo de Stripe sí)`, lang === 'es' ? /no confirma pagos/.test(t) : /does not confirm payments/.test(t));
    check(`${tag}: etapa de desarrollo, reembolso y correo`, /playlittlemexico@gmail\.com/.test(t) && (lang === 'es' ? /en desarrollo.*100% reembolsable/s : /in development.*100% refundable/s).test(t));
    check(`${tag}: enlace de regreso a la landing`, /^\.\/(\?lang=en)?$/.test(await p.getAttribute('[data-t=back]', 'href')));
    check(`${tag}: banner de sandbox ${kind === 'QA' ? 'visible' : 'oculto'}`, (await p.isVisible('#qa-banner')) === (kind === 'QA'));
    check(`${tag}: sin desbordamiento, 0 externas, 0 errores, 0 recursos rotos`, (await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1)) && !ext.length && !errs.length && !bad.length, ext.concat(errs, bad).join(' | '));
    if (kind === 'pública') await p.screenshot({ path: path.join(EV, `gracias-${lang}-${vn}.png`), fullPage: true });
    await ctx.close();
  }
  // 4. Landing QA completa (capturas para el reporte)
  for (const lang of ['es', 'en']) for (const [vn, vp] of VIEWS) {
    const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 1 }); await ctx.addCookies([{ name: 'nf_access', value: '1', url: bQA }]);
    const p = await ctx.newPage(); await p.goto(`${bQA}/?lang=${lang}`); await p.waitForLoadState('networkidle');
    await p.screenshot({ path: path.join(EV, `landing-qa-${lang}-${vn}.png`), fullPage: true }); await ctx.close();
  }
  await b.close(); sQA.close(); sPUB.close();
  const md = ['# Verificación de la versión de QA (Stripe sandbox) y de la página de gracias', '',
    `Fecha: ${new Date().toISOString().slice(0, 10)} · \`${path.relative(ROOT, QA)}\` y \`${path.relative(ROOT, PUB)}\` · servidor local que imita un sitio PRIVADO de Netlify.`,
    'La navegación a Stripe se **intercepta**: esta verificación comprueba el enlace y los parámetros, no la página de Stripe ni pagos.', '',
    `**Resultado: ${results.length - fails}/${results.length} comprobaciones OK**`, '', '| Comprobación | Resultado |', '|---|---|',
    ...results.map(r => `| ${r.name} | ${r.ok ? '✅' : '❌ ' + r.detail} |`)];
  fs.writeFileSync(path.join(EV, 'verificacion_qa.md'), md.join('\n') + '\n');
  console.log(`${results.length - fails}/${results.length} OK · ${path.relative(ROOT, EV)}/verificacion_qa.md`);
  if (fails) console.log(results.filter(r => !r.ok).map(r => '  ❌ ' + r.name + ' ' + r.detail).join('\n'));
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
