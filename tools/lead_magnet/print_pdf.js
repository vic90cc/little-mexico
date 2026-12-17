// Imprime el HTML de la lotería a PDF tamaño carta con el Chromium local.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const root = path.resolve(__dirname, '../..');
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.join(root, 'business/lead_magnet/loteria-de-milo.html'));
  await p.waitForTimeout(400);
  await p.pdf({ path: path.join(root, 'business/lead_magnet/loteria-de-milo.pdf'), format: 'Letter', printBackground: true });
  await b.close();
  console.log('pdf ok');
})();
