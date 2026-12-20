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
