"""The view counts: asked with the details, refreshed hourly for recent videos, kept in the feed."""
import json
import time

from highlights import crawl


def _db():
    return crawl.connect(":memory:")


def test_enrich_stores_views_and_refreshes_hourly(monkeypatch):
    db = _db()
    now = int(time.time())
    db.execute("INSERT INTO videos (id, source, title, description, published, first_seen, enriched, duration, embeddable) "
               "VALUES ('a', 's', 't', '', ?, ?, 1, 300, 1)", (now - 3600, now))
    db.commit()
    asked = []

    def fake_get(url):
        asked.append(url)
        assert "statistics" in url
        return json.dumps({"items": [{"id": "a", "contentDetails": {"duration": "PT5M"}, "snippet": {}, "status": {},
                                      "statistics": {"viewCount": "12345"}}]})
    monkeypatch.setattr(crawl, "_get", fake_get)
    crawl.enrich(db, "k")
    assert db.execute("SELECT views FROM videos WHERE id='a'").fetchone()[0] == 12345
    crawl.enrich(db, "k")  # within the hour: not asked again
    assert len(asked) == 1


def test_enrich_asks_the_feed_videos_without_views_once_a_week(monkeypatch):
    """In the feed, on no match page, last asked before the views were: 212 videos on 22 Dec 2026."""
    db = _db()
    now = int(time.time())
    for vid, checked in (("old", now - 14 * 86400), ("fresh", now - 86400), ("gone", now - 14 * 86400)):
        db.execute("INSERT INTO videos (id, source, title, description, published, first_seen, enriched, duration, "
                   "embeddable, region_checked) VALUES (?, 's', 't', '', ?, ?, 1, 300, 1, ?)",
                   (vid, now - 30 * 86400, now, checked))
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    db.execute("INSERT OR REPLACE INTO meta VALUES ('views_refreshed', ?)", (str(now),))
    db.execute("INSERT OR REPLACE INTO meta VALUES ('feed_videos', ?)", (json.dumps(["old", "fresh"]),))
    db.execute("INSERT OR REPLACE INTO meta VALUES ('kept_videos', '[]')")  # on no match page
    db.commit()
    asked = []

    def fake_get(url):
        asked.append(url)
        return json.dumps({"items": [{"id": "old", "contentDetails": {"duration": "PT5M"}, "snippet": {}, "status": {},
                                      "statistics": {}}]})  # the channel hides its counter
    monkeypatch.setattr(crawl, "_get", fake_get)
    crawl.enrich(db, "k")
    assert len(asked) == 1 and "old" in asked[0] and "fresh" not in asked[0] and "gone" not in asked[0]
    crawl.enrich(db, "k")  # still without views, but asked a moment ago: next week
    assert len(asked) == 1


def test_a_recheck_that_finds_the_same_countries_keeps_the_date_the_page_shows(monkeypatch):
    """« Pays vérifiés le … » moved with every weekly recheck and rewrote every match page for it (24 Dec 2026)."""
    db = _db()
    now = int(time.time())
    week = now - 8 * 86400
    rows = (("same", '{"blocked": ["FR", "DE"]}'), ("open", None), ("changed", '{"blocked": ["FR"]}'),
            ("closed", None), ("gone", None))
    for vid, region in rows:
        db.execute("INSERT INTO videos (id, source, title, description, published, first_seen, enriched, duration, "
                   "embeddable, region, region_checked, region_since) VALUES (?, 's', 't', '', ?, ?, 1, 300, 1, ?, ?, ?)",
                   (vid, now - 30 * 86400, now, region, week, week))
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    db.execute("INSERT OR REPLACE INTO meta VALUES ('views_refreshed', ?)", (str(now),))
    db.execute("INSERT OR REPLACE INTO meta VALUES ('kept_videos', ?)", (json.dumps([r[0] for r in rows]),))
    db.commit()

    def item(vid, rr=None, embeddable=True):
        cd = {"duration": "PT5M", **({"regionRestriction": rr} if rr else {})}
        return {"id": vid, "contentDetails": cd, "snippet": {}, "status": {"embeddable": embeddable}, "statistics": {}}
    monkeypatch.setattr(crawl, "_get", lambda url: json.dumps({"items": [
        item("same", {"blocked": ["DE", "FR"]}),  # the same countries, in another order
        item("open"), item("changed", {"blocked": ["FR", "IT"]}), item("closed", embeddable=False)]}))
    crawl.enrich(db, "k")
    got = {r[0]: (r[1], r[2]) for r in db.execute("SELECT id, region_since, region_checked FROM videos")}
    assert all(checked >= now for _, checked in got.values())  # all five were asked again
    assert got["same"][0] == week and got["open"][0] == week
    # the same countries in another order: what is stored (and listed on the page) stays as it was
    assert db.execute("SELECT region FROM videos WHERE id='same'").fetchone()[0] == '{"blocked": ["FR", "DE"]}'
    assert json.loads(db.execute("SELECT region FROM videos WHERE id='changed'").fetchone()[0]) == {"blocked": ["FR", "IT"]}
    assert got["changed"][0] >= now and got["closed"][0] >= now and got["gone"][0] >= now
