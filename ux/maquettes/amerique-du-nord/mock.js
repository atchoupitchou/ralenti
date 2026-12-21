const { chromium } = require('playwright');
const CSS=`header.sb{position:static!important}.r .s small,.tr .s small{display:block;font:600 .62rem/1.1 Barlow,sans-serif;color:var(--accent);letter-spacing:.02em;padding-bottom:2px}
.r .t small,.tr .t small{display:block;color:var(--accent);font-size:.68rem}.dayh{grid-column:1/-1;font:600 .78rem Barlow,sans-serif;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);padding:.8rem .25rem .2rem}
.serh{grid-column:1/-1;display:flex;gap:.6rem;align-items:baseline;padding:.7rem .25rem .15rem;font-size:.85rem;color:var(--muted)}.serh b{color:#fff;font-weight:600}.serh em{font-style:normal;color:var(--accent)}
.ph{aspect-ratio:16/9;max-width:736px;border-radius:12px;background:linear-gradient(135deg,#12303a,#0b1a14 60%,#1d2a10);display:flex;align-items:center;justify-content:center;position:relative}.ph i{width:64px;height:64px;border-radius:50%;background:var(--accent);display:block;position:relative}.ph i:after{content:"";position:absolute;left:26px;top:19px;border:13px solid transparent;border-left:20px solid #0A1610;border-right:0}.ph span{position:absolute;left:16px;bottom:12px;font:800 1.5rem "Big Shoulders",sans-serif;color:#fff;text-transform:uppercase}`;
const row=(t,a,s,h,win,v,sub,tsub)=>`<a class="r" href="#"><span class="t">${t}${tsub?`<small>${tsub}</small>`:''}</span><span class="h${win=='a'?' w':''}">${a}</span><span class="s">${s}${sub?`<small>${sub}</small>`:''}</span><span class="${win=='h'?'w':''}">${h}</span><span class="v">${v}</span></a>`;
const L={
 nhl:{name:'NHL',h1:'Résumés de la NHL',syn:'Saison 2026-27 · <b>512 matchs</b> · <b>520 versions</b>, dont 520 visibles en France',ph:'⌕ Filtrer par franchise…',
  tabs:['Saison régulière','Playoffs <small>dès le 17 avril</small>'],cards:[['mar. 15','9 matchs'],['mer. 16','4 matchs'],['jeu. 17','11 matchs'],['ven. 18','8 matchs']],
  secs:[{h:'Nuit de vendredi à samedi 19 déc.',n:'8 matchs · 8 versions',hl:'À ne pas rater : <a href="#">Islanders @ Golden Knights 3-2, aux tirs au but</a>',rows:[
   ['04:00','Islanders','3 @ 2','Golden Knights','a','1 v.','t.a.b.'],['01:00','Canadiens','4 @ 3','Maple Leafs','a','1 v.','prol.'],['01:00','Bruins','2 @ 5','Rangers','h','1 v.'],['03:00','Oilers','6 @ 3','Flames','a','1 v.'],
   ['01:00','Penguins','1 @ 2','Capitals','h','1 v.'],['02:00','Avalanche','3 @ 4','Stars','h','1 v.','prol.'],['04:00','Canucks','2 @ 0','Kraken','a','1 v.'],['01:00','Lightning','4 @ 1','Panthers','a','1 v.']]}],
  olds:[['Nuit de jeudi à vendredi 18 déc.','11 matchs','À ne pas rater : Jets @ Wild 5-4, en prolongation'],['Nuit de mercredi à jeudi 17 déc.','4 matchs','À ne pas rater : Devils @ Hurricanes 1-0']],
  st:{h:'Les 32 franchises',n:'Le classement de la saison régulière, en points : 2 pour une victoire, 1 pour une défaite en prolongation ou aux tirs au but. Chaque nom mène à la saison de la franchise.',cols:[['Conférence Est',[['FLA','#041E42','#C8102E','Florida Panthers','22-8-3 · 47 pts'],['TOR','#00205B','#fff','Toronto Maple Leafs','21-9-3 · 45 pts'],['NYR','#0038A8','#CE1126','New York Rangers','20-10-2 · 42 pts'],['MTL','#AF1E2D','#fff','Canadiens de Montréal','19-11-3 · 41 pts']]],['Conférence Ouest',[['VGK','#B4975A','#333F42','Vegas Golden Knights','23-7-2 · 48 pts'],['DAL','#006847','#fff','Dallas Stars','21-9-2 · 44 pts'],['EDM','#041E42','#FF4C00','Edmonton Oilers','20-11-2 · 42 pts'],['COL','#6F263D','#fff','Colorado Avalanche','19-11-3 · 41 pts']]]]}},
 nfl:{name:'NFL',h1:'Résumés de la NFL',syn:'Saison 2026 · <b>208 matchs</b> · <b>232 versions</b>, dont 232 visibles en France',ph:'⌕ Filtrer par franchise…',
  tabs:['Saison régulière','Playoffs <small>dès le 16 janvier</small>','Super Bowl <small>14 février</small>'],cards:[['Semaine 11','14 matchs'],['Semaine 12','16 matchs'],['Semaine 13','16 matchs'],['Semaine 14','15 matchs']],cardOn:3,
  secs:[{h:'Semaine 14',n:'du jeudi 10 au lundi 14 déc. · 15 matchs · 17 versions',hl:'À ne pas rater : <a href="#">Rams @ Seahawks 27-24, en prolongation</a>',days:[
   ['Jeudi 10 déc.',[['02:15','Rams','27 @ 24','Seahawks','a','2 v.','prol.']]],
   ['Dimanche 13 déc.',[['19:00','Bills','34 @ 14','Patriots','a','1 v.'],['19:00','Packers','17 @ 20','Bears','h','1 v.'],['19:00','Cowboys','24 @ 10','Giants','a','1 v.'],['19:00','Eagles','28 @ 21','Commanders','a','1 v.'],['22:25','49ers','31 @ 17','Chargers','a','1 v.'],['22:25','Chiefs','20 @ 23','Broncos','h','2 v.']]],
   ['Lundi 14 déc.',[['02:15','Lions','30 @ 27','Vikings','a','1 v.']]]]}],
  olds:[['Semaine 13','16 matchs','À ne pas rater : Ravens @ Steelers 16-19'],['Semaine 12','16 matchs','Thanksgiving : trois matchs le jeudi 26 nov.']],
  st:{h:'Les 32 franchises',n:'Le bilan de la saison régulière : victoires-défaites. Tirets : fin des places en playoffs (7 par conférence). Chaque nom mène à la saison de la franchise.',cols:[['AFC',[['BUF','#00338D','#C60C30','Buffalo Bills','11-2'],['KC','#E31837','#FFB81C','Kansas City Chiefs','10-3'],['BAL','#241773','#9E7C0C','Baltimore Ravens','9-4'],['DEN','#FB4F14','#002244','Denver Broncos','9-4']]],['NFC',[['PHI','#004C54','#A5ACAF','Philadelphia Eagles','11-2'],['DET','#0076B6','#B0B7BC','Detroit Lions','10-3'],['SF','#AA0000','#B3995D','San Francisco 49ers','9-4'],['LAR','#003594','#FFA300','Los Angeles Rams','9-4']]]]}},
 mlb:{name:'MLB',h1:'Résumés de la MLB',syn:'Saison 2027 · <b>214 matchs</b> · <b>214 versions</b>, dont 214 visibles en France',ph:'⌕ Filtrer par franchise…',
  tabs:['Saison régulière','Playoffs <small>dès le 5 octobre</small>'],cards:[['sam. 10','15 matchs'],['dim. 11','15 matchs'],['lun. 12','9 matchs'],['mar. 13','15 matchs']],
  secs:[{h:'Nuit de mardi à mercredi 14 avr.',n:'15 matchs · 15 versions',hl:'À ne pas rater : <a href="#">Yankees @ Red Sox 5-4, en 11 manches</a>',rows:[
   ['01:10','Yankees','5 @ 4','Red Sox','a','1 v.','11 manches','m. 2/3'],['04:10','Dodgers','7 @ 2','Giants','a','1 v.',null,'m. 1/3'],['01:45','Cubs','3 @ 6','Cardinals','h','1 v.',null,'m. 2/4'],['02:05','Astros','1 @ 0','Rangers','a','1 v.',null,'m. 1/3'],
   ['00:35','Blue Jays','8 @ 9','Orioles','h','1 v.','10 manches','m. 3/3'],['01:20','Mets','4 @ 2','Braves','a','1 v.',null,'m. 2/3'],['03:40','Padres','2 @ 5','Diamondbacks','h','1 v.',null,'m. 1/3'],['03:38','Mariners','6 @ 3','Angels','a','1 v.',null,'m. 2/3']]}],
  olds:[['Nuit de lundi à mardi 13 avr.','9 matchs','À ne pas rater : Phillies @ Nationals 2-1'],['Nuit de dimanche à lundi 12 avr.','15 matchs','À ne pas rater : Dodgers @ Padres 10-9']],
  st:{h:'Les 30 franchises',n:'Le bilan de la saison régulière : victoires-défaites, par ligue. Chaque nom mène à la saison de la franchise.',cols:[['Ligue américaine',[['NYY','#0C2340','#fff','New York Yankees','10-4'],['HOU','#002D62','#EB6E1F','Houston Astros','9-5'],['BAL','#DF4601','#000','Baltimore Orioles','9-5'],['SEA','#0C2C56','#C4CED4','Seattle Mariners','8-6']]],['Ligue nationale',[['LAD','#005A9C','#fff','Los Angeles Dodgers','11-3'],['NYM','#002D72','#FF5910','New York Mets','9-5'],['CHC','#0E3386','#CC3433','Chicago Cubs','8-6'],['STL','#C41E3A','#0C2340','St. Louis Cardinals','8-6']]]]}}};
