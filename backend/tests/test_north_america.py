"""The NHL and the NFL (the user, 20 Dec 2026: « oui, un groupe Amérique du Nord »): their own channels' titles, as
they were from 13 to 19 Dec 2026 (playlistItems of the two uploads lists, the studies key), their 32 + 32 teams,
the NFL's weeks and play-off rounds, the feed's entries, and the switch that keeps both closed."""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

from highlights import build, catalog, classify as cl, crawl, matches, rounds, schedules
from highlights.catalog import SOURCES_BY_KEY as S
from highlights.classify import Classified, classify
from highlights.teams import BADGE_COLOURS, TEAMS

NOW = datetime(2026, 12, 19, 19, 30, tzinfo=timezone.utc)


def c(title, src, when=NOW, **kw):
    return classify(title, S[src], published=when, **kw)


# ---------- real titles, kept ----------

@pytest.mark.parametrize("title,teams,day", [
    ("Islanders vs. Golden Knights | NHL Highlights | Dec 18, 2026", ("NYI", "VGK"), "20261218"),
    ("Hurricanes vs. Mammoth | NHL Highlights | Dec 17, 2026", ("CAR", "UTA"), "20261217"),
    ("Maple Leafs vs. Devils | NHL Highlights | Dec 17, 2026", ("TOR", "NJD"), "20261217"),
    ("Kraken vs. Blue Jackets | NHL Highlights | Dec 17, 2026", ("SEA", "CBJ"), "20261217"),
    ("Red Wings vs. Capitals | NHL Highlights | Dec 17, 2026", ("DET", "WSH"), "20261217"),
    ("Ducks vs. Wild | NHL Highlights | Dec 18, 2026", ("ANA", "MIN"), "20261218"),
    ("Kings vs. Penguins | NHL Highlights | Dec 17, 2026", ("LAK", "PIT"), "20261217"),
    ("Blackhawks vs. Senators | Global Series Germany | NHL Highlights | Dec 18, 2026", ("CHI", "OTT"), "20261218"),
])
def test_nhl_summaries(title, teams, day):
    r = c(title, "nhl", duration=600)
    assert (r.league, r.teams, r.day, r.home, r.lang) == ("nhl", teams, day, teams[1], "en")
    assert r.fmt == "extended" and r.md is None and r.stage is None


@pytest.mark.parametrize("title,teams,day", [
    # the channel's two French summaries of 13 to 19 Dec 2026: the same game's French version (the user, 20 Dec 2026)
    ("Canadiens vs Sabres 18/12/26 | Faits saillants", ("MTL", "BUF"), "20261218"),
    ("Blackhawks vs Sénateurs | Série globale de la LNH Allemagne 2026 | 18/12/26 | Faits saillants", ("CHI", "OTT"), "20261218"),
    ("Maple Leafs vs Canadiens 2/1/27 | Faits saillants", ("TOR", "MTL"), "20270102"),  # made up: a day of one digit
])
def test_nhl_french_summaries(title, teams, day):
    r = c(title, "nhl", duration=600)
    assert (r.league, r.teams, r.day, r.home, r.lang, r.fmt) == ("nhl", teams, day, teams[1], "fr", "extended")


@pytest.mark.parametrize("title", [
    "CANADIENS : Larkin a tracé le chemin à suivre",  # the channel's French clips and shows, 16 and 17 Dec 2026
    "Le père Noël rend visite à la LNH!",
    # made up, on the summaries' model: no day, a day that is none, one team, the preseason, a clip's length
    "Canadiens vs Sabres | Faits saillants",
    "Canadiens vs Sabres 31/02/27 | Faits saillants",
    "Canadiens 18/12/26 | Faits saillants",
    "Les Canadiens écrasent les Sabres 18/12/26 | Faits saillants",
    "Canadiens vs Sabres 24/09/26 | Présaison | Faits saillants",
    "Canadiens vs Sabres | 18/12/26 | 19/12/26 | Faits saillants",
])
def test_nhl_french_clips_are_dropped(title):
    assert c(title, "nhl", duration=600) is None


def test_a_french_clip_is_no_summary():
    assert c("Canadiens vs Sabres 18/12/26 | Faits saillants", "nhl", duration=60) is None


