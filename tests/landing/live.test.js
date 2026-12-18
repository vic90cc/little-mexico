// E2E del modo live (Netlify) sobre la carpeta generada por tools/deploy/build_netlify.py.
// Un servidor local imita a Netlify: sirve archivos estáticos y acepta POST / urlencoded. Sin red externa.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const http = require('http');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '../..');
const OUT = path.join(ROOT, 'dist/netlify-test');  // nunca la carpeta que se publica
const EVIDENCE = path.join(ROOT, 'docs/evidence/live');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.pdf': 'application/pdf', '.png': 'image/png', '.txt': 'text/plain', '.webp': 'image/webp' };
let browser, server, base, posts = [], configOverride = null, protectedSite = false;

before(async () => {
  execFileSync('python3', ['tools/deploy/build_netlify.py', '--config', 'tests/fixtures/site.config.test.json', '--out', 'dist/netlify-test'], { cwd: ROOT });
  fs.mkdirSync(EVIDENCE, { recursive: true });
  server = http.createServer((req, res) => {
    // Sitio privado en Netlify: todo (también el POST del formulario) exige la cookie de acceso.
    if (protectedSite && !(req.headers.cookie || '').includes('nf_access=1')) { res.writeHead(401); return res.end('Unauthorized'); }
    if (req.method === 'POST' && req.url === '/') {
      let b = ''; req.on('data', (c) => (b += c));
      req.on('end', () => { posts.push({ type: req.headers['content-type'], body: b }); res.writeHead(200, { 'Content-Type': 'text/html' }); res.end('ok'); });
      return;
    }
    const url = decodeURIComponent(req.url.split('?')[0]);
    if (url === '/config.js' && configOverride) { res.writeHead(200, { 'Content-Type': 'text/javascript' }); return res.end(configOverride); }
    const f = path.join(OUT, url === '/' ? 'index.html' : url);
    if (!f.startsWith(OUT) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  base = `http://127.0.0.1:${server.address().port}`;
  browser = await chromium.launch();
});
after(async () => { await browser.close(); server.close(); });

async function open(query = '', vp = { width: 1280, height: 800 }) {
  const ctx = await browser.newContext({ viewport: vp });
  const page = await ctx.newPage();
  const external = [], errors = [];
  page.on('request', (r) => { if (!r.url().startsWith(base) && !r.url().startsWith('data:')) external.push(r.url()); });
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(base + '/' + query);
  await page.waitForLoadState('load');
  return { ctx, page, external, errors };
}

test('build: formulario estático para Netlify con todos los campos que envía app.js; cabeceras de seguridad', () => {
  const html = fs.readFileSync(path.join(OUT, 'index.html'), 'utf8');
  const form = html.match(/<form name="beta-padres" data-netlify="true" netlify-honeypot="bot-field" hidden>([\s\S]*?)<\/form>/);
  assert.ok(form, 'formulario estático');
  const names = [...form[1].matchAll(/name="([^"]+)"/g)].map((m) => m[1]);
  for (const f of ['bot-field', 'email', 'interest', 'worlds', 'pay_pref', 'adult', 'privacy', 'news', 'msg', 'offer', 'utm_campaign', 'utm_content', 'lang', 'privacy_version']) assert.ok(names.includes(f), f);
  assert.match(html, /connect-src 'self'/);
  assert.match(html, /<meta property="og:image" content="https:\/\/little-mexico-test\.example\.com\/assets\/og\.png">/);
  assert.ok(fs.existsSync(path.join(OUT, 'assets/og.png')));
  const headers = fs.readFileSync(path.join(OUT, '_headers'), 'utf8');
  assert.match(headers, /Content-Security-Policy: .*frame-ancestors 'none'/);
  assert.match(headers, /X-Content-Type-Options: nosniff/);
  assert.match(fs.readFileSync(path.join(OUT, 'config.js'), 'utf8'), /mode: "live", leadEndpoint: "\/"/);
  assert.match(fs.readFileSync(path.join(ROOT, 'apps/landing/config.js'), 'utf8'), /mode: "demo"/, 'el repo sigue en demo');
});

test('live: registro real llega a Netlify (urlencoded, form-name, mundos), sin red externa ni errores', async () => {
  posts = [];
  const { ctx, page, external, errors } = await open('?lang=es&msg=roots&offer=bundle3&utm_campaign=lm_val_la_roots_bundle3');
  assert.equal(await page.isVisible('#mode-banner'), false);
  assert.equal(await page.isVisible('#news'), false, 'sin casilla de novedades en live');
  assert.equal(await page.isVisible('#reserva'), false, 'reserva desactivada');
  await page.fill('#email', 'familia@example.com');
  await page.check('input[name=interest][value=both]');
  await page.check('input[name=worlds][value=mexican_kitchen]');
  await page.check('input[name=worlds][value=day_of_the_dead]');
  await page.check('input[name=pay_pref][value=bundle]');
  await page.check('#adult'); await page.check('#privacy');
  await page.click('#submit');
  await page.waitForSelector('#success:not([hidden])');
  assert.match(await page.textContent('#ok-p'), /Recibimos tu registro/);
  assert.equal(posts.length, 1);
  assert.equal(posts[0].type, 'application/x-www-form-urlencoded');
  const p = Object.fromEntries(new URLSearchParams(posts[0].body));
  assert.equal(p['form-name'], 'beta-padres');
  assert.equal(p['bot-field'], '');
  assert.equal(p.email, 'familia@example.com');
  assert.equal(p.worlds, 'mexican_kitchen,day_of_the_dead');
  assert.equal(p.pay_pref, 'bundle');
  assert.equal(p.msg, 'roots'); assert.equal(p.offer, 'bundle3');
  assert.equal(p.utm_campaign, 'lm_val_la_roots_bundle3');
  assert.equal(p.news, 'false');
  assert.equal(p.privacy_version, '2026-12-17');
  for (const k of Object.keys(p)) assert.doesNotMatch(k, /child|kid|niñ|hijo|age|edad|birth|phone/);
  assert.deepEqual(external, []); assert.deepEqual(errors, []);
  await ctx.close();
});

// URLs exactas de la primera tanda (D-019), tal como salen de 03_URLS.csv del kit de Muse
const T1_FINAL = [
  ['A2-roots-en', 'roots', 'lm_play_LA_A_raices'],
  ['B2-words-en', 'spanish', 'lm_play_LA_B_espanol'],
];
for (const [cid, msg, camp] of T1_FINAL) {
  test(`live: URL de T1 ${cid} muestra mensaje, US$4.99 destacado, «en desarrollo» y guarda la campaña`, async () => {
    posts = [];
    const q = `?msg=${msg}&offer=single&lang=en&utm_source=meta&utm_medium=paid_social&utm_campaign=${camp}&utm_content=${cid}`;
    const { ctx, page, external, errors } = await open(q, { width: 390, height: 844 });
    assert.match(await page.getAttribute('html', 'lang'), /^en/);
    const featured = page.locator('#plans .plan.featured');
    assert.equal(await featured.count(), 1);
    assert.equal(await featured.getAttribute('data-tier'), 'single');
    assert.match(await featured.textContent(), /\$4\.99/);
    const body = await page.textContent('body');
    assert.match(body, /in development/i);
    assert.match(body, /not available yet/i);
    assert.doesNotMatch(body, /subscription, ever/i);
    await page.fill('#email', 'familia@example.com');
    await page.check('input[name=interest][value=both]');
    await page.check('input[name=worlds][value=mexican_kitchen]');
    await page.check('input[name=pay_pref][value=singles]');
    await page.check('#adult'); await page.check('#privacy');
    await page.click('#submit');
    await page.waitForSelector('#success:not([hidden])');
    const p = Object.fromEntries(new URLSearchParams(posts[0].body));
    assert.equal(p.msg, msg); assert.equal(p.offer, 'single'); assert.equal(p.lang, 'en');
    assert.equal(p.utm_campaign, camp); assert.equal(p.utm_content, cid);
    assert.deepEqual(external, []); assert.deepEqual(errors, []);
    await ctx.close();
  });
}

test('live: el aviso de privacidad muestra responsable, contacto y proveedor', async () => {
  const { ctx, page } = await open('?lang=es');
  const priv = await page.textContent('#privacidad');
  assert.match(priv, /SYN-Responsable de prueba/);
  assert.match(priv, /privacidad@example\.com/);
  assert.match(priv, /Netlify/);
  assert.doesNotMatch(priv, /borrador/i);
  await page.click('button[data-lang=en]');
  assert.match(await page.textContent('#privacidad'), /Controller: SYN-Responsable de prueba/);
  await ctx.close();
});

test('live: la trampa anti-spam llena no envía nada', async () => {
  posts = [];
  const { ctx, page } = await open('?lang=en');
  await page.fill('#email', 'bot@example.com');
  await page.check('#adult'); await page.check('#privacy');
  await page.evaluate(() => { document.querySelector('#beta-form input[name=bot-field]').value = 'spam'; });
  await page.click('#submit');
  await page.waitForSelector('#success:not([hidden])');
  assert.equal(posts.length, 0);
  await ctx.close();
});

test('live: error del servidor muestra mensaje y no confirma', async () => {
  const { ctx, page } = await open('?lang=es');
  await page.route('**/', (route) => route.request().method() === 'POST' ? route.fulfill({ status: 500, body: 'x' }) : route.continue());
  await page.fill('#email', 'familia@example.com');
  await page.check('#adult'); await page.check('#privacy');
  await page.click('#submit');
  await page.waitForSelector('#send-err:not([hidden])');
  assert.equal(await page.isVisible('#success'), false);
  await ctx.close();
});

test('live: configuración incompleta bloquea el formulario y muestra aviso', async () => {
  configOverride = 'window.LM_CONFIG = { mode: "live", leadEndpoint: "/", formName: "beta-padres", controller: "", contactEmail: "", privacyVersion: "x", reservationUrl: null };';
  try {
    const { ctx, page } = await open('?lang=es');
    assert.equal(await page.isVisible('#mode-banner'), true);
    assert.match(await page.textContent('#mode-banner'), /Configuración incompleta/);
    assert.equal(await page.isDisabled('#submit'), true);
    await ctx.close();
  } finally { configOverride = null; }
});

test('live: evidencia visual en móvil y escritorio, sin desbordamiento', async () => {
  for (const [name, vp] of [['live-es-movil', { width: 390, height: 844 }], ['live-en-escritorio', { width: 1280, height: 800 }]]) {
    const { ctx, page } = await open(name.includes('en') ? '?lang=en&msg=spanish' : '?lang=es&msg=roots', vp);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    assert.ok(overflow <= 0);
    await page.evaluate(() => document.querySelectorAll('img[loading=lazy]').forEach((i) => (i.loading = 'eager')));
    await page.screenshot({ path: path.join(EVIDENCE, name + '.png'), fullPage: true });
    await ctx.close();
  }
});

// Experimento LA de 14 días (D-025): cada URL de campaign.json lleva a su mensaje, en el idioma del navegador,
// con US$4.99 destacado, aviso «en desarrollo» y atribución por anuncio (utm_campaign + utm_content).
const CAMPAIGN = JSON.parse(fs.readFileSync(path.join(ROOT, 'business/campaigns/la-14d/campaign.json'), 'utf8'));
const EXPM = JSON.parse(fs.readFileSync(path.join(ROOT, 'business/experiments/experiments.json'), 'utf8')).messages;
const URLS = Object.fromEntries(fs.readFileSync(path.join(ROOT, 'business/campaigns/la-14d/urls.csv'), 'utf8')
  .trim().split('\n').slice(1).map((l) => l.split(',')).map(([, id, url]) => [id, url]));
for (const ad of CAMPAIGN.ads) {
  for (const [locale, lang] of [['es-MX', 'es'], ['en-US', 'en']]) {
    test(`campaña LA14: ${ad.id} (${locale}) → mensaje del ángulo ${ad.angle}, US$4.99, «en desarrollo» y atribución`, async () => {
      posts = [];
      const url = URLS[ad.id];
      const ORIGIN = CAMPAIGN.landing.base_url;
      assert.ok(url && url.startsWith(ORIGIN + '?'), 'URL generada por build_campaign.py');
      assert.doesNotMatch(url, /[?&]lang=/, 'el idioma lo decide el navegador');
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, locale });
      const page = await ctx.newPage();
      const external = [];
      page.on('request', (r) => { if (!r.url().startsWith(base) && !r.url().startsWith('data:')) external.push(r.url()); });
      await page.goto(base + '/' + url.slice(ORIGIN.length));
      await page.waitForLoadState('load');
      const msg = CAMPAIGN.angles[ad.angle].msg;
      assert.match(await page.getAttribute('html', 'lang'), new RegExp('^' + lang));
      assert.equal((await page.textContent('[data-msg=headline]')).trim(), EXPM[msg][lang].headline);
      const featured = page.locator('#plans .plan.featured');
      assert.equal(await featured.getAttribute('data-tier'), 'single');
      assert.match(await featured.textContent(), /\$4\.99/);
      assert.match(await page.textContent('body'), lang === 'es' ? /en desarrollo/i : /in development/i);
      await page.fill('#email', 'familia@example.com');
      await page.check('input[name=interest][value=both]');
      await page.check('input[name=worlds][value=mexican_kitchen]');
      await page.check('input[name=pay_pref][value=singles]');
      await page.check('#adult'); await page.check('#privacy');
      await page.click('#submit');
      await page.waitForSelector('#success:not([hidden])');
      const p = Object.fromEntries(new URLSearchParams(posts[0].body));
      assert.equal(p.msg, msg); assert.equal(p.offer, 'single'); assert.equal(p.lang, lang);
      assert.equal(p.utm_campaign, CAMPAIGN.angles[ad.angle].utm_campaign);
      assert.equal(p.utm_content, ad.id);
      assert.deepEqual(external, []);
      await ctx.close();
    });
  }
}

test('reserva en el sitio publicado (D-036): solo con build habilitada; texto honesto y atribución <anuncio>__<idioma>', async () => {
  // Sin --enable-reservation (lo que se publica hoy): no hay reserva y la página dice que no cobra nada.
  let { ctx, page } = await open('?lang=es');
  assert.equal(await page.isHidden('#reserva'), true);
  assert.match(await page.textContent('[data-i18n=notyet_3]'), /No cobramos nada/);
  await ctx.close();
  // Config equivalente a una build con Payment Link (aquí de modo test; el navegador no sale a Stripe).
  const cfg = fs.readFileSync(path.join(OUT, 'config.js'), 'utf8')
    .replace('reservationUrl: null', 'reservationUrl: "https://buy.stripe.com/test_SYN12345678", reservationQa: true');
  configOverride = cfg;
  try {
    ({ ctx, page } = await open('?lang=en&msg=roots&offer=single&utm_campaign=lm_la14_A_raices&utm_content=LA14-A-reel'));
    assert.equal(await page.isVisible('#reserva'), true);
    const notyet = await page.textContent('[data-i18n=notyet_3]');
    assert.match(notyet, /optional, 100% refundable US\$5 reservation/);
    assert.doesNotMatch(notyet, /not charging/);
    assert.doesNotMatch(await page.textContent('#reserva'), /printable|lotería/i, 'los imprimibles no son incentivo (D-034)');
    assert.equal(await page.isVisible('#res-qa'), true, 'la build QA avisa que es sandbox');
    let target = null;
    await page.route('https://buy.stripe.com/**', (r) => { target = r.request().url(); r.abort(); });
    await page.check('#res-accept');
    await page.click('#res-btn').catch(() => {});
    await page.waitForTimeout(300);
    assert.equal(target, 'https://buy.stripe.com/test_SYN12345678?client_reference_id=LA14-A-reel__en');
    await ctx.close();
    // Regreso con ?reserva=return: la página estática NO confirma el pago.
    ({ ctx, page } = await open('?lang=es&reserva=return&session_id=cs_live_SYN123456'));
    assert.equal(await page.isVisible('#res-pending'), true);
    assert.equal(await page.isHidden('#res-ok'), true);
    await ctx.close();
  } finally {
    configOverride = null;
  }
});

test('D-038: CTA aprobado, términos y reembolso; guardas contra mezclar enlaces test y live', async () => {
  const base0 = fs.readFileSync(path.join(OUT, 'config.js'), 'utf8');
  const withRes = (s) => base0.replace('reservationUrl: null', s);
  try {
    configOverride = withRes('reservationUrl: "https://buy.stripe.com/test_SYN12345678", reservationQa: true');
    let { ctx, page } = await open('?lang=en');
    assert.equal((await page.textContent('#res-btn')).trim(), 'Reserve Early Access — $5');
    const terms = await page.textContent('#reserva');
    assert.match(terms, /in development and has no launch date/);
    assert.match(terms, /not a subscription/);
    assert.match(terms, /How to get a refund: email \S+@\S+ from the address you paid with/);
    assert.match(terms, /18 or older/);
    assert.doesNotMatch(terms, /\/month|per month|monthly/i);
    await page.click('button[data-lang=es]');
    assert.equal((await page.textContent('#res-btn')).trim(), 'Reserva tu acceso anticipado — $5 USD');
    assert.match(await page.textContent('#reserva'), /Cómo pedir tu reembolso/);
    // Sin aceptar 18+ y términos no se sale a Stripe.
    let target = null;
    await page.route('https://buy.stripe.com/**', (r) => { target = r.request().url(); r.abort(); });
    await page.click('#res-btn').catch(() => {});
    await page.waitForTimeout(200);
    assert.equal(target, null); assert.equal(await page.isVisible('#res-err'), true);
    await ctx.close();
    // Mezclas prohibidas: enlace TEST marcado como live, enlace LIVE en build QA, dominio ajeno → reserva oculta.
    for (const bad of ['reservationUrl: "https://buy.stripe.com/test_SYN12345678", reservationLive: true',
                       'reservationUrl: "https://buy.stripe.com/SYN12345678", reservationQa: true',
                       'reservationUrl: "https://evil.example.com/test_SYN12345678", reservationQa: true']) {
      configOverride = withRes(bad);
      ({ ctx, page } = await open('?lang=es'));
      assert.equal(await page.isHidden('#reserva'), true, bad);
      await ctx.close();
    }
  } finally { configOverride = null; }
});


test('regresión: en un sitio PRIVADO de Netlify el envío lleva la cookie de acceso (causa raíz del error 401)', async () => {
  protectedSite = true; posts = [];
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  await ctx.addCookies([{ name: 'nf_access', value: '1', url: base }]);
  try {
    for (const lang of ['es', 'en']) {
      const page = await ctx.newPage();
      await page.goto(`${base}/?lang=${lang}&utm_content=LA14-B-reel`);
      await page.fill('#email', `privado-${lang}@example.com`);
      await page.check('#adult'); await page.check('#privacy');
      await page.click('#submit');
      await page.waitForSelector('#ok-p', { state: 'visible' });
      assert.equal(await page.isHidden('#send-err'), true, lang);
      await page.close();
    }
    assert.equal(posts.length, 2);
    assert.match(posts[1].body, /utm_content=LA14-B-reel/);
  } finally { protectedSite = false; await ctx.close(); }
});

test('si Netlify rechaza el envío, el mensaje de error muestra el código (sin datos de la persona)', async () => {
  protectedSite = true;
  const ctx = await browser.newContext();   // sin cookie de acceso → 401 en todo; se carga la página con la cookie y luego se borra
  await ctx.addCookies([{ name: 'nf_access', value: '1', url: base }]);
  const page = await ctx.newPage();
  await page.goto(`${base}/?lang=en`);
  await ctx.clearCookies();
  await page.fill('#email', 'x@example.com'); await page.check('#adult'); await page.check('#privacy');
  await page.click('#submit');
  await page.waitForSelector('#send-err', { state: 'visible' });
  const t = await page.textContent('#send-err');
  assert.match(t, /couldn't sign you up.*\(401\)/);
  assert.doesNotMatch(t, /@/);
  protectedSite = false; await ctx.close();
});
