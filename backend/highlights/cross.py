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
import urllib.parse
import urllib.request

from .crawl import UA

# fixturedownload.com/feed/json/<slug>-<season's first year>: clubs, kickoff in UTC, score. Not the Brasileirão.
FIXTUREDOWNLOAD = {"epl": "epl", "championship": "championship", "ligue1": "ligue-1", "laliga": "la-liga", "seriea": "serie-a", "bundesliga": "bundesliga",
                   "eredivisie": "eredivisie", "ligaportugal": "primeira-liga", "ucl": "champions-league"}
# The competitions read at UEFA (ext_matches) take the same second source (scope, 21 Dec 2026; the user keeps UEFA:
# « on garde l'UEFA tant qu'on en fait un usage "fair" »): a crossing, and a fallback if UEFA closes
FIXTUREDOWNLOAD_EXT = {"uel": "europa-league", "uecl": "conference-league", "unl": "nations-league"}
# Names this source writes that our aliases do not hold
NAMES = {("laliga", "R. Racing Club"): "RAC", ("laliga", "RC Deportivo"): "DEP", ("ligaportugal", "Académico"): "ACA",
         ("unl", "Türki?ye"): "nations:TUR"}
# The organisers, read as the user allows (21 Dec 2026: « même usage "fair" pour les autres organisateurs de
# compétition : on ne "pompe" pas les informations de manière répétée […] on n'utilise avant tout les informations
# factuelles »): the facts only (clubs, date, hour, score), the schedule once a day, once an hour while a game is on,
# our UA, and nothing when the site refuses. Lega Serie A's own API: its competition's id, the season found by name.
LEGA = {"coppaitalia": "serie-a::Football_Competition::fdee67a5d41741d7a0eafd5edca2d8ff"}
LEGA_API = "https://api-sdp.legaseriea.it/v1/serie-a/football"
ORG_EVERY, ORG_LIVE = 86400, 3600
EVERY = 6 * 3600   # each league, four times a day: eight calls every six hours
AROUND = 7 * 86400  # the games report() looks at: a week each side of now, those the index files videos under
SAME_TIME = 3 * 3600
LISTED = 60


def ensure_schema(db: sqlite3.Connection) -> None:
    db.execute("CREATE TABLE IF NOT EXISTS x_matches (source TEXT, league TEXT, kickoff INTEGER, home_key TEXT, "
               "away_key TEXT, home_name TEXT, away_name TEXT, score_home INTEGER, score_away INTEGER)")
    if "timed" not in [r[1] for r in db.execute("PRAGMA table_info(x_matches)")]:  # 0: the day is known, not the hour
        db.execute("ALTER TABLE x_matches ADD COLUMN timed INTEGER DEFAULT 1")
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
                    g.get("HomeTeamScore"), g.get("AwayTeamScore"), 1))
    return out


def lega_rows(league: str, games: list[dict]) -> list[tuple]:
    """Lega Serie A's games as x_matches rows: the clubs' names, the kickoff, the score once played. Nothing else
    of what the API carries is kept. A tie whose club is not known yet (« TBC ») is left out."""
    from . import cups
    out = []
    for g in games:
        home, away = g.get("home") or {}, g.get("away") or {}
        if home.get("isTeamFake") or away.get("isTeamFake") or not home.get("officialName") or not away.get("officialName"):
            continue
        day = str(g.get("matchDateUtc") or "")
        try:
            kickoff, timed = calendar.timegm(time.strptime(day, "%Y-%m-%dT%H:%M:%SZ")), 1
        except ValueError:
            try:  # « 2027-02-03Z »: the hour is not set
                kickoff, timed = calendar.timegm(time.strptime(day[:10], "%Y-%m-%d")) + 12 * 3600, 0
            except ValueError:
                continue
        if g.get("isUnknownKickOffTime"):
            timed = 0
        done = g.get("status") == "FINISHED"
        h, a = home["officialName"], away["officialName"]
        out.append(("legaseriea", league, kickoff, cups.key(league, h), cups.key(league, a), h, a,
                    g.get("homeScorePush") if done else None, g.get("awayScorePush") if done else None, timed))
    return out


