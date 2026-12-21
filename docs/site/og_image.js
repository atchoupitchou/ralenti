// Share pictures (1200×630, assets/og-<lang>.jpg) for each language of the site: the site's background, logo,
// headline and the language's TV screenshot <lang>/accueil.jpg. Remake them when a headline or the screenshot changes:
//   python3 -c 'import sys,json; sys.path.insert(0,"docs/site"); import build; json.dump({l: build.T[l]["h1"] for l in build.LANGS}, open("/tmp/h1.json","w"), ensure_ascii=False)'
//   NODE_PATH=<playwright>/node_modules node docs/site/og_image.js /tmp/h1.json "$PWD/docs/install/assets" "$PWD/docs/install/assets" NotoSansThai.ttf [lang…]
// Thai needs a Thai font file (Noto Sans Thai, OFL), and breaks before ของคุณ, not inside it.
const { chromium } = require("playwright"); const fs = require("fs");
const [h1Path, assets, out, thai, ...only] = process.argv.slice(2);
const H1 = JSON.parse(fs.readFileSync(h1Path, "utf8"));
if (H1.th) H1.th = '<span style="white-space:nowrap">ไฮไลท์ทุกแมตช์</span><br><span style="white-space:nowrap">ของคุณ <em>รวมไว้ในที่เดียว</em></span>';
const A = "file://" + assets + "/";
const page = (lang, h1) => `<!DOCTYPE html><html lang="${lang}"${lang === "ar" ? ' dir="rtl"' : ""}><head><meta charset="utf-8"><style>
@font-face { font-family: "Big Shoulders"; src: url(${A}noto_kufi_arabic_extrabold.woff2); font-weight: 800; unicode-range: U+0600-06FF, U+FB50-FDFF, U+FE70-FEFF; size-adjust: 78%; }
@font-face { font-family: Barlow; src: url(${A}noto_sans_arabic_semibold.woff2); font-weight: 600; unicode-range: U+0600-06FF, U+FB50-FDFF, U+FE70-FEFF; }
@font-face { font-family: "Big Shoulders"; src: url(${A}big_shoulders_extrabold.ttf); font-weight: 800; }
@font-face { font-family: Barlow; src: url(${A}barlow_semibold.ttf); font-weight: 600; }
@font-face { font-family: "Fira Sans Extra Condensed"; src: url(${A}fira_sans_extra_condensed_extrabold.woff2); font-weight: 800; }
@font-face { font-family: "Fira Sans"; src: url(${A}fira_sans_semibold.woff2); font-weight: 600; }
@font-face { font-family: "Noto Sans JP"; src: url(${A}noto_sans_jp_extrabold.woff2); font-weight: 800; }
@font-face { font-family: "Noto Sans Thai"; src: url(file://${thai}); font-weight: 100 900; }
html, body { margin: 0; width: 1200px; height: 630px; overflow: hidden; }
body { position: relative; color: #fff; font: 600 26px Barlow, sans-serif;
  background: radial-gradient(900px 600px at 88% 10%, rgba(182,240,0,.16), transparent 60%),
              radial-gradient(700px 500px at 0% 100%, rgba(182,240,0,.07), transparent 60%), #0A1610; }
/* The logo's feet on the word's baseline, as tall as its capitals, 0.22 of its size before the R (ux/logo/README.md). */
.brand { position: absolute; left: 64px; top: 56px; display: flex; align-items: baseline; gap: calc(46px * .22); direction: ltr; }
.brand img { height: calc(46px * .8); }
.brand span { font: 800 46px/1 "Big Shoulders", sans-serif; text-transform: uppercase; letter-spacing: .01em; }
h1 { position: absolute; left: 64px; top: 150px; width: 520px; margin: 0; font: 800 76px/.98 "Big Shoulders", sans-serif;
  text-transform: uppercase; letter-spacing: .01em; text-wrap: balance; }
h1 em { font-style: normal; color: #B6F000; }
:lang(el) h1 { font-family: "Fira Sans Extra Condensed", sans-serif; font-size: 66px; }
:lang(el) .url { font-family: "Fira Sans", sans-serif; }
:lang(th) h1 { font-family: "Big Shoulders", "Noto Sans Thai", sans-serif; font-weight: 800; font-size: 60px; line-height: 1.25; }
:lang(ja) h1 { font-family: "Big Shoulders", "Noto Sans JP", sans-serif; line-height: 1.2; word-break: auto-phrase; }
:lang(zh-Hant) h1 { font-family: "Big Shoulders", "PingFang TC", "Microsoft JhengHei", "Noto Sans CJK TC", "Noto Sans TC", sans-serif; line-height: 1.25; letter-spacing: 0; font-size: 64px; word-break: keep-all; }
:lang(vi) h1 { font-size: 68px; line-height: 1.05; }
:lang(ar) h1 { left: auto; right: 64px; line-height: 1.3; letter-spacing: 0; }
:lang(ar) .brand { left: auto; right: 64px; }
:lang(ar) .url { left: auto; right: 64px; }
:lang(ar) .shot { left: -200px; }
.url { position: absolute; left: 64px; bottom: 54px; color: #A7B3AC; font-size: 26px; }
.url b { color: #B6F000; font-weight: 600; }
.shot { position: absolute; left: 640px; top: 112px; width: 760px; border-radius: 16px; border: 1px solid #26362D;
  box-shadow: 0 30px 80px rgba(0,0,0,.55); }
</style></head><body>
<div class="brand"><img src="${A}logo.svg" alt=""><span>Ralenti</span></div>
<h1>${h1}</h1>
<img class="shot" src="${A}${lang.toLowerCase()}/accueil.jpg" alt="">
<div class="url"><b>ralenti.app</b> · Android TV · Samsung · LG · iPhone</div>
</body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  for (const lang of only.length ? only : Object.keys(H1)) {
    const f = out + "/og-page.html"; fs.writeFileSync(f, page(lang, H1[lang]));
    await p.goto("file://" + f, { waitUntil: "load" });
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(150);
    // The headline as large as fits above the address line.
    const over = await p.evaluate(() => { const h = document.querySelector("h1"); let s = parseFloat(getComputedStyle(h).fontSize);
      while ((h.getBoundingClientRect().bottom > 530 || h.scrollWidth > h.clientWidth) && s > 30) { s -= 2; h.style.fontSize = s + "px"; }
      return Math.round(s) + "px"; });
    fs.unlinkSync(f);
    await p.screenshot({ path: `${out}/og-${lang.toLowerCase()}.jpg`, type: "jpeg", quality: 86 });
    console.log(lang, over);
  }
  await b.close();
})();
