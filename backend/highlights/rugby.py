"""Rugby's games from Wikipedia (the user, 22 Dec 2026: « Mise en place du mode index pour toutes les compétitions en
cours »; scope's perimetre/propositions/2026-12-22-calendriers-mode-titres.md). Free sources only: the organisers'
sites and World Rugby's API forbid robots, Wikipedia's text is CC BY-SA and read through the MediaWiki API.

- The Nations Championship: English Wikipedia's three pages of the edition ({{rugbybox}}: day, hour and its offset,
  both teams), crossed with French Wikipedia's page ({{Match rugby}}: the same games in Paris time).

The games land in ext_matches (schedules.fetch) with our team keys, no score and no round: build.py files a video
under a game of this list only (index mode), nothing changes on screen.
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

# league -> edition's year -> English Wikipedia's pages. An edition is read from its year to the next spring, as
# long as the feed may hold its videos; the Nations Championship is not played in 2027 (World Cup).
EN_PAGES = {"nationschamp": {2026: ("2026 Nations Championship", "2026 Nations Championship Southern Hemisphere Series",
                                    "2026 Nations Championship Northern Hemisphere Series")}}
# The same edition on French Wikipedia, the second source (cross.py)
FR_PAGES = {"nationschamp": {2026: ("Championnat des nations 2026",)}}
# Wikipedia's country codes that are not our keys
CODES = {"IRE": "IRL", "SA": "RSA", "NZ": "NZL"}
_MONTHS = {m: i + 1 for i, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august",
                                           "september", "october", "november", "december"))}
_MOIS = {m: i + 1 for i, m in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                                         "septembre", "octobre", "novembre", "décembre"))}
_PARIS = ZoneInfo("Europe/Paris")


def pages(table: dict, league: str, now: datetime) -> tuple:
    """The edition's pages to read now: this year's, or last year's until the end of March."""
    by_year = table.get(league, {})
    return by_year.get(now.year) or (by_year.get(now.year - 1, ()) if now.month <= 3 else ())


def wikitext(lang: str, page: str) -> str:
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


def rugbybox(text: str, league: str, teams: dict) -> list[tuple]:
    """English Wikipedia's {{rugbybox}}es as schedules' rows: (id, kickoff, None, None, [home key], [away key]).
    A box without a day, an hour or two teams of ours is left out (a final whose teams are not known yet)."""
    out = []
    for f in _boxes(text, "rugbybox"):
        day = re.search(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", f.get("date", ""))
        hm = re.match(r"(\d{1,2}):(\d\d)", f.get("time", ""))
        off = re.search(r"UTC\s*(?:([+−–-])\s*(\d{1,2})(?::?(\d\d))?)?", f.get("time", ""))
        sides = [re.search(r"\{\{\s*ru(?:-rt)?\s*\|\s*([A-Za-z]+)", f.get(k, "")) for k in ("team1", "team2")]
        if not (day and hm and off and all(sides)) or day.group(2).lower() not in _MONTHS:
            continue
        home, away = (CODES.get(s.group(1).upper(), s.group(1).upper()) for s in sides)
        if home not in teams or away not in teams:
            continue
        delta = timedelta(hours=int(off.group(2) or 0), minutes=int(off.group(3) or 0)) * (1 if off.group(1) in (None, "+") else -1)
        at = datetime(int(day.group(3)), _MONTHS[day.group(2).lower()], int(day.group(1)), int(hm.group(1)),
                      int(hm.group(2)), tzinfo=timezone(delta))
        out.append((f"{at.astimezone(timezone.utc):%Y%m%d}-{home}-{away}", int(at.timestamp()), None, None, [home], [away]))
    return out


def games(league: str, now: datetime, get=None) -> list[tuple]:
    """The edition's games, every page read; no page to read (between two editions): no game, and the rows stay."""
    from .teams import TEAMS
    seen: dict = {}
    for page in pages(EN_PAGES, league, now):
        for g in rugbybox((get or wikitext)("en", page), league, TEAMS[league]):
            seen[g[0]] = g  # a game written on two pages counts once
    if not seen and pages(EN_PAGES, league, now):
        raise ValueError(f"{league}: no game read")  # pages that changed their shape: the games read before stay
    return list(seen.values())


def match_rugby(text: str, league: str) -> list[tuple]:
    """French Wikipedia's {{Match rugby}} boxes as cross.py's rows (x_matches): the hour is Paris's."""
    from .matches import team_key
    out = []
    for f in _boxes(text, "Match rugby"):
        when = f.get("date", "")
        day = re.search(r"(\d{1,2})(?:er)?\s+([a-zéû]+)\s+(\d{4})", when)
        if not day:  # « {{date|27|11|2026}} »
            num = re.search(r"\|\s*(\d{1,2})\s*\|\s*(\d{1,2})\s*\|\s*(\d{4})", when)
            day = num and re.match(r"(\d+) (\S+) (\d+)", f"{num.group(1)} {list(_MOIS)[int(num.group(2)) - 1]} {num.group(3)}")
        hm = re.search(r"\{\{\s*heure\s*\|\s*(\d{1,2})\s*(?:\|\s*(\d{1,2}))?", f.get("heure", ""))
        names = [re.sub(r"\s+rugby.*$", "", m.group(1)).strip() if m else "" for m in
                 (re.search(r"\{\{\s*([^{}|]+?)\s*(?:\|[^{}]*)?\}\}", f.get(k, "")) for k in ("équipe1", "équipe2"))]
        if not (day and all(names)) or day.group(2) not in _MOIS:
            continue
        at = datetime(int(day.group(3)), _MOIS[day.group(2)], int(day.group(1)), int(hm.group(1)) if hm else 12,
                      int(hm.group(2) or 0) if hm else 0, tzinfo=_PARIS)
        sc = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", f.get("score", "").replace("'", "").strip())
        out.append(("fr.wikipedia", league, int(at.timestamp()), team_key(league, {"name": names[0]}),
                    team_key(league, {"name": names[1]}), names[0], names[1],
                    int(sc.group(1)) if sc else None, int(sc.group(2)) if sc else None, 1 if hm else 0))
    return out


def second(league: str, now: datetime, get=None) -> list[tuple]:
    return [g for page in pages(FR_PAGES, league, now) for g in match_rugby((get or wikitext)("fr", page), league)]
