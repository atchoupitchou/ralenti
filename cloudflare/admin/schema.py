#!/usr/bin/env python3
"""The admin's « Schéma » page: the map of the services Ralenti uses, for the user and for someone joining the project
(the user, 23 Dec 2026: « fait une page spécifique dans l'admin »).

This file only draws. What the page says lives OUTSIDE the repository, in a JSON file the orchestrator's parts are
gathered into (default ~/.local/share/ralenti/schema-services/schema.json), and the page goes to the admin's private
store (schema.html), never to the public site.

    schema.py                     build and send schema.html to the private store
    schema.py --out DIR           also write DIR/schema.html
    schema.py --no-upload         send nothing (with --out: a local look)
    schema.py --from FILE         another content file

The content file:
    made, by, intro               a date, who gathered it, the one-paragraph overview
    risk                          one known risk, said under the overview (optional)
    lanes   [{title, note, nodes: [{label, sub, ai}]}]      the drawing's columns, left to right
    workshop {title, nodes: [...]}                          the band under the columns
    flows   ["A → B : what, how often", ...]
    groups  [{title, lead, ai, services: [{name, use, flow, cost, who, v, s}]}]
            v = what was verified (green), s = what is only supposed (grey); either may be empty
    gaps    [{t, x, risk}]        disagreements and holes, shown as they are; risk: true spans the row
    keys    {lead, rows: [{name, kind, users, use, where, by, exp, until, never, bubbles, note}]}     the « Les clés » tab
            (the user, 24 Dec 2026: « le schéma devrait aussi inclure les clés API (qui les utilise, pour quoi faire, où
            elles sont stockées, qui les génère, quand est-ce qu'elles expirent) »). NAMES AND PLACES ONLY, never a value,
            a beginning of one or a fingerprint: render() refuses a field that looks like one. until: an ISO day when the
            end is known; never: true when it has none; neither: the end is unknown. kind "identifiant": not a secret.
            bubbles: the drawing's bubbles that use it (their summary lists it).
"""
import json
import pathlib
import re
import sys
from html import escape as e

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bar  # noqa: E402  the one bar of the admin's three pages

CONTENT = pathlib.Path.home() / ".local/share/ralenti/schema-services/schema.json"


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("’", "").replace("é", "e").replace("è", "e")).strip("-")


def node(n: dict) -> str:
    ai = '<i class="ia">IA</i>' if n.get("ai") else ""
    return f'<div class="nd{" hasia" if n.get("ai") else ""}"><b>{e(n["label"])}{ai}</b><span>{e(n.get("sub", ""))}</span></div>'


def state(s: dict) -> str:
    """The card's mark: green when all of it was verified, grey when nothing was, both when it is mixed."""
    v, g = bool(s.get("v")), bool(s.get("s"))
    if v and g:
        return '<span class="st"><i class="v"></i><i class="s"></i>vérifié en partie</span>'
    if v:
        return '<span class="st"><i class="v"></i>vérifié</span>'
    return '<span class="st"><i class="s"></i>supposé</span>'


def service(s: dict) -> str:
    def rows(keys):
        return "".join(f"<dt>{label}</dt><dd>{e(s[key])}</dd>" for key, label in keys if s.get(key) and s[key] != "—")
    marks = (f'<p class="lv"><b>Vérifié</b> {e(s["v"])}</p>' if s.get("v") else "") + \
            (f'<p class="ls"><b>Supposé</b> {e(s["s"])}</p>' if s.get("s") else "")
    rest = rows((("flow", "Qui parle à qui"), ("cost", "Coût et limites"), ("who", "Qui s’en occupe")))
    # On a phone the card shows its name, its mark and what it is for; a touch opens the rest (UX, 23 Dec 2026).
    return (f'<article class="sv"><h4>{e(s["name"])}{state(s)}</h4><dl>{rows((("use", "À quoi il sert"),))}</dl>'
            f'<details class="mo"><summary>Le détail</summary><dl>{rest}</dl>{marks}</details></article>')


def render(c: dict) -> str:
    lanes = '<i class="ar" aria-hidden="true"></i>'.join(
        f'<section class="ln"><h3>{e(l["title"])}<span>{e(l.get("note", ""))}</span></h3>{"".join(node(n) for n in l["nodes"])}</section>'
        for l in c["lanes"])
    w = c["workshop"]
    workshop = f'<section class="ws"><h3>{e(w["title"])}</h3><div class="wsn">{"".join(node(n) for n in w["nodes"])}</div></section>'
    flows = "".join(f"<li>{e(f)}</li>" for f in c["flows"])
    nav = "".join(f'<a href="#{slug(g["title"])}"{" class=\"nia\"" if g.get("ai") else ""}>{e(g["title"])} <b>{len(g["services"])}</b></a>' for g in c["groups"])
    groups = "".join(
        f'<h2 id="{slug(g["title"])}"{" class=\"gia\"" if g.get("ai") else ""}>{e(g["title"])} <span>{len(g["services"])} services</span></h2>'
        + (f'<p class="lead">{e(g["lead"])}</p>' if g.get("lead") else "")
        + f'<div class="svs">{"".join(service(s) for s in g["services"])}</div>' for g in c["groups"])
    gaps = "".join(f'<div class="gp{" rk" if g.get("risk") else ""}"><b>{e(g["t"])}</b><p>{e(g["x"])}</p></div>' for g in c["gaps"])
    risk = f'<p class="risk"><b>Risque connu</b> {e(c["risk"])} <a href="#trous">Voir les trous</a></p>' if c.get("risk") else ""
    total = sum(len(g["services"]) for g in c["groups"])
    try:
        import page  # the admin page's own icons, when this runs beside it
        icons = page.ICONS
    except Exception:
        icons = ""
    has_keys = bool(c.get("keys")) and bool(c.get("drawing"))  # the tabs' script comes with the drawing
    if c.get("drawing"):
        page_ = PAGE.replace("$DRAW_CSS", DRAW_CSS).replace("$DRAW_HTML", DRAW_HTML).replace("$DRAW_JS", DRAW_JS.replace("/*DATA*/", drawing(c)))
    else:  # no drawing in the content file: the cards alone, with no second tab
        page_ = PAGE.replace("$DRAW_CSS", ".tabs{display:none}").replace("$DRAW_HTML", "").replace("$DRAW_JS", "")
    page_ = (page_.replace("$KEYS_TAB", KEYS_TAB if has_keys else "").replace("$KEYS_CSS", KEYS_CSS if has_keys else "")
             .replace("$KEYS_HTML", keys_html(c["keys"]) if has_keys else ""))
    page_ = page_.replace("$BAR_CSS", bar.CSS).replace("$BAR", bar.html("schema", "rouages", "schema")).replace("</body>", "<script>" + bar.BADGES_JS + "</script></body>")
    return (page_.replace("$ICONS", icons).replace("$MADE", e(c["made"])).replace("$BY", e(c["by"])).replace("$INTRO", e(c["intro"])).replace("$RISK", risk)
            .replace("$LANES", lanes).replace("$WORKSHOP", workshop).replace("$FLOWS", flows).replace("$NAV", nav)
            .replace("$GROUPS", groups).replace("$GAPS_N", str(len(c["gaps"]))).replace("$GAPS", gaps).replace("$TOTAL", str(total)))


# ---------- « Les clés »: who uses each key, what for, where it is kept, who made it, when it ends ----------
# The content file gives names and places; this page is the admin's, behind its door. A value has no business here:
# a field holding a long run of letters and digits stops the build, whatever it is.
SECRET_LIKE = re.compile(r"(?=[A-Za-z0-9_\-+/=]*[0-9])(?=[A-Za-z0-9_\-+/=]*[A-Za-z])[A-Za-z0-9_\-+/=]{24,}")
MONTHS_FR = ("janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc.")
SOON = 90  # days before an end that the card says so


