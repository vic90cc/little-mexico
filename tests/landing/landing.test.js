// Pruebas E2E de la landing (Fase 0). Ejecutar: node --test tests/landing
// Usa el Chromium local de Playwright. Sin red: cualquier petición no-file:// falla la prueba.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '../..');
const URL = 'file://' + path.join(ROOT, 'apps/landing/index.html');
const CATALOG = JSON.parse(fs.readFileSync(path.join(ROOT, 'business/catalog/catalog.json'), 'utf8'));
const EXPERIMENTS = JSON.parse(fs.readFileSync(path.join(ROOT, 'business/experiments/experiments.json'), 'utf8'));
const EVIDENCE = path.join(ROOT, 'docs/evidence/landing');
const VIEWPORTS = { desktop: { width: 1280, height: 800 }, mobile: { width: 390, height: 844 } };

let browser;
before(async () => { browser = await chromium.launch(); fs.mkdirSync(EVIDENCE, { recursive: true }); });
after(async () => { await browser.close(); });

async function open(query, vp = 'desktop') {
  const ctx = await browser.newContext({ viewport: VIEWPORTS[vp], locale: 'es-MX' });
  const page = await ctx.newPage();
  const external = [];
  const errors = [];
  page.on('request', (r) => { if (!r.url().startsWith('file://') && !r.url().startsWith('data:')) external.push(r.url()); });
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(URL + query);
  await page.waitForLoadState('load');
  return { ctx, page, external, errors };
}

for (const lang of ['es', 'en']) {
  for (const vp of ['desktop', 'mobile']) {
    test(`render ${lang}/${vp}: sin red, sin errores, sin desbordamiento, evidencia`, async () => {
      const { ctx, page, external, errors } = await open(`?lang=${lang}`, vp);
      assert.deepEqual(external, [], 'no debe haber peticiones externas');
      assert.deepEqual(errors, []);
      assert.equal(await page.getAttribute('html', 'lang'), lang === 'es' ? 'es-MX' : 'en-US');
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      assert.ok(overflow <= 0, `desbordamiento horizontal ${overflow}px`);
      // Las imágenes con loading=lazy fuera de pantalla aún no cargan: se fuerzan antes de evaluar.
      await page.evaluate(() => Promise.all([...document.images].map((i) => { i.loading = 'eager'; return i.complete ? 0 : new Promise((r) => { i.onload = r; i.onerror = r; }); })));
      const broken = await page.evaluate(() => [...document.images].filter((i) => !i.complete || i.naturalWidth === 0).map((i) => i.src));
      assert.deepEqual(broken, [], 'imágenes rotas');
      await page.screenshot({ path: path.join(EVIDENCE, `${lang}-${vp}.png`), fullPage: true });
      await ctx.close();
    });
  }
}

test('i18n: EN no deja textos en español en elementos traducibles clave', async () => {
  const { ctx, page } = await open('?lang=en');
  assert.equal((await page.textContent('h1')).trim(), EXPERIMENTS.messages.roots.en.headline);
  assert.equal((await page.textContent('#cta-hero')).trim(), CATALOG.beta.cta_en);
  assert.equal((await page.textContent('#beta-h')).trim(), 'Join the parent beta');
  await page.click('button[data-lang="es"]');
  assert.equal((await page.textContent('#cta-hero')).trim(), CATALOG.beta.cta_es);
  assert.equal(await page.getAttribute('button[data-lang="es"]', 'aria-pressed'), 'true');
  await ctx.close();
});

