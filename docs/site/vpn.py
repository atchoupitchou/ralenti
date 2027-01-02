"""The VPN pages of ralenti.app, built from feed.json each time the feed is published.

    python3 docs/site/vpn.py --feed site/feed.json --out site
        # writes site/vpn/ (the guide, with the offers and today's figures), site/vpn/pays/ (every
        # country, then one page per country) and site/sitemap-vpn.xml, added to robots.txt

The feed workflow runs it on the assembled site, after matches.py: the pages are never committed.
The country pages also say who holds the rights there, from the scope's perimetre/droits/<season>.json
(--rights, else the newest one in the repository; without one, no column).
Standard library only, no network.

Static HTML, readable without JavaScript, in the install site's look (its stylesheet is reused).
A game counts as visible from a country when one of its checked videos plays there: the web
app's availableIn rule. Only games with a checked video count. In the site's 13 languages: French
at /vpn/, the others at /<lang>/vpn/ (texts in vpn_texts.py).
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from functools import lru_cache
from string import Template

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "install"
sys.path.insert(0, str(HERE))
import build  # noqa: E402  (the install site: its stylesheet and fonts)
import vpn_texts  # noqa: E402
import vpn_tech_texts  # noqa: E402  (the page « Comment marche un VPN, à la maison »)
import vpn_schemas  # noqa: E402  (its three diagrams)

SITE = "https://ralenti.app"
ROOT = HERE.parent.parent

# "Diffuseur en France": French needs the preposition each country takes (the rights file's 15 countries).
IN_FR = {
    "FR": "en France", "BE": "en Belgique", "CH": "en Suisse", "CA": "au Canada", "US": "aux États-Unis",
    "GB": "au Royaume-Uni", "DE": "en Allemagne", "ES": "en Espagne", "IT": "en Italie", "PT": "au Portugal",
    "NL": "aux Pays-Bas", "BR": "au Brésil", "MA": "au Maroc", "JP": "au Japon", "TH": "en Thaïlande",
}


def load_rights(path, day):
    """The scope's rights file, kept to what may be shown on `day`: (cases by (league, country), countries,
    the oldest check date shown). Only niveau officiel or presse; between depuis (if any) and jusqua; checked within 12 months."""
    if path is None:
        found = sorted((ROOT / "perimetre" / "droits").glob("*.json"))
        path = found[-1] if found else None
    if path is None or not Path(path).exists():
        return {}, set(), None
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    year_ago = f"{day.year - 1}-{day.month:02d}-{day.day:02d}"
    today = day.isoformat()
    cases = {}
    for c in data.get("cases", []):
        if c.get("niveau") not in ("officiel", "presse"):
            continue  # "flux" is a hint from the highlights published, not confirmed
        if c.get("jusqua") and c["jusqua"] < today:
            continue
        if c.get("depuis") and c["depuis"] > today:
            continue  # a deal that hasn't started yet: the case for [depuis, jusqua] holding today wins
        if not c.get("verifie") or c["verifie"] < year_ago:
            continue
        cases[(c["ligue"], c["pays"])] = c
    oldest = min((c["verifie"] for c in cases.values()), default=None)
    return cases, set(data.get("pays", [])), oldest


def rights_cell(case, t):
    """« CANAL+ (français), BBC (résumés) », or empty when not checked yet (never a dash: it would read
    as « no broadcaster »)."""
    if not case:
        return ""
    langs = case.get("langues", {})

    def named(x):
        code = langs.get(x)
        return t["r_paren"].format(name=x, what=t["r_langs"][code]) if code in t["r_langs"] else x
    names = [named(x) for x in case.get("diffuseurs", [])] + [t["r_highlights"].format(name=x) for x in case.get("resumes", [])]
    text = t.get("r_sep", ", ").join(names)
    if "Moyen-Orient" in case.get("note", ""):
        text += " " + t["r_mena"]
    return text
COUNTRIES = json.loads((HERE / "countries.json").read_text(encoding="utf-8"))

# "depuis la France": French needs the article each country takes.
FROM_FR = {
    "FR": "depuis la France", "BE": "depuis la Belgique", "CH": "depuis la Suisse", "LU": "depuis le Luxembourg",
    "MC": "depuis Monaco", "CA": "depuis le Canada", "US": "depuis les États-Unis", "GB": "depuis le Royaume-Uni",
    "IE": "depuis l’Irlande", "DE": "depuis l’Allemagne", "AT": "depuis l’Autriche", "ES": "depuis l’Espagne",
    "PT": "depuis le Portugal", "IT": "depuis l’Italie", "NL": "depuis les Pays-Bas", "BR": "depuis le Brésil",
    "MX": "depuis le Mexique", "AR": "depuis l’Argentine", "MA": "depuis le Maroc", "DZ": "depuis l’Algérie",
    "TN": "depuis la Tunisie", "SN": "depuis le Sénégal", "CI": "depuis la Côte d’Ivoire", "JP": "depuis le Japon",
    "TW": "depuis Taïwan", "HK": "depuis Hong Kong",
    "TH": "depuis la Thaïlande", "VN": "depuis le Vietnam", "TR": "depuis la Turquie", "GR": "depuis la Grèce",
    "SA": "depuis l’Arabie saoudite", "AU": "depuis l’Australie",
}
# The app's French names where the feed's differ.
LEAGUE_FR = {"ucl": "Ligue des champions", "uel": "Ligue Europa", "uecl": "Ligue Conférence",
             "unl": "Ligue des nations", "sixnations": "Tournoi des Six Nations"}
MONTHS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
             "novembre", "décembre"]
TV_NAMES = {"android": "Android TV", "fire": "Fire TV", "apple": "Apple TV"}

# The guide's texts (perimetre/textes/vpn.md). {placeholders} are filled from the feed.
T = {
    "fr": dict(
        title="VPN et résumés de sport : pourquoi certaines vidéos sont bloquées, et comment les voir",
        description="Les chaînes officielles réservent une partie de leurs résumés à certains pays. Ce qu’on voit "
                    "depuis ton pays, quand un VPN aide, et quelles offres marchent sur la TV.",
        h1="VPN et résumés : <em>ce qui s’ouvre chez toi</em>",
        why_t="Pourquoi certains résumés sont bloqués chez toi",
        why1="Les résumés que montre Ralenti sont publiés sur YouTube par les ligues, les clubs et les chaînes de "
             "télé qui ont les droits. Beaucoup de ces chaînes n’ouvrent leurs vidéos que dans le pays où elles ont "
             "acheté les droits. Par exemple, Sky Italia pour l’Italie, CBS pour les États-Unis, CANAL+ pour la France.",
        why2="Résultat : le même match peut avoir cinq résumés officiels, et aucun visible là où tu es.",
        today="<b>Aujourd’hui, {from_c}</b>, Ralenti trouve un résumé visible pour <b>{n} matchs sur {total}</b> "
              "({pct}). Pour la Ligue des champions : <b>{ucl} sur {ucl_total}</b>. {from_us_cap}, c’est "
              "{ucl_us} sur {ucl_total}.",
        to_countries="Ce qu’on voit pays par pays",
        app_t="Ce que fait Ralenti, sans VPN",
        app1="Pour chaque match, Ralenti cherche d’abord une version <b>visible dans ton pays</b>, dans ta langue si "
             "possible. Le réglage <b>Mon pays</b> (par défaut) ne montre que les matchs que tu peux regarder là où tu es. "
             "Le réglage <b>Partout</b> montre tout, et signale par un cadenas les vidéos bloquées chez toi.",
        app2="Ralenti ne contourne rien lui-même. Il ne montre que des vidéos officielles, jamais de copie piratée.",
        help_t="Quand un VPN aide",
        help1="Un VPN fait passer ta connexion par un serveur dans un autre pays. YouTube te voit alors là-bas, et "
              "les résumés réservés à ce pays s’ouvrent.",
        help2="C’est utile :",
        help_li=["<b>en voyage</b>, pour retrouver les résumés de chez toi ;",
                 "<b>quand ton pays n’a pas de chaîne officielle</b> pour une compétition ;",
                 "<b>pour un résumé plus long ou dans une autre langue</b> que celui publié chez toi."],
        help3="Avant de t’abonner, vérifie que l’usage d’un VPN est permis là où tu vis, et que les conditions des "
              "services que tu regardes l’acceptent.",
        tv_t="Sur la TV, en trois étapes",
        tv_li=["Installe l’appli du VPN sur ta TV Android, ta Google TV ou ton Fire TV (toutes les offres ci-dessous "
               "en ont une), ou sur ta box ou ton routeur.",
               "Choisis un pays, par exemple les États-Unis pour la Ligue des champions ou l’Italie pour la Serie A.",
               "Ouvre Ralenti : il détecte le pays de ta connexion et propose les résumés qui s’y ouvrent."],
        offers_t="Les offres comparées",
        offers_h="Vérifié en {month}. Prix mensuel sur la durée la plus longue.",
        prices_where='Prix en euros, relevés depuis la France : depuis un autre pays, ils peuvent changer et s’afficher dans une autre monnaie.',
        offers_order="Rangées ainsi : d’abord les offres avec une version gratuite, pour essayer sans payer, puis "
                     "de la moins chère à la plus chère.",
        row_price="Prix par mois", row_devices="Appareils en même temps", row_countries="Pays des serveurs",
        row_refund="Remboursement", row_free="Version gratuite", row_tv="Applis TV", row_site="Site officiel",
        price="{p} €", unlimited="illimité", days="{n} jours", yes="oui", no="non", visit="Voir l’offre",
        opinion_t="Notre avis, en une ligne chacun",
        # One line per offer, from the feed's perk; an offer whose perk has no line is not given one.
        opinion={"privacy": "la seule offre avec une <b>version gratuite</b> sans publicité. Siège en Suisse, pas "
                            "de journaux d’activité, applis open source. Bon premier essai, et une appli Android TV.",
                 "devices": "sans limite d’appareils, applis sur toutes les TV.",
                 "unblock": "rapide et très répandu, le plus de pays.",
                 "simple": "le plus simple à prendre en main.",
                 "cheap": "le moins cher, sans limite d’appareils."},
        links="<b>Liens et transparence.</b> Les liens mènent aux sites officiels. <i>Aujourd’hui, aucun n’est "
              "affilié : Ralenti ne touche rien.</i> Si l’un le devient, il portera la mention « lien affilié », ici "
              "et dans l’appli. Le classement ne dépend pas de l’affiliation.",
        affiliate="lien affilié",
        faq_t="Questions",
        faq=[("Ralenti est-il gratuit ?", "Oui, sans pub et sans compte. Un VPN n’est pas nécessaire pour l’utiliser."),
             ("Est-ce légal ?", "Ralenti ne montre que des vidéos publiées par leurs ayants droit. L’usage d’un VPN est "
                                "légal dans la plupart des pays ; certains services l’interdisent dans leurs conditions."),
             ("Ralenti sait-il où je suis ?", "Il lit seulement le pays de ta connexion, pour savoir quelles vidéos "
                                             "s’ouvrent. Rien n’est envoyé ni gardé à ton sujet (voir la "
                                             "<a href=\"{up}confidentialite/\">politique de confidentialité</a>).")],
        # Countries
        c_title="Résumés de sport visibles {from_c}",
        c_lead="{From_c}, {n} des {total} matchs récents ont au moins un résumé officiel visible ({pct}). Voici, "
               "compétition par compétition, ce qui s’ouvre chez toi et ce qui ne s’ouvre qu’ailleurs.",
        c_better="mieux {from_c}, {n}/{total}",
        c_comp="Compétition", c_visible="Visibles", c_best="Le plus ouvert depuis",
        r_col="Diffuseur {in_c}", r_highlights="{name} (résumés)", r_mena="(Moyen-Orient et Afrique du Nord)",
        r_foot="Diffuseurs vérifiés en {month}, pour les principales compétitions. Une case vide n’a pas encore été vérifiée.",
        r_under="Diffuseur : {x}", r_paren="{name} ({what})",
        r_langs=dict(fr="français", de="allemand", it="italien"),
        c_after="Pour les matchs bloqués, Ralenti indique où le résumé est visible. En voyage, ou avec un VPN réglé "
                "sur ce pays, il s’ouvre.",
        c_how="Comment faire sur la TV",
        c_open_t="Chaînes visibles {from_c}", c_closed_t="Chaînes bloquées {from_c}",
        c_foot="Calculé chaque jour à partir des vidéos officielles que suit Ralenti. Dernière mise à jour : {date}.",
        i_title="Ce qu’on voit depuis chaque pays",
        i_lead="La part des matchs récents qui ont au moins un résumé officiel visible, pays par pays, et la "
               "compétition la plus bloquée.",
        i_country="Pays", i_share="Matchs visibles", i_worst="La plus bloquée",
        back="Le guide VPN", home="Accueil", legal="Mentions légales", privacy="Confidentialité", about="À propos",
    ),
}
T.update(vpn_texts.T)
# The price in small by the offer's link, never as a column of its own (the user, 15 Dec 2026: « aucun incentive à
# afficher le prix d'offres VPN qui n'ont pas encore passé de partenariat avec moi »). {p}: the price, with its €.
FROM_PRICE = {
    "fr": "abonnement VPN dès {p}/mois", "en": "VPN subscription from {p}/month", "de": "VPN-Abo ab {p}/Monat",
    "es": "suscripción VPN desde {p}/mes", "it": "abbonamento VPN da {p}/mese", "pt": "subscrição de VPN desde {p}/mês",
    "pt-BR": "assinatura de VPN a partir de {p}/mês", "nl": "vpn-abonnement vanaf {p}/maand",
    "tr": "VPN aboneliği ayda {p}’dan başlıyor", "el": "συνδρομή VPN από {p}/μήνα", "ar": "اشتراك VPN ابتداءً من {p} شهريًا",
    "zh-Hant": vpn_texts._zh.FROM_PRICE, "ja": "VPNは月額{p}から", "th": "แพ็กเกจ VPN เริ่มต้น {p}/เดือน", "vi": "gói VPN từ {p}/tháng",
}
for _l, _pc in vpn_texts.PC.items():  # « Sur ordinateur, avec ralenti.app/web »
    T[_l].update(_pc)
LANGS = build.LANGS
VPN_LANGS = [l for l in LANGS if l not in build.NO_VPN]  # the VPN pages' languages; the legal pages take them all


def plays(v, country):
    """The web app's availableIn: None when unknown (not checked yet)."""
    if not v.get("checked"):
        return None
    r = v.get("region") or {}
    if r.get("allowed") is not None:
        return country in r["allowed"]
    if r.get("blocked") is not None:
        return country not in r["blocked"]
    return True


