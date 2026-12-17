// Arte del Little México Art Pack en la landing (D-022): arte final cargado y aclaración «concepto ilustrado» visible.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '../..');
const URL = 'file://' + path.join(ROOT, 'apps/landing/index.html');
const MANIFEST = JSON.parse(fs.readFileSync(path.join(ROOT, 'content/art/asset_manifest.json'), 'utf8'));
const FINAL = Object.fromEntries(MANIFEST.slots.filter((s) => s.status === 'final').map((s) => [s.id, s]));
// Evidencia del último Art Pack integrado (la de la 1.0 queda en docs/evidence/art-pack-v1 como registro)
const EVIDENCE = path.join(ROOT, 'docs/evidence/art-pack-v2');
let browser;
before(async () => { browser = await chromium.launch(); fs.mkdirSync(EVIDENCE, { recursive: true }); });
after(async () => { await browser.close(); });

const TAG = { es: 'Concepto ilustrado', en: 'Illustrated concept' };
const SUB = { es: /no son capturas de un juego funcional/, en: /not screenshots of a working game/ };

for (const lang of ['es', 'en']) {
  for (const [vp, size] of [['movil', { width: 390, height: 844 }], ['escritorio', { width: 1280, height: 800 }]]) {
    test(`art pack ${lang}/${vp}: arte final visible, pantallas marcadas como concepto ilustrado`, async () => {
      const ctx = await browser.newContext({ viewport: size, deviceScaleFactor: vp === 'movil' ? 2 : 1 });
      const page = await ctx.newPage();
      const errors = [];
      page.on('pageerror', (e) => errors.push(e.message));
      await page.goto(`${URL}?lang=${lang}`);
      await page.evaluate(() => Promise.all([...document.images].map((i) => { i.loading = 'eager'; return i.complete ? 0 : new Promise((r) => { i.onload = r; i.onerror = r; }); })));
      // Cada imagen con data-asset final apunta a su archivo final y carga
      const imgs = await page.evaluate(() => [...document.querySelectorAll('img[data-asset]')].map((i) => ({ id: i.dataset.asset, src: i.getAttribute('src'), w: i.naturalWidth })));
      for (const i of imgs) {
        assert.ok(i.w > 0, `${i.id} no cargó`);
        if (FINAL[i.id]) assert.match(i.src, new RegExp(`^assets/art/web/${i.id.replace(/\./g, '\\.')}-\\d+-[0-9a-f]{10}\\.webp$`), i.id); // ART-6: variante ligera
      }
      assert.ok(imgs.some((i) => FINAL[i.id]), 'hay arte final en la landing');
      assert.match(await page.getAttribute('link[rel=icon]', 'href'), /^assets\/art\/web\/brand\.favicon-64-[0-9a-f]{10}\.png$/);
      // Aclaración: subtítulo + etiqueta visible sobre cada una de las 4 pantallas
      assert.match(await page.textContent('#demo .sub'), SUB[lang]);
      const tags = page.locator('#demo figure .concept-tag');
      assert.equal(await tags.count(), 4);
      for (let k = 0; k < 4; k++) {
        assert.equal((await tags.nth(k).textContent()).trim(), TAG[lang]);
        assert.ok(await tags.nth(k).isVisible());
        const [t, im] = [await tags.nth(k).boundingBox(), await page.locator('#demo figure img').nth(k).boundingBox()];
        assert.ok(t.y >= im.y && t.y + t.height <= im.y + im.height && t.x >= im.x, 'la etiqueta está sobre la imagen');
      }
      // Los íconos de mundos con arte final se usan en las tarjetas del catálogo
      const worldSrcs = await page.evaluate(() => [...document.querySelectorAll('img')].map((i) => i.getAttribute('src')));
      assert.ok(worldSrcs.some((s) => /^assets\/art\/web\/world\.mexican_kitchen\.icon-128-[0-9a-f]{10}\.webp$/.test(s || '')));
      // Art Pack 2.0: las ilustraciones de vocabulario de la landing son finales
      const vocab = imgs.filter((i) => i.id.startsWith('vocab.'));
      assert.ok(vocab.length >= 4);
      for (const v of vocab) assert.match(v.src, /^assets\/art\/web\/vocab\.[a-z]+-140-[0-9a-f]{10}\.webp$/, v.id);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      assert.ok(overflow <= 0, `desbordamiento ${overflow}px`);
      assert.deepEqual(errors, []);
      await page.screenshot({ path: path.join(EVIDENCE, `landing-${lang}-${vp}.png`), fullPage: true });
      await page.locator('#demo').screenshot({ path: path.join(EVIDENCE, `pantallas-${lang}-${vp}.png`) });
      await page.locator('header, .hero').first().screenshot({ path: path.join(EVIDENCE, `hero-${lang}-${vp}.png`) }).catch(() => {});
      await ctx.close();
    });
  }
}
