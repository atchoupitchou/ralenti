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
    # Ligue 1's channel refuses the embedded player (Source.embed): the page links to YouTube; the API said yes
    assert p["videos"][0]["region"] == {"allowed": ["FR"]} and p["videos"][0]["embed"] is False
    assert p["videos"][0]["embeddable"] is True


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
    # Once the day after the last game is over: the next round, whatever the status says.
    cur = matches.current_rounds(db, now + 2 * 86400)
    assert [g["matchday"] for g in cur["ucl"]] == [7]
    # Within 3 h of kick-off, the round is still being played.
    assert [g["matchday"] for g in matches.current_rounds(db, now - 25 * 3600)["ucl"]] == [6, 6]


def test_a_round_played_out_stays_current_until_the_day_after_its_last_game(tmp_path):
    """The user, 27 Dec 2026: « en cours » while the round is being played, Friday to Monday, and the day after
    for the highlights to come; then closed. A game put off to later holds nothing."""
    import sqlite3
    from highlights import matches
    db = sqlite3.connect(tmp_path / "t.db")
    db.row_factory = sqlite3.Row
    matches.ensure_schema(db)
    sat = 1_798_329_600  # Saturday 26 Dec 2026, 00:00 UTC
    rows = [(1, sat + 13 * 3600, 23, "FINISHED"), (2, sat + 15 * 3600, 23, "FINISHED"),
            (3, sat + 16 * 3600, 23, "FINISHED"), (4, sat + 20 * 86400, 23, "TIMED"),  # put off to mid-January
            (5, sat + 3 * 86400 + 20 * 3600, 24, "TIMED")]
    for i, ko, md, st in rows:
        db.execute("INSERT INTO fd_matches (id, league, kickoff, matchday, status, home_name, away_name, stage, updated) "
                   "VALUES (?, 'championship', ?, ?, ?, 'A', 'B', 'REGULAR_SEASON', 0)", (i, ko, md, st))
    def day(at):
        return {g["matchday"] for g in matches.current_rounds(db, at)["championship"]}
    assert day(sat + 23 * 3600) == {23}                 # Saturday night, all played
    assert day(sat + 86400 + 23 * 3600) == {23}         # Sunday: the day after
    assert day(sat + 2 * 86400 + 3600) == {24}          # Monday: closed, the game put off does not hold it
    # The clubs' next game while the round is held: the round after, for the team pages.
    cur = matches.current_rounds(db, sat + 86400 + 23 * 3600)
    assert [g["matchday"] for g in matches.upcoming_rounds(db, {"championship": cur["championship"]})["championship"]] == [24]
    # Two rounds a week: the next one kicks off the day after, and is the one being played.
    db.execute("UPDATE fd_matches SET kickoff=? WHERE id=5", (sat + 86400 + 20 * 3600,))
    assert day(sat + 86400 + 21 * 3600) == {24}


def test_facts_only_what_is_sure(tmp_path):
    """Half-time and referee as given; scorers only when they add up to the score; the table only
    while it has counted exactly the games up to this one."""
    import json
    import sqlite3
    from highlights import matches
    db = sqlite3.connect(tmp_path / "t.db")
    db.row_factory = sqlite3.Row
    matches.ensure_schema(db)
    ins = ("INSERT INTO fd_matches (id, league, kickoff, matchday, status, home_key, away_key, home_name, away_name, "
           "score_home, score_away, ht_home, ht_away, referee, stage, updated) "
           "VALUES (?, 'ligue1', ?, ?, 'FINISHED', ?, ?, 'A', 'B', ?, ?, ?, ?, ?, 'REGULAR_SEASON', 0)")
    db.execute(ins, (1, 1000, 1, "A", "B", 2, 1, 1, 0, "Ref One"))
    db.execute(ins, (2, 2000, 2, "B", "A", 0, 0, None, None, None))
    for k, pos, pts in (("A", 1, 4), ("B", 2, 1)):
        db.execute("INSERT INTO fd_standings VALUES ('ligue1', ?, ?, ?, 2, 0)", (k, pos, pts))
    db.execute("INSERT INTO org_details VALUES (1, 'Stade', 'Ville', ?, 0)",
               (json.dumps([{"side": "home", "name": "X", "minute": "3", "type": "SCORED"}]),))
    g1, g2 = (db.execute("SELECT * FROM fd_matches WHERE id=?", (i,)).fetchone() for i in (1, 2))
    f1, f2 = matches._facts(db, g1), matches._facts(db, g2)
    assert f1["halftime"] == {"home": 1, "away": 0} and f1["referee"] == "Ref One"
    assert f1["stadium"] == {"name": "Stade", "city": "Ville"}
    assert "scorers" not in f1  # one goal listed for three scored
    assert "table" not in f1  # both teams played again since
    assert f2["table"] == {"home": {"position": 2, "points": 1}, "away": {"position": 1, "points": 4}}
    assert "halftime" not in f2 and "referee" not in f2