class Stats:
    def __init__(self, feed):
        self.feed = feed
        self.games = [m for m in feed.get("matches", []) if any(v.get("checked") for v in m.get("videos", []))]
        self.leagues = {lg["key"]: lg for lg in feed.get("leagues", [])}

    def visible(self, m, c):
        return any(plays(v, c) for v in m["videos"])

    @lru_cache(maxsize=None)
    def count(self, c, league=None):
        games = [m for m in self.games if league is None or m["league"] == league]
        return sum(1 for m in games if self.visible(m, c)), len(games)

    @lru_cache(maxsize=None)
    def by_league(self, c):
        """Football first, then basketball and rugby; within a sport, the feed's order."""
        order = ["football", "basketball", "rugby"]
        keys = [k for k in self.leagues if any(m["league"] == k for m in self.games)]
        keys.sort(key=lambda k: order.index(self.leagues[k]["sport"]) if self.leagues[k]["sport"] in order else 9)
        return tuple((k, *self.count(c, k)) for k in keys)

    @lru_cache(maxsize=None)
    def best(self, c, league):
        """Of the other countries, the one that sees the most games of the league."""
        return max((x for x in COUNTRIES["codes"] if x != c), key=lambda x: self.count(x, league)[0])

    @lru_cache(maxsize=None)
    def channels(self, c):
        """Channels whose checked videos mostly play from c, and those mostly blocked there."""
        seen = {}
        for m in self.games:
            for v in m["videos"]:
                p = plays(v, c)
                if p is None:
                    continue
                o, n = seen.get(v["src"], (0, 0))
                seen[v["src"]] = (o + bool(p), n + 1)
        names = self.feed.get("sources", {})
        name = lambda s: (names.get(s) or {}).get("name", s)  # noqa: E731
        open_ = sorted((name(s) for s, (o, n) in seen.items() if o * 2 >= n), key=str.lower)
        closed = sorted((name(s) for s, (o, n) in seen.items() if o * 2 < n), key=str.lower)
        return open_, closed


