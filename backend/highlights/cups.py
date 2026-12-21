"""The national cups of the big five, the DFB-Pokal among them (the user, 19 Dec 2026): their rounds, ties, scores, shoot-outs, dates and
each club's division, read from Wikipedia's season pages as the tennis draws are (scope's sheet,
perimetre/methodes/fiches/coupes.md). football-data.org's free plan has none of them.

A cup's clubs come from every division: the ones of our leagues keep their keys ("epl:LIV", as in the UEFA
cups), the others are "club:<name as Wikipedia shows it>" and have no alias, badge or page.
"""
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

UA = "ralenti-crawler (+https://ralenti.app)"  # Wikipedia asks for a way to reach us

# key: (wiki, the page's title with {a} and {b} for the season's years, the country's league, its time zone)
CUPS = {
    "facup": ("en", "{a}–{b2} FA Cup", "epl", "Europe/London"),
    "carabao": ("en", "{a}–{b2} EFL Cup", "epl", "Europe/London"),
    "copadelrey": ("en", "{a}–{b2} Copa del Rey", "laliga", "Europe/Madrid"),
    "coppaitalia": ("en", "{a}–{b2} Coppa Italia", "seriea", "Europe/Rome"),
    "cdf": ("fr", "Coupe de France de football {a}-{b}", "ligue1", "Europe/Paris"),
    # The German page (scope's sheet): the English one has no division, and its bold is not the club through.
    "pokal": ("de", "DFB-Pokal {a}/{b2}", "bundesliga", "Europe/Berlin"),
}
# A division's level, as the English pages give it after each club « (3) », to the short name the pages show.
TIERS = {
    "epl": {1: "PL", 2: "Champ.", 3: "L1", 4: "L2", 5: "NL"},
    "laliga": {1: "LaLiga", 2: "LaLiga 2", 3: "1ª RFEF", 4: "2ª RFEF", 5: "3ª RFEF"},
    "seriea": {1: "Serie A", 2: "Serie B", 3: "Serie C"},
    "bundesliga": {1: "BL", 2: "2. BL", 3: "3. Liga", 4: "RL", 5: "OL", 6: "VL"},
    # 2026-27 (the English page's own words): Ligue 3, then N1 (47 clubs), N2 (82), the regional leagues R1 to R3
    # (« the eighth tier (Régional 3) »), the departmental ones below.
    "ligue1": {1: "L1", 2: "L2", 3: "L3", 4: "N1", 5: "N2", 6: "R1", 7: "R2", 8: "R3", 9: "D1", 10: "D2", 11: "D3"},
}
# The French page writes the division itself: its level, to tell an upset.
FR_LEVELS = {"L1": 1, "L2": 2, "L3": 3, "N1": 4, "N2": 5, "R1": 6, "R2": 7, "R3": 8, "D1": 9, "D2": 10, "D3": 11}

_ROUNDS = [  # a heading, lowered -> the stage; the first that fits
    (r"^(?:the )?finale?$", "FINAL"),
    (r"^halbfinale$", "SEMI_FINALS"), (r"^viertelfinale$", "QUARTER_FINALS"), (r"^achtelfinale$", "LAST_16"),
    (r"^2\. (?:haupt)?runde$", "LAST_32"), (r"^1\. (?:haupt)?runde$", "LAST_64"),
    (r"^(?:semi-?finals?|demi-finales?)$", "SEMI_FINALS"),
    (r"^(?:quarter-?finals?|quarts de finale)$", "QUARTER_FINALS"),
    (r"^(?:round of 16|huitièmes de finale)$", "LAST_16"),
    (r"^(?:round of 32|seizièmes de finale)$", "LAST_32"),
    (r"^(?:round of 64|trente-deuxièmes de finale)$", "LAST_64"),
    (r"^preliminary round$", "PRELIMINARY"),
    (r"^(first|second|third|fourth|fifth|sixth) round(?: proper)?$", None),
    (r"^round (\d+)$", None),
    (r"^(\w+) tour$", None),
]
_ORDINALS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "septième": 7, "huitième": 8}
# The numbered rounds that are a round of 64, 32 or 16 in their cup.
_NAMED = {("facup", 3): "LAST_64", ("facup", 4): "LAST_32", ("facup", 5): "LAST_16",
          ("carabao", 3): "LAST_32", ("carabao", 4): "LAST_16"}
