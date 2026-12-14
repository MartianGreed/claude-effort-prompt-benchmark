// Screenshots each <section> of the comparison page. usage: node sections.js <url> <outDir> [width height]
const { chromium } = require('playwright-core');
(async () => {
  const [url, out, w = 1600, h = 900] = process.argv.slice(2);
  require('fs').mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ channel: 'chrome', headless: true });
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await p.goto(url, { waitUntil: 'load' });
  const ids = await p.$$eval('section', s => s.map(x => x.id));
  for (const id of ids) {
    await p.evaluate(i => { document.documentElement.style.scrollBehavior = 'auto'; document.getElementById(i).scrollIntoView(); }, id);
    await p.waitForTimeout(id === 'result' ? 3500 : 1600);
    await p.screenshot({ path: `${out}/${id}.png` });
  }
  console.log('errors:', errs.length ? errs : 'none');
  await b.close();
})();
