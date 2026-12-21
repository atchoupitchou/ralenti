"""The index of games, crossed between sources (the user, 21 Dec 2026: « l'index des matchs doit être construit sur
un croisement de sources : wikipedia, l'organisateur de la compétition, une api gratuite (en attendant une payante),
un journal sportif »). Scope's study of what a robot may read: perimetre/etudes/2026-12-21-sources-index.md.

First step: the leagues read at football-data.org (fd_matches) are read a second time at fixturedownload.com (no
key; robots.txt allows it), and report() says, game by game, where the two agree. A game seen by one source only
still enters the index: it is reported, never hidden (index.json's « cross », for the admin).
"""
import calendar
import json
import sqlite3
import time
import urllib.request

from .crawl import UA

# fixturedownload.com/feed/json/<slug>-<season's first year>: clubs, kickoff in UTC, score. Not the Brasileirão.
FIXTUREDOWNLOAD = {"epl": "epl", "ligue1": "ligue-1", "laliga": "la-liga", "seriea": "serie-a", "bundesliga": "bundesliga",
                   "eredivisie": "eredivisie", "ligaportugal": "primeira-liga", "ucl": "champions-league"}
# The competitions read at UEFA (ext_matches) take the same second source (scope, 21 Dec 2026; the user keeps UEFA:
# « on garde l'UEFA tant qu'on en fait un usage "fair" »): a crossing, and a fallback if UEFA closes
FIXTUREDOWNLOAD_EXT = {"uel": "europa-league", "uecl": "conference-league", "unl": "nations-league"}
# Names this source writes that our aliases do not hold
NAMES = {("laliga", "R. Racing Club"): "RAC", ("laliga", "RC Deportivo"): "DEP", ("ligaportugal", "Académico"): "ACA",
         ("unl", "Türki?ye"): "nations:TUR"}
EVERY = 6 * 3600   # each league, four times a day: eight calls every six hours
AROUND = 7 * 86400  # the games report() looks at: a week each side of now, those the index files videos under
SAME_TIME = 3 * 3600
LISTED = 60


def ensure_schema(db: sqlite3.Connection) -> None:
    db.execute("CREATE TABLE IF NOT EXISTS x_matches (source TEXT, league TEXT, kickoff INTEGER, home_key TEXT, "
               "away_key TEXT, home_name TEXT, away_name TEXT, score_home INTEGER, score_away INTEGER)")
    db.execute("CREATE INDEX IF NOT EXISTS x_matches_league ON x_matches (league, source)")


def season(now: int) -> int:
    t = time.gmtime(now)
    return t.tm_year if t.tm_mon >= 7 else t.tm_year - 1


def _key(league: str, name: str) -> str | None:
    if (league, name) in NAMES:
        return NAMES[league, name]
    if league in FIXTUREDOWNLOAD_EXT:  # "ucl:KEY", "nations:FRA": as schedules.fetch stores them
        from . import schedules
        return schedules._key(league, [name, None]) if name else None
    from .matches import team_key
    return team_key(league, {"name": name})


def rows(league: str, games: list[dict]) -> list[tuple]:
    """fixturedownload's games as x_matches rows; a club our tables do not know keeps a null key and its name."""
    out = []
    for g in games:
        try:
            kickoff = calendar.timegm(time.strptime(g["DateUtc"], "%Y-%m-%d %H:%M:%SZ"))
        except (KeyError, TypeError, ValueError):
            continue
        h, a = g.get("HomeTeam") or "", g.get("AwayTeam") or ""
        out.append(("fixturedownload", league, kickoff, _key(league, h), _key(league, a), h, a,
                    g.get("HomeTeamScore"), g.get("AwayTeamScore")))
    return out


