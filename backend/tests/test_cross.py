"""The leagues' games crossed between football-data.org and a second source (cross.py)."""
import sqlite3

from highlights import cross

NOW = 1_797_800_000  # 20 Dec 2026


def _db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
    db.execute("CREATE TABLE fd_matches (league, home_key, away_key, kickoff, status, score_home, score_away)")
    return db


def _fx(home, away, at, score=(None, None)):
    import time
    return {"DateUtc": time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime(at)), "HomeTeam": home, "AwayTeam": away,
            "HomeTeamScore": score[0], "AwayTeamScore": score[1]}


def test_the_second_source_is_read_four_times_a_day_and_its_clubs_take_our_keys():
    db, calls = _db(), []

    def get(url):
        calls.append(url)
        return [_fx("Paris SG", "Paris FC", NOW), _fx("R. Racing Club", "Nowhere United", NOW)]

    assert cross.fetch(db, NOW, get) == 2 * len(cross.FIXTUREDOWNLOAD) and len(calls) == len(cross.FIXTUREDOWNLOAD)
    assert "https://fixturedownload.com/feed/json/ligue-1-2026" in calls and cross.season(NOW + 60 * 86400) == 2026
    assert db.execute("SELECT home_key, away_key FROM x_matches WHERE league='ligue1' ORDER BY home_name").fetchall() == [("PSG", "PFC"), (None, None)]
    assert db.execute("SELECT home_key FROM x_matches WHERE league='laliga' AND home_name LIKE 'R.%'").fetchone() == ("RAC",)
    assert cross.fetch(db, NOW + 3600, get) == 0 and cross.fetch(db, NOW + cross.EVERY, get) > 0
    assert db.execute("SELECT COUNT(*) FROM x_matches").fetchone()[0] == 2 * len(cross.FIXTUREDOWNLOAD)  # replaced, not added


def test_the_report_says_where_two_sources_differ():
    db = _db()
    assert cross.report(db, NOW) == {}  # no second table yet
    db.executemany("INSERT INTO fd_matches VALUES ('ligue1',?,?,?,?,?,?)", [
        ("PSG", "PFC", NOW - 86400, "FINISHED", 2, 1),       # the same in both
        ("OM", "OL", NOW - 86400, "FINISHED", 1, 0),         # another score
        ("LOSC", "RCL", NOW + 86400, "TIMED", None, None),   # another day
        ("ASM", "OGCN", NOW + 86400, "TIMED", None, None),   # absent from the second source
        ("SRFC", "FCN", NOW + 86400, "POSTPONED", None, None),
        ("TFC", "SB29", NOW + 40 * 86400, "TIMED", None, None)])  # out of the window
    cross.ensure_schema(db)
    assert cross.report(db, NOW)["ligue1"] == {"sources": ["football-data.org"]}  # the second source not read yet
    cross.fetch(db, NOW, lambda url: [
        _fx("Paris SG", "Paris FC", NOW - 86400, (2, 1)), _fx("Marseille", "Lyon", NOW - 86400, (1, 1)),
        _fx("Lille", "Lens", NOW + 3 * 86400), _fx("Strasbourg", "Auxerre", NOW), _fx("Nowhere", "Lens", NOW)])
    r = cross.report(db, NOW)["ligue1"]
    assert (r["games"], r["confirmed"], r["single"]) == (4, 3, 1)
    kinds = {(d["kind"], d["game"]) for d in r["differences"]}
    assert kinds == {("score", "OM – OL"), ("heure", "LOSC – RCL"), ("absent", "ASM – OGCN"), ("absent", "RCSA – AJA"),
                     ("club", "Nowhere – Lens")}, kinds
    assert next(d for d in r["differences"] if d["kind"] == "score")["says"] == {"football-data.org": "1-0", "fixturedownload": "1-1"}
