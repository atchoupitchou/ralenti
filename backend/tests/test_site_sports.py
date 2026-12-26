"""The site names every sport of the catalog, in each of its languages.

The VPN pages (docs/site/vpn.py) are built from the feed in the feed workflow: when MMA entered the feed without
a « sport_mma » text, their build stopped and the pages outside French answered 404 (20 Dec 2026)."""
import sys
from pathlib import Path

from highlights import catalog

SITE = Path(__file__).resolve().parents[2] / "docs" / "site"


def test_every_sport_has_its_name_on_the_site():
    sys.path.insert(0, str(SITE))
    try:
        import build
    finally:
        sys.path.remove(str(SITE))
    sports = {lg.get("sport", "football") for lg in catalog.LEAGUES}
    missing = [(lang, s) for lang, texts in build.T.items() for s in sorted(sports) if "sport_" + s not in texts]
    assert not missing, missing


def test_the_hub_has_a_title_for_each_football_group():
    """Explorer's hub (docs/site/matches.py index_page) pairs the site's football groups, « natcups » aside, with
    GROUP_T's titles: a group added on one side only stopped the feed run (KeyError 'asia', 20 Dec 2026)."""
    sys.path.insert(0, str(SITE))
    try:
        import build
    finally:
        sys.path.remove(str(SITE))
    groups = [g for g, _ in build.FOOTBALL_GROUPS if g != "natcups"]
    assert {lang: len(t) for lang, t in build.GROUP_T.items() if len(t) != len(groups)} == {}


def test_no_page_style_takes_the_form_s_class():
    """suggest.py's form is a <dialog class="sg">, closed until asked: a rule « .sg { display: … } » elsewhere shows
    it open at the foot of every page (the NBA's badge did, 17–20 Dec 2026)."""
    import re
    for f in SITE.glob("*.py"):
        if f.name != "suggest.py":
            assert not re.search(r"(?m)^\s*\.sg\b[^-]", f.read_text()), f.name


def test_traditional_chinese_is_online_and_can_be_held_back():
    """zh-hant has its entry in every table the match pages read and is built since 21 Dec 2026; with
    matches.ZH_HANT_PAGES False the other languages' pages no longer name it (hreflang, the bar's menu, the sitemaps)."""
    sys.path.insert(0, str(SITE))
    try:
        import cup_texts
        import eta_texts
        import matches
        import mma_texts
        import nation_names
        import nba
        import sitebar
        import suggest
        import team_texts
    finally:
        sys.path.remove(str(SITE))
    z = "zh-hant"
    assert z in matches.TEXTS and z in matches.LANGS and matches.ZH_HANT_PAGES
    assert z not in matches.site_langs(False) and matches.site_langs(False, True) == tuple(l for l in matches.LANGS if l != z)
    for table in (matches.TEXTS, mma_texts.TEXTS, cup_texts.W, cup_texts.NAMES, cup_texts.STAGES, eta_texts.W, nba.W,
                  nba.CUP_STAGE, team_texts.TT):
        assert set(table["en"]) <= set(table[z]), set(table["en"]) - set(table[z])
    for table in (nba.NAMES, nba.DATA, nba.DESC, nation_names.BRITISH, matches.TZ_TEXTS, matches.COUNTRY_NAMES):
        assert z in table
    t = matches.TEXTS[z]
    assert (t["html_lang"], t["og_locale"], t["home"], t["hreflang_also"]) == ("zh-Hant", "zh_TW", "/zh-hant/", ["zh-TW", "zh-HK"])
    assert t["vpn"] == "/zh-hant/vpn/"  # the VPN pages exist in Chinese since 21 Dec 2026
    assert "zh-Hant" in sitebar.T and "zh-Hant" in suggest.T and "zh-Hant" in sitebar.MATCH_LANGS
    # a cup's round and a league's matchday never share a label (matches.CUP_LABELS)
    assert cup_texts.stage(z, "ROUND_7") != t["matchday"].format(n=7)