# ---------- How long the match pages stay (scope's 2026-12-11-duree-pages-match.md) ----------

from highlights.matches import kept_rounds  # noqa: E402

_DAY = 86400
_NOW = 1_797_000_000  # 2026-12-11


def _g(md, days_ago, league="epl", stage=None):
    return {"league": league, "stage": stage, "matchday": md, "kickoff": _NOW - days_ago * _DAY}


def _v(ok=True, **kw):
    return {"dur": 300 if ok else None, "embed": True, "region": None, **kw}


def _mds(keep):
    return sorted(k[2] for _, k in keep)


def test_kept_rounds_stop_at_the_first_round_without_a_video():
    games = [(_g(14, 5), [_v()]), (_g(13, 12), [_v(False)]), (_g(13, 12), [_v()]),
             (_g(12, 19), [_v(False)]), (_g(11, 26), [_v()])]
    # 12 has only a dead video: it ends the chain, and 11 goes although its video plays
    assert _mds(kept_rounds(games, _NOW)) == [13, 14]


def test_a_video_blocked_everywhere_or_not_embeddable_does_not_count():
    games = [(_g(14, 5), [_v()]), (_g(13, 12), [_v(region={"allowed": []}), _v(embed=False)]), (_g(12, 19), [_v()])]
    assert _mds(kept_rounds(games, _NOW)) == [14]


def test_a_round_just_played_does_not_end_the_chain():
    games = [(_g(15, 1), []), (_g(14, 5), [_v()]), (_g(13, 12), [_v()])]
    assert _mds(kept_rounds(games, _NOW)) == [13, 14]


def test_only_the_latest_season():
    games = [(_g(1, 3), [_v()]), (_g(38, 200), [_v()])]  # August, then the May before
    assert _mds(kept_rounds(games, _NOW)) == [1]


def test_a_postponed_game_does_not_move_its_round():
    games = [(_g(14, 5), [_v()]), (_g(13, 12), [_v()]), (_g(13, 12), [_v()]), (_g(13, 2), [_v()]),
             (_g(12, 19), []), (_g(11, 26), [_v()])]
    assert _mds(kept_rounds(games, _NOW)) == [13, 14]


def test_a_cup_tie_is_one_round():
    games = [(_g(None, 3, "ucl", "LAST_16"), [_v()]), (_g(None, 10, "ucl", "LAST_16"), [_v(False)]),
             (_g(8, 40, "ucl", "LEAGUE_STAGE"), [_v()])]
    assert sorted(k[1] for _, k in kept_rounds(games, _NOW)) == ["LAST_16", "LEAGUE_STAGE"]


def _grouped(videos):
    """videos: (hours after the first, title) for one Süper Lig pair -> the games grouped, as (day, count)."""
    from highlights.build import group_matches
    from highlights.classify import Classified
    t0 = 1_762_560_000
    items = [({"id": f"v{i}", "source": "beintr", "title": t, "published": t0 + h * 3600, "enriched": 0,
               "duration": None, "views": None, "region": None, "embeddable": None},
              Classified(league="superlig", teams=("BJK", "TRA"), lang="tr", fmt="highlights"))
             for i, (h, t) in enumerate(videos)]
    return [(round((m["date"] - t0) / 86400), len(m["videos"])) for m in group_matches(items)]


