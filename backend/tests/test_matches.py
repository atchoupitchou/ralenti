import json
import sqlite3

from highlights import crawl, matches


def test_team_key_from_football_data_names():
    assert matches.team_key("ligue1", {"id": 1, "shortName": "Stade Rennais", "name": "Stade Rennais FC 1901"}) == "SRFC"
    assert matches.team_key("ligue1", {"id": 2, "shortName": "Olympique Lyon", "name": "Olympique Lyonnais"}) == "OL"
    assert matches.team_key("ligue1", {"id": 3, "shortName": "Paris FC", "name": "Paris FC"}) == "PFC"
    assert matches.team_key("ligue1", {"id": 4, "shortName": "PSG", "name": "Paris Saint-Germain FC"}) == "PSG"
    assert matches.team_key("ligue1", {"id": 5, "shortName": "Angers SCO", "name": "Angers SCO"}) == "SCO"
    assert matches.team_key("ligue1", {"id": 6, "shortName": "Nowhere", "name": "Nowhere United"}) is None


def test_slugify():
    assert matches.slugify("Saint-Étienne") == "saint-etienne"
    assert matches.slugify("Paris FC") == "paris-fc"


def _db():
    db = crawl.connect(":memory:")
    db.executescript(matches.SCHEMA)
    return db


def _video(db, vid, title, published, source="ligue1"):
    db.execute("INSERT INTO videos (id, source, title, published, duration, region, embeddable, enriched, "
               "region_checked, first_seen) VALUES (?,?,?,?,?,?,?,?,?,?)",
               (vid, source, title, published, 600, json.dumps({"allowed": ["FR"]}), 1, 1, published, published))


def _game(db, gid, kickoff, home, away, score=(2, 1), status="FINISHED"):
    db.execute("INSERT INTO fd_matches VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
               (gid, "ligue1", kickoff, 13, status, 1, home, home, 2, away, away, *score, kickoff, "REGULAR_SEASON"))


def test_pages_pair_videos_with_finished_games():
    db = _db()
    k = 1_796_500_000
    _game(db, 10, k, "SRFC", "SB29", (4, 3))
    _game(db, 11, k, "OM", "OGCN", status="SCHEDULED")
    _video(db, "a", "Rennes - Brest | Résumé | Ligue 1 McDonald's", k + 3 * 3600)
    _video(db, "b", "Rennes Brest highlights", k + 2 * 86400, source="beinusa")
    _video(db, "c", "Rennes - Brest | Résumé | Ligue 1 McDonald's", k + 30 * 86400)  # the return game
    _video(db, "d", "Marseille - Nice | Résumé | Ligue 1 McDonald's", k + 3600)
    pages = matches.build_pages(db, now=k + 99)["ligue1"]
    assert [p["fd_id"] for p in pages] == [10]
    p = pages[0]
    assert p["slug"].endswith("-rennes-brest")
    assert p["score"] == {"home": 4, "away": 3, "source": "football-data.org"}
    assert [v["id"] for v in p["videos"]] == ["a", "b"]
    assert p["videos"][0]["region"] == {"allowed": ["FR"]} and p["videos"][0]["embed"] is True


def test_write_pages(tmp_path):
    db = _db()
    k = 1_796_500_000
    _game(db, 10, k, "SRFC", "SB29")
    _video(db, "a", "Rennes - Brest | Résumé | Ligue 1 McDonald's", k + 3600)
    assert matches.write_pages(matches.build_pages(db), tmp_path) == 1
    index = json.loads((tmp_path / "ligue1" / "index.json").read_text())
    assert index[0]["n_videos"] == 1 and index[0]["home"]["slug"] == "rennes"


def test_current_round_moves_on_when_statuses_lag(tmp_path):
    """Games over 3 h after kick-off count as played even while football-data still says TIMED."""
    import sqlite3
    from highlights import matches
    db = sqlite3.connect(tmp_path / "t.db")
    db.row_factory = sqlite3.Row
    matches.ensure_schema(db)
    now = 1_800_000_000
    rows = [(1, now - 30 * 3600, 6, "FINISHED"), (2, now - 26 * 3600, 6, "TIMED"),
            (3, now + 30 * 86400, 7, "TIMED")]
    for i, ko, md, st in rows:
        db.execute("INSERT INTO fd_matches (id, league, kickoff, matchday, status, home_name, away_name, stage, updated) "
                   "VALUES (?, 'ucl', ?, ?, ?, 'A', 'B', 'LEAGUE_STAGE', 0)", (i, ko, md, st))
    cur = matches.current_rounds(db, now)
    assert [g["matchday"] for g in cur["ucl"]] == [7]
    # Within 3 h of kick-off, the round is still being played.
    assert [g["matchday"] for g in matches.current_rounds(db, now - 25 * 3600)["ucl"]] == [6, 6]
