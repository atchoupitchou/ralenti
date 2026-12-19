"""MMA: the leagues' nights and their cards, read from Wikipedia as the tennis draws and the cups' ties are
(scope's perimetre/etudes/2026-12-18-mma.md: ufc.com forbids robots; the pages are CC BY-SA).

A league has a list of its nights (the UFC's « List of UFC events », the others' « 2026 in … »); a night's card
is on its own page (« UFC 335 ») or in a section of the year's page (« == Cage Warriors 200 == »), as a run of
{{MMAevent bout}} templates under {{MMAevent card|Main card}} headings. There is neither round nor club: the
night stands for the matchday, the bout's place on the card for the order (UX's validated mock-ups,
ux/maquettes/mma). A video joins a bout when its title names both fighters and it came out after the night,
less than DAYS_AFTER later; a video of the whole night (« Every Knockout & Submission From UFC 335 ») joins the
night itself.
"""
from __future__ import annotations

import json
import re
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

UA = "ralenti-crawler (+https://ralenti.app)"  # Wikipedia asks for a way to reach us

# league -> (the page listing its nights; {y}: the year, the words a title may call the league's nights by)
LEAGUES = {
    "ufc": "List of UFC events",
    "pfl": "{y} in Professional Fighters League",
    "oktagon": "{y} in Oktagon MMA",
    "cagewarriors": "{y} in Cage Warriors",
}
# A night's name in the titles when it is not Wikipedia's: « CW 216 Newcastle » for « Cage Warriors 216 ».
_ALIASES = {"cagewarriors": (("cage warriors", "cw"),)}

DAYS_BEFORE = 75   # as far back as the feed looks (build.HISTORY_DAYS)
DAYS_AHEAD = 60    # the nights to come: their cards are on the pages weeks before (the UFC's next numbered night is often six weeks away)
DAYS_AFTER = 21    # Oktagon posts a night's « FREE FIGHT » one by one for two weeks
HOURS_AFTER = 6    # a night is dated at noon UTC of its day (the pages give no hour); what comes out before 18:00 is a preview
FRESH = 4          # days around a night during which its own page is read every hour; else once a day

_MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october november december".split(), 1)}
_MON3 = {m[:3]: i for m, i in _MONTHS.items()}

# The weight classes, lightest first (their place sorts nothing: the card's order does).
WEIGHTS = ["atomweight", "strawweight", "flyweight", "bantamweight", "featherweight", "lightweight",
           "super lightweight", "welterweight", "super welterweight", "middleweight", "super middleweight",
           "light heavyweight", "cruiserweight", "heavyweight", "super heavyweight", "catchweight", "openweight"]


def wikitext(title: str) -> str:
    url = ("https://en.wikipedia.org/w/api.php?action=parse&prop=wikitext&format=json&formatversion=2&redirects=1"
           f"&page={urllib.parse.quote(title)}")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "error" in data:
        raise ValueError(f"{title}: {data['error'].get('info', 'no page')}")
    return data["parse"]["wikitext"]


def _plain(s: str) -> str:
    """A cell's text: comments, references, templates and markup out, a link's label kept."""
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"\{\{(?:flagicon|flag|flagcountry|nowrap\|)[^{}]*\}\}", "", s, flags=re.I)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"<[^>]+>", "", s).replace("&nbsp;", " ").replace("'''", "").replace("''", "")
    return re.sub(r"\s+", " ", s).strip()


def norm(text: str) -> str:
    """Lower case, no accents, letters and digits only: « Błażejewski » and « BLAZEJEWSKI » read the same."""
    text = text.translate(str.maketrans("łŁøØđĐıßæ", "lLoOdDisa"))
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def slug(name: str) -> str:
    return norm(name).replace(" ", "-")


def _date(cell: str) -> datetime | None:
    """« {{dts|2026|Dec|12}} », « {{start date|2026|12|12}} », « December 5, 2026 », « 5 December 2026 »."""
    m = re.search(r"\{\{\s*(?:dts|start date|start date and age)\s*\|(?:format=[^|]*\|)?\s*(\d{4})\s*\|\s*([A-Za-z]+|\d+)\s*\|\s*(\d+)", cell, re.I)
    if m:
        mon = int(m[2]) if m[2].isdigit() else _MON3.get(m[2][:3].lower())
        return datetime(int(m[1]), mon, int(m[3]), tzinfo=timezone.utc) if mon else None
    m = re.search(r"([A-Za-z]+) (\d{1,2}), (\d{4})", cell)
    if m and m[1].lower() in _MONTHS:
        return datetime(int(m[3]), _MONTHS[m[1].lower()], int(m[2]), tzinfo=timezone.utc)
    m = re.search(r"(\d{1,2}) ([A-Za-z]+) (\d{4})", cell)
    if m and m[2].lower() in _MONTHS:
        return datetime(int(m[3]), _MONTHS[m[2].lower()], int(m[1]), tzinfo=timezone.utc)
    return None


