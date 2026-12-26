"""The Worker's routes and the folders r2_sync.py sends: GitHub Pages no longer carries the match and team pages, so a
folder the feed workflow takes out of the site without a route would answer 404 (zh-hant and id had none until 27 Dec 2026)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_every_folder_sent_to_r2_has_its_two_routes():
    sys.path.insert(0, str(ROOT / ".github"))
    try:
        import r2_sync
    finally:
        sys.path.remove(str(ROOT / ".github"))
    routes = set(re.findall(r'pattern = "ralenti\.app/([^"]+)"', (ROOT / "cloudflare/pages/wrangler.toml").read_text()))
    folders = [p.rstrip("/") for p in r2_sync.prefixes()]
    assert routes == {f"{f}/*" for f in folders} | set(folders)


def test_the_workflow_takes_the_pages_out_only_through_r2_sync():
    flow = (ROOT / ".github/workflows/feed.yml").read_text()
    assert flow.count("r2_sync.py --site site --strip") == 1 and "rm -rf site/match" not in flow
