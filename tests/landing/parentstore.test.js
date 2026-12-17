// E2E del prototipo de tienda parental (apps/parent-store-prototype). Sin red; compras simuladas.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '../..');
const URL = 'file://' + path.join(ROOT, 'apps/parent-store-prototype/index.html');
const EVIDENCE = path.join(ROOT, 'docs/evidence/parent-store');
let browser;
before(async () => { browser = await chromium.launch(); fs.mkdirSync(EVIDENCE, { recursive: true }); });
after(async () => { await browser.close(); });

async function open(vp = { width: 1100, height: 900 }) {
  const ctx = await browser.newContext({ viewport: vp });
  const page = await ctx.newPage();
  const external = [], errors = [];
  page.on('request', (r) => { if (!r.url().startsWith('file://')) external.push(r.url()); });
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(URL);
  return { ctx, page, external, errors };
}
async function passGate(page) {
  const q = await page.textContent('#gate-q');
  const [, a, b] = q.match(/(\d+) \+ (\d+)/);
  await page.fill('#gate-in', String(Number(a) + Number(b)));
  await page.click('#gate-form button');
}
const label = (page, id) => page.getAttribute(`[data-product="${id}"]`, 'data-label');

test('puerta parental: respuesta incorrecta no entra; correcta sí', async () => {
  const { ctx, page, external, errors } = await open();
  assert.equal(await page.isVisible('#store'), false);
  await page.fill('#gate-in', '0'); await page.click('#gate-form button');
  assert.equal(await page.isVisible('#gate-err'), true);
  assert.equal(await page.isVisible('#store'), false);
  await passGate(page);
  assert.equal(await page.isVisible('#store'), true);
  assert.deepEqual(external, []); assert.deepEqual(errors, []);
  await ctx.close();
});

test('catálogo real: hoy todo es «Próximamente» y no hay botón de compra', async () => {
  const { ctx, page } = await open();
  await passGate(page);
  const labels = await page.$$eval('[data-product]', (els) => els.map((e) => e.dataset.label));
  assert.ok(labels.length >= 12);
  assert.ok(labels.every((l) => l === 'soon'));
  assert.equal(await page.$$eval('[data-open]', (b) => b.length), 0);
  await ctx.close();
});

test('paquete con un mundo ya adquirido: muestra lo nuevo, exige confirmación y recomienda individuales', async () => {
  const { ctx, page } = await open();
  await passGate(page);
  await page.check('#sim-released');
  await page.check('[data-own="mexican_kitchen"]');
  assert.equal(await label(page, 'world_mexican_kitchen'), 'owned');
  assert.equal(await label(page, 'bundle_first_adventures'), 'partial');
  await page.click('[data-open="bundle_first_adventures"]');
  assert.match(await page.textContent('#d-worlds'), /ya lo tienes/);
  assert.match(await page.textContent('#d-advice'), /por separado.*US\$9\.98/);
  assert.equal(await page.isDisabled('#d-buy'), true, 'sin confirmar el solapamiento no se puede comprar');
  await page.check('#d-overlap-ok');
  assert.equal(await page.isDisabled('#d-buy'), false);
  await page.screenshot({ path: path.join(EVIDENCE, 'detalle-solapamiento.png') });
  await page.click('#d-buy');
  assert.match(await page.textContent('#d-result'), /No se cobró nada/);
  await page.click('#d-cancel');
  assert.equal(await label(page, 'world_little_market'), 'owned');
  await ctx.close();
});

test('paquetes sin contenido nuevo se ocultan; restaurar es idempotente', async () => {
  const { ctx, page } = await open();
  await passGate(page);
  await page.check('#sim-released');
  for (const w of ['first_spanish_words', 'little_market']) await page.check(`[data-own="${w}"]`);
  assert.equal(await page.$('[data-product="bundle_spanish_explorer"]'), null);
  await page.click('#restore');
  assert.match(await page.textContent('#restore-msg'), /al día/);
  await page.screenshot({ path: path.join(EVIDENCE, 'tienda-escritorio.png'), fullPage: true });
  await ctx.close();
});

test('sin datos guardados ni contenido infantil comercial; móvil sin desbordamiento', async () => {
  const { ctx, page } = await open({ width: 390, height: 844 });
  await passGate(page);
  await page.check('#sim-released');
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert.ok(overflow <= 0, `desbordamiento ${overflow}px`);
  assert.equal(await page.evaluate(() => localStorage.length + sessionStorage.length + document.cookie.length), 0);
  const text = (await page.textContent('body')).toLowerCase();
  for (const bad of ['solo hoy', 'oferta termina', 'monedas', 'gemas', 'suscríbete', 'para siempre todos']) assert.ok(!text.includes(bad), bad);
  await page.screenshot({ path: path.join(EVIDENCE, 'tienda-movil.png'), fullPage: true });
  await ctx.close();
});
