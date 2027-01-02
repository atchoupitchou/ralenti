"""Builds the match pages of ralenti.app from the crawler's match files, in French and in English.

    python3 docs/site/matches.py --data backend/out/matches --out <Pages artifact folder> [--preview]

For each league folder in --data (one JSON file per match, plus index.json, newest first), it writes
/match/<league>/<slug>/index.html, the league page /match/<league>/index.html, the list of
competitions /match/index.html and sitemap-matches.xml, and adds that sitemap to robots.txt; the same
in English under /en/match/, with sitemap-matches-en.xml (LANGS, set_lang). A match
is published only when it is finished, its score comes from a sure source (SCORE_SOURCES), it has at least two
versions (one is enough when it completes a round), and no video title gives another score; a league
page lists only whole rounds, one after the other (see whole_rounds), under the round being played,
whole too, from current.json: its games to come say when, those played without a page say
"résumé bientôt";
--preview lifts the first two rules to try the layout on data without scores. The pages are written
at each publication, never committed.

Traditional Chinese (/zh-hant/match/) is online since 21 Dec 2026 (ZH_HANT_PAGES below; False takes it out again).
Indonesian (/id/match/) is online since 26 Dec 2026 (ID_PAGES below; False takes it out again; --id or ID_PAGES=1 in
the environment then builds it for a preview).
"""
import argparse
import html
import json
import os
import re
import sys
import time
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sitebar  # noqa: E402  the site's bar, one source with the install site (web)
import sitefoot  # noqa: E402  the site's foot, the same on every page (web)
import theme  # noqa: E402  the two themes, dark and light: the head script, and the colours the bar carries (web)
import match_texts  # noqa: E402  the texts of every language but French
from standings_texts import STANDINGS as STANDINGS_TEXTS  # noqa: E402  the standings block's words, French too
import build as site_build  # noqa: E402  the install site (web's): the competitions' groups and their names
from nation_names import nation_name  # noqa: E402  national teams in the page's language
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from highlights.catalog import LEAGUES as APP_LEAGUES  # noqa: E402  every competition the app follows
from highlights.alt_names import names_for  # noqa: E402  the clubs' other names, for the finder
from highlights import badges as club_badges  # noqa: E402  the clubs' badges (scope's table), for « Les grands clubs »
import suggest  # noqa: E402  the translation suggestions' line and form (web), not on French pages

# The right-to-left mirror of a style sheet is the same for the same text, and a build asked for it 122,268 times
# for 53 different texts: more than half of its time (forge's profile, 23 Dec 2026). One answer per text, kept for
# the build, in web's three modules as well; the pages come out the same to the character.
import functools  # noqa: E402
sitebar._mirror = sitefoot._mirror = suggest._mirror = functools.lru_cache(maxsize=None)(sitebar._mirror)
from team_texts import TT  # noqa: E402  the team pages' texts, every language
import eta_texts as ETA  # noqa: E402  « en français : tous les matchs, …, par DAZN » (UX, 17 Dec 2026)
import cup_texts as CUP  # noqa: E402  the national cups: names, rounds, words (ux/maquettes/coupes)
import nba as NBA  # noqa: E402  the NBA: nights, franchises, standings (UX, 16 Dec 2026)
import title_texts as TITLE  # noqa: E402  the league pages' title and description: the last round played
import mma_texts as MMA  # noqa: E402  MMA: weight classes, results, the nights' words (ux/maquettes/mma)

# The language being written, set by set_lang() for each pass of build(): "fr" under /match/, "en" under
# /en/match/ (the same slugs). French pages answer "where can I watch it from France"; English ones say
# where each version plays, and a small script adds "plays in your country" (geo.ralenti.app).
TEXTS = match_texts.TEXTS
# Traditional Chinese (zh-Hant, /zh-hant/) is online (the user, 21 Dec 2026: « Oui, tout, VPN chinois »), not read by a
# native reader yet. False closes it again: it is not built, and the other languages' pages do not name it (hreflang,
# the bar's menu, the sitemaps); --zh-hant or ZH_HANT_PAGES=1 then builds it for a preview.
ZH_HANT_PAGES = True
# Indonesian (id, /id/) is online (the user, 26 Dec 2026: « site web, /match, /web et /tv en indonésien aujourd'hui »),
# not read by a native reader yet. False closes it again, as for Chinese; --id or ID_PAGES=1 then builds it for a preview.
ID_PAGES = True
HELD = {"zh-hant", "id"}  # the languages TEXTS has that are not built


def site_langs(zh_hant: bool = False, indonesian: bool = False) -> tuple:
    return ("fr",) + tuple(l for l in TEXTS if l not in HELD or (l == "zh-hant" and zh_hant) or (l == "id" and indonesian))


LANGS = site_langs(ZH_HANT_PAGES or os.environ.get("ZH_HANT_PAGES") == "1", ID_PAGES or os.environ.get("ID_PAGES") == "1")


def enable_zh_hant() -> None:
    """Builds /zh-hant/ too, and names it on the other languages' pages (--zh-hant)."""
    global LANGS
    LANGS = site_langs(True, "id" in LANGS)


def enable_id() -> None:
    """Builds /id/ too, and names it on the other languages' pages (--id)."""
    global LANGS
    LANGS = site_langs("zh-hant" in LANGS, True)


L = "fr"


def set_lang(lang: str) -> None:
    global L
    L = lang


def explore() -> str:
    """/match/'s name in the breadcrumbs: the bar's first link (« Explorer », the user, 11 Dec 2026), from sitebar.py."""
    return sitebar.T[bar_code(L)][0]


def bar_code(lang: str) -> str:
    """The language's code for the site's bar and hreflang ("pt-BR" for the folder "pt-br")."""
    return "fr" if lang == "fr" else TEXTS[lang]["html_lang"]


def city_name(city: str) -> str:
    """A stadium's city (given in French) in the page's language; English names for the scripts
    without a table of their own (ja, th, el: the stadiums' names are in Latin letters too)."""
    return TEXTS[L].get("cities", TEXTS["en"]["cities"]).get(city, TEXTS["en"]["cities"].get(city, city))


def T(key: str, **kw) -> str:
    """A text of the page's language (not French), filled with kw."""
    v = TEXTS[L][key]
    v = v.format(**kw) if kw else v
    for a, b in TEXTS[L].get("contract", []):  # "de el Brasileirão" -> "del Brasileirão"
        v = v.replace(a, b)
    return v


def lang_in(name: str) -> str:
    """A language's name inside a sentence: lower case where the language writes it so (Greek « στα αγγλικά »)."""
    return name.lower() if L != "fr" and TEXTS[L].get("lang_lower") else name


def colon() -> str:
    """« : » between a label and what it names, outside French: « ： » where the language writes it so."""
    return TEXTS[L].get("colon", ": ")


def lower(text: str) -> str:
    """The first letter lowered, inside a sentence; German keeps its nouns' capital."""
    return text if TEXTS[L].get("keep_case") else text[0].lower() + text[1:]


def plural(key: str, n: int, **kw) -> str:
    forms = TEXTS[L][key]
    if len(forms) == 4:  # Arabic: 1, 2, 3 to 10, 11 and more
        form = forms[0 if n == 1 else 1 if n == 2 else 2 if 3 <= n % 100 <= 10 else 3]
    else:
        form = forms[0] if n == 1 else forms[1]
    return form.format(n=n, **kw)


def sides(g: dict, league: str = "") -> tuple[str, str]:
    """Which team is written first. The NBA writes the visitor first, « Lakers @ Timberwolves », as its thumbnails
    do: the other way round reads as the fixture upside down (the user, 17 Dec 2026). Football keeps home – away.
    The pages' addresses do not change."""
    return ("away", "home") if (league or g.get("league")) == "nba" else ("home", "away")


def vs(g: dict, league: str = "") -> str:
    """« Rennes – Monaco », « Lakers @ Timberwolves »."""
    a, b = sides(g, league)
    if (league or g.get("league")) in MMA.LEAGUES:  # the sport's own word, in every language (UX, 19 Dec 2026)
        return f'{g[a]["name"]} vs {g[b]["name"]}'
    return f'{g[a]["name"]}{" @ " if a == "away" else " – "}{g[b]["name"]}'


def score(h, a, sep: str = "-") -> str:
    """« 0-2 », each number by its team: right to left, a mark on each side of the separator, else the digits
    and the hyphen make one left-to-right run and the home team's goals land by the away team (UX, 11 Dec 2026)."""
    return f"{h}\u200f{sep}\u200f{a}" if rtl() else f"{h}{sep}{a}"


def rtl() -> bool:
    return L != "fr" and TEXTS[L].get("dir") == "rtl"


def isolate(data):
    """Right to left, the Latin names (teams, stadiums, referees, channels, titles) between U+2068 and U+2069,
    so that « Tottenham – Arsenal » keeps its order inside an Arabic sentence (bidiName in the web app)."""
    if isinstance(data, list):
        return [isolate(x) for x in data]
    if isinstance(data, dict):
        return {k: ("\u2068" + v + "\u2069" if k in ("name", "referee", "channel", "title") and isinstance(v, str)
                    and v and v[0] != "\u2068" else isolate(v)) for k, v in data.items()}
    return data


