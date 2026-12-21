"""The NHL's games, scores and standings from Wikipedia (nhl.py; the user, 20 Dec 2026: « Wikipédia »).

tests/nhl/*.wikitext: eight teams' season pages as they were on 20 Dec 2026 (their revisions below), cut to their
« Schedule » section and to the games these eight played among themselves until 31 December — the pages' four
shapes, and the mistakes they really held — and the standings' template, its tie-break rules cut."""
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from highlights import build, catalog, crawl, matches, nhl, schedules
from highlights.catalog import SOURCES_BY_KEY as S
from highlights.classify import classify
from highlights.teams import TEAMS

HERE = Path(__file__).parent / "nhl"
REVS = {"WPG": 1391902538, "MTL": 1392328863, "BUF": 1392330123, "TBL": 1392286062, "CAR": 1392350335,
        "NYR": 1391187464, "PIT": 1390481998, "COL": 1390482443}
NOW = datetime(2026, 12, 20, 2, 0, tzinfo=timezone.utc)


def page(key):
    return (HERE / f"{key}.wikitext").read_text()


def rows(key):
    got, problems = nhl.parse_team(page(key), key, 2026)
    assert problems == []
    return {(r["day"], r["opp"]): r for r in got}


def _ts(*a):
    return int(datetime(*a, tzinfo=timezone.utc).timestamp())


# ---------- the pages' names ----------

def test_thirty_two_pages_named_as_wikipedia_names_them():
    assert set(nhl.PAGES) == set(TEAMS["nhl"])
    assert nhl.title("MTL", 2026) == "2026–27 Montreal Canadiens season"  # an en dash, no accent
    assert nhl.title("UTA", 2026) == "2026–27 Utah Mammoth season"
    assert nhl.title("STL", 2026) == "2026–27 St. Louis Blues season"
    assert nhl.standings_title(2026) == "Template:2026–27 NHL standings"
    assert [nhl.season(datetime(y, m, 1, tzinfo=timezone.utc)) for y, m in ((2026, 9), (2027, 6), (2027, 7))] == [2026, 2026, 2027]


@pytest.mark.parametrize("cell,key", [
    ("[[2026–27 Boston Bruins season|Boston]]", "BOS"), ("Winnipeg", "WPG"), ("NY Islanders", "NYI"),
    ("[[2026–27 New York Rangers season|New York Rangers]]", "NYR"), ("Boston Bruins", "BOS"), ("St. Louis", "STL"),
    ("[[2026–27 Utah Mammoth season|Utah]]", "UTA"), ("Montréal", "MTL"), ("Colombus", "CBJ"), ("Vegas", "VGK"),
    ("Los Angeles", "LAK"), ("New York", None), ("[[Madison Square Garden]]", None),
])
def test_a_team_by_its_link_or_its_words(cell, key):
    assert nhl._team(cell) == key


# ---------- the four shapes ----------

def test_game_log_template_with_visitor_and_home():
    """Winnipeg: {{Game log section start|…|Game|Date|Visitor|Score|Home|OT|…}}, the score as visitors–home."""
    r = rows("WPG")
    assert len(r) == 8
    assert r[("20261005", "PIT")] == {"day": "20261005", "opp": "PIT", "home": False, "gf": 3, "ga": 2, "rec": [2, 0, 1]}
    assert r[("20261101", "CAR")] == {"day": "20261101", "opp": "CAR", "home": False, "gf": 0, "ga": 7, "rec": [4, 8, 3]}
    assert r[("20261103", "MTL")]["ot"] == "OT" and r[("20261103", "MTL")]["gf"] == 5  # won in overtime, away


def test_plain_table_with_visitor_and_home():
    """Montreal: « ! # !! Date !! Visitor !! Score !! Home !! OT !! … », without a Location column."""
    r = rows("MTL")
    assert len(r) == 14
    assert r[("20261218", "BUF")] == {"day": "20261218", "opp": "BUF", "home": False, "gf": 3, "ga": 4, "ot": "OT",
                                      "rec": [17, 12, 7]}
    assert r[("20261013", "BUF")]["ot"] == "SO" and r[("20261013", "BUF")]["home"]
    assert r[("20261231", "TBL")] == {"day": "20261231", "opp": "TBL", "home": False}  # not played yet: no score