def league_name(lg, lang):
    return LEAGUE_FR.get(lg["key"], lg["name"]) if lang == "fr" else lg["name"]


def num(n, lang="fr"):
    """1 285 in French (a narrow no-break space between thousands); each language its own way."""
    return f"{n:,}".replace(",", "\u202f") if lang == "fr" else vpn_texts.num(lang, n)


def pct(a, b, lang=None):
    """The share in whole percent; with lang, written as the language does ("63 %", "%63")."""
    p = round(100 * a / b) if b else 0
    if lang is None:
        return p
    return f"{p}\u202f%" if lang == "fr" else vpn_texts.percent(lang, p)


def date_s(lang, y, m, d=None):
    if lang == "fr":
        return (f"{d}{'er' if d == 1 else ''} " if d else "") + f"{MONTHS_FR[m - 1]} {y}"
    if lang == "zh-Hant":
        return f"{y}年{m}月" + (f"{d}日" if d else "")
    return vpn_texts.date(lang, y, m, d)


def styles(up):
    """The install site's stylesheet, as its pages have it."""
    src = build.PAGE.template
    css = src[src.index("<style>") + len("<style>"):src.index("</style>")]
    return Template(css).safe_substitute(up=up, device_css="")


EXTRA_CSS = """
  .doc { padding-top: clamp(2rem, 1rem + 3vw, 3.5rem); padding-bottom: var(--space); }
  /* Text in a reading column; the tables may use the page's whole width. */
  .doc > :not(.tbl) { max-width: 46rem; }
  .doc h1 { font-size: clamp(2.4rem, 1.4rem + 4vw, 4rem); margin: 0 0 1rem; }
  .doc h1 em { font-style: normal; color: var(--accent-ink); }
  .doc h2 { font-size: var(--h2); margin: 2.6rem 0 .8rem; }
  .doc p, .doc li { color: var(--muted); }
  .doc p b, .doc li b { color: var(--ink); font-weight: 600; }
  .doc ol, .doc ul { padding-left: 1.3rem; }
  .doc li { margin: .4rem 0; }
  .figure { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 1.1rem 1.3rem; color: var(--ink); }
  .figure p { color: var(--ink); margin: 0; }
  .tbl { width: 100%; overflow-x: auto; margin: 1rem 0; }
  table { border-collapse: collapse; width: 100%; font-size: .98rem; }
  th, td { text-align: left; padding: .6rem .7rem; border-bottom: 1px solid var(--line); vertical-align: top; }
  thead th { color: var(--ink); font-weight: 600; white-space: nowrap; }
  tbody th { color: var(--muted); font-weight: 400; white-space: nowrap; }
  td { color: var(--ink); }
  td.num { font-variant-numeric: tabular-nums; white-space: nowrap; }
  .bar { display: inline-block; height: .5rem; border-radius: 99px; background: var(--accent); vertical-align: middle; margin-left: .5rem; }
  .small { font-size: .9rem; }
  .crumbs { color: var(--muted); font-size: .95rem; margin: 0 0 1.4rem; }
  .crumbs a { color: var(--muted); }
  dl.faq dt { color: var(--ink); font-weight: 600; margin-top: 1.2rem; }
  dl.faq dd { margin: .3rem 0 0; color: var(--muted); }
  .doc .chips { padding-left: 0; }
  .offer-cards { display: none; }
  @media (max-width: 40rem) {
    .tbl.offers { display: none; }
    .offer-cards { display: grid; gap: .8rem; margin: 1rem 0; }
    .offer { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 1rem 1.1rem; }
    .offer h3 { font-size: 1.5rem; margin: 0 0 .5rem; }
    .offer dl { display: grid; grid-template-columns: auto 1fr; gap: .35rem 1rem; margin: 0; }
    .offer dt { color: var(--muted); }
    .offer dd { margin: 0; color: var(--ink); }
  }
  /* Japanese titles break only where a <wbr> or punctuation allows, not inside a word (UX); never past the edge. */
  html:lang(ja) .doc :is(h1, h2) { word-break: keep-all; overflow-wrap: anywhere; }
  .tbl.how table { table-layout: fixed; }
  .tbl.how th, .tbl.how td { white-space: normal; }
  .tbl.how tbody th { color: var(--ink); }
  @media (max-width: 40rem) {
    .tbl.how thead { display: none; }
    .tbl.how tr, .tbl.how th, .tbl.how td { display: block; }
    .tbl.how tr { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: .6rem .9rem; margin-bottom: .8rem; }
    .tbl.how th, .tbl.how td { border: 0; padding: .3rem 0; }
    .tbl.how td::before { content: attr(data-l); display: block; color: var(--muted); font-size: .85rem; }
  }
  tr.sport th { color: var(--accent-ink); font-weight: 600; padding-top: 1.4rem; text-transform: uppercase; letter-spacing: .04em; font-size: .85rem; }
  .doc .tbl { max-width: 64rem; }
  .tbl.offers table { table-layout: fixed; }
  .tbl.offers thead th:first-child { width: 22%; }
  .tbl.offers tbody th { white-space: normal; }
  /* On a phone, the most open country goes under the competition's name. */
  .alt { display: none; }
  @media (min-width: 40.01rem) { .tbl.rights table { table-layout: fixed; } }
  .tbl.rights td:nth-child(4) { white-space: normal; }
  @media (max-width: 40rem) {
    .tbl.leagues th:nth-child(3), .tbl.leagues td:nth-child(3), .tbl.leagues th:nth-child(4), .tbl.leagues td:nth-child(4) { display: none; }
    .alt { display: block; color: var(--muted); font-size: .85rem; margin-top: .15rem; }
    .tbl.leagues tbody th { white-space: normal; color: var(--ink); }
    /* The country list: the most blocked competition goes under the country. */
    .tbl.countries th:nth-child(3), .tbl.countries td:nth-child(3) { display: none; }
    .tbl.countries tbody th { white-space: normal; }
  }
  .chips { display: flex; flex-wrap: wrap; gap: .4rem; padding: 0; list-style: none; }
  .chips li { background: var(--panel); border: 1px solid var(--line); border-radius: 99px; padding: .2rem .7rem; color: var(--ink); margin: 0; font-size: .92rem; }
  .figure, .offer, .chips li, .tbl.how tr { box-shadow: inset 0 0 0 1px var(--card-line); }
"""
EXTRA_CSS += vpn_schemas.CSS
EXTRA_CSS += build.rtl_css.mirror(EXTRA_CSS)  # right to left (Arabic)


