const { chromium } = require('playwright');
const lightify = require('./light.js');
const V = {
  l1: { bg: '#FAFCF8', panel: '#F4F7F1', panel2: '#E8ECE4', line: '#E6EAE2', shadow: false, border: '#E6EAE2' },
  l2: { bg: '#FBFDF9', panel: '#F5F8F3', panel2: '#EAEEE7', line: '#E4E8E0', shadow: false, border: '#E4E8E0' },
  l3: { bg: '#FCFEFA', panel: '#F7F9F5', panel2: '#ECF0E9', line: '#E4E8E0', shadow: false, border: '#E4E8E0' },
};
const PAGES = [
  ['accueil', 'https://ralenti.app/', '#competitions'],
  ['match', 'https://ralenti.app/match/ucl/2026-12-08-bayern-slavia-prague/', null],
  ['ligue', 'https://ralenti.app/match/ligue1/', null],
  ['web', 'https://ralenti.app/web/', null],
];
(async () => {
  const b = await chromium.launch();
  for (const k of Object.keys(V)) {
    for (const w of [1280, 390]) {
      const c = await b.newContext({ viewport: { width: w, height: w === 390 ? 780 : 720 }, locale: 'fr-FR', isMobile: w === 390, reducedMotion: 'reduce' });
      for (const [name, url, sel] of PAGES) {
        if (w === 390 && name !== 'ligue') continue;
        if (w === 1280 && name === 'ligue') continue;
        const p = await c.newPage();
        await p.goto(url, { waitUntil: 'load' });
        await p.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += 700) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 80)); } scrollTo(0, 0); });
        await p.waitForTimeout(400);
        await p.evaluate(lightify, V[k]);
        if (sel) await p.evaluate((s) => { const e = document.querySelector(s); if (e) { e.scrollIntoView({ block: 'start' }); scrollBy(0, -80); } }, sel);
        await p.waitForTimeout(300);
        await p.screenshot({ path: __dirname + '/img/x-' + k + '-' + name + '.png' });
        await p.close();
      }
      await c.close();
    }
    console.log(k, 'ok');
  }
  await b.close();
})();
