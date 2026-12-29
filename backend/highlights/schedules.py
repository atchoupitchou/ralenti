"""Rounds for the competitions football-data.org leaves out, from the organisers' own sites.

- UEFA (uefa.com's match API, no key): Europa League, Conference League, Nations League.
- EuroLeague (its official API): the season's games, round by round.
- MLS (mlssoccer.com's stats API): regular season matchdays, then the playoff rounds.
- Saudi Pro League (the league's fantasy game): gameweeks.
- J1 League (data.j-league.or.jp, one page for the season): rounds and kick-off times (JST).
- The Australian Open (Wikipedia's draw pages, through the MediaWiki API, CC BY-SA): the men's and women's
  singles brackets, players and rounds, no times nor scores, during the tournament only. Tennis Australia's terms
  forbid automated reading of its sites (scope's perimetre/propositions/2026-12-16-tennis-open-australie.md).

- The NFL (balldontlie.io, the NBA's key: its games are in the free plan, checked 19 Dec 2026): the season's games,
  their week, their home team, their kick-off, and once played their score, by quarter. Not the NHL: balldontlie
  keeps its games for the paid plans (401), and the NHL's terms of service (29 Oct 2025, section 2) forbid
  « unauthorized spidering, scraping, or harvesting of content » and « any other unauthorized automated means to
  compile information », so api-web.nhle.com is left alone although its robots.txt allows everything.
- The NHL (English Wikipedia's 32 team season pages, the user's choice of 20 Dec 2026, nhl.py): each game's day, its
  home team, its score, « OT » or « SO », both records; no hour, so no kick-off. Its games are still made from its
  own channel's titles (build.py), which these rows only correct.

Games land in ext_matches with the columns rounds.annotate reads from fd_matches (stage, matchday,
our team keys), at most once an hour per competition. A failure only leaves the rounds out.
The competitions of matches.EXT_PAGES also keep each game's status and final score, from the same source,
for their match pages (step 1 of scope's perimetre/propositions/2026-12-14-pages-match-toutes-competitions.md):
the Süper Lig's from Wikipedia, each one only once the TFF's match report gives the same.
"""
from __future__ import annotations

import json
from pathlib import Path
import os
import logging
import re
import unicodedata
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from . import catalog, cups, lnb, lnr, mma, nhl as nhl_pages, proleague, rugby
from .matches import EXT_PAGES, ensure_schema, team_key

log = logging.getLogger(__name__)

FETCH_EVERY = 3600
# The J.League's site: once a day is plenty; Wikipedia's draws at each run; the NFL's season whole, four times a day
EVERY = {"j1": 86400, "thaileague": 86400, "idsl": 3 * 3600, "betclicelite": 3600, "proleague": proleague.EVERY, "ao": 900, "nfl": 6 * 3600, "nhl": nhl_pages.EVERY, **{lg: rugby.EVERY for lg in rugby.PAGES}}
# Scores kept although the league has no match page yet (matches.EXT_PAGES): they wait for the pages (the feed has none).
SCORES_KEPT = {"nhl", "nfl"}
UA = "ralenti-crawler (+https://ralenti.app)"  # Wikipedia asks for a way to reach us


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
            out.append((m["id"], _ts(m["kickOffTime"]["dateTime"]), md, stage, *names))  # scores: matches.fetch_uefa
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
            # The goals after extra time, without a shoot-out (football-data's fullTime)
            done = m.get("match_status") == "finalWhistle"
            out.append((m["match_id"], _ts(m["planned_kickoff_time"]), md, stage, *names,
                        "FINISHED" if done else None, m.get("home_team_goals") if done else None,
                        m.get("away_team_goals") if done else None))
    return out


def saudi(now: datetime) -> list[tuple]:
    """The Saudi Pro League's fantasy game: each fixture's gameweek ("event"), game by game since
    gameweeks overlap in midweek."""
    base = "https://en.fantasy.spl.com.sa/api"
    teams = {t["id"]: [t.get("name"), t.get("short_name")] for t in _get(f"{base}/bootstrap-static/")["teams"]}
    return [(f["id"], _ts(f["kickoff_time"]), f.get("event"), None, teams.get(f["team_h"], [None, None]),
             teams.get(f["team_a"], [None, None]), "FINISHED" if f.get("finished") else None,
             f.get("team_h_score") if f.get("finished") else None, f.get("team_a_score") if f.get("finished") else None)
            for f in _get(f"{base}/fixtures/") if f.get("kickoff_time") and f.get("event")]


THAI_API = "https://competition.tl.prod.c0d1um.io/thaileague/api/match-day-match-public/"
THAI_TOURNAMENTS = {2026: 224}  # Thai League 1 2026/27; the next season's id is in the site's season list