const M={
 nhl:{lg:'NHL',a:'Islanders',h:'Golden Knights',score:'3 @ 2 <small style="font-size:.45em;color:var(--accent);vertical-align:.5em">tirs au but</small>',sub:'NHL · nuit du vendredi 18 au samedi 19 décembre, 04:00',
  facts:[['Patinoire','T-Mobile Arena, Las Vegas'],['Par période','<table class="qt"><thead><tr><th></th><th>1</th><th>2</th><th>3</th><th>Prol.</th><th>TAB</th><th></th></tr></thead><tbody><tr><td>Islanders</td><td>1</td><td>0</td><td>1</td><td>0</td><td>2-1</td><td>3</td></tr><tr><td>Golden Knights</td><td>0</td><td>2</td><td>0</td><td>0</td><td></td><td>2</td></tr></tbody></table>'],['Classement','Islanders 17-12-4, 38 pts, 9e à l’Est<br>Golden Knights 23-7-3, 49 pts, 1er à l’Ouest'],['Prochain match','Islanders @ Kings, dim. 20 déc.']],
  ver:'Le résumé long',src:'NHL',title:'Islanders vs. Golden Knights | NHL Highlights | Dec 18, 2026',dur:'10 min',where:'partout sauf Royaume-Uni et Biélorussie'},
 nfl:{lg:'NFL',a:'Rams',h:'Seahawks',score:'27 @ 24 <small style="font-size:.45em;color:var(--accent);vertical-align:.5em">prolongation</small>',sub:'NFL · semaine 14 · Thursday Night Football · nuit du jeudi 10 au vendredi 11 décembre, 02:15',
  facts:[['Stade','Lumen Field, Seattle'],['Par quart-temps','<table class="qt"><thead><tr><th></th><th>1</th><th>2</th><th>3</th><th>4</th><th>Prol.</th><th></th></tr></thead><tbody><tr><td>Rams</td><td>7</td><td>3</td><td>7</td><td>7</td><td>3</td><td>27</td></tr><tr><td>Seahawks</td><td>3</td><td>14</td><td>0</td><td>7</td><td>0</td><td>24</td></tr></tbody></table>'],['Bilan','Rams 9-4, 4e de la NFC<br>Seahawks 8-5, 6e de la NFC'],['Prochain match','Rams @ 49ers, dim. 20 déc. · semaine 15']],
  ver:'Le résumé long',src:'NFL',title:'Los Angeles Rams vs Seattle Seahawks Highlights | 2026 NFL Season Week 14',dur:'14 min',where:'partout'},
 mlb:{lg:'MLB',a:'Yankees',h:'Red Sox',score:'5 @ 4 <small style="font-size:.45em;color:var(--accent);vertical-align:.5em">11 manches</small>',sub:'MLB · match 2 d’une série de 3 · nuit du mardi 13 au mercredi 14 avril, 01:10',
  facts:[['Stade','Fenway Park, Boston'],['Par manche','<table class="qt"><thead><tr><th></th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th><th>6</th><th>7</th><th>8</th><th>9</th><th>10</th><th>11</th><th>P</th><th>CS</th><th>E</th></tr></thead><tbody><tr><td>Yankees</td><td>0</td><td>1</td><td>0</td><td>0</td><td>2</td><td>0</td><td>0</td><td>1</td><td>0</td><td>0</td><td>1</td><td><b>5</b></td><td>9</td><td>0</td></tr><tr><td>Red Sox</td><td>2</td><td>0</td><td>0</td><td>1</td><td>0</td><td>0</td><td>0</td><td>0</td><td>1</td><td>0</td><td>0</td><td><b>4</b></td><td>8</td><td>1</td></tr></tbody></table>'],['La série','Yankees – Red Sox : 1-1<br>Match 3 : jeu. 15 avr., 01:10'],['Bilan','Yankees 10-4, 1ers de la Ligue américaine<br>Red Sox 7-7']],
  ver:'Le résumé long',src:'MLB',title:'Yankees vs. Red Sox Game Highlights (4/13/27)',dur:'10 min',where:'partout'}};
