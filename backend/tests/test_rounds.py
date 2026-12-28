from datetime import datetime, timezone

from highlights import crawl, matches, rounds


def _ts(y, mo, d, h=4):
    return int(datetime(y, mo, d, h, tzinfo=timezone.utc).timestamp())


def test_fd_round():
    assert rounds.fd_round("REGULAR_SEASON", 14) == {"md": 14}
    assert rounds.fd_round("LEAGUE_STAGE", 6) == {"stage": "LEAGUE_STAGE", "md": 6}
    assert rounds.fd_round("LAST_16", 7) == {"stage": "LAST_16"}
    assert rounds.fd_round(None, None) is None


def test_nba_weeks_then_series():
    g = lambda i, a, b, ts: {"id": i, "teams": [a, b], "date": ts}
    out = rounds.nba_rounds([
        g("w1", "BOS", "NYK", _ts(2026, 10, 21)),   # Tuesday night game, highlights after midnight UTC
        g("w2", "BOS", "NYK", _ts(2026, 10, 28)),
        g("pi", "MIA", "ATL", _ts(2027, 4, 15)),
        g("r1a", "BOS", "MIA", _ts(2027, 4, 19)),
        g("r1b", "NYK", "CLE", _ts(2027, 4, 19)),
        g("r1c", "BOS", "MIA", _ts(2027, 4, 22)),
        g("r2", "BOS", "NYK", _ts(2027, 5, 5)),
    ])
    assert out["w1"] == {"week": 1} and out["w2"] == {"week": 2}
    assert out["pi"] == {"stage": "PLAY_IN"}
    assert out["r1a"] == out["r1c"] == {"stage": "FIRST_ROUND", "series": "BOS-MIA"}
    assert out["r2"] == {"stage": "CONF_SEMIS", "series": "BOS-NYK"}


def test_annotate_rounds_and_clubs():
    db = crawl.connect(":memory:")
    matches.ensure_schema(db)
    k = _ts(2026, 12, 6, 16)
    db.execute("INSERT INTO fd_matches (id, league, kickoff, matchday, status, home_key, away_key, updated, stage) "
               "VALUES (1, 'ligue1', ?, 13, 'FINISHED', 'SRFC', 'SB29', ?, 'REGULAR_SEASON')", (k, k))
    feed = {"leagues": [{"key": "ligue1", "name": "Ligue 1"}], "matches": [
        {"id": "a", "league": "ligue1", "teams": ["SRFC", "SB29"], "date": k + 3 * 3600},
        {"id": "b", "league": "ligue1", "teams": ["SRFC", "SB29"], "date": k + 30 * 86400},  # no such game
    ]}
    rounds.annotate(db, feed, k + 86400)
    assert feed["matches"][0]["round"] == {"md": 13}
    assert "round" not in feed["matches"][1]
    assert [t[:2] for t in feed["leagues"][0]["teams"]] == [["SB29", "Brest"], ["SRFC", "Rennes"]]
    assert feed["leagues"][0]["teams"][0][2:] == ["SB29", "#E30613", "#FFFFFF", "#FFFFFF"]  # its badge (badges.py)


def test_j1_schedule_page(monkeypatch):
    from datetime import datetime, timezone
    from highlights import schedules
    page = ("<table><tr><td>2026/27</td><td>Ｊ１ </td><td>第１９節第１日</td><td>26/12/12(土)</td><td> 14:00</td>"
            "<td>清水</td><td>vs</td><td>神戸</td><td>アイスタ</td></tr>"
            "<tr><td>2026/27</td><td>Ｊ１ </td><td>第１節第１日</td><td>26/08/07(金)</td><td>19:26</td>"
            "<td>横浜FM</td><td>3-4</td><td>鹿島</td><td>MUFG国立</td></tr>"
            "<tr><td>2026/27</td><td>Ｊ１ </td><td>第３８節第１日</td><td>27/06/06(日)</td><td></td>"
            "<td>岡山</td><td>vs</td><td>福岡</td><td>ＪＦＥス</td></tr></table>")

    class R:
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def read(self): return page.encode()
    monkeypatch.setattr(schedules.urllib.request, "urlopen", lambda *a, **k: R())
    games = schedules.j1(datetime(2026, 12, 10, tzinfo=timezone.utc))
    assert games == [("19-SHI-KOB", 1797051600, 19, None, ["SHI", "清水"], ["KOB", "神戸"], None, None, None),  # 12 Dec 14:00 JST
                     ("1-YFM-KAS", 1786098360, 1, None, ["YFM", "横浜FM"], ["KAS", "鹿島"], "FINISHED", 3, 4)]  # played


