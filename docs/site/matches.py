"""Builds the match pages of ralenti.app from the crawler's match files, in French.

    python3 docs/site/matches.py --data backend/out/matches --out <Pages artifact folder> [--preview]

For each league folder in --data (one JSON file per match, plus index.json, newest first), it writes
/match/<league>/<slug>/index.html, the league page /match/<league>/index.html, the list of
competitions /match/index.html and sitemap-matches.xml, and adds that sitemap to robots.txt. A match
is published only when it is finished, its score comes from football-data.org, it has at least two
versions (one is enough when it completes a round), and no video title gives another score; a league
page lists only whole rounds, one after the other (see whole_rounds), under the round being played,
whole too, from current.json: its games to come say when, those played without a page say
"résumé bientôt";
--preview lifts the first two rules to try the layout on data without scores. The pages are written
at each publication, never committed.
"""
import argparse
import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

SITE = "https://ralenti.app"
PARIS = ZoneInfo("Europe/Paris")
HERE = "FR"  # the pages answer "where can I watch it from France"
# Our league key -> its French name and the article it takes ("la Ligue 1", "l’Eredivisie").
LEAGUES = {
    "ligue1": ("Ligue 1", "la "), "epl": ("Premier League", "la "), "laliga": ("Liga", "la "),
    "seriea": ("Serie A", "la "), "bundesliga": ("Bundesliga", "la "), "eredivisie": ("Eredivisie", "l’"),
    "ligaportugal": ("Liga Portugal", "la "), "brasileirao": ("Brasileirão", "le "),
    "ucl": ("Ligue des champions", "la "),
}


def league_names(league: str) -> tuple[str, str]:
    """The league's name and the same with its article: ("Eredivisie", "l’Eredivisie")."""
    name, article = LEAGUES.get(league, (league, ""))
    return name, article + name
FMT = {"short": "Les buts", "extended": "Le résumé", "condensed": "Le match condensé"}
LANG = {"fr": "français", "en": "anglais", "es": "espagnol", "pt": "portugais", "de": "allemand",
        "it": "italien", "nl": "néerlandais", "tr": "turc", "ar": "arabe", "th": "thaï", "vi": "vietnamien"}
COUNTRY = {
    "TH": "Thaïlande", "VN": "Vietnam", "KH": "Cambodge", "LA": "Laos", "MM": "Birmanie", "MY": "Malaisie",
    "FR": "France", "BE": "Belgique", "CH": "Suisse", "LU": "Luxembourg", "MC": "Monaco", "GB": "Royaume-Uni",
    "IE": "Irlande", "DE": "Allemagne", "AT": "Autriche", "ES": "Espagne", "PT": "Portugal", "IT": "Italie",
    "NL": "Pays-Bas", "TR": "Turquie", "US": "États-Unis", "CA": "Canada", "PR": "Porto Rico", "MX": "Mexique",
    "BR": "Brésil", "AR": "Argentine", "CL": "Chili", "CO": "Colombie", "PE": "Pérou", "UY": "Uruguay",
    "VE": "Venezuela", "EC": "Équateur", "BO": "Bolivie", "PY": "Paraguay", "CR": "Costa Rica",
    "DO": "République dominicaine", "GT": "Guatemala", "HN": "Honduras", "NI": "Nicaragua", "PA": "Panama",
    "SV": "Salvador", "AU": "Australie", "NZ": "Nouvelle-Zélande", "JP": "Japon", "SA": "Arabie saoudite",
    "AE": "Émirats arabes unis", "QA": "Qatar", "MA": "Maroc", "DZ": "Algérie", "TN": "Tunisie",
    "SN": "Sénégal", "CI": "Côte d’Ivoire", "CM": "Cameroun", "GG": "Guernesey", "JE": "Jersey",
    "IM": "île de Man", "GI": "Gibraltar", "IN": "Inde", "SG": "Singapour",
}
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
          "novembre", "décembre"]
SHORT_MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
DAYS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
# Not a date: Thai channels write "(6-12-69)" (day-month-Buddhist year), which holds "6-12" and "12-69".
SCORE_IN_TITLE = re.compile(r"(?<![\d/.:\-–])(\d{1,2})\s*(?:-|–|x|X)\s*(\d{1,2})(?![\d/.:])(?!\s*[-–]\s*\d)")


def is_season(a: int, b: int) -> bool:
    """"LALIGA 26-27" names a season, not a score: two years in a row, from 2015 on (no game ends 15-16)."""
    return a >= 15 and b == (a + 1) % 100

e = html.escape


# ---------- Facts from the data ----------

def plays_here(v: dict) -> bool:
    r = v.get("region")
    if not r:
        return True
    if "allowed" in r:
        return HERE in r["allowed"]
    return HERE not in r.get("blocked", [])


