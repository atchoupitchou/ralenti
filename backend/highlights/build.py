"""Build the static feed the TV app reads: matches, their versions, source stats.

The feed is a single JSON file (~30 KB gzipped) so the app needs one request,
can cache it whole and filter locally: changing league, language or format
never waits on the network. It can be served from this machine or any CDN.
"""

from __future__ import annotations

import dataclasses
import gzip
import hashlib
import json
import logging
import os
from pathlib import Path
import sqlite3
import statistics
import time
from collections import defaultdict
from datetime import datetime, timezone

from .catalog import HOME_LEAGUES, LANGUAGES, LEAGUES, PRESETS, SOURCES_BY_KEY, SHORT_NAMES
from . import catalog, cups, mma, nhl, note, rugby
from .classify import classify, team_name
from .teams import TEAMS

FEED_VERSION = 1
# What the feed keeps (trim, once rounds.annotate has numbered the games):
# - each league and club cup, its last 4 rounds; a round is football-data.org's matchday or
#   stage when known, else the week the games were played (a cup's round 1 stays until round 5);
# - the NBA and the NHL, two weeks (the NFL as the leagues: its last 4 weeks);
# - national teams' tournaments, the whole edition, until a month after its last game.
ROUNDS_KEPT = 4
NBA_DAYS = 14
TOURNAMENTS = {"unl", "aseancup", "sixnations", "nationschamp"}
EDITION_GAP_DAYS = 45      # a longer pause starts another edition (or the Nations League's finals)
EDITION_STAYS_DAYS = 35
HISTORY_DAYS = 75          # the oldest game the feed may keep
log = logging.getLogger(__name__)

STATS_WINDOW_DAYS = 35     # history used to rank sources
SAME_MATCH_HOURS = 60    # versions of one game are published within this span
# Football leagues: a pair meets twice a season, months apart, and some channels repost a
# game days later (beIN Türkiye's "13. HAFTA MAÇ ÖZETİ"). Not the cups (two legs a week
# apart) nor the NBA (the same two teams can meet two nights in a row).
# beIN SPORTS Australia posts some Süper Lig games a week later (Alanyaspor–Trabzonspor, 8 and 14 Nov 2026).
LEAGUE_SAME_MATCH_HOURS = 10 * 24


COPY_WITHIN = 3600


def _copy(posted: dict, r) -> bool:
    """A channel that posts one video twice (the EFL: same title, same length, two ids, seconds apart; forge,
    27 Dec 2026): the first published stays — the same one at every run, whatever their views —, the copy is no
    second version, in the feed or on the pages."""
    if not r["duration"]:
        return False
    same = (r["source"], r["title"], r["duration"])
    first, vid = posted.setdefault(same, (r["published"], r["id"]))
    return vid != r["id"] and r["published"] - first <= COPY_WITHIN


def _classified_videos(db: sqlite3.Connection, since: int):
    rows = db.execute(
        "SELECT * FROM videos WHERE published>=? AND (live IS NULL OR live='none') "
        "ORDER BY published", (since,))
    ties = cards = None
    posted: dict = {}
    closed = catalog.closed_leagues()
    for r in rows:
        src = SOURCES_BY_KEY.get(r["source"])
        if src is None or (closed and src.leagues and set(src.leagues) <= closed):  # a league not published yet
            continue
        c = classify(r["title"], src, duration=r["duration"] if r["enriched"] else None,
                     audio_lang=r["audio_lang"],
                     published=datetime.fromtimestamp(r["published"], timezone.utc),
                     description=r["description"])
        if c and c.league in cups.CUPS:
            # A national cup: the classifier names the cup, the cup's fixtures say which tie (cups.resolve).
            if ties is None:
                ties = cups.index(db)
            teams = cups.resolve(ties.get(c.league, []), r["title"], r["published"], both=c.stage == "BOTH", cup=c.league)
            c = dataclasses.replace(c, teams=teams, stage=None) if teams else None
            if c is None and src.also:  # no tie of the cup: a game of the channel's league (the EFL's Championship)
                c = classify(r["title"], dataclasses.replace(src, leagues=src.also),
                             duration=r["duration"] if r["enriched"] else None, audio_lang=r["audio_lang"],
                             published=datetime.fromtimestamp(r["published"], timezone.utc), description="")
                # ^ not the description: the EFL's all begin « Subscribe to the channel for more of the best… »,
                # and « more » is a word that sets a video aside; the two clubs and the index are enough
                c = c if c and c.league in src.also else None
        elif c and c.league in mma.LEAGUES:
            # MMA: the cards say which bout the title names, or which night for a video of the whole night;
            # a channel that follows two leagues (RMC Sport: the UFC and the PFL) is tried on each.
            if cards is None:
                cards = mma.index(db)
            found = None
            for lg in (lg for lg in src.leagues if lg in mma.LEAGUES):
                found = mma.resolve(cards.get(lg, {}), lg, r["title"], r["published"], c.stage == "NIGHT")
                if found:
                    c = dataclasses.replace(c, league=lg, teams=found[3] or (), stage=None, fixture=found[:3])
                    break
            if not found:
                c = None
        if c:
            if not _copy(posted, r):
                yield r, c