def load(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    return isolate(data) if rtl() else data


def P() -> str:
    """The path before /match/ for the page being written: "" in French, "/en" in English."""
    return "" if L == "fr" else "/" + L


def home() -> str:
    return "/" if L == "fr" else TEXTS[L]["home"]

SITE = "https://ralenti.app"
PARIS = ZoneInfo("Europe/Paris")
HERE = "FR"  # the pages answer "where can I watch it from France"
# Our league key -> its French name and the article it takes ("la Ligue 1", "l’Eredivisie").
LEAGUES = {
    "ligue1": ("Ligue 1", "la "), "epl": ("Premier League", "la "), "laliga": ("Liga", "la "),
    "seriea": ("Serie A", "la "), "bundesliga": ("Bundesliga", "la "), "eredivisie": ("Eredivisie", "l’"),
    "ligaportugal": ("Liga Portugal", "la "), "brasileirao": ("Brasileirão", "le "),
    "ucl": ("Ligue des champions", "la "), "uel": ("Ligue Europa", "la "), "uecl": ("Ligue Conférence", "la "),
    "unl": ("Ligue des nations", "la "), "superlig": ("Süper Lig", "la "), "mls": ("MLS", "la "),
    "saudi": ("Saudi Pro League", "la "), "j1": ("J1 League", "la "), "idsl": ("BRI Super League", "la "), "championship": ("Championship", "le "), "scotprem": ("Premiership écossaise", "la "), "nba": ("NBA", "la "),
    **CUP.FR_NAMES,
}
# Where each competition's scores come from (backend/highlights/matches.py): a match is published only with one of these,
# and its pages name it at the foot (football-data.org's terms ask for it on theirs).
SCORE_SOURCES = {"football-data.org": ("Football-Data.org", "https://www.football-data.org/"),
                 "uefa.com": ("UEFA", "https://www.uefa.com/"), "mlssoccer.com": ("MLS", "https://www.mlssoccer.com/"),
                 "spl.com.sa": ("Saudi Pro League", "https://www.spl.com.sa/"),
                 "j-league.or.jp": ("J.League", "https://data.j-league.or.jp/"),
                 "ileague.id": ("I.League", "https://ileague.id/"),
                 "fixturedownload.com": ("Fixture Download", "https://fixturedownload.com/"), "tff.org": ("TFF", "https://www.tff.org/"),
                 "balldontlie.io": ("balldontlie", "https://www.balldontlie.io/"),
                 "wikipedia.org": ("Wikipedia (CC BY-SA)", "https://en.wikipedia.org/")}
LEAGUE_SOURCE = {"uel": "uefa.com", "uecl": "uefa.com", "unl": "uefa.com", "mls": "mlssoccer.com", "saudi": "spl.com.sa",
                 "j1": "j-league.or.jp", "idsl": "ileague.id", "scotprem": "fixturedownload.com", "superlig": "tff.org", "nba": "balldontlie.io",
                 **{cup: "wikipedia.org" for cup in CUP.CUPS}, **{lg: "wikipedia.org" for lg in MMA.LEAGUES}}  # else football-data.org
CREDIT: list[str] = []  # the leagues of the page being written (none: every source, as on the hub and the team pages)


def credit() -> str:
    """The data sources' links for the page being written: its league's, else all of them."""
    keys = [LEAGUE_SOURCE.get(lg, "football-data.org") for lg in CREDIT] or list(SCORE_SOURCES)
    if CREDIT == ["ucl"]:
        keys.append("uefa.com")  # stadium and scorers
    return ", ".join(f'<a href="{SCORE_SOURCES[k][1]}">{SCORE_SOURCES[k][0]}</a>' for k in dict.fromkeys(keys))


def de(the: str) -> str:
    """"de" before a league with its article: "du Brasileirão", "de la Liga", "de l’Eredivisie"."""
    for art, out in (("le ", "du "), ("les ", "des ")):
        if the.startswith(art):
            return out + the[len(art):]
    return "de " + the


def league_names(league: str) -> tuple[str, str]:
    """The league's name and the same with its article: ("Eredivisie", "l’Eredivisie"), in English
    ("Eredivisie", "the Eredivisie")."""
    if league in MMA.LEAGUES:
        return MMA.TEXTS[L]["names"][league]
    if L != "fr":
        if league in CUP.CUPS:
            return CUP.NAMES[L][league]
        return NBA.NAMES[L] if league == "nba" else TEXTS[L]["leagues"].get(league, (league, league))
    name, article = LEAGUES.get(league, (league, ""))
    return name, article + name
FMT_FR = {"short": "Les buts", "extended": "Le résumé", "condensed": "Le match condensé",
          "hl_short": "Le résumé court", "hl_long": "Le résumé long"}
LANG_FR = {"fr": "français", "en": "anglais", "es": "espagnol", "pt": "portugais", "de": "allemand",
           "it": "italien", "nl": "néerlandais", "tr": "turc", "ar": "arabe", "th": "thaï", "vi": "vietnamien", "el": "grec", "id": "indonésien", "ja": "japonais",
           "zh": "chinois"}


class _ByLang(dict):
    """A table read in the page's language: FMT.get("short") is "Les buts", or "Goals" in English."""
    def __init__(self, fr: dict, key: str):
        super().__init__()
        self.fr, self.key = fr, key

    def _t(self) -> dict:
        return self.fr if L == "fr" else TEXTS[L][self.key]

    def get(self, k, default=None):
        return self._t().get(k, default)

    def __getitem__(self, k):
        return self._t()[k]

    def __contains__(self, k):
        return k in self._t()


FMT = _ByLang(FMT_FR, "fmt")
NO_GOALS = {"nba"}  # the leagues of the other sports: basketball, rugby, tennis
LONG_FROM = 10 * 60


def fmt_name(v: dict, league: str = "") -> str:
    """A version's name. Football: « Les buts », « Le résumé », « Le match condensé », from its format.
    The other sports have no goals to show: « Le résumé court » under ten minutes, « Le résumé long »
    from ten, and « Le match condensé » stays (the user, 17 Dec 2026)."""
    f = v.get("fmt")
    if league in MMA.LEAGUES and f == "full":  # « Le combat entier », MMA's own (the user, 19 Dec 2026)
        return MMA.TEXTS[L]["full"]
    if (league in NO_GOALS and f != "condensed") or league in MMA.LEAGUES:
        # On the minute the page shows (minutes()), so that the word and the length never disagree (UX).
        short = round(v["dur"] / 60) < LONG_FROM // 60 if v.get("dur") else f == "short"
        return FMT["hl_short" if short else "hl_long"]
    return FMT.get(f, "Vidéo" if L == "fr" else T("video"))
LANG = _ByLang(LANG_FR, "lang")
COUNTRY = {
    "TH": "Thaïlande", "VN": "Vietnam", "KH": "Cambodge", "LA": "Laos", "MM": "Birmanie", "MY": "Malaisie",
    "FR": "France", "BE": "Belgique", "GR": "Grèce", "CH": "Suisse", "LU": "Luxembourg", "MC": "Monaco", "GB": "Royaume-Uni",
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


def short_month(d: datetime) -> str:
    return SHORT_MONTHS[d.month - 1] if L == "fr" else TEXTS[L]["months_short"][d.month - 1]


def day_name(d: datetime) -> str:
    return DAYS[d.weekday()] if L == "fr" else TEXTS[L]["days"][d.weekday()]


def day_short(d: datetime) -> str:
    return WEEKDAYS_SHORT[d.weekday()] if L == "fr" else TEXTS[L]["days_short"][d.weekday()]


def day_mon(d: datetime) -> str:
    """"9 déc.", "9 Dec"."""
    return f"{d.day} {SHORT_MONTHS[d.month - 1]}" if L == "fr" else T("day_mon", d=d.day, mon=short_month(d))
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


def everywhere(v: dict) -> bool:
    r = v.get("region")
    return not r or not (r.get("allowed") or r.get("blocked"))


def region_attr(v: dict) -> str:
    """For the "plays in your country" script: "" (everywhere), "a GB IE" (only there), "b FR" (not there)."""
    r = v.get("region") or {}
    if r.get("allowed"):
        return "a " + " ".join(r["allowed"])
    if r.get("blocked"):
        return "b " + " ".join(r["blocked"])
    return ""


# The countries' names in each language but French, from ICU (country_names.json, made with Node's
# Intl.DisplayNames): flags need an emoji font that Windows and many Linux lack (UX).
COUNTRY_NAMES = json.loads((Path(__file__).resolve().parent / "country_names.json").read_text(encoding="utf-8"))


def places(codes: list[str]) -> list[list[str]]:
    """The countries' names, in units: a country with its territories is one unit ("the US and its
    territories"; or ["the UK", "Ireland", "the Channel Islands"], said in the list), the others one each."""
    cs, out = list(dict.fromkeys(codes)), []
    for need, extra, label in TEXTS[L].get("country_groups", []):
        if set(need) <= set(cs) and set(extra) & set(cs):
            out.append(list(label) if isinstance(label, (list, tuple)) else [label])
            cs = [c for c in cs if c not in need and c not in extra]
    names = COUNTRY_NAMES.get(L, COUNTRY_NAMES["en"])
    fix = TEXTS[L].get("country_fix", {})
    return out + [[n] for n in sorted((fix.get(c) or names.get(c, c) for c in cs),
                                      key=lambda n: sort_name(n))]


def where_parts(v: dict) -> tuple[str, str]:
    """(the words, the whole list when the words cut it short) of where a version plays."""
    r = v.get("region")
    if everywhere(v):
        return T("everywhere"), ""
    key = "all_but" if r.get("blocked") else "plays_in"
    units = places(r.get("blocked") or r["allowed"])
    ps = [n for u in units for n in u]
    whole = join(ps)
    if len(units) <= 4:  # « and 1 more » would hide one name for nothing
        return T(key, places=whole), ""
    if len(units) <= 6:
        shown = [n for u in units[:3] for n in u]
        return T(key, places=T("more", list=TEXTS[L].get("sep", ", ").join(shown), n=len(ps) - len(shown))), whole
    n = key + "_n"  # Arabic counts its countries in four forms (« 9 بلدان », « 28 بلدًا »)
    return (plural(n, len(ps)) if isinstance(TEXTS[L][n], tuple) else T(n, n=len(ps))), whole


def where_cell(v: dict, here: bool) -> str:
    """« Où elle passe », with « ✓ Passe en France » in green when it plays here: the mark alone when France
    is the one country, else under the list (UX, 15 Dec 2026: no country said twice)."""
    if not here:
        return where_html(v)
    mark = "<span class=pok>✓ Passe en France</span>"
    return mark if (v.get("region") or {}).get("allowed") == ["FR"] else where_html(v) + mark


def where_html(v: dict) -> str:
    """The table's cell: the words, and the whole list in a title when they cut it short."""
    text, whole = where_parts(v) if L != "fr" else (where(v), "")
    return f'<span title="{e(whole)}">{e(text)}</span>' if whole else e(text)


def where(v: dict) -> str:
    """Where a version plays, in a few words."""
    if L != "fr":
        return where_parts(v)[0]
    r = v.get("region")
    if not r:
        return "Partout"
    fr_names = COUNTRY_NAMES.get("fr", {})  # every country by its name, never its code (UX, 20 Dec 2026)
    if "blocked" in r:
        names = [COUNTRY.get(c) or fr_names.get(c, c) for c in r["blocked"]]
        return "Partout sauf " + join(names) if len(names) <= 3 else f"Partout sauf {len(names)} pays"
    names = [COUNTRY.get(c) or fr_names.get(c, c) for c in r["allowed"]]
    if len(names) <= 3:
        return join(names)
    names.sort(key=lambda n: (n != "France", sort_name(n)))  # France first, then the alphabet
    return f"{len(names)} pays ({', '.join(names[:3])}…)"


def join(items: list[str]) -> str:
    sep = ", " if L == "fr" else TEXTS[L].get("sep", ", ")
    return items[0] if len(items) == 1 else sep.join(items[:-1]) + (" et " if L == "fr" else T("and")) + items[-1]


def minutes(sec: int) -> str:
    n = max(1, round(sec / 60))
    return f"{n} min" if L == "fr" else T("min", n=n)


def iso_duration(sec: int) -> str:
    return f"PT{sec // 60}M{sec % 60}S"


def tz():
    """Paris time in French, UTC (said so) in English."""
    return PARIS if L == "fr" else timezone.utc


def when(iso: str) -> datetime:
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(tz())


def long_date(d: datetime) -> str:
    if L != "fr":
        return T("long_date", wd=day_name(d), d=d.day, month=TEXTS[L]["months"][d.month - 1], y=d.year + TEXTS[L].get("era", 0))
    return f"{DAYS[d.weekday()]} {d.day}{'er' if d.day == 1 else ''} {MONTHS[d.month - 1]} {d.year}"


def kickoff(iso: str) -> str:
    """"mardi 2 décembre 2026 à 20 h 30", Paris time; "Tuesday 2 December 2026, 19:30 UTC"."""
    d = when(iso)
    if L != "fr":
        return T("kickoff", date=long_date(d), hm=hm(d))
    return f"{long_date(d)} à {d.hour} h {d.minute:02d}"


# The times (the user, 11 Dec 2026: « adapter l'heure au navigateur. un clic sur l'heure affiche l'heure locale du
# coup d'envoi. »). The page says Paris time in French and UTC elsewhere, said so; TIME_JS rewrites every <time> in
# the reader's zone, and a click on one switches the page to the stadium's time. The stadium's zone: its league's,
# or for a European cup the offset UEFA gives (else the home club's league's).
STADIUM_TZ = {"ligue1": "Europe/Paris", "epl": "Europe/London", "laliga": "Europe/Madrid", "seriea": "Europe/Rome",
              "bundesliga": "Europe/Berlin", "eredivisie": "Europe/Amsterdam", "ligaportugal": "Europe/Lisbon",
              "brasileirao": "America/Sao_Paulo", "proleague": "Europe/Brussels", "superlig": "Europe/Istanbul",
              "gsl": "Europe/Athens", "saudi": "Asia/Riyadh", "j1": "Asia/Tokyo", "idsl": "Asia/Jakarta", "championship": "Europe/London", "scotprem": "Europe/London", "cdf": "Europe/Paris",
              "facup": "Europe/London", "carabao": "Europe/London", "copadelrey": "Europe/Madrid", "coppaitalia": "Europe/Rome",
              "pokal": "Europe/Berlin"}  # MLS: several zones, none
TZ_TEXTS = {  # the time shown: the reader's, the stadium's; then the buttons' labels
    "fr": ("ton heure", "heure du stade", "Afficher l’heure du stade", "Afficher ton heure"),
    "en": ("your time", "stadium time", "Show stadium time", "Show your time"),
    "es": ("tu hora", "hora local", "Ver la hora local del estadio", "Ver tu hora"),
    "pt": ("a tua hora", "hora local", "Ver a hora local do estádio", "Ver a tua hora"),
    "pt-br": ("seu horário", "horário local", "Ver o horário local do estádio", "Ver seu horário"),
    "de": ("deine Uhrzeit", "Ortszeit", "Ortszeit des Stadions zeigen", "Deine Uhrzeit zeigen"),
    "it": ("la tua ora", "ora locale", "Mostra l’ora locale dello stadio", "Mostra la tua ora"),
    "nl": ("jouw tijd", "lokale tijd", "Lokale tijd van het stadion tonen", "Jouw tijd tonen"),
    "tr": ("senin saatin", "yerel saat", "Stadyumun yerel saatini göster", "Kendi saatini göster"),
    "ja": ("あなたの時刻", "現地時間", "スタジアムの現地時間を表示", "あなたの時刻を表示"),
    "th": ("เวลาของคุณ", "เวลาท้องถิ่น", "แสดงเวลาท้องถิ่นของสนาม", "แสดงเวลาของคุณ"),
    "vi": ("giờ của bạn", "giờ địa phương", "Xem giờ địa phương của sân", "Xem giờ của bạn"),
    "el": ("η ώρα σου", "τοπική ώρα", "Δείξε την τοπική ώρα του γηπέδου", "Δείξε την ώρα σου"),
    "ar": ("توقيتك", "التوقيت المحلي", "اعرض التوقيت المحلي للملعب", "اعرض توقيتك"),
    "zh-hant": ("你的時間", "當地時間", "顯示球場當地時間", "顯示你的時間"),
    "id": ("waktumu", "waktu setempat", "Tampilkan waktu setempat stadion", "Tampilkan waktumu"),
}


def mark(out: datetime, fmt: str, text: str) -> str:
    """A moment inside a text (« dim. 13 vers minuit »): page() makes it a <time> TIME_JS converts (UX: a moment is
    converted, a duration is not); it survives e() and is dropped outside the body."""
    return f"\x02{out.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}|{fmt}\x03{text}\x04"


MARK = re.compile("\x02([^|\x03]+)\\|([\\w-]+)\x03(.*?)\x04", re.S)


def zone_attrs(league: str, g: dict) -> str:
    off = g.get("utc_offset")
    if league in CUPS:
        if off is not None:
            return f' data-o="{int(off)}"'
        z = STADIUM_TZ.get(str(g["home"].get("key", "")).split(":")[0])
    else:
        z = STADIUM_TZ.get(league)
    return f' data-z="{z}"' if z else ""


def ttime(league: str, g: dict, fmt: str, text: str) -> str:
    """A kick-off as a <time> TIME_JS rewrites: fmt is hm (20:45), dhm (dim.<br>20:45), dshm (dim. 13 · 20:45) or
    long (the match page's)."""
    return f'<time datetime="{e(g["date"])}" data-f="{fmt}"{zone_attrs(league, g)}>{text}</time>'


def tz_label() -> str:
    """Once a block: which time the block shows, said without JavaScript too (UX, 12 Dec 2026: the short lines
    gave an hour and no zone): Paris time in French, UTC elsewhere. TIME_JS then writes the reader's."""
    return '<span class="tzl">heure de Paris</span>' if L == "fr" else '<span class="tzl">UTC</span>'


def time_script() -> str:
    fr = L == "fr"
    ko = "{date} à {h} h {mm}" if fr else re.sub(r"\s*[（(]?UTC[)）]?", "", TEXTS[L]["kickoff"])
    cfg = {"fr": fr, "base": "Europe/Paris" if fr else "UTC",
           "ws": WEEKDAYS_SHORT if fr else TEXTS[L]["days_short"], "wd": DAYS if fr else TEXTS[L]["days"],
           "mo": MONTHS if fr else TEXTS[L]["months"], "ms": SHORT_MONTHS if fr else TEXTS[L]["months_short"],
           "ld": "{wd} {d}{er} {month} {y}" if fr else TEXTS[L]["long_date"], "ko": ko,
           "dm": "{d} {mon}" if fr else TEXTS[L]["day_mon"], "era": 0 if fr else TEXTS[L].get("era", 0),
           "wdd": "{wd} {d}" if fr else TEXTS[L]["wd_day"],
           "ck": "vers {hh} h" if fr else re.sub(r"\s*[（(]?UTC[)）]?", "", TEXTS[L]["clock"]).replace("{h:02d}", "{h2}").replace("{h}", "{hh}"),
           "cm": "vers minuit" if fr else re.sub(r"\s*[（(]?UTC[)）]?", "", TEXTS[L]["clock_midnight"]),
           "lab": TZ_TEXTS[L]}
    if not fr and TEXTS[L].get("hm_sep"):  # « 20.45 »: only where it is not « : », the other languages' pages unchanged
        cfg["hs"] = TEXTS[L]["hm_sep"]
    return (f'<script type="application/json" id="tzc">{json.dumps(cfg, ensure_ascii=False)}</script>'
            f'<style>{TIME_CSS}</style>')  # TIME_JS is in the shared file (t1z: 4.4 KB a page, ~15,700 pages)


TIME_CSS = """
.tzt { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; text-align: inherit;
  text-decoration: underline dotted color-mix(in srgb, var(--ink) 34.9%, transparent); text-underline-offset: .2em; }
.tzt:hover, .tzt:focus-visible { text-decoration-color: var(--accent-line); }
.tzl { display: inline-block; margin-inline-start: .6rem; font: 600 .72rem/1.6 Barlow, system-ui, sans-serif;
  letter-spacing: .02em; color: var(--muted); border: 1px solid var(--line); border-radius: 999px; padding: 0 .5rem;
  vertical-align: middle; text-transform: none; }
button.tzl { cursor: pointer; background: none; }
button.tzl:hover, button.tzl:focus-visible, .tzl.st { color: var(--accent-ink); border-color: var(--accent-line); }
"""
TIME_JS = """(function () {
  var cfg = document.getElementById("tzc");
  if (!cfg) return;
  var C = JSON.parse(cfg.textContent);
  var ts = [].slice.call(document.querySelectorAll("time[data-f]"));
  if (!ts.length || !window.Intl) return;
  var mode = "y"; try { mode = localStorage.getItem("ralenti.tz") === "s" ? "s" : "y"; } catch (e) {}
  var W = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  function zoned(d, z) {
    var p = {};
    new Intl.DateTimeFormat("en-US", { timeZone: z, year: "numeric", month: "numeric", day: "numeric", hour: "numeric",
      minute: "numeric", hourCycle: "h23", weekday: "short" }).formatToParts(d).forEach(function (q) { p[q.type] = q.value; });
    return { y: +p.year, m: +p.month - 1, d: +p.day, w: W.indexOf(p.weekday), h: +p.hour % 24, i: +p.minute };
  }
  function fields(d, t) {
    if (mode === "s" && t.dataset.o) {
      var x = new Date(d.getTime() + (+t.dataset.o) * 60000);
      return { y: x.getUTCFullYear(), m: x.getUTCMonth(), d: x.getUTCDate(), w: (x.getUTCDay() + 6) % 7, h: x.getUTCHours(), i: x.getUTCMinutes() };
    }
    if (mode === "s" && t.dataset.z) return zoned(d, t.dataset.z);
    return { y: d.getFullYear(), m: d.getMonth(), d: d.getDate(), w: (d.getDay() + 6) % 7, h: d.getHours(), i: d.getMinutes() };
  }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function fill(s, o) { return s.replace(/\\{(\\w+)\\}/g, function (_, k) { return o[k] === undefined ? "" : o[k]; }); }
  function render(t) {
    var d = new Date(t.getAttribute("datetime")), f = fields(d, t), hm = pad(f.h) + (C.hs || ":") + pad(f.i), k = t.dataset.f;
    if (k === "hm") {
      var b = zoned(d, C.base);  // a day's column: the day said when the game falls on another
      t.textContent = (b.d !== f.d ? C.ws[f.w] + " " : "") + hm;
    } else if (k === "dhm") {
      t.textContent = ""; t.appendChild(document.createTextNode(C.ws[f.w]));
      t.appendChild(document.createElement("br")); t.appendChild(document.createTextNode(hm));
    } else if (k === "dshm") {
      t.textContent = C.ws[f.w] + " " + f.d + " \u00b7 " + hm;
      var c = t.closest(".tr") && t.closest(".tr").querySelector(".c[data-when]");
      if (c) c.setAttribute("data-when", " \u00b7 " + C.ws[f.w] + " " + fill(C.dm, { d: f.d, mon: C.ms[f.m] }));
    } else if (k.indexOf("eta-") === 0) {
      var hh = f.h + (f.i >= 30 ? 1 : 0), night = (f.h === 0 && f.i < 30) || (f.h === 23 && f.i >= 30);
      var ck = night ? C.cm : fill(C.ck, { hh: hh % 24, h2: pad(hh % 24) });
      var g = f.h === 0 ? fields(new Date(d.getTime() - 3600000), t) : f;  // just after midnight: the evening's day
      var wd = k === "eta-when" ? C.wd[g.w] : C.fr ? C.wd[g.w].slice(0, 3) + "." : C.ws[g.w];
      t.textContent = (k === "eta-short" ? wd : fill(C.wdd, { wd: wd, d: g.d })) + " " + ck;
    } else {
      var date = fill(C.ld, { wd: C.wd[f.w], d: f.d, er: C.fr && f.d === 1 ? "er" : "", month: C.mo[f.m], y: f.y + (C.era || 0) });
      t.textContent = fill(C.ko, { date: date, hm: hm, h: f.h, mm: pad(f.i) }) + (mode === "s" ? " (" + C.lab[1] + ")" : "");
    }
  }
  var labels = [].slice.call(document.querySelectorAll(".tzl")), buttons = [];
  function all() {
    ts.forEach(render);
    labels.forEach(function (l) { l.hidden = false; l.textContent = C.lab[mode === "s" ? 1 : 0]; l.classList.toggle("st", mode === "s"); });
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", mode === "s" ? "true" : "false"); b.title = C.lab[mode === "s" ? 3 : 2]; });
  }
  function flip() { mode = mode === "s" ? "y" : "s"; try { localStorage.setItem("ralenti.tz", mode); } catch (e) {} all(); }
  // A time outside a link becomes a button; a time in a link (the lines) stays the link's, and its block's label is
  // the button there (no button inside a link).
  ts.forEach(function (t) {
    if (t.closest("a, button, summary") || t.dataset.f.indexOf("eta-") === 0) return;
    var b = document.createElement("button"); b.type = "button"; b.className = "tzt";
    t.parentNode.insertBefore(b, t); b.appendChild(t); buttons.push(b);
  });
  labels = labels.map(function (l) {
    if (l.closest("a, summary")) return l;
    var b = document.createElement("button"); b.type = "button"; b.className = "tzl";
    l.parentNode.replaceChild(b, l); buttons.push(b); return b;
  });
  buttons.forEach(function (b) { b.addEventListener("click", function (ev) { ev.preventDefault(); ev.stopPropagation(); flip(); }); });
  all();
})();"""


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


def nations_named(g: dict) -> dict:
    """A game with its national teams named in the page's language (the crawler's are English); its slug stays."""
    for side in ("home", "away"):
        t = g.get(side) or {}
        if str(t.get("key", "")).startswith("nations:"):
            t["name"] = nation_name(t["key"], L, COUNTRY_NAMES, t["name"])
    return g


def publishable(m: dict, preview: bool, min_channels: int = 1, min_versions: int = 2) -> str | None:
    """Why the match is held back, or None."""
    if len(m["videos"]) < min_versions:
        return f"moins de {min_versions} versions vérifiées"
    if len({v["channel"] for v in m["videos"]}) < min_channels:
        return f"moins de {min_channels} chaînes"
    if not preview:
        if m.get("status") != "FINISHED":
            return f"statut {m.get('status')}"
        if not m.get("score") or m["score"].get("source") not in SCORE_SOURCES:
            return f"pas de score sûr ({', '.join(SCORE_SOURCES)})"
    conflict = title_conflict(m)
    return f"score contredit par « {conflict} »" if conflict else None


def vlang() -> str:
    """The videos' language code for the page's language ("pt" for "pt-br")."""
    return L.split("-")[0]


OTHER_SCRIPTS = {"ar", "el", "ja", "th", "zh"}


def other_script(v: dict) -> bool:
    """A version whose language is written in another alphabet than the page's: it never leads a page when one the
    reader can at least read the title of exists (beIN SPORTS MENA's long Arabic summaries led German and Indonesian
    pages, forge's measure of 26 Dec 2026)."""
    return v["lang"] in OTHER_SCRIPTS and v["lang"] != vlang()


def best(videos: list[dict]) -> dict | None:
    """The version to show first from France: one that plays here, official, French, the summary.
    In another language: one in that language, then one that plays everywhere, one in the page's alphabet, official,
    the summary, the longest."""
    rank = {"extended": 0, "condensed": 1, "short": 2}
    if L != "fr":
        vs = sorted(videos, key=lambda v: (not v.get("embed", True), v["lang"] != vlang(), not everywhere(v),
                                           other_script(v), not v.get("official"), rank.get(v["fmt"], 3), -v["dur"]))
        return vs[0] if vs else None
    here = [v for v in videos if plays_here(v)]
    rank = {"extended": 0, "condensed": 1, "short": 2}
    here.sort(key=lambda v: (not v.get("embed", True), v["lang"] != "fr", not v.get("official"),
                             rank.get(v["fmt"], 3), -v["dur"]))
    return here[0] if here else None


def summary(m: dict, name: str) -> str:
    """Two or three sentences built from the data, so each page says something of its own."""
    vids = m["videos"]
    channels = sorted({v["channel"] for v in vids})
    langs = [lang_in(LANG.get(l, l)) for l in dict.fromkeys(v["lang"] for v in vids)]
    longest = max(vids, key=lambda v: v["dur"])
    # « 24 pays – Argentine, Australie, Brésil… »: no brackets inside the sentence's own (UX)
    w = re.sub(r" \((.*)\)$", r" – \1", where(longest))
    if L != "fr":
        free = sum(1 for v in vids if everywhere(v))
        return (T("summary", name=name, versions=plural("n_versions", len(vids)),
                  channels=plural("n_channels", len(channels)), langs=join(langs), dur=minutes(longest["dur"]),
                  channel=e(longest["channel"]), where=e(lower(w)))
                + (plural("free", free) if free else T("free_none")))
    long_txt = (f"La plus longue dure {minutes(longest['dur'])} ({e(longest['channel'])} ; où elle passe : "
                f"{e(w[0].lower() + w[1:]) if w.startswith('Partout') else e(w)}). ")  # « partout sauf CN et TW »
    here = [v for v in vids if plays_here(v)]
    s = (f"Le résumé de {name} existe en {len(vids)} version{'s, publiées' if len(vids) > 1 else ', publiée'} par {len(channels)} "
         f"chaîne{'s' if len(channels) > 1 else ''} en {join(langs)}. "
         f"{long_txt}")
    if here:
        s += (f"Depuis la France, {len(here)} version{'s' if len(here) > 1 else ''} "
              f"passe{'nt' if len(here) > 1 else ''} sans VPN.")
    else:
        s += "Depuis la France, aucune version ne passe sans VPN."
    return s


# ---------- Pages ----------

# The colours are theme.py's (web's), dark and light: the bar's CSS carries them on every page, and no page here is
# without the bar. Beside them, the few this file needs that theme.py does not have, in both themes; every other
# colour in the CSS of these pages is a variable (backend/tests/test_site_theme.py keeps it so).
#   --ink3, --ink4      two quieter texts (a chip's label, a row's club names): the second is the muted text in the light
#   --muted2, --muted3  two dimmer secondary texts
#   --pick, --pick-ink  the chosen round's card, the page's colours turned round, and its small text
#   --pill              the ground of chips, score boxes and fields, which have no outline: a card's in the dark,
#                       one step darker in the light
#   --rule              the line between two rows: a card's ground in the dark, the line in the light
LOCAL_VARS = """
:root { --ink3: #c9d3cd; --ink4: #b9c4be; --muted2: #9aa59f; --muted3: #6f7d75; --pick: #eef3ee; --pick-ink: #3a4a40; --pill: var(--panel); --rule: var(--panel); }
html[data-theme="light"] { --ink3: #3D4B43; --ink4: var(--muted); --muted2: #66746C; --muted3: #717F77; --pick: var(--ink); --pick-ink: #B9C4BE; --pill: var(--panel2); --rule: var(--line); }
"""

STYLE = """
@font-face { font-family: "Big Shoulders"; src: url(/assets/big_shoulders_extrabold.ttf) format("truetype"); font-weight: 800; font-display: swap; }
@font-face { font-family: "Barlow"; src: url(/assets/barlow_regular.ttf) format("truetype"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Barlow"; src: url(/assets/barlow_semibold.ttf) format("truetype"); font-weight: 600; font-display: swap; }
/* Our two families have no Greek letters: Fira under their names for those letters only, in every language (the
   language list says « Ελληνικά », Greek clubs keep their names), as on the site's pages (build.py). */
@font-face { font-family: "Big Shoulders"; src: url(/assets/fira_sans_extra_condensed_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
@font-face { font-family: "Barlow"; src: url(/assets/fira_sans_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
@font-face { font-family: "Barlow"; src: url(/assets/fira_sans_semibold.woff2) format("woff2"); font-weight: 600; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
:root { --gutter: clamp(1.1rem, .6rem + 2.5vw, 2.5rem); --radius: clamp(12px, .5rem + .6vw, 18px); }
*, *::before, *::after { box-sizing: border-box; }
html { background: var(--bg); -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
body { margin: 0; color: var(--ink); font: 400 clamp(1rem, .94rem + .3vw, 1.125rem)/1.6 Barlow, system-ui, sans-serif; }
a { color: var(--accent-ink); text-underline-offset: .18em; }
.wrap { max-width: 74rem; margin: 0 auto; padding: 0 max(var(--gutter), env(safe-area-inset-left)) 0 max(var(--gutter), env(safe-area-inset-right)); }
.wrap p { max-width: 46rem; }  /* the site's column (the bar, the homes), sentences at a reading width (UX) */
h1, h2 { font-family: "Big Shoulders", Impact, sans-serif; font-weight: 800; text-transform: uppercase; line-height: 1.02; margin: 0; text-wrap: balance; }
h1 { font-size: clamp(2.2rem, 1.4rem + 3.6vw, 3.8rem); }
h2 { font-size: clamp(1.5rem, 1.2rem + 1.4vw, 2.1rem); margin: 2.6rem 0 1rem; }
p { margin: 0 0 1rem; text-wrap: pretty; }
.muted { color: var(--muted); }
:focus-visible { outline: 3px solid var(--accent-line); outline-offset: 3px; border-radius: 6px; }
.crumbs { font-size: .9rem; color: var(--muted); margin: .6rem 0 1.2rem; }
.crumbs ol { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; }
.crumbs li + li::before { content: "›"; margin: 0 .45em; }
.crumbs a { color: var(--muted); }
.crumbs [aria-current] { color: var(--ink); }
.score { font: 800 clamp(2.6rem, 1.8rem + 3.6vw, 4.4rem)/1 "Big Shoulders", Impact, sans-serif; color: var(--accent-ink); margin: .6rem 0 .2rem; }
.sub { color: var(--muted); margin: .4rem 0 1.6rem; }
.here { background: var(--panel); box-shadow: inset 0 0 0 1px var(--card-line); border-radius: var(--radius); padding: clamp(1rem, .7rem + 1vw, 1.5rem); }
.here h2 { margin-top: 0; }
.player { position: relative; display: block; max-width: 46rem; aspect-ratio: 16 / 9; border-radius: calc(var(--radius) - 4px); overflow: hidden; background: #000; margin: .6rem 0 1rem; border: 0; padding: 0; width: 100%; cursor: pointer; }
.player img { width: 100%; height: 100%; object-fit: cover; display: block; }
.player.ytc::after { content: ""; position: absolute; inset: 0; background: linear-gradient(transparent 30%, #0009); }
.player.ytc .go { position: absolute; z-index: 1; inset: 0; margin: auto; width: max-content; height: max-content; display: flex;
  align-items: center; gap: .5rem; padding: .6rem 1.1rem; border-radius: 99px; background: var(--accent); color: var(--on-accent);
  font-weight: 700; font-size: 1rem; }
.player.ytc .yt { width: 1.4rem; height: 1rem; border-radius: 4px; background: #FF0000; position: relative; flex: none; }
.player.ytc .yt::after { content: ""; position: absolute; left: .5rem; top: .25rem; border-style: solid;
  border-width: .25rem 0 .25rem .45rem; border-color: transparent transparent transparent #fff; }
.yto { display: block; color: var(--muted); font-weight: 400; margin-top: .15rem; }
.player span { position: absolute; inset: 0; margin: auto; width: 4.2rem; height: 4.2rem; border-radius: 50%; background: var(--accent); }
.player span::after { content: ""; position: absolute; left: 1.65rem; top: 1.25rem; border-style: solid; border-width: .85rem 0 .85rem 1.4rem; border-color: transparent transparent transparent var(--on-accent); }
.player iframe { width: 100%; height: 100%; border: 0; display: block; }
table { width: 100%; border-collapse: collapse; font-size: .95rem; }
th, td { text-align: left; padding: .65rem .5rem; border-bottom: 1px solid var(--line); vertical-align: top; }
th { color: var(--muted); font-weight: 600; font-size: .85rem; }
.pok { display: block; color: var(--accent-ink); font-weight: 600; white-space: nowrap; }
td.d { white-space: nowrap; }
.tag { display: inline-block; white-space: nowrap; font-size: .75rem; font-weight: 600; color: var(--on-accent); background: var(--accent); border-radius: 999px; padding: 0 .5rem; margin-left: .3rem; vertical-align: .1em; }
.t { color: var(--muted); font-size: .85rem; display: block; }
@media (max-width: 40rem) { thead { display: none; } tr { display: grid; grid-template-columns: 1fr auto; gap: 0 1rem; padding: .7rem 0; border-bottom: 1px solid var(--line); } td { border: 0; padding: .1rem 0; } td:first-child { grid-column: 1 / -1; } }
.cta { display: flex; flex-wrap: wrap; align-items: center; gap: .8rem 1.2rem; background: var(--panel2); border-radius: var(--radius); padding: 1.2rem 1.4rem; margin: 2.6rem 0 0; }
.btn { display: inline-flex; align-items: center; min-height: 2.9rem; background: var(--accent); color: var(--on-accent); font-weight: 600; padding: .6rem 1.3rem; border-radius: 999px; text-decoration: none; }
ul.games { list-style: none; padding: 0; margin: 0; display: grid; gap: .5rem; }
ul.games a { display: flex; justify-content: space-between; gap: 1rem; background: var(--panel); box-shadow: inset 0 0 0 1px var(--card-line); border-radius: 12px; padding: .8rem 1rem; color: var(--ink); text-decoration: none; }
ul.games a span { color: var(--muted); white-space: nowrap; }
ul.games .soon { display: flex; justify-content: space-between; gap: 1rem; border: 1px solid var(--rule); border-radius: 12px; padding: .8rem 1rem; color: var(--muted); }
ul.games .soon b { font-weight: 600; color: var(--ink); }
@media (max-width: 40rem) { ul.games .soon { flex-direction: column; gap: .15rem; } }
@media (max-width: 40rem) { ul.games a { flex-direction: column; gap: .15rem; } ul.games a span { white-space: normal; font-size: .9rem; } }
.rounds h2 { font-size: 1.5rem; margin: 1.8rem 0 .7rem; }
.clubs { margin: 1.2rem 0 .4rem; background: var(--panel); box-shadow: inset 0 0 0 1px var(--card-line); border-radius: 12px; padding: .7rem 1rem; }
.clubs summary { cursor: pointer; font-weight: 600; }
.clubs b { color: var(--accent-ink); }
.clubs .acts { display: flex; gap: .5rem; margin: .8rem 0 .6rem; }
.clubs button { font: inherit; font-weight: 600; color: var(--ink); background: var(--panel2); border: 1px solid var(--line); border-radius: 999px; padding: .3rem .9rem; cursor: pointer; }
.clubs .boxes { display: grid; grid-template-columns: repeat(auto-fill, minmax(8.5rem, 1fr)); gap: .35rem 1rem; }
.clubs label { display: flex; gap: .5rem; align-items: center; cursor: pointer; }
.clubs input { accent-color: var(--accent); width: 1.1rem; height: 1.1rem; }
.none { color: var(--muted); }
[hidden] { display: none !important; }
@media (hover: hover) { ul.games a:hover { background: var(--panel2); } }
"""

# Motion on the match, league, team and hub pages (the user, 11 Dec 2026, on UX's mock-up of a league page: « Oui pour
# tous sauf le logo »; as /web in d627869). CSS only, all of it inside prefers-reduced-motion: no-preference, so a device
# asking for less motion gets today's still pages; nothing is hidden without JS. Added after the right-to-left mirror:
# the sideways slide sets its own direction for Arabic. The bar (sitebar.py) has its own.
MOTION_CSS = """
@media (prefers-reduced-motion: no-preference) {
  :root { --ease-out: cubic-bezier(.2, .7, .2, 1); }
  /* 1. A card rises 4 px with a lime outline in 180 ms, its picture grows 6 %, it sinks on a click in 80 ms;
     chips change colour in 160 ms. The player only while it is a picture (a playing video never moves). */
  a.cd, a.fc, ul.games a, button.player { transition: transform .18s var(--ease-out), box-shadow .18s var(--ease-out), border-color .18s, background-color .15s; }
  button.player img { transition: transform .3s var(--ease-out); }
  @media (hover: hover) and (pointer: fine) {
    a.cd:hover, a.fc:hover, ul.games a:hover, button.player:hover { transform: translateY(-4px); box-shadow: 0 12px 28px var(--shade), 0 0 0 2px var(--accent-line); }
    button.player:hover img { transform: scale(1.06); }
  }
  a.cd:focus-visible, a.fc:focus-visible, ul.games a:focus-visible, button.player:focus-visible { transform: translateY(-4px); }
  a.cd:active, a.fc:active, ul.games a:active, button.player:active { transform: translateY(-1px) scale(.98); transition-duration: .08s; }
  .cards:has(> a.fc) { padding-top: 6px; margin-top: -6px; padding-bottom: 6px; margin-bottom: -6px; }  /* room to rise */
  .teams button, .tchips button, .clubs button { transition: background-color .16s var(--ease-out), border-color .16s var(--ease-out), color .16s var(--ease-out), transform .16s var(--ease-out); }
  .teams button:active, .tchips button:active, .clubs button:active { transform: scale(.95); }
  /* 2. « Le programme » unfolds in 260 ms and its arrow turns (the height where the browser can animate it,
     the list easing in everywhere). */
  details.nx summary .more::after, details.nx[open] summary .more::after { content: "▾"; display: inline-block; margin-inline-start: .3em; transition: transform .22s var(--ease-out); }
  details.nx[open] summary .more::after { transform: rotate(180deg); }
  details.nx.mv[open] .pg { animation: mv-unfold .26s var(--ease-out); }  /* .mv: opened by a click, not open on arrival (UX) */
  @keyframes mv-unfold { from { opacity: 0; transform: translateY(-6px); } }
  @supports (interpolate-size: allow-keywords) {
    details.nx { interpolate-size: allow-keywords; }
    details.nx::details-content { block-size: 0; overflow: clip; transition: block-size .26s var(--ease-out), content-visibility .26s allow-discrete; }
    details.nx[open]::details-content { block-size: auto; }
  }
  /* 3. Another matchday: its list slides in from the side of the choice (an older one from the past's side:
     the left, the right in Arabic), 240 ms; the arrow of a folded matchday turns with it. */
  details.old[open] > .g { animation: mv-from-past .24s var(--ease-out); }
  html[dir=rtl] details.old[open] > .g { animation-name: mv-from-past-rtl; }
  @keyframes mv-from-past { from { opacity: 0; transform: translateX(-16px); } }
  @keyframes mv-from-past-rtl { from { opacity: 0; transform: translateX(16px); } }
  details.old summary em { transition: transform .22s var(--ease-out); }
}
"""

# The player stays a picture until asked for: no YouTube request, no cookie, before a click.
ROUND_CSS = """
.thru { margin: -.2rem 0 .5rem; font-weight: 600; color: var(--ink); }
.dv { font-size: .72rem; color: var(--muted); font-weight: 400; margin-inline-start: .3rem; white-space: nowrap; display: inline-block; }
.r .tab { display: block; font-size: .72rem; color: var(--accent-ink); font-weight: 400; white-space: nowrap; }
h1 a.tl { color: inherit; text-decoration: underline; text-decoration-color: color-mix(in srgb, var(--ink) 25.1%, transparent); text-decoration-thickness: .06em; text-underline-offset: .12em; }
h1 a.tl:hover { text-decoration-color: var(--accent-line); }
.rd .r.me { background: color-mix(in srgb, var(--ink) 7.84%, transparent); border-radius: 6px; }
.cta ~ .rd { margin-top: 2.6rem; }
.cta.invit { margin: 1rem 0 0; display: flex; align-items: center; gap: .9rem 1.2rem; flex-wrap: wrap; }
.cta.invit .it { flex: 1 1 18rem; display: flex; flex-direction: column; gap: .25rem; }
.cta.invit .it b { font-size: 1.12em; }
.cta.invit .btn { white-space: nowrap; }
@media (max-width: 340px) { .cta.invit .btn { white-space: normal; } }
@media (max-width: 359px) { .cta.invit:not(.c) { padding: 1rem; } .cta.invit:not(.c) .btn { padding: .6rem 1rem; } }
.cta.invit.c { padding: .75rem .875rem; gap: .6rem 1rem; }
.cta.invit.c .it { flex: 1 1 auto; }
.cta.invit.c .btn { min-height: 2.75rem; padding: .5rem .875rem; }
.rd .more { display: flex; flex-wrap: wrap; gap: .5rem 1.6rem; margin: 1rem 0 0; }
.rd .more a { color: var(--accent-ink); font-weight: 600; text-decoration: none; } .rd .more a:hover { text-decoration: underline; }
"""

FACTS_CSS = """
.facts dl { display: grid; grid-template-columns: max-content 1fr; gap: .35rem 1.2rem; margin: .4rem 0 0; font-size: .95rem; }
.facts dt { color: var(--muted); } .facts dd { margin: 0; } .facts a { color: var(--ink); }
@media (max-width: 40rem) { .facts dl { grid-template-columns: 1fr; gap: 0; } .facts dd { margin-bottom: .45rem; } }
"""

def texts_version() -> str:
    """Which texts a suggestion was made on: a fingerprint of the page's and the form's texts in this language. Not
    the build's date (suggest's default): that changed all 23,000 pages outside French every night at 0:00 UTC, the
    run copied them all to R2 again (7 minutes) and told IndexNow they had changed (15 Dec 2026)."""
    import hashlib
    # A text that is a function (« ordinal ») by its code, not by str(), which gives its memory address: that
    # changed at every run, and so did every page (15 Dec 2026).
    def stable(o):
        c = getattr(o, "__code__", None)
        return c.co_code.hex() + repr([k for k in c.co_consts if isinstance(k, (str, int, float))]) if c else str(o)
    raw = json.dumps([TEXTS.get(L), suggest.T.get(bar_code(L))], ensure_ascii=False, sort_keys=True, default=stable)
    return "t-" + hashlib.sha1(raw.encode()).hexdigest()[:10]


def yt_watch() -> str:
    return "Voir sur YouTube" if L == "fr" else T("yt_watch")


def yt_opens(channel: str) -> str:
    return f"S’ouvre dans YouTube, à la demande de {channel}." if L == "fr" else T("yt_opens", c=channel)


def yt_card(vid: str, label: str, thumb: str) -> str:
    """A version its channel keeps to YouTube: the picture is a link, one button « Voir sur YouTube » with YouTube's
    mark (the words of a user's friend, who took the old player's error for a dead link). The player is not loaded."""
    return (f'<a class="player ytc" href="https://www.youtube.com/watch?v={e(vid)}" aria-label="{e(label)}">'
            f'<img src="{thumb}" alt="" width="480" height="360" loading="lazy">'
            f'<b class="go"><i class="yt" aria-hidden="true"></i>{e(yt_watch())}</b></a>')


PLAYER_JS = """
// « Le programme » eases in only when opened by a click: open on arrival, it stays still (UX). Nothing hangs on it.
document.addEventListener("click", function (ev) { var s = ev.target.closest && ev.target.closest("details.nx > summary");
  if (s) s.parentNode.classList.add("mv"); });
document.querySelectorAll("button.player").forEach(function (b) {
  b.addEventListener("click", function () {
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + b.dataset.id + "?autoplay=1&rel=0&enablejsapi=1&origin=" + encodeURIComponent(location.origin);
    // A channel not yet known to refuse the player: when it says no (101, 150), the same card as a version
    // kept to YouTube, never its error page (UX, 14 Dec 2026).
    var id = b.dataset.id;
    f.addEventListener("load", function () {
      f.contentWindow.postMessage(JSON.stringify({ event: "listening", id: id, channel: "widget" }), "*");
    });
    window.addEventListener("message", function (ev) {
      if (ev.source !== f.contentWindow) return;
      var d; try { d = JSON.parse(ev.data); } catch (x) { return; }
      if (!d || d.event !== "onError" || [101, 150, 153].indexOf(+d.info) < 0) return;
      var a = document.createElement("a"); a.className = "player ytc";
      a.href = "https://www.youtube.com/watch?v=" + id; a.setAttribute("aria-label", b.getAttribute("aria-label"));
      a.innerHTML = '<img src="https://i.ytimg.com/vi/' + id + '/hqdefault.jpg" alt=""><b class="go"><i class="yt" aria-hidden="true"></i></b>';
      a.querySelector(".go").appendChild(document.createTextNode(b.dataset.yt || "YouTube"));
      f.parentNode.replaceWith(a);
    });
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen"; f.allowFullscreen = true;
    f.title = b.getAttribute("aria-label");
    var box = document.createElement("div"); box.className = "player"; box.appendChild(f);
    b.replaceWith(box);
  });
});
"""


# YouTube's thumbnails, largest first: (name, width, height). maxres (16:9) exists for most HD
# videos; the others are 4:3 with black bands.
THUMBS = [("maxresdefault", 1280, 720), ("sddefault", 640, 480), ("hqdefault", 480, 360)]
_THUMB_CACHE: dict[str, tuple[str, int, int]] = {}
_ASKED: set[str] = set()  # the videos whose thumbnail this build has asked for


def probe_thumbnails(ids: list[str]) -> None:
    """Finds, for each video, the largest thumbnail YouTube serves (HEAD, a few at a time)."""
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor

    def one(vid: str) -> None:
        missing = 0
        for name, w, h in THUMBS:
            url = f"https://i.ytimg.com/vi/{vid}/{name}.jpg"
            try:
                with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=5) as r:
                    if r.status == 200:
                        _THUMB_CACHE[vid] = (url, w, h)
                        return
            except urllib.error.HTTPError as err:
                missing += err.code == 404
            except Exception:
                pass
        # YouTube has none of its sizes: the video is gone (the robot learns it at its weekly recheck), and its
        # picture must not be a page's (forge, 26 Dec 2026: a Turkish page shared a dead picture). A network
        # failure says nothing: the smallest size, as before, and asked again at the next build.
        if missing == len(THUMBS):
            _THUMB_CACHE[vid] = ("", 0, 0)

    # Asked again though known: the smallest size, which is also what a failed reading leaves, at every build (a
    # few dozen), and every video about once a day, a ninety-sixth of them at each quarter of an hour. A video
    # removed since its picture was found kept it for good, and one marked gone stayed gone (forge, 26 Dec 2026:
    # 58 pages shared a dead picture).
    import time
    import zlib
    slot = int(time.time() // 900) % 96
    again = lambda v: (_THUMB_CACHE[v][0].endswith("/hqdefault.jpg") or zlib.crc32(v.encode()) % 96 == slot)
    # once a build: each language asks for the same videos (forge: 1,360 requests for 60 videos)
    ask = [v for v in set(ids) if v not in _ASKED and (v not in _THUMB_CACHE or again(v))]
    _ASKED.update(ask)
    with ThreadPoolExecutor(16) as pool:
        list(pool.map(one, ask))


def thumbnail(vid: str) -> tuple[str, int, int]:
    return _THUMB_CACHE.get(vid) or (f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", 480, 360)


def pictured(v: dict) -> bool:
    """False for a video YouTube serves no thumbnail of (probe_thumbnails)."""
    return _THUMB_CACHE.get(v["id"], ("?",))[0] != ""


# Does a source write the final score on its thumbnails? True yes, False never, None by chance; scope reads the
# channels and gives the labels (perimetre/etudes/2026-12-20-vignettes-score.json, copied here as it changes).
THUMB_SCORE: dict = json.loads((Path(__file__).parent / "thumb_score.json").read_text(encoding="utf-8"))


def scoreless(v: dict, league: str = "") -> bool:
    """Does this video's source never write the score on its thumbnails, in this competition? A « source/league »
    label comes before the source's own: Sky Germany writes none on the NBA's and one on every DFB-Pokal summary
    (forge, 24 Dec 2026: 13 of 13, and 141 match pages shared it)."""
    return THUMB_SCORE.get(f'{v.get("src")}/{league}', THUMB_SCORE.get(v.get("src"))) is False


def share_candidates(videos: list[dict], league: str = "") -> list[dict]:
    """The videos whose thumbnail may be a shared link's picture: the one shown first when its source never writes
    the score, else every video of the game from such a source, else none: the link then shows the site's poster
    (the user, 20 Dec 2026, on what a shared link should show: « Sans le score »; until 24 Dec 2026 the video
    shown first was taken when no source was sure, and 2,301 match pages shared a score: forge's count, UX's « A »).
    A source not read yet, or one that writes it by chance, counts as one that writes it. The video played is not
    this function's business."""
    top = best(videos) or (videos[0] if videos else None)
    if not top:
        return []
    clean = [v for v in videos if scoreless(v, league) and pictured(v)]
    return [top] if top in clean else clean


def share_picture(videos: list[dict], league: str = "") -> tuple[str, int, int] | None:
    """The picture of a link to a game's page: among share_candidates, the largest thumbnail, then the most seen."""
    cands = [v for v in share_candidates(videos, league) if pictured(v)]
    if league == "nba":  # beIN's thumbnail or the site's poster (the user, 31 Dec 2026, to the content agent's
        # proposal: NBA Brasil's was taken on 7 pages of 8, even with beIN's there, and one showed the score)
        cands = [v for v in videos if v.get("src") == "nbaextra" and pictured(v)]
    if not cands:
        return None
    return thumbnail(max(cands, key=lambda v: (thumbnail(v["id"])[1], v.get("views") or 0))["id"])


def page_picture(games: list, league: str = "") -> tuple[str, int, int] | None:
    """The picture of a link to a page that lists games (a competition, a cup, an MMA league; a team's page keeps the
    card that names the club, UX): the thumbnail of the
    first of these games that has a video from a source that never writes the score (the user, 24 Dec 2026, to UX's
    « A »: such a link showed the app's poster, a TV screen with another sport's game). Stricter than a match page:
    a thumbnail that may show a score is never taken, the next game is tried, and None leaves the page its own
    picture. [games]: in the order of preference, None and repeats allowed; a list of videos stands for a game.
    The page's language counts (UX, after a Thai thumbnail on every language's Bundesliga page): in a game, the
    page's language first, then English, then the others; a game with neither gives way to the next one that has
    one, and only when none has does the first game give what it has. The order changes, nothing is left out.
    That next game is at most 7 days older than the first (UX: another game's picture from two weeks back misleads
    more than a text in another language); a game without a date is not bounded."""
    mine = L.split("-")[0]
    tier = lambda v: 0 if (v.get("lang") or "").split("-")[0] == mine else 1 if v.get("lang") == "en" else 2
    cleans = []
    for g in games:
        videos = g if isinstance(g, list) else (g or {}).get("videos") or []
        clean = [v for v in videos if scoreless(v, league) and pictured(v)]
        if clean:
            cleans.append((clean, when(g["date"]) if isinstance(g, dict) and g.get("date") else None))
    floor = cleans[0][1] - timedelta(days=7) if cleans and cleans[0][1] else None
    near = [c for c, d in cleans if min(map(tier, c)) < 2 and (floor is None or d is None or d >= floor)]
    for clean in near[:1] or [c for c, _ in cleans[:1]]:
        return thumbnail(min(clean, key=lambda v: (tier(v), -thumbnail(v["id"])[1], -(v.get("views") or 0)))["id"])
    return None


# The site's sharing picture (1200×630), when the install site has it; set by build().
SITE_IMAGE: str | None = None


def crumbs_nav(items: list[tuple[str, str | None]]) -> str:
    """The breadcrumb (UX): each level a link but the last, the page itself, marked as such."""
    li = [f'<li><a href="{href}">{e(label)}</a></li>' if href else f'<li><span>{e(label)}</span></li>'
          for label, href in items[:-1]]
    li.append(f'<li aria-current="page">{e(items[-1][0])}</li>')
    return f'<nav class="crumbs" aria-label="{"Fil d’Ariane" if L == "fr" else T("crumbs")}"><ol>{"".join(li)}</ol></nav>'


MMA_SHOWN: list[dict] = []  # the MMA leagues with a page, for the hub
SHARED: dict[str, str] = {}  # the shared files' paths under the site → their content


def shared(text: str, ext: str, name: str = "") -> str:
    """The path of a shared file holding text. With a name (« base », « end », « app »), the file keeps its address
    for the language whatever it holds: what every page of a language shares (the site's style, the bar, the
    footer, the scripts) no longer changes every page's address of it, hence every page, each time a rule or a text
    of the form moves (37,000 pages copied again for one corrected text, Dec 2026); caches keep a file ten minutes,
    as they keep a page. Without a name it is named after its content: a part's own style, which only the pages
    showing that part link to."""
    import hashlib
    path = f"/match/s/{name}-{bar_code(L)}.{ext}" if name else f"/match/s/{hashlib.sha256(text.encode()).hexdigest()[:12]}.{ext}"
    assert SHARED.setdefault(path, text) == text, f"{path}: two contents under one name"
    return path


def page(title: str, description: str, canonical: str, body: str, ld: list[dict],
         image: tuple[str, int, int] | None = None, paths: dict[str, str] | None = None,
         share_title: str | None = None) -> str:
    """[image]: (url, width, height) for link previews; the site's picture without one. [share_title]: the title
    a link preview shows (og:title) when it must differ from the page's: a match page's, without the score."""
    image = image or ((SITE + SITE_IMAGE, 1200, 630) if SITE_IMAGE else None)
    body = MARK.sub(r'<time datetime="\1" data-f="\2">\3</time>', body)
    title, description = MARK.sub(r"\3", title), MARK.sub(r"\3", description)
    if "<time datetime=" in body:
        body += time_script()
    og_image = (f'<meta property="og:image" content="{e(image[0])}">\n'
                f'<meta property="og:image:width" content="{image[1]}">\n'
                f'<meta property="og:image:height" content="{image[2]}">\n'
                f'<meta name="twitter:card" content="summary_large_image">\n'
                f'<meta name="twitter:image" content="{e(image[0])}">\n') if image else ""
    # The same page in each language: hreflang both ways, x-default to English (scope), the bar's menu.
    path = canonical[len(SITE) + len(P()):]
    pages = paths or {bar_code(l): ("" if l == "fr" else "/" + l) + path for l in LANGS}
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{u}">\n' for l, u in pages.items())
    for l in LANGS[1:]:  # zh-TW and zh-HK lead to the zh-Hant page (scope, 20 Dec 2026)
        if bar_code(l) in pages:
            alt += "".join(f'<link rel="alternate" hreflang="{also}" href="{SITE}{pages[bar_code(l)]}">\n'
                           for also in TEXTS[l].get("hreflang_also", ()))
    if "en" in pages:
        alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}{pages["en"]}">\n'
    bar_html, bar_css, bar_js = sitebar.site_bar(bar_code(L), "/", pages=pages, split=True, current="explore")  # its script shared
    ld = ld + [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": canonical,
                "inLanguage": "fr" if L == "fr" else TEXTS[L]["html_lang"]}]
    # The site's foot, the same on every page (web's sitefoot.py; the user, 20 Dec 2026). The data's sources are on
    # its « Sources des données » page. No form on a French page, and no version read: the pages stay light.
    foot_html, foot_css = sitefoot.site_foot(bar_code(L), "/", suggest=L != "fr", version=None)
    # Wikipedia's licence (CC BY-SA) asks to be named where its data is shown: one short line above the foot on the
    # pages made with it — the national cups, MMA, the Süper Lig's calendar (UX, 20 Dec 2026).
    wiki = ""
    if any(LEAGUE_SOURCE.get(lg) == "wikipedia.org" or lg == "superlig" for lg in CREDIT):
        label = "Données :" if L == "fr" else re.search(r"([^.。;>·]+[:：])\s*<a href=\"https://www\.football-data\.org/\"", T("footer", home="")).group(1).strip()
        name, url = SCORE_SOURCES["wikipedia.org"]
        wiki = f'<p class="wk">{e(label)} <a href="{url}">{e("Wikipédia (CC BY-SA)" if L == "fr" else name)}</a></p>\n'
    ld_json = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
                      + "</script>\n" for x in ld)
    # The stylesheet and scripts in shared files (one per language and kind of page, named after their
    # content): a page weighs a third of what it did and the browser keeps them from page to page.
    body_css = "".join(re.findall(r"<style>(.*?)</style>", body, re.S))
    body = re.sub(r"<style>.*?</style>\n?", "", body, flags=re.S)
    # Three sheets, in the order their rules had in one: what every page of the language shares before a part's own
    # style (a fixed address), the style of the parts this page shows (named after its content), and what every page
    # shares after it (a fixed address).
    css = STYLE + LOCAL_VARS + FACTS_CSS + ("" if L == "fr" else TEXTS[L].get("css", ""))
    if rtl():  # the page's mirror under html[dir=rtl] (web/rtl_css.py); the bar brings its own
        css += sitebar._mirror(css)
    sg_html, sg_css, sg_js = suggest.suggest(bar_code(L), link=False, split=True, version=texts_version()) if L != "fr" else ("", "", "")
    # Which texts a suggestion was made on is said by the shared script, not by each page: a corrected text changed
    # the fingerprint on every page of the language.
    sg_html, said = re.subn(r' data-v="([^"]*)"', "", sg_html, count=1)
    assert said == (L != "fr")
    sg_js = f'document.querySelectorAll(".sg-box").forEach(function (b) {{ b.dataset.v = {json.dumps(texts_version())}; }});\n' + sg_js if said else sg_js
    if rtl() and body_css:
        body_css += sitebar._mirror(body_css)
    end_css = sg_css + MOTION_CSS  # the form's mirror is in sg_css; the motion sets its own direction for Arabic
    end_css += foot_css + "footer.ft { margin-top: 3rem; }\n.wk { color: var(--muted); font-size: .85rem; margin: 2.2rem 0 0; }\n.wk a { color: var(--muted); }\n"  # with its own mirror; our page ends without a margin
    css_links = "".join(f'<link rel="stylesheet" href="{u}">\n' for u in (
        shared(css + bar_css, "css", "base"), shared(body_css, "css") if body_css else "", shared(end_css, "css", "end")) if u)
    js_url = shared(bar_js + ";\n" + PLAYER_JS + ("" if L == "fr" else GEO_JS + sg_js) + ";\n" + TIME_JS, "js", "app")
    out = f"""<!DOCTYPE html>
<html lang="{"fr" if L == "fr" else TEXTS[L]["html_lang"]}"{' dir="rtl"' if rtl() else ""}>
<head>
<meta charset="utf-8">
{theme.HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#0A1610">
<link rel="canonical" href="{canonical}">
{alt}<link rel="icon" href="/assets/icon.svg?v=124e2392" type="image/svg+xml">
<link rel="icon" href="/assets/icon-32.png?v=124e2392" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=124e2392">
<meta property="og:title" content="{e(share_title or title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ralenti">
<meta property="og:locale" content="{"fr_FR" if L == "fr" else TEXTS[L]["og_locale"]}">
{og_image}{ld_json}{css_links}</head>
<body>
{bar_html}
<div class="wrap">
{body}
{wiki}{sg_html}</div>
{foot_html}<script src="{js_url}" defer></script>
</body>
</html>
"""
    out = MARK.sub(r"\3", out)
    return out.replace("→", "←") if rtl() else out  # browsers do not turn « go on » arrows round


RIGHTS_CACHE: dict = {}


def broadcaster(league: str, d: datetime) -> str | None:
    """Who held the rights in France on the game's day, from the scope's table (vpn.py's rules:
    official or press cases only, within depuis/jusqua, checked within a year); else None."""
    day = d.date()
    if day not in RIGHTS_CACHE:
        try:
            from vpn import load_rights
            RIGHTS_CACHE[day] = load_rights(None, day)[0]
        except Exception:
            RIGHTS_CACHE[day] = {}
    case = RIGHTS_CACHE[day].get((league, "FR"))
    return ", ".join(case.get("diffuseurs", [])) or None if case else None


GOAL_KIND = {"PENALTY": " (pén.)", "OWN_GOAL": " (csc)"}


def through_line(m: dict, league: str) -> str:
    """A cup tie's outcome, under the score (UX's mock-up): « Lens qualifié aux tirs au but (3-4) », « Match retour ·
    Barcelona qualifié, 3-2 sur les deux matchs », « Match aller »; nothing while it is not known."""
    tie = m.get("tie") if league in CUP.CUPS else None
    if not tie:
        return ""
    home, away = m["home"]["name"], m["away"]["name"]
    done = tie.get("won") is not None and m.get("status") == "FINISHED"
    team = (home, away)[tie["won"]] if done else ""
    if tie.get("leg"):
        leg = CUP.w(L, "leg1" if tie["leg"] == 1 else "leg2")
        if done and tie.get("agg"):
            agg = tie["agg"] if tie["won"] == 0 else tie["agg"][::-1]
            leg += " · " + (CUP.w(L, "through_pens", team=team, a=tie["pens"][0], b=tie["pens"][1]) if tie.get("pens")
                            and agg[0] == agg[1] else CUP.w(L, "through_agg", team=team, a=agg[0], b=agg[1]))
        return leg
    if not done:
        return ""
    if (m.get("round") or {}).get("stage") == "FINAL":
        return CUP.w(L, "champion", team=team, the=league_names(league)[1])
    if tie.get("pens"):
        return CUP.w(L, "through_pens", team=team, a=tie["pens"][0], b=tie["pens"][1])
    return CUP.w(L, "through_aet" if tie.get("aet") else "through", team=team)


