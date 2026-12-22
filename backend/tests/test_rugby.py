"""Rugby's games from Wikipedia (rugby.py; the user, 22 Dec 2026: « Mise en place du mode index pour toutes les
compétitions en cours »).

tests/rugby/*.wikitext: the four pages of the 2026 Nations Championship as they were on 22 Dec 2026, cut to their
match boxes and, in each, to the lines the parser reads (day, hour, teams, score)."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pytest

from highlights import build, cross, matches, rugby, schedules

HERE = Path(__file__).parent / "rugby"
NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
FILES = {("en", "2026 Nations Championship"): "nc-2026", ("en", "2026 Nations Championship Southern Hemisphere Series"): "nc-2026-south",
         ("en", "2026 Nations Championship Northern Hemisphere Series"): "nc-2026-north",
         ("fr", "Championnat des nations 2026"): "nc-2026-fr"}


def get(lang, page):
    return (HERE / f"{FILES[lang, page]}.wikitext").read_text()


def at(*a):
    return int(datetime(*a, tzinfo=timezone.utc).timestamp())


def test_the_edition_has_its_42_games_with_their_hour_in_utc():
    games = {g[0]: g for g in rugby.games("nationschamp", NOW, get)}
    assert len(games) == 42
    assert games["20261106-IRL-ARG"][1:] == (at(2026, 11, 6, 20, 10), None, None, ["IRL"], ["ARG"])  # « IRE » is our IRL
    assert games["20260704-NZL-FRA"][1] == at(2026, 7, 4, 7, 10)  # 19:10 NZST (UTC+12)
    assert games["20260704-ARG-SCO"][1] == at(2026, 7, 4, 19, 10)  # 16:10 ART (UTC-03)
    assert games["20261129-RSA-FRA"][1] == at(2026, 11, 29, 16, 40)  # the final


def test_the_french_page_gives_the_same_42_games_at_the_same_minute():
    en = rugby.games("nationschamp", NOW, get)
    fr = {}
    for _, league, kickoff, home, away, *_ in rugby.second("nationschamp", NOW, get):
        assert league == "nationschamp" and home and away
        fr.setdefault(frozenset((home, away)), []).append(kickoff)
    assert sum(len(v) for v in fr.values()) == 42
    for _, kickoff, _, _, (home,), (away,) in en:  # a final on neutral ground: the pages may swap the sides
        assert kickoff in fr[frozenset((home, away))]


def test_between_two_editions_nothing_is_read_and_an_empty_page_is_an_error():
    assert rugby.pages(rugby.EN_PAGES, "nationschamp", datetime(2027, 3, 31, tzinfo=timezone.utc))
    assert rugby.pages(rugby.EN_PAGES, "nationschamp", datetime(2027, 4, 1, tzinfo=timezone.utc)) == ()
    assert rugby.games("nationschamp", datetime(2027, 6, 1, tzinfo=timezone.utc), get) == []
    with pytest.raises(ValueError):
        rugby.games("nationschamp", NOW, lambda lang, page: "a page without a box")


def _db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
    matches.ensure_schema(db)
    return db


def test_the_games_are_stored_once_a_day_and_a_video_joins_its_game_only(monkeypatch):
    db, calls = _db(), []

    def wikitext(lang, page):
        calls.append(page)
        return get(lang, page)

    monkeypatch.setattr(rugby, "wikitext", wikitext)
    monkeypatch.setattr(schedules, "ao_active", lambda now: False)
    for name in ("uefa", "euroleague", "mls", "saudi", "j1", "superlig"):  # the other sources are not this test's
        monkeypatch.setattr(schedules, name, lambda *a, **k: [])
    monkeypatch.setattr(schedules.cups, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.mma, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.nhl_pages, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules, "_balldontlie_key", lambda: None)
    now = int(NOW.timestamp())
    schedules.fetch(db, now)
    assert db.execute("SELECT COUNT(*), COUNT(status) FROM ext_matches WHERE league='nationschamp'").fetchone() == (42, 0)
    assert db.execute("SELECT home_key, away_key, kickoff FROM ext_matches WHERE id='nationschamp:20261114-IRL-FIJ'").fetchone() \
        == ("IRL", "FIJ", at(2026, 11, 14, 20, 10))
    schedules.fetch(db, now + 3600)
    assert len(calls) == 3  # not read again within the day
    index = build.fixtures(db)
    assert "nationschamp" in build.INDEX_LEAGUES
    # Ireland – Fiji was played on 14 Nov: its videos of the 15th and of the 17th are the same game's
    one = build.fixture_of(index, "nationschamp", ("IRL", "FIJ"), at(2026, 11, 15, 9, 0))
    assert one and one == build.fixture_of(index, "nationschamp", ("FIJ", "IRL"), at(2026, 11, 17, 18, 0))
    assert one[0] == "nationschamp:20261114-IRL-FIJ" and one[2] == "IRL"
    # England – New Zealand, twice a week apart: each video goes to the latest game begun
    assert build.fixture_of(index, "nationschamp", ("ENG", "NZL"), at(2026, 11, 22, 9, 0))[0].startswith("nationschamp:20261121")
    assert build.fixture_of(index, "nationschamp", ("ENG", "NZL"), at(2026, 11, 28, 20, 0))[0].startswith("nationschamp:20261128")
    assert build.fixture_of(index, "nationschamp", ("FRA", "JPN"), at(2026, 12, 20, 9, 0)) is None  # a game that never was


def test_the_two_pages_are_crossed_whatever_side_comes_first():
    db = _db()
    now = at(2026, 11, 28, 12, 0)
    assert cross.fetch_wikipedia(db, now, get) == 42 and cross.fetch_wikipedia(db, now + 3600, get) == 0
    for gid, kickoff, _, _, (home,), (away,) in rugby.games("nationschamp", NOW, get):
        db.execute("INSERT INTO ext_matches (id, league, kickoff, home_key, away_key, updated) VALUES (?,?,?,?,?,?)",
                   (f"nationschamp:{gid}", "nationschamp", kickoff, home, away, now))
    got = cross.report(db, now)["nationschamp"]
    assert got["sources"] == ["en.wikipedia.org", "fr.wikipedia.org"]
    assert (got["games"], got["confirmed"], got["single"], got["differences"]) == (12, 12, 0, [])