@pytest.mark.parametrize("title,teams,week", [
    ("San Francisco 49ers vs Los Angeles Chargers Highlights | 2026 NFL Season Week 15", ("SF", "LAC"), 15),
    ("Pittsburgh Steelers vs Jacksonville Jaguars Game Highlights | 2026 NFL Season Week 14", ("PIT", "JAX"), 14),
    ("Los Angeles Rams vs. San Francisco 49ers Game Highlights | NFL 2026 Season Week 14", ("LAR", "SF"), 14),
    ("New York Giants vs Seattle Seahawks Game Highlights | 2026 NFL Season Week 14", ("NYG", "SEA"), 14),
    ("Denver Broncos vs New York Jets Game Highlights | 2026 NFL Season Week 14", ("DEN", "NYJ"), 14),
    ("Tampa Bay Buccaneers vs. Baltimore Ravens Game Highlights | NFL 2026 Season Week 14", ("TB", "BAL"), 14),
    ("Indianapolis Colts vs Philadephia Eagles Game Highlights | 2026 NFL Season Week 14", ("IND", "PHI"), 14),  # sic
])
def test_nfl_summaries(title, teams, week):
    r = c(title, "nfl", duration=840)
    assert (r.league, r.teams, r.md, r.stage, r.home) == ("nfl", teams, week, None, teams[1])
    assert r.fmt == "extended" and r.day is None


# ---------- real titles, dropped ----------

@pytest.mark.parametrize("title", [
    "Sabres tie it LATE, win it INSTANTLY in OT vs. Canadiens",
    "Erik Karlsson ties it AND wins it in OT for Penguins over Kraken!",
    "Lightning SHOCK Flames with comeback victory in OT!",
    "Every angle of Aho's spinning backhander 🔥",
    "Impossible angle shot makes Draisaitl first to 30 goals!",
    "Toffoli fools Hill with GOAL from the Blue Line!",
    "SCORPION SAVES & SUPERSTAR ROBBERIES! | NHL Top Saves of Week 11",
    "The Goalies Are Having One of THOSE Weeks | Weird NHL Vol. 146",
    "Joey Daccord & Brandon Bussi | Extended Version | Conversations & Coffee",
    "Excitement for Outdoor Hockey in Utah | Road to the NHL Winter Classic | Episode 2",
    "Dan and Chris from Empty Netters join Never Offside | S3, Ep12",
    "Tour Düsseldorf's Christmas Market with the Ottawa Senators 🇩🇪🎄",
    "Ottawa Senators Mount Rushmore",
    "They Know Sid TOO Well! 💀",
    "Kings vs. Penguins | NHL Preseason Highlights | Sep 24, 2026",  # made up: another kind of game
])
def test_nhl_everything_else_is_dropped(title):
    assert c(title, "nhl", duration=600) is None


@pytest.mark.parametrize("title", [
    "Mahomes vs. Burrow! Kansas City Chiefs vs. Cincinnati Bengals FULL GAME | NFL 2026 Season Week 14",
    "GAME OF THE WEEK! Buffalo Bills vs. Green Bay Packers FULL GAME | NFL 2026 Season Week 14",
    "Brady vs. Mahomes Shootout! (Chiefs vs. Patriots Week 6 2018) | Throwback Game of the Week",
    "San Francisco 49ers vs Los Angeles Chargers | 2026 Week 15 Game Preview",
    "Seattle Seahawks vs Philadelphia Eagles  | 2026 Week 15 Game Preview",
    "Full Week 15 Game Previews | 2026 Season",
    "Brock Purdy Every Throw & Run | Week 15",
    "JOSH ALLEN & JORDAN LOVE WENT BAND FOR BAND!! | Bills vs Packers Week 14 Ending",
    "Texans vs Commanders Week 14 Overtime Finish!",
    "Broncos Jets Down to the wire ending | Week 14",
    "Can Patrick Mahomes Come Up BIG In The Clutch?! Chiefs vs Bengals Week 14 Ending",
    "Every Single Game Recap from Sunday Afternoon | 2026 NFL Season Week 14",
    "Best Plays From Sunday! | 2026 NFL Season Week 14",
    "Top 15 Plays of Week 14! | 2026 NFL Season",
    "Every Touchdown of Week 14 | 2026 NFL Season",
    "Jameson Williams' best plays from 2-TD, 135-yard game vs. Titans | Week 14",
    "Every catch from Jaxon Smith-Njigba's 3-TD, 171-yard game vs. Giants | Week 14",
    "Week 14 Mic'd Up! \"Holy catfish\" | Game Day All Access",
    "Lawrence OUT vs. Texans + Game Picks | The NFL Report",
    "NFL Power Rankings Week 15: Browns crack Top 10, Chiefs plummet",
    "Week 15 Playoff Bracket Revealed: Who’s In, Who’s out according to Next Gen Stats",
    "Justin Herbert to Derius Davis for the TD!!",
    "CHRISTIAN MCCAFFREY SKATES DOWN THE SIDELINE FOR 6!!",
    "Patriots Super Bowl Champ Long Snapper Lonie Paxton | NFL Players: Second Acts Podcast",
    # made up, on the real titles' model: another season's game, the preseason, a summary without its week
    "Kansas City Chiefs vs New England Patriots Game Highlights | 2018 NFL Season Week 6",
    "Dallas Cowboys vs Los Angeles Rams Game Highlights | 2026 NFL Preseason Week 2",
    "Dallas Cowboys vs Los Angeles Rams Game Highlights",
])
def test_nfl_everything_else_is_dropped(title):
    assert c(title, "nfl", duration=840) is None


