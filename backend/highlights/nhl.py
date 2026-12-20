"""The NHL's games, scores and standings, from English Wikipedia (the user, 20 Dec 2026: « Wikipédia », over a paid
API; the NHL's own sites are closed to us by its terms, see schedules.py).

- Each team's season page (« 2026–27 Montreal Canadiens season »), section « Schedule and results », « Regular
  season »: one row a game — its date (the Eastern date, no hour), the visitors, the home team, the score, « OT » or
  « SO », the team's record after it. The 32 pages are written by hand, in four shapes (read 20 Dec 2026):
    . the table's head as {{Game log section start|…|Game|Date|Visitor|Score|Home|OT|…}} or as a plain « ! # !! Date
      !! Visitor !! … » line;
    . the two teams as « Visitor | Score | Home » (27 pages, the score in that order) or as « Opponent | Score »
      (Tampa Bay, Philadelphia, Colorado, Carolina, the Rangers: « @ » before the opponent away from home, the
      page's own team's score first);
    . columns that come and go (Location, Venue, Arena, Logo, Attendance; Points or Pts): read by their name.
  A game not played yet has its row, without a score.
- Each game is on two pages: `reconcile` makes one game of the two rows and lists what they disagree on. A score only
  one page has yet is kept (details "seen": 1); a score the two pages give differently is left out.
- The standings: « Template:2026–27 NHL standings », which the league's season page and the team pages show (the
  four divisions' tables: wins, losses, overtime losses, regulation wins, goals).

One request an hour asks the 33 pages' revision numbers; a second one brings the text of those that changed since
the last reading, all at once (a team's page changes when it has played: about half of them a day). Each team's
rows stay in `meta` (nhl_page:<KEY>), so a page that did not change is never read again. With maxlag, as Wikipedia
asks of bots: a busy server answers with an error, and the next run asks again.

The games go to ext_matches (schedules.fetch) in the NBA's shape — status, score_home, score_away, and in details
the day, "ot", both records — and the standings to meta (nhl_standings). Nothing of this goes to the feed, which
carries no score: build.py only takes the home team and the day from here.
"""
from __future__ import annotations

import json
import logging
import re
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

log = logging.getLogger(__name__)

UA = "ralenti-crawler (+https://ralenti.app)"  # Wikipedia asks for a way to reach us
API = "https://en.wikipedia.org/w/api.php"
EVERY = 3600
MIN_ROWS = 41  # half a season: a page read with fewer has changed its shape, and the rows read before stay
# The teams' names as their season pages spell them (each title checked through the API, 20 Dec 2026).
PAGES = {
    "ANA": "Anaheim Ducks", "BOS": "Boston Bruins", "BUF": "Buffalo Sabres", "CGY": "Calgary Flames",
    "CAR": "Carolina Hurricanes", "CHI": "Chicago Blackhawks", "COL": "Colorado Avalanche",
    "CBJ": "Columbus Blue Jackets", "DAL": "Dallas Stars", "DET": "Detroit Red Wings", "EDM": "Edmonton Oilers",
    "FLA": "Florida Panthers", "LAK": "Los Angeles Kings", "MIN": "Minnesota Wild", "MTL": "Montreal Canadiens",
    "NSH": "Nashville Predators", "NJD": "New Jersey Devils", "NYI": "New York Islanders", "NYR": "New York Rangers",
    "OTT": "Ottawa Senators", "PHI": "Philadelphia Flyers", "PIT": "Pittsburgh Penguins", "SJS": "San Jose Sharks",
    "SEA": "Seattle Kraken", "STL": "St. Louis Blues", "TBL": "Tampa Bay Lightning", "TOR": "Toronto Maple Leafs",
    "UTA": "Utah Mammoth", "VAN": "Vancouver Canucks", "VGK": "Vegas Golden Knights", "WSH": "Washington Capitals",
    "WPG": "Winnipeg Jets",
}
DIVISIONS = {"Atlantic": "E", "Metropolitan": "E", "Central": "W", "Pacific": "W"}
_EASTERN = ZoneInfo("America/New_York")
_MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october november december".split(), 1)}


def _plain_name(name: str) -> str:
    return re.sub(r"[^a-z ]", "", name.lower().replace("é", "e")).strip()


