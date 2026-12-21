"""Tennis: the Australian Open's titles matched to the organiser's singles draws."""
import sqlite3
from datetime import datetime, timezone

from highlights import build, crawl
from highlights.catalog import SOURCES_BY_KEY
from highlights.classify import classify
from highlights.matches import ensure_schema
from highlights.schedules import ao_draw, player_key

AO = SOURCES_BY_KEY["ausopen"]
JAN20 = int(datetime(2026, 1, 20, 2, tzinfo=timezone.utc).timestamp())


def test_titles():
    c = classify("Carlos Alcaraz v Novak Djokovic Extended Highlights | Australian Open 2026 Final", AO, duration=487)
    assert (c.league, c.teams, c.fmt, c.stage) == ("ao", ("Carlos Alcaraz", "Novak Djokovic"), "extended", "FINAL")
    c = classify("Coco Gauff v Kamilla Rakhimova Highlights | Australian Open 2026 First Round", AO, duration=200)
    assert (c.fmt, c.stage) == ("short", "LAST_128")
    for title in ("Kubler/Polmans v Harrison/Skupski Highlights | Australian Open 2026 Final",
                  "Day 15 Highlights | Presented by Chubb | Australian Open 2026",
                  "Maddison Inglis v Iga Swiatek Full Match | Australian Open 2026 Fourth Round",
                  "Maddison Inglis Press Conference | Australian Open 2026 Fourth Round",
                  "A Player v B Player Highlights | Australian Open 2026 Qualifying First Round"):
        assert classify(title, AO, duration=200) is None, title


def test_names():
    assert player_key("Félix Auger-Aliassime") == "felix-auger-aliassime"
    assert build.same_player("Alexander Shevchenko", "Aleksandr Shevchenko")
    assert build.same_player("Guiomar Maristany", "Guiomar Maristany Zuleta De Reales")
    assert not build.same_player("Polina Kudermetova", "Veronika Kudermetova")
    assert not build.same_player("Martin De la Puente", "Mattia De la Sala")  # only the particles in common


def _db():
    db = crawl.connect(":memory:")
    ensure_schema(db)
    for gid, stage, home, away, details in (
            ("2026-WS-1-1-17", "LAST_128", "Coco Gauff", "Kamilla Rakhimova", None),
            ("2026-MS-1-1-1", "LAST_128", "Aleksandr Shevchenko", "Elias Ymer",
             '{"players": [{"name": "Aleksandr Shevchenko", "short": "Shevchenko"}, {"name": "Elias Ymer"}]}')):
        db.execute("INSERT INTO ext_matches (id, league, kickoff, stage, home_key, away_key, updated, home_name, "
                   "away_name, details) VALUES (?,?,?,?,?,?,?,?,?,?)",
                   (f"ao:{gid}", "ao", JAN20, stage, player_key(home), player_key(away), 0, home, away, details))
    return db


def _video(db, vid, title, after=3 * 3600):
    db.execute("INSERT INTO videos (id, source, title, published, duration, enriched, first_seen) "
               "VALUES (?,?,?,?,?,1,0)", (vid, "ausopen", title, JAN20 + after, 220))


def test_draw_games():
    db = _db()
    _video(db, "a", "Coco Gauff v Kamilla Rakhimova Highlights | Australian Open 2026 First Round")
    _video(db, "b", "Coco Gauff v Kamilla Rakhimova Extended Highlights | Australian Open 2026 First Round")
    _video(db, "c", "Elias Ymer v Alexander Shevchenko Highlights | Australian Open 2026 First Round")
    _video(db, "d", "Coco Gauff v Kamilla Rakhimova Highlights | Australian Open 2026 Second Round")  # wrong round
    _video(db, "e", "Martin De la Puente v Tokito Oda Highlights | Australian Open 2026 Final")  # wheelchair
    _video(db, "f", "Elias Ymer v Alexander Shevchenko Highlights | Australian Open 2026 First Round", after=-600)
    rejected = []
    games = build.group_matches(build._classified_videos(db, 0), build.fixtures(db), rejected)
    by = {(g["home"], g["away"]): g for g in games}
    # The draw's order, not the title's (« Elias Ymer v Alexander Shevchenko »): titles often put the winner first.
    assert set(by) == {("Coco Gauff", "Kamilla Rakhimova"), ("Aleksandr Shevchenko", "Elias Ymer")}
    gauff = by[("Coco Gauff", "Kamilla Rakhimova")]
    assert gauff["draw"] == "WS" and gauff["teams"] == ["coco-gauff", "kamilla-rakhimova"]
    assert [v["id"] for v in gauff["videos"]] == ["a", "b"] and gauff["short"] == ["Gauff", "Rakhimova"]
    assert gauff["round"] == {"stage": "LAST_128"}
    ymer = by[("Aleksandr Shevchenko", "Elias Ymer")]
    assert ymer["draw"] == "MS" and ymer["short"] == ["Shevchenko", "Ymer"]
    assert {r[0] for r in rejected} == {"d", "e", "f"}


def test_no_draw_no_game():
    db = crawl.connect(":memory:")
    ensure_schema(db)
    _video(db, "a", "Coco Gauff v Kamilla Rakhimova Highlights | Australian Open 2026 First Round")
    assert build.group_matches(build._classified_videos(db, 0), build.fixtures(db), []) == []