# Leagues whose play-offs bring the same two clubs back within days (Liga MX's two legs, MLS's
# best of three) keep the short span.
_SERIES_LEAGUES = {"ligamx", "mls"}
_FOOTBALL_LEAGUES = {lg["key"] for lg in LEAGUES
                     if lg["sport"] == "football" and lg["key"] not in ("ucl", "uel", "uecl", "unl")
                     and lg["key"] not in _SERIES_LEAGUES}


# Index mode (perimetre/methodes/index-des-matchs.md): in these competitions a game exists only as a fixture of
# the organiser's schedule (schedules.py, ext_matches), and a video joins one only when it names both clubs and
# comes out after the kickoff and less than INDEX_DAYS after it. The others still make games from the titles.
# The NFL too, once balldontlie's schedule is there (schedules.nfl). The NHL's games are still made from its own
# channel's titles, which date them; Wikipedia's team pages (nhl.py) then say which of the two plays at home and on
# which day — they give no hour, so there is no kick-off to wait for, and a game stays without one.
# Rugby since 22 Dec 2026 (rugby.py: Wikipedia's pages of each edition; the user: « Mise en place du mode index pour
# toutes les compétitions en cours »).
INDEX_LEAGUES = {"uel", "uecl", "unl", "euroleague", "mls", "saudi", "j1", "superlig", "nba", "nfl", "ao", *cups.CUPS,
                 *rugby.PAGES, "thaileague", "idsl", "scotprem", "betclicelite", "proleague"}
# Lists written by hand (Wikipedia's pages, rugby.PAGES): a round not dated yet, a final phase not drawn yet are not
# in them. Past the list's last game a video is no ghost: the league makes its games from the titles again until
# the page is written (fixtures()'s (league, PAST_END) -> the last kick-off).
PAST_END = "end"
# The Betclic Élite's list is the window its site shows around today (lnb.py), kept day after day: before its first
# game too, the titles make the games (fixtures()'s (league, BEFORE) -> the first kick-off).
WINDOWED = {"betclicelite", "proleague"}  # and the Pro League's: its site's round of the day (proleague.py)
BEFORE = "start"
# The leagues read at football-data.org, in index mode since 20 Dec 2026 with the schedule already kept for the
# match pages (fd_matches): the titles alone made 18 games that never were there — basketball's Liga Endesa taken
# for LaLiga, Liga Portugal 2, archives of « 10 años de goles », a cup game filed in the league (scope's
# 2026-12-20-bilan-mode-index.md; the user: « oui, publie »).
FD_INDEX = {"ligue1", "epl", "laliga", "seriea", "bundesliga", "eredivisie", "ligaportugal", "brasileirao", "ucl",
            "championship"}
MMA = set(mma.LEAGUES)  # fighters and nights, from the cards (mma.py)
MMA_DAYS = 45  # the nights the feed keeps (a league holds one to four a month)
TENNIS = {"ao"}  # players, not clubs: the draws give their names (schedules.ao), the titles spell them their way
INDEX_DAYS = 7
DAY_ONLY = "day"  # fixtures()'s key for a league's games whose hour is not known: (league, DAY_ONLY) -> their ids


