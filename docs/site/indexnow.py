"""Tell search engines (IndexNow: Bing, Yandex, Seznam, Naver…) which pages are new or changed.

Run by the feed workflow after the match and VPN pages are written: python3 docs/site/indexnow.py --site site
- writes site/<KEY>.txt, the proof that the key is ours (the key is not a secret);
- compares each page with the state of the last run, read from the live site (indexnow.json);
- sends the match pages that are new, or whose videos or score changed since then: what the page is about, not its
  HTML, since a change of layout made every page look new and sent all 31,000 of them again (960,200 addresses in
  eight days against a quota near 10,000 a day, and Bing explored none; scope's 2026-12-20-bing.md);
- sends the home pages and the VPN pages changed, at most once a day each (their figures move with every feed);
- never more than CAP addresses a day, the most recent games first; the rest waits for the next day;
- writes the new state, site/indexnow.json. A failure never stops the publication: the pages not
  sent stay to send on the next run. Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SITE = "https://ralenti.app"
KEY = "74eb415354fd4184cdc0f248647e021d"
ENDPOINT = "https://api.indexnow.org/indexnow"
DAY = 86400
CAP = 2000  # addresses a day, pages gone included (scope, 20 Dec 2026)
COUNT = "_day"  # the state's own line: {"day": "2026-12-20", "n": addresses sent that day}

_VIDEO = re.compile(rb"(?:watch\?v=|/embed/|ytimg\.com/vi/)([A-Za-z0-9_-]{11})")
_GAME = re.compile(rb'href="[^"]*?/match/([a-z0-9-]+/20\d\d-\d\d-\d\d-[^"/]+)/"')
_TITLE = re.compile(rb"<title>([^<]*)")
_SCORE = re.compile(rb"\((\d+)\s*[-\xe2\x80\x93:]+\s*(\d+)[^)]*\)")
_DATED = re.compile(r"/(20\d\d-\d\d-\d\d)-[^/]+/$")


def dated(url: str) -> str:
    """A game page's day, read in its address; '' for the other pages."""
    m = _DATED.search(url)
    return m.group(1) if m else ""


def content(url: str, html: bytes) -> str:
    """What a match page is about, whatever its layout. A game's page: its videos and its score. A league's page or
    the hub: the games it lists and their videos."""
    parts = sorted(set(_VIDEO.findall(html)))
    if dated(url):
        t = _TITLE.search(html)
        score = _SCORE.search(t.group(1)) if t else None
        parts.append(b"-".join(score.groups()) if score else b"")
    else:
        parts += sorted(set(_GAME.findall(html)))
    return hashlib.sha1(b"|".join(parts)).hexdigest()[:16]


def pages(site: Path) -> dict[str, Path]:
    """url -> file, for the match pages and the VPN pages (every language of each)."""
    out = {}
    for f in sorted(site.glob("match/**/index.html")) + sorted(site.glob("*/match/**/index.html")) + sorted(site.glob("vpn/**/index.html")) + sorted(site.glob("*/vpn/**/index.html")):
        rel = f.parent.relative_to(site).as_posix()
        out[f"{SITE}/{rel}/"] = f
    # The home pages, one per language (a language's folder is one that has VPN pages)
    if (site / "index.html").exists():
        out[f"{SITE}/"] = site / "index.html"
    for f in sorted(site.glob("*/index.html")):
        if (f.parent / "vpn").is_dir():
            out[f"{SITE}/{f.parent.name}/"] = f
    return out


def previous() -> dict:
    try:
        # Cloudflare turns away Python's own User-Agent (error 1010)
        req = urllib.request.Request(f"{SITE}/indexnow.json", headers={"User-Agent": "ralenti-site"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.load(r)
    except Exception:
        return {}


def send(urls: list[str]) -> bool:
    body = json.dumps({"host": "ralenti.app", "key": KEY, "keyLocation": f"{SITE}/{KEY}.txt",
                       "urlList": urls}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "ralenti-site"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status in (200, 202)
    except urllib.error.HTTPError as exc:
        print(f"indexnow: {exc} {exc.read()[:300].decode(errors='replace')}", file=sys.stderr)
        return False
    except Exception as exc:
        print(f"indexnow: {exc}", file=sys.stderr)
        return False


def main(site: Path, dry: bool = False, now: int | None = None) -> int:
    (site / f"{KEY}.txt").write_text(KEY, encoding="utf-8")
    now = int(time.time()) if now is None else now
    today = time.strftime("%Y-%m-%d", time.gmtime(now))
    old = previous()
    count = old.pop(COUNT, None) or {}
    left = max(0, CAP - (count.get("n", 0) if count.get("day") == today else 0))
    state, todo = {}, []
    for url, f in pages(site).items():
        was = old.get(url) or {}
        state[url] = dict(was)
        html = f.read_bytes()
        if "/match/" in url:
            c = content(url, html)
            if "c" not in was and "h" in was:
                # Known from before 20 Dec 2026, when the whole HTML was compared: already sent, more than once
                state[url] = {"c": c, "sent": was.get("sent", 0)}
                continue
            if c == was.get("c"):
                continue
            todo.append((url, {"c": c}))
        else:
            h = hashlib.sha1(html).hexdigest()[:16]
            if h == was.get("h") or now - was.get("sent", 0) < DAY:
                continue  # the home and VPN pages: once a day at most
            todo.append((url, {"h": h}))
    # The most recent games first; the hub, the leagues and the home pages count as today's, the shortest address first
    todo.sort(key=lambda x: (dated(x[0]) or today, -len(x[0])), reverse=True)
    sent = 0
    part = todo[:left]
    if part and (dry or send([u for u, _ in part])):
        for u, mark in part:
            state[u] = {**mark, "sent": now}
        sent = len(part)
        left -= sent
    # Pages gone since the last run (rounds dropped, scope's 2026-12-11-duree-pages-match.md): told once,
    # the engines then find a 404; kept in the state until they have been told. Inside the day's cap.
    gone = [u for u in old if u not in state and "/match/" in u]
    told = gone[:left]
    if told and (dry or send(told)):
        gone = gone[len(told):]
        left -= len(told)
    state.update({u: {"gone": 1} for u in gone})
    state[COUNT] = {"day": today, "n": CAP - left}
    (site / "indexnow.json").write_text(json.dumps(state, separators=(",", ":")), encoding="utf-8")
    print(f"indexnow: {sent} of {len(todo)} pages sent ({len(state) - 1} known, {state[COUNT]['n']} of {CAP} today); "
          f"{len(gone)} pages gone not told yet")
    return sent


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--site", type=Path, required=True)
    ap.add_argument("--dry-run", action="store_true", help="write the state without sending")
    a = ap.parse_args()
    try:
        main(a.site, a.dry_run)
    except Exception as exc:  # never stop the publication
        print(f"indexnow: {exc}", file=sys.stderr)