def nights(listing: str) -> list[dict]:
    """The nights of a list's tables: {"name", "page" (its own page, or None when it is a section of this one),
    "date"}. A night without a day yet (« {{dts|2027}} ») is left out."""
    out = []
    for row in re.split(r"\n\|-", listing):
        cells = [c.strip() for c in re.split(r"\n[|!]", "\n" + row.strip()) if c.strip()]
        for i, c in enumerate(cells):
            date = _date(c) if "{{dts" in c.lower() else None
            if date is None or i == 0:
                continue
            cell = re.sub(r"^[a-z]+=[^|\[]*\|", "", cells[i - 1]).strip()  # « align=center| »
            link = re.search(r"\[\[([^\]|]*)(?:\|([^\]]*))?\]\]", cell)
            name = _plain(cell)
            if not name or name.isdigit():
                break
            target = link[1].strip() if link else None
            out.append({"name": name, "page": None if not target or target.startswith("#") else target.split("#")[0],
                        "date": date, "anchor": target[1:] if target and target.startswith("#") else None})
            break
    return out


def section(page: str, name: str) -> str | None:
    """The text under « == name == » on a year's page, to the next heading of that level."""
    want = norm(name)
    heads = list(re.finditer(r"^==(?!=)\s*(.*?)\s*==\s*$", page, re.M))
    for i, h in enumerate(heads):
        got = norm(_plain(h[1]))
        # « Oktagon 96: Gogoladze vs. Ayari » is the list's « Oktagon 96: Gogoladze vs. Klinkhammer » once the
        # bill has changed: the numbered name is enough.
        head, want_head = norm(_plain(h[1]).partition(":")[0]), norm(name.partition(":")[0])
        if got == want or (head == want_head and re.search(r"\d", head)):
            return page[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(page)]
    return None


def _fields(body: str) -> list[str]:
    """A template's fields, split on the bars outside links and inner templates."""
    out, depth, cur = [], 0, ""
    i = 0
    while i < len(body):
        two = body[i:i + 2]
        if two in ("[[", "{{"):
            depth += 1
            cur += two
            i += 2
        elif two in ("]]", "}}"):
            depth -= 1
            cur += two
            i += 2
        elif body[i] == "|" and depth == 0:
            out.append(cur)
            cur = ""
            i += 1
        else:
            cur += body[i]
            i += 1
    return [*out, cur]


def _templates(text: str):
    """(name, fields) of each {{MMAevent …}} template, in the page's order."""
    for m in re.finditer(r"\{\{\s*MMAevent(?P<kind>[ a-z]*)", text, re.I):
        depth, i = 1, m.end()
        while i < len(text) and depth:
            if text.startswith("{{", i):
                depth, i = depth + 1, i + 2
            elif text.startswith("}}", i):
                depth, i = depth - 1, i + 2
            else:
                i += 1
        yield m["kind"].strip().lower(), [f.strip() for f in _fields(text[m.end():i - 2])][1:]


def _card(heading: str) -> str:
    h = heading.lower()
    return "early" if "early" in h else "prelim" if "prelim" in h else "main"


def weight(cell: str) -> tuple[str | None, bool]:
    """« Women's Strawweight » -> ("STRAWWEIGHT", True); « Catchweight (160 lb) » -> ("CATCHWEIGHT", False)."""
    text = norm(_plain(cell))
    women = bool(re.search(r"\bwomen s?\b", text))
    for w in sorted(WEIGHTS, key=len, reverse=True):
        if re.search(rf"\b{w}\b", text):
            return w.upper().replace(" ", "_"), women
    return None, women


def method(cell: str) -> str | None:
    """How a bout ended, as a code the pages put into words: KO, SUB, DEC_U, DEC_S, DEC_M, DRAW, NC, DQ."""
    t = norm(_plain(cell))
    if not t:
        return None
    if t.startswith("draw"):
        return "DRAW"
    if t.startswith("no contest") or t.startswith("nc"):
        return "NC"
    if "disqualification" in t or t.startswith("dq"):
        return "DQ"
    if "submission" in t and "technical decision" not in t:
        return "SUB"
    if "decision" in t:
        return "DEC_S" if "split" in t else "DEC_M" if "majority" in t else "DEC_U" if "unanimous" in t else "DEC"
    if "ko" in t.split() or "tko" in t.split() or "knockout" in t:
        return "KO"
    return "OTHER"


