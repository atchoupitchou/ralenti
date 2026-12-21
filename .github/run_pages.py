"""Adds to the last run's figures how much of the match and team pages it wrote again (r2_sync.py's report):
pages_sent, pages, and pages_full, true when the run sent at least half of them — a change of layout, long by
nature, which the admin's card of run times draws apart from a run that was merely slow (web, 20 Dec 2026).

python3 .github/run_pages.py --state /tmp/state --report /tmp/r2.json
Writes both runs.json and the figures kept in the database (highlights/stats.py reads them back at the next run).
Nothing secret: the state branch is public. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

FULL = 0.5  # the share of the files sent from which a run counts as one that wrote every page again


def mark(run: dict, report: dict) -> dict:
    sent, files = int(report.get("sent", 0)), int(report.get("files", 0))
    run.update({"pages_sent": sent, "pages": files, "pages_full": bool(files) and sent >= FULL * files})
    return run


def main(state: Path, report: Path) -> None:
    rep = json.loads(report.read_text())
    db = sqlite3.connect(state / "highlights.db")
    row = db.execute("SELECT v FROM meta WHERE k='run_stats'").fetchone()
    data = json.loads(row[0]) if row else {}
    if data.get("runs"):
        mark(data["runs"][-1], rep)
        db.execute("INSERT OR REPLACE INTO meta VALUES ('run_stats', ?)", (json.dumps(data, separators=(",", ":")),))
        db.commit()
    db.close()
    f = state / "runs.json"
    if f.exists():
        out = json.loads(f.read_text())
        if out.get("runs"):
            mark(out["runs"][-1], rep)
            f.write_text(json.dumps(out, separators=(",", ":")) + "\n")
            print(f"run figures: {out['runs'][-1]['pages_sent']} of {out['runs'][-1]['pages']} page files sent, "
                  f"pages_full {out['runs'][-1]['pages_full']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--state", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    a = ap.parse_args()
    main(a.state, a.report)
