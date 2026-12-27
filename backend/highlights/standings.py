"""Standings for the competition pages, from English Wikipedia's tables (scope's study, perimetre/etudes/
2026-12-22-sources-classements.md; the user, 22 Dec 2026: « b : le bloc en dessous de la journée affichée »).

A league's table is a `{{#invoke:Sports table}}` block, on the season's page or in its own template. Most of them
hold the games' scores and let Wikipedia's module order the clubs (points, goal difference, head-to-head, points
taken away): the order is never worked out here, nor from our own scores. The block is sent back to Wikipedia to
be drawn (one more call) and the rows are read in what it draws; the zones' colours and the day the table was
brought up to date (`update`) are read in the block itself.

Wikimedia's API guidelines ask for an identified User-Agent and for the licence to follow the content: the pages
write « Source: Wikipedia (CC BY-SA) » with a link to the table.
"""
from __future__ import annotations

import html
import json
import re
import urllib.parse
import urllib.request
import logging
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

from .rugby import UA, wikitext

# league -> the page or template that holds its table (scope's study of 22 Dec 2026), for the season begun in 2026
TABLES = {
    2026: {
        "epl": "2026–27 Premier League",
        "laliga": "Template:2026–27 La Liga table",
        "seriea": "2026–27 Serie A",
        "bundesliga": "Template:2026–27 Bundesliga table",
        "ligue1": "Template:2026–27 Ligue 1 table",
        "ucl": "Template:2026–27 UEFA Champions League league phase table",
        "uel": "2026–27 UEFA Europa League league phase",
        "uecl": "2026–27 UEFA Conference League league phase",
        "thaileague": "Template:2026–27 Thai League 1 table",
        "vleague": "Template:2026–27 V.League 1 table",
        "idsl": "Template:2026–27 Super League (Indonesia)",
        "proleague": "2026–27 Belgian Pro League",
        "gsl": "2026–27 Super League Greece",
        "championship": "2026–27 EFL Championship",
        "scotprem": "2026–27 Scottish Premiership",
    },
}
# What a zone of the table stands for, from the keys Wikipedia's editors give the rows (CLLS, EL, REL…): ours are
# few, so that the pages can name them in their fifteen languages. A key that fits none shows no colour.
ZONES = (
    (r"^(?:C1|CL)(?!.*(?:Q|PO))|^CLLS|^CLGS|^R16$|^KO$", "ucl"),
    (r"^(?:C1|CL).*(?:Q|PO)", "uclq"),
    (r"^(?:C2|EL)", "uel"),
    (r"^(?:C3|ECL|UECL|COL)", "uecl"),
    (r"^KOPO|^PO$|^KPO", "playoff"),
    (r"^(?:RPO|REP|RELPO|RP)", "relplayoff"),
    (r"^(?:REL|R\d?$|ELIM|OUT)", "out"),
    (r"^(?:CH|TOP|CPO|TPO|PO\d|POC|CHPO)", "top"),
)
# Wikipedia's names that our aliases do not hold (forge's test build, 22 Dec 2026)
NAMES = {("thaileague", "Port"): "POR", ("vleague", "Cong An Ho Chi Minh City"): "CAS", ("vleague", "Haiphong"): "HPH"}
LEAGUE_PHASE = {"ucl", "uel", "uecl"}  # 1 to 8 go through, 9 to 24 play off, 25 to 36 are out
EVERY = 86400  # each table once a day: two calls a league (the page, then its drawing)
log = logging.getLogger(__name__)
_MONTHS = {m: i + 1 for i, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august",
                                           "september", "october", "november", "december"))}


def block(text: str) -> str | None:
    """The first Sports table of a page, braces balanced."""
    start = text.find("{{#invoke:Sports table")
    if start < 0:
        return None
    depth, i = 0, start
    while i < len(text) - 1:
        two = text[i:i + 2]
        if two == "{{":
            depth, i = depth + 1, i + 2
        elif two == "}}":
            depth, i = depth - 1, i + 2
            if depth == 0:
                return text[start:i]
        else:
            i += 1
    return None