def where(v: dict) -> str:
    """Where a version plays, in a few words."""
    r = v.get("region")
    if not r:
        return "Partout"
    if "blocked" in r:
        names = [COUNTRY.get(c, c) for c in r["blocked"]]
        return "Partout sauf " + join(names) if len(names) <= 3 else f"Partout sauf {len(names)} pays"
    names = [COUNTRY.get(c, c) for c in r["allowed"]]
    if len(names) <= 3:
        return join(names)
    return f"{len(names)} pays ({', '.join(names[:3])}…)"


def join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " et " + items[-1]


def minutes(sec: int) -> str:
    return f"{max(1, round(sec / 60))} min"


def iso_duration(sec: int) -> str:
    return f"PT{sec // 60}M{sec % 60}S"


def when(iso: str) -> datetime:
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(PARIS)


def long_date(d: datetime) -> str:
    return f"{DAYS[d.weekday()]} {d.day}{'er' if d.day == 1 else ''} {MONTHS[d.month - 1]} {d.year}"


def kickoff(iso: str) -> str:
    """"mardi 2 décembre 2026 à 20 h 30", Paris time."""
    d = when(iso)
    return f"{long_date(d)} à {d.hour} h {d.minute:02d}"


def title_conflict(m: dict) -> str | None:
    """A video title that gives scores, none of them the match's (either order), or None.

    A title may also quote a score during the game ("LO PERDÍAN 3-0 | Aston Villa 3-3"): it agrees as
    long as the final score is among those it gives."""
    s = m.get("score")
    if not s:
        return None
    want = sorted([s["home"], s["away"]])
    for v in m["videos"]:
        found = [sorted([int(a), int(b)]) for a, b in SCORE_IN_TITLE.findall(v["title"])
                 if not is_season(int(a), int(b))]
        if found and want not in found:
            return v["title"]
    return None


def publishable(m: dict, preview: bool, min_channels: int = 1, min_versions: int = 2) -> str | None:
    """Why the match is held back, or None."""
    if len(m["videos"]) < min_versions:
        return f"moins de {min_versions} versions vérifiées"
    if len({v["channel"] for v in m["videos"]}) < min_channels:
        return f"moins de {min_channels} chaînes"
    if not preview:
        if m.get("status") != "FINISHED":
            return f"statut {m.get('status')}"
        if not m.get("score") or m["score"].get("source") != "football-data.org":
            return "pas de score football-data.org"
    conflict = title_conflict(m)
    return f"score contredit par « {conflict} »" if conflict else None


def best(videos: list[dict]) -> dict | None:
    """The version to show first from France: one that plays here, official, French, the summary."""
    here = [v for v in videos if plays_here(v)]
    rank = {"extended": 0, "condensed": 1, "short": 2}
    here.sort(key=lambda v: (not v.get("embed", True), v["lang"] != "fr", not v.get("official"),
                             rank.get(v["fmt"], 3), -v["dur"]))
    return here[0] if here else None


def summary(m: dict, name: str) -> str:
    """Two or three sentences built from the data, so each page says something of its own."""
    vids = m["videos"]
    channels = sorted({v["channel"] for v in vids})
    langs = [LANG.get(l, l) for l in dict.fromkeys(v["lang"] for v in vids)]
    longest = max(vids, key=lambda v: v["dur"])
    w = where(longest)
    long_txt = (f"La plus longue dure {minutes(longest['dur'])} ({e(longest['channel'])} ; où elle passe : "
                f"{e(w).lower() if w.startswith('Partout') else e(w)}). ")
    here = [v for v in vids if plays_here(v)]
    s = (f"Le résumé de {name} existe en {len(vids)} versions, publiées par {len(channels)} "
         f"chaîne{'s' if len(channels) > 1 else ''} en {join(langs)}. "
         f"{long_txt}")
    if here:
        s += (f"Depuis la France, {len(here)} version{'s' if len(here) > 1 else ''} "
              f"passe{'nt' if len(here) > 1 else ''} sans VPN.")
    else:
        s += "Depuis la France, aucune version ne passe sans VPN."
    return s


# ---------- Pages ----------