def thaileague(now: datetime, get=None) -> list[tuple]:
    """The Thai League's own public API (its site's, no key, no written terms: read as UEFA's is, the facts only,
    once a day; scope, 22 Dec 2026): the season's 240 games, their day and hour in Bangkok, their round. A game
    cancelled is left out."""
    tournament = THAI_TOURNAMENTS.get(now.year if now.month >= 7 else now.year - 1)
    if not tournament:
        return []
    bkk, out, url = timezone(timedelta(hours=7)), [], f"{THAI_API}?tournament={tournament}&page=1"
    for _ in range(12):  # 40 games a page; « next » names the following one
        page = (get or _get)(url)
        for g in page.get("results") or []:
            day = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", g.get("start_date") or "")
            hm = re.fullmatch(r"(\d{1,2}):(\d\d)(?::\d\d)?", g.get("start_time") or "")
            if not day or g.get("is_cancel"):
                continue
            at = datetime(*(int(x) for x in day.groups()), *((int(hm.group(1)), int(hm.group(2))) if hm else (0, 0)), tzinfo=bkk)
            md = str(g.get("match_day_name") or "")
            out.append((g["id"], int(at.timestamp()), int(md) if md.isdigit() else None, None,
                        [g.get("home_team_name_en"), g.get("home_team_alias")], [g.get("away_team_name_en"), g.get("away_team_alias")],
                        None, None, None, None if hm else {"day": True}))
        url = page.get("next")
        if not url or not url.startswith(THAI_API):
            break
    return out


ILEAGUE = "https://ileague.id/fixtures/index/BRI_SUPER_LEAGUE_"
_WIB = timezone(timedelta(hours=7))  # ileague.id's hours are Jakarta's, wherever the game is played


