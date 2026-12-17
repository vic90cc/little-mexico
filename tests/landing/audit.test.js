// Auditoría Prelaunch Readiness (D-031): accesibilidad básica, coherencia bilingüe, privacidad y transparencia.
// Comprobaciones automáticas; no sustituyen una auditoría experta ni una prueba con lector de pantalla.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '../..');
const URL = 'file://' + path.join(ROOT, 'apps/landing/index.html');
const APP = fs.readFileSync(path.join(ROOT, 'apps/landing/app.js'), 'utf8');
let browser;
before(async () => { browser = await chromium.launch(); });
after(async () => { await browser.close(); });

test('bilingüe: las claves de texto ES y EN coinciden y ninguna está vacía', () => {
  const block = (from, to) => APP.slice(APP.indexOf(from), APP.indexOf(to, APP.indexOf(from) + 1));
  const keys = (b) => [...b.matchAll(/^\s{6}([a-z0-9_]+):\s*"(.*)",?$/gm)].map((m) => [m[1], m[2]]);
  const es = keys(block('    es: {', '    en: {')), en = keys(block('    en: {', '\n  };'));
  assert.deepEqual(es.map((k) => k[0]).sort(), en.map((k) => k[0]).sort());
  for (const [k, v] of [...es, ...en]) assert.ok(v.trim().length > 0, k);
  assert.ok(es.length > 100, `${es.length} claves`);
});

for (const lang of ['es', 'en']) {
  test(`accesibilidad básica y privacidad (${lang}, móvil)`, async () => {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
    const page = await ctx.newPage();
    const external = [];
    page.on('request', (r) => { if (!r.url().startsWith('file:')) external.push(r.url()); });
    await page.goto(`${URL}?lang=${lang}`);
    const r = await page.evaluate(() => {
      const name = (e) => (e.getAttribute('aria-label') || e.textContent || e.value || '').trim();
      const labelled = (i) => i.labels && i.labels.length > 0 || i.getAttribute('aria-label');
      const lum = (c) => { const m = c.match(/[\d.]+/g).map(Number); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
        return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
      const bg = (e) => { for (; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor; if (c && !/rgba\(.*,\s*0\)$/.test(c) && c !== 'transparent') return c; } return 'rgb(255,255,255)'; };
      const contrast = (e) => { const a = lum(getComputedStyle(e).color), b = lum(bg(e)); return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); };
      const visible = (e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
      return {
        lang: document.documentElement.lang,
        imgsWithoutAlt: [...document.images].filter((i) => !i.hasAttribute('alt')).map((i) => i.src),
        unlabelled: [...document.querySelectorAll('input:not([type=hidden]):not(.hp input)')].filter((i) => !i.closest('.hp') && !labelled(i)).map((i) => i.id || i.name),
        unnamed: [...document.querySelectorAll('a[href], button')].filter(visible).filter((e) => !name(e)).map((e) => e.outerHTML.slice(0, 80)),
        smallTargets: [...document.querySelectorAll('.btn, .lang button, #sticky-cta a')].filter(visible).filter((e) => e.getBoundingClientRect().height < 44).map((e) => e.textContent.trim()),
        lowContrast: [...document.querySelectorAll('h1, h2, h3, p, li, .btn, .badge, .eyebrow, label, .chip, .concept-tag, .tag-free')].filter(visible)
          .filter((e) => e.textContent.trim()).map((e) => [e.tagName + '.' + e.className, +contrast(e).toFixed(2)]).filter(([, c]) => c < 4.5),
        h1: document.querySelectorAll('h1').length,
        skip: !!document.querySelector('a.skip[href="#main"]'),
        cookies: document.cookie, storage: localStorage.length + sessionStorage.length,
        csp: document.querySelector('meta[http-equiv="Content-Security-Policy"]').content,
      };
    });
    assert.equal(r.lang, lang === 'es' ? 'es-MX' : 'en-US');
    assert.deepEqual(r.imgsWithoutAlt, [], 'toda imagen tiene alt (vacío si es decorativa)');
    assert.deepEqual(r.unlabelled, [], 'todo campo tiene etiqueta');
    assert.deepEqual(r.unnamed, [], 'todo enlace o botón tiene nombre');
    assert.deepEqual(r.smallTargets, [], 'botones de al menos 44 px de alto');
    assert.deepEqual(r.lowContrast, [], 'contraste de texto ≥ 4.5:1 (WCAG AA)');
    assert.equal(r.h1, 1);
    assert.ok(r.skip, 'enlace para saltar al contenido');
    // Privacidad infantil: sin cookies, almacenamiento, rastreadores ni conexiones externas
    assert.equal(r.cookies, '');
    assert.equal(r.storage, 0);
    assert.deepEqual(external, []);
    assert.match(r.csp, /connect-src 'none'/);
    assert.doesNotMatch(await page.content(), /googletagmanager|facebook\.net|fbq\(|gtag\(|hotjar|segment\.com|clarity\.ms/i);
    // Formulario: solo datos de adultos; nada sobre niñas o niños
    const fields = await page.$$eval('#beta-form [name]', (els) => [...new Set(els.map((e) => e.name))]);
    for (const f of fields) assert.doesNotMatch(f, /child|kid|nino|nina|hijo|age|edad|birth|school|escuela|name|nombre|phone|tel/i, f);
    // Transparencia: avisos «en desarrollo» y «no se cobra» visibles en el texto
    const text = await page.innerText('body');
    assert.match(text, lang === 'es' ? /en desarrollo/i : /in development/i);
    assert.match(text, lang === 'es' ? /ningún mundo está a la venta/i : /no world is on sale/i);
    await ctx.close();
  });
}