def key_end(r: dict, today=None) -> tuple:
    """(bucket, short words, days left or None): "until" a known day, "never", or "unknown"."""
    import datetime as dt
    if r.get("until"):
        d = dt.date.fromisoformat(r["until"])
        left = (d - (today or dt.date.today())).days
        return "until", f"expire le {d.day}{'er' if d.day == 1 else ''} {MONTHS_FR[d.month - 1]} {d.year}", left
    return ("never", "n’expire pas", None) if r.get("never") else ("unknown", "fin inconnue", None)


def keys_html(k: dict) -> str:
    rows = k["rows"]
    for r in rows:
        for field, v in r.items():
            for text in (v if isinstance(v, list) else [v]):
                if isinstance(text, str) and SECRET_LIKE.search(text):
                    raise SystemExit(f"keys: « {r.get('name')} », field {field}: this looks like a value. Names and places only.")

    def card(r):
        bucket, words, left = key_end(r)
        cls = "kx" + (" soon" if left is not None and left <= SOON else "") + ("" if bucket == "until" else " no" if bucket == "never" else " un")
        if left is not None and left <= SOON:
            words += f" · dans {left} jours" if left >= 0 else " · dépassée"
        # Labels without a gender: they fit a key, a token and a certificate alike (UX, 24 Dec 2026).
        def dl(keys):
            return "".join(f"<dt>{label}</dt><dd>{e(r[key])}</dd>" for key, label in keys if r.get(key))
        # On a phone the card shows who uses it and what for; a touch opens the rest, as on the services' cards. An
        # unknown end stays in sight: it is the thing to go and read.
        top = (("users", "Qui s’en sert"), ("use", "Pour quoi faire")) + ((("exp", "Fin"),) if bucket == "unknown" else ())
        rest = (("where", "Rangement"), ("by", "Origine")) + ((("exp", "Fin"),) if bucket != "unknown" else ()) + (("note", "À savoir"),)
        kind = f'<i class="kk">{e(r["kind"])}</i>' if r.get("kind") else ""
        return (f'<article class="sv ky"><h4><span>{e(r["name"])}{kind}</span><span class="{cls}">{words}</span></h4><dl>{dl(top)}</dl>'
                f'<details class="mo"><summary>Le détail</summary><dl>{dl(rest)}</dl></details></article>')

    secret = [r for r in rows if r.get("kind") != "identifiant"]
    until = sorted((r for r in secret if r.get("until")), key=lambda r: r["until"])
    never = [r for r in secret if not r.get("until") and r.get("never")]
    unknown = [r for r in secret if not r.get("until") and not r.get("never")]
    ident = [r for r in rows if r.get("kind") == "identifiant"]
    first = f' · prochaine fin : {e(until[0]["name"])}, {key_end(until[0])[1].replace("expire ", "")}' if until else ""
    out = [f'<div id="cles" hidden><p class="dl">{e(k.get("lead", ""))}</p>',
           f'<p class="by">{len(secret)} clés, jetons et certificats{first} · {len(unknown)} dont la fin est inconnue · aucune valeur n’est écrite ici, seulement des noms et des emplacements</p>']
    groups = [g for g in (("cles-inconnue", "Fin inconnue", "personne n’a su dire quand elles expirent : à lire dans la console de chaque service", unknown),
                          ("cles-datees", "Avec une date de fin", "la plus proche d’abord", until),
                          ("cles-sans-fin", "Sans date de fin", "valables jusqu’à ce qu’on les retire", never),
                          ("cles-identifiants", "Des identifiants, pas des clés", "ils ne donnent aucun droit à qui les lit ; listés pour ne pas les confondre", ident)) if g[3]]
    # One line of links to the groups, with their counts; the identifiers' group opens when its link is taken.
    out.append('<nav class="jump">' + "".join(
        f'<a href="#{i}"' + (' onclick="document.getElementById(\'cles-identifiants\').open=true"' if i == "cles-identifiants" else "")
        + f'>{title} <b>{len(group)}</b></a>' for i, title, _, group in groups) + "</nav>")
    for i, title, note, group in groups:
        cards = f'<div class="svs">{"".join(card(r) for r in group)}</div>'
        if i == "cles-identifiants":  # folded whole: they are here so nobody takes them for keys
            out.append(f'<details class="kg" id="{i}"><summary><h2>{title} <span>{len(group)} · {note}</span></h2></summary>{cards}</details>')
        else:
            out.append(f'<h2 id="{i}">{title} <span>{len(group)} · {note}</span></h2>{cards}')
    return "".join(out) + "</div>"


KEYS_TAB = '<button class="tb" id="tb-cles" type="button" role="tab" aria-selected="false">Les clés</button>'
KEYS_CSS = """
#cles{scroll-margin-top:100vh}
#cles .jump{margin-top:10px}
.kg{scroll-margin-top:60px}.kg>summary{list-style:none;cursor:pointer}.kg>summary::-webkit-details-marker{display:none}
.kg>summary h2{margin-bottom:6px}.kg>summary h2::after{content:"▸";color:var(--mut);font-size:16px}.kg[open]>summary h2::after{content:"▾"}
.ky .mo>dl{margin-top:5px}
.ky h4>span:first-child{overflow-wrap:anywhere}
.kk{font:600 10.5px/1 Barlow,system-ui,sans-serif;font-style:normal;letter-spacing:.05em;text-transform:uppercase;color:var(--mut);border:1px solid var(--line2);border-radius:6px;padding:2px 5px;margin-inline-start:7px;vertical-align:2px;white-space:nowrap}
.kx{font:600 12px/1.2 Barlow,system-ui,sans-serif;color:var(--soft);border:1px solid var(--line2);border-radius:20px;padding:4px 9px;white-space:nowrap}
.kx.no{color:var(--mut)}.kx.un{border-style:dashed;color:var(--warn);border-color:var(--warnline)}
.kx.soon{color:var(--warn);border-color:var(--warnline);background:var(--warnbg)}
#dessin .pk{margin-top:10px;border-top:1px solid var(--line);padding-top:8px;font-size:13px}
#dessin .pk ul{margin:4px 0 8px;padding:0;list-style:none}#dessin .pk li{padding:2px 0;overflow-wrap:anywhere}#dessin .pk li span{color:var(--mut)}
"""


# ---------- « Le dessin »: bubbles and arrows (UX's mock-up of 23 Dec 2026, ux/maquettes/schema-graphique) ----------
# The user, 23 and 24 Dec 2026: « un schéma plus interactif, plus graphique : des flèches, des bulles », then « je veux
# pouvoir glisser les bulles ». SVG written in the page, nothing loaded from outside. Bubbles, arrows, zones and the
# tour come from the content file ("drawing"); a bubble dragged keeps its place in the reader's own browser.

def drawing(c: dict) -> str:
    """The payload of the drawing, as JSON for the page. Every card belongs to one bubble and one only."""
    d = c["drawing"]
    cards = {s["name"]: dict(s, ai=bool(g.get("ai"))) for g in c["groups"] for s in g["services"]}
    used = [name for n in d["nodes"] for name in n["cards"]]
    unknown, twice, missing = [x for x in used if x not in cards], {x for x in used if used.count(x) > 1}, [x for x in cards if x not in used]
    if unknown or twice or missing:
        raise SystemExit(f"drawing: unknown cards {unknown}, in two bubbles {sorted(twice)}, in no bubble {missing}")
    ids = {n["id"] for n in d["nodes"]}
    bad = [e for e in d["edges"] if e["a"] not in ids or e["b"] not in ids]
    if bad:
        raise SystemExit(f"drawing: arrows to unknown bubbles {bad}")

    def st(names):
        marks = {("v" if cards[x].get("v") and not cards[x].get("s") else "s" if cards[x].get("s") and not cards[x].get("v") else "vs") for x in names}
        return "v" if marks <= {"v"} else "s" if marks == {"s"} else "vs"
    rows = (c.get("keys") or {}).get("rows", [])
    lost = sorted({b for r in rows for b in r.get("bubbles", []) if b not in ids})
    if lost:
        raise SystemExit(f"keys: bubbles the drawing does not have {lost}")
    nodes = [dict(n, st=st(n["cards"]), ai=bool(n.get("ai")) or any(cards[x]["ai"] for x in n["cards"]),
                  keys=[{"n": r["name"], "x": key_end(r)[1]} for r in rows if n["id"] in r.get("bubbles", [])]) for n in d["nodes"]]
    payload = dict(nodes=nodes, edges=d["edges"], tour=d["tour"], zones=d["zones"], cards=cards, made=c["made"])
    return json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")