test('mensajes (EXP-C/D): v=a|b y msg=edu|nofee cambian solo titular y bajada; mismos precios', async () => {
  const pages = {};
  for (const q of ['v=a', 'v=b', 'msg=edu', 'msg=nofee', 'msg=inventado']) pages[q] = await open('?lang=es&' + q);
  const h = async (q) => (await pages[q].page.textContent('h1')).trim();
  assert.equal(await h('v=a'), EXPERIMENTS.messages.roots.es.headline);
  assert.equal(await h('v=b'), EXPERIMENTS.messages.spanish.es.headline);
  assert.equal(await h('msg=edu'), EXPERIMENTS.messages.edu.es.headline);
  assert.equal(await h('msg=nofee'), EXPERIMENTS.messages.nofee.es.headline);
  assert.equal(await h('msg=inventado'), EXPERIMENTS.messages.roots.es.headline, 'valor desconocido → mensaje por defecto');
  assert.equal((await pages['msg=nofee'].page.textContent('.lead')).trim(), EXPERIMENTS.messages.nofee.es.lead);
  const prices = async (q) => pages[q].page.$$eval('.plan .price', (e) => e.map((x) => x.textContent));
  assert.deepEqual(await prices('v=a'), await prices('msg=nofee'));
  for (const v of Object.values(pages)) await v.ctx.close();
});

test('precios mostrados = business/catalog/catalog.json (pago único, USD y MXN)', async () => {
  const { ctx, page } = await open('?lang=en');
  const tiers = ['single', 'explorer_bundle', 'family_bundle', 'adventures_collection', 'grand_collection'];
  assert.deepEqual(await page.$$eval('.plan', (e) => e.map((x) => x.dataset.tier)), tiers);
  for (const t of tiers) {
    const txt = await page.textContent(`.plan[data-tier="${t}"]`);
    const p = CATALOG.price_tiers[t];
    assert.ok(txt.includes('US$' + p.USD.toFixed(2)), `USD ${t}`);
    assert.ok(txt.includes('$' + p.MXN + ' MXN'), `MXN ${t}`);
    assert.match(txt, /one-time purchase/);
  }
  assert.match(await page.textContent('.plan[data-tier="family_bundle"]'), /≈ US\$4\.33 per world/);
  assert.doesNotMatch(await page.innerText('#precios'), /\/mo|per month|monthly/i, 'sin mensualidades en el modelo principal');
  await ctx.close();
});

test('mundos: 1 gratuito + 12 propuestos desde el catálogo, sin botones de compra', async () => {
  const { ctx, page } = await open('?lang=es');
  const free = await page.$$eval('#free-world .world-card', (e) => e.map((x) => x.dataset.world));
  assert.deepEqual(free, ['magical_village']);
  const premium = await page.$$eval('#world-grid .world-card', (e) => e.map((x) => x.dataset.world));
  assert.deepEqual(premium, CATALOG.worlds.filter((w) => w.tier === 'premium').map((w) => w.world_id));
  assert.match(await page.textContent('#free-world'), /Mundo gratuito · sin anuncios/);
  for (const id of premium) {
    const txt = await page.textContent(`[data-world="${id}"]`);
    assert.match(txt, /US\$4\.99 pago único/);
    assert.match(txt, /Propuesto|En concepto/);
  }
  const buyish = await page.$$eval('a, button', (e) => e.map((x) => x.textContent).filter((t) => /comprar|buy now|añadir al carrito|add to cart/i.test(t)));
  assert.deepEqual(buyish, [], 'nada se vende todavía: sin botones de compra');
  await ctx.close();
});

test('ofertas (EXP-A/B/E): resaltado de precio y suscripción solo como idea etiquetada', async () => {
  const def = await open('?lang=es');
  assert.equal(await def.page.$$eval('.plan.featured', (e) => e.length), 0);
  assert.equal(await def.page.isVisible('#sub-exp'), false);
  await def.ctx.close();
  const a = await open('?lang=es&offer=single');
  assert.deepEqual(await a.page.$$eval('.plan.featured', (e) => e.map((x) => x.dataset.tier)), ['single']);
  await a.ctx.close();
  const b = await open('?lang=en&offer=bundle3');
  assert.deepEqual(await b.page.$$eval('.plan.featured', (e) => e.map((x) => x.dataset.tier)), ['family_bundle']);
  await b.ctx.close();
  const e = await open('?lang=es&offer=subopt');
  assert.equal(await e.page.isVisible('#sub-exp'), true);
  const t = await e.page.textContent('#sub-exp');
  assert.match(t, /Idea en evaluación/);
  assert.match(t, /No existe ni se vende/);
  assert.match(t, /US\$5\.99/);
  await e.ctx.close();
});

