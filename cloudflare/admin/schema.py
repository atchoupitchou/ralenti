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
"""
import json
import pathlib
import re
import sys
from html import escape as e

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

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
    return (PAGE.replace("$ICONS", icons).replace("$MADE", e(c["made"])).replace("$BY", e(c["by"])).replace("$INTRO", e(c["intro"])).replace("$RISK", risk)
            .replace("$LANES", lanes).replace("$WORKSHOP", workshop).replace("$FLOWS", flows).replace("$NAV", nav)
            .replace("$GROUPS", groups).replace("$GAPS_N", str(len(c["gaps"]))).replace("$GAPS", gaps).replace("$TOTAL", str(total)))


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
.jump{display:flex;gap:6px;overflow:auto;padding:10px 0 6px;position:sticky;top:0;background:var(--bg);z-index:2;margin-top:22px}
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
</style>
</head>
<body>
<div class="ad">
<div class="top"><h1>Ralenti <small>schéma des services</small></h1><div class="right"><a class="back" href="./">← Admin</a>
<button class="tg" id="tg" type="button" aria-label="Changer de thème"><svg class="moon" viewBox="0 0 24 24" fill="currentColor"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button></div></div>

<p class="intro">$INTRO</p>
$RISK
<p class="by">$BY · État du $MADE · $TOTAL services</p>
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
<script>
(function(){var q=window.matchMedia("(max-width:700px)");function set(){var d=document.querySelectorAll("details.mo");for(var i=0;i<d.length;i++)d[i].open=!q.matches}set();if(q.addEventListener)q.addEventListener("change",set)})();
document.getElementById("tg").addEventListener("click",function(){var l=document.documentElement.className==="light"?"dark":"light";document.documentElement.className=l;try{localStorage.setItem("ralenti-theme",l)}catch(e){}});
</script>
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
