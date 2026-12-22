"""The football leagues read on Wikipedia or at their organiser for the index (wikifoot.py, schedules.thaileague;
the user, 22 Dec 2026: « Mise en place du mode index pour toutes les compétitions en cours »).

tests/wikifoot/: Vietnamese Wikipedia's V.League page cut to its match boxes, Spanish Wikipedia's Clausura 2027 page
cut to its rounds, and the Thai League's six pages of games cut to the fields read, all as they were on 22 Dec 2026."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from highlights import build, crawl, matches, rugby, schedules

HERE = Path(__file__).parent / "wikifoot"
NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
FILES = {"Giải bóng đá Vô địch Quốc gia 2026–27": "vleague-2026", "Torneo Clausura 2027 (México)": "ligamx-2027"}


def get(lang, page):
    return (HERE / f"{FILES[page]}.wikitext").read_text()


def at(*a):
    return int(datetime(*a, tzinfo=timezone.utc).timestamp())


def thai(url):
    return json.loads((HERE / "thaileague-2026.json").read_text())[int(url.split("page=")[1].split("&")[0]) - 1]


def test_the_v_league_has_its_dated_games_in_vietnam_time():
    got = {g[0]: g for g in rugby.games("vleague", NOW, get)}
    assert len(got) == 147 and all(g[4][0] and g[5][0] for g in got.values())  # 21 rounds; 22 to 26 have no day yet
    assert got["20260904-DNI-TCV"][1] == at(2026, 9, 4, 11, 0)  # 18:00 in Vietnam
    assert got["20260904-DNI-TCV"][4] == ["DNI", "TPĐN"]
    untimed = [g for g in got.values() if g[9]]
    assert len(untimed) == 3 and all(g[9] == {"day": True} for g in untimed)  # a day, no hour yet


def test_liga_mx_reads_days_and_hours_that_cover_several_rows():
    assert rugby.games("ligamx", NOW, get) == []  # the Clausura's page is read from January
    got = {g[0]: g for g in rugby.games("ligamx", datetime(2027, 1, 2, tzinfo=timezone.utc), get)}
    assert len(got) == 150 and all(g[4][0] and g[5][0] and g[9] is None for g in got.values())
    assert got["20270109-ATL-QRO"][1] == at(2027, 1, 9, 1, 0)  # 8 de enero, 19:00 in Mexico City
    assert got["20270109-ATS-LEO"][1] == got["20270109-JUA-CAZ"][1] == at(2027, 1, 9, 3, 0)  # one « 21:00 » for two rows
    assert got["20270110-TIJ-GDL"][1] == at(2027, 1, 10, 3, 0)  # 9 de enero (a day for four rows), 21:00


def test_the_thai_league_follows_the_pages_of_its_own_api(monkeypatch):
    monkeypatch.setattr(schedules, "THAI_TOURNAMENTS", {2026: 224})
    calls = []

    def get_json(url):
        calls.append(url)
        return thai(url)

    got = schedules.thaileague(NOW, get_json)
    assert len(got) == 240 and len(calls) == 6 and "tournament=224" in calls[0]
    first = next(g for g in got if g[0] == 37419)
    assert first[1:4] == (at(2026, 9, 4, 12, 0), 1, None) and first[4] == ["PATTANI FC", "PTNFC"]  # 19:00 in Bangkok
    assert {schedules._key("thaileague", g[4]) for g in got} >= {"PAT", "BGP", "BUR"} and \
        None not in {schedules._key("thaileague", g[k]) for g in got for k in (4, 5)}
    assert schedules.thaileague(datetime(2027, 8, 1, tzinfo=timezone.utc), get_json) == []  # next season's id: to add


def _feed_db():
    db = crawl.connect(":memory:")
    matches.ensure_schema(db)
    return db


def test_past_the_last_game_of_a_handwritten_list_the_titles_make_the_games_again():
    db = _feed_db()
    for gid, kickoff, _, _, home, away, *_ in rugby.games("vleague", NOW, get):
        db.execute("INSERT INTO ext_matches (id, league, kickoff, home_key, away_key, updated) VALUES (?,?,?,?,?,?)",
                   (f"vleague:{gid}", "vleague", kickoff, home[0], away[0], 0))
    index = build.fixtures(db)
    last = index["vleague", build.PAST_END]
    assert last == at(2027, 3, 21, 12, 15) and ("thaileague", build.PAST_END) not in index

    class C:  # a classified video, as group_matches reads it
        league, teams, fmt, lang, day, home, md, stage = "vleague", ("HAN", "CAH"), "highlights", "vi", None, None, None, None

    def video(i, published):
        return ({"id": i, "source": "vleague", "title": i, "published": published, "enriched": 0, "duration": 0,
                 "views": 0, "region": None, "embeddable": 1}, C())

    rejected = []
    # In May (rounds 22 to 26, not dated on the page): no fixture, yet a game. In November: no fixture, no game.
    got = build.group_matches([video("ghost", at(2026, 11, 3, 12, 0)), video("may", at(2027, 5, 9, 14, 0))],
                              index, rejected)
    assert [m["videos"][0]["id"] for m in got] == ["may"] and [r[0] for r in rejected] == ["ghost"]