def test_names_in_chinese_order():
    assert build.same_player("Zhuoxuan Bai", "Bai Zhuoxuan")


WIKI = """{{8TeamBracket-Tennis5
| RD1=Quarterfinals
| RD2=Semifinals
| RD1-team1='''{{flagicon|ESP}} [[Carlos Alcaraz]]'''
| RD1-team2={{flagicon|AUS}} [[Alex de Minaur]]
| RD1-team3={{flagicon|USA}} [[Tommy Paul (tennis)|T Paul]]
| RD1-team4='''{{flagicon|CHN}} [[Bai Zhuoxuan|Z Bai]]'''
| RD2-team1={{flagicon|ESP}} [[Carlos Alcaraz]]
| RD2-team2=
}}
{{16TeamBracket-Compact-Tennis3
| RD1=First round
| RD1-team01={{flagicon|}} [[Aryna Sabalenka|A Sabalenka]]
| RD1-team02={{flagicon|FRA}} [[Tiantsoa Rakotomanga Rajaonah|T Rakotomanga Rajaonah]]
}}"""


def test_wikipedia_draw():
    games = ao_draw(WIKI, 2026, "MS")
    assert [(g[0], g[3], g[4][1], g[5][1]) for g in games] == [
        ("2026-MS-0-1-1", "QUARTER_FINALS", "Carlos Alcaraz", "Alex de Minaur"),
        ("2026-MS-0-1-3", "QUARTER_FINALS", "Tommy Paul", "Bai Zhuoxuan"),
        ("2026-MS-1-1-1", "LAST_128", "Aryna Sabalenka", "Tiantsoa Rakotomanga Rajaonah")]  # the semi: one player yet
    assert games[2][1] == int(datetime(2026, 1, 18, 0, tzinfo=timezone.utc).timestamp())  # 11:00 in Melbourne


FINAL = """{{8TeamBracket-Tennis5
| RD3=Final
| RD3-seed01=1
| RD3-team01='''{{flagicon|ESP}} [[Carlos Alcaraz]]'''
| RD3-score01-1=2
| RD3-score01-2='''6'''
| RD3-score01-3='''6'''
| RD3-score01-4='''7'''
| RD3-seed02=4
| RD3-team02={{flagicon|SRB}} [[Novak Djokovic]]
| RD3-score02-1='''6'''
| RD3-score02-2=2
| RD3-score02-3=3
| RD3-score02-4=5
}}
{{16TeamBracket-Compact-Tennis3
| RD1=First round
| RD1-seed01=WC
| RD1-team01='''{{flagicon|AUS}} [[Priscilla Hon|P Hon]]'''
| RD1-score01-1='''6'''
| RD1-score01-2=6<sup>5</sup>
| RD1-score01-3='''2'''
| RD1-team02={{flagicon|CAN}} [[Marina Stakusic|M Stakusic]]
| RD1-score02-1=3
| RD1-score02-2='''7<sup>7</sup>'''
| RD1-score02-3=1<sup>r</sup>
}}"""


def test_wikipedia_result():
    final, first = ao_draw(FINAL, 2026, "MS")
    assert final[6:9] == ("FINISHED", 3, 1)
    assert final[9] == {"players": [{"name": "Carlos Alcaraz", "short": "Alcaraz", "country": "ESP", "seed": "1"},
                                    {"name": "Novak Djokovic", "short": "Djokovic", "country": "SRB", "seed": "4"}],
                        "sets": [[2, 6], [6, 2], [6, 3], [7, 5]], "winner": 0}
    # A retirement: the third set unfinished counts for nobody, the winner is the one in bold.
    assert first[6:9] == ("FINISHED", 1, 1) and first[9]["winner"] == 0 and first[9]["end"] == "ret"
    assert first[9]["sets"] == [[6, 3], [6, 7], [2, 1]] and first[9]["players"][0]["seed"] == "WC"


def test_schedules_before_the_details_column():
    """A database from before 16 Dec 2026 (no ext_matches.details yet): the other leagues keep their schedules."""
    db = crawl.connect(":memory:")
    db.execute("CREATE TABLE ext_matches (id TEXT PRIMARY KEY, league TEXT, kickoff INTEGER, home_key TEXT, "
               "away_key TEXT, stage TEXT, home_name TEXT, away_name TEXT)")
    db.execute("INSERT INTO ext_matches VALUES ('mls:1', 'mls', 100, 'CLB', 'MIA', NULL, NULL, NULL)")
    assert build.fixtures(db) == {("mls", frozenset(("CLB", "MIA"))): [(100, "mls:1", "CLB")]}


def test_tournament_tile_only_with_games():
    """No « Australian Open » in the feed's leagues while it has no game: the published apps don't know tennis."""
    db = crawl.connect(":memory:")
    ensure_schema(db)
    keys = {lg["key"] for lg in build.build_feed(db, JAN20)["leagues"]}
    assert "ao" not in keys and "ligue1" in keys
    db = _db()
    _video(db, "a", "Coco Gauff v Kamilla Rakhimova Highlights | Australian Open 2026 First Round")
    assert "ao" in {lg["key"] for lg in build.build_feed(db, JAN20 + 3600)["leagues"]}
