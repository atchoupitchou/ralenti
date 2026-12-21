const { chromium } = require('playwright');const fs=require('fs');
const CSS=fs.readFileSync('mock.js','utf8').match(/const CSS=`([\s\S]*?)`;/)[1];
(async()=>{const b=await chromium.launch();
for(const w of [1280,390]){const c=await b.newContext({viewport:{width:w,height:1000},locale:'fr-FR',reducedMotion:'reduce'});const p=await c.newPage();
 // page d'équipe MLB
 await p.goto('https://ralenti.app/equipe/lakers/',{waitUntil:'load'});await p.addStyleTag({content:CSS});
 await p.evaluate(()=>{const W=document.querySelector('div.wrap');W.querySelector('.crumbs li[aria-current]').textContent='Dodgers';
  W.querySelector('h1').innerHTML='<span class="tri big" style="background:#005A9C;color:#fff">LAD</span>Résumés des Dodgers';
  W.querySelector('.tmsub').textContent='Los Angeles Dodgers · bilan 11-3, 1ers de la Ligue nationale';W.querySelector('.syn').innerHTML='<b>14 matchs</b> · <b>14 versions</b> · <a href="#">MLB</a>';
  W.querySelector('.tchips').innerHTML='<button class="on">Saison régulière · 14</button>';
  W.querySelector('.nxs').innerHTML='<div class="nx"><small>Prochain match · MLB · match 2 d’une série de 3</small><b>Dodgers @ Giants</b><span>jeudi 15 avril 2027 à 3 h 45</span></div>';
  const tpl=W.querySelector('.tg a.tr');const mk=(t,a,s,h,win,sub)=>{const r=tpl.cloneNode(true);r.href='#';r.querySelector('.t').textContent=t;const kids=[...r.children];
   // structure : t, c (compétition), h, s, w/…, v
   const hh=r.querySelector('.h'),ss=r.querySelector('.s');const last=[...r.children].filter(e=>!e.matches('.t,.c,.h,.s,.v'))[0];
   hh.textContent=a;hh.className='h';hh.style.cssText=win=='a'?'font-weight:600;color:#fff':'font-weight:400;color:#b9c4be';ss.innerHTML=s+(sub?`<small>${sub}</small>`:'');if(last){last.textContent=h;last.className='';last.style.cssText=win=='h'?'font-weight:600;color:#fff':'font-weight:400;color:#b9c4be';}
   const cn=r.querySelector('.cn');if(cn)cn.textContent='MLB';const v=r.querySelector('.v');if(v)v.textContent='1 v.';return r.outerHTML};
  const ser=(t,res)=>`<div class="serh"><b>${t}</b><em>${res}</em></div>`;
  const N=W.querySelector('.nbat');N.innerHTML=`<section class="mo"><h2>Avril 2027<button type="button" class="tzl">ton heure</button></h2><div class="tg">
   ${ser('Série à San Francisco · 3 matchs','en cours · Dodgers 1-0')}${mk('mer. 14 · 04:10','Dodgers','7 @ 2','Giants','a')}
   ${ser('Série à domicile contre les Padres · 3 matchs','Dodgers 2-1')}${mk('dim. 11 · 22:10','Padres','9 @ 10','Dodgers','h','10 manches')}${mk('dim. 11 · 03:10','Padres','5 @ 2','Dodgers','a')}${mk('sam. 10 · 04:10','Padres','1 @ 4','Dodgers','h')}
   ${ser('Série à Denver · 4 matchs','Dodgers 3-1')}${mk('jeu. 8 · 21:10','Dodgers','6 @ 3','Rockies','a')}${mk('jeu. 8 · 02:40','Dodgers','2 @ 3','Rockies','h')}${mk('mer. 7 · 02:40','Dodgers','8 @ 1','Rockies','a')}${mk('mar. 6 · 02:40','Dodgers','5 @ 4','Rockies','a','11 manches')}
   </div></section>`;
  N.querySelectorAll('.dot').forEach(d=>d.remove());
 });
 await p.waitForTimeout(400);
 let hgt=await p.evaluate(()=>Math.round(document.querySelector('.nbat').getBoundingClientRect().bottom+scrollY+24));
 console.log('equipe',w,'ov',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),hgt,await p.evaluate(()=>document.querySelector('.tg a.tr').outerHTML.slice(0,400)));
 await p.screenshot({path:`img/mlb-equipe-${w}.png`,fullPage:true,clip:{x:0,y:w==390?75:68,width:w,height:hgt-68}});
 // sommaire d'Explorer
 await p.goto('https://ralenti.app/match/',{waitUntil:'load'});await p.addStyleTag({content:CSS});
 await p.evaluate(()=>{const nba=document.getElementById('basket');const g=nba.closest('.cg');const mls=[...g.querySelectorAll('a.r')].find(a=>/MLS/.test(a.innerText));
  const ng=g.cloneNode(false);ng.innerHTML='<h2 class="grp">Amérique du Nord</h2>';
  const mk=(k,col,note,em)=>{const r=nba.cloneNode(true);r.removeAttribute('id');r.href='#';r.querySelector('.bd').textContent=k;r.querySelector('.bd').style.background=col;r.querySelector('.rm b').textContent=k;r.querySelector('.rn').innerHTML=note+(em?` <em>${em}</em>`:'');r.querySelector('.rn').className='rn';return r};
  ng.appendChild(nba);ng.appendChild(mk('NHL','#111','Nuit de samedi à dimanche 20 déc.','cette sem.'));ng.appendChild(mk('NFL','#013369','Semaine 15 · dimanche 20 déc.','cette sem.'));
  const mlb=mk('MLB','#041E42','Reprise le 25 mars');mlb.querySelector('.rn').className='rn d';ng.appendChild(mlb);ng.appendChild(mls);
  g.parentNode.insertBefore(ng,g);ng.scrollIntoView();window.__g=ng;window.__o=g;});
 await p.waitForTimeout(300);
 const bx=await p.evaluate(()=>{const a=window.__g.getBoundingClientRect(),n=window.__o.getBoundingClientRect();return {y:a.top+scrollY-16,h:Math.max(a.height,n.bottom-a.top)+32}});
 await p.screenshot({path:`img/sommaire-${w}.png`,fullPage:true,clip:{x:0,y:bx.y,width:w,height:bx.h}});
 await c.close();}
await b.close();})();
