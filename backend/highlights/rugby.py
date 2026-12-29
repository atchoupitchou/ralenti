"""Rugby's games from Wikipedia (the user, 22 Dec 2026: « Mise en place du mode index pour toutes les compétitions en
cours »; scope's perimetre/propositions/2026-12-22-calendriers-mode-titres.md). Free sources only: the organisers'
sites and World Rugby's API forbid robots, Wikipedia's text is CC BY-SA and read through the MediaWiki API.

- The Nations Championship and the Six Nations: English Wikipedia's pages of the edition ({{rugbybox}}: day, hour and
  its offset, both teams). The Nations Championship is crossed with French Wikipedia's page ({{Match rugby}}, the
  same games in Paris time); the Six Nations has no second source yet (its French page is not written).
- The Champions Cup and the Challenge Cup: French Wikipedia's page of the season ({{Match rugby}}: every game, pools
  and finals, in Paris time), crossed with English Wikipedia's pool stage page (the day only: its hours are the
  ground's, without their offset).
- The Top 14: French Wikipedia's page of the season, round by round: the round's days and its seven games, no hour.
  A game's day is then its round's first day, and it stays without a kick-off in the feed, unless the LNR's own
  hour was read for it (lnr.py, lnr_games.json: a reading now and then at the user's home).

The games land in ext_matches (schedules.fetch) with our team keys, no score and no round: build.py files a video
under a game of this list only (index mode), nothing else changes on screen.
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

UA = "ralenti-crawler (+https://ralenti.app)"  # Wikipedia asks for a way to reach us
EVERY = 86400  # the pages are read once a day

# league -> the season's or edition's first year -> (language, kind of page, pages). The Nations Championship is
# not played in 2027 (World Cup).
PAGES = {
    "nationschamp": {2026: ("en", "rugbybox", ("2026 Nations Championship", "2026 Nations Championship Southern Hemisphere Series",
                                               "2026 Nations Championship Northern Hemisphere Series"))},
    "sixnations": {2027: ("en", "rugbybox", ("2027 Six Nations Championship",))},
    "championscup": {2026: ("fr", "match", ("Champions Cup 2026-2027",))},
    "challengecup": {2026: ("fr", "match", ("Challenge Cup 2026-2027",))},
    "top14": {2026: ("fr", "rounds", ("Championnat de France de rugby à XV 2026-2027",))},
    # Football leagues without a schedule of their own (wikifoot.py): the V.League's season, Liga MX's tournament
    "vleague": {2026: ("vi", "vleague", ("Giải bóng đá Vô địch Quốc gia 2026–27",))},
    "ligamx": {2027: ("es", "ligamx", ("Torneo Clausura 2027 (México)",))},
    # openfootball's text files (public domain), by their path on raw.githubusercontent.com
    "gsl": {2026: ("openfootball", "football_txt", ("europe/master/greece/2026-27_gr1.txt",))},
}
# The second source (cross.py), read the same way
SECOND = {
    "nationschamp": {2026: ("fr", "match", ("Championnat des nations 2026",))},
    "championscup": {2026: ("en", "rugbybox", ("2026–27 European Rugby Champions Cup pool stage",))},
    "challengecup": {2026: ("en", "rugbybox", ("2026–27 EPCR Challenge Cup pool stage",))},
}
SEASONS = {"championscup", "challengecup", "top14", "vleague", "gsl"}  # filed under the year they begin in, played from autumn to June
# Wikipedia's country codes that are not our keys, and names its pages write that our aliases do not hold
CODES = {"IRE": "IRL", "SA": "RSA", "NZ": "NZL"}
NAMES = {"edimbourg rugby": "EDI", "paris": "SF"}  # the Top 14's rounds write « Paris » for the Stade Français
# The hour's zone when a page gives its name only
ZONES = {"GMT": 0, "WET": 0, "UTC": 0, "BST": 1, "IST": 1, "CET": 1, "WEST": 1, "CEST": 2, "SAST": 2}
_MONTHS = {m: i + 1 for i, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august",
                                           "september", "october", "november", "december"))}
_MOIS = {m: i + 1 for i, m in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                                         "septembre", "octobre", "novembre", "décembre"))}
_PARIS = ZoneInfo("Europe/Paris")


def pages(table: dict, league: str, now: datetime) -> tuple | None:
    """(language, kind, pages) to read now, or None between two editions. A season filed under 2026 is read from
    July 2026 to June 2027; an edition played within one year, that year and until the end of March after."""
    by_year = table.get(league, {})
    if league in SEASONS:
        return by_year.get(now.year if now.month >= 7 else now.year - 1)
    return by_year.get(now.year) or (by_year.get(now.year - 1) if now.month <= 3 else None)


def wikitext(lang: str, page: str) -> str:
    if lang == "openfootball":
        req = urllib.request.Request(f"https://raw.githubusercontent.com/openfootball/{page}", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8")
    q = urllib.parse.urlencode({"action": "parse", "format": "json", "formatversion": 2, "prop": "wikitext",
                                "redirects": 1, "page": page})
    req = urllib.request.Request(f"https://{lang}.wikipedia.org/w/api.php?{q}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["parse"]["wikitext"]


def _boxes(text: str, name: str):
    """The fields of each « {{name … }} » box: a field is a line « |key = value »."""
    for box in re.split(r"\{\{\s*" + name + r"\s*\n?", text, flags=re.I)[1:]:
        fields = {}
        for m in re.finditer(r"^\s*\|\s*([\wéè]+)\s*=[ \t]*(.*)$", box, re.M):
            if m.group(1) in fields:  # the next box's fields, when this one is not closed on its own line
                break
            fields[m.group(1)] = m.group(2).strip()
        yield fields


def _side(league: str, cell: str) -> tuple[str | None, str]:
    """(our key, the name as written) of a box's side: a national team's code (« {{ru|IRE}} »), or a club's link
    (« {{SCO-d}} '''[[Glasgow Warriors]]''' », « [[Lions (rugby à XV)|Lions]] {{RSA-d}} »)."""
    from .classify import normalize
    from .matches import team_key
    from .teams import TEAMS
    code = re.search(r"\{\{\s*ru(?:-rt)?\s*\|\s*([A-Za-z]+)", cell)
    if code:
        key = CODES.get(code.group(1).upper(), code.group(1).upper())
        return (key if key in TEAMS[league] else None), code.group(1)
    link = re.search(r"\[\[([^|\]]+)(?:\|([^\]]+))?\]\]", cell)
    nation = re.search(r"\{\{\s*([^{}|]+?)\s+rugby\s*(?:\|[^{}]*)?\}\}", cell)  # « {{Nouvelle-Zélande rugby|d}} »
    names = [link.group(2), re.sub(r"\s*\(.*\)$", "", link.group(1))] if link else [nation.group(1)] if nation else []
    names = [n.strip() for n in names if n and n.strip()]
    for name in names:
        key = NAMES.get(normalize(name).strip()) or team_key(league, {"name": name})
        if key:
            return key, names[0]
    return None, names[0] if names else ""


def rugbybox(text: str, league: str) -> list[dict]:
    """English Wikipedia's {{rugbybox}}es: {"kickoff", "timed", "home", "away" (key, name), "score"}. An hour with
    neither an offset nor a zone we know is the ground's: the day only is kept (noon UTC). A box without a day or
    without two sides is left out (a final whose teams are not known yet)."""
    out = []
    for f in _boxes(text, "rugbybox"):
        day = re.search(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", f.get("date", ""))
        when = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", f.get("time", ""))
        hm = re.match(r"(\d{1,2}):(\d\d)", when)
        off = re.search(r"UTC\s*([+−–-])\s*(\d{1,2})(?::?(\d\d))?", when)
        zone = next((ZONES[z] for z in re.findall(r"\b[A-Z]{3,4}\b", when) if z in ZONES), None)
        home, away = (_side(league, f.get(a) or f.get(b, "")) for a, b in (("team1", "home"), ("team2", "away")))
        if not day or day.group(2).lower() not in _MONTHS or not (home[1] and away[1]):
            continue
        ymd = int(day.group(3)), _MONTHS[day.group(2).lower()], int(day.group(1))
        if hm and (off or zone is not None):
            delta = (timedelta(hours=int(off.group(2)), minutes=int(off.group(3) or 0)) * (1 if off.group(1) == "+" else -1)
                     if off else timedelta(hours=zone))
            at, timed = datetime(*ymd, int(hm.group(1)), int(hm.group(2)), tzinfo=timezone(delta)), True
        else:
            at, timed = datetime(*ymd, 12, tzinfo=timezone.utc), False
        sc = re.search(r"(\d+)\s*[–-]\s*(\d+)\s*(?:\]\])?\s*$", f.get("score", ""))
        out.append({"kickoff": int(at.timestamp()), "timed": timed, "home": home, "away": away,
                    "score": (int(sc.group(1)), int(sc.group(2))) if sc else None})
    return out


def _fr_day(text: str) -> tuple[int, int, int] | None:
    """« 4 juillet 2026 », « 1er novembre 2026 », « {{date|27|11|2026}} », « {{date|5|septembre|2026}} »."""
    m = re.search(r"(\d{1,2})(?:er)?[\s|]+([a-zéû]+|\d{1,2})[\s|]+(\d{4})", text)
    if not m:
        return None
    month = int(m.group(2)) if m.group(2).isdigit() else _MOIS.get(m.group(2))
    return (int(m.group(3)), month, int(m.group(1))) if month and 1 <= month <= 12 else None


def match_rugby(text: str, league: str) -> list[dict]:
    """French Wikipedia's {{Match rugby}} boxes, as rugbybox gives them: the hour is Paris's (« {{Heure|14}} »)."""
    out = []
    for f in _boxes(text, "Match rugby"):
        ymd = _fr_day(f.get("date", ""))
        hm = re.search(r"\{\{\s*heure\s*\|\s*(\d{1,2})\s*(?:\|\s*(\d{1,2}))?", f.get("heure", ""), re.I)
        home, away = _side(league, f.get("équipe1", "")), _side(league, f.get("équipe2", ""))
        if not ymd or not (home[1] and away[1]):
            continue
        at = datetime(*ymd, int(hm.group(1)) if hm else 12, int(hm.group(2) or 0) if hm else 0, tzinfo=_PARIS)
        sc = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", f.get("score", "").replace("'", "").strip())
        out.append({"kickoff": int(at.timestamp()), "timed": bool(hm), "home": home, "away": away,
                    "score": (int(sc.group(1)), int(sc.group(2))) if sc and sc.group(0) != "0 - 0" else None})
    return out


def rounds(text: str, league: str) -> list[dict]:
    """French Wikipedia's season page, round by round (« ;; {{13e|journée}} », then « samedi 26 et dimanche
    27 décembre 2026 », then a table's rows « | ||Pau||…||…||Clermont|| »): each game on its round's first day,
    without an hour."""
    out = []
    for part in re.split(r"^;+\s*\{\{\s*\d+(?:re|e|ère)\s*\|\s*journée\s*\}\}", text, flags=re.M)[1:]:
        part = re.split(r"^=+[^=\n]+=+\s*$", part, flags=re.M)[0]  # the last round ends with its section
        days = re.search(r"\{\{\s*Petit\s*\|([^{}]*)\}\}", part)
        if not days:
            continue
        # « samedi 5 et dimanche 6 septembre 2026 », « mardi 29 décembre 2026 et samedi 2 janvier 2027 »: the first
        # day named, with the first month and the first year written after it.
        first = re.search(r"(\d{1,2})(?:er)?\b", days.group(1))
        month = re.search(r"\b(" + "|".join(_MOIS) + r")\b", days.group(1))
        year = re.search(r"\b(20\d\d)\b", days.group(1))
        if not (first and month and year):
            continue
        at = datetime(int(year.group(1)), _MOIS[month.group(1)], int(first.group(1)), tzinfo=_PARIS)
        table = part[days.end():].split("\n|}")[0]
        for row in re.split(r"^\|-+.*$", table, flags=re.M):
            cells = [re.sub(r"\{\{[^{}]*\}\}|'''?", "", c).strip() for c in row.strip().lstrip("|").split("||")]
            if len(cells) < 6 or not cells[1] or not cells[4]:
                continue
            sc = (cells[2], cells[3]) if cells[2].isdigit() and cells[3].isdigit() else None
            out.append({"kickoff": int(at.timestamp()), "timed": False, "home": _side(league, f"[[{cells[1]}]]"),
                        "away": _side(league, f"[[{cells[4]}]]"), "score": sc and (int(sc[0]), int(sc[1]))})
    return out


_KINDS = {"rugbybox": rugbybox, "match": match_rugby, "rounds": rounds}


def read(table: dict, league: str, now: datetime, get=None) -> list[dict]:
    """Every game of the pages to read now, each once (the day and the two sides make a game)."""
    from . import wikifoot
    kinds = {**_KINDS, "vleague": wikifoot.vleague, "ligamx": wikifoot.ligamx, "football_txt": wikifoot.football_txt}
    lang, kind, names = pages(table, league, now) or ("", "", ())
    seen: dict = {}
    for page in names:
        for g in kinds[kind]((get or wikitext)(lang, page), league):
            day = datetime.fromtimestamp(g["kickoff"], timezone.utc).strftime("%Y%m%d")
            seen[day, g["home"][1], g["away"][1]] = g
    if names and not seen:
        raise ValueError(f"{league}: no game read")  # pages that changed their shape: the games read before stay
    return list(seen.values())


def games(league: str, now: datetime, get=None) -> list[tuple]:
    """schedules' rows: (id, kickoff, None, None, [home key, name], [away key, name], None, None, None, details).
    A side our tables do not know keeps a null key (schedules.fetch says so in the log) and its game is in no
    index. « day »: the hour is not known, the kick-off stays out of the feed."""
    from . import lnr
    out = []
    hours = lnr.hours() if league == "top14" else {}  # the LNR's own hours, read now and then (lnr.py)
    for g in read(PAGES, league, now, get):
        (hk, hn), (ak, an) = g["home"], g["away"]
        at, timed = g["kickoff"], g["timed"]
        # Wikipedia files a game on its round's first day: the LNR's hour is this game's when it falls in the
        # same ten days (a game put off to another month keeps Wikipedia's day until both agree).
        if not timed and (hk, ak) in hours and abs(hours[hk, ak] - at) < 10 * 86400:
            at, timed = hours[hk, ak], True
        day = datetime.fromtimestamp(at, timezone.utc).strftime("%Y%m%d")
        out.append((f"{day}-{hk or hn}-{ak or an}", at, None, None, [hk, hn], [ak, an], None, None, None,
                    None if timed else {"day": True}))
    return out


def second(league: str, now: datetime, get=None) -> list[tuple]:
    """The second source's games as cross.py's rows (x_matches)."""
    lang = (pages(SECOND, league, now) or ("",))[0]
    return [(f"{lang}.wikipedia", league, g["kickoff"], g["home"][0], g["away"][0], g["home"][1], g["away"][1],
             *(g["score"] or (None, None)), 1 if g["timed"] else 0) for g in read(SECOND, league, now, get)]