def facts(m: dict, league: str, nxt: dict) -> str:
    """The game's sheet: short labelled facts, each only when a source gives it (nothing written
    by hand, nothing guessed)."""
    home, away = m["home"]["name"], m["away"]["name"]
    fr = L == "fr"
    rows = []
    st = m.get("stadium")
    if st:
        city = st.get("city") if fr or not st.get("city") else city_name(st["city"])
        if city and rtl():  # each side isolated, the Arabic comma between them
            city = "\u2068" + city + "\u2069"
        comma = ", " if fr else TEXTS[L].get("stadium_sep", TEXTS[L].get("comma", ", "))
        rows.append(("Stade" if fr else T("stadium"), e(st["name"] + (f"{comma}{city}" if city else ""))))
    if league == "nba":
        rows += nba_facts(m)
    tie = m.get("tie") if league in CUP.CUPS else None
    if tie:  # a national cup: the two clubs' divisions (who went through is said under the score, through_line)
        tiers = tie.get("tiers") or [None, None]
        if all(tiers) and any(l and l > 1 for l in tie.get("levels") or []):
            rows.append((e(CUP.w(L, "two_clubs")), f"{e(home)} <span class=\"dv\">{e(tiers[0])}</span> · "
                                                   f"{e(away)} <span class=\"dv\">{e(tiers[1])}</span>"))
    if m.get("referee"):
        rows.append(("Arbitre" if fr else T("referee"), e(m["referee"])))
    ht = m.get("halftime")
    if ht and m.get("status") == "FINISHED":
        rows.append(("Mi-temps" if fr else T("halftime"), f'{e(home)} {ht["home"]} – {ht["away"]} {e(away)}'))
    sc = m.get("scorers")
    if sc and m.get("status") == "FINISHED":
        def side(k: str) -> str:
            return ", ".join(f'{e(x["name"])} {x["minute"]}’{(GOAL_KIND if fr else TEXTS[L]["goal_kind"]).get(x.get("type"), "")}' for x in sc if x["side"] == k)
        rows.append(("Buteurs" if fr else T("scorers"), "<br>".join(f"{e(n)}{' :' if fr else ':'} {side(k)}" for k, n in (("home", home), ("away", away)) if side(k))))
    tb = m.get("table")
    if tb:
        def rank(t: dict) -> str:
            pos = t["position"]
            if not fr:
                return T("rank", pos=TEXTS[L]["ordinal"](pos), pts=t["points"])
            return f'{pos}{"er" if pos == 1 else "e"}, {t["points"]} pts'
        rows.append(("Classement" if fr else T("table"), f'{e(home)} {rank(tb["home"])} · {e(away)} {rank(tb["away"])}'))
    nx = []
    for i, k in enumerate(sides(m, league)):
        g = nxt.get(k)
        if not g or (i and g is nxt.get(sides(m, league)[0])):
            continue
        d = when(g["date"])
        what = e(vs(g))
        if g.get("page"):
            what = f'<a href="{P()}/match/{g["league"]}/{g["slug"]}/">{what}</a>'
        nx.append(f'{what}, {WEEKDAYS_SHORT[d.weekday()]} {d.day} {SHORT_MONTHS[d.month - 1]}' if fr else
                  f'{what}{TEXTS[L].get("comma", ", ")}{T("wd_day_mon", wd=day_short(d), d=d.day, mon=short_month(d))}')
    if nx:
        rows.append((e(CUP.w(L, "next_round")) if league in CUP.CUPS else "Prochain match" if fr else T("next"), "<br>".join(nx)))
    b = broadcaster(league, when(m["date"])) if fr else None  # the French broadcaster: French pages only
    if b:
        rows.append(("Diffuseur en France", e(b)))
    if not rows:
        return ""
    return (f'<section class="facts"><h2>{"Le match" if fr else T("the_game")}</h2><dl>'
            + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows) + "</dl></section>")


NBA_POOL: list[dict] = []  # the NBA's games known (pages, schedule), for the records on its match pages


def ordinal(pos: int) -> str:
    return f'{pos}{"er" if pos == 1 else "e"}' if L == "fr" else TEXTS[L]["ordinal"](pos)


def nba_facts(m: dict) -> list[tuple[str, str]]:
    """The arena (none on a neutral court), the NBA Cup's stage, the points by quarter, each side's record after
    the game (UX: « Bilan : Thunder 21-4, 1er à l'Ouest »)."""
    rows = []
    a = NBA.arena(m)
    if a:
        rows.append((e(nw("arena")), e(a)))
    r = m.get("round") or {}
    if r.get("cup"):
        rows.append((e(nw("cup")), e(NBA.cup_stage(r["cup"], L))))
    q = m.get("quarters")
    if q and m.get("status") == "FINISHED" and len(q.get("home") or []) >= 4:
        n = len(q["home"])
        heads = [str(i) for i in range(1, 5)] + [nw("ot") + (str(i - 4) if n > 5 else "") for i in range(5, n + 1)]
        sc = m.get("score") or {}
        body = "".join(f'<tr><td>{e(m[k]["name"])}</td>' + "".join(f"<td>{x}</td>" for x in q[k])
                       + f'<td>{sc.get(k, sum(q[k]))}</td></tr>' for k in sides(m, "nba"))
        rows.append((e(nw("quarters")), f'<table class="qt"><thead><tr><th></th>'
                     + "".join(f"<th>{e(h)}</th>" for h in heads) + f'<th></th></tr></thead><tbody>{body}</tbody></table>'))
    if NBA.counts(m):
        table = NBA.standings(NBA_POOL + [m], until=m["date"])
        recs = []
        for k in sides(m, "nba"):
            got = NBA.rank_of(table, m[k]["key"])
            if got:
                conf, pos, w, l = got
                recs.append(e(nw("rec", team=m[k]["name"], w=w, l=l, rank=ordinal(pos), conf=nw("w_in" if conf == "W" else "e_in"))))
        if recs:
            rows.append((e(nw("record")), "<br>".join(recs)))
    return rows


def round_heading(m: dict) -> str:
    """"La 13e journée", "Les huitièmes de finale", "Phase de ligue · Journée 6"; else the week."""
    r = m.get("round") or {}
    if r.get("night"):
        return round_label(m)
    md = r.get("md") or m.get("matchday")
    if r.get("stage") and CUP.stage(L, r["stage"], m.get("league") or ""):
        return round_label(m)
    if r.get("stage") in STAGES:
        return STAGES[r["stage"]] if L == "fr" else TEXTS[L]["stages"][r["stage"]]
    if r.get("stage") != "LEAGUE_STAGE" and md:
        return f"La {md}{'re' if md == 1 else 'e'} journée" if L == "fr" else T("matchday", n=md)
    return round_label(m)


def round_box(m: dict, league: str, neighbours: list[dict], current: list[dict]) -> str:
    """The whole round, as on the competition page: two columns of thin lines, the must-see game,
    this page's game marked (no link); then the round to come and the competition."""
    lname, the = league_names(league)
    gs = sorted(neighbours + [m], key=lambda g: g["date"])
    best_g = must_see(gs)
    lines = []
    for g in gs:
        r = row(league, g)
        # Without the count of versions (« 4 v. »), which the competition's page says: here each new version of
        # ANOTHER game rewrote every page of the round (31 % of the pages changed in a day, 24 Dec 2026).
        r = re.sub(r'<span class="v">[^<]*</span></a>$', '<span class="v"></span></a>', r)
        if g is m:  # this page: shown, lit, without a link to itself
            r = re.sub(r'^<a class="r"([^>]*) href="[^"]*">', r'<div class="r me"\1 aria-current="page">', r)
            r = re.sub(r"</a>$", "</div>", r)
        lines.append(r)
    miss = "À ne pas rater :" if L == "fr" else T("dont_miss")
    hl = (f'<p class="hl">{miss} <a href="{P()}/match/{league}/{best_g["slug"]}/">{e(game_name(best_g, league=league))}</a></p>'
          if best_g and best_g is not m else
          f'<p class="hl">{miss} <b>{e(game_name(best_g, league=league))}</b></p>' if best_g else "")
    links = []
    if current and round_label(current[0]) != round_label(m):
        started = any(c["status"] not in ("SCHEDULED", "TIMED") for c in current)
        md = (current[0].get("round") or {}).get("md") or current[0].get("matchday")
        stage = (current[0].get("round") or {}).get("stage")
        label = ((f"La journée {md}" if L == "fr" else T("matchday", n=md)) if md and stage in (None, "LEAGUE_STAGE")
                 and not is_night(current[0]) else round_heading(current[0]))
        if is_night(current[0]):
            # The night in progress is not named on the pages of past games: its name changed every morning on every
            # NBA game's page, 7,000 pages written again at each night's end (forge, 23 Dec 2026; the user: « j'opte
            # pour b) […] dire "les derniers matchs NBA" »). One address that stays: the league page's first block.
            links.append(f'<a href="{P()}/match/{league}/#derniers">'
                         f'{e("Les derniers matchs " + lname if L == "fr" else T("latest_games", l=lname))} →</a>')
        else:
            links.append(f'<a href="{P()}/match/{league}/#{anchor(round_label(current[0]))}">{e(label)}'
                         f' · {state_word(started)} {date_span(current)} →</a>')
    links.append(f'<a href="{P()}/match/{league}/">{e("Tous les résumés " + de(the) if L == "fr" else T("all_of", the=the))} →</a>')
    stats = round_stats(gs, versions=False)
    # Its round still under way: the whole round's days, the games played of those it counts, their goals (UX, 29 Dec
    # 2026: « 27 – 30 déc. · 7 matchs joués sur 12 · 18 buts »). Once every game is played, the usual line.
    if current and round_label(current[0]) == round_label(m) and not is_night(m):
        done, usual = under_way(current)
        if 0 < len(done) < len(usual):
            n_goals = sum(goals(c) for c in done)
            if L == "fr":
                of = f"{len(done)} match{'s' if len(done) > 1 else ''} joué{'s' if len(done) > 1 else ''} sur {len(usual)}"
                stats = " · ".join([date_span(usual), of, f"{n_goals} but{'s' if n_goals > 1 else ''}"])
            else:
                stats = " · ".join([date_span(usual), T("played_of", p=len(done), n=len(usual)), plural("n_goals", n_goals)])
    return (f'<section class="rd"><div class="rh"><h2>{e(round_heading(m))}</h2><span>{stats}{tz_label()}</span></div>'
            f'{hl}<div class="g">{"".join(lines)}</div><p class="more">{"".join(links)}</p></section>')


def match_page(m: dict, league: str, neighbours: list[dict], listed: bool = True, nxt: dict | None = None,
               current: list[dict] | None = None, rounds_shown: set[str] | None = None) -> str:
    fr = L == "fr"
    lname, the = league_names(league)
    home, away = m["home"]["name"], m["away"]["name"]
    first, second = sides(m, league)
    at = first == "away"
    name = vs(m, league)
    d = when(m["date"])
    s = m.get("score")
    if s and at:  # the score in the order of the names: « Lakers 111 @ 120 Timberwolves »
        s = {**s, "home": s["away"], "away": s["home"]}
    url = f"{SITE}{P()}/match/{league}/{m['slug']}/"
    if fr:
        vids = sorted(m["videos"], key=lambda v: (not plays_here(v), v["lang"] != "fr", -v["dur"]))
    else:  # the page's language first, then the versions that play everywhere, then the longest (scope)
        vids = sorted(m["videos"], key=lambda v: (v["lang"] != vlang(), not everywhere(v), -v["dur"]))
    top = best(m["videos"])
    here = [v for v in vids if plays_here(v)]
    if fr:
        day = f"{m['matchday']}e journée · " if m.get("matchday") else ""
    else:
        day = T("matchday", n=m["matchday"]) + " · " if m.get("matchday") else ""
    if league in CUP.CUPS:
        day = e(round_label(m)) + " · "
    when_line = f'{day}{ttime(league, m, "long", e(kickoff(m["date"])))}'
    # « nuit du samedi 12 au dimanche 13 décembre, 02:00 »: not looked for the evening before (UX). A game that starts
    # in Paris's day or evening keeps its date alone, « jeudi 31 décembre, 19:00 » (the user, 2 Jan 2027: « Q3) oui »;
    # UX's round of 1 Jan: Spurs @ Hornets at 19:00 was said to be in the night of the 31st to the 1st).
    if is_night(m):  # no « 92e journée » either: the NBA's matchday counts the season's days
        daytime = 10 <= when(m["date"]).astimezone(PARIS).hour < 23
        month = MONTHS[d.month - 1] if fr else TEXTS[L]["months"][d.month - 1]
        said = nw("dmm", wd=day_name(d), d=d.day, month=month) if daytime else night_long(m)
        when_line = f'{e(said)}{", " if fr else TEXTS[L].get("time_sep", ", ")}{ttime(league, m, "hm", hm(d))}{tz_label()}'
    fight = m.get("mma")  # an MMA bout: its night for a round, its result for a score
    if fight:
        when_line = e(mma_sub(m))

    official = [v for v in m["videos"] if v.get("official")]
    if fr:
        tail = f", résumé vidéo{' officiel' if official else ''}, {d.day} {MONTHS[d.month - 1]} {d.year} · {lname}"
        title = f"{name}" + (f" ({s['home']}-{s['away']})" if s else "") + tail
        share = name + tail
        desc = (f"Toutes les vidéos de {name}, {lname}, {long_date(d)} : {len(vids)} versions, leur langue, "
                f"leur durée, et celles qui passent en France.")
        if len(vids) == 1:  # forge, 2 Jan 2027: « 1 versions » in 497 pages' descriptions
            desc = f"La vidéo de {name}, {lname}, {long_date(d)} : 1 version, sa langue, sa durée, et si elle passe en France."
    else:
        date = T("date", d=d.day, month=TEXTS[L]["months"][d.month - 1], y=d.year + TEXTS[L].get("era", 0))
        title = T("title_official" if official else "title", name=name, league=lname, date=date,
                  score=f" ({score(s['home'], s['away'])})" if s else "")
        share = T("title_official" if official else "title", name=name, league=lname, date=date, score="")
        desc = T("desc", name=name, league=lname, date=long_date(d), n=len(vids))
        if len(vids) == 1:  # « 1 version », not « 1 versions »: the count's own singular, the sentence as it is
            desc = desc.replace(TEXTS[L]["n_versions"][-1].format(n=1), plural("n_versions", 1))

    def info(v: dict) -> str:
        """"Le résumé · Canal+ · français · 9 min" (and where it plays, outside French)."""
        return " · ".join([fmt_name(v, league), v["channel"], LANG.get(v["lang"], v["lang"]),
                           minutes(v["dur"])] + ([] if fr else [where(v)]))

    vpn = "/#vpn" if fr else T("vpn")
    if top:
        thumb = f"https://i.ytimg.com/vi/{top['id']}/hqdefault.jpg"
        label = f"{fmt_name(top, league)} {name} · {top['channel']}"
        if top.get("embed", True):
            player = (f'<button class="player" type="button" data-id="{e(top["id"])}" data-yt="{e(yt_watch())}" aria-label="{e(label)}">'
                      f'<img src="{thumb}" alt="" width="480" height="360" loading="lazy"><span></span></button>')
        else:  # its channel keeps it to YouTube: no embedded player, a link (UX, the user 14 Dec 2026)
            player = yt_card(top["id"], label, thumb)
        opens = (f'<small class="yto">{e(yt_opens(top["channel"]))}</small>' if not top.get("embed", True) else "")
        if fr:
            others = len(here) - 1
            here_html = (f'<section class="here"><h2>À voir depuis la France</h2>{player}'
                         f'<p><b>{e(fmt_name(top, league))}</b> · {e(top["channel"])}'
                         f'{" <span class=tag>officiel</span>" if top.get("official") else ""} · {LANG.get(top["lang"], top["lang"])} · '
                         f'{minutes(top["dur"])}{opens}</p>'
                         + (f'<p class="muted">{others} autre{"s" if others > 1 else ""} version{"s" if others > 1 else ""} '
                            f'passe{"nt" if others > 1 else ""} aussi en France, dans le tableau ci-dessous.</p>' if others else "")
                         + "</section>")
        else:
            # Where the reader is, the script (GEO_JS) says which versions play there, and puts one of
            # them in the player if the first one does not play there.
            others = len(vids) - 1
            geo = {"one": TEXTS[L]["geo_some"][0], "many": TEXTS[L]["geo_some"][1],
                   "none": TEXTS[L]["geo_none"].replace("{vpn}", vpn), "tag": T("geo_tag"),
                   "official": T("official")}
            here_html = (f'<section class="here" data-r="{e(region_attr(top))}" data-yt="{e(yt_watch())}" '
                         f'data-geo="{e(json.dumps(geo, ensure_ascii=False))}"><h2>{T("watch")}</h2>{player}'
                         f'<p class="top"><b>{e(fmt_name(top, league))}</b> · {e(top["channel"])}'
                         f'{" <span class=tag>" + T("official") + "</span>" if top.get("official") else ""} · '
                         f'{LANG.get(top["lang"], top["lang"])} · {minutes(top["dur"])} · {e(where(top))}{opens}</p>'
                         + (f'<p class="muted">{plural("others", others)}</p>' if others else "")
                         + (f'<p class="muted vpn">{T("nowhere_all", vpn=vpn)}</p>'
                            if not any(everywhere(v) for v in vids) else "")
                         + "</section>")
    else:
        here_html = ('<section class="here"><h2>À voir depuis la France</h2><p>Aucune version de ce match ne passe en France '
                     'sans VPN. Les chaînes qui l’ont publié réservent leurs vidéos à leur pays. '
                     '<a href="/#vpn">À quoi sert un VPN ?</a></p></section>') if fr else ""

    rows = []
    for v in vids:
        ok = plays_here(v)
        cells = (f'<td><a href="https://www.youtube.com/watch?v={e(v["id"])}">{e(fmt_name(v, league))}</a>'
                 f' · {e(v["channel"])}{" <span class=tag>" + ("officiel" if fr else T("official")) + "</span>" if v.get("official") else ""}'
                 f'<span class="t">{e(v["title"])}</span></td>'
                 f'<td>{LANG.get(v["lang"], e(v["lang"]))}</td><td class="d">{minutes(v["dur"])}</td>'
                 f'<td>{where_cell(v, fr and ok)}</td>')
        # No « En France » column: the version that plays in the page's country says so in « Où elle passe »,
        # in green (UX, the user 15 Dec 2026). Other languages: GEO_JS adds it for the reader's country.
        if fr:
            rows.append(f'<tr>{cells}</tr>')
        else:
            rows.append(f'<tr data-r="{e(region_attr(v))}" data-id="{e(v["id"])}" data-embed="{int(v.get("embed", True))}" '
                        f'data-opens="{e(yt_opens(v["channel"]))}" '
                        f'data-line="{e(info(v))}">{cells}</tr>')
    checked = [v.get("region_checked") or m.get("checked") for v in vids]
    checked_on = datetime.fromtimestamp(min(c for c in checked if c), timezone.utc).astimezone(tz()) if any(checked) else None

    rl = "" if fight else round_label(m)
    crumbs = [("Ralenti", home_url()), (explore(), f"{P()}/match/"),
              (lname, f"{P()}/match/{league}/" if listed else None),
              (phase_strip(rl),
               f"{P()}/match/{league}/#{anchor(rl)}" if listed and anchor(rl) in (rounds_shown or ()) else None), (name, None)]
    if fight:
        crumbs[3] = (mma_short(fight["night"]["name"]), f"{P()}/match/{league}/#{fight['night']['slug']}")
        crumbs[4] = (f"{MMA_SURNAME(m['home']['name'])} vs {MMA_SURNAME(m['away']['name'])}", None)
    if fr:
        head = ("<th>Version</th><th>Langue</th><th>Durée</th><th>Où elle passe</th>")
        checked_p = (f'Pays revus chaque semaine, inchangés depuis le {long_date(checked_on)}. Une chaîne peut changer ses restrictions ou retirer une vidéo.'
                     if checked_on else "")
        cta = f'Tous les résumés {e(de(the))} sur ta télé, sans chercher chaîne par chaîne.'
        h1, all_v, disc = f"Résumé {e(name)}", f"Toutes les versions ({len(vids)})", "Découvrir Ralenti"
    else:
        head = "".join(f"<th>{x}</th>" for x in TEXTS[L]["th"])
        checked_p = T("checked", date=long_date(checked_on)) if checked_on else ""
        cta, h1 = e(T("cta_match", the=the)), e(T("h1", name=name))
        all_v, disc = T("all_versions", n=len(vids)), T("discover")
    # The invitation, right under the video (the content agent's proposal 01; the user, 29 Dec 2026: « Oui, essayer de
    # grouper avec une mise à jour d'ici demain ou au 31. »): it opens /web/, which shows the latest highlights with
    # nothing to install. French pages without a version that plays in France say what Ralenti would show there;
    # the other languages know the reader's country in the script only, and keep the one text. That text is a title
    # and a button on one line, without the sentence between them (the user, 31 Dec 2026, to UX's mock-up: « C, on
    # peut mettre en place rapidement. »): 86 px high on a desktop instead of 148.
    if fr and not any(plays_here(v) for v in vids):
        # No title there, and what a VPN would open (the user, 31 Dec 2026, to the content agent's third draft:
        # « ça me semble mieux oui. »).
        # Fourth draft (the user, 2 Jan 2027: « oui, valide cette phrase. »): « visibles hors de France », true of a
        # league's or a club's own channel too, and where they are.
        inv = ("", "Ceci dit, il existe une version visible hors de France, accessible grâce à un VPN\u00a0commercial. "
               "Elle est dans le tableau ci-dessous." if len(vids) == 1 else
               f"Ceci dit, il existe {len(vids)} versions visibles hors de France, accessibles grâce à un VPN\u00a0commercial. "
               "Elles sont dans le tableau ci-dessous.", "Voir les résumés d’autres matchs")
    elif fr:
        inv = ("Envie d’en voir d’autres ?", "", "Voir les derniers résumés")
    else:
        inv = (T("invite_h"), "", T("invite_btn"))
    invite = (f'<div class="cta invit{"" if inv[1] else " c"}"><div class="it">{f"<b>{e(inv[0])}</b>" if inv[0] else ""}'
              f'{f"<span>{e(inv[1])}</span>" if inv[1] else ""}</div>'
              f'<a class="btn" href="/web/">{e(inv[2])}</a></div>')
    linked = e(name) if fight else f'{team_link(league, m[first])}{" @ " if at else " – "}{team_link(league, m[second])}'
    h1 = h1.replace(e(name), linked, 1) if e(name) in h1 else h1
    body = f"""{crumbs_nav(crumbs)}
<h1>{h1.replace(" – ", "\u00a0– ").replace(" @ ", "\u00a0@ ")}</h1>
{f'<p class="score">{score(s["home"], s["away"], " @ " if at else " – ")}</p>' if s else ''}
{f'<p class="thru">{e(through_line(m, league))}</p>' if through_line(m, league) else ''}
{f'<p class="res">{e(mma_result(fight["bout"], long=True))}</p>' if fight and mma_result(fight["bout"], long=True) else ''}
<p class="sub">{when_line if fight else f"{e(lname)} · {when_line}"}</p>
{here_html}
{invite}
{mma_facts(m) if fight else facts(m, league, nxt or {})}
<h2>{all_v}</h2>
<p>{summary(m, e(name))}</p>
<table><thead><tr>{head}</tr></thead>
<tbody>{''.join(rows)}</tbody></table>
{f'<p class="muted" style="margin-top:.8rem;font-size:.85rem">{checked_p}</p>' if checked_p else ''}
<style>{LEAGUE_CSS}{ROUND_CSS}{MMA_CSS if fight else ""}</style>
{mma_night_box(league, fight["night"], me=fight["bout"]) if fight else
 ('<div class="nba">' + round_box(m, league, neighbours, current or []) + "</div>") if league == "nba" else
  round_box(m, league, neighbours, current or [])}"""

    # Google's Events report wants a place and a date on every event (Search Console, 10 Dec 2026):
    # the game is described only where its stadium is known, and the league is no longer a second,
    # dateless event (superEvent). EventScheduled stays for played games: schema.org has no "played".
    image = share_picture(m["videos"], league)  # a thumbnail without the score when one of the game's sources has one
    event = None
    venue = m.get("stadium") or ({"name": NBA.arena(m)} if league == "nba" and NBA.arena(m) else None)
    if venue:
        teams = [{"@type": "SportsTeam", "name": home}, {"@type": "SportsTeam", "name": away}]
        start = datetime.fromisoformat(m["date"].replace("Z", "+00:00"))
        event = {"@context": "https://schema.org", "@type": "SportsEvent", "name": name,
                 "sport": "Basketball" if league == "nba" else "Football",
                 "startDate": m["date"], "endDate": (start + timedelta(hours=2)).isoformat().replace("+00:00", "Z"),
                 "url": url, "eventStatus": "https://schema.org/EventScheduled",
                 "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
                 "description": f"{name}, {lname}.", "homeTeam": teams[0], "awayTeam": teams[1], "performer": teams,
                 "location": {"@type": "Place", "name": venue["name"]}}
        if venue.get("city"):
            city = venue["city"]
            event["location"]["address"] = {"@type": "PostalAddress", "addressLocality":
                                            city if fr else city_name(city)}
        if image:
            event["image"] = [image[0]]
        # Who runs the competition: UEFA for its cups, else the league itself.
        event["organizer"] = ({"@type": "Organization", "name": "UEFA", "url": "https://www.uefa.com"}
                              if league in ("ucl", "uel", "uecl", "unl") else {"@type": "Organization", "name": lname})
        if m.get("referee"):
            event["referee"] = {"@type": "Person", "name": m["referee"]}
    ld = ([event] if event else []) + [
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Ralenti", "item": SITE + home_url()},
              {"@type": "ListItem", "position": 2, "name": explore(), "item": f"{SITE}{P()}/match/"}]
          + ([{"@type": "ListItem", "position": 3, "name": lname, "item": f"{SITE}{P()}/match/{league}/"}] if listed else [])
          + [{"@type": "ListItem", "position": 4 if listed else 3, "name": name, "item": url}]}]
    # The version to watch first, then each video of the league's own channel.
    for v in ([top] if top else []) + [v for v in official if not top or v["id"] != top["id"]]:
        fmt = fmt_name(v, league)
        ld.append({"@context": "https://schema.org", "@type": "VideoObject", "name": v["title"],
                   "description": (f"{fmt} de {name} ({lname}), publié par {v['channel']}." if fr else
                                   T("video_desc", name=name, league=lname, fmt=lower(fmt), channel=v["channel"])),
                   "thumbnailUrl": f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg",
                   "uploadDate": datetime.fromtimestamp(v["published"], timezone.utc).isoformat(),
                   "duration": iso_duration(v["dur"]), "inLanguage": v["lang"],
                   "embedUrl": f"https://www.youtube.com/embed/{v['id']}"})
    # The preview shows the version to watch first (else the first one): YouTube's largest
    # thumbnail (see probe_thumbnails), picked above.
    # A link to a match page never tells the score (Threads, a message, a chat: « no score, ever », the user's rule
    # for the account, 10 Dec 2026; seen by the user on a Threads card, 20 Dec 2026). Google's title keeps it.
    return page(title, desc, url, body, ld, image, share_title=MARK.sub(r"\3", share))


def home_url() -> str:
    """The site's home in the page's language."""
    return home()


# Outside French, where the reader is (geo.ralenti.app, the Worker /web uses): the versions that play
# there get a tag, a line says how many, and if the first version does not play there, the player takes
# one that does. Without it (no script, no answer), the page is whole as it is.
GEO_JS = """
(function () {
  var box = document.querySelector(".here[data-geo]"), rows = [].slice.call(document.querySelectorAll("tr[data-r]"));
  if (!box || !rows.length || !window.fetch) return;
  var T = JSON.parse(box.dataset.geo);
  function plays(r, cc) { if (!r) return true; var p = r.split(" "); return p[0] === "a" ? p.indexOf(cc, 1) > 0 : p.indexOf(cc, 1) < 0; }
  fetch("https://geo.ralenti.app/", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (g) {
    var cc = g && typeof g.country === "string" && /^[A-Z]{2}$/.test(g.country) ? g.country : null;
    if (!cc) return;
    var name = cc;
    try { name = new Intl.DisplayNames([document.documentElement.lang], { type: "region" }).of(cc) || cc; } catch (e) {}
    // English says « in the US », as the table's own lines do (UX).
    var THE = { US: "the US", GB: "the UK", NL: "the Netherlands", PH: "the Philippines", AE: "the UAE",
                CZ: "the Czech Republic", DO: "the Dominican Republic", BS: "the Bahamas", GM: "the Gambia" };
    if (document.documentElement.lang === "en" && THE[cc]) name = THE[cc];
    var ok = rows.filter(function (tr) { return plays(tr.dataset.r, cc); });
    ok.forEach(function (tr) {
      var t = document.createElement("span"), r = (tr.dataset.r || "").split(" ");
      t.className = "pok"; t.textContent = T.tag.replace("{c}", name);
      // The reader's country is the only one: the green mark alone, not the country twice (UX).
      if (r[0] === "a" && r.length === 2 && r[1] === cc) tr.cells[3].textContent = "";
      tr.cells[3].appendChild(t);
    });
    var p = document.createElement("p"); p.className = "geo";
    if (ok.length) p.textContent = (ok.length === 1 ? T.one : T.many).replace("{c}", name).replace("{k}", ok.length).replace("{n}", rows.length);
    else {  // the reader's own sentence, with its VPN link, in place of the general one
      p.innerHTML = T.none.replace("{c}", name.replace(/[&<>"]/g, "")).replace("{n}", rows.length);
      var gen = box.querySelector(".vpn"); if (gen) gen.remove();
    }
    var after = box.querySelector(".top");
    if (after) after.after(p); else box.appendChild(p);
    var pl = box.querySelector(".player"), alt = ok.filter(function (tr) { return tr.dataset.embed === "1"; })[0];
    if (pl && pl.tagName === "BUTTON" && alt && !plays(box.dataset.r, cc)) {
      pl.dataset.id = alt.dataset.id;
      pl.querySelector("img").src = "https://i.ytimg.com/vi/" + alt.dataset.id + "/hqdefault.jpg";
      pl.setAttribute("aria-label", alt.dataset.line);
      if (after) after.textContent = alt.dataset.line;
    } else if (pl && ok.length && !alt && !plays(box.dataset.r, cc)) {
      // Only versions their channel keeps to YouTube play here: the first of them, as « Voir sur YouTube » (UX).
      var v = ok[0], a = document.createElement("a");
      a.className = "player ytc"; a.href = "https://www.youtube.com/watch?v=" + v.dataset.id;
      a.setAttribute("aria-label", v.dataset.line);
      a.innerHTML = '<img src="https://i.ytimg.com/vi/' + v.dataset.id + '/hqdefault.jpg" alt=""><b class="go"><i class="yt" aria-hidden="true"></i></b>';
      a.querySelector(".go").appendChild(document.createTextNode(box.dataset.yt || "YouTube"));
      pl.replaceWith(a);
      if (after) {
        after.textContent = v.dataset.line;
        var o = document.createElement("small"); o.className = "yto"; o.textContent = v.dataset.opens; after.appendChild(o);
      }
    }
  }).catch(function () {});
})();
"""


STAGES = {"PLAYOFFS": "Barrages", "LAST_16": "Huitièmes de finale", "QUARTER_FINALS": "Quarts de finale",
          "SEMI_FINALS": "Demi-finales", "FINAL": "Finale"}


STAGES_OF = {"PLAYOFFS": "des barrages", "LAST_16": "des huitièmes de finale", "QUARTER_FINALS": "des quarts de finale",
             "SEMI_FINALS": "des demi-finales", "FINAL": "de la finale"}


def others_heading(m: dict, league: str) -> str:
    """"Les autres matchs de la 14e journée de Premier League", or of the stage, or of the week."""
    lname, the = league_names(league)
    if is_night(m):
        return f"Les autres matchs de la {round_label(m)[0].lower() + round_label(m)[1:]}"
    of = ("d’" if lname[0] in "AEIOUÉ" else "de ") + lname
    r = m.get("round") or {}
    md = r.get("md") or m.get("matchday")
    nth = f"{md}{'re' if md == 1 else 'e'}" if md else ""
    if r.get("stage") in STAGES_OF:
        return f"Les autres matchs {STAGES_OF[r['stage']]} {de(the)}"
    if r.get("stage") and CUP.stage("fr", r["stage"]):
        return f"Les autres matchs {de(the)}, {CUP.stage('fr', r['stage'])}"
    if md:
        return f"Les autres matchs de la {nth} journée {of}"
    return f"Les autres matchs {of}, {round_label(m)[0].lower() + round_label(m)[1:]}"


NIGHTS: dict[str, tuple[int, datetime]] = {}  # an NBA night's label -> its number and its morning (Paris)


def nw(key: str, **kw) -> str:
    """An NBA word in the page's language."""
    return NBA.W[L][key].format(**kw) if kw else NBA.W[L][key]


def night_label(m: dict) -> str:
    """« Nuit de lundi à mardi 16 déc. »: the NBA's round, named by the evening it starts and the morning it ends,
    in Paris (UX: one does not look for the game on the evening before)."""
    mo = NBA.morning(m)
    ev = mo - timedelta(days=1)
    label = nw("night", a=day_name(ev), b=day_name(mo), d=mo.day, d0=ev.day, mon=short_month(mo))
    if L == "zh-hant":  # « 12月21–22日之夜 », as the page's title, not « 週一深夜至12月22日 週二 » (UX, 21 Dec 2026)
        label = TITLE.TEXTS[L]["night"].format(span=days_span(ev, mo))
    NIGHTS[label] = (m["round"]["night"], mo)
    return label


def night_long(m: dict) -> str:
    """« nuit du samedi 12 au dimanche 13 décembre », for the match page."""
    mo = NBA.morning(m)
    ev = mo - timedelta(days=1)
    month = MONTHS[mo.month - 1] if L == "fr" else TEXTS[L]["months"][mo.month - 1]
    return nw("night_long", a=nw("dm", wd=day_name(ev), d=ev.day, month=MONTHS[ev.month - 1] if L == "fr" else TEXTS[L]["months"][ev.month - 1]), b=nw("dmm", wd=day_name(mo), d=mo.day, month=month))


def is_night(m: dict) -> bool:
    return bool((m.get("round") or {}).get("night"))


CUP_LABELS: dict[str, str] = {}  # a cup round's name in the language being written -> its stage (round_label)


def round_label(m: dict) -> str:
    """The group a game is listed under: its round, else the week it was played."""
    r = m.get("round") or {}
    if r.get("night"):
        return night_label(m)
    stage = r.get("stage")
    md = r.get("md") or m.get("matchday")
    fr = L == "fr"
    cup_name = CUP.stage(L, stage, m.get("league") or "") if stage else None
    if cup_name:  # a national cup's round: « 32es de finale », « 2e tour », « Third round » (the FA Cup's own word)
        CUP_LABELS[cup_name] = stage
        return cup_name
    if stage in STAGES:
        return STAGES[stage] if fr else TEXTS[L]["stages"][stage]
    if stage == "LEAGUE_STAGE" and md and r.get("tier"):  # the Nations League: one round per league, A to D
        return f"Ligue {r['tier']} · Journée {md}" if fr else f'{T("tier", t=r["tier"])} · {T("matchday", n=md)}'
    if stage == "LEAGUE_STAGE" and md:
        return f"Phase de ligue · Journée {md}" if fr else T("league_phase", n=md)
    if md:
        return f"Journée {md}" if fr else T("matchday", n=md)
    d = when(m["date"])
    tuesday = d - timedelta(days=(d.weekday() - 1) % 7)  # weeks run Tuesday to Monday, as in the app
    if not fr:
        return T("week_of", date=day_mon(tuesday))
    return f"Semaine du {'1er' if tuesday.day == 1 else tuesday.day} {MONTHS[tuesday.month - 1]}"


def with_schedule(games: list[dict], schedule: list[dict]) -> list[dict]:
    """The games with a page, and the other games of the rounds they mostly fill (from
    schedule.json), so that a played round is listed whole: those without a page say "résumé
    bientôt", or "reporté", or only their score once their videos are past due or gone (the user,
    11 Dec 2026). Rounds without a page (dropped, or just played) are left as they are."""
    if not schedule:
        return games
    def md(g):
        r = g.get("round") or {}
        return r.get("md") or g.get("matchday")
    pairs = {(md(g), frozenset((g["home"]["key"], g["away"]["key"]))) for g in games}
    have: dict[int, int] = {}
    for g in games:
        have[md(g)] = have.get(md(g), 0) + 1
    # A round kept has a page (backend kept_rounds): all its games. And a round played after a round with a
    # page is closed, not hidden (the user, 27 Dec 2026): its games are listed without a link while they wait
    # for a second version, the two-versions rule holding their pages back.
    # From the oldest round with a page on (forge, 27 Dec 2026: the round listed must not go again when a game of
    # the next one gets its page first). Not the NBA's nights, which are no rounds.
    oldest = min((m for m in have if isinstance(m, int)), default=None)
    extra = [dict(g, videos=[]) for g in schedule
             if (md(g), frozenset((g["home"]["key"], g["away"]["key"]))) not in pairs
             and (have.get(md(g), 0) >= 1 or (oldest is not None and isinstance(md(g), int) and md(g) > oldest
                                              and not (g.get("round") or {}).get("night")))]
    return sorted(games + extra, key=lambda g: g["date"], reverse=True)


def fr_n(n: int, word: str) -> str:
    """« 1 but », « 2 buts », « 0 but »: French counts (forge, 2 Jan 2027: the MLS's final said « 1 buts »)."""
    return f"{n} {word}{'s' if n > 1 else ''}"


def under_way(current: list[dict]) -> tuple[list[dict], list[dict]]:
    """A round's games played, and the games it counts: those put off far from the others are not of its days (the
    league page's box leaves them out too: « 7 matchs », not 9, with two games moved to January)."""
    usual = [c for c in current if not (c["status"] in ("SCHEDULED", "TIMED", "POSTPONED") and moved(c, current))]
    return [c for c in usual if c["status"] not in ("SCHEDULED", "TIMED", "POSTPONED")], usual