def test_a_late_repost_joins_its_game():
    # beIN SPORTS Australia, six days and a half after the game
    assert _grouped([(0, "a"), (1, "b"), (2, "c"), (156, "d")]) == [(0, 4)]


def test_a_lone_early_video_does_not_hold_the_game():
    # a debate nine days before: its own entry, and the game keeps its day
    assert _grouped([(0, "debate"), (216, "a"), (217, "b")]) == [(0, 1), (9, 2)]


def _indexed(videos, kickoffs):
    """videos: (hours, title) for one EuroLeague pair; kickoffs: hours of its fixtures -> games, rejected."""
    from highlights.build import group_matches
    from highlights.classify import Classified
    t0 = 1_762_560_000
    index = {("euroleague", frozenset(("BAR", "PAR"))): [(t0 + k * 3600, f"el:{k}") for k in kickoffs]}
    items = [({"id": f"v{i}", "source": "euroleague", "title": t, "published": t0 + h * 3600, "enriched": 0,
               "duration": None, "views": None, "region": None, "embeddable": None},
              Classified(league="euroleague", teams=("BAR", "PAR"), lang="en", fmt="highlights"))
             for i, (h, t) in enumerate(videos)]
    rejected: list = []
    games = group_matches(items, index, rejected)
    return [len(m["videos"]) for m in games], [x[2] for x in rejected]


def test_index_mode_no_game_without_a_fixture():
    # a preview before the kickoff, the game, a repost eight days later, a second meeting the next night
    assert _indexed([(-5, "preview"), (3, "a"), (4, "b"), (8 * 24 + 3, "late"), (27, "c")], [0, 24]) \
        == ([2, 1], ["preview", "late"])


def test_index_mode_only_where_there_is_a_schedule():
    from highlights.build import group_matches
    assert _indexed([(3, "a")], []) == ([], ["a"])  # a pair with no fixture: no game
    assert group_matches([], {}, []) == []


def test_an_old_copy_from_football_data_does_not_unplay_a_game(monkeypatch):
    """13 Dec 2026: the API gave Ligue 1's matchday 14 as TIMED again, a day after; the scores stay."""
    import io, json, sqlite3
    from highlights import matches as hm
    db = sqlite3.connect(":memory:")
    hm.ensure_schema(db)
    def game(status, h, a, when="2026-12-12T16:15:00Z", gid=1):
        return {"id": gid, "utcDate": when, "status": status, "matchday": 14, "stage": "REGULAR_SEASON",
                "homeTeam": {"id": 524, "name": "Paris Saint-Germain FC", "shortName": "PSG"},
                "awayTeam": {"id": 1045, "name": "Paris FC", "shortName": "Paris FC"},
                "score": {"fullTime": {"home": h, "away": a}, "halfTime": {}}, "referees": []}
    answers = []
    monkeypatch.setattr(hm, "COMPETITIONS", {"ligue1": "FL1"})
    monkeypatch.setattr(hm.urllib.request, "urlopen",
                        lambda req, timeout=0: io.BytesIO(json.dumps(
                            {"matches": answers.pop(0)} if "/matches" in req.full_url else {}).encode()))
    now = 1797192079  # 13 Dec 2026, 20:01 UTC
    answers.append([game("FINISHED", 2, 0), game("TIMED", None, None, "2026-12-13T21:00:00Z", 2)])
    hm.fetch(db, "t", now)
    answers.append([game("TIMED", None, None), game("TIMED", None, None, "2026-12-13T21:00:00Z", 2)])
    hm.fetch(db, "t", now + 3600)
    assert db.execute("SELECT status, score_home, score_away FROM fd_matches WHERE id=1").fetchone() == ("FINISHED", 2, 0)
    # Nor in play again (13 Dec, 22:30 and 23:30 UTC: pages gone for an hour without a TIMED).
    for status in ("IN_PLAY", "PAUSED"):
        answers.append([game(status, 1, 0), game("TIMED", None, None, "2026-12-13T21:00:00Z", 2)])
        hm.fetch(db, "t", now + 3600 * (2 if status == "IN_PLAY" else 3))
        assert db.execute("SELECT status, score_home FROM fd_matches WHERE id=1").fetchone() == ("FINISHED", 2)
    # A game still to come is updated as before.
    answers.append([game("FINISHED", 2, 0), game("POSTPONED", None, None, "2026-12-13T21:00:00Z", 2)])
    hm.fetch(db, "t", now + 4 * 3600)
    assert db.execute("SELECT status FROM fd_matches WHERE id=2").fetchone() == ("POSTPONED",)


