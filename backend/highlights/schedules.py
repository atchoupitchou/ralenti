"""Rounds for the competitions football-data.org leaves out, from the organisers' own sites.

- UEFA (uefa.com's match API, no key): Europa League, Conference League, Nations League.
- EuroLeague (its official API): the season's games, round by round.
- MLS (mlssoccer.com's stats API): regular season matchdays, then the playoff rounds.
- Saudi Pro League (the league's fantasy game): gameweeks.
- J1 League (data.j-league.or.jp, one page for the season): rounds and kick-off times (JST).

Games land in ext_matches with the columns rounds.annotate reads from fd_matches (stage, matchday,
our team keys), at most once an hour per competition. A failure only leaves the rounds out.
"""
from __future__ import annotations

import json
from pathlib import Path
import os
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
EVERY = {"j1": 86400}  # the J.League's site: once a day is plenty
UA = "ralenti-crawler (+https://ralenti.app)"  # Wikipedia asks for a way to reach us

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


def superlig(now: datetime) -> list[tuple]:
    """Turkish Wikipedia's template of the season's games (scope's fiche, perimetre/methodes/fiches/superlig.md):
    each game's date, time in Turkey, round, clubs and TFF match id. While the time is not set the date is the
    round's (its Sunday, even after the games: 28 Nov 2026 for games played from the 27th)."""
    import re
    year = now.year if now.month >= 7 else now.year - 1
    page = f"Şablon:{year}-{str(year + 1)[2:]} Süper Lig maçları/maçlar"
    q = urllib.parse.urlencode({"action": "parse", "format": "json", "prop": "wikitext", "page": page})
    text = _get(f"https://tr.wikipedia.org/w/api.php?{q}")["parse"]["wikitext"]["*"]
    trt = timezone(timedelta(hours=3))

    def field(box: str, name: str) -> str:
        m = re.search(rf"^\|\s*{name}\s*=\s*(.*)$", box, re.M)
        return m.group(1).strip() if m else ""

    def club(cell: str) -> list:
        m = re.search(r"\[\[([^|\]]+)(?:\|([^\]]+))?\]\]", cell)
        if not m:
            return [cell or None, cell or None]
        return [re.sub(r"\s*\(.*\)$", "", m.group(1)), m.group(2) or m.group(1)]

    out = []
    for box in text.split("{{Kapanabilir futbol maçı kutusu")[1:]:
        day = re.search(r"\|(\d{4})\|(\d{1,2})\|(\d{1,2})", field(box, "tarih"))
        rnd = re.match(r"\d+", field(box, "tur"))
        if not (day and rnd):
            continue
        hm = re.match(r"(\d{1,2})[.:](\d\d)", field(box, "zaman"))
        kickoff = datetime(*(int(x) for x in day.groups()), *((int(hm.group(1)), int(hm.group(2))) if hm else (0, 0)),
                           tzinfo=trt)
        if not hm:  # no time yet: the date is the round's nominal Sunday, its games run from the Friday
            kickoff -= timedelta(days=3)
        home, away = club(field(box, "takım1")), club(field(box, "takım2"))
        mid = re.search(r"macID=(\d+)", field(box, "rapor"))
        out.append((mid.group(1) if mid else f"{rnd.group(0)}-{home[1]}-{away[1]}", int(kickoff.timestamp()),
                    int(rnd.group(0)), None, home, away))
    return out


def _balldontlie_key() -> str | None:
    """The NBA source's key: BALLDONTLIE_KEY (the workflow's secret), else ~/.config/ralenti/balldontlie.key."""
    key = os.environ.get("BALLDONTLIE_KEY")
    if not key:
        path = Path.home() / ".config/ralenti/balldontlie.key"
        key = path.read_text().strip() if path.exists() else None
    return key or None


def nba(now: datetime, back: int = 3) -> list[tuple]:
    """balldontlie.io (scope's fiche, perimetre/methodes/fiches/nba.md): the games from `back` days ago to a week
    ahead, 100 a page; the free plan allows 5 requests a minute, so a pause between pages."""
    key = _balldontlie_key()
    out, cursor = [], None
    while True:
        q = {"start_date": (now - timedelta(days=back)).date(), "end_date": (now + timedelta(days=7)).date(),
             "per_page": 100}
        if cursor:
            q["cursor"] = cursor
        req = urllib.request.Request("https://api.balldontlie.io/v1/games?" + urllib.parse.urlencode(q),
                                     headers={"User-Agent": UA, "Authorization": key})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
        for g in data.get("data", []):
            when = g.get("datetime") or (g.get("date") or "")[:10] + "T00:00:00Z"
            names = [[(g.get(s) or {}).get("abbreviation"), (g.get(s) or {}).get("full_name")]
                     for s in ("home_team", "visitor_team")]
            out.append((g["id"], _ts(when), None, "PLAYOFFS" if g.get("postseason") else None, *names))
        cursor = (data.get("meta") or {}).get("next_cursor")
        if not cursor:
            return out
        time.sleep(13)


