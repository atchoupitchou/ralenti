"""The Betclic Élite's games from the LNB's own site (the user, 22 Dec 2026, with the site's terms at hand: « Rien ne
s'oppose à consulter le site et récupérer les résultats depuis un agent et un navigateur chrome »).

lnb.fr's calendar page is drawn by its own script: read without a browser it is empty, and its /api/ is closed to
robots (robots.txt), so the page is rendered once a day in the runner's Chrome, as a visitor's would, and the games
are read in what it shows: about thirty of them around today (round, both clubs, day and hour in Paris).

lnb.fr answers GitHub's machines « 403 Forbidden », so the page is not read by the robot there (the user, 22 Dec
2026: « je suis pas en centre de données. on va demander à forge d'aller récupérer les résultats de matchs le
lendemain sur chrome. […] on reste en mode index », then « on rapatrie le script de la lnb vers debian-vitry. il
sera exécuté en local. »): once a day, in the morning, the user's machine at home draws the page in its Chrome, the games are written to lnb_games.json and pushed, and the robot reads that file. The games
of each day's reading stay in ext_matches; before the first one known and after the last, the league makes its
games from the titles (build.WINDOWED).
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

URL = "https://lnb.fr/fr/calendar/betclicelite?did=1&abbrev=PROA&yid={year}&cid=317"
EVERY = 86400
MIN_GAMES = 8  # a page that shows fewer has not finished drawing, or changed its shape
NAMES: dict = {}  # the page's names that our aliases would not hold (none on 22 Dec 2026)
_MON = {m: i + 1 for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"))}
_PARIS = ZoneInfo("Europe/Paris")
_GAME = re.compile(r"\|J(\d+)\|([^|]+?) ?\|(?:\d+\|-\|\d+|\d\d:\d\d)\|([^|]+?) ?\|(\d{1,2}) ([A-Za-z]{3})\.? (20\d\d) ?\|(\d\d):(\d\d)\|")


def chrome() -> str | None:
    return os.environ.get("CHROME") or next((p for p in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if p), None)


def render(url: str) -> str:
    """The page as a browser shows it, its script run (fifteen seconds of the page's own time)."""
    exe = chrome()
    if not exe:
        raise OSError("no Chrome on this machine")
    # The page writes each hour in the browser's own time zone (seen 22 Dec 2026: 16:00 under UTC, 17:00 under
    # Paris for the same game): the browser is put in Paris, whatever the machine's clock says.
    out = subprocess.run([exe, "--headless=new", "--no-sandbox", "--disable-gpu", "--lang=fr-FR", "--window-size=1440,3000",
                          "--virtual-time-budget=15000", "--dump-dom", url], capture_output=True, timeout=120,
                         env={**os.environ, "TZ": "Europe/Paris"})
    return out.stdout.decode("utf-8", "replace")


def _key(name: str) -> str | None:
    from .classify import normalize
    from .matches import team_key
    return NAMES.get(normalize(name).strip()) or team_key("betclicelite", {"name": name})


def parse(dom: str) -> list[tuple]:
    """schedules' rows: (id, kickoff, round, None, [home key, name], [away key, name])."""
    text = html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>", "", dom, flags=re.S))
    text = re.sub(r"\|[\s|]*", "|", re.sub(r"<[^>]+>", "|", text))
    out = {}
    for md, home, away, day, mon, year, hh, mm in _GAME.findall(text):
        if mon.lower() not in _MON:
            continue
        at = datetime(int(year), _MON[mon.lower()], int(day), int(hh), int(mm), tzinfo=_PARIS)
        hk, ak = _key(home), _key(away)
        out[f"{at:%Y%m%d}-{hk or home}-{ak or away}"] = (f"{at:%Y%m%d}-{hk or home}-{ak or away}", int(at.timestamp()),
                                                        int(md), None, [hk, home], [ak, away])
    return list(out.values())


STORED = Path(__file__).with_name("lnb_games.json")


def games(now: datetime, get=None) -> list[tuple]:
    dom = (get or render)(URL.format(year=now.year if now.month >= 7 else now.year - 1))
    got = parse(dom)
    if len(got) < MIN_GAMES:  # what came instead, for the log: the page's size and its title
        title = re.search(r"<title[^>]*>(.*?)</title>", dom, re.S)
        raise ValueError(f"lnb.fr: {len(got)} games read in {len(dom)} characters, title {title.group(1).strip()[:80] if title else None!r}")
    return got


def stored() -> list[tuple]:
    """The last reading kept in the repository (lnb_games.json), for the machines lnb.fr turns away."""
    return [tuple(g) for g in json.loads(STORED.read_text())["games"]]


def keep(dom: str, read: int) -> int:
    """Writes a page's games to lnb_games.json, after those kept from the days before; a page without its games
    changes nothing (ValueError)."""
    got = games(datetime.now(_PARIS), lambda url: dom)
    # The page does not always draw the same games (30 to 40 of them, seen 22 Dec 2026): the games kept from the
    # days before stay for two months, unless today's page gives the same game (its id, or the same home and away
    # clubs within ten days: a game moved).
    first, ids = min(g[1] for g in got), {g[0] for g in got}
    moved = lambda g: any(n[4][0] == g[4][0] and n[5][0] == g[5][0] and abs(n[1] - g[1]) < 10 * 86400 for n in got)
    old = [g for g in (stored() if STORED.exists() else []) if g[1] > first - 60 * 86400 and g[0] not in ids and not moved(g)]
    got = sorted(old + got)
    lines = ",\n".join(json.dumps(g, ensure_ascii=False) for g in got)  # one game a line: a day's change reads well
    STORED.write_text('{"read": %d, "games": [\n%s\n]}\n' % (read, lines))
    return len(got)


if __name__ == "__main__":  # python -m highlights.lnb page.html: the page as a browser in Paris drew it
    import sys
    page = Path(sys.argv[1])
    print(keep(page.read_text(errors="replace"), int(page.stat().st_mtime)), "games kept")