# A team as a row names it without a link: the city (« Winnipeg », « St. Louis »), the full name (« Boston Bruins »),
# the nickname, and New York's and Los Angeles's short forms (« NY Islanders », « New York Rangers », « LA Kings »).
_NAMES: dict[str, str] = {}
for _k, _n in PAGES.items():
    _words = _n.split()
    _nick = " ".join(_words[-2:]) if _k in ("CBJ", "DET", "TOR", "VGK") else _words[-1]
    _city = _n[: -len(_nick)].strip()
    for _spell in (_n, _nick, _k):
        _NAMES[_plain_name(_spell)] = _k
    if _city not in ("New York", "Los Angeles"):
        _NAMES[_plain_name(_city)] = _k
    else:
        _NAMES[_plain_name(f"{'NY' if _k[0] == 'N' else 'LA'} {_nick}")] = _k
_NAMES.update({"los angeles": "LAK", "la": "LAK", "montreal": "MTL", "saint louis": "STL", "utah hockey club": "UTA",
               "tampa": "TBL", "ny islanders": "NYI", "ny rangers": "NYR", "nyi": "NYI", "nyr": "NYR",
               "colombus": "CBJ"})  # sic, on San Jose's page
_NAMES.pop("new york", None)


def season(now: datetime) -> int:
    """The year a season starts in: its pages are there in July, its games from the end of September to June."""
    return now.year if now.month >= 7 else now.year - 1


def title(key: str, year: int) -> str:
    return f"{year}–{str(year + 1)[2:]} {PAGES[key]} season"


def standings_title(year: int) -> str:
    return f"Template:{year}–{str(year + 1)[2:]} NHL standings"


# ---------- reading Wikipedia ----------

def _api(params: dict) -> dict:
    q = urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2, "maxlag": 5, **params})
    req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if "error" in data:  # « maxlag »: the servers are behind, the next run asks again
        raise ValueError(f"wikipedia: {data['error'].get('code')}: {str(data['error'].get('info'))[:120]}")
    return data


def revisions(titles: list[str]) -> dict[str, int]:
    """Each page's current revision number, in one request (50 titles at most); a missing page is left out."""
    data = _api({"titles": "|".join(titles), "prop": "revisions", "rvprop": "ids"})
    return {p["title"]: p["revisions"][0]["revid"] for p in data["query"]["pages"] if p.get("revisions")}


def contents(titles: list[str]) -> dict[str, tuple[int, str]]:
    """Each page's revision number and wikitext: one request, and another while the answer says it was cut."""
    out: dict[str, tuple[int, str]] = {}
    more: dict = {}
    for _ in range(8):
        data = _api({"titles": "|".join(titles), "prop": "revisions", "rvprop": "ids|content", "rvslots": "main", **more})
        for p in data["query"]["pages"]:
            rev = (p.get("revisions") or [None])[0]
            if rev and "content" in (rev.get("slots") or {}).get("main", {}):
                out[p["title"]] = (rev["revid"], rev["slots"]["main"]["content"])
        more = data.get("continue") or {}
        if not more:
            break
        time.sleep(1)
    return out


# ---------- a team's page ----------

