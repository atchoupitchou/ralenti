"""The Threads account: an error on one message sets that game aside, an error on the account stops it."""
import importlib.util
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("threads_post", Path(__file__).parents[2] / ".github/threads_post.py")
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)


def run(tmp_path, monkeypatch, answers, state=None, games=("a", "b"), here=1, ago=4):
    """One run at noon in Paris, with Threads answering by `answers(method, path, params)`."""
    now = datetime(2026, 12, 26, 11, 0, tzinfo=timezone.utc).timestamp()
    posts = [{"league": "epl", "slug": s, "home": "H" + s, "away": "A" + s, "league_name": "Premier League", "round": "J1",
              "versions": 2, "here": here, "url": f"https://ralenti.app/match/epl/{s}/", "official": True, "views": 100 - i,
              "kickoff": datetime.fromtimestamp(now - ago * 3600, timezone.utc).isoformat()} for i, s in enumerate(games)]
    (tmp_path / "posts.json").write_text(json.dumps(posts))
    if state is not None:
        (tmp_path / "threads.json").write_text(json.dumps(state))
    monkeypatch.setenv("THREADS_ENABLED", "1")
    monkeypatch.setenv("THREADS_TOKEN", "x")
    monkeypatch.setenv("THREADS_RESTART", "")
    monkeypatch.setattr(tp, "call", lambda method, path, **params: answers(method, path, params))
    monkeypatch.setattr(tp, "token", lambda *a: "x")
    monkeypatch.setattr(tp.time, "sleep", lambda s: None)
    monkeypatch.setattr(tp.time, "time", lambda: now)
    monkeypatch.setattr(sys, "argv", ["threads_post.py", "--posts", str(tmp_path / "posts.json"), "--state", str(tmp_path)])
    assert tp.main() == 0
    return json.loads((tmp_path / "threads.json").read_text())


def threads(publish, mine=()):
    def answers(method, path, params):
        if path == "me/threads_publishing_limit":
            return {"data": [{"quota_usage": 1}]}
        if path == "me/threads_insights":
            raise tp.ThreadsError(400, 10, "Application does not have permission for this action")
        if path == "me/threads" and method == "GET":
            return {"data": [{"text": t} for t in mine]}
        if path == "me/threads":
            return {"id": "box"}
        if path == "1/insights":
            assert params["metric"] == "likes,replies,reposts,quotes"  # never the views, never the account's figures
            return {"data": [{"name": "likes", "values": [{"value": 3}]}, {"name": "replies", "values": [{"value": 1}]},
                             {"name": "reposts", "values": [{"value": 0}]}, {"name": "quotes", "total_value": {"value": 2}}]}
        if path == "box":
            return {"status": "FINISHED"}
        if path == "me/threads_publish":
            return publish()
        raise AssertionError(path)
    return answers


def fatal():
    raise tp.ThreadsError(400, -1, "Fatal")


def test_meta_fatal_sets_the_game_aside_and_the_account_goes_on(tmp_path, monkeypatch):
    st = run(tmp_path, monkeypatch, threads(fatal))
    assert "stopped" not in st and st["failed"]["epl/a"]["n"] == 1 and st["failed_row"] == 1
    # the next run sends the same game once more, and it passes
    st["last"] = 0
    st = run(tmp_path, monkeypatch, threads(lambda: {"id": "1"}), st)
    assert "epl/a" in st["posted"] and st["failed"] == {} and st["failed_row"] == 0
    assert st["ids"] == {"epl/a": "1"} and st["insights"] is False  # for the admin's figures


def test_a_game_refused_twice_is_left_and_the_next_one_goes(tmp_path, monkeypatch):
    st = run(tmp_path, monkeypatch, threads(fatal))
    st["last"] = 0
    st = run(tmp_path, monkeypatch, threads(fatal), st)
    assert st["failed"]["epl/a"]["n"] == 2 and "stopped" not in st
    st["last"], sent = 0, []
    st = run(tmp_path, monkeypatch, threads(lambda: sent.append(1) or {"id": "2"}), st)
    assert "epl/b" in st["posted"] and "epl/a" not in st["posted"] and sent == [1]


