"""The nine leagues read at football-data.org are in index mode: a video joins a game of their schedule or none
(scope's 2026-12-20-bilan-mode-index.md: 18 games that never were, made from titles)."""
import sqlite3

from highlights import build


def db_with(rows):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("CREATE TABLE fd_matches (id INTEGER PRIMARY KEY, league TEXT, kickoff INTEGER, status TEXT, "
               "home_key TEXT, away_key TEXT)")
    db.executemany("INSERT INTO fd_matches VALUES (?,?,?,?,?,?)", rows)
    return db


def test_fixtures_take_the_nine_leagues_from_fd_matches():
    db = db_with([(1, "laliga", 1000, "FINISHED", "FCB", "RMA"), (2, "laliga", 2000, "POSTPONED", "ATM", "SEV"),
                  (3, "laliga", 3000, "TIMED", None, "SEV"), (4, "uel", 4000, "FINISHED", "ROM", "LYO"),
                  (5, "ucl", 5000, "SCHEDULED", "PSG", "BAY")])
    fx = build.fixtures(db)
    assert fx[("laliga", frozenset(("FCB", "RMA")))] == [(1000, "fd:1", "FCB")]
    assert ("laliga", frozenset(("ATM", "SEV"))) not in fx  # postponed: no game to join until it has a new day
    assert ("uel", frozenset(("ROM", "LYO"))) not in fx  # UEFA's own schedule is ext_matches' business
    assert fx[("ucl", frozenset(("PSG", "BAY")))] == [(5000, "fd:5", "PSG")]
    assert {k[0] for k in fx} == {"laliga", "ucl"}


def test_a_video_joins_a_scheduled_game_or_none():
    fx = build.fixtures(db_with([(1, "laliga", 1_000_000, "FINISHED", "FCB", "RMA")]))
    day = 86400
    assert build.fixture_of(fx, "laliga", ("RMA", "FCB"), 1_000_000 + 3 * 3600) == ("fd:1", 1_000_000, "FCB")
    assert build.fixture_of(fx, "laliga", ("RMA", "FCB"), 1_000_000 - 2 * day) is None  # an archive before the game
    assert build.fixture_of(fx, "laliga", ("RMA", "FCB"), 1_000_000 + 8 * day) is None
    assert build.fixture_of(fx, "laliga", ("GIR", "FCB"), 1_000_000 + 3600) is None  # basketball's Girona – Barça


def test_no_table_keeps_the_titles():
    db = sqlite3.connect(":memory:")
    assert build.fixtures(db) == {}
