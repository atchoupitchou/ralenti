"""The admin's one bar, on its four pages (the home, the schema, the notebook and the texts): five tabs, each with five views at
most (the user, 25 Dec 2026: « ok en 5 parties. à l'usage, on verra comment améliorer l'ergonomie de l'admin. »; UX's
mock-up ux/maquettes/admin-organisation).

    Aujourd'hui · Feuille de route · Chiffres · Rouages · Carnet

Under a wide screen's header the tabs are underlined words; on a phone they go to the bottom of the screen with an icon
and a short word. A tab's views are pills under it. The rule that keeps it from overflowing again: five tabs at most,
five views a tab at most; a new block says which view it joins.

The home holds every view of the first four tabs but the schema, which is its own page, as the notebook is: there the
tabs are links back. The red counts are the home's: it leaves them in the browser for the two other pages.
"""
from html import escape as e

TABS = [  # (key, word, short word, icon, views)
    ("aujourdhui", "Aujourd’hui", "Aujourd’hui", '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/>', []),
    ("route", "Feuille de route", "Route", '<path d="M4 6h10M4 12h16M4 18h7"/><circle cx="18" cy="6" r="2"/>',
     [("objectifs", "Prochains objectifs"), ("termines", "Fils terminés")]),
    ("chiffres", "Chiffres", "Chiffres", '<path d="M5 20V11M12 20V4M19 20v-7"/>',
     [("audience", "Audience"), ("robot", "Robot"), ("conso", "Consommation"), ("porte", "Porte"), ("reseaux", "Réseaux")]),
    ("rouages", "Rouages", "Rouages", '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/>',
     [("index", "Index des matchs"), ("schema", "Schéma"), ("etudes", "Études")]),
    ("carnet", "Carnet", "Carnet", '<rect x="4" y="5" width="16" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M5 17l5-4 4 3 2-2 3 3"/>',
     [("captures", "Captures"), ("textes", "Textes")]),
]
FIRST = {"route": "objectifs", "chiffres": "audience", "rouages": "index"}
OLD = {"decider": "aujourdhui", "audience": "chiffres-audience", "robot": "chiffres-robot", "conso": "chiffres-conso",
       "porte": "chiffres-porte", "index": "rouages-index", "etudes": "rouages-etudes"}  # the addresses of before 25 Dec 2026


def href(page: str, tab: str, view: str = "") -> str:
    """Where a tab or a view lives, seen from `page` (« home », « schema », « carnet » or « textes »)."""
    if tab == "carnet":
        return "textes.html" if view == "textes" else "carnet.html"
    if (tab, view) == ("rouages", "schema"):
        return "schema.html"
    return ("" if page == "home" else "./") + "#" + tab + ("-" + view if view else "")


HERE_T, HERE_V = ' aria-current="page"', ' aria-current="true"'


def html(page: str, tab: str, view: str = "") -> str:
    """The bar, with `tab` (and `view`) shown as the place one is. `sys`: the notebook follows the device's theme."""
    tabs = "".join(
        f'<a href="{href(page, k)}" data-t="{k}"{HERE_T if k == tab else ''}><svg viewBox="0 0 24 24" aria-hidden="true">{icon}</svg>'
        f'<span class="lg">{e(word)}</span><span class="sh">{e(short)}</span><b class="nb-b" data-b="{k}" hidden></b></a>'
        for k, word, short, icon, _ in TABS)
    subs = "".join(
        f'<nav class="nb-s" data-for="{k}" aria-label="{e(word)}"{"" if k == tab else " hidden"}>' + "".join(
            f'<a href="{href(page, k, v)}" data-s="{k}-{v}"{HERE_V if (k, v) == (tab, view) else ''}>{e(label)}</a>' for v, label in views) + "</nav>"
        for k, word, _, _, views in TABS if views)
    return f'<div class="nb{" sys" if page in ("carnet", "textes") else ""}" id="nb"><nav class="nb-t" aria-label="Onglets de l’admin">{tabs}</nav>{subs}</div>'


CSS = """
.nb{color-scheme:dark;--nl:light-dark(#E4E8E0,#22302a);--ni:light-dark(#0E1A14,#e8efe9);--nm:light-dark(#55635B,#9fb0a6);--na:light-dark(#6F9A0C,#b9f100);--nc:light-dark(#fff,#131f1a);--nr:light-dark(#B3261E,#f2575a);--ng:light-dark(#FCFEFA,#0a1711);font-family:Barlow,system-ui,-apple-system,"Segoe UI",sans-serif}
.light .nb{color-scheme:light}.nb.sys{color-scheme:light dark}
.nb *{box-sizing:border-box}
.nb{position:sticky;top:0;z-index:3;background:var(--ng);padding-bottom:8px}
.nb-t{display:flex;gap:2px;border-bottom:1px solid var(--nl)}
.nb-t a{display:flex;align-items:center;gap:6px;padding:12px 12px 9px;font-weight:600;font-size:14.5px;line-height:1.2;color:var(--nm);text-decoration:none;border-bottom:3px solid transparent;white-space:nowrap}
.nb-t a[aria-current]{color:var(--ni);border-color:var(--na)}
.nb-t svg,.nb-t .sh{display:none}
.nb-b[data-b=route]{background:var(--nl);color:var(--ni)}
.nb-b{min-width:18px;padding:0 5px;border-radius:9px;font-size:11px;line-height:18px;text-align:center;background:var(--nr);color:#fff;font-weight:700}
.nb-s{display:flex;gap:6px;flex-wrap:wrap;padding:12px 0 2px}
.nb-s a{font-size:13px;font-weight:600;line-height:1.2;padding:6px 12px;border-radius:16px;border:1px solid var(--nl);color:var(--ni);text-decoration:none;background:var(--nc)}
.nb-s a[aria-current]{background:var(--ni);color:var(--ng);border-color:var(--ni)}
.nb a:focus-visible{outline:2px solid var(--na);outline-offset:2px}
.nb [hidden]{display:none}
.nb.sys .nb-t,.nb.sys .nb-s{padding-inline:max(3vw,14px)}
@media(max-width:700px){
 body{padding-bottom:calc(62px + env(safe-area-inset-bottom))}
 .nb{position:static;padding-bottom:0}
 .nb-t{position:fixed;inset:auto 0 0 0;top:auto;display:grid;grid-template-columns:repeat(5,1fr);gap:0;border-bottom:0;border-top:1px solid var(--nl);background:var(--nc);padding:0 0 env(safe-area-inset-bottom);z-index:8}
 .nb.sys .nb-t{padding-inline:0}
 .nb-t a{flex-direction:column;gap:2px;justify-content:center;min-height:56px;padding:6px 0 7px;font-size:10.5px;font-weight:500;border-bottom:0;position:relative}
 .nb-t a[aria-current]{font-weight:700}
 .nb-t svg{display:block;width:21px;height:21px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round}
 .nb-t a[aria-current] svg{stroke:var(--na)}
 .nb-t .lg{display:none}.nb-t .sh{display:block}
 .nb-b{position:absolute;top:4px;left:54%;font-size:10px;line-height:15px;min-width:15px;padding:0 4px}
 .nb-s{padding-top:10px}
}
"""

# The counts the home left in the browser, for the pages that do not compute them (schema, notebook).
BADGES_JS = """(function(){try{var b=JSON.parse(localStorage.getItem("ralenti-admin-badges")||"{}");
[].forEach.call(document.querySelectorAll(".nb-b"),function(x){var n=b[x.getAttribute("data-b")];if(n){x.textContent=n;x.hidden=false}})}catch(e){}})();"""
