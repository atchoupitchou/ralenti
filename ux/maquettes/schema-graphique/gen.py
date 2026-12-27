#!/usr/bin/env python3
"""Maquette « schéma graphique » de l'admin : bulles + flèches en SVG, depuis schema.json.

python3 gen.py [chemin/schema.json]  → index.html à côté.
Rien d'extérieur n'est chargé. Les cartes viennent mot pour mot de schema.json ;
les bulles et les flèches (NODES, EDGES) sont la proposition d'ux : web les mettra
dans schema.json (de qui, vers qui, quoi, fréquence).
"""
import json, os, sys, html

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/.local/share/ralenti/schema-services/schema.json")
data = json.load(open(SRC))
cards = {s["name"]: dict(s, group=g["title"], ai=g.get("ai", False))
         for g in data["groups"] for s in g["services"]}

# zone, label, sous-titre, cartes, position ordinateur (x,y), position téléphone (x,y), rayon
NODES = [
 ("yt",   "src", "YouTube", "API des données", ["YouTube Data API (clé du robot)", "YouTube Data API (clé des études)"], (130,150), (110,110), 49),
 ("cal",  "src", "Calendriers", "football-data, Wikipedia…", ["football-data.org", "Wikipedia (en, fr, tr)", "balldontlie", "Sites des organisateurs"], (130,295), (290,110), 49),
 ("lnb",  "src", "lnb.fr", "1 fois par jour", ["lnb.fr (basket français)"], (130,435), (200,225), 36),
 ("trig", "bot", "Réveil", "feed-trigger", ["Cloudflare Worker « feed-trigger »"], (400,130), (90,380), 38),
 ("gha",  "bot", "Le robot", "GitHub Actions", ["GitHub Actions : le passage « feed »", "GitHub : le dépôt public"], (400,295), (250,410), 65),
 ("pages","pub", "GitHub Pages", "site, /web, /tv, feed.json", ["GitHub Pages"], (650,140), (100,600), 52),
 ("r2",   "pub", "R2 + Workers", "pages de match, APK", ["Cloudflare R2 (stockage)", "Cloudflare Workers : « pages », « share », « geo »", "Suggestions (api.ralenti.app) + Cloudflare Turnstile"], (650,295), (300,600), 52),
 ("idx",  "pub", "IndexNow", "prévient les moteurs", ["IndexNow"], (590,440), (90,750), 36),
 ("thr",  "pub", "Threads", "poste les matchs", ["Threads (Meta)"], (715,440), (200,760), 36),
 ("cf",   "pub", "Cloudflare", "DNS et cache", ["Cloudflare : DNS et cache"], (850,295), (200,910), 45),
 ("eng",  "see", "Google, Bing", "y mènent", ["Google Search Console", "Bing Webmaster Tools", "Google Trends", "Contrôles en ligne"], (850,470), (320,1220), 38),
 ("apps", "see", "Applis Android", "téléphone et télé", ["APK et mises à jour", "Google Play"], (1070,125), (80,1070), 47),
 ("web",  "see", "/web et /tv", "navigateurs, Samsung, LG", ["Polices Big Shoulders, Barlow, Fira Sans"], (1070,245), (200,1090), 47),
 ("site", "see", "Site et pages", "de match", [], (1070,365), (320,1070), 47),
 ("ytp",  "see", "Lecteur YouTube", "la vidéo, en direct", ["YouTube côté spectateur"], (1070,490), (110,1220), 45),
 ("user", "atl", "L’utilisateur", "décide", ["Bot Telegram", "E-mails aux influenceurs"], (100,705), (90,1430), 49),
 ("adm",  "atl", "L’admin", "derrière Cloudflare Access", ["admin.ralenti.app + Cloudflare Access", "Carnet de captures", "Réponses sur la feuille de route", "Cloudflare Web Analytics"], (270,705), (90,1580), 45),
 ("dv",   "atl", "debian-vitry", "le poste des agents", ["debian-vitry", "NetBird et SSH", "Home Assistant", "whisper.cpp : transcription des messages vocaux"], (460,705), (250,1520), 56),
 ("ag",   "atl", "Les agents", "Claude Code · hc", ["Claude Code (Anthropic) : les agents", "Recherche web et lecture de pages (dans Claude Code)", "claude.ai : pages privées (artifacts) et documents", "Claude dans Chrome (extension)", "herdr (« hc »)", "opencode"], (650,705), (250,1690), 52),
 ("om",   "atl", "omarchy", "la machine de calcul", ["omarchy", "Navigateur sans écran et émulateur Samsung"], (850,705), (90,1820), 45),
 ("tv",   "atl", "Télés de test", "Philips, Fire TV", ["Télés de test"], (1040,705), (300,1840), 40),
]
AI_NODES = {"ag"}  # bulle à anneau IA ; whisper est dans debian-vitry, les cartes IA gardent leur marque