STYLE = """
@font-face { font-family: "Big Shoulders"; src: url(/assets/big_shoulders_extrabold.ttf) format("truetype"); font-weight: 800; font-display: swap; }
@font-face { font-family: "Barlow"; src: url(/assets/barlow_regular.ttf) format("truetype"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Barlow"; src: url(/assets/barlow_semibold.ttf) format("truetype"); font-weight: 600; font-display: swap; }
:root { color-scheme: dark; --bg: #0A1610; --panel: #15221B; --panel2: #1C2C23; --line: #26362D; --muted: #A7B3AC; --accent: #B6F000; --on-accent: #0A1610;
  --gutter: clamp(1.1rem, .6rem + 2.5vw, 2.5rem); --radius: clamp(12px, .5rem + .6vw, 18px); }
*, *::before, *::after { box-sizing: border-box; }
html { background: var(--bg); -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
body { margin: 0; color: #fff; font: 400 clamp(1rem, .94rem + .3vw, 1.125rem)/1.6 Barlow, system-ui, sans-serif; }
a { color: var(--accent); text-underline-offset: .18em; }
.wrap { max-width: 62rem; margin: 0 auto; padding: 0 max(var(--gutter), env(safe-area-inset-left)) 0 max(var(--gutter), env(safe-area-inset-right)); }
h1, h2 { font-family: "Big Shoulders", Impact, sans-serif; font-weight: 800; text-transform: uppercase; line-height: 1.02; margin: 0; text-wrap: balance; }
h1 { font-size: clamp(2.2rem, 1.4rem + 3.6vw, 3.8rem); }
h2 { font-size: clamp(1.5rem, 1.2rem + 1.4vw, 2.1rem); margin: 2.6rem 0 1rem; }
p { margin: 0 0 1rem; text-wrap: pretty; }
.muted { color: var(--muted); }
:focus-visible { outline: 3px solid var(--accent); outline-offset: 3px; border-radius: 6px; }
header { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: .9rem 0; }
.brand { display: flex; align-items: center; gap: .6rem; color: #fff; text-decoration: none; font: 800 1.7rem/1 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; }
.brand img { height: 1.8rem; width: auto; }
.crumbs { font-size: .9rem; color: var(--muted); margin: .6rem 0 1.2rem; }
.crumbs a { color: var(--muted); }
.score { font: 800 clamp(2.6rem, 1.8rem + 3.6vw, 4.4rem)/1 "Big Shoulders", Impact, sans-serif; color: var(--accent); margin: .6rem 0 .2rem; }
.sub { color: var(--muted); margin: .4rem 0 1.6rem; }
.here { background: var(--panel); border-radius: var(--radius); padding: clamp(1rem, .7rem + 1vw, 1.5rem); }
.here h2 { margin-top: 0; }
.player { position: relative; display: block; max-width: 46rem; aspect-ratio: 16 / 9; border-radius: calc(var(--radius) - 4px); overflow: hidden; background: #000; margin: .6rem 0 1rem; border: 0; padding: 0; width: 100%; cursor: pointer; }
.player img { width: 100%; height: 100%; object-fit: cover; display: block; }
.player span { position: absolute; inset: 0; margin: auto; width: 4.2rem; height: 4.2rem; border-radius: 50%; background: var(--accent); }
.player span::after { content: ""; position: absolute; left: 1.65rem; top: 1.25rem; border-style: solid; border-width: .85rem 0 .85rem 1.4rem; border-color: transparent transparent transparent var(--on-accent); }
.player iframe { width: 100%; height: 100%; border: 0; display: block; }
table { width: 100%; border-collapse: collapse; font-size: .95rem; }
th, td { text-align: left; padding: .65rem .5rem; border-bottom: 1px solid var(--line); vertical-align: top; }
th { color: var(--muted); font-weight: 600; font-size: .85rem; }
td.ok { color: var(--accent); white-space: nowrap; }
td.d { white-space: nowrap; }
td.no { color: var(--muted); white-space: nowrap; }
.tag { display: inline-block; font-size: .75rem; font-weight: 600; color: var(--on-accent); background: var(--accent); border-radius: 999px; padding: 0 .5rem; margin-left: .3rem; vertical-align: .1em; }
.t { color: var(--muted); font-size: .85rem; display: block; }
@media (max-width: 40rem) { thead { display: none; } tr { display: grid; grid-template-columns: 1fr auto; gap: 0 1rem; padding: .7rem 0; border-bottom: 1px solid var(--line); } td { border: 0; padding: .1rem 0; } td:first-child { grid-column: 1 / -1; } }
.cta { display: flex; flex-wrap: wrap; align-items: center; gap: .8rem 1.2rem; background: var(--panel2); border-radius: var(--radius); padding: 1.2rem 1.4rem; margin: 2.6rem 0 0; }
.btn { display: inline-flex; align-items: center; min-height: 2.9rem; background: var(--accent); color: var(--on-accent); font-weight: 600; padding: .6rem 1.3rem; border-radius: 999px; text-decoration: none; }
ul.games { list-style: none; padding: 0; margin: 0; display: grid; gap: .5rem; }
ul.games a { display: flex; justify-content: space-between; gap: 1rem; background: var(--panel); border-radius: 12px; padding: .8rem 1rem; color: #fff; text-decoration: none; }
ul.games a span { color: var(--muted); white-space: nowrap; }
ul.games .soon { display: flex; justify-content: space-between; gap: 1rem; border: 1px solid var(--panel); border-radius: 12px; padding: .8rem 1rem; color: var(--muted); }
ul.games .soon b { font-weight: 600; color: #fff; }
@media (max-width: 40rem) { ul.games .soon { flex-direction: column; gap: .15rem; } }
@media (max-width: 40rem) { ul.games a { flex-direction: column; gap: .15rem; } ul.games a span { white-space: normal; font-size: .9rem; } }
.rounds h2 { font-size: 1.5rem; margin: 1.8rem 0 .7rem; }
.clubs { margin: 1.2rem 0 .4rem; background: var(--panel); border-radius: 12px; padding: .7rem 1rem; }
.clubs summary { cursor: pointer; font-weight: 600; }
.clubs b { color: var(--accent); }
.clubs .acts { display: flex; gap: .5rem; margin: .8rem 0 .6rem; }
.clubs button { font: inherit; font-weight: 600; color: #fff; background: var(--panel2); border: 1px solid var(--line); border-radius: 999px; padding: .3rem .9rem; cursor: pointer; }
.clubs .boxes { display: grid; grid-template-columns: repeat(auto-fill, minmax(8.5rem, 1fr)); gap: .35rem 1rem; }
.clubs label { display: flex; gap: .5rem; align-items: center; cursor: pointer; }
.clubs input { accent-color: var(--accent); width: 1.1rem; height: 1.1rem; }
.none { color: var(--muted); }
[hidden] { display: none !important; }
@media (hover: hover) { ul.games a:hover { background: var(--panel2); } }
footer { color: var(--muted); font-size: .85rem; border-top: 1px solid var(--line); margin-top: 3rem; padding: 1.4rem 0 calc(2.4rem + env(safe-area-inset-bottom)); }
footer a { color: var(--muted); }
"""