def moved(g: dict, gs: list[dict]) -> bool:
    """A game put off far from the rest of its round (more than four days after its usual day)."""
    ds = sorted(when(o["date"]) for o in gs)
    return when(g["date"]) - ds[len(ds) // 2] > timedelta(days=4)


def whole_rounds(games: list[dict]) -> dict[str, list[dict]]:
    """The rounds a league page lists, newest first: every game of each, and no round skipped.

    A round counts as whole when it has as many games as half the clubs seen in the league
    (Ligue 1: 18 clubs, 9 games). The newest rounds still being played are left out until they
    are whole; going back, the list stops at the first round with a game missing. Games outside
    a numbered round (knockout stages, weeks) are listed as before, after nothing is cut."""
    numbered: dict[tuple, list[dict]] = {}  # (matchday, tier) -> games; the tier only in the Nations League
    other: dict[str, list[dict]] = {}
    for g in games:  # newest first
        r = g.get("round") or {}
        md = ((r.get("md") or g.get("matchday")) if r.get("stage") in (None, "REGULAR_SEASON", "LEAGUE_STAGE")
              and not r.get("night") else None)  # an NBA night: listed whole as it is, newest first
        if md:
            numbered.setdefault((int(md), r.get("tier") or ""), []).append(g)
        else:
            other.setdefault(round_label(g), []).append(g)
    out: dict[str, list[dict]] = dict(other)
    kept = []
    for tier in sorted({t for _, t in numbered}):
        # A tier's round is whole with the games its schedule has (« of »), else half the clubs seen
        clubs = {t["key"] for (_, tt), gs in numbered.items() if tt == tier for g in gs for t in (g["home"], g["away"])}
        started = False
        for md in sorted((m for m, tt in numbered if tt == tier), reverse=True):
            gs = numbered[(md, tier)]
            size = (gs[0].get("round") or {}).get("of") or len(clubs) // 2
            if len(gs) >= size:
                started = True
                kept.append((md, tier, sorted(gs, key=lambda g: g["date"])))
            elif started:
                break
    for md, tier, gs in sorted(kept, key=lambda x: (-x[0], x[1])):  # newest matchday first, League A first
        out[round_label(gs[0])] = gs
    return out


def current_label(current: list[dict]) -> str:
    """"Journée 14 · à venir" before its first game, "Journée 14 · en cours" after."""
    started = any(c["status"] not in ("SCHEDULED", "TIMED") for c in current)
    return f'{round_label(current[0])} · {state_word(started)}'


def state_word(started: bool) -> str:
    """"en cours" or "à venir", for a round."""
    if L == "fr":
        return "en cours" if started else "à venir"
    return T("under_way") if started else T("to_come")


def phase_strip(label: str) -> str:
    """The round's label without its phase ("Journée 6" for "Phase de ligue · Journée 6"); a tier stays
    ("Ligue A · Journée 6": four rounds share the number)."""
    if tier_in(label):
        return label
    return label.split(" · ", 1)[1] if " · " in label else label


def tier_in(label: str) -> str | None:
    """The tier a round's label starts with: "A" for "Ligue A · Journée 6" (round_label), else None."""
    pat = "Ligue {t}" if L == "fr" else TEXTS[L].get("tier")
    if not pat:
        return None
    m = re.match(re.escape(pat).replace(re.escape("{t}"), "([A-D])") + " · ", label)
    return m.group(1) if m else None


SOON = {"FINISHED": "bientôt", "IN_PLAY": "en cours", "PAUSED": "en cours", "POSTPONED": "reporté",
        "SUSPENDED": "interrompu", "CANCELLED": "annulé"}


LEAGUE_CSS = """
.season { display: inline-block; margin: .9rem 0 0; color: var(--accent-ink); font-weight: 600; text-decoration: none; }
.season:hover { text-decoration: underline; }
.syn { color: var(--muted); font-size: .95rem; margin: .4rem 0 0; } .syn b { color: var(--ink); font-weight: 600; }
.strip { display: flex; gap: .4rem; flex-wrap: wrap; margin: 1rem 0 1.2rem; }
.strip a { font-weight: 600; font-size: .85rem; padding: .3rem .7rem; border-radius: 99px; background: var(--pill); color: var(--ink3); text-decoration: none; }
.strip a.on { background: var(--ink); color: var(--bg); } .strip a.up { border: 1px solid var(--accent-line); color: var(--accent-ink); background: none; }
.nx { border: 1.5px solid var(--accent-line); border-radius: 14px; padding: .9rem 1rem .8rem; margin-bottom: 1.3rem; background: linear-gradient(color-mix(in srgb, var(--accent) 6.275%, transparent), transparent); }
.rh { display: flex; align-items: baseline; gap: .6rem; flex-wrap: wrap; }
.rh h2 { font-size: 1.6rem; margin: 0; } .rh span { color: var(--muted); font-size: .85rem; }
.nx .rh span { color: var(--accent-ink); font-weight: 600; text-transform: uppercase; letter-spacing: .06em; }
.eta { margin: .5rem 0 .7rem; font-size: .92rem; color: var(--ink2); line-height: 1.45; } .eta b { color: var(--accent-ink); font-weight: 600; }
.days { display: grid; grid-template-columns: repeat(3, 1fr); gap: .9rem; }
.d h3 { margin: 0 0 .25rem; font-size: .78rem; color: var(--muted); text-transform: uppercase; letter-spacing: .06em; font-weight: 600; }
.d p { margin: 0; padding: .2rem 0; font-size: .92rem; display: flex; gap: .5rem; } .d p i { font-style: normal; color: var(--muted); width: 2.6rem; flex: none; }
.rd { margin-top: .4rem; } .rd > .rh { padding: .6rem 0 .4rem; border-bottom: 1px solid var(--line); }
.rd + .rd { margin-top: 1.6rem; } .tier .rh { padding: .7rem 0 .3rem; } .tier .rh h3 { font-size: 1.15rem; margin: 0; }
.hl { font-size: .85rem; margin: .5rem 0 .4rem; color: var(--muted); } .hl a { color: var(--ink); font-weight: 600; text-decoration: none; }
.g { display: grid; grid-template-columns: 1fr 1fr; column-gap: 1.5rem; }
.r { display: grid; grid-template-columns: 3rem 1fr 3rem 1fr 4.6rem; align-items: center; gap: .5rem; padding: .4rem .25rem; border-bottom: 1px solid var(--rule); font-size: .92rem; color: var(--ink4); text-decoration: none; }
a.r:hover { background: var(--pill); }
.r .t { color: var(--muted); font-size: .75rem; line-height: 1.2; } .r .h { text-align: right; }
.r .s { font: 800 1.05rem/1.3 "Big Shoulders", Impact, sans-serif; text-align: center; background: var(--pill); border-radius: 6px; color: var(--ink); }
.r .v { color: var(--muted); font-size: .75rem; text-align: right; } .r .w { font-weight: 600; color: var(--ink); }
.r.nv > :not(.t) { opacity: .55; }  /* a game without video: no page to open, paler (UX) */
details.old { border-bottom: 1px solid var(--line); }
details.old summary { display: flex; align-items: center; gap: .8rem; padding: .65rem .25rem; font-size: .9rem; cursor: pointer; list-style: none; }
details.old summary::-webkit-details-marker { display: none; }
details.old summary b { font: 800 1.15rem/1 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; width: 7.5rem; flex: none; }
details.old summary span { color: var(--muted); } details.old summary em { font-style: normal; margin-left: auto; color: var(--accent-ink); transition: transform .15s; }
details.old[open] summary em { transform: rotate(90deg); }
/* Right to left: the chevron is kept out of the text's direction (a browser may or may not mirror « › » itself), then turned by us: « ‹ » closed, down when open */ details.old summary em { direction: ltr; unicode-bidi: isolate; display: inline-block; } html[dir=rtl] details.old:not([open]) summary em { transform: scaleX(-1); } html[dir=rtl] details.old[open] summary em { transform: rotate(90deg); } details.old .g { margin: 0 0 .8rem; }
.olds { margin-top: 1rem; }
.nx .late { margin: .6rem 0 0; color: var(--muted2); font-size: .9rem; }
.teams { display: flex; gap: .35rem; flex-wrap: wrap; margin: -.4rem 0 1.2rem; }
.teams button { font: 600 .78rem/1 Barlow, system-ui, sans-serif; padding: .35rem .65rem; border-radius: 99px; border: 0; background: var(--pill); color: var(--ink3); cursor: pointer; white-space: nowrap; }
.teams button.on { background: var(--ink); color: var(--bg); }
[hidden] { display: none !important; }
.find { position: relative; margin: 0 0 1.4rem; }
.find input { width: 100%; box-sizing: border-box; font: inherit; padding: .75rem 1rem; border-radius: 12px;
  border: 1px solid color-mix(in srgb, var(--ink) 12.16%, transparent); background: var(--pill); color: var(--ink); }
.find ul { list-style: none; margin: .3rem 0 0; padding: 0; position: absolute; left: 0; right: 0; z-index: 2;
  background: var(--panel); border: 1px solid color-mix(in srgb, var(--ink) 12.16%, transparent); border-radius: 12px; max-height: 20rem; overflow: auto; }
.find li a { display: flex; gap: .6rem; align-items: center; padding: .55rem .9rem; color: var(--ink); text-decoration: none; }
.find li a:hover, .find li a:focus { background: color-mix(in srgb, var(--ink) 7.06%, transparent); }
.find li small { color: var(--muted2); margin-left: auto; }
.find li .al { color: var(--muted2); font-size: .85em; margin-left: -.25rem; }
.find .none { margin: 0; padding: 0 1rem; color: var(--muted2); font-size: .85rem; line-height: 1.3; }
.find .none:not(:empty) { margin-top: .4rem; }
.lt { font-size: 3rem; line-height: 1; margin: .4rem 0 .3rem; }
.hd { display: flex; justify-content: space-between; align-items: center; gap: 1.2rem; } .hd .syn { margin: 0; }
.tf input { padding-right: 2.6rem; } .tf input::-webkit-search-cancel-button { display: none; }
.tf .clr { position: absolute; right: .35rem; top: .35rem; width: 2.1rem; height: 2.1rem; border: 0; border-radius: 8px; background: color-mix(in srgb, var(--ink) 7.84%, transparent); color: var(--ink); font: 600 1.1rem/1 Barlow, system-ui, sans-serif; cursor: pointer; }
.tf .clr:hover { background: color-mix(in srgb, var(--ink) 14.9%, transparent); }
.tf { width: 19rem; flex: none; margin: 0; } .tf ul { max-height: 18rem; } .tf li a { padding: .45rem .9rem; }
.tf details summary { cursor: pointer; color: var(--accent-ink); font-weight: 600; } .tf details ul { position: static; }
.fr { display: flex; gap: .5rem; margin: 1.3rem 0 .9rem; }
.fr .bk { flex: 0 0 2.6rem; border: 0; border-radius: 12px; background: var(--pill); color: var(--ink); font: 700 1.2rem/1 Barlow, system-ui, sans-serif; cursor: pointer; }
.cards { display: flex; gap: .5rem; overflow-x: auto; scroll-snap-type: x proximity; scrollbar-width: none; flex: 1; }
.cards::-webkit-scrollbar { display: none; }
.fc { flex: 0 0 calc((100% - 2.5rem) / 6); box-sizing: border-box; scroll-snap-align: end; display: flex; flex-direction: column; padding: .6rem .75rem; border-radius: 12px; background: var(--panel); color: var(--muted); font-size: .8rem; line-height: 1.35; text-decoration: none; border: 1.5px solid var(--card-line); }
.fc b { font: 800 1.4rem/1.1 "Big Shoulders", Impact, sans-serif; color: var(--ink); }
.fc.on { background: var(--pick); color: var(--pick-ink); border-color: transparent; } .fc.on b { color: var(--bg); }
.fc.up { background: none; border-color: var(--accent-line); color: var(--accent-ink); } .fc.up b { color: var(--accent-ink); }
a.fc:hover { border-color: color-mix(in srgb, var(--ink) 25.1%, transparent); } a.fc.up:hover { border-color: var(--accent-line); }
details.nx { padding: 0; }
details.nx summary { display: flex; align-items: center; gap: .9rem; padding: .75rem 1.1rem; cursor: pointer; list-style: none; flex-wrap: wrap; }
details.nx summary::-webkit-details-marker { display: none; }
details.nx summary b { font: 800 1.25rem/1.1 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; }
details.nx summary .e { color: var(--ink2); font-size: .92rem; flex: 1 1 18rem; min-width: 0; } details.nx summary em { font-style: normal; color: var(--accent-ink); font-weight: 600; }
details.nx summary .more { margin-left: auto; color: var(--accent-ink); font-weight: 600; font-size: .92rem; }
details.nx summary .more::after { content: " ▾"; } details.nx[open] summary .more::after { content: " ▴"; }
details.nx .pg { padding: 0 1.1rem .8rem; } details.nx .eta { margin: 0 0 .7rem; font-size: .8rem; color: var(--muted); }
@media (max-width: 40rem) { .teams { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; margin-right: calc(-1 * var(--gutter)); padding-right: var(--gutter); } .teams::-webkit-scrollbar { display: none; }
  .days, .g { grid-template-columns: 1fr; }
  .hd { display: block; } .lt { font-size: 2.3rem; } .tf { width: auto; margin-top: .9rem; }
  .fr .bk { display: none; } .fc { flex-basis: 30%; }
  .cards { margin-right: calc(-1 * var(--gutter)); padding-right: var(--gutter); scroll-padding-right: var(--gutter); }
  details.nx summary { gap: .25rem .7rem; } details.nx summary .more { margin-left: 0; }
  .r { grid-template-columns: 2.4rem 1fr 2.6rem 1fr 2.2rem; gap: .35rem; font-size: .88rem; } .r.etat { grid-template-columns: 2.4rem 1fr 2.6rem 1fr fit-content(4.6rem); } details.old summary b { width: auto; } details.old summary .x { display: none; } }
/* A narrow phone: the word of a game put off or to come goes under the score; a cup's, whose names carry their
   division, below 432 px (forge's measures, 2 Jan 2027: the grid's columns cannot go under their longest word). */
@media (max-width: 22.49rem) { .r.etat { grid-template-columns: 2.4rem 1fr 2.6rem 1fr; } .r.etat .v { grid-column: 2 / -1; text-align: center; } }
@media (max-width: 26.99rem) { .g:has(.dv) .r.etat { grid-template-columns: 2.4rem 1fr 2.6rem 1fr; } .g:has(.dv) .r.etat .v { grid-column: 2 / -1; text-align: center; } }
@media (max-width: 26.99rem) { .nx .g:has(.dv) .r.etat.av .v { display: none; } }
"""
LEAGUE_CSS += NBA.CSS  # the sigles, the wider score column, the tabs, the standings

WEEKDAYS_SHORT = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]


def hm(d: datetime) -> str:
    """« 20:45 »; « 20.45 » where the language writes the time with a dot (Indonesian: "hm_sep")."""
    return f"{d.hour:02d}{':' if L == 'fr' else TEXTS[L].get('hm_sep', ':')}{d.minute:02d}"


def date_span(games: list[dict]) -> str:
    """"4 – 6 déc.", "30 oct. – 2 nov.", "9 déc."; games put off far away left out (see moved)."""
    ds = sorted(when(g["date"]) for g in games if not moved(g, games)) or sorted(when(g["date"]) for g in games)
    return days_span(ds[0], ds[-1])


def days_span(a: datetime, b: datetime) -> str:
    if a.date() == b.date():
        return day_mon(a)
    if a.month == b.month:
        return f"{a.day} – {b.day} {SHORT_MONTHS[b.month - 1]}" if L == "fr" else T("span_month", a=a.day, b=b.day, mon=short_month(b))
    return f"{day_mon(a)} – {day_mon(b)}" if L == "fr" else T("span", a=day_mon(a), b=day_mon(b))


# ---------- The league pages' title and description: the last round played (title_texts.py) ----------

