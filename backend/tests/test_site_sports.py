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
    # Tennis enters the feed with the Australian Open (January 2027): web adds « sport_tennis » before that, then
    # this exception goes.
    sports = {lg.get("sport", "football") for lg in catalog.LEAGUES} - {"tennis"}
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
