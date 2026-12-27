"""Rounds and club lists for the feed: what the apps group games by, and filter them by.

- Leagues football-data.org covers: each game gets its matchday ({"md": 14}); in the
  Champions League the stage too ({"stage": "LEAGUE_STAGE", "md": 6}, then {"stage": "LAST_16"}).
- NBA: the week of the regular season ({"week": 8}, the NBA's own numbering), then in the
  postseason {"stage": "PLAY_IN"} and {"stage": "FIRST_ROUND", "series": "BOS-NYK"}...
  The series and their round come from our own games: in the playoffs two teams only meet in
  one series, and a team's n-th opponent is its n-th round. (nba.com and ESPN only answer
  browsers, so their schedules are left alone.)
- NHL: as the NBA, {"week": 12} (weeks from Monday, the first one holding the season's first game), then the
  play-off series by round. Its games are our own, made from the league's titles.
- NFL: {"md": 15} for week 15, then {"stage": "WILD_CARD"}, "DIVISIONAL", "CONFERENCE", "SUPER_BOWL": from
  balldontlie's schedule (schedules.nfl), else as the league's own title says it (classify.north_america).
- Other leagues: no round; the apps group those by week.

Each league also gets its clubs this season, as [key, name]: from football-data.org's games
when it covers the league, else the clubs of our own games since the season began. A count
that differs from the league's size is logged: a club missing, or a stray from a misread title.
"""
from __future__ import annotations

import logging
import sqlite3
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone

from . import calendars
from .alt_names import ALT_NAMES
from .badges import with_badge
from .classify import team_name
from .teams import TEAMS

log = logging.getLogger(__name__)

# Clubs in each league this season (cups: their league phase).
SIZES = {"nba": 30, "epl": 20, "laliga": 20, "seriea": 20, "bundesliga": 18, "ligue1": 18,
         "eredivisie": 18, "ligaportugal": 18, "saudi": 18, "superlig": 18, "proleague": 18, "gsl": 14, "j1": 20, "betclicelite": 16,
         "euroleague": 20, "ucl": 36, "uel": 36, "uecl": 36, "top14": 14, "sixnations": 6,
         "nationschamp": 12, "thaileague": 16, "vleague": 14, "idsl": 18, "championship": 24, "scotprem": 12,
         "ligamx": 18, "mls": 30, "lpf": 30, "brasileirao": 20, "nhl": 32, "nfl": 32}
# When each season starts (month, day): a club seen since then plays this season.
SEASON_START = {"nba": (10, 1), "nhl": (9, 15), "ucl": (9, 15), "uel": (9, 15), "uecl": (9, 15),
                "nationschamp": (7, 1), "sixnations": (1, 15), "championscup": (10, 1), "challengecup": (10, 1),
                "ligamx": (7, 1), "mls": (2, 1), "lpf": (7, 1), "brasileirao": (1, 15)}
DEFAULT_START = (8, 1)
# Leagues whose table in teams.py is exactly this season's clubs: their list is the table, even
# before every club has been seen (a channel added mid-season only brings its latest videos).
FULL_TABLES = {"thaileague", "vleague", "idsl", "championship", "scotprem", "ligamx", "mls", "lpf", "proleague", "gsl", "j1", "nhl", "nfl"}

# NBA 2026-27 (nba.com schedule): week 1 starts Tuesday 20 October; the regular season ends
# Sunday 11 April, the play-in follows, the playoffs start on the Saturday. Dates are US Eastern.
NBA_WEEK1 = date(2026, 10, 20)
NBA_REGULAR_END = date(2027, 4, 11)
NBA_PLAYOFFS = date(2027, 4, 17)
NBA_ROUNDS = ["FIRST_ROUND", "CONF_SEMIS", "CONF_FINALS", "FINALS"]
# NHL 2026-27 (Wikipedia's « 2026–27 NHL season », read 19 Dec 2026): the regular season from Tuesday 29 September
# to Saturday 10 April; the league counts its weeks from Monday (« Top Saves of Week 11 » for 7 to 13 December). No
# play-in; the last round is the Stanley Cup Final, « FINAL » (the apps' « FINALS » reads « NBA Finals »).
NHL_WEEK1 = date(2026, 9, 28)
NHL_REGULAR_END = date(2027, 4, 10)
NHL_ROUNDS = ["FIRST_ROUND", "CONF_SEMIS", "CONF_FINALS", "FINAL"]
# A game's highlights come out after the final buzzer: Eastern day of tip-off, roughly.
_ET_SHIFT = timedelta(hours=5 + 3)

# football-data.org: a game's highlights come out from kick-off to a few days later.
_FD_FROM, _FD_UNTIL = -3600, 4 * 86400


