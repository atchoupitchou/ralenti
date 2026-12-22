"""Each run's figures (stats.py): the quota by Pacific day, and nothing secret in runs.json."""
import json
import sqlite3
from datetime import datetime, timezone

from highlights import crawl, stats


def ts(text):
    return datetime.fromisoformat(text).replace(tzinfo=timezone.utc).timestamp()


def test_the_quota_day_is_the_pacific_one():
    assert stats.pacific_day(ts("2026-12-20T07:59:00")) == "2026-12-19"  # 23:59 in Los Angeles
    assert stats.pacific_day(ts("2026-12-20T08:00:00")) == "2026-12-20"  # midnight: Google's reset
    assert stats.pacific_day(ts("2026-07-01T06:59:00")) == "2026-06-30"  # summer time: UTC-7


def test_runs_add_up_by_day(tmp_path):
    db = sqlite3.connect(":memory:")
    stats.record(db, ts("2026-12-20T07:45:00"), ts("2026-12-20T07:50:00"), 1_500_000, True, {"playlistItems": 4, "videos": 3})
    stats.record(db, ts("2026-12-20T08:00:00"), ts("2026-12-20T08:06:00"), 1_500_100, True, {"playlistItems": 2})
    data = stats.record(db, ts("2026-12-20T08:15:00"), ts("2026-12-20T08:15:40"), None, False, {"videos": 1})
    assert data["quota"] == {"2026-12-19": 7, "2026-12-20": 3}
    assert [r["units"] for r in data["runs"]] == [7, 2, 1]
    assert data["runs"][0] == {"t": "2026-12-20T07:45:00Z", "day": "2026-12-19", "units": 7,
                               "by": {"playlistItems": 4, "videos": 3}, "seconds": 300, "feed_bytes": 1_500_000, "ok": True}
    assert data["runs"][2]["ok"] is False and data["runs"][2]["feed_bytes"] is None
    stats.write(data, tmp_path / "runs.json")
    out = json.loads((tmp_path / "runs.json").read_text())
    assert out["today"] == {"day": "2026-12-20", "units": 3}
    assert set(out) == {"note", "today", "quota", "runs"}
    assert set(out["runs"][0]) == {"t", "day", "units", "by", "seconds", "feed_bytes", "ok"}  # nothing else: the branch is public


def test_only_so_many_runs_and_days_are_kept():
    db = sqlite3.connect(":memory:")
    for i in range(stats.KEEP + 5):
        data = stats.record(db, ts("2026-01-01T00:00:00") + i * 86400, ts("2026-01-01T00:01:00") + i * 86400, 1, True, {"videos": 1})
    assert len(data["runs"]) == stats.KEEP and len(data["quota"]) == stats.DAYS


def test_every_api_call_is_counted(monkeypatch):
    seen = []
    monkeypatch.setattr(crawl, "_get", lambda url, timeout=15: seen.append(url) or b"{}")
    crawl.API_UNITS.clear()
    crawl._api("videos", "id=x&key=SECRET")
    crawl._api("videos", "id=y&key=SECRET")
    crawl._api("playlistItems", "playlistId=z&key=SECRET")
    assert crawl.API_UNITS == {"videos": 2, "playlistItems": 1}
    assert seen[0] == "https://www.googleapis.com/youtube/v3/videos?id=x&key=SECRET"
    crawl.API_UNITS.clear()


def test_index_report_methods_and_rejects():
    import sqlite3
    from highlights import build, catalog, matches
    db = sqlite3.connect(":memory:")
    r = stats.index_report(db)
    assert r["rejects"] == [] and r["rejects_total"] == 0
    modes = {k: v["mode"] for k, v in r["leagues"].items()}
    assert set(modes.values()) <= {"index", "calendrier", "titres", "cartes"}
    assert modes["ligue1"] == "index" and modes["nba"] == "index" and modes["top14"] == "index" and modes["proleague"] == "titres" and modes["ufc"] == "cartes"
    assert not set(modes) & catalog.closed_leagues() and r["leagues"]["uel"]["rejected_7d"] == 0
    db.execute("CREATE TABLE index_rejects (id TEXT PRIMARY KEY, league TEXT, title TEXT, seen INTEGER)")
    db.executemany("INSERT INTO index_rejects VALUES (?,?,?,?)",
                   [(f"v{i:04d}", "uel", f"Titre é {i}", 1797700000 + i) for i in range(stats.REJECTS + 5)])
    r = stats.index_report(db, now=1797700000 + 7 * 86400 + 100)
    assert r["leagues"]["uel"]["rejected_7d"] == stats.REJECTS + 5 - 100 and r["leagues"]["nba"]["rejected_7d"] == 0
    assert r["rejects_total"] == stats.REJECTS + 5 and len(r["rejects"]) == stats.REJECTS
    assert r["rejects"][0] == {"id": f"v{stats.REJECTS + 4:04d}", "league": "uel", "title": f"Titre é {stats.REJECTS + 4}",
                               "seen": datetime.fromtimestamp(1797700000 + stats.REJECTS + 4, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def test_index_report_says_which_videos_are_still_set_aside():
    import sqlite3
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE index_rejects (id TEXT PRIMARY KEY, league TEXT, title TEXT, seen INTEGER)")
    db.executemany("INSERT INTO index_rejects VALUES (?,?,?,?)", [("a", "uel", "A", 10), ("b", "uel", "B", 20), ("c", "nba", "C", 30)])
    r = stats.index_report(db)
    assert "current" not in r and "rejected_now" not in r["leagues"]["uel"] and "still" not in r["rejects"][0]
    db.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
    db.execute("INSERT INTO meta VALUES ('index_rejects_now', ?)", (json.dumps(["b", "c"]),))
    r = stats.index_report(db)
    assert r["current"] == 2 and r["leagues"]["uel"]["rejected_now"] == 1 and r["leagues"]["nba"]["rejected_now"] == 1
    assert r["leagues"]["ligue1"]["rejected_now"] == 0
    assert [(x["id"], x.get("still")) for x in r["rejects"]] == [("c", True), ("b", True), ("a", None)]
    db.execute("UPDATE meta SET v='[]'")
    assert stats.index_report(db)["current"] == 0


def test_index_report_lists_every_video_still_set_aside_however_old():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
    db.execute("CREATE TABLE index_rejects (id TEXT PRIMARY KEY, league TEXT, title TEXT, seen REAL)")
    db.executemany("INSERT INTO index_rejects VALUES (?,?,?,?)",
                   [(f"v{i:04d}", "uel", "t", 1797700000 + i) for i in range(stats.REJECTS + 5)])
    db.execute("INSERT INTO meta VALUES ('index_rejects_now', ?)", (json.dumps(["v0000", "v0002", "v0404"]),))
    r = stats.index_report(db, now=1797700000 + 1000)
    ids = [x["id"] for x in r["rejects"]]
    assert len(ids) == stats.REJECTS + 2 and ids[-2:] == ["v0002", "v0000"]
    assert sum(1 for x in r["rejects"] if x.get("still")) == r["current"] == 3