# de, vers, quoi, comment (protocole ou moyen), fréquence, catégorie, clé ou accès ?, courbure
# catégories : lit (une source est lue), pub (le robot publie), sert (servi au public),
# rev (réveille ou prévient), atl (l’atelier : fabrique et décide)
EDGES = [
 ("trig","gha","lance le passage","appel de l’API GitHub","toutes les 15 min","rev",False,0),
 ("yt","gha","les nouvelles vidéos","API YouTube Data, HTTPS, clé du robot","à chaque passage","lit",True,0),
 ("cal","gha","les matchs et les scores","API et pages web, HTTPS","à chaque passage","lit",False,0),
 ("lnb","dv","le calendrier lnb","lu dans un Chrome sans écran","chaque jour à 6:10","lit",False,-40),
 ("dv","gha","le code, le calendrier lnb","git push par SSH ; la clé de signature reste ici","plusieurs fois par jour","atl",True,30),
 ("gha","pages","feed.json, le site, version.json","déploiement GitHub Pages","à chaque passage","pub",False,0),
 ("gha","r2","les pages de match qui ont changé","API de R2, avec un jeton","à chaque passage","pub",True,0),
 ("gha","idx","« ces adresses sont nouvelles »","IndexNow, HTTPS","à chaque passage","rev",False,0),
 ("gha","thr","un message par match","API Threads, avec un jeton","à chaque passage","pub",True,0),
 ("pages","cf","le site","HTTPS","à chaque visite","sert",False,0),
 ("r2","cf","les pages de match, les APK","Worker « pages »","à chaque visite","sert",False,0),
 ("cf","apps","feed.json, les mises à jour","HTTPS, cache","à chaque ouverture","sert",False,0),
 ("cf","web","feed.json","HTTPS, cache","à chaque ouverture","sert",False,0),
 ("cf","site","les pages","HTTPS, cache","à chaque visite","sert",False,0),
 ("idx","eng","« ces pages ont changé »","IndexNow","à chaque passage","rev",False,-20),
 ("eng","site","des visiteurs","liens dans les résultats","—","sert",False,0),
 ("thr","site","des visiteurs","liens dans les messages","—","sert",False,50),
 ("ytp","apps","la vidéo et sa vignette","lecteur YouTube intégré, sans passer par nous","à chaque lecture","sert",False,-60),
 ("ytp","web","la vidéo et sa vignette","lecteur YouTube intégré, sans passer par nous","à chaque lecture","sert",False,-30),
 ("dv","adm","la page de l’admin","déposée dans un R2 privé","chaque heure, à la minute 23","atl",True,0),
 ("adm","user","les chiffres, le carnet, ce schéma","navigateur, derrière Cloudflare Access","quand il veut","atl",True,0),
 ("user","ag","décisions, notes du carnet","Telegram, herdr (« hc »)","toutes les 5 min pour les notes","atl",False,70),
 ("ag","dv","écrivent le code, lancent les outils","Claude Code dans un terminal","en continu","atl",False,0),
 ("om","dv","les APK construits, à signer","SSH","à chaque version","atl",False,0),
 ("dv","r2","les APK signés","API de R2 ; signés avec la clé de debian-vitry","à chaque version","pub",True,-30),
 ("ag","tv","essais, son coupé","adb par le réseau","quand personne ne regarde","atl",True,70),
]