def fetch_organisers(db: sqlite3.Connection, now: int | None = None, get=None) -> int:
    """The organisers' schedules: once a day, once an hour while one of the games stored is being played."""
    now = now or int(time.time())
    ensure_schema(db)

    def _get(url):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)

    get, n = get or _get, 0
    for league, competition in LEGA.items():
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"x_fetched:legaseriea:{league}",)).fetchone()
        live = db.execute("SELECT 1 FROM x_matches WHERE source='legaseriea' AND league=? AND kickoff BETWEEN ? AND ?",
                          (league, now - 4 * 3600, now + 3600)).fetchone()
        if last and now - int(last[0]) < (ORG_LIVE if live else ORG_EVERY):
            continue
        # Told before the call: a refusal is not asked again before tomorrow
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"x_fetched:legaseriea:{league}", str(now)))
        db.commit()
        name = f"{season(now)}/{season(now) + 1}"
        cached = db.execute("SELECT v FROM meta WHERE k=?", (f"x_season:legaseriea:{league}",)).fetchone()
        sid = cached[0].split("|", 1)[1] if cached and cached[0].startswith(name + "|") else None
        if not sid:
            seasons = get(f"{LEGA_API}/competitions/{urllib.parse.quote(competition)}/seasons").get("seasons") or []
            sid = next((s["seasonId"] for s in seasons if s.get("seasonName") == name), None)
            if not sid:
                raise ValueError(f"legaseriea {league}: no season {name}")
            db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"x_season:legaseriea:{league}", f"{name}|{sid}"))
        games = lega_rows(league, get(f"{LEGA_API}/seasons/{urllib.parse.quote(sid)}/matches").get("matches") or [])
        if not games:
            raise ValueError(f"legaseriea {league}: no game read")
        db.execute("DELETE FROM x_matches WHERE source='legaseriea' AND league=?", (league,))
        db.executemany("INSERT INTO x_matches VALUES (?,?,?,?,?,?,?,?,?,?)", games)
        db.commit()
        n += len(games)
    return n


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
        db.executemany("INSERT INTO x_matches VALUES (?,?,?,?,?,?,?,?,?,?)", games)
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"x_fetched:fixturedownload:{league}", str(now)))
        db.commit()
        n += len(games)
    return n


def fetch_wikipedia(db: sqlite3.Connection, now: int | None = None, get=None) -> int:
    """Rugby's second source: the other Wikipedia's page of the edition (rugby.SECOND), once a day."""
    from datetime import datetime, timezone
    from . import rugby
    now = now or int(time.time())
    ensure_schema(db)
    n, nowdt = 0, datetime.fromtimestamp(now, timezone.utc)
    for league in rugby.SECOND:
        there = rugby.pages(rugby.SECOND, league, nowdt)
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"x_fetched:wikipedia:{league}",)).fetchone()
        if not there or (last and now - int(last[0]) < rugby.EVERY):
            continue
        games = rugby.second(league, nowdt, get)
        db.execute("DELETE FROM x_matches WHERE source LIKE '%.wikipedia' AND league=?", (league,))
        db.executemany("INSERT INTO x_matches VALUES (?,?,?,?,?,?,?,?,?,?)", games)
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"x_fetched:wikipedia:{league}", str(now)))
        db.commit()
        n += len(games)
    return n


def _words(name: str) -> set[str]:
    from .classify import normalize
    return {w for w in normalize(name or "").split() if len(w) >= 5}


