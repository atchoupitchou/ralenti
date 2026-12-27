"""Command line: python -m highlights <command>

  run       crawl new uploads, then build out/feed.json
  serve     run every N minutes and serve the feed on the LAN
  build     rebuild the feed from the database only (after changing rules)
  audit     show how recent videos were classified, per source
  resolve   print the channel id of a @handle
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from contextlib import closing
from pathlib import Path

from . import build, catalog, crawl, cross, matches, rounds, schedules, standings, stats
from .catalog import SOURCES_BY_KEY

ROOT = Path(__file__).resolve().parent.parent


def _load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


def main(argv=None):
    _load_env()
    p = argparse.ArgumentParser(prog="highlights")
    p.add_argument("--db", default=str(ROOT / "data" / "highlights.db"))
    p.add_argument("--out", default=str(ROOT / "out"))
    p.add_argument("-v", "--verbose", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("run")
    sub.add_parser("build")
    sv = sub.add_parser("serve")
    sv.add_argument("--host", default="0.0.0.0")
    sv.add_argument("--port", type=int, default=8787)
    sv.add_argument("--interval", type=int, default=15, help="minutes between crawls")
    au = sub.add_parser("audit")
    au.add_argument("--source")
    au.add_argument("--all", action="store_true", help="also show rejected videos")
    rs = sub.add_parser("resolve")
    rs.add_argument("handle")
    a = p.parse_args(argv)

    logging.basicConfig(level=logging.DEBUG if a.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    api_key = os.environ.get("YT_API_KEY") or None

    if a.cmd == "resolve":
        print(crawl.resolve_handle(a.handle) or "not found")
        return

    Path(a.db).parent.mkdir(parents=True, exist_ok=True)

    def refresh():
        """One run, then its figures (stats.py): also when it fails, so that the quota it spent is not lost."""
        started = time.time()
        crawl.API_UNITS.clear()
        try:
            work()
        except BaseException:
            figures(started, ok=False)
            raise
        figures(started, ok=True)

    def figures(started: float, ok: bool):
        try:
            feed_file = Path(a.out) / "feed.json"
            size = feed_file.stat().st_size if ok and feed_file.exists() else None
            with closing(crawl.connect(a.db)) as db:
                data = stats.record(db, started, time.time(), size, ok)
                index = stats.index_report(db)
            stats.write(data, Path(a.db).with_name("runs.json"))
            Path(a.db).with_name("index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n",
                                                          encoding="utf-8")
            for d in index.get("cup_doubles", []):
                logging.warning("cup: %s is in two ties of %s %s (%s): one is another club", d["club"], d["cup"], d["round"], ", ".join(d["written"]))
            logging.info("YouTube quota: %d units this run, %d today (Pacific day %s)", data["runs"][-1]["units"],
                         data["quota"][data["runs"][-1]["day"]], data["runs"][-1]["day"])
        except Exception as exc:  # the figures never stop a run
            logging.warning("run figures skipped: %s", exc)

    def work():
        # a fresh connection each time: serve() calls this from another thread
        with closing(crawl.connect(a.db)) as db:
            crawl.crawl(db, api_key, pages=int(os.environ.get("CRAWL_PAGES") or 1))
            schedules.fetch(db)  # the rounds football-data.org leaves out, and the scores of matches.EXT_PAGES
            try:
                cross.fetch(db)  # the leagues' games read at a second source, for index.json's « cross »
            except Exception as exc:  # the second source never stops a run
                logging.warning("second source: %s", exc)
            try:
                cross.fetch_wikipedia(db)  # rugby's games read a second time on French Wikipedia, once a day
            except Exception as exc:
                logging.warning("second source (wikipedia): %s", exc)
            try:
                cross.fetch_organisers(db)  # the organisers' own schedules, once a day (« usage fair »)
            except Exception as exc:
                logging.warning("organisers: %s", exc)
            try:
                standings.fetch(db)  # the leagues' tables on English Wikipedia, once a day, for the competition pages
                standings.write(db, Path(a.out) / "matches")
            except Exception as exc:
                logging.warning("standings: %s", exc)
            pages = match_pages(db)  # before the feed: it fetches the games the rounds come from
            feed = build.build_feed(db)
            rounds.annotate(db, feed, feed["generated"])
            build.trim(feed, feed["generated"])
            # The feed's videos, for crawl.enrich: those left without a view count are asked again once a week
            db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
            db.execute("INSERT OR REPLACE INTO meta VALUES ('feed_videos', ?)",
                       (json.dumps(sorted(v["id"] for m in feed["matches"] for v in m["videos"])),))
            db.commit()
        build.write_feed(feed, a.out)
        logging.info("feed: %d matches, %d videos", len(feed["matches"]),
                     sum(len(m["videos"]) for m in feed["matches"]))
        if pages is not None:
            logging.info("match pages: %d", matches.write_pages(pages, Path(a.out) / "matches"))

    def match_pages(db):
        """The match pages' data, when a football-data.org key is set; a failure only skips them."""
        token = os.environ.get("FOOTBALL_DATA_TOKEN")
        if not token:
            return None
        try:
            try:
                matches.fetch(db, token)
            except Exception as exc:  # no network: the pages from the games already stored
                logging.warning("football-data.org: %s", exc)
            try:
                matches.fetch_uefa(db)  # the Europa, Conference and Nations League, whole from UEFA
            except Exception as exc:
                logging.warning("UEFA games: %s", exc)
            try:
                matches.fetch_details(db)  # stadium and scorers from the organiser (UEFA)
            except Exception as exc:
                logging.warning("organiser details: %s", exc)
            cur = matches.current_rounds(db)
            matches.write_current(cur, Path(a.out) / "matches", matches.schedules(db, cur),
                                  matches.upcoming_rounds(db, cur))
            if matches.CUP_PAGES:
                matches.write_cups(matches.cup_ties(db), Path(a.out) / "matches")
            if matches.MMA_PAGES and catalog.MMA_OPEN:
                matches.write_mma(matches.mma_nights(db), Path(a.out) / "matches")
            return matches.build_pages(db)
        except Exception as exc:
            logging.warning("match pages skipped: %s", exc)
            return None

    if a.cmd == "run":
        if not api_key:
            logging.warning("YT_API_KEY not set: no durations or region info (see README)")
        refresh()
    elif a.cmd == "build":
        with closing(crawl.connect(a.db)) as db:
            schedules.fetch(db)  # the rounds football-data.org leaves out, and the scores of matches.EXT_PAGES
            try:
                standings.fetch(db)  # the leagues' tables on English Wikipedia, once a day, for the competition pages
                standings.write(db, Path(a.out) / "matches")
            except Exception as exc:
                logging.warning("standings: %s", exc)
            pages = match_pages(db)  # before the feed: it fetches the games the rounds come from
            feed = build.build_feed(db)
            rounds.annotate(db, feed, feed["generated"])
            build.trim(feed, feed["generated"])
        build.write_feed(feed, a.out)
        print(f"{len(feed['matches'])} matches")
        if pages is not None:
            print(f"{matches.write_pages(pages, Path(a.out) / 'matches')} match pages")
    elif a.cmd == "serve":
        from .serve import serve
        serve(a.out, a.host, a.port, refresh, a.interval * 60)
    elif a.cmd == "audit":
        with closing(crawl.connect(a.db)) as db:
            audit(db, a.source, a.all)


def audit(db, source=None, show_all=False):
    from datetime import datetime, timezone

    from .classify import classify
    q = "SELECT * FROM videos WHERE published >= strftime('%s','now','-10 days')"
    args = []
    if source:
        q += " AND source=?"
        args.append(source)
    for r in db.execute(q + " ORDER BY source, published DESC", args):
        src = SOURCES_BY_KEY.get(r["source"])
        if not src:
            continue
        c = classify(r["title"], src, duration=r["duration"] if r["enriched"] else None,
                     audio_lang=r["audio_lang"], description=r["description"],
                     published=datetime.fromtimestamp(r["published"], timezone.utc))
        dur = f"{r['duration'] // 60}:{r['duration'] % 60:02d}" if r["duration"] else "  ?  "
        if c:
            print(f"✔ {r['source']:13} {dur:>6} {c.league:10} {c.fmt:9} {c.lang} "
                  f"{'-'.join(c.teams):10} {r['title'][:80]}")
        elif show_all:
            print(f"  {r['source']:13} {dur:>6} {'':10} {'':9} {'':2} {'':10} {r['title'][:80]}")


if __name__ == "__main__":
    sys.exit(main())
