"""The clubs' badges (the user via UX, 14 Dec 2026: « oui, sigle d'usage et pastille A »).

Scope keeps the table, perimetre/clubs/pastilles.json: by club key (« ligue1:OL », « europe:CZV »), the abbreviation
fans use and two colours, c1 the background and c2 the abbreviation and the ring. The feed gives them beside each
league's teams: [code, name, abbreviation, background, text, ring], the same in every app (Android TV, /web, /tv).
The contrast is settled here once: the text is c2 when it reads on c1 (3:1, UX's rule), otherwise black or white,
whichever reads better. The ring is decorative, in the club's own colour (c2_maillot when scope had to take white
or black for the text, else c2), without a contrast rule (UX, 14 Dec 2026: OM white, sky-blue ring, black text). A club missing from the table
stays [code, name]: the apps draw the roundel they drew before, with the feed's code.
"""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path

log = logging.getLogger(__name__)

TABLE = Path(__file__).resolve().parents[2] / "perimetre" / "clubs" / "pastilles.json"
_HEX = re.compile(r"#[0-9A-Fa-f]{6}")


def _lum(c: str) -> float:
    def ch(v: int) -> float:
        s = v / 255
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a: str, b: str) -> float:
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def load(path: Path = TABLE) -> dict[str, list[str]]:
    """club key -> [abbreviation, background, text, ring], for the clubs whose entry is whole."""
    try:
        teams = json.loads(path.read_text())["teams"]
    except (OSError, ValueError, KeyError) as exc:
        log.warning("badges: %s unreadable (%s), the apps keep their roundels", path, exc)
        return {}
    out = {}
    for key, t in teams.items():
        sigle, c1, c2 = (t.get("sigle") or "").strip(), (t.get("c1") or "").upper(), (t.get("c2") or "").upper()
        ring = (t.get("c2_maillot") or c2).upper()
        if not (1 <= len(sigle) <= 5 and _HEX.fullmatch(c1) and _HEX.fullmatch(c2)):
            log.warning("badges: %s left out (%r)", key, t)
            continue
        if contrast(c1, c2) < 3:
            c2 = max(("#000000", "#FFFFFF"), key=lambda c: contrast(c1, c))
        out[key] = [sigle, c1, c2, ring if _HEX.fullmatch(ring) else c2]
    return out


def north_america() -> dict[str, list[str]]:
    """The NHL's and the NFL's teams, until scope's table has them (teams.BADGE_COLOURS): the key's code as the
    abbreviation, the same contrast rule."""
    from .teams import BADGE_COLOURS
    out = {}
    for key, (c1, c2, *ring) in BADGE_COLOURS.items():
        text = c2 if contrast(c1, c2) >= 3 else max(("#000000", "#FFFFFF"), key=lambda c: contrast(c1, c))
        out[key] = [key.split(":", 1)[1], c1, text, ring[0] if ring else c2]
    return out


BADGES = {**north_america(), **load()}  # scope's entry wins


def with_badge(league: str, code: str, name: str) -> list[str]:
    """A league's team entry: [code, name] plus the badge when the table has the club."""
    b = BADGES.get(code if ":" in code else f"{league}:{code}")
    return [code, name, *b] if b else [code, name]
