"""Rounds from calendars typed in by hand (calendars/*.json, kept by the scope agent on the
perimetre branch and copied here), for the leagues no organiser's API numbers.

A game belongs to round n when its date, in the league's country, falls in the round's dates.
Highlights come out after the final whistle: the date we have is the first video's, so a round
also takes the three days after its end. Postponed games are listed under "exceptions".
"""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

from .classify import _ALIAS_RE, _ALIASES, normalize

TZ = {"superlig": "Europe/Istanbul", "j1": "Asia/Tokyo", "vleague": "Asia/Ho_Chi_Minh", "idsl": "Asia/Jakarta", "scotprem": "Europe/London", "top14": "Europe/Paris",
      "championscup": "Europe/Paris", "challengecup": "Europe/Paris", "sixnations": "Europe/London",
      "lpf": "America/Argentina/Buenos_Aires", "ligamx": "America/Mexico_City"}
LATE_DAYS = 3      # highlights published up to this many days after a round's last game
NEAREST_DAYS = 10  # beyond this from every round, the game is left without one


@lru_cache(maxsize=1)
def _calendars() -> dict[str, list[tuple[date, date, dict, list]]]:
    """league -> [(start, end, round, exceptions)], from every calendars/*.json."""
    out: dict[str, list] = {}
    for path in sorted((Path(__file__).parent / "calendars").glob("*.json")):
        data = json.loads(path.read_text())
        for lg, cal in data.items():
            if lg.startswith("_") or not isinstance(cal, dict):
                continue
            rounds = cal.get("rounds")
            if isinstance(rounds, str):  # "comme championscup": another league's dates
                rounds = next((c.get("rounds") for k, c in data.items() if k in rounds.split() and isinstance(c, dict)),
                              None)
            units = [(r["start"], r["end"], {"md": r["n"]}) for r in rounds or [] if isinstance(r, dict)]
            units += [(p["start"], p["end"], {"stage": p["stage"]}) for p in cal.get("phases", []) if p.get("stage")]
            if units:
                out.setdefault(lg, []).extend(
                    (date.fromisoformat(s), date.fromisoformat(e), rnd, cal.get("exceptions", []))
                    for s, e, rnd in units)
    return out


@lru_cache(maxsize=1)
def _tiers() -> dict[str, dict[str, str]]:
    """league -> team code -> its tier, from the calendars' "ligues" (the Nations League's A to D)."""
    out: dict[str, dict[str, str]] = {}
    for path in sorted((Path(__file__).parent / "calendars").glob("*.json")):
        for lg, cal in json.loads(path.read_text()).items():
            if isinstance(cal, dict) and isinstance(cal.get("ligues"), dict):
                for tier, codes in cal["ligues"].items():
                    for code in codes:
                        out.setdefault(lg, {})[code] = tier
    return out


def tier(league: str, teams: list[str]) -> str | None:
    """The tier a game is sorted in: the higher of its two teams' (a promotion playoff goes with
    the higher tier). None for a league without tiers or teams we do not know."""
    known = [t for t in (_tiers().get(league, {}).get(k.rsplit(":", 1)[-1]) for k in teams) if t]
    return min(known) if known else None


def _keys(league: str, text: str) -> set[str]:
    return {k for m in _ALIAS_RE.finditer(normalize(text)) for g, k in _ALIASES[m.group(1)] if g == league}


def round_for(league: str, teams: list[str], when: int) -> dict | None:
    units = _calendars().get(league)
    if not units:
        return None
    day = datetime.fromtimestamp(when, ZoneInfo(TZ.get(league, "Europe/Paris"))).date()
    for exc in units[0][3]:
        home, _, away = exc.get("match", "").partition(" - ")
        if (set(teams) == (_keys(league, home) | _keys(league, away))
                and 0 <= (day - date.fromisoformat(exc["date"])).days <= LATE_DAYS):
            return {"md": exc["n"]}
    inside = [u for u in units if u[0] <= day <= u[1] + timedelta(days=LATE_DAYS)]
    if inside:
        return max(inside, key=lambda u: u[0])[2]
    dist, unit = min(((min(abs((day - u[0]).days), abs((day - u[1]).days)), u) for u in units),
                     key=lambda x: x[0])
    rnd = unit[2]
    # Between a known round and one whose dates aren't typed in yet (J1: 19 and 20): no guess.
    known = {u[2]["md"] for u in units if "md" in u[2]}
    side = rnd.get("md", 0) + (1 if day > unit[1] else -1)
    if "md" in rnd and side not in known and min(known) < side < max(known):
        return None
    return rnd if dist <= NEAREST_DAYS else None