def test_an_ext_league_has_pages_from_its_organiser():
    """J1 (EXT_PAGES): its games and scores come from ext_matches, the score's source is the J.League's."""
    db = _db()
    matches.ensure_schema(db)
    k = 1_797_051_600
    for gid, h, a, st, sc in (("j1:19-HIR-KAS", "HIR", "KAS", "FINISHED", (2, 0)),
                              ("j1:19-SHI-KOB", "SHI", "KOB", None, (None, None))):
        db.execute("INSERT INTO ext_matches (id, league, kickoff, matchday, stage, home_key, away_key, updated, status, "
                   "score_home, score_away) VALUES (?,?,?,?,?,?,?,?,?,?,?)", (gid, "j1", k, 19, None, h, a, k, st, *sc))
    db.execute("INSERT INTO ext_matches (id, league, kickoff, matchday, home_key, away_key, updated, status, score_home, "
               "score_away) VALUES ('euroleague:1','euroleague',?,3,'RMB','BAR',?,'FINISHED',80,70)", (k, k))
    _video(db, "a", "【公式】ハイライト：サンフレッチェ広島vs鹿島アントラーズ 明治安田Ｊ１リーグ 第19節 2026/12/13",
           k + 3 * 3600, source="jleagueja")
    pages = matches.build_pages(db, now=k + 99)
    assert list(pages) == ["j1"]
    p = pages["j1"][0]
    assert (p["fd_id"], p["status"], p["round"]) == ("j1:19-HIR-KAS", "FINISHED", {"md": 19})
    assert p["score"] == {"home": 2, "away": 0, "source": "j-league.or.jp"}
    cur = matches.current_rounds(db, k + 3600)["j1"]
    assert [(g["status"], g["score"]) for g in cur] == [("FINISHED", {"home": 2, "away": 0}), ("TIMED", None)]


def test_nations_league_teams():
    assert matches.team_key("unl", {"name": "France", "shortName": "France"}) == "nations:FRA"


def test_mls_playoffs_are_its_current_round_until_the_cup_is_played():
    db = _db()
    matches.ensure_schema(db)
    k = 1_797_000_000
    rows = [("mls:1", k - 60 * 86400, 34, None, "FINISHED", 2, 1), ("mls:2", k - 2 * 86400, None, "CONF_FINALS", "FINISHED", 1, 0),
            ("mls:3", k + 5 * 86400, None, "FINAL", None, None, None)]
    for gid, ko, md, stage, st, h, a in rows:
        db.execute("INSERT INTO ext_matches (id, league, kickoff, matchday, stage, home_key, away_key, updated, status, "
                   "score_home, score_away) VALUES (?,?,?,?,?,?,?,?,?,?,?)", (gid, "mls", ko, md, stage, "MIA", "VAN", k, st, h, a))
    cur = matches.current_rounds(db, k)["mls"]
    assert [(g["round"], g["status"]) for g in cur] == [({"stage": "FINAL"}, "TIMED")]
    assert [g["matchday"] for g in matches.schedules(db, {"mls": cur}, k)["mls"]] == [34]
    db.execute("UPDATE ext_matches SET status='FINISHED', score_home=1, score_away=0 WHERE id='mls:3'")
    assert "mls" not in matches.current_rounds(db, k + 6 * 86400)  # the Cup played: the season is over


