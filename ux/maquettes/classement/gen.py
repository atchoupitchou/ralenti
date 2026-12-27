# Mock-up generator: inserts a standings block into live competition pages. Numbers are invented.
import re
CSS='''<style>
.cl{margin-top:28px}.cl .rh span{color:var(--muted)}
.cl .src{font-size:13px;color:var(--muted);margin:2px 0 10px}
.cl .one{display:none}.cl .cols{display:grid;grid-template-columns:1fr 1fr;gap:0 24px}
.cl table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
.cl th{font-size:12px;font-weight:600;color:var(--muted);text-align:end;padding:6px 6px;border-bottom:1px solid var(--line)}
.cl th.c{text-align:start}
.cl td{padding:7px 6px;border-bottom:1px solid var(--line);text-align:end;font-size:15px}
.cl td.c{text-align:start;font-weight:600;width:100%}.cl th:nth-child(n+2),.cl td.d{width:44px}.cl td.p{width:40px}.cl td.c a{color:inherit;text-decoration:none}
.cl td.n{width:36px;min-width:36px;box-sizing:border-box;text-align:start;color:var(--muted);position:relative;padding-inline-start:12px}
.cl td.n i{position:absolute;inset-inline-start:0;top:6px;bottom:6px;width:4px;border-radius:2px}
.cl td.p{font-weight:700}.cl td.d,.cl th:not(.c){min-width:34px}.cl .d{color:var(--muted)}
.cl .z1{background:#2f9e44}.cl .z2{background:#74b816}.cl .z3{background:#fab005}.cl .z4{background:#e8590c}.cl .z5{background:#c92a2a}
.cl .lg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.5px;color:var(--muted);margin-top:10px}
.cl .lg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-inline-end:5px;vertical-align:-1px}
.cl .mine td{background:var(--panel)}
.cl table{display:table}.cl tr{display:table-row;padding:0}.cl td,.cl th{display:table-cell}.cl td{border-bottom:1px solid var(--line)}.cl td:first-child{grid-column:auto}
@media(max-width:760px){.cl .cols{grid-template-columns:1fr}.cl .cols{display:none}.cl .one{display:block}.cl .wide{display:none!important}.cl td{padding:6px 5px}}
.cl>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:.6rem;flex-wrap:nowrap}.cl>summary::-webkit-details-marker{display:none}
.cl>summary h2{margin:0!important;line-height:1.1;color:var(--ink)}.cl>summary{padding:.6rem 0 .5rem!important}.cl>summary .tx>*{margin:0!important}.cl>summary .lead{display:none;color:var(--ink);font-weight:600;font-size:.85rem}.cl:not([open])>summary .lead{display:inline}
.cl>summary em{font-style:normal;margin-inline-start:auto;flex:none;width:32px;height:32px;border-radius:50%;border:1px solid var(--chip-line,var(--line));display:grid;place-items:center;color:var(--accent-ink);font-size:1.25rem;line-height:1;transition:transform .15s}
.cl>summary:hover em{background:var(--panel)}
.cl[open]>summary em{transform:rotate(90deg)}[dir=rtl] .cl[open]>summary em{transform:rotate(-90deg)}
.cl>summary .tx{display:flex;flex-wrap:wrap;align-items:baseline;gap:.2rem .6rem}
.cl .dl{unicode-bidi:isolate;direction:ltr;display:inline-block}
.mk{outline:3px dashed #e8590c;outline-offset:6px;border-radius:6px}
</style>'''
def table(rows,head=None,start=1,wide=True):
    head=head or H
    h='<tr><th class="c" colspan="2">'+head['club']+'</th><th>'+head['J']+'</th>'+(''.join(f'<th class="wide">{x}</th>' for x in head['GNP']) if wide else '')+'<th>'+head['diff']+'</th><th>'+head['pts']+'</th></tr>'
    b=''
    for k,(club,z,j,g,n,p,bp,bc,*rest) in enumerate(rows,start):
        pts=3*g+n; d=bp-bc
        b+=f'<tr><td class="n"><i class="{z}"></i>{k}</td><td class="c">{club}</td><td class="d"{" style=\'color:var(--ink);font-weight:700\'" if j==13 and len(rows)<20 and rows[0][2]==14 else ""}>{j}</td>'+(f'<td class="wide d">{g}</td><td class="wide d">{n}</td><td class="wide d">{p}</td>' if wide else '')+f'<td class="d"><span class="dl">{d:+d}</span></td><td class="p">{pts}</td></tr>'
    return f'<table>{h}{b}</table>'
FR=dict(club='Club',J='J',GNP=['G','N','P'],diff='+/−',pts='Pts')
AR=dict(club='النادي',J='لعب',GNP=['فاز','تعادل','خسر'],diff='الفارق',pts='نقاط')
H=FR
def block(title,sub,src,rows,legend,split,mark=True,closed=False,lead='En tête : PSG, 33 pts',aria='Réduire ou afficher le classement'):
    half=split
    cols=f'<div class="one">{table(rows)}</div><div class="cols"><div>{table(rows[:half])}</div><div>{table(rows[half:],start=half+1)}</div></div>'
    lg='<div class="lg">'+''.join(f'<span><i class="{z}"></i>{t}</span>' for z,t in legend)+'</div>'
    return f'<details class="rd cl{" mk" if mark else ""}" id="classement"{"" if closed else " open"}><summary class="rh" aria-label="{aria}"><span class="tx"><h2>{title}</h2><span class="sub">{sub}</span><span class="lead">{lead}</span></span><em aria-hidden="true">›</em></summary><p class="src">{src}</p>{cols}{lg}</details>'
