#!/usr/bin/env python3
"""Empties Cloudflare's cache for pages of ralenti.app, after a publication (the cache keeps a page 10 minutes).

    cloudflare/purge.py --homes                  # the site's home in every language, with llms.txt
    cloudflare/purge.py /web/ /tv/ /nouveautes/  # these addresses (a folder also purges its index.html)
    cloudflare/purge.py --all                    # everything

Run it once the feed workflow's Pages deployment has finished, not when the run starts: purged earlier, the
cache fills again with the old pages. Token: ~/.config/ralenti/cloudflare-infra.token (Cache Purge), read here
and never shown. 30 addresses per call (Cloudflare's limit).
"""
import json
import sys
import urllib.request
from pathlib import Path

ZONE = "d6553ef878674302f12d23307b31b83c"
SITE = "https://ralenti.app"
TOKEN = Path.home() / ".config/ralenti/cloudflare-infra.token"


def homes() -> list[str]:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs/site"))
    import build  # the site's own list of languages and of their folders
    return ["/" + build.path(lang) for lang in build.LANGS] + ["/llms.txt"]


def call(body: dict) -> None:
    req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/zones/{ZONE}/purge_cache",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + TOKEN.read_text().strip(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if not out.get("success"):
        sys.exit("purge refused: " + json.dumps(out.get("errors")))


def main(args: list[str]) -> None:
    if not args:
        sys.exit(__doc__)
    if args == ["--all"]:
        call({"purge_everything": True})
        print("purged: everything")
        return
    paths = []
    for a in args:
        paths += homes() if a == "--homes" else [a if a.startswith("/") else "/" + a]
    urls = []
    for p in paths:
        urls.append(SITE + p)
        if p.endswith("/"):
            urls.append(SITE + p + "index.html")
    urls = list(dict.fromkeys(urls))
    for i in range(0, len(urls), 30):
        call({"files": urls[i:i + 30]})
    print(f"purged: {len(urls)} addresses")


if __name__ == "__main__":
    main(sys.argv[1:])
