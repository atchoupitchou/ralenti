"""/web and /tv public with Indonesian and nothing else (the user, 26 Dec 2026: « /web et /tv en indonésien
aujourd'hui »): the public app.js and app.css keep their code, the Indonesian edits of 8dbc6158 are carried into
app.js, the texts and index.html are rebuilt, the stamps recomputed. A full rebuild (web/build.py) would also publish
the test-only work that waits for its own yes (end screen, two-line player, « version remplacée »). Run once, on
26 Dec 2026; kept as the record of how those public files were made. Delete it at the next full public build.

    python3 web/public_only_id.py REPO   (docs/install/web and /tv must be the public files of before)
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
EDITS = [
    ('var c = String(l[i]).slice(0, 2).toLowerCase(); if (ALL[c]) return c;',
     'var c = String(l[i]).slice(0, 2).toLowerCase(); if (c === "in") c = "id";  // Indonesian\'s old code, still given by some Android browsers\n'
     '      if (ALL[c]) return c;'),
    ('   *   ja  12/6(日) 17:30     zh-Hant  週日 12/6 17:30\n', '   *   ja  12/6(日) 17:30     zh-Hant  週日 12/6 17:30     id  MIN 6/12 17.30\n'),
    ('var KICK_H = { fr: 1, pt: 1, "pt-BR": 1, vi: 1 };',
     'var KICK_H = { fr: 1, pt: 1, "pt-BR": 1, vi: 1 }, KICK_DOT = { id: 1 };  // Indonesia writes the hour with a point, as the Android app'),
    ('(KICK_H[UI] ? "h" : ":") + mm);', '(KICK_H[UI] ? "h" : KICK_DOT[UI] ? "." : ":") + mm);'),
    ('ko: "KR", zh: "ZH" };', 'ko: "KR", zh: "ZH", id: "ID" };'),
    ('ar: "العربية", zh: "中文" };', 'ar: "العربية", zh: "中文", id: "Bahasa Indonesia" };'),
    ('var LANG_ORDER = ["de", "en",', 'var LANG_ORDER = ["id", "de", "en",'),
]
keep = {}
for app in ("web", "tv"):
    d = root / "docs" / "install" / app
    js = (d / "app.js").read_text(encoding="utf-8")
    for old, new in EDITS:
        assert js.count(old) == 1, (app, old[:50], js.count(old))
        js = js.replace(old, new)
    old_html = (d / "index.html").read_text(encoding="utf-8")
    keep[app] = (js, (d / "app.css").read_text(encoding="utf-8"), re.search(r'RALENTI_VERSION = "([^"]+)"', old_html).group(1))
subprocess.run([sys.executable, str(root / "web" / "build.py")], check=True, stdout=subprocess.DEVNULL)
for app, (js, css, version) in keep.items():
    d = root / "docs" / "install" / app
    (d / "app.js").write_text(js, encoding="utf-8")
    (d / "app.css").write_text(css, encoding="utf-8")
    html = (d / "index.html").read_text(encoding="utf-8")
    for name, text in (("app.js", js), ("app.css", css)):
        stamp = hashlib.sha256(text.encode()).hexdigest()[:10]
        html, n = re.subn(re.escape(name) + r"\?v=[0-9a-f]{10}", f"{name}?v={stamp}", html)
        assert n == 1, (app, name, n)
    html, n = re.subn(r'RALENTI_VERSION = "[^"]+"', f'RALENTI_VERSION = "{version}"', html)
    assert n == 1
    (d / "index.html").write_text(html, encoding="utf-8")
    print(app, version, "ok")