def draw(source: str) -> str:
    """Wikipedia's own drawing of a table (its module orders the clubs)."""
    data = urllib.parse.urlencode({"action": "parse", "format": "json", "formatversion": 2, "prop": "text",
                                   "contentmodel": "wikitext", "disablelimitreport": 1, "text": source}).encode()
    req = urllib.request.Request("https://en.wikipedia.org/w/api.php", data=data, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["parse"]["text"]


def _plain(cell: str) -> str:
    cell = re.sub(r"<sup.*?</sup>|<style.*?</style>", "", cell, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", cell)).replace("\xa0", " ").strip()


def _int(text: str) -> int | None:
    m = re.fullmatch(r"([+−–-]?)(\d+)", text.strip())
    return (-int(m.group(2)) if m.group(1) in ("−", "–", "-") else int(m.group(2))) if m else None


def rows(drawn: str) -> list[dict]:
    """The table's lines in Wikipedia's order: name, played, won, drawn, lost, for, against, points."""
    out = []
    head: list[str] = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", drawn, flags=re.S):
        cells = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", tr, flags=re.S)
        texts = [_plain(c[2]) for c in cells]
        if not head:
            if "Pts" in texts and "Pld" in texts:
                head = texts
            continue
        if len(texts) < len(head) - 1 or _int(texts[0]) is None:  # the qualification cell spans several lines
            continue
        line = dict(zip(head, texts))
        link = re.search(r'<a [^>]*title="([^"]+)"', cells[1][2])
        got = {k: _int(line.get(src, "")) for k, src in (("pld", "Pld"), ("w", "W"), ("d", "D"), ("l", "L"),
                                                          ("gf", "GF"), ("ga", "GA"), ("pts", "Pts"))}
        if got["pld"] is None or got["pts"] is None:
            continue
        name = re.sub(r"\s*\((?:[A-Z], ?)*[A-Z]\)\s*$", "", line.get("Team", texts[1]))  # « Club (C) », « (R) »
        out.append({"pos": _int(texts[0]), "name": name, "page": html.unescape(link.group(1)) if link else None, **got})
    return out


def zone(key: str) -> str | None:
    return next((ours for pattern, ours in ZONES if re.search(pattern, key)), None)


def zones(source: str) -> dict[int, str]:
    """position -> our zone, from the block's « resultN = KEY »."""
    return {int(n): z for n, key in re.findall(r"\|\s*result(\d+)\s*=\s*([A-Za-z0-9]+)", source) if (z := zone(key))}


def updated(source: str) -> str | None:
    """The day the editors last brought the table up to date (« update = 13 December 2026 ») as 2026-12-13;
    None for « complete » or a date that cannot be read."""
    m = re.search(r"\|\s*update\s*=\s*(\d{1,2}) ([A-Za-z]+) (20\d\d)", source)
    if not m or m.group(2).lower() not in _MONTHS:
        return None
    return f"{int(m.group(3)):04d}-{_MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"


def read(league: str, page: str, get=None, render=None) -> dict | None:
    """One league's table: {"page", "updated", "rows": [{pos, key, name, pld, w, d, l, gf, ga, pts, zone}]}."""
    from .matches import team_key
    source = block((get or wikitext)("en", page))
    if not source:
        return None
    table, where = rows((render or draw)(source)), zones(source)
    if len(table) < 4:
        return None
    for r in table:
        r["key"] = (NAMES.get((league, r["name"])) or team_key(league, {"name": r["name"]})
                    or (r["page"] and team_key(league, {"name": r["page"]})))
        r.pop("page")
        if league in LEAGUE_PHASE:  # the three zones of UEFA's league phase, by the rank alone
            r["zone"] = "top" if r["pos"] <= 8 else "playoff" if r["pos"] <= 24 else "out"
        elif r["pos"] in where:
            r["zone"] = where[r["pos"]]
    return {"page": page, "updated": updated(source), "complete": bool(re.search(r"\|\s*update\s*=\s*complete", source)),
            "rows": table}


def fetch(db: sqlite3.Connection, now: int | None = None, get=None, render=None) -> int:
    """Each league's table once a day, kept in meta (« standings:<league> »). A table that cannot be read keeps
    the one of the day before; the pages show its own date. Returns the tables read."""
    now = now or int(time.time())
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    at = datetime.fromtimestamp(now, timezone.utc)
    done = 0
    for league, page in TABLES.get(at.year if at.month >= 7 else at.year - 1, {}).items():
        last = db.execute("SELECT v FROM meta WHERE k=?", (f"standings_fetched:{league}",)).fetchone()
        if last and now - int(last[0]) < EVERY:
            continue
        # Told before the call: a refusal is not asked again before tomorrow
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"standings_fetched:{league}", str(now)))
        db.commit()
        try:
            table = read(league, page, get, render)
        except Exception as exc:  # one table never stops the others, nor the run
            log.warning("standings %s: %s: %s", league, type(exc).__name__, exc)
            continue
        if not table:
            log.warning("standings %s: no table read on « %s »", league, page)
            continue
        table["read"] = now
        db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"standings:{league}", json.dumps(table, ensure_ascii=False)))
        db.commit()
        done += 1
    return done


def write(db: sqlite3.Connection, out_dir: Path) -> int:
    """standings.json beside the match pages' data, for docs/site/matches.py: {league: table}. Apart from the
    feed, which the apps read and which stays as it is."""
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    tables = {k.split(":", 1)[1]: json.loads(v) for k, v in db.execute("SELECT k, v FROM meta WHERE k LIKE 'standings:%'")}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "standings.json").write_text(json.dumps(tables, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return len(tables)
