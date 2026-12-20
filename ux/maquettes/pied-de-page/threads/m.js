const { chromium } = require('playwright');const fs=require('fs');
const ic=n=>fs.readFileSync(n+'.svg','utf8').replace(/<title>.*?<\/title>/,'').replace('<svg ','<svg width="20" height="20" fill="currentColor" aria-hidden="true" ');
const I={threads:ic('threads'),x:ic('x'),bluesky:ic('bluesky')};
const V={
 a1:d=>{d.querySelectorAll('.ft-cols>div')[3].insertAdjacentHTML('beforeend','<a href="#">Suivre Ralenti sur Threads</a>')},
 a3:d=>{d.querySelectorAll('.ft-cols>div')[3].insertAdjacentHTML('beforeend','<a href="#">Suivre Ralenti : Threads · X · Bluesky</a>')},
 b1:(d,I)=>{d.querySelector('.ft-top').insertAdjacentHTML('beforeend',`<span class="soc"><a href="#" title="Ralenti sur Threads">${I.threads}</a></span>`)},
 b3:(d,I)=>{d.querySelector('.ft-top').insertAdjacentHTML('beforeend',`<span class="soc"><a href="#">${I.threads}</a><a href="#">${I.x}</a><a href="#">${I.bluesky}</a></span>`)},
};
const CSS=`.soc{display:inline-flex;gap:8px;margin-inline-start:auto;align-items:center}.soc a{display:inline-flex;width:40px;height:40px;align-items:center;justify-content:center;border-radius:50%;background:#16211c;color:#e8efe9;border:1px solid #26342d}.ft-top{display:flex;flex-wrap:wrap;align-items:center;gap:12px}@media(max-width:600px){.soc{margin-inline-start:0;flex-basis:100%}}`;
(async()=>{const b=await chromium.launch();
for(const w of [1280,390])for(const k of Object.keys(V)){const c=await b.newContext({viewport:{width:w,height:900},locale:'fr-FR',reducedMotion:'reduce',isMobile:w==390});const p=await c.newPage();
 await p.goto('https://ralenti.app/',{waitUntil:'load'});await p.addStyleTag({content:CSS});
 await p.evaluate(([f,I])=>{(new Function('d','I','('+f+')(d,I)'))(document,I)},[V[k].toString(),I]);
 const f=p.locator('footer.ft');await f.scrollIntoViewIfNeeded();await p.waitForTimeout(400);await f.screenshot({path:`img/${k}-${w}.png`});
 console.log(k,w,await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth));await c.close();}
await b.close();})();
