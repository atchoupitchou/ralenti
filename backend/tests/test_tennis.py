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
    for gid, stage, home, away in (("2026-WS-1-1-17", "LAST_128", "Coco Gauff", "Kamilla Rakhimova"),
                                   ("2026-MS-1-1-1", "LAST_128", "Aleksandr Shevchenko", "Elias Ymer")):
        db.execute("INSERT INTO ext_matches (id, league, kickoff, stage, home_key, away_key, updated, home_name, "
                   "away_name) VALUES (?,?,?,?,?,?,?,?,?)",
                   (f"ao:{gid}", "ao", JAN20, stage, player_key(home), player_key(away), 0, home, away))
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
    assert set(by) == {("Coco Gauff", "Kamilla Rakhimova"), ("Elias Ymer", "Aleksandr Shevchenko")}
    gauff = by[("Coco Gauff", "Kamilla Rakhimova")]
    assert gauff["draw"] == "WS" and gauff["teams"] == ["coco-gauff", "kamilla-rakhimova"]
    assert [v["id"] for v in gauff["videos"]] == ["a", "b"]
    assert by[("Elias Ymer", "Aleksandr Shevchenko")]["draw"] == "MS"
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