def test_nested_tables_and_another_regular_season_heading():
    """Buffalo: a table a month inside a table, a « Logo » column, the goalie's record after his name — and a
    « Regular season » paragraph in the season's story, before the schedule's."""
    assert "=== Regular season ===" in page("BUF") and "===Regular season===" in page("BUF")
    r = rows("BUF")
    assert len(r) == 8
    assert r[("20261218", "MTL")] == {"day": "20261218", "opp": "MTL", "home": True, "gf": 4, "ga": 3, "ot": "OT",
                                      "rec": [17, 13, 5]}
    assert r[("20261222", "PIT")] == {"day": "20261222", "opp": "PIT", "home": False}


@pytest.mark.parametrize("key,game,want", [
    # « @ » before the opponent away from home, the page's own team's score first
    ("TBL", ("20261001", "NYR"), {"home": False, "gf": 1, "ga": 5, "rec": [0, 1, 0]}),
    ("TBL", ("20261122", "BUF"), {"home": True, "gf": 2, "ga": 6, "rec": [15, 6, 2]}),
    ("NYR", ("20261205", "COL"), {"home": True, "gf": 3, "ga": 4, "ot": "OT", "rec": [15, 12, 2]}),
    ("COL", ("20261007", "WPG"), {"home": False, "gf": 2, "ga": 3, "rec": [2, 1, 0]}),  # a plain table
    ("CAR", ("20261218", "COL"), {"home": False, "gf": 4, "ga": 3, "ot": "OT", "rec": [27, 5, 3]}),
    ("CAR", ("20261112", "SEA"), {"home": False, "gf": 4, "ga": 1, "rec": [15, 3, 2]}),  # « 20{{Note label…}} », in Finland
])
def test_opponent_and_score(key, game, want):
    assert rows(key)[game] == {"day": game[0], "opp": game[1], **want}


def test_the_arena_before_the_goalie():
    """Pittsburgh: « … OT | Arena | Decision | … », the goalie's record in brackets: only the Record column is the team's."""
    r = rows("PIT")
    assert r[("20261003", "MTL")] == {"day": "20261003", "opp": "MTL", "home": True, "gf": 6, "ga": 5, "ot": "OT",
                                      "rec": [2, 0, 0]}
    assert r[("20261215", "TBL")] == {"day": "20261215", "opp": "TBL", "home": True}  # « – » until the page is written


def test_the_preseason_is_not_read():
    for key in REVS:
        assert "Preseason" in page(key)
        assert min(day for day, _ in rows(key)) >= "20260929"


def test_rows_the_parser_cannot_read_are_reported():
    text = ("==Schedule and results==\n===Regular season===\n{| class=\"wikitable\"\n! # !! Date !! Visitor !! Score !! Home !! OT !! Record\n"
            "|- {{Game-won}}\n| 1 || October 2 || Winnipeg || 3–2 || Atlantis || || 1–0–0\n"
            "|- {{Game-lost}}\n| 2 || October 4 || [[2026–27 Boston Bruins season|Boston]] || 1–4 || Winnipeg || || 2–0–0\n"
            "|- {{Game-won}}\n| 3 || October 5 || Winnipeg || 2–2 || Detroit || || 2–0–1\n"
            "|- {{Game-won}}\n| 4 || October 7 || Winnipeg || 5–1 || Dallas || OT/SO? || 3–0–1\n|}\n")
    got, problems = nhl.parse_team(text, "WPG", 2026)
    assert [(r["day"], r.get("gf"), r.get("ga")) for r in got] == [("20261004", 4, 1), ("20261005", None, None), ("20261007", 5, 1)]
    assert len(problems) == 4 and "Atlantis" in problems[0] and "marked « lost »" in problems[1] and "2–2" in problems[2]
    assert "OT column" in problems[3] and "ot" not in got[2]
    assert nhl.parse_team("==Roster==\nnothing", "WPG", 2026) == ([], ["no « Regular season » under « Schedule »"])


# ---------- one game from two pages ----------

@pytest.fixture(scope="module")
def reconciled():
    got, issues = nhl.reconcile({k: list(rows(k).values()) for k in REVS})
    return {(g["day"], g["home"], g["away"]): g for g in got}, issues