def fixtures(db: sqlite3.Connection) -> dict[tuple, list[tuple[int, str]]]:
    """(league, frozenset of both clubs' keys) -> [(kickoff, fixture id)], for the leagues in index mode that
    have a schedule (none yet, or no table: the league keeps making games from the titles)."""
    out: dict[tuple, list[tuple[int, str]]] = {}
    try:
        # details came on 16 Dec 2026 (matches.ensure_schema): a database not yet migrated keeps its schedules.
        cols = {r[1] for r in db.execute("PRAGMA table_info(ext_matches)")}
        rows = db.execute("SELECT id, league, kickoff, home_key, away_key, stage, home_name, away_name, "
                          f"{'details' if 'details' in cols else 'NULL'} FROM ext_matches").fetchall()
    except sqlite3.OperationalError:
        rows = []
    for i, league, kickoff, home, away, stage, home_name, away_name, details in rows:
        if league in TENNIS and home and away:
            # The draw's games in one list, with the players' names: the titles' names are matched to them.
            players = (json.loads(details) if details else {}).get("players") or [{}, {}]
            short = tuple(p.get("short") or n.split()[-1] for p, n in zip(players, (home_name, away_name)))
            out.setdefault((league, None), []).append((kickoff, i, stage, (home, home_name), (away, away_name), short))
            TEAMS.setdefault(league, {})[home] = (home_name,)
            TEAMS[league][away] = (away_name,)
        elif league in INDEX_LEAGUES and home and away:
            out.setdefault((league, frozenset((home, away))), []).append((kickoff, i, home))
            if details and '"day"' in details:  # the day only (the Top 14: its round's first day), no hour
                out.setdefault((league, DAY_ONLY), set()).add(i)
            if league in rugby.PAGES or league in WINDOWED:
                out[league, PAST_END] = max(kickoff, out.get((league, PAST_END), 0))
            if league in WINDOWED:
                out[league, BEFORE] = min(kickoff, out.get((league, BEFORE), kickoff))
    try:  # football-data.org's leagues: their own table, the match pages' (matches.py)
        marks = ",".join("?" * len(FD_INDEX))
        for i, league, kickoff, home, away in db.execute(
                f"SELECT id, league, kickoff, home_key, away_key FROM fd_matches WHERE league IN ({marks}) "
                "AND home_key IS NOT NULL AND away_key IS NOT NULL AND kickoff IS NOT NULL "
                "AND COALESCE(status, '') NOT IN ('POSTPONED', 'CANCELLED', 'SUSPENDED')", sorted(FD_INDEX)):
            out.setdefault((league, frozenset((home, away))), []).append((kickoff, f"fd:{i}", home))
    except sqlite3.OperationalError:  # no table: these leagues keep making games from the titles
        pass
    return out


_PARTICLES = {"de", "la", "del", "der", "van", "von", "da", "di", "dos", "du", "le"}


def same_player(written: str, draw: str) -> bool:
    """« Alexander Shevchenko » is the draw's « Aleksandr Shevchenko », « Guiomar Maristany » its « Guiomar
    Maristany Zuleta De Reales »: the same first initial and a surname word in common."""
    from .schedules import player_key
    t, f = player_key(written).split("-"), player_key(draw).split("-")
    if t == f or sorted(t) == sorted(f):  # « Zhuoxuan Bai » is Wikipedia's « Bai Zhuoxuan »
        return True
    return bool(t[0] and f[0] and t[0][0] == f[0][0] and (set(t[1:]) & set(f[1:])) - _PARTICLES)


def tennis_fixture(index: dict, league: str, c, published: int) -> tuple[str, tuple, tuple, str] | None:
    """The draw's game of a tennis video: its two players, its round if the title names one, begun less than
    INDEX_DAYS before. Returns the game's id, the players' keys and their surnames, in the draw's order (the
    titles often put the winner first, UX), and its round."""
    a, b = c.teams
    fits = []
    for kickoff, i, stage, (hk, hn), (ak, an), short in index.get((league, None), ()):
        if not 0 <= published - kickoff <= INDEX_DAYS * 86400 or (c.stage and stage and c.stage != stage):
            continue
        if (same_player(a, hn) and same_player(b, an)) or (same_player(a, an) and same_player(b, hn)):
            fits.append((kickoff, i, (hk, ak), short, stage))
    if not fits:
        return None
    return max(fits)[1:]