def compare(first: str, ours: list[tuple], second: str, theirs_rows: list[tuple], now: int) -> dict:
    """ours: (home key, away key, kickoff, status, score home, score away, home name, away name) of the first source;
    theirs_rows: x_matches' (home key, away key, kickoff, score home, score away, home name, away name, timed)."""
    diffs, confirmed, single, games = [], 0, 0, 0
    theirs: dict = {}
    for h, a, k, sh, sa, hn, an, timed in theirs_rows:
        if h and a:
            theirs.setdefault((h, a), []).append((k, sh, sa, timed, hn, an))
        elif abs(k - now) <= AROUND:
            diffs.append({"kind": "club", "game": f"{hn} – {an}", "kickoff": k, "says": {second: "club not in our tables"}})
    used = set()

    def find(h, a, k, hn, an):
        """Their game for ours: the same two clubs; or, for a club of no league of ours that the two sources do
        not write alike (« Vicenza », « L.R. Vicenza »), the same day with one club the same and a word shared."""
        if (h, a) in theirs:
            used.add((h, a))
            return min(theirs[h, a], key=lambda o: abs(o[0] - k))
        for (th, ta), seen in theirs.items():
            for o in seen:
                if abs(o[0] - k) <= 86400 and ((th == h and a.startswith("club:") and ta.startswith("club:") and _words(an) & _words(o[5]))
                                               or (ta == a and h.startswith("club:") and th.startswith("club:") and _words(hn) & _words(o[4]))):
                    used.add((th, ta))
                    return o
        return None

    for h, a, k, status, sh, sa, hn, an in ours:
        other = find(h, a, k, hn, an)  # also out of the window: their game is then not « absent » from ours
        if abs(k - now) > AROUND or status in ("POSTPONED", "CANCELLED", "SUSPENDED"):
            continue
        games += 1
        if other is None:
            single += 1
            diffs.append({"kind": "absent", "game": f"{h} – {a}", "kickoff": k, "says": {first: k, second: None}})
            continue
        confirmed += 1
        if abs(other[0] - k) > (SAME_TIME if other[3] else 86400):
            diffs.append({"kind": "heure", "game": f"{h} – {a}", "kickoff": k, "says": {first: k, second: other[0]}})
        elif status == "FINISHED" and None not in (sh, sa, other[1], other[2]) and (sh, sa) != (other[1], other[2]):
            diffs.append({"kind": "score", "game": f"{h} – {a}", "kickoff": k,
                          "says": {first: f"{sh}-{sa}", second: f"{other[1]}-{other[2]}"}})
    for (h, a), seen in theirs.items():  # a game the second source has and the first has not, in the window
        for k, *_ in seen:
            if (h, a) not in used and abs(k - now) <= AROUND:
                diffs.append({"kind": "absent", "game": f"{h} – {a}", "kickoff": k, "says": {first: None, second: k}})
    return {"games": games, "confirmed": confirmed, "single": single,
            "differences": sorted(diffs, key=lambda d: -d["kickoff"])[:LISTED]}


def report(db: sqlite3.Connection, now: int | None = None) -> dict:
    """league -> {"sources", "games", "confirmed", "single", "differences": [...]}, over the games a week each side
    of now. A difference: {"kind": "absent" | "heure" | "score" | "club", "game", "kickoff", "says": {source: …}}.
    A league whose second source is not read yet has its « sources » only."""
    now = now or int(time.time())
    out: dict = {}
    pairs = [(lg, "uefa.com" if lg in FIXTUREDOWNLOAD_EXT else "football-data.org",
              "ext_matches" if lg in FIXTUREDOWNLOAD_EXT else "fd_matches", "fixturedownload", "fixturedownload.com")
             for lg in (*FIXTUREDOWNLOAD, *FIXTUREDOWNLOAD_EXT)]
    pairs += [(lg, "wikipedia", "ext_matches", "legaseriea", "legaseriea.it") for lg in LEGA]
    from . import rugby
    for lg, by_year in rugby.SECOND.items():  # the first page in one language, the second in the other
        first, second = next(iter(rugby.PAGES[lg].values()))[0], next(iter(by_year.values()))[0]
        pairs.append((lg, f"{first}.wikipedia.org", "ext_matches", f"{second}.wikipedia", f"{second}.wikipedia.org"))
    for league, first, table, source, site in pairs:
        try:
            ours = db.execute(f"SELECT home_key, away_key, kickoff, status, score_home, score_away, home_name, away_name FROM {table} "
                              "WHERE league=? AND home_key IS NOT NULL AND away_key IS NOT NULL", (league,)).fetchall()
            theirs = db.execute("SELECT home_key, away_key, kickoff, score_home, score_away, home_name, away_name, timed "
                                "FROM x_matches WHERE source=? AND league=?", (source, league)).fetchall()
        except sqlite3.OperationalError:  # a table is not there yet
            continue
        if not theirs:
            out[league] = {"sources": [first]}
            continue
        if league in rugby.SECOND:  # a final on neutral ground: the two pages do not name the same side first
            ours = [r if r[0] <= r[1] else (r[1], r[0], r[2], r[3], r[5], r[4], r[7], r[6]) for r in ours]
            theirs = [r if not (r[0] and r[1]) or r[0] <= r[1] else (r[1], r[0], r[2], r[4], r[3], r[6], r[5], r[7])
                      for r in theirs]
        out[league] = {"sources": [first, site], **compare(first, ours, source, theirs, now)}
    return out