DRAW_CSS = r"""
html{--f-lit:#338ced;--f-pub:#00a888;--f-rev:#d28e05;--f-key:#f2575a;--f-atl:#a9b8b0;--z-src:#16261f;--z-bot:#18231f;--z-pub:#14221c;--z-see:#17241e;--z-atl:#151c22}
html.light{--f-lit:#257de0;--f-pub:#00866c;--f-rev:#b88400;--f-key:#c8323f;--f-atl:#68756e;--z-src:#f3f7ef;--z-bot:#f1f5ee;--z-pub:#eff5ec;--z-see:#f3f6f0;--z-atl:#eef2f6}
.tabs{display:flex;gap:6px;margin:16px 0 0}
.tb{background:var(--card);color:var(--ink);border:1px solid var(--line2);border-radius:20px;padding:8px 16px;font:600 14px Barlow,system-ui,sans-serif;cursor:pointer}
.tb[aria-selected=true]{border-color:var(--acc);color:var(--acc)}
#dessin .dl{max-width:780px;color:var(--soft);margin:14px 0 10px}
#dessin .btn{background:transparent;color:var(--ink);border:1px solid var(--line2);border-radius:999px;padding:6px 13px;font:600 13px Barlow,system-ui,sans-serif;cursor:pointer}
#dessin .btn:disabled{opacity:.4;cursor:default}
#dessin .bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0 10px}
#dessin .chip{border:1px solid var(--line2);background:var(--card);color:var(--ink);border-radius:999px;padding:5px 11px;font:600 13px Barlow,system-ui,sans-serif;cursor:pointer;display:inline-flex;gap:6px;align-items:center}
#dessin .chip[aria-pressed=true]{border-color:var(--acc);color:var(--acc)}
#dessin .chip.ia[aria-pressed=true]{border-color:var(--ia);color:var(--ia)}
#dessin .dot{width:9px;height:9px;border-radius:50%;display:inline-block}
#dessin .tour{display:none;align-items:center;gap:10px;background:var(--card);border:1px solid var(--acc);border-radius:12px;padding:10px 12px;margin:0 0 10px}
#dessin .tour.on{display:flex}
#dessin .tour .n{color:var(--acc);font:700 13px Barlow,system-ui,sans-serif;white-space:nowrap}
#dessin .tour p{margin:0;flex:1}
#dessin svg#g{width:100%;height:auto;display:block;background:var(--bg);border-radius:14px;touch-action:manipulation}
#dessin .zone rect{rx:16px}
#dessin .zt{font:700 14px Barlow,system-ui,sans-serif;fill:var(--ink)}
#dessin .zn{font:12px Barlow,system-ui,sans-serif;fill:var(--mut)}
#dessin .edge{fill:none;stroke-linecap:round;opacity:.8;transition:opacity .2s}
#dessin .c-lit{stroke:var(--f-lit);stroke-width:1.8}
#dessin .c-pub{stroke:var(--f-pub);stroke-width:3.4}
#dessin .c-sert{stroke:var(--f-pub);stroke-width:2.2;stroke-dasharray:11 5}
#dessin .c-rev{stroke:var(--f-rev);stroke-width:2.6;stroke-dasharray:.1 6}
#dessin .c-atl{stroke:var(--f-atl);stroke-width:1.8;stroke-dasharray:5 4}
#dessin .edge.hot{opacity:1}
#dessin .edge.hot.c-lit,#dessin .edge.hot.c-atl{stroke-width:2.8}#dessin .edge.hot.c-pub{stroke-width:4.4}#dessin .edge.hot.c-sert{stroke-width:3.2}#dessin .edge.hot.c-rev{stroke-width:3.6}
#dessin .edge.hot.c-sert,#dessin .edge.hot.c-rev,#dessin .edge.hot.c-atl{animation:run 1s linear infinite}
@keyframes run{to{stroke-dashoffset:-16}}
@media (prefers-reduced-motion:reduce){#dessin .edge.hot{animation:none!important}}
#dessin .lock rect,#dessin .lock path{fill:none;stroke:var(--f-key);stroke-width:1.4}
#dessin .lock circle{fill:var(--card);stroke:var(--f-key);stroke-width:1.4}
#dessin .hit{fill:none;stroke:transparent;stroke-width:14;cursor:help}
#dessin .node{cursor:grab;transition:opacity .2s;outline:none;touch-action:none}
#dessin .node.drag{cursor:grabbing}
#dessin .node circle{touch-action:none}
#dessin .node:focus-visible circle.b{stroke:var(--acc);stroke-width:3}
#dessin .node circle.b{fill:var(--card);stroke:var(--line2);stroke-width:1.5}
#dessin .node.st-s circle.b{stroke:var(--s);stroke-dasharray:3 3}
#dessin .node.ai circle.ring{fill:none;stroke:var(--ia);stroke-width:2}
#dessin .node.hot circle.b{stroke:var(--acc);stroke-width:2.6;stroke-dasharray:none}
#dessin .node.sel circle.b{fill:color-mix(in srgb,var(--acc) 14%,var(--card))}
#dessin .node text{text-anchor:middle;pointer-events:none;user-select:none;-webkit-user-select:none}
#dessin .nl{font:700 13px Barlow,system-ui,sans-serif;fill:var(--ink)}
#dessin .ns{font:11px Barlow,system-ui,sans-serif;fill:var(--mut)}
#dessin .sd{stroke:var(--card);stroke-width:2}
#dessin .dim{opacity:.18}
#dessin .elab{font:600 11.5px Barlow,system-ui,sans-serif;fill:var(--ink);paint-order:stroke;stroke:var(--bg);stroke-width:4px;stroke-linejoin:round;pointer-events:none}
#dessin .stage{position:relative}
#dessin .panel{position:absolute;width:300px;max-height:380px;background:var(--card);border:1px solid var(--line2);border-radius:14px;padding:12px 13px;overflow:auto;box-shadow:0 10px 30px rgba(0,0,0,.35);z-index:4;display:none}
#dessin .panel.open{display:block}
#dessin .panel h3{margin:0 0 2px;font-size:19px}
#dessin .panel .sub{color:var(--mut);font-size:13px;margin-bottom:10px}
#dessin .panel .x{float:right;margin:-4px -4px 0 8px}
#dessin .pmore{margin-top:10px;width:100%}
#dessin #fiche{margin-top:22px;border-top:1px solid var(--line);padding-top:12px;scroll-margin-top:10px}
#dessin #fiche h3{font-size:19px;margin:0 0 4px}
#dessin #fiche .fg{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:0 22px}
#dessin .c{border-top:1px solid var(--line);padding:10px 0 4px}
#dessin .c h4{margin:0 0 6px;font-size:14.5px;display:flex;gap:8px;align-items:baseline;justify-content:space-between}
#dessin .c h4 small{font-weight:600;font-size:11.5px;color:var(--mut);white-space:nowrap}
#dessin .c dl{margin:0;display:grid;grid-template-columns:86px 1fr;gap:3px 10px;font-size:13.5px}
#dessin .c dt{color:var(--mut);font-size:12px;padding-top:1px}
#dessin .c dd{margin:0;overflow-wrap:anywhere}
#dessin .c .vv,#dessin .c .ss{margin:6px 0 0;padding-inline-start:9px;font-size:12.5px;border-inline-start:3px solid var(--v)}
#dessin .c .ss{border-color:var(--s);color:var(--mut)}
#dessin .c .vv b{color:var(--v)}#dessin .c .ss b{color:var(--s)}
#dessin .iat{font:700 10.5px Barlow,system-ui,sans-serif;color:var(--ia);background:var(--iabg);border:1px solid var(--ia);border-radius:5px;padding:0 4px;margin-inline-start:4px}
#dessin .flows{margin:12px 0 0;padding:0;list-style:none;font-size:13px}
#dessin .flows li{padding:6px 0;border-top:1px solid var(--line);display:grid;grid-template-columns:30px 1fr;gap:0 8px}
#dessin .flows li svg{width:30px;height:12px;margin-top:4px}
#dessin .flows li span span{color:var(--mut)}
#dessin .empty{color:var(--mut);font-size:14px}
#dessin .tip{position:fixed;pointer-events:none;background:var(--card);border:1px solid var(--line2);border-radius:8px;padding:6px 9px;font-size:12.5px;max-width:280px;display:none;z-index:5;box-shadow:0 4px 14px rgba(0,0,0,.25)}
#dessin .legend{display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center;margin:0 0 10px}
#dessin .legend .chip{font-weight:500}
#dessin .legend svg{display:inline-block;width:34px;height:12px;vertical-align:middle}
#dessin .dn{color:var(--mut);font-size:12.5px;margin:6px 2px 0}
@media (max-width:760px){
#dessin .panel{position:fixed;left:8px!important;right:8px;bottom:8px;top:auto!important;width:auto;max-height:36vh}
#dessin #fiche .fg{grid-template-columns:1fr}
#dessin .tour{position:sticky;top:0;z-index:3}
}
"""