def fixture_of(index: dict, league: str, teams, published: int, claimed: dict | None = None) -> tuple[str, int, str | None] | None:
    """The fixture a video belongs to: its two clubs, out after the kickoff and less than INDEX_DAYS after.
    Returns its id, its kickoff and its home club (the schedule's, not the title's: « Spurs at Cavaliers »).
    A game known by its day only (or by its round's first day) takes a day more on each side; and such a list,
    written by hand, does not move a postponed game: a video that fits no day takes the pair's last game before it
    that no video has claimed yet — Atromitos – AEK, round 7, played in December — and the videos of the days after
    join it there (claimed: fixture -> when a late video took it, None when a video came on its day)."""
    loose = index.get((league, DAY_ONLY), ())
    games = index.get((league, frozenset(teams)), ())
    fits = [(kickoff, i, (home or [None])[0]) for kickoff, i, *home in games
            if (-86400 if i in loose else 0) <= published - kickoff <= (INDEX_DAYS + (1 if i in loose else 0)) * 86400]
    if not fits and claimed is not None:
        fits = [(kickoff, i, (home or [None])[0]) for kickoff, i, *home in games
                if i in loose and kickoff < published and (i not in claimed or (
                    claimed[i] is not None and 0 <= published - claimed[i] <= INDEX_DAYS * 86400))]
        late = True
    else:
        late = False
    if not fits:
        return None
    kickoff, i, home = max(fits)  # two meetings in a week (EuroLeague play-offs): the latest begun
    if claimed is not None:
        claimed.setdefault(i, published if late else None)
    return i, kickoff, home


def _video(r, c) -> dict:
    v = {"id": r["id"], "src": r["source"], "title": r["title"], "lang": c.lang,
         "fmt": c.fmt, "published": r["published"]}
    if r["enriched"]:
        v["checked"] = True  # duration and region come from the API
    if r["duration"]:
        v["dur"] = r["duration"]
    if r["views"]:
        v["views"] = r["views"]
    if r["region"]:
        v["region"] = json.loads(r["region"])
    if r["embeddable"] == 0 or not getattr(SOURCES_BY_KEY.get(r["source"]), "embed", True):  # no embedded player (the uploader, or a refusal on playing): YouTube
        v["embed"] = False
    return v


def _mma_match(c, r) -> dict:
    """An MMA bout, or a night's own entry (the videos of the whole night: « La soirée »). "event": the night's
    name, and for a bout its place on the card (1: the main event), its part of the card ("main", "prelim",
    "early"), its weight class, "women", "title" when a belt is at stake. The result stays out of the feed, as
    the scores do."""
    fid, kickoff, d = c.fixture
    event = {"name": d["night"]["name"]}
    m = {"id": f"{c.league}-{fid.split(':', 1)[-1]}", "league": c.league, "home": d["night"]["name"], "away": "",
         "date": r["published"], "videos": [], "kickoff": kickoff, "teams": [], "event": event}
    if "order" in d:
        event.update({k: d[k] for k in ("order", "card", "weight", "women", "title") if d.get(k)})
        if d.get("bill"):
            m["_bill"] = tuple(d["bill"])
    else:
        event["night"] = True
    return m


