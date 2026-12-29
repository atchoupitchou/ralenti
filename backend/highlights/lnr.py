"""The Top 14's kick-off hours from the LNR's own site (the user, 29 Dec 2026: « sur le même modèle que la lecture
sur la lnb, j'autorise une lecture dans chrome, pour une récupération ponctuelle des horaires. dans le cas où
l'index d'une compétition est complet, pas besoin de retourner sur le site de la compétition quotidiennement. »,
then « une récupération ponctuelle des horaires et autres informations factuelles nécessaires à la fabrication de
la fiche de la rencontre. »).

Wikipedia's season page gives each round's days and games, no hour (rugby.rounds). top14.lnr.fr gives them: a
round's page (« /calendrier-et-resultats/2026-2027/j14 ») shows each coming game's day and hour, and a played
game's day and score; a played game's hour is on its own sheet (« Match terminé - J12 - 19/12/2026 - 16h35 »).
Its robots.txt leaves both pages open. They are read now and then, in a Chrome at the user's home, never by the
feed robot: lnr_games.json keeps what was read, and only the rounds that still miss an hour are read again.
"""
from __future__ import annotations

import html
import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

SITE = "https://top14.lnr.fr"
ROUND = SITE + "/calendrier-et-resultats/{season}/j{md}"
STORED = Path(__file__).with_name("lnr_games.json")
ROUNDS = 26
NAMES = {"paris": "SF"}  # the sheets' addresses write « paris » for the Stade Français
_PARIS = ZoneInfo("Europe/Paris")
_MOIS = {m: i + 1 for i, m in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                                         "septembre", "octobre", "novembre", "décembre"))}
_DAY = r"(?:lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche) (\d{1,2}) (" + "|".join(_MOIS) + r")"
_SIDE = r"([^|]+?)\|(?:\d+\|(?:er?|ème)\|)?"
_GAME = re.compile(r"\|" + _DAY + r"(?: – [^|]+)?(?=\|)|\|" + _SIDE + r"(?:B[od]\|)?(\d\dh\d\d|\d+ - \d+|-)\|(?:B[od]\|)?" + _SIDE
                   + r"Feuille de match")
_SHEET = re.compile(r'href="(?:https://top14\.lnr\.fr)?(/feuille-de-match/(\d{4})-\d{4}/j(\d+)/(\d+)-[^"]+)"')
_PLAYED = re.compile(r"J(\d+) - (\d\d)/(\d\d)/(20\d\d) - (\d\d)h(\d\d)")


def _text(dom: str) -> str:
    text = html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>", "", dom, flags=re.S))
    return re.sub(r" ?\|[ |]*", "|", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "|", text)))


def _key(name: str) -> str | None:
    from .classify import normalize
    from .matches import team_key
    return NAMES.get(normalize(name).strip()) or team_key("top14", {"name": name})


def round_page(dom: str) -> list[dict]:
    """A round's page: its games in order, each with its sheet's address, its day, its hour when the game is to
    come, its score when it is played. A round the LNR has not set yet gives its first day (« samedi 30 janvier –
    dimanche 31 janvier ») and no hour (« - »)."""
    text = _text(dom)
    start = text.find("|Journée ", text.find("|Finale|"))
    # The page's head also slides through the round of the day: only the sheets of the round asked for count
    title = re.search(r"<title>[^<]*?journée (\d+)", dom)
    sheets = list(dict.fromkeys(m.groups() for m in _SHEET.finditer(dom) if title and m.group(3) == title.group(1)))
    out, day = [], None
    for d, mon, home, mid, away in _GAME.findall(text[max(start, 0):]):
        if d:
            day = (int(d), _MOIS[mon])
            continue
        if day is None or len(out) >= len(sheets):
            continue
        path, season, md, gid = sheets[len(out)]
        year = int(season) + (day[1] < 7)
        hour = re.fullmatch(r"(\d\d)h(\d\d)", mid)
        score = re.fullmatch(r"(\d+) - (\d+)", mid)
        out.append({"id": int(gid), "md": int(md), "sheet": path, "home": home.strip(), "away": away.strip(),
                    "day": f"{year:04d}-{day[1]:02d}-{day[0]:02d}",
                    "hour": hour and f"{hour.group(1)}:{hour.group(2)}",
                    "score": score and [int(score.group(1)), int(score.group(2))]})
    return out