# The player stays a picture until asked for: no YouTube request, no cookie, before a click.
PLAYER_JS = """
document.querySelectorAll("button.player").forEach(function (b) {
  b.addEventListener("click", function () {
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + b.dataset.id + "?autoplay=1&rel=0";
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen"; f.allowFullscreen = true;
    f.title = b.getAttribute("aria-label");
    var box = document.createElement("div"); box.className = "player"; box.appendChild(f);
    b.replaceWith(box);
  });
});
"""


def page(title: str, description: str, canonical: str, body: str, ld: list[dict]) -> str:
    ld_json = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
                      + "</script>\n" for x in ld)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#0A1610">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
{ld_json}<style>{STYLE}</style>
</head>
<body>
<div class="wrap">
<header><a class="brand" href="/"><img src="/assets/logo.svg" alt="" width="96" height="32">Ralenti</a><a href="/tv/">Ouvrir Ralenti</a></header>
{body}
<footer>Ralenti rassemble les vidéos que les ligues et les diffuseurs publient sur YouTube ; il n’en héberge aucune.
Données foot : <a href="https://www.football-data.org/">Football-Data.org</a>. · <a href="/">ralenti.app</a> · <a href="https://github.com/atchoupitchou/ralenti">code source</a></footer>
</div>
<script>{PLAYER_JS}</script>
</body>
</html>
"""


def match_page(m: dict, league: str, neighbours: list[dict], listed: bool = True) -> str:
    lname, the = league_names(league)
    home, away = m["home"]["name"], m["away"]["name"]
    name = f"{home} – {away}"
    d = when(m["date"])
    s = m.get("score")
    url = f"{SITE}/match/{league}/{m['slug']}/"
    vids = sorted(m["videos"], key=lambda v: (not plays_here(v), v["lang"] != "fr", -v["dur"]))
    top = best(m["videos"])
    here = [v for v in vids if plays_here(v)]
    day = f"{m['matchday']}e journée · " if m.get("matchday") else ""

    title = f"Résumé {name}" + (f" ({s['home']}-{s['away']})" if s else "") + f" · {lname} · Ralenti"
    desc = (f"Toutes les vidéos de {name}, {lname}, {long_date(d)} : {len(vids)} versions, leur langue, "
            f"leur durée, et celles qui passent en France.")

    if top:
        thumb = f"https://i.ytimg.com/vi/{top['id']}/hqdefault.jpg"
        label = f"{FMT.get(top['fmt'], 'Vidéo')} {name} · {top['channel']}"
        if top.get("embed", True):
            player = (f'<button class="player" type="button" data-id="{e(top["id"])}" aria-label="{e(label)}">'
                      f'<img src="{thumb}" alt="" width="480" height="360" loading="lazy"><span></span></button>')
        else:
            player = (f'<a class="player" href="https://www.youtube.com/watch?v={e(top["id"])}" aria-label="{e(label)}">'
                      f'<img src="{thumb}" alt="" width="480" height="360" loading="lazy"><span></span></a>')
        others = len(here) - 1
        here_html = (f'<section class="here"><h2>À voir depuis la France</h2>{player}'
                     f'<p><b>{e(FMT.get(top["fmt"], "Vidéo"))}</b> · {e(top["channel"])}'
                     f'{" <span class=tag>officiel</span>" if top.get("official") else ""} · {LANG.get(top["lang"], top["lang"])} · '
                     f'{minutes(top["dur"])}</p>'
                     + (f'<p class="muted">{others} autre{"s" if others > 1 else ""} version{"s" if others > 1 else ""} '
                        f'passe{"nt" if others > 1 else ""} aussi en France, dans le tableau ci-dessous.</p>' if others else "")
                     + "</section>")
    else:
        here_html = ('<section class="here"><h2>À voir depuis la France</h2><p>Aucune version de ce match ne passe en France '
                     'sans VPN. Les chaînes qui l’ont publié réservent leurs vidéos à leur pays. '
                     '<a href="/#vpn">À quoi sert un VPN ?</a></p></section>')

    rows = []
    for v in vids:
        ok = plays_here(v)
        rows.append(
            f'<tr><td><a href="https://www.youtube.com/watch?v={e(v["id"])}">{e(FMT.get(v["fmt"], "Vidéo"))}</a>'
            f' · {e(v["channel"])}{" <span class=tag>officiel</span>" if v.get("official") else ""}'
            f'<span class="t">{e(v["title"])}</span></td>'
            f'<td>{LANG.get(v["lang"], e(v["lang"]))}</td><td class="d">{minutes(v["dur"])}</td>'
            f'<td>{e(where(v))}</td><td class="{"ok" if ok else "no"}">{"Oui" if ok else "Non"}</td></tr>')
    checked = [v.get("region_checked") or m.get("checked") for v in vids]
    checked_on = datetime.fromtimestamp(min(c for c in checked if c), timezone.utc).astimezone(PARIS) if any(checked) else None

    near = "".join(
        f'<li><a href="/match/{league}/{n["slug"]}/">{e(n["home"]["name"])} – {e(n["away"]["name"])}'
        + (f' ({n["score"]["home"]}-{n["score"]["away"]})' if n.get("score") else "")
        + f'<span>{kickoff(n["date"])}</span></a></li>'
        for n in neighbours)

    crumb = f'<a href="/match/{league}/">{e(lname)}</a>' if listed else e(lname)
    body = f"""<nav class="crumbs"><a href="/">Ralenti</a> › <a href="/match/">Matchs</a> › {crumb} › {e(name)}</nav>