DRAW_HTML = r"""<div id="dessin" hidden>
<p class="dl">Chaque bulle est un service, chaque flèche suit l’information. Touche une bulle : ses flèches s’allument et un résumé s’ouvre à côté, sans cacher le dessin. Glisse une bulle pour la ranger à ta façon : sa place est gardée dans ce navigateur. Touche une catégorie de flèches pour ne voir qu’elle. Ou suis le trajet d’un résumé, de YouTube jusqu’à l’écran.</p>
<div class="bar">
<button class="chip" id="go" type="button" aria-pressed="false">▶ Le trajet d’un résumé</button>
<button class="chip ia" type="button" data-f="ai" aria-pressed="false"><span class="iat" style="margin:0">IA</span> l’IA</button>
<button class="chip" type="button" data-f="s" aria-pressed="false"><span class="dot" style="background:var(--s)"></span> ce qui reste supposé</button>
<button class="chip" type="button" id="back" hidden>↺ Remettre en place</button>
</div>
<div class="legend" id="legend" role="group" aria-label="Les flèches : touche une catégorie pour ne voir qu’elle"></div>
<div class="tour" id="tour"><span class="n" id="tn"></span><p id="tt"></p><button class="btn" type="button" id="tp">←</button><button class="btn" type="button" id="tx">Suivant →</button><button class="btn" type="button" id="tq" aria-label="Fermer">✕</button></div>
<div class="stage" id="stage">
<svg id="g" role="img" aria-label="Schéma des services de Ralenti"></svg>
<aside class="panel" id="p" aria-live="polite"></aside>
</div>
<p class="dn">La flèche suit l’information : elle part de qui la donne et va vers qui la reçoit, et dit quoi et comment (survol ou toucher). Anneau violet : fait appel à l’IA. Contour pointillé : supposé. Points : <span class="dot" style="background:var(--v)"></span> vérifié, <span class="dot" style="background:var(--s)"></span> supposé. Au clavier, les flèches déplacent la bulle choisie (Maj : plus loin), Échap annule.</p>
<section id="fiche"></section>
<div class="tip" id="tip"></div>
</div>"""

