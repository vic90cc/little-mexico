// E2E del modo PRUEBA: landing servida por tools/test_server (local) con registro y reserva simulada.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');
const net = require('net');
const { spawn } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '../..');
const EVIDENCE = path.join(ROOT, 'docs/evidence/landing');
let browser, proc, base, privDir;

function freePort() {
  return new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
}

before(async () => {
  privDir = fs.mkdtempSync(path.join(os.tmpdir(), 'lm-test-'));
  const port = await freePort();
  base = `http://127.0.0.1:${port}`;
  proc = spawn('python3', [path.join(ROOT, 'tools/test_server/server.py'), '--port', String(port)],
    { env: { ...process.env, LM_PRIVATE_DIR: privDir }, stdio: ['ignore', 'pipe', 'pipe'] });
  await new Promise((res, rej) => {
    const t = setTimeout(() => rej(new Error('server timeout')), 8000);
    proc.stdout.on('data', (d) => { if (String(d).includes('MODO PRUEBA')) { clearTimeout(t); res(); } });
  });
  browser = await chromium.launch();
});
after(async () => { await browser.close(); proc.kill(); fs.rmSync(privDir, { recursive: true, force: true }); });

async function open(query, vp = { width: 1280, height: 800 }) {
  const ctx = await browser.newContext({ viewport: vp });
  const page = await ctx.newPage();
  const foreign = [];
  const errors = [];
  page.on('request', (r) => { if (!r.url().startsWith(base)) foreign.push(r.url()); });
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(base + '/' + query);
  return { ctx, page, foreign, errors };
}
const leads = () => { const f = path.join(privDir, 'test_leads.jsonl'); return fs.existsSync(f) ? fs.readFileSync(f, 'utf8').trim().split('\n').map(JSON.parse) : []; };
const events = () => { const f = path.join(privDir, 'test_stripe_events.jsonl'); return fs.existsSync(f) ? fs.readFileSync(f, 'utf8').trim().split('\n').map(JSON.parse) : []; };

async function fill(page, email) {
  await page.fill('#email', email);
  await page.check('#adult');
  await page.check('#privacy');
  await page.click('#submit');
}

test('banner de prueba visible y reserva visible con términos y monto del catálogo', async () => {
  const { ctx, page, errors } = await open('?lang=es&v=a');
  assert.equal(await page.isVisible('#mode-banner'), true);
  assert.equal(await page.isVisible('#reserva'), true);
  assert.match(await page.textContent('#res-btn'), /US\$5.*simulación/);
  assert.match(await page.textContent('#res-t4'), /120 días/);
  assert.deepEqual(errors, []);
  await ctx.close();
});

test('registro real en modo prueba: correo no de prueba rechazado; correo de prueba guardado', async () => {
  const { ctx, page, foreign } = await open('?lang=en&v=b&offer=single&utm_campaign=lm_val_la_b');
  await page.check('input[name=worlds][value=mexican_kitchen]');
  await page.check('input[name=worlds][value=first_spanish_words]');
  await page.check('input[name=pay_pref][value=bundle]');
  await fill(page, 'someone@gmail.com');
  await page.waitForSelector('#send-err:not([hidden])');
  assert.equal(await page.isVisible('#success'), false);
  assert.equal(leads().length, 0);
  await page.fill('#email', 'parent1@example.com');
  await page.click('#submit');
  await page.waitForSelector('#success:not([hidden])');
  assert.match(await page.textContent('#ok-p'), /TEST sign-up saved/);
  assert.equal(await page.isVisible('#send-err'), false);
  const [l] = leads();
  assert.equal(l.email, 'parent1@example.com');
  assert.equal(l.msg, 'spanish');
  assert.equal(l.offer, 'single');
  assert.deepEqual(l.worlds, ['mexican_kitchen', 'first_spanish_words']);
  assert.equal(l.pay_pref, 'bundle');
  assert.equal(l.utm_campaign, 'lm_val_la_b');
  assert.equal(l.lang, 'en');
  assert.equal(l.news, false);
  assert.deepEqual(foreign, [], 'solo peticiones al servidor local');
  assert.deepEqual(await ctx.cookies(), []);
  await ctx.close();
});

