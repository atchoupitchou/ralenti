"""The admin's one bar, on its two pages (the home and the schema): five tabs, each with five views at most (the user,
25 Dec 2026: « ok en 5 parties. à l'usage, on verra comment améliorer l'ergonomie de l'admin. »), in the order the user
chose on 30 Dec 2026 (« Q3) A », UX's mock-up in the notebook):

    À toi · Feuille de route · Lire · Chiffres · Coulisses

« À toi » is the one list of what waits for a gesture of the user; « Lire » holds what is read (studies, captures,
texts); « Coulisses » how the machine runs. Under a wide screen's header the tabs are underlined words; on a phone they
go to the bottom of the screen with an icon and the same words. A tab's views are pills under it. The rule that keeps it
from overflowing again: five tabs at most, five views a tab at most; a new block says which view it joins.

The home holds every view but the schema, which is its own page: there the tabs are links back. The notebook and the
texts are shown inside the home (a frame in « Lire »). The count of « À toi » is the home's: it leaves it in the browser
for the schema.
"""
from html import escape as e

TABS = [  # (key, word, short word, icon, views)
    ("atoi", "À toi", "À toi", '<path d="M4 13l3-8h10l3 8v6H4z"/><path d="M4 13h5l1 2h4l1-2h5"/>', []),
    ("route", "Feuille de route", "Feuille de route", '<path d="M4 6h10M4 12h16M4 18h7"/><circle cx="18" cy="6" r="2"/>',
     [("objectifs", "Prochains objectifs"), ("termines", "Sujets terminés")]),
    ("lire", "Lire", "Lire", '<path d="M4 5h6a2 2 0 0 1 2 2v12a2 2 0 0 0-2-2H4zM20 5h-6a2 2 0 0 0-2 2v12a2 2 0 0 1 2-2h6z"/>',
     [("etudes", "Études"), ("captures", "Captures"), ("textes", "Textes"), ("glossaire", "Glossaire")]),
    ("chiffres", "Chiffres", "Chiffres", '<path d="M5 20V11M12 20V4M19 20v-7"/>',
     [("audience", "Audience"), ("conso", "Consommation"), ("reseaux", "Réseaux")]),
    ("coulisses", "Coulisses", "Coulisses", '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/>',
     [("robot", "Robot"), ("index", "Index des matchs"), ("porte", "Porte"), ("schema", "Schéma")]),
]
FIRST = {"route": "objectifs", "lire": "etudes", "chiffres": "audience", "coulisses": "robot"}
# The addresses of before 30 Dec 2026 (and, under them, those of before 25 Dec): each leads to its new place.
OLD = {"aujourdhui": "atoi", "decider": "atoi", "rouages": "coulisses", "carnet": "lire-captures",
       "chiffres-robot": "coulisses-robot", "chiffres-porte": "coulisses-porte", "rouages-index": "coulisses-index", "rouages-etudes": "lire-etudes",
       "audience": "chiffres-audience", "robot": "coulisses-robot", "conso": "chiffres-conso", "porte": "coulisses-porte",
       "index": "coulisses-index", "etudes": "lire-etudes", "reseaux": "chiffres-reseaux"}


def href(page: str, tab: str, view: str = "") -> str:
    """Where a tab or a view lives, seen from `page` (« home » or « schema »)."""
    if (tab, view) == ("coulisses", "schema"):
        return "schema.html"
    return ("" if page == "home" else "./") + "#" + tab + ("-" + view if view else "")


HERE_T, HERE_V = ' aria-current="page"', ' aria-current="true"'


def html(page: str, tab: str, view: str = "") -> str:
    """The bar, with `tab` (and `view`) shown as the place one is."""
    tabs = "".join(
        f'<a href="{href(page, k)}" data-t="{k}"{HERE_T if k == tab else ''}><svg viewBox="0 0 24 24" aria-hidden="true">{icon}</svg>'
        f'<span class="lg">{e(word)}</span><span class="sh">{e(short)}</span><b class="nb-b" data-b="{k}" hidden></b></a>'
        for k, word, short, icon, _ in TABS)
    subs = "".join(
        f'<nav class="nb-s" data-for="{k}" aria-label="{e(word)}"{"" if k == tab else " hidden"}>' + "".join(
            f'<a href="{href(page, k, v)}" data-s="{k}-{v}"{HERE_V if (k, v) == (tab, view) else ''}>{e(label)}</a>' for v, label in views) + "</nav>"
        for k, word, _, _, views in TABS if views)
    return f'<div class="nb" id="nb"><nav class="nb-t" aria-label="Onglets de l’admin">{tabs}</nav>{subs}</div>'


