"""How much a game is worth watching next, from 0 to 3: the feed's "note" (scope's 2026-12-22-video-suivante.md;
the user, 22 Dec 2026: « buts et retournements, sinon les vues »). The apps rank the end screen's row « À ne pas
rater » by it. The score itself never leaves the database: the note says a game is lively, not who won.

- Football: the goals, and above all the turns — a goal that levels, a lead that changes hands, a goal after the
  85th minute that changes the result, a shoot-out; a win by three goals or more without a turn loses a step. From the goals' minutes when the organiser gives them
  (org_details), else from half-time and full-time (fd_matches), else from the final score alone.
- The NBA and the NFL: how close it ended, the lead changing hands from one quarter to the next, overtime.
- No free score (MMA, rugby, the leagues read from the titles, the NHL for now): the video's views against the
  median of its channel's videos of the same age.

Each rule gives points on its own scale; the note is then the game's rank among its league's games of the feed
(UX, 23 Dec 2026: the views gave a 3 to one game in three, half-time scores to one in forty — « la méthode
diffère, pas le match »): the top tenth at 3, the next quarter at 2, the next 30 % at 1 (SHARES). In a scored
game's rank the views count for a third (BILL): the week's big game moves up. A game under
its rule's floor (a goalless draw, fewer views than its channel's median) stays at 0 whatever its rank, and a league with fewer
than MIN_LEAGUE games keeps the rule's own steps.
"""
from __future__ import annotations

import bisect
import json
import sqlite3
import statistics

AGES = (86400, 3 * 86400, 7 * 86400)  # a video's age class: the first day, three days, the week, later
MIN_CHANNEL = 5  # a channel's median needs as many videos of that age
QUARTERS = {"nba": (3, 6, 10), "nfl": (3, 8, 14)}  # the final gap worth 3, 2, 1
SHARES = (0.10, 0.35, 0.65)  # of a league's games: above the first a 3, the second a 2, the third a 1
WHOLE = 40 * 60  # seconds: a longer video is the whole game, not highlights
BILL = 1 / 3  # the weight of the views in a scored game's place
MIN_LEAGUE = 10  # fewer games of one rule in a league: the rule's own steps


def _grade(points: float) -> int:
    return 0 if points < 1.5 else 1 if points < 3 else 2 if points < 5 else 3


def _minute(text) -> int:
    try:
        return int(str(text).split("+")[0])
    except ValueError:
        return 0


def football(final, half=None, goals=None, pens: bool = False) -> int:
    return _grade(football_points(final, half, goals, pens))


def football_points(final: tuple[int, int], half: tuple[int, int] | None = None, goals: list | None = None,
                    pens: bool = False) -> float:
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
    # Three goals apart or more and never level again: goals without a contest, a step less (UX, 23 Dec 2026).
    one_sided = abs(final[0] - final[1]) >= 3 and not levels and not turns
    return min(total, 6) * 0.5 + levels + turns * 1.5 + min(late, 1) + (1.5 if pens else 0) - (1.5 if one_sided else 0)


def quarters(q: list, gaps: tuple[int, int, int]) -> int:
    return min(3, int(quarters_points(q, gaps)))


def quarters_points(q: list, gaps: tuple[int, int, int]) -> float:
    """q: the points by quarter then overtime, home first. The closer of two games of the same step ranks first."""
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
    return points + (turns >= 2) + (len(home) > 4) + max(0, 1 - gap / (gaps[2] + 1)) * 0.9 * (points > 0)


def by_views(ratio: float) -> int:
    return 3 if ratio >= 3 else 2 if ratio >= 1.8 else 1 if ratio >= 1.2 else 0


def _highlights(m: dict) -> list:
    return [v for v in m["videos"] if v.get("views") and (v.get("dur") or 0) <= WHOLE]


def _age(seconds: int) -> int:
    return sum(seconds > a for a in AGES)


