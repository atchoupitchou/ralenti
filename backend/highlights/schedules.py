"""Rounds for the competitions football-data.org leaves out, from the organisers' own sites.

- UEFA (uefa.com's match API, no key): Europa League, Conference League, Nations League.
- EuroLeague (its official API): the season's games, round by round.
- MLS (mlssoccer.com's stats API): regular season matchdays, then the playoff rounds.
- Saudi Pro League (the league's fantasy game): gameweeks.

Games land in ext_matches with the columns rounds.annotate reads from fd_matches (stage, matchday,
our team keys), at most once an hour per competition. A failure only leaves the rounds out.
"""
from __future__ import annotations

import json
import logging
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from .matches import ensure_schema, team_key

log = logging.getLogger(__name__)

FETCH_EVERY = 3600
UA = "ralenti-crawler"

SCHEMA = """
CREATE TABLE IF NOT EXISTS ext_matches (
    id TEXT PRIMARY KEY,      -- "<league>:<the organiser's match id>"
    league TEXT NOT NULL,
    kickoff INTEGER NOT NULL,
    matchday INTEGER,
    stage TEXT,               -- NULL in a league's regular rounds, else as football-data.org names it
    home_key TEXT, away_key TEXT,
    updated INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
"""

UEFA = {"uel": 14, "uecl": 2019, "unl": 2014}
_UEFA_STAGES = {"knock-out play-off": "PLAYOFFS", "play-offs": "PLAYOFFS", "round of 16": "LAST_16",
                "quarter-finals": "QUARTER_FINALS", "semi-finals": "SEMI_FINALS", "final": "FINAL",
                "3rd place": "FINAL"}
_MLS_STAGES = {"wild card": "PLAY_IN", "round one": "FIRST_ROUND", "conference semifinals": "CONF_SEMIS",
               "conference finals": "CONF_FINALS", "mls cup": "FINAL"}
_EL_STAGES = {"PI": "PLAY_IN", "PO": "PLAYOFFS"}


def _get(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def _ts(s: str) -> int:
    s = s.replace("Z", "+00:00")
    if len(s) >= 5 and s[-5] in "+-" and s[-3] != ":":  # "+0000"
        s = s[:-2] + ":" + s[-2:]
    dt = datetime.fromisoformat(s)
    return int((dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)).timestamp())


def _season_end_year(now: datetime) -> int:
    return now.year + 1 if now.month >= 7 else now.year


def uefa(league: str, now: datetime) -> list[tuple]:
    """(id, kickoff, matchday, stage, home names, away names) of this season's games."""
    out, offset = [], 0
    while True:
        q = urllib.parse.urlencode({"competitionId": UEFA[league], "seasonYear": _season_end_year(now),
                                    "limit": 200, "offset": offset, "order": "ASC"})
        page = _get(f"https://match.uefa.com/v5/matches?{q}")
        for m in page:
            rnd = m.get("round") or {}
            if rnd.get("phase") == "QUALIFYING" and league != "unl":
                continue
            name = (rnd.get("metaData") or {}).get("name", "").lower()
            seq = (m.get("matchday") or {}).get("sequenceNumber")
            md = int(seq) if seq else None
            if name == "league phase":
                stage = None if league == "unl" else "LEAGUE_STAGE"
            else:
                stage, md = _UEFA_STAGES.get(name), None
                if stage is None:
                    continue
            names = [[t.get("internationalName"), (t.get("translations") or {}).get("displayName", {}).get("EN")]
                     for t in (m.get("homeTeam") or {}, m.get("awayTeam") or {})]
            out.append((m["id"], _ts(m["kickOffTime"]["dateTime"]), md, stage, *names))
        if len(page) < 200:
            return out
        offset += 200


def euroleague(now: datetime) -> list[tuple]:
    data = _get(f"https://api-live.euroleague.net/v2/competitions/E/seasons/E{_season_end_year(now) - 1}/games")
    out = []
    for g in data.get("data", []):
        phase = (g.get("phaseType") or {}).get("code")
        if phase == "RS":
            md, stage = g.get("round"), None
        elif phase == "FF":
            md, stage = None, "SEMI_FINALS" if "semi" in (g.get("roundName") or "").lower() else "FINAL"
        else:
            md, stage = None, _EL_STAGES.get(phase)
            if stage is None:
                continue
        names = [[g[s]["club"].get("name"), g[s]["club"].get("editorialName")] for s in ("local", "road")]
        out.append((g.get("identifier") or g["id"], _ts(g["utcDate"]), md, stage, *names))
    return out