def test_indonesian_is_written_and_online():
    """id has its entry in every table of the match pages' own (the site's shared ones are web's: sitebar, suggest,
    build), with the keys, the tuple sizes and the placeholders of the other languages, and is built since 26 Dec 2026
    (the user: « site web, /match, /web et /tv en indonésien aujourd'hui »); with matches.ID_PAGES False the other
    languages' pages no longer name it (hreflang, the bar's menu, the sitemaps)."""
    import re
    import string
    sys.path.insert(0, str(SITE))
    try:
        import cup_texts
        import eta_texts
        import matches
        import mma_texts
        import nation_names
        import nba
        import standings_texts
        import team_texts
        import title_texts
    finally:
        sys.path.remove(str(SITE))
    i = "id"
    assert i in matches.TEXTS and i in matches.HELD and i in matches.LANGS and matches.ID_PAGES
    assert matches.site_langs(True, True) == matches.site_langs(True) + (i,)
    assert matches.site_langs(False, True) == matches.site_langs(False) + (i,)
    t = matches.TEXTS[i]
    assert (t["html_lang"], t["og_locale"], t["home"]) == ("id", "id_ID", "/id/") and "hreflang_also" not in t
    assert matches.bar_code(i) == "id"

    def fields(text):
        return {f for _, f, _, _ in string.Formatter().parse(text) if f}

    def same_shape(a, b, where):
        """b (Indonesian) has a's keys and shapes; a text asks for nothing the page does not give some language."""
        assert type(a) is type(b) or {type(a), type(b)} <= {list, tuple}, where
        if isinstance(a, dict):
            assert set(a) <= set(b), (where, set(a) - set(b))
            for k in a:
                same_shape(a[k], b[k], f"{where}.{k}")
        elif isinstance(a, (list, tuple)):
            assert len(a) == len(b), where
            for n, (x, y) in enumerate(zip(a, b)):
                same_shape(x, y, f"{where}[{n}]")

    tables = {"match": matches.TEXTS, "mma": mma_texts.TEXTS, "cup": cup_texts.W, "cup names": cup_texts.NAMES,
              "cup stages": cup_texts.STAGES, "eta": eta_texts.W, "nba": nba.W, "nba cup": nba.CUP_STAGE,
              "team": team_texts.TT, "title": title_texts.TEXTS}
    for name, table in tables.items():
        # each language fixes its own cities and countries
        ref = {k: v for k, v in table["en"].items() if k not in ("cities", "country_fix", "country_groups")}
        same_shape(ref, table[i], name)
        for k, v in table[i].items():  # no placeholder of its own invention
            for text in ([v] if isinstance(v, str) else [x for x in v if isinstance(x, str)] if isinstance(v, (list, tuple)) else []):
                known = set()
                for lang, other in table.items():
                    if lang != i and k in other:
                        o = other[k]
                        known |= set().union(*(fields(x) for x in ([o] if isinstance(o, str) else o) if isinstance(x, str)))
                assert fields(text) <= known, (name, k, fields(text) - known)
    same_shape(standings_texts.STANDINGS["en"], standings_texts.STANDINGS[i], "standings")
    for table in (nba.NAMES, nba.DATA, nba.DESC, nation_names.BRITISH, matches.TZ_TEXTS, matches.COUNTRY_NAMES,
                  title_texts.FRAC):
        assert i in table
    assert set(matches.COUNTRY_NAMES[i]) == set(matches.COUNTRY_NAMES["en"])
    assert len(t["days"]) == len(t["days_short"]) == 7 and len(t["months"]) == len(t["months_short"]) == 12
    # Indonesia's words, not Malaysia's: « cuplikan », never « sorotan »
    said = repr([table[i] for table in tables.values()] + [standings_texts.STANDINGS[i], nba.DESC[i]]).lower()
    assert "cuplikan" in said and not re.search(r"sorotan|highlights?\b", said)
    # a cup's round and a league's matchday never share a label (matches.CUP_LABELS)
    assert cup_texts.stage(i, "ROUND_7") != t["matchday"].format(n=7)
    assert team_texts.TT[i]["dir"] not in {v["dir"] for k, v in team_texts.TT.items() if k not in (i, "en", "zh-hant")}
    # dates, a round and a title, as the pages write them
    from datetime import datetime, timezone
    matches.set_lang(i)
    try:
        d = datetime(2026, 12, 24, 19, 45, tzinfo=timezone.utc)
        assert matches.long_date(d) == "Kamis, 24 Desember 2026" and matches.day_mon(d) == "24 Des"
        assert matches.minutes(312) == "5 menit" and matches.league_names("epl")[0] == "Liga Inggris"
        assert matches.hm(d) == "19.45" and matches.kickoff("2026-12-24T19:45:00Z") == "Kamis, 24 Desember 2026 pukul 19.45 UTC"
        assert '"hs": "."' in matches.time_script()  # the reader's own time takes the dot too
        matches.set_lang("en")
        assert matches.hm(d) == "19:45" and '"hs"' not in matches.time_script()  # the other languages' pages do not change
        matches.set_lang(i)
        assert title_texts.head(i, "Liga Inggris", "Liga Inggris") == "Cuplikan Liga Inggris terbaru"
        assert title_texts.fractions(i, "LAST_32") == ["32 besar", "1/16"]
    finally:
        matches.set_lang("fr")
