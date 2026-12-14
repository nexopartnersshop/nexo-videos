// Uso: node render.js <carpeta>  -> PDF vectorial A3, PNG de vista previa y control de solapes de texto
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = path.resolve(process.argv[2]); const base = process.argv[3] || 'BarLaBirra_A01';
  const svg = fs.readFileSync(path.join(dir, base + '.svg'), 'utf8').replace(/^<\?xml[^>]*>/, '');
  const F = (n) => 'file://' + path.join(__dirname, 'fonts', n + '.ttf');
  const faces = [['Barlow', 'Barlow-Regular', 400], ['Barlow', 'Barlow-Medium', 500], ['Barlow', 'Barlow-SemiBold', 600],
    ['Barlow', 'Barlow-Bold', 700], ['Barlow', 'Barlow-Bold', 800], ['Barlow Condensed', 'BarlowCondensed-SemiBold', 600],
    ['Barlow Condensed', 'BarlowCondensed-Bold', 700], ['Barlow Condensed', 'BarlowCondensed-ExtraBold', 800]]
    .map(([f, n, w]) => `@font-face{font-family:'${f}';src:url("${F(n)}");font-weight:${w}}`).join('\n');
  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    ${faces}
    @page{size:420mm 297mm;margin:0} html,body{margin:0;padding:0} svg{display:block}</style></head><body>${svg}</body></html>`;
  const tmp = path.join(dir, '.tmp_lamina.html'); fs.writeFileSync(tmp, html);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1588, height: 1123 }, deviceScaleFactor: 2 });
  await p.goto('file://' + tmp); await p.evaluate(() => document.fonts.ready);
  const fam = await p.evaluate(() => document.fonts.check('12px Barlow') && document.fonts.check('700 12px "Barlow Condensed"'));
  // solapes de rotulos
  const over = await p.evaluate(() => {
    const ts = [...document.querySelectorAll('text')].map(t => ({ s: t.textContent, r: t.getBoundingClientRect() }));
    const out = [];
    for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
      const a = ts[i].r, c = ts[j].r;
      const w = Math.min(a.right, c.right) - Math.max(a.left, c.left), h = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
      if (w > 0.5 && h > 0.5) out.push(`${ts[i].s} | ${ts[j].s}`);
    }
    return { n: ts.length, out };
  });
  console.log('Barlow cargada:', fam, '| rotulos:', over.n, '| solapes:', over.out.length);
  over.out.forEach(x => console.log('  SOLAPE', x));
  await p.screenshot({ path: path.join(dir, base + '_vista_previa.png'), fullPage: false });
  await p.pdf({ path: path.join(dir, base + '.pdf'), width: '420mm', height: '297mm', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await b.close(); fs.unlinkSync(tmp);
})();
