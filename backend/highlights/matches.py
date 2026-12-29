"""Match pages (prototype: Ligue 1): the games from football-data.org, with our videos.

football-data.org gives what YouTube titles can't be trusted for: kick-off time, matchday,
final score. Once an hour the season's games are fetched (one API call per league; free plan:
10 calls a minute) and kept in the crawler's database. Each finished game is then paired with
the videos the classifier filed under the same two teams, published from kick-off to a few
days later, and written as one JSON file per game for docs/site/matches.py to render.
Terms of use: the key stays out of the repository (secret FOOTBALL_DATA_TOKEN) and pages show
"Football data provided by the Football-Data.org API" (the template does).
"""
from __future__ import annotations

import json
import logging
import re
import sqlite3
import time
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from . import cups
from .build import _classified_videos
from .catalog import SOURCES_BY_KEY
from .rounds import fd_round
from .classify import _ALIAS_RE, _ALIASES, _NOT_FOOTBALL, normalize, team_name

log = logging.getLogger(__name__)

API = "https://api.football-data.org/v4"
COMPETITIONS = {"ligue1": "FL1", "epl": "PL", "laliga": "PD", "seriea": "SA", "bundesliga": "BL1",
                "eredivisie": "DED", "ligaportugal": "PPL", "brasileirao": "BSA", "ucl": "CL",
                "championship": "ELC"}  # our league key -> football-data.org competition code
FETCH_EVERY = 3600
# Versions of a game come out from the final whistle to a few days later (weekly round-ups).
VIDEOS_FROM = -3600
VIDEOS_UNTIL = 4 * 86400
# football-data.org names our aliases don't cover: their team id -> our key.
TEAM_OVERRIDES: dict[str, dict[int, str]] = {lg: {} for lg in COMPETITIONS}
CUPS = {"ucl", "uel", "uecl"}  # clubs from every league: keys are "league:KEY", as the classifier gives them

SCHEMA = """
CREATE TABLE IF NOT EXISTS fd_matches (
    id INTEGER PRIMARY KEY,   -- football-data.org match id
    league TEXT NOT NULL,     -- our league key
    kickoff INTEGER NOT NULL,
    matchday INTEGER,
    status TEXT NOT NULL,     -- FINISHED, SCHEDULED, POSTPONED...
    home_id INTEGER, home_name TEXT, home_key TEXT,   -- key: ours, NULL = not recognized
    away_id INTEGER, away_name TEXT, away_key TEXT,
    score_home INTEGER, score_away INTEGER,
    updated INTEGER NOT NULL,
    stage TEXT                -- REGULAR_SEASON, LEAGUE_STAGE, LAST_16...
);
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
-- The table now, from football-data.org (one call per league and hour, when the quota allows).
CREATE TABLE IF NOT EXISTS fd_standings (
    league TEXT NOT NULL, team_key TEXT NOT NULL,
    position INTEGER NOT NULL, points INTEGER NOT NULL, played INTEGER NOT NULL,
    updated INTEGER NOT NULL,
    PRIMARY KEY (league, team_key)
);
-- What the organiser's own API adds to a game (UEFA for the Champions League): stadium, scorers.
-- Each club's home ground, from football-data.org's teams (once a day per league): the stadium of
-- a game is the home club's, unless perimetre/stades.json says otherwise.
-- The games of the competitions football-data.org leaves out, from the organisers' own sites (schedules.py);
-- status and score only for those with match pages (EXT_PAGES).
CREATE TABLE IF NOT EXISTS ext_matches (
    id TEXT PRIMARY KEY,      -- "<league>:<the organiser's match id>"
    league TEXT NOT NULL,
    kickoff INTEGER NOT NULL,
    matchday INTEGER,
    stage TEXT,               -- NULL in a league's regular rounds, else as football-data.org names it
    home_key TEXT, away_key TEXT,
    updated INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS fd_venues (
    team_id INTEGER PRIMARY KEY, league TEXT NOT NULL, venue TEXT, updated INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS org_details (
    fd_id INTEGER PRIMARY KEY, stadium TEXT, city TEXT, scorers TEXT, updated INTEGER NOT NULL
);
"""
# The organiser's API for a competition with match pages: UEFA's competition id.
# The cups football-data.org's free plan leaves out, whole from UEFA (games, scores, stadium, scorers):
# UEFA's competition id. Their games go in fd_matches under -<UEFA's id>, so that no id meets football-data's.
# The Nations League too since 14 Dec 2026 (step 1 of scope's 2026-12-14-pages-match-toutes-competitions.md).
UEFA_GAMES = {"uel": 14, "uecl": 2019, "unl": 2014}
UEFA_DETAILS = {"ucl": 1, **UEFA_GAMES}
# Leagues whose pages come from ext_matches (schedules.py), with the source of their scores (14 Dec 2026, same step).
EXT_PAGES = {"mls": "mlssoccer.com", "saudi": "spl.com.sa", "j1": "j-league.or.jp", "superlig": "tff.org", "idsl": "ileague.id", "scotprem": "fixturedownload.com",
             "nba": "balldontlie.io"}  # the NBA: ux's pages, 16 Dec 2026 (ux/revues/2026-12-16-nba.md)
NATIONAL_CUPS = ("facup", "carabao", "copadelrey", "coppaitalia", "cdf", "pokal")
# The national cups' pages (ux/maquettes/coupes, the user's yes of 19 Dec 2026), from Wikipedia's season pages
# (cups.py): held until the site knows how to show them — step 1 is the feed alone (the user, 19 Dec 2026:
# « oui, publie les coupes »). Opening them: CUP_PAGES = True.
CUP_PAGES = True
if CUP_PAGES:
    EXT_PAGES.update({cup: "wikipedia.org" for cup in NATIONAL_CUPS})
# Games kept, pages not yet (the Nations League was until its rounds were cut by league A to D; opened 14 Dec 2026,
# the user via t1z: « oui, je valide »).
HELD: set[str] = set()
# Every competition with match pages (the install site links them: docs/site/build.py, leagues_with_pages).
ALL = [lg for lg in (*COMPETITIONS, *UEFA_GAMES, *EXT_PAGES) if lg not in HELD]
_UEFA_STATUS = {"FINISHED": "FINISHED", "LIVE": "IN_PLAY", "UPCOMING": "TIMED"}
_UEFA_STAGE = {"league phase": "LEAGUE_STAGE", "knock-out play-off": "PLAYOFFS", "play-offs": "PLAYOFFS",
               "round of 16": "LAST_16", "quarter-finals": "QUARTER_FINALS", "semi-finals": "SEMI_FINALS",
               "final": "FINAL"}
CALLS_PER_RUN = 9  # football-data.org: 10 calls a minute on the free plan


