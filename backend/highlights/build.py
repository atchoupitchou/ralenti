"""Build the static feed the TV app reads: matches, their versions, source stats.

The feed is a single JSON file (~30 KB gzipped) so the app needs one request,
can cache it whole and filter locally: changing league, language or format
never waits on the network. It can be served from this machine or any CDN.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import statistics
import time
from collections import defaultdict
from datetime import datetime, timezone

from .catalog import LANGUAGES, LEAGUES, SOURCES_BY_KEY, SHORT_NAMES
from .classify import classify, team_name

FEED_VERSION = 1
MATCH_WINDOW_DAYS = 10   # matches shown in the app
# The cups play every two or three weeks (national teams every month or more): their last round
# stays until the next one.
CUP_WINDOW_DAYS = {"ucl": 21, "uel": 21, "uecl": 21, "unl": 35}
STATS_WINDOW_DAYS = 35   # history used to rank sources (and the longest match window)
SAME_MATCH_HOURS = 60    # versions of one game are published within this span
# Football leagues: a pair meets twice a season, months apart, and some channels repost a
# game days later (beIN Türkiye's "13. HAFTA MAÇ ÖZETİ"). Not the cups (two legs a week
# apart) nor the NBA (the same two teams can meet two nights in a row).
LEAGUE_SAME_MATCH_HOURS = 6 * 24


def _classified_videos(db: sqlite3.Connection, since: int):
    rows = db.execute(
        "SELECT * FROM videos WHERE published>=? AND (live IS NULL OR live='none') "
        "ORDER BY published", (since,))
    for r in rows:
        src = SOURCES_BY_KEY.get(r["source"])
        if src is None:
            continue
        c = classify(r["title"], src, duration=r["duration"] if r["enriched"] else None,
                     audio_lang=r["audio_lang"],
                     published=datetime.fromtimestamp(r["published"], timezone.utc),
                     description=r["description"])
        if c:
            yield r, c


# Leagues whose play-offs bring the same two clubs back within days (Liga MX's two legs, MLS's
# best of three) keep the short span.
_SERIES_LEAGUES = {"ligamx", "mls"}
_FOOTBALL_LEAGUES = {lg["key"] for lg in LEAGUES
                     if lg["sport"] == "football" and lg["key"] not in CUP_WINDOW_DAYS
                     and lg["key"] not in _SERIES_LEAGUES}


def group_matches(items) -> list[dict]:
    """items: (row, Classified) sorted by published -> list of match dicts."""
    open_matches: dict[tuple, dict] = {}
    matches = []
    for r, c in items:
        key = (c.league, *sorted(c.teams))
        m = open_matches.get(key)
        hours = LEAGUE_SAME_MATCH_HOURS if c.league in _FOOTBALL_LEAGUES else SAME_MATCH_HOURS
        if m is None or r["published"] - m["date"] > hours * 3600:
            day = datetime.fromtimestamp(r["published"], timezone.utc).strftime("%Y%m%d")
            m = {
                "id": f"{c.league}-{key[1]}-{key[2]}-{day}".lower().replace(":", "."),
                "league": c.league,
                "home": team_name(c.league, c.teams[0]),
                "away": team_name(c.league, c.teams[1]),
                "date": r["published"],
                "videos": [],
            }
            open_matches[key] = m
            matches.append(m)
        if any(v["id"] == r["id"] for v in m["videos"]):
            continue
        v = {"id": r["id"], "src": r["source"], "title": r["title"], "lang": c.lang,
             "fmt": c.fmt, "published": r["published"]}
        if r["enriched"]:
            v["checked"] = True  # duration and region come from the API
        if r["duration"]:
            v["dur"] = r["duration"]
        if r["views"]:
            v["views"] = r["views"]
        if r["region"]:
            v["region"] = json.loads(r["region"])
        if r["embeddable"] == 0:  # the uploader disabled the embedded player: hand off to YouTube
            v["embed"] = False
        m["videos"].append(v)
        m.setdefault("_orders", []).append(c.teams)
    for m in matches:  # display the order most versions use (home team first)
        orders = m.pop("_orders")
        home, away = max(set(orders), key=orders.count)
        m["home"], m["away"] = team_name(m["league"], home), team_name(m["league"], away)
        m["teams"] = [home, away]  # catalog keys ("league:KEY" in the cups), for the club filter
    return matches


def source_stats(matches: list[dict]) -> list[dict]:
    """Per league x source: how many games it covers, how long, how fast."""
    total = defaultdict(int)
    acc: dict[tuple, dict] = {}
    for m in matches:
        total[m["league"]] += 1
        first = min(v["published"] for v in m["videos"])
        seen = set()
        for v in m["videos"]:
            k = (m["league"], v["src"], v["lang"])
            a = acc.setdefault(k, {"matches": 0, "durs": [], "delays": [],
                                   "fmts": defaultdict(int)})
            a["fmts"][v["fmt"]] += 1
            if v.get("dur"):
                a["durs"].append(v["dur"])
            if k not in seen:
                seen.add(k)
                a["matches"] += 1
                a["delays"].append((v["published"] - first) / 3600)
    out = []
    for (lg, src, lang), a in acc.items():
        s = SOURCES_BY_KEY[src]
        out.append({
            "league": lg, "src": src, "lang": lang, "country": s.country,
            "matches": a["matches"], "of": total[lg],
            "coverage": round(a["matches"] / total[lg], 3),
            "medianDur": int(statistics.median(a["durs"])) if a["durs"] else None,
            "medianDelayH": round(statistics.median(a["delays"]), 1),
            "formats": dict(a["fmts"]),
        })
    out.sort(key=lambda x: (x["league"], x["lang"], -x["coverage"]))
    return out


def build_feed(db: sqlite3.Connection, now: int | None = None) -> dict:
    now = now or int(time.time())
    stats_since = now - STATS_WINDOW_DAYS * 86400
    all_matches = group_matches(_classified_videos(db, stats_since))
    def shown(m):
        return m["date"] >= now - CUP_WINDOW_DAYS.get(m["league"], MATCH_WINDOW_DAYS) * 86400
    matches = [m for m in all_matches if shown(m)]
    for m in matches:
        for v in m["videos"]:
            v.pop("views", None)
    matches.sort(key=lambda m: m["date"], reverse=True)
    used = {v["src"] for m in all_matches for v in m["videos"]}
    return {
        "version": FEED_VERSION,
        "generated": now,
        "leagues": LEAGUES,
        "languages": LANGUAGES,
        "sources": {k: {"name": s.name, "short": SHORT_NAMES.get(k, s.name), "country": s.country, "official": s.official,
                        "channel": s.channel_id}
                    for k, s in SOURCES_BY_KEY.items() if k in used},
        "stats": source_stats(all_matches),
        "matches": matches,
        "vpns": vpn_offers(),
    }


def vpn_offers() -> dict:
    """The VPN comparison shown in the app. Affiliate links come from VPN_AFF_<KEY> env vars,
    so forks of this repo never ship someone else's links."""
    data = json.loads((Path(__file__).parent / "vpns.json").read_text())
    for o in data["offers"]:
        o["affiliate"] = os.environ.get(f"VPN_AFF_{o['key'].upper()}", "")
    return {"checked": data["checked"], "offers": data["offers"]}


def write_feed(feed: dict, out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    body = json.dumps(feed, ensure_ascii=False, separators=(",", ":")).encode()
    for name, data in (("feed.json", body), ("feed.json.gz", gzip.compress(body, 9, mtime=0))):
        tmp = os.path.join(out_dir, name + ".tmp")
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, os.path.join(out_dir, name))
    return hashlib.sha1(body).hexdigest()
