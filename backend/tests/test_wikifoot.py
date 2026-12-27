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
FILES = {"Giải bóng đá Vô địch Quốc gia 2026–27": "vleague-2026.wikitext", "Torneo Clausura 2027 (México)": "ligamx-2027.wikitext",
         "europe/master/greece/2026-27_gr1.txt": "gsl-2026.txt"}


def get(lang, page):
    return (HERE / FILES[page]).read_text()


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


def test_greece_comes_from_openfootball_by_the_day_and_a_postponed_game_is_found_again():
    got = {g[0]: g for g in rugby.games("gsl", NOW, get)}
    assert len(got) == 182 and all(g[4][0] and g[5][0] and g[9] == {"day": True} for g in got.values())
    assert got["20261031-PAO-AEK"][1] == at(2026, 10, 31, 22, 0)  # Sun Nov 1, midnight in Athens (the id keeps the UTC day)
    assert max(got).startswith("202703")  # « Sat Mar 20 »: the year turned with January
    db = _feed_db()
    for gid, kickoff, _, _, home, away, *_, details in got.values():
        db.execute("INSERT INTO ext_matches (id, league, kickoff, home_key, away_key, updated, details) VALUES (?,?,?,?,?,?,?)",
                   (f"gsl:{gid}", "gsl", kickoff, home[0], away[0], 0, json.dumps(details)))
    index, claimed = build.fixtures(db), {}
    # A cup game filed in the league on 28 October: the league's PAOK – AEK is a month later
    assert build.fixture_of(index, "gsl", ("PAOK", "AEK"), at(2026, 10, 28, 21, 0), claimed) is None
    # Atromitos – AEK, round 7, was postponed from 16 October to 16 December: the list still says October, no video
    # came then, so December's first video takes the game and the next ones join it; later ones do not
    first = build.fixture_of(index, "gsl", ("ATR", "AEK"), at(2026, 12, 16, 21, 0), claimed)
    assert first and first[0] == "gsl:20261016-ATR-AEK"
    assert build.fixture_of(index, "gsl", ("ATR", "AEK"), at(2026, 12, 17, 9, 0), claimed) == first
    assert build.fixture_of(index, "gsl", ("ATR", "AEK"), at(2026, 12, 30, 9, 0), claimed) is None
    # A game that had its video on its day is not taken again by a later one
    day = build.fixture_of(index, "gsl", ("PAO", "AEK"), at(2026, 11, 1, 21, 0), claimed)
    assert day and build.fixture_of(index, "gsl", ("PAO", "AEK"), at(2026, 11, 20, 21, 0), claimed) is None