def last_round(games: list[dict], others: list[dict] = ()) -> tuple[dict, datetime] | None:
    """The last round played: its latest game with a video, and that game's day (Paris time in French, UTC
    elsewhere, as the page's own dates before the visitor's clock converts them). Nothing here looks at the hour
    of the build. A numbered round's game played more than four days from the rest of its round (put off, or
    brought forward: [others], the round's games without a page, say when the rest is played) does not count:
    a game of matchday 12 played in December does not make it the last round, nor one of matchday 19."""
    dates: dict[str, list[datetime]] = {}
    seen = set()
    for g in [*games, *others]:
        if g.get("slug") not in seen:
            seen.add(g.get("slug") or id(g))
            dates.setdefault(round_label(g), []).append(when(g["date"]))
    best = None
    for g in games:
        if not g.get("videos"):
            continue
        r = g.get("round") or {}
        d, ds = when(g["date"]), sorted(dates[round_label(g)])
        league_round = r.get("stage") in (None, "REGULAR_SEASON", "LEAGUE_STAGE") and not r.get("night")
        if league_round and abs(d - ds[len(ds) // 2]) > timedelta(days=4):
            continue
        if best is None or d > best[1]:
            best = (g, d)
    # A round closed since, none of whose games has a page (one version each, when two make a page): the league page
    # lists it on top, and the title must not name an older one (the Championship said « J22 (19 déc.) » above
    # its matchday 25, forge, 2 Jan 2027). Only a league's round, every game of it played, in a league that has videos.
    status: dict[str, set] = {}
    for g in [*games, *others]:
        status.setdefault(round_label(g), set()).add(g.get("status"))
    for g in others if best else ():
        r = g.get("round") or {}
        if r.get("night") or r.get("stage") not in (None, "REGULAR_SEASON", "LEAGUE_STAGE") or not (r.get("md") or g.get("matchday")):
            continue
        d, ds = when(g["date"]), sorted(dates[round_label(g)])
        if status[round_label(g)] == {"FINISHED"} and abs(d - ds[len(ds) // 2]) <= timedelta(days=4) and d > best[1]:
            best = (g, d)
    return best


def title_names(full: str, short: str, d: datetime, stage: str = "") -> list[str]:
    """A round's names for a title, in the order they are tried: « Matchday 17 (20 Dec) », « MD17 (20 Dec) »,
    « Matchday 17 », « MD17 », and the day alone as a last resort. The day as the page writes it (day_mon), but
    « 12/20 » in Japanese: « 12月20日 » is as wide as sixteen Latin letters."""
    date = title_date(d)
    fracs = TITLE.fractions(L, stage)
    if fracs:  # a knockout round: « 1/32 de final (18 dic.) », « 1/32 (18 dic.) » before its date or its name goes
        return list(dict.fromkeys([*(TITLE.paren(L, r, date) for r in (full, *fracs)), full, fracs[0], date]))
    return [TITLE.paren(L, full, date), TITLE.paren(L, short, date), full, short, date]  # the first two: with the date


def title_date(d: datetime) -> str:
    return TITLE.TEXTS[L]["date"].format(m=d.month, d=d.day) if "date" in TITLE.TEXTS[L] else day_mon(d)


def joined(text: str) -> str:
    """« de a Taça de França » -> « da Taça de França », « di la Coppa » -> « della Coppa »: the language's
    preposition joined to the league's article, for the texts T() and mw() do not write (the cups' description said
    « de a Taça » until 20 Dec 2026)."""
    for a, b in [] if L == "fr" else [*TEXTS[L].get("contract", []), *_JOINED.get(L, ())]:
        text = text.replace(a, b)
    return text


def round_names(g: dict, d: datetime) -> list[str]:
    """The names, for a title, of the round a game belongs to (see title_names). French says « J17 » at once (the
    user's own example, and what one types). A league phase is its matchday alone (« League phase · Matchday 6 »
    would push « free » out of every European title); a week without a number is its day; an NBA night is named
    by its two dates."""
    r = g.get("round") or {}
    fr = L == "fr"
    if r.get("night"):
        mo = NBA.morning(g)
        return [TITLE.TEXTS[L]["night"].format(span=days_span(mo - timedelta(days=1), mo)), day_mon(mo)]
    stage, md = r.get("stage"), r.get("md") or g.get("matchday")
    if stage and (stage in STAGES or CUP.stage(L, stage, g.get("league") or "")):
        return title_names(round_label(g), "", d, stage)
    elif md:
        short = f"J{md}" if fr else T("md_short", n=md)
        full = short if fr else T("matchday", n=md)
    else:
        return [day_mon(d)]
    return title_names(full, short, d)


def latest_meta(lname: str, the: str, rounds: list[str], title: str, description: str,
                live: list[str] | None = None) -> tuple[str, str]:
    """A league page's title and description with its last round played ([rounds]: its names, see round_names);
    the plain ones, [title] and [description], while nothing has been played. While a round is under way the title
    names it ([live], see live_names): « Derniers résumés du Championship · J23 en cours · Ralenti » (UX, 29 Dec
    2026); the description keeps the last round played."""
    if not rounds and not live:
        return title, TITLE.description(L, [], description)
    return TITLE.title(L, title_head(lname, the), live or rounds), TITLE.description(L, rounds, description)


def live_names(current: list[dict]) -> list[str]:
    """The names, for a title, of a league's round under way: « J23 en cours », « Matchday 23 under way », then the
    round alone. Empty for a round not begun, a cup's round or a night: their titles keep the last round played."""
    if not current or is_night(current[0]):
        return []
    done, usual = under_way(current)
    if not done:  # not begun. Begun, it is under way for as long as the league page's box says so: one rule for both
        return []
    r = current[0].get("round") or {}
    md = r.get("md") or current[0].get("matchday")
    if not md or r.get("stage") not in (None, "REGULAR_SEASON", "LEAGUE_STAGE"):
        return []
    if L == "fr":
        return [f"J{md} en cours", f"J{md}"]
    full, short, gap = T("matchday", n=md), T("md_short", n=md), "" if L in ("ja", "zh-hant") else " "
    return list(dict.fromkeys([f"{full}{gap}{T('under_way')}", f"{short}{gap}{T('under_way')}", full, short]))


def league_desc(league: str) -> str:
    """A league page's own sentence: a league's, a cup's, the NBA's, an MMA league's."""
    lname, the = league_names(league)
    fr = L == "fr"
    if league in MMA.LEAGUES:
        return mw("league_desc", name=lname, the=de(the) if fr else the)
    if league in CUP.CUPS:
        return joined(CUP.w(L, "desc", of=de(the), the=the, name=lname))
    if league == "nba":
        return NBA.DESC[L]
    if fr:
        return (f"Les résumés de chaque match {de(the)}, journée par journée, avec toutes leurs versions et celles "
                f"qui passent en France.")
    return T("league_desc", name=lname, the=the)


def title_head(lname: str, the: str, key: str = "head") -> str:
    joins = [] if L == "fr" else [*TEXTS[L].get("contract", []), *_JOINED.get(L, ())]
    return TITLE.head(L, lname, the, of=de(the) if L == "fr" else "", joins=joins, key=key)


def event_meta(lname: str, the: str, event: str, short: str, d: datetime, title: str, description: str) -> tuple[str, str]:
    """An MMA league's title and description with its last night. A night that carries the league's name is written
    once, « UFC 335 highlights (12 Dec) · Ralenti », « Résumés de l’UFC 335 (12 déc.) » (UX, 20 Dec 2026), without
    « latest », which one night cannot be; a gala with a name of its own keeps the league before it."""
    names = title_names(event, short, d)
    if lname.lower() not in event.lower():
        return latest_meta(lname, the, names, title, description)
    head = title_head(event, the.replace(lname, event), "event")
    return TITLE.fit(L, [TITLE.paren(L, head, title_date(d)), head]), TITLE.description(L, names, description)


def goals(g: dict) -> int:
    sc = g.get("score") or {}
    return (sc.get("home") or 0) + (sc.get("away") or 0)


def must_see(games: list[dict]) -> dict | None:
    """The game with the most goals; on a tie, the most versions. The NBA: the most watched (UX)."""
    scored = [g for g in games if g.get("score") and g.get("videos")]
    if scored and is_night(scored[0]):
        return max(scored, key=lambda g: sum(v.get("views") or 0 for v in g["videos"]))
    return max(scored, key=lambda g: (goals(g), len(g["videos"]))) if scored else None


def game_name(g: dict, score: bool = True, league: str = "") -> str:
    sc = g.get("score")
    a, b = sides(g, league)
    return vs(g, league) + (f' {globals()["score"](sc[a], sc[b])}' if score and sc else "")


def short_label(label: str) -> str:
    """"Phase de ligue · Journée 6" -> "J6"; other labels as they are."""
    if label in NIGHTS:  # an NBA night: its morning, « mar. 16 »
        mo = NIGHTS[label][1]
        return f"{day_short(mo)} {mo.day}" if L == "fr" else TEXTS[L].get("wd_d", "{wd} {d}").format(wd=day_short(mo), d=mo.day)
    m = re.search(r"(\d+)(?!.*\d)", label) if numbered(label) else None
    if not m:
        return label
    md = f"J{m.group(1)}" if L == "fr" else T("md_short", n=m.group(1))
    t = tier_in(label)
    return f"{t} · {md}" if t else md  # "A · J6"


def ROUND_NAMES() -> set[str]:
    return set((STAGES if L == "fr" else TEXTS[L]["stages"]).values())


def numbered(label: str) -> bool:
    """A round with a number ("Journée 14", "Matchday 14"), not a week or a stage."""
    if label in NIGHTS or label in CUP_LABELS:
        return False
    if L == "fr":
        week = label.startswith("Semaine du ")
    else:  # the week's label, wherever its date goes ("Week of 7 Dec", "7 Ara. haftası")
        week = bool(re.fullmatch(re.escape(TEXTS[L]["week_of"]).replace(re.escape("{date}"), ".+"), label))
    return bool(re.search(r"\d", label)) and not week and label not in ROUND_NAMES()


def anchor(label: str) -> str:
    """#j14 for a numbered round, in every language (the round's id on the league page)."""
    if label in NIGHTS:
        return f"n{NIGHTS[label][0]}"  # #n76: an NBA night
    if label in CUP_LABELS:
        return CUP_LABELS[label].lower().replace("_", "-")  # #last-64, #round-2: the same in every language
    m = re.search(r"(\d+)(?!.*\d)", label) if numbered(label) else None
    if m:
        return f"j{m.group(1)}" + (tier_in(label) or "").lower()  # #j6a: four rounds share the number
    months = [] if L == "fr" else TEXTS[L]["months_short"]
    if months and not months[0].isascii():  # month names the slug would drop: their numbers instead
        for i, mon in sorted(enumerate(months, 1), key=lambda x: -len(x[1])):
            label = label.replace(mon, f" {i} ")
    return slug_of(label)


def slug_of(text: str) -> str:
    import unicodedata
    t = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    t = re.sub(r"[^\x00-\x7f]+", "-", t).lower()  # other scripts: a separator ("12月8日の週" -> "12-8")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def row(league: str, g: dict) -> str:
    """One thin line: day and time, home, score, away, versions; the winner in bold; a link to the page."""
    d = when(g["date"])
    sc = g.get("score") or {}
    first, second = sides(g, league)
    at = first == "away"
    h, a = sc.get(first), sc.get(second)
    hw = " w" if h is not None and a is not None and h > a else ""
    aw = " w" if h is not None and a is not None and a > h else ""
    tie = g.get("tie") or {}  # a national cup: who went through, the shoot-out, the divisions
    if tie.get("won") is not None and h is not None:
        hw, aw = (" w", "") if tie["won"] == 0 else ("", " w")
    dv = cup_tiers(tie)
    under = (CUP.w(L, "pens", a=tie["pens"][0], b=tie["pens"][1]) if tie.get("pens") else CUP.w(L, "aet") if tie.get("aet") else "")
    under = f'<span class="tab">{e(under)}</span>' if under and h is not None else ""
    t = (day_mon(d) if g.get("moved") or g.get("timed") is False else
         "" if g.get("status") == "POSTPONED" and not g.get("videos") else hm(d))
    wd = (ttime(league, g, "dhm", f"{day_short(d)}<br>{t}") if t and not g.get("moved") and g.get("timed") is not False
          else f"{day_short(d)}<br>{t}" if t else "")
    if is_night(g):  # the night says the day
        wd = ttime(league, g, "hm", hm(d))
    inner = (f'<span class="t">{wd}</span>'
             f'<span class="h{hw}">{e(g[first]["name"])}{dv[0]}</span>'
             f'<span class="s">{score(h, a, " @ " if at else "-")}{under}</span>' if h is not None else
             f'<span class="t">{wd}</span>'
             f'<span class="h">{e(g[first]["name"])}{dv[0]}</span><span class="s">{"@" if at else "–"}</span>')
    inner += f'<span class="{aw.strip()}">{e(g[second]["name"])}{dv[1]}</span>'
    if g.get("videos"):
        inner += f'<span class="v">{len(g["videos"])} v.</span>' if L == "fr" else f'<span class="v">{T("versions_short", n=len(g["videos"]))}</span>'
        return f'<a class="r" data-t="{tkeys(g)}"{cup_attr(g)} href="{P()}/match/{league}/{g["slug"]}/">{inner}</a>'
    state = SOON.get(g.get("status"), "à venir") if L == "fr" else TEXTS[L]["soon"].get(g.get("status"), T("to_come"))
    # « bientôt » until the end of the day after the game, then the score only, no page (the user, 11 Dec 2026),
    # paler (UX). It was four days: a promise not kept where the second version never comes (UX, 27 Dec 2026;
    # of 1,998 games with two versions, 80 got the second one later than that, mostly the Süper Lig's).
    if g.get("status") == "FINISHED" and datetime.now(timezone.utc) >= (
            d.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=2)):
        state = None
    if g.get("moved") and g.get("status") not in ("FINISHED", "IN_PLAY", "PAUSED"):
        state = f"reporté au {day_mon(d)}" if L == "fr" else T("postponed_to", date=day_mon(d))
    if state is None:
        return f'<div class="r nv" data-t="{tkeys(g)}"{cup_attr(g)}>{inner}<span class="v"></span></div>'
    # « etat »: a word in the last column, which is as wide as « 4 v. » on a phone (« demnächst » ran out of the
    # box). Not « st », the NBA standings' grid (nba.py), which LEAGUE_CSS carries too (forge, 29 Dec 2026).
    if g.get("moved") and g.get("status") not in ("FINISHED", "IN_PLAY", "PAUSED"):  # put off: greyed in its round (the user, 27 Dec 2026)
        return f'<div class="r nv etat" data-t="{tkeys(g)}"{cup_attr(g)}>{inner}<span class="v">{state}</span></div>'
    # « av »: the plain « à venir », which a cup's box on top already says in its heading (« 16 matchs · à venir »):
    # not repeated under each line on a phone (UX, 2 Jan 2027); « reporté au », « bientôt », « en cours » stay.
    av = " av" if g.get("status") in (None, "SCHEDULED", "TIMED") else ""
    return f'<div class="r etat{av}" data-t="{tkeys(g)}"{cup_attr(g)}>{inner}<span class="v">{state}</span></div>'


def cup_tiers(tie: dict) -> tuple[str, str]:
    """Each club's division in small after its name (« N3 », « L1 »), unless both play in the first."""
    tiers, levels = tie.get("tiers") or [None, None], tie.get("levels") or [None, None]
    if not any(l and l > 1 for l in levels):
        return "", ""
    return tuple(f'<span class="dv">{e(t)}</span>' if t else "" for t in tiers)


def cup_attr(g: dict) -> str:
    """An NBA Cup game's mark, for the « Coupe NBA » tab."""
    return ' data-cup="1"' if (g.get("round") or {}).get("cup") else ""


def tkeys(g: dict) -> str:
    return e(f'{g["home"]["key"]} {g["away"]["key"]}')


def round_stats(gs: list[dict], versions: bool = True) -> str:
    n = len(gs)
    if gs and is_night(gs[0]):  # no goals: the games and their versions
        nv = sum(len(g.get("videos", [])) for g in gs)
        if L != "fr":
            return " · ".join([plural("n_games", n)] + ([plural("n_versions", nv)] if versions else []))
        return " · ".join([f"{n} match{'s' if n > 1 else ''}"] + ([f"{nv} versions"] if versions else []))
    # A round closed before any of its games has a page (two versions): nothing is said of versions, not « 0 ».
    versions = versions and any(g.get("videos") for g in gs)
    # A league's round counts the games of its days: one put off far from them is listed with it, greyed, and
    # counted apart (UX, 29 Dec 2026: « 7 matchs » under way must not become « 9 matchs » once closed).
    r = (gs[0].get("round") or {}) if gs else {}
    if (r.get("md") or (gs and gs[0].get("matchday"))) and r.get("stage") in (None, "REGULAR_SEASON", "LEAGUE_STAGE"):
        gs = [g for g in gs if not moved(g, gs)] or gs
        n = len(gs)
    if L != "fr":
        parts = [date_span(gs), plural("n_games", n), plural("n_goals", sum(goals(g) for g in gs))]
        if versions:
            parts.append(plural("n_versions", sum(len(g.get("videos", [])) for g in gs)))
        return " · ".join(parts)
    parts = [date_span(gs), f"{n} match{'s' if n > 1 else ''}", fr_n(sum(goals(g) for g in gs), "but")]
    if versions:
        parts.append(fr_n(sum(len(g.get('videos', [])) for g in gs), "version"))
    return " · ".join(parts)


def median(xs: list[float]) -> float | None:
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def about(sec: float) -> str:
    """2 h 30 environ, rounded to a quarter of an hour."""
    q = max(1, round(sec / 900))
    h, m = divmod(q * 15, 60)
    if L != "fr":
        return T("about_hm", h=h, m=m) if h and m else T("about_h", h=h) if h else T("about_m", m=m)
    return f"{h} h {m:02d} environ" if h and m else f"{h} h environ" if h else f"{m} min environ"


def lag_phrase(sec: float, after: str) -> str:
    """"about 4 hr after the game"; past a day, in days ("the next day", "about 2 days after kick-off"), as
    a number of hours reads badly (UX). after: "game" or "kickoff". Not for French."""
    if sec < 24 * 3600:
        return T("after_" + after, about=about(sec))
    if sec < 36 * 3600:
        return T("next_day")
    return T("days_" + after, d=round(sec / 86400))


def clock(d: datetime) -> str:
    if d.hour == 0 and d.minute < 30 or d.hour == 23 and d.minute >= 30:
        return "vers minuit" if L == "fr" else T("clock_midnight")
    hh = d.hour + (1 if d.minute >= 30 else 0)
    return f"vers {hh} h" if L == "fr" else T("clock", h=hh)


def rounds_of(games: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for g in games:
        out.setdefault(round_label(g), []).append(g)
    return out


def end_phrase(lag: float, league: str) -> str:
    """When a video comes, counted from the game's end (the lag is from its start: about 1 h 55 too much at
    football, UX 17 Dec 2026): « moins d’une heure après la fin », « 2 h environ après la fin », « le lendemain »."""
    end = lag - ETA.LENGTH.get(league, ETA.FOOTBALL)
    if end < 3600:
        return ew("within_hour")
    if end < 20 * 3600:
        return ew("after_end", about=about(end))
    if L == "fr":
        return "le lendemain" if end < 36 * 3600 else f"{round(end / 86400)} jours après"
    return T("next_day") if end < 36 * 3600 else T("days_game", d=round(end / 86400))


def ew(key: str, **kw) -> str:
    """A word of the « en français : … » line in the page's language."""
    return ETA.W[L][key].format(**kw) if kw else ETA.W[L][key]


def short_channel(v: dict, league: str) -> str:
    """« DAZN », « beIN Sports », « la Ligue 1 » (the league's own channel, in French)."""
    if L == "fr" and v.get("official") and league in LEAGUES:
        return league_names(league)[1]
    name = v["channel"]
    for pat, to in ETA.SHORT:
        name = re.sub(pat, to, name)
    return re.sub(r" (France|FR)$", "", name).strip()


def moment_fr(pairs: list[tuple[dict, dict]], length: float) -> str | None:
    """« dans la matinée », « le lendemain matin »: when in the day (Paris) the videos came, if most came then."""
    seen: dict[str, int] = {}
    for g, v in pairs:
        end = datetime.fromtimestamp(when(g["date"]).timestamp() + length, PARIS) - timedelta(hours=5)
        pub = datetime.fromtimestamp(v["published"], PARIS)
        off = ((pub - timedelta(hours=5)).date() - end.date()).days
        if off == 1 and (end + timedelta(hours=5)).hour < 5:  # a game ended in the night: its morning, not « le lendemain »
            off = 0
        part = "night" if pub.hour < 5 else "morning" if pub.hour < 12 else "afternoon" if pub.hour < 18 else "evening"
        key = part if off == 0 else f"next_{part}" if off == 1 else "later"
        seen[key] = seen.get(key, 0) + 1
    key = max(seen, key=seen.get)
    return ETA.MOMENTS_FR.get(key) if seen[key] >= 0.5 * len(pairs) else None


def french(games: list[dict], upcoming: list[dict], league: str = "") -> dict | None:
    """The highlights in the page's language (in French: those that play in France), from what their channels did
    before in this league: « tous les matchs, moins d’une heure après la fin, par DAZN » (UX and the user, 17 Dec
    2026: how many, when, by whom). {"line": the three parts, "base": when and by whom (a team's page says it for
    the team's own game), "part": under 80 % of the games covered, "covered": ids of the games covered}. None
    without any."""
    by_src: dict[str, list[tuple[dict, dict]]] = {}
    for g in games:
        for v in g["videos"]:
            if v["lang"] == vlang() and (plays_here(v) or L != "fr") and v.get("published"):
                by_src.setdefault(v["src"], []).append((g, v))
    if not by_src or not upcoming:
        return None
    ranked = sorted(by_src.values(), key=len, reverse=True)
    main = ranked[0]
    # A second channel when it does a good share too (the NBA: beIN Sports or Prime Video).
    chosen = [main] + [ps for ps in ranked[1:2] if len(ps) >= max(5, 0.35 * len(main))]
    names = list(dict.fromkeys(short_channel(ps[0][1], league) for ps in chosen))
    pairs = [p for ps in chosen for p in ps]
    covered = {id(g) for g, _ in pairs}
    night = is_night(upcoming[0])
    rounds: dict[str, list[tuple[dict, dict]]] = {}
    for g, v in main:
        rounds.setdefault(round_label(g), []).append((g, v))
    # Whether the channel posts a whole round at once (its videos of a round all out within 3 h).
    batch = [r for r in rounds.values() if len(r) >= 3]
    at_once = bool(batch) and sum(1 for r in batch if max(v["published"] for _, v in r)
                                  - min(v["published"] for _, v in r) < 3 * 3600) > len(batch) / 2
    # How many: every game, « 7 matchs sur 9 » when most, else what a round or a night gets (its usual least and most).
    # Counted on the last rounds (six, or twenty nights): a channel's rights change with the seasons. Stubs of
    # rounds (a postponed game played alone) are left out.
    per = [(sum(1 for g in gs if id(g) in covered), len(gs)) for gs in rounds_of(games).values()]
    n = median([size for _, size in per]) or 1
    per = [(c, size) for c, size in per if night or size >= n / 2][:20 if night else 6]
    ratio = sum(c for c, _ in per) / max(1, sum(size for _, size in per))
    part = ratio < 0.8
    k = median([c for c, _ in per]) or 1
    if ratio >= 0.9:
        how = ew("all")
    elif not night and ratio >= 0.5:
        how = ew("k_of_n", k=min(k, n - 1), n=n)
    else:
        got = sorted(c for c, _ in per)
        a, b = max(1, got[len(got) // 4]), max(1, got[3 * len(got) // 4])
        word = (lambda x: {1: "un", 2: "deux"}[x]) if L == "fr" and b <= 2 else str
        how = (ew("one_night" if night else "one") if a == b == 1 else ew("n_night" if night else "n", k=a) if a == b
               else ew("a_or_b" if b == a + 1 else "a_to_b", a=word(a), b=word(b)) if b <= a + 2
               else "")  # « 1 à 8 résumés » says nothing: when and by whom only
    # When: the whole round at once at an hour (« dimanche 13 vers minuit »), else from the game's end.
    length = ETA.LENGTH.get(league, ETA.FOOTBALL)
    if at_once and not part:
        lag = median([min(v["published"] for _, v in r) - max(when(g["date"]).timestamp() for g, _ in r) for r in batch])
        last = max(when(g["date"]) for g in upcoming)
        out = datetime.fromtimestamp(last.timestamp() + lag, tz())
        day = out - timedelta(hours=1) if out.hour == 0 else out
        at = (f"{DAYS[day.weekday()]} {day.day} {clock(out)}" if L == "fr"
              else f"{T('wd_day', wd=day_name(day), d=day.day)} {clock(out)}")
        at = mark(out, "eta-when", at)
    else:
        lag = median([v["published"] - when(g["date"]).timestamp() for g, v in pairs])
        at = (L == "fr" and lag - length >= 2 * 3600 and moment_fr(pairs, length)) or end_phrase(lag, league)
    who = ew("by", ch=names[0] if len(names) == 1 else ew("or", a=names[0], b=names[1]))
    sep = ew("sep")
    return {"when": at, "line": sep.join(x for x in (how, at, who) if x), "base": sep.join([at, who]), "at_once": at_once and not part,
            "part": part, "covered": covered}


def eta(games: list[dict], upcoming: list[dict], fr: dict | None, league: str = "") -> str:
    """Under the strip, in small: when the first version of the other games comes, wherever it plays
    ("Hors de France, en anglais : moins d’une heure après la fin")."""
    if not upcoming:
        return ""
    part, covered = bool(fr and fr["part"]), fr["covered"] if fr else set()
    others = [g for g in games if g["videos"] and not (part and id(g) in covered)]
    firsts = [(g, min(g["videos"], key=lambda v: v.get("published") or 1 << 40)) for g in others]
    firsts = [(g, v) for g, v in firsts if v.get("published")]
    if not firsts:
        return ""
    lag = median([v["published"] - when(g["date"]).timestamp() for g, v in firsts])
    langs: dict[str, int] = {}
    for _, v in firsts:
        langs[v["lang"]] = langs.get(v["lang"], 0) + 1
    lang = lang_in(LANG.get(max(langs, key=langs.get), ""))
    here = sum(plays_here(v) for _, v in firsts) > len(firsts) / 2
    if L != "fr":
        return f'<p class="eta">{T("eta_others" if fr else "eta_first", lang=lang, after=end_phrase(lag, league))}</p>'
    what = (f"Hors de France, en {lang}" if not here else
            f"Les autres versions, en {lang}" if fr else f"Les premières vidéos, en {lang}")
    return f'<p class="eta">{what} : {end_phrase(lag, league)}</p>'


@functools.lru_cache(maxsize=None)
def followed(league: str, lang: str) -> bool:
    """Does the catalog follow a channel in this language for this league? One that posts in several languages
    (« multi ») may be one."""
    from highlights.catalog import LIVE_SOURCES
    return any(league in s.leagues and s.lang in (lang, "multi") for s in LIVE_SOURCES)


def current_box(league: str, current: list[dict], games: list[dict]) -> str:
    """The round to come, or being played, on one line ringed in green: its dates, its games, when
    the French highlights come; the programme (games by day, those played as thin lines) folded
    under it, open while the round is being played."""
    if not current:
        return ""
    pages = {g["slug"]: g for g in games}
    late = [c for c in current if c["status"] in ("SCHEDULED", "TIMED", "POSTPONED") and moved(c, current)]
    played = [pages.get(c["slug"], c) for c in current if c["status"] not in ("SCHEDULED", "TIMED") and c not in late]
    to_come = [c for c in current if c["status"] in ("SCHEDULED", "TIMED") and c not in late]
    label = round_label(current[0])
    started = bool(played)
    fr = french(games, to_come, league)
    n = len(current) - len(late)
    own = (ew("head", lang=lang_in(LANG.get(vlang(), vlang())), x=f'<em>{e(fr["line"])}</em>') if fr and to_come else "")
    # No channel in the page's language at all (the J1 in French, Indonesia's league anywhere but in Indonesian): the
    # page says so, and not that nothing plays here — the videos do (UX, 27 Dec 2026). A channel the catalog follows
    # in that language, without a video on these pages yet (Sky for the Bundesliga in German), is one: nothing is said.
    none = to_come and not any(v["lang"] == vlang() for g in games for v in g["videos"]) and not followed(league, vlang())
    if L != "fr":
        what = own or (T("no_channel") if none else "")
        bits = [plural("n_games", n)] + ([T("under_way")] if started else []) + ([what] if what else [])
    else:
        what = own or ("" if not to_come else "pas de chaîne en français" if none else "pas de résumé visible en France")
        bits = [f"{n} match{'s' if n > 1 else ''}"] + (["en cours"] if started else []) + ([what] if what else [])
    if is_night(current[0]):  # « Nuit de mardi à mercredi 17 déc. · 9 matchs · de 01:00 à 04:30 · résumés… »
        ends = sorted(current, key=lambda c: c["date"])
        bits.insert(1, nw("window", a=ttime(league, ends[0], "hm", hm(when(ends[0]["date"]))),
                          b=ttime(league, ends[-1], "hm", hm(when(ends[-1]["date"])))))
        top = e(label)
    else:
        # The label the round keeps once closed (« Journée 23 · 26 déc. »), not a second form (UX, 27 Dec 2026)
        top = f"{e(phase_strip(label))} · {date_span(current)}"
    head = (f'<summary><b>{top}</b>'
            f'<span class="e">{" · ".join(bits)}</span><span class="more">{"Le programme" if L == "fr" else T("schedule")}</span></summary>')
    days: dict[str, list[dict]] = {}
    for c in to_come:
        d = when(c["date"])
        days.setdefault(short_label(label) if is_night(c) else f"{DAYS[d.weekday()]} {d.day}" if L == "fr"
                        else T("wd_day", wd=day_name(d), d=d.day), []).append(c)
    cols = "".join(f'<div class="d"><h3>{e(day)}</h3>'
                   + "".join(f'<p data-t="{tkeys(c)}"><i>{ttime(league, c, "hm", hm(when(c["date"])))}</i>{e(vs(c, league))}</p>' for c in cs)
                   + "</div>" for day, cs in days.items())
    body = eta(games, to_come, fr, league)
    if played:
        body += '<div class="g">' + "".join(row(league, g) for g in sorted(played, key=lambda g: g["date"])) + "</div>"
    if cols:
        body += f'<p class="tzh">{tz_label()}</p><div class="days">{cols}</div>'
    for c in late:
        d = when(c["date"])
        late_txt = f" : reporté au {day_mon(d)}" if L == "fr" else colon() + T("postponed_to", date=day_mon(d))
        body += f'<p class="late" data-t="{tkeys(c)}">{e(vs(c, league))}{late_txt}</p>'
    return (f'<details class="nx" id="{anchor(label)}"{" open" if started else ""}>{head}'
            f'<div class="pg">{body}</div></details>')


def league_page(league: str, games: list[dict], current: list[dict] | None = None,
                schedule: list[dict] | None = None) -> str:
    lname, the = league_names(league)
    url = f"{SITE}{P()}/match/{league}/"
    current = current or []
    rounds = whole_rounds(with_schedule(games, schedule or []))
    for gs in rounds.values():
        for g in gs:
            if moved(g, gs):
                g["moved"] = True
    now_label = round_label(current[0]) if current else None
    rounds.pop(now_label, None)  # shown whole, with what is still to come, in the box on top
    shown = [g for gs in rounds.values() for g in gs if g["videos"]]
    n, nv = len(shown), sum(len(g["videos"]) for g in shown)
    here = sum(1 for g in shown for v in g["videos"] if plays_here(v))
    first = min((when(g["date"]) for g in games), default=None)
    fr = L == "fr"
    season = ""
    if first:
        y = first.year if first.month >= 7 else first.year - 1
        years = f"{y}-{str(y + 1)[2:]}" if league != "brasileirao" else f"{first.year}"
        season = f"Saison {years} · " if fr else T("season", y=years)
    if fr:
        syn = (f'<p class="syn">{season}<b>{n} matchs</b> · <b>{nv} versions</b>'
               + (f", dont {here} visibles en France" if here < nv else ", toutes visibles en France") + "</p>")
    else:
        syn = f'<p class="syn">{season}<b>{plural("n_games", n)}</b> · <b>{plural("n_versions", nv)}</b></p>'
    # The Nations League (UX, 14 Dec 2026): one card per matchday in the strip, and under each matchday's heading its
    # leagues A to D one below the other, each whole or not at all (whole_rounds).
    days: dict[str, list[tuple[str, list[dict]]]] = {}  # "Journée 6" -> [("Ligue A · Journée 6", games)...]
    if any(tier_in(l) for l in rounds):
        for l, gs in rounds.items():
            md = (gs[0].get("round") or {}).get("md")
            day = (f"Journée {md}" if fr else T("matchday", n=md)) if tier_in(l) and md else l
            days.setdefault(day, []).append((l, gs))
        strip = {d: [g for _, gs in ts for g in gs] for d, ts in days.items()}
    else:
        strip = rounds
    labels = list(strip)
    latest = labels[0] if labels else None

    def card(label: str, gs: list[dict], cls: str, last: str) -> str:
        span = ((f"{len(gs)} match{'s' if len(gs) > 1 else ''}" if fr else plural("n_games", len(gs))) if is_night(gs[0])
                else date_span(gs))
        return (f'<a class="fc{cls}" href="#{anchor(label)}"{cup_of(gs)}><b>{e(short_label(label))}</b>'
                f'<span>{span}</span><span>{last}</span></a>')
    def n_goals(gs: list[dict]) -> str:
        if is_night(gs[0]):  # the NBA: its versions
            k = sum(len(g.get("videos", [])) for g in gs)
            return fr_n(k, "version") if fr else plural("n_versions", k)
        k = sum(goals(g) for g in gs)
        return fr_n(k, "but") if fr else plural("n_goals", k)
    cards = "".join(card(l, strip[l], " on" if l == latest else "", n_goals(strip[l])) for l in reversed(labels))
    if current:
        started = any(c["status"] not in ("SCHEDULED", "TIMED") for c in current)
        cards += card(now_label, current, " up", state_word(started))
    frise = (f'<div class="fr"><button type="button" class="bk" aria-label="{"Journées précédentes" if fr else T("earlier")}" hidden>‹</button>'
             f'<nav class="cards" aria-label="{"Journées" if fr else T("rounds")}">{cards}</nav></div>') if cards else ""
    miss = "À ne pas rater :" if fr else T("dont_miss")
    # « Les derniers matchs NBA → », on the past games' pages, comes here: to the last round played when the page
    # lists one (forge: the first block is the night to come, folded under its programme), else to the top
    latest = '<span id="derniers"></span>'
    parts = [("" if rounds and not days else latest) + current_box(league, current, games)]
    if days:
        parts += tiered_rounds(league, days)
    for k, (label, gs) in enumerate([] if days else rounds.items()):
        best_g = must_see(gs)
        hl = (f'<a href="{P()}/match/{league}/{best_g["slug"]}/">{e(game_name(best_g, league=league))}</a>' if best_g else "")
        # A night in the order of its tip-offs, as on the match page (UX)
        grid = '<div class="g">' + "".join(row(league, g) for g in (sorted(gs, key=lambda g: g["date"]) if is_night(gs[0])
                                                                    else gs)) + "</div>"
        if k == 0:
            parts.append(latest + f'<section class="rd" id="{anchor(label)}"{cup_of(gs)}><div class="rh"><h2>{e(label)}</h2>'
                         f'<span>{round_stats(gs)}{tz_label()}</span></div>'
                         + (f'<p class="hl">{miss} {hl}</p>' if hl else "") + grid + "</section>")
            parts.append(standings_block(league, games + current + (schedule or [])))
            parts.append('<div class="olds">')
        else:
            parts.append(f'<details class="old" id="{anchor(label)}"{cup_of(gs)}><summary><b>{e(phase_strip(label))}</b>'
                         f'<span>{round_stats(gs, versions=False)}</span>'
                         + (f'<span class="x">{miss} {e(game_name(best_g, league=league))}</span>' if best_g else "")
                         + f'<em aria-hidden="true">›</em></summary>{grid}</details>')
    if len(rounds) >= 1 and not days:
        parts.append("</div>")
    matches = explore()
    h1 = f"Résumés {e(de(the))}" if fr else e(T("league_h1", name=lname, the=the))
    cta, disc = (("Tous ces résumés sur ta télé, dans l’ordre de tes ligues.", "Découvrir Ralenti") if fr else
                 (T("cta_list"), T("discover")))
    body = f"""<style>{LEAGUE_CSS}{STANDINGS_CSS if TABLES.get(league) and STANDINGS_PAGES else ""}</style>
{crumbs_nav([("Ralenti", home()), (matches, f"{P()}/match/"), (lname, None)])}
<h1 class="lt">{h1}</h1>
<div class="hd">{syn}{team_bar(league, games, current)}</div>
{nba_tabs() if league == "nba" else ""}
{frise}
{('<div class="nba">' + "".join(parts) + "</div>" + nba_standings(list(schedule or []) + list(current) + list(games)))
 if league == "nba" else "".join(parts)}
<div class="cta"><span>{cta}</span><a class="btn" href="{home()}">{disc}</a></div>
<script>{OPEN_JS}{TEAMS_JS}{FRISE_JS}{TABS_JS if league == "nba" else ""}</script>"""
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Ralenti", "item": SITE + home()},
        {"@type": "ListItem", "position": 2, "name": matches, "item": f"{SITE}{P()}/match/"},
        {"@type": "ListItem", "position": 3, "name": lname, "item": url}]}]
    title = f"Résumés {de(the)} : toutes les vidéos de chaque match · Ralenti" if fr else T("league_title", name=lname, the=the)
    desc = league_desc(league)
    last = last_round(games, [*current, *(schedule or [])])
    # The link's picture: the round on top's game not to miss, then its other games, then the earlier rounds'.
    picture = page_picture([g for gs in strip.values() for g in (must_see(gs), *gs)] + current, league)
    return page(*latest_meta(lname, the, round_names(*last) if last else [], title, desc, live_names(current)),
                url, body, ld, image=picture)


CUP_STAGES = ["PRELIMINARY", *(f"ROUND_{n}" for n in range(1, 15)), "LAST_64", "LAST_32", "LAST_16", "QUARTER_FINALS",
              "SEMI_FINALS", "FINAL"]
BRACKET = CUP_STAGES[-4:]
CUP_CSS = """
.dv { font-size: .72rem; color: var(--muted); font-weight: 400; margin-inline-start: .3rem; white-space: nowrap; display: inline-block; }
.r .tab { display: block; font-size: .72rem; color: var(--accent-ink); font-weight: 400; white-space: nowrap; }
.tabs { display: inline-flex; gap: .2rem; padding: .25rem; border: 1px solid color-mix(in srgb, var(--ink) 14.12%, transparent); border-radius: 99px; margin: 1rem 0 .2rem; flex-wrap: wrap; }
.tabs button { font: 600 .88rem/1 Barlow, system-ui, sans-serif; padding: .5rem .95rem; border-radius: 99px; border: 0; background: none; color: var(--ink2); cursor: pointer; }
.tabs button.on { background: var(--accent); color: var(--on-accent); } .tabs button[disabled] { cursor: default; }
.tabs button small { font-weight: 400; color: var(--muted); font-size: .78rem; } .tabs button.on small { color: inherit; }
.note2 { font-size: .82rem; color: var(--muted); margin: .6rem 0 1rem; }
.leg { font-size: .82rem; color: var(--muted); margin: .8rem 0 .4rem; max-width: 46rem; }
.bhd, .bk2 { display: grid; gap: 0 1.4rem; grid-template-columns: 1.15fr 1fr .95fr .85fr; }
.bhd { margin-top: 1rem; } .bk2 { margin: .4rem 0 2rem; align-items: stretch; }
.bhd h3 { font: 600 .78rem Barlow, sans-serif; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; margin: 0; text-align: center; }
.bhd h3 span { display: block; text-transform: none; letter-spacing: 0; font-weight: 400; }
.bcol { display: flex; flex-direction: column; justify-content: space-around; gap: .5rem; min-width: 0; }
.tie { background: var(--panel); border-radius: 10px; padding: .35rem .6rem; font-size: .86rem; line-height: 1.5; position: relative;
  border: 1.5px solid var(--card-line); text-decoration: none; color: var(--ink2); display: block; min-width: 0; }
a.tie:hover { border-color: color-mix(in srgb, var(--ink) 25.1%, transparent); }
.tie p { margin: 0; display: flex; justify-content: space-between; gap: .5rem; }
.tie p b { font-weight: 600; color: var(--ink); min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tie p > span { color: var(--muted); } .tie p.w > span { color: var(--ink); font-weight: 600; }
.tie.done p:not(.w) b { color: var(--muted); font-weight: 400; } .tie.done p:not(.w) .sig { opacity: .45; }
.tie small { display: block; font-size: .7rem; color: var(--muted); }
.tie.up { background: none; border: 1.5px dashed color-mix(in srgb, var(--ink) 18.82%, transparent); }
.tie.draw { background: none; border: 1.5px dashed color-mix(in srgb, var(--ink) 12.55%, transparent); color: var(--muted); font-size: .78rem; text-align: center; padding: .6rem .4rem; }
.bcol.fin .tie { border-color: var(--accent-line); }
.tie .lnk { position: absolute; inset-inline-end: -1.4rem; top: 50%; width: 1.4rem; border-top: 1.5px solid color-mix(in srgb, var(--ink) 18.82%, transparent); }
.bcol.fin .lnk { display: none; }
.sig { display: none; min-width: 2.6em; text-align: center; font: 800 .78rem/1.5 "Big Shoulders", sans-serif; border-radius: 4px;
  padding: 0 .2rem; letter-spacing: .03em; background: color-mix(in srgb, var(--ink) 10.98%, transparent); color: var(--ink); }
#tableau[hidden], #tours[hidden] { display: none; }
#tableau { scroll-margin-top: 14rem; }
@media (max-width: 640px) {
  .tabs { flex-wrap: nowrap; } .tabs button { padding: .5rem .6rem; font-size: .82rem; white-space: nowrap; }
  .tabs button small { display: block; font-size: .7rem; margin-top: .15rem; }
  .bhd, .bk2 { gap: 0 .7rem; grid-template-columns: repeat(4, 1fr); } .tie .lnk { inset-inline-end: -.7rem; width: .7rem; }
  .tie { padding: .25rem .35rem; font-size: .8rem; } .tie p { gap: .2rem; }
  .tie .nm, .tie .dv { display: none; } .sig { display: inline-block; }
}
"""
CUP_JS = """(function () {
  var tabs = document.querySelectorAll(".tabs button[data-v]"), views = { tours: document.getElementById("tours"), tableau: document.getElementById("tableau") };
  function show(v) { if (!views[v]) return; for (var k in views) if (views[k]) views[k].hidden = k !== v;
    tabs.forEach(function (b) { b.classList.toggle("on", b.dataset.v === v); b.setAttribute("aria-pressed", b.dataset.v === v); }); }
  tabs.forEach(function (b) { b.addEventListener("click", function () { if (b.disabled) return; show(b.dataset.v);
    history.replaceState(null, "", b.dataset.v === "tableau" ? "#tableau" : location.pathname + location.search); }); });
  function hash() { if (location.hash === "#tableau") show("tableau"); else if (location.hash.length > 1) show("tours"); }
  window.addEventListener("hashchange", hash); hash();
})();"""


def tbd(name: str) -> str:
    """A side not decided yet, as Wikipedia writes it: « Roma or Hellas Verona » → « Roma / Hellas Verona »;
    « Winner of Match 37 » → nothing to show."""
    name = name or ""  # a side the page leaves without a name
    if re.match(r"(?i)(winner|loser)s? of|tbd|to be", name.strip()):
        return ""
    return re.sub(r"\s+or\s+", " / ", name)


def cup_games(games: list[dict], ties: list[dict], league: str = "") -> dict[str, list[dict]]:
    """stage -> every tie of it as the rows read it (row), in the order of the cup's rounds: a tie with a page
    brings its videos; the others their date, or their score alone."""
    pages = {m["slug"]: m for m in games}
    out: dict[str, list[dict]] = {}
    for t in ties:
        if not t.get("date") or t["stage"] not in CUP_STAGES:
            continue
        m = pages.get(t["slug"]) if t.get("slug") else None
        tie = {k: t[k] for k in ("pens", "aet", "won", "leg") if t.get(k) is not None}
        tie["tiers"] = [t["home"].get("tier"), t["away"].get("tier")]
        tie["levels"] = [t["home"].get("level"), t["away"].get("level")]
        sides_ = {k: (t[k] if t[k].get("key") else {**t[k], "name": tbd(t[k]["name"])}) for k in ("home", "away")}
        out.setdefault(t["stage"], []).append({
            **(m or {}), "league": league, "slug": t.get("slug") or "", "date": t["date"], "status": t["status"], **sides_,
            "score": t.get("score"), "round": {"stage": t["stage"]}, "tie": tie, "timed": t.get("timed"),
            "videos": (m or {}).get("videos", [])})
    return {st: sorted(out[st], key=lambda g: g["date"]) for st in CUP_STAGES if st in out}


def cup_short(stage: str, league: str = "") -> str:
    label = round_label({"round": {"stage": stage}, "date": "2026-01-01T00:00:00Z", "league": league})
    return label if CUP.own(L, stage, league) else (CUP.SHORT.get(L) or {}).get(stage, label)


def upset(gs: list[dict]) -> dict | None:
    """The round's upset (« Exploit »): a club knocking out one from a division above; the highest victim first,
    then the widest gap (UX: Versailles beating a Ligue 2 club says more than a shoot-out one level apart)."""
    found = []
    for g in gs:
        tie = g.get("tie") or {}
        lv, won = tie.get("levels") or [None, None], tie.get("won")
        if won is None or None in lv or not g.get("videos") or lv[won] <= lv[1 - won]:
            continue
        found.append((lv[1 - won], -(lv[won] - lv[1 - won]), g["date"], g))
    return min(found, key=lambda x: x[:3])[3] if found else None


def name_dv(g: dict, score: bool = True, league: str = "") -> str:
    """« Bourgoin-Jallieu N3 1-0 Rennes »: the tie's name with the winner's division (HTML)."""
    dv = cup_tiers(g.get("tie") or {})
    sc = g.get("score")
    tie = g.get("tie") or {}
    pens = (f' <span class="dv">{e(CUP.w(L, "pens", a=tie["pens"][0], b=tie["pens"][1]))}</span>'
            if score and sc and tie.get("pens") and sc["home"] == sc["away"] else "")  # a draw: who went through
    return (f'<bdi>{e(g["home"]["name"])}</bdi>{dv[0]} <bdi>' + (globals()["score"](sc["home"], sc["away"]) if score and sc else "–")
            + f'</bdi> <bdi>{e(g["away"]["name"])}</bdi>{dv[1]}{pens}')


def sigil(t: dict) -> str:
    """A club's letters for the phone's bracket (HTML): its badge's abbreviation in its colours for a club of our
    leagues (scope's table, as in the apps), else its name's first three letters on grey."""
    key = t.get("key") or ""
    if not t.get("name"):
        return '<span class="sig">…</span>'
    b = club_badges.BADGES.get(key)
    if b:
        return f'<span class="sig" style="background:{b[1]};color:{b[2]}">{e(b[0])}</span>'
    if ":" in key and not key.startswith("club:"):
        return f'<span class="sig">{e(key.split(":", 1)[1][:4])}</span>'
    words = [w for w in re.split(r"[\s\-]+", t["name"]) if w and not w[0].isdigit()]
    return f'<span class="sig">{e(("".join(words)[:3] or t["name"][:3]).upper())}</span>'


def bracket_html(league: str, rounds: dict[str, list[dict]]) -> str:
    """The final bracket from the round of 16, left to right (ux/maquettes/coupes): a tie's two legs are one
    box with the aggregate; each column in the order that puts a box next to the one its winner meets."""
    def box_of(gs: list[dict]) -> dict:
        first = gs[0]
        teams = [first["home"], first["away"]]
        tie = first.get("tie") or {}
        agg, won, played = None, None, [g for g in gs if g.get("score")]
        if played:
            agg = [0, 0]
            for g in played:
                same = g["home"].get("key") == teams[0].get("key")
                agg[0] += g["score"]["home" if same else "away"]
                agg[1] += g["score"]["away" if same else "home"]
        last = gs[-1]
        over = len(played) == len(gs)
        if over:
            lt = last.get("tie") or {}
            same = last["home"].get("key") == teams[0].get("key")
            if agg[0] != agg[1]:
                won = 0 if agg[0] > agg[1] else 1
            elif lt.get("pens") and lt["pens"][0] != lt["pens"][1]:
                w_ = 0 if lt["pens"][0] > lt["pens"][1] else 1
                won = w_ if same else 1 - w_
            elif len(gs) == 1 and lt.get("won") is not None:
                won = lt["won"]
        linked = next((g for g in reversed(gs) if g.get("videos") and g["slug"] in LINKED), None)
        return {"teams": teams, "tiers": cup_tiers(tie), "agg": agg, "won": won, "over": over, "last": last, "link": linked,
                "legs": len(gs)}

    cols: dict[str, list[dict]] = {}
    for st in BRACKET:
        groups: dict = {}
        for g in rounds.get(st, []):
            ks = frozenset((g["home"].get("key") or g["home"]["name"], g["away"].get("key") or g["away"]["name"]))
            groups.setdefault(ks if all(ks) else id(g), []).append(g)
        cols[st] = [box_of(gs) for gs in groups.values()]
    if not cols["LAST_16"] and not cols["QUARTER_FINALS"]:
        return ""

    def feeds(side: dict, b: dict) -> bool:
        """Does the box b lead to this side of the next round?"""
        if side.get("key"):
            return any(t.get("key") == side["key"] for t in b["teams"])
        text = norm_name(side.get("name") or "")
        return bool(text) and any(t.get("name") and (norm_name(t["name"]) in text) for t in b["teams"])
    for k in range(len(BRACKET) - 2, -1, -1):  # each column in the order of the one after it
        nxt, cur = cols[BRACKET[k + 1]], cols[BRACKET[k]]
        ordered = []
        for b in nxt:
            for side in b["teams"]:
                f = next((c for c in cur if c not in ordered and feeds(side, c)), None)
                if f:
                    ordered.append(f)
        cols[BRACKET[k]] = ordered + [c for c in cur if c not in ordered]

    def side_html(t: dict, dv: str, sc, w: bool) -> str:
        nm = e(t.get("name") or "…")
        return (f'<p{" class=w" if w else ""}><b>{sigil(t)}'
                f'<span class="nm">{nm}</span>{dv}</b><span>{"—" if sc is None else sc}</span></p>')
    heads, out = [], []
    size = 8
    for st in BRACKET:
        boxes = cols[st]
        gs = rounds.get(st, [])
        heads.append(f'<h3>{e(cup_short(st, league))}<span>{date_span(gs) if gs else ""}</span></h3>')
        cells = []
        for b in boxes:
            last, tie = b["last"], b["last"].get("tie") or {}
            small = ""
            if b["over"]:
                small = (CUP.w(L, "pens", a=tie["pens"][0], b=tie["pens"][1]) if tie.get("pens") else CUP.w(L, "aet") if tie.get("aet") else "")
            else:
                d = when(last["date"])
                small = f"{day_short(d)} {day_mon(d)}" + (f" · {hm(d)}" if last.get("timed") is not False else "")
            inner = (side_html(b["teams"][0], b["tiers"][0], b["agg"][0] if b["agg"] else None, b["won"] == 0)
                     + side_html(b["teams"][1], b["tiers"][1], b["agg"][1] if b["agg"] else None, b["won"] == 1)
                     + (f"<small>{e(small)}</small>" if small else "") + '<i class="lnk"></i>')
            cls = "tie" + (" done" if b["over"] and b["won"] is not None else "" if b["agg"] else " up")
            cells.append(f'<a class="{cls}" href="{P()}/match/{league}/{b["link"]["slug"]}/">{inner}</a>' if b["link"]
                         else f'<div class="{cls}">{inner}</div>')
        cells += [f'<div class="tie draw">{e(round_label({"round": {"stage": st}, "date": "2026-01-01T00:00:00Z", "league": league}))}<i class="lnk"></i></div>'] * max(0, size - len(boxes))
        out.append(f'<div class="bcol{" fin" if st == "FINAL" else ""}">{"".join(cells)}</div>')
        size //= 2
    return (f'<p class="leg">{e(CUP.w(L, "legend"))}</p><div class="bhd">{"".join(heads)}</div>'
            f'<div class="bk2">{"".join(out)}</div>')


LINKED: set[str] = set()  # the slugs of the cup being written whose match page exists


def cup_page(league: str, games: list[dict], ties: list[dict]) -> str:
    """A national cup's page (ux/maquettes/coupes): its rounds, the one being played open with the upset of
    the round, the next ones above it; and under the second tab its final bracket from the round of 16."""
    lname, the = league_names(league)
    url = f"{SITE}{P()}/match/{league}/"
    fr = L == "fr"
    rounds = cup_games(games, ties, league)
    LINKED.clear()
    LINKED.update(m["slug"] for m in games)
    for gs in rounds.values():  # a tie without a decided side: not in the rounds' lists (the bracket shows it)
        gs[:] = [g for g in gs if g["home"]["name"] or g["away"]["name"]]
    stages = [st for st in rounds if rounds[st]]
    started = [st for st in stages if any(g["status"] not in ("SCHEDULED", "TIMED") for g in rounds[st])]
    with_videos = [st for st in started if any(g["videos"] for g in rounds[st])]
    now = (with_videos or started or stages)[-1]
    shown = [g for gs in rounds.values() for g in gs if g["videos"]]
    n, nv = len(shown), sum(len(g["videos"]) for g in shown)
    here = sum(1 for g in shown for v in g["videos"] if plays_here(v))
    first = min((when(g["date"]) for gs in rounds.values() for g in gs), default=None)
    season = ""
    if first:
        y = first.year if first.month >= 7 else first.year - 1
        season = f"Saison {y}-{str(y + 1)[2:]} · " if fr else T("season", y=f"{y}-{str(y + 1)[2:]}")
    if fr:
        syn = (f'<p class="syn">{season}<b>{n} match{"s" if n > 1 else ""}</b> · <b>{nv} versions</b>'
               + (f", dont {here} visibles en France" if here < nv else ", toutes visibles en France") + "</p>")
    else:
        syn = f'<p class="syn">{season}<b>{plural("n_games", n)}</b> · <b>{plural("n_versions", nv)}</b></p>'

    def label_of(st: str) -> str:
        return round_label(rounds[st][0])
    def count(gs: list[dict]) -> str:
        return f"{len(gs)} match{'s' if len(gs) > 1 else ''}" if fr else plural("n_games", len(gs))
    cards = ""
    for st in stages:
        gs = rounds[st]
        up = st not in started
        cards += (f'<a class="fc{" on" if st == now else " up" if up else ""}" href="#{anchor(label_of(st))}"><b>{e(cup_short(st, league))}</b>'
                  f'<span>{date_span(gs)}</span><span>{state_word(False) if up else count(gs)}</span></a>')
    frise = (f'<div class="fr"><button type="button" class="bk" aria-label="{"Tours précédents" if fr else T("earlier")}" hidden>‹</button>'
             f'<nav class="cards" aria-label="{e(CUP.w(L, "rounds"))}">{cards}</nav></div>')
    miss = "À ne pas rater :" if fr else T("dont_miss")
    parts, olds = [], []
    later = [st for st in stages if CUP_STAGES.index(st) > CUP_STAGES.index(now)]
    for k, st in enumerate(later):  # the rounds to come: the next one ringed in green, the others folded
        gs, label = rounds[st], label_of(st)
        grid = '<div class="g">' + "".join(row(league, g) for g in gs) + "</div>"
        if k == 0:
            parts.append(f'<details class="nx" id="{anchor(label)}"><summary><b>{e(cup_short(st, league))} · {date_span(gs)}</b>'
                         f'<span class="e">{count(gs)} · {state_word(False)}</span>'
                         f'<span class="more">{"Le programme" if fr else T("schedule")}</span></summary>'
                         f'<div class="pg"><p class="tzh">{tz_label()}</p>{grid}</div></details>')
        else:
            olds.append(f'<details class="old" id="{anchor(label)}"><summary><b>{e(label)}</b>'
                        f'<span>{date_span(gs)} · {count(gs)} · {state_word(False)}</span>'
                        f'<em aria-hidden="true">›</em></summary>{grid}</details>')
    for st in reversed([st for st in stages if CUP_STAGES.index(st) <= CUP_STAGES.index(now)]):
        gs, label = rounds[st], label_of(st)
        up_g = upset(gs)
        best_g = up_g or must_see(gs)
        word = CUP.w(L, "upset") if up_g else miss
        grid = '<div class="g">' + "".join(row(league, g) for g in gs) + "</div>"
        if st == now:
            hl = (f'<p class="hl">{e(word)} <a href="{P()}/match/{league}/{best_g["slug"]}/">{name_dv(best_g)}</a></p>'
                  if best_g and best_g["slug"] in LINKED else "")
            parts.append(f'<section class="rd" id="{anchor(label)}"><div class="rh"><h2>{e(label)}</h2>'
                         f'<span>{round_stats(gs)}{tz_label()}</span></div>{hl}{grid}</section>')
        else:
            olds.append(f'<details class="old" id="{anchor(label)}"><summary><b>{e(label)}</b>'
                        f'<span>{round_stats(gs, versions=False)}</span>'
                        + (f'<span class="x">{e(word)} {name_dv(best_g)}</span>' if best_g else "")
                        + f'<em aria-hidden="true">›</em></summary>{grid}</details>')
    if olds:
        parts.append('<div class="olds">' + "".join(olds) + "</div>")
    if any(st == "PRELIMINARY" or st.startswith("ROUND_") for st in stages):
        parts.append(f'<p class="note2">{e(CUP.w(L, "early"))}</p>')
    tree = bracket_html(league, rounds)
    tabs = (f'<div class="tabs" role="group"><button type="button" class="on" data-v="tours" aria-pressed="true">{e(CUP.w(L, "rounds"))}</button>'
            + (f'<button type="button" data-v="tableau" aria-pressed="false">{e(CUP.w(L, "bracket"))}</button>' if tree else
               f'<button type="button" disabled>{e(CUP.w(L, "bracket"))} <small>{e(CUP.w(L, "from16"))}</small></button>') + "</div>")
    matches = explore()
    h1 = f"Résumés {e(de(the))}" if fr else e(T("league_h1", name=lname, the=the))
    cta, disc = (("Tous ces résumés sur ta télé, dans l’ordre de tes ligues.", "Découvrir Ralenti") if fr else
                 (T("cta_list"), T("discover")))
    clubs = [g for g in shown]
    body = f"""<style>{LEAGUE_CSS}{CUP_CSS}</style>
{crumbs_nav([("Ralenti", home()), (matches, f"{P()}/match/"), (lname, None)])}
<h1 class="lt">{h1}</h1>
<div class="hd">{syn}{team_bar(league, clubs, [])}</div>
{tabs}
<div id="tours">{frise}{"".join(parts)}</div>
{f'<div id="tableau" hidden>{tree}</div>' if tree else ""}
<div class="cta"><span>{cta}</span><a class="btn" href="{home()}">{disc}</a></div>
<script>{OPEN_JS}{TEAMS_JS}{FRISE_JS}{CUP_JS}</script>"""
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Ralenti", "item": SITE + home()},
        {"@type": "ListItem", "position": 2, "name": matches, "item": f"{SITE}{P()}/match/"},
        {"@type": "ListItem", "position": 3, "name": lname, "item": url}]}]
    desc = league_desc(league)
    title = (f"Résumés {de(the)} : toutes les vidéos de chaque match · Ralenti" if fr else T("league_title", name=lname, the=the).replace(" :", ":"))  # Thai sets a Latin name off with spaces
    played = [g for g in rounds[with_videos[-1]] if g["videos"]] if with_videos else []
    names = []
    if played:  # the last round with a video, and the day of its latest tie with one
        names = title_names(label_of(with_videos[-1]), cup_short(with_videos[-1], league),
                            max(when(g["date"]) for g in played), with_videos[-1])
    played = [rounds[st] for st in reversed(stages) if CUP_STAGES.index(st) <= CUP_STAGES.index(now)]
    picture = page_picture([g for gs in played for g in (upset(gs) or must_see(gs), *gs)], league)
    return page(*latest_meta(lname, the, names, title, desc), url, body, ld, image=picture)