def test_two_pages_one_game(reconciled):
    games, _ = reconciled
    # Montreal's plain table and Buffalo's nested one
    assert games[("20261218", "BUF", "MTL")] == {"day": "20261218", "home": "BUF", "away": "MTL", "score": [4, 3], "seen": 2,
                                                 "ot": "OT", "rec": [[17, 13, 5], [17, 12, 7]]}
    # Tampa Bay's « Opponent » and the Rangers' too
    assert games[("20261001", "NYR", "TBL")] == {"day": "20261001", "home": "NYR", "away": "TBL", "score": [5, 1], "seen": 2,
                                                 "rec": [[1, 1, 0], [0, 1, 0]]}
    assert games[("20261013", "MTL", "BUF")]["ot"] == "SO" and games[("20261013", "MTL", "BUF")]["score"] == [4, 3]
    assert len(games) == 42 and sum(1 for g in games.values() if g["score"]) == 35


def test_a_page_late_and_a_game_to_come(reconciled):
    games, issues = reconciled
    # 12 Dec: Tampa Bay's page has the score, Pittsburgh's was last written on the 9th
    assert games[("20261212", "TBL", "PIT")] == {"day": "20261212", "home": "TBL", "away": "PIT", "score": [1, 2], "seen": 1,
                                                 "ot": "OT", "rec": [[17, 10, 4], None]}
    # neither page: no score, and nothing to report
    assert games[("20261215", "PIT", "TBL")] == {"day": "20261215", "home": "PIT", "away": "TBL", "score": None, "seen": 0}
    assert games[("20261231", "TBL", "MTL")]["score"] is None
    assert not [i for i in issues if "TBL-PIT" in i or "PIT-TBL" in i]


def test_what_two_pages_disagree_on_is_reported(reconciled):
    games, issues = reconciled
    assert issues == ["20261112 CAR-SEA: on CAR's page only", "20261114 CAR-SEA: on CAR's page only",
                      "20261122 CAR-NYR: each page gives another home team",  # both say « @ »
                      "20261125 CAR-TBL: CAR's page says 1–3, TBL's page says 1–4"]
    assert games[("20261125", "TBL", "CAR")] == {"day": "20261125", "home": "TBL", "away": "CAR", "score": None, "seen": 0}
    # a game on one page only stays, as that page has it (Seattle's page is not among the eight)
    assert games[("20261112", "SEA", "CAR")]["score"] == [1, 4] and games[("20261112", "SEA", "CAR")]["seen"] == 1


def test_reconcile_rules():
    r = lambda day, opp, home, gf=None, ga=None, ot=None: {"day": day, "opp": opp, "home": home,
                                                           **({"gf": gf, "ga": ga, "rec": [1, 1, 0]} if gf is not None else {}),
                                                           **({"ot": ot} if ot else {})}
    # both say « away »: at home is the one whose page lacks a home game (two rows, none at home)
    got, issues = nhl.reconcile({"NYR": [r("20261122", "CAR", False, 2, 5), r("20261130", "BOS", False)],
                                 "CAR": [r("20261122", "NYR", False, 5, 2), r("20261201", "BOS", True)]})
    g = next(g for g in got if g["day"] == "20261122")
    assert (g["home"], g["away"], g["score"]) == ("NYR", "CAR", [2, 5])
    assert "20261122 CAR-NYR: each page gives another home team" in issues
    # « OT » on one page only: kept; « OT » and « SO »: the score without either
    got, issues = nhl.reconcile({"NSH": [r("20261024", "PIT", True, 3, 2, "OT")], "PIT": [r("20261024", "NSH", False, 2, 3)]})
    assert got[0]["ot"] == "OT" and issues == ["20261024 NSH-PIT: OT column: NSH: OT, PIT: —"]
    got, issues = nhl.reconcile({"TOR": [r("20261128", "PIT", True, 3, 2, "OT")], "PIT": [r("20261128", "TOR", False, 2, 3, "SO")]})
    assert got[0]["score"] == [3, 2] and "ot" not in got[0] and len(issues) == 1
    # the same game a day apart on the two pages: one game, on the home team's page's day
    got, issues = nhl.reconcile({"SJS": [r("20270313", "CBJ", False)], "CBJ": [r("20270314", "SJS", True)]})
    assert [(g["day"], g["home"], g["away"]) for g in got] == [("20270314", "CBJ", "SJS")]
    assert issues == ["CBJ-SJS: SJS's page says 20270313, CBJ's 20270314"]
    # two nights in a row, once in each rink: two games
    got, issues = nhl.reconcile({"NYI": [r("20261217", "VGK", True), r("20261218", "VGK", False)],
                                 "VGK": [r("20261217", "NYI", False), r("20261218", "NYI", True)]})
    assert [(g["day"], g["home"]) for g in got] == [("20261217", "NYI"), ("20261218", "VGK")] and issues == []


