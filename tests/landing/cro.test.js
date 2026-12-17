// CRO de la landing móvil (D-029): propuesta, aviso «en desarrollo» y CTA en la primera pantalla;
// beneficios y actividades antes del detalle; CTA fijo sin urgencia que se oculta en el formulario.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const path = require('path');
const { chromium } = require('playwright');

const URL = 'file://' + path.resolve(__dirname, '../../apps/landing/index.html');
const NOTE = { es: /en desarrollo/i, en: /in development/i };
let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser.close(); });

const yOf = (page, sel) => page.evaluate((s) => document.querySelector(s).getBoundingClientRect().top + scrollY, sel);
const go = (page, sel) => page.evaluate((s) => { document.querySelector(s).scrollIntoView({ behavior: 'instant' }); window.dispatchEvent(new Event('scroll')); }, sel);

for (const lang of ['es', 'en']) {
  test(`CRO móvil ${lang}: primera pantalla, orden de secciones y CTA fijo`, async () => {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
    const page = await ctx.newPage();
    await page.goto(`${URL}?lang=${lang}`);
    const header = await page.evaluate(() => document.querySelector('.top').getBoundingClientRect().bottom);
    assert.ok(header <= 120, `encabezado compacto (${header}px)`);
    for (const sel of ['.badge', 'h1', '.lead', '#cta-hero', '.honest']) {
      const b = await page.evaluate((s) => { const r = document.querySelector(s).getBoundingClientRect(); return [r.top, r.bottom]; }, sel);
      assert.ok(b[0] >= 0 && b[1] <= 844, `${sel} en la primera pantalla (${b})`);
    }
    assert.match(await page.textContent('.badge'), NOTE[lang]);
    // Orden: propuesta → beneficios → actividades → estado honesto → mundos → precios → formulario
    const order = [];
    for (const s of ['.hero', '.benefits', '#demo', '.status', '#mundos', '#precios', '#beta']) order.push(await yOf(page, s));
    assert.deepEqual([...order].sort((a, b) => a - b), order, `orden de secciones ${order}`);
    assert.ok(order[6] < 5000, `formulario a menos de 5000 px (${order[6]})`);
    // El pago único por mundo sigue visible y sin mensualidades
    assert.match(await page.innerText('#precios'), /US\$4\.99/);
    // CTA fijo: oculto arriba, visible a media página con el aviso, oculto en el formulario
    assert.equal(await page.isVisible('#sticky-cta'), false);
    await go(page, '#mundos');
    assert.equal(await page.isVisible('#sticky-cta'), true);
    assert.match(await page.textContent('#sticky-cta'), NOTE[lang]);
    assert.equal(await page.getAttribute('#cta-sticky', 'href'), '#beta');
    assert.doesNotMatch(await page.textContent('#sticky-cta'), /hoy|ahora|últim|today|now|last|hurry|\$/i, 'sin urgencia ni precios');
    await go(page, '#beta');
    assert.equal(await page.isVisible('#sticky-cta'), false);
    await ctx.close();
  });
}

test('CRO escritorio: sin CTA fijo', async () => {
  const ctx = await browser.newContext({ viewport: { width: 1366, height: 900 } });
  const page = await ctx.newPage();
  await page.goto(`${URL}?lang=es`);
  await go(page, '#mundos');
  assert.equal(await page.isVisible('#sticky-cta'), false);
  await ctx.close();
});
