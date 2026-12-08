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
    assert feed["leagues"][0]["teams"] == [["SB29", "Brest"], ["SRFC", "Rennes"]]