def group_matches(items, index: dict | None = None, rejected: list | None = None, nhl_days: dict | None = None, fx_of: dict | None = None) -> list[dict]:
    """items: (row, Classified) sorted by published -> list of match dicts. index (see fixtures): the leagues
    in it take their games from their fixtures only; the videos that fit none go to rejected. nhl_days (nhl.index):
    the NHL's games as Wikipedia's team pages have them, for the home team and the day of those the titles make."""
    open_matches: dict[tuple, dict] = {}
    matches = []
    indexed = {k[0] for k in index or ()}
    claimed: dict = {}  # the fixtures videos have joined so far (fixture_of)
    for r, c in items:
        found = fixture = None
        if c.league in MMA:
            m = open_matches.get(c.fixture[0])
            if m is None:
                m = open_matches[c.fixture[0]] = _mma_match(c, r)
                matches.append(m)
            if not any(v["id"] == r["id"] for v in m["videos"]):
                m["videos"].append(_video(r, c))
                m.setdefault("_orders", []).append(c.teams)
                if getattr(SOURCES_BY_KEY.get(r["source"]), "official", False):
                    m.setdefault("_league_orders", []).append(c.teams)
            continue
        if c.league in TENNIS:  # no game without the draw's: the names as written are no keys
            found = tennis_fixture(index or {}, c.league, c, r["published"])
            if found is None:
                if rejected is not None:
                    rejected.append((r["id"], c.league, r["title"]))
                continue
            c = dataclasses.replace(c, teams=found[1])
        key = (c.league, *sorted(c.teams))
        past = (index or {}).get((c.league, PAST_END))
        by_index = c.league in indexed and not (past and r["published"] > past + (INDEX_DAYS + 1) * 86400) \
            and r["published"] >= (index or {}).get((c.league, BEFORE), 0)
        if by_index or found:
            fixture = None if found else fixture_of(index, c.league, c.teams, r["published"], claimed)
            fx = found[0] if found else fixture and fixture[0]
            if fx is None:
                if rejected is not None:
                    rejected.append((r["id"], c.league, r["title"]))
                continue
            key = (c.league, *sorted(c.teams), fx)
            m = open_matches.get(key)
            gap = 0  # the fixture is the game
        elif c.day:  # the NHL's titles date the game: the same two teams two nights in a row are two games
            page = nhl.game_of(nhl_days, c.teams, c.day) if nhl_days else None
            if page:  # the pages' day and home team, whatever the title says
                c = dataclasses.replace(c, day=page[0], home=page[1])
            key = (*key, c.day)
            m = open_matches.get(key)
            gap = 0
        else:
            m = open_matches.get(key)
            gap = r["published"] - m["date"] if m else 0
        hours = LEAGUE_SAME_MATCH_HOURS if c.league in _FOOTBALL_LEAGUES else SAME_MATCH_HOURS
        # Past six days, only a game already seen holds a late repost: a lone video (a debate nine days before,
        # « QUEM SERÁ O CAMPEÃO? ») would date the game by it.
        if m is None or gap > hours * 3600 or (gap > 6 * 24 * 3600 and len(m["videos"]) == 1):
            day = c.day or datetime.fromtimestamp(r["published"], timezone.utc).strftime("%Y%m%d")
            m = {
                "id": f"{c.league}-{key[1]}-{key[2]}-{day}".lower().replace(":", "."),
                "league": c.league,
                "home": team_name(c.league, c.teams[0]),
                "away": team_name(c.league, c.teams[1]),
                "date": r["published"],
                "videos": [],
            }
            if c.league in TENNIS:  # « MS », « WS »: the men's or the women's singles, from the game's id
                m["draw"] = fx.split(":", 1)[-1].split("-")[1]  # "ao:2027-WS-3-1-5"
                m["short"] = list(found[2])  # the cards' names: « Alcaraz – Djokovic »
                m["round"] = {"stage": found[3]}  # the draw's: rounds.annotate leaves tennis alone
            if fx_of is not None and (by_index or found):
                fx_of[m["id"]] = fx  # for the note (note.annotate): the fixture stays out of the feed
            if fixture:  # the schedule knows who is at home, and when the game began (unless it gives the day only)
                m["_home"] = fixture[2]
                if fixture[0] not in index.get((c.league, DAY_ONLY), ()):
                    m["kickoff"] = fixture[1]
            elif c.home:  # the NHL's and the NFL's own titles: « Away vs. Home »
                m["_home"] = c.home
            if c.md or (c.stage and c.home):  # the NFL's week or play-off round, as its title says it
                m["round"] = {"stage": c.stage} if c.stage else {"md": c.md}
            open_matches[key] = m
            matches.append(m)
        if any(v["id"] == r["id"] for v in m["videos"]):
            continue
        m["videos"].append(_video(r, c))
        m.setdefault("_orders", []).append(c.teams)
    for m in matches:  # display the order most versions use (home team first)
        orders = m.pop("_orders")
        if m["league"] in MMA:
            own, bill = m.pop("_league_orders", None), m.pop("_bill", None)
            if orders[0]:
                # A bout: the bill's order (UX: the result stays hidden, and the page writes the winner first) —
                # the league's own title, else the night's name or the card as announced, else most titles.
                a, b = own[0] if own else bill or max(orders, key=orders.count)
                m["home"], m["away"] = a, b
                m["short"] = [mma.surname(a), mma.surname(b)]
                m["teams"] = [f"mma:{mma.slug(a)}", f"mma:{mma.slug(b)}"]
            continue
        home, away = max(orders, key=orders.count)  # a tie: the first video's order, the same at every run
        if m.pop("_home", None) == away:  # the schedule's home club, whatever the titles say (« A at B »)
            home, away = away, home
        m["home"], m["away"] = team_name(m["league"], home), team_name(m["league"], away)
        m["teams"] = [home, away]  # catalog keys ("league:KEY" in the cups), for the club filter
    return matches