def _scores(db: sqlite3.Connection) -> dict:
    """fixture id (build.fixtures') -> (points, floor) of a finished game with a score: under the floor, a 0."""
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
            n = (football_points((sh, sa), (hh, ha) if hh is not None and ha is not None else None, goals), 1.5)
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
                    out[i] = (quarters_points(d["q"], QUARTERS[league]), 1)
            elif isinstance(sh, int) and isinstance(sa, int) and "sets" not in d and "players" not in d:
                out[i] = (football_points((sh, sa), pens=bool(d.get("pens"))), 1.5)
    except sqlite3.OperationalError:
        pass
    return out


def annotate(db: sqlite3.Connection, matches: list[dict], fx_of: dict, football_leagues: set, now: int) -> None:
    """Sets "note" (1 to 3; none is 0) on each game. fx_of: game id -> its fixture's id (build.group_matches)."""
    scores = _scores(db)
    # A video's views count against the median of its channel's videos of the same league and age (a channel's
    # rugby is not measured against its football), else of the channel's at that age. A whole game (WHOLE) is
    # another audience than the highlights': left out (UX, 23 Dec 2026: a « JOGO COMPLETO » lifted a 6-0).
    by_channel: dict = {}
    for m in matches:
        for v in _highlights(m):
            age = _age(now - v["published"])
            by_channel.setdefault((v["src"], age), []).append(v["views"])
            by_channel.setdefault((v["src"], age, m["league"]), []).append(v["views"])
    medians = {k: statistics.median(vs) for k, vs in by_channel.items() if len(vs) >= MIN_CHANNEL}
    groups: dict = {}  # (league, rule) -> [[points, floor, the rule's own note, views against the channel's, game]]
    for m in matches:
        fx = fx_of.get(m.get("id"))
        n = None
        if fx is not None and (m["league"] in football_leagues or m["league"] in QUARTERS):
            n = scores.get(fx)
            if n is None and isinstance(fx, str) and fx.split(":", 1)[-1].isdigit():
                n = scores.get(int(fx.split(":", 1)[-1])) if m["league"] in ("uel", "uecl", "unl") else None
        ratios = []
        for v in _highlights(m):
            age = _age(now - v["published"])
            median = medians.get((v["src"], age, m["league"])) or medians.get((v["src"], age))
            if median:
                ratios.append(v["views"] / median)
        seen = max(ratios) if ratios else None
        if n is not None:
            own = min(3, int(n[0])) if m["league"] in QUARTERS else _grade(n[0])
            groups.setdefault((m["league"], "score"), []).append([n[0], n[1], own, seen, m])
        elif seen is not None:
            groups.setdefault((m["league"], "views"), []).append([seen, 1, by_views(seen), seen, m])
    for (_, rule), games in groups.items():
        if len(games) < MIN_LEAGUE:
            for points, floor, own, _, m in games:
                if points >= floor and own:
                    m["note"] = own
            continue
        # The game's place in its league, from 0 (the best) to 1: by the rule's points, and for a third by how
        # much it was watched (BILL) — the big game of the week counts (UX, 23 Dec 2026: « l'affiche et l'enjeu »).
        by_points = _places([g[0] for g in games])
        by_views_ = _places([g[3] for g in games])
        mixed = [p if rule == "views" else (1 - BILL) * p + BILL * v for p, v in zip(by_points, by_views_)]
        for place, (points, floor, _, _, m) in zip(_places([-x for x in mixed]), games):
            n = 3 - sum(place >= share for share in SHARES)
            if points >= floor and n:  # under the floor (a goalless draw, fewer views than usual): 0 whatever the rank
                m["note"] = n


def _places(values: list) -> list:
    """Each value's place among them, from 0 (the highest) to 1: the share above it, a tie counted by half. None,
    unknown, sits in the middle."""
    known = sorted(v for v in values if v is not None)
    out = []
    for v in values:
        if v is None or not known:
            out.append(0.5)
            continue
        above = len(known) - bisect.bisect_right(known, v)
        same = bisect.bisect_right(known, v) - bisect.bisect_left(known, v)
        out.append((above + same / 2) / len(known))
    return out
