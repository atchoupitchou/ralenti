const { chromium } = require('playwright');
const lightify = require('./light.js');
const V = {
  a: { bg: '#FFFFFF', panel: '#F3F6F0', panel2: '#E7ECE3', line: '#DCE3D8', shadow: false },
  b: { bg: '#F5F7F2', panel: '#FAFBF8', panel2: '#EDF1EA', line: '#DCE3D8', shadow: false, border: '#E1E7DD' },
  c: { bg: '#F5F7F2', panel: '#EBEFE7', panel2: '#DFE5DA', line: '#D3DBD0', shadow: false },
  d: { bg: '#ECF0E8', panel: '#F7F9F5', panel2: '#E3E9DF', line: '#D0D9CC', shadow: false },
};
const PAGES = [
  ['accueil', 'https://ralenti.app/', '#competitions'],
  ['match', 'https://ralenti.app/match/ucl/2026-12-08-bayern-slavia-prague/', null],
  ['ligue', 'https://ralenti.app/match/ligue1/', null],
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
        await p.screenshot({ path: __dirname + '/img/v-' + k + '-' + name + '.png' });
        await p.close();
      }
      await c.close();
    }
    console.log(k, 'ok');
  }
  await b.close();
})();
