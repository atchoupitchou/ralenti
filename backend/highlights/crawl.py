"""Fetch new uploads from every source and store them in SQLite.

Discovery uses each channel's public RSS feed (free, no quota). The "UULF"
playlist feed lists long-form uploads only, so Shorts don't push highlights out
of the 15-entry window. With a YouTube Data API key (YT_API_KEY), the same
playlist is also read through the API, 50 uploads a page (one quota unit each):
busy channels post more than 15 videos between two runs on cup nights. New
videos are then enriched with duration, audio language and region restrictions:
one quota unit per 50 videos.
"""

from __future__ import annotations

import json
import logging
import re
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from .catalog import LIVE_SOURCES, SOURCES, Source

log = logging.getLogger(__name__)

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "m": "http://search.yahoo.com/mrss/"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS videos (
    id TEXT PRIMARY KEY,
    source TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    published INTEGER NOT NULL,
    views INTEGER,
    duration INTEGER,
    audio_lang TEXT,
    region TEXT,          -- JSON {"allowed": [...]} or {"blocked": [...]}
    live TEXT,
    embeddable INTEGER,   -- status.embeddable: 1/0, NULL = not asked yet
    region_checked INTEGER,  -- when duration, region and embeddable were last asked
    enriched INTEGER NOT NULL DEFAULT 0,
    first_seen INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS videos_published ON videos(published);
CREATE TABLE IF NOT EXISTS backfilled (source TEXT PRIMARY KEY, at INTEGER NOT NULL);
"""


def connect(path: str) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    cols = {r[1] for r in db.execute("PRAGMA table_info(videos)")}
    if "embeddable" not in cols:  # added Dec 2026: can the official embedded player show it?
        db.execute("ALTER TABLE videos ADD COLUMN embeddable INTEGER")
    if "region_checked" not in cols:  # added Dec 2026, for the match pages ("countries checked on…")
        db.execute("ALTER TABLE videos ADD COLUMN region_checked INTEGER")
        # Videos are enriched within minutes of being found: first_seen is close enough.
        db.execute("UPDATE videos SET region_checked=first_seen WHERE enriched=1")
    if "region_since" not in cols:  # the date the match pages show: see enrich
        db.execute("ALTER TABLE videos ADD COLUMN region_since INTEGER")
        db.execute("UPDATE videos SET region_since=region_checked")
        db.commit()
    return db


def _get(url: str, timeout: float = 15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# The Data API's quota spent by this process, by method: every call here costs one unit, and Google counts a call
# that it refuses too. Read by stats.record after a run.
API_UNITS: dict[str, int] = {}


def _api(method: str, query: str) -> bytes:
    """One call to the YouTube Data API ([method]: « playlistItems », « videos »), counted."""
    API_UNITS[method] = API_UNITS.get(method, 0) + 1
    return _get(f"https://www.googleapis.com/youtube/v3/{method}?{query}")


def _parse_feed(xml: bytes) -> list[dict]:
    root = ET.fromstring(xml)
    out = []
    for e in root.findall("a:entry", NS):
        vid = e.findtext("yt:videoId", namespaces=NS)
        published = e.findtext("a:published", namespaces=NS)
        if not vid or not published:
            continue
        group = e.find("m:group", NS)
        desc = group.findtext("m:description", default="", namespaces=NS) if group is not None else ""
        stats = group.find("m:community/m:statistics", NS) if group is not None else None
        out.append({
            "id": vid,
            "title": e.findtext("a:title", default="", namespaces=NS),
            "description": desc[:500],
            "published": int(datetime.fromisoformat(published).timestamp()),
            "views": int(stats.get("views")) if stats is not None and stats.get("views") else None,
        })
    return out


def fetch_source(src: Source) -> list[dict]:
    uulf = "UULF" + src.channel_id[2:]
    urls = [f"https://www.youtube.com/feeds/videos.xml?playlist_id={uulf}",
            f"https://www.youtube.com/feeds/videos.xml?channel_id={src.channel_id}"]
    for url in urls:
        try:
            entries = _parse_feed(_get(url))
        except (urllib.error.URLError, ET.ParseError, TimeoutError) as exc:
            log.debug("%s: %s failed: %s", src.key, url, exc)
            continue
        if entries:
            return entries
    log.info("%s: no entries", src.key)
    return []


def fetch_source_api(src: Source, api_key: str, pages: int = 1, until: int | None = None) -> list[dict]:
    """The channel's long-form uploads through the Data API: 50 a page, newest first. With
    [until], pages go on (up to [pages]) until a video older than that timestamp shows up."""
    out, token = [], None
    for _ in range(pages):
        q = {"part": "snippet", "playlistId": "UULF" + src.channel_id[2:], "maxResults": 50, "key": api_key}
        if token:
            q["pageToken"] = token
        try:
            data = json.loads(_api("playlistItems", urllib.parse.urlencode(q)))
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            log.debug("%s: API playlist failed: %s", src.key, exc)
            break
        for it in data.get("items", []):
            sn = it.get("snippet", {})
            vid = sn.get("resourceId", {}).get("videoId")
            if not vid or not sn.get("publishedAt"):
                continue
            out.append({"id": vid, "title": sn.get("title", ""), "description": sn.get("description", "")[:500],
                        "published": int(datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00")).timestamp()),
                        "views": None})
        token = data.get("nextPageToken")
        if not token or until is None or (out and out[-1]["published"] < until):
            break
    return out


def store(db: sqlite3.Connection, src: Source, entries: list[dict]) -> int:
    now = int(time.time())
    known = {r[0] for r in db.execute(
        f"SELECT id FROM videos WHERE id IN ({','.join('?' * len(entries))})",
        [e["id"] for e in entries])} if entries else set()
    for e in entries:
        db.execute(
            "INSERT INTO videos (id, source, title, description, published, views, first_seen) "
            "VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET "
            "title=excluded.title, views=COALESCE(excluded.views, videos.views)",
            (e["id"], src.key, e["title"], e["description"], e["published"], e["views"], now))
    db.commit()
    return len({e["id"] for e in entries} - known)


_ISO_DUR = re.compile(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?")


def parse_iso_duration(s: str) -> int:
    m = _ISO_DUR.fullmatch(s or "")
    if not m:
        return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


RECHECK_DAYS = 7      # the match pages show each video's countries: ask again after a week
RECHECK_WITHIN = 120  # ... for videos up to this old, until a build has listed the rounds kept
BACKLOG = 5000        # older or stale videos per run: 100 API units, on top of the new ones
VIEWS_FRESH_H = 72    # the view counts of videos up to this old are asked again every hour (the apps rank by them)
# A channel's history, once: the feed shows four rounds, and a tournament from its first game.
# 1 API unit per 50 videos; the busiest channels post ~10 a day.
BACKFILL_DAYS = 75
BACKFILL_PAGES = 20


def _countries(rr) -> tuple:
    return tuple((k, tuple(sorted(rr.get(k) or []))) for k in ("allowed", "blocked") if rr and k in rr)


def _region(db: sqlite3.Connection, vid: str, rr) -> str | None:
    """What is stored for a video's countries: the text already there when YouTube names the same countries in
    another order (the page lists them in that order, and would be rewritten for nothing)."""
    old = db.execute("SELECT region FROM videos WHERE id=?", (vid,)).fetchone()
    if old and old[0] and rr and _countries(json.loads(old[0])) == _countries(rr):
        return old[0]
    return json.dumps(rr) if rr else None


def _since(db: sqlite3.Connection, vid: str, rr, embeddable: int, keep_region: bool = False) -> int:
    """The date a match page shows under a video's countries: when YouTube's answer (countries, embedding) was first
    found as it is now. A weekly recheck that finds the same answer keeps it: the date in the page used to move with
    every recheck, and rewrote every match page once a week for that one line (forge, 24 Dec 2026: ≈150,000 page
    writes a month)."""
    old = db.execute("SELECT region, embeddable, region_since, region_checked FROM videos WHERE id=?", (vid,)).fetchone()
    now = int(time.time())
    if not old:
        return now
    was = old[2] or old[3]
    same = (old[1] != 0) == (embeddable != 0) and (keep_region or _countries(json.loads(old[0]) if old[0] else None) == _countries(rr))
    return was if was and same else now


def enrich(db: sqlite3.Connection, api_key: str, max_age_days: int = 21) -> int:
    now = int(time.time())
    since = now - max_age_days * 86400
    ids = [r[0] for r in db.execute(
        "SELECT id FROM videos WHERE (enriched=0 OR embeddable IS NULL) AND published>=? "
        "ORDER BY published DESC", (since,))]
    # Then a few hundred from the backlog: videos never asked (found before the API key, or
    # too old for the pass above), and those whose countries were last checked a week ago.
    # Deleted or private ones get duration 0 below, and leave the match pages.
    # The videos rechecked are those of the match pages' rounds kept (matches.kept_rounds, written by the
    # last build), whatever their age; before a first build, those of the last RECHECK_WITHIN days.
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    kept = db.execute("SELECT v FROM meta WHERE k='kept_videos'").fetchone()
    db.execute("CREATE TEMP TABLE IF NOT EXISTS kept (id TEXT PRIMARY KEY)")
    db.execute("DELETE FROM kept")
    db.executemany("INSERT OR IGNORE INTO kept VALUES (?)", [(i,) for i in json.loads(kept[0])] if kept else [])
    recent = "published>=?" if kept is None else "id IN (SELECT id FROM kept) AND ?>0"
    ids += [r[0] for r in db.execute(
        "SELECT id FROM videos WHERE published<? AND (enriched=0 OR embeddable IS NULL) "
        f"UNION ALL SELECT id FROM videos WHERE enriched=1 AND duration>0 AND {recent} "
        "AND (region_checked IS NULL OR region_checked<?) LIMIT ?",
        (since, now - RECHECK_WITHIN * 86400, now - RECHECK_DAYS * 86400, BACKLOG))]
    # The feed's videos left without a view count: once a week. 212 of them on 22 Dec 2026 had last been asked
    # before the views were (rugby, the Pro League, Liga MX: in the feed, on no match page, so never in « kept »).
    # A channel that hides its counter costs one line in a request of fifty, once a week.
    shown = db.execute("SELECT v FROM meta WHERE k='feed_videos'").fetchone()
    if shown:
        db.execute("CREATE TEMP TABLE IF NOT EXISTS shown (id TEXT PRIMARY KEY)")
        db.execute("DELETE FROM shown")
        db.executemany("INSERT OR IGNORE INTO shown VALUES (?)", [(i,) for i in json.loads(shown[0])])
        ids += [r[0] for r in db.execute(
            "SELECT id FROM videos WHERE id IN (SELECT id FROM shown) AND views IS NULL AND enriched=1 AND duration>0 "
            "AND (region_checked IS NULL OR region_checked<?)", (now - RECHECK_DAYS * 86400,))]
    # The view counts move fast the first days: those videos are asked again once an hour (about
    # 25 units a time; the channels' listings already take most of the daily quota).
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    last = db.execute("SELECT v FROM meta WHERE k='views_refreshed'").fetchone()
    if last is None or now - int(last[0]) >= 3600:
        ids += [r[0] for r in db.execute(
            "SELECT id FROM videos WHERE enriched=1 AND duration>0 AND published>=?", (now - VIEWS_FRESH_H * 3600,))]
        db.execute("INSERT OR REPLACE INTO meta VALUES ('views_refreshed', ?)", (str(now),))
    ids = list(dict.fromkeys(ids))
    done = 0
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        q = urllib.parse.urlencode({"part": "contentDetails,snippet,status,statistics", "id": ",".join(batch),
                                    "key": api_key, "maxResults": 50})
        try:
            data = json.loads(_api("videos", q))
        except urllib.error.HTTPError as exc:
            log.warning("YouTube API error %s: %s", exc.code, exc.read()[:300])
            break
        found = set()
        for item in data.get("items", []):
            cd, sn, st = item.get("contentDetails", {}), item.get("snippet", {}), item.get("status", {})
            views = item.get("statistics", {}).get("viewCount")  # absent when the uploader hides it
            rr = cd.get("regionRestriction")
            emb = int(bool(st.get("embeddable", True)))
            db.execute(
                "UPDATE videos SET duration=?, audio_lang=?, region=?, live=?, embeddable=?, enriched=1, "
                "region_checked=?, region_since=?, views=COALESCE(?, views) WHERE id=?",
                (parse_iso_duration(cd.get("duration", "")),
                 sn.get("defaultAudioLanguage") or sn.get("defaultLanguage"),
                 _region(db, item["id"], rr), sn.get("liveBroadcastContent"),
                 emb, int(time.time()), _since(db, item["id"], rr, emb),
                 int(views) if views is not None else None, item["id"]))
            found.add(item["id"])
        for vid in set(batch) - found:  # deleted or private
            db.execute("UPDATE videos SET enriched=1, duration=0, embeddable=0, region_since=?, region_checked=? WHERE id=?",
                       (_since(db, vid, None, 0, keep_region=True), int(time.time()), vid))
        db.commit()
        done += len(batch)
    return done


API_NET_S = 3600  # every channel's list through the API once an hour, in case its RSS lags


def crawl(db: sqlite3.Connection, api_key: str | None = None, sources=LIVE_SOURCES, pages: int = 1) -> dict:
    done = {r[0] for r in db.execute("SELECT source FROM backfilled")}
    now = int(time.time())
    until = now - BACKFILL_DAYS * 86400
    # The API listing costs a unit a channel: 90 channels every 15 min took ~8,600 of the 10,000 a day (Dec 2026).
    # It is asked only when the RSS may have missed videos (its 15 all new, or no answer), for a channel not
    # backfilled yet, and for all once an hour.
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    last = db.execute("SELECT v FROM meta WHERE k='api_listed'").fetchone()
    net = last is None or now - int(last[0]) >= API_NET_S
    known = {r[0] for r in db.execute("SELECT id FROM videos WHERE published>=?", (now - 60 * 86400,))}
    asked = []

    def fetch(src):
        entries = fetch_source(src)
        gap = not entries or not any(e["id"] in known for e in entries)
        if api_key and (net or gap or src.key not in done):  # RSS first: it carries the view counts the API listing lacks
            asked.append(src.key)
            seen = {e["id"] for e in entries}
            more = (fetch_source_api(src, api_key, pages) if src.key in done
                    else fetch_source_api(src, api_key, BACKFILL_PAGES, until))
            entries += [e for e in more if e["id"] not in seen]
        return entries
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(fetch, sources))
    new = {src.key: store(db, src, entries) for src, entries in zip(sources, results)}
    if api_key:
        for src, entries in zip(sources, results):
            if src.key not in done and entries:  # an empty answer (API down) tries again next run
                db.execute("INSERT OR REPLACE INTO backfilled VALUES (?, ?)", (src.key, int(time.time())))
        db.commit()
    if api_key and net:
        db.execute("INSERT OR REPLACE INTO meta VALUES ('api_listed', ?)", (str(now),))
        db.commit()
    enriched = enrich(db, api_key) if api_key else 0
    log.info("crawl: %d new videos, %d enriched, %d channels listed through the API%s",
             sum(new.values()), enriched, len(asked), " (hourly)" if net else "")
    return {"new": new, "enriched": enriched}


def resolve_handle(handle: str) -> str | None:
    """@handle -> channel id (UC...), by reading the channel page's canonical link."""
    handle = handle.lstrip("@")
    req = urllib.request.Request(f"https://www.youtube.com/@{urllib.parse.quote(handle)}",
                                 headers={"User-Agent": UA, "Accept-Language": "en",
                                          "Cookie": "SOCS=CAI; CONSENT=YES+"})
    with urllib.request.urlopen(req, timeout=15) as r:
        html = r.read().decode("utf-8", "replace")
    m = re.search(r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]+)"', html)
    return m.group(1) if m else None