(async()=>{const b=await chromium.launch();
for(const w of [1280,390]){const c=await b.newContext({viewport:{width:w,height:1000},locale:'fr-FR',reducedMotion:'reduce'});const p=await c.newPage();
 for(const k of Object.keys(L)){ if(w==390&&k!='nfl'&&k!='mlb')continue;
  await p.goto('https://ralenti.app/match/nba/',{waitUntil:'load'});await p.addStyleTag({content:CSS});
  await p.evaluate(({c,rowsrc})=>{const row=eval(rowsrc);const W=document.querySelector('div.wrap');
   W.querySelector('.crumbs li[aria-current]').textContent=c.name;W.querySelector('h1').textContent=c.h1;W.querySelector('.syn').innerHTML=c.syn;W.querySelector('.find input').placeholder=c.ph;
   W.querySelector('.tabs').innerHTML=c.tabs.map((t,i)=>`<button type="button" class="${i?'':'on'}" ${i?'disabled':''}>${t}</button>`).join('');
   W.querySelector('nav.cards').innerHTML=c.cards.map((x,i)=>`<a class="fc${i==(c.cardOn??-1)?' on':''}" href="#"><b>${x[0]}</b><span>${x[1]}</span></a>`).join('');
   const N=W.querySelector('div.nba');N.innerHTML=c.secs.map(s=>`<section class="rd"><div class="rh"><h2>${s.h}</h2><span>${s.n}<button type="button" class="tzl">ton heure</button></span></div><p class="hl">${s.hl}</p><div class="g">${s.rows?s.rows.map(r=>row(...r)).join(''):s.days.map(d=>`<div class="dayh">${d[0]}</div>`+d[1].map(r=>row(...r)).join('')).join('')}</div></section>`).join('')+`<div class="olds">${c.olds.map(o=>`<details class="old"><summary><b>${o[0]}</b><span>${o[1]}</span><span class="x">${o[2]}</span><em>›</em></summary></details>`).join('')}</div>`;
   const S=W.querySelector('.sts');S.querySelector('h2').textContent=c.st.h;S.querySelector('.stn').textContent=c.st.n;
   S.querySelector('.st').innerHTML=c.st.cols.map(col=>`<div><h3>${col[0]}</h3><ol>${col[1].map((t,i)=>`<li style="border-bottom:0"><a href="#"><i>${i+1}</i><span class="tri" style="background:${t[1]};color:${t[2]}">${t[0]}</span><span>${t[3]}</span><em>${t[4]}</em></a></li>`).join('')}<li style="border:0;color:var(--muted);padding:.4rem .25rem;font-size:.85rem">…</li></ol></div>`).join('');
   [...W.children].forEach(e=>{if(e.matches('.cupnote,script,.cta'))e.remove()});
  },{c:L[k],rowsrc:'('+row.toString()+')'});
  await p.waitForTimeout(500);
  const hgt=await p.evaluate(()=>{const s=document.querySelector('.sts');return Math.round(s.getBoundingClientRect().bottom+scrollY+30)});
  console.log(k,w,'ov',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),hgt);
  await p.screenshot({path:`img/${k}-ligue-${w}.png`,fullPage:true,clip:{x:0,y:w==390?75:68,width:w,height:Math.min(hgt-68,w==390?2100:1500)}});
 }
 for(const k of Object.keys(M)){ if(w==390&&k!='mlb')continue;
  await p.goto('https://ralenti.app/match/nba/2026-12-19-timberwolves-lakers/',{waitUntil:'load'});await p.addStyleTag({content:CSS});
  await p.evaluate(m=>{const W=document.querySelector('div.wrap');
   W.querySelector('.crumbs ol').innerHTML=`<li><a href="/">Ralenti</a></li><li><a href="/match/">Explorer</a></li><li><a href="#">${m.lg}</a></li><li aria-current="page">${m.a} @ ${m.h}</li>`;
   W.querySelector('h1').innerHTML=`Résumé <a class="tl" href="#">${m.a}</a>&nbsp;@ <a class="tl" href="#">${m.h}</a>`;W.querySelector('.score').innerHTML=m.score;W.querySelector('.sub').innerHTML=m.sub+' <button type="button" class="tzl">ton heure</button>';
   W.querySelector('.here').innerHTML=`<h2>À voir depuis la France</h2><div class="ph"><i></i><span>${m.a} @ ${m.h}</span></div><p style="margin-top:.8rem"><b>${m.ver}</b> · ${m.src} · anglais · ${m.dur}</p>`;
   W.querySelector('.facts dl').innerHTML=m.facts.map(f=>`<dt>${f[0]}</dt><dd>${f[1]}</dd>`).join('');
   const h2=[...W.querySelectorAll('h2')].find(h=>/Toutes les versions/.test(h.textContent));h2.textContent='Toutes les versions (1)';h2.nextElementSibling.textContent=`Le résumé de ${m.a} @ ${m.h} existe en 1 version, publiée par ${m.src} en anglais. Elle dure ${m.dur} et passe ${m.where}.`;
   W.querySelector('table:not(.qt) tbody').innerHTML=`<tr><td><a href="#">${m.ver}</a> · ${m.src} <span class="tag">officiel</span><span class="t">${m.title}</span></td><td>anglais</td><td class="d">${m.dur}</td><td>${m.where}<br><span style="color:var(--accent)">✓ Passe en France</span></td></tr>`;
   let e=W.querySelector('table:not(.qt)').nextElementSibling;while(e){const n=e.nextElementSibling;e.remove();e=n;}
  },M[k]);
  await p.waitForTimeout(400);
  const hgt=await p.evaluate(()=>Math.round(document.querySelector('div.wrap').getBoundingClientRect().bottom+scrollY+24));
  console.log('match',k,w,'ov',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),hgt);
  await p.screenshot({path:`img/${k}-match-${w}.png`,fullPage:true,clip:{x:0,y:w==390?75:68,width:w,height:hgt-68}});
 }
 await c.close();}
await b.close();})();