# ---------- the standings ----------

def test_standings():
    t = nhl.parse_standings((HERE / "standings.wikitext").read_text())
    assert t["updated"] == "2026-12-18"
    assert {c: list(t[c]) for c in "EW"} == {"E": ["Atlantic", "Metropolitan"], "W": ["Central", "Pacific"]}
    assert all(len(rows) == 8 for c in "EW" for rows in t[c].values())
    # key, wins, losses, overtime losses, points, games played, regulation wins, goals for and against
    assert t["E"]["Atlantic"][0] == ["OTT", 22, 10, 5, 49, 37, 19, 117, 102]
    assert t["E"]["Metropolitan"][0] == ["CAR", 27, 5, 3, 57, 35, 23, 142, 73]
    assert [r[0] for r in t["W"]["Central"]] == ["MIN", "COL", "UTA", "NSH", "DAL", "STL", "WPG", "CHI"]
    with pytest.raises(ValueError):
        nhl.parse_standings("|Atlantic={{#invoke:Sports table|main\n|team1=OTT|win_OTT=1|loss_OTT=0|OTloss_OTT=0\n}}")


# ---------- the job: what is asked of Wikipedia, what is stored ----------

class Wiki:
    """en.wikipedia.org's API as nhl._api sees it, from the fixtures; counts the requests."""

    def __init__(self):
        self.asked = []
        self.revs = {nhl.title(k, 2026): rev for k, rev in REVS.items()}
        self.revs[nhl.standings_title(2026)] = 1392347685
        self.text = {nhl.title(k, 2026): page(k) for k in REVS}
        self.text[nhl.standings_title(2026)] = (HERE / "standings.wikitext").read_text()

    def __call__(self, params):
        titles = params["titles"].split("|")
        self.asked.append((params["rvprop"], titles))
        pages = []
        for t in titles:
            if t not in self.revs:
                pages.append({"title": t, "missing": True})
            elif "content" in params["rvprop"]:
                pages.append({"title": t, "revisions": [{"revid": self.revs[t], "slots": {"main": {"content": self.text[t]}}}]})
            else:
                pages.append({"title": t, "revisions": [{"revid": self.revs[t]}]})
        return {"query": {"pages": pages}}


@pytest.fixture
def wiki(monkeypatch):
    w = Wiki()
    monkeypatch.setattr(nhl, "_api", w)
    monkeypatch.setattr(nhl, "MIN_ROWS", 5)  # the fixtures are a few rows of each page
    monkeypatch.setattr(nhl.time, "sleep", lambda s: None)
    monkeypatch.setattr(catalog, "NORTH_AMERICA_OPEN", True)
    monkeypatch.delenv("BALLDONTLIE_KEY", raising=False)
    monkeypatch.setattr(schedules, "_balldontlie_key", lambda: None)
    for name in ("uefa", "euroleague", "mls", "saudi", "j1", "superlig", "ao"):
        monkeypatch.setattr(schedules, name, lambda *a, **k: [])
    monkeypatch.setattr(schedules.cups, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.mma, "games", lambda *a, **k: [])
    return w


def _db():
    db = crawl.connect(":memory:")
    matches.ensure_schema(db)
    return db