PAGE = Template("""<!DOCTYPE html>
<html lang="$code">
<head>
<meta charset="utf-8">
<script>(function(){var t=null;try{t=localStorage.getItem("ralenti-theme")}catch(e){}if(t!=="light"&&t!=="dark")t=window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";document.documentElement.setAttribute("data-theme",t)})()</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title · Ralenti</title>
<meta name="description" content="$description">
<meta name="theme-color" content="#0A1610">
<link rel="canonical" href="https://ralenti.app/$self">
$alternates
<meta property="og:type" content="article">
<meta property="og:site_name" content="Ralenti">
<meta property="og:url" content="https://ralenti.app/$self">
<meta property="og:title" content="$title">
<meta property="og:description" content="$description">
<meta property="og:image" content="https://ralenti.app/assets/og-$og_code.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="${up}assets/icon.svg?v=124e2392" type="image/svg+xml">
<link rel="icon" href="${up}assets/icon-32.png?v=124e2392" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="${up}apple-touch-icon.png?v=124e2392">
<style>$css$extra</style>
<style>$sitebar_css$suggest_css$sitefoot_css</style>
</head>
<body>
$sitebar
<main class="wrap doc">
$body
</main>
$suggest
$sitefoot
</body>
</html>
""")


def page(lang, path, title, description, body, up, langs=None):
    """path: from the language's root ("vpn/pays/fr/"); up: from the page to the site's root."""
    # A language without VPN pages has no texts here: its foot's names do (the legal, sources and licences pages).
    t = T.get(lang) or dict(zip(("i_title", "about", "legal", "privacy"), build.FOOT[lang]), home="Ralenti")
    langs = (VPN_LANGS if path.startswith("vpn/") else LANGS) if langs is None else langs
    title, description = title.replace("<wbr>", ""), description.replace("<wbr>", "")  # break points: titles only
    alternates = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{SITE}/{build.path(l)}{path}">' for l in langs for h in build.hreflangs(l))
    bar, bar_css = build.sitebar.site_bar(lang, up, {l: up + build.path(l) + path for l in langs})
    # « Une erreur de traduction ? Propose mieux »: the guide and the technique page, not in French (scope).
    sg, sg_css = (build.suggest.suggest(lang, version=build.suggest.fingerprint(t, build.suggest.T.get(lang)))
                  if lang != "fr" and path in ("vpn/", "vpn/technique/") else build.suggest.suggest(lang, link=False))  # the form alone: the foot opens it
    foot, foot_css = build.sitefoot.site_foot(lang, up, blog=True)
    return build.latin_name(build.rtl_html(PAGE.substitute(sitebar=bar, sitebar_css=bar_css, suggest=sg, suggest_css=sg_css, sitefoot=foot, sitefoot_css=foot_css, code=lang, og_code=lang.lower(), self=build.path(lang) + path, title=escape(title),
                           description=escape(description), up=up, root=up + build.path(lang), alternates=alternates,
                           css=styles(up), extra=EXTRA_CSS, body=body, home=t["home"], countries=t["i_title"],
                           legal=t["legal"], privacy=t["privacy"], about=t["about"]), lang), lang)