def test_nations_league_rounds_are_cut_by_tier():
    """A League D game without a video does not end League A's chain; each tier's round knows its size."""
    from highlights import calendars
    tiers = calendars._tiers()["unl"]
    a = [k for k, t in tiers.items() if t == "A"][:4]
    d = [k for k, t in tiers.items() if t == "D"][:2]
    g = lambda md, h, w, days: {"league": "unl", "stage": "LEAGUE_STAGE", "matchday": md, "kickoff": _NOW - days * _DAY,
                                "home_key": f"nations:{h}", "away_key": f"nations:{w}"}
    games = [(g(6, a[0], a[1], 30), [_v()]), (g(6, d[0], d[1], 30), [_v(False)]), (g(5, a[2], a[3], 33), [_v()])]
    keep = matches.kept_rounds(games, _NOW)
    assert sorted((k[2], k[3]) for _, k in keep) == [(5, "A"), (6, "A")]
    db = _db()
    matches.ensure_schema(db)
    db.execute("INSERT INTO fd_matches (id, league, kickoff, matchday, status, home_key, away_key, updated, stage) "
               "VALUES (1, 'unl', 0, 6, 'FINISHED', ?, ?, 0, 'LEAGUE_STAGE')", (f"nations:{a[0]}", f"nations:{a[1]}"))
    row = db.execute("SELECT * FROM games").fetchone()
    assert matches.page_round("unl", row, matches.tier_sizes(db)) == {"stage": "LEAGUE_STAGE", "md": 6, "tier": "A", "of": 1}


def test_a_channel_the_embedded_player_refuses_is_embed_false():
    # Ligue 1's channel: the API says embeddable, the player answers 150 (UX, 14 Dec 2026).
    from highlights.build import group_matches
    from highlights.classify import Classified
    t0 = 1_762_560_000
    items = [({"id": f"v{i}", "source": src, "title": "x", "published": t0 + i, "enriched": 0, "duration": None,
               "views": None, "region": None, "embeddable": 1},
              Classified(league="ligue1", teams=("PSG", "OM"), lang="fr", fmt="short"))
             for i, src in enumerate(["ligue1", "daznfr"])]
    games = group_matches(items, {}, [])
    assert [(v["src"], v.get("embed", True)) for v in games[0]["videos"]] == [("ligue1", False), ("daznfr", True)]


def test_index_mode_home_club_from_the_schedule():
    # « Spurs at Cavaliers »: the titles put the visitors first; the schedule knows Cleveland is at home
    from highlights.build import group_matches
    from highlights.classify import Classified
    t0 = 1_797_300_000
    index = {("nba", frozenset(("SAS", "CLE"))): [(t0, "nba:1", "CLE")]}
    items = [({"id": f"v{i}", "source": "nba", "title": "SPURS at CAVALIERS", "published": t0 + 3 * 3600 + i,
               "enriched": 0, "duration": None, "views": None, "region": None, "embeddable": None},
              Classified(league="nba", teams=("SAS", "CLE"), lang="en", fmt="highlights")) for i in range(2)]
    [game] = group_matches(items, index, [])
    assert game["teams"] == ["CLE", "SAS"] and game["kickoff"] == t0 and "_home" not in game


def test_nba_nights():
    # the night as Paris lives it, numbered by its morning from 1 October
    from datetime import datetime, timezone
    from highlights.schedules import nba_night
    def ts(*a):
        return int(datetime(*a, tzinfo=timezone.utc).timestamp())
    assert nba_night(ts(2026, 12, 16, 1)) == nba_night(ts(2026, 12, 16, 4)) == 76  # 2 a.m. and 5 a.m. in Paris, the 16th
    assert nba_night(ts(2026, 12, 25, 17)) == nba_night(ts(2026, 12, 26, 3))  # Christmas Day's 6 p.m. game, that night
    assert nba_night(ts(2026, 10, 21, 0)) == 20
