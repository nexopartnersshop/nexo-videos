const { chromium } = require('playwright');
(async () => {
  const [m, v, out, s] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: +s, height: +s } });
  p.on('console', x => { if (x.type() === 'error') console.log('console:', x.text()); });
  await p.goto(`http://127.0.0.1:8765/render3d.html?m=${m}&v=${v}&s=${s}`);
  await p.waitForFunction(() => window.__done || window.__err, null, { timeout: 600000 });
  const err = await p.evaluate(() => window.__err); if (err) { console.log('ERR', err); process.exit(1); }
  const sc = await p.evaluate(() => window.__scale);
  const data = await p.evaluate(() => document.querySelector('canvas').toDataURL('image/png'));
  require('fs').writeFileSync(out, Buffer.from(data.split(',')[1], 'base64'));
  console.log(JSON.stringify({ m, v, ...sc })); await b.close();
})();