def from_c(lang, c):
    """"depuis la France", "in the Netherlands", "Türkiye’de": the country with what the language puts around it."""
    return FROM_FR[c] if lang == "fr" else vpn_texts.IN[lang][c]


def up_to_root(lang, path):
    """The way from a page at path (from the language's root) up to the site's root."""
    return "../" * (build.path(lang) + path).count("/")


def cap(s):
    return s[:1].upper() + s[1:]


def guide(st, lang, country):
    t = T[lang]
    up = up_to_root(lang, "vpn/")
    root = up + build.path(lang)
    n, total = st.count(country)
    ucl, ucl_total = st.count(country, "ucl")
    ucl_us, _ = st.count("US", "ucl")
    offers = st.feed.get("vpns", {}).get("offers", [])
    # The written rule: a free version first, then the cheapest, then by name.
    offers = sorted(offers, key=lambda o: (not o["free_tier"], o["price"], o["name"].lower()))
    month = st.feed.get("vpns", {}).get("checked", "")
    month_s = date_s(lang, int(month[:4]), int(month[5:7])) if len(month) == 7 else month

    def cell(o, row):
        if row == "price":
            return t["price"].format(p=f"{o['price']:.2f}".replace(".", ",")) if lang == "fr" else vpn_texts.price(lang, o["price"])
        if row == "devices":
            return t["unlimited"] if not o["devices"] else str(o["devices"])
        if row == "countries":
            return str(o["countries"])
        if row == "refund":
            return t["days"].format(n=o["refund_days"])
        if row == "free":
            return t["yes"] if o["free_tier"] else t["no"]
        if row == "tv":
            return ", ".join(TV_NAMES.get(x, x) for x in o.get("tv", []))
        if row == "site":
            href = o.get("affiliate") or o["url"]
            mark = f' <span class="small">({t["affiliate"]})</span>' if o.get("affiliate") else ""
            rel = "sponsored noopener" if o.get("affiliate") else "noopener"
            p = t["price"].format(p=f"{o['price']:.2f}".replace(".", ",")) if lang == "fr" else vpn_texts.price(lang, o["price"])
            sep = "・" if lang in ("ja", "zh-Hant") else "\u00a0· "
            return (f'<a href="{escape(href)}" rel="{rel}">{t["visit"]}</a>{mark}'
                    f'<span class="small">{sep}{FROM_PRICE[lang].format(p=p)}</span>')

    def offer_link(name):
        """An offer's name, linked as in the table (its affiliate link, if it has one, marked so)."""
        o = next((o for o in offers if o["name"] == name), None)
        if not o:
            return escape(name)
        href = o.get("affiliate") or o["url"]
        mark = f' <span class="small">({t["affiliate"]})</span>' if o.get("affiliate") else ""
        rel = "sponsored noopener" if o.get("affiliate") else "noopener"
        return f'<a href="{escape(href)}" rel="{rel}">{escape(name)}</a>{mark}'

    def pc(text):
        """The computer paragraph's placeholders: ralenti.app/web, the offers, the TV steps."""
        return text.format(web=f'<a href="{up}web/"><code>ralenti.app/web</code></a>', nord=offer_link("NordVPN"),
                           surf=offer_link("Surfshark"), express=offer_link("ExpressVPN"),
                           tv=f'<a href="#tv">{t["tv_t"]}</a>')

    rows = ["devices", "countries", "refund", "free", "tv", "site"]
    table = ("<div class=\"tbl offers\"><table><thead><tr><th></th>"
             + "".join(f"<th scope=\"col\">{escape(o['name'])}</th>" for o in offers) + "</tr></thead><tbody>"
             + "".join(f"<tr><th scope=\"row\">{t['row_' + r]}</th>"
                       + "".join(f"<td{' class=\"num\"' if r in ('price', 'devices', 'countries', 'refund') else ''}>"
                                 f"{cell(o, r)}</td>" for o in offers) + "</tr>" for r in rows)
             + "</tbody></table></div>")
    # On a phone, one card per offer instead of a table too wide to read.
    table += ("<div class=\"offer-cards\">" + "".join(
        f"<div class=\"offer\"><h3>{escape(o['name'])}</h3><dl>"
        + "".join(f"<dt>{t['row_' + r]}</dt><dd>{cell(o, r)}</dd>" for r in rows) + "</dl></div>" for o in offers)
        + "</div>")
    colon = "\u00a0: " if lang == "fr" else ("：" if lang in ("ja", "zh-Hant") else ": ")
    opinion = "".join(f"<li><b>{escape(o['name'])}</b>{colon}{t['opinion'][o['perk']]}</li>"
                      for o in offers if o.get("perk") in t["opinion"])
    faq = "".join(f"<dt>{q}</dt><dd>{a.format(up=root)}</dd>" for q, a in t["faq"])
    today = t["today"].format(from_c=from_c(lang, country), n=num(n, lang), total=num(total, lang), pct=pct(n, total, lang), ucl=ucl,
                              ucl_total=ucl_total, ucl_us=ucl_us, from_us_cap=cap(from_c(lang, "US")))
    body = f"""<h1>{t['h1']}</h1>
<h2>{t['why_t']}</h2>
<p>{t['why1']}</p>
<p>{t['why2']}</p>
<div class="figure"><p>{today}</p></div>
<p><a href="{root}vpn/pays/">{t['to_countries']} →</a></p>
<h2>{t['app_t']}</h2>
<p>{t['app1']}</p>
<p>{t['app2']}</p>
<h2>{t['help_t']}</h2>
<p>{t['help1']}</p>
<p>{t['help2']}</p>
<ul>{''.join(f'<li>{x}</li>' for x in t['help_li'])}</ul>
<p>{t['help3']}</p>
<p><a href="{root}vpn/technique/">{vpn_tech_texts.T[lang]['link']} →</a></p>
<h2 id="tv">{t['tv_t']}</h2>
<ol>{''.join(f'<li>{x}</li>' for x in t['tv_li'])}</ol>
<h2 id="ordinateur">{t['pc_t']}</h2>
<p>{pc(t['pc1'])}</p>
<ol>{''.join(f'<li>{pc(x)}</li>' for x in t['pc_li'])}</ol>
<p>{pc(t['pc_with'])}</p>
<p>{t['pc_know_t']}</p>
<ul>{''.join(f'<li>{pc(x)}</li>' for x in t['pc_know'])}</ul>
<h2 id="offres">{t['offers_t']}</h2>
<p class="small">{t['offers_h'].format(month=month_s)}</p>
{table}
<p class="small">{t['offers_order']}{'' if lang == 'ja' else ' '}{t['prices_where']}</p>
<h2>{t['opinion_t']}</h2>
<ul>{opinion}</ul>
<p>{t['links']}</p>
<h2>{t['faq_t']}</h2>
<dl class="faq">{faq}</dl>"""
    return page(lang, "vpn/", t["title"], t["description"], body, up)


