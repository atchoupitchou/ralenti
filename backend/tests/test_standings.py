"""Standings read in Wikipedia's tables (highlights/standings.py)."""
from pathlib import Path

from highlights import standings

HERE = Path(__file__).parent / "standings"


def test_a_table_is_read_in_wikipedias_own_order():
    page, drawn, asked = (HERE / "ligue1.wikitext").read_text(), (HERE / "ligue1.html").read_text(), []

    def render(source):
        asked.append(source)
        return drawn

    got = standings.read("ligue1", "Template:2026–27 Ligue 1 table", get=lambda lang, name: page, render=render)
    assert asked[0].startswith("{{#invoke:Sports table") and asked[0].endswith("}}") and "noinclude" not in asked[0]
    assert got["updated"] == "2026-12-13" and not got["complete"] and len(got["rows"]) == 18
    assert all(r["key"] for r in got["rows"]) and [r["pos"] for r in got["rows"]] == list(range(1, 19))
    first, second = got["rows"][:2]
    assert first == {"pos": 1, "name": "Paris Saint-Germain", "key": "PSG", "pld": 14, "w": 11, "d": 2, "l": 1,
                     "gf": 31, "ga": 12, "pts": 35, "zone": "ucl"}
    # Marseille's point taken away is Wikipedia's count, not ours: nine wins, 26 points
    assert (second["key"], second["w"], second["d"], second["pts"]) == ("OM", 9, 0, 26)
    assert [r.get("zone") for r in got["rows"]] == ["ucl"] * 3 + ["uclq", "uel", "uecl"] + [None] * 9 + ["relplayoff", "out", "out"]


def test_pages_without_a_table_and_zones():
    assert standings.read("ligue1", "x", get=lambda lang, name: "no table here", render=lambda s: "") is None
    assert standings.block("a {{#invoke:Sports table|main|x={{nowrap|y}}}} b") == "{{#invoke:Sports table|main|x={{nowrap|y}}}}"
    assert [standings.zone(k) for k in ("CLLS", "CL3Q", "ELLS", "ECLPO", "RPO", "REL", "XYZ")] == \
        ["ucl", "uclq", "uel", "uecl", "relplayoff", "out", None]
    assert standings.updated("|update=complete") is None and standings.updated("| update = 9 December 2026\n") == "2026-12-09"
