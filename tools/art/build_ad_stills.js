// Genera imágenes fijas para anuncios y la imagen para compartir (og) desde business/experiments/experiments.json.
// Uso: node tools/art/build_ad_stills.js → content/ads/*.png y apps/landing/assets/og.png. Sin red.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const EXP = JSON.parse(fs.readFileSync(path.join(ROOT, 'business/experiments/experiments.json'), 'utf8')).messages;
const T = { es: { tag: 'CONCEPTO', note: 'App en desarrollo · beta para padres', free: 'GRATIS' },
            en: { tag: 'CONCEPT', note: 'App in development · parent beta', free: 'FREE' } };
const WORDS = [['sol', 'el sol', 'the sun'], ['casa', 'la casa', 'the house'], ['flor', 'la flor', 'the flower'],
               ['mariposa', 'la mariposa', 'the butterfly'], ['taco', 'el taco', 'the taco'], ['tortuga', 'la tortuga', 'the turtle']];
const SQ = { w: 1080, hh: 1080 };
const specs = [];
for (const lang of ['es', 'en']) {
  for (const msg of ['roots', 'spanish', 'nofee']) {
    const m = EXP[msg][lang];
    specs.push({ id: `S-${msg}-${lang}-1080x1080`, layout: msg, h: m.headline, l: m.lead, words: WORDS, ...T[lang], ...SQ });
  }
}
specs.push({ id: 'B2-colores-es-1080x1080', layout: 'houses', h: 'Sus primeras palabras, jugando.', l: 'Colores, números y primeras palabras en español con Milo el ajolote. Sin anuncios.', ...T.es, ...SQ });
// Experimento LA de 14 días (D-025): 3 imágenes 4:5 bilingües, una por ángulo. Precio y mundos salen del catálogo.
const CAT = JSON.parse(fs.readFileSync(path.join(ROOT, 'business/catalog/catalog.json'), 'utf8'));
const PRICE = 'US$' + CAT.price_tiers.single.USD;
const P45 = { w: 1080, hh: 1350 };
const LA14 = [
  { k: 'A', layout: 'la14_roots', es: 'Un pedacito de México<br>para jugar.', en: 'A little piece of Mexico to play with.', en_h: 'A little piece of Mexico<br>to play with.' },
  { k: 'B', layout: 'la14_spanish', es: 'Primeras palabras<br>en español, jugando.', en: 'First Spanish words, through play.', en_h: 'First Spanish words,<br>through play.',
    words: [['nopal', 'el nopal', 'prickly pear'], ['piramide', 'la pirámide', 'the pyramid'], ['pinata', 'la piñata', 'the piñata'],
            ['sol', 'el sol', 'the sun'], ['mariposa', 'la mariposa', 'the butterfly'], ['taco', 'el taco', 'the taco']] },
  { k: 'C', layout: 'la14_nofee', es: 'Sin mensualidades.<br>13 mundos planeados.', en: 'No monthly fees. 13 worlds planned.', en_h: 'No monthly fees.<br>13 worlds planned.',
    worlds: CAT.worlds, price: PRICE },
];
// Bilingüe (LA14-X-static-1080x1350) y de un solo idioma (LA14-X-static-es/en-1080x1350); mismas imágenes y precio del catálogo.
for (const a of LA14) {
  specs.push({ ...a, id: `LA14-${a.k}-static-1080x1350`, ...P45 });
  for (const lang of ['es', 'en']) specs.push({ ...a, lang, id: `LA14-${a.k}-static-${lang}-1080x1350`, ...P45 });
}
const og = { id: 'og', layout: 'og', h: EXP.roots.es.headline, l: 'Concepto en desarrollo · un mundo gratis, sin anuncios · aventuras de pago único', ...T.es, w: 1200, hh: 630 };
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1400 } });
  p.on('request', (r) => { if (!r.url().startsWith('file://')) throw new Error('externa: ' + r.url()); });
  await p.goto('file://' + path.join(__dirname, 'stills.html'));
  await p.evaluate(() => document.fonts.ready);
  const out = path.join(ROOT, 'content/ads'); fs.mkdirSync(out, { recursive: true });
  for (const s of [...specs, og]) {
    await p.evaluate((s) => window.draw(s), s);
    await p.evaluate(() => document.fonts.ready);
    const file = s.id === 'og' ? path.join(ROOT, 'apps/landing/assets/og.png') : path.join(out, s.id + '.png');
    await (await p.$('#c')).screenshot({ path: file });
    console.log('ok', path.relative(ROOT, file));
  }
  await b.close();
})();