def fetch(db: sqlite3.Connection, now: int | None = None, get=None) -> int:
    """Reads again the leagues whose last reading is older than EVERY. Returns the games stored. A league that
    fails keeps its last reading."""
    now = now or int(time.time())
    ensure_schema(db)

    def _get(url):
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
            return json.load(r)

    n = 0
    for league, slug in {**FIXTUREDOWNLOAD, **FIXTUREDOWNLOAD_EXT}.items():
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"x_fetched:fixturedownload:{league}",)).fetchone()
        if last and now - int(last[0]) < EVERY:
            continue
        games = rows(league, (get or _get)(f"https://fixturedownload.com/feed/json/{slug}-{season(now)}"))
        if not games:
            raise ValueError(f"fixturedownload {league}: no game read")
        db.execute("DELETE FROM x_matches WHERE source='fixturedownload' AND league=?", (league,))
        db.executemany("INSERT INTO x_matches VALUES (?,?,?,?,?,?,?,?,?)", games)
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"x_fetched:fixturedownload:{league}", str(now)))
        db.commit()
        n += len(games)
    return n


def report(db: sqlite3.Connection, now: int | None = None) -> dict:
    """league -> {"sources", "games", "confirmed", "single", "differences": [...]}, over the games a week each side
    of now. A difference: {"kind": "absent" | "heure" | "score" | "club", "game", "kickoff", "says": {source: …}}."""
    now = now or int(time.time())
    out: dict = {}
    for league in (*FIXTUREDOWNLOAD, *FIXTUREDOWNLOAD_EXT):
        first, table = ("uefa.com", "ext_matches") if league in FIXTUREDOWNLOAD_EXT else ("football-data.org", "fd_matches")
        try:
            fd = db.execute(f"SELECT home_key, away_key, kickoff, status, score_home, score_away FROM {table} "
                            "WHERE league=? AND home_key IS NOT NULL AND away_key IS NOT NULL", (league,)).fetchall()
            fx = db.execute("SELECT home_key, away_key, kickoff, score_home, score_away, home_name, away_name "
                            "FROM x_matches WHERE source='fixturedownload' AND league=?", (league,)).fetchall()
        except sqlite3.OperationalError:  # a table is not there yet
            continue
        if not fx:  # not read yet: one source, and nothing to compare
            out[league] = {"sources": [first]}
            continue
        diffs, confirmed, single, games = [], 0, 0, 0
        theirs: dict = {}
        for h, a, k, sh, sa, hn, an in fx:
            if h and a:
                theirs.setdefault((h, a), []).append((k, sh, sa))
            elif abs(k - now) <= AROUND:
                diffs.append({"kind": "club", "game": f"{hn} – {an}", "kickoff": k,
                              "says": {"fixturedownload": "club not in our tables"}})
        mine = set()
        for h, a, k, status, sh, sa in fd:
            mine.add((h, a))
            if abs(k - now) > AROUND or status in ("POSTPONED", "CANCELLED", "SUSPENDED"):
                continue
            games += 1
            other = min(theirs.get((h, a), []), key=lambda o: abs(o[0] - k), default=None)
            if other is None:
                single += 1
                diffs.append({"kind": "absent", "game": f"{h} – {a}", "kickoff": k, "says": {first: k, "fixturedownload": None}})
                continue
            confirmed += 1
            if abs(other[0] - k) > SAME_TIME:
                diffs.append({"kind": "heure", "game": f"{h} – {a}", "kickoff": k, "says": {first: k, "fixturedownload": other[0]}})
            elif status == "FINISHED" and None not in (sh, sa, other[1], other[2]) and (sh, sa) != (other[1], other[2]):
                diffs.append({"kind": "score", "game": f"{h} – {a}", "kickoff": k,
                              "says": {first: f"{sh}-{sa}", "fixturedownload": f"{other[1]}-{other[2]}"}})
        for (h, a), seen in theirs.items():  # a game the second source has and the first has not, in the window
            for k, *_ in seen:
                if (h, a) not in mine and abs(k - now) <= AROUND:
                    diffs.append({"kind": "absent", "game": f"{h} – {a}", "kickoff": k, "says": {first: None, "fixturedownload": k}})
        out[league] = {"sources": [first, "fixturedownload.com"], "games": games, "confirmed": confirmed,
                       "single": single, "differences": sorted(diffs, key=lambda d: -d["kickoff"])[:LISTED]}
    return out
