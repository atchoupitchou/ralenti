// The notebook's two picture jobs, done by the headless browser already on the machine (no image library to install):
//   node carnet_shot.js webp IN.png OUT.webp [WIDTH]         a WebP copy, WIDTH wide at most (1920)
//   node carnet_shot.js page URL OUT.png WIDTH HEIGHT WAIT   a page's screenshot after WAIT ms
// Prints one JSON line: {"w":…, "h":…} (the written picture's size). Called by carnet.py.
const { chromium } = require("playwright-core");
const fs = require("fs");

(async () => {
  const [mode, a, b, c, d, e] = process.argv.slice(2);
  const browser = await chromium.launch();
  try {
    if (mode === "webp") {
      const page = await browser.newPage();
      const src = "data:image/png;base64," + fs.readFileSync(a).toString("base64");
      const out = await page.evaluate(async ([src, max]) => {
        const img = new Image();
        img.src = src;
        await img.decode();
        const k = Math.min(1, max / img.naturalWidth), w = Math.round(img.naturalWidth * k), h = Math.round(img.naturalHeight * k);
        const cv = document.createElement("canvas");
        cv.width = w; cv.height = h;
        const cx = cv.getContext("2d");
        cx.imageSmoothingQuality = "high";
        cx.drawImage(img, 0, 0, w, h);
        return { w, h, data: cv.toDataURL("image/webp", 0.82).split(",")[1] };
      }, [src, +(c || 1920)]);
      fs.writeFileSync(b, Buffer.from(out.data, "base64"));
      console.log(JSON.stringify({ w: out.w, h: out.h }));
    } else if (mode === "page") {
      const w = +(c || 1920), h = +(d || 1080);
      const page = await browser.newPage({ viewport: { width: w, height: h } });
      await page.goto(a, { waitUntil: "load", timeout: 45000 });
      await page.waitForTimeout(+(e || 1500));
      await page.screenshot({ path: b });
      console.log(JSON.stringify({ w, h }));
    } else {
      throw new Error("mode: webp or page");
    }
  } finally {
    await browser.close();
  }
})().catch((err) => { console.error(String(err && err.message || err)); process.exit(1); });