def source_stats(matches: list[dict]) -> list[dict]:
    """Per league x source: how many games it covers, how long, how fast."""
    total = defaultdict(int)
    acc: dict[tuple, dict] = {}
    for m in matches:
        total[m["league"]] += 1
        first = min(v["published"] for v in m["videos"])
        seen = set()
        for v in m["videos"]:
            k = (m["league"], v["src"], v["lang"])
            a = acc.setdefault(k, {"matches": 0, "durs": [], "delays": [],
                                   "fmts": defaultdict(int)})
            a["fmts"][v["fmt"]] += 1
            if v.get("dur"):
                a["durs"].append(v["dur"])
            if k not in seen:
                seen.add(k)
                a["matches"] += 1
                a["delays"].append((v["published"] - first) / 3600)
    out = []
    for (lg, src, lang), a in acc.items():
        s = SOURCES_BY_KEY[src]
        out.append({
            "league": lg, "src": src, "lang": lang, "country": s.country,
            "matches": a["matches"], "of": total[lg],
            "coverage": round(a["matches"] / total[lg], 3),
            "medianDur": int(statistics.median(a["durs"])) if a["durs"] else None,
            "medianDelayH": round(statistics.median(a["delays"]), 1),
            "formats": dict(a["fmts"]),
        })
    out.sort(key=lambda x: (x["league"], x["lang"], -x["coverage"]))
    return out


def _round_unit(m: dict):
    r = m.get("round")
    if r and ("md" in r or "stage" in r or "cup" in r):
        return ("round", r.get("stage") or r.get("cup"), r.get("md"))
    # Highlights of a Sunday evening's game come out on Monday: the week starts on Tuesday.
    y, w, _ = datetime.fromtimestamp(m["date"] - 36 * 3600, timezone.utc).isocalendar()
    return ("week", y, w)


def trim(feed: dict, now: int) -> None:
    """Keeps what the apps show (see ROUNDS_KEPT): run after rounds.annotate."""
    by_league: dict[str, list[dict]] = defaultdict(list)
    for m in feed["matches"]:
        by_league[m["league"]].append(m)
    kept = []
    for lg, ms in by_league.items():
        ms.sort(key=lambda m: m["date"], reverse=True)
        if lg in ("nba", "nhl"):
            kept += [m for m in ms if m["date"] >= now - NBA_DAYS * 86400]
        elif lg in MMA:  # by the night's day, so that a night stays or goes whole
            kept += [m for m in ms if m["kickoff"] >= now - MMA_DAYS * 86400]
        elif lg in TOURNAMENTS:
            if ms[0]["date"] < now - EDITION_STAYS_DAYS * 86400:
                continue
            edition = [ms[0]]
            for m in ms[1:]:
                if edition[-1]["date"] - m["date"] > EDITION_GAP_DAYS * 86400:
                    break
                edition.append(m)
            kept += edition
        else:
            units = [_round_unit(m) for m in ms]
            if lg in WINDOWED:  # their rounds are known for the last weeks only: the weeks count, as before the index
                units = [_round_unit({"date": m["date"]}) for m in ms]
            if any(u[0] == "round" for u in units):  # games football-data.org missed follow the dates
                units = [u if u[0] == "round" else None for u in units]
            latest: list = []
            for u in units:
                if u is not None and u not in latest:
                    latest.append(u)
            latest = latest[:ROUNDS_KEPT]
            cutoff = min(m["date"] for m, u in zip(ms, units) if u in latest)
            kept += [m for m in ms if m["date"] >= cutoff]
    kept.sort(key=lambda m: m["date"], reverse=True)
    feed["matches"] = kept


