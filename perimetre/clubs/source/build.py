import json, sys
exec(open('t1.py').read()); exec(open('t2.py').read()); exec(open('t3.py').read())
for k in ('t4.py','t5.py'):
    try: exec(open(k).read())
    except FileNotFoundError: pass
ALL={}
for d in [T,T2,T3]+[globals()[n] for n in ('T4','T5') if n in globals()]:
    for lg,teams in d.items():
        for c,v in teams.items(): ALL[f"{lg}:{c}"]=list(v)
for lg,m in FIX.items():
    for c,s in m.items(): ALL[f"{lg}:{c}"][0]=s
ALL["laliga:FCB"][0]="BAR"
if "europe:CEL" in ALL: ALL["europe:CEL"][0]="CEC"
feed=json.load(open('feed.json')); keys={}
for l in feed['leagues']:
    for c,n in l.get('teams',[]): keys[c if ':' in c else l['key']+':'+c]=n
def lum(h):
    r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    f=lambda c: c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def ratio(a,b):
    x,y=sorted([lum(a),lum(b)],reverse=True); return (x+0.05)/(y+0.05)
def mix(h,t,a):
    x=[int(h[i:i+2],16) for i in (1,3,5)]; y=[int(t[i:i+2],16) for i in (1,3,5)]
    return "#%02X%02X%02X"%tuple(round(p+(q-p)*a) for p,q in zip(x,y))
def readable(bg,c):
    # la même couleur, éclaircie ou foncée juste assez pour 3:1 ; sinon blanc ou noir
    best=None
    for t in ("#FFFFFF","#000000"):
        for i in range(1,21):
            m=mix(c,t,i/20)
            if ratio(bg,m)>=3:
                if best is None or i<best[0]: best=(i,m)
                break
    return best[1] if best and best[0]<=14 else ("#FFFFFF" if ratio(bg,"#FFFFFF")>=ratio(bg,"#000000") else "#000000")
unk=[k for k in ALL if k not in keys]; low=[(k,round(ratio(v[1],v[2]),2)) for k,v in ALL.items() if ratio(v[1],v[2])<3]
out={"_lisez-moi":"Pastilles des équipes (décision de l'utilisateur, 14 déc. 2026 : « oui, sigle d'usage et pastille A »). Clé = celle du flux (ligue:CODE, ou europe:/nations:). sigle : celui qu'utilisent les supporters, à défaut le code de 3 lettres. c1 : fond de la pastille (couleur du maillot domicile). c2 : sigle et liseré. motif : uni, rayures, bande, cerceaux ou moitié, gardé pour plus tard, non affiché. Contraste : c2 est déjà lisible sur c1 (au moins 3:1, règle d'ux) ; quand la 2e couleur du club ne l'était pas, c2 est blanc ou noir et la couleur du club est gardée dans c2_maillot. Une équipe absente garde l'affichage actuel. Tenue par périmètre, relue à la main (Wikipedia, sites des clubs).",
 "teams":{}}
for k,v in sorted(ALL.items()):
    e={"sigle":v[0],"c1":v[1],"c2":v[2],"motif":v[3]}
    if ratio(v[1],v[2])<3:
        e["c2"]=readable(v[1],v[2]); e["c2_maillot"]=v[2]
    out["teams"][k]=e
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
missing=sorted({k.split(':')[0] for k in keys if k not in ALL})
print("équipes",len(ALL),"sur",len(keys),"| inconnues du flux",unk,"| contraste <3",len(low),low[:40]); print("ligues à faire",missing)