<h1>Résumé {e(name)}</h1>
{f'<p class="score">{s["home"]} – {s["away"]}</p>' if s else ''}
<p class="sub">{e(lname)} · {day}{kickoff(m["date"])}</p>
{here_html}
<h2>Toutes les versions ({len(vids)})</h2>
<p>{summary(m, e(name))}</p>
<table><thead><tr><th>Version</th><th>Langue</th><th>Durée</th><th>Où elle passe</th><th>En France</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
{f'<p class="muted" style="margin-top:.8rem;font-size:.85rem">Pays vérifiés le {long_date(checked_on)}. Une chaîne peut changer ses restrictions ou retirer une vidéo.</p>' if checked_on else ''}
<div class="cta"><span>Tous les résumés de {e(the)} sur ta télé, sans chercher chaîne par chaîne.</span><a class="btn" href="/">Découvrir Ralenti</a></div>
{f'<h2>{e(others_heading(m, league))}</h2><ul class="games">{near}</ul>' if near else ''}
<p style="margin-top:1.2rem"><a href="/match/{league}/">Tous les résumés de {e(the)}</a></p>"""

    event = {"@context": "https://schema.org", "@type": "SportsEvent", "name": name, "sport": "Football",
             "startDate": m["date"], "url": url, "eventStatus": "https://schema.org/EventScheduled",
             "homeTeam": {"@type": "SportsTeam", "name": home}, "awayTeam": {"@type": "SportsTeam", "name": away},
             "superEvent": {"@type": "SportsEvent", "name": lname}}
    ld = [event,
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Ralenti", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Matchs", "item": SITE + "/match/"}]
          + ([{"@type": "ListItem", "position": 3, "name": lname, "item": f"{SITE}/match/{league}/"}] if listed else [])
          + [{"@type": "ListItem", "position": 4 if listed else 3, "name": name, "item": url}]}]
    if top:
        ld.append({"@context": "https://schema.org", "@type": "VideoObject", "name": top["title"],
                   "description": f"{FMT.get(top['fmt'], 'Vidéo')} de {name} ({lname}), publié par {top['channel']}.",
                   "thumbnailUrl": f"https://i.ytimg.com/vi/{top['id']}/hqdefault.jpg",
                   "uploadDate": datetime.fromtimestamp(top["published"], timezone.utc).isoformat(),
                   "duration": iso_duration(top["dur"]),
                   "embedUrl": f"https://www.youtube.com/embed/{top['id']}"})
    return page(title, desc, url, body, ld)


STAGES = {"PLAYOFFS": "Barrages", "LAST_16": "Huitièmes de finale", "QUARTER_FINALS": "Quarts de finale",
          "SEMI_FINALS": "Demi-finales", "FINAL": "Finale"}


STAGES_OF = {"PLAYOFFS": "des barrages", "LAST_16": "des huitièmes de finale", "QUARTER_FINALS": "des quarts de finale",
             "SEMI_FINALS": "des demi-finales", "FINAL": "de la finale"}


def others_heading(m: dict, league: str) -> str:
    """"Les autres matchs de la 14e journée de Premier League", or of the stage, or of the week."""
    lname, the = league_names(league)
    of = ("d’" if lname[0] in "AEIOUÉ" else "de ") + lname
    r = m.get("round") or {}
    md = r.get("md") or m.get("matchday")
    nth = f"{md}{'re' if md == 1 else 'e'}" if md else ""
    if r.get("stage") in STAGES_OF:
        return f"Les autres matchs {STAGES_OF[r['stage']]} de {the}"
    if md:
        return f"Les autres matchs de la {nth} journée {of}"
    return f"Les autres matchs {of}, {round_label(m)[0].lower() + round_label(m)[1:]}"


def round_label(m: dict) -> str:
    """The group a game is listed under: its round, else the week it was played."""
    r = m.get("round") or {}
    stage = r.get("stage")
    md = r.get("md") or m.get("matchday")
    if stage in STAGES:
        return STAGES[stage]
    if stage == "LEAGUE_STAGE" and md:
        return f"Phase de ligue · Journée {md}"
    if md:
        return f"Journée {md}"
    d = when(m["date"])
    tuesday = d - timedelta(days=(d.weekday() - 1) % 7)  # weeks run Tuesday to Monday, as in the app
    return f"Semaine du {'1er' if tuesday.day == 1 else tuesday.day} {MONTHS[tuesday.month - 1]}"


CLUBS_JS = """(function () {
  var box = document.querySelector(".clubs"), list = document.querySelector(".rounds");
  if (!box || !list) return;
  var key = "ralenti.clubs." + box.dataset.league, all = [].slice.call(box.querySelectorAll("input"));
  var saved = null;
  try { saved = JSON.parse(localStorage.getItem(key)); } catch (e) {}
  if (Array.isArray(saved)) all.forEach(function (c) { c.checked = saved.indexOf(c.value) >= 0; });
  function apply(store) {
    var on = all.filter(function (c) { return c.checked; }).map(function (c) { return c.value; });
    var every = on.length === all.length;
    [].forEach.call(list.querySelectorAll("li"), function (li) {
      var t = li.dataset.t.split(" ");
      li.hidden = !every && on.indexOf(t[0]) < 0 && on.indexOf(t[1]) < 0;
    });
    [].forEach.call(list.querySelectorAll("section"), function (sec) {
      sec.hidden = !sec.querySelector("li:not([hidden])");
    });
    box.querySelector("summary b").textContent = every ? "toutes" : on.length ? on.length + " sur " + all.length : "aucune";
    document.querySelector(".none").hidden = !!list.querySelector("li:not([hidden])");
    if (store) try { every ? localStorage.removeItem(key) : localStorage.setItem(key, JSON.stringify(on)); } catch (e) {}
  }
  box.addEventListener("change", function () { apply(true); });
  box.querySelector(".all").onclick = function () { all.forEach(function (c) { c.checked = true; }); apply(true); };
  box.querySelector(".nothing").onclick = function () { all.forEach(function (c) { c.checked = false; }); apply(true); };
  box.hidden = false;
  apply(false);
})();"""


def whole_rounds(games: list[dict]) -> dict[str, list[dict]]:
    """The rounds a league page lists, newest first: every game of each, and no round skipped.

    A round counts as whole when it has as many games as half the clubs seen in the league
    (Ligue 1: 18 clubs, 9 games). The newest rounds still being played are left out until they
    are whole; going back, the list stops at the first round with a game missing. Games outside
    a numbered round (knockout stages, weeks) are listed as before, after nothing is cut."""
    numbered: dict[int, list[dict]] = {}
    other: dict[str, list[dict]] = {}
    for g in games:  # newest first
        r = g.get("round") or {}
        md = (r.get("md") or g.get("matchday")) if r.get("stage") in (None, "REGULAR_SEASON", "LEAGUE_STAGE") else None
        if md:
            numbered.setdefault(int(md), []).append(g)
        else:
            other.setdefault(round_label(g), []).append(g)
    clubs = {t["key"] for gs in numbered.values() for g in gs for t in (g["home"], g["away"])}
    size = len(clubs) // 2
    out: dict[str, list[dict]] = dict(other)
    started = False
    for md in sorted(numbered, reverse=True):
        gs = numbered[md]
        if len(gs) >= size:
            started = True
            out[round_label(gs[0])] = sorted(gs, key=lambda g: g["date"])
        elif started:
            break
    return out


def current_label(current: list[dict]) -> str:
    """"Journée 14 · à venir" before its first game, "Journée 14 · en cours" after."""
    started = any(c["status"] not in ("SCHEDULED", "TIMED") for c in current)
    return f'{round_label(current[0])} · {"en cours" if started else "à venir"}'


SOON = {"FINISHED": "résumé bientôt", "IN_PLAY": "en cours", "PAUSED": "en cours", "POSTPONED": "reporté",
        "SUSPENDED": "interrompu", "CANCELLED": "annulé"}


def current_section(league: str, current: list[dict], games: list[dict]) -> str:
    """The round being played, whole: games with a page link to it; the others say when, or why not yet."""
    if not current:
        return ""
    pages = {g["slug"]: g for g in games}
    rows = []
    for c in current:
        g = pages.get(c["slug"])
        if g:
            rows.append(f'<li data-t="{e(g["home"]["key"])} {e(g["away"]["key"])}"><a href="/match/{league}/{g["slug"]}/">'
                        f'{e(g["home"]["name"])} – {e(g["away"]["name"])}'
                        + (f' ({g["score"]["home"]}-{g["score"]["away"]})' if g.get("score") else "")
                        + f'<span>{kickoff(g["date"])} · {len(g["videos"])} versions</span></a></li>')
        else:
            state = SOON.get(c["status"], "à venir")
            score = f' ({c["score"]["home"]}-{c["score"]["away"]})' if c.get("score") else ""
            rows.append(f'<li data-t="{e(c["home"]["key"])} {e(c["away"]["key"])}"><div class="soon">'
                        f'<b>{e(c["home"]["name"])} – {e(c["away"]["name"])}{score}</b>'
                        f'<span>{kickoff(c["date"])} · {state}</span></div></li>')
    return f'<section><h2>{e(current_label(current))}</h2><ul class="games">{"".join(rows)}</ul></section>'


def league_page(league: str, games: list[dict], current: list[dict] | None = None) -> str:
    lname, the = league_names(league)
    url = f"{SITE}/match/{league}/"
    rounds = whole_rounds(games)
    now_label = round_label(current[0]) if current else None
    rounds.pop(now_label, None)  # shown whole, with what is still to come, in the section on top

    def item(g: dict) -> str:
        return (f'<li data-t="{e(g["home"]["key"])} {e(g["away"]["key"])}"><a href="/match/{league}/{g["slug"]}/">'
                f'{e(g["home"]["name"])} – {e(g["away"]["name"])}'
                + (f' ({g["score"]["home"]}-{g["score"]["away"]})' if g.get("score") else "")
                + f'<span>{kickoff(g["date"])} · {len(g["videos"])} versions</span></a></li>')
    sections = current_section(league, current or [], games) + "".join(f'<section><h2>{e(label)}</h2><ul class="games">{"".join(item(g) for g in gs)}</ul></section>'
                       for label, gs in rounds.items())
    clubs = sorted({(t["key"], t["name"]) for g in games for t in (g["home"], g["away"])}, key=lambda c: c[1])
    picker = (f'<details class="clubs" data-league="{e(league)}" hidden><summary>Équipes : <b>toutes</b></summary>'
              '<div class="acts"><button type="button" class="all">Toutes</button>'
              '<button type="button" class="nothing">Aucune</button></div><div class="boxes">'
              + "".join(f'<label><input type="checkbox" value="{e(k)}" checked> {e(n)}</label>' for k, n in clubs)
              + "</div></details>")
    body = f"""<nav class="crumbs"><a href="/">Ralenti</a> › <a href="/match/">Matchs</a> › {e(lname)}</nav>