def sheet_hour(dom: str) -> tuple[str, str] | None:
    """A played game's day and hour, from its sheet (« Match terminé - J12 - 19/12/2026 - 16h35 »)."""
    m = _PLAYED.search(_text(dom))
    return m and (f"{m.group(4)}-{m.group(3)}-{m.group(2)}", f"{m.group(5)}:{m.group(6)}")


def stored() -> list[dict]:
    return json.loads(STORED.read_text())["games"] if STORED.exists() else []


def read_at() -> int:
    """When the kept games were last read on the site (0: never)."""
    return json.loads(STORED.read_text())["read"] if STORED.exists() else 0


def hours() -> dict:
    """(home key, away key) -> the kick-off, for the games whose hour was read. A club receives another once a
    season in the Top 14's rounds; the final phase is not in this table (its sheets are in other pages)."""
    out = {}
    for g in stored():
        hk, ak = _key(g["home"]), _key(g["away"])
        if g.get("hour") and hk and ak:
            at = datetime.fromisoformat(f"{g['day']}T{g['hour']}").replace(tzinfo=_PARIS)
            out[hk, ak] = int(at.timestamp())
    return out


def write(games: list[dict], read: int) -> None:
    games = sorted(games, key=lambda g: (g["md"], g["day"], g.get("hour") or "", g["id"]))
    lines = ",\n".join(json.dumps(g, ensure_ascii=False) for g in games)  # one game a line
    STORED.write_text('{"read": %d, "games": [\n%s\n]}\n' % (read, lines))


def missing(now: datetime) -> list[dict]:
    """The games whose hour is still to read: played ones, and those of the three weeks to come (the LNR sets a
    round's hours a few weeks before it)."""
    soon = f"{now.astimezone(_PARIS).date().toordinal() + 21}"
    return [g for g in stored() if not g.get("hour") and str(datetime.fromisoformat(g["day"]).toordinal()) <= soon]


def refresh(now: datetime, get=None, pause: float = 4, log=print) -> int:
    """One reading of what is missing, each page once: the whole season when nothing is kept yet; then the pages
    of the rounds that miss an hour, and the sheets of the played games that miss theirs. Nothing is read when no
    hour is missing. Returns the pages read."""
    import time
    from . import lnb
    get = get or lnb.render
    season = now.year if now.month >= 7 else now.year - 1
    games = {g["id"]: g for g in stored()}
    todo = sorted({g["md"] for g in missing(now) if not g["score"]}) if games else range(1, ROUNDS + 1)
    read = 0
    for md in todo:
        got = round_page(get(ROUND.format(season=f"{season}-{season + 1}", md=md)))
        read += 1
        log(f"round {md}: {len(got)} games")
        for g in got:  # an hour read on a sheet before stays: a played game's page shows none
            old = games.get(g["id"], {})
            games[g["id"]] = {**g, **({"day": old["day"], "hour": old["hour"]} if g["score"] and old.get("hour") else {})}
        time.sleep(pause)
    for g in sorted(games.values(), key=lambda g: g["id"]):
        if g["score"] and not g["hour"]:
            at = sheet_hour(get(SITE + g["sheet"]))
            read += 1
            log(f"sheet {g['sheet']}: {at}")
            if at:
                g["day"], g["hour"] = at
            time.sleep(pause)
    if read:
        write(list(games.values()), int(now.timestamp()))
    return read


if __name__ == "__main__":  # python -m highlights.lnr: on a machine with a Chrome, at home
    print(refresh(datetime.now(_PARIS)), "pages read")