def _page(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def idsl(now: datetime, whole: bool = True, known: dict | None = None, get=None, hours: int | None = None) -> list[tuple]:
    """Indonesia's Super League at its organiser, ileague.id (robots.txt allows everyone; the facts only, as the
    Thai League's API): a page per round, each game with its day, its clubs and, before it is played, its hour in
    Jakarta, wherever it is played (Bali United's page: « Kick Off 15:30 WIB ») — then « FT 0:5 » takes the hour's
    place. A game read after it was played keeps the kick-off stored before (known: id -> kickoff); one never read
    before takes its hour from its own page (« Kick Off 15:30 WIB »), `hours` of them at most in one reading, the
    latest first: all of them the first time, when nothing is known. Past that, or if its page does not say, it
    is known by its day alone, at noon in Jakarta: the same day in UTC, so that its address never changes.
    whole: every round; else the round the site opens on and the two around it."""
    import html
    year = now.year if now.month >= 7 else now.year - 1
    base, get, known = f"{ILEAGUE}{year}-{str(year + 1)[2:]}", get or _page, known or {}
    hours = (30 if known else 400) if hours is None else hours
    first = get(base)
    weeks = [int(w) for w in re.findall(r'<option value="(\d+)"', first)]
    here = re.search(r'<option value="(\d+)"\s+selected', first)
    if not weeks or not here:
        raise ValueError("idsl: no round on the page")
    here = int(here.group(1))
    out, untimed = [], []
    for week in weeks if whole else [w for w in weeks if abs(w - here) <= 1]:
        page = first if week == here else get(f"{base}/{week}/0")
        for href, row in re.findall(r'<a class="table-row"\s+href="([^"]*)">(.*?)</a>', page, re.S):
            day = re.search(r"/(\d{4})-(\d\d)-(\d\d)/([^/]+)/([^/]+)$", href)
            names = [html.unescape(n).strip() for n in re.findall(r"<b>([^<]*)</b>", row)]
            badge = re.search(r'<span class="badge.*?</td>', row, re.S)
            if not day or len(names) != 2 or not badge:
                continue
            said = re.sub(r"<[^>]+>|\s+", " ", badge.group(0))
            sc = re.search(r"\bFT\s+(\d+):(\d+)", said)
            hm = None if sc else re.search(r"\b(\d{1,2}):(\d\d)\b", said)
            midnight = int(datetime(*(int(x) for x in day.groups()[:3]), tzinfo=_WIB).timestamp())
            gid = f"{week}-{day.group(4).strip('_')}-{day.group(5).strip('_')}"
            before = known.get(f"idsl:{gid}")
            at = midnight + int(hm.group(1)) * 3600 + int(hm.group(2)) * 60 if hm else \
                before if before and midnight <= before < midnight + 86400 else None
            if at is None:
                untimed.append((midnight, len(out), href))
            out.append([gid, at or midnight + 12 * 3600, week, None, [names[0], names[0]], [names[1], names[1]],
                        "FINISHED" if sc else None, int(sc.group(1)) if sc else None, int(sc.group(2)) if sc else None,
                        None if at else {"day": True}])
    for midnight, i, href in sorted((u for u in untimed if u[2].startswith("https://ileague.id/")), reverse=True)[:hours]:
        try:
            hm = re.search(r"Kick\s*Off\s*(?:<[^>]*>|\s)*(\d{1,2}):(\d\d)\s*WIB", get(href))
        except OSError:
            break  # the site stops answering: the days alone, until the next reading
        if hm:
            out[i][1], out[i][9] = midnight + int(hm.group(1)) * 3600 + int(hm.group(2)) * 60, None
    return [tuple(g) for g in out]


SCOTPREM_SEASONS = {2026: "scottish-premiership-2026"}  # the season's name at fixturedownload.com, by its first year


def scotprem(now: datetime, get=None) -> list[tuple]:
    """Scotland's Premiership at fixturedownload.com (the second source of the leagues read at football-data.org,
    which leaves Scotland out of its free plan; scope, 27 Dec 2026): the 33 rounds before the split, each game's
    kick-off in UTC, its round and, once played, its score."""
    import calendar
    year = now.year if now.month >= 7 else now.year - 1
    out = []
    if year not in SCOTPREM_SEASONS:
        return out
    for g in (get or _get)(f"https://fixturedownload.com/feed/json/{SCOTPREM_SEASONS[year]}"):
        try:
            kickoff = calendar.timegm(time.strptime(g["DateUtc"], "%Y-%m-%d %H:%M:%SZ"))
        except (KeyError, TypeError, ValueError):
            continue
        h, a, sh, sa = g.get("HomeTeam") or "", g.get("AwayTeam") or "", g.get("HomeTeamScore"), g.get("AwayTeamScore")
        played = sh is not None and sa is not None
        out.append((g.get("MatchNumber"), kickoff, g.get("RoundNumber"), None, [h, h], [a, a],
                    "FINISHED" if played else None, sh if played else None, sa if played else None))
    return out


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
        m = re.search(rf"^\|[ \t]*{name}[ \t]*=[ \t]*(.*)$", box, re.M)  # not into the next line when empty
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
        # The score as Wikipedia writes it ("2 - 2"): fetch() keeps it only once the TFF's report agrees.
        sc = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", field(box, "sonuç"))
        out.append((mid.group(1) if mid else f"{rnd.group(0)}-{home[1]}-{away[1]}", int(kickoff.timestamp()),
                    int(rnd.group(0)), None, home, away, "FINISHED" if sc and mid else None,
                    int(sc.group(1)) if sc and mid else None, int(sc.group(2)) if sc and mid else None))
    return out


TFF_CHECKS = 40  # TFF match reports read per run at most (108 the first time, then about nine a week)


def tff_report(mid: str) -> tuple[int | None, int | None, int | None]:
    """The Turkish federation's match report (tff.org, the id Wikipedia links to): home and away score (None
    before the game) and the kickoff (« 30.11.2026 - 21:00 », Turkey's time)."""
    import re
    req = urllib.request.Request(f"https://www.tff.org/Default.aspx?pageID=29&macID={mid}",
                                 headers={"User-Agent": "Mozilla/5.0 (ralenti)"})
    with urllib.request.urlopen(req, timeout=10) as r:
        page = r.read().decode("utf-8", "replace")
    home = re.search(r'lblTakim1Skor"[^>]*>\s*(\d+)\s*<', page)
    # The away score has no id of its own: the first number after the away team's link, before the match code.
    rest = re.search(r'lnkTakim2"[^>]*>.*?</a>(.*?)Ma\S Kodu', page, re.S)
    away = re.search(r">\s*(\d+)\s*<", rest.group(1)) if rest else None
    day = re.search(r'lblTarih"[^>]*>\s*(\d{1,2})\.(\d{1,2})\.(\d{4})\s*-\s*(\d{1,2}):(\d\d)', page)  # « 6.12.2026 - 13:30 »
    kickoff = None
    if day:
        d, mo, y, h, mi = (int(x) for x in day.groups())
        kickoff = int(datetime(y, mo, d, h, mi, tzinfo=timezone(timedelta(hours=3))).timestamp())
    return (int(home.group(1)) if home and away else None, int(away.group(1)) if home and away else None, kickoff)


def tff_score(mid: str) -> tuple[int, int] | None:
    """The final score on the TFF's match report."""
    sh, sa, _ = tff_report(mid)
    return None if sh is None else (sh, sa)


def _tff_result(db: sqlite3.Connection, mid: str, now: int, budget: list[int]) -> tuple[int, int, int] | None:
    """A played Süper Lig game Wikipedia has not scored yet (14 Dec 2026: nothing after round 12): its score and
    kickoff from the TFF's report, kept once the game is over (2 h 30 after its kickoff, never a live score)."""
    k = f"tffrep:{mid}"
    seen = db.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
    if seen:
        sh, sa, ko = (int(x) for x in seen[0].split(","))
        return sh, sa, ko
    if budget[0] <= 0:
        return None
    budget[0] -= 1
    try:
        sh, sa, ko = tff_report(mid)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        log.warning("tff.org %s: %s; no more reports this run", mid, exc)
        budget[0] = 0
        return None
    if sh is None or ko is None or now < ko + 9000:
        return None
    db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (k, f"{sh},{sa},{ko}"))
    return sh, sa, ko