def _fighter(cell: str) -> tuple[str, bool]:
    """« [[Charles Oliveira]] (c) » -> ("Charles Oliveira", True): the name, and whether he held the belt."""
    name = _plain(cell)
    champ = bool(re.search(r"\((?:c|ic)\)", name, re.I))
    return re.sub(r"\s*\((?:c|ic|[^)]*champion[^)]*)\)", "", name, flags=re.I).strip(), champ


def card(text: str) -> list[dict]:
    """The bouts of a night, in the card's order (the main event first): {"a", "b" (the winner first once it is
    fought, as the page writes it), "weight", "women", "title", "card", "order", "result"}."""
    out, where = [], "main"
    for kind, f in _templates(text):
        if kind == "card":
            where = _card(f[0] if f else "")
        elif kind == "bout" and len(f) >= 4:
            (a, _), (b, _) = _fighter(f[1]), _fighter(f[3])
            if not a or not b or norm(a) in ("tba", "tbd") or norm(b) in ("tba", "tbd"):
                continue
            w, women = weight(f[0])
            notes = _plain(f[7]) if len(f) > 7 else ""
            # « For the UFC Lightweight Championship », « For the vacant/interim … »: a belt at stake; the
            # symbolic « BMF » title is none, nor a tournament's final.
            title = bool(re.search(r"\bfor the\b.*\bchampionship\b", notes, re.I)) and "symbolic" not in notes.lower()
            how = method(f[4]) if len(f) > 4 else None
            bout = {"a": a, "b": b, "weight": w, "women": women, "title": title, "card": where, "order": len(out) + 1}
            if how:
                rnd = re.sub(r"\D", "", f[5]) if len(f) > 5 else ""
                bout["result"] = {"won": 0 if norm(f[2]).startswith("def") else None, "how": how,
                                  "text": _plain(f[4]), **({"round": int(rnd)} if rnd else {}),
                                  **({"time": _plain(f[6])} if len(f) > 6 and re.fullmatch(r"\d+:\d\d", _plain(f[6])) else {})}
            out.append(bout)
    return out


def short(name: str) -> str:
    """The night's name without its bill: « UFC 335: Oliveira vs. Lopes » -> « UFC 335 »; « UFC Fight Night:
    Adesanya vs. Kopylov » keeps its bill, the only thing that tells it from the others."""
    head, _, bill = name.partition(":")
    head = re.sub(r"\s*\(\d{4}\)$", "", head.strip())
    return name.strip() if norm(head) in ("ufc fight night", "ufc on espn", "ufc on abc") and bill else head


def surname(name: str) -> str:
    """The name a card shows: « Charles Oliveira » -> « Oliveira », « Costello van Steenis » -> « van Steenis »."""
    words = [w for w in name.split() if norm(w) not in ("jr", "sr", "ii", "iii")]
    if len(words) < 2:
        return name
    k = len(words) - 1
    while k > 1 and words[k - 1].lower() in ("van", "von", "de", "da", "dos", "del", "der", "di", "al", "el", "st"):
        k -= 1
    return " ".join(words[k:])


def pages(league: str, now: datetime) -> list[str]:
    """The list pages to read: the year's, and its neighbour's near a new year."""
    title = LEAGUES[league]
    if "{y}" not in title:
        return [title]
    years = sorted({(now - timedelta(days=DAYS_BEFORE)).year, now.year, (now + timedelta(days=DAYS_AHEAD)).year})
    return [title.format(y=y) for y in years]


def _cached(db, title: str, ts: int, max_age: int, fetch=wikitext) -> str | None:
    """A night's own page, kept between runs (mma_pages): the UFC's ten nights of the feed are not read again
    every hour, only those around today."""
    try:
        db.execute("CREATE TABLE IF NOT EXISTS mma_pages (title TEXT PRIMARY KEY, fetched INTEGER, text TEXT)")
        row = db.execute("SELECT fetched, text FROM mma_pages WHERE title=?", (title,)).fetchone()
    except Exception:
        row = None
    if row and ts - row[0] < max_age:
        return row[1]
    try:
        text = fetch(title)
    except Exception:
        return row[1] if row else None  # no page yet (a red link), or Wikipedia out of reach: the last reading
    try:
        db.execute("INSERT OR REPLACE INTO mma_pages VALUES (?,?,?)", (title, ts, text))
    except Exception:
        pass
    return text


