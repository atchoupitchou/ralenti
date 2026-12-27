"""Carries a few edits into the PUBLIC /web and /tv (docs/install/web, docs/install/tv) without rebuilding them:
a full `python3 web/build.py` would also publish the test-only work that waits for its own yes (end screen,
two-line player, « version remplacée »; see public_only_id.py). Each edit must match once; the stamp of app.js in
index.html is recomputed. Delete this file and public_only_id.py at the next full public build.

    python3 web/public_carry.py idsl      the Indonesian Super League's place, short code and home country
    python3 web/public_carry.py gb        the Championship's and the Scottish Premiership's
    python3 web/public_carry.py nom       a long league name on two lines in /tv's Settings
    python3 web/public_carry.py jour      the lists by day go by the kick-off
    python3 web/public_carry.py page      the match page's date goes by the kick-off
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
    # web-gb 327c6071 and 5aede0b6 (android's choices, 27 Dec 2026): the Championship and the Scottish Premiership
    "gb": [
        ('GB: ["epl", "facup"]', 'GB: ["epl", "facup", "championship", "scotprem"]'),
        ('gsl: "GSL", ', 'gsl: "GSL", championship: "CHA", scotprem: "SCO", '),
        ('epl: ["europe", "GB-ENG"], ', 'epl: ["europe", "GB-ENG"], championship: ["europe", "GB-ENG"], scotprem: ["europe", "GB-SCT"], '),
    ],
    # web-gb-nom 192e4c5d (UX, 27 Dec 2026): a long league name on two lines in /tv's Settings tiles
    "nom": [
        ('el("span", { class: "fl", "aria-hidden": "true" }, placeOf(l.key).flag), el("span", { class: "nm" }, l.name)',
         'el("span", { class: "fl", "aria-hidden": "true" }, placeOf(l.key).flag), el("span", { class: "nm" + (l.name.length > 18 ? " long" : "") }, l.name)'),
        ("app.css", 'html.tv .tvs-leagues .ltile.focusable:focus { transform: scale(1.05); }\n',
         'html.tv .tvs-leagues .ltile.focusable:focus { transform: scale(1.05); }\n'
         '/* A long name (« Scottish Premiership », « Nations Championship ») in a /tv tile: on two lines at the same size, as in\n'
         "   /web's Settings, never cut (UX, 27 Dec 2026). */\n"
         '.tvs-leagues .ltile .nm.long { white-space: normal; line-height: 1; }\n'),
    ],
    # web-lecteur-depart 591867a0 (UX, 27 Dec 2026): the lists by day go by the kick-off, not by the first video's date
    "jour": [
        ("  function dayKey(epoch) {",
         "  /** When a game was played: its kick-off, else the day its first video came out. The lists by day go by it: a channel\n"
         "   *  that posts at 1 a.m. put Saturday's games under « Today » on Sunday (UX, 27 Dec 2026). */\n"
         "  function playedAt(m) { return m.kickoff || m.date; }\n"
         "  function dayKey(epoch) {"),
        ("    feed.matches.slice().sort(function (a, b) { return b.date - a.date; }).forEach(function (m) {\n"
         "      if (homeFilter.league ? m.league !== homeFilter.league : prefs.leagues.indexOf(m.league) < 0) return;",
         "    feed.matches.slice().sort(function (a, b) { return playedAt(b) - playedAt(a); }).forEach(function (m) {\n"
         "      if (homeFilter.league ? m.league !== homeFilter.league : prefs.leagues.indexOf(m.league) < 0) return;"),
        ("var k = homeFilter.league ? roundLabel(m) : dayKey(m.date);", "var k = homeFilter.league ? roundLabel(m) : dayKey(playedAt(m));"),
        ("homeFilter.league ? k : dayLabel(byDay[k][0][0].date)", "homeFilter.league ? k : dayLabel(playedAt(byDay[k][0][0]))"),
        ("    var k = roundLabel(items[0][0]) || dayKey(items[0][0].date);\n"
         "    return items.filter(function (p) { return (roundLabel(p[0]) || dayKey(p[0].date)) === k; });",
         "    var k = roundLabel(items[0][0]) || dayKey(playedAt(items[0][0]));\n"
         "    return items.filter(function (p) { return (roundLabel(p[0]) || dayKey(playedAt(p[0]))) === k; });"),
        ("var k = roundLabel(p[0]) || dayLabel(p[0].date);", "var k = roundLabel(p[0]) || dayLabel(playedAt(p[0]));"),
    ],
    # web-jour-page 55576df4 (forge, 27 Dec 2026): the match page's date and « week of » go by the kick-off too
    "page": [
        ("    var d = new Date(m.date * 1000);", "    var d = new Date(playedAt(m) * 1000);"),
        ("var d = new Date((m.event && m.kickoff || m.date) * 1000), day;  // MMA: the night's day",
         "var d = new Date(playedAt(m) * 1000), day;  // the day it was played, not the day its first video came out"),
    ],
}


def carry(name: str) -> None:
    """An edit is (old, new) for app.js, or (file, old, new)."""
    for app in ("web", "tv"):
        d = ROOT / "docs" / "install" / app
        texts = {}
        for edit in EDITS[name]:
            f, old, new = edit if len(edit) == 3 else ("app.js",) + edit
            text = texts.get(f) or (d / f).read_text(encoding="utf-8")
            if text.count(old) != 1:
                sys.exit(f"{app}/{f}: « {old[:60]} » found {text.count(old)} times, nothing written")
            texts[f] = text.replace(old, new)
        html = (d / "index.html").read_text(encoding="utf-8")
        for f, text in texts.items():
            html, n = re.subn(re.escape(f) + r"\?v=[0-9a-f]{10}", f + "?v=" + hashlib.sha256(text.encode()).hexdigest()[:10], html)
            if n != 1:
                sys.exit(f"{app}/index.html: the stamp of {f} found {n} times, nothing written")
        for f, text in texts.items():
            (d / f).write_text(text, encoding="utf-8")
        (d / "index.html").write_text(html, encoding="utf-8")
        print(app, "ok", sorted(texts))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in EDITS:
        sys.exit(__doc__)
    carry(sys.argv[1])