def tech_page(lang):
    """« Comment marche un VPN, à la maison »: browser, device or router, leaks, settings, the router in practice."""
    t, k = vpn_tech_texts.T[lang], T[lang]
    up = up_to_root(lang, "vpn/technique/")
    root = up + build.path(lang)
    web = f'<a href="{up}web/"><code>ralenti.app/web</code></a>'
    cols = t["how_cols"]

    def ul(items):
        return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"

    table = ('<div class="tbl how"><table><thead><tr>' + "".join(f'<th scope="col">{c}</th>' for c in cols)
             + "</tr></thead><tbody>"
             + "".join(f'<tr><th scope="row">{a}</th><td data-l="{escape(cols[1])}">{b}</td><td data-l="{escape(cols[2])}">{c}</td></tr>'
                       for a, b, c in t["how_rows"])
             + "</tbody></table></div>")
    body = f"""<p class="crumbs"><a href="{root}vpn/">{t['back']}</a></p>
<h1>{t['h1']}</h1>
<p>{t['how1']}</p>
<p><b>{t['how_by']}</b></p>
{table}
{vpn_schemas.figures(lang, lang in build.RTL)}
<h2>{t['how_r_t'].rstrip(' :：:')}</h2>
{ul(x.format(web=web) for x in t['how_r'])}
<p>{k['pc_know_t']}</p>
{ul(t['how_know'])}
<h2>{t['leak_t']}</h2>
{ul(t['leak'])}
<h2>{t['set_t']}</h2>
{ul(t['set'])}
<h2>{t['rt_t']}</h2>
{ul(t['rt'])}
<p><a href="{root}vpn/">{t['back']} →</a></p>"""
    return page(lang, "vpn/technique/", t["title"], t["description"], body, up)