def games(db, league: str, now: datetime, fetch=wikitext) -> list[tuple]:
    """The bouts of the league's nights around today, in the shape of the other schedules: (id, kickoff, None,
    None, [fighter], [fighter], status, None, None, details). The kickoff is the night's day at noon UTC (the pages
    give no hour); details: the night, the bout's place on its card, its weight class, its result. One more row per
    night, without fighters, holds the night itself (the videos of the whole night join it)."""
    ts = int(now.timestamp())
    lo, hi = now - timedelta(days=DAYS_BEFORE + DAYS_AFTER), now + timedelta(days=DAYS_AHEAD)
    out, seen = [], set()
    old = {}
    try:
        for i, d in db.execute("SELECT id, details FROM ext_matches WHERE league=?", (league,)):
            old[i] = json.loads(d) if d else {}
    except Exception:
        pass
    for title in pages(league, now):
        try:
            listing = fetch(title)
        except ValueError:
            continue  # next year's page is not written yet
        for n in nights(listing):
            if not lo <= n["date"] <= hi or (n["name"], n["date"]) in seen:
                continue
            seen.add((n["name"], n["date"]))
            text = section(listing, n["anchor"] or n["name"])
            if text is None and n["page"]:
                near = abs((n["date"] - now).days) <= FRESH
                text = _cached(db, n["page"], ts, 3600 if near else 86400, fetch)
            bouts = card(text or "")
            name = short(n["name"])
            eid = f"{n['date']:%Y%m%d}-{slug(name)}"
            # Noon UTC: the same day on every clock from Los Angeles to Tokyo (the apps show the day alone).
            kickoff = int(n["date"].timestamp()) + 12 * 3600
            night = {"name": name, "full": n["name"], "bouts": len(bouts)}
            m = re.search(r"\|\s*venue\s*=\s*([^\n]*)\n(?:.*\n)*?\|\s*city\s*=\s*([^\n]*)", text or "")
            if m:
                night["venue"], night["city"] = _plain(m[1]), _plain(m[2])
            out.append((eid, kickoff, None, None, [None], [None], None, None, None, {"night": night}))
            for b in bouts:
                d = {"night": {"name": name, "id": eid}, "order": b["order"], "card": b["card"]}
                for k in ("weight", "result"):
                    if b.get(k):
                        d[k] = b[k]
                if b["women"]:
                    d["women"] = True
                if b["title"]:
                    d["title"] = True
                bid = f"{eid}-{'-'.join(sorted((slug(b['a']), slug(b['b']))))}"
                # The bill's order (UX, 19 Dec 2026): once fought, the page writes the winner first, which would
                # give the result away. The night's name for its main event (« Adesanya vs. Kopylov »), else the
                # card as it was announced, read before the night and kept; never the results' order.
                bill = old.get(f"{league}:{bid}", {}).get("bill")
                sides = [norm(s).split() for s in re.split(r"\bvs\.?\s", n["name"].partition(":")[2])]
                if b["order"] == 1 and len(sides) == 2 and all(sides):
                    first = [x for x in (b["a"], b["b"]) if sides[0][-1] in norm(x).split()]
                    if len(first) == 1:
                        bill = [first[0], b["b"] if first[0] == b["a"] else b["a"]]
                if "result" not in b:
                    bill = bill or [b["a"], b["b"]]
                if bill and sorted(bill) == sorted((b["a"], b["b"])):
                    d["bill"] = bill
                out.append((bid, kickoff, None, None, [b["a"]], [b["b"]], "FINISHED" if "result" in b else None,
                            None, None, d))
    if not out:
        raise ValueError(f"{league}: no night read from the pages")
    return out


# --- a video's bout ---

def _near(a: str, b: str) -> bool:
    """One letter apart: « Hero » for « Haro »."""
    if len(a) != len(b):
        a, b = sorted((a, b), key=len)
        return len(b) - len(a) == 1 and any(b[:i] + b[i + 1:] == a for i in range(len(b)))
    return sum(x != y for x, y in zip(a, b)) == 1