# The stages every published app has words for.
SHOWN_STAGES = {"LEAGUE_STAGE", "PLAYOFFS", "LAST_16", "QUARTER_FINALS", "SEMI_FINALS", "FINAL"}


def season_start(league: str, now: datetime) -> int:
    month, day = SEASON_START.get(league, DEFAULT_START)
    start = datetime(now.year, month, day, tzinfo=timezone.utc)
    if start > now:
        start = start.replace(year=now.year - 1)
    return int(start.timestamp())


def _fd_table(db: sqlite3.Connection) -> bool:
    return db.execute("SELECT 1 FROM sqlite_master WHERE name='fd_matches'").fetchone() is not None


def fd_round(stage: str | None, matchday: int | None) -> dict | None:
    if stage in (None, "REGULAR_SEASON"):
        return {"md": matchday} if matchday else None
    r = {"stage": stage}
    if stage == "LEAGUE_STAGE" and matchday:
        r["md"] = matchday
    return r


def _et_day(ts: int) -> date:
    return (datetime.fromtimestamp(ts, timezone.utc) - _ET_SHIFT).date()


def nba_rounds(games: list[dict], week1: date = NBA_WEEK1, regular_end: date = NBA_REGULAR_END,
               playoffs: date = NBA_PLAYOFFS, stages: list = NBA_ROUNDS) -> dict[str, dict]:
    """NBA games (id, teams, date) -> round, by date; the postseason by series."""
    out = {}
    series_of: dict[str, list[frozenset]] = defaultdict(list)  # team -> its playoff opponents, in order
    for g in sorted(games, key=lambda g: g["date"]):
        day = _et_day(g["date"])
        if day <= regular_end:
            out[g["id"]] = {"week": (day - week1).days // 7 + 1} if day >= week1 else None
        elif day < playoffs:
            out[g["id"]] = {"stage": "PLAY_IN"}
        else:
            pair = frozenset(g["teams"])
            for t in pair:
                if pair not in series_of[t]:
                    series_of[t].append(pair)
            n = max(series_of[t].index(pair) for t in pair)
            out[g["id"]] = {"stage": stages[min(n, 3)], "series": "-".join(sorted(pair))}
    return out


def nhl_rounds(games: list[dict]) -> dict[str, dict]:
    """NHL games -> round, as the NBA's: the week, then the play-off series (no play-in)."""
    return nba_rounds(games, NHL_WEEK1, NHL_REGULAR_END, NHL_REGULAR_END + timedelta(days=1), NHL_ROUNDS)


# Clubs once met only in the cups ("europe:CLB"), now in a league of their own (Dec 2026).
MOVED = {"proleague": ["CLB", "AND", "USG", "GNK", "GNT", "STV", "ANT"],
         "gsl": ["OLY", "PAO", "PAOK", "AEK", "OFI"],
         "scotprem": ["CEL", "RAN", "ABE", "HEA", "HIB"]}


def move_clubs(db: sqlite3.Connection) -> None:
    """Stored games keep the keys they were given: rename the moved clubs' (see MOVED)."""
    tables = [t for t in ("fd_matches", "ext_matches")
              if db.execute("SELECT 1 FROM sqlite_master WHERE name=?", (t,)).fetchone()]
    for table in tables:
        for league, keys in MOVED.items():
            for key in keys:
                for col in ("home_key", "away_key"):
                    db.execute(f"UPDATE {table} SET {col}=? WHERE {col}=?", (f"{league}:{key}", f"europe:{key}"))
    db.commit()


def annotate(db: sqlite3.Connection, feed: dict, now: int) -> None:
    """Adds each game's round, and each league's clubs, to a feed from build.build_feed."""
    move_clubs(db)
    by_pair: dict[tuple, list[tuple[int, dict | None]]] = defaultdict(list)
    fd_leagues: dict[str, dict[str, str]] = defaultdict(dict)
    day_only: set[tuple] = set()
    if _fd_table(db):
        season = {lg: season_start(lg, datetime.fromtimestamp(now, timezone.utc)) for lg in SIZES}
        query = ("SELECT league, kickoff, matchday, stage, home_key, away_key FROM fd_matches "
                 "WHERE home_key IS NOT NULL AND away_key IS NOT NULL")
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='ext_matches'").fetchone():
            # The organisers' own schedules (schedules.py), for what football-data.org leaves out.
            query += (" UNION ALL SELECT league, kickoff, matchday, stage, home_key, away_key FROM ext_matches "
                      "WHERE home_key IS NOT NULL AND away_key IS NOT NULL")
        # The games whose schedule gives the day only (the Top 14, Greece: midnight where they play): no kick-off
        # for the apps, whose lists by day would put them on the eve west of there (UX, 27 Dec 2026).
        try:
            day_only = {(r[0], frozenset((r[2], r[3])), r[1]) for r in db.execute(
                "SELECT league, kickoff, home_key, away_key FROM ext_matches WHERE details LIKE '%\"day\"%'")}
        except sqlite3.OperationalError:
            day_only = set()
        from .build import MMA
        for r in db.execute(query):
            if r[0] in MMA:  # fighters are no clubs: no round, no list of teams
                continue
            by_pair[(r[0], frozenset((r[4], r[5])))].append((r[1], fd_round(r[3], r[2])))
            if r[1] >= season.get(r[0], 0):
                for key in (r[4], r[5]):
                    fd_leagues[r[0]][key] = team_name(r[0], key)

    from . import cups
    from .build import MMA, TENNIS
    nba = nba_rounds([m for m in feed["matches"] if m["league"] == "nba" and "teams" in m])
    nba.update(nhl_rounds([m for m in feed["matches"] if m["league"] == "nhl" and "teams" in m]))
    for m in feed["matches"]:
        if "teams" not in m or m["league"] in TENNIS or m["league"] in MMA:  # tennis: the round comes with the draw's game (build)
            continue
        if m["league"] in ("nba", "nhl"):
            rnd = nba.get(m["id"])
        else:
            # The latest game of the two clubs that kicked off before these highlights.
            games = [(k, r) for k, r in by_pair.get((m["league"], frozenset(m["teams"])), [])
                     if k + _FD_FROM <= m["date"] <= k + _FD_UNTIL]
            rnd = max(games, key=lambda g: g[0])[1] if games else None
            if games:  # the organiser's kick-off time, for the apps' dates (not a day without its hour)
                at = max(g[0] for g in games)
                if (m["league"], frozenset(m["teams"]), at) not in day_only:
                    m["kickoff"] = at
        if not rnd:  # a calendar typed in by hand, for leagues no API numbers
            rnd = calendars.round_for(m["league"], m["teams"], m["date"])
        if rnd and (tier := calendars.tier(m["league"], m["teams"])):
            rnd = {**rnd, "tier": tier}  # the Nations League's A to D, for the apps' order in a round
        if rnd and m["league"] in cups.CUPS and rnd.get("stage") not in SHOWN_STAGES:
            # The published apps print a stage they do not know as it is (« ROUND_2 »): the cups' early
            # rounds go under another name, which they ignore (their card then says the week).
            rnd = {"cup": rnd["stage"]}
        if rnd:
            m["round"] = rnd

    # A national cup's clubs are those of its games with videos: its fixtures hold hundreds, from every division.
    for cup in cups.CUPS:
        fd_leagues.pop(cup, None)
        for m in feed["matches"]:
            if m["league"] == cup:
                fd_leagues[cup].update({k: team_name(cup, k) for k in m.get("teams", [])})

    # Clubs: football-data.org's, else those of our games this season (all of them, not only
    # the feed's ten days: the history is in the database).
    from .build import _classified_videos
    nowdt = datetime.fromtimestamp(now, timezone.utc)
    seen: dict[str, Counter] = defaultdict(Counter)
    since = min(season_start(lg, nowdt) for lg in SIZES)
    for r, c in _classified_videos(db, since):
        # Tennis players come from the draws only (fd_leagues): the titles' names are no keys.
        if r["published"] >= season_start(c.league, nowdt) and c.league not in fd_leagues and c.league not in TENNIS and c.league not in MMA:
            seen[c.league].update(c.teams)
    leagues = []
    for lg in feed["leagues"]:
        lg = dict(lg)  # the catalog's own dicts stay as they are
        clubs = fd_leagues.get(lg["key"]) or (
            {k: team_name(lg["key"], k) for k in TEAMS[lg["key"]]} if lg["key"] in FULL_TABLES
            else {k: team_name(lg["key"], k) for k in seen.get(lg["key"], {})})
        if clubs:
            lg["teams"] = sorted((with_badge(lg["key"], k, n) for k, n in clubs.items()), key=lambda t: t[1].casefold())
            # Their other names (initials, nicknames, by language), for the apps' searches (the user via UX).
            alt = {k: ALT_NAMES[cid] for k in clubs if (cid := k if ":" in k else f'{lg["key"]}:{k}') in ALT_NAMES}
            if alt:
                lg["alt"] = alt
            want = SIZES.get(lg["key"])
            if want and len(clubs) != want:
                log.warning("%s: %d clubs this season, %d expected: %s", lg["key"], len(clubs), want,
                            ", ".join(t[1] for t in lg["teams"]))
        leagues.append(lg)
    feed["leagues"] = leagues