<h1>Résumés de {e(the)}</h1>
<p class="sub">Chaque match, toutes ses versions vidéo, et celles qui passent en France.</p>
{picker}
<div class="rounds">{sections}</div>
<p class="none" hidden>Aucune équipe choisie pour {e(the)}.</p>
<div class="cta"><span>Tous ces résumés sur ta télé, dans l’ordre de tes ligues.</span><a class="btn" href="/">Découvrir Ralenti</a></div>
<script>{CLUBS_JS}</script>"""
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Ralenti", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Matchs", "item": SITE + "/match/"},
        {"@type": "ListItem", "position": 3, "name": lname, "item": url}]}]
    return page(f"Résumés de {the} : toutes les vidéos de chaque match · Ralenti",
                f"Les résumés de chaque match de {the}, avec toutes leurs versions et celles qui passent en France.",
                url, body, ld)


def index_page(leagues: list[tuple[str, dict[str, list[dict]]]]) -> str:
    """ralenti.app/match/: each competition, its last round listed and how many games."""
    def item(league: str, rounds: dict[str, list[dict]]) -> str:
        lname, _ = league_names(league)
        n = sum(1 for gs in rounds.values() for g in gs if g.get("videos"))  # games with a page
        last = next(iter(rounds))
        return (f'<li><a href="/match/{league}/">{e(lname)}<span>{n} matchs · {e(last)}</span></a></li>')
    body = f"""<nav class="crumbs"><a href="/">Ralenti</a> › Matchs</nav>
