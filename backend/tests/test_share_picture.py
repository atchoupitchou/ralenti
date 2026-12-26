"""A shared link's picture avoids thumbnails that write the score (the user, 20 Dec 2026: « Sans le score »)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs" / "site"))
import matches  # noqa: E402


def video(vid, src, **kw):
    return {"id": vid, "src": src, "channel": src, "lang": "fr", "fmt": "extended", "dur": 300, "official": True,
            "embed": True, "views": 10, **kw}


def setup(monkeypatch, labels, sizes=None):
    monkeypatch.setattr(matches, "L", "fr")
    monkeypatch.setattr(matches, "THUMB_SCORE", labels)
    monkeypatch.setattr(matches, "plays_here", lambda v: True)
    monkeypatch.setattr(matches, "_THUMB_CACHE", {k: (f"https://i.ytimg.com/vi/{k}/x.jpg", w, 1) for k, w in (sizes or {}).items()})


def test_the_first_video_when_its_source_never_writes_the_score(monkeypatch):
    setup(monkeypatch, {"clean": False, "other": False})
    vs = [video("a", "clean", dur=900), video("b", "other")]
    assert matches.share_candidates(vs) == [vs[0]]
    assert "/vi/a/" in matches.share_picture(vs)[0]


def test_another_source_without_the_score_the_largest_then_the_most_seen(monkeypatch):
    setup(monkeypatch, {"club": True, "c1": False, "c2": False, "c3": False, "chance": None},
          sizes={"b": 640, "c": 1280, "d": 1280})
    vs = [video("a", "club", dur=900), video("b", "c1"), video("c", "c2", views=5), video("d", "c3", views=50),
          video("e", "chance"), video("f", "unknown")]
    assert [v["id"] for v in matches.share_candidates(vs)] == ["b", "c", "d"]
    assert "/vi/d/" in matches.share_picture(vs)[0]


def test_no_clean_source_keeps_the_first_video(monkeypatch):
    setup(monkeypatch, {"club": True, "chance": None})
    vs = [video("a", "club", dur=900), video("e", "chance"), video("f", "unknown")]
    assert matches.share_candidates(vs) == [vs[0]]
    assert "/vi/a/" in matches.share_picture(vs)[0]
    assert matches.share_picture([]) is None


def test_every_label_is_a_source_of_the_catalogue():
    from highlights import catalog
    known = {s.key if hasattr(s, "key") else s for s in catalog.SOURCES} if not isinstance(catalog.SOURCES, dict) else set(catalog.SOURCES)
    labels = {k.split("/")[0] for k in matches.THUMB_SCORE if not k.startswith("_")}  # « source/league »: the source
    assert labels and all(v in (True, False, None) for k, v in matches.THUMB_SCORE.items() if not k.startswith("_"))
    assert not labels - known, sorted(labels - known)


def test_a_source_may_write_the_score_in_one_competition_only(monkeypatch):
    """Sky Germany: no score on the NBA's thumbnails, one on every DFB-Pokal summary (forge, 24 Dec 2026)."""
    setup(monkeypatch, {"skyde": False, "skyde/pokal": True, "clean": False}, {"a": 1280, "b": 480})
    vs = [video("a", "skyde", official=True), video("b", "clean", official=False)]
    assert "/vi/b/" in matches.share_picture(vs, "pokal")[0]
    assert "/vi/a/" in matches.share_picture(vs, "nba")[0]
