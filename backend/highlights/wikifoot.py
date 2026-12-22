"""Football leagues without a schedule of their own, read on Wikipedia (the user, 22 Dec 2026: « Mise en place du
mode index pour toutes les compétitions en cours »; scope's 2026-12-22-calendriers-mode-titres.md). rugby.py reads
the pages (rugby.PAGES) and stores the games; here are these leagues' own shapes.

- The V.League: Vietnamese Wikipedia's season page, a {{football box collapsible}} per game (day, hour in Vietnam,
  both clubs by their template: « {{TCVT}} »). A game without an hour yet is known by its day; a game without a day
  (« tháng 5 năm 2027 ») is left out until the page dates it.
- Liga MX: Spanish Wikipedia's page of the tournament, a table per round (home, « vs. » or the score, away, ground,
  day, hour in Mexico City); a day or an hour written once covers the rows below it (rowspan).
- Greece's Super League: openfootball's text file of the season (public domain), every game by its day.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# Vietnamese Wikipedia's club templates -> our keys (Đồng Nai's changed name with the club: both are kept)
VLEAGUE = {"HNFC": "HAN", "CAHN": "CAH", "TCVT": "TCV", "TXNĐ": "NDI", "HPFC": "HPH", "NBFC": "NBI", "SLNA": "SLN",
           "THFC": "THO", "HAGL": "HAG", "SHBĐN": "DNA", "HLHT": "HTI", "BNFC": "BNI", "TPĐN": "DNI", "TTĐN": "DNI",
           "CAHCM": "CAS"}
_HANOI, _MEXICO = ZoneInfo("Asia/Ho_Chi_Minh"), ZoneInfo("America/Mexico_City")
_MESES = {m: i + 1 for i, m in enumerate(("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                                          "septiembre", "octubre", "noviembre", "diciembre"))}


def vleague(text: str, league: str) -> list[dict]:
    from .rugby import _boxes
    out = []
    for f in _boxes(text, "football box collapsible"):
        day = re.fullmatch(r"(\d{1,2}) tháng (\d{1,2}) năm (\d{4})", f.get("date", "").strip())
        hm = re.match(r"(\d{1,2}):(\d\d)", f.get("time", ""))
        sides = [re.search(r"\{\{\s*([^{}|]+?)\s*\}\}", f.get(k, "")) for k in ("team1", "team2")]
        if not day or not all(sides):
            continue
        home, away = ((VLEAGUE.get(s.group(1)), s.group(1)) for s in sides)
        at = datetime(int(day.group(3)), int(day.group(2)), int(day.group(1)), int(hm.group(1)) if hm else 0,
                      int(hm.group(2)) if hm else 0, tzinfo=_HANOI)
        sc = re.match(r"(\d+)\s*[–-]\s*(\d+)", f.get("score", ""))
        out.append({"kickoff": int(at.timestamp()), "timed": bool(hm), "home": home, "away": away,
                    "score": (int(sc.group(1)), int(sc.group(2))) if sc else None})
    return out


def ligamx(text: str, league: str) -> list[dict]:
    """The rounds' tables. The year is the tournament's (« Clausura 2027 »): the tables give the day and the month."""
    from .rugby import _side
    year = re.search(r"(?:Clausura|Apertura)\s+(20\d\d)", text)
    out, day, hour, left = [], None, None, [0, 0]  # left: rows a day's and an hour's rowspan still cover
    for table in re.split(r"'''Jornada \d+'''", text)[1:]:
        table = table.split("\n|}")[0]
        day, hour, left = None, None, [0, 0]
        for row in re.split(r"^\|-.*$", table, flags=re.M)[1:]:
            cells = [c[1:].strip() for c in row.strip().split("\n") if c.startswith("|")]
            if len(cells) < 4 or "[[" not in cells[0] or "[[" not in cells[2]:
                continue
            rest = cells[4:]
            for i in (0, 1):  # the day, then the hour: its own cell unless a rowspan above still covers this row
                if left[i] > 0:
                    left[i] -= 1
                    continue
                cell = rest.pop(0) if rest else ""
                span = re.match(r'rowspan\s*=\s*"?(\d+)"?\s*\|\s*(.*)', cell)
                value = (span.group(2) if span else cell).strip()
                left[i] = int(span.group(1)) - 1 if span else 0
                if i == 0:
                    day = re.fullmatch(r"(\d{1,2}) de ([a-z]+)", value)
                else:
                    hour = re.fullmatch(r"(\d{1,2}):(\d\d)", value)
            if not (day and year) or day.group(2) not in _MESES:
                continue
            at = datetime(int(year.group(1)), _MESES[day.group(2)], int(day.group(1)), int(hour.group(1)) if hour else 0,
                          int(hour.group(2)) if hour else 0, tzinfo=_MEXICO)
            sc = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", re.sub(r"'''?", "", cells[1]).strip())
            out.append({"kickoff": int(at.timestamp()), "timed": bool(hour), "home": _side(league, cells[0]),
                        "away": _side(league, cells[2]), "score": (int(sc.group(1)), int(sc.group(2))) if sc else None})
    return out


_MON = {m: i + 1 for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"))}
OPENFOOTBALL_ZONES = {"gsl": ZoneInfo("Europe/Athens")}


def football_txt(text: str, league: str) -> list[dict]:
    """openfootball's « Football.TXT » (github.com/openfootball, public domain; scope, 22 Dec 2026): a day's line
    (« Sat Aug 22 2026 », then « Sun Aug 23 »: the year is written once and turns with January), then its games,
    « 20:00   Kalamata  2-3 (1-1)  Aris Thessaloniki » or « Kalamata   v   Panetolikos », the hour written once for
    the games that share it. The files are written by hand and seldom: the days of the rounds to come are those
    announced when the file was written, so every game is kept by its day only (a day more on each side)."""
    from .rugby import _side
    zone, out, ymd = OPENFOOTBALL_ZONES[league], [], None
    for line in text.splitlines():
        day = re.match(r"\s*(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s+([A-Z][a-z]{2})\s+(\d{1,2})(?:\s+(20\d\d))?\s*$", line)
        if day:
            month, year = _MON[day.group(1).lower()], int(day.group(3)) if day.group(3) else None
            if year is None and ymd:
                year = ymd[0] + (1 if month < ymd[1] else 0)
            ymd = (year, month, int(day.group(2))) if year else None
            continue
        game = re.match(r"\s+(?:\d{1,2}:\d\d\s+)?(\S.*?)\s{2,}(?:v|(\d+)-(\d+)(?:\s*\([^)]*\))*)\s{2,}(\S.*?)\s*$", line)
        if not game or not ymd or game.group(1).startswith("("):
            continue
        sc = (int(game.group(2)), int(game.group(3))) if game.group(2) else None
        out.append({"kickoff": int(datetime(*ymd, tzinfo=zone).timestamp()), "timed": False,
                    "home": _side(league, f"[[{game.group(1)}]]"), "away": _side(league, f"[[{game.group(4)}]]"), "score": sc})
    return out
