// Renderiza los anuncios de concepto a MP4 (1080x1920, 30 fps, sin audio).
// Uso: node tools/video/render.js [id …] (sin argumentos: los 13; -es/-en = versiones de un solo idioma; LA14-* = experimento LA de 14 días, D-025)  → content/video/<id>.mp4
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path');
const ROOT = path.resolve(__dirname, '../..');
const FPS = 30;
(async () => {
  const ids = process.argv.slice(2).length ? process.argv.slice(2) : ['A1-plaza-es', 'B1-palabras-en', 'A2-roots-en', 'B2-words-en', 'LA14-A-reel', 'LA14-B-reel', 'LA14-C-reel',
    'LA14-A-reel-es', 'LA14-A-reel-en', 'LA14-B-reel-es', 'LA14-B-reel-en', 'LA14-C-reel-es', 'LA14-C-reel-en'];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('request', r => { if (!r.url().startsWith('file://')) throw new Error('petición externa: ' + r.url()); });
  await p.goto('file://' + path.join(__dirname, 'ad.html'));
  await p.evaluate(() => document.fonts.ready);
  fs.mkdirSync(path.join(ROOT, 'content/video'), { recursive: true });
  for (const id of ids) {
    const dur = await p.evaluate(id => window.setup(id), id);
    await p.waitForTimeout(300);
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'lmvid-'));
    const n = Math.round(dur * FPS);
    for (let i = 0; i < n; i++) {
      await p.evaluate(t => window.render(t), i / FPS);
      await p.screenshot({ path: path.join(tmp, `f${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 90 });
    }
    const out = path.join(ROOT, 'content/video', id + '.mp4');
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(tmp, 'f%04d.jpg'),
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '23', '-movflags', '+faststart', out]);
    fs.rmSync(tmp, { recursive: true, force: true });
    console.log('ok', out, dur + 's');
  }
  await b.close();
})();