test('i18n: todos los textos traducibles cambian entre ES y EN', async () => {
  const es = await open('?lang=es');
  const en = await open('?lang=en');
  const grab = (p) => p.$$eval('[data-i18n]', (e) => e.map((x) => [x.getAttribute('data-i18n'), x.textContent.trim()]));
  const a = await grab(es.page);
  const b = await grab(en.page);
  assert.equal(a.length, b.length);
  const same = a.filter(([k, t], i) => t === b[i][1]).map(([k]) => k);
  assert.deepEqual(same, [], 'claves sin traducción');
  const empty = b.filter(([, t]) => !t).map(([k]) => k);
  assert.deepEqual(empty, [], 'claves sin texto en EN');
  await es.ctx.close(); await en.ctx.close();
});

test('formulario: estados de validación y modo demo sin red ni almacenamiento', async () => {
  const { ctx, page, external } = await open('?lang=es&v=b&offer=bundle3&utm_campaign=test');
  assert.equal(await page.isVisible('#success'), false, 'éxito oculto al inicio');
  await page.click('#submit');
  assert.equal(await page.isVisible('#email-err'), true);
  assert.equal(await page.getAttribute('#email', 'aria-invalid'), 'true');
  await page.fill('#email', 'adulto@example.com');
  await page.click('#submit');
  assert.equal(await page.isVisible('#email-err'), false);
  assert.equal(await page.isVisible('#consent-err'), true);
  assert.equal(await page.isVisible('#success'), false);
  await page.check('#adult');
  await page.click('#submit');
  assert.equal(await page.isVisible('#consent-err'), true, 'falta aviso de privacidad');
  await page.check('#privacy');
  assert.equal(await page.isChecked('#news'), false, 'marketing opcional desmarcado por defecto');
  // Selección de mundos: máximo 3.
  for (const w of ['mexican_kitchen', 'xochimilco', 'little_market', 'maya_jungle']) await page.check(`input[name=worlds][value=${w}]`);
  assert.equal(await page.isVisible('#worlds-err'), true);
  await page.click('#submit');
  assert.equal(await page.isVisible('#success'), false, 'no envía con más de 3 mundos');
  await page.uncheck('input[name=worlds][value=maya_jungle]');
  assert.equal(await page.isVisible('#worlds-err'), false);
  assert.equal(await page.isChecked('input[name=pay_pref][value=unsure]'), true, 'preferencia de pago neutral por defecto');
  await page.click('#submit');
  assert.equal(await page.isVisible('#success'), true);
  assert.equal(await page.inputValue('#email'), '', 'el correo no se retiene tras enviar');
  assert.equal(await page.inputValue('#msg'), 'spanish');
  assert.equal(await page.inputValue('#offer'), 'bundle3');
  assert.equal(await page.$$eval('input[name=worlds]:checked', (e) => e.length), 0, 'el formulario se limpia');
  const storage = await page.evaluate(() => ({ ls: localStorage.length, ss: sessionStorage.length, ck: document.cookie }));
  assert.deepEqual(storage, { ls: 0, ss: 0, ck: '' });
  assert.deepEqual(await ctx.cookies(), []);
  assert.deepEqual(external, []);
  await ctx.close();
});