def cup_of(gs: list[dict]) -> str:
    """A night with an NBA Cup game: kept under the « Coupe NBA » tab."""
    return ' data-cup="1"' if any((g.get("round") or {}).get("cup") for g in gs) else ""


def nba_tabs() -> str:
    """Saison régulière, Coupe NBA, Playoffs (« dès le 17 avril » until they start)."""
    po = NBA.PLAYOFFS_FROM
    later = datetime.now(timezone.utc) < po
    return (f'<div class="tabs" role="group"><button type="button" class="on" aria-pressed="true" data-tab="rs">{e(nw("rs"))}</button>'
            f'<button type="button" aria-pressed="false" data-tab="cup">{e(nw("cup"))}</button>'
            f'<button type="button" aria-pressed="false" disabled>{e(nw("po"))}'
            + (f' <small>{e(nw("po_from", d=po.day))}</small>' if later else "") + '</button></div>'
            f'<p class="stn cupnote" hidden>{e(nw("cup_none"))}</p>')


def nba_standings(pool: list[dict]) -> str:
    """The 30 franchises, the West on the left and the East on the right (UX), each from 1 to 15 with its record."""
    table = NBA.standings(pool)
    cols = []
    for conf in ("W", "E"):
        lis = []
        for i, (k, w, l) in enumerate(table[conf], 1):
            slug = CLUB_SLUG.get(team_id("nba", k))
            href = f' href="{team_url(slug)}"' if slug else ""
            lis.append(f'<li><a{href}><i>{i}</i>{NBA.sigle(k)}<span>{e(NBA.TEAMS[k][0])}</span><em>{w}-{l}</em></a></li>')
        cols.append(f'<div><h3>{e(nw("west" if conf == "W" else "east"))}</h3><ol>{"".join(lis)}</ol></div>')
    return (f'<section class="sts" id="franchises"><div class="rh"><h2>{e(nw("standings"))}</h2></div>'
            f'<p class="stn">{e(nw("note"))}</p><div class="st">{"".join(cols)}</div></section>')


# The NBA's tabs: « Coupe NBA » keeps its nights and games only.
TABS_JS = """(function () {
  var bs = [].slice.call(document.querySelectorAll(".tabs button:not([disabled])")), note = document.querySelector(".cupnote");
  bs.forEach(function (b) { b.addEventListener("click", function () {
    bs.forEach(function (x) { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b); });
    var cup = b.dataset.tab === "cup";
    document.body.classList.toggle("cuponly", cup);
    [].forEach.call(document.querySelectorAll("details.old[data-cup]"), function (d) {
      if (cup) { d.dataset.was = d.open ? "1" : ""; d.open = true; } else if ("was" in d.dataset) d.open = !!d.dataset.was; });
  }); });
})();"""


def tiered_rounds(league: str, days: dict[str, list[tuple[str, list[dict]]]]) -> list[str]:
    """The Nations League's matchdays, newest first: « Journée 6 » and its dates, then League A to D, each folded
    under a short « Ligue B » (the matchday is in the heading); the newest matchday's first league open."""
    fr = L == "fr"
    miss = "À ne pas rater :" if fr else T("dont_miss")
    out = []
    for k, (day, tiers) in enumerate(days.items()):
        every = [g for _, gs in tiers for g in gs]
        out.append(f'<section class="rd" id="{anchor(day)}"><div class="rh"><h2>{e(day)}</h2>'
                   f'<span>{round_stats(every, versions=False)}{tz_label() if k == 0 else ""}</span></div><div class="olds">')
        for i, (label, gs) in enumerate(tiers):
            t = tier_in(label)
            name = (f"Ligue {t}" if fr else T("tier", t=t)) if t else label
            best_g = must_see(gs)
            grid = '<div class="g">' + "".join(row(league, g) for g in gs) + "</div>"
            if k == 0 and i == 0:
                hl = (f'<a href="{P()}/match/{league}/{best_g["slug"]}/">{e(game_name(best_g, league=league))}</a>' if best_g else "")
                out.append(f'<div class="tier" id="{anchor(label)}"><div class="rh"><h3>{e(name)}</h3>'
                           f'<span>{round_stats(gs).split(" · ", 1)[-1]}</span></div>'
                           + (f'<p class="hl">{miss} {hl}</p>' if hl else "") + grid + "</div>")
            else:
                out.append(f'<details class="old" id="{anchor(label)}"><summary><b>{e(name)}</b>'
                           f'<span>{round_stats(gs, versions=False).split(" · ", 1)[-1]}</span>'
                           + (f'<span class="x">{miss} {e(game_name(best_g, league=league))}</span>' if best_g else "")
                           + f'<em aria-hidden="true">›</em></summary>{grid}</details>')
        out.append("</div></section>")
    return out


def team_bar(league: str, games: list[dict], current: list[dict]) -> str:
    """"Filtrer par équipe…", the same field as on /match/; without JavaScript, a "Choisir une équipe"
    link opening the list (?equipe=KEY keeps the choice)."""
    clubs = sorted({(t["key"], t["name"]) for g in list(games) + list(current) for t in (g["home"], g["away"])
                    if t.get("key")}, key=lambda c: (norm_name(c[1]) if any(x.isalnum() for x in norm_name(c[1])) else c[1].casefold(), c[1], c[0]))  # names alike once normalised
    # (Arabic, Greek, Japanese, Thai, Chinese: all empty) kept their set's chance order, and five pages of the Nations
    # League were written again at every run for nothing (forge, 23 Dec 2026)
    if len(clubs) < 3:
        return ""
    def season(k: str, n: str) -> str:
        slug = CLUB_SLUG.get(team_id(league, k))
        return f' data-u="{team_url(slug)}" data-s="{e(tt("season_of", n))}"' if slug else ""
    items = "".join(f'<li><a href="?equipe={e(k)}" data-k="{e(k)}"{season(k, n)}>{e(n)}</a></li>' for k, n in clubs)
    if league == "nba":  # « Filtrer par franchise »
        return (f'<div class="find tf" data-league="{e(league)}">'
                f'<input type="search" aria-label="{e(nw("filter"))}" placeholder="{e(nw("filter_ph"))}" hidden>'
                f'<button type="button" class="clr" aria-label="{e(nw("all_teams"))}" hidden>×</button>'
                f'<details><summary>{e(nw("pick"))}</summary><ul>{items}</ul></details></div>')
    if L == "fr":
        return (f'<div class="find tf" data-league="{e(league)}">'
                '<input type="search" aria-label="Filtrer par équipe" placeholder="⌕ Filtrer par équipe…" hidden>'
                '<button type="button" class="clr" aria-label="Toutes les équipes" hidden>×</button>'
                f'<details><summary>Choisir une équipe</summary><ul>{items}</ul></details></div>')
    return (f'<div class="find tf" data-league="{e(league)}">'
            f'<input type="search" aria-label="{e(T("filter"))}" placeholder="{e(T("filter_ph"))}" hidden>'
            f'<button type="button" class="clr" aria-label="{e(T("all_teams"))}" hidden>×</button>'
            f'<details><summary>{e(T("pick_team"))}</summary><ul>{items}</ul></details></div>')


# One team: only its games, every round (folded ones opened for it), and its next game only in
# the programme of the round to come. Remembered per league; ?equipe=KEY picks it.
TEAMS_JS = """(function () {
  var box = document.querySelector(".tf");
  if (!box) return;
  var input = box.querySelector("input"), det = box.querySelector("details"), list = box.querySelector("ul");
  var links = [].slice.call(list.querySelectorAll("a")), names = {};
  links.forEach(function (a) { names[a.dataset.k] = a.textContent; });
  var key = "ralenti.team." + box.dataset.league, olds = [].slice.call(document.querySelectorAll("details.old"));
  var wasOpen = olds.map(function (d) { return d.open; }), nx = document.querySelector("details.nx");
  var nxOpen = nx && nx.open;
  function norm(s) { return s.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase(); }
  function has(el, k) { return el.dataset.t.split(" ").indexOf(k) >= 0; }
  var clr = box.querySelector(".clr"), whole = document.createElement("a");
  whole.className = "season"; whole.hidden = true;
  var at = document.querySelector(".fr") || box.parentNode; at.parentNode.insertBefore(whole, at);
  function pick(k, store) {
    input.value = k ? names[k] : ""; clr.hidden = !k;
    var item = k && links.filter(function (a) { return a.dataset.k === k; })[0];
    whole.hidden = !(item && item.dataset.u);
    if (!whole.hidden) { whole.href = item.dataset.u; whole.textContent = item.dataset.s; }
    [].forEach.call(document.querySelectorAll(".r[data-t]"), function (r) { r.hidden = !!k && !has(r, k); });
    var next = null;
    [].forEach.call(document.querySelectorAll(".nx .d p[data-t]"), function (p) {
      var show = !k || (!next && has(p, k)); if (k && show) next = p; p.hidden = !show; });
    [].forEach.call(document.querySelectorAll(".nx .d"), function (d) { d.hidden = !d.querySelector("p:not([hidden])"); });
    if (nx) nx.open = k ? !!next || !!nx.querySelector(".r:not([hidden])") : nxOpen;
    [].forEach.call(document.querySelectorAll(".hl"), function (h) { h.hidden = !!k; });
    [].forEach.call(document.querySelectorAll("section.rd"), function (s) { s.hidden = !!k && !s.querySelector(".r:not([hidden])"); });
    olds.forEach(function (d, i) {
      var any = !!d.querySelector(".r:not([hidden])");
      d.hidden = !!k && !any; d.open = k ? any : wasOpen[i];
    });
    if (store) try { k ? localStorage.setItem(key, k) : localStorage.removeItem(key); } catch (e) {}
  }
  // The field: typing shows the clubs that match; picking one filters the page, emptying it shows all.
  box.removeChild(det); box.appendChild(list); list.hidden = true; input.hidden = false;
  input.addEventListener("input", function () {
    var q = norm(input.value.trim()), n = 0;
    clr.hidden = !q;
    if (!q) { pick("", true); list.hidden = true; return; }
    links.forEach(function (a) { var on = norm(a.textContent).indexOf(q) >= 0; a.parentNode.hidden = !on; n += on; });
    list.hidden = !n;
  });
  input.addEventListener("focus", function () { if (!input.value) { links.forEach(function (a) { a.parentNode.hidden = false; }); list.hidden = false; } });
  input.addEventListener("keydown", function (ev) { if (ev.key === "Enter") { var a = links.filter(function (a) { return !a.parentNode.hidden; })[0]; if (a && !list.hidden) a.click(); } });
  document.addEventListener("click", function (ev) { if (!box.contains(ev.target)) list.hidden = true; });
  list.addEventListener("click", function (ev) {
    var a = ev.target.closest("a"); if (!a) return;
    ev.preventDefault(); list.hidden = true; pick(a.dataset.k, true); input.blur();
    try { history.replaceState(null, "", "?equipe=" + encodeURIComponent(a.dataset.k)); } catch (e) {}
  });
  clr.addEventListener("click", function () {
    pick("", true); list.hidden = true; try { history.replaceState(null, "", location.pathname); } catch (e) {} });
  input.addEventListener("search", function () { if (!input.value) { pick("", true); try { history.replaceState(null, "", location.pathname); } catch (e) {} } });
  var asked = new URLSearchParams(location.search).get("equipe");
  var saved = null; try { saved = localStorage.getItem(key); } catch (e) {}
  if (asked && names[asked]) pick(asked, true);
  else if (saved && names[saved]) pick(saved, false);
})();"""


# The rounds as cards: open on the latest, ‹ scrolls back to the older ones.
FRISE_JS = """(function () {
  var fr = document.querySelector(".fr");
  if (!fr) return;
  var cards = fr.querySelector(".cards"), back = fr.querySelector(".bk");
  // right to left (Arabic), the latest round is at the left end and scrollLeft counts down from 0
  var dir = getComputedStyle(cards).direction === "rtl" ? -1 : 1;
  cards.scrollLeft = dir * cards.scrollWidth;
  function show() { back.hidden = Math.abs(cards.scrollLeft) < 4; }
  back.addEventListener("click", function () { cards.scrollBy({ left: -dir * cards.clientWidth * .8, behavior: "smooth" }); });
  cards.addEventListener("scroll", show); show();
})();"""


# A link to a folded round (#j9) opens it.
OPEN_JS = """(function () {
  function open() { var t = location.hash && document.getElementById(location.hash.slice(1));
    if (t && t.tagName === "DETAILS") t.open = true; }
  window.addEventListener("hashchange", open); open();
})();"""


# The app's codes and colours (Home.kt, catalog.py), and the country under each name.
BADGES = {"ligue1": ("L1", "#091C3E", "France"), "epl": ("PL", "#3D195B", "Angleterre"),
          "laliga": ("LL", "#FF4B44", "Espagne"), "seriea": ("SA", "#008FD7", "Italie"),
          "bundesliga": ("BL", "#D20515", "Allemagne"), "eredivisie": ("ED", "#E4002B", "Pays-Bas"),
          "ligaportugal": ("LP", "#0A2240", "Portugal"), "brasileirao": ("BR", "#009C3B", "Brésil"),
          "ucl": ("UCL", "#0A1F5C", "Europe"), "uel": ("UEL", "#F26B1D", "Europe"),
          "uecl": ("ECL", "#16A34A", "Europe"), "unl": ("UNL", "#1E3A8A", "Sélections"),
          "superlig": ("SL", "#E30A17", "Turquie"), "mls": ("MLS", "#001F5B", "États-Unis"),
          "saudi": ("SPL", "#00843D", "Arabie saoudite"), "j1": ("J1", "#E60012", "Japon"), "idsl": ("BRI", "#C8102E", "Indonésie"), "championship": ("CHA", "#1F2A5C", "Angleterre"), "scotprem": ("SCO", "#0B2A6F", "Écosse"),
          "nba": ("NBA", "#1D428A", "États-Unis"),
          "ufc": ("UFC", "#D20A0A", "MMA"), "pfl": ("PFL", "#1565C0", "MMA"), "oktagon": ("OKT", "#F2A900", "MMA"),
          "cagewarriors": ("CW", "#8B1E2D", "MMA"),
          "cdf": ("CdF", "#0B2A6F", "France"), "facup": ("FA", "#C8102E", "Angleterre"),
          "carabao": ("EFL", "#00A651", "Angleterre"), "copadelrey": ("CdR", "#B8001F", "Espagne"),
          "coppaitalia": ("CI", "#00704A", "Italie"), "pokal": ("DFB", "#1A8F3C", "Allemagne")}
CUPS = {"ucl", "uel", "uecl", "unl"}

INDEX_CSS = """
.ihd { display: grid; grid-template-columns: 1fr minmax(18rem, 27rem); gap: .4rem 1.5rem; align-items: end; margin-bottom: .4rem; }
.ihd h1 { font-size: 2rem; line-height: 1.05; margin: .3rem 0 .2rem; } .ihd .syn2 { margin: .2rem 0 .3rem; font-size: .92rem; }
.ihd .find { margin: 0 0 .3rem; }
.toc { columns: 3 18rem; column-gap: 1.8rem; margin-top: .2rem; }
.cg { break-inside: avoid; padding: .7rem 0 .4rem; } .cg .grp { margin: 0 0 .25rem; }  /* padding, not margin: a column's first margin is dropped */
.r { display: grid; grid-template-columns: 2rem 1fr auto; grid-template-rows: auto auto; column-gap: .7rem; align-items: center;
  padding: .38rem .5rem; border-radius: 8px; border-inline-start: 3px solid transparent; color: inherit; text-decoration: none; }
.r:hover { background: color-mix(in srgb, var(--ink) 5.1%, transparent); } .r .bd { grid-row: 1 / 3; width: 1.7rem; height: 1.7rem; font-size: .6rem; border-radius: 6px; }
.r .rm b { font-weight: 700; color: var(--ink); } .r .rm i { font-style: normal; font-size: .7rem; color: var(--accent-ink); font-weight: 600; margin-inline-start: .4rem; }
.r .rn { grid-column: 2; font-size: .84rem; color: var(--muted2); } .r .rn.d { color: var(--muted3); }
.r .rn em { font-style: normal; color: var(--on-accent); background: var(--accent); border-radius: 99px; padding: 0 .4rem; font-size: .7rem; font-weight: 700; margin-inline-start: .25rem; white-space: nowrap; }
.r .ra { grid-column: 3; grid-row: 1 / 3; color: var(--accent-ink); } .r.me { border-inline-start-color: var(--accent-line); background: color-mix(in srgb, var(--ink) 3.14%, transparent); }
.clb-big .gc { display: inline-flex; align-items: center; gap: .4rem; padding: .3rem .7rem .3rem .35rem; font-size: .9rem; border-radius: 8px; }
@media (max-width: 640px) {
  .ihd { grid-template-columns: 1fr; } .ihd h1 { font-size: 1.75rem; }
  .toc { display: flex; flex-direction: column; } .cg.home { order: -1; }
}
.clb { display: flex; flex-wrap: wrap; gap: .5rem; margin: .4rem 0 .6rem; }
.clb-h { margin-top: 1rem; }
@media (max-width: 640px) {
  .clb-top { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; margin-inline: -1rem; padding-inline: 1rem; }
  .clb-top::-webkit-scrollbar { display: none; } .clb-top a { flex: none; }
}
.clb a { padding: .5rem .9rem; border-radius: 12px; background: var(--pill); color: var(--ink); font-weight: 600; text-decoration: none; }
.clb a:hover { background: color-mix(in srgb, var(--ink) 10.2%, transparent); }
.clubs-all summary { cursor: pointer; color: var(--accent-ink); font-weight: 600; margin: .2rem 0 .4rem; list-style: none; }
.clubs-all summary::-webkit-details-marker { display: none; } .clubs-all[open] summary { display: none; }
.syn2 { color: var(--muted2); margin: .2rem 0 1.2rem; } .syn2 b { color: var(--ink); }
.bd { display: inline-grid; place-items: center; width: 2rem; height: 2rem; border-radius: 8px; color: #fff;
  font: 700 .72rem/1 Barlow, system-ui, sans-serif; flex: none; }
.wk { border: 1.5px solid var(--accent-line); border-radius: 14px; padding: .9rem 1rem .4rem; margin-bottom: 1.6rem;
  background: linear-gradient(color-mix(in srgb, var(--accent) 6.275%, transparent), transparent); }
.wk h2 { margin: 0; } .wk > p { margin: .1rem 0 .5rem; color: var(--muted2); font-size: .9rem; }
.wk div { display: grid; grid-template-columns: 2.6rem 1fr 1fr; gap: .8rem; align-items: center;
  padding: .55rem 0; border-top: 1px solid color-mix(in srgb, var(--ink) 7.84%, transparent); }
.wk span { color: var(--muted2); font-size: .92rem; } .wk .bd { color: #fff; font-size: .72rem; } .wk em { font-style: normal; color: var(--accent-ink); }
.grp { color: var(--accent-ink); text-transform: uppercase; letter-spacing: .08em; font-size: .78rem; font-weight: 600;
  margin: 1.4rem 0 .3rem; }
.tb { display: grid; grid-template-columns: 2.6rem minmax(9rem, 1.2fr) 2fr 1.6fr 5.5rem 1rem; gap: .8rem;
  align-items: center; padding: .55rem .3rem; border-bottom: 1px solid color-mix(in srgb, var(--ink) 7.84%, transparent); color: var(--ink); text-decoration: none; }
a.tb:hover { background: color-mix(in srgb, var(--ink) 3.14%, transparent); }
.tb small { display: block; color: var(--muted2); font-size: .78rem; }
.tb .n { color: var(--muted2); text-align: right; font-size: .9rem; } .tb .ar { color: var(--accent-ink); }
.tb b { font-weight: 600; } .tb i { font-style: normal; color: var(--accent-ink); font-weight: 600; }
/* The hub's grid wraps and never scrolls: no overflow from the rounds' row (.cards above), which cut the hover's rise,
   ring and shadow off the cards (the user, 14 Dec 2026, via UX). */
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(15.5rem, 1fr)); gap: .8rem; overflow: visible; scroll-snap-type: none; }
.cd { display: flex; flex-direction: column; gap: .45rem; min-width: 0; padding: .85rem .9rem; border-radius: 14px;
  background: var(--panel); border: 1px solid var(--line); color: var(--ink); text-decoration: none; }
a.cd:hover { border-color: var(--accent-line); }
.cd-h { display: flex; align-items: center; gap: .6rem; min-width: 0; } .cd-h b { font-weight: 600; }
.cd-h small { display: block; color: var(--muted2); font-size: .8rem; }
.cd-h > span:nth-child(2) { flex: 1; min-width: 0; }
.cd-near { flex: none; align-self: flex-start; border: 1px solid var(--accent-line); color: var(--accent-ink); border-radius: 999px;
  padding: .1rem .5rem; font-size: .72rem; font-weight: 600; white-space: nowrap; }
.cd-x, .cd-n { color: var(--muted2); font-size: .88rem; } .cd-x { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cd-x b { color: var(--ink); font-weight: 600; } .cd i { font-style: normal; color: var(--accent-ink); font-weight: 600; }
.cd-n small { display: block; font-size: .8rem; } .cd-c { color: var(--muted2); font-size: .8rem; margin-top: auto; }
@media (max-width: 40rem) {
  .wk div { grid-template-columns: 2.6rem 1fr; row-gap: .15rem; } .wk div > span:last-child { grid-column: 2; }
}
"""

# The big clubs of /match/ (the user's list via UX, 14 Dec 2026), four per big league.
BIG_CLUBS = ["epl:MCI", "epl:LIV", "epl:ARS", "epl:CHE", "laliga:RMA", "laliga:FCB", "laliga:ATM", "laliga:SEV",
             "seriea:JUV", "seriea:MIL", "seriea:INT", "seriea:NAP", "bundesliga:FCB", "bundesliga:BVB", "bundesliga:RBL",
             "bundesliga:B04", "ligue1:PSG", "ligue1:OM", "ligue1:OL", "ligue1:LOSC"]

# The league of each language's country, for « Près de chez toi » on /match/ (option B).
NEAR = {"fr": ("ligue1",), "en": ("epl",), "es": ("laliga",), "pt": ("ligaportugal",), "pt-br": ("brasileirao",),
        "de": ("bundesliga",), "it": ("seriea",), "nl": ("eredivisie",), "tr": ("superlig",), "ar": ("saudi",),
        "ja": ("j1",), "id": ("idsl",)}

FIND_JS = """(function () {
  var box = document.querySelector(".find"), input = box.querySelector("input"), list = box.querySelector("ul"),
    none = box.querySelector(".none");
  var teams = JSON.parse(box.dataset.teams);
  function norm(s) {
    return s.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase().replace(/[\\s.,'\\u2019\\/&()-]+/g, " ").trim();
  }
  // How well a club answers (the user via UX): its initials exactly, then the start of its name, then the start of
  // another name; a query of four letters or less looks no further than the start of a word, never in the middle
  // (« OM » is Marseille, not Como nor Roma); longer, anywhere. With the other name that found it, if any.
  function rank(t, q) {
    // Between equals, the shown name exactly, then another name exactly (« Milan » is the AC Milan before the
    // Inter · Milan), then the rest.
    var flat = q.replace(/ /g, ""), short = flat.length <= 4, name = norm(t[0]), best = 9, via = null, ex = 2;
    function see(r, s, a) {
      var e = s === q ? (a ? 1 : 0) : 2;
      if (r < best || (r === best && e < ex)) { best = r; via = a; ex = e; }
    }
    if (name.indexOf(q) === 0) see(1, name, null);
    (t[4] || []).forEach(function (x) {
      var s = norm(x[0]);
      if (x[1] === "a" && s.replace(/ /g, "") === flat) see(0, q, x[0]);
      else if (s === q) see(1, s, x[0]);  // the whole of another name (« Real », « Rome »): as good as the name's start
      else if (s.indexOf(q) === 0) see(2, s, x[0]);
      else if ((" " + s).indexOf(" " + q) >= 0) see(3, s, x[0]);
      else if (!short && s.indexOf(q) >= 0) see(4, s, x[0]);
    });
    if ((" " + name).indexOf(" " + q) > 0) see(3, name, null);
    else if (!short && name.indexOf(q) > 0) see(4, name, null);
    // No other name beside one the shown name already holds as a word (« Paris FC », not « Paris FC · Paris »).
    return [best, ex, via && (" " + name + " ").indexOf(" " + norm(via) + " ") < 0 ? via : null];
  }
  box.hidden = false;
  // The footer's « Chercher ». The browser moves the focus to the anchor after the page has loaded, so ours comes after.
  function seek() { if (location.hash === "#chercher") setTimeout(function () { input.focus(); }, 60); }
  window.addEventListener("hashchange", seek); window.addEventListener("load", seek); seek();
  input.addEventListener("input", function () {
    var q = norm(input.value); list.innerHTML = "";
    if (!q) { list.hidden = true; none.textContent = ""; return; }
    teams.map(function (t, i) { var r = rank(t, q); return [r[0], r[1], i, t, r[2]]; })
      .filter(function (x) { return x[0] < 9; })
      .sort(function (a, b) { return a[0] - b[0] || a[1] - b[1] || a[2] - b[2]; })
      .slice(0, 12).forEach(function (x) {
      var t = x[3], li = document.createElement("li"), a = document.createElement("a");
      a.href = t[2].charAt(0) === "/" ? t[2] : box.dataset.base + "/match/" + t[2] + "/" + (t[1] ? "?equipe=" + encodeURIComponent(t[1]) : "");
      a.textContent = t[0];
      if (x[4]) { var al = document.createElement("span"); al.className = "al"; al.textContent = "\\u00b7 " + x[4]; a.appendChild(al); }
      var sm = document.createElement("small"); sm.textContent = t[3]; a.appendChild(sm);
      li.appendChild(a); list.appendChild(li);
    });
    list.hidden = !list.children.length;
    none.textContent = list.hidden ? box.dataset.none : "";
  });
})();"""


CUP_NEAR = {"fr": "cdf", "en": "facup", "es": "copadelrey", "it": "coppaitalia", "de": "pokal"}  # the cup of the page's country (as NEAR)


def index_page(leagues: list[dict]) -> str:
    """ralenti.app/match/: a team finder, the games of the coming days by competition, then every
    competition, grouped: leagues, European cups, seasons over."""
    def badge(lg: str) -> str:
        code, color, _ = BADGES.get(lg, (lg[:3].upper(), "#333", ""))
        return f'<span class="bd" style="background:{color}" aria-hidden="true">{e(code)}</span>'

    n_games = sum(sum(1 for gs in x["rounds"].values() for g in gs if g.get("videos")) for x in leagues)
    n_versions = sum(len(g["videos"]) for x in leagues for gs in x["rounds"].values() for g in gs if g.get("videos"))
    fr = L == "fr"
    # How many competitions have pages, beside how many the app follows (the user, 11 Dec 2026): « 9 compétitions »
    # alone read as all that Ralenti offers.
    followed = len(APP_LEAGUES)
    # One line (UX's « sommaire »): the competitions here beside those the app follows, the games, how fresh.
    if fr:
        syn = (f'<p class="syn2">{len(leagues) + len(MMA_SHOWN)} compétitions · l’appli en suit {followed} · '
               f'<b>{n_games} matchs</b> · mis à jour toutes les 15 min</p>')
    else:
        syn = (f'<p class="syn2">{plural("comp_here", len(leagues) + len(MMA_SHOWN), k=followed)} · <b>{plural("n_games", n_games)}</b> · '
               f'{T("updated")}</p>')

    # Every club, for the finder, first (the user via UX): its page, its competitions under its name.
    by_club: dict[str, dict] = {}
    for x in leagues:
        for gs in x["rounds"].values():
            for g in gs:
                for t in (g["home"], g["away"]):
                    cid = team_id(x["league"], t["key"]) if t.get("key") else None
                    if cid and cid in CLUB_SLUG:
                        c = by_club.setdefault(cid, {"names": {}, "leagues": set()})
                        c["names"].setdefault(x["league"], t["name"]); c["leagues"].add(x["league"])
    # With its other names (the user via UX): initials, nicknames, the name in this page's language. The most
    # watched first, like the clubs' row: the finder keeps this order between clubs found the same way (the user
    # via UX: « garde Madrid en premier, puis par vues »).
    views = {team_url(slug): n for xs in TEAM_RANK.values() for n, _, slug in xs}
    clubs = sorted(((c["names"].get(cid.split(":")[0]) or next(iter(c["names"].values())), "", team_url(CLUB_SLUG[cid]),
                     " · ".join(league_names(lg)[0] for lg in sorted(c["leagues"], key=lambda lg: ORDER.index(lg) if lg in ORDER else 99)),
                     [[n, k[0]] for n, k in names_for(cid, bar_code(L))])
                    for cid, c in by_club.items()), key=lambda c: (-views.get(c[2], 0), norm_name(c[0])))
    # The competitions too, first (option B): no club key, the link opens the league.
    comps = [(league_names(x["league"])[0], "", x["league"],
              BADGES.get(x["league"], ("", "", ""))[2] if fr else TEXTS[L]["countries"].get({"nba": "mls"}.get(x["league"], x["league"]), ""),
              # a cup under its other names too: « Copa del Rey », « Pokal » find « Coupe du Roi », « Coupe d'Allemagne » (UX)
              [[n, "name"] for n in CUP.OTHER.get(x["league"], []) if n != league_names(x["league"])[0]])
             for x in leagues]
    # MMA: its leagues, and every fighter with a bout's page; no page per fighter (the user, 19 Dec 2026), the link
    # opens his league with the filter filled.
    comps += [(league_names(x["league"])[0], "", x["league"], "MMA", []) for x in MMA_SHOWN]
    fighters: dict[tuple, str] = {}
    for x in MMA_SHOWN:
        for g in x["games"]:
            for side in ("home", "away"):
                bare = g[side]["name"].strip("\u2068\u2069")
                fighters.setdefault((x["league"], bare), g[side]["name"])
    from urllib.parse import quote
    clubs = clubs + comps + [(name, "", f"{P()}/match/{lg}/?q={quote(bare)}", league_names(lg)[0], [])
                             for (lg, bare), name in sorted(fighters.items(), key=lambda kv: norm_name(kv[0][1]))]
    # A short placeholder that fits beside the title and on a phone (UX); the label keeps the whole sentence.
    find_l, find_ph = (("Cherche ton équipe ou ta compétition", "⌕ Équipe ou compétition…")
                       if fr else (T("find_any"), "⌕ " + T("find_short")))
    if MMA_SHOWN:  # it finds a fighter too
        find_ph = "⌕ " + mw("find_short")
    # Nothing found: one quiet line where the list would open, read out by screen readers (UX, the user, 13 Dec).
    find_none = "Aucun club ni compétition ne s’appelle ainsi" if fr else T("find_none")
    find = (f'<div class="find" id="chercher" hidden data-base="{P()}" data-none="{e(find_none)}" data-teams="{e(json.dumps([list(c) for c in clubs], ensure_ascii=False))}">'
            f'<input type="search" aria-label="{e(find_l)}" placeholder="{e(find_ph)}">'
            '<ul hidden></ul><p class="none" role="status"></p></div>')

    # The competitions as a table of contents (UX's « sommaire », the user 14 Dec 2026: « les compétitions ne
    # s'affichent qu'après le scroll », « un utilisateur … doit être amené à naviguer dans l'arborescence »): one line
    # each, its next round, « cette sem. » when it plays in the coming week; the groups of the home page's « Les
    # compétitions », in three columns; the league of the page's country first in its group, marked « chez toi » (on
    # a phone its group comes first). The week's arrival times and the latest scores live on the competitions' pages.
    now = datetime.now(timezone.utc)
    near = [x for x in leagues if x["league"] in NEAR.get(L, ())]
    # The site's groups without its « natcups » (its title is not in GROUP_T): the cups are our « national » group below.
    fgroups = [(g, lgs) for g, lgs in site_build.FOOTBALL_GROUPS if g != "natcups"]
    titles = dict(zip([g for g, _ in fgroups], site_build.GROUP_T[bar_code(L)]))
    region = {lg: g for g, lgs in fgroups for lg in lgs}
    region["nba"] = "americas"  # not football: in the Americas until the hub gets its sports (UX, option B)
    home_tag = "chez toi" if fr else T("home_tag")
    week_tag = "cette sem." if fr else T("this_week")

    def line(x: dict) -> str:
        lg = x["league"]
        cs = [c for c in x["current"] if not moved(c, x["current"])]
        if lg in CUP.CUPS:  # a cup's round may be spread over weeks: none of its ties is a game put off
            cs = x["current"]
        tag = f'<i>{e(home_tag)}</i>' if x in near or CUP_NEAR.get(L) == lg else ""
        if cs:
            soon = any(c["status"] in ("SCHEDULED", "TIMED", "IN_PLAY", "PAUSED") and when(c["date"]) < now + timedelta(days=7)
                       for c in cs)
            nxt = (e(round_label(cs[0])) if is_night(cs[0]) else  # « Nuit de mercredi à jeudi 17 déc. »
                   f'{e(cup_short(cs[0]["round"]["stage"], lg) if lg in CUP.CUPS else short_label(round_label(cs[0])))} · '
                   f'{date_span(([c for c in cs if c["status"] in ("SCHEDULED", "TIMED")] or cs) if lg in CUP.CUPS else cs)}'
                   ) + (f' <em>{e(week_tag)}</em>' if soon else "")
            cls = "rn"
        else:
            nxt, cls = e("Saison terminée" if fr else T("season_over")), "rn d"
        # #basket: the NBA's line, until basketball has a group of its own (the footer's link per sport, UX)
        return (f'<a class="r{" me" if x in near else ""}"{' id="basket"' if lg == "nba" else ""} href="{P()}/match/{lg}/">{badge(lg)}'
                f'<span class="rm"><b>{e(league_names(lg)[0])}</b>{tag}</span><span class="{cls}">{nxt}</span>'
                f'<span class="ra" aria-hidden="true">{"‹" if rtl() else "›"}</span></a>')

    groups = []
    titles["national"] = CUP.w(L, "group")
    for c in CUP.CUPS:
        region[c] = "national"
    for g in ["big5", "national"] + [g for g, _ in fgroups if g != "big5"]:  # the cups after « Les cinq grands » (UX)
        xs = [x for x in leagues if region.get(x["league"], "asia") == g]
        xs.sort(key=lambda x: x not in near and CUP_NEAR.get(L) != x["league"])  # the page's country's league first in its group
        if xs:
            mine = any(x in near for x in xs)
            first = "" if any('id="football"' in x for x in groups) else ' id="football"'  # the first football group
            groups.append(f'<div class="cg{" home" if mine else ""}"{first}><h2 class="grp">{e(titles[g])}</h2>'
                          + "".join(line(x) for x in xs) + "</div>")
    def mma_line(x: dict) -> str:
        lg = x["league"]
        to_come = sorted((n for n in x["nights"] if not mma_has(n) and when(n["date"]) > now - timedelta(hours=12)),
                         key=lambda n: n["date"])
        n = to_come[0] if to_come else next(n for n in x["nights"] if mma_has(n))
        soon = bool(to_come) and when(n["date"]) < now + timedelta(days=7)
        nxt = (f'{e(mma_label(lg, n["name"]) if to_come else mw("last_night"))} · {e(day_mon(when(n["date"])))}'
               + (f' <em>{e(week_tag)}</em>' if soon else ""))
        return (f'<a class="r" href="{P()}/match/{lg}/">{badge(lg)}<span class="rm"><b>{e(league_names(lg)[0])}</b></span>'
                f'<span class="rn">{nxt}</span><span class="ra" aria-hidden="true">{"‹" if rtl() else "›"}</span></a>')
    if MMA_SHOWN:  # its own group, last (UX's mock-up): the line gives the next night, else the last one
        order = list(MMA.LEAGUES)
        groups.append('<div class="cg" id="mma"><h2 class="grp">MMA</h2>'
                      + "".join(mma_line(x) for x in sorted(MMA_SHOWN, key=lambda x: order.index(x["league"]))) + "</div>")
    table = f'<nav class="toc" aria-label="{e(explore())}">' + "".join(groups) + "</nav>"
    week = ""

    # The clubs of the page's country's league (UX: no « most followed » promise), by the views of their
    # highlights this season: eight, then all of them.
    # « Les grands clubs » (the user's list, via UX), with their badges, above the local league's clubs; the local
    # league's own are not repeated.
    names = {slug: name for xs in TEAM_RANK.values() for _, name, slug in xs}
    local = NEAR.get(L, ())[:1]
    big = []
    for cid in BIG_CLUBS:
        slug = CLUB_SLUG.get(cid)
        if cid.split(":")[0] in local or not slug or slug not in names:
            continue
        sigle, bg, fg, ring = club_badges.BADGES.get(cid) or (cid.split(":")[1], "#333333", "#FFFFFF", "#FFFFFF")
        # The apps' rule (Theme.kt Crest): the initials at 0.42 of the diameter up to two letters, 0.36 at three, x0.8 at
        # four, x0.66 at five; the ring 3/64 of the size.
        size = 0.42 if len(sigle) <= 2 else 0.36 * {3: 1, 4: 0.8}.get(len(sigle), 0.66)
        mark = (f'<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11.3" fill="{bg}" '
                f'stroke="{ring}" stroke-width="1.1"/><text x="12" y="12" dy=".35em" text-anchor="middle" font-size="{24 * size:.1f}" '
                f'font-weight="800" font-family="Barlow Condensed,Barlow,sans-serif" fill="{fg}">{e(sigle)}</text></svg>')
        big.append(f'<a class="gc" href="{team_url(slug)}">{mark}{e(names[slug])}</a>')
    club_row = (f'<h2 class="grp clb-h">{e("Les grands clubs" if fr else T("big_clubs"))}</h2>'
                f'<div class="clb clb-big">{"".join(big)}</div>') if big else ""
    for lg in local:
        xs = TEAM_RANK.get(lg) or []
        if len(xs) >= 4:
            chip = lambda x: f'<a href="{team_url(x[2])}">{e(x[1])}</a>'
            club_row += (f'<h2 class="grp clb-h">{e(tt("clubs_of", league=league_names(lg)[0]))}</h2>'
                        f'<div class="clb clb-top">{"".join(chip(x) for x in xs[:8])}</div>'
                        + (f'<details class="clubs-all"><summary>{e(tt("all_clubs"))}</summary>'
                           f'<div class="clb">{"".join(chip(x) for x in sorted(xs[8:], key=lambda x: norm_name(x[1])))}</div></details>'
                           if len(xs) > 8 else ""))
    matches = explore()
    cta, disc = (("Tous ces résumés sur ta télé, dans l’ordre de tes ligues.", "Découvrir Ralenti") if fr else
                 (T("cta_list"), T("discover")))
    body = f"""<style>{LEAGUE_CSS}{INDEX_CSS}</style>
{crumbs_nav([("Ralenti", home()), (matches, None)])}
<div class="ihd"><div><h1>{"Les résumés, match par match" if fr else T("index_h1")}</h1>{syn}</div>{find}</div>
{table}
{club_row}
<div class="cta"><span>{cta}</span><a class="btn" href="{home()}">{disc}</a></div>
<script>{FIND_JS}</script>"""
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Ralenti", "item": SITE + home()},
        {"@type": "ListItem", "position": 2, "name": matches, "item": f"{SITE}{P()}/match/"}]}]
    # The page's title and description name no sport alone (the user, 20 Dec 2026: « résumés de foot » no longer fits):
    # the sports that have pages here lead the description, then the leagues, the NBA and the UFC once they have theirs.
    names = site_build.T[bar_code(L)]
    sports = [names.get("sport_football", "Football")]
    extra = []
    if any(x["league"] == "nba" for x in leagues):
        sports.append(names.get("sport_basketball", "Basketball"))
        extra.append("NBA")
    if MMA_SHOWN:
        sports.append(names.get("sport_mma", "MMA"))
        extra += ["UFC"] if any(x["league"] == "ufc" for x in MMA_SHOWN) else []
    if L != "de":  # a list in a sentence: only the first sport keeps its capital (German nouns keep theirs; « MMA » too)
        sports = sports[:1] + [x if x.isupper() else x[:1].lower() + x[1:] for x in sports[1:]]
    sep, colon = {"ja": ("、", "："), "ar": ("، ", ": "), "fr": (", ", " : ")}.get(L, (", ", ": "))
    desc = ("Ligue 1, Premier League, Ligue des champions… chaque match avec toutes ses versions vidéo, "
            "et celles qui passent en France.") if fr else T("index_desc")
    desc = sep.join(sports) + colon + desc.replace("…", "".join(sep + x for x in extra) + "…", 1)
    title = "Tous les résumés, match par match · Ralenti" if fr else T("index_title")
    return page(title, desc, f"{SITE}{P()}/match/", body, ld)