async function checkout(page, card, result = 'pay', email = 'otra.familia@example.com') {
  await page.check('#res-accept');
  await Promise.all([page.waitForURL(/checkout\/test/), page.click('#res-btn')]);
  await page.fill('input[name=email]', email);
  await page.check(`input[name=card][value="${card}"]`);
  await Promise.all([page.waitForURL(/reserva=return&session_id=cs_test_/), page.click(result === 'pay' ? 'button.pay' : 'button.cancel')]);
  await page.waitForFunction(() => ['res-ok', 'res-dup', 'res-failed', 'res-cancel', 'res-pending'].some((id) => !document.getElementById(id).hidden));
}
const shown = (page) => page.evaluate(() => ['res-ok', 'res-dup', 'res-failed', 'res-cancel', 'res-pending'].filter((id) => !document.getElementById(id).hidden));

test('reserva: exige aceptar términos; el pago exitoso lo confirma el procesador, no la URL', async () => {
  const { ctx, page, foreign } = await open('?lang=es&v=a&utm_content=LA14-A-reel', { width: 390, height: 844 });
  await page.click('#res-btn');
  assert.equal(await page.isVisible('#res-err'), true);
  assert.match(page.url(), /\/\?lang=es&v=a/);
  await page.check('#res-accept');
  await Promise.all([page.waitForURL(/checkout\/test.*utm_content=LA14-A-reel/), page.click('#res-btn')]);
  assert.match(await page.textContent('.warn'), /SIMULACIÓN DEL PROCESADOR/);
  await page.screenshot({ path: path.join(EVIDENCE, 'test-checkout-mobile.png') });
  await Promise.all([page.waitForURL(/reserva=return/), page.click('button.pay')]);
  await page.waitForSelector('#res-ok', { state: 'visible' });
  assert.match(await page.textContent('#res-ok'), /procesador de pagos confirmó/);
  await page.locator('#reserva').screenshot({ path: path.join(EVIDENCE, 'test-reserva-ok-mobile.png') });
  const ev = events().find((e) => e.type === 'checkout.session.completed');
  assert.equal(ev.livemode, false);
  assert.equal(ev.data.object.metadata.utm_content, 'LA14-A-reel');
  assert.deepEqual(foreign, []);
  await ctx.close();
});

test('reserva: URL falsificada (?reserva=ok o session_id inventado) no confirma nada', async () => {
  for (const q of ['?lang=es&reserva=ok#reserva', '?lang=es&reserva=return&session_id=cs_test_inventado99#reserva']) {
    const { ctx, page } = await open(q);
    await page.waitForTimeout(300);
    assert.equal(await page.isVisible('#res-ok'), false, q);
    if (q.includes('return')) { await page.waitForSelector('#res-pending', { state: 'visible' }); assert.match(await page.textContent('#res-pending'), /no confirma pagos/); }
    await ctx.close();
  }
});

test('reserva: tarjeta rechazada, cancelación y pago duplicado', async () => {
  const { ctx, page } = await open('?lang=en&v=b');
  await checkout(page, '0002');
  assert.deepEqual(await shown(page), ['res-failed']);
  assert.match(await page.textContent('#res-failed'), /declined/);
  await page.goto(page.url().split('?')[0] + '?lang=en&v=b');
  await checkout(page, '4242', 'cancel');
  assert.deepEqual(await shown(page), ['res-cancel']);
  await page.screenshot({ path: path.join(EVIDENCE, 'test-mode-en-desktop.png'), fullPage: true });
  for (const expected of ['res-ok', 'res-dup']) {           // mismo correo de prueba dos veces
    await page.goto(page.url().split('?')[0] + '?lang=en&v=b');
    await checkout(page, '4242');
    assert.deepEqual(await shown(page), [expected]);
  }
  await page.locator('#reserva').screenshot({ path: path.join(EVIDENCE, 'test-reserva-duplicada-en.png') });
  await ctx.close();
});