def test_the_betclic_elite_is_read_in_the_page_a_browser_draws(monkeypatch):
    from highlights import lnb
    dom = (HERE / "lnb-calendar.html").read_text()
    urls = []

    def render(url):
        urls.append(url)
        return dom

    got = {g[0]: g for g in lnb.games(NOW, render)}
    assert "yid=2026" in urls[0] and len(got) == 30 and all(g[4][0] and g[5][0] for g in got.values())
    assert got["20261213-ASV-PAR"][1:3] == (at(2026, 12, 13, 18, 0), 11)  # 19:00 in Paris, round 11
    assert got["20261219-JLB-SIG"][4] == ["JLB", "Bourg-en-Bresse"] and got["20261219-PAU-ECH"][5] == ["ECH", "Chalon/Saône"]
    try:
        lnb.games(NOW, lambda url: "<html>a page not drawn yet</html>")
        assert False
    except ValueError:
        pass
    # Without the file nothing is stored
    db = _feed_db()
    for name in ("uefa", "euroleague", "mls", "saudi", "j1", "superlig"):
        monkeypatch.setattr(schedules, name, lambda *a, **k: [])
    monkeypatch.setattr(schedules.cups, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.mma, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.nhl_pages, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules, "ao_active", lambda now: False)
    monkeypatch.setattr(schedules, "_balldontlie_key", lambda: None)
    now = int(NOW.timestamp())
    assert schedules.fetch(db, now) == 0
    assert lnb.keep(dom, now) == 30  # the morning's page, drawn at home: its games go to the file the robot reads
    assert schedules.fetch(db, now) == 30 and schedules.fetch(db, now + 1800) == 0
    index = build.fixtures(db)
    first, last = index["betclicelite", build.BEFORE], index["betclicelite", build.PAST_END]
    assert first == at(2026, 12, 13, 18, 0) and last > first
    assert build.fixture_of(index, "betclicelite", ("SIG", "JLB"), at(2026, 12, 19, 22, 0)) == ("betclicelite:20261219-JLB-SIG", at(2026, 12, 19, 19, 30), "JLB")

    class C:
        league, teams, fmt, lang, day, home, md, stage = "betclicelite", ("ASV", "PAU"), "highlights", "fr", None, None, None, None

    def video(i, published):
        return ({"id": i, "source": "lnb", "title": i, "published": published, "enriched": 0, "duration": 0,
                 "views": 0, "region": None, "embeddable": 1}, C())

    rejected = []
    # Before the window (7 November): the title makes the game. Inside it, a pair that does not play: set aside.
    got = build.group_matches([video("november", at(2026, 11, 7, 21, 0)), video("ghost", at(2026, 12, 20, 21, 0))], index, rejected)
    assert [m["videos"][0]["id"] for m in got] == ["november"] and [r[0] for r in rejected] == ["ghost"]
    # A page that came without its games (a refusal, another shape) leaves the file as it was
    before = lnb.STORED.read_text()
    try:
        lnb.keep("<html><title>403 Forbidden</title></html>", now + 86400)
        assert False
    except ValueError as exc:
        assert "403 Forbidden" in str(exc)
    assert lnb.STORED.read_text() == before and schedules.fetch(db, now + 86400) == 30
    # A later page whose window begins after some games kept: those stay in the file
    all_ids = {g[0] for g in lnb.stored()}
    recent = sorted(lnb.stored(), key=lambda g: g[1])[10:-3]  # nor does the page always draw every game
    late = list(recent[-1]); late[0], late[1] = "moved", late[1] + 2 * 86400  # one game moved by two days
    gone, recent = recent[-1][0], recent[:-1] + [tuple(late)]
    monkeypatch.setattr(lnb, "games", lambda now, get=None: recent)
    assert lnb.keep("the page of a later morning", now + 2 * 86400) == 30
    assert {g[0] for g in lnb.stored()} == all_ids - {gone} | {"moved"} and len(all_ids) == 30