def _named(fighter: str, words: list[str], loose: bool = False) -> bool:
    """A title names a fighter by his surname (« PEŇÁZ vs. FIGUEROA ») or his whole name, whatever the order
    (« Song Yadong »). loose: his first name, and a surname one letter from his (« Miguel Hero » for « Miguel
    Haro »), tried only when the title names his opponent."""
    name = [w for w in norm(fighter).split() if w not in ("jr", "sr", "ii", "iii")]
    if not name:
        return False
    if name[-1] in words or (len(name) > 1 and all(w in words for w in name)):
        return True
    return (loose and len(name) > 1 and len(name[-1]) >= 4 and name[0] in words
            and any(w[0] == name[-1][0] and _near(w, name[-1]) for w in words if len(w) >= 3))


def index(db) -> dict[str, dict]:
    """league -> {"bouts": [(kickoff, id, a, b, details)], "nights": [(kickoff, id, details)]}."""
    out: dict[str, dict] = {}
    try:
        rows = db.execute("SELECT id, league, kickoff, home_name, away_name, details FROM ext_matches WHERE league IN (%s)"
                          % ",".join("?" * len(LEAGUES)), list(LEAGUES)).fetchall()
    except Exception:  # no table yet
        return out
    for i, lg, kickoff, a, b, details in rows:
        d = json.loads(details) if details else {}
        box = out.setdefault(lg, {"bouts": [], "nights": []})
        if a and b:
            box["bouts"].append((kickoff, i, a, b, d))
        else:
            box["nights"].append((kickoff, i, d))
    return out


def night_words(league: str, name: str) -> list[list[str]]:
    """The ways a title may name a night, each a run of words: « ufc 335 », « cw 216 »; for a night known by its
    bill alone (« UFC Fight Night: Adesanya vs. Kopylov »), the two surnames."""
    head, _, bill = name.partition(":")
    ways = []
    if bill and norm(head) in ("ufc fight night", "ufc on espn", "ufc on abc"):
        sides = [norm(s).split() for s in re.split(r"\bvs\.?\s", bill)]
        if len(sides) == 2 and all(sides):
            ways.append(["*", sides[0][-1], sides[1][-1]])
        return ways
    words = norm(head).split()
    ways.append(words)
    for long, brief in _ALIASES.get(league, ()):
        if norm(head).startswith(long + " "):
            ways.append(brief.split() + norm(head)[len(long):].split())
    return ways


def _has_run(words: list[str], run: list[str]) -> bool:
    if run and run[0] == "*":  # the words in any place
        return all(w in words for w in run[1:])
    n = len(run)
    return any(words[i:i + n] == run for i in range(len(words) - n + 1))


def _latest(fits: list) -> tuple | None:
    if not fits:
        return None
    kickoff, i, d, pair = max(fits, key=lambda x: x[:2])
    return i, kickoff, d, pair


def resolve(box: dict, league: str, title: str, published: int, whole_night: bool) -> tuple[str, int, dict, tuple | None] | None:
    """The bout a video shows: (id, kickoff, details, (a, b) in the title's order), or for a video of the whole
    night (id, kickoff, details, None). Among the nights begun before the video and less than DAYS_AFTER
    before; two bouts fit (a rematch): the latest."""
    words = norm(title).split()
    year = {int(y) for y in re.findall(r"\b(20\d\d)\b", title)}
    fits = []
    if not whole_night:
        for kickoff, i, a, b, d in box.get("bouts", ()):
            if not HOURS_AFTER * 3600 <= published - kickoff <= DAYS_AFTER * 86400:
                continue
            if (_named(a, words) and _named(b, words, True)) or (_named(b, words) and _named(a, words, True)):
                first = min((words.index(w) for w in norm(a).split() if w in words), default=0)
                second = min((words.index(w) for w in norm(b).split() if w in words), default=0)
                fits.append((kickoff, i, d, (a, b) if first <= second else (b, a)))
        # Two bouts of one night in a title (« Lopes éteint Oliveira, Pereira fracasse Pavlovich »): a talk show
        # or a recap that says no « best of », not a bout's video.
        if len({(f[2]["night"]["id"], f[1]) for f in fits}) > 1 and len({f[2]["night"]["id"] for f in fits}) == 1:
            return None
        return _latest(fits)
    for kickoff, i, d in box.get("nights", ()):
        if not HOURS_AFTER * 3600 <= published - kickoff <= DAYS_AFTER * 86400:
            continue
        if year and datetime.fromtimestamp(kickoff, timezone.utc).year not in year:
            continue  # « PFL Lyon 2025: Nemkov vs. Ferreira | Full Event », posted again a year later
        if any(_has_run(words, run) for run in night_words(league, d["night"].get("full") or d["night"]["name"])):
            fits.append((kickoff, i, d, None))
    return _latest(fits)