_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_REF_RE = re.compile(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref\s*>", re.S | re.I)
_TEMPLATE_RE = re.compile(r"\{\{[^{}]*\}\}")
_LINK_RE = re.compile(r"\[\[([^\]|]*)(?:\|([^\]]*))?\]\]")
_HEADING_RE = re.compile(r"^(={2,})\s*(.*?)\s*=+\s*$", re.M)
_MARK_RE = re.compile(r"\{\{\s*game-(won|win|lost|loss|otl)", re.I)
_DATE_RE = re.compile(r"\b(" + "|".join(_MONTHS) + r")\s+(\d{1,2})\b", re.I)
_SCORE_RE = re.compile(r"(\d{1,2})\s*[–\-−]\s*(\d{1,2})")
_RECORD_RE = re.compile(r"(\d{1,2})\s*[–\-−]\s*(\d{1,2})\s*[–\-−]\s*(\d{1,2})")
_SEASON_LINK_RE = re.compile(r"^\d{4}[–\-]\d{2} (.+?) season$")
_FULL_NAMES = {name: key for key, name in PAGES.items()}


def regular_season(wikitext: str) -> str | None:
    """The text under « Regular season » inside « Schedule… » (Buffalo's page has another « Regular season », a
    paragraph of its season's story, before it)."""
    heads = list(_HEADING_RE.finditer(wikitext))
    inside = None
    for i, h in enumerate(heads):
        level, name = len(h.group(1)), h.group(2).lower()
        if name.startswith("schedule") or name.startswith("game log"):
            inside = level
        elif inside and level <= inside:
            inside = None
        elif inside and name.startswith("regular season"):
            end = next((n.start() for n in heads[i + 1:] if len(n.group(1)) <= level), len(wikitext))
            return wikitext[h.end():end]
    return None


def _strip_templates(s: str) -> str:
    while True:
        t = _TEMPLATE_RE.sub("", s)
        if t == s:
            return s
        s = t


def _team(cell: str) -> str | None:
    """The team a cell names: by its link to the team's season page, else by its words."""
    for target, _label in _LINK_RE.findall(cell):
        m = _SEASON_LINK_RE.match(target.strip().replace("_", " "))
        if m and m.group(1) in _FULL_NAMES:
            return _FULL_NAMES[m.group(1)]
    text = _LINK_RE.sub(lambda m: m.group(2) or m.group(1), cell)
    return _NAMES.get(_plain_name(re.sub(r"\(.*?\)|<[^>]*>|'{2,}", "", text)))


def _header(line: str) -> list[str] | None:
    """The columns' names, lowered, from a table's head in either shape; None if the line is no such head."""
    if line.startswith("!"):
        if "colspan" in line:
            return None
        cols = [re.sub(r"^[^|]*\|", "", c) if "|" in c and "[[" not in c else c for c in line.lstrip("!").split("!!")]
    else:
        m = re.match(r"\{\{\s*game log section start\s*\|(.*)", line, re.I)
        if not m:
            return None
        cols = [c for c in m.group(1).rstrip("} ").split("|") if "=" not in c and c.strip()]
    cols = [_strip_templates(c).strip().lower() for c in cols]
    return cols if "date" in cols and "score" in cols else None


def parse_team(wikitext: str, team: str, year: int) -> tuple[list[dict], list[str]]:
    """A team's page -> its regular season's rows, and what could not be read.

    A row: {"day": "20261218", "opp": key, "home": whether the page's team is at home, "gf", "ga": the team's goals
    and its opponent's (absent before the game), "ot": "OT" or "SO", "rec": [wins, losses, overtime losses] after
    the game}."""
    section = regular_season(wikitext)
    if section is None:
        return [], ["no « Regular season » under « Schedule »"]
    section = _REF_RE.sub("", _COMMENT_RE.sub("", section))
    rows: list[dict] = []
    problems: list[str] = []
    cols: list[str] | None = None
    mark, cells = None, None

    def flush():
        nonlocal cells
        if cells and cols:
            row = _row(cells, cols, mark, team, year, problems)
            if row:
                rows.append(row)
        cells = None

    for line in section.split("\n"):
        line = line.strip()
        head = _header(line)
        if head:
            flush()
            cols = head
        elif line.startswith("|-") or line.startswith("|}") or line.startswith("{|") or line.startswith("{{"):
            flush()
            if line.startswith("|-"):
                m = _MARK_RE.search(line)
                mark, cells = (m.group(1).lower() if m else None), []
        elif line.startswith("!"):
            flush()
        elif line.startswith("|") and cells is not None:
            cells += [c.strip() for c in line[1:].split("||")]
    flush()
    seen: dict[tuple, dict] = {}
    for r in rows:  # a row written twice
        if (r["day"], r["opp"]) in seen:
            problems.append(f"{r['day']} {r['opp']}: two rows")
        seen[(r["day"], r["opp"])] = r
    return list(seen.values()), problems


def _row(cells: list[str], cols: list[str], mark: str | None, team: str, year: int, problems: list[str]) -> dict | None:
    cells = [re.sub(r'^(?:\w+="[^"]*"\s*)+\|', "", c).strip() for c in cells]  # « style="…" | text »
    if len(cells) < 4 or "colspan" in cells[0]:
        return None  # the legend, an empty line
    f = dict(zip(cols, cells))
    d = _DATE_RE.search(_strip_templates(f.get("date", "")))
    if not d:
        return None
    month, dom = _MONTHS[d.group(1).lower()], int(d.group(2))
    try:
        day = date(year if month >= 7 else year + 1, month, dom)
    except ValueError:
        problems.append(f"« {f.get('date')} »: no such day")
        return None
    where = f"{day:%Y%m%d}"
    score = _SCORE_RE.search(_strip_templates(f.get("score", "")))
    if "opponent" in f:
        cell = f["opponent"]
        away = re.match(r"\s*(?:@|at\b)", cell)
        opp, home = _team(cell[away.end():] if away else cell), not away
        gf, ga = (int(score.group(1)), int(score.group(2))) if score else (None, None)
    else:
        visitor, host = _team(f.get("visitor", "")), _team(f.get("home", ""))
        if team not in (visitor, host) or visitor == host or None in (visitor, host):
            problems.append(f"{where}: « {f.get('visitor')} » at « {f.get('home')} »: teams not read")
            return None
        opp, home = (visitor, True) if host == team else (host, False)
        gf = ga = None
        if score:
            v, h = int(score.group(1)), int(score.group(2))
            gf, ga = (h, v) if home else (v, h)
    if opp is None or opp == team:
        problems.append(f"{where}: « {f.get('opponent')} »: team not read")
        return None
    row: dict = {"day": where, "opp": opp, "home": home}
    if gf is None:
        return row
    if gf == ga:
        problems.append(f"{where} {opp}: a {gf}–{ga} score")
        return row
    if mark and (gf > ga) != (mark in ("won", "win")):
        problems.append(f"{where} {opp}: {gf}–{ga} marked « {mark} »")
    row["gf"], row["ga"] = gf, ga
    ot = re.sub(r"[^A-Z0-9]", "", _strip_templates(f.get("ot", "")).upper())
    if re.fullmatch(r"\d?OT|SO", ot):
        row["ot"] = ot
    elif ot:
        problems.append(f"{where} {opp}: OT column « {f.get('ot')} »")
    rec = _RECORD_RE.search(_strip_templates(f.get("record", "")))
    if rec:
        row["rec"] = [int(x) for x in rec.groups()]
    return row


# ---------- one game from two pages ----------

def reconcile(by_team: dict[str, list[dict]]) -> tuple[list[dict], list[str]]:
    """Every team's rows -> the games, each once, and what the two pages of a game disagree on.

    A game: {"day", "home", "away", "score": [home, away] or None, "ot", "rec": [home's, away's] (None for a page
    without it), "seen": how many pages give the score (0 to 2)}. The rules, when the two rows differ:
    - only one has the score yet (the other page is late): the score is kept;
    - two different scores: reported, and no score;
    - two different home teams: reported; at home is the team whose page counts too few home games without this
      one (each team plays half its games at home);
    - only one says « OT » or « SO »: kept (the column is the one most often forgotten), and reported;
    - a game on one page only: kept as that page has it, and reported (the other page has another date, or lacks it);
      two such rows of the same two teams a day apart are one game, filed on the home team's page's day."""
    claims: dict[tuple, dict[str, dict]] = {}
    for team, rows in by_team.items():
        for r in rows:
            claims.setdefault((r["day"], frozenset((team, r["opp"]))), {})[team] = r
    issues: list[str] = []
    surplus = {t: sum(r["home"] for r in rows) - len(rows) / 2 for t, rows in by_team.items()}
    # Two lone rows of the same teams a day apart: one game, two dates.
    lone = sorted(k for k, v in claims.items() if len(v) == 1)
    for k in lone:
        if k not in claims or len(claims[k]) != 1:
            continue
        nxt = (f"{datetime.strptime(k[0], '%Y%m%d') + timedelta(days=1):%Y%m%d}", k[1])
        if nxt in claims and len(claims[nxt]) == 1 and set(claims[nxt]) != set(claims[k]):
            a, b = claims.pop(k), claims.pop(nxt)
            (ta, ra), (tb, rb) = next(iter(a.items())), next(iter(b.items()))
            keep = k if ra["home"] else nxt
            issues.append(f"{'-'.join(sorted(k[1]))}: {ta}'s page says {k[0]}, {tb}'s {nxt[0]}")
            claims[keep] = {ta: {**ra, "day": keep[0]}, tb: {**rb, "day": keep[0]}}
    games = []
    for (day, pair), rows in sorted(claims.items(), key=lambda kv: (kv[0][0], sorted(kv[0][1]))):
        name = f"{day} {'-'.join(sorted(pair))}"
        if len(rows) == 1:
            issues.append(f"{name}: on {next(iter(rows))}'s page only")
        homes = {(t if r["home"] else r["opp"]) for t, r in rows.items()}
        if len(homes) == 1:
            home = homes.pop()
        else:
            issues.append(f"{name}: each page gives another home team")
            home = min(sorted(pair), key=lambda t: surplus.get(t, 0))
        away = next(t for t in pair if t != home)
        scores = {t: ((r["gf"], r["ga"]) if (t == home) else (r["ga"], r["gf"])) for t, r in rows.items() if "gf" in r}
        score = None
        if len(set(scores.values())) > 1:
            issues.append(f"{name}: " + ", ".join(f"{t}'s page says {s[0]}–{s[1]}" for t, s in sorted(scores.items())))
        elif scores:
            score = list(next(iter(scores.values())))
        g: dict = {"day": day, "home": home, "away": away, "score": score, "seen": len(scores) if score else 0}
        if score:
            ots = {t: r.get("ot") for t, r in rows.items() if "gf" in r}
            said = sorted({o for o in ots.values() if o})
            if len(said) > 1 or (said and len(ots) == 2 and None in ots.values()):
                issues.append(f"{name}: OT column: " + ", ".join(f"{t}: {o or '—'}" for t, o in sorted(ots.items())))
            if said:
                g["ot"] = said[-1] if len(said) == 1 else None
                if g["ot"] is None:
                    del g["ot"]
            g["rec"] = [rows.get(t, {}).get("rec") if "gf" in rows.get(t, {}) else None for t in (home, away)]
        games.append(g)
    return games, issues


# ---------- the standings ----------

def parse_standings(wikitext: str) -> dict:
    """The template's four divisions -> {"updated": "2026-12-18", "E": {"Atlantic": [row…], …}, "W": {…}}, the
    rows in the page's order (the league's): [key, wins, losses, overtime losses, points, games played, regulation
    wins, goals for, goals against] — the NBA's (key, wins, losses) first (docs/site/nba.py)."""
    out: dict = {"E": {}, "W": {}}
    starts = [(m.start(), m.group(1)) for m in re.finditer(r"^\|\s*([A-Za-z ]+?)\s*=\s*\{\{#invoke", wikitext, re.M)]
    for i, (pos, name) in enumerate(starts):
        if name not in DIVISIONS:
            continue
        block = wikitext[pos:starts[i + 1][0] if i + 1 < len(starts) else len(wikitext)]
        up = re.search(r"\|\s*update\s*=\s*([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", block)
        if up and up.group(1).lower() in _MONTHS:
            day = f"{int(up.group(3)):04d}-{_MONTHS[up.group(1).lower()]:02d}-{int(up.group(2)):02d}"
            out["updated"] = max(out.get("updated", ""), day)
        order = sorted((int(n), k) for n, k in re.findall(r"\|\s*team(\d+)\s*=\s*([A-Z]{3})\b", block))
        rows = []
        for _, key in order:
            val = lambda field: int(m.group(1)) if (m := re.search(rf"\|\s*{field}_{key}\s*=\s*(\d+)", block)) else None
            w, l, otl = val("win"), val("loss"), val("OTloss")
            if key not in PAGES or None in (w, l, otl):
                raise ValueError(f"standings: {name}: {key} not read")
            rows.append([key, w, l, otl, 2 * w + otl, w + l + otl, val("tiebr"), val("gf"), val("ga")])
        out[DIVISIONS[name]][name] = rows
    teams = [r[0] for conf in ("E", "W") for rows in out[conf].values() for r in rows]
    if sorted(teams) != sorted(PAGES):
        raise ValueError(f"standings: {len(teams)} teams read in {sum(len(out[c]) for c in 'EW')} divisions")
    return out


# ---------- the job (schedules.fetch) ----------

def _cached(db, key: str) -> dict:
    row = db.execute("SELECT v FROM meta WHERE k=?", (f"nhl_page:{key}",)).fetchone()
    try:
        return json.loads(row[0]) if row else {}
    except ValueError:
        return {}


def noon(day: str) -> int:
    """ext_matches wants a time: noon in New York on the page's day (details "timed": false, as the cups')."""
    return int(datetime(int(day[:4]), int(day[4:6]), int(day[6:]), 12, tzinfo=_EASTERN).timestamp())


def games(db, now: datetime) -> list[tuple]:
    """The season's games in the shape of the other schedules: (id, noon of the day, None, None, [home], [away],
    status, score home, score away, details). Reads Wikipedia for the pages that changed only."""
    year = season(now)
    titles = {title(k, year): k for k in PAGES}
    table = standings_title(year)
    revs = revisions([*titles, table])
    cache = {k: _cached(db, k) for k in (*PAGES, "standings")}
    stale = [t for t, k in ((*titles.items(), (table, "standings"))) if t in revs and cache[k].get("rev") != revs[t]]
    missing = sorted(t for t in (*titles, table) if t not in revs)
    if missing:
        log.warning("nhl: no page « %s »", " », « ".join(missing))
    if stale:
        time.sleep(1)
        for t, (rev, text) in contents(stale).items():
            if t == table:
                try:
                    cache["standings"] = {"rev": rev, "table": parse_standings(text)}
                    db.execute("INSERT OR REPLACE INTO meta VALUES ('nhl_standings', ?)", (json.dumps(
                        {**cache["standings"]["table"], "read": int(now.timestamp())}, separators=(",", ":")),))
                except ValueError as exc:  # the games do without
                    log.warning("nhl %s", exc)
                    continue
            else:
                key = titles[t]
                rows, problems = parse_team(text, key, year)
                for p in problems[:5]:
                    log.warning("nhl %s: %s", key, p)
                if len(rows) < MIN_ROWS:
                    log.warning("nhl %s: %d rows read from its page, kept as it was", key, len(rows))
                    continue
                cache[key] = {"rev": rev, "rows": rows}
            db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"nhl_page:{titles.get(t, 'standings')}", json.dumps(
                cache[titles.get(t, "standings")], separators=(",", ":"))))
    by_team = {k: cache[k]["rows"] for k in PAGES if cache[k].get("rows")}
    if not by_team:
        raise ValueError("nhl: no team page read")
    found, issues = reconcile(by_team)
    today = f"{now.astimezone(_EASTERN):%Y%m%d}"
    past = [i for i in issues if i[:8] <= today or not i[:8].isdigit()]
    if past:  # the days to come are of no use yet
        log.warning("nhl: %d disagreements between two pages: %s", len(past), "; ".join(past[:8]))
    out = []
    for g in found:
        d: dict = {"timed": False, "day": f"{g['day'][:4]}-{g['day'][4:6]}-{g['day'][6:]}"}
        status = sh = sa = None
        if g["score"]:
            status, (sh, sa) = "FINISHED", g["score"]
            d["seen"] = g["seen"]
            if g.get("ot"):
                d["ot"] = g["ot"]
            if any(g["rec"]):
                d["rec"] = g["rec"]
        out.append((f"{g['day']}-{g['away']}-{g['home']}", noon(g["day"]), None, None, [g["home"], PAGES[g["home"]]],
                    [g["away"], PAGES[g["away"]]], status, sh, sa, d))
    return out


# ---------- for the feed (build.py): the home team and the day of a game made from a title ----------

def index(db) -> dict[frozenset, list[tuple[str, str]]]:
    """Both teams -> [(day "20261218", home team)], from the games stored; empty before the first reading."""
    out: dict[frozenset, list[tuple[str, str]]] = {}
    try:
        rows = db.execute("SELECT id, home_key, away_key FROM ext_matches WHERE league='nhl'").fetchall()
    except Exception:
        return out
    for i, home, away in rows:
        out.setdefault(frozenset((home, away)), []).append((i.split(":", 1)[-1][:8], home))
    return out


def game_of(days: dict, teams, day: str) -> tuple[str, str] | None:
    """The pages' game of a title's two teams and day: (day, home team). The same day, else the only game of the
    two a day before or after (a title dated by the evening it was posted)."""
    found = days.get(frozenset(teams)) or []
    same = [g for g in found if g[0] == day]
    if same:
        return same[0]
    try:
        d = datetime.strptime(day, "%Y%m%d")
    except ValueError:
        return None
    near = [g for g in found if g[0] in (f"{d - timedelta(days=1):%Y%m%d}", f"{d + timedelta(days=1):%Y%m%d}")]
    return near[0] if len(near) == 1 else None
