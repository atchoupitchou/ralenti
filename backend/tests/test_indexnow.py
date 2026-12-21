"""IndexNow: a page is sent when it is new or when its videos or score change, never for a change of layout, and
never more than CAP addresses a day (scope's 2026-12-20-bing.md: 960,200 addresses in eight days, none explored)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs" / "site"))
import indexnow  # noqa: E402

NOW = 1797780000
DAYS = ["2026-12-%02d" % d for d in range(1, 21)]


def game(site, day, slug="a-b", video="AAAAAAAAAAA", score="(1-0)", layout="one", lang=""):
    d = site / lang / "match" / "ligue1" / f"{day}-{slug}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(f'<title>A – B {score}, résumé</title><body class="{layout}">'
                                  f'<a href="https://www.youtube.com/watch?v={video}">x</a>', encoding="utf-8")
    return f"https://ralenti.app/{lang + '/' if lang else ''}match/ligue1/{day}-{slug}/"


def run(site, monkeypatch, old, now=NOW, ok=True):
    calls = []
    monkeypatch.setattr(indexnow, "previous", lambda: json.loads(json.dumps(old)))
    monkeypatch.setattr(indexnow, "send", lambda urls: calls.append(list(urls)) or ok)
    indexnow.main(site, now=now)
    return calls, json.loads((site / "indexnow.json").read_text())


def test_layout_change_sends_nothing_but_new_video_or_score_does(tmp_path, monkeypatch):
    u = game(tmp_path, DAYS[0])
    calls, st = run(tmp_path, monkeypatch, {})
    assert calls == [[u]] and st[u]["sent"] == NOW
    game(tmp_path, DAYS[0], layout="two")
    calls, st2 = run(tmp_path, monkeypatch, st)
    assert calls == [] and st2[u] == st[u]
    game(tmp_path, DAYS[0], layout="two", score="(2-0)")
    calls, st3 = run(tmp_path, monkeypatch, st2)
    assert calls == [[u]]
    game(tmp_path, DAYS[0], layout="two", score="(2-0)", video="BBBBBBBBBBB")
    assert run(tmp_path, monkeypatch, st3)[0] == [[u]]


def test_pages_known_from_the_old_state_are_not_sent_again(tmp_path, monkeypatch):
    u = game(tmp_path, DAYS[0])
    calls, st = run(tmp_path, monkeypatch, {u: {"h": "0123456789abcdef", "sent": 5}})
    assert calls == [] and "c" in st[u] and st[u]["sent"] == 5
    game(tmp_path, DAYS[0], video="BBBBBBBBBBB")
    assert run(tmp_path, monkeypatch, st)[0] == [[u]]


def test_cap_a_day_most_recent_first_and_the_rest_the_next_day(tmp_path, monkeypatch):
    monkeypatch.setattr(indexnow, "CAP", 5)
    urls = [game(tmp_path, d) for d in DAYS[:8]]
    calls, st = run(tmp_path, monkeypatch, {})
    assert calls == [urls[:2:-1]] and st["_day"] == {"day": "2026-12-20", "n": 5}
    calls, st = run(tmp_path, monkeypatch, st, now=NOW + 900)
    assert calls == [] and st["_day"]["n"] == 5
    calls, st = run(tmp_path, monkeypatch, st, now=NOW + 86400)
    assert calls == [urls[2::-1]] and st["_day"]["n"] == 3


def test_a_failed_call_keeps_the_pages_to_send(tmp_path, monkeypatch):
    u = game(tmp_path, DAYS[0])
    calls, st = run(tmp_path, monkeypatch, {}, ok=False)
    assert "c" not in st[u] and st["_day"]["n"] == 0
    assert run(tmp_path, monkeypatch, st)[0] == [[u]]


def test_pages_gone_are_told_inside_the_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(indexnow, "CAP", 3)
    urls = [game(tmp_path, d) for d in DAYS[:2]]
    old = {f"https://ralenti.app/match/ligue1/2026-08-0{i}-x-y/": {"c": "x", "sent": 1} for i in range(1, 4)}
    calls, st = run(tmp_path, monkeypatch, old)
    assert calls[0] == urls[::-1] and len(calls[1]) == 1
    assert sum(1 for v in st.values() if v.get("gone")) == 2 and st["_day"]["n"] == 3
    calls, st = run(tmp_path, monkeypatch, st, now=NOW + 86400)
    assert len(calls) == 1 and len(calls[0]) == 2 and not any(v.get("gone") for v in st.values())


def test_home_and_vpn_pages_once_a_day(tmp_path, monkeypatch):
    (tmp_path / "index.html").write_text("home 1")
    (tmp_path / "en" / "vpn").mkdir(parents=True)
    (tmp_path / "en" / "index.html").write_text("home en")
    (tmp_path / "en" / "vpn" / "index.html").write_text("vpn")
    (tmp_path / "tv").mkdir()
    (tmp_path / "tv" / "index.html").write_text("app")
    calls, st = run(tmp_path, monkeypatch, {})
    assert sorted(calls[0]) == ["https://ralenti.app/", "https://ralenti.app/en/", "https://ralenti.app/en/vpn/"]
    (tmp_path / "index.html").write_text("home 2")
    assert run(tmp_path, monkeypatch, st, now=NOW + 3600)[0] == []
    assert run(tmp_path, monkeypatch, st, now=NOW + 90000)[0] == [["https://ralenti.app/"]]