def test_three_refusals_in_a_row_stop_the_account(tmp_path, monkeypatch):
    st = None
    for _ in range(3):
        st = run(tmp_path, monkeypatch, threads(fatal), st, games=("a", "b", "c"))
        st["last"] = 0
    assert "stopped" in st


def test_a_refused_token_stops_at_once(tmp_path, monkeypatch):
    def expired():
        raise tp.ThreadsError(400, 190, "Error validating access token")
    assert "stopped" in run(tmp_path, monkeypatch, threads(expired))


def test_a_message_meta_published_while_answering_fatal_is_not_sent_twice(tmp_path, monkeypatch):
    st = run(tmp_path, monkeypatch, threads(fatal))
    st["last"], sent = 0, []
    st = run(tmp_path, monkeypatch, threads(lambda: sent.append(1) or {"id": "3"},
                                            mine=["Résumé Ha – Aa\nhttps://ralenti.app/match/epl/a/"]), st)
    assert "epl/a" in st["posted"] and sent == [] and st["failed"] == {}


def test_a_container_in_error_is_not_published(tmp_path, monkeypatch):
    base, sent = threads(lambda: sent.append(1) or {"id": "4"}), []

    def answers(method, path, params):
        return {"status": "ERROR", "error_message": "FAILED_DOWNLOADING_LINK"} if path == "box" else base(method, path, params)
    st = run(tmp_path, monkeypatch, answers)
    assert sent == [] and "container ERROR" in st["failed"]["epl/a"]["why"] and "stopped" not in st


def test_a_lifted_stop_is_written_even_when_nothing_is_ready(tmp_path, monkeypatch):
    def go(restart):
        st = {"posted": {}, "stopped": "2026-12-20 15:02: HTTP 400, code -1: Fatal (publish: epl/x)", "insights": True}
        (tmp_path / "threads.json").write_text(json.dumps(st))
        (tmp_path / "posts.json").write_text("[]")
        monkeypatch.setenv("THREADS_ENABLED", "1")
        monkeypatch.setenv("THREADS_TOKEN", "x")
        monkeypatch.setenv("THREADS_RESTART", restart)
        monkeypatch.setattr(sys, "argv", ["threads_post.py", "--posts", str(tmp_path / "posts.json"), "--state", str(tmp_path)])
        assert tp.main() == 0
        return json.loads((tmp_path / "threads.json").read_text())
    assert "stopped" in go("")
    st = go("2026-12-25 10:58")
    assert "stopped" not in st and st["stopped_before"].startswith("2026-12-20 15:02")


def test_public_figures_of_each_message_are_read_every_six_hours(tmp_path, monkeypatch):
    st = run(tmp_path, monkeypatch, threads(lambda: {"id": "1"}), {"posted": {}, "insights": True})
    assert st["names"] == {"epl/a": "Ha – Aa"} and "figures" not in st  # nothing to read before the first message
    st["last"] = 9e12  # no new message at the next run
    st = run(tmp_path, monkeypatch, threads(fatal), st)
    assert st["figures"]["epl/a"] == {"likes": 3, "replies": 1, "reposts": 0, "quotes": 2, "t": int(st["figures_at"])}
    assert not {"views", "followers"} & set(json.dumps(st).replace('"', " ").split())


def test_messages_go_from_seven_to_one_in_paris(tmp_path, monkeypatch):
    real = tp.datetime

    def at(hour):
        class Clock(real):
            @classmethod
            def fromtimestamp(cls, t, tz=None):
                d = real.fromtimestamp(t, tz)
                return d.replace(hour=hour) if tz is tp.PARIS else d
        monkeypatch.setattr(tp, "datetime", Clock)
        st = run(tmp_path, monkeypatch, threads(lambda: {"id": "1"}), {"posted": {}})
        monkeypatch.setattr(tp, "datetime", real)
        return bool(st["posted"])
    assert [h for h in range(24) if not at(h)] == [1, 2, 3, 4, 5, 6]