L1=[('PSG','z1',14,10,3,1,31,9),('Marseille','z1',14,9,3,2,28,13),('Lens','z1',14,9,2,3,24,13),('Monaco','z2',14,8,2,4,27,19),('Lille','z3',13,7,4,2,22,15),('Rennes','z4',14,7,3,4,25,20),('Lyon','',14,6,4,4,20,17),('Strasbourg','',14,6,3,5,19,18),('Nice','',14,5,4,5,18,19),('Toulouse','',14,5,4,5,17,17),('Lorient','',14,5,3,6,16,20),('Brest','',14,4,4,6,15,21),('Angers','',14,4,4,6,12,18),('Le Havre','',14,4,3,7,14,22),('Paris FC','',14,3,5,6,15,21),('Auxerre','z5',14,3,4,7,13,22),('Troyes','z5',14,2,5,7,12,23),('Le Mans','z5',14,2,2,10,10,30)]
L1z=[('z1','Ligue des champions'),('z2','LdC, tour préliminaire'),('z3','Ligue Europa'),('z4','Ligue Conférence'),('z5','Barrage (16e), relégation (17e, 18e)')]
s=open('l1-live.html').read()
s=s.replace('<head>','<head><base href="https://ralenti.app/match/">',1).replace('</head>',CSS+'</head>',1)
blk=block('Classement','après la 14e journée','Source : <a href="#" style="color:inherit">Wikipédia</a> (CC BY-SA), mis à jour le 13 déc. · chiffres de la maquette inventés',L1,L1z,9)
assert s.count('<div class="olds">')==1
open('l1.html','w').write(s.replace('<div class="olds">',blk+'<div class="olds">'))
# stale state
L1r=[(r[0],r[1],13,*r[3:]) for r in L1]
blk2=block('Classement','après la 13e journée','La 14e journée n’y est pas encore · Source : <a href="#" style="color:inherit">Wikipédia</a> (CC BY-SA), mis à jour le 7 déc.',L1r,L1z,9)
open('l1-retard.html','w').write(s.replace('<div class="olds">',blk2+'<div class="olds">'))
# UCL league phase, 36 clubs
import random;random.seed(4)
clubs=['Arsenal','Bayern','Real Madrid','PSG','Inter','Barcelona','Liverpool','Man City','Atlético','Leverkusen','Dortmund','Napoli','Juventus','Benfica','Sporting','Porto','Chelsea','Newcastle','Tottenham','Milan','Atalanta','Monaco','Marseille','PSV','Feyenoord','Ajax','Club Brugge','Galatasaray','Olympiacos','Celtic','Slavia Praha','Copenhague','Bodø/Glimt','Union SG','Qarabağ','Kairat']
rows=[];pts=17
for k,c in enumerate(clubs):
    g=max(0,min(6,round((36-k)/6)));n=random.choice([0,1,1,2]) if g<6 else 0;n=min(n,6-g);p=6-g-n
    bp=g*2+n+random.randint(0,3);bc=p*2+random.randint(0,3)
    z='z1' if k<8 else ('z3' if k<24 else 'z5')
    rows.append((c,z,6,g,n,p,bp,bc))
rows.sort(key=lambda r:(-(3*r[3]+r[4]),-(r[6]-r[7])))
rows=[(r[0],'z1' if i<8 else ('z3' if i<24 else 'z5'),*r[2:]) for i,r in enumerate(rows)]
u=open('ucl-live.html').read().replace('<head>','<head><base href="https://ralenti.app/match/">',1).replace('</head>',CSS+'</head>',1)
ub=block('Phase de ligue : classement','après la 6e journée sur 8','Source : <a href="#" style="color:inherit">Wikipédia</a> (CC BY-SA), mis à jour le 11 déc. · chiffres de la maquette inventés',rows,[('z1','1 à 8 : huitièmes de finale'),('z3','9 à 24 : barrages'),('z5','25 à 36 : éliminés')],18)
i=u.find('<div class="olds">'); assert i>0
open('ucl.html','w').write(u[:i]+ub+u[i:])

# collapsed state
open('l1-reduit.html','w').write(s.replace('<div class="olds">',block('Classement','après la 14e journée','Source : <a href="#" style="color:inherit">Wikipédia</a> (CC BY-SA), mis à jour le 13 déc.',L1,L1z,9,closed=True)+'<div class="olds">'))
# Arabic page
H=AR
a=open('l1-ar-live.html').read().replace('<head>','<head><base href="https://ralenti.app/ar/match/">',1).replace('</head>',CSS+'</head>',1)
L1za=[('z1','دوري أبطال أوروبا'),('z2','أبطال أوروبا، الدور التمهيدي'),('z3','الدوري الأوروبي'),('z4','دوري المؤتمر'),('z5','الملحق (16)، الهبوط (17، 18)')]
ab=block('الترتيب','بعد الجولة 14','المصدر: <a href="#" style="color:inherit">ويكيبيديا</a> (CC BY-SA)، آخر تحديث 13 ديسمبر',L1,L1za,9,lead='المتصدر: PSG، 33 نقطة',aria='إخفاء الترتيب أو إظهاره')
open('l1-ar.html','w').write(a.replace('<div class="olds">',ab+'<div class="olds">'))
H=FR