def sort_name(name: str) -> tuple:
    """A country's place in a list: by its Latin letters, then (other scripts) by its own, without the article."""
    name = name.removeprefix("the ").removeprefix("ال")
    return norm_name(name), name


def norm_name(s: str) -> str:
    import unicodedata
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


# ---------- Build ----------
# ---- Team pages (the user, 11 Dec 2026): a club's games on its calendar, league and European cup mixed;
# the next game on top (and the one after when in another competition), then the games played, newest
# first, by month. Every club with a game here has one; a club is one key across competitions.

TEAM_POOL: list[dict] = []
LEAGUE_ETA: dict[str, dict] = {}  # league -> the round to come's games and when their highlights come (french())  # this language's games of every league: pages written, rounds to come
# The competitions' colours as dots on a dark page (the app's, lightened where too dark to see).
DOTS = {"ligue1": "#DAE025", "epl": "#A35CFF", "laliga": "#FF4B44", "seriea": "#2FA4E7", "bundesliga": "#E8353F",
        "eredivisie": "#FF7A1A", "ligaportugal": "#3FA34D", "brasileirao": "#2BC46B", "ucl": "#5B7BFF",
        "uel": "#F68E1F", "uecl": "#22C55E", "unl": "#6F8CFF", "superlig": "#FF4A55", "mls": "#4F7DFF",
        "saudi": "#2FBF71", "j1": "#FF4D5E", "idsl": "#FF5A66", "championship": "#8C9BFF", "scotprem": "#6FA8FF", "nba": "#C9082A", "cdf": "#7FA2FF", "facup": "#FF6B7F",
        "carabao": "#39D98A", "copadelrey": "#FF8A7A", "coppaitalia": "#4FD1A5", "pokal": "#8FE06A"}
ORDER = ["ligue1", "epl", "championship", "scotprem", "laliga", "seriea", "bundesliga", "eredivisie", "ligaportugal", "superlig", "brasileirao", "mls",
         "saudi", "j1", "idsl", "ucl", "uel", "uecl", "unl", "cdf", "facup", "carabao", "copadelrey", "coppaitalia", "pokal", "nba"]


def team_id(league: str, key: str) -> str:
    """One key per club: « ligue1:OM » in Ligue 1 as in the European cups. A Championship club that the Premier
    League's table holds too (the English cups name it « epl:BUR ») keeps that key: one page for its league
    games and its cup ties."""
    if league == "championship" and ":" not in key and key in SHARED_WITH_EPL:
        return f"epl:{key}"
    return key if ":" in key else f"{league}:{key}"


def tt(key: str, team: str | None = None, **kw) -> str:
    t = TT[L]
    if L == "fr" and team and f"{key}_v" in t and re.match(r"[AEIOUYÉÈÂÎÔaeiouyéèâîô]", team.lstrip("⁨")):
        key += "_v"  # « Résumés d’Arsenal »
    return t[key].format(team=team or "", **kw)


def team_url(slug: str, lang: str | None = None) -> str:
    lang = lang or L
    return f'{"" if lang == "fr" else "/" + lang}/{TT[lang]["dir"]}/{slug}/'


TEAM_CSS = """
.tm h1 { margin: .4rem 0 .2rem; } .tm .syn { margin: 0; }
.tm .syn a { color: inherit; text-decoration: underline; text-decoration-color: color-mix(in srgb, var(--ink) 25.1%, transparent); text-underline-offset: .15em; }
.tm .syn a:hover { color: var(--ink); text-decoration-color: var(--accent-line); }
@media (max-width: 640px) { .tm.one ~ .mo .tr .c .dot, .tm.one ~ .mo .tr .c .cn { display: none; } .tm.one ~ .mo .tr .c::after { margin-inline-start: 0; } }
.tchips { display: flex; gap: .45rem; flex-wrap: wrap; margin: 1rem 0 1.1rem; }
.tchips button { font: 600 .85rem/1 Barlow, system-ui, sans-serif; padding: .45rem .8rem; border-radius: 99px; border: 1px solid color-mix(in srgb, var(--ink) 14.12%, transparent);
  background: none; color: var(--ink2); cursor: pointer; display: inline-flex; gap: .45rem; align-items: center; }
.tchips button.on { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
.dot { width: .62rem; height: .62rem; border-radius: 50%; display: inline-block; flex: none; box-sizing: border-box; }
.dot.ring { border: 2.5px solid; background: none; } .dot.sq { border-radius: 2px; }
.nxs { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr)); gap: .7rem; margin-bottom: .6rem; }
.nxs .nx { margin: 0; padding: .6rem .9rem .55rem; } .nxs .nx.two { border-color: color-mix(in srgb, var(--ink) 14.12%, transparent); background: none; }
.nxs small { display: flex; gap: .45rem; align-items: center; color: var(--accent-ink); font-weight: 600; font-size: .74rem; text-transform: uppercase; letter-spacing: .05em; }
.nxs .nx.two small { color: var(--muted); }
.nxs b { display: block; font: 800 1.25rem/1.1 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; margin: .2rem 0 .1rem; color: var(--ink); }
.nxs span { color: var(--muted); font-size: .85rem; } .nxs em { font-style: normal; color: var(--accent-ink); }
.mo { margin: 1rem 0 0; } .mo h2 { font-size: 1.2rem; margin: 0; color: var(--ink2); padding-bottom: .3rem; border-bottom: 1px solid var(--line); }
.tg { display: grid; grid-template-columns: 1fr 1fr; column-gap: 2rem; }
.tr { display: grid; grid-template-columns: 7rem .7rem minmax(0, 9.5rem) 2.6rem minmax(0, 9.5rem) auto; justify-content: start;
  align-items: center; gap: .5rem; padding: .32rem .25rem; border-bottom: 1px solid var(--rule); font-size: .9rem; color: var(--ink4); text-decoration: none; }
a.tr:hover { background: var(--pill); }
.tr .t { color: var(--muted2); font-size: .8125rem; white-space: nowrap; } .tr .h { text-align: right; }
.tr .h, .tr .a { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tr .c { display: flex; align-items: center; color: var(--muted); font-size: .8rem; }
.tr .c .cn { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
.tr .s { font: 800 1rem/1.3 "Big Shoulders", Impact, sans-serif; text-align: center; background: var(--pill); border-radius: 6px; color: var(--ink); }
.tr .v { color: var(--muted2); font-size: .8125rem; padding-inline-start: .3rem; } .tr .me { font-weight: 700; color: var(--ink); }
.nbat .tr { grid-template-columns: 7rem .7rem minmax(0, 9.5rem) 4.6rem minmax(0, 9.5rem) auto; }
@media (max-width: 52rem) { .tg { grid-template-columns: 1fr; } }
@media (max-width: 40rem) {
  .mo { margin-top: 1.3rem; } .mo h2 { border: 0; font-size: 1.3rem; }
  .nxs .nx { padding: .9rem 1rem .8rem; } .nxs b { font-size: 1.5rem; margin: .3rem 0 .2rem; } .nxs span { font-size: .9rem; }
  .tr, .nbat .tr { grid-template-columns: 1fr 2.6rem 1fr 2.2rem; justify-content: stretch; gap: .2rem .4rem; padding: .45rem .25rem; font-size: .92rem; }
  .nbat .tr { grid-template-columns: 1fr 3.9rem 1fr 2.2rem; }
  .tr .t { display: none; } .tr .c { grid-row: 2; grid-column: 1 / -1; gap: .45rem; }
  .tr .c .cn { position: static; width: auto; height: auto; clip: auto; }
  .tr .v { text-align: right; padding: 0; font-size: .75rem; color: var(--muted); }
  .tr .c::after { content: attr(data-when); margin-inline-start: -.2rem; } }
"""

TEAM_JS = """(function () {
  var bs = document.querySelectorAll('.tchips button');
  bs.forEach(function (b) { b.addEventListener('click', function () {
    bs.forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); });
    var lg = b.getAttribute('data-lg');
    document.querySelectorAll('.tr').forEach(function (r) { r.hidden = !!lg && r.getAttribute('data-lg').split(' ').indexOf(lg) < 0; });
    document.querySelectorAll('.mo').forEach(function (m) {
      m.hidden = !m.querySelector('.tr:not([hidden])'); });
  }); });
})();"""


def month_title(d: datetime) -> str:
    if L == "fr":
        return f"{MONTHS[d.month - 1].capitalize()} {d.year}"
    m = TEXTS[L]["months"][d.month - 1]
    if TEXTS[L].get("month_title"):  # « 2026年12月 »
        return TEXTS[L]["month_title"].format(month=m, y=d.year + TEXTS[L].get("era", 0))
    return f"{m[:1].upper()}{m[1:]} {d.year + TEXTS[L].get('era', 0)}"


def league_lags() -> dict[str, float]:
    """Per competition, how long after kick-off its first video in the page's language comes (that plays in
    France, on French pages): the median over this season's games, from 5 games up."""
    lags: dict[str, list[float]] = {}
    for g in TEAM_POOL:
        vs = [v for v in g.get("videos") or [] if v["lang"] == vlang() and v.get("published") and (plays_here(v) or L != "fr")]
        if vs:
            lags.setdefault(g["league"], []).append(min(v["published"] for v in vs) - when(g["date"]).timestamp())
    return {lg: median(xs) for lg, xs in lags.items() if len(xs) >= 5}


def eta_of(g: dict, lags: dict[str, float], played: list[dict] | None = None) -> str | None:
    """The league page's word for a game of its round to come (« dim. 13 vers minuit » when the channel posts the
    round at once); else from the median lag of the competition."""
    le = LEAGUE_ETA.get(g["league"])
    if le and g["slug"] in le["slugs"]:
        if not le["part"]:
            return le["base"]
        # The channel covers a few games a round: promise it only if it covered most of this club's.
        mine = [x for x in played or [] if x["league"] == g["league"]]
        had = sum(1 for x in mine if any(v["lang"] == vlang() and (plays_here(v) or L != "fr") for v in x["videos"]))
        return le["base"] if mine and had >= 0.8 * len(mine) else None
    return lag_when(g, lags[g["league"]]) if lags.get(g["league"]) else None


def lag_when(g: dict, lag: float) -> str:
    """« dim. vers minuit »: the day (short) and the hour the highlights should come."""
    out = datetime.fromtimestamp(when(g["date"]).timestamp() + lag, tz())
    day = out - timedelta(hours=1) if out.hour == 0 else out
    return mark(out, "eta-short", f"{day_short(day)} {clock(out)}")


def team_page(slug: str, name: str, games: list[dict], upcoming: list[dict], image: tuple | None,
              lags: dict[str, float] | None = None) -> str:
    """games: this club's games with a page, newest first; upcoming: its games to come, soonest first."""
    leagues = sorted({g["league"] for g in games + upcoming}, key=lambda lg: ORDER.index(lg) if lg in ORDER else 99)
    names = {lg: league_names(lg) for lg in leagues}
    lags = lags or {}
    url = f"{SITE}{team_url(slug)}"
    nv = sum(len(g["videos"]) for g in games)
    # A full dot for a league, a ring for a European cup: the shape tells them apart whatever the colours (UX).
    dot = lambda lg: (f'<i class="dot ring" style="border-color:{DOTS.get(lg, "#888")}"></i>' if lg in CUPS
                      else f'<i class="dot sq" style="background:{DOTS.get(lg, "#888")}"></i>' if lg in CUP.CUPS  # a square: a national cup
                      else f'<i class="dot" style="background:{DOTS.get(lg, "#888")}"></i>')
    # The competitions lead to their pages (UX).
    comps = join([f'<a href="{P()}/match/{lg}/">{e(names[lg][0])}</a>' for lg in leagues])
    if L == "fr":
        syn = (f'<b>{len(games)} match{"s" if len(games) > 1 else ""}</b> · <b>{nv} version{"s" if nv > 1 else ""}</b> · {comps}')
    else:
        syn = f'<b>{plural("n_games", len(games))}</b> · <b>{plural("n_versions", nv)}</b> · {comps}'
    counts = {lg: sum(1 for g in games if g["league"] == lg) for lg in leagues}
    franchise = leagues == ["nba"]
    chips = (f'<div class="tchips" role="group"><button class="on" aria-pressed="true">{tt("all")} · {len(games)}</button>'
             + "".join(f'<button data-lg="{lg}" aria-pressed="false">{dot(lg)}{e(names[lg][0])} · {counts[lg]}</button>'
                       for lg in leagues if counts[lg]) + "</div>") if len([lg for lg in leagues if counts[lg]]) > 1 else ""
    head, sub = e(tt("h1", name)), ""

    def cup_dot(g: dict) -> str:  # on a franchise's page the dot tells the NBA Cup's games apart (UX), else the league
        return (dot("nba") if (g.get("round") or {}).get("cup") else "") if franchise else dot(g["league"])
    if franchise:  # the big sigle, « Résumés des Lakers », the full name and the record (UX)
        key = (games + upcoming)[0][(games + upcoming)[0]["_side"]]["key"]
        cup = sum(1 for g in games if (g.get("round") or {}).get("cup"))
        if cup:  # Saison régulière · Coupe NBA (Playoffs in the spring)
            chips = (f'<div class="tchips" role="group"><button class="on" aria-pressed="true">{e(nw("rs"))} · {len(games)}</button>'
                     f'<button data-lg="cup" aria-pressed="false">{dot("nba")}{e(nw("cup"))} · {cup}</button></div>')
        if L == "fr":
            head = e(f"Résumés {NBA.fr_de(name.strip('⁨⁩'))}")
        head = NBA.sigle(key, big=True) + head
        got = NBA.rank_of(NBA.standings([g for g in TEAM_POOL if g["league"] == "nba"]), key)
        if got and key in NBA.TEAMS:
            conf, pos, w, l = got
            sub = (f'<p class="tmsub">{e(nw("team_rec", full=NBA.TEAMS[key][0], w=w, l=l, rank=ordinal(pos), conf=nw(conf.lower())))}</p>')
    # The next game, and the one after when it is in another competition.
    nxt = upcoming[:1]
    if nxt:
        other = next((g for g in upcoming[1:] if g["league"] != nxt[0]["league"]), None)
        if other:
            nxt.append(other)
    boxes = ""
    for i, g in enumerate(nxt):
        d = when(g["date"])
        label = tt("next") if i == 0 else tt("then")
        boxes += (f'<div class="nx{" two" if i else ""}"><small>{e(label)} · {cup_dot(g)}{e(names[g["league"]][0])}</small>'
                  f'<b>{e(vs(g))}</b><span>{ttime(g["league"], g, "long", e(kickoff(g["date"])))}'
                  + (f' · <em>{e(ew("head", lang=lang_in(LANG.get(vlang(), vlang())), x=w))}</em>'
                     if (w := eta_of(g, lags, games)) else "") + '</span></div>')
    boxes = f'<div class="nxs">{boxes}</div>' if boxes else ""
    rows = []
    by_month: dict[tuple, list[dict]] = {}
    for g in games:
        d = when(g["date"])
        by_month.setdefault((d.year, d.month), []).append(g)
    for (y, mth), gs in by_month.items():
        rows.append(f'<section class="mo"><h2>{e(month_title(when(gs[0]["date"])))}{tz_label()}</h2><div class="tg">')
        for g in gs:
            d = when(g["date"])
            sc = g.get("score") or {}
            h, a = sc.get("home"), sc.get("away")
            first, second = sides(g)
            at = first == "away"
            h, a = sc.get(first), sc.get(second)
            me_h = " me" if g["_side"] == first else ""
            me_a = "me" if g["_side"] == second else ""
            v = len(g["videos"])
            vtxt = f"{v} v." if L == "fr" else T("versions_short", n=v)
            when_txt = f" · {day_short(d)} {day_mon(d)}"
            lgs = g["league"] + (" cup" if (g.get("round") or {}).get("cup") else "")
            rows.append(f'<a class="tr" data-lg="{lgs}" href="{P()}/match/{g["league"]}/{g["slug"]}/">'
                        f'<span class="t">{ttime(g["league"], g, "dshm", f"{day_short(d)} {d.day} · {hm(d)}")}</span>'
                        f'<span class="c" title="{e(names[g["league"]][0])}" data-when="{e(when_txt)}">{cup_dot(g)}'
                        f'<span class="cn">{e(names[g["league"]][0])}</span></span>'
                        f'<span class="h{me_h}">{e(g[first]["name"])}</span>'
                        f'<span class="s">{("@" if at else "–") if h is None else score(h, a, " @ " if at else "-")}</span>'
                        f'<span class="a {me_a}">{e(g[second]["name"])}</span><span class="v">{vtxt}</span></a>')
        rows.append("</div></section>")
    crumbs = crumbs_nav([("Ralenti", "/" if L == "fr" else f"/{L}/"), (explore(), f"{P()}/match/"), (name, None)])
    body = (f"<style>{LEAGUE_CSS}{TEAM_CSS}</style>\n{crumbs}\n<div class=\"tm{' one' if len(set(g['league'] for g in games)) == 1 else ''}\"><h1>{head}</h1>"
            f'{sub}<p class="syn">{syn}</p></div>\n{chips}{boxes}' + ('<div class="nbat">' if franchise else "") + "\n".join(rows)
            + ("</div>" if franchise else "") + f"\n<script>{TEAM_JS}</script>")
    paths = {bar_code(l): team_url(slug, l) for l in LANGS}
    ld = [{"@context": "https://schema.org", "@type": "SportsTeam", "name": name.strip("⁨⁩"),
           "sport": "Basketball" if franchise else "Soccer", "url": url}]
    comps_in = join([("en " if L == "fr" else "") + names[lg][0] for lg in leagues])  # « en Ligue 1 et en Ligue Europa » (UX)
    title, desc = tt("title", name), tt("desc", name, comps=comps_in)
    if franchise and L == "fr":  # « Résumés des Lakers », « du Thunder »
        bare = name.strip("⁨⁩")
        title, desc = (x.replace(f"de {bare}", NBA.fr_de(bare)) for x in (title, desc))
    if franchise:  # the NBA's own data line in the footer, not football's
        CREDIT[:] = ["nba"]
        try:
            return page(title, desc, url, body, ld, image=image, paths=paths)
        finally:
            CREDIT.clear()
    return page(title, desc, url, body, ld, image=image, paths=paths)


def team_image(out: Path, slug: str, name: str, leagues: list[str], n: int) -> tuple | None:
    """The team's own link preview (1200 x 630), one for every language: its name, its competitions, its
    games. None without Pillow (the site's picture then)."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None
    path = f"/{TT['fr']['dir']}/{slug}/apercu.jpg"
    f = out / path.lstrip("/")
    fonts = out / "assets"
    big = ImageFont.truetype(str(fonts / "big_shoulders_extrabold.ttf"), 150)
    mid = ImageFont.truetype(str(fonts / "barlow_semibold.ttf"), 44)
    small = ImageFont.truetype(str(fonts / "barlow_semibold.ttf"), 36)
    im = Image.new("RGB", (1200, 630), "#0A1610")
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, 1200, 14), fill="#B6F000")
    # The logo and RALENTI on one baseline (ux/logo): the logo as tall as the capitals, 0.22 × the size between.
    word = ImageFont.truetype(str(fonts / "big_shoulders_extrabold.ttf"), 50)
    cap = round(50 * .80)
    mark = Image.open(Path(__file__).with_name("logo_mark.png"))
    mark = mark.resize((round(mark.width * cap / mark.height), cap), Image.LANCZOS)
    base = 70 + cap
    im.paste(mark, (80, base - cap), mark)
    dr.text((80 + mark.width + round(.22 * 50), base), "RALENTI", font=word, fill="#FFFFFF", anchor="ls")
    title = name.strip("⁨⁩").upper()
    size = 150
    while dr.textlength(title, font=big) > 1040 and size > 70:
        size -= 6
        big = ImageFont.truetype(str(fonts / "big_shoulders_extrabold.ttf"), size)
    dr.text((80, 300), title, font=big, fill="#FFFFFF", anchor="ls")
    x, y = 80, 370
    for lg in leagues:
        label = APP_NAMES.get(lg, lg)
        w = dr.textlength(label, font=mid)
        dr.rounded_rectangle((x, y, x + w + 72, y + 70), radius=35, outline="#2E4236", width=3)
        if lg in CUPS:  # a ring for a European cup, as on the page
            dr.ellipse((x + 23, y + 25, x + 43, y + 45), outline=DOTS.get(lg, "#888"), width=5)
        elif lg in CUP.CUPS:  # a square for a national cup
            dr.rounded_rectangle((x + 23, y + 25, x + 43, y + 45), radius=3, fill=DOTS.get(lg, "#888"))
        else:
            dr.ellipse((x + 23, y + 25, x + 43, y + 45), fill=DOTS.get(lg, "#888"))
        dr.text((x + 54, y + 35), label, font=mid, fill="#DFE7E2", anchor="lm")
        x += w + 92
    dr.polygon([(80, 520), (80, 556), (110, 538)], fill="#B6F000")  # a play mark, then the games with highlights
    dr.text((124, 538), str(n), font=small, fill="#FFFFFF", anchor="lm")
    dr.text((124 + dr.textlength(str(n), font=small) + 36, 538), "ralenti.app", font=small, fill="#A7B3AC", anchor="lm")
    f.parent.mkdir(parents=True, exist_ok=True)
    im.save(f, "JPEG", quality=82, optimize=True)
    return (SITE + path, 1200, 630)


APP_NAMES = {lg["key"]: lg["name"] for lg in APP_LEAGUES}  # the competitions' own names (the image speaks every language)


def team_pages(out: Path, urls: list) -> int:
    """Every club's page in this language (L), from TEAM_POOL; the images with the French pages."""
    now = datetime.now(timezone.utc)
    clubs: dict[str, dict] = {}
    for g in TEAM_POOL:
        for side in ("home", "away"):
            t = g[side]
            if not t.get("key") or t["key"].startswith("club:"):  # a club outside our leagues: no page of its own (UX)
                continue
            c = clubs.setdefault(team_id(g["league"], t["key"]), {"names": {}, "games": [], "up": []})
            c["names"].setdefault(g["league"], (t["name"], t["slug"]))
            gs = {**g, "_side": side}
            if g.get("page"):
                c["games"].append(gs)
            elif g.get("status") not in ("FINISHED", "POSTPONED", "CANCELLED") and when(g["date"]) > now - timedelta(hours=2):
                c["up"].append(gs)
    # Its name: the one of its own league (« Celta », not UEFA's « Celta Vigo »), else of its first cup.
    slugs: dict[str, str] = {}
    written = 0
    for cid, c in sorted(clubs.items()):
        if not c["games"] and not c["up"]:
            continue
        home_lg = cid.split(":")[0]
        name, slug = c["names"].get(home_lg) or next(iter(c["names"].values()))
        slug = CLUB_SLUG.get(cid) or (f"{slug}-{home_lg}" if slug in slugs else slug)
        slugs[slug] = cid
        c["slug"], c["name"] = slug, name
    TEAM_INDEX.clear()
    TEAM_RANK.clear()
    lags = league_lags()
    for cid, c in clubs.items():
        if "slug" not in c:
            continue
        games = sorted({g["slug"] + g["league"]: g for g in c["games"]}.values(), key=lambda g: g["date"], reverse=True)
        up = sorted({g["slug"] + g["league"]: g for g in c["up"]}.values(), key=lambda g: g["date"])
        leagues = sorted({g["league"] for g in games + up}, key=lambda lg: ORDER.index(lg) if lg in ORDER else 99)
        image = None
        if L == "fr":
            image = team_image(out, c["slug"], c["name"], leagues, len(games))
            TEAM_IMAGES[c["slug"]] = image
        else:
            image = TEAM_IMAGES.get(c["slug"])
        f = out / team_url(c["slug"]).strip("/") / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(team_page(c["slug"], c["name"], games, up, image, lags), encoding="utf-8")
        urls.append((f"{SITE}{team_url(c['slug'])}", None))
        TEAM_INDEX[cid] = c["slug"]
        views = sum(v.get("views") or 0 for g in games for v in g["videos"])
        TEAM_RANK.setdefault(cid.split(":")[0], []).append((views, c["name"], c["slug"]))
        written += 1
    return written


TEAM_IMAGES: dict[str, tuple | None] = {}
from highlights.teams import TEAMS as _APP_TEAMS  # noqa: E402
SHARED_WITH_EPL = {k for k, v in _APP_TEAMS["championship"].items() if _APP_TEAMS["epl"].get(k, ("",))[0] == v[0]}
CLUB_SLUG: dict[str, str] = {}  # club key (« ligue1:OM ») -> its page's slug, from every league's games (club_slugs)


def club_slugs(data: Path) -> None:
    """Every club's slug before any page is written, so that match and league pages link to its page: its name in
    its own league (« Celta », not UEFA's « Celta Vigo »), else in its first cup; a second club of the same name
    takes its league's key."""
    names: dict[str, dict[str, str]] = {}
    for folder in sorted(p for p in data.iterdir() if p.is_dir()):
        league = folder.name
        for f in ("index.json", "current.json", "upcoming.json", "schedule.json"):
            if (folder / f).exists():
                for g in load(folder / f):
                    for side in ("home", "away"):
                        t = g.get(side) or {}
                        if t.get("key") and t.get("slug") and not t["key"].startswith("club:"):
                            names.setdefault(team_id(league, t["key"]), {}).setdefault(league, t["slug"])
    CLUB_SLUG.clear()
    taken: set[str] = set()
    for cid, by in sorted(names.items()):
        lg = cid.split(":")[0]
        slug = by.get(lg) or next(iter(by.values()))
        if slug in taken:
            slug = f"{slug}-{lg}"
        taken.add(slug)
        CLUB_SLUG[cid] = slug


def team_link(league: str, t: dict) -> str:
    """A team's name, linking to its page when it has one (the user via UX: the names lead to the team)."""
    slug = CLUB_SLUG.get(team_id(league, t["key"])) if t.get("key") else None
    return f'<a class="tl" href="{team_url(slug)}">{e(t["name"])}</a>' if slug else e(t["name"])
TABLES: dict[str, dict] = {}  # league -> its standings (standings.json, the robot's reading of Wikipedia's tables)
STANDINGS_PAGES = False  # the block « Classement » on the league pages: off until the user has seen a test page
EUROPE_PHASE = {"ucl", "uel", "uecl"}  # their league phase comes later, with its tabs (ux/maquettes/classement, 4)