test('privacidad infantil: ningún campo sobre menores; sin trackers en el código', async () => {
  const { ctx, page } = await open('?lang=es');
  const names = await page.$$eval('input, select, textarea', (els) => els.map((e) => `${e.name} ${e.id} ${e.type}`.toLowerCase()));
  for (const n of names) assert.doesNotMatch(n, /child|kid|niñ|hijo|age|edad|birth|nacim|name|nombre|phone|tel/, n);
  await ctx.close();
  const src = ['index.html', 'app.js', 'styles.css', 'catalog.js'].map((f) => fs.readFileSync(path.join(ROOT, 'apps/landing', f), 'utf8')).join('\n');
  assert.doesNotMatch(src, /gtag|googletagmanager|google-analytics|fbq|connect\.facebook|tiktok|hotjar|segment\.io|mixpanel|XMLHttpRequest|sendBeacon|localStorage\.setItem|document\.cookie\s*=/);
  // Llamadas de red permitidas, ambas al mismo origen: el envío del formulario al endpoint configurado
  // y (D-028, solo en modo TEST) la consulta del estado de la reserva confirmado por el procesador.
  const fetches = src.match(/fetch\([^,]*/g) || [];
  assert.deepEqual(fetches, ['fetch(CFG.leadEndpoint', 'fetch("/api/reservation/status?session_id=" + encodeURIComponent(sid)']);
  assert.match(src, /if \(TEST && \/\^cs_test_/, 'la consulta de estado solo existe en modo TEST');
  const cfg = fs.readFileSync(path.join(ROOT, 'apps/landing/config.js'), 'utf8');
  assert.match(cfg, /mode: "demo", leadEndpoint: null, reservationUrl: null/, 'el repo debe quedar en modo demo');
  assert.doesNotMatch(src, /https?:\/\//, 'sin URLs externas');
});

test('accesibilidad básica: un h1, jerarquía, alt, etiquetas, foco y objetivos táctiles', async () => {
  const { ctx, page } = await open('?lang=es', 'mobile');
  assert.equal(await page.$$eval('h1', (e) => e.length), 1);
  const levels = await page.$$eval('h1,h2,h3', (e) => e.map((x) => +x.tagName[1]));
  for (let i = 1; i < levels.length; i++) assert.ok(levels[i] - levels[i - 1] <= 1, `salto de encabezado en ${i}`);
  const noAlt = await page.$$eval('img', (e) => e.filter((i) => !i.hasAttribute('alt')).length);
  assert.equal(noAlt, 0);
  const unlabeled = await page.$$eval('input:not([type=hidden])', (els) => els.filter((e) => !e.closest('label') && !document.querySelector(`label[for="${e.id}"]`)).map((e) => e.id || e.name));
  assert.deepEqual(unlabeled, []);
  const small = await page.$$eval('.btn, .lang button', (e) => e.map((b) => b.getBoundingClientRect()).filter((r) => r.height > 0 && r.height < 40).length);
  assert.equal(small, 0, 'botones de al menos 40px de alto');
  await page.keyboard.press('Tab');
  assert.equal(await page.evaluate(() => document.activeElement.className), 'skip');
  await ctx.close();
});

test('modo demo (repo): sin banner de prueba ni sección de reserva', async () => {
  const { ctx, page } = await open('?lang=es&reserva=ok');
  assert.equal(await page.isVisible('#mode-banner'), false);
  assert.equal(await page.isVisible('#reserva'), false);
  assert.equal(await page.isVisible('#res-ok'), false);
  await ctx.close();
});

test('honestidad: la página declara concepto, sin fecha, sin cobro; el PDF existe', async () => {
  for (const lang of ['es', 'en']) {
    const { ctx, page } = await open(`?lang=${lang}`);
    const body = await page.textContent('body');
    assert.match(body, lang === 'es' ? /no está disponible/ : /not available yet/);
    assert.match(body, lang === 'es' ? /no se cobra nada/i : /nothing is charged/i);
    assert.match(body, lang === 'es' ? /ningún mundo está a la venta/i : /no world is on sale/i);
    assert.doesNotMatch(body, /testimonio|testimonial|★|\d+\s?(k|mil)\+? (familias|families)/i);
    await ctx.close();
  }
  assert.ok(fs.existsSync(path.join(ROOT, 'apps/landing/assets/loteria-de-milo.pdf')));
});