def _confirmed(db: sqlite3.Connection, mid: str, score: tuple[int, int], budget: list[int]) -> bool:
    """Whether the TFF's report gives this Süper Lig score; each game's report is read once, while it agrees."""
    k = f"tff:{mid}"
    seen = db.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
    if seen and seen[0] == f"{score[0]}-{score[1]}":
        return True
    if budget[0] <= 0:
        return False
    budget[0] -= 1
    try:
        got = tff_score(mid)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        # tff.org down: no more reports this run (14 Dec 2026, each try took 2 minutes and the run hit its 20).
        log.warning("tff.org %s: %s; no more reports this run", mid, exc)
        budget[0] = 0
        return False
    if got is None:
        return False
    db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (k, f"{got[0]}-{got[1]}"))
    if got != score:
        log.warning("Süper Lig %s: Wikipedia gives %d-%d, the TFF %d-%d; not kept", mid, *score, *got)
    return got == score


def _balldontlie_key() -> str | None:
    """The NBA source's key: BALLDONTLIE_KEY (the workflow's secret), else ~/.config/ralenti/balldontlie.key."""
    key = os.environ.get("BALLDONTLIE_KEY")
    if not key:
        path = Path.home() / ".config/ralenti/balldontlie.key"
        key = path.read_text().strip() if path.exists() else None
    return key or None


def nba_season(now: datetime) -> datetime:
    """The first of October before the season's games (they begin in the second half of the month)."""
    return datetime(now.year if now.month >= 8 else now.year - 1, 10, 1, tzinfo=timezone.utc)


def nba_night(kickoff: int) -> int:
    """The NBA's « matchday », for the match pages (UX, 16 Dec 2026): the night, as Paris lives it, numbered by its
    morning from 1 October (games from 1 to 4:30 a.m.; one at 6 p.m. on Christmas Day is that night's too)."""
    from zoneinfo import ZoneInfo
    morning = (datetime.fromtimestamp(kickoff, ZoneInfo("Europe/Paris")) + timedelta(hours=12)).date()
    return (morning - nba_season(datetime(morning.year, morning.month, morning.day, tzinfo=timezone.utc)).date()).days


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
            final = g.get("status") == "Final" and None not in (g.get("home_team_score"), g.get("visitor_team_score"))
            # The match pages' rich version (UX, 16 Dec 2026): points by quarter, overtimes, the NBA Cup's stage.
            q = [[g.get(f"{side}_q{i}") for i in range(1, 5)] + [x for x in (g.get(f"{side}_ot{i}") for i in range(1, 4))
                                                                  if x is not None] for side in ("home", "visitor")]
            details = {k: v for k, v in (("q", q if final and None not in q[0] + q[1] else None),
                                         ("cup", g.get("ist_stage")), ("post", g.get("postseason") or None)) if v}
            out.append((g["id"], _ts(when), nba_night(_ts(when)), "PLAYOFFS" if g.get("postseason") else None, *names,
                        "FINISHED" if final else None, g.get("home_team_score") if final else None,
                        g.get("visitor_team_score") if final else None, details or None))
        cursor = (data.get("meta") or {}).get("next_cursor")
        if not cursor:
            return out
        time.sleep(13)


# balldontlie numbers the play-off weeks from 1 again (its 2025 season, read 19 Dec 2026): 4 is the Pro Bowl.
NFL_POST = {1: "WILD_CARD", 2: "DIVISIONAL", 3: "CONFERENCE", 5: "SUPER_BOWL"}


