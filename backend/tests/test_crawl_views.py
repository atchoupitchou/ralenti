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