# data.j-league.or.jp's short names (full-width letters as it writes them) -> teams.py keys.
J1_CLUBS = {"鹿島": "KAS", "柏": "KSW", "浦和": "URA", "FC東京": "FCT", "東京Ｖ": "VER", "町田": "MAC",
            "川崎Ｆ": "KAW", "横浜FM": "YFM", "千葉": "JEF", "水戸": "MIT", "清水": "SHI", "名古屋": "NAG",
            "京都": "KYO", "Ｇ大阪": "GAM", "Ｃ大阪": "CER", "神戸": "KOB", "岡山": "OKA", "広島": "HIR",
            "福岡": "FUK", "長崎": "NGS"}


def j1(now: datetime) -> list[tuple]:
    """The J.League's data site: every J1 game of the season, its round ("第１９節第１日") and, once
    set, its kick-off in Japan's time. Games without a time yet are left to the calendar."""
    import html
    import re
    import unicodedata
    year = now.year if now.month >= 7 else now.year - 1
    req = urllib.request.Request(f"https://data.j-league.or.jp/SFMS01/search?competition_years={year}"
                                 "&competition_frame_ids=1", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        page = r.read().decode("utf-8", "replace")
    jst = timezone(timedelta(hours=9))
    out = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) < 8 or "節" not in cells[2]:
            continue
        md = re.search(r"第(\d+)節", unicodedata.normalize("NFKC", cells[2]))
        day = re.match(r"(\d\d)/(\d\d)/(\d\d)", cells[3])
        hm = re.match(r"(\d{1,2}):(\d\d)", cells[4])
        if not (md and day and hm):
            continue
        y, mo, d = (int(x) for x in day.groups())
        kickoff = int(datetime(2000 + y, mo, d, int(hm.group(1)), int(hm.group(2)), tzinfo=jst).timestamp())
        home, away = J1_CLUBS.get(cells[5]), J1_CLUBS.get(cells[7])
        out.append((f"{md.group(1)}-{home or cells[5]}-{away or cells[7]}", kickoff, int(md.group(1)), None,
                    [home, cells[5]], [away, cells[7]]))
    return out


def _key(league: str, names: list) -> str | None:
    if league in ("j1", "nba"):
        return names[0]  # j1() gives the key itself, balldontlie the NBA's abbreviations (ours)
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
    jobs["j1"] = lambda: j1(nowdt)
    jobs["superlig"] = lambda: superlig(nowdt)
    if _balldontlie_key():  # until the key is there, the NBA keeps making its games from the titles
        # Once a day as far back as the feed looks (HISTORY_DAYS, and a week for the last videos), every hour
        # the last three days: the games stay in ext_matches.
        whole = db.execute("SELECT v FROM meta WHERE k='ext_whole:nba'").fetchone()
        back = 82 if not whole or now - int(whole[0]) > 86400 else 3
        jobs["nba"] = lambda: nba(nowdt, back)
    stored = 0
    for league, job in jobs.items():
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"ext_fetched:{league}",)).fetchone()
        if last and now - int(last[0]) < EVERY.get(league, FETCH_EVERY):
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
                if k is None and (n[0] or n[-1]) and "TBC" not in (n[0] or n[-1]):
                    missed.add(n[0] or n[-1])
            db.execute("INSERT OR REPLACE INTO ext_matches VALUES (?,?,?,?,?,?,?,?)",
                       (f"{league}:{gid}", league, kickoff, md, stage, hk, ak, now))
            stored += 1
        if missed:
            log.warning("schedule %s: teams not recognized: %s", league, ", ".join(sorted(missed)))
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"ext_fetched:{league}", str(now)))
        if league == "nba" and back == 82:
            db.execute("INSERT OR REPLACE INTO meta VALUES ('ext_whole:nba', ?)", (str(now),))
        db.commit()
    return stored