def build_feed(db: sqlite3.Connection, now: int | None = None) -> dict:
    """Every game since HISTORY_DAYS: rounds.annotate numbers them, then trim keeps the feed's."""
    now = now or int(time.time())
    stats_since = now - STATS_WINDOW_DAYS * 86400
    rejected: list = []
    fx_of: dict = {}
    matches = group_matches(_classified_videos(db, now - HISTORY_DAYS * 86400), fixtures(db), rejected,
                            nhl.index(db) if catalog.NORTH_AMERICA_OPEN else None, fx_of)
    if rejected:  # kept for the week's check (scope): videos of a league in index mode that fit no fixture
        log.info("index mode: %d videos fit no fixture", len(rejected))
        try:
            db.execute("CREATE TABLE IF NOT EXISTS index_rejects (id TEXT PRIMARY KEY, league TEXT, title TEXT, seen INTEGER)")
            db.executemany("INSERT OR IGNORE INTO index_rejects VALUES (?,?,?,?)", [(*x, now) for x in rejected])
            db.commit()
        except sqlite3.OperationalError:
            pass
    try:  # those set aside by this very run, for index.json (stats.index_report): the table keeps every one ever seen
        db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
        db.execute("INSERT OR REPLACE INTO meta VALUES ('index_rejects_now', ?)", (json.dumps(sorted(x[0] for x in rejected)),))
        db.commit()
    except sqlite3.OperationalError:
        pass
    note.annotate(db, matches, fx_of, {lg["key"] for lg in LEAGUES if lg["sport"] == "football"}, now)
    all_matches = [m for m in matches if m["date"] >= stats_since]
    matches.sort(key=lambda m: m["date"], reverse=True)
    used = {v["src"] for m in matches for v in m["videos"]}
    return {
        "version": FEED_VERSION,
        "generated": now,
        # A tennis tournament only while it has games: before, the apps would offer an empty tile (and the
        # published versions, which don't know tennis, would show it as football).
        # A national cup too: it is listed once a video has joined one of its ties.
        "leagues": [lg for lg in LEAGUES if lg["key"] not in (*TENNIS, *cups.CUPS, *MMA)
                    or any(m["league"] == lg["key"] for m in matches)],
        "presets": PRESETS,
        "home_leagues": HOME_LEAGUES,
        "languages": LANGUAGES,
        "sources": {k: {"name": s.name, "short": SHORT_NAMES.get(k, s.name), "country": s.country, "official": s.official,
                        "channel": s.channel_id}
                    for k, s in SOURCES_BY_KEY.items() if k in used},
        "stats": source_stats(all_matches),
        "matches": matches,
        "vpns": vpn_offers(),
    }


def vpn_offers() -> dict:
    """The VPN comparison shown in the app. Affiliate links come from VPN_AFF_<KEY> env vars,
    so forks of this repo never ship someone else's links."""
    data = json.loads((Path(__file__).parent / "vpns.json").read_text())
    for o in data["offers"]:
        o["affiliate"] = os.environ.get(f"VPN_AFF_{o['key'].upper()}", "")
    # In ralenti.app/vpn/'s written rule (vpn.py): a free version first, then the cheapest, then by name;
    # every client shows them in this order (UX, the user, 11 Dec 2026).
    offers = sorted(data["offers"], key=lambda o: (not o["free_tier"], o["price"], o["name"].lower()))
    return {"checked": data["checked"], "offers": offers}


def write_feed(feed: dict, out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    body = json.dumps(feed, ensure_ascii=False, separators=(",", ":")).encode()
    for name, data in (("feed.json", body), ("feed.json.gz", gzip.compress(body, 9, mtime=0))):
        tmp = os.path.join(out_dir, name + ".tmp")
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, os.path.join(out_dir, name))
    return hashlib.sha1(body).hexdigest()
