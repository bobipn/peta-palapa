// node frames.js page.html outdir fps seconds W H [t1,t2,...]
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [page, out, fps, sec, W, H, only] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +W, height: +H } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + page);
  const ts = only ? only.split(',').map(Number) : [...Array(Math.round(fps * sec)).keys()].map(i => i / fps);
  let i = 0;
  for (const t of ts) {
    await p.evaluate(t => render(t), t);
    await p.screenshot({ path: `${out}/f${String(i++).padStart(4, '0')}.png` });
  }
  console.log('frames', i, errs.length ? errs : 'no errors');
  await b.close();
})();