def test_a_clip_is_no_summary():
    assert c("Islanders vs. Golden Knights | NHL Highlights | Dec 18, 2026", "nhl", duration=60) is None


# ---------- the NFL's weeks and play-off rounds ----------

@pytest.mark.parametrize("tail,md,stage", [
    ("2026 NFL Season Week 1", 1, None),
    ("NFL 2026 Season Week 18", 18, None),
    # The play-offs come in January: no title of them seen yet, these follow the league's wording of last season.
    ("NFL 2026 Season Wild Card Round", None, "WILD_CARD"),
    ("2026 NFL Season Super Wild Card Weekend", None, "WILD_CARD"),
    ("NFL 2026 Season Divisional Round", None, "DIVISIONAL"),
    ("2026 AFC Championship", None, "CONFERENCE"),
    ("NFL 2026 Season NFC Championship", None, "CONFERENCE"),
    ("Super Bowl LXI", None, "SUPER_BOWL"),
])
def test_nfl_week_and_stage(tail, md, stage):
    r = c(f"Buffalo Bills vs Kansas City Chiefs Game Highlights | {tail}", "nfl", when=datetime(2027, 1, 20, tzinfo=timezone.utc))
    assert (r.md, r.stage) == (md, stage)


def test_super_bowl_named_after_the_teams():
    r = c("Kansas City Chiefs vs. Philadelphia Eagles | Super Bowl LXI Game Highlights", "nfl",
          when=datetime(2027, 2, 15, tzinfo=timezone.utc))
    assert (r.teams, r.stage, r.md) == (("KC", "PHI"), "SUPER_BOWL", None)


def test_nfl_season():
    at = lambda y, m: datetime(y, m, 15, tzinfo=timezone.utc)
    assert [cl.nfl_season(at(2026, 9)), cl.nfl_season(at(2027, 2)), cl.nfl_season(at(2027, 8))] == [2026, 2026, 2027]


def test_balldontlie_nfl_games():
    """Its games as they came on 19 Dec 2026: the week, the home team; the play-offs numbered from 1 again."""
    team = lambda a, n: {"abbreviation": a, "full_name": n}
    g = lambda i, week, post, when: {"id": i, "week": week, "postseason": post, "date": when, "status": "Final",
                                     "home_team": team("LAC", "Los Angeles Chargers"), "visitor_team": team("SF", "San Francisco 49ers")}
    out = schedules.nfl_games([g(1, 15, False, "2026-12-18T01:15:00.000Z"), g(2, 1, True, "2027-01-10T21:30:00.000Z"),
                               g(3, 2, True, "2027-01-17T21:30:00.000Z"), g(4, 3, True, "2027-01-25T20:00:00.000Z"),
                               g(5, 4, True, "2027-02-01T20:00:00.000Z"), g(6, 5, True, "2027-02-08T23:30:00.000Z")])
    assert out[0] == (1, 1797556500, 15, None, ["LAC", "Los Angeles Chargers"], ["SF", "San Francisco 49ers"])  # « Final » without its score: no result
    assert [(x[0], x[2], x[3]) for x in out[1:]] == [(2, None, "WILD_CARD"), (3, None, "DIVISIONAL"), (4, None, "CONFERENCE"),
                                                     (6, None, "SUPER_BOWL")]  # 4, the Pro Bowl, is no game of ours
    assert schedules._key("nfl", ["LAC", "Los Angeles Chargers"]) == "LAC" and schedules._key("nfl", ["AFC", "AFC"]) is None


def _bdl(home, visitors, status="Final", post=True, venue="Bank of America Stadium"):
    side = lambda name, v: {f"{name}_score": v[0], **{f"{name}_q{i}": x for i, x in enumerate(v[1:5], 1)}, f"{name}_ot": v[5]}
    team = lambda a: {"abbreviation": a, "full_name": a}
    return {"id": 1256288, "week": 1, "postseason": post, "date": "2026-01-10T21:30:00.000Z", "status": status, "venue": venue,
            "home_team": team("CAR"), "visitor_team": team("LAR"), **side("home_team", home), **side("visitor_team", visitors)}


