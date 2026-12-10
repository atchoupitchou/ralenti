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

from .build import _classified_videos
from .catalog import SOURCES_BY_KEY
from .rounds import fd_round
from .classify import _ALIAS_RE, _ALIASES, _NOT_FOOTBALL, normalize, team_name

log = logging.getLogger(__name__)

API = "https://api.football-data.org/v4"
COMPETITIONS = {"ligue1": "FL1", "epl": "PL", "laliga": "PD", "seriea": "SA", "bundesliga": "BL1",
                "eredivisie": "DED", "ligaportugal": "PPL", "brasileirao": "BSA", "ucl": "CL"}  # our league key -> football-data.org competition code
FETCH_EVERY = 3600
# Versions of a game come out from the final whistle to a few days later (weekly round-ups).
VIDEOS_FROM = -3600
VIDEOS_UNTIL = 4 * 86400
# football-data.org names our aliases don't cover: their team id -> our key.
TEAM_OVERRIDES: dict[str, dict[int, str]] = {lg: {} for lg in COMPETITIONS}
CUPS = {"ucl"}  # clubs from every league: keys are "league:KEY", as the classifier gives them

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
"""


def ensure_schema(db: sqlite3.Connection) -> None:
    from .rounds import move_clubs
    db.executescript(SCHEMA)
    move_clubs(db)
    if "stage" not in {r[1] for r in db.execute("PRAGMA table_info(fd_matches)")}:
        db.execute("ALTER TABLE fd_matches ADD COLUMN stage TEXT")  # added Dec 2026, for the rounds
        db.execute("DELETE FROM meta WHERE k LIKE 'fd_fetched:%'")  # fetch again to fill it
        db.commit()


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
            if league in CUPS:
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
    stored = 0
    for league, code in COMPETITIONS.items():
        # Per league, so a league just added is fetched on the next run.
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"fd_fetched:{league}",)).fetchone()
        if last and now - int(last[0]) < FETCH_EVERY:
            continue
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
        for m in data.get("matches", []):
            home, away, full = m["homeTeam"], m["awayTeam"], m["score"]["fullTime"]
            hk, ak = team_key(league, home), team_key(league, away)
            for t, k in ((home, hk), (away, ak)):
                if k is None and t.get("name"):
                    log.warning("football-data team not recognized in %s: %s (id %s)",
                                league, t["name"], t.get("id"))
            db.execute(
                "INSERT OR REPLACE INTO fd_matches (id, league, kickoff, matchday, status, home_id, home_name, "
                "home_key, away_id, away_name, away_key, score_home, score_away, updated, stage) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (m["id"], league, int(datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00")).timestamp()),
                 m.get("matchday"), m["status"], home.get("id"), home.get("shortName") or home.get("name"), hk,
                 away.get("id"), away.get("shortName") or away.get("name"), ak,
                 full.get("home"), full.get("away"), now, m.get("stage")))
            stored += 1
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"fd_fetched:{league}", str(now)))
        db.commit()
    return stored


def _video(r: sqlite3.Row, c) -> dict:
    src = SOURCES_BY_KEY[r["source"]]
    return {
        "id": r["id"], "src": r["source"], "channel": src.name, "official": src.official,
        "title": r["title"], "lang": c.lang, "fmt": c.fmt,
        "dur": r["duration"] or None, "published": r["published"],
        "embed": r["embeddable"] != 0,
        "region": json.loads(r["region"]) if r["region"] else None,
        "region_checked": r["region_checked"],
    }


def build_pages(db: sqlite3.Connection, now: int | None = None) -> dict[str, list[dict]]:
    """league -> match pages (finished games with at least one video), newest first."""
    now = now or int(time.time())
    ensure_schema(db)
    games = db.execute(
        "SELECT * FROM fd_matches WHERE status='FINISHED' AND home_key IS NOT NULL "
        "AND away_key IS NOT NULL ORDER BY kickoff DESC").fetchall()
    if not games:
        return {}
    since = min(g["kickoff"] for g in games) + VIDEOS_FROM
    # (league, team pair) -> [(published, video)]
    by_pair: dict[tuple, list[tuple[int, dict]]] = {}
    for r, c in _classified_videos(db, since):
        if c.league in COMPETITIONS:
            by_pair.setdefault((c.league, frozenset(c.teams)), []).append((r["published"], _video(r, c)))
    pages: dict[str, list[dict]] = {}
    for g in games:
        league = g["league"]
        videos = [v for t, v in by_pair.get((league, frozenset((g["home_key"], g["away_key"]))), [])
                  if g["kickoff"] + VIDEOS_FROM <= t <= g["kickoff"] + VIDEOS_UNTIL]
        if not videos:
            continue
        day = datetime.fromtimestamp(g["kickoff"], timezone.utc)

        def team(key: str) -> dict:
            name = team_name(league, key)
            return {"key": key, "name": name, "slug": slugify(name)}

        home, away = team(g["home_key"]), team(g["away_key"])
        pages.setdefault(league, []).append({
            "slug": f"{day:%Y-%m-%d}-{home['slug']}-{away['slug']}",
            "league": league, "fd_id": g["id"], "status": g["status"],
            "date": f"{day:%Y-%m-%dT%H:%M:%SZ}", "matchday": g["matchday"],
            "round": fd_round(g["stage"], g["matchday"]),
            "home": home, "away": away,
            "score": {"home": g["score_home"], "away": g["score_away"], "source": "football-data.org"},
            "videos": sorted(videos, key=lambda v: v["published"]),
            "checked": now,
        })
    return pages


PLAYING = ("SCHEDULED", "TIMED", "IN_PLAY", "PAUSED")


def current_rounds(db: sqlite3.Connection, now: int | None = None) -> dict[str, list[dict]]:
    """league -> every game of the round being played, or of the next one when the last is over.

    The league pages show it whole: games played with their page or "résumé bientôt", the others
    with their date. Rounds by number only (league stages); a postponed game is no round of its own."""
    now = now or int(time.time())
    ensure_schema(db)
    out: dict[str, list[dict]] = {}
    for league in COMPETITIONS:
        stages = "AND COALESCE(stage, 'REGULAR_SEASON') IN ('REGULAR_SEASON', 'LEAGUE_STAGE')"
        # The round most played in the last ten days (a game put off to a later date keeps its old
        # round: one such game tonight is not the round of the week), while it has games to come;
        # else the one after. After a break, the round of the next game.
        last = db.execute(f"SELECT matchday, stage FROM fd_matches WHERE league=? AND matchday IS NOT NULL "
                          f"AND status IN ('FINISHED', 'IN_PLAY', 'PAUSED') AND kickoff >= ? {stages} "
                          "GROUP BY matchday ORDER BY COUNT(*) DESC, matchday DESC LIMIT 1",
                          (league, now - 10 * 86400)).fetchone() or db.execute(
            f"SELECT matchday, stage FROM fd_matches WHERE league=? AND matchday IS NOT NULL AND status IN "
            f"({','.join('?' * len(PLAYING))}) AND kickoff >= ? {stages} ORDER BY kickoff LIMIT 1",
            (league, *PLAYING, now)).fetchone()
        if not last:
            continue
        # A game is left while football-data says so, unless it kicked off over 3 h ago: its status
        # can lag for hours (Wednesday's Champions League games still TIMED on Thursday night).
        left = db.execute(f"SELECT COUNT(*) FROM fd_matches WHERE league=? AND matchday=? AND status IN "
                          f"({','.join('?' * len(PLAYING))}) AND kickoff > ? {stages}",
                          (league, last["matchday"], *PLAYING, now - 3 * 3600)).fetchone()[0]
        md = last["matchday"] if left else last["matchday"] + 1
        nxt = db.execute(f"SELECT matchday, stage FROM fd_matches WHERE league=? AND matchday=? {stages} LIMIT 1",
                         (league, md)).fetchone()
        if not nxt:
            continue
        rows = db.execute("SELECT * FROM fd_matches WHERE league=? AND matchday=? AND COALESCE(stage, '')=COALESCE(?, '') "
                          "ORDER BY kickoff, home_name", (league, nxt["matchday"], nxt["stage"])).fetchall()
        out[league] = [_game(league, g) for g in rows]
    return out


def _game(league: str, g: sqlite3.Row) -> dict:
    """A football-data game as the league pages read it (current.json, schedule.json)."""
    def team(key: str | None, fd_name: str) -> dict:
        name = team_name(league, key) if key else fd_name
        return {"key": key or "", "name": name, "slug": slugify(name)}

    day = datetime.fromtimestamp(g["kickoff"], timezone.utc)
    home, away = team(g["home_key"], g["home_name"]), team(g["away_key"], g["away_name"])
    return {
        "slug": f"{day:%Y-%m-%d}-{home['slug']}-{away['slug']}",
        "date": f"{day:%Y-%m-%dT%H:%M:%SZ}", "status": g["status"], "matchday": g["matchday"],
        "round": fd_round(g["stage"], g["matchday"]), "home": home, "away": away,
        "score": {"home": g["score_home"], "away": g["score_away"]} if g["status"] == "FINISHED" else None,
    }


def schedules(db: sqlite3.Connection, current: dict[str, list[dict]], now: int | None = None) -> dict[str, list[dict]]:
    """league -> every game of this season's rounds before the current one, so that a league page
    shows a played round whole even when a game of it has no page yet ("résumé bientôt")."""
    from .rounds import season_start
    now = now or int(time.time())
    out: dict[str, list[dict]] = {}
    for league, games in current.items():
        md = games[0].get("matchday") if games else None
        if not md:
            continue
        start = season_start(league, datetime.fromtimestamp(now, timezone.utc))
        rows = db.execute("SELECT * FROM fd_matches WHERE league=? AND matchday < ? AND kickoff >= ? "
                          "AND COALESCE(stage, 'REGULAR_SEASON') IN ('REGULAR_SEASON', 'LEAGUE_STAGE') "
                          "ORDER BY kickoff, home_name", (league, md, start)).fetchall()
        out[league] = [_game(league, g) for g in rows]
    return out


def write_current(current: dict[str, list[dict]], out: str | Path,
                  schedule: dict[str, list[dict]] | None = None) -> None:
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


def write_pages(pages: dict[str, list[dict]], out: str | Path) -> int:
    """out/<league>/<slug>.json + out/<league>/index.json. Returns the pages written."""
    out = Path(out)
    n = 0
    for league, items in pages.items():
        d = out / league
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.json"):  # a game whose videos all vanished loses its page
            if old.name in ("current.json", "schedule.json"):
                continue
            old.unlink()
        for p in items:
            (d / f"{p['slug']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1))
            n += 1
        index = [{"slug": p["slug"], "date": p["date"], "round": p["round"], "home": p["home"], "away": p["away"],
                  "score": p["score"], "n_videos": len(p["videos"])} for p in items]
        (d / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1))
    return n
