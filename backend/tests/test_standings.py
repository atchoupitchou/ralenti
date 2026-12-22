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


def test_the_tables_are_kept_once_a_day_and_written_beside_the_match_pages(tmp_path):
    import json
    from highlights import crawl
    page, drawn, asked = (HERE / "ligue1.wikitext").read_text(), (HERE / "ligue1.html").read_text(), []

    def get(lang, name):
        asked.append(name)
        if "Ligue 1" not in name:
            raise OSError("this one is down today")
        return page

    db = crawl.connect(str(tmp_path / "t.db"))
    now = 1797980000  # 22 Dec 2026
    assert standings.fetch(db, now, get, lambda s: drawn) == 1 and len(asked) == len(standings.TABLES[2026])
    assert standings.fetch(db, now + 3600, get, lambda s: drawn) == 0 and len(asked) == len(standings.TABLES[2026])
    assert standings.write(db, tmp_path / "matches") == 1
    out = json.loads((tmp_path / "matches" / "standings.json").read_text())
    assert list(out) == ["ligue1"] and out["ligue1"]["read"] == now and out["ligue1"]["rows"][0]["key"] == "PSG"
    # The next day a table that fails keeps yesterday's
    assert standings.fetch(db, now + 86400, lambda lang, name: (_ for _ in ()).throw(OSError("down")), lambda s: drawn) == 0
    assert standings.write(db, tmp_path / "matches") == 1


def _site():
    import importlib
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs" / "site"))
    return importlib.import_module("matches")


def test_the_block_on_a_league_page(monkeypatch):
    site = _site()
    page, drawn = (HERE / "ligue1.wikitext").read_text(), (HERE / "ligue1.html").read_text()
    table = standings.read("ligue1", "Template:2026–27 Ligue 1 table", get=lambda lang, name: page, render=lambda s: drawn)
    now = 1797980000  # 22 Dec 2026
    played = lambda md, days: {"round": {"md": md}, "date": now - days * 86400, "home": {"key": "PSG", "name": "PSG"},
                               "away": {"key": "OM", "name": "Marseille"}}
    monkeypatch.setattr(site, "TABLES", {"ligue1": table})
    monkeypatch.setattr(site, "L", "fr")
    # Off until the user has seen a test page
    assert site.standings_block("ligue1", [played(14, 9)], now) == ""
    monkeypatch.setattr(site, "STANDINGS_PAGES", True)
    block = site.standings_block("ligue1", [played(14, 9)], now)
    assert block.startswith('<details class="rd cl" id="classement" open>') and "après la 14e journée" in block
    assert "En tête : PSG, 35 pts" in block and "mis à jour le 13 déc." in block and "CC BY-SA" in block
    assert 'href="https://en.wikipedia.org/wiki/Template%3A2026%E2%80%9327_Ligue_1_table"' in block
    assert block.count("<tr>") == 18 * 2 + 3 and block.count('class="wide d"') == 18 * 3  # one table for phones, two columns
    assert ">Ligue des champions<" in block and ">Relégation<" in block and "n’y est pas encore" not in block
    # One round behind our calendars: said; two: no block
    assert "La 15e journée n’y est pas encore" in site.standings_block("ligue1", [played(14, 9)] + [played(15, 2)] * 5, now)
    assert site.standings_block("ligue1", [played(15, 9)] * 5 + [played(16, 2)] * 5, now) == ""
    # Two games of a later round brought forward do not make the table late (LaLiga, 2 Dec 2026)
    early = [played(14, 9)] * 9 + [played(23, 20), played(23, 20)]
    assert site.played_round(early, now, 18) == 14 and 'id="classement"' in site.standings_block("ligue1", early, now)
    # On a phone the site's general rule (each table line a grid) must not reach the block
    assert ".cl tr{display:table-row" in site.STANDINGS_CSS and "html[dir=rtl] details.cl:not([open])>summary em{transform:scaleX(-1)}" in site.STANDINGS_CSS
    # A league phase waits for its tabs; every language has its words
    monkeypatch.setattr(site, "TABLES", {"ligue1": table, "ucl": table})
    assert site.standings_block("ucl", [played(6, 9)], now) == ""
    for lang in ["fr", *site.TEXTS]:
        monkeypatch.setattr(site, "L", lang)
        assert 'id="classement"' in site.standings_block("ligue1", [played(14, 9)], now), lang
    monkeypatch.setattr(site, "L", "ar")
    # The browser mirrors « › » itself in a right-to-left page: written « ‹ », it pointed the wrong way (forge, 22 Dec)
    assert "<em aria-hidden=\"true\">›</em>" in site.standings_block("ligue1", [played(14, 9)], now)