def test_balldontlie_nfl_scores_by_quarter():
    """The scores as balldontlie's free plan gave them on 19 Dec 2026 (last season's play-offs): a quarter without
    points is null, overtime is one more number on the side that scored in it, the status says « Final/OT »."""
    # Rams 34, Panthers 31 (10 Jan 2026)
    assert schedules.nfl_result(_bdl([31, None, 14, 3, 14, None], [34, 7, 10, 3, 14, None])) == (
        "FINISHED", 31, 34, {"q": [[0, 14, 3, 14], [7, 10, 3, 14]], "post": True, "venue": "Bank of America Stadium"})
    # Bills 30, Broncos 33 in overtime (17 Jan 2026): both sides get their overtime
    assert schedules.nfl_result(_bdl([33, 3, 17, 3, 7, 3], [30, 7, 3, 7, 13, None], "Final/OT", venue=None)) == (
        "FINISHED", 33, 30, {"q": [[3, 17, 3, 7, 3], [7, 3, 7, 13, 0]], "post": True})
    # quarters that do not add up to the score are left out; the score stays
    assert schedules.nfl_result(_bdl([31, 7, 14, 3, 14, None], [34, 7, 10, 3, 14, None], post=False, venue=None)) == ("FINISHED", 31, 34, None)
    assert schedules.nfl_result(_bdl([31, None, None, None, None, None], [34, None, None, None, None, None], post=False, venue=None)) == ("FINISHED", 31, 34, None)
    # not over, or over without its score: no result
    assert schedules.nfl_result(_bdl([7, 7, None, None, None, None], [3, 3, None, None, None, None], "3rd Quarter")) is None
    assert schedules.nfl_result(_bdl([None] * 6, [None] * 6)) is None
    game = schedules.nfl_games([_bdl([31, None, 14, 3, 14, None], [34, 7, 10, 3, 14, None])])[0]
    assert game[:6] == (1256288, 1768080600, None, "WILD_CARD", ["CAR", "CAR"], ["LAR", "LAR"])
    assert game[6:] == ("FINISHED", 31, 34, {"q": [[0, 14, 3, 14], [7, 10, 3, 14]], "post": True, "venue": "Bank of America Stadium"})


def test_nfl_scores_are_stored_for_the_pages_not_for_the_feed(monkeypatch):
    """schedules.fetch keeps the NFL's score and quarters in ext_matches (no match page reads them yet); the feed's
    game has none of it."""
    monkeypatch.setattr(catalog, "NORTH_AMERICA_OPEN", True)
    monkeypatch.setenv("BALLDONTLIE_KEY", "x")
    for name in ("uefa", "euroleague", "mls", "saudi", "j1", "superlig", "ao", "nba"):
        monkeypatch.setattr(schedules, name, lambda *a, **k: [])
    monkeypatch.setattr(schedules.cups, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.mma, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.nhl_pages, "games", lambda *a, **k: [])
    g = _bdl([31, None, 14, 3, 14, None], [34, 7, 10, 3, 14, None], post=False)
    g.update(week=15, date="2026-12-18T01:15:00.000Z", home_team={"abbreviation": "LAC", "full_name": "Los Angeles Chargers"},
             visitor_team={"abbreviation": "SF", "full_name": "San Francisco 49ers"})
    monkeypatch.setattr(schedules, "nfl", lambda now: schedules.nfl_games([g]))
    db = crawl.connect(":memory:")
    matches.ensure_schema(db)
    schedules.fetch(db, _ts(2026, 12, 19, 19))
    row = db.execute("SELECT status, score_home, score_away, home_key, away_key, matchday, details FROM ext_matches WHERE league='nfl'").fetchone()
    assert tuple(row)[:6] == ("FINISHED", 31, 34, "LAC", "SF", 15)
    assert json.loads(row["details"]) == {"q": [[0, 14, 3, 14], [7, 10, 3, 14]], "venue": "Bank of America Stadium"}
    assert "nfl" not in matches.EXT_PAGES and db.execute("SELECT COUNT(*) FROM games WHERE league='nfl'").fetchone()[0] == 0
    rows = [_row("a", "nfl", "San Francisco 49ers vs Los Angeles Chargers Highlights | 2026 NFL Season Week 15", _ts(2026, 12, 18, 5), 840)]
    game, = build.group_matches(_items(rows), build.fixtures(db), [])
    assert set(game) == {"id", "league", "home", "away", "date", "videos", "kickoff", "round", "teams"} and game["teams"] == ["LAC", "SF"]


# ---------- the teams ----------