def nfl_result(g: dict) -> tuple | None:
    """A finished NFL game's (status, home score, visitors' score, details), for the match pages to come. details,
    as the NBA's: "q", the points by quarter then overtime, home first (a quarter without points comes as null;
    left out if the quarters do not add up to the score), "post" for a play-off game, "venue"."""
    hs, vs = g.get("home_team_score"), g.get("visitor_team_score")
    if not str(g.get("status") or "").startswith("Final") or None in (hs, vs):  # « Final », « Final/OT »
        return None
    sides = ("home_team", "visitor_team")
    q = [[g.get(f"{side}_q{i}") or 0 for i in range(1, 5)] for side in sides]
    if any(g.get(f"{side}_ot") is not None for side in sides):  # overtime: both sides, even the one without points
        q = [x + [g.get(f"{side}_ot") or 0] for x, side in zip(q, sides)]
    known = any(g.get(f"{side}_q{i}") is not None for side in sides for i in range(1, 5))
    details = {k: v for k, v in (("q", q if known and (sum(q[0]), sum(q[1])) == (hs, vs) else None),
                                 ("post", bool(g.get("postseason"))), ("venue", g.get("venue"))) if v}
    return "FINISHED", hs, vs, details or None


def nfl_games(data: list) -> list[tuple]:
    """balldontlie's NFL games -> (id, kick-off, week, play-off round, home, visitors), and for a finished game
    its result (nfl_result)."""
    out = []
    for g in data:
        post = bool(g.get("postseason"))
        stage = NFL_POST.get(g.get("week")) if post else None
        if not g.get("date") or (post and not stage):
            continue
        names = [[(g.get(s) or {}).get("abbreviation"), (g.get(s) or {}).get("full_name")]
                 for s in ("home_team", "visitor_team")]
        out.append((g["id"], _ts(g["date"]), None if post else g.get("week"), stage, *names, *(nfl_result(g) or ())))
    return out


def nfl(now: datetime) -> list[tuple]:
    """balldontlie.io's NFL games (the free plan, 5 requests a minute, the NBA's key): the whole season, 100 a
    page, and from January its play-offs asked by name, in case the first list leaves them out."""
    from .classify import nfl_season
    key = _balldontlie_key()
    out = []
    for extra in ([], [("postseason", "true")]) if now.month <= 2 else ([],):
        cursor = None
        while True:
            q = [("seasons[]", nfl_season(now)), ("per_page", 100), *extra] + ([("cursor", cursor)] if cursor else [])
            req = urllib.request.Request("https://api.balldontlie.io/nfl/v1/games?" + urllib.parse.urlencode(q),
                                         headers={"User-Agent": UA, "Authorization": key})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            out += nfl_games(data.get("data", []))
            cursor = (data.get("meta") or {}).get("next_cursor")
            time.sleep(13)
            if not cursor:
                break
    return out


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
        sc = re.fullmatch(r"(\d+)-(\d+)", unicodedata.normalize("NFKC", cells[6]))  # "3-4" once played, else "vs"
        out.append((f"{md.group(1)}-{home or cells[5]}-{away or cells[7]}", kickoff, int(md.group(1)), None,
                    [home, cells[5]], [away, cells[7]], "FINISHED" if sc else None,
                    int(sc.group(1)) if sc else None, int(sc.group(2)) if sc else None))
    return out


# Tennis: Wikipedia's draws (never ausopen.com: Tennis Australia's conditions of use, 3(g), forbid robots).
AO_DRAWS = {"Men's singles": "MS", "Women's singles": "WS"}
AO_ROUNDS = {"first round": "LAST_128", "second round": "LAST_64", "third round": "LAST_32", "fourth round": "LAST_16",
             "quarterfinals": "QUARTER_FINALS", "semifinals": "SEMI_FINALS", "final": "FINAL"}
# The main draw's first day (a Sunday), by year: the pages give no times, so a round's games are dated from
# the first day it is played (11:00 in Melbourne). A video is matched to them from then, for build.INDEX_DAYS.
AO_START = {2026: (1, 18), 2027: (1, 17)}
AO_ROUND_DAY = {"LAST_128": 0, "LAST_64": 2, "LAST_32": 5, "LAST_16": 7, "QUARTER_FINALS": 9, "SEMI_FINALS": 11,
                "FINAL": 13}
_AEDT = timezone(timedelta(hours=11))  # Melbourne in January


def player_key(name: str) -> str:
    """A player's key: the full name, in ASCII words ("Aryna Sabalenka" -> "aryna-sabalenka")."""
    ascii_ = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return "-".join(re.findall(r"[a-z0-9]+", ascii_))


def ao_active(now: datetime) -> bool:
    """From the draw (a few days before the first Sunday) to the week after the final: Wikipedia is asked
    nothing the rest of the year."""
    return (1, 10) <= (now.month, now.day) <= (2, 7)