CSS = """
.nb{color-scheme:dark;--nl:light-dark(#E4E8E0,#22302a);--ni:light-dark(#0E1A14,#e8efe9);--nm:light-dark(#55635B,#9fb0a6);--na:light-dark(#6F9A0C,#b9f100);--nc:light-dark(#fff,#131f1a);--nr:light-dark(#B3261E,#f2575a);--ng:light-dark(#FCFEFA,#0a1711);font-family:Barlow,system-ui,-apple-system,"Segoe UI",sans-serif}
.light .nb{color-scheme:light}
.nb *{box-sizing:border-box}
.nb{position:sticky;top:0;z-index:3;background:var(--ng);padding-bottom:8px}
.nb-t{display:flex;gap:2px;border-bottom:1px solid var(--nl)}
.nb-t a{display:flex;align-items:center;gap:6px;padding:12px 12px 9px;font-weight:600;font-size:14.5px;line-height:1.2;color:var(--nm);text-decoration:none;border-bottom:3px solid transparent;white-space:nowrap}
.nb-t a[aria-current]{color:var(--ni);border-color:var(--na)}
.nb-t svg,.nb-t .sh{display:none}
.nb-b[data-b=route]{background:var(--nl);color:var(--ni)}.nb-b[data-b=atoi]{background:var(--na);color:var(--ng)}
.nb-b{min-width:18px;padding:0 5px;border-radius:9px;font-size:11px;line-height:18px;text-align:center;background:var(--nr);color:#fff;font-weight:700}
.nb-s{display:flex;gap:6px;flex-wrap:wrap;padding:12px 0 2px}
.nb-s a{font-size:13px;font-weight:600;line-height:1.2;padding:6px 12px;border-radius:16px;border:1px solid var(--nl);color:var(--ni);text-decoration:none;background:var(--nc)}
.nb-s a[aria-current]{background:var(--ni);color:var(--ng);border-color:var(--ni)}
.nb a:focus-visible{outline:2px solid var(--na);outline-offset:2px}
.nb [hidden]{display:none}
@media(max-width:700px){
 body{padding-bottom:calc(62px + env(safe-area-inset-bottom))}
 .nb{position:static;padding-bottom:0}
 .nb-t{position:fixed;inset:auto 0 0 0;top:auto;display:grid;grid-template-columns:repeat(5,1fr);gap:0;border-bottom:0;border-top:1px solid var(--nl);background:var(--nc);padding:0 0 env(safe-area-inset-bottom);z-index:8}
 .nb-t a{flex-direction:column;gap:2px;justify-content:center;min-height:56px;padding:6px 2px 7px;font-size:10.5px;line-height:1.1;font-weight:500;border-bottom:0;position:relative;white-space:normal;text-align:center}
 .nb-t a[aria-current]{font-weight:700}
 .nb-t svg{display:block;width:21px;height:21px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round}
 .nb-t a[aria-current] svg{stroke:var(--na)}
 .nb-t .lg{display:none}.nb-t .sh{display:block}
 .nb-b{position:absolute;top:4px;left:54%;font-size:10px;line-height:15px;min-width:15px;padding:0 4px}
 .nb-s{padding-top:10px}
}
"""

# The count the home left in the browser, for the page that does not compute it (the schema).
BADGES_JS = """(function(){try{var b=JSON.parse(localStorage.getItem("ralenti-admin-badges")||"{}");
[].forEach.call(document.querySelectorAll(".nb-b"),function(x){var n=b[x.getAttribute("data-b")];if(n){x.textContent=n;x.hidden=false}})}catch(e){}})();"""