def country_page(st, lang, c, date, rights=({}, set(), None)):
    t = T[lang]
    cases, covered, _ = rights
    # The broadcaster column: only in the countries the scope checked, once the language has its texts.
    show_rights = c in covered and "r_col" in t
    shown = []
    path = f"vpn/pays/{c.lower()}/"
    up = up_to_root(lang, path)
    root = up + build.path(lang)
    n, total = st.count(c)
    rows, sport = [], None
    for k, v, tot in st.by_league(c):
        if st.leagues[k]["sport"] != sport:
            sport = st.leagues[k]["sport"]
            rows.append(f"<tr class=\"sport\"><th colspan=\"{4 if show_rights else 3}\" scope=\"colgroup\">{build.T[lang].get('sport_' + sport, sport.capitalize())}</th></tr>")
        best = st.best(c, k)
        bv, _ = st.count(best, k)
        alt = (f"{COUNTRIES['names'][lang][best]} ({bv}/{tot})" if bv > v else "–")
        under = (f"<span class=\"alt\">{t['c_better'].format(from_c=from_c(lang, best), n=bv, total=tot)}</span>"
                 if bv > v else "")
        case = cases.get((k, c)) if show_rights else None
        if case:
            shown.append(case["verifie"])
        rcell = rights_cell(case, t) if show_rights else ""
        if rcell:
            under += f"<span class=\"alt r\">{escape(t['r_under'].format(x=rcell))}</span>"
        rows.append(f"<tr><th scope=\"row\">{escape(league_name(st.leagues[k], lang))}{under}</th>"
                    f"<td class=\"num\">{v} / {tot}</td><td>{escape(alt)}</td>"
                    + (f"<td>{escape(rcell)}</td>" if show_rights else "") + "</tr>")
    open_, closed = st.channels(c)
    chips = lambda xs: "<ul class=\"chips\">" + "".join(f"<li>{escape(x)}</li>" for x in xs) + "</ul>"  # noqa: E731
    f = from_c(lang, c)
    lead = t["c_lead"].format(From_c=cap(f), n=num(n, lang), total=num(total, lang), pct=pct(n, total, lang))
    title = t["c_title"].format(from_c=f, From_c=cap(f))
    rhead = (f"<th scope=\"col\">{t['r_col'].format(in_c=IN_FR[c] if lang == 'fr' else vpn_texts.IN[lang][c], country=COUNTRIES['names'][lang][c])}</th>"
             if show_rights else "")
    oldest = min(shown, default=None)
    rfoot = (f"<p class=\"small\">{t['r_foot'].format(month=date_s(lang, int(oldest[:4]), int(oldest[5:7])))}</p>\n"
             if oldest else "")
    body = f"""<p class="crumbs"><a href="{root}vpn/">{t['back']}</a> › <a href="{root}vpn/pays/">{t['i_title']}</a></p>
<h1>{title}</h1>
<p>{lead}</p>
<div class="tbl leagues{' rights' if show_rights else ''}"><table><thead><tr><th scope="col">{t['c_comp']}</th><th scope="col">{t['c_visible']}</th><th scope="col">{t['c_best']}</th>{rhead}</tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
{rfoot}<p>{t['c_after']} <a href="{root}vpn/">{t['c_how']}</a></p>
<h2>{t['c_open_t'].format(from_c=f, From_c=cap(f))}</h2>
{chips(open_)}
<h2>{t['c_closed_t'].format(from_c=f, From_c=cap(f))}</h2>
{chips(closed)}
<p class="small">{t['c_foot'].format(date=date)}</p>"""
    return page(lang, path, title, lead, body, up)