def _bracket_player(cell: str) -> tuple[str, str | None, str] | None:
    """A bracket place -> (the player's name from the link's page without « (tennis) », the name shown
    « C Alcaraz » less its initial or None, the flag's country code); None for an empty place."""
    m = re.search(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", cell)
    if not m:
        return None
    shown = re.fullmatch(r"(?:[A-Z][a-z]?\.?(?:-[A-Z]\.?)? )(.+)", (m.group(2) or "").strip())
    flag = re.search(r"\{\{flagicon\|([A-Z]*)", cell)
    return re.sub(r"\s*\([^)]*\)$", "", m.group(1)).strip(), shown.group(1) if shown else None, \
        flag.group(1) if flag else ""


def _set_games(cell: str) -> tuple[int | None, str]:
    """« '''7<sup>7</sup>''' » -> (7, ""); « 1<sup>r</sup> » -> (1, "ret"); « <small>w/o</small> » -> (None, "w/o")."""
    if "w/o" in cell:
        return None, "w/o"
    g = re.match(r"\W*(\d+)", cell)
    return (int(g.group(1)) if g else None), ("ret" if re.search(r"<sup>\s*r", cell) else "")


def ao_draw(wikitext: str, year: int, draw: str) -> list[tuple]:
    """A draw page's brackets -> its games, each between the players of a pair of places (RD1-team01 and
    RD1-team02 ...), once both are known. Once played, the result: (status, sets won by each, details), the
    details a dict of the players (full name, surname, country, seed), the sets' games and how it ended."""
    month, day = AO_START[year]
    first = datetime(year, month, day, 11, tzinfo=_AEDT)
    # The finals' bracket writes the full names only: the surnames come from the sections'.
    surnames = {m.group(1): m.group(2) for m in
                re.finditer(r"\[\[([^\]|(]+?)(?: \([^)]*\))?\|[A-Z][a-z]?\.?(?:-[A-Z]\.?)? ([^\]]+)\]\]", wikitext)}
    out = []
    for n, body in enumerate(re.split(r"\{\{\d+TeamBracket", wikitext)[1:]):
        body = body.split("\n}}", 1)[0]
        field = dict(((k, int(i), j), v.strip()) for k, i, j, v in
                     re.findall(r"^\| *(RD\d+-(?:team|seed|score))0*(\d+)(-\d+)? *=(.*)$", body, re.M))
        names = {k: AO_ROUNDS.get(v.strip().lower()) for k, v in re.findall(r"^\| *RD(\d+) *= *(.+)$", body, re.M)}
        for (key, place, _), cell in field.items():
            rd = key.split("-")[0][2:]
            if not key.endswith("team") or place % 2 == 0 or not names.get(rd):
                continue
            sides = [(_bracket_player(field.get((f"RD{rd}-team", p, ""), "")), field.get((f"RD{rd}-team", p, ""), ""),
                      field.get((f"RD{rd}-seed", p, ""), "")) for p in (place, place + 1)]
            if not all(s[0] for s in sides):
                continue
            stage = names[rd]
            players = [{"name": pl[0], "short": pl[1] or surnames.get(pl[0]) or pl[0].split()[-1], "country": pl[2],
                        **({"seed": seed} if seed else {})} for pl, _, seed in sides]
            sets, end = [], ""
            for k in range(1, 6):
                (h, eh), (a, ea) = (_set_games(field.get((f"RD{rd}-score", p, f"-{k}"), "")) for p in (place, place + 1))
                end = end or eh or ea
                if h is not None and a is not None:
                    sets.append([h, a])
            won = [cell.startswith("'''") for _, cell, _ in sides]
            result = (None, None, None, None)
            if any(won) and (sets or end):
                # Completed sets only: a retirement leaves the last one unfinished.
                done = [(h, a) for h, a in sets if max(h, a) == 7 or (max(h, a) >= 6 and abs(h - a) >= 2)]
                wins = [sum(1 for h, a in done if (h > a) == (i == 0)) for i in (0, 1)]
                result = ("FINISHED", wins[0], wins[1],
                          {"players": players, "sets": sets, "winner": won.index(True), **({"end": end} if end else {})})
            elif players:
                result = (None, None, None, {"players": players})
            kickoff = int((first + timedelta(days=AO_ROUND_DAY[stage])).timestamp())
            out.append((f"{year}-{draw}-{n}-{rd}-{place}", kickoff, None, stage,
                        [player_key(players[0]["name"]), players[0]["name"]],
                        [player_key(players[1]["name"]), players[1]["name"]], *result))
    return out


def ao(now: datetime, year: int | None = None) -> list[tuple]:
    """Both singles draws, from their Wikipedia pages (two reads)."""
    year = year or now.year
    if year not in AO_START:
        log.warning("schedule ao: no first day for %d in AO_START", year)
        return []
    out = []
    for title, draw in AO_DRAWS.items():
        q = urllib.parse.urlencode({"action": "parse", "page": f"{year} Australian Open – {title}", "prop": "wikitext",
                                    "format": "json", "formatversion": 2, "redirects": 1})
        j = _get(f"https://en.wikipedia.org/w/api.php?{q}")
        if "parse" not in j:  # {"error": {"code": "missingtitle"}}: no page yet
            continue
        out += ao_draw(j["parse"]["wikitext"], year, draw)
    return out


def _key(league: str, names: list) -> str | None:
    if league in cups.CUPS:  # a tie not decided yet (« Lens or Nice ») has no key
        name = names[0] or ""
        open_side = re.search(r"\b(?:or|ou)\b|^(?:winners?|vainqueur|loser)\b|\bmatch \d+\b", name, re.I)
        return None if not name or open_side else cups.key(league, name)
    if league in mma.LEAGUES:  # a fighter: his name's slug; the night's own row has none
        return f"mma:{mma.slug(names[0])}" if names[0] else None
    if league in ("j1", "nba", "ao", "nhl", "betclicelite", *rugby.PAGES):
        return names[0]  # j1(), ao(), nhl.games and rugby.games give the key itself, balldontlie the NBA's abbreviations (ours)
    if league == "nfl":  # balldontlie's abbreviations are our keys; « AFC », « TBD » before a play-off game is set
        from .teams import TEAMS
        return names[0] if names[0] in TEAMS["nfl"] else None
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
    ensure_schema(db)  # rounds.annotate reads both tables; ext_matches is made there too
    nowdt = datetime.fromtimestamp(now, timezone.utc)
    jobs = {lg: (lambda lg=lg: uefa(lg, nowdt)) for lg in UEFA}
    jobs["euroleague"] = lambda: euroleague(nowdt)
    jobs["mls"] = lambda: mls(nowdt)
    jobs["saudi"] = lambda: saudi(nowdt)
    jobs["j1"] = lambda: j1(nowdt)
    jobs["superlig"] = lambda: superlig(nowdt)
    jobs["thaileague"] = lambda: thaileague(nowdt)
    jobs["scotprem"] = lambda: scotprem(nowdt)
    # ileague.id: the season's 33 pages once a day, the round of the day and its neighbours every three hours
    idsl_read = db.execute("SELECT v FROM meta WHERE k='ext_whole:idsl'").fetchone()
    idsl_whole = not idsl_read or now - int(idsl_read[0]) >= 86400
    jobs["idsl"] = lambda: idsl(nowdt, idsl_whole, dict(db.execute(
        "SELECT id, kickoff FROM ext_matches WHERE league='idsl' AND COALESCE(details, '') NOT LIKE '%\"day\"%'")))
    # proleague.be: its calendar page twice a day, the round's nine game pages once a day
    pages_read = db.execute("SELECT v FROM meta WHERE k='ext_pages:proleague'").fetchone()
    belgian_pages = not pages_read or now - int(pages_read[0]) >= proleague.PAGES_EVERY
    jobs["proleague"] = lambda: proleague.games(nowdt, belgian_pages)
    # lnb.fr turns GitHub's machines away: the robot reads the last reading kept in the repository (lnb.py)
    if lnb.STORED.exists():
        jobs["betclicelite"] = lnb.stored
    if ao_active(nowdt):
        jobs["ao"] = lambda: ao(nowdt)
    for cup in cups.CUPS:  # Wikipedia's season pages: five calls an hour
        jobs[cup] = lambda cup=cup: cups.games(db, cup, nowdt)
    for lg in mma.LEAGUES if catalog.MMA_OPEN else ():  # Wikipedia's lists of nights, and the pages of the nights around today
        jobs[lg] = lambda lg=lg: mma.games(db, lg, nowdt)
    if _balldontlie_key():  # until the key is there, the NBA keeps making its games from the titles
        # Once a day as far back as the feed looks (HISTORY_DAYS, and a week for the last videos), every hour
        # the last three days: the games stay in ext_matches.
        whole = db.execute("SELECT v FROM meta WHERE k='ext_whole:nba'").fetchone()
        back = 82 if not whole or now - int(whole[0]) > 86400 else 3
        # The standings count every game of the season: once per season, from its first day (the scores came
        # with the match pages, 16 Dec 2026); the rows stay in ext_matches.
        season = nba_season(nowdt)
        done = db.execute("SELECT v FROM meta WHERE k='ext_season:nba'").fetchone()
        if not done or done[0] != str(season.year):
            back = max(back, (nowdt - season).days + 1)
        jobs["nba"] = lambda: nba(nowdt, back)
        if catalog.NORTH_AMERICA_OPEN:
            jobs["nfl"] = lambda: nfl(nowdt)
    if catalog.NORTH_AMERICA_OPEN:  # Wikipedia's team pages: two calls an hour at most, no key
        jobs["nhl"] = lambda: nhl_pages.games(db, nowdt)
    for lg in rugby.PAGES:  # Wikipedia's pages of the edition, once a day; between two editions the rows stay
        if rugby.pages(rugby.PAGES, lg, nowdt):
            jobs[lg] = lambda lg=lg: rugby.games(lg, nowdt)
    stored = 0
    for league, job in jobs.items():
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"ext_fetched:{league}",)).fetchone()
        # The LNR's hours read since the calendar's last reading (lnr.py) are not kept waiting a day
        fresh = league == "top14" and last and lnr.read_at() > int(last[0])
        if last and now - int(last[0]) < EVERY.get(league, FETCH_EVERY) and not fresh:
            continue
        try:
            games = job()
        except Exception as exc:  # a page that changed its shape stops its own schedule, never the feed's run
            log.warning("schedule %s: %s: %s", league, type(exc).__name__, exc)
            continue
        missed, budget = set(), [TFF_CHECKS]
        # The latest first: the TFF's reports are read a few at a time, and the pages begin with the last rounds.
        for gid, kickoff, md, stage, home, away, *result in sorted(games, key=lambda g: -g[1]):
            status, sh, sa, *more = result or (None, None, None)
            details = json.dumps(more[0], ensure_ascii=False) if more and more[0] else None
            if league == "superlig" and None in (sh, sa) and str(gid).isdigit() and kickoff <= now:
                got = _tff_result(db, str(gid), now, budget)
                if got:  # the TFF's own report: no other source to confirm against
                    sh, sa, kickoff = got
                    hk, ak = _key(league, home), _key(league, away)
                    db.execute("INSERT OR REPLACE INTO ext_matches (id, league, kickoff, matchday, stage, home_key, "
                               "away_key, updated, status, score_home, score_away, home_name, away_name) "
                               "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                               (f"{league}:{gid}", league, kickoff, md, stage, hk, ak, now, "FINISHED", sh, sa,
                                home[-1] or home[0], away[-1] or away[0]))
                    stored += 1
                    continue
            if league not in (*EXT_PAGES, "ao", *cups.CUPS, *SCORES_KEPT) or None in (sh, sa):
                status, sh, sa = None, None, None
            elif league == "superlig" and not _confirmed(db, str(gid), (sh, sa), budget):
                status, sh, sa = None, None, None
            hk, ak = _key(league, home), _key(league, away)
            for k, n in ((hk, home), (ak, away)):
                if k is None and (n[0] or n[-1]) and "TBC" not in (n[0] or n[-1]):
                    missed.add(n[0] or n[-1])
            db.execute("INSERT OR REPLACE INTO ext_matches (id, league, kickoff, matchday, stage, home_key, away_key, "
                       "updated, status, score_home, score_away, home_name, away_name, details) "
                       "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       (f"{league}:{gid}", league, kickoff, md, stage, hk, ak, now, status, sh, sa,
                        home[-1] or home[0], away[-1] or away[0], details))
            stored += 1
        if league in cups.CUPS or league in mma.LEAGUES or league == "nhl" or league in rugby.PAGES:
            # A tie's id is made of its clubs: once « Lens or Nice » is decided, the row it had goes. A bout's
            # too: a fighter replaced the week before leaves no row behind. And an NHL game's, of its day and
            # its teams: a game moved to another day, or a page's mistake put right. And a rugby game's, of its day
            # and its teams too.
            missed = set()
            db.execute("DELETE FROM ext_matches WHERE league=? AND updated<?", (league, now))
        if league == "betclicelite" and games:  # the window read today: a game moved inside it leaves no row behind
            db.execute("DELETE FROM ext_matches WHERE league=? AND updated<? AND kickoff>=?",
                       (league, now, min(g[1] for g in games)))
        if missed:
            log.warning("schedule %s: teams not recognized: %s", league, ", ".join(sorted(missed)))
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"ext_fetched:{league}", str(now)))
        if league == "proleague" and belgian_pages:
            db.execute("INSERT OR REPLACE INTO meta VALUES ('ext_pages:proleague', ?)", (str(now),))
        if league == "idsl" and idsl_whole:
            db.execute("INSERT OR REPLACE INTO meta VALUES ('ext_whole:idsl', ?)", (str(now),))
        if league == "nba" and back >= 82:
            db.execute("INSERT OR REPLACE INTO meta VALUES ('ext_whole:nba', ?)", (str(now),))
        if league == "nba" and back > (nowdt - nba_season(nowdt)).days:
            db.execute("INSERT OR REPLACE INTO meta VALUES ('ext_season:nba', ?)", (str(nba_season(nowdt).year),))
        db.commit()
    return stored