def test_the_job_stores_games_in_the_nbas_shape(wiki):
    db = _db()
    schedules.fetch(db, int(NOW.timestamp()))
    # one request for the 33 revisions, one for the text of the nine pages there are
    assert [(what, len(titles)) for what, titles in wiki.asked] == [("ids", 33), ("ids|content", 9)]
    g = dict(db.execute("SELECT * FROM ext_matches WHERE id='nhl:20261218-MTL-BUF'").fetchone())
    assert (g["league"], g["home_key"], g["away_key"], g["home_name"], g["away_name"]) == (
        "nhl", "BUF", "MTL", "Buffalo Sabres", "Montreal Canadiens")
    assert (g["status"], g["score_home"], g["score_away"], g["matchday"], g["stage"]) == ("FINISHED", 4, 3, None, None)
    assert json.loads(g["details"]) == {"timed": False, "day": "2026-12-18", "seen": 2, "ot": "OT",
                                        "rec": [[17, 13, 5], [17, 12, 7]]}
    assert g["kickoff"] == _ts(2026, 12, 18, 17)  # noon in New York: the pages give no hour ("timed": false)
    # a game to come, and one whose two pages give two scores: there, without a score
    for gid in ("nhl:20261231-MTL-TBL", "nhl:20261125-CAR-TBL"):
        g = db.execute("SELECT status, score_home, score_away, details FROM ext_matches WHERE id=?", (gid,)).fetchone()
        assert tuple(g)[:3] == (None, None, None) and "seen" not in json.loads(g["details"])
    assert db.execute("SELECT COUNT(*), COUNT(score_home) FROM ext_matches WHERE league='nhl'").fetchone()[:] == (42, 35)
    # the standings, beside
    table = json.loads(db.execute("SELECT v FROM meta WHERE k='nhl_standings'").fetchone()[0])
    assert table["updated"] == "2026-12-18" and table["read"] == int(NOW.timestamp())
    assert table["W"]["Central"][0][:5] == ["MIN", 24, 7, 6, 54]
    # no match page reads them yet: the view the pages are made from leaves the NHL out
    assert "nhl" not in matches.EXT_PAGES
    assert db.execute("SELECT COUNT(*) FROM games WHERE league='nhl'").fetchone()[0] == 0


def test_only_the_pages_that_changed_are_read_again(wiki):
    db = _db()
    now = int(NOW.timestamp())
    schedules.fetch(db, now)
    schedules.fetch(db, now + 900)  # the next run, a quarter of an hour later: not yet
    assert len(wiki.asked) == 2
    schedules.fetch(db, now + 3600)  # an hour later: the revisions only, nothing changed
    assert [(what, len(titles)) for what, titles in wiki.asked[2:]] == [("ids", 33)]
    assert db.execute("SELECT COUNT(*) FROM ext_matches WHERE league='nhl'").fetchone()[0] == 42
    # Pittsburgh's page is written at last: its text alone is read, and the game of the 12th is on both pages
    t = nhl.title("PIT", 2026)
    wiki.revs[t] += 1
    wiki.text[t] = wiki.text[t].replace("| 33 || December 12 || Pittsburgh || – ||", "| 33 || December 12 || Pittsburgh || 2–1 ||", 1)
    assert wiki.text[t] != page("PIT")
    schedules.fetch(db, now + 7200)
    assert wiki.asked[3:] == [("ids", wiki.asked[0][1]), ("ids|content", [t])]
    g = db.execute("SELECT score_home, score_away, details FROM ext_matches WHERE id='nhl:20261212-PIT-TBL'").fetchone()
    assert (g[0], g[1], json.loads(g[2])["seen"]) == (1, 2, 2)


def test_a_page_that_lost_its_table_keeps_its_rows(wiki):
    db = _db()
    now = int(NOW.timestamp())
    schedules.fetch(db, now)
    t = nhl.title("MTL", 2026)
    wiki.revs[t] += 1
    wiki.text[t] = "==Schedule and results==\n===Regular season===\nSee the league's site.\n"
    schedules.fetch(db, now + 3600)
    assert db.execute("SELECT COUNT(*) FROM ext_matches WHERE league='nhl'").fetchone()[0] == 42
    assert db.execute("SELECT score_home FROM ext_matches WHERE id='nhl:20261218-MTL-BUF'").fetchone()[0] == 4


def test_a_failure_stops_this_schedule_only(wiki, monkeypatch):
    db = _db()

    def lagging(params):
        raise ValueError("wikipedia: maxlag: Waiting for a database server: 6 seconds lagged")
    monkeypatch.setattr(nhl, "_api", lagging)
    monkeypatch.setattr(schedules, "mls", lambda now: [("1", 100, 1, None, ["Columbus Crew", "Columbus"], ["Inter Miami CF", "Miami"])])
    assert schedules.fetch(db, int(NOW.timestamp())) == 1  # the MLS's game is stored all the same
    assert db.execute("SELECT 1 FROM meta WHERE k='ext_fetched:nhl'").fetchone() is None  # asked again at the next run