def ensure_schema(db: sqlite3.Connection) -> None:
    from .rounds import move_clubs
    db.executescript(SCHEMA)
    move_clubs(db)
    if "stage" not in {r[1] for r in db.execute("PRAGMA table_info(fd_matches)")}:
        db.execute("ALTER TABLE fd_matches ADD COLUMN stage TEXT")  # added Dec 2026, for the rounds
        db.execute("DELETE FROM meta WHERE k LIKE 'fd_fetched:%'")  # fetch again to fill it
        db.commit()
    cols = {r[1] for r in db.execute("PRAGMA table_info(fd_matches)")}
    if "utc_offset" not in cols:  # added Dec 2026: the stadium's offset from UTC at kick-off, in minutes (UEFA)
        db.execute("ALTER TABLE fd_matches ADD COLUMN utc_offset INTEGER")
        db.commit()
    if "referee" not in cols:  # added Dec 2026, for the match facts
        for c in ("ht_home INTEGER", "ht_away INTEGER", "referee TEXT"):
            db.execute(f"ALTER TABLE fd_matches ADD COLUMN {c}")
        db.execute("DELETE FROM meta WHERE k LIKE 'fd_fetched:%'")
        db.commit()
    ext = {r[1] for r in db.execute("PRAGMA table_info(ext_matches)")}
    if "status" not in ext:  # added 14 Dec 2026, for the pages of EXT_PAGES
        for c in ("status TEXT", "score_home INTEGER", "score_away INTEGER", "home_name TEXT", "away_name TEXT"):
            db.execute(f"ALTER TABLE ext_matches ADD COLUMN {c}")
        db.execute("DELETE FROM meta WHERE k LIKE 'ext_fetched:%'")  # fetch again to fill them
        db.commit()
    if "details" not in ext:  # added 16 Dec 2026: a tennis game's players and sets (schedules.ao_draw), as JSON
        db.execute("ALTER TABLE ext_matches ADD COLUMN details TEXT")
        db.commit()
    # Every game the match pages read: football-data's and UEFA's, then those of EXT_PAGES (a game not over is TIMED).
    db.execute("DROP VIEW IF EXISTS temp.games")
    db.execute(
        "CREATE TEMP VIEW games AS SELECT id, league, kickoff, matchday, status, home_id, home_name, home_key, away_id, "
        "away_name, away_key, score_home, score_away, updated, stage, utc_offset, ht_home, ht_away, referee, NULL AS details "
        "FROM fd_matches UNION ALL SELECT id, league, kickoff, matchday, COALESCE(status, 'TIMED'), NULL, home_name, "
        "home_key, NULL, away_name, away_key, score_home, score_away, updated, stage, NULL, NULL, NULL, NULL, details "
        "FROM ext_matches "
        f"WHERE league IN ({','.join(repr(k) for k in EXT_PAGES)})")


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def team_key(league: str, team: dict) -> str | None:
    """Our key for a football-data.org team, from its names run through the classifier's aliases."""
    if team.get("id") in TEAM_OVERRIDES.get(league, {}):
        return TEAM_OVERRIDES[league][team["id"]]
    for name in (team.get("shortName"), team.get("name")):
        if not name:
            continue
        norm = normalize(name)
        # Longest alias first, as the classifier does: "paris fc" before "paris".
        for m in _ALIAS_RE.finditer(norm):
            if league == "unl":  # national teams: "nations:FRA", as the classifier gives them
                keys = [f"nations:{k}" for lg, k in _ALIASES[m.group(1)] if lg == "nations"]
            elif league in CUPS:
                keys = [f"{lg}:{k}" for lg, k in _ALIASES[m.group(1)]
                        if lg not in _NOT_FOOTBALL and lg != "nations"]
            else:
                keys = [k for lg, k in _ALIASES[m.group(1)] if lg == league]
            if keys:
                return keys[0]
    return None


def fetch(db: sqlite3.Connection, token: str, now: int | None = None) -> int:
    """Refresh fd_matches for each league, at most once an hour. Returns the games stored."""
    now = now or int(time.time())
    ensure_schema(db)
    stored, calls = 0, 0
    for league, code in COMPETITIONS.items():
        # Per league, so a league just added is fetched on the next run.
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"fd_fetched:{league}",)).fetchone()
        if last and now - int(last[0]) < FETCH_EVERY:
            continue
        if calls >= CALLS_PER_RUN:
            break
        calls += 1
        req = urllib.request.Request(f"{API}/competitions/{code}/matches",
                                     headers={"X-Auth-Token": token, "User-Agent": "ralenti-crawler"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
        except urllib.error.HTTPError as exc:
            # The pages are still built from the games already stored; the next run tries again.
            log.warning("football-data %s: %s", code, exc)
            if exc.code == 429:  # over 10 calls a minute: leave the other leagues for later
                break
            continue
        stale: list[str] = []
        for m in data.get("matches", []):
            home, away, full = m["homeTeam"], m["awayTeam"], m["score"]["fullTime"]
            # A game over and scored, given again as not over: an old copy from the API. 13 Dec 2026, 20:01 UTC:
            # Ligue 1's matchday 14 went back to TIMED; at 22:30 and 23:30 other games went back without a TIMED
            # (in play, most likely), and each time their pages left R2 and GitHub Pages for an hour (Googlebot's
            # 404s). The stored result stays until the API gives a final status again (FINISHED, AWARDED).
            if m["status"] not in ("FINISHED", "AWARDED"):
                kept = db.execute("SELECT 1 FROM fd_matches WHERE id=? AND status='FINISHED' AND score_home IS NOT NULL",
                                  (m["id"],)).fetchone()
                if kept:
                    stale.append(m["status"])
                    continue
            half = m["score"].get("halfTime") or {}
            ref = next((r.get("name") for r in m.get("referees") or [] if r.get("type") == "REFEREE"), None)
            hk, ak = team_key(league, home), team_key(league, away)
            for t, k in ((home, hk), (away, ak)):
                if k is None and t.get("name"):
                    log.warning("football-data team not recognized in %s: %s (id %s)",
                                league, t["name"], t.get("id"))
            db.execute(
                "INSERT OR REPLACE INTO fd_matches (id, league, kickoff, matchday, status, home_id, home_name, "
                "home_key, away_id, away_name, away_key, score_home, score_away, updated, stage, "
                "ht_home, ht_away, referee) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (m["id"], league, int(datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00")).timestamp()),
                 m.get("matchday"), m["status"], home.get("id"), home.get("shortName") or home.get("name"), hk,
                 away.get("id"), away.get("shortName") or away.get("name"), ak,
                 full.get("home"), full.get("away"), now, m.get("stage"), half.get("home"), half.get("away"), ref))
            stored += 1
        if stale:
            log.warning("football-data %s: %d finished games given as not over (%s), kept as they were", code,
                        len(stale), ", ".join(sorted(set(stale))))
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"fd_fetched:{league}", str(now)))
        db.commit()
    # The tables, with the calls left this run: games come first, the tables wait for a quieter run.
    for league, code in COMPETITIONS.items():
        if calls >= CALLS_PER_RUN:
            break
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"fd_standings:{league}",)).fetchone()
        if last and now - int(last[0]) < FETCH_EVERY:
            continue
        calls += 1
        try:
            fetch_standings(db, league, code, token, now)
        except urllib.error.HTTPError as exc:
            log.warning("football-data standings %s: %s", code, exc)
            if exc.code == 429:
                break
    # The clubs' grounds, once a day per league, with whatever calls are left.
    for league, code in COMPETITIONS.items():
        if calls >= CALLS_PER_RUN:
            break
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"fd_venues:{league}",)).fetchone()
        if last and now - int(last[0]) < VENUES_EVERY:
            continue
        calls += 1
        try:
            fetch_venues(db, league, code, token, now)
        except urllib.error.HTTPError as exc:
            log.warning("football-data teams %s: %s", code, exc)
            if exc.code == 429:
                break
    return stored


