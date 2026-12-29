"""Rugby's games from Wikipedia (rugby.py; the user, 22 Dec 2026: « Mise en place du mode index pour toutes les
compétitions en cours »).

tests/rugby/*.wikitext: the pages as they were on 22 Dec 2026, cut to their match boxes and, in each, to the lines
the parser reads (day, hour, sides, score); the Top 14's page is cut to its rounds."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pytest

from highlights import build, cross, matches, rugby, schedules

HERE = Path(__file__).parent / "rugby"
NOW = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)
FILES = {"2026 Nations Championship": "nc-2026", "2026 Nations Championship Southern Hemisphere Series": "nc-2026-south",
         "2026 Nations Championship Northern Hemisphere Series": "nc-2026-north", "Championnat des nations 2026": "nc-2026-fr",
         "2027 Six Nations Championship": "sixnations-2027", "Champions Cup 2026-2027": "championscup-2026-fr",
         "2026–27 European Rugby Champions Cup pool stage": "championscup-2026-en",
         "Challenge Cup 2026-2027": "challengecup-2026-fr", "2026–27 EPCR Challenge Cup pool stage": "challengecup-2026-en",
         "Championnat de France de rugby à XV 2026-2027": "top14-2026"}


def get(lang, page):
    return (HERE / f"{FILES[page]}.wikitext").read_text()


def at(*a):
    return int(datetime(*a, tzinfo=timezone.utc).timestamp())


def games(league, now=NOW):
    return {g[0]: g for g in rugby.games(league, now, get)}


def test_the_nations_championship_has_its_42_games_with_their_hour_in_utc():
    got = games("nationschamp")
    assert len(got) == 42 and all(g[4][0] and g[5][0] and g[9] is None for g in got.values())
    assert got["20261106-IRL-ARG"][1] == at(2026, 11, 6, 20, 10) and got["20261106-IRL-ARG"][4][0] == "IRL"  # « IRE »
    assert got["20260704-NZL-FRA"][1] == at(2026, 7, 4, 7, 10)  # 19:10 NZST (UTC+12)
    assert got["20260704-ARG-SCO"][1] == at(2026, 7, 4, 19, 10)  # 16:10 ART (UTC-03)
    assert got["20261129-RSA-FRA"][1] == at(2026, 11, 29, 16, 40)  # the final


def test_the_french_page_gives_the_same_42_games_at_the_same_minute():
    fr = {}
    for source, league, kickoff, home, away, _, _, sh, sa, timed in rugby.second("nationschamp", NOW, get):
        assert (source, league, timed) == ("fr.wikipedia", "nationschamp", 1) and home and away and sh is not None
        fr.setdefault(frozenset((home, away)), []).append(kickoff)
    assert sum(len(v) for v in fr.values()) == 42
    for g in games("nationschamp").values():  # a final on neutral ground: the pages may swap the sides
        assert g[1] in fr[frozenset((g[4][0], g[5][0]))]


def test_the_six_nations_hours_are_read_from_their_zone_name():
    assert games("sixnations") == {}  # its pages are read from January
    got = games("sixnations", datetime(2027, 1, 2, tzinfo=timezone.utc))
    assert len(got) == 15 and all(g[9] is None for g in got.values())
    assert got["20270205-IRL-ENG"][1] == at(2027, 2, 5, 20, 10)  # « 20:10 GMT »
    assert got["20270206-FRA-WAL"][1] == at(2027, 2, 6, 16, 40)  # « 17:40 CET »


@pytest.mark.parametrize("league, pool, finals_named", [("championscup", 48, 0), ("challengecup", 36, 0)])
def test_the_european_cups_come_from_the_french_page_and_are_crossed_with_the_english_one(league, pool, finals_named):
    got = games(league)
    assert len(got) == pool + finals_named  # the finals' boxes have no club yet: left out until they do
    assert all(g[4][0] and g[5][0] and g[9] is None for g in got.values())  # every club is ours, every hour is known
    second = rugby.second(league, NOW, get)
    assert len(second) == pool and all(r[0] == "en.wikipedia" and r[3] and r[4] and r[9] == 0 for r in second)
    ours = {}
    for g in got.values():
        ours.setdefault((g[4][0], g[5][0]), []).append(g[1])
    apart = [(r[5], r[6]) for r in second if min(abs(k - r[2]) for k in ours[r[3], r[4]]) > 86400]
    # The two pages disagree on one game each: a day apart (Saracens – Lions), a year mistyped (Bayonne – Zebre)
    assert apart == {"championscup": [("Saracens", "Lions")], "challengecup": [("Bayonne", "Zebre Parma")]}[league]


def test_a_cup_game_keeps_paris_time():
    got = games("championscup")
    assert got["20261017-SAL-GLA"][1] == at(2026, 10, 17, 12, 0)  # « {{Heure|14}} » in October: UTC+2
    assert got["20261212-SAR-SR"][1] % 3600 in (0, 900, 1800) and got["20270110-SAL-ASM"][4] == ["SAL", "Sale Sharks"]


def test_the_top_14_has_26_rounds_of_seven_games_on_their_first_day():  # without the LNR's hours (lnr.py)
    got = games("top14")
    assert len(got) == 182 and all(g[4][0] and g[5][0] and g[9] == {"day": True} for g in got.values())
    assert got["20260904-AB-RCT"][1] == at(2026, 9, 4, 22, 0)  # 5 September, midnight in Paris
    assert got["20260904-SF-USAP"][4] == ["SF", "Paris"]  # the rounds write « Paris »
    assert "20261225-SP-ASM" in got  # a round not played yet: « samedi 26 et dimanche 27 décembre 2026 »


def test_between_two_editions_nothing_is_read_and_an_empty_page_is_an_error():
    assert rugby.pages(rugby.PAGES, "nationschamp", datetime(2027, 3, 31, tzinfo=timezone.utc))
    assert rugby.pages(rugby.PAGES, "nationschamp", datetime(2027, 4, 1, tzinfo=timezone.utc)) is None
    assert rugby.pages(rugby.PAGES, "top14", datetime(2027, 6, 30, tzinfo=timezone.utc))
    assert rugby.pages(rugby.PAGES, "top14", datetime(2027, 7, 1, tzinfo=timezone.utc)) is None  # next season's page: to add
    assert rugby.games("nationschamp", datetime(2027, 6, 1, tzinfo=timezone.utc), get) == []
    with pytest.raises(ValueError):
        rugby.games("nationschamp", NOW, lambda lang, page: "a page without a box")


def _db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
    matches.ensure_schema(db)
    return db


@pytest.fixture
def only_rugby(monkeypatch):
    calls = []

    def wikitext(lang, page):
        if page not in FILES:  # the football leagues' pages (test_wikifoot.py)
            raise OSError("not this test's")
        calls.append(page)
        return get(lang, page)

    monkeypatch.setattr(rugby, "wikitext", wikitext)
    monkeypatch.setattr(schedules, "ao_active", lambda now: False)
    for name in ("uefa", "euroleague", "mls", "saudi", "j1", "superlig"):  # the other sources are not these tests'
        monkeypatch.setattr(schedules, name, lambda *a, **k: [])
    monkeypatch.setattr(schedules.cups, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.mma, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.nhl_pages, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules, "_balldontlie_key", lambda: None)
    return calls


def test_the_games_are_stored_once_a_day_and_a_video_joins_its_game_only(only_rugby):
    db, now = _db(), int(NOW.timestamp())
    schedules.fetch(db, now)
    count = dict(db.execute("SELECT league, COUNT(*) FROM ext_matches GROUP BY league"))
    assert count == {"nationschamp": 42, "championscup": 48, "challengecup": 36, "top14": 182}
    assert db.execute("SELECT COUNT(status), COUNT(score_home), COUNT(matchday) FROM ext_matches").fetchone() == (0, 0, 0)
    assert db.execute("SELECT home_key, away_key, kickoff, home_name FROM ext_matches WHERE id='nationschamp:20261114-IRL-FIJ'").fetchone() \
        == ("IRL", "FIJ", at(2026, 11, 14, 20, 10), "IRE")
    schedules.fetch(db, now + 3600)
    assert len(only_rugby) == 6  # three pages, then one for each of the others: not read again within the day
    schedules.fetch(db, now + 86400)
    assert len(only_rugby) == 12 and db.execute("SELECT COUNT(*) FROM ext_matches").fetchone()[0] == 308
    index = build.fixtures(db)
    assert set(rugby.PAGES) <= build.INDEX_LEAGUES
    # Ireland – Fiji was played on 14 Nov: its videos of the 15th and of the 17th are the same game's
    one = build.fixture_of(index, "nationschamp", ("IRL", "FIJ"), at(2026, 11, 15, 9, 0))
    assert one and one == build.fixture_of(index, "nationschamp", ("FIJ", "IRL"), at(2026, 11, 17, 18, 0))
    assert one[0] == "nationschamp:20261114-IRL-FIJ" and one[2] == "IRL"
    # England – New Zealand, twice a week apart: each video goes to the latest game begun
    assert build.fixture_of(index, "nationschamp", ("ENG", "NZL"), at(2026, 11, 22, 9, 0))[0].startswith("nationschamp:20261121")
    assert build.fixture_of(index, "nationschamp", ("ENG", "NZL"), at(2026, 11, 28, 20, 0))[0].startswith("nationschamp:20261128")
    assert build.fixture_of(index, "nationschamp", ("FRA", "JPN"), at(2026, 12, 20, 9, 0)) is None  # a game that never was
    assert build.fixture_of(index, "nationschamp", ("IRL", "FIJ"), at(2026, 11, 14, 19, 0)) is None  # before the kick-off


def test_a_top_14_game_is_known_by_its_round_and_has_no_kick_off(only_rugby):
    db = _db()
    schedules.fetch(db, int(NOW.timestamp()))
    index = build.fixtures(db)
    day = at(2026, 9, 4, 22, 0)  # the first round: « samedi 5 et dimanche 6 septembre 2026 »
    assert "top14:20260904-AB-RCT" in index["top14", build.DAY_ONLY] and ("nationschamp", build.DAY_ONLY) not in index
    assert build.fixture_of(index, "top14", ("RCT", "AB"), day + 2 * 86400)[0] == "top14:20260904-AB-RCT"
    assert build.fixture_of(index, "top14", ("RCT", "AB"), day - 3600)  # a game brought forward to the eve
    assert build.fixture_of(index, "top14", ("RCT", "AB"), day - 86400 - 60) is None
    assert build.fixture_of(index, "top14", ("RCT", "AB"), day + 8 * 86400)  # a day more than the others
    assert build.fixture_of(index, "top14", ("RCT", "AB"), day + 8 * 86400 + 60) is None


def test_the_two_pages_are_crossed_whatever_side_comes_first():
    db = _db()
    now = at(2026, 11, 28, 12, 0)
    assert cross.fetch_wikipedia(db, now, get) == 42 + 48 + 36 and cross.fetch_wikipedia(db, now + 3600, get) == 0
    for league in ("nationschamp", "championscup"):
        for gid, kickoff, _, _, home, away, *_ in rugby.games(league, NOW, get):
            db.execute("INSERT INTO ext_matches (id, league, kickoff, home_key, away_key, updated) VALUES (?,?,?,?,?,?)",
                       (f"{league}:{gid}", league, kickoff, home[0], away[0], now))
    got = cross.report(db, now)
    assert got["nationschamp"]["sources"] == ["en.wikipedia.org", "fr.wikipedia.org"]
    assert [got["nationschamp"][k] for k in ("games", "confirmed", "single", "differences")] == [12, 12, 0, []]
    assert got["championscup"]["sources"] == ["fr.wikipedia.org", "en.wikipedia.org"]
    # 9 or 10 January: the admin is told which game the two pages do not date alike
    jan = cross.report(db, at(2027, 1, 8, 12, 0))["championscup"]
    assert [d["kind"] for d in jan["differences"]] == ["heure"] and jan["differences"][0]["game"] in ("LIO – SAR", "SAR – LIO")


# top14.lnr.fr's pages as a browser draws them, cut to what the reader sees (29 Dec 2026)
_HEAD = ('<title>Calendrier et résultats de la journée %d - 2026-2027 | Top 14 - Site Officiel</title>'
         '<a href="https://top14.lnr.fr/feuille-de-match/2026-2027/j13/11907-pau-clermont"><span>27/12</span><span>30 - 26</span></a>'
         '<li>Demi-finale</li><li>Finale</li><h2>Journée %d</h2>')


def _lnr_game(home, mid, away, sheet):
    return (f'<div>{home}\n   </div><span>10</span><sup>e</sup><div>{mid}</div><div>{away}\n  </div><span>1</span><sup>er</sup>'
            f'<a href="https://top14.lnr.fr/feuille-de-match/2026-2027/{sheet}">Feuille de match\n </a><a>Billetterie</a>')


def test_the_lnr_pages_give_a_coming_game_its_hour_and_a_played_one_on_its_sheet():
    from highlights import lnr
    coming = (_HEAD % (14, 14) + '<h3>samedi 02 janvier\n  </h3>' + _lnr_game("Stade Rochelais", "14h30", "Section Paloise", "j14/11910-la-rochelle-pau")
              + '<h3>dimanche 03 janvier</h3>' + _lnr_game("RC Toulon", "21h05", "Montpellier Hérault Rugby", "j14/11916-toulon-montpellier"))
    got = lnr.round_page(coming)
    assert [(g["id"], g["md"], g["day"], g["hour"], g["score"]) for g in got] == [
        (11910, 14, "2027-01-02", "14:30", None), (11916, 14, "2027-01-03", "21:05", None)]  # January: the season's second year
    played = _HEAD % (12, 12) + '<h3>samedi 19 décembre</h3>' + _lnr_game("Racing 92", "<b>Bo</b> 44 - 34", "RC Vannes", "j12/11901-racing-92-vannes")
    assert [(g["home"], g["day"], g["hour"], g["score"]) for g in lnr.round_page(played)] == [("Racing 92", "2026-12-19", None, [44, 34])]
    unset = _HEAD % (16, 16) + '<h3>samedi 30 janvier – dimanche 31 janvier</h3>' + _lnr_game("USA Perpignan", "-", "Stade Français Paris", "j16/11924-perpignan-paris")
    assert [(g["day"], g["hour"], g["score"]) for g in lnr.round_page(unset)] == [("2027-01-30", None, None)]
    assert lnr.sheet_hour("<p>J13</p><p>27/12</p><div>Match terminé - J12 - 19/12/2026 - 16h35 </div>") == ("2026-12-19", "16:35")
    assert lnr.sheet_hour("<div>Racing 92 - RC Vannes</div>") is None


def test_one_reading_fills_what_is_missing_and_a_complete_file_is_not_read_again():
    from highlights import lnr
    now, asked = datetime(2026, 12, 29, 9, 0, tzinfo=timezone.utc), []
    lnr.write([{"id": 11901, "md": 12, "sheet": "/feuille-de-match/2026-2027/j12/11901-racing-92-vannes", "home": "Racing 92",
                "away": "RC Vannes", "day": "2026-12-19", "hour": None, "score": [44, 34]},
               {"id": 11924, "md": 16, "sheet": "/feuille-de-match/2026-2027/j16/11924-perpignan-paris", "home": "USA Perpignan",
                "away": "Stade Français Paris", "day": "2027-01-30", "hour": None, "score": None}], 0)

    def page(url):
        asked.append(url)
        return "<div>Match terminé - J12 - 20/12/2026 - 21h05</div>"
    assert lnr.refresh(now, page, 0, lambda line: None) == 1 and asked == [lnr.SITE + "/feuille-de-match/2026-2027/j12/11901-racing-92-vannes"]
    assert lnr.hours() == {("R92", "RCV"): at(2026, 12, 20, 20, 5)}  # the sheet's day too: the round's page had the wrong one
    assert lnr.refresh(now, page, 0, lambda line: None) == 0 and len(asked) == 1  # the round of 30 January is not set yet: a month away
    later = datetime(2027, 1, 12, 9, 0, tzinfo=timezone.utc)  # within three weeks of it: its page is read, once
    assert [g["md"] for g in lnr.missing(later)] == [16]


def test_a_top_14_game_takes_the_lnr_hour_when_it_was_read(monkeypatch):
    from highlights import lnr
    lnr.write([{"id": 1, "md": 1, "sheet": "/x", "home": "Aviron Bayonnais", "away": "RC Toulon", "day": "2026-09-06", "hour": "21:05", "score": [27, 26]},
               {"id": 2, "md": 1, "sheet": "/y", "home": "Stade Français Paris", "away": "USA Perpignan", "day": "2026-11-05", "hour": "21:05", "score": None}], 0)
    got = games("top14")
    assert got["20260906-AB-RCT"][1] == at(2026, 9, 6, 19, 5) and got["20260906-AB-RCT"][9] is None  # the day too: Sunday, not the round's first day
    assert got["20260904-SF-USAP"][9] == {"day": True}  # two months from Wikipedia's day: not this game's hour
    assert len(got) == 182 and sum(1 for g in got.values() if g[9] is None) == 1


def test_hours_read_after_the_calendar_are_taken_at_the_next_run_not_a_day_later(only_rugby):
    from highlights import lnr
    db, now = _db(), int(NOW.timestamp())
    schedules.fetch(db, now)
    assert db.execute("SELECT COUNT(*) FROM ext_matches WHERE league='top14' AND details IS NULL").fetchone()[0] == 0
    lnr.write([{"id": 1, "md": 1, "sheet": "/x", "home": "Aviron Bayonnais", "away": "RC Toulon", "day": "2026-09-06",
                "hour": "21:05", "score": [27, 26]}], now + 600)
    schedules.fetch(db, now + 900)
    assert db.execute("SELECT kickoff, details FROM ext_matches WHERE id='top14:20260906-AB-RCT'").fetchone() == (at(2026, 9, 6, 19, 5), None)
    assert db.execute("SELECT COUNT(*) FROM ext_matches WHERE league='top14'").fetchone()[0] == 182  # the row of the round's first day is gone
    before = len(only_rugby)
    schedules.fetch(db, now + 1800)  # read once: the day's rhythm is back
    assert len(only_rugby) == before