<h1>Les résumés, match par match</h1>
<p class="sub">Chaque compétition, chaque journée, toutes les versions vidéo de chaque match, et celles qui passent en France.</p>
<ul class="games">{"".join(item(lg, r) for lg, r in leagues)}</ul>
<div class="cta"><span>Tous ces résumés sur ta télé, dans l’ordre de tes ligues.</span><a class="btn" href="/">Découvrir Ralenti</a></div>"""
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Ralenti", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Matchs", "item": SITE + "/match/"}]}]
    return page("Les résumés de foot, match par match · Ralenti",
                "Ligue 1, Premier League, Liga, Ligue des champions… chaque match avec toutes ses versions vidéo, "
                "et celles qui passent en France.", SITE + "/match/", body, ld)


# ---------- Build ----------

def build(data: Path, out: Path, preview: bool, min_channels: int = 1) -> int:
    urls = []
    written = 0
    shown: list[tuple[str, dict]] = []
    for folder in sorted(p for p in data.iterdir() if p.is_dir()):
        league = folder.name
        index_file = folder / "index.json"
        index = json.loads(index_file.read_text(encoding="utf-8")) if index_file.exists() else []
        games, thin = [], []
        for g in index:
            m = json.loads((folder / f"{g['slug']}.json").read_text(encoding="utf-8"))
            m["videos"] = [v for v in m["videos"] if v.get("dur")]  # not enriched yet: countries unknown
            why = publishable(m, preview, min_channels, min_versions=1)
            if why:
                print(f"  {league}/{g['slug']}: mis de côté ({why})", file=sys.stderr)
                continue
            (thin if len(m["videos"]) < 2 else games).append((g, m))
        # A game with one version only gets a page when it fills a round that is otherwise whole:
        # a round with a hole in it is never shown.
        if thin:
            whole = {id(x) for gs in whole_rounds([m for _, m in games + thin]).values() for x in gs}
            for g, m in thin:
                if id(m) in whole:
                    games.append((g, m))
                else:
                    print(f"  {league}/{g['slug']}: mis de côté (une seule version)", file=sys.stderr)
            games.sort(key=lambda gm: gm[1]["date"], reverse=True)
        listed = [g for g, _ in games]
        cur_file = folder / "current.json"
        current = json.loads(cur_file.read_text(encoding="utf-8")) if cur_file.exists() else []
        has_page = bool((listed and whole_rounds([m for _, m in games])) or current)
        for i, (g, m) in enumerate(games):
            here = round_label(m)
            near = sorted((o for _, o in games if o is not m and round_label(o) == here), key=lambda o: o["date"])
            target = out / "match" / league / m["slug"] / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(match_page(m, league, near, has_page), encoding="utf-8")
            urls.append((f"{SITE}/match/{league}/{m['slug']}/", m.get("checked")))
            written += 1
        # A league page only once it has a whole round to show (see whole_rounds).
        if has_page:
            (out / "match" / league).mkdir(parents=True, exist_ok=True)
            (out / "match" / league / "index.html").write_text(league_page(league, [m for _, m in games], current),
                                                                encoding="utf-8")
            urls.insert(0, (f"{SITE}/match/{league}/", max(((m.get("checked") or 0) for _, m in games), default=0) or None))
            shown.append((league, ({current_label(current): current} if current else {})
                           | whole_rounds([m for _, m in games])))
    if shown:
        order = list(LEAGUES)
        shown.sort(key=lambda x: order.index(x[0]) if x[0] in order else len(order))
        (out / "match" / "index.html").write_text(index_page(shown), encoding="utf-8")
        urls.insert(0, (f"{SITE}/match/", None))
    if urls:
        lines = []
        for loc, ts in urls:
            mod = f"<lastmod>{datetime.fromtimestamp(ts, timezone.utc).date().isoformat()}</lastmod>" if ts else ""
            lines.append(f"  <url><loc>{loc}</loc>{mod}</url>")
        (out / "sitemap-matches.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(lines) + "\n</urlset>\n", encoding="utf-8")
        robots = out / "robots.txt"
        line = f"Sitemap: {SITE}/sitemap-matches.xml\n"
        text = robots.read_text(encoding="utf-8") if robots.exists() else "User-agent: *\nAllow: /\n\n"
        if line not in text:
            robots.write_text(text.rstrip("\n") + "\n" + line, encoding="utf-8")
    return written


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--preview", action="store_true", help="publish matches without a football-data.org score")
    ap.add_argument("--min-channels", type=int, default=1, help="channels a match needs to be published")
    a = ap.parse_args()
    print(f"{build(a.data, a.out, a.preview, a.min_channels)} pages de match")
