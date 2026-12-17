// Capturas de la landing (modo demo) ES/EN · escritorio/móvil, inicio y página completa.
// Uso: node tools/review/capture_landing.js [carpeta_salida]   (por defecto docs/evidence/prelaunch)
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const OUT = path.resolve(process.argv[2] || path.join(ROOT, 'docs/evidence/prelaunch'));
const LANDING = path.join(ROOT, 'apps/landing');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.pdf': 'application/pdf', '.json': 'application/json' };

const server = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]);
  if (p.endsWith('/')) p += 'index.html';
  const f = path.join(LANDING, p);
  if (!f.startsWith(LANDING) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});

(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}/`;
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const views = { escritorio: { width: 1280, height: 800 }, movil: { width: 390, height: 844 } };
  for (const lang of ['es', 'en']) for (const [name, viewport] of Object.entries(views)) {
    const ctx = await browser.newContext({ viewport, deviceScaleFactor: 1, isMobile: name === 'movil', hasTouch: name === 'movil' });
    const page = await ctx.newPage();
    await page.goto(`${base}?lang=${lang}`, { waitUntil: 'networkidle' });
    for (const img of await page.$$('img[loading="lazy"]')) await img.evaluate((e) => { e.loading = 'eager'; });
    await page.waitForFunction(() => [...document.images].every((i) => i.complete));
    await page.screenshot({ path: path.join(OUT, `landing-${lang}-${name}-inicio.png`) });
    await page.screenshot({ path: path.join(OUT, `landing-${lang}-${name}-completa.png`), fullPage: true });
    await ctx.close();
  }
  await browser.close();
  server.close();
  console.log(`8 capturas en ${path.relative(ROOT, OUT)}`);
})().catch((e) => { console.error(e); process.exit(1); });
