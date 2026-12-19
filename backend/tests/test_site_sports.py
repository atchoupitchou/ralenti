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


def test_traditional_chinese_is_written_and_held_back():
    """zh-hant has its entry in every table the match pages read, and is not built until matches.ZH_HANT_PAGES (or
    --zh-hant) says so: the other languages' pages do not name it (hreflang, the bar's menu, the sitemaps)."""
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
    assert z in matches.TEXTS and z not in matches.LANGS and not matches.ZH_HANT_PAGES
    assert z in matches.site_langs(True) and matches.site_langs(True)[:-1] == matches.LANGS
    for table in (matches.TEXTS, mma_texts.TEXTS, cup_texts.W, cup_texts.NAMES, cup_texts.STAGES, eta_texts.W, nba.W,
                  nba.CUP_STAGE, team_texts.TT):
        assert set(table["en"]) <= set(table[z]), set(table["en"]) - set(table[z])
    for table in (nba.NAMES, nba.DATA, nba.DESC, nation_names.BRITISH, matches.TZ_TEXTS, matches.COUNTRY_NAMES):
        assert z in table
    t = matches.TEXTS[z]
    assert (t["html_lang"], t["og_locale"], t["home"], t["hreflang_also"]) == ("zh-Hant", "zh_TW", "/zh-hant/", ["zh-TW", "zh-HK"])
    assert t["vpn"] == "/en/vpn/"  # the VPN pages are not translated
    assert "zh-Hant" in sitebar.T and "zh-Hant" in suggest.T and "zh-Hant" in sitebar.MATCH_LANGS
    # a cup's round and a league's matchday never share a label (matches.CUP_LABELS)
    assert cup_texts.stage(z, "ROUND_7") != t["matchday"].format(n=7)