def test_thirty_two_teams_each():
    for lg in ("nhl", "nfl"):
        assert len(TEAMS[lg]) == 32
        assert len({name for name, _ in TEAMS[lg].values()}) == 32  # the nicknames, the cards' names
        assert {k for k in BADGE_COLOURS if k.startswith(lg + ":")} == {f"{lg}:{k}" for k in TEAMS[lg]}
    assert all(len(k) == 3 for k in TEAMS["nhl"]) and all(len(k) in (2, 3) and k.isupper() for k in TEAMS["nfl"])
    assert TEAMS["nhl"]["UTA"][0] == "Mammoth"


@pytest.mark.parametrize("lg", ["nhl", "nfl"])
def test_every_team_is_found_by_its_nickname_and_its_full_name(lg):
    keys = list(TEAMS[lg])
    for i, key in enumerate(keys):
        other = keys[(i + 1) % 32]
        for spell in (lambda k: TEAMS[lg][k][0], lambda k: TEAMS[lg][k][1][-1].title(), lambda k: TEAMS[lg][k][0].upper()):
            a, b = spell(key), spell(other)
            title = (f"{a} vs. {b} | NHL Highlights | Dec 18, 2026" if lg == "nhl"
                     else f"{a} vs {b} Game Highlights | 2026 NFL Season Week 15")
            r = c(title, lg)
            assert r and r.teams == (key, other) and r.home == other, title


def test_shared_cities_and_nicknames_stay_in_their_league():
    # New York and Los Angeles have two teams in each league: only the full name or the nickname tells them
    assert c("New York Giants vs New York Jets Game Highlights | 2026 NFL Season Week 3", "nfl").teams == ("NYG", "NYJ")
    assert c("Los Angeles Rams vs Los Angeles Chargers Highlights | 2026 NFL Season Week 3", "nfl").teams == ("LAR", "LAC")
    assert c("Rangers vs. Islanders | NHL Highlights | Dec 18, 2026", "nhl").teams == ("NYR", "NYI")
    assert c("New York vs. Los Angeles Game Highlights | 2026 NFL Season Week 3", "nfl") is None
    # Jets, Panthers, Kings, Cardinals: one nickname, two leagues, each read on its own channel
    assert c("Jets vs. Panthers | NHL Highlights | Dec 18, 2026", "nhl").teams == ("WPG", "FLA")
    assert c("Carolina Panthers vs New York Jets Game Highlights | 2026 NFL Season Week 3", "nfl").teams == ("CAR", "NYJ")
    assert c("Kings vs. Rangers | NHL Highlights | Dec 18, 2026", "nhl").teams == ("LAK", "NYR")
    # the NBA's channel still reads its own Kings, and Knicks for New York
    r = c("KINGS at KNICKS | FULL GAME HIGHLIGHTS | December 18, 2026", "nba")
    assert (r.league, r.teams) == ("nba", ("SAC", "NYK"))
    r = c("Sacramento vs New York | Highlights", "nba")
    assert (r.league, r.teams) == ("nba", ("SAC", "NYK"))
    # and no other channel's title ever meets an NHL or NFL team: their names are not in the common index
    assert not [a for a, teams in cl._ALIASES.items() if any(lg in cl.OWN_TITLES for lg, _ in teams)]
    for alias in ("giants", "jets", "panthers", "49ers", "new york giants", "golden knights", "wild", "stars"):
        assert alias not in cl._ALIASES
    assert cl._ALIASES["rangers"] == [("scotprem", "RAN")] and cl._ALIASES["kings"] == [("nba", "SAC")]  # Glasgow's, Sacramento's
    assert c("Giants vs Jets | Highlights", "nba") is None
    assert c("Rangers vs Kings Highlights | Premier League", "skypl") is None
    assert cl.detect_cup_teams(cl.normalize("Rangers v Panthers | Europa League highlights"), "uel") is None


# ---------- the feed's entries ----------

def _row(vid, src, title, published, dur):
    return {"id": vid, "source": src, "title": title, "published": published, "enriched": 1, "duration": dur,
            "views": 1000, "region": None, "embeddable": 1}


def _items(rows):
    return [(r, classify(r["title"], S[r["source"]], duration=r["duration"],
                         published=datetime.fromtimestamp(r["published"], timezone.utc))) for r in rows]


def _ts(*a):
    return int(datetime(*a, tzinfo=timezone.utc).timestamp())


