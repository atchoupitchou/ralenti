"""The feed's "note": how lively a game was, without its score (highlights/note.py)."""
import sqlite3

from highlights import note


def test_football_goalless_and_one_sided_games_stay_low():
    assert note.football((0, 0)) == 0
    assert note.football((1, 0)) == 0
    assert note.football((4, 0), half=(2, 0)) == 0  # many goals, no contest
    assert note.football((3, 1)) == 1 and note.football((1, 5)) == 1  # six goals one way: no more than a 4-2


def test_football_turns_count_more_than_goals():
    # 0-2 then 3-2: a level, a lead that changes hands
    assert note.football((3, 2), goals=[(10, 1), (20, 1), (50, 0), (70, 0), (80, 0)]) == 3
    # the same score, the home side always ahead
    assert note.football((3, 2), goals=[(10, 0), (20, 0), (50, 1), (70, 0), (80, 1)]) == 1
    # a late equaliser
    assert note.football((1, 1), goals=[(10, 0), (90, 1)]) == 2
    assert note.football((1, 1), goals=[(10, 0), (60, 1)]) == 1


def test_football_without_minutes_reads_half_time():
    assert note.football((2, 1), half=(0, 1)) > note.football((2, 1), half=(1, 0))
    assert note.football((1, 1), pens=True) > note.football((1, 1))


def test_goals_that_do_not_add_up_are_left_out():
    assert note.football((2, 0), goals=[(10, 0)]) == note.football((2, 0))


def test_quarters():
    assert note.quarters([[25, 25, 25, 25], [20, 20, 20, 20]], note.QUARTERS["nba"]) == 0
    assert note.quarters([[25, 25, 25, 26], [25, 25, 25, 25]], note.QUARTERS["nba"]) == 3
    # eight points apart, but the lead changed twice and it went to overtime
    assert note.quarters([[30, 10, 30, 20, 18], [20, 30, 20, 20, 10]], note.QUARTERS["nba"]) == 3


def _db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE fd_matches (id INTEGER, status TEXT, score_home INTEGER, score_away INTEGER, "
               "ht_home INTEGER, ht_away INTEGER)")
    db.execute("INSERT INTO fd_matches VALUES (7, 'FINISHED', 3, 2, 0, 2)")
    db.execute("INSERT INTO fd_matches VALUES (8, 'FINISHED', 0, 0, 0, 0)")
    return db


def _video(src, views, published=0):
    return {"src": src, "views": views, "published": published}


def test_annotate_score_first_then_views_and_never_the_score():
    ms = [{"id": "x", "league": "epl", "videos": [_video("a", 1)]},
          {"id": "y", "league": "epl", "videos": [_video("a", 10 ** 9)]},  # goalless: the views do not lift it
          *({"league": "top14", "videos": [_video("b", 100)]} for _ in range(5)),
          {"league": "top14", "videos": [_video("b", 400)]}]
    note.annotate(_db(), ms, {"x": "fd:7", "y": "fd:8"}, {"epl"}, now=3600)
    assert ms[0]["note"] == 3 and "note" not in ms[1]
    assert "note" not in ms[2] and ms[-1]["note"] == 3
    assert all(set(m) <= {"id", "league", "videos", "note"} for m in ms)


def test_annotate_without_tables():
    ms = [{"id": "x", "league": "epl", "videos": []}]
    note.annotate(sqlite3.connect(":memory:"), ms, {"x": "fd:7"}, {"epl"}, now=0)
    assert ms == [{"id": "x", "league": "epl", "videos": []}]


def test_a_league_is_ranked_on_one_scale_whatever_the_rule():
    # Thirty games known by their views alone, another league's thirty by their scores: a tenth of each at 3.
    by_views = [{"id": f"v{i}", "league": "top14", "videos": [_video("b", 100 + 40 * i)]} for i in range(30)]
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE fd_matches (id INTEGER, status TEXT, score_home INTEGER, score_away INTEGER)")
    db.executemany("INSERT INTO fd_matches VALUES (?, 'FINISHED', ?, 0)", [(i, i % 7) for i in range(30)])
    scored = [{"id": f"s{i}", "league": "epl", "videos": []} for i in range(30)]
    note.annotate(db, by_views + scored, {f"s{i}": f"fd:{i}" for i in range(30)}, {"epl"}, now=3600)
    for games in (by_views, scored):
        assert 2 <= sum(m.get("note") == 3 for m in games) <= 4
        assert sum("note" in m for m in games) <= 20
    assert all("note" not in m for i, m in enumerate(scored) if i % 7 < 3)  # 2-0 and less: under the floor


def test_the_most_watched_of_two_equal_games_ranks_first():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE fd_matches (id INTEGER, status TEXT, score_home INTEGER, score_away INTEGER)")
    db.executemany("INSERT INTO fd_matches VALUES (?, 'FINISHED', 2, 2)", [(i,) for i in range(20)])
    ms = [{"id": f"s{i}", "league": "epl", "videos": [_video("a", 100 + i)]} for i in range(20)]
    note.annotate(db, ms, {f"s{i}": f"fd:{i}" for i in range(20)}, {"epl"}, now=3600)
    assert ms[-1]["note"] == 3 and ms[0].get("note", 0) < ms[-1]["note"]