def test_a_super_lig_score_counts_once_the_tff_gives_it(monkeypatch):
    from highlights import crawl, schedules
    db = crawl.connect(":memory:")
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    calls = []
    monkeypatch.setattr(schedules, "tff_score", lambda mid: calls.append(mid) or {"1": (2, 2), "2": (1, 0)}[mid])
    budget = [5]
    assert schedules._confirmed(db, "1", (2, 2), budget)
    assert not schedules._confirmed(db, "2", (0, 1), budget)  # Wikipedia wrong: not kept
    assert schedules._confirmed(db, "1", (2, 2), budget) and calls == ["1", "2"]  # read once
    assert not schedules._confirmed(db, "3", (1, 1), [0])  # no reads left this run: later


def test_tff_down_stops_the_checks_for_the_run(monkeypatch):
    import sqlite3
    import urllib.error
    from highlights import schedules
    calls = []

    def down(mid):
        calls.append(mid)
        raise urllib.error.URLError("timed out")
    monkeypatch.setattr(schedules, "tff_score", down)
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
    budget = [40]
    assert not any(schedules._confirmed(db, str(i), (1, 0), budget) for i in range(5))
    assert calls == ["0"]


def test_a_super_lig_game_wikipedia_has_not_scored_takes_the_tff_report(monkeypatch):
    # 14 Dec 2026: Wikipedia stopped at round 12; the TFF's reports had rounds 13 to 15 (UX's evening round).
    import sqlite3
    from highlights import schedules
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
    ko = 1_796_065_200  # 30 Nov 2026, 21:00 in Turkey
    reports = {"1": (1, 1, ko), "2": (None, None, ko), "3": (2, 0, ko)}
    calls = []
    monkeypatch.setattr(schedules, "tff_report", lambda mid: calls.append(mid) or reports[mid])
    assert schedules._tff_result(db, "1", ko + 3 * 3600, [5]) == (1, 1, ko)
    assert schedules._tff_result(db, "1", ko + 3 * 3600, [0]) == (1, 1, ko) and calls == ["1"]  # read once
    assert schedules._tff_result(db, "2", ko + 3 * 3600, [5]) is None  # not played
    assert schedules._tff_result(db, "3", ko + 3600, [5]) is None  # under way: no live score


def test_a_day_without_its_hour_is_no_kick_off_for_the_apps():
    """The Top 14's schedule gives a round's day, stored as midnight in Paris: the apps' lists by day would
    put such a game on the eve in London (UX, 27 Dec 2026). A game with its hour keeps it."""
    db = crawl.connect(":memory:")
    matches.ensure_schema(db)
    day, timed = _ts(2026, 12, 18, 23), _ts(2026, 12, 19, 20)
    for gid, k, home, away, details in (("a", day, "R92", "SF", '{"day": true}'), ("b", timed, "ST", "RCT", None)):
        db.execute("INSERT INTO ext_matches (id, league, kickoff, home_key, away_key, updated, details) "
                   "VALUES (?, 'top14', ?, ?, ?, 0, ?)", (gid, k, home, away, details))
    feed = {"leagues": [{"key": "top14", "name": "Top 14"}], "matches": [
        {"id": "a", "league": "top14", "teams": ["R92", "SF"], "date": day + 22 * 3600},
        {"id": "b", "league": "top14", "teams": ["ST", "RCT"], "date": timed + 3 * 3600},
    ]}
    rounds.annotate(db, feed, timed + 86400)
    assert "kickoff" not in feed["matches"][0]
    assert feed["matches"][1]["kickoff"] == timed
