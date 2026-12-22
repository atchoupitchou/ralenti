"""How much a game is worth watching next, from 0 to 3: the feed's "note" (scope's 2026-12-22-video-suivante.md;
the user, 22 Dec 2026: « buts et retournements, sinon les vues »). The apps rank the end screen's row « À ne pas
rater » by it. The score itself never leaves the database: the note says a game is lively, not who won.

- Football: the goals, and above all the turns — a goal that levels, a lead that changes hands, a goal after the
  85th minute that changes the result, a shoot-out. From the goals' minutes when the organiser gives them
  (org_details), else from half-time and full-time (fd_matches), else from the final score alone.
- The NBA and the NFL: how close it ended, the lead changing hands from one quarter to the next, overtime.
- No free score (MMA, rugby, the leagues read from the titles, the NHL for now): the video's views against the
  median of its channel's videos of the same age.
"""
from __future__ import annotations

import json
import sqlite3
import statistics

AGES = (86400, 3 * 86400, 7 * 86400)  # a video's age class: the first day, three days, the week, later
MIN_CHANNEL = 5  # a channel's median needs as many videos of that age
QUARTERS = {"nba": (3, 6, 10), "nfl": (3, 8, 14)}  # the final gap worth 3, 2, 1


def _grade(points: float) -> int:
    return 0 if points < 1.5 else 1 if points < 3 else 2 if points < 5 else 3


def _minute(text) -> int:
    try:
        return int(str(text).split("+")[0])
    except ValueError:
        return 0


def football(final: tuple[int, int], half: tuple[int, int] | None = None, goals: list | None = None,
             pens: bool = False) -> int:
    """goals: [(minute, 0 home or 1 away)] in order, used only when they add up to the final score."""
    total = sum(final)
    levels = turns = late = 0
    if goals and (sum(1 for _, s in goals if s == 0), sum(1 for _, s in goals if s == 1)) == tuple(final):
        score, led = [0, 0], None
        for minute, side in goals:
            score[side] += 1
            if score[0] == score[1]:
                levels += 1
                late += minute >= 85
            else:
                ahead = 0 if score[0] > score[1] else 1
                if led is not None and ahead != led:
                    turns += 1
                if abs(score[0] - score[1]) == 1 and score[side] > score[1 - side]:
                    late += minute >= 85  # the goal that takes the lead at the end
                led = ahead
    else:
        if final[0] == final[1] and total:
            levels = 1  # a draw with goals: someone came back
        if half and half[0] != half[1]:
            was = 0 if half[0] > half[1] else 1
            if final[0] == final[1]:
                levels = max(levels, 1)
            elif (0 if final[0] > final[1] else 1) != was:
                levels, turns = max(levels, 1), 1
        elif half and half[0] == half[1] and half[0]:
            levels = max(levels, 1)
    return _grade(min(total, 6) * 0.5 + levels + turns * 1.5 + min(late, 1) + (1.5 if pens else 0))


def quarters(q: list, gaps: tuple[int, int, int]) -> int:
    """q: the points by quarter then overtime, home first."""
    home, away = ([x or 0 for x in side] for side in q)
    gap = abs(sum(home) - sum(away))
    points = 3 if gap <= gaps[0] else 2 if gap <= gaps[1] else 1 if gap <= gaps[2] else 0
    led, turns, h, a = None, 0, 0, 0
    for x, y in zip(home, away):
        h, a = h + x, a + y
        if h != a:
            ahead = h > a
            turns += led is not None and ahead != led
            led = ahead
    return min(3, points + (turns >= 2) + (len(home) > 4))


def by_views(ratio: float) -> int:
    return 3 if ratio >= 3 else 2 if ratio >= 1.8 else 1 if ratio >= 1.2 else 0


def _age(seconds: int) -> int:
    return sum(seconds > a for a in AGES)


def _scores(db: sqlite3.Connection) -> dict:
    """fixture id (build.fixtures') -> the note of a finished game with a score."""
    out: dict = {}
    try:
        cols = {r[1] for r in db.execute("PRAGMA table_info(fd_matches)")}
        half = "ht_home, ht_away" if "ht_home" in cols else "NULL, NULL"
        details = {}
        try:
            details = dict(db.execute("SELECT fd_id, scorers FROM org_details WHERE scorers IS NOT NULL"))
        except sqlite3.OperationalError:
            pass
        for i, sh, sa, hh, ha in db.execute(f"SELECT id, score_home, score_away, {half} FROM fd_matches "
                                           "WHERE status='FINISHED' AND score_home IS NOT NULL AND score_away IS NOT NULL"):
            goals = None
            if i in details:
                # An own goal is written on its scorer's side: it counts for the other.
                goals = [(_minute(g.get("minute")), (g.get("side") == "away") ^ (g.get("type") == "OWN"))
                         for g in json.loads(details[i])]
                goals = sorted((m, int(s)) for m, s in goals)
            n = football((sh, sa), (hh, ha) if hh is not None and ha is not None else None, goals)
            out[f"fd:{i}"] = n
            if i < 0:  # UEFA's cups: the index knows them by « uel:<UEFA's id> » (schedules.py)
                out[-i] = n
    except sqlite3.OperationalError:
        pass
    try:
        cols = {r[1] for r in db.execute("PRAGMA table_info(ext_matches)")}
        if not {"status", "score_home", "score_away"} <= cols:
            return out
        for i, league, sh, sa, d in db.execute(
                f"SELECT id, league, score_home, score_away, {'details' if 'details' in cols else 'NULL'} "
                "FROM ext_matches WHERE status='FINISHED' AND score_home IS NOT NULL AND score_away IS NOT NULL"):
            d = json.loads(d) if d else {}
            if league in QUARTERS:
                if d.get("q"):
                    out[i] = quarters(d["q"], QUARTERS[league])
            elif isinstance(sh, int) and isinstance(sa, int) and "sets" not in d and "players" not in d:
                out[i] = football((sh, sa), pens=bool(d.get("pens")))
    except sqlite3.OperationalError:
        pass
    return out


def annotate(db: sqlite3.Connection, matches: list[dict], fx_of: dict, football_leagues: set, now: int) -> None:
    """Sets "note" (1 to 3; none is 0) on each game. fx_of: game id -> its fixture's id (build.group_matches)."""
    scores = _scores(db)
    by_channel: dict = {}
    for m in matches:
        for v in m["videos"]:
            if v.get("views"):
                by_channel.setdefault((v["src"], _age(now - v["published"])), []).append(v["views"])
    medians = {k: statistics.median(vs) for k, vs in by_channel.items() if len(vs) >= MIN_CHANNEL}
    for m in matches:
        fx = fx_of.get(m.get("id"))
        n = None
        if fx is not None and (m["league"] in football_leagues or m["league"] in QUARTERS):
            n = scores.get(fx)
            if n is None and isinstance(fx, str) and fx.split(":", 1)[-1].isdigit():
                n = scores.get(int(fx.split(":", 1)[-1])) if m["league"] in ("uel", "uecl", "unl") else None
        if n is None:
            ratios = [v["views"] / medians[k] for v in m["videos"]
                      if v.get("views") and medians.get(k := (v["src"], _age(now - v["published"])))]
            n = by_views(max(ratios)) if ratios else 0
        if n:
            m["note"] = n
