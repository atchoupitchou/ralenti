"""Figures of each run, for the private admin (scope's AJOUTS, 20 Dec 2026): the YouTube quota it spent, how long it
took, how heavy the feed is. Kept in the database and written beside it as runs.json, which the workflow puts on the
`state` branch. That branch is public: nothing here may be secret (no key, no token, no address).

The quota's day is the Pacific one: Google resets the counter at midnight in Los Angeles.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from . import crawl

PACIFIC = ZoneInfo("America/Los_Angeles")
KEEP = 1000  # runs kept: about ten days at one every quarter of an hour
DAYS = 30    # daily totals kept


def pacific_day(ts: float) -> str:
    return datetime.fromtimestamp(ts, PACIFIC).strftime("%Y-%m-%d")


def record(db: sqlite3.Connection, started: float, ended: float, feed_bytes: int | None, ok: bool,
           units: dict[str, int] | None = None) -> dict:
    """Adds this run to the stored figures and returns them all: {"quota": {day: units}, "runs": [...]}."""
    units = dict(crawl.API_UNITS if units is None else units)
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    row = db.execute("SELECT v FROM meta WHERE k='run_stats'").fetchone()
    try:
        data = json.loads(row[0]) if row else {}
    except ValueError:
        data = {}
    quota, runs = data.get("quota") or {}, data.get("runs") or []
    day, spent = pacific_day(started), sum(units.values())
    quota[day] = quota.get(day, 0) + spent
    runs.append({"t": datetime.fromtimestamp(started, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "day": day, "units": spent, "by": units, "seconds": round(ended - started),
                 "feed_bytes": feed_bytes, "ok": ok})
    data = {"quota": dict(sorted(quota.items())[-DAYS:]), "runs": runs[-KEEP:]}
    db.execute("INSERT OR REPLACE INTO meta VALUES ('run_stats', ?)", (json.dumps(data, separators=(",", ":")),))
    db.commit()
    return data


def write(data: dict, path: Path) -> None:
    """runs.json: the day's total first, for a reader who wants one number."""
    last = data["runs"][-1] if data["runs"] else None
    out = {"note": "YouTube Data API units by Pacific day (Google's reset), and each run of the crawler",
           "today": {"day": last["day"], "units": data["quota"].get(last["day"], 0)} if last else None, **data}
    path.write_text(json.dumps(out, separators=(",", ":")) + "\n")


REJECTS = 400  # the videos set aside that index.json lists, the latest first; those still set aside are all listed


def index_report(db: sqlite3.Connection, now: float | None = None) -> dict:
    """index.json, for the admin's « Index des matchs » (UX's mock-up, 20 Dec 2026): how each competition finds a
    video's game, and the videos index mode set aside because they fit no fixture (build.build_feed)."""
    from . import build, catalog, cross, cups, matches

    import time
    now = time.time() if now is None else now
    closed = catalog.closed_leagues()
    methods = {}
    for lg in catalog.LEAGUES:
        k = lg["key"]
        if k in closed:
            continue
        methods[k] = ("cartes" if k in build.MMA else "index" if k in build.INDEX_LEAGUES or k in build.FD_INDEX
                      else "calendrier" if k in matches.COMPETITIONS else "titres")
    try:
        total = db.execute("SELECT COUNT(*) FROM index_rejects").fetchone()[0]
        rows = db.execute("SELECT id, league, title, seen FROM index_rejects ORDER BY seen DESC, id").fetchall()
        week = dict(db.execute("SELECT league, COUNT(*) FROM index_rejects WHERE seen >= ? GROUP BY league", (now - 7 * 86400,)))
    except sqlite3.OperationalError:  # no video set aside yet
        total, rows, week = 0, [], {}
    # Those the last run still set aside (build.build_feed): the table keeps every video ever set aside, and most
    # have found their game since
    try:
        row = db.execute("SELECT v FROM meta WHERE k='index_rejects_now'").fetchone()
        still = set(json.loads(row[0])) if row else None
    except (sqlite3.OperationalError, ValueError):
        still = None
    now_by: dict = {}
    if still is not None:
        try:
            marks = ",".join("?" * len(still))
            now_by = dict(db.execute(f"SELECT league, COUNT(*) FROM index_rejects WHERE id IN ({marks}) GROUP BY league", sorted(still)))
        except sqlite3.OperationalError:
            pass
    return {"note": "How each competition finds a video's game (index: the organiser's schedule; calendrier: "
                    "football-data.org; titres: the titles alone; cartes: the fight cards), and the videos index "
                    "mode set aside, the latest first (seen: first time; still: the last run set it aside again; current: how many it did)",
            "generated": datetime.fromtimestamp(now, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "leagues": {k: {"mode": m, "rejected_7d": week.get(k, 0),
                            **({} if still is None else {"rejected_now": now_by.get(k, 0)})} for k, m in methods.items()},
            # A club in two ties of one cup round: a name filed under the wrong club (cups.doubles); empty when all is well
            "cup_doubles": cups.doubles(db),
            # Where the sources of a league's games agree, a week each side of now (cross.report)
            "cross": cross.report(db, int(now)),
            "rejects_total": total, **({} if still is None else {"current": len(still)}),
            "rejects": [{"id": i, "league": lg, "title": t,
                         "seen": datetime.fromtimestamp(seen, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                         **({"still": True} if still and i in still else {})}
                        for n, (i, lg, t, seen) in enumerate(rows)
                        # every video still set aside, however old, then the latest ones up to REJECTS
                        if n < REJECTS or (still and i in still)]}
