// Captures all sections of comparison/index.html (including multiple gallery effort views)
// plus representative generated product pages for the repository README.
// usage: node capture_readme_shots.js
const { chromium } = require('playwright-core');
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '../..');
const OUT = path.join(ROOT, 'screenshots');
const PAGES_OUT = path.join(OUT, 'pages');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.svg': 'image/svg+xml',
};

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const cleanUrl = decodeURIComponent((req.url || '/').split('?')[0]);
      let filePath = path.join(ROOT, cleanUrl);
      if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) {
        filePath = path.join(filePath, 'index.html');
      }
      if (!filePath.startsWith(ROOT) || !fs.existsSync(filePath)) {
        res.writeHead(404);
        res.end('Not found');
        return;
      }
      const ext = path.extname(filePath);
      res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
      fs.createReadStream(filePath).pipe(res);
    });
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port }));
  });
}

(async () => {
  fs.mkdirSync(PAGES_OUT, { recursive: true });
  const { server, port } = await startServer();
  const baseUrl = `http://127.0.0.1:${port}`;
  const browser = await chromium.launch({ channel: 'chrome', headless: true });

  try {
    // 1. Capture comparison dashboard sections
    const ctx = await browser.newContext({ viewport: { width: 1600, height: 960 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    const errs = [];
    page.on('pageerror', (e) => errs.push(e.message));
    page.on('console', (m) => {
      if (m.type() === 'error' && !/fonts\.(googleapis|gstatic)|favicon|ERR_/.test(m.text())) errs.push(m.text());
    });

    await page.goto(`${baseUrl}/comparison/index.html`, { waitUntil: 'load' });
    await page.evaluate(() => {
      document.documentElement.style.scrollBehavior = 'auto';
      const nav = document.querySelector('.nav');
      if (nav) nav.style.display = 'none';
    });

    const sectionMap = [
      ['hero', '01-hero.png'],
      ['prompts', '02-prompts.png'],
      ['match', '03-match.png'],
      ['effort', '04-effort.png'],
      ['behaviour', '05-behaviour.png'],
      ['quality', '06-quality.png'],
      ['time', '07-timeline.png'],
      ['verdict', '11-verdict.png'],
      ['method', '12-method.png'],
    ];

    for (const [id, file] of sectionMap) {
      await page.evaluate((i) => document.getElementById(i).scrollIntoView({ block: 'start' }), id);
      await page.waitForTimeout(1800);
      await page.locator(`#${id}`).screenshot({ path: path.join(OUT, file) });
      console.log('captured', file);
    }

    // Gallery captures for low, high, max efforts
    await page.evaluate(() => document.getElementById('result').scrollIntoView({ block: 'start' }));
    await page.waitForTimeout(1000);
    for (const [eff, file] of [
      ['low', '08-gallery-low.png'],
      ['high', '09-gallery-high.png'],
      ['max', '10-gallery-max.png'],
    ]) {
      await page.locator(`#switch button[data-e="${eff}"]`).click();
      // For low and max, session 1 shows clean side-by-side; wait for iframes to load
      await page.waitForTimeout(3500);
      await page.locator('#result').screenshot({ path: path.join(OUT, file) });
      console.log('captured', file);
    }
    await ctx.close();

    // 2. Capture representative individual product pages (desktop hero 1440x900)
    const samples = [
      ['runs/r07/index.html', 'low-old-r07.png'],
      ['runs/r01/index.html', 'low-new-r01.png'],
      ['runs/r11/index.html', 'high-new-r11.png'],
      ['runs/r51/index.html', 'xhigh-new-r51.png'],
      ['runs/r57/index.html', 'max-old-r57.png'],
      ['runs/r58/index.html', 'max-new-r58.png'],
      ['runs/r52/index.html', 'max-crit-r52.png'],
    ];
    for (const [rel, file] of samples) {
      const pctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1, reducedMotion: 'reduce' });
      const p = await pctx.newPage();
      await p.goto(`${baseUrl}/${rel}`, { waitUntil: 'load', timeout: 25000 });
      await p.waitForTimeout(1400);
      await p.screenshot({ path: path.join(PAGES_OUT, file) });
      console.log('captured pages/' + file);
      await pctx.close();
    }

    console.log('dashboard errors:', errs.length ? errs : 'none');
  } finally {
    await browser.close();
    server.close();
  }
})();