TOUR = [
 ("Toutes les 15 minutes, un réveil chez Cloudflare lance le robot sur GitHub.", ["trig"], [("trig","gha")]),
 ("Le robot lit les nouvelles vidéos sur YouTube et les matchs dans les calendriers.", ["yt","cal","gha"], [("yt","gha"),("cal","gha")]),
 ("Il fabrique feed.json et les pages, et les dépose chez GitHub Pages et dans R2.", ["gha","pages","r2"], [("gha","pages"),("gha","r2")]),
 ("Les applis, /web, /tv et le site lisent feed.json, à travers le cache de Cloudflare.", ["cf","apps","web","site"], [("pages","cf"),("r2","cf"),("cf","apps"),("cf","web"),("cf","site")]),
 ("La vidéo elle-même vient directement de YouTube : elle ne passe jamais par nous.", ["ytp","apps","web"], [("ytp","apps"),("ytp","web")]),
 ("IndexNow et Threads amènent des gens : les moteurs de recherche, les abonnés.", ["idx","thr","eng","site"], [("gha","idx"),("gha","thr"),("idx","eng"),("eng","site"),("thr","site")]),
 ("L’atelier : l’utilisateur décide, les agents écrivent le code sur debian-vitry, omarchy construit, et l’admin rend compte chaque heure.", ["user","ag","dv","om","adm"], [("user","ag"),("ag","dv"),("dv","gha"),("om","dv"),("dv","adm"),("adm","user")]),
]

ZONES = [  # id, titre, note, rect ordinateur, rect téléphone
 ("src","1 · Les sources","lues, jamais modifiées",(30,40,200,460),(20,20,360,240)),
 ("bot","2 · Le robot","toutes les 15 min",(300,40,200,460),(20,300,360,170)),
 ("pub","3 · Ce qui est servi","hébergé gratuitement",(530,40,400,460),(20,500,360,450)),
 ("see","4 · Ce que voient les gens","lecture seule",(960,40,220,510),(20,980,360,290)),
 ("atl","L’atelier : qui fabrique tout ça","",(30,610,1150,170),(20,1320,360,560)),
]

def status(names):
    st = []
    for n in names:
        c = cards[n]
        st.append("v" if c.get("v") and not c.get("s") else ("s" if c.get("s") and not c.get("v") else "vs"))
    if not st: return "v"
    if all(x == "v" for x in st): return "v"
    if all(x == "s" for x in st): return "s"
    return "vs"

nodes_js = []
for nid, zone, label, sub, names, d, m, r in NODES:
    for n in names: assert n in cards, n
    nodes_js.append(dict(id=nid, zone=zone, label=label, sub=sub, cards=names, d=d, m=m, r=r,
                         ai=nid in AI_NODES or any(cards[n]["ai"] for n in names),
                         st=status(names)))
used = {n for x in NODES for n in x[4]}
missing = [n for n in cards if n not in used]
assert not missing, missing

payload = dict(nodes=nodes_js,
               edges=[dict(a=a, b=b, what=w, how=h, when=f, cat=k, key=kk, bend=c) for a, b, w, h, f, k, kk, c in EDGES],
               tour=[dict(t=t, n=n, e=[f"{a}>{b}" for a, b in e]) for t, n, e in TOUR],
               zones=[dict(id=i, t=t, n=n, d=d, m=m) for i, t, n, d, m in ZONES],
               cards=cards, made=data["made"], risk=data.get("risk", ""))

tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "page.html")).read()
out = tpl.replace("/*DATA*/", json.dumps(payload, ensure_ascii=False).replace("</", "<\\/"))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html"), "w").write(out)
print("ok", len(NODES), "bulles", len(EDGES), "flèches", len(cards), "cartes")