def test_a_game_moved_leaves_no_row_behind(wiki):
    db = _db()
    now = int(NOW.timestamp())
    schedules.fetch(db, now)
    for key in ("TBL", "MTL"):  # 31 December's game is moved to 2 January on both pages
        t = nhl.title(key, 2026)
        wiki.revs[t] += 1
        assert "December 31" in wiki.text[t]
        wiki.text[t] = wiki.text[t].replace("December 31", "January 2")
    schedules.fetch(db, now + 3600)
    ids = [r[0] for r in db.execute("SELECT id FROM ext_matches WHERE league='nhl' AND home_key='TBL' AND away_key='MTL' ORDER BY id")]
    assert ids == ["nhl:20270102-MTL-TBL"]  # « day-visitors-home »: the row of the 31st is gone


# ---------- the feed: the home team and the day, nothing else ----------

def _row(vid, title, published, dur=600):
    return {"id": vid, "source": "nhl", "title": title, "published": published, "enriched": 1, "duration": dur,
            "views": 1000, "region": None, "embeddable": 1}


def _items(rows):
    return [(r, classify(r["title"], S["nhl"], duration=r["duration"],
                         published=datetime.fromtimestamp(r["published"], timezone.utc))) for r in rows]


def test_the_pages_say_who_is_at_home_and_on_which_day(wiki):
    db = _db()
    schedules.fetch(db, int(NOW.timestamp()))
    days = nhl.index(db)
    assert sorted(days[frozenset(("MTL", "BUF"))]) == [("20261013", "MTL"), ("20261017", "MTL"), ("20261218", "BUF")]
    videos = [
        _row("a", "Canadiens vs. Sabres | NHL Highlights | Dec 18, 2026", _ts(2026, 12, 19, 3)),
        # made up, for the rule: the home team first in a title, and a title dated a day late
        _row("b", "Penguins vs. Canadiens | NHL Highlights | Oct 3, 2026", _ts(2026, 10, 4, 3)),
        _row("c", "Lightning vs. Rangers | NHL Highlights | Oct 2, 2026", _ts(2026, 10, 2, 3)),
        # a game the pages do not have (Seattle's page is not among the fixtures): the title's word
        _row("d", "Kraken vs. Ducks | NHL Highlights | Dec 18, 2026", _ts(2026, 12, 19, 5)),
    ]
    games = build.group_matches(_items(videos), {}, [], days)
    assert [(g["id"], g["teams"], g["home"], g["away"]) for g in games] == [
        ("nhl-buf-mtl-20261218", ["BUF", "MTL"], "Sabres", "Canadiens"),
        ("nhl-mtl-pit-20261003", ["PIT", "MTL"], "Penguins", "Canadiens"),
        ("nhl-nyr-tbl-20261001", ["NYR", "TBL"], "Rangers", "Lightning"),
        ("nhl-ana-sea-20261218", ["ANA", "SEA"], "Ducks", "Kraken")]
    # nothing of the pages in the feed's game: no score, no kick-off (the pages give no hour)
    assert all(set(g) == {"id", "league", "home", "away", "date", "videos", "teams"} for g in games)
    # without the pages (the first run, or a failure): the titles alone, as before
    assert [g["teams"] for g in build.group_matches(_items(videos[:2]), {}, [], {})] == [["BUF", "MTL"], ["MTL", "PIT"]]


def test_french_and_english_summaries_are_one_game(wiki):
    db = _db()
    schedules.fetch(db, int(NOW.timestamp()))
    videos = [_row("fr", "Canadiens vs Sabres 18/12/26 | Faits saillants", _ts(2026, 12, 19, 3, 33)),
              _row("en", "Canadiens vs. Sabres | NHL Highlights | Dec 18, 2026", _ts(2026, 12, 19, 4))]
    for days in (nhl.index(db), None):
        games = build.group_matches(_items(videos), {}, [], days)
        assert len(games) == 1 and games[0]["id"] == "nhl-buf-mtl-20261218" and games[0]["teams"] == ["BUF", "MTL"]
        assert [(v["id"], v["lang"], v["src"]) for v in games[0]["videos"]] == [("fr", "fr", "nhl"), ("en", "en", "nhl")]


def test_closed_no_request_and_no_row(wiki, monkeypatch):
    monkeypatch.setattr(catalog, "NORTH_AMERICA_OPEN", False)
    db = _db()
    schedules.fetch(db, int(NOW.timestamp()))
    assert wiki.asked == []
    assert db.execute("SELECT COUNT(*) FROM ext_matches WHERE league='nhl'").fetchone()[0] == 0
    assert db.execute("SELECT COUNT(*) FROM meta WHERE k LIKE 'nhl%'").fetchone()[0] == 0