def test_nhl_feed_entry_like_the_nba():
    """One game a night from the title alone: the visitors first in the title, the home team in "home"; two
    meetings two nights in a row are two games; the round is the league's week."""
    rows = [_row("a", "nhl", "Islanders vs. Golden Knights | NHL Highlights | Dec 17, 2026", _ts(2026, 12, 18, 6), 600),
            _row("b", "nhl", "Golden Knights vs. Islanders | NHL Highlights | Dec 18, 2026", _ts(2026, 12, 19, 3), 610)]
    games = build.group_matches(_items(rows), {}, [])
    assert [(g["id"], g["home"], g["away"], g["teams"]) for g in games] == [
        ("nhl-nyi-vgk-20261217", "Golden Knights", "Islanders", ["VGK", "NYI"]),
        ("nhl-nyi-vgk-20261218", "Islanders", "Golden Knights", ["NYI", "VGK"])]
    assert all("_home" not in g and "kickoff" not in g and len(g["videos"]) == 1 for g in games)
    db = crawl.connect(":memory:")
    matches.ensure_schema(db)
    feed = {"leagues": [dict(lg) for lg in catalog.NORTH_AMERICA], "matches": games}
    rounds.annotate(db, feed, _ts(2026, 12, 19, 19))
    assert [g["round"] for g in games] == [{"week": 12}, {"week": 12}]
    nhl = feed["leagues"][0]
    assert nhl["sport"] == "hockey" and len(nhl["teams"]) == 32
    assert ["UTA", "Mammoth", "UTA", "#010101", "#6CACE4", "#6CACE4"] in nhl["teams"]
    assert all(len(t) == 6 for t in nhl["teams"])  # code, short name, abbreviation, background, text, ring


def test_nhl_weeks_then_series():
    g = lambda i, a, b, ts: {"id": i, "teams": [a, b], "date": ts}
    out = rounds.nhl_rounds([
        g("first", "TOR", "MTL", _ts(2026, 9, 30, 3)),   # Tuesday 29 September's game
        g("sun", "NYI", "VGK", _ts(2026, 12, 14, 6)),    # Sunday 13 December, out on Monday morning UTC: week 11
        g("mon", "NYI", "UTA", _ts(2026, 12, 15, 5)),
        g("r1", "TOR", "MTL", _ts(2027, 4, 20, 3)), g("r1b", "BOS", "FLA", _ts(2027, 4, 20, 3)),
        g("r2", "TOR", "BOS", _ts(2027, 5, 6, 3)),
    ])
    assert (out["first"], out["sun"], out["mon"]) == ({"week": 1}, {"week": 11}, {"week": 12})
    assert out["r1"] == {"stage": "FIRST_ROUND", "series": "MTL-TOR"} and out["r2"]["stage"] == "CONF_SEMIS"
    assert rounds.NHL_ROUNDS[-1] == "FINAL"  # « FINALS » reads « NBA Finals » in the apps


def test_nfl_feed_entry_from_the_title_alone():
    """Without a schedule: the week or the play-off round as the title says it, the home team second in the title."""
    rows = [_row("a", "nfl", "San Francisco 49ers vs Los Angeles Chargers Highlights | 2026 NFL Season Week 15", _ts(2026, 12, 18, 4), 840),
            _row("b", "nfl", "Buffalo Bills vs Kansas City Chiefs Game Highlights | NFL 2026 Season Divisional Round", _ts(2027, 1, 18, 4), 840)]
    week, playoff = build.group_matches(_items(rows), {}, [])
    assert (week["id"], week["home"], week["away"], week["teams"], week["round"]) == (
        "nfl-lac-sf-20261218", "Chargers", "49ers", ["LAC", "SF"], {"md": 15})
    assert (playoff["teams"], playoff["round"]) == (["KC", "BUF"], {"stage": "DIVISIONAL"})
    db = crawl.connect(":memory:")
    matches.ensure_schema(db)
    feed = {"leagues": [dict(lg) for lg in catalog.NORTH_AMERICA], "matches": [week, playoff]}
    rounds.annotate(db, feed, _ts(2027, 1, 19, 0))
    assert week["round"] == {"md": 15} and playoff["round"] == {"stage": "DIVISIONAL"}  # annotate leaves them
    nfl = feed["leagues"][1]
    assert nfl["sport"] == "american_football" and len(nfl["teams"]) == 32
    assert ["SF", "49ers", "SF", "#AA0000", "#FFFFFF", "#B3995D"] in nfl["teams"]