def played_round(games: list[dict], now: float, clubs: int = 0) -> int | None:
    """The last round our calendars call played: at least half of a whole round's games (clubs / 2 of them) have
    kicked off three hours ago. Two games brought forward do not make their round the one played (LaLiga's 23rd
    round, two games on 2 Dec 2026)."""
    by_md: dict[int, list[bool]] = {}
    for g in games:
        md = (g.get("round") or {}).get("md") or g.get("matchday")
        stage = (g.get("round") or {}).get("stage")
        if not md or (stage and stage not in ("LEAGUE_STAGE", "REGULAR_SEASON")):
            continue
        at = g.get("kickoff") or g.get("date")
        try:
            ts = at if isinstance(at, (int, float)) else datetime.fromisoformat(str(at).replace("Z", "+00:00")).timestamp()
        except ValueError:
            continue
        by_md.setdefault(int(md), []).append(ts + 3 * 3600 < now)
    done = [md for md, flags in by_md.items() if sum(flags) * 2 >= max(len(flags), clubs // 2)]
    return max(done) if done else None


def standings_block(league: str, games: list[dict], now: float | None = None) -> str:
    """The block « Classement » under the round shown (the user, 22 Dec 2026: « b : le bloc en dessous de la journée
    affichée. possibilité de le réduire via un clic sur chevron dans la barre "classement", oui affichage G N P
    sur ordinateur »). Nothing when there is no table, or when it is two rounds or more behind our calendars;
    one round behind, the block says so."""
    table = TABLES.get(league)
    if not (STANDINGS_PAGES and table and table.get("rows")) or league in EUROPE_PHASE:
        return ""
    (title, after, club, counts, diff, pts, lead, source, dated, wiki, aria, zone_names, _, missing) = STANDINGS_TEXTS[L]
    rows = table["rows"]
    counts_played = [r["pld"] for r in rows]
    n = max(set(counts_played), key=counts_played.count)  # the round most clubs have played
    ours = played_round(games, now or time.time(), len(rows))
    behind = (ours - n) if ours else 0
    if behind >= 2:
        return ""
    names = {}
    for g in games:
        for side in ("home", "away"):
            t = g.get(side) or {}
            if t.get("key") and t.get("name"):
                names.setdefault(t["key"], t)
    zones = {"ucl": ("z1", 0), "uclq": ("z2", 1), "uel": ("z3", 2), "uecl": ("z4", 3), "relplayoff": ("z6", 4), "out": ("z5", 5)}

    def name_of(r: dict) -> str:
        t = names.get(r.get("key"))
        return team_link(league, t) if t else e(r["name"])

    def tr(r: dict, wide: bool) -> str:
        z = zones.get(r.get("zone") or "", ("", 0))[0]
        late = ' class="d late"' if r["pld"] < n else ' class="d"'
        gd = r["gf"] - r["ga"] if r.get("gf") is not None and r.get("ga") is not None else None
        gd_text = "" if gd is None else ("+" if gd > 0 else "−" if gd < 0 else "") + str(abs(gd))
        return (f'<tr><td class="n"><i class="{z}"></i>{r["pos"]}</td><td class="c">{name_of(r)}</td><td{late}>{r["pld"]}</td>'
                + ("".join(f'<td class="wide d">{"" if r.get(k) is None else r[k]}</td>' for k in ("w", "d", "l")) if wide else "")
                + f'<td class="d"><span class="dl" dir="ltr">{gd_text}</span></td><td class="p">{r["pts"]}</td></tr>')

    def tbl(part: list[dict], wide: bool) -> str:
        head = (f'<tr><th class="c" colspan="2">{e(club)}</th><th>{e(counts[0])}</th>'
                + ("".join(f'<th class="wide">{e(x)}</th>' for x in counts[1:]) if wide else "")
                + f'<th>{e(diff)}</th><th>{e(pts)}</th></tr>')
        return "<table>" + head + "".join(tr(r, wide) for r in part) + "</table>"

    half = (len(rows) + 1) // 2
    body = (f'<div class="one">{tbl(rows, False)}</div><div class="cols"><div>{tbl(rows[:half], True)}</div>'
            f'<div>{tbl(rows[half:], True)}</div></div>')
    present = sorted({zones[r["zone"]] for r in rows if r.get("zone") in zones}, key=lambda z: z[1])
    legend = ('<div class="lg">' + "".join(f'<span><i class="{z}"></i>{e(zone_names[k])}</span>' for z, k in present) + "</div>") if present else ""
    link = (f'<a href="https://en.wikipedia.org/wiki/{urllib.parse.quote(table["page"].replace(" ", "_"))}" rel="noopener">{e(wiki)}</a>')
    src = e(source).replace("{w}", link)
    if table.get("updated"):
        y, mo, d = (int(x) for x in table["updated"].split("-"))
        src += e(dated.format(d=d, m=short_month(datetime(y, mo, d)), n=mo))
    sub = "après la 1re journée" if (L == "fr" and n == 1) else after.format(n=n)
    if behind == 1:
        src = e(missing.format(n=ours)) + " · " + src
    first = rows[0]
    leader = names.get(first.get("key"), {}).get("name") or first["name"]
    return (f'<details class="rd cl" id="classement" open><summary class="rh" aria-label="{e(aria)}"><span class="tx"><h2>{e(title)}</h2>'
            f'<span class="sub">{e(sub)}</span><span class="lead">{e(lead.format(club=leader, pts=first["pts"]))}</span></span>'
            # « › » in Arabic too: the browser mirrors the character itself right to left (it shows « ‹ »)
            f'<em aria-hidden="true">›</em></summary><p class="src">{src}</p>{body}{legend}</details>'
            + STANDINGS_JS)


# The reader's choice (closed or open) is kept for every competition, under one key.
STANDINGS_JS = """<script>(function(){var d=document.getElementById("classement");if(!d)return;
try{if(localStorage.getItem("ralenti.classement")==="0")d.open=false;}catch(e){}
d.addEventListener("toggle",function(){try{localStorage.setItem("ralenti.classement",d.open?"1":"0");}catch(e){}});})();</script>"""

STANDINGS_CSS = """
.cl{margin-top:28px}.cl .src{font-size:13px;color:var(--muted);margin:2px 0 10px}.cl .src a{color:inherit}
.cl table{display:table}.cl tr{display:table-row;padding:0;border-bottom:0}.cl td,.cl th{display:table-cell}.cl td:first-child{grid-column:auto}
.cl .one{display:none}.cl .cols{display:grid;grid-template-columns:1fr 1fr;gap:0 24px}
.cl table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
.cl th{font-size:12px;font-weight:600;color:var(--muted);text-align:end;padding:6px 6px;border-bottom:1px solid var(--line)}
.cl th.c{text-align:start}
.cl td{padding:7px 6px;border-bottom:1px solid var(--line);text-align:end;font-size:15px}
.cl td.c{text-align:start;font-weight:600;width:100%}.cl th:nth-child(n+2),.cl td.d{width:44px}.cl td.p{width:40px;font-weight:700}
.cl td.c a{color:inherit;text-decoration:none}.cl td.c a:hover{text-decoration:underline}
.cl td.n{width:36px;min-width:36px;box-sizing:border-box;text-align:start;color:var(--muted);position:relative;padding-inline-start:12px}
.cl td.n i{position:absolute;inset-inline-start:0;top:6px;bottom:6px;width:4px;border-radius:2px}
.cl td.d,.cl th:not(.c){min-width:34px}.cl .d{color:var(--muted)}.cl td.late{color:var(--ink);font-weight:700}
.cl .z1{background:#2f9e44}.cl .z2{background:#74b816}.cl .z3{background:#fab005}.cl .z4{background:#e8590c}.cl .z5{background:#c92a2a}.cl .z6{background:#ff8787}
.cl .lg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.5px;color:var(--muted);margin-top:10px}
.cl .lg i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-inline-end:5px;vertical-align:-1px}
@media(max-width:760px){.cl .cols{display:none}.cl .one{display:block}.cl td{padding:6px 5px}}
.cl>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:.6rem;flex-wrap:nowrap;padding:.6rem 0 .5rem}
.cl>summary::-webkit-details-marker{display:none}
.cl>summary h2{margin:0;line-height:1.1;color:var(--ink)}.cl>summary .tx{display:flex;flex-wrap:wrap;align-items:baseline;gap:.2rem .6rem}
.cl>summary .lead{display:none;color:var(--ink);font-weight:600;font-size:.85rem}.cl:not([open])>summary .lead{display:inline}
.cl>summary em{font-style:normal;margin-inline-start:auto;flex:none;width:32px;height:32px;border-radius:50%;border:1px solid var(--chip-line,var(--line));display:grid;place-items:center;color:var(--accent-ink);font-size:1.25rem;line-height:1;transition:transform .15s}
.cl>summary:hover em{background:var(--panel)}
.cl>summary em{direction:ltr;unicode-bidi:isolate}.cl[open]>summary em{transform:rotate(90deg)}html[dir=rtl] details.cl:not([open])>summary em{transform:scaleX(-1)}html[dir=rtl] details.cl[open]>summary em{transform:rotate(90deg)}
.cl .dl{unicode-bidi:isolate;direction:ltr;display:inline-block}
"""

TEAM_INDEX: dict[str, str] = {}  # club key -> its page's slug, for the links to it
TEAM_RANK: dict[str, list[tuple[int, str, str]]] = {}  # league -> its clubs (views of their highlights, name, slug), most watched first


POSTS: list[dict] = []  # the French pass's match pages, for --posts


# ---------- MMA: a league's nights, a bout's page (ux/maquettes/mma, validated by the user 19 Dec 2026) ----------

MMA_CSS = """
.pp{display:inline-block;font-size:.68rem;border:1px solid var(--accent-line);color: var(--accent-ink);border-radius:99px;padding:0 .45rem;margin:0 .35rem;vertical-align:.1em;white-space:nowrap;font-weight:400}
.g.fg{grid-template-columns:1fr}
.g.fg .r{grid-template-columns:7.2rem 1fr auto 1fr 3.2rem}
.g.fg .r .t{font-size:.76rem;line-height:1.25}
.g.fg .r .s{font:600 .78rem/1.2 Barlow,sans-serif;min-width:5.6rem;padding:.3rem .5rem;text-align:center}
.g.fg .r.no{opacity:.55}
.g.fg .r.main{background:var(--panel);box-shadow:inset 0 0 0 1px var(--card-line);border-radius:10px}
.g.fg .r.main .h,.g.fg .r.main .a2{font-size:1.05rem}
.ch3{font:600 .78rem Barlow,sans-serif;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;margin:1.1rem 0 .2rem}
.evv{display:flex;gap:.8rem;align-items:center;background:var(--panel);box-shadow:inset 0 0 0 1px var(--card-line);border-radius:12px;padding:.6rem .8rem;margin:.6rem 0;text-decoration:none;color:var(--ink2);font-size:.9rem}
.evv img{flex:0 0 96px;width:96px;height:54px;object-fit:cover;border-radius:6px;background:var(--line)}
.evv b{color:var(--ink)}.evv small{display:block;color:var(--muted)}
.blk{font-size:.86rem;border:1px solid color-mix(in srgb, var(--ink) 14.12%, transparent);border-radius:10px;padding:.55rem .8rem;margin:.8rem 0;color:var(--ink2)}
.blk b{color:var(--ink)}
.res{font:600 1.05rem Barlow,sans-serif;color:var(--ink);margin:.35rem 0 .3rem}
details.rest{font-size:.84rem;color:var(--muted);margin:.5rem 0}
details.rest summary{cursor:pointer;list-style:none}details.rest summary::-webkit-details-marker{display:none}
details.rest summary u{color: var(--accent-ink);text-decoration:none}
details.rest[open] summary{margin-bottom:.3rem}
.fg .r[hidden]{display:none}
@media(max-width:640px){.g.fg .r{grid-template-columns:1fr auto 1fr 2.4rem}.g.fg .r .t{grid-column:1/-1;display:block;padding:.25rem 0 0}.g.fg .r .s{min-width:4.6rem}}
"""
# The fighter filter: the bouts whose names hold what is typed; a folded night with one opens, the rest of a card too.
MMA_JS = """(function () {
  var box = document.querySelector(".tf input"); if (!box) return;
  function norm(s) { return s.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase(); }
  function run() {
    var q = norm(box.value.trim());
    document.querySelectorAll(".fg .r").forEach(function (r) { r.hidden = !!q && norm(r.getAttribute("data-n") || "").indexOf(q) < 0; });
    document.querySelectorAll("details.old, details.rest").forEach(function (d) {
      if (q) { if (d.querySelector(".fg .r:not([hidden])")) d.open = true; }
    });
    document.querySelectorAll(".rd, details.old").forEach(function (n) {
      n.style.display = q && !n.querySelector(".fg .r:not([hidden])") ? "none" : "";
    });
  }
  box.addEventListener("input", run);
  var q = new URLSearchParams(location.search).get("q");  // from the hub's finder: a fighter's name
  if (q) { box.value = q; run(); }
})();"""


# « di l’UFC », « de o UFC »: Italian and Portuguese join the preposition and the league's article.
_JOINED = {"it": (("di l’", "dell’"), ("di il ", "del "), ("di la ", "della ")),
           "pt": (("de o ", "do "), ("de a ", "da ")), "pt-br": (("de o ", "do "), ("de a ", "da "))}


def mw(key: str, **kw) -> str:
    v = MMA.TEXTS[L][key]
    if not kw:
        return v
    v = v.format(**kw)
    for a, b in _JOINED.get(L, ()):
        v = v.replace(a, b)
    return v


def mplural(key: str, n: int) -> str:
    forms = MMA.TEXTS[L][key]
    if len(forms) == 4:  # Arabic: 1, 2, 3 to 10, 11 and more
        return forms[0 if n == 1 else 1 if n == 2 else 2 if 3 <= n % 100 <= 10 else 3].format(n=n)
    return forms[0 if n == 1 else 1].format(n=n)


def MMA_SURNAME(name: str) -> str:
    """« Lopes » of « Diego Lopes », « Cortes-Acosta », « Machado Garry » kept short: the last word."""
    last = name.strip("\u2068\u2069").split()[-1:] or [name]
    return f"\u2068{last[0]}\u2069" if rtl() else last[0]


def mma_short(name: str) -> str:
    """« UFC Fight Night: Adesanya vs. Kopylov » -> « UFC Fight Night » where the names are said beside it."""
    bare = name.strip("\u2068\u2069").split(":")[0].strip()
    return f"\u2068{bare}\u2069" if rtl() else bare


def mma_label(league: str, name: str) -> str:
    """On its league's own page « UFC Fight Night » is « Fight Night » (« UFC » is the page's title); a numbered
    night keeps its name, « UFC 335 », « PFL MENA 12 » (as the app does)."""
    head = mma_short(name).strip("\u2068\u2069")
    rest = head.removeprefix(league_names(league)[0].strip("\u2068\u2069") + " ")
    out = rest if rest != head and " " in rest and not any(c.isdigit() for c in rest) else head
    return f"\u2068{out}\u2069" if rtl() else out


def wd_day_mon(d: datetime) -> str:
    """« sam. 12 déc. », « Sat 12 Dec »."""
    return (f"{day_short(d)} {day_mon(d)}" if L == "fr" else
            T("wd_day_mon", wd=day_short(d), d=d.day, mon=short_month(d)))


def mma_weight(b: dict) -> str:
    w = MMA.TEXTS[L]["weights"].get(b.get("weight") or "", "")
    return f'{w} {mw("women")}'.strip() if b.get("women") else w


def mma_result(b: dict, long: bool = False) -> str:
    """« KO · R2 » on a card's line; under a bout's title « Vainqueur : Diego Lopes · KO · round 1 (0:58) »."""
    r = b.get("result")
    if not r:
        return ""
    how = MMA.TEXTS[L]["how"].get(r.get("how"), "")
    finish = r.get("how") in ("KO", "SUB", "DQ")
    if not long:
        return " · ".join(x for x in (how, f"R{r['round']}" if finish and r.get("round") else "") if x)
    parts = [mw("winner", name=b[r["won"]])] if r.get("won") else []
    parts.append(how)
    if finish and r.get("round"):
        parts.append(mw("round", n=r["round"]) + (f" ({r['time']})" if r.get("time") else ""))
    return " · ".join(x for x in parts if x)


def mma_place(n: dict, venue: bool = True) -> str:
    """« T-Mobile Arena, Paradise » or the city alone: the first part of « Paradise, Nevada, United States »."""
    city = (n.get("city") or "").split(",")[0].strip()
    if city in ("Paradise", "Enterprise") and "Nevada" in (n.get("city") or ""):
        city = "Las Vegas"  # the Strip's arenas stand in these unincorporated towns; nobody looks for them there
    city = {"New York City": "New York"}.get(city, city)
    if L == "fr":
        city = MMA.CITIES_FR.get(city, city)
    return ", ".join(x for x in ((n.get("venue") if venue else None), city) if x)


def mma_sub(m: dict) -> str:
    """« UFC 335 · combat principal · poids légers, pour le titre · samedi 12 décembre 2026 »."""
    n, b = m["mma"]["night"], m["mma"]["bout"]
    w = mma_weight(b)
    if w and b.get("title"):
        w += TEXTS[L].get("comma", ", ") if L != "fr" else ", "
        w += mw("for_title")
    return " · ".join(x for x in (mma_short(n["name"]), mw("main_event") if b["order"] == 1 else "", w,
                                  long_date(when(n["date"]))) if x)


def mma_facts(m: dict) -> str:
    n, b = m["mma"]["night"], m["mma"]["bout"]
    rows = []
    w = mma_weight(b)
    if w:
        rows.append((mw("category"), w + (f" · {mw('for_title')}" if b.get("title") else "")))
    r = b.get("result") or {}
    res = " · ".join(x for x in (MMA.TEXTS[L]["how"].get(r.get("how"), ""),
                                 (mw("round", n=r["round"]) + (f" ({r['time']})" if r.get("time") else "")) if r.get("round") else "") if x)
    if res:
        rows.append((mw("result"), res))
    if mma_place(n):
        rows.append((mw("venue"), mma_place(n)))
    if not rows:
        return ""
    return (f'<section class="facts"><h2>{e(mw("the_bout"))}</h2><dl>'
            + "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in rows) + "</dl></section>")


def mma_row(league: str, n: dict, b: dict, me: dict | None = None) -> str:
    """A bout's line: weight class (« pour le titre »), the two names in the bill's order, the result between
    them, the winner in bold, the versions; a link when it has a page."""
    won = (b.get("result") or {}).get("won")
    t = e(mma_weight(b)) + (f'<br><span class="pp">{e(mw("for_title"))}</span>' if b.get("title") else "")
    inner = (f'<span class="t">{t}</span><span class="h{" w" if won == "a" else ""}">{e(b["a"])}</span>'
             f'<span class="s">{e(mma_result(b)) or "vs"}</span><span class="{"w" if won == "b" else ""}">{e(b["b"])}</span>')
    cls = "r main" if b["order"] == 1 else "r"
    names = e(f'{b["a"]} {b["b"]}')
    if b is me:
        return f'<div class="{cls} me" data-n="{names}" aria-current="page">{inner}<span class="v"></span></div>'
    if b.get("page"):
        v = f'{len(b["videos"])} v.' if L == "fr" else T("versions_short", n=len(b["videos"]))
        return f'<a class="{cls}" data-n="{names}" href="{P()}/match/{league}/{b["page"]}/">{inner}<span class="v">{v}</span></a>'
    return f'<div class="{cls} no" data-n="{names}">{inner}<span class="v"></span></div>'


def mma_night_parts(league: str, n: dict, me: dict | None = None) -> str:
    """A night's body: the videos of the whole night (« La soirée »), the bouts with highlights under their part
    of the card, and the rest of the card folded."""
    fr = L == "fr"
    out = []
    for v in sorted(n["videos"], key=lambda v: (not plays_here(v) if fr else not everywhere(v), -(v.get("dur") or 0)))[:3]:
        tag = f' <span class=tag>{"officiel" if fr else T("official")}</span>' if v.get("official") else ""
        out.append(f'<a class="evv" href="https://www.youtube.com/watch?v={e(v["id"])}">'
                   f'<img src="https://i.ytimg.com/vi/{e(v["id"])}/mqdefault.jpg" alt="" width="96" height="54" loading="lazy">'
                   f'<span><b>{e(mw("night"))}{" : " if fr else colon()}{e(fmt_name(v, league))}</b>'
                   f'<small>{e(v["channel"])}{tag} · {LANG.get(v["lang"], e(v["lang"]))} · {minutes(v["dur"])} · {e(where(v))}</small></span></a>')
    shown = [b for b in n["bouts"] if b.get("page") or b is me]
    rest = [b for b in n["bouts"] if not (b.get("page") or b is me)]
    for part, key in (("main", "main_card"), ("prelim", "prelims"), ("early", "early")):
        rows = [mma_row(league, n, b, me) for b in shown if (b.get("card") or "main") == part]
        if rows:
            out.append(f'<p class="ch3">{e(mw(key))}</p><div class="g fg">{"".join(rows)}</div>')
    if rest and shown:
        out.append(f'<details class="rest"><summary>{e(mplural("rest", len(rest)))}{" : " if fr else colon()}'
                   f'<u>{e(mw("see_card"))} ▾</u></summary><div class="g fg">'
                   + "".join(mma_row(league, n, b) for b in rest) + "</div></details>")
    elif rest:  # a night to come, or one with its whole-night video only: the card as announced
        out.append(f'<div class="g fg">{"".join(mma_row(league, n, b) for b in rest)}</div>')
    return "".join(out)


def mma_stats(n: dict, place: bool = True) -> str:
    k = sum(1 for b in n["bouts"] if b.get("page"))
    nv = len(n["videos"]) + sum(len(b["videos"]) for b in n["bouts"] if b.get("page"))
    parts = [wd_day_mon(when(n["date"]))]
    if place and mma_place(n):
        parts.append(mma_place(n))
    if n["bouts"]:
        # « 13 combats, 9 combats avec résumé »; the second half only when part of the card has none
        parts.append(mplural("n_bouts", len(n["bouts"]))
                     + (f'{TEXTS[L].get("comma", ", ") if L != "fr" else ", "}{mw("with_hl_short", n=k)}' if 0 < k < len(n["bouts"]) else ""))
    if nv:
        parts.append(f"{nv} version{'s' if nv > 1 else ''}" if L == "fr" else plural("n_versions", nv))
    return " · ".join(parts)


def mma_night_box(league: str, n: dict, me: dict) -> str:
    """Under a bout's page: its night, this bout lit, and the way back to the league."""
    lname, the = league_names(league)
    all_of = "Tous les résumés " + de(the) if L == "fr" else T("all_of", the=the)
    return (f'<section class="rd"><div class="rh"><h2>{e(mw("night"))} · {e(mma_short(n["name"]))}</h2>'
            f'<span>{e(mma_stats(n, place=False))}</span></div>{mma_night_parts(league, n, me)}'
            f'<p class="more"><a href="{P()}/match/{league}/">{e(all_of)} →</a></p></section>')


def mma_has(n: dict) -> bool:
    return bool(n["videos"] or any(b.get("page") for b in n["bouts"]))


def mma_league_page(league: str, nights: list[dict]) -> str:
    """A league's nights, newest first: the last one open, the earlier ones folded; the nights to come in the strip."""
    fr = L == "fr"
    lname, the = league_names(league)
    url = f"{SITE}{P()}/match/{league}/"
    now = datetime.now(timezone.utc)
    past = [n for n in nights if mma_has(n)]
    coming = sorted((n for n in nights if not mma_has(n) and when(n["date"]) > now - timedelta(hours=12)), key=lambda n: n["date"])
    bouts = [b for n in past for b in n["bouts"] if b.get("page")]
    vids = [v for b in bouts for v in b["videos"]] + [v for n in past for v in n["videos"]]
    here = sum(1 for v in vids if plays_here(v))
    year = when(past[0]["date"]).year if past else now.year
    if fr:
        syn = (f'<p class="syn">{year} · <b>{mplural("n_bouts", len(bouts))}</b> · <b>{len(vids)} versions</b>'
               + (f", dont {here} visibles en France" if here < len(vids) else ", toutes visibles en France") + "</p>")
    else:
        syn = (f'<p class="syn">{year + TEXTS[L].get("era", 0)} · <b>{mplural("n_bouts", len(bouts))}</b> · '
               f'<b>{plural("n_versions", len(vids))}</b></p>')
    find = f'<div class="find tf"><input type="search" placeholder="{e(mw("filter_ph"))}" aria-label="{e(mw("filter_ph").lstrip("⌕ "))}"></div>'
    blk = ""
    if fr and vids and here * 3 < len(vids):  # mostly blocked from France: said once, on top (UX's mock-up)
        fr_channels = sorted({v["channel"] for v in vids if plays_here(v) and v["lang"] == "fr"})
        blk = (f'<p class="blk"><b>Depuis la France, la plupart des résumés {e(de(the))} sont bloqués.</b> '
               f'{here} version{"s" if here > 1 else ""} sur {len(vids)} y passe{"nt" if here > 1 else ""}.'
               + (f' En français, {e(join(fr_channels))} publie{"nt" if len(fr_channels) > 1 else ""} les '
                  f'siens.' if fr_channels else "") + "</p>")

    def card(n: dict, cls: str) -> str:
        k = sum(1 for b in n["bouts"] if b.get("page"))
        d = when(n["date"])
        place = mma_place(n, venue=False)
        last = (mplural("n_bouts", k) if k else mw("night")) if mma_has(n) else ("à venir" if fr else T("to_come"))
        return (f'<a class="fc{cls}" href="#{n["slug"]}"><b>{e(mma_label(league, n["name"]))}</b>'
                f'<span>{e(day_mon(d))}{" · " + e(place) if place else ""}</span><span>{e(last)}</span></a>')
    cards = "".join(card(n, " on" if i == len(past) - 1 else "") for i, n in enumerate(reversed(past)))
    cards += "".join(card(n, " up") for n in coming[:2])
    frise = (f'<div class="fr"><button type="button" class="bk" aria-label="{e(mw("earlier"))}" hidden>‹</button>'
             f'<nav class="cards" aria-label="{e(mw("nights"))}">{cards}</nav></div>') if cards else ""
    parts = []
    for n in coming[:2]:
        main = next((b for b in n["bouts"] if b["order"] == 1), None)
        parts.append(f'<details class="old" id="{n["slug"]}"><summary><b>{e(mma_label(league, n["name"]))}</b>'
                     f'<span>{e(mma_stats(n))} · {"à venir" if fr else T("to_come")}</span>'
                     + (f'<span class="x">{e(mw("main_event"))}{" : " if fr else colon()}{e(MMA_SURNAME(main["a"]))} vs {e(MMA_SURNAME(main["b"]))}</span>' if main else "")
                     + f'<em aria-hidden="true">{"‹" if rtl() else "›"}</em></summary>{mma_night_parts(league, n)}</details>')
    if parts:
        parts = ['<div class="olds">'] + parts + ["</div>"]
    for k, n in enumerate(past):
        main = next((b for b in n["bouts"] if b["order"] == 1), None)
        if k == 0:
            parts.append(f'<section class="rd" id="{n["slug"]}"><div class="rh"><h2>{e(mma_short(n["name"]))}</h2>'
                         f'<span>{e(mma_stats(n))}</span></div>{mma_night_parts(league, n)}</section><div class="olds">')
        else:
            parts.append(f'<details class="old" id="{n["slug"]}"><summary><b>{e(mma_label(league, n["name"]))}</b>'
                         f'<span>{e(mma_stats(n))}</span>'
                         + (f'<span class="x">{e(mw("main_event"))}{" : " if fr else colon()}{e(MMA_SURNAME(main["a"]))} vs {e(MMA_SURNAME(main["b"]))}</span>' if main else "")
                         + f'<em aria-hidden="true">{"‹" if rtl() else "›"}</em></summary>{mma_night_parts(league, n)}</details>')
    if past:
        parts.append("</div>")
    matches = explore()
    h1 = f"Résumés {e(de(the))}" if fr else e(T("league_h1", name=lname, the=the))
    cta, disc = (("Tous ces résumés sur ta télé, dans l’ordre de tes ligues.", "Découvrir Ralenti") if fr else
                 (T("cta_list"), T("discover")))
    body = f"""<style>{LEAGUE_CSS}{MMA_CSS}</style>
{crumbs_nav([("Ralenti", home()), (matches, f"{P()}/match/"), (lname, None)])}
<h1 class="lt">{h1}</h1>
<div class="hd">{syn}{find}</div>
{blk}
{frise}
{"".join(parts)}
<div class="cta"><span>{cta}</span><a class="btn" href="{home()}">{disc}</a></div>
<script>{OPEN_JS}{FRISE_JS}{MMA_JS}</script>"""
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Ralenti", "item": SITE + home()},
        {"@type": "ListItem", "position": 2, "name": matches, "item": f"{SITE}{P()}/match/"},
        {"@type": "ListItem", "position": 3, "name": lname, "item": url}]}]
    # A bout, not a game: MMA's own title in every language (UX's round of 19 Dec 2026).
    title = mw("league_title", name=lname, the=de(the) if fr else the)
    desc = league_desc(league)
    if not past:
        return page(*latest_meta(lname, the, [], title, desc), url, body, ld)
    bare = [f(past[0]["name"]).strip("\u2068\u2069") for f in (mma_short, lambda n: mma_label(league, n))]
    # The link's picture: the last night's long summary, else its main event, else its first bout with a clean one.
    picture = page_picture([{"videos": vs, "date": n["date"]} for n in past for vs in (
        n["videos"], *(b["videos"] for b in sorted((b for b in n["bouts"] if b.get("page")), key=lambda b: b["order"])))],
        league)
    return page(*event_meta(lname.strip("\u2068\u2069"), the, *bare, when(past[0]["date"]), title, desc), url, body, ld,
                image=picture)


def mma_build(league: str, folder: Path, root: Path, urls: list) -> tuple[int, dict | None]:
    """A league's page and its bouts' pages (a bout with a video that still stands); what the hub shows of it."""
    data = load(folder / "mma.json")
    nights = data["nights"]
    games = []
    for n in nights:
        if rtl():  # the fighters' Latin names keep their order inside an Arabic line (see isolate)
            for b in n["bouts"]:
                b["a"], b["b"] = f"\u2068{b['a']}\u2069", f"\u2068{b['b']}\u2069"
        n["videos"] = [v for v in n["videos"] if v.get("dur")]
        day = n["date"][:10]
        for b in n["bouts"]:
            b["videos"] = [v for v in b["videos"] if v.get("dur")]
            if b["videos"]:
                b["page"] = f'{day}-{b["slug"]}'
                games.append({"slug": b["page"], "league": league, "date": n["date"], "status": "FINISHED",
                              "home": {"name": b["a"], "key": None, "slug": slug_of(b["a"])},
                              "away": {"name": b["b"], "key": None, "slug": slug_of(b["b"])},
                              "videos": b["videos"], "checked": data.get("checked"), "mma": {"night": n, "bout": b}})
    if not any(mma_has(n) for n in nights):
        return 0, None
    # the nights' own videos and every video without a score: the league page's link picture comes from them
    probe_thumbnails(list(dict.fromkeys(
        [v["id"] for m in games for v in share_candidates(m["videos"], league)]
        + [v["id"] for vs in ([n["videos"] for n in nights] + [m["videos"] for m in games]) for v in vs
           if scoreless(v, league)])))
    (root / league).mkdir(parents=True, exist_ok=True)
    (root / league / "index.html").write_text(mma_league_page(league, nights), encoding="utf-8")
    urls.append((f"{SITE}{P()}/match/{league}/", max((changed(m) or 0 for m in games), default=0) or None))
    for m in games:
        target = root / league / m["slug"] / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(match_page(m, league, [], True), encoding="utf-8")
        urls.append((f"{SITE}{P()}/match/{league}/{m['slug']}/", changed(m)))
    return len(games), {"league": league, "nights": nights, "games": games}


def changed(m: dict) -> int | None:
    """When a game's page last changed for a reader: its latest version's publication, or the game itself while it has
    none. The sitemaps' <lastmod> (Google reads it only where it is true: the hour of the robot's run, written
    there until 29 Dec 2026, gave every page the day's date)."""
    at = [v["published"] for v in m.get("videos", []) if isinstance(v.get("published"), (int, float))]
    if not at and m.get("date"):
        try:
            at = [datetime.fromisoformat(str(m["date"]).replace("Z", "+00:00")).timestamp()]
        except ValueError:
            at = []
    now = datetime.now(timezone.utc).timestamp()
    return int(min(max(at), now)) if at else None


def build(data: Path, out: Path, preview: bool, min_channels: int = 1) -> int:
    """Every language, French first; returns the pages written."""
    if (data / "standings.json").exists():  # the robot's reading of Wikipedia's tables (backend/highlights/standings.py)
        TABLES.update(json.loads((data / "standings.json").read_text(encoding="utf-8")))
    # The thumbnails found by the last build (published with the site), so that only new videos
    # are asked again.
    try:
        import urllib.request
        with urllib.request.urlopen(f"{SITE}/match/thumbs.json", timeout=5) as r:
            _THUMB_CACHE.update({k: tuple(v) for k, v in json.load(r).items()})
    except Exception:
        pass
    written = 0
    club_slugs(data)
    for lang in LANGS:
        set_lang(lang)
        written += build_lang(data, out, preview, min_channels)
    set_lang("fr")
    for path, text in SHARED.items():
        f = out / path.lstrip("/")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    (out / "match").mkdir(parents=True, exist_ok=True)
    (out / "match" / "thumbs.json").write_text(json.dumps(_THUMB_CACHE, separators=(",", ":"), sort_keys=True), encoding="utf-8")  # in one order: the pool fills it in any, and the file was sent again at every run
    return written


def build_lang(data: Path, out: Path, preview: bool, min_channels: int = 1) -> int:
    """The pages of one language (L): /match/ in French, /<lang>/match/ else, and its sitemap."""
    global SITE_IMAGE
    # The site's poster in this language, else the English one: a language whose poster is not drawn yet shared
    # no picture at all (forge, 26 Dec 2026: 175 Indonesian pages).
    SITE_IMAGE = next((i for i in (f"/assets/og-{L}.jpg", "/assets/og-en.jpg") if (out / i.lstrip("/")).exists()), None)
    root = out / P().strip("/") / "match" if L != "fr" else out / "match"
    urls = []
    written = 0
    shown: list[tuple[str, dict]] = []
    MMA_SHOWN.clear()
    for folder in sorted(p for p in data.iterdir() if p.is_dir()):
        league = folder.name
        CREDIT[:] = [league]
        if league in MMA.LEAGUES:
            if (folder / "mma.json").exists():
                k, hub = mma_build(league, folder, root, urls)
                written += k
                if hub:
                    MMA_SHOWN.append(hub)
            continue
        index_file = folder / "index.json"
        index = load(index_file) if index_file.exists() else []
        games, thin = [], []
        for g in index:
            m = nations_named(load(folder / f"{g['slug']}.json"))
            m["videos"] = [v for v in m["videos"] if v.get("dur")]  # not enriched yet: countries unknown
            why = publishable(m, preview, min_channels, min_versions=1)
            if why:
                if L == "fr":
                    print(f"  {league}/{g['slug']}: mis de côté ({why})", file=sys.stderr)
                continue
            (thin if len(m["videos"]) < 2 else games).append((g, m))
        # A game with one version only gets a page when it fills a round that is otherwise whole:
        # a round with a hole in it is never shown.
        if thin and league in CUP.CUPS:  # a cup's page lists every tie of its rounds: no hole to fear
            games += thin
            games.sort(key=lambda gm: gm[1]["date"], reverse=True)
            thin = []
        if thin:
            whole = {id(x) for gs in whole_rounds([m for _, m in games + thin]).values() for x in gs}
            for g, m in thin:
                if id(m) in whole:
                    games.append((g, m))
                elif L == "fr":
                    print(f"  {league}/{g['slug']}: mis de côté (une seule version)", file=sys.stderr)
            games.sort(key=lambda gm: gm[1]["date"], reverse=True)
        listed = [g for g, _ in games]
        # every video without a score too: the league page's link picture picks among them by language (page_picture)
        probe_thumbnails(list(dict.fromkeys(
            [v["id"] for _, m in games for v in share_candidates(m["videos"], league)]
            + [v["id"] for _, m in games for v in m["videos"] if scoreless(v, league)])))
        cur_file = folder / "current.json"
        current = [nations_named(x) for x in load(cur_file)] if cur_file.exists() else []
        sch_file = folder / "schedule.json"
        schedule = [nations_named(x) for x in load(sch_file)] if sch_file.exists() else []
        # The round after the current one: a round played out is held as current a day more, and each club's
        # next game is then in the one after.
        up_file = folder / "upcoming.json"
        upcoming = [nations_named(x) for x in load(up_file)] if up_file.exists() else []
        has_page = bool((listed and whole_rounds([m for _, m in games])) or current)
        ties = load(folder / "cup.json") if league in CUP.CUPS and (folder / "cup.json").exists() else None
        if league in CUP.CUPS:
            has_page = bool(listed and ties)
        # Every game known, for each team's next one: the pages, the round to come, past rounds.
        pages = {m["slug"] for _, m in games}
        pool = {x["slug"]: {**x, "league": league, "page": x["slug"] in pages}
                for x in [m for _, m in games] + current + upcoming + schedule if x.get("home", {}).get("key")}
        cup_rounds = cup_games([m for _, m in games], ties, league) if ties else {}
        for gs in cup_rounds.values():  # a cup: each club's next tie, drawn or not played yet
            for x in gs:
                if x["slug"] and x["slug"] not in pool and x["home"].get("key") and x["away"].get("key"):
                    pool[x["slug"]] = {**x, "league": league, "page": False}
        by_date = sorted(pool.values(), key=lambda x: x["date"])

        def next_of(key: str, after: str) -> dict | None:
            return next((x for x in by_date if x["date"] > after and key in (x["home"]["key"], x["away"]["key"])), None)
        # The league page first: the breadcrumb links a round only if that page shows it (older rounds drop off).
        lpage = ((cup_page(league, [m for _, m in games], ties) if ties else
                  league_page(league, [m for _, m in games], current, schedule)) if has_page else "")
        shown_ids = set(re.findall(r'id="([^"]+)"', lpage))
        # A match page only for a game its league page links to, so that no page is out of reach and the
        # counts (« 679 matchs ») are those of the pages (UX, 11 Dec 2026).
        linked = set(re.findall(rf'href="{re.escape(P())}/match/{league}/([^/"#]+)/"', lpage))
        if L == "fr":
            for g, m in games:
                if m["slug"] not in linked:
                    print(f"  {league}/{m['slug']}: mis de côté (pas dans la page de la ligue)", file=sys.stderr)
        games = [(g, m) for g, m in games if m["slug"] in linked]
        for x in pool.values():  # the « next game » links, only to pages written
            x["page"] = x["page"] and x["slug"] in linked
        if current and games:  # when the round to come's highlights come, as its league page says it
            fr_eta = french([m for _, m in games], current, league)
            if fr_eta:
                LEAGUE_ETA[league] = {"slugs": {x["slug"] for x in current}, "line": fr_eta["line"], "base": fr_eta["base"],
                                      "part": fr_eta["part"]}
        TEAM_POOL.extend({**x, "videos": next((m["videos"] for _, m in games if m["slug"] == x["slug"]), [])}
                         for x in pool.values())
        NBA_POOL[:] = list(pool.values()) if league == "nba" else []
        # A game's page lists its whole round, as the league page does: the games without a page too, so that both
        # count the same games (forge, 29 Dec 2026: « 2 matchs · 6 buts » under a hub that said « 7 matchs »).
        whole = ([m for _, m in games] if league == "nba" or ties else with_schedule([m for _, m in games], schedule))
        for i, (g, m) in enumerate(games):
            here = round_label(m)
            near = [o for o in whole if o is not m and round_label(o) == here]
            if current and round_label(current[0]) == here and not is_night(m):  # under way: the games to come too
                seen = {o["slug"] for o in near} | {m["slug"]}
                near += [dict(c, videos=[]) for c in current if c["slug"] not in seen]
            near.sort(key=lambda o: o["date"])
            for o in near:  # a game put off far from its round says so here as on the league page (forge, 29 Dec 2026)
                if "moved" not in o and not is_night(m) and moved(o, [*near, m]):
                    o["moved"] = True
            target = root / league / m["slug"] / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            nxt = {k: next_of(m[k]["key"], m["date"]) for k in ("home", "away")}
            target.write_text(match_page(m, league, near, has_page, nxt, current, shown_ids), encoding="utf-8")
            urls.append((f"{SITE}{P()}/match/{league}/{m['slug']}/", changed(m)))
            if L == "fr":  # what .github/threads_post.py may announce: the pages written, never the score
                POSTS.append({"league": league, "league_name": league_names(league)[0], "slug": m["slug"],
                              "url": f"{SITE}/match/{league}/{m['slug']}/", "home": m["home"]["name"],
                              "away": m["away"]["name"], "round": here, "stage": (m.get("round") or {}).get("stage"),
                              "kickoff": m["date"], "versions": len(m["videos"]),
                              "here": sum(plays_here(v) for v in m["videos"]),
                              "official": any(v.get("official") for v in m["videos"]),
                              "ids": [v["id"] for v in m["videos"]],  # to find the game in the feed (its note)
                              "views": sum(v.get("views") or 0 for v in m["videos"])})
            written += 1
        # A league page only once it has a whole round to show (see whole_rounds).
        if has_page:
            (root / league).mkdir(parents=True, exist_ok=True)
            (root / league / "index.html").write_text(lpage,
                                                                encoding="utf-8")
            urls.insert(0, (f"{SITE}{P()}/match/{league}/", max(((changed(m) or 0) for _, m in games), default=0) or None))
            if ties:  # a cup on the hub: its next round with a tie to play
                to_come = next((gs for gs in cup_rounds.values() if any(g["status"] in ("SCHEDULED", "TIMED") for g in gs)), [])
                shown.append({"league": league, "games": [m for _, m in games], "current": to_come,
                              "rounds": {round_label(gs[0]): gs for gs in cup_rounds.values()}})
            else:
                shown.append({"league": league, "games": [m for _, m in games], "current": current,
                              "rounds": whole_rounds(with_schedule([m for _, m in games], schedule))})
    CREDIT.clear()  # the team pages and the hub: every source
    root.mkdir(parents=True, exist_ok=True)
    written += team_pages(out, urls)
    for xs in TEAM_RANK.values():
        xs.sort(key=lambda x: (-x[0], norm_name(x[1])))
    TEAM_POOL.clear()
    LEAGUE_ETA.clear()
    if shown:
        order = list(LEAGUES)
        shown.sort(key=lambda x: order.index(x["league"]) if x["league"] in order else len(order))
        (root / "index.html").write_text(index_page(shown), encoding="utf-8")
        urls.insert(0, (f"{SITE}{P()}/match/", None))
    if urls:
        lines = []
        for loc, ts in urls:
            mod = f"<lastmod>{datetime.fromtimestamp(ts, timezone.utc).date().isoformat()}</lastmod>" if ts else ""
            lines.append(f"  <url><loc>{loc}</loc>{mod}</url>")
        sitemap = "sitemap-matches.xml" if L == "fr" else f"sitemap-matches-{L}.xml"
        (out / sitemap).write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(lines) + "\n</urlset>\n", encoding="utf-8")
        robots = out / "robots.txt"
        line = f"Sitemap: {SITE}/{sitemap}\n"
        text = robots.read_text(encoding="utf-8") if robots.exists() else "User-agent: *\nAllow: /\n\n"
        if line not in text:
            robots.write_text(text.rstrip("\n") + "\n" + line, encoding="utf-8")
    return written


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--preview", action="store_true", help="publish matches without a sure score")
    ap.add_argument("--min-channels", type=int, default=1, help="channels a match needs to be published")
    ap.add_argument("--zh-hant", action="store_true", help="also build Traditional Chinese (/zh-hant/), not online yet: "
                                                           "for a preview")
    ap.add_argument("--id", action="store_true", help="also build Indonesian (/id/), not online yet: for a preview")
    ap.add_argument("--standings", action="store_true", help="show the block « Classement » on the league pages: not "
                                                             "online yet, for a test page")
    ap.add_argument("--posts", type=Path, help="also write the match pages' facts (teams, round, versions) for "
                                               ".github/threads_post.py")
    a = ap.parse_args()
    if a.zh_hant:
        enable_zh_hant()
    if a.id:
        enable_id()
    if a.standings:
        globals()["STANDINGS_PAGES"] = True
    print(f"{build(a.data, a.out, a.preview, a.min_channels)} pages de match")
    if a.posts:
        a.posts.write_text(json.dumps(POSTS, ensure_ascii=False), encoding="utf-8")