def index_page(st, lang, date):
    t = T[lang]
    up = up_to_root(lang, "vpn/pays/")
    root = up + build.path(lang)
    rows = []
    for c in sorted(COUNTRIES["codes"], key=lambda c: -st.count(c)[0]):
        n, total = st.count(c)
        worst = min(st.by_league(c), key=lambda r: (r[1] / r[2]) if r[2] else 1)
        worst_s = f"{league_name(st.leagues[worst[0]], lang)} ({worst[1]}/{worst[2]})"
        colon = " : " if lang == "fr" else "：" if lang in ("ja", "zh-Hant") else ": "
        rows.append(f"<tr><th scope=\"row\"><a href=\"{c.lower()}/\">{escape(COUNTRIES['names'][lang][c])}</a>"
                    f"<span class=\"alt\">{escape(t['i_worst'] + colon + worst_s)}</span></th>"
                    f"<td class=\"num\">{num(n, lang)} / {num(total, lang)} ({pct(n, total, lang)})<span class=\"bar\" style=\"width:{pct(n, total) * 0.8:.0f}px\"></span></td>"
                    f"<td>{escape(worst_s)}</td></tr>")
    body = f"""<p class="crumbs"><a href="{root}vpn/">{t['back']}</a></p>
<h1>{t['i_title']}</h1>
<p>{t['i_lead']}</p>
<div class="tbl countries"><table><thead><tr><th scope="col">{t['i_country']}</th><th scope="col">{t['i_share']}</th><th scope="col">{t['i_worst']}</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p class="small">{t['c_foot'].format(date=date)}</p>"""
    return page(lang, "vpn/pays/", t["i_title"], t["i_lead"], body, up)


def main(feed_path, out, rights_path=None):
    feed = json.loads(Path(feed_path).read_text(encoding="utf-8"))
    st = Stats(feed)
    d = datetime.fromtimestamp(feed.get("generated", 0), timezone.utc)
    rights = load_rights(rights_path, d.date())
    written, urls = [], []

    def write(rel, html):
        p = out / rel / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")
        written.append(p)
        urls.append(f"{SITE}/{rel}/")

    for lang in VPN_LANGS:
        base = build.path(lang)
        day = date_s(lang, d.year, d.month, d.day)
        write(base + "vpn", guide(st, lang, "FR" if lang == "fr" else vpn_texts.HOME[lang]))
        write(base + "vpn/pays", index_page(st, lang, day))
        write(base + "vpn/technique", tech_page(lang))
        for c in COUNTRIES["codes"]:
            write(f"{base}vpn/pays/{c.lower()}", country_page(st, lang, c, day, rights))

    # Its own sitemap, added to robots.txt as matches.py does.
    (out / "sitemap-vpn.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    robots = out / "robots.txt"
    line = f"Sitemap: {SITE}/sitemap-vpn.xml\n"
    text = robots.read_text(encoding="utf-8") if robots.exists() else "User-agent: *\nAllow: /\n\n"
    if line not in text:
        robots.write_text(text.rstrip("\n") + "\n" + line, encoding="utf-8")
    return written


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--feed", required=True, type=Path, help="feed.json")
    ap.add_argument("--out", required=True, type=Path, help="the assembled site (vpn/ is written in it)")
    ap.add_argument("--rights", type=Path, help="the scope's rights file (default: the newest perimetre/droits/*.json)")
    a = ap.parse_args()
    print(f"vpn.py: {len(main(a.feed, a.out, a.rights))} pages in {a.out}, {len(VPN_LANGS)} languages")