def test_nfl_feed_entry_with_the_schedule():
    """With balldontlie's games in ext_matches: the game is the fixture (its kick-off, its home team), and the
    round is the schedule's."""
    db = crawl.connect(":memory:")
    matches.ensure_schema(db)
    k = _ts(2026, 12, 18, 1, 15)
    for i, (md, stage, home, away, when) in enumerate([(15, None, "LAC", "SF", k), (None, "WILD_CARD", "SF", "LAC", _ts(2027, 1, 10, 21))]):
        db.execute("INSERT INTO ext_matches (id, league, kickoff, matchday, stage, home_key, away_key, updated) "
                   "VALUES (?, 'nfl', ?, ?, ?, ?, ?, 0)", (f"nfl:{i}", when, md, stage, home, away))
    rows = [_row("a", "nfl", "San Francisco 49ers vs Los Angeles Chargers Highlights | 2026 NFL Season Week 15", k + 4 * 3600, 840),
            _row("b", "nfl", "Los Angeles Chargers vs San Francisco 49ers Game Highlights | NFL 2026 Season Wild Card Round", _ts(2027, 1, 11, 1), 840),
            _row("c", "nfl", "Dallas Cowboys vs Los Angeles Rams Game Highlights | 2026 NFL Season Week 15", k + 4 * 3600, 840)]
    rejected = []
    games = build.group_matches(_items(rows), build.fixtures(db), rejected)
    assert [(g["teams"], g["kickoff"]) for g in games] == [(["LAC", "SF"], k), (["SF", "LAC"], _ts(2027, 1, 10, 21))]
    assert [x[0] for x in rejected] == ["c"]  # no fixture: no game
    feed = {"leagues": [dict(lg) for lg in catalog.NORTH_AMERICA], "matches": games}
    rounds.annotate(db, feed, _ts(2027, 1, 12, 0))
    assert [g["round"] for g in games] == [{"md": 15}, {"stage": "WILD_CARD"}]


def test_trim_keeps_two_nhl_weeks_and_four_nfl_weeks():
    now = _ts(2026, 12, 19, 19)
    game = lambda lg, days, rnd=None: {"league": lg, "date": now - days * 86400, "videos": [], **({"round": rnd} if rnd else {})}
    feed = {"matches": [game("nhl", 3), game("nhl", 13), game("nhl", 15)] + [game("nfl", 7 * i + 1, {"md": 15 - i}) for i in range(6)]}
    build.trim(feed, now)
    assert sorted(round((now - m["date"]) / 86400) for m in feed["matches"] if m["league"] == "nhl") == [3, 13]
    assert sorted(m["round"]["md"] for m in feed["matches"] if m["league"] == "nfl") == [12, 13, 14, 15]


# ---------- closed until their publication ----------

def _stored(db):
    for i, (src, title, dur) in enumerate([("nhl", "Islanders vs. Golden Knights | NHL Highlights | Dec 18, 2026", 600),
                                           ("nfl", "San Francisco 49ers vs Los Angeles Chargers Highlights | 2026 NFL Season Week 15", 840),
                                           ("nba", "SPURS at CAVALIERS | FULL GAME HIGHLIGHTS | December 18, 2026", 600)]):
        db.execute("INSERT INTO videos (id, source, title, description, published, duration, live, embeddable, enriched, first_seen) "
                   "VALUES (?,?,?,'',?,?,'none',1,1,0)", (f"v{i}", src, title, _ts(2026, 12, 19, 5), dur))
    db.commit()


def test_closed_until_their_publication(monkeypatch):
    """catalog.NORTH_AMERICA_OPEN: while it is False the crawler reads neither channel, no schedule is fetched for
    them, and the feed names neither league, even with their videos in the database."""
    monkeypatch.setattr(catalog, "NORTH_AMERICA_OPEN", False)
    assert catalog.closed_leagues() == {"nhl", "nfl"}
    assert not {"nhl", "nfl"} & {s.key for s in catalog.live_sources()}
    assert crawl.crawl.__defaults__[1] is catalog.LIVE_SOURCES
    db = crawl.connect(":memory:")
    matches.ensure_schema(db)
    _stored(db)
    feed = build.build_feed(db, _ts(2026, 12, 19, 19))
    assert {m["league"] for m in feed["matches"]} == {"nba"} and set(feed["sources"]) == {"nba"}
    # no schedule asked for the NFL, with balldontlie's key there
    asked = []
    monkeypatch.setenv("BALLDONTLIE_KEY", "x")
    for name in ("uefa", "euroleague", "mls", "saudi", "j1", "superlig", "ao", "nba"):
        monkeypatch.setattr(schedules, name, lambda *a, **k: [])
    monkeypatch.setattr(schedules.cups, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.mma, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules, "nfl", lambda *a, **k: asked.append("nfl") or [])
    # nor Wikipedia's pages for the NHL: no request leaves, no row and no standings are stored
    monkeypatch.setattr(schedules.nhl_pages, "_api", lambda params: asked.append("wikipedia") or {"query": {"pages": []}})
    schedules.fetch(db, _ts(2026, 12, 19, 19))
    assert asked == []
    assert db.execute("SELECT COUNT(*) FROM ext_matches WHERE league IN ('nhl', 'nfl')").fetchone()[0] == 0
    assert db.execute("SELECT COUNT(*) FROM meta WHERE k LIKE 'nhl%' OR k LIKE 'ext_fetched:n_l'").fetchone()[0] == 0
    # with Wikipedia's games stored all the same (the switch turned off again), the feed does not read them
    db.execute("INSERT INTO ext_matches (id, league, kickoff, home_key, away_key, updated) VALUES "
               "('nhl:20261218-VGK-NYI', 'nhl', 0, 'NYI', 'VGK', 0)")
    assert build.build_feed(db, _ts(2026, 12, 19, 19)) == feed
    db.execute("DELETE FROM ext_matches WHERE league='nhl'")
    monkeypatch.setattr(catalog, "NORTH_AMERICA_OPEN", True)
    db.execute("DELETE FROM meta WHERE k LIKE 'ext_fetched:%'")
    schedules.fetch(db, _ts(2026, 12, 19, 19))
    assert asked == ["nfl", "wikipedia"]  # the NHL's job asks for the revisions; none comes back, nothing is stored
    assert db.execute("SELECT COUNT(*) FROM ext_matches WHERE league='nhl'").fetchone()[0] == 0
    assert {"nhl", "nfl"} <= {s.key for s in catalog.live_sources()}