VENUES_EVERY = 86400


def fetch_venues(db: sqlite3.Connection, league: str, code: str, token: str, now: int) -> None:
    req = urllib.request.Request(f"{API}/competitions/{code}/teams",
                                 headers={"X-Auth-Token": token, "User-Agent": "ralenti-crawler"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    for t in data.get("teams", []):
        if t.get("id"):
            db.execute("INSERT OR REPLACE INTO fd_venues VALUES (?,?,?,?)", (t["id"], league, t.get("venue"), now))
    db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"fd_venues:{league}", str(now)))
    db.commit()


# Scope's corrections (perimetre/stades.json): a club's real ground when football-data's name is
# stale, "stade": null for none at all, and games played elsewhere, one by one.
STADES = Path(__file__).resolve().parents[2] / "perimetre" / "stades.json"
_stades: dict | None = None


def stades() -> dict:
    global _stades
    if _stades is None:
        try:
            d = json.loads(STADES.read_text())
        except (OSError, ValueError) as exc:
            log.warning("stades.json: %s", exc)
            d = {}
        _stades = {"clubs": {c["fd_id"]: c for c in d.get("clubs") or [] if c.get("fd_id")},
                   "matchs": {g.get("fd_match_id") or g.get("fd_id"): g for g in d.get("matchs") or []}}
    return _stades


def stadium(db: sqlite3.Connection, g: sqlite3.Row) -> dict | None:
    """The game's ground: the organiser's API (UEFA), then the game in stades.json, then the home
    club in stades.json, then the home club's ground at football-data.org. None when unknown."""
    d = db.execute("SELECT stadium, city FROM org_details WHERE fd_id=?", (g["id"],)).fetchone()
    if d and d["stadium"]:
        return {"name": d["stadium"], "city": d["city"]}
    t = stades()
    for fix in (t["matchs"].get(g["id"]), t["clubs"].get(g["home_id"])):
        if fix is not None:
            return {"name": fix["stade"], "city": fix.get("ville")} if fix.get("stade") else None
    v = db.execute("SELECT venue FROM fd_venues WHERE team_id=?", (g["home_id"],)).fetchone()
    return {"name": v["venue"], "city": None} if v and v["venue"] else None


def fetch_standings(db: sqlite3.Connection, league: str, code: str, token: str, now: int) -> None:
    """The league's whole table now (TOTAL; the Champions League's league phase is one table)."""
    req = urllib.request.Request(f"{API}/competitions/{code}/standings",
                                 headers={"X-Auth-Token": token, "User-Agent": "ralenti-crawler"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    tables = [t for t in data.get("standings", []) if t.get("type") == "TOTAL"]
    if len(tables) != 1:  # groups or none: no single table to quote
        return
    db.execute("DELETE FROM fd_standings WHERE league=?", (league,))
    for row in tables[0]["table"]:
        key = team_key(league, row["team"])
        if key:
            db.execute("INSERT OR REPLACE INTO fd_standings VALUES (?,?,?,?,?,?)",
                       (league, key, row["position"], row["points"], row["playedGames"], now))
    db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"fd_standings:{league}", str(now)))
    db.commit()


def fetch_uefa(db: sqlite3.Connection, now: int | None = None) -> int:
    """The Europa League's and the Conference League's games (league phase and knock-outs, not the
    qualifiers) from UEFA's match API, at most once an hour each, into fd_matches. Returns the games stored."""
    now = now or int(time.time())
    ensure_schema(db)
    stored = 0
    year = datetime.fromtimestamp(now, timezone.utc)
    season = year.year + 1 if year.month >= 7 else year.year
    for league, comp in UEFA_GAMES.items():
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"fd_fetched:{league}",)).fetchone()
        if last and now - int(last[0]) < FETCH_EVERY:
            continue
        offset = 0
        while True:
            url = (f"https://match.uefa.com/v5/matches?competitionId={comp}&seasonYear={season}"
                   f"&limit=200&offset={offset}&order=ASC")
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (ralenti)", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                page = json.load(r)
            for m in page:
                rnd = m.get("round") or {}
                stage = _UEFA_STAGE.get(((rnd.get("metaData") or {}).get("name") or "").lower())
                # The Nations League's play-offs between its leagues are "qualifying" for UEFA, but its own games
                if (rnd.get("phase") == "QUALIFYING" and league != "unl") or not stage:
                    continue
                home, away = m.get("homeTeam") or {}, m.get("awayTeam") or {}
                names = [(t.get("internationalName"), ((t.get("translations") or {}).get("displayName") or {}).get("EN"))
                         for t in (home, away)]
                hk, ak = (team_key(league, {"name": n, "shortName": sn}) for n, sn in names)
                for (n, _), k in zip(names, (hk, ak)):
                    if k is None and n and not (home if n == names[0][0] else away).get("isPlaceHolder"):
                        log.warning("UEFA team not recognized in %s: %s", league, n)
                seq = (m.get("matchday") or {}).get("sequenceNumber")
                status = _UEFA_STATUS.get(m.get("status"), "SCHEDULED")
                score = (m.get("score") or {})
                full = score.get("total") or {}
                pen = score.get("penalty") or {}
                if pen:  # football-data's fullTime: after extra time, without the shoot-out
                    full = {k: (full.get(k) or 0) - (pen.get(k) or 0) for k in ("home", "away")}
                ko = int(datetime.fromisoformat(m["kickOffTime"]["dateTime"].replace("Z", "+00:00")).timestamp())
                off = m["kickOffTime"].get("utcOffsetInHours")
                db.execute(
                    "INSERT OR REPLACE INTO fd_matches (id, league, kickoff, matchday, status, home_id, home_name, "
                    "home_key, away_id, away_name, away_key, score_home, score_away, updated, stage, utc_offset) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (-int(m["id"]), league, ko, int(seq) if seq and stage == "LEAGUE_STAGE" else None, status,
                     None, names[0][1] or names[0][0], hk, None, names[1][1] or names[1][0], ak,
                     full.get("home") if status == "FINISHED" else None,
                     full.get("away") if status == "FINISHED" else None, now, stage,
                     round(off * 60) if isinstance(off, (int, float)) else None))
                stored += 1
            if len(page) < 200:
                break
            offset += 200
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"fd_fetched:{league}", str(now)))
        db.commit()
    return stored