def test_a_game_is_announced_only_once_a_version_plays_in_france(tmp_path, monkeypatch):
    """The user, 31 Dec 2026: « il faut toujours au moins un résumé visible en France (peu importe la langue) »: the
    game waits for one, however long, and is left at the end of its window."""
    ok = threads(lambda: {"id": "1"})
    assert not run(tmp_path, monkeypatch, ok, {"posted": {}}, here=0, ago=9)["posted"]
    assert not run(tmp_path, monkeypatch, ok, {"posted": {}}, here=0, ago=23)["posted"]
    assert run(tmp_path, monkeypatch, ok, {"posted": {}}, here=1, ago=23)["posted"]
    assert not run(tmp_path, monkeypatch, ok, {"posted": {}}, here=1, ago=25)["posted"]  # too old: left


def test_an_nba_game_waits_for_beins_video_and_links_its_page(monkeypatch):
    """The user, 31 Dec 2026: « il faut faire pointer les posts NBA vers les pages de match. Et même attendre
    l'arrivée du résumé sur BeIN pour envoyer le post sur Threads. »"""
    monkeypatch.setattr(tp, "nba_qualified", lambda: set())
    day = datetime(2026, 12, 30, 1, 0, tzinfo=timezone.utc)

    def game(i, away, srcs):
        return {"id": i, "league": "nba", "home": "Spurs", "away": away, "teams": ["SAS", "XXX"],
                "date": day.timestamp() + 9000, "kickoff": day.timestamp(), "videos": [{"src": s, "id": s} for s in srcs]}
    feed = {"sources": {}, "matches": [game("nba-1", "Heat", ["nbabrasil", "nbaextra"]), game("nba-2", "Nets", ["nba"]),
                                       game("nba-3", "Bulls", ["nbaextra"])]}
    pages = [{"league": "nba", "home": "Spurs", "away": a, "kickoff": "2026-12-30T01:00:00Z",
              "url": f"https://ralenti.app/match/nba/2026-12-29-spurs-{a.lower()}/"} for a in ("Heat", "Nets")]
    out = tp.nba_posts(feed, pages)
    assert [(p["slug"], p["url"]) for p in out] == [("nba-1", "https://ralenti.app/match/nba/2026-12-29-spurs-heat/")]


def test_ligue_1_has_three_days_and_the_rest_one():
    """The user, 31 Dec 2026: « 72h pour la ligue 1 seulement. 24h pour le reste. »"""
    assert tp.window({"league": "ligue1"}) == 72 * 3600
    assert tp.window({"league": "ucl"}) == 48 * 3600  # the user, 31 Dec 2026: « oui » to the content agent's question
    assert {tp.window({"league": x}) for x in ("epl", "laliga", "nba", "bundesliga")} == {24 * 3600}


def test_a_game_noted_three_is_not_to_be_missed():
    p = {"league": "epl", "home": "Brentford", "away": "Newcastle", "round": "18e journée", "versions": 12, "here": 4,
         "url": "https://ralenti.app/match/epl/x/", "note": 3}
    assert tp.message(p) == ("Résumé Brentford – Newcastle\n#PremierLeague · 18e journée\n\nÀ ne pas rater.\n"
                             "12 versions, dont 4 visibles en France.\nhttps://ralenti.app/match/epl/x/")
    assert "rater" not in tp.message({**p, "note": 2}) and "rater" not in tp.message({k: v for k, v in p.items() if k != "note"})
    assert "À ne pas rater.\n" in tp.message({**p, "league": "nba"})


def test_the_game_with_the_most_points_goes_first_then_the_oldest(tmp_path, monkeypatch):
    """The user, 31 Dec 2026: « je valide ce système de points »: the two clubs' standing and the feed's note."""
    assert tp.points({"home": "PSG", "away": "Lens", "note": 2}) == 7
    assert tp.points({"home": "Brest", "away": "Metz"}) == 0
    posts = [{"ids": ["x", "y"]}, {"ids": ["z"]}, {}]
    tp.noted(posts, {"matches": [{"note": 3, "videos": [{"id": "y"}]}, {"videos": [{"id": "z"}]}]})
    assert [p["note"] for p in posts] == [3, 0, 0]
    sent = []

    def answers(method, path, params):
        if path == "me/threads" and method != "GET":
            sent.append(params["text"])
        return threads(lambda: {"id": "1"})(method, path, params)
    monkeypatch.setitem(tp.STANDING, "Hb", 3)  # game « b » is seen less (run: views 100 - i) and has more points
    run(tmp_path, monkeypatch, answers, {"posted": {}})
    assert "Hb – Ab" in sent[0]
