"""Tell search engines (IndexNow: Bing, Yandex, Seznam, Naver…) which pages are new or changed.

Run by the feed workflow after the match and VPN pages are written: python3 docs/site/indexnow.py --site site
- writes site/<KEY>.txt, the proof that the key is ours (the key is not a secret);
- compares each page with the state of the last run, read from the live site (indexnow.json);
- sends the match pages new or changed since then, and the VPN pages changed, at most once a day
  each (their figures move with every feed);
- writes the new state, site/indexnow.json. A failure never stops the publication: the pages not
  sent stay to send on the next run. Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SITE = "https://ralenti.app"
KEY = "74eb415354fd4184cdc0f248647e021d"
ENDPOINT = "https://api.indexnow.org/indexnow"
DAY = 86400
BATCH = 10000  # IndexNow's limit per call


def pages(site: Path) -> dict[str, Path]:
    """url -> file, for the match pages and the VPN pages (every language of each)."""
    out = {}
    for f in sorted(site.glob("match/**/index.html")) + sorted(site.glob("*/match/**/index.html")) + sorted(site.glob("vpn/**/index.html")) + sorted(site.glob("*/vpn/**/index.html")):
        rel = f.parent.relative_to(site).as_posix()
        out[f"{SITE}/{rel}/"] = f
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


def main(site: Path, dry: bool = False) -> int:
    (site / f"{KEY}.txt").write_text(KEY, encoding="utf-8")
    now = int(time.time())
    old = previous()
    state, todo = {}, []
    for url, f in pages(site).items():
        h = hashlib.sha1(f.read_bytes()).hexdigest()[:16]
        was = old.get(url) or {}
        state[url] = {"h": was.get("h"), "sent": was.get("sent", 0)}
        if h == was.get("h"):
            continue
        if "/vpn/" in url and now - was.get("sent", 0) < DAY:
            continue  # the VPN pages: once a day at most
        todo.append((url, h))
    # Pages gone since the last run (rounds dropped, scope's 2026-12-11-duree-pages-match.md): told once,
    # the engines then find a 404; kept in the state until they have been told.
    gone = [u for u in old if u not in state and "/match/" in u]
    if gone and (dry or send(gone[:BATCH])):
        gone = gone[BATCH:]
    state.update({u: {"gone": 1} for u in gone})
    sent = 0
    for i in range(0, len(todo), BATCH):
        part = todo[i:i + BATCH]
        if dry or send([u for u, _ in part]):
            for u, h in part:
                state[u] = {"h": h, "sent": now}
            sent += len(part)
    (site / "indexnow.json").write_text(json.dumps(state, separators=(",", ":")), encoding="utf-8")
    print(f"indexnow: {sent} of {len(todo)} pages sent ({len(state)} known); "
          f"{sum(1 for u in old if u not in state or state[u].get('gone'))} pages gone, {len(gone)} not told yet")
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
