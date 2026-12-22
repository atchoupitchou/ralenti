"""The Belgian Pro League's games from its own site (the user, 22 Dec 2026: « confie la pro league belge à android »;
scope's perimetre/propositions/2026-12-22-calendriers-mode-titres.md, « Pro League belge : source datée trouvée »).

proleague.be's calendar page (/jpl-kalender) carries, without a browser, the nine games of the round being played:
their page's name (« seizoen-2026-2027-jupiler-pro-league-16-oh-leuven-vs-kvc-westerlo-737 »: the round and both
clubs) and their kick-off in UTC. Each game's own page carries the round again and both clubs' last five games,
with the day a postponed game was really played. Never /api/, /preview/ nor /_next/ (robots.txt).

Twice a day the calendar page; once a day the round's nine game pages. The games stay in ext_matches day after
day; before the first one known and after the last, the league makes its games from the titles (build.WINDOWED).
"""
from __future__ import annotations

import re
import urllib.request
from datetime import datetime, timezone

SITE = "https://www.proleague.be"
CALENDAR = SITE + "/jpl-kalender"
EVERY = 12 * 3600      # the calendar page
PAGES_EVERY = 86400    # the round's game pages
MIN_GAMES = 5          # a calendar page with fewer games has changed its shape
UA = "ralenti-crawler (+https://ralenti.app)"
# A game's page name, then the first kick-off written after it (the game's own, in UTC)
_GAME = re.compile(r'"slug":"(seizoen-\d{4}-\d{4}-jupiler-pro-league-(\d+)-([a-z0-9-]+?)-vs-([a-z0-9-]+?)-(\d+))"'
                   r'(?:(?!"slug":"seizoen-).){0,12000}?"time":"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):\d\dZ"', re.S)
# The site's club names that our aliases do not hold
NAMES = {"stvv": "STV"}


def allowed(url: str) -> bool:
    """The site's own pages, never what its robots.txt closes."""
    return url.startswith(SITE + "/") and not re.search(r"/(?:api|preview|_next)/", url)


def get(url: str) -> str:
    if not allowed(url):
        raise ValueError(f"not read: {url}")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def _key(slug: str) -> str | None:
    from .matches import team_key
    name = slug.replace("-", " ")
    return NAMES.get(name) or team_key("proleague", {"name": name})


def parse(page: str, season: int | None = None) -> list[tuple]:
    """schedules' rows of every game a page names: (id, kickoff, round, None, [home key, name], [away key, name]).
    The id is the site's own number for the game: a game moved keeps it, and its row follows. season: the games of
    the season begun that year only (a game's page also names the two clubs' meetings of the seasons before)."""
    out = {}
    for slug, md, home, away, num, y, mo, d, hh, mm in _GAME.findall(page.replace('\\"', '"')):
        if season and not slug.startswith(f"seizoen-{season}-"):
            continue
        at = datetime(int(y), int(mo), int(d), int(hh), int(mm), tzinfo=timezone.utc)
        out[num] = (num, int(at.timestamp()), int(md), None, [_key(home), home], [_key(away), away])
    return list(out.values())


def links(page: str) -> list[str]:
    return sorted(set(re.findall(r'href="(/wedstrijden/seizoen-\d{4}-\d{4}-jupiler-pro-league-\d+-[a-z0-9-]+-vs-[a-z0-9-]+-\d+)"', page)))


def games(now: datetime, with_pages: bool, fetch=None) -> list[tuple]:
    """The calendar page's games, and with_pages those its nine game pages name too (the clubs' last games)."""
    fetch, season = fetch or get, now.year if now.month >= 7 else now.year - 1
    page = fetch(CALENDAR)
    seen = {g[0]: g for g in parse(page, season)}
    if len(seen) < MIN_GAMES:
        raise ValueError(f"proleague.be: {len(seen)} games read")  # the games stored stay
    for path in links(page)[:12] if with_pages else ():
        try:
            for g in parse(fetch(SITE + path), season):
                seen.setdefault(g[0], g)  # the calendar page's own reading first
        except OSError:
            continue  # one page missing: its clubs' last games come with another, or tomorrow
    return list(seen.values())