_TZ = {"GMT": 0, "UTC": 0, "WET": 0, "BST": 1, "WEST": 1, "CET": 1, "CEST": 2}
_MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october november december".split(), 1)}
_MOIS = {m: i for i, m in enumerate(
    "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(), 1)}


def season(now: datetime) -> int:
    """The year a season starts in: July to June."""
    return now.year if now.month >= 7 else now.year - 1


def page(cup: str, now: datetime) -> tuple[str, str]:
    wiki, title, _, _ = CUPS[cup]
    a = season(now)
    return wiki, title.format(a=a, b=a + 1, b2=str(a + 1)[2:])


def fetch(cup: str, now: datetime) -> str:
    wiki, title = page(cup, now)
    url = (f"https://{wiki}.wikipedia.org/w/api.php?action=parse&prop=wikitext&format=json&formatversion=2&redirects=1"
           f"&page={urllib.parse.quote(title)}")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "error" in data:
        raise ValueError(f"{title}: {data['error'].get('info', 'no page')}")
    return data["parse"]["wikitext"]


def _templates(text: str, name: str):
    """(position, {field: value}) for each {{name…}} of the text; nested templates and links stay in the values."""
    for m in re.finditer(r"\{\{\s*" + name + r"[^|{}]*\|", text, re.I):
        depth, i, parts, start = 2, m.end(), [], m.end()
        link = 0
        while i < len(text) and depth > 0:
            two = text[i:i + 2]
            if two == "{{":
                depth += 2; i += 2
            elif two == "}}":
                depth -= 2; i += 2
            elif two == "[[":
                link += 1; i += 2
            elif two == "]]":
                link = max(0, link - 1); i += 2
            else:
                if text[i] == "|" and depth == 2 and link == 0:
                    parts.append(text[start:i]); start = i + 1
                i += 1
        parts.append(text[start:i - 2])
        fields = {}
        n = 0
        for p in parts:
            k, sep, v = p.partition("=")
            if sep and re.fullmatch(r"[\w .\-]+", k.strip()):
                fields[k.strip().lower()] = v.strip()
            else:  # a field without a name takes the next number (« {{OneLegResult|6=…|[[Club]] (V)|4=… »)
                n += 1
                fields.setdefault(str(n), p.strip())
        yield m.start(), fields


def _plain(s: str) -> str:
    """A cell's text: no reference, link, bold, flag or note."""
    s = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"\{\{\s*(?:nowrap|nobr)\s*\|([^{}]*)\}\}", r"\1", s, flags=re.I)
    # The French page's link to a club without its article yet: « {{Lien|trad=CO Les Ulis|fr=Club Omnisports des
    # Ulis|texte=CO Les Ulis}} » reads « CO Les Ulis » (texte, else fr, else its first field).
    def lien(m: re.Match) -> str:
        f = [x.strip() for x in m.group(1).split("|")]
        named = dict(x.split("=", 1) for x in f if "=" in x)
        return named.get("texte") or named.get("fr") or next((x for x in f if "=" not in x), "")
    s = re.sub(r"\{\{\s*lien\s*\|([^{}]*)\}\}", lien, s, flags=re.I)
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", s)
    s = re.sub(r"'{2,}", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


def _club(cell: str, cup: str) -> dict | None:
    """{"name", "tier" (the division's short name), "level", "won"} of a team cell; None when it is empty.
    A tie not decided yet keeps its text (« Lens or Nice », « Winner of Match 41 ») under "open"."""
    if not _plain(cell):
        return None
    won = bool(re.match(r"\s*'''", cell)) or cell.rstrip().endswith("'''")
    text = _plain(cell)
    country = CUPS[cup][2]
    tier = level = None
    # The mark follows the club, or comes before it on the right-hand side of a French tie: « (3) AS Cannes », which
    # the feed, /web and the page's address carried as the club's name until 21 Dec 2026 (UX's round).
    m = re.search(r"\s*\(([^()]*)\)\s*$", text) or re.match(r"\s*\((\d|[A-Z]{1,2}\d)\)\s*(?=\S)", text)
    if m and " or " not in text and " ou " not in text:
        mark = m.group(1).strip()
        if mark in _ROMAN:  # the German page: « (III) »
            mark = str(_ROMAN[mark])
        if mark.isdigit():
            level = int(mark)
            tier = TIERS[country].get(level)
        elif mark in FR_LEVELS or re.fullmatch(r"[A-Z]{1,2}\d", mark):
            tier, level = mark, FR_LEVELS.get(mark)
        text = (text[:m.start()] + text[m.end():]).strip()
    if re.search(r"\b(?:or|ou)\b|^(?:winners?|vainqueur|loser)\b|\bmatch \d+\b", text, re.I):
        # « Lens (1) or Nice (1) »: the names without their levels
        return {"open": re.sub(r"\s*\((?:\d+|[A-Z]{1,2}\d)\)", "", text)}
    return {"name": text, "tier": tier, "level": level, "won": won}


_ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7}


def _score(s: str) -> tuple[int, int] | None:
    m = re.search(r"(\d+)\s*[–\-−:]\s*(\d+)", _plain(s or ""))
    return (int(m.group(1)), int(m.group(2))) if m else None


def _kickoff(f: dict, cup: str) -> tuple[int, bool] | None:
    """(epoch seconds, whether the hour is known). A range of days (« 5–7 January 2027 ») is its first day."""
    zone = ZoneInfo(CUPS[cup][3])
    if CUPS[cup][0] == "de":  # « Fr., 21.08.2026, 18:00 Uhr »; « 02./03.02.2027 » while the day is not set
        text = _plain(f.get("6", ""))
        d = re.search(r"(\d{1,2})\.(?:/\d{1,2}\.)?\s*(\d{1,2})\.\s*(\d{4})", text)
        if not d:
            return None
        t = re.search(r"(\d{1,2}):(\d{2})", text[d.end():])
        try:
            return (int(datetime(int(d.group(3)), int(d.group(2)), int(d.group(1)), int(t.group(1)) if t else 12,
                                 int(t.group(2)) if t else 0, tzinfo=zone).timestamp()), bool(t))
        except ValueError:
            return None
    raw = f.get("date", "")
    d = re.search(r"\{\{\s*[Dd]ate(?:\s+sport)?\s*\|\s*(\d+)\s*\|\s*([^|}]+?)\s*\|\s*(\d{4})", raw)
    if d:
        mo = d.group(2).strip().lower()
        day, month, year = int(d.group(1)), int(mo) if mo.isdigit() else _MOIS.get(mo), int(d.group(3))
    else:
        text = _plain(raw).lower()
        d = re.search(r"(\d{1,2})(?:er)?(?:\s*[–\-]\s*\d{1,2})?\s+([a-zéû]+)\s+(\d{4})", text)
        if not d:
            return None
        day, year = int(d.group(1)), int(d.group(3))
        month = _MONTHS.get(d.group(2)) or _MOIS.get(d.group(2))
    if not month:
        return None
    time = _plain(f.get("time") or f.get("heure") or "")
    t = re.search(r"(\d{1,2})\s*[:h]\s*(\d{2})", time)
    if not t:
        return int(datetime(year, month, day, 12, 0, tzinfo=zone).timestamp()), False
    hh, mm = int(t.group(1)), int(t.group(2))
    off = re.search(r"\b(GMT|UTC|WET|BST|WEST|CET|CEST)\b(?:\s*([+\-−]\d{1,2}))?", time)
    if off and off.group(2):  # « UTC-4 », an overseas tie
        tz = timezone(timedelta(hours=int(off.group(2).replace("−", "-"))))
    elif off and off.group(1) != "UTC":
        tz = timezone(timedelta(hours=_TZ[off.group(1)]))
    else:
        tz = zone
    try:
        return int(datetime(year, month, day, hh, mm, tzinfo=tz).timestamp()), True
    except ValueError:
        return None


def _stage(cup: str, heading: str) -> str | None:
    h = _plain(heading).lower().strip()
    for rx, stage in _ROUNDS:
        m = re.match(rx, h)
        if not m:
            continue
        if stage:
            return stage
        n = m.group(1)
        n = int(n) if n.isdigit() else _ORDINALS.get(n)
        return _NAMED.get((cup, n)) or (f"ROUND_{n}" if n else None)
    return None


def slug(name: str) -> str:
    import unicodedata
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def parse(wikitext: str, cup: str, year: int) -> list[dict]:
    """Every tie of the page: {"id", "stage", "leg", "kickoff", "timed", "home", "away" (see _club), "score",
    "pens", "aet"}. A tie whose clubs are not both known keeps "open" sides and no id of its own clubs."""
    fr, de = CUPS[cup][0] == "fr", CUPS[cup][0] == "de"
    heads = [(m.start(), len(m.group(1)), m.group(2)) for m in re.finditer(r"^(={2,6})\s*(.*?)\s*=+\s*$", wikitext, re.M)]
    games, seen = [], {}
    for pos, f in _templates(wikitext, "Feuille de match" if fr else "OneLegResult" if de else r"Football ?box"):
        stack: dict[int, str] = {}
        for hp, lvl, title in heads:
            if hp > pos:
                break
            stack = {k: v for k, v in stack.items() if k < lvl}
            stack[lvl] = title
        titles = [stack[k] for k in sorted(stack, reverse=True)]  # the deepest first
        if f.get("titre"):  # the French final: « titre = Finale »
            titles.insert(0, f["titre"])
        stage = next((s for s in map(lambda t: _stage(cup, t), titles) if s), None)
        if not stage:
            continue
        leg = next((n for t in titles for n, w in ((1, "first leg"), (2, "second leg"), (1, "match aller"), (2, "match retour"))
                    if _plain(t).lower() == w), None)
        home = _club(f.get("équipe 1" if fr else "1" if de else "team1", ""), cup)
        away = _club(f.get("équipe 2" if fr else "4" if de else "team2", ""), cup)
        when = _kickoff(f, cup)
        if not when or not home or not away:
            if not (home or away):
                continue  # an empty box kept for later (the final's)
            when = when or (0, False)
        score = _score(f.get("score", ""))
        pens = _score(f.get("score tab" if fr else "penaltyscore", ""))
        aet = bool(f.get("aet")) or bool(re.search(r"a\.e\.t|a\.p\.", f.get("score", ""), re.I)) or bool(pens)
        if de:  # « 1:1 n. V. (1:1, 0:0)<br /><small>(4:5 i. E.)</small> »: the score first, the shoot-out before « i. E. »
            res = _plain(f.get("3", "").replace("&nbsp;", " "))
            score = _score(res)
            m = re.search(r"(\d+):(\d+)\s*i\.\s*E\.", res)
            pens = (int(m.group(1)), int(m.group(2))) if m else None
            aet = bool(re.search(r"n\.\s*V\.", res)) or bool(pens)
        # A side written on the page with neither a club nor a text (a box half filled in): « ? », as an empty one
        names = [(x.get("name") or x.get("open") if x else None) or "?" for x in (home, away)]
        gid = f"{year}-{stage}-{slug(names[0])}-{slug(names[1])}" + (f"-{leg}" if leg else "")
        if gid in seen:  # a replay, or the box written twice: the later one
            games[seen[gid]] = None
        seen[gid] = len(games)
        games.append({"id": gid, "stage": stage, "leg": leg, "kickoff": when[0], "timed": when[1],
                      "home": home, "away": away, "score": score, "pens": pens, "aet": aet})
    games = [g for g in games if g]
    # A semi-final played twice by the same clubs is a tie over two legs, whatever the headings say: the second
    # leg carries the first one's score, seen from its own home side (« first »).
    seen_pair: dict = {}
    for g in sorted(games, key=lambda g: g["kickoff"]):
        if g["stage"] != "SEMI_FINALS":
            continue
        names = [x.get("name") or x.get("open") for x in (g["home"], g["away"])]
        k = frozenset(names)
        if k in seen_pair and len(k) == 2:
            prev = seen_pair[k]
            prev["leg"], g["leg"] = 1, 2
            if prev["score"]:
                g["first"] = prev["score"][::-1]
        else:
            seen_pair[k] = g
    return games


# --- the clubs: our keys for those of our leagues, the page's name for the others ---

_ORG = {"fc", "cf", "afc", "ac", "as", "us", "sc", "ud", "cd", "sd", "rc", "ca", "rcd", "ssc", "sco", "ogc", "aj", "ea",
        "fcf", "es", "so", "usl", "club", "football", "foot", "calcio", "de", "du", "le", "la", "stade", "olympique"}
# Words too common to name a club alone (« Real », « City »): they count only next to the other club's name.
_GENERIC = {"real", "sporting", "athletic", "atletico", "racing", "union", "city", "united", "town", "rovers", "county",
            "albion", "wanderers", "athletic", "club", "deportivo", "sociedad", "saint", "stade", "paris", "inter",
            "rayo", "villa", "nord", "sud", "porto", "west", "east", "north", "south", "new", "port", "milan"}


def _norm(text: str) -> str:
    from .classify import normalize
    return " ".join(normalize(text).split())


def key(cup: str, name: str) -> str:
    """« Wolverhampton Wanderers » -> "epl:WOL"; a club of no league of ours -> "club:<name>"."""
    from .teams import TEAMS
    country = CUPS[cup][2]
    n = _norm(name)
    words = [w for w in n.split() if not w.isdigit()]  # « Stade brestois 29 »
    # The whole name first, then without its legal form, over every club before the next form: « Paris FC » is
    # Paris FC, and only a bare « Paris » is PSG (the user, 21 Dec 2026: Paris FC – Sochaux was filed under PSG)
    forms = [n, " ".join(words), " ".join(w for w in words if w not in ("fc", "cf", "afc", "ac", "sc")),
             " ".join(w for w in words if w not in _ORG)]
    for form in forms:
        for k, (club, aliases) in TEAMS[country].items() if form else ():
            if form in {_norm(a) for a in (club, *aliases)}:
                return f"{country}:{k}"
    # « Clermont Foot 63 », « FC Versailles 78 », « FC Rouen 1899 »: the name without its number (UX)
    words = name.split()
    while len(words) > 1 and words[-1].isdigit():  # a number at the end only: « TSV 1860 München » keeps its own
        words.pop()
    return "club:" + " ".join(words)


# What a short name drops (UX, 19 Dec 2026: « Versailles », « Magdeburg », « 1860 München », as we write « Köln » and
# « Bayern »): the club's legal form before or after its place, never a word of the name itself (« Stade bordelais »,
# « Red Star », « Rot-Weiss Essen »).
_FORMS = {"fc", "cf", "afc", "ac", "as", "us", "sc", "ca", "co", "es", "ud", "cd", "sd", "ss", "sv", "tsv", "ssv", "msv", "vfb",
          "vfl", "vsg", "spvgg", "sg", "fsv", "1.", "foot", "football", "calcio"}
_SHORT: dict[str, str] = {}


def short_name(name: str) -> str:
    """« FC Versailles » -> « Versailles », « 1. FC Magdeburg » -> « Magdeburg », « TSV 1860 München » -> « 1860 München »;
    the whole name when the short one would be a club of our leagues (« Paris FC », not « Paris »), a common word
    (« Racing CF ») or too short to tell."""
    if name in _SHORT:
        return _SHORT[name]
    from .teams import TEAMS
    words = name.split()
    while len(words) > 1 and words[0].lower() in _FORMS:
        words.pop(0)
    while len(words) > 1 and words[-1].lower() in _FORMS:
        words.pop()
    short = " ".join(words)
    n = _norm(short)
    taken = any(n in {_norm(a) for a in (nm, *aliases)} for lg in {c[2] for c in CUPS.values()} for nm, aliases in TEAMS[lg].values())  # the cups' countries' leagues
    if taken or n in _GENERIC or len(n) < 4 or short.isdigit():
        short = name
    _SHORT[name] = short
    return short


def spellings(club_key: str, name: str) -> tuple[set[str], set[str]]:
    """(strong, weak) ways a title may write a club: its aliases or the page's name, with and without « FC »;
    weak ones are a long name's first or last word, good only beside the other club."""
    from .teams import TEAMS
    strong, weak = set(), set()
    if not club_key.startswith("club:"):
        lg, k = club_key.split(":", 1)
        strong |= {_norm(a) for a in TEAMS[lg][k][1]}
        # « Paris » for Paris FC: its town alone is PSG's name, so it counts only beside the other club
        for a in strong:
            town = " ".join(w for w in a.split() if w not in _ORG)
            if town != a and len(town) >= 4:
                weak.add(town)
    n = _norm(name)
    words = [w for w in n.split() if w not in _ORG and not w.isdigit()]
    for s in (n, " ".join(words)):
        if len(s) >= 4 and s not in _GENERIC:
            strong.add(s)
    if len(words) > 1:
        weak |= {w for w in (words[0], words[-1]) if len(w) >= 5 and w not in _GENERIC}
    return strong, weak - strong


def index(db) -> dict[str, list[tuple]]:
    """cup -> [(kickoff, home key, away key, home spellings, away spellings)] of the ties whose clubs are known."""
    out: dict[str, list[tuple]] = {}
    try:
        rows = db.execute("SELECT league, kickoff, home_key, away_key, home_name, away_name, stage FROM ext_matches "
                          "WHERE league IN (%s) AND home_key IS NOT NULL AND away_key IS NOT NULL"
                          % ",".join("?" * len(CUPS)), list(CUPS)).fetchall()
    except Exception:  # no table yet
        return out
    for lg, kickoff, hk, ak, hn, an, stage in rows:
        # The rounds before the round of 64 (the validated mock-ups: « à partir de l'entrée des clubs de
        # première division »): a tie only when one of its clubs is in our leagues, not Guiseley – Notts County.
        if early(stage) and hk.startswith("club:") and ak.startswith("club:"):
            continue
        out.setdefault(lg, []).append((kickoff, hk, ak, spellings(hk, hn or ""), spellings(ak, an or "")))
    return out


def doubles(db) -> list[dict]:
    """A club written into two ties of one round of a cup, against different clubs: it cannot be, so one of the two
    is another club under its name (« Paris FC » filed as PSG, 20 Dec 2026). For index.json and the run's log."""
    try:
        rows = db.execute("SELECT league, stage, home_key, away_key, home_name, away_name FROM ext_matches "
                          "WHERE league IN (%s) AND home_key IS NOT NULL AND away_key IS NOT NULL AND stage IS NOT NULL"
                          % ",".join("?" * len(CUPS)), list(CUPS)).fetchall()
    except Exception:  # no table yet
        return []
    seen: dict[tuple, dict[str, str]] = {}
    for lg, stage, hk, ak, hn, an in rows:
        for mine, other, name in ((hk, ak, hn), (ak, hk, an)):
            seen.setdefault((lg, stage, mine), {})[other] = name or ""
    return [{"cup": lg, "round": stage, "club": k, "written": sorted(set(v.values()))}
            for (lg, stage, k), v in sorted(seen.items()) if len(v) > 1]


def early(stage: str | None) -> bool:
    return bool(stage) and (stage == "PRELIMINARY" or stage.startswith("ROUND_"))


DAYS_AFTER = 7  # as the other competitions' fixtures (build.INDEX_DAYS)
_LEAGUE_CLUBS: dict[str, dict[str, set[str]]] = {}


def league_clubs(cup: str) -> dict[str, set[str]]:
    """Each club of the cup's country in our tables, with the ways a title writes it."""
    from .teams import TEAMS
    country = CUPS[cup][2]
    if country not in _LEAGUE_CLUBS:
        _LEAGUE_CLUBS[country] = {f"{country}:{k}": {_norm(a) for a in al} for k, (_, al) in TEAMS[country].items()}
    return _LEAGUE_CLUBS[country]


def resolve(ties: list[tuple], title: str, published: int, both: bool = False, cup: str = "") -> tuple[str, str] | None:
    """The tie a video shows, as (home key, away key): played before the video and less than a week before, and
    named by both clubs, or by one written in full when no other tie fits as well (« EXPLOIT de BAYONNE »).
    both: the title does not name the cup (the EFL's channel): one club is not enough."""
    t = f" {_norm(title)} "

    def has(words: set[str]) -> bool:
        return any(f" {w} " in t for w in words)

    best: list[tuple] = []
    for kickoff, hk, ak, (hs, hw), (as_, aw) in ties:
        if not -6 * 3600 <= published - kickoff <= DAYS_AFTER * 86400:
            continue
        h, a = has(hs), has(as_)
        score = 2 * (h + a) + ((not h and has(hw)) + (not a and has(aw)) if h or a else 0)
        if not h and not a and has(hw) and has(aw):
            score = 3  # both by half a name, each beside the other: « Sochaux RENVERSE et ÉLIMINE Paris » (Paris FC)
        if h and a or score == 3 or (not both and (h or a)):
            best.append((score, kickoff, hk, ak, hs | hw | as_ | aw))
    if not best:
        return None
    top = max(b[0] for b in best)
    fits = {(hk, ak) for s, _, hk, ak, _ in best if s == top}
    if len({frozenset(f) for f in fits}) > 1:  # two ties fit as well: the title does not say which
        return None
    _, _, hk, ak, own = max((b for b in best if b[0] == top), key=lambda b: b[:4])  # two legs: the latest begun
    if top < 4 and cup:
        # One club only: not when the title names another club of the country, which is not in this tie
        # (« VILLARREAL CF 3 - 1 REAL SOCIEDAD », a league game whose description speaks of the cup).
        for k, words in league_clubs(cup).items():
            if k not in (hk, ak) and has(words - own):  # « Paris » is PSG's name and half of Paris FC's
                return None
    return hk, ak


# --- the schedule: schedules.fetch stores these in ext_matches ---

STABLE = 3600  # a score is kept once two readings an hour apart agree (the pages are written by hand)


def games(db, cup: str, now: datetime) -> list[tuple]:
    """The page's ties in the shape of the other schedules: (id, kickoff, None, stage, [home], [away], status,
    score home, score away, details). details: the divisions, the shoot-out, the leg, who went through, and
    for a tie not decided yet the text of its sides."""
    year = season(now)
    ties = parse(fetch(cup, now), cup, year)
    if not ties:
        raise ValueError(f"{cup}: no tie read from the page")
    ts = int(now.timestamp())
    old = {}
    try:
        for i, d in db.execute("SELECT id, details FROM ext_matches WHERE league=?", (cup,)):
            old[i] = json.loads(d) if d else {}
    except Exception:
        pass
    out = []
    for g in ties:
        sides = (g["home"], g["away"])
        d: dict = {"timed": g["timed"]}
        if g["leg"]:
            d["leg"] = g["leg"]
        if any("open" in s for s in sides):
            d["open"] = [s.get("open") or s.get("name") for s in sides]
        else:
            d["tiers"] = [s["tier"] for s in sides]
            d["levels"] = [s["level"] for s in sides]
        status = sh = sa = None
        if g["score"] and "open" not in d:
            cand = [*g["score"], *(g["pens"] or ())]
            was = old.get(f"{cup}:{g['id']}", {})
            first = was.get("read") if was.get("cand") == cand else None
            d["cand"], d["read"] = cand, first or ts
            if was.get("final") == cand or (first and ts - first >= STABLE):
                status, (sh, sa) = "FINISHED", g["score"]
                d["final"] = cand
                if g["pens"]:
                    d["pens"] = list(g["pens"])
                if g["aet"]:
                    d["aet"] = True
                # Who went through: the score, then the shoot-out; the page's bold only when neither says
                # (it is written by hand: « Fleetwood Town » in bold on a 0–4). A leg alone decides nothing.
                (a, b), pens = g["score"], g["pens"]
                bold = [i for i, s in enumerate(sides) if s["won"]]
                if g["leg"] == 2 and g.get("first"):  # the tie over its two legs, then the shoot-out
                    agg = (a + g["first"][0], b + g["first"][1])
                    d["agg"] = list(agg)
                    if agg[0] != agg[1]:
                        d["won"] = 0 if agg[0] > agg[1] else 1
                    elif pens and pens[0] != pens[1]:
                        d["won"] = 0 if pens[0] > pens[1] else 1
                    elif len(bold) == 1:
                        d["won"] = bold[0]
                elif g["leg"]:
                    pass
                elif a != b:
                    d["won"] = 0 if a > b else 1
                elif pens and pens[0] != pens[1]:
                    d["won"] = 0 if pens[0] > pens[1] else 1
                elif len(bold) == 1:
                    d["won"] = bold[0]
        names = [[s.get("name") or s.get("open")] for s in sides]
        out.append((g["id"], g["kickoff"], None, g["stage"], names[0], names[1], status, sh, sa, d))
    return out