def test_the_pro_league_is_read_on_its_calendar_page_then_on_its_game_pages(monkeypatch):
    from highlights import proleague
    asked = []

    def site(url):
        asked.append(url)
        if url == proleague.CALENDAR:
            return (HERE / "proleague-kalender.html").read_text()
        if url.endswith("-737"):
            return (HERE / "proleague-wedstrijd-737.html").read_text()
        raise OSError("not kept for the tests")

    got = {g[0]: g for g in proleague.games(NOW, False, site)}
    assert len(got) == 9 and asked == [proleague.CALENDAR]  # the round being played, one page
    assert got["737"][1:4] == (at(2026, 12, 26, 17, 15), 16, None) and got["737"][4:] == (["OHL", "oh-leuven"], ["WES", "kvc-westerlo"])
    assert got["731"][5] == ["STV", "stvv"] and all(g[4][0] and g[5][0] for g in got.values())
    # With the game pages: both clubs' last five games, this season's only (the page also names older meetings)
    more = {g[0]: g for g in proleague.games(NOW, True, site)}
    assert len(asked) == 1 + 10 and len(more) == 19 and more["737"] == got["737"]
    assert more["715"][1:3] == (at(2026, 12, 13, 15, 0), 14) and "80" not in more  # 80: Westerlo – OH Leuven, 2025-26
    assert proleague.allowed(proleague.CALENDAR) and not any(  # robots.txt: never
        proleague.allowed(proleague.SITE + bad) for bad in ("/api/x", "/preview/x", "/_next/x"))
    assert not proleague.allowed("https://example.org/jpl-kalender")
    try:
        proleague.games(NOW, False, lambda url: "<html>another shape</html>")
        assert False
    except ValueError:
        pass
    # Stored twice a day, the game pages once; a game moved keeps its row (the site's own number)
    db = _feed_db()
    for name in ("uefa", "euroleague", "mls", "saudi", "j1", "superlig"):
        monkeypatch.setattr(schedules, name, lambda *a, **k: [])
    monkeypatch.setattr(schedules.cups, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.mma, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules.nhl_pages, "games", lambda *a, **k: [])
    monkeypatch.setattr(schedules, "ao_active", lambda now: False)
    monkeypatch.setattr(schedules, "_balldontlie_key", lambda: None)
    monkeypatch.setattr(proleague, "get", site)
    now, asked[:] = int(NOW.timestamp()), []
    assert schedules.fetch(db, now) == 19 and len(asked) == 10
    assert schedules.fetch(db, now + 3600) == 0 and len(asked) == 10
    assert schedules.fetch(db, now + 12 * 3600) == 9 and len(asked) == 11  # the calendar page alone
    assert schedules.fetch(db, now + 24 * 3600) == 19 and len(asked) == 21
    assert db.execute("SELECT COUNT(*) FROM ext_matches WHERE league='proleague'").fetchone()[0] == 19
    assert tuple(db.execute("SELECT home_key, away_key, matchday, kickoff FROM ext_matches WHERE id='proleague:737'").fetchone()) \
        == ("OHL", "WES", 16, at(2026, 12, 26, 17, 15))
    index = build.fixtures(db)
    assert index["proleague", build.BEFORE] == at(2026, 11, 7, 15, 0) and index["proleague", build.PAST_END] == at(2026, 12, 27, 18, 15)
    assert build.fixture_of(index, "proleague", ("WES", "CLB"), at(2026, 12, 13, 18, 0)) == ("proleague:715", at(2026, 12, 13, 15, 0), "CLB")
    assert build.fixture_of(index, "proleague", ("WES", "CLB"), at(2026, 12, 13, 14, 0)) is None  # before the kick-off