DRAW_JS = r"""
(function(){
var D=/*DATA*/;
var NS='http://www.w3.org/2000/svg',g=document.getElementById('g'),P=document.getElementById('p'),tip=document.getElementById('tip'),F=document.getElementById('fiche');
var mq=matchMedia('(max-width:760px)'),byId={};D.nodes.forEach(function(n){byId[n.id]=n});
var CATS=[['lit','lit','une source est lue','c-lit'],['pub','publie','le robot dépose ce qui sera servi','c-pub'],['sert','sert au public','du serveur à l’écran des gens','c-sert'],
 ['rev','réveille, prévient','un signal, pas des données','c-rev'],['atl','fabrique et décide','l’atelier : l’utilisateur, les agents, les machines','c-atl']];
var catName={};CATS.forEach(function(c){catName[c[0]]=c[1]});
var sel=null,filt='all',step=-1,drawn=false,KEY='ralenti-schema-places',moved={d:{},m:{}};
try{var kept=JSON.parse(localStorage.getItem(KEY)||'{}');['d','m'].forEach(function(l){for(var k in (kept[l]||{}))if(byId[k]&&kept[l][k]&&kept[l][k].length===2&&isFinite(kept[l][k][0])&&isFinite(kept[l][k][1]))moved[l][k]=[+kept[l][k][0],+kept[l][k][1]]})}catch(e){}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function el(t,a,p){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);(p||g).appendChild(e);return e}
function lockSvg(x,y){return '<g class="lock" transform="translate('+(x-6)+' '+(y-6)+')"><circle cx="6" cy="6" r="6"/><path d="M4 5.5V4.2a2 2 0 0 1 4 0V5.5"/><rect x="3.2" y="5.5" width="5.6" height="3.8" rx="1"/></g>'}
function sample(c,key){return '<svg viewBox="0 0 34 12" aria-hidden="true"><path d="M2 6H26" class="edge '+c+'" style="opacity:1"/><path d="M25 2l7 4-7 4z" fill="var(--f-'+(c==='c-sert'?'pub':c.slice(2))+')"/>'+(key?lockSvg(14,6):'')+'</svg>'}
var L=document.getElementById('legend');
L.innerHTML='<span style="color:var(--mut);font-size:13px">Les flèches :</span>'+CATS.map(function(c){return '<button class="chip" type="button" data-c="'+c[0]+'" aria-pressed="false" title="'+esc(c[2])+'">'+sample(c[3])+'<b>'+esc(c[1])+'</b></button>'}).join('')+
 '<button class="chip" type="button" data-c="key" aria-pressed="false" title="la flèche passe par une clé, un jeton ou un accès protégé ; jamais son contenu"><svg viewBox="0 0 14 12" style="width:14px">'+lockSvg(7,6)+'</svg><b>passe par une clé ou un accès</b></button>';
function lay(){return mq.matches?'m':'d'}
function box(){return mq.matches?[400,1890]:[1200,800]}
function pos(n){return moved[lay()][n.id]||n[lay()]}
function anyMoved(){return Object.keys(moved.d).length+Object.keys(moved.m).length>0}
function keep(){try{localStorage.setItem(KEY,JSON.stringify(moved))}catch(e){}document.getElementById('back').hidden=!anyMoved()}
function edgePath(e){
 var A=byId[e.a],B=byId[e.b],a=pos(A),b=pos(B),x1=a[0],y1=a[1],x2=b[0],y2=b[1];
 var dx=x2-x1,dy=y2-y1,Ln=Math.hypot(dx,dy)||1,ux=dx/Ln,uy=dy/Ln;
 var bend=mq.matches?e.bend*.6:e.bend,mx=(x1+x2)/2-uy*bend,my=(y1+y2)/2+ux*bend;
 var s1x=mx-x1,s1y=my-y1,l1=Math.hypot(s1x,s1y)||1,s2x=mx-x2,s2y=my-y2,l2=Math.hypot(s2x,s2y)||1;
 var ax=x1+s1x/l1*(A.r+3),ay=y1+s1y/l1*(A.r+3),bx=x2+s2x/l2*(B.r+8),by=y2+s2y/l2*(B.r+8);
 return {d:'M'+ax.toFixed(1)+' '+ay.toFixed(1)+' Q'+mx.toFixed(1)+' '+my.toFixed(1)+' '+bx.toFixed(1)+' '+by.toFixed(1),lx:(ax+2*mx+bx)/4,ly:(ay+2*my+by)/4,len:Ln-A.r-B.r};
}
function layEdge(e){var p=edgePath(e);e.len=p.len;e.el.setAttribute('d',p.d);e.hit.setAttribute('d',p.d);
 if(e.k)e.k.setAttribute('transform','translate('+p.lx.toFixed(1)+' '+p.ly.toFixed(1)+')');
 e.lab.setAttribute('x',p.lx);e.lab.setAttribute('y',p.ly+(e.key?-11:4))}
function layNode(n){var p=pos(n);n.el.setAttribute('transform','translate('+p[0].toFixed(1)+' '+p[1].toFixed(1)+')')}
function draw(){
 g.innerHTML='';var m=mq.matches,b=box();
 g.setAttribute('viewBox','0 0 '+b[0]+' '+b[1]);
 var defs=el('defs',{});
 ['lit','pub','rev','atl'].forEach(function(c){var mk=el('marker',{id:'ar-'+c,viewBox:'0 0 10 10',refX:'7',refY:'5',markerWidth:'11',markerHeight:'11',markerUnits:'userSpaceOnUse',orient:'auto-start-reverse'},defs);el('path',{d:'M0 0L10 5L0 10z',fill:'var(--f-'+c+')'},mk)});
 D.zones.forEach(function(z){var r=m?z.m:z.d,gz=el('g',{class:'zone'});el('rect',{x:r[0],y:r[1],width:r[2],height:r[3],fill:'var(--z-'+z.id+')',stroke:'var(--line)'},gz);
  var t=el('text',{x:r[0]+14,y:r[1]+24,class:'zt'},gz);t.textContent=z.t;if(z.n){var nn=el('text',{x:r[0]+14,y:r[1]+41,class:'zn'},gz);nn.textContent=z.n}});
 var ge=el('g',{}),gk=el('g',{}),gl=el('g',{}),gn=el('g',{});
 D.edges.forEach(function(e){
  e.el=el('path',{class:'edge c-'+e.cat,'marker-end':'url(#ar-'+(e.cat==='sert'?'pub':e.cat)+')'},ge);
  e.hit=el('path',{class:'hit'},ge);
  e.hit.addEventListener('pointerenter',function(ev){showTip(ev,e)});e.hit.addEventListener('pointermove',moveTip);e.hit.addEventListener('pointerleave',function(){tip.style.display='none'});
  e.hit.addEventListener('click',function(ev){showTip(ev,e)});
  e.k=null;if(e.key){e.k=document.createElementNS(NS,'g');e.k.innerHTML=lockSvg(0,0);gk.appendChild(e.k)}
  e.lab=el('text',{class:'elab','text-anchor':'middle',style:'display:none'},gl);e.lab.textContent=e.what.length>34?e.what.slice(0,32)+'…':e.what;
  layEdge(e)});
 D.nodes.forEach(function(n){
  var gg=el('g',{class:'node st-'+n.st+(n.ai?' ai':''),tabindex:'0',role:'button','aria-label':n.label+', '+n.sub+'. Se glisse ; au clavier, les flèches la déplacent.'},gn);n.el=gg;
  if(n.ai)el('circle',{cx:0,cy:0,r:n.r+5,class:'ring'},gg);
  el('circle',{cx:0,cy:0,r:n.r,class:'b'},gg);
  var big=n.r>=40,t=el('text',{x:0,y:big?-1:2,class:'nl'},gg);t.textContent=n.label;
  var s=el('text',{x:0,y:big?14:n.r+15,class:'ns'},gg);s.textContent=big&&n.sub.length>27?n.sub.slice(0,25)+'…':n.sub;
  var col=n.st==='v'?['var(--v)']:n.st==='s'?['var(--s)']:['var(--v)','var(--s)'];
  col.forEach(function(c,i){el('circle',{cx:n.r*.72+i*9-(col.length-1)*4.5,cy:-n.r*.72,r:5,fill:c,class:'sd'},gg)});
  layNode(n);hands(n)});
 drawn=true;document.getElementById('back').hidden=!anyMoved();paint();place();
}
/* A bubble is touched or dragged: past 6 px it is a drag (UX, 24 Dec 2026). The arrows follow as it moves; when it is
   let go its place is kept, the labels are worked out again and the summary opens beside it. Zones do not move. */
function put(n,x,y){var b=box();moved[lay()][n.id]=[Math.max(n.r+4,Math.min(b[0]-n.r-4,x)),Math.max(n.r+4,Math.min(b[1]-n.r-4,y))];
 layNode(n);D.edges.forEach(function(e){if(e.a===n.id||e.b===n.id)layEdge(e)})}
function hands(n){var gg=n.el,st=null,just=false,kb=null;
 gg.addEventListener('pointerdown',function(ev){if(ev.button)return;var p=pos(n);st={x:ev.clientX,y:ev.clientY,px:p[0],py:p[1],had:moved[lay()][n.id]||null,on:false,k:box()[0]/g.getBoundingClientRect().width};try{gg.setPointerCapture(ev.pointerId)}catch(e){}});
 gg.addEventListener('pointermove',function(ev){if(!st)return;var dx=ev.clientX-st.x,dy=ev.clientY-st.y;
  if(!st.on){if(Math.hypot(dx,dy)<=6)return;st.on=true;gg.classList.add('drag');P.classList.remove('open');tip.style.display='none'}
  put(n,st.px+dx*st.k,st.py+dy*st.k);ev.preventDefault()});
 function end(ev){if(!st)return;var was=st.on;st=null;gg.classList.remove('drag');
  if(was){just=true;setTimeout(function(){just=false},0);keep();paint();if(sel)panel()}}
 n.undo=function(){if(!st||!st.on)return false;var h=st.had;st=null;gg.classList.remove('drag');if(h)moved[lay()][n.id]=h;else delete moved[lay()][n.id];layNode(n);D.edges.forEach(function(e){if(e.a===n.id||e.b===n.id)layEdge(e)});just=true;setTimeout(function(){just=false},300);keep();paint();if(sel)panel();return true};
 /* A finger on a bubble never scrolls the page: touch-action on the group alone is not always obeyed (UX, real touch events, 24 Dec 2026). */
 gg.addEventListener('touchmove',function(ev){ev.preventDefault()},{passive:false});
 gg.addEventListener('pointerup',end);gg.addEventListener('pointercancel',end);
 gg.addEventListener('click',function(){if(just)return;pick(n.id)});
 gg.addEventListener('keydown',function(ev){
  var d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[ev.key];
  if(d){ev.preventDefault();var p=pos(n);if(!kb)kb={had:moved[lay()][n.id]||null,lay:lay()};var s=ev.shiftKey?40:10;put(n,p[0]+d[0]*s,p[1]+d[1]*s);keep();paint();place();return}
  if(ev.key==='Escape'&&kb){ev.stopPropagation();if(kb.had)moved[kb.lay][n.id]=kb.had;else delete moved[kb.lay][n.id];kb=null;layNode(n);D.edges.forEach(function(e){if(e.a===n.id||e.b===n.id)layEdge(e)});keep();paint();place();return}
  if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();pick(n.id)}});
 gg.addEventListener('blur',function(){kb=null});
}
document.getElementById('back').onclick=function(){moved={d:{},m:{}};keep();draw();panel()};
function showTip(ev,e){tip.innerHTML='<b>'+esc(byId[e.a].label)+' → '+esc(byId[e.b].label)+'</b> <span style="color:var(--mut)">· '+esc(catName[e.cat])+'</span><br>'+esc(e.what)+'<br><span style="color:var(--mut)">'+esc(e.how)+' · '+esc(e.when)+'</span>'+(e.key?'<br><span style="color:var(--f-key)">passe par une clé ou un accès</span>':'');tip.style.display='block';moveTip(ev)}
function moveTip(ev){tip.style.left=Math.max(4,Math.min(ev.clientX+12,innerWidth-290))+'px';tip.style.top=(ev.clientY+14)+'px'}
function nodeOk(n){if(filt==='ai')return n.ai;if(filt==='s')return n.st!=='v';return true}
function edgeOk(e){if(filt==='all'||filt==='ai'||filt==='s')return nodeOk(byId[e.a])&&nodeOk(byId[e.b]);if(filt==='key')return e.key;return e.cat===filt}
function paint(){
 var hotN={},hotE={},any=false;
 if(step>=0){var t=D.tour[step];t.n.forEach(function(x){hotN[x]=1});t.e.forEach(function(x){hotE[x]=1});any=true}
 else if(sel){hotN[sel]=1;any=true;D.edges.forEach(function(e){if(e.a===sel||e.b===sel){hotE[e.a+'>'+e.b]=1;hotN[e.a]=1;hotN[e.b]=1}})}
 var edgeFilt=['all','ai','s'].indexOf(filt)<0,okN={};
 if(edgeFilt)D.edges.filter(edgeOk).forEach(function(e){okN[e.a]=1;okN[e.b]=1});
 D.nodes.forEach(function(n){var ok=any?hotN[n.id]:edgeFilt?okN[n.id]:nodeOk(n);n.el.classList.toggle('dim',!ok);n.el.classList.toggle('hot',!!(any&&hotN[n.id]&&(step>=0||n.id!==sel)));n.el.classList.toggle('sel',n.id===sel)});
 D.edges.forEach(function(e){var h=!!hotE[e.a+'>'+e.b];
  var longAtl=mq.matches&&e.cat==='atl'&&e.len>380&&filt!=='atl';
  var ok=any?h:(edgeFilt?edgeOk(e):!longAtl&&edgeOk(e));
  e.el.classList.toggle('hot',h||(edgeFilt&&ok&&!any));e.el.classList.toggle('dim',!ok);
  if(e.k)e.k.classList.toggle('dim',!ok);
  e.lab.style.display=((any&&h)||(edgeFilt&&ok&&!any))&&e.len>e.lab.textContent.length*6.4+24?'':'none'});
 [].forEach.call(L.querySelectorAll('[data-c]'),function(b){b.setAttribute('aria-pressed',b.dataset.c===filt)});
 [].forEach.call(document.querySelectorAll('#dessin [data-f]'),function(b){b.setAttribute('aria-pressed',b.dataset.f===filt)});
}
function cardHTML(name){var c=D.cards[name];
 var rows=[['À quoi il sert',c.use],['Qui parle à qui',c.flow],['Coût et limites',c.cost],['Qui s’en occupe',c.who]].filter(function(r){return r[1]&&r[1]!=='—'});
 var st=c.v&&c.s?'vérifié en partie':c.v?'vérifié':'supposé';
 return '<div class="c"><h4><span>'+esc(c.name)+(c.ai?'<span class="iat">IA</span>':'')+'</span><small>'+st+'</small></h4><dl>'+rows.map(function(r){return '<dt>'+r[0]+'</dt><dd>'+esc(r[1])+'</dd>'}).join('')+'</dl>'+(c.v?'<p class="vv"><b>Vérifié</b> '+esc(c.v)+'</p>':'')+(c.s?'<p class="ss"><b>Supposé</b> '+esc(c.s)+'</p>':'')+'</div>'}
function flowLi(e){var out=e.a===sel,o=byId[out?e.b:e.a];
 return '<li>'+sample('c-'+e.cat,e.key)+'<span><b>'+(out?'→ ':'← ')+esc(o.label)+'</b> · '+esc(e.what)+'<br><span>'+esc(e.when)+'</span></span></li>'}
function panel(){
 if(!sel){P.classList.remove('open');F.innerHTML='<h3>La carte d’un service</h3><p class="empty">Touche une bulle : un résumé s’ouvre à côté, et sa carte complète vient ici, sous le dessin. '+D.nodes.length+' bulles regroupent les '+Object.keys(D.cards).length+' services de l’onglet « Les cartes ». État du '+esc(D.made)+'.</p>';return}
 var n=byId[sel],es=D.edges.filter(function(e){return e.a===sel||e.b===sel});
 var st=n.st==='v'?'vérifié':n.st==='s'?'supposé':'vérifié en partie';
 P.innerHTML='<button class="btn x" type="button" id="px" aria-label="Fermer">✕</button><h3>'+esc(n.label)+(n.ai?'<span class="iat">IA</span>':'')+'</h3><div class="sub">'+esc(n.sub)+' · '+st+'</div><ul class="flows">'+es.map(flowLi).join('')+'</ul>'+(n.keys&&n.keys.length?'<div class="pk"><b>Ses clés</b><ul>'+n.keys.map(function(k){return'<li>'+esc(k.n)+' <span>· '+esc(k.x)+'</span></li>'}).join('')+'</ul><button class="btn" type="button" id="pkk">Toutes les clés →</button></div>':'')+(n.cards.length?'<button class="btn pmore" type="button" id="pm">'+(n.cards.length>1?'Les '+n.cards.length+' cartes':'La carte complète')+' ↓</button>':'');
 F.innerHTML='<h3>'+esc(n.label)+'</h3><div style="color:var(--mut)">'+esc(n.sub)+'</div><div class="fg">'+(n.cards.map(cardHTML).join('')||'<p class="empty">Pas de carte à part : ce sont les pages servies par GitHub Pages et R2.</p>')+'</div>';
 P.classList.add('open');document.getElementById('px').onclick=function(){pick(null)};
 var pm=document.getElementById('pm');if(pm)pm.onclick=function(){F.scrollIntoView({behavior:'smooth'})};
 var pkk=document.getElementById('pkk');if(pkk)pkk.onclick=function(){show('cles',true);scrollTo(0,0)};
 place();
}
/* The summary sits where it hides the fewest lit bubbles and arrows, inside the drawing. */
function place(){
 if(!sel||!drawn)return;
 if(mq.matches){var r=byId[sel].el.getBoundingClientRect();if(r.bottom>innerHeight*.6||r.top<0)scrollBy({top:r.top-innerHeight*.25,behavior:'smooth'});return}
 var n=byId[sel],R=g.getBoundingClientRect(),k=R.width/box()[0],pw=P.offsetWidth,ph=P.offsetHeight,pts=[],seen={};
 var es=D.edges.filter(function(e){return e.a===sel||e.b===sel});
 es.forEach(function(e){[e.a,e.b].forEach(function(id){if(seen[id])return;seen[id]=1;var m=byId[id],q=pos(m),rr=m.r+8,w=id===sel?9:3;for(var a=0;a<6.28;a+=.5)pts.push([(q[0]+Math.cos(a)*rr)*k,(q[1]+Math.sin(a)*rr)*k,w]);pts.push([q[0]*k,q[1]*k,w])})});
 if(!seen[sel]){var q0=pos(n);pts.push([q0[0]*k,q0[1]*k,9])}
 es.forEach(function(e){var len=e.el.getTotalLength();for(var t=0;t<len;t+=14){var p=e.el.getPointAtLength(t);pts.push([p.x*k,p.y*k,1])}});
 var c0=pos(n),cx=c0[0]*k,cy=c0[1]*k,rr=n.r*k+16,c=[];
 [-ph/2,-ph+30,-30,-ph-rr,rr].forEach(function(dy){c.push([cx+rr,cy+dy]);c.push([cx-rr-pw,cy+dy]);c.push([cx-pw/2,cy+dy])});
 c.push([8,8],[R.width-pw-8,8],[8,R.height-ph-8],[R.width-pw-8,R.height-ph-8]);
 var best=null;
 c.forEach(function(q){var l=Math.max(8,Math.min(q[0],R.width-pw-8)),t=Math.max(8,Math.min(q[1],R.height-ph-8)),sc=0;
  pts.forEach(function(p){if(p[0]>l-6&&p[0]<l+pw+6&&p[1]>t-6&&p[1]<t+ph+6)sc+=p[2]});
  sc+=Math.hypot(l+pw/2-cx,t+ph/2-cy)/400;if(!best||sc<best[0])best=[sc,l,t]});
 P.style.left=best[1]+'px';P.style.top=best[2]+'px';
}
function pick(id){tip.style.display='none';step=-1;tourUI();sel=(sel===id)?null:id;panel();paint()}
var T=document.getElementById('tour');
function tourUI(){T.classList.toggle('on',step>=0);document.getElementById('go').setAttribute('aria-pressed',step>=0);if(step<0)return;
 document.getElementById('tn').textContent=(step+1)+' / '+D.tour.length;document.getElementById('tt').textContent=D.tour[step].t;
 document.getElementById('tp').disabled=step===0;document.getElementById('tx').textContent=step===D.tour.length-1?'Fin':'Suivant →'}
function setF(f){filt=(filt===f)?'all':f;sel=null;step=-1;tourUI();panel();paint()}
document.getElementById('go').onclick=function(){sel=null;filt='all';panel();step=step>=0?-1:0;tourUI();paint()};
document.getElementById('tx').onclick=function(){step=step>=D.tour.length-1?-1:step+1;tourUI();paint()};
document.getElementById('tp').onclick=function(){if(step>0)step--;tourUI();paint()};
document.getElementById('tq').onclick=function(){step=-1;tourUI();paint()};
[].forEach.call(document.querySelectorAll('#dessin [data-f]'),function(b){b.onclick=function(){setF(b.dataset.f)}});
[].forEach.call(L.querySelectorAll('[data-c]'),function(b){b.onclick=function(){setF(b.dataset.c)}});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!document.getElementById('dessin').hidden){if(D.nodes.some(function(n){return n.undo&&n.undo()}))return;sel=null;step=-1;filt='all';tourUI();panel();paint()}});
if(mq.addEventListener)mq.addEventListener('change',function(){if(drawn){draw();panel()}});addEventListener('resize',place);
/* The tabs: the cards, the drawing, the keys when the page has them. The last one opened is remembered; #dessin,
   #cles and #cartes open theirs. */
var tabs={cartes:document.getElementById('cartes'),dessin:document.getElementById('dessin')};
if(document.getElementById('cles')){tabs.cles=document.getElementById('cles');document.getElementById('tb-cles').onclick=function(){show('cles',true)}}
function show(name,keepIt){for(var k in tabs){tabs[k].hidden=k!==name;document.getElementById('tb-'+k).setAttribute('aria-selected',k===name)}
 if(name==='dessin'&&!drawn){draw();panel()}
 if(keepIt)try{localStorage.setItem('ralenti-schema-tab',name)}catch(e){}}
document.getElementById('tb-cartes').onclick=function(){show('cartes',true)};document.getElementById('tb-dessin').onclick=function(){show('dessin',true)};
var first=location.hash==='#dessin'?'dessin':location.hash.indexOf('#cles')===0?'cles':location.hash&&location.hash!=='#cartes'?'cartes':null;
if(!first){try{first=localStorage.getItem('ralenti-schema-tab')}catch(e){}}
show(tabs[first]?first:'cartes',false);
if(location.hash==='#cles')setTimeout(function(){scrollTo(0,0)},0);
if(first==='cles'&&location.hash.length>5){var kt=document.getElementById(location.hash.slice(1));if(kt){if(kt.tagName==='DETAILS')kt.open=true;kt.scrollIntoView()}}
[].forEach.call(document.querySelectorAll('a[href^="#"]'),function(a){a.addEventListener('click',function(){if(a.closest('#cartes')||a.closest('.risk'))show('cartes',false)})});
})();
"""


PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<script>(function(){var t=null;try{t=localStorage.getItem("ralenti-theme")}catch(e){}if(t!=="light"&&t!=="dark")t=window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";document.documentElement.className=t})()</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
$ICONS
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<title>Ralenti · schéma des services</title>
<style>
html{--bg:#0a1711;--card:#131f1a;--line:#22302a;--line2:#2c3b33;--ink:#e8efe9;--mut:#9fb0a6;--soft:#b9c4be;--acc:#b9f100;--v:#4ad07a;--s:#8a9b91;--ia:#c9a7ff;--iabg:#241a3a;--warn:#ffb3a5;--warnbg:#1c1513;--warnline:#6b2a22;background:var(--bg)}
html.light{--bg:#FCFEFA;--card:#fff;--line:#E4E8E0;--line2:#d3dacd;--ink:#0E1A14;--mut:#5b6861;--soft:#3d4a43;--acc:#4a6b00;--v:#1a7f3c;--s:#7b857f;--ia:#6a3fc4;--iabg:#f1eaff;--warn:#9a2c1c;--warnbg:#fff5f2;--warnline:#f0c4bb}
body{margin:0;font-family:Barlow,system-ui,-apple-system,"Segoe UI",sans-serif}
.ad{max-width:1180px;margin:0 auto;padding:16px 18px 60px;color:var(--ink);font-size:15px;line-height:1.45}
.ad *{box-sizing:border-box}
.top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding-bottom:12px;border-bottom:1px solid var(--line)}
.ad h1{font-size:26px;margin:0;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.ad h1 small{font:500 12px/1 Barlow,system-ui,sans-serif;letter-spacing:.08em;color:var(--acc);border:1px solid var(--acc);border-radius:20px;padding:3px 8px;text-transform:uppercase}
.right{display:flex;align-items:center;gap:10px}
.back{color:var(--ink);text-decoration:none;border:1px solid var(--line2);border-radius:20px;padding:7px 12px;font-weight:600;font-size:13px;background:var(--card)}
.tg{width:40px;height:40px;border-radius:50%;border:1px solid var(--line2);background:var(--card);color:var(--ink);display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0}
.tg svg{width:18px;height:18px}.tg .sun{display:none}.light .tg .sun{display:block}.light .tg .moon{display:none}
.intro{font-size:18px;line-height:1.45;max-width:820px;margin:20px 0 6px}
.by{color:var(--mut);font-size:13px;margin:0 0 4px}
.leg{display:flex;flex-wrap:wrap;gap:6px 18px;color:var(--soft);font-size:13px;margin:12px 0 0}
.leg span{display:inline-flex;align-items:center;gap:6px}
i.v,i.s{display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--v);flex:none}i.s{background:var(--s)}
i.ia{font:700 10px/1 Barlow,system-ui,sans-serif;font-style:normal;letter-spacing:.06em;color:var(--ia);border:1px solid var(--ia);background:var(--iabg);border-radius:6px;padding:2px 5px;margin-inline-start:6px;vertical-align:2px}
.ad h2{font-size:22px;margin:34px 0 6px;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;scroll-margin-top:60px}
.ad h2 span{font:500 13px/1.3 Barlow,system-ui,sans-serif;color:var(--mut)}
.ad h2.gia{color:var(--ia)}
.lead{color:var(--soft);margin:0 0 10px;max-width:820px}
.map{display:grid;grid-template-columns:1fr 26px 1fr 26px 1fr 26px 1fr;gap:0;align-items:stretch;margin-top:10px}
.ln,.ws{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;min-width:0}
.ln h3,.ws h3{margin:0 0 10px;font-size:15px;display:flex;flex-direction:column;gap:1px}
.ln h3 span{font-weight:500;font-size:12px;color:var(--mut)}
.nd{border:1px solid var(--line2);border-radius:10px;padding:8px 10px;margin-top:8px;background:var(--bg)}
.nd b{display:block;font-weight:600;font-size:14px}.nd span{display:block;color:var(--mut);font-size:12.5px;line-height:1.3;margin-top:2px}
.nd.hasia{border-color:var(--ia)}
.ar{position:relative;align-self:center;height:2px;background:var(--line2);margin:0 4px}
.ar::after{content:"";position:absolute;right:-1px;top:-4px;border-left:7px solid var(--mut);border-top:5px solid transparent;border-bottom:5px solid transparent}
.up{display:flex;justify-content:center;align-items:center;gap:8px;color:var(--mut);font-size:12.5px;padding:8px 0}
.up::before{content:"";border-bottom:7px solid var(--mut);border-left:5px solid transparent;border-right:5px solid transparent}
.wsn{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.wsn .nd{margin-top:0}
.fl{margin:12px 0 0;padding:0;list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:6px 22px;color:var(--soft);font-size:14px}
.fl li{padding-inline-start:14px;position:relative}.fl li::before{content:"";position:absolute;left:0;top:.62em;width:6px;height:2px;background:var(--mut)}
.jump{display:flex;gap:6px;flex-wrap:wrap;padding:10px 0 6px;margin-top:22px}
.jump a{white-space:nowrap;text-decoration:none;color:var(--ink);border:1px solid var(--line2);border-radius:20px;padding:7px 12px;font-weight:600;font-size:13px;background:var(--card)}
.jump a b{color:var(--mut);font-weight:600}.jump a.nia{border-color:var(--ia);color:var(--ia)}.jump a.gap b{color:var(--warn)}
.svs{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.sv{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px;min-width:0}
.sv h4{margin:0 0 8px;font-size:16px;display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap}
.st{display:inline-flex;align-items:center;gap:5px;font:600 12px/1 Barlow,system-ui,sans-serif;color:var(--mut);white-space:nowrap}
.sv dl{margin:0;display:grid;grid-template-columns:118px 1fr;gap:5px 10px;font-size:14px}
.sv dt{color:var(--mut);font-size:12.5px;padding-top:1px}.sv dd{margin:0;overflow-wrap:anywhere}
.lv,.ls{margin:8px 0 0;font-size:13.5px;padding-inline-start:10px;border-inline-start:3px solid var(--v);color:var(--soft)}
.ls{border-color:var(--s);color:var(--mut)}
.lv b{color:var(--v);font-weight:700;margin-inline-end:4px}.ls b{color:var(--s);font-weight:700;margin-inline-end:4px}
.gps{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.gp{background:var(--warnbg);border:1px solid var(--warnline);border-radius:14px;padding:12px 14px}
.gp.rk{grid-column:1/-1}
.risk{margin:10px 0 8px;max-width:820px;background:var(--warnbg);border:1px solid var(--warnline);border-radius:12px;padding:9px 12px;font-size:14px;color:var(--soft)}
.risk b{color:var(--warn);margin-inline-end:6px}.risk a{color:var(--ink);white-space:nowrap}
.mo>summary{display:none}.mo>dl{margin-top:5px}
.gp b{font-size:15px}.gp p{margin:4px 0 0;color:var(--soft);font-size:14px}
@media(max-width:900px){.map{grid-template-columns:1fr;}.ar{width:2px;height:18px;justify-self:center;margin:4px 0}.ar::after{right:-4px;top:auto;bottom:-1px;border-top:7px solid var(--mut);border-bottom:0;border-left:5px solid transparent;border-right:5px solid transparent}
.wsn{grid-template-columns:1fr 1fr}.fl,.svs,.gps{grid-template-columns:1fr}}
@media(max-width:700px){.mo>summary{display:block;list-style:none;cursor:pointer;margin-top:8px;padding:8px 10px;border:1px dashed var(--line2);border-radius:10px;color:var(--acc);font-weight:600;font-size:13px;text-align:center}
.mo>summary::-webkit-details-marker{display:none}.mo[open]>summary{border-style:solid;color:var(--mut)}.mo[open]>summary::after{content:" · replier"}.mo>dl{margin-top:8px}}
@media(max-width:520px){.wsn{grid-template-columns:1fr}.sv dl{grid-template-columns:1fr;gap:1px}.sv dd{margin-bottom:6px}.intro{font-size:16.5px}}
$DRAW_CSS$KEYS_CSS$BAR_CSS
.top{border-bottom:0;padding-bottom:6px}
@media(max-width:700px){.jump a{white-space:normal}}</style>
</head>
<body>
<div class="ad">
<div class="top"><h1>Ralenti <small>schéma des services</small></h1><div class="right">
<button class="tg" id="tg" type="button" aria-label="Changer de thème"><svg class="moon" viewBox="0 0 24 24" fill="currentColor"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button></div></div>

$BAR
<p class="intro">$INTRO</p>
$RISK
<p class="by">$BY · État du $MADE · $TOTAL services</p>
<div class="tabs" role="tablist"><button class="tb" id="tb-cartes" type="button" role="tab" aria-selected="true">Les cartes</button><button class="tb" id="tb-dessin" type="button" role="tab" aria-selected="false">Le dessin</button>$KEYS_TAB</div>
<div id="cartes">
<div class="leg"><span><i class="v"></i>vérifié par l’agent qui s’en occupe</span><span><i class="s"></i>supposé, pas encore vérifié</span><span><i class="ia" style="margin:0">IA</i>un service d’intelligence artificielle</span></div>

<h2 id="schema">Le schéma <span>de gauche à droite : de la source à l’écran</span></h2>
<div class="map">$LANES</div>
<div class="up">l’atelier fabrique et surveille tout ce qui est au-dessus</div>
$WORKSHOP
<ul class="fl">$FLOWS</ul>

<nav class="jump">$NAV<a class="gap" href="#trous">Désaccords et trous <b>$GAPS_N</b></a></nav>
$GROUPS

<h2 id="trous">Désaccords et trous <span>ce que les parts ne disent pas pareil, ou ne savent pas</span></h2>
<div class="gps">$GAPS</div>
</div>
$DRAW_HTML
$KEYS_HTML
</div>
<script>
(function(){var q=window.matchMedia("(max-width:700px)");function set(){var d=document.querySelectorAll("details.mo");for(var i=0;i<d.length;i++)d[i].open=!q.matches}set();if(q.addEventListener)q.addEventListener("change",set)})();
document.getElementById("tg").addEventListener("click",function(){var l=document.documentElement.className==="light"?"dark":"light";document.documentElement.className=l;try{localStorage.setItem("ralenti-theme",l)}catch(e){}});
$DRAW_JS</script>
</body>
</html>
"""


def main(argv: list):
    src = pathlib.Path(argv[argv.index("--from") + 1]) if "--from" in argv else CONTENT
    html = render(json.loads(src.read_text(encoding="utf-8")))
    if "--out" in argv:
        out = pathlib.Path(argv[argv.index("--out") + 1])
        out.mkdir(parents=True, exist_ok=True)
        (out / "schema.html").write_text(html, encoding="utf-8")
    if "--no-upload" in argv:
        return
    import collect  # the admin collector's own store access; the key is read there and never shown
    cfg = json.loads((collect.CFG / "admin.json").read_text()) if (collect.CFG / "admin.json").exists() else {}
    if not cfg.get("r2"):
        collect.note("admin.json has no r2 key yet: nothing sent")
        return
    r2 = dict(cfg["r2"])
    r2.setdefault("bucket", "ralenti-admin")
    if not r2.get("account"):
        r2["account"] = collect.zone_and_account()[1]
    collect.put(r2, "schema.html", html.encode(), "text/html; charset=utf-8")
    collect.note("schema.html sent", len(html), "bytes")


if __name__ == "__main__":
    main(sys.argv[1:])
