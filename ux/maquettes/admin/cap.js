const { chromium } = require('playwright');
const fs = require('fs');
const body = fs.readFileSync(__dirname + '/body.html', 'utf8');
(async () => {
  const b = await chromium.launch();
  for (const th of ['dark','light']) for (const w of [390, 1280]) {
    const c = await b.newContext({ viewport: { width: w, height: 844 }, locale: 'fr-FR', colorScheme: 'dark', isMobile: w === 390, deviceScaleFactor: w === 390 ? 2 : 1, reducedMotion: 'reduce' });
    const p = await c.newPage();
    await p.goto('https://ralenti.app/a-propos/', { waitUntil: 'load' });
    await p.evaluate((html) => {
      const fam = getComputedStyle(document.querySelector('h1')).fontFamily;
      document.body.innerHTML = html;
      
      const st = document.createElement('style');
      st.textContent = '.ad h1,.ad h2{font-family:' + fam + ';text-transform:uppercase;font-weight:700;letter-spacing:.01em}.bigv strong,.kpi .v{font-family:' + fam + '}';
      document.head.appendChild(st);
    }, body);
    if (th === 'light') await p.click('.tg');
    await p.waitForTimeout(500);
    const ov = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    console.log(w, 'overflow', ov, 'height', await p.evaluate(() => document.documentElement.scrollHeight));
    await p.screenshot({ path: __dirname + '/img/' + (th === 'light' ? 'clair-' : '') + 'admin-' + w + '.png', fullPage: true });
    { const y = await p.evaluate(() => document.getElementById('index').getBoundingClientRect().top + scrollY - 10);
      const h = await p.evaluate(() => document.documentElement.scrollHeight);
      await p.screenshot({ path: __dirname + '/img/idx-' + th + '-' + w + '.png', fullPage: true, clip: { x: 0, y, width: w, height: h - y } }); }
    if (w === 390) {
      const h = await p.evaluate(() => document.documentElement.scrollHeight);
      let i = 1;
      for (const sel of ['.top', 'h2:nth-of-type(2)', 'h2:nth-of-type(3)', 'h2:nth-of-type(4)']) {
        const y = await p.evaluate((s) => { const e = document.querySelector('.ad ' + s); return Math.max(0, e.getBoundingClientRect().top + scrollY - 8); }, sel);
        await p.screenshot({ path: __dirname + '/img/' + (th === 'light' ? 'clair-' : '') + 'tel-' + i + '.png', fullPage: true, clip: { x: 0, y: y, width: 390, height: Math.min(844, h - y) } });
        i++;
      }
    }
    await c.close();
  }
  await b.close();
})();
