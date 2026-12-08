from highlights.schedules import _key, _ts


def test_timestamps():
    assert _ts("2026-11-26T20:00:00+0000") == _ts("2026-11-26T20:00:00Z") == _ts("2026-11-26T20:00:00")


def test_team_keys():
    assert _key("uel", ["Olympique Lyonnais", "Lyon"]) == "ligue1:OL"
    assert _key("unl", ["France", "France"]) == "nations:FRA"
    assert _key("euroleague", ["Kosner Baskonia Vitoria-Gasteiz", "Baskonia"]) == "BKN"
    assert _key("mls", ["New York City Football Club", "NYCFC"]) == "NYC"
