import json

from highlights import badges


def test_badges_from_scope_table(tmp_path):
    t = tmp_path / "p.json"
    t.write_text(json.dumps({"teams": {
        "ligue1:OL": {"sigle": "OL", "c1": "#ffffff", "c2": "#1A3E8C", "motif": "uni"},
        "ligue1:XX": {"sigle": "XX", "c1": "#FFFF00", "c2": "#FFFFFF"},
        "ligue1:OM": {"sigle": "OM", "c1": "#FFFFFF", "c2": "#000000", "c2_maillot": "#2FAEE0"},  # ring in the club's colour   # yellow on yellow: black instead
        "ligue1:BAD": {"sigle": "TOOLONG", "c1": "#000000", "c2": "#FFFFFF"},
    }}))
    b = badges.load(t)
    assert b["ligue1:OL"] == ["OL", "#FFFFFF", "#1A3E8C", "#1A3E8C"]
    assert b["ligue1:OM"] == ["OM", "#FFFFFF", "#000000", "#2FAEE0"]
    assert b["ligue1:XX"] == ["XX", "#FFFF00", "#000000", "#FFFFFF"]
    assert "ligue1:BAD" not in b


def test_feed_entry(monkeypatch):
    monkeypatch.setattr(badges, "BADGES", {"ligue1:OL": ["OL", "#FFFFFF", "#1A3E8C", "#1A3E8C"], "laliga:FCB": ["BAR", "#A50044", "#FFFFFF", "#FFFFFF"]})
    assert badges.with_badge("ligue1", "OL", "Lyon") == ["OL", "Lyon", "OL", "#FFFFFF", "#1A3E8C", "#1A3E8C"]
    assert badges.with_badge("ucl", "laliga:FCB", "Barcelona") == ["laliga:FCB", "Barcelona", "BAR", "#A50044", "#FFFFFF", "#FFFFFF"]
    assert badges.with_badge("ligue1", "PFC", "Paris FC") == ["PFC", "Paris FC"]


def test_scope_table_reads_whole():
    # Every entry of the real table passes, and every text colour reads on its background.
    raw = json.loads(badges.TABLE.read_text())["teams"]
    assert len(badges.BADGES) == len(raw)
    assert all(badges.contrast(c1, c2) >= 3 for _, c1, c2, _ in badges.BADGES.values())