def fetch_details(db: sqlite3.Connection, now: int | None = None) -> int:
    """Stadium and scorers from the organiser's API (UEFA for the Champions League), once an
    hour, matched to football-data's games by kick-off and teams. Returns the games filled."""
    now = now or int(time.time())
    ensure_schema(db)
    filled = 0
    for league, comp in UEFA_DETAILS.items():
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"org_fetched:{league}",)).fetchone()
        if last and now - int(last[0]) < FETCH_EVERY:
            continue
        games = {(g["kickoff"], g["home_key"], g["away_key"]): g["id"] for g in db.execute(
            "SELECT id, kickoff, home_key, away_key FROM fd_matches WHERE league=?", (league,))}
        year = datetime.fromtimestamp(now, timezone.utc)
        season = year.year + 1 if year.month >= 7 else year.year
        offset = 0
        while True:
            url = (f"https://match.uefa.com/v5/matches?competitionId={comp}&seasonYear={season}"
                   f"&limit=200&offset={offset}&order=ASC")
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (ralenti)", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                page = json.load(r)
            for m in page:
                filled += _uefa_details(db, league, m, games, now)
            if len(page) < 200:
                break
            offset += 200
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"org_fetched:{league}", str(now)))
        db.commit()
    return filled


def _uefa_details(db, league: str, m: dict, games: dict, now: int) -> int:
    def key(t: dict) -> str | None:
        return team_key(league, {"name": t.get("internationalName"),
                                 "shortName": ((t.get("translations") or {}).get("displayName") or {}).get("EN")})
    home, away = m.get("homeTeam") or {}, m.get("awayTeam") or {}
    ko = int(datetime.fromisoformat(m["kickOffTime"]["dateTime"].replace("Z", "+00:00")).timestamp())
    hk, ak = key(home), key(away)
    fd_id = next((i for (k, h, a), i in games.items() if abs(k - ko) <= 600 and h == hk and a == ak), None)
    if not fd_id or not hk or not ak:
        return 0
    off = (m.get("kickOffTime") or {}).get("utcOffsetInHours")
    if isinstance(off, (int, float)):
        db.execute("UPDATE fd_matches SET utc_offset=? WHERE id=?", (round(off * 60), fd_id))
    st = m.get("stadium") or {}
    names = (st.get("translations") or {}).get("officialName") or {}
    city = ((st.get("city") or {}).get("translations") or {}).get("name") or {}
    scorers = []
    for g in ((m.get("playerEvents") or {}).get("scorers") or []):
        t = g.get("time") or {}
        if t.get("minute") is None:
            continue
        side = "home" if str(g.get("teamId")) == str(home.get("id")) else "away" if str(g.get("teamId")) == str(away.get("id")) else None
        if side is None:
            continue
        minute = f'{t["minute"]}+{t["injuryMinute"]}' if t.get("injuryMinute") else str(t["minute"])
        scorers.append({"side": side, "name": (g.get("player") or {}).get("internationalName"),
                        "minute": minute, "type": g.get("goalType")})
    db.execute("INSERT OR REPLACE INTO org_details VALUES (?,?,?,?,?)",
               (fd_id, (names.get("FR") or names.get("EN") or "").strip() or None,
                (city.get("FR") or city.get("EN") or "").strip() or None,
                json.dumps(scorers, ensure_ascii=False) if m.get("status") == "FINISHED" else None, now))
    return 1


def _video(r: sqlite3.Row, c) -> dict:
    src = SOURCES_BY_KEY[r["source"]]
    return {
        "id": r["id"], "src": r["source"], "channel": src.name, "official": src.official,
        "title": r["title"], "lang": c.lang, "fmt": c.fmt,
        "dur": r["duration"] or None, "published": r["published"],
        # The channel may refuse the embedded player although the API says yes (Source.embed): the page then
        # links to YouTube (UX, the user 14 Dec 2026). playable() keeps to the API's word: such a video still counts.
        "embed": r["embeddable"] != 0 and src.embed,
        "embeddable": r["embeddable"] != 0,
        "region": json.loads(r["region"]) if r["region"] else None,
        # What the page dates its countries with: since when YouTube's answer is what it is (crawl._since), so that
        # a recheck that changes nothing does not rewrite the page.
        "region_checked": ("region_since" in r.keys() and r["region_since"]) or r["region_checked"],
        "views": r["views"],  # the team pages' clubs row ranks the clubs by them
    }


def playable(v: dict) -> bool:
    """Still there (the API gave it a duration), embeddable, and not blocked in every country."""
    return bool(v["dur"]) and v.get("embeddable", v["embed"]) and (v["region"] or {}).get("allowed") != []


def round_of(g: sqlite3.Row) -> tuple:
    """(season, stage, matchday, tier): a league's matchday, a cup's stage (a tie's two legs are one round); the
    Nations League's matchdays one per league, A to D (tier_of)."""
    d = datetime.fromtimestamp(g["kickoff"], timezone.utc)
    season = d.year if g["league"] in ("brasileirao", "mls") or d.month >= 7 else d.year - 1  # calendar-year seasons
    stage = g["stage"] or "REGULAR_SEASON"
    md = g["matchday"] if stage in ("REGULAR_SEASON", "LEAGUE_STAGE") else None
    tiered = md and g["league"] in TIERED
    return season, stage, md, tier_of(g["league"], g["stage"], g["home_key"], g["away_key"]) if tiered else None


# Leagues whose matchdays are cut by tier (the user to scope, 14 Dec 2026: « oui, découpe par ligue »): a Nations
# League matchday is four rounds, League A to D, each listed whole or not at all.
TIERED = {"unl"}


def tier_of(league: str, stage: str | None, home: str | None, away: str | None) -> str | None:
    if league not in TIERED or stage != "LEAGUE_STAGE":
        return None
    from .calendars import tier
    return tier(league, [k for k in (home, away) if k])


