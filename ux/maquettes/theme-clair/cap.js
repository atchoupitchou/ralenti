const { chromium } = require('playwright');
const lightify = require('./light.js');
const PAGES = [
  ['accueil', 'https://ralenti.app/', [0, 'section#competitions, #competitions', 'footer']],
  ['explorer', 'https://ralenti.app/match/', [0]],
  ['ligue', 'https://ralenti.app/match/ligue1/', [0]],
  ['match', 'https://ralenti.app/match/ucl/2026-12-08-bayern-slavia-prague/', [0, 'section.facts, .facts']],
  ['vpn', 'https://ralenti.app/vpn/', [0]],
];
(async () => {
  const b = await chromium.launch();
  for (const w of [1280, 390]) {
    const c = await b.newContext({ viewport: { width: w, height: w === 390 ? 844 : 800 }, locale: 'fr-FR', isMobile: w === 390, reducedMotion: 'reduce' });
    await c.route('**/geo.ralenti.app/**', (r) => r.fulfill({ body: '{"country":"FR"}', contentType: 'application/json' }));
    for (const [name, url, stops] of PAGES) {
      const p = await c.newPage();
      await p.goto(url, { waitUntil: 'load' });
      await p.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += 700) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 100)); } scrollTo(0, 0); });
      await p.waitForTimeout(500);
      await p.evaluate(lightify);
      await p.waitForTimeout(300);
      let i = 0;
      for (const s of stops) {
        if (s !== 0) { const ok = await p.evaluate((sel) => { const e = document.querySelector(sel); if (!e) return false; e.scrollIntoView({ block: 'start' }); scrollBy(0, -80); return true; }, s); if (!ok) { console.log('absent', name, s); continue; } await p.waitForTimeout(300); }
        await p.screenshot({ path: __dirname + '/img/' + name + '-' + w + (i ? '-' + i : '') + '.png' });
        i++;
      }
      console.log(name, w, 'ok');
      await p.close();
    }
    await c.close();
  }
  await b.close();
})();
