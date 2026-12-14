// Objective checks on each generated page: JS errors, overflow, spec coverage,
// invented figures, working mode selector, screenshots.
// usage: node qa.js <out.json> <shotsDir> id=/abs/path/index.html ...
const { chromium } = require('playwright-core');
const fs = require('fs');
const path = require('path');

const FACTS = {
  'prix 229,99 €': /229[,.]99/,
  'réf. 981-001263': /981-001263/,
  'graphène': /graph[èe]ne/i,
  '50 mm': /50\s?mm/,
  'DTS Headphone:X 2.0': /DTS\s*Headphone\s*:?\s*X\s*2\.0/i,
  'G HUB': /G\s?HUB/i,
  '50 h': /50\s?(h\b|heures)/i,
  'LIGHTSPEED': /LIGHTSPEED/i,
  '2,4 GHz': /2[,.]4\s?GHz/i,
  '30 m': /30\s?m\b/,
  'Bluetooth': /Bluetooth/i,
  'Jack 3,5 mm': /3[,.]5\s?mm/,
  'cardioïde': /cardio[ïi]de/i,
  'Blue VO!CE': /Blue\s?VO!CE/i,
  '345 g': /345\s?g\b/,
  'aluminium': /aluminium/i,
  'acier': /acier/i,
  'charnières pivotantes': /charni[èe]res?/i,
  'mousse à mémoire de forme': /m[ée]moire de forme/i,
  'similicuir': /similicuir/i,
  'velours': /velours/i,
  'PS5': /PS5/,
  'PS4': /PS4/,
  'Switch': /Switch/i,
  'mobile': /mobile/i,
};
// Figures the prompts give. Anything else with a unit is flagged for review.
const ALLOWED = ['229,99', '229.99', '50', '2,4', '2.4', '30', '3,5', '3.5', '345', '2.0', '2', '3', '981-001263', '1', '100'];

async function run() {
  const [out, shots, ...items] = process.argv.slice(2);
  fs.mkdirSync(shots, { recursive: true });
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const res = {};
  for (const it of items) {
    const [id, file] = it.split('=');
    const r = { id, errors: [] };
    try {
      const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1, reducedMotion: 'reduce' });
      const page = await ctx.newPage();
      page.on('pageerror', e => r.errors.push('pageerror: ' + e.message.slice(0, 200)));
      page.on('console', m => { if (m.type() === 'error' && !/fonts\.(googleapis|gstatic)|favicon|ERR_/.test(m.text())) r.errors.push('console: ' + m.text().slice(0, 200)); });
      await page.goto('file://' + file, { waitUntil: 'load', timeout: 20000 });
      await page.waitForTimeout(1200);
      // reveal scroll-triggered content like a reader would: slow scroll to the bottom, then back to the top
      await page.evaluate(async () => { const H = () => Math.max(document.documentElement.scrollHeight, document.body.scrollHeight); for (let y = 0; y <= H(); y += 250) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } window.scrollTo(0, H()); await new Promise(r => setTimeout(r, 800)); window.scrollTo(0, 0); });
      await page.waitForTimeout(1500);
      r.hiddenAfterScroll = await page.evaluate(() => [...document.querySelectorAll('section *, main *')].filter(e => e.getBoundingClientRect().height > 40 && getComputedStyle(e).opacity === '0' && !e.closest('[hidden],[aria-hidden="true"]')).length);
      r.overflow1440 = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      const text = await page.evaluate(() => document.body.innerText);
      r.missing = Object.entries(FACTS).filter(([, re]) => !re.test(text)).map(([k]) => k);
      r.facts = Object.keys(FACTS).length - r.missing.length;
      r.factsTotal = Object.keys(FACTS).length;
      // figures with units not given by the prompt
      const figs = new Set();
      const re = /(\d+(?:[,.]\d+)?)\s?(ms|Hz|kHz|GHz|dB|mm|cm|m\b|g\b|kg|h\b|heures|%|mAh|W\b|V\b|ans?|jours?|€)/g;
      let m; while ((m = re.exec(text))) { if (!ALLOWED.includes(m[1])) figs.add(m[0].replace(/\s+/g, ' ')); }
      r.extraFigures = [...figs];
      await page.screenshot({ path: path.join(shots, id + '-desktop.png') });
      await page.screenshot({ path: path.join(shots, id + '-full.png'), fullPage: true });
      r.heightPx = await page.evaluate(() => document.documentElement.scrollHeight);
      // mode selector: click each candidate control and check that the page text changes
      const labels = [/LIGHTSPEED/i, /Bluetooth/i, /(Jack|Filaire|3[,.]5)/i];
      const states = [];
      for (const lb of labels) {
        const loc = page.locator('button, [role="tab"], [role="radio"], label, a[href^="#"]').filter({ hasText: lb });
        const n = await loc.count();
        let clicked = false;
        for (let i = 0; i < n && !clicked; i++) {
          const el = loc.nth(i);
          if (await el.isVisible().catch(() => false)) {
            const inNav = await el.evaluate(e => !!e.closest('nav, header, footer'));
            if (inNav) continue;
            await el.click({ timeout: 2000 }).catch(() => {});
            clicked = true;
          }
        }
        await page.waitForTimeout(400);
        states.push(clicked ? await page.evaluate(() => [...document.querySelectorAll('main, section, body')].map(s => s.innerText).join('|').length + ':' + [...document.querySelectorAll('[aria-selected="true"],[aria-checked="true"],[aria-pressed="true"],.active,.is-active')].map(e => e.textContent.trim().slice(0, 30)).join('/')) : null);
      }
      r.selectorClicks = states.filter(Boolean).length;
      r.selectorWorks = states.filter(Boolean).length === 3 && new Set(states).size === 3;
      await ctx.close();
      const mctx = await browser.newContext({ viewport: { width: 375, height: 812 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
      const mp = await mctx.newPage();
      mp.on('pageerror', e => r.errors.push('mobile pageerror: ' + e.message.slice(0, 200)));
      await mp.goto('file://' + file, { waitUntil: 'load', timeout: 20000 });
      await mp.waitForTimeout(1200);
      r.overflow375 = await mp.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      await mp.screenshot({ path: path.join(shots, id + '-mobile.png') });
      await mctx.close();
    } catch (e) { r.fatal = String(e).slice(0, 300); }
    r.errors = [...new Set(r.errors)];
    res[id] = r;
    console.log(id, JSON.stringify({ facts: r.facts, missing: r.missing, extra: r.extraFigures, o375: r.overflow375, o1440: r.overflow1440, sel: r.selectorWorks, err: r.errors.length, hidden: r.hiddenAfterScroll, fatal: r.fatal }));
  }
  await browser.close();
  fs.writeFileSync(out, JSON.stringify(res, null, 1));
}
run();
