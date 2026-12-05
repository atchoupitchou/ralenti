"""Turn a YouTube video title into (league, teams, format, language), or reject it.

The rules favour precision over recall: a video only counts if two teams of the
same league are found, the title looks like a highlight, and it does not
mention another competition (cups, lower divisions, women, previews...).
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime

from .catalog import LANGUAGES, Source
from .teams import TEAMS


_AR_FOLD = str.maketrans({"\u0649": "\u064a", "\u0629": "\u0647", "\u0671": "\u0627"})
_W = "a-z0-9\u0621-\u064a"  # word characters, for whole-word matching


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    # Arabic letters are kept (Saudi league titles); tatweel and alef/ya/ta variants folded.
    text = text.replace("\u0640", "").translate(_AR_FOLD)
    text = re.sub(r"[^a-z0-9\u0621-\u064a]+", " ", text)
    return f" {text.strip()} "


def _phrase_re(phrases) -> re.Pattern:
    alts = sorted({normalize(p).strip() for p in phrases}, key=len, reverse=True)
    return re.compile(rf"(?<![{_W}])(" + "|".join(re.escape(a) for a in alts) + rf")(?![{_W}])")


# alias -> [(league, team_key)]
_ALIASES: dict[str, list[tuple[str, str]]] = {}
for _lg, _teams in TEAMS.items():
    for _key, (_name, _aliases) in _teams.items():
        for _a in _aliases:
            _n = normalize(_a).strip()
            # Arabic glues "and", "to", "with" to the next word: والنصر, للهلال, بالاتحاد.
            _forms = [_n] + ([f"و{_n}", f"ب{_n}", f"ل{_n[1:]}" if _n.startswith("ال") else f"ل{_n}"]
                             if "\u0621" <= _n[0] <= "\u064a" else [])
            for _f in _forms:
                _ALIASES.setdefault(_f, []).append((_lg, _key))
_ALIAS_RE = _phrase_re(_ALIASES)

LEAGUE_KEYWORDS = {
    "nba": ["nba"],
    "epl": ["premier league"],
    "laliga": ["laliga", "la liga", "liga ea sports"],
    "seriea": ["serie a"],
    "bundesliga": ["bundesliga"],
    "ligue1": ["ligue 1", "ligue1"],
    "eredivisie": ["eredivisie"],
    "ligaportugal": ["liga portugal", "liga nos", "liga betclic", "i liga", "primeira liga"],
    "saudi": ["saudi pro league", "roshn saudi league", "spl", "دوري روشن", "الدوري السعودي"],
}
_LEAGUE_KW_RE = {lg: _phrase_re(kws) for lg, kws in LEAGUE_KEYWORDS.items()}

# Anything that is not a league game, or not a highlight of one.
_REJECT_RE = _phrase_re([
    # other competitions
    "ligue 2", "2 bundesliga", "3 liga", "serie b", "serie c", "segunda", "hypermotion",
    "laliga 2", "efl", "championship", "league one", "league two", "carabao", "fa cup",
    "coupe de france", "copa del rey", "coppa italia", "dfb pokal", "pokal", "champions league",
    "ligue des champions", "liga de campeones", "europa league", "conference league", "ucl",
    "supercopa", "supercoppa", "supercup", "trophee des champions", "community shield",
    # hashtag spellings, as found in descriptions (#Ligue2BKT, #DFBPokal...)
    "ligue2", "ligue2bkt", "2bundesliga", "dfbpokal", "serieb", "laliga2", "laligahypermotion",
    "efl", "skybetchampionship", "carabaocup", "facup", "emiratesfacup", "coupedefrance",
    "copadelrey", "coppaitalia", "championsleague", "uefachampionsleague", "europaleague",
    "ehf", "superlig",
    # Portuguese, Turkish, Dutch, Arabic
    "taca", "taca de portugal", "taca da liga", "supertaca", "liga dos campeoes", "liga 2",
    "segunda liga", "liga portugal 2",
    "entrevista", "flash interview", "conferencia de imprensa", "antevisao", "analise",
    "kupa", "turkiye kupasi", "sampiyonlar ligi", "basin toplantisi", "roportaj", "super lig",
    "euroleague", "eurocup", "basketball champions league", "liga acb", "basketbol",
    "maca dogru", "macin ardindan", "knvb beker", "beker", "eerste divisie", "keuken kampioen divisie", "persconferentie",
    "voorbeschouwing", "jong", "vrouwen",
    "كاس", "كاس الملك", "دوري ابطال", "ابطال اسيا", "ابطال اوروبا", "مؤتمر صحفي", "بودكاست",
    "تحليل", "الدوري المصري", "السكندري", "للسيدات", "يلو",
    # cup rounds
    "quarts", "quarts de finale", "huitiemes", "demi finale", "octavos", "cuartos", "semifinal",
    "ottavi", "quarti", "semifinale", "achtelfinale", "viertelfinale", "halbfinale",
    "quarter final", "quarterfinal", "round of 16", "semi final", "elimine", "eliminated",
    # women / youth / exhibition
    "women", "womens", "feminine", "femenino", "femminile", "frauen", "wsl", "liga f",
    "u17", "u19", "u21", "u23", "primavera", "youth", "academy", "friendly", "amical",
    "amistoso", "summer league", "g league", "wnba", "preseason", "pre season",
    # not a recent game
    "classic highlights", "classic", "throwback", "on this day", "retro", "legends",
    "efootball", "ea fc", "simulation", "refcam",
    # talk, not highlights
    "press conference", "conference de presse", "rueda de prensa", "conferenza stampa",
    "pressekonferenz", "preview", "predictions", "prediction", "reaction", "reacts",
    "interview", "analysis", "tactical", "podcast", "watchalong", "every goal",
    "top 10", "top 5", "best of", "compilation", "mic d up", "mic d", "film du match",
])

# Checked on the title only: Brazilian channels name these in every description.
_TITLE_REJECT_RE = _phrase_re(["brasileirao", "copa do brasil", "libertadores", "sul americana", "carioca",
                               "paulistao", "copa do mundo", "eliminatorias"])

_HIGHLIGHT_RE = _phrase_re([
    "highlights", "highlight", "resume", "resumen", "sintesi", "zusammenfassung", "temps forts",
    "extended", "condensed", "full match", "full game", "partido completo", "match complet",
    "partita integrale", "goals", "goles", "tore", "gol", "buts",
    "melhores momentos", "resumo", "compacto", "golos", "gols", "jogo completo",
    "mac ozeti", "ozet", "genis ozet", "goller", "samenvatting", "doelpunten",
    "ملخص", "اهداف", "ملخص مباراه",
])

_CONDENSED_RE = _phrase_re([
    "condensed", "full match", "partido completo", "match complet", "partita integrale",
    "ganzes spiel", "match en integralite", "jogo completo", "compacto",
])
_EXTENDED_RE = _phrase_re([
    "extended", "resumen ampliado", "resumen extendido", "resume long", "resume complet",
    "highlights estesi", "sintesi estesa", "lange highlights", "langversion",
    "full game highlights", "extended highlights", "genis ozet", "uitgebreide samenvatting",
    "ملخص كامل", "ملخص موسع",
])

_SEASON_RE = re.compile(r"(?<!\d)(20\d\d)\s*[/-]\s*(20\d\d|\d\d)(?!\d)")

_LANG_MARKERS = {
    "en": ["the", "and", "of", "with", "wins", "beats", "shocks", "stuns", "late", "from"],
    "it": ["il", "di", "e", "gol", "contro", "vince", "della", "del", "giornata", "che", "gela"],
    "es": ["el", "y", "goles", "resumen", "contra", "gana", "del", "jornada"],
    "fr": ["le", "et", "buts", "resume", "contre", "des", "journee"],
    "de": ["der", "die", "das", "und", "tore", "gegen", "spieltag"],
}

FORMATS = ("short", "extended", "condensed")
MIN_DURATION = 75  # shorter is a clip, not a highlight


@dataclass
class Classified:
    league: str
    teams: tuple[str, str]  # in title order
    fmt: str
    lang: str


def season_start(now: datetime) -> int:
    return now.year if now.month >= 7 else now.year - 1


_JOINER_RE = re.compile(r"^ *(?:vs|v|at|contre|gegen|x|y|e|et|tegen|ve|و|ضد|\d{1,3} \d{1,3})? *$")


def detect_teams(norm: str, hint: tuple = ()) -> tuple[str, tuple[str, str]] | None:
    per_league: dict[str, list[str]] = {}
    hits = list(_ALIAS_RE.finditer(norm))
    # A pair written side by side ("A vs B", "A 2 1 B") goes first: that's the fixture,
    # in home-away order, even if the headline named one of the teams earlier. Titles
    # put the headline first, so the last such pair wins.
    for a, b in reversed(list(zip(hits, hits[1:]))):
        if a.group(1) != b.group(1) and _JOINER_RE.match(norm[a.end():b.start()]):
            hits = [a, b] + [h for h in hits if h is not a and h is not b]
            break
    for m in hits:
        for lg, key in _ALIASES[m.group(1)]:
            seen = per_league.setdefault(lg, [])
            if key not in seen:
                seen.append(key)
    candidates = [lg for lg, keys in per_league.items() if len(keys) >= 2]
    if not candidates:
        return None
    if len(candidates) > 1:
        by_kw = [lg for lg in candidates if _LEAGUE_KW_RE[lg].search(norm)]
        by_hint = [lg for lg in hint if lg in candidates]
        if len(by_kw) == 1:
            candidates = by_kw
        elif by_hint:
            candidates = by_hint[:1]
        else:
            return None
    lg = candidates[0]
    return lg, (per_league[lg][0], per_league[lg][1])


def detect_format(norm: str, duration: int | None) -> str:
    if duration:
        if _CONDENSED_RE.search(norm) and duration >= 20 * 60:
            return "condensed"
        if duration >= 25 * 60:
            return "condensed"
        if duration >= 6 * 60 or (_EXTENDED_RE.search(norm) and duration >= 5 * 60):
            return "extended"
        return "short"
    if _CONDENSED_RE.search(norm):
        return "condensed"
    if _EXTENDED_RE.search(norm):
        return "extended"
    return "short"


def detect_lang(norm: str, source: Source, audio_lang: str | None) -> str:
    if audio_lang:
        code = audio_lang[:2].lower()
        if code in LANGUAGES:
            return code
    if source.lang != "multi":
        return source.lang
    words = norm.split()
    scores = {lg: sum(words.count(w) for w in ws) for lg, ws in _LANG_MARKERS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > scores["en"] else "en"


def classify(title: str, source: Source, *, duration: int | None = None,
             audio_lang: str | None = None, published: datetime | None = None,
             description: str = "") -> Classified | None:
    norm = normalize(title)
    if duration is not None and duration < MIN_DURATION:
        return None
    if _REJECT_RE.search(norm) or _TITLE_REJECT_RE.search(norm) or not _HIGHLIGHT_RE.search(norm):
        return None
    # The first line of the description often names the competition.
    first_line = normalize(description.strip().split("\n", 1)[0]) if description else " "
    if _REJECT_RE.search(first_line):
        return None
    if published is not None:
        current = season_start(published)
        for m in _SEASON_RE.finditer(title):
            if int(m.group(1)) != current:
                return None
    found = detect_teams(norm, source.leagues)
    if not found:
        return None
    league, teams = found
    return Classified(league, teams, detect_format(norm, duration), detect_lang(norm, source, audio_lang))


def team_name(league: str, key: str) -> str:
    return TEAMS[league][key][0]