def tier_sizes(db: sqlite3.Connection) -> dict[tuple, int]:
    """(league, matchday, tier) -> games in that round, for the pages to know when it is whole."""
    sizes: dict[tuple, int] = {}
    for g in db.execute("SELECT league, stage, matchday, home_key, away_key FROM games WHERE league IN (%s) "
                        "AND stage='LEAGUE_STAGE' AND matchday IS NOT NULL" % ",".join("?" * len(TIERED)),
                        tuple(TIERED)):
        k = (g["league"], g["matchday"], tier_of(g["league"], g["stage"], g["home_key"], g["away_key"]))
        sizes[k] = sizes.get(k, 0) + 1
    return sizes


def kept_rounds(per_game: list[tuple[sqlite3.Row, list[dict]]], now: int) -> set[tuple[str, tuple]]:
    """The rounds whose pages stay (the user, 11 Dec 2026, scope's perimetre/propositions/2026-12-11-
    duree-pages-match.md): from the latest round played back, a round stays while one of its games
    still has a playable video; the first round without one ends the chain, the older ones go even
    with videos left. Only the latest season. A round whose videos may still come (a game less than
    VIDEOS_UNTIL ago) has no page yet but does not end the chain."""
    # league -> round -> [kickoffs, playable video]; a round's place in time is its median kickoff, so that
    # a game put off to weeks later does not move its round
    rounds: dict[tuple, dict[tuple, list]] = {}
    for g, videos in per_game:
        k = round_of(g)
        # one chain per league, and per tier where matchdays are cut by tier (the Nations League's A to D)
        r = rounds.setdefault((g["league"], k[3]), {}).setdefault(k, [[], False])
        r[0].append(g["kickoff"])
        r[1] = r[1] or any(playable(v) for v in videos)
    keep = set()
    for (league, _), rs in rounds.items():
        season = max(k[0] for k in rs)
        when = {k: sorted(v[0])[len(v[0]) // 2] for k, v in rs.items()}
        for k in sorted((k for k in rs if k[0] == season), key=when.get, reverse=True):
            if rs[k][1]:
                keep.add((league, k))
            elif now - max(rs[k][0]) > VIDEOS_UNTIL:
                break
    return keep


def build_pages(db: sqlite3.Connection, now: int | None = None) -> dict[str, list[dict]]:
    """league -> match pages (finished games with at least one video), newest first."""
    now = now or int(time.time())
    ensure_schema(db)
    games = db.execute(
        "SELECT * FROM games WHERE status='FINISHED' AND home_key IS NOT NULL "
        "AND away_key IS NOT NULL ORDER BY kickoff DESC").fetchall()
    if not games:
        return {}
    sizes = tier_sizes(db)
    since = min(g["kickoff"] for g in games) + VIDEOS_FROM
    # (league, team pair) -> [(published, video)]
    by_pair: dict[tuple, list[tuple[int, dict]]] = {}
    for r, c in _classified_videos(db, since):
        if c.league in ALL:
            by_pair.setdefault((c.league, frozenset(c.teams)), []).append((r["published"], _video(r, c)))
    per_game = [(g, [v for t, v in by_pair.get((g["league"], frozenset((g["home_key"], g["away_key"]))), [])
                     if g["kickoff"] + VIDEOS_FROM <= t <= g["kickoff"] + VIDEOS_UNTIL]) for g in games]
    keep = kept_rounds(per_game, now)
    # The crawler checks these videos again every week, whatever their age (crawl.enrich).
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    db.execute("INSERT OR REPLACE INTO meta VALUES ('kept_videos', ?)", (json.dumps(sorted(
        {v["id"] for g, vs in per_game if (g["league"], round_of(g)) in keep for v in vs if v["dur"]})),))
    db.commit()
    pages: dict[str, list[dict]] = {}
    for g, videos in per_game:
        league = g["league"]
        if not videos or (league, round_of(g)) not in keep:
            continue
        day = datetime.fromtimestamp(g["kickoff"], timezone.utc)

        def team(key: str) -> dict:
            name = team_name(league, key)
            return {"key": key, "name": name, "slug": slugify(name)}

        home, away = team(g["home_key"]), team(g["away_key"])
        facts = _facts(db, g)
        pages.setdefault(league, []).append({**facts,
            "slug": f"{day:%Y-%m-%d}-{home['slug']}-{away['slug']}",
            "league": league, "fd_id": g["id"], "status": g["status"],
            "date": f"{day:%Y-%m-%dT%H:%M:%SZ}", "matchday": g["matchday"],
            "round": page_round(league, g, sizes),
            "home": home, "away": away, "utc_offset": g["utc_offset"],
            "score": {"home": g["score_home"], "away": g["score_away"],
                      "source": EXT_PAGES.get(league) or ("uefa.com" if league in UEFA_GAMES else "football-data.org")},
            "videos": sorted(videos, key=lambda v: v["published"]),
            "checked": now,
        })
    return pages


def _facts(db: sqlite3.Connection, g: sqlite3.Row) -> dict:
    """A finished game's sure facts, each only when its source has it: half-time score and
    referee (football-data.org), stadium and scorers (the organiser), and each team's rank and
    points just after this game (only while the table has counted exactly the games up to it)."""
    out: dict = {}
    if "details" in g.keys() and g["details"]:  # the NBA (balldontlie): points by quarter then overtime, home first; the NBA Cup's stage
        d = json.loads(g["details"])
        if d.get("q"):
            out["quarters"] = {"home": d["q"][0], "away": d["q"][1]}
        if d.get("cup"):
            out["cup"] = d["cup"]
        if g["league"] in NATIONAL_CUPS:  # the shoot-out, extra time, who went through, each club's division, the leg
            out["tie"] = {k: d[k] for k in ("pens", "aet", "won", "tiers", "levels", "leg", "agg") if d.get(k) is not None}
    if g["ht_home"] is not None and g["ht_away"] is not None:
        out["halftime"] = {"home": g["ht_home"], "away": g["ht_away"]}
    if g["referee"]:
        out["referee"] = g["referee"]
    st = stadium(db, g)
    if st:
        out["stadium"] = st
    d = db.execute("SELECT * FROM org_details WHERE fd_id=?", (g["id"],)).fetchone()
    if d:
        if d["scorers"]:
            sc = json.loads(d["scorers"])
            # Only when they add up to the final score: a missing goal would make the list wrong.
            if (sum(1 for x in sc if x["side"] == "home"), sum(1 for x in sc if x["side"] == "away")) == (g["score_home"], g["score_away"]):
                out["scorers"] = sc
    table = {}
    for side in ("home", "away"):
        key = g[f"{side}_key"]
        row = db.execute("SELECT * FROM fd_standings WHERE league=? AND team_key=?", (g["league"], key)).fetchone()
        if not row:
            continue
        played = db.execute(
            "SELECT COUNT(*) FROM games WHERE league=? AND status='FINISHED' AND kickoff<=? "
            "AND COALESCE(stage, 'REGULAR_SEASON') IN ('REGULAR_SEASON', 'LEAGUE_STAGE') "
            "AND (home_key=? OR away_key=?)", (g["league"], g["kickoff"], key, key)).fetchone()[0]
        later = db.execute(
            "SELECT COUNT(*) FROM games WHERE league=? AND status='FINISHED' AND kickoff>? "
            "AND COALESCE(stage, 'REGULAR_SEASON') IN ('REGULAR_SEASON', 'LEAGUE_STAGE') "
            "AND (home_key=? OR away_key=?)", (g["league"], g["kickoff"], key, key)).fetchone()[0]
        if not later and played == row["played"]:
            table[side] = {"position": row["position"], "points": row["points"]}
    if len(table) == 2 and (g["stage"] or "REGULAR_SEASON") in ("REGULAR_SEASON", "LEAGUE_STAGE"):
        out["table"] = table
    return out


PLAYING = ("SCHEDULED", "TIMED", "IN_PLAY", "PAUSED")
# The MLS playoffs' rounds as the pages already name them, by the teams left (16, 8, 4, 2); the feed keeps the MLS's.
MLS_STAGES = {"PLAY_IN": "PLAYOFFS", "FIRST_ROUND": "LAST_16", "CONF_SEMIS": "QUARTER_FINALS",
              "CONF_FINALS": "SEMI_FINALS"}


# Leagues whose season ends in playoffs (UX, 14 Dec 2026: « Saison terminée » only once the last game is played): once
# no numbered round is left, the stage to come is their current round (the MLS Cup: « Finale · 19 déc. »).
PLAYOFFS_AFTER = {"mls", "unl"}  # the Nations League: its play-offs and quarter-finals in March


def page_round(league: str, g: sqlite3.Row, sizes: dict[tuple, int] | None = None) -> dict | None:
    """The round as the pages read it: the MLS playoffs named as the other cups', the Nations League's
    matchday with its tier and its number of games ({"stage": "LEAGUE_STAGE", "md": 6, "tier": "A", "of": 9})."""
    stage, md = g["stage"], g["matchday"]
    if league == "nba":  # the night (schedules.nba_night), the NBA Cup's stage, a playoff game
        d = json.loads(g["details"]) if "details" in g.keys() and g["details"] else {}
        return {"night": md, **({"cup": d["cup"]} if d.get("cup") else {}),
                **({"post": True} if d.get("post") or stage == "PLAYOFFS" else {})} if md else None
    r = fd_round(MLS_STAGES.get(stage, stage) if league == "mls" else stage, md)
    t = tier_of(league, stage, g["home_key"], g["away_key"]) if md else None
    if r and t:
        r = {**r, "tier": t, "of": (sizes or {}).get((league, md, t))}
    return r


ROUND_SPAN = 4 * 86400  # a game later than this after its round's usual day was put off (the site's `moved`)


def current_rounds(db: sqlite3.Connection, now: int | None = None) -> dict[str, list[dict]]:
    """league -> every game of the round being played, or of the next one when the last is over.

    The league pages show it whole: games played with their page or "résumé bientôt", the others
    with their date. Rounds by number only (league stages); a postponed game is no round of its own."""
    now = now or int(time.time())
    ensure_schema(db)
    sizes = tier_sizes(db)
    out: dict[str, list[dict]] = {}
    for league in ALL:
        if league == "nba":  # no round but the night (schedules.nba_night): the next one with a game to come
            nxt = db.execute(f"SELECT matchday FROM games WHERE league='nba' AND matchday IS NOT NULL AND status IN "
                             f"({','.join('?' * len(PLAYING))}) AND kickoff > ? ORDER BY kickoff LIMIT 1",
                             (*PLAYING, now - 3 * 3600)).fetchone()
            if nxt:
                rows = db.execute("SELECT * FROM games WHERE league='nba' AND matchday=? ORDER BY kickoff, home_name",
                                  (nxt["matchday"],)).fetchall()
                out[league] = [_game(league, g, sizes) for g in rows]
            continue
        stages = "AND COALESCE(stage, 'REGULAR_SEASON') IN ('REGULAR_SEASON', 'LEAGUE_STAGE')"
        # The round most played in the last ten days (a game put off to a later date keeps its old
        # round: one such game tonight is not the round of the week), while it has games to come;
        # else the one after. After a break, the round of the next game.
        last = db.execute(f"SELECT matchday, stage FROM games WHERE league=? AND matchday IS NOT NULL "
                          f"AND status IN ('FINISHED', 'IN_PLAY', 'PAUSED') AND kickoff >= ? {stages} "
                          "GROUP BY matchday ORDER BY COUNT(*) DESC, matchday DESC LIMIT 1",
                          (league, now - 10 * 86400)).fetchone() or db.execute(
            f"SELECT matchday, stage FROM games WHERE league=? AND matchday IS NOT NULL AND status IN "
            f"({','.join('?' * len(PLAYING))}) AND kickoff >= ? {stages} ORDER BY kickoff LIMIT 1",
            (league, *PLAYING, now)).fetchone()
        if not last:
            if league in PLAYOFFS_AFTER:  # the regular season over, its playoffs still on: their next stage
                nxt = db.execute(f"SELECT stage FROM games WHERE league=? AND stage IS NOT NULL AND status IN "
                                 f"({','.join('?' * len(PLAYING))}) AND kickoff > ? ORDER BY kickoff LIMIT 1",
                                 (league, *PLAYING, now - 3 * 3600)).fetchone()
                if nxt:
                    rows = db.execute("SELECT * FROM games WHERE league=? AND stage=? AND kickoff >= ? "
                                      "ORDER BY kickoff, home_name", (league, nxt["stage"], now - 30 * 86400)).fetchall()
                    out[league] = [_game(league, g, sizes) for g in rows]
            continue
        # Played out, the round stays the current one until the end of its last game's day (the user, 27 Dec 2026:
        # on a Saturday with games left on Sunday and Monday the round is « en cours »; UX, 29 Dec 2026: closed
        # from the day after its last game, not a day later); then it is closed, whatever it still misses. A game put off
        # far from the others (ROUND_SPAN after the round's usual day) holds nothing: it is late, of a closed round.
        ks = sorted(r["kickoff"] for r in db.execute(
            f"SELECT kickoff FROM games WHERE league=? AND matchday=? {stages}", (league, last["matchday"])))
        usual = [k for k in ks if k - ks[len(ks) // 2] <= ROUND_SPAN]
        held = bool(usual) and now < (usual[-1] // 86400 + 1) * 86400
        # ... unless the next round has kicked off (two rounds a week): it is the one being played.
        held = held and not db.execute(f"SELECT 1 FROM games WHERE league=? AND matchday=? AND kickoff <= ? {stages} "
                                       "LIMIT 1", (league, last["matchday"] + 1, now)).fetchone()
        # A game is left while football-data says so, unless it kicked off over 3 h ago: its status
        # can lag for hours (Wednesday's Champions League games still TIMED on Thursday night).
        left = db.execute(f"SELECT COUNT(*) FROM games WHERE league=? AND matchday=? AND status IN "
                          f"({','.join('?' * len(PLAYING))}) AND kickoff > ? AND kickoff <= ? {stages}",
                          (league, last["matchday"], *PLAYING, now - 3 * 3600,
                           (usual[-1] if usual else now))).fetchone()[0]
        md = last["matchday"] if left or held else last["matchday"] + 1
        nxt = db.execute(f"SELECT matchday, stage FROM games WHERE league=? AND matchday=? {stages} LIMIT 1",
                         (league, md)).fetchone()
        if not nxt:
            continue
        rows = db.execute("SELECT * FROM games WHERE league=? AND matchday=? AND COALESCE(stage, '')=COALESCE(?, '') "
                          "ORDER BY kickoff, home_name", (league, nxt["matchday"], nxt["stage"])).fetchall()
        out[league] = [_game(league, g, sizes) for g in rows]
    return out


def upcoming_rounds(db: sqlite3.Connection, current: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """league -> the games of the round after the current one, for each team's next game: a round played out
    stays the current one until the day after (current_rounds), and its clubs' next game is in the one after
    (forge, 27 Dec 2026: Charlton and Derby lost their team page while the J23 was held)."""
    sizes = tier_sizes(db)
    out: dict[str, list[dict]] = {}
    for league, games in current.items():
        md = games[0].get("matchday") if games else None
        if league == "nba" or not isinstance(md, int):  # the NBA's nights are no rounds
            continue
        rows = db.execute("SELECT * FROM games WHERE league=? AND matchday=? AND COALESCE(stage, 'REGULAR_SEASON') "
                          "IN ('REGULAR_SEASON', 'LEAGUE_STAGE') ORDER BY kickoff, home_name", (league, md + 1)).fetchall()
        if rows:
            out[league] = [_game(league, g, sizes) for g in rows]
    return out


def _game(league: str, g: sqlite3.Row, sizes: dict[tuple, int] | None = None) -> dict:
    """A football-data game as the league pages read it (current.json, schedule.json)."""
    def team(key: str | None, fd_name: str) -> dict:
        name = team_name(league, key) if key else fd_name
        return {"key": key or "", "name": name, "slug": slugify(name)}

    day = datetime.fromtimestamp(g["kickoff"], timezone.utc)
    home, away = team(g["home_key"], g["home_name"]), team(g["away_key"], g["away_name"])
    return {
        "slug": f"{day:%Y-%m-%d}-{home['slug']}-{away['slug']}",
        "date": f"{day:%Y-%m-%dT%H:%M:%SZ}", "status": g["status"], "matchday": g["matchday"],
        "round": page_round(league, g, sizes), "home": home, "away": away, "utc_offset": g["utc_offset"],
        "score": {"home": g["score_home"], "away": g["score_away"]} if g["status"] == "FINISHED" else None,
    }


def schedules(db: sqlite3.Connection, current: dict[str, list[dict]], now: int | None = None) -> dict[str, list[dict]]:
    """league -> every game of this season's rounds before the current one (all of them once the season is
    over), so that a league page shows a played round whole even when a game of it has no page yet
    ("résumé bientôt") or no video any more (its score only)."""
    from .rounds import season_start
    now = now or int(time.time())
    sizes = tier_sizes(db)
    out: dict[str, list[dict]] = {}
    for league in ALL:
        games = current.get(league)
        md = games[0].get("matchday") if games else None
        if games and not md and league not in PLAYOFFS_AFTER:
            continue
        md = md or 10 ** 6  # no round to come (the season is over): every round played
        start = season_start(league, datetime.fromtimestamp(now, timezone.utc))
        rows = db.execute("SELECT * FROM games WHERE league=? AND matchday < ? AND kickoff >= ? "
                          "AND COALESCE(stage, 'REGULAR_SEASON') IN ('REGULAR_SEASON', 'LEAGUE_STAGE') "
                          "ORDER BY kickoff, home_name", (league, md, start)).fetchall()
        out[league] = [_game(league, g, sizes) for g in rows]
    return out


def cup_ties(db: sqlite3.Connection) -> dict[str, list[dict]]:
    """cup -> every tie of its season on Wikipedia's page, in the page's order: the cup's page shows its rounds
    and its final bracket from them. A side not decided yet has its text (« Lens or Nice ») and no key."""
    ensure_schema(db)
    out: dict[str, list[dict]] = {}
    for g in db.execute("SELECT * FROM ext_matches WHERE league IN (%s) ORDER BY kickoff, id" % ",".join("?" * len(NATIONAL_CUPS)),
                        NATIONAL_CUPS):
        league = g["league"]
        if cups.early(g["stage"]) and (g["home_key"] or "club:").startswith("club:") and (g["away_key"] or "club:").startswith("club:"):
            continue  # the early rounds: only the ties of a club of our leagues (cups.index)
        d = json.loads(g["details"]) if g["details"] else {}
        day = datetime.fromtimestamp(g["kickoff"], timezone.utc) if g["kickoff"] else None

        def team(key: str | None, text: str, i: int) -> dict:
            name = team_name(league, key) if key else text
            return {"key": key or "", "name": name, "slug": slugify(name) if key else "",
                    **({"tier": d["tiers"][i]} if d.get("tiers") and d["tiers"][i] else {}),
                    **({"level": d["levels"][i]} if d.get("levels") and d["levels"][i] else {})}

        home, away = team(g["home_key"], g["home_name"], 0), team(g["away_key"], g["away_name"], 1)
        out.setdefault(league, []).append({
            "stage": g["stage"], "date": f"{day:%Y-%m-%dT%H:%M:%SZ}" if day else None, "timed": bool(d.get("timed")),
            "slug": f"{day:%Y-%m-%d}-{home['slug']}-{away['slug']}" if day and home["slug"] and away["slug"] else "",
            "status": g["status"] or "TIMED", "home": home, "away": away,
            "score": {"home": g["score_home"], "away": g["score_away"]} if g["status"] == "FINISHED" else None,
            **{k: d[k] for k in ("pens", "aet", "won", "leg", "agg") if d.get(k) is not None},
        })
    return out


MMA_PAGES = True  # the MMA leagues' pages of Explorer: opened with their publication


def mma_nights(db: sqlite3.Connection, now: int | None = None) -> dict[str, list[dict]]:
    """league -> its nights, newest first, for the pages of Explorer: {"slug", "name" (« UFC 335 »), "full" (the
    whole bill, « UFC Fight Night: Adesanya vs. Kopylov »), "date", "venue", "city", "videos" (of the whole night),
    "bouts": [{"slug", "order" (1: the main event), "card", "weight", "women", "title", "a", "b" (the bill's
    order, see mma.games), "result": {"won": "a" | "b" | None, "how", "round", "time"}, "videos"}]}. Every bout
    of the card is there, with or without a video; a night to come has no result."""
    from . import mma
    now = now or int(time.time())
    try:
        rows = db.execute("SELECT id, league, kickoff, home_name, away_name, details FROM ext_matches WHERE league IN (%s)"
                          % ",".join("?" * len(mma.LEAGUES)), list(mma.LEAGUES)).fetchall()
    except sqlite3.OperationalError:
        return {}
    videos: dict[str, list[tuple[dict, tuple]]] = {}
    since = min((r["kickoff"] for r in rows), default=now)
    for r, c in _classified_videos(db, since):
        if c.league in mma.LEAGUES and c.fixture:
            videos.setdefault(f"{c.league}:{c.fixture[0].split(':', 1)[-1]}", []).append((_video(r, c), tuple(c.teams or ())))
    nights: dict[tuple, dict] = {}
    bouts: dict[tuple, list[dict]] = {}
    for r in rows:
        d = json.loads(r["details"] or "{}")
        day = datetime.fromtimestamp(r["kickoff"], timezone.utc)
        got = sorted(videos.get(r["id"], []), key=lambda x: x[0]["published"])
        if "order" not in d:
            n = d.get("night") or {}
            nights[(r["league"], r["id"].split(":", 1)[1])] = {
                "slug": f"{day:%Y-%m-%d}-{slugify(n.get('name', ''))}", "name": n.get("name"), "full": n.get("full"),
                "date": f"{day:%Y-%m-%dT%H:%M:%SZ}", "venue": n.get("venue"), "city": n.get("city"),
                "videos": [v for v, _ in got], "bouts": []}
            continue
        a, b = r["home_name"], r["away_name"]
        # The bill's order, as the feed's: the league's own title, the bill kept from before the night, most titles.
        official = [t for v, t in got if v["official"] and len(t) == 2]
        order = official[0] if official else tuple(d["bill"]) if d.get("bill") else None
        if order is None and got:
            pairs = [t for _, t in got if len(t) == 2]
            order = max(set(pairs), key=pairs.count) if pairs else None
        first, second = (b, a) if order and mma.norm(order[0]) == mma.norm(b) else (a, b)
        res = d.get("result")
        bout = {"slug": f"{slugify(mma.surname(first))}-{slugify(mma.surname(second))}", "order": d["order"],
                "card": d.get("card"), "weight": d.get("weight"), "women": bool(d.get("women")), "title": bool(d.get("title")),
                "a": first, "b": second, "videos": [v for v, _ in got]}
        if res:
            bout["result"] = {"won": None if res.get("won") is None else ("a" if first == a else "b"), "how": res.get("how"),
                              **{k: res[k] for k in ("round", "time") if res.get(k)}}
        bouts.setdefault((r["league"], d["night"]["id"]), []).append(bout)
    out: dict[str, list[dict]] = {}
    for (league, eid), n in nights.items():
        n["bouts"] = sorted(bouts.get((league, eid), []), key=lambda x: x["order"])
        seen: dict[str, int] = {}
        for x in n["bouts"]:  # two bouts of one night between namesakes: « silva-silva », « silva-silva-2 »
            seen[x["slug"]] = seen.get(x["slug"], 0) + 1
            if seen[x["slug"]] > 1:
                x["slug"] += f"-{seen[x['slug']]}"
        if n["name"]:
            out.setdefault(league, []).append(n)
    for ns in out.values():
        ns.sort(key=lambda n: n["date"], reverse=True)
    return {lg: ns for lg, ns in out.items() if any(n["videos"] or any(x["videos"] for x in n["bouts"]) for n in ns)}


def write_mma(nights: dict[str, list[dict]], out: str | Path) -> None:
    """out/<league>/mma.json (see mma_nights)."""
    for league, ns in nights.items():
        d = Path(out) / league
        d.mkdir(parents=True, exist_ok=True)
        (d / "mma.json").write_text(json.dumps({"checked": int(time.time()), "nights": ns}, ensure_ascii=False, indent=1))


def write_cups(ties: dict[str, list[dict]], out: str | Path) -> None:
    """out/<cup>/cup.json (see cup_ties)."""
    for league, games in ties.items():
        d = Path(out) / league
        d.mkdir(parents=True, exist_ok=True)
        (d / "cup.json").write_text(json.dumps(games, ensure_ascii=False, indent=1))


def write_current(current: dict[str, list[dict]], out: str | Path,
                  schedule: dict[str, list[dict]] | None = None,
                  upcoming: dict[str, list[dict]] | None = None) -> None:
    """out/<league>/current.json: the round being played (see current_rounds); schedule.json: the
    rounds before it (see schedules)."""
    for league, games in current.items():
        d = Path(out) / league
        d.mkdir(parents=True, exist_ok=True)
        (d / "current.json").write_text(json.dumps(games, ensure_ascii=False, indent=1))
    for league, games in (schedule or {}).items():
        d = Path(out) / league
        d.mkdir(parents=True, exist_ok=True)
        (d / "schedule.json").write_text(json.dumps(games, ensure_ascii=False, indent=1))
    for league, games in (upcoming or {}).items():  # the round after (upcoming_rounds)
        d = Path(out) / league
        d.mkdir(parents=True, exist_ok=True)
        (d / "upcoming.json").write_text(json.dumps(games, ensure_ascii=False, indent=1))


def write_pages(pages: dict[str, list[dict]], out: str | Path) -> int:
    """out/<league>/<slug>.json + out/<league>/index.json. Returns the pages written."""
    out = Path(out)
    n = 0
    for league, items in pages.items():
        d = out / league
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.json"):  # a game whose videos all vanished loses its page
            if old.name in ("current.json", "schedule.json", "upcoming.json", "cup.json", "mma.json"):
                continue
            old.unlink()
        for p in items:
            (d / f"{p['slug']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1))
            n += 1
        index = [{"slug": p["slug"], "date": p["date"], "round": p["round"], "home": p["home"], "away": p["away"],
                  "score": p["score"], "n_videos": len(p["videos"])} for p in items]
        (d / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1))
    return n
