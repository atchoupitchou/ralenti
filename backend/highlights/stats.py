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
