"""Carries a few edits into the PUBLIC /web and /tv (docs/install/web, docs/install/tv) without rebuilding them:
a full `python3 web/build.py` would also publish the test-only work that waits for its own yes (end screen,
two-line player, « version remplacée »; see public_only_id.py). Each edit must match once; the stamp of app.js in
index.html is recomputed. Delete this file and public_only_id.py at the next full public build.

    python3 web/public_carry.py idsl      the Indonesian Super League's place, short code and home country
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDITS = {
    # web-idsl bb6460e4 and f18f3fab (android's choices, 27 Dec 2026)
    "idsl": [
        ('VN: ["vleague"], ', 'VN: ["vleague"], ID: ["idsl"], '),
        ('vleague: "VL", ', 'vleague: "VL", idsl: "BRI", '),
        ('vleague: ["asia", "VN"], ', 'vleague: ["asia", "VN"], idsl: ["asia", "ID"], '),
    ],
}


def carry(name: str) -> None:
    for app in ("web", "tv"):
        d = ROOT / "docs" / "install" / app
        js = (d / "app.js").read_text(encoding="utf-8")
        for old, new in EDITS[name]:
            if js.count(old) != 1:
                sys.exit(f"{app}/app.js: « {old} » found {js.count(old)} times, nothing written")
            js = js.replace(old, new)
        html = (d / "index.html").read_text(encoding="utf-8")
        html, n = re.subn(r"app\.js\?v=[0-9a-f]{10}", "app.js?v=" + hashlib.sha256(js.encode()).hexdigest()[:10], html)
        if n != 1:
            sys.exit(f"{app}/index.html: app.js's stamp found {n} times, nothing written")
        (d / "app.js").write_text(js, encoding="utf-8")
        (d / "index.html").write_text(html, encoding="utf-8")
        print(app, "ok")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in EDITS:
        sys.exit(__doc__)
    carry(sys.argv[1])