def test_the_catalog_closed_is_what_it_was():
    """As the module stands (the switch as committed): closed, the lists other modules read name neither league."""
    if catalog.NORTH_AMERICA_OPEN:
        pytest.skip("published")
    assert not {"nhl", "nfl"} & set(catalog.LEAGUE_KEYS)
    assert catalog.HOME_LEAGUES["US"] == catalog.HOME_LEAGUES["CA"] == ["nba", "mls"]
    assert not {"nhl", "nfl"} & {s.key for s in catalog.LIVE_SOURCES}
    assert catalog.LEAGUES[1]["key"] == "epl"


def test_the_catalog_open():
    """NORTH_AMERICA_OPEN=1 (or True in catalog.py): both leagues right after the NBA, in the home leagues of the
    United States and Canada after it, their channels read."""
    code = ("import json; from highlights import catalog as c; "
            "print(json.dumps([[l['key'] for l in c.LEAGUES[:3]], [l['sport'] for l in c.LEAGUES[1:3]], c.HOME_LEAGUES['US'], "
            "c.HOME_LEAGUES['CA'], sorted(s.key for s in c.LIVE_SOURCES if s.key in ('nhl', 'nfl')), "
            "[s.channel_id for s in c.SOURCES if s.key in ('nhl', 'nfl')]]))")
    out = subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True,
                         env={**os.environ, "NORTH_AMERICA_OPEN": "1"}, check=True).stdout
    assert json.loads(out) == [["nba", "nhl", "nfl"], ["hockey", "american_football"], ["nfl", "nba", "nhl", "mls"],
                               ["nfl", "nba", "nhl", "mls"], ["nfl", "nhl"],
                               ["UCqFMzb-4AUf6WAIbl132QKA", "UCDVYQ4Zhbm3S2dlz7P1GBDg"]]


def test_a_video_posted_twice_by_its_channel_is_one_version():
    """The EFL posts some short summaries twice: same title, same length, two ids (forge, 27 Dec 2026)."""
    posted = {}
    rows = [_row("JeP56J6DbRI", "efl", "Bolton Wanderers v Burnley Highlights", _ts(2026, 12, 26, 20), 150),
            _row("tB-dlTd8RhQ", "efl", "Bolton Wanderers v Burnley Highlights", _ts(2026, 12, 26, 20) + 28, 150),
            _row("long", "efl", "LATE DRAMA! | Bolton Wanderers v Burnley extended highlights", _ts(2026, 12, 26, 22), 620),
            _row("return", "efl", "Bolton Wanderers v Burnley Highlights", _ts(2027, 3, 2, 22), 150),  # months later
            _row("JeP56J6DbRI", "efl", "Bolton Wanderers v Burnley Highlights", _ts(2026, 12, 26, 20), 150)]
    assert [build._copy(posted, r) for r in rows] == [False, True, False, False, False]


def test_scotland_s_cups_are_not_its_league():
    for title in ("Hibernian v Rangers | Premier Sports Cup Final | Match Highlights",
                  "Celtic v Rangers | Scottish Cup Final | Highlights"):
        assert classify(title, S["beinau"], duration=300) is None, title
    assert classify("Hibernian v Rangers | Scottish Premiership | Match Highlights", S["beinau"], duration=300).league == "scotprem"