def mls(now: datetime) -> list[tuple]:
    since, until = (now - timedelta(days=120)).date(), (now + timedelta(days=30)).date()
    out = []
    for comp in ("MLS-COM-000001", "MLS-COM-000002"):  # regular season, playoffs
        q = urllib.parse.urlencode({"match_date[gte]": since, "match_date[lte]": until,
                                    "competition_id": comp, "per_page": 1000})
        for m in _get(f"https://stats-api.mlssoccer.com/matches/seasons/MLS-SEA-0001KA?{q}").get("schedule", []):
            if not m.get("planned_kickoff_time"):
                continue
            if comp == "MLS-COM-000001":
                md, stage = m.get("match_day"), None
            else:
                section = (m.get("section_name") or "").lower()
                stage = next((s for k, s in _MLS_STAGES.items() if section.startswith(k)), None)
                md = None
                if stage is None:
                    continue
            names = [[m.get(f"{s}_team_name"), m.get(f"{s}_team_short_name")] for s in ("home", "away")]
            out.append((m["match_id"], _ts(m["planned_kickoff_time"]), md, stage, *names))
    return out


def saudi(now: datetime) -> list[tuple]:
    """The Saudi Pro League's fantasy game: each fixture's gameweek ("event"), game by game since
    gameweeks overlap in midweek."""
    base = "https://en.fantasy.spl.com.sa/api"
    teams = {t["id"]: [t.get("name"), t.get("short_name")] for t in _get(f"{base}/bootstrap-static/")["teams"]}
    return [(f["id"], _ts(f["kickoff_time"]), f.get("event"), None, teams.get(f["team_h"], [None, None]),
             teams.get(f["team_a"], [None, None]))
            for f in _get(f"{base}/fixtures/") if f.get("kickoff_time") and f.get("event")]


def _key(league: str, names: list) -> str | None:
    lg = "ucl" if league in ("uel", "uecl") else league  # club cups: "league:KEY", as for the Champions League
    if league == "unl":
        from .classify import _ALIAS_RE, _ALIASES, normalize
        for name in names:
            for m in _ALIAS_RE.finditer(normalize(name or "")):
                keys = [f"nations:{k}" for g, k in _ALIASES[m.group(1)] if g == "nations"]
                if keys:
                    return keys[0]
        return None
    return team_key(lg, {"shortName": names[1], "name": names[0]})


def fetch(db: sqlite3.Connection, now: int | None = None) -> int:
    """Refreshes ext_matches, each competition at most once an hour. Returns the games stored."""
    now = now or int(time.time())
    ensure_schema(db)  # rounds.annotate reads both tables
    db.executescript(SCHEMA)
    nowdt = datetime.fromtimestamp(now, timezone.utc)
    jobs = {lg: (lambda lg=lg: uefa(lg, nowdt)) for lg in UEFA}
    jobs["euroleague"] = lambda: euroleague(nowdt)
    jobs["mls"] = lambda: mls(nowdt)
    jobs["saudi"] = lambda: saudi(nowdt)
    stored = 0
    for league, job in jobs.items():
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"ext_fetched:{league}",)).fetchone()
        if last and now - int(last[0]) < FETCH_EVERY:
            continue
        try:
            games = job()
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as exc:
            log.warning("schedule %s: %s", league, exc)
            continue
        missed = set()
        for gid, kickoff, md, stage, home, away in games:
            hk, ak = _key(league, home), _key(league, away)
            for k, n in ((hk, home), (ak, away)):
                if k is None and n[0] and "TBC" not in n[0]:
                    missed.add(n[0])
            db.execute("INSERT OR REPLACE INTO ext_matches VALUES (?,?,?,?,?,?,?,?)",
                       (f"{league}:{gid}", league, kickoff, md, stage, hk, ak, now))
            stored += 1
        if missed:
            log.warning("schedule %s: teams not recognized: %s", league, ", ".join(sorted(missed)))
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"ext_fetched:{league}", str(now)))
        db.commit()
    return stored
