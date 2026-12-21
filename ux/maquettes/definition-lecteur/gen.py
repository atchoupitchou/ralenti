import json
FR=dict(lang='fr',src='CANAL+ Sport',
  keys='OK pause · ◀ ▶ reculer, avancer · ▼ définition · Retour quitter',
  keys_pill='OK choisir la définition · ▲ revenir à la vidéo',
  keys_list='▲ ▼ choisir · OK appliquer · Retour fermer',
  head='Définition', foot='Pour cette vidéo seulement')
DE=dict(lang='de',src='Sky Sports Premier League',
  keys='OK Pause · ◀ ▶ spulen · ▼ Auflösung · Zurück beenden',
  keys_pill='OK Auflösung wählen · ▲ zurück zum Video',
  keys_list='▲ ▼ wählen · OK übernehmen · Zurück schließen',
  head='Auflösung', foot='Nur für dieses Video')
OPTS=[('Auto','· 720p'),('1080p',''),('720p',''),('480p',''),('360p','')]
def board(title,L,state):
    pill_style = ("background:#B6F000;color:#0A1610;box-shadow:0 0 0 2px #fff;" if state=='pill'
                  else "background:#B6F000;color:#0A1610;" if state=='list'
                  else "background:rgba(255,255,255,.15);color:#fff;")
    keys = {'rest':L['keys'],'pill':L['keys_pill'],'list':L['keys_list']}[state]
    keys_style = "color:#fff;" if state!='rest' else "color:#A7B3AC;"
    lst=''
    if state=='list':
        rows=''
        for i,(o,sub) in enumerate(OPTS):
            cur = o=='1080p'; foc = o=='720p'
            bg = "background:#B6F000;color:#0A1610;" if foc else "color:#fff;"
            subc = "#0A1610" if foc else "#A7B3AC"
            rows+=(f'<div style="display:flex;align-items:center;gap:8px;height:32px;padding:0 10px;border-radius:6px;{bg}">'
                   f'<span style="width:14px;font-weight:700">{"✓" if cur else ""}</span>'
                   f'<span style="font-weight:600">{o}</span>'
                   f'<span style="color:{subc};font-size:12px">{sub}</span></div>')
        lst=(f'<div style="position:absolute;right:0;bottom:calc(100% + 10px);width:190px;padding:8px 6px;border-radius:10px;'
             f'background:rgba(10,22,16,.96);box-shadow:0 8px 24px rgba(0,0,0,.5);display:flex;flex-direction:column;gap:2px;font-size:14px">'
             f'<div style="padding:2px 10px 6px;font-size:12px;color:#A7B3AC">{L["head"]}</div>{rows}'
             f'<div style="padding:8px 10px 2px;font-size:12px;color:#A7B3AC;border-top:1px solid rgba(255,255,255,.12);margin-top:4px">{L["foot"]}</div></div>')
    pause='<div style="width:30px;height:30px;display:flex;justify-content:space-between;padding:7px 8px;box-sizing:border-box"><div style="width:5px;height:16px;background:#fff"></div><div style="width:5px;height:16px;background:#fff"></div></div>'
    return f'''<!doctype html>
<html lang="{L['lang']}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&amp;family=Big+Shoulders+Display:wght@800&amp;display=swap">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width:960px;height:540px;position:relative;overflow:hidden;font-family:Barlow,sans-serif;background:repeating-linear-gradient(90deg,#24612f 0 80px,#2b6e37 80px 160px)">
<div style="position:absolute;left:480px;top:0;bottom:0;width:2px;background:rgba(255,255,255,.55)"></div>
<div style="position:absolute;left:390px;top:150px;width:180px;height:180px;border:2px solid rgba(255,255,255,.55);border-radius:50%"></div>
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35),rgba(0,0,0,0) 40%)"></div>
<div style="position:absolute;left:24px;right:24px;bottom:8px;height:36px;border:1.5px dashed rgba(255,255,255,.7);border-radius:6px;display:flex;align-items:center;padding:0 12px;box-sizing:border-box;background:rgba(0,0,0,.45)">
<span style="font-size:12px;color:#fff">Rangée de YouTube (logo, « Plus de vidéos ») : jamais couverte, la barre s'arrête au-dessus</span>
</div>
<div style="position:absolute;left:0;right:0;bottom:52px;padding:60px 48px 12px;display:flex;flex-direction:column;gap:10px;background:linear-gradient(180deg,rgba(0,0,0,0) 0%,rgba(0,0,0,.72) 40%,rgba(0,0,0,.9) 88%,rgba(0,0,0,0) 100%)">
<div style="display:flex;align-items:center;gap:12px">
{pause}
<div style="flex:1;font-family:'Big Shoulders Display',sans-serif;font-weight:800;font-size:24px;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">Arsenal – Manchester United</div>
<div style="font-size:15px;color:#A7B3AC">{L['src']}</div>
<div style="position:relative">
<div style="{pill_style}border-radius:6px;padding:3px 8px;font-size:14px;font-weight:600">1080p</div>
{lst}
</div>
</div>
<div style="height:5px;border-radius:4px;background:rgba(255,255,255,.25);overflow:hidden"><div style="width:36%;height:5px;background:#B6F000"></div></div>
<div style="display:flex">
<div style="flex:1;font-size:14px;color:#fff">3:12 / 8:56</div>
<div style="font-size:14px;{keys_style}">{keys}</div>
</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":960,"height":540}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
B=[('Main.dc.html','1 · Lecture : la pastille au repos',FR,'rest'),
   ('Pastille.dc.html','2 · ▼ : la pastille prend le focus',FR,'pill'),
   ('Liste.dc.html','3 · OK : la liste, 720p sous le focus',FR,'list'),
   ('Allemand.dc.html','4 · En allemand, liste ouverte',DE,'list')]
pos=[(0,0),(1040,0),(0,660),(1040,660)]
boards={};order=[]
for (f,t,L,s),(x,y) in zip(B,pos):
    open('project/'+f,'w').write(board(t,L,s))
    boards[f]=dict(x=x,y=y,w=960,h=540,title=t);order.append(f)
note=("Réponses à android (t1q)\n\n"
"• Point 5 (pour cette vidéo seulement) : oui. Un soir de mauvaise connexion ne doit pas coller aux vidéos suivantes. "
"La liste le dit en bas : « Pour cette vidéo seulement ».\n\n"
"• Focus sur la pastille : la pastille reste blanche sur accent (anneau blanc), comme les tuiles focalisées des Réglages ; "
"une fois la liste ouverte, c'est la ligne focalisée qui prend l'accent.\n\n"
"• L'aide de la barre suit le focus (écrans 2 et 3) : sur la pastille « OK choisir la définition · ▲ revenir à la vidéo », "
"dans la liste « ▲ ▼ choisir · OK appliquer · Retour fermer ».\n\n"
"• ◀ ▶ sur la pastille : reculer, avancer comme d'habitude (et le focus revient à la vidéo).\n\n"
"• Auto montre ce que YouTube joue (« · 720p »), comme la pastille aujourd'hui.\n\n"
"• À changer aussi : Réglages › Lecture dit « Pendant la lecture : ▲ ▼. » → « Pendant la lecture : ▼ puis OK. », dans toutes les langues.\n\n"
"• Édition Play : pas de pastille, donc ▼ ne fait rien et l'aide n'en parle pas (le filtre actuel sur ▼ suffit).")
idx={"v":3,"createdOnFiles":{"v":1,"at":"2026-12-21T03:30:00Z"},"title":"Ralenti TV · définition dans la barre du lecteur",
 "launch":{"view":"canvas"},"pages":[],"boards":boards,"order":order,
 "notes":{"titre":{"x":0,"y":-260,"text":"Définition dans la barre du lecteur (Android TV)","kind":"title1","maxW":2000},
          "reponses":{"x":2080,"y":0,"w":560,"text":note,"fill":"green"}},"designSystems":[]}
json.dump(idx,open('project/canvas.json','w'),ensure_ascii=False,indent=1)