def test_a_league_whose_rounds_are_known_for_the_last_weeks_only_keeps_its_weeks():
    """22 Dec 2026: with rounds on its last ten games only, the Betclic Élite lost the 21 games before them."""
    now = at(2026, 12, 22, 21, 0)
    games = [{"league": "betclicelite", "date": now - d * 86400, **({"round": {"md": 14 - d // 7}} if d < 10 else {})}
             for d in (2, 3, 9, 10, 17, 24, 31, 38)]
    feed = {"matches": [dict(g) for g in games]}
    build.trim(feed, now)
    assert len(feed["matches"]) == 6  # four weeks, not the three games of the two rounds known


def test_indonesia_s_super_league_is_read_round_by_round_at_its_organiser():
    page, calls = (HERE / "idsl-week17.html").read_text(), []

    def get_page(url):
        calls.append(url)
        return "<center>Kick Off <b>15:30 WIB</b></center>" if "/result/detail/" in url else page

    got = {g[0]: g for g in schedules.idsl(NOW, False, None, get_page, hours=0)}
    # the round the site opens on is read once, its two neighbours each at their address
    assert [u.rsplit("BRI_SUPER_LEAGUE_", 1)[1] for u in calls] == ["2026-27", "2026-27/16/0", "2026-27/18/0"]
    assert len(got) == 27 and len([g for g in got.values() if g[2] == 17]) == 9  # the test's page stands for each round
    assert None not in {schedules._key("idsl", g[k]) for g in got.values() for k in (4, 5)}
    # « FT 0:5 » took the hour's place: the day alone, at noon in Jakarta — the 26th in UTC too, as its address says
    played = got["17-JAVA_UNITED_FC-DEWA_UNITED_BANTEN_FC"]
    assert played[1:4] == (at(2026, 12, 26, 5, 0), 17, None) and played[6:] == ("FINISHED", 0, 5, {"day": True})
    coming = got["17-AREMA_FC-PERSITA"]  # 15:30 in Jakarta, « PERSITA » is Persita Tangerang
    assert coming[1] == at(2026, 12, 28, 8, 30) and coming[6:] == (None, None, None, None)
    assert [schedules._key("idsl", coming[k]) for k in (4, 5)] == ["AFC", "PTR"]
    assert schedules._key("idsl", got["17-PSS_SLEMAN-PERSIJA_JAKARTA"][4]) == "PSS"  # « PSS SLEMAN » with a space after
    # once played, a game keeps the hour read before it was
    kept = schedules.idsl(NOW, False, {"idsl:17-JAVA_UNITED_FC-DEWA_UNITED_BANTEN_FC": at(2026, 12, 26, 12, 0)}, get_page, hours=0)
    assert next(g for g in kept if g[0] == "17-JAVA_UNITED_FC-DEWA_UNITED_BANTEN_FC")[1::8] == (at(2026, 12, 26, 12, 0), None)
    # never read before it was played: its own page gives the hour, the latest games first, a few at a time
    calls.clear()
    some = schedules.idsl(NOW, False, None, get_page, hours=2)
    assert [u.split("/result/detail/")[1].split("/")[1] for u in calls[3:]] == ["2026-12-27", "2026-12-27"]
    assert sorted(g[1] for g in some if not g[9] and g[6])[:1] == [at(2026, 12, 27, 8, 30)] and \
        len([g for g in some if g[6] and not g[9]]) == 2
    calls.clear()
    assert len(schedules.idsl(NOW, True, None, get_page, hours=0)) == 9 * 33 and len(calls) == 33


def test_scotland_s_premiership_is_read_at_fixturedownload():
    from datetime import datetime, timezone
    from highlights import schedules
    feed = [{"MatchNumber": 119, "RoundNumber": 20, "DateUtc": "2026-12-26 17:45:00Z", "HomeTeam": "Kilmarnock",
             "AwayTeam": "Rangers", "HomeTeamScore": 1, "AwayTeamScore": 4},
            {"MatchNumber": 67, "RoundNumber": 12, "DateUtc": "2027-01-12 19:45:00Z", "HomeTeam": "Dundee United",
             "AwayTeam": "Heart of Midlothian", "HomeTeamScore": None, "AwayTeamScore": None},
            {"MatchNumber": 3, "RoundNumber": 1, "DateUtc": "?", "HomeTeam": "St. Johnstone", "AwayTeam": "St. Mirren"}]
    schedules.SCOTPREM_SEASONS = {2026: "scottish-premiership-2026"}
    asked = []
    rows = schedules.scotprem(datetime(2026, 12, 27, tzinfo=timezone.utc), get=lambda url: asked.append(url) or feed)
    assert asked == ["https://fixturedownload.com/feed/json/scottish-premiership-2026"] and len(rows) == 2
    played, to_come = rows
    assert played[1] == 1798307100 and played[2] == 20 and played[6:] == ("FINISHED", 1, 4)
    assert to_come[6:] == (None, None, None)
    assert [schedules._key("scotprem", r[4]) for r in rows] == ["scotprem:KIL", "scotprem:DDU"] or \
           [schedules._key("scotprem", r[4]) for r in rows] == ["KIL", "DDU"]
    assert schedules._key("scotprem", to_come[5]) in ("HEA", "scotprem:HEA")
    # a season fixturedownload has not named yet: nothing is asked
    assert schedules.scotprem(datetime(2027, 8, 1, tzinfo=timezone.utc), get=lambda url: 1 / 0) == []
