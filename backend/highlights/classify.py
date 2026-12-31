"""Turn a YouTube video title into (league, teams, format, language), or reject it.

The rules favour precision over recall: a video only counts if two teams of the
same league are found, the title looks like a highlight, and it does not
mention another competition (cups, lower divisions, women, previews...).

The three UEFA cups are the exception: when the title names one, the game
belongs to that cup, and its two teams may come from any league (or from the
EUROPE list of clubs seen only in the cups).
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, replace
from datetime import datetime

from .catalog import LANGUAGES, LEAGUES, Source
from .teams import EUROPE, NAMES, NATIONS, TEAMS


_AR_FOLD = str.maketrans({"\u0649": "\u064a", "\u0629": "\u0647", "\u0671": "\u0627"})
_JA = "\u3041-\u3096\u30a1-\u30fa\u30fc\u4e00-\u9fff"  # kana, the long-vowel mark, kanji
_W = "a-z0-9\u03b1-\u03c9\u0621-\u064a\u0e01-\u0e4e" + _JA  # word characters, for whole-word matching


def normalize(text: str) -> str:
    # Turkish dotless ı has no decomposition: "Kasımpaşa" must read "kasimpasa".
    # Vietnamese đ has none either: "Đà Nẵng" must read "da nang".
    text = unicodedata.normalize("NFKD", text.replace("ı", "i").replace("đ", "d").replace("Đ", "D"))
    # Thai vowel signs are combining marks too, and carry the word: they stay. Its tone marks
    # are dropped, since titles spell them loosely (ซิตี้ / ซิตี, อาร์เซน่อล / อาร์เซนอล).
    text = "".join(c for c in text if not unicodedata.combining(c) or "\u0e31" <= c <= "\u0e4e"
                   and not "\u0e47" <= c <= "\u0e4b").lower()
    # Arabic letters are kept (Saudi league titles); tatweel and alef/ya/ta variants folded.
    text = text.replace("\u0640", "").translate(_AR_FOLD)
    # Thai letters are kept too, but not ฯ and ๆ (abbreviation and repeat marks: "แมนฯ ซิตี").
    # Greek letters are kept (Greek Super League titles), without their accents.
    # Japanese is kept too (J1 titles): NFKD has already turned full-width Ｊ１ into j1 and split
    # the voiced kana (ゼ is セ once its mark is dropped, the same in titles and aliases). Japanese
    # has no spaces: one goes where it meets Latin letters or digits (アントラーズvsＦＣ町田).
    text = re.sub(rf"[^a-z0-9\u03b1-\u03c9\u0621-\u064a\u0e01-\u0e2e\u0e30-\u0e3a\u0e40-\u0e45\u0e47-\u0e4e{_JA}]+", " ", text)
    # "vs" right after a Japanese name is glued to a Latin one after it: マリノスvsＦＣ東京.
    text = re.sub(rf"(?<=[{_JA}])vs(?=[a-z0-9])", "vs ", text)
    text = re.sub(rf"(?<=[{_JA}])(?=[a-z0-9])|(?<=[a-z0-9])(?=[{_JA}])", " ", text)
    return f" {text.strip()} "


def _phrase_re(phrases) -> re.Pattern:
    alts = sorted({normalize(p).strip() for p in phrases}, key=len, reverse=True)
    return re.compile(rf"(?<![{_W}])(" + "|".join(re.escape(a) for a in alts) + rf")(?![{_W}])")


# The NHL and the NFL are read on their own channels only, each against its own table (north_america): « Kings »,
# « Jets », « Giants », « Rangers », « New York » never reach the titles of the NBA's or of football's channels.
OWN_TITLES = ("nhl", "nfl")

# alias -> [(league, team_key)]; "europe" holds the cup-only clubs, "nations" the national teams.
_ALIASES: dict[str, list[tuple[str, str]]] = {}
for _lg, _teams in [*TEAMS.items(), ("europe", EUROPE), ("nations", NATIONS)]:
    if _lg in OWN_TITLES:
        continue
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
    "epl": ["premier league", "ngoai hang anh", "พรีเมียร์ลีก", "พรีเมียร์ลีก อังกฤษ"],
    "laliga": ["laliga", "la liga", "liga ea sports", "ลาลีกา", "ลาลีกา สเปน"],
    "seriea": ["serie a", "เซเรีย อา", "กัลโซ เซเรีย อา"],
    "bundesliga": ["bundesliga", "บุนเดสลีกา"],
    "ligue1": ["ligue 1", "ligue1", "ลีกเอิง", "ลีก เอิง"],
    "eredivisie": ["eredivisie", "เอเรดิวิซี"],
    "championship": ["sky bet championship", "efl championship", "skybetchampionship"],
    "scotprem": ["william hill premiership", "scottish premiership", "spfl premiership"],
    "ligaportugal": ["liga portugal", "liga nos", "liga betclic", "i liga", "primeira liga"],
    "saudi": ["saudi pro league", "roshn saudi league", "spl", "دوري روشن", "الدوري السعودي"],
    "proleague": ["jupiler pro league"],  # not "pro league": the Saudi one too
    "j1": ["j1 league", "j league", "meiji yasuda j1"],
    "gsl": ["stoiximan super league", "super league", "super league 1", "σουπερ λιγκ"],
    "superlig": ["เตอร์กิช ซูเปอร์ลีก", "super lig", "superlig", "trendyol super lig", "turkish super lig"],
    "betclicelite": ["betclic elite", "betclicelite"],
    "euroleague": ["euroleague", "turkish airlines euroleague", "euroligue", "euroliga"],
    "top14": ["top 14", "top14"],
    "championscup": ["champions cup", "investec champions cup", "heineken champions cup"],
    "challengecup": ["challenge cup", "epcr challenge cup"],
    "ligamx": ["liga mx", "liga bbva mx", "ligamx"],
    "mls": ["mls", "major league soccer", "mls cup"],
    "lpf": ["liga profesional", "torneo mercadolibre", "torneomercadolibre", "lpf", "torneo betano"],
    "brasileirao": ["brasileirao", "brasileirao serie a", "brasileirao betano", "campeonato brasileiro"],
    "thaileague": ["thai league", "thai league 1", "ไทยลีก", "ไทยลีก 1", "ลีกหนึ่ง", "ซิกส์ลีกหนึ่ง",
                   "ซีไลออน ซิกส์ลีกหนึ่ง", "sealion 6 league 1"],
    "vleague": ["v league", "v league 1", "vleague", "vleague 1", "lpbank v league", "lpbank vleague"],
    "idsl": ["bri super league", "super league indonesia", "bri liga 1", "liga 1 indonesia"],
    "sixnations": ["six nations", "6 nations", "guinness six nations", "tournoi des six nations",
                   "tournoi des 6 nations", "sei nazioni", "6 nazioni", "seis naciones", "6 naciones"],
    "nationschamp": ["nations championship", "world rugby nations championship", "championnat des nations",
                     "campeonato de naciones", "campionato delle nazioni"],
}


def _named_too(table: dict) -> None:
    """A competition's names in the table of other languages and alphabets (names.json) join its keywords."""
    for names in NAMES["competitions"].values():
        for comp, spellings in names.items():
            if comp in table:
                table[comp].extend(n for n in (normalize(x).strip() for x in spellings) if n not in table[comp])


_named_too(LEAGUE_KEYWORDS)
_LEAGUE_KW_RE = {lg: _phrase_re(kws) for lg, kws in LEAGUE_KEYWORDS.items()}

# Their clubs share names with football clubs (Strasbourg, Real Madrid...): such a league counts
# only if the title names it, or on a channel dedicated to it. When the title names it, no
# other league can claim the game ("Strasbourg - Lyon-Villeurbanne | Betclic Élite" is basket).
KEYWORD_ONLY = {"championship", "brasileirao", "betclicelite", "euroleague", "top14", "sixnations", "nationschamp", "championscup", "challengecup"}
SPORT = {lg["key"]: lg["sport"] for lg in LEAGUES}
_BASKETBALL = {k for k, sp in SPORT.items() if sp == "basketball"}
_RUGBY = {k for k, sp in SPORT.items() if sp == "rugby"}
_NOT_FOOTBALL = {k for k, sp in SPORT.items() if sp != "football"}

# The UEFA cups, named in the title. "europa conference league" holds no "europa league".
CUPS = {
    "ucl": ["champions league", "uefa champions league", "ucl", "ligue des champions", "ldc",
            "liga de campeones", "liga dos campeoes", "champions league uefa", "konigsklasse",
            "sampiyonlar ligi", "uefachampionsleague", "championsleague", "cup c1",
            "แชมเปี้ยนส์ ลีก", "ยูฟ่า แชมเปี้ยนส์ ลีก", "ยูฟา แชมเปียนส์ลีก", "liga mistru"],
    "uel": ["europa league", "uefa europa league", "ligue europa", "liga europa", "uel",
            "avrupa ligi", "europaleague", "cup c2", "ยูโรปา ลีก", "ยูฟ่า ยูโรปา ลีก"],
    "uecl": ["conference league", "europa conference league", "uefa conference league", "uecl",
             "ligue conference", "liga conferencia", "konferans ligi", "conferenceleague",
             "คอนเฟอเรนซ์ ลีก"],
    # National teams, not clubs (see detect_cup_teams).
    "unl": ["nations league", "uefa nations league", "ligue des nations", "liga de naciones", "liga das nacoes",
            "nationenliga", "uluslar ligi", "unl", "nationsleague", "เนชั่นส์ ลีก"],
    # Southeast Asia's national teams, every two years (2026: 24 July to 26 August).
    "aseancup": ["asean cup", "asean championship", "aff cup", "aff championship", "asean hyundai cup",
                 "asean mitsubishi electric cup", "aff suzuki cup", "aff mitsubishi electric cup",
                 "อาเซียน คัพ", "ชิงแชมป์อาเซียน", "ฟุตบอลชิงแชมป์อาเซียน", "อาเซียน ฮุนได คัพ"],
}
_named_too(CUPS)
NATIONAL_CUPS = {"unl", "aseancup"}
_CUP_RE = {cup: _phrase_re(kws) for cup, kws in CUPS.items()}
# Rejected in league games, fine in cup games: the cups' names and their rounds.
_CUP_TERMS = [kw for kws in CUPS.values() for kw in kws] + [
    "quarts", "quarts de finale", "huitiemes", "demi finale", "octavos", "cuartos", "semifinal",
    "ottavi", "quarti", "semifinale", "achtelfinale", "viertelfinale", "halbfinale",
    "quarter final", "quarterfinal", "round of 16", "semi final", "elimine", "eliminated",
]
# Other "Champions Leagues" and sports that share the cups' names.
_NOT_UEFA = ["caf", "afc", "concacaf", "conmebol", "cev", "volley", "voleibol", "pallavolo",
             "andebol", "handball", "hoquei", "hockey", "futsal", "uwcl", "youth league", "rugby",
             "champions cup", "asian", "acl"]

# Anything that is not a league game, or not a highlight of one.
_REJECTS = [
    # other competitions
    "ligue 2", "2 bundesliga", "3 liga", "serie b", "serie c", "segunda", "hypermotion",
    "laliga 2", "efl", "championship", "league one", "league two", "carabao", "fa cup", "premier sports cup", "scottish cup",
    "scottish league cup",
    "coupe de france", "copa del rey", "coppa italia", "dfb pokal", "pokal",
    # Turkish names of the cups (« Fransa Kupası », « İngiltere Lig Kupası »): no league games (Nice – Toulouse stood in
    # Ligue 1, 20 Dec 2026); the cups we follow are named in NATIONAL
    "kupasi", "kupa",
    "supercopa", "supercoppa", "supercup", "trophee des champions", "community shield",
    # hashtag spellings, as found in descriptions (#Ligue2BKT, #DFBPokal...)
    "ligue2", "ligue2bkt", "2bundesliga", "dfbpokal", "serieb", "laliga2", "laligahypermotion",
    "efl", "skybetchampionship", "carabaocup", "facup", "emiratesfacup", "coupedefrance",
    "copadelrey", "coppaitalia", "ehf",
    # Portuguese, Turkish, Dutch, Arabic
    "taca", "taca de portugal", "taca da liga", "supertaca", "liga 2",
    "segunda liga", "liga portugal 2",
    "entrevista", "flash interview", "conferencia de imprensa", "antevisao", "analise",
    "kupa", "turkiye kupasi", "basin toplantisi", "roportaj", "1 lig", "trendyol 1 lig",
    "gecmisten gunumuze", "super ligi",  # "Basketbol Süper Ligi"
    # one goal or one moment, not the game
    "muhtesem gol", "harika gol", "klas gol", "iptal edilen", "koreografi", "tartismali",
    "eurocup", "basketball champions league", "liga acb", "basketbol",
    "elite 2", "pro b", "nm1", "espoirs",  # French basketball below the Betclic Élite
    "maca dogru", "macin ardindan", "knvb beker", "beker", "eerste divisie", "keuken kampioen divisie", "persconferentie",
    "voorbeschouwing", "jong", "vrouwen",
    # rugby outside our competitions: second division, sevens, youth, club cups
    "pro d2", "prod2", "svns", "sevens", "rugby a 7", "u20", "u18", "nations cup", "champions cup",
    "challenge cup", "premiership rugby", "gallagher premiership", "urc", "super rugby", "re watch", "rewatch",
    "كاس", "كاس الملك", "دوري ابطال", "ابطال اسيا", "ابطال اوروبا", "مؤتمر صحفي", "بودكاست",
    "تحليل", "الدوري المصري", "السكندري", "للسيدات", "يلو",
    # other sports that share our clubs' cities ("Miami Dolphins @ Denver Broncos" is no Heat game)
    "nfl", "super bowl", "college football", "ncaa", "nhl", "eishockey", "mlb", "baseball",
    "ufc", "mma", "boxing", "boxen", "formula 1", "formel 1", "f1", "nascar", "indycar",
    "tennis", "golf", "cricket", "ipl",
    # Belgium's second division and reserve sides; Greek youth, basketball and talk
    "challenger pro league", "challenger", "futures", "club nxt", "nxt", "wpl", "lotto wpl",
    "k15", "k17", "k19", "gbl", "fiba", "κυπελλο", "volley", "γυναικων", "παρακαμερα", "συνεντευξη", "δηλωσεις", "προπονηση", "φιλικου", "trailer",
    # handball: same clubs' names (PSG, Nantes, Montpellier), on beIN SPORTS France
    "handball", "starligue", "daikinstarligue", "liquimolystarligue", "handextra", "hand extra", "proligue",
    # women / youth / exhibition
    "women", "womens", "feminine", "femenino", "femminile", "frauen", "wsl", "liga f",
    # the women's leagues by their own names (« Arkema Première Ligue » carried no word above: OM – Montpellier, 18 Dec 2026)
    "arkema", "premiere ligue", "feminin", "feminines", "feminins", "femenina", "femminili", "ladies", "damen",
    "vrouwen", "kadinlar", "frauen bundesliga", "serie a femminile", "seconde ligue", "女子",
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
    # clubs' own channels: youth league and other camera angles of the same game
    "premier league 2", "pl2", "pitchside", "alt angle", "all the angles", "tunnel cam", "uncut",
    "inside training", "training", "through the years", "archive", "more",
    # Thai and Vietnamese: lower divisions, cups, other sports, talk
    "ไทยลีก 2", "ไทยลีก 3", "บุนเดสลีกา 2", "ลาลีกา 2", "เซเรีย บี", "แชมเปี้ยนชิพ", "ลีกสอง", "ลีกสาม", "ไฟว์ ลีกสอง", "ดอลฟินลีกสาม", "ดอลฟิน ลีกสาม",
    "เอฟเอ คัพ", "ลีกคัพ", "หญิง", "ฟุตซอล", "ฟุตบอลชายหาด", "มวยไทย", "แบดมินตัน", "วอลเลย์บอล",
    "v league 2", "hang nhat", "cup quoc gia", "sieu cup", "bong da nu", "focus cam", "ban tin",
    "tong hop", "nhan dinh", "hop bao",
    # the Americas: other cups, reserves, second divisions, Globo's other sports and lists
    "leagues cup", "campeones cup", "campeon de campeones", "liga expansion", "expansion mx",
    "torneo proyeccion", "torneoproyeccion", "copa argentina", "trofeo de campeones",
    "sub 20", "sub 17", "feminino", "feminina", "listas", "superliga", "volei", "playoff rewind",
    # league channels: monthly and matchday picks
    "top buts", "top arrets", "top skills", "zapping",
    # J.League: second and third divisions, youth, the weekly show, full and live matches, old games
    "j league 2", "j league 3", "j2", "j3", "every goal in", "every single", "weekly highlights show",
    "full match j league", "live match j league", "throwback", "last 20 minutes", "minutes of the best", "ybc levain", "levain cup", "emperors cup",
]
_REJECT_RE = _phrase_re(_REJECTS + _CUP_TERMS)
# Rugby: "Nations Championship" is no EFL Championship, and its finals are played like league games.
_RUGBY_REJECT_RE = _phrase_re([r for r in _REJECTS if r not in ("championship", "champions cup", "challenge cup")])
# « دوري ابطال », « ابطال اوروبا » keep the Saudi league's channel clear of the cups; in a title that names the
# Champions League whole (« دوري ابطال اوروبا », names.json) they are its own name.
# The Championship read on the EFL's channel (Source.also): « EFL » and its own name are no other competition there
_EFL_REJECT_RE = _phrase_re([r for r in _REJECTS + _CUP_TERMS if r not in ("efl", "championship", "skybetchampionship")])
_CUP_REJECT_RE = _phrase_re([r for r in _REJECTS if r not in set(_CUP_TERMS) | {"دوري ابطال", "ابطال اوروبا"}] + _NOT_UEFA)

# Checked on the title only: Brazilian channels name these in every description.
_TITLE_REJECT_RE = _phrase_re(["copa do brasil", "libertadores", "sul americana", "carioca",
                               "paulistao", "copa do mundo", "eliminatorias",
                               # lists of goals across seasons or weeks, not a game (« Beşiktaş'ın Galatasaray'a
                               # Attığı En Güzel 10 Gol », « Fenerbahçe'nin İlk 11 Haftada Attığı Tüm Goller »): scope,
                               # 11 Dec 2026. Titles only: a game's description says « Zabarnyi'nin attığı golle ».
                               "en guzel", "attigi", "tum goller", "all goals", "best goals"])

# Clubs kept for one competition (Source.only): what they post around a game that is not the game.
_CLUB_REJECT_RE = _phrase_re([
    "inside", "behind the scenes", "player cam", "warming up", "warm up", "european tour", "ucl stories",
    "stories", "ohlasy", "vlog", "rdp", "post partido", "previa", "intervista", "interviste", "no comment",
    "anthem", "making of", "match preview", "dans les memoires", "tiskova konference", "pred odletem",
    "aciklamalar", "basin toplantisi",
])
_CLUB_MIN, _CLUB_MAX = 60, 600  # their highlights last 1 to 2 minutes; longer is a vlog or a talk

_HIGHLIGHT_RE = _phrase_re([
    "highlights", "highlight", "resume", "resumes video", "resumen", "sintesi", "zusammenfassung", "temps forts",
    "extended", "condensed", "full match", "full game", "partido completo", "match complet",
    "partita integrale", "goals", "goles", "tore", "gol", "buts",
    "melhores momentos", "resumo", "compacto", "golos", "gols", "jogo completo",
    "mac ozeti", "ozet", "genis ozet", "goller", "samenvatting", "doelpunten",
    "ملخص", "اهداف", "ملخص مباراه",
    "ไฮไลท์", "ไฮไลต์", "ไฮไลท์ฟุตบอล", "ไฮไลต์ฟุตบอล", "tom tat",
    "match recap", "recap", "sestrih", "στιγμιοτυπα", "ハイライト",
    "精華", "賽事精華", "全場賽事精華", "全場精華",  # Chinese (Taiwan): a title has no spaces, each compound is its own word
])

# Talk around a game, on any channel (UX, the user 14 Dec 2026: Stan Sport's « MAURICIO POCHETTINO: 'We DOMINATED but
# you NEED to score goals' 🗣️ » played as the game's highlights). A goal word alone (« goals ») does not make a title a
# highlight then: only these words do.
_STRONG_HIGHLIGHT_RE = _phrase_re([w for w in [
    "highlights", "highlight", "resume", "resumes video", "resumen", "sintesi", "zusammenfassung", "temps forts",
    "extended", "condensed", "full match", "full game", "partido completo", "match complet", "partita integrale",
    "melhores momentos", "resumo", "compacto", "jogo completo", "mac ozeti", "ozet", "genis ozet", "samenvatting",
    "ملخص", "ملخص مباراه", "ไฮไลท์", "ไฮไลต์", "ไฮไลท์ฟุตบอล", "ไฮไลต์ฟุตบอล", "tom tat", "match recap", "recap",
    "sestrih", "στιγμιοτυπα", "ハイライト"]])
# A name, a colon, then a quotation: « POCHETTINO: 'We DOMINATED…' », « Arteta : "On a…" ».
_QUOTED_RE = re.compile(r"^[^:'\"‘’“”«»|]{2,40}\s*:\s*['\"‘“«]")
# What the description's first line says a talk is.
_TALK_DESC_RE = _phrase_re([
    "speaks to the media", "speaks to the press", "spoke to the media", "spoke to the press", "press conference",
    "post match interview", "post match press", "reacts to", "reacted to", "reflects on", "speaks after",
    "spoke after", "speaks to", "conference de presse", "reagit", "rueda de prensa", "conferencia de prensa",
    "declaraciones", "conferenza stampa", "pressekonferenz", "interview", "entrevista", "intervista", "roportaj",
    "basin toplantisi", "مؤتمر صحفي",
])


def is_talk(title: str, first_line: str) -> bool:
    """An interview, a press conference, a reaction: a quotation or 🗣 in the title, or a description that says
    so, and no word of a highlight (a goal word alone is not one) in the title."""
    norm = normalize(title)
    if _STRONG_HIGHLIGHT_RE.search(norm):
        return False
    return "🗣" in title or bool(_QUOTED_RE.search(title)) or bool(_TALK_DESC_RE.search(first_line))


# Checked on the description's first line, for official channels only (see classify).
_DESC_HIGHLIGHT_RE = _phrase_re([
    "revivez les meilleurs moments", "relive the best moments", "watch the highlights",
])

_CONDENSED_RE = _phrase_re([
    "condensed", "full match", "partido completo", "match complet", "partita integrale",
    "ganzes spiel", "match en integralite", "jogo completo", "compacto",
])
_EXTENDED_RE = _phrase_re([
    "extended", "resumen ampliado", "resumen extendido", "resume long", "resume complet",
    "highlights estesi", "sintesi estesa", "sintesi lunga", "lange highlights", "langversion",
    "full game highlights", "extended highlights", "genis ozet", "uitgebreide samenvatting",
    "ملخص كامل", "ملخص موسع",
])

_SCORE_RE = re.compile(r"\d{1,2}\s*\)?\s*[-–]\s*\(?\s*\d{1,2}(?!\d)")  # "2-1", "2 (6)- (2) 2"
_YEAR_RE = re.compile(r"(?<!\d)(20\d\d)(?!\d)")
_SEASON_RE = re.compile(r"(?<!\d)(20\d\d)\s*[/-]\s*(20\d\d|\d\d)(?!\d)")

_LANG_MARKERS = {
    "en": ["the", "and", "of", "with", "wins", "beats", "shocks", "stuns", "late", "from"],
    "it": ["il", "di", "e", "gol", "contro", "vince", "della", "del", "giornata", "che", "gela"],
    "es": ["el", "y", "goles", "resumen", "contra", "gana", "del", "jornada"],
    "fr": ["le", "et", "buts", "resume", "resumes", "temps", "forts", "contre", "des", "journee", "essais"],
    "de": ["der", "die", "das", "und", "tore", "gegen", "spieltag"],
    "nl": ["samenvatting", "doelpunten", "speeldag", "tegen", "het"],
}

FORMATS = ("short", "extended", "condensed")  # and "full", a whole MMA bout (« Le combat entier », mma())
MIN_DURATION = 75  # shorter is a clip, not a highlight


@dataclass
class Classified:
    league: str
    teams: tuple[str, str]  # in title order
    fmt: str
    lang: str
    stage: str | None = None  # tennis: the round the title names (« Quarterfinal »), checked against the draw
    fixture: tuple | None = None  # MMA: the bout or the night found on the cards (mma.resolve): (id, kickoff, details)
    # The NHL and the NFL (north_america), whose titles say more than the two teams:
    md: int | None = None  # the NFL's week (« Week 15 »); its play-off round is in stage (« WILD_CARD »)
    day: str | None = None  # the NHL's day of the game, as the title dates it (« Dec 18, 2026 »: "20261218")
    home: str | None = None  # the home team's key: these titles put the visitors first (« Away vs. Home »)


def season_start(now: datetime) -> int:
    return now.year if now.month >= 7 else now.year - 1


_JOINER_RE = re.compile(r"^ *(?:vs|v|at|contre|gegen|x|y|e|et|tegen|ve|و|ضد|พบ|\d{1,3} \d{1,3})? *$")


def _team_hits(norm: str) -> list[re.Match]:
    hits = list(_ALIAS_RE.finditer(norm))
    # A pair written side by side ("A vs B", "A 2 1 B") goes first: that's the fixture,
    # in home-away order, even if the headline named one of the teams earlier. Titles
    # put the headline first, so the last such pair wins.
    for a, b in reversed(list(zip(hits, hits[1:]))):
        if a.group(1) != b.group(1) and _JOINER_RE.match(norm[a.end():b.start()]):
            return [a, b] + [h for h in hits if h is not a and h is not b]
    return hits


def detect_teams(norm: str, hint: tuple = ()) -> tuple[str, tuple[str, str]] | None:
    per_league: dict[str, list[str]] = {}
    for m in _team_hits(norm):
        for lg, key in _ALIASES[m.group(1)]:
            if lg in ("europe", "nations"):
                continue
            seen = per_league.setdefault(lg, [])
            if key not in seen:
                seen.append(key)
    candidates = [lg for lg, keys in per_league.items() if len(keys) >= 2]
    named = [lg for lg in KEYWORD_ONLY if _LEAGUE_KW_RE[lg].search(norm)]
    dedicated = hint[0] if len(hint) == 1 else None
    # The sport of a dedicated channel, or named in the title, rules out the others.
    # So does a channel whose leagues are all of one sport: beIN's « NBA Extra » (NBA and EuroLeague) titles
    # « REAL MADRID – VALENCE », and the game is not LaLiga's (the user, 18 Dec 2026).
    sports = {SPORT.get(lg) for lg in hint}
    sport = SPORT.get(dedicated) if dedicated else next(iter(sports)) if len(sports) == 1 else None
    own = set(hint) if sport and sport != "football" else {dedicated}  # there, its leagues need no keyword
    if named:
        candidates = [lg for lg in candidates if lg in named]
    else:
        candidates = [lg for lg in candidates if lg not in KEYWORD_ONLY or lg in own]
    sport = sport or ("basketball" if " basketball " in norm else "rugby" if " rugby " in norm else None)
    if sport and sport != "football":
        candidates = [lg for lg in candidates if SPORT.get(lg) == sport]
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


def detect_cup(norm: str) -> str | None:
    found = [cup for cup, rx in _CUP_RE.items() if rx.search(norm)]
    return found[0] if len(found) == 1 else None


def detect_cup_teams(norm: str, cup: str = "ucl") -> tuple[str, str] | None:
    """Two football clubs from anywhere, as "league:KEY" (keys repeat across leagues: FCB);
    two national teams for the Nations League."""
    national = cup in NATIONAL_CUPS
    teams: list[str] = []
    for m in _team_hits(norm):
        # An alias shared by two clubs ("spurs") is settled by the football one; the rare tie
        # between two football clubs goes to the club of a league, listed first.
        clubs = [f"{lg}:{key}" for lg, key in _ALIASES[m.group(1)]
                 if (lg == "nations") == national and lg not in _NOT_FOOTBALL]
        if clubs and clubs[0] not in teams:
            teams.append(clubs[0])
    return (teams[0], teams[1]) if len(teams) >= 2 else None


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
    for word, lang in source.title_langs.items():
        if f" {word} " in norm:
            return lang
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


# « Carlos Alcaraz v Novak Djokovic Extended Highlights | Australian Open 2026 Final »: full matches, press
# conferences, interviews and day highlights do not fit; the doubles, wheelchair and junior games do, and
# find no singles game in the draws (build.group_matches).
_TENNIS_RE = re.compile(r"^(?P<a>[^|]+?) v (?P<b>[^|]+?) (?:Extended )?Highlights \| Australian Open (?P<y>\d{4}) (?P<r>.+)$")
_TENNIS_ROUNDS = {"first round": "LAST_128", "second round": "LAST_64", "third round": "LAST_32",
                  "fourth round": "LAST_16", "quarterfinal": "QUARTER_FINALS", "quarterfinals": "QUARTER_FINALS",
                  "semifinal": "SEMI_FINALS", "semifinals": "SEMI_FINALS", "final": "FINAL"}


def tennis(title: str, source: Source, duration: int | None) -> Classified | None:
    m = _TENNIS_RE.match(title.strip())
    if not m or "/" in m["a"] + m["b"]:  # « Kubler/Polmans »: a doubles pair
        return None
    rnd = m["r"].strip().lower()
    if re.search(r"qualif|previa|pre-|kids", rnd):
        return None
    if duration is not None and duration < MIN_DURATION:
        return None
    # The teams are the names as written: build matches them to the draw's players (keys and spellings).
    return Classified(source.leagues[0], (m["a"].strip(), m["b"].strip()), detect_format(normalize(title), duration),
                      source.lang, _TENNIS_ROUNDS.get(rnd))


# MMA: the fighters come from the nights' cards (mma.resolve, in build._classified_videos), the classifier only
# sorts the kinds of videos. A video of the whole night (« Every Knockout & Submission From UFC 335 », « Full
# Event ») joins the night; talk, face-offs, weigh-ins and best-ofs across nights join nothing.
_MMA_NIGHT_RE = _phrase_re(["every knockout", "every ko", "every finish", "all finishes", "finishes from", "full card",
                            "full main card", "full event", "event recap", "best of highlights", "best of", "toute la soiree",
                            "alle finishes", "alle kampfe"])
_MMA_FULL_RE = _phrase_re(["full fight", "free fight", "full bout", "cely zapas", "ganzer kampf", "kompletter kampf",
                           "combat complet", "combat entier", "combat en integralite", "hele gevecht"])
_MMA_TALK_RE = _phrase_re([
    "press conference", "conference", "interview", "interviews", "ceremonials", "face off", "face a face", "faceoff", "face offs", "face 2 face", "face to face",
    "weigh in", "weigh ins", "staredown", "react", "reacts", "reaction", "reactions", "breaks down", "breakdown",
    "lookahead", "preview", "before the bell", "unlocked", "news", "spotlight", "oida", "archiv", "embedded",
    "countdown", "marathon", "compilation", "top finishes", "greatest", "finalist chat", "chat", "trailer", "promo",
    "walkout", "calls out", "call out", "predictions", "picks", "open workout", "workouts", "media day",
    "behind the scenes", "vlog", "podcast", "deep waters", "reflects", "road to", "fastest finishes", "biggest",
    "live", "watch party", "ceremonial", "momente nach", "nach dem kampf", "top 5", "top 10", "best of", "debrief",
    "analyse", "analysis", "pesee", "conference de presse", "avant combat", "chances", "prono", "pronostic", "vooruitblik",
    "nabeschouwing", "persconferentie", "mic d up", "micd up", "all access", "inside", "bts", "shorts", "full fight marathon",
    "cold open", "debate", "debates",
])
# What a whole bout's title may carry beside it (« Full Fight + Weigh-Ins + Interview ») does not make it talk;
# these still do.
_MMA_NEVER_RE = _phrase_re(["marathon", "compilation", "top finishes", "fastest finishes", "biggest", "greatest", "replay",
                            "top 5", "top 10", "best of"])


_MMA_LEAGUES = {lg["key"] for lg in LEAGUES if lg.get("sport") == "mma"}


def mma(title: str, source: Source, duration: int | None) -> Classified | None:
    norm = normalize(title)
    if duration is not None and duration < MIN_DURATION:
        return None
    if source.title_must and not re.search(source.title_must, norm):
        return None
    night = bool(_MMA_NIGHT_RE.search(norm))
    # « Full Fight Highlights » (Eurosport) is a summary, not the whole bout.
    whole = bool(_MMA_FULL_RE.search(norm)) and not re.search(r" (?:fight|bout) highlights ", norm)
    if not night and (_MMA_NEVER_RE if whole else _MMA_TALK_RE).search(norm):
        return None
    fmt = "full" if whole and not night else detect_format(norm, duration)
    league = next((lg for lg in source.leagues if lg in _MMA_LEAGUES), source.leagues[0])
    return Classified(league, (), fmt, source.lang, "NIGHT" if night else None)


# The NHL's and the NFL's own channels (scope's AJOUTS, 20 Dec 2026; their uploads of 13 to 19 Dec 2026). A game's
# summary is titled one way only, the visitors first:
#   « Islanders vs. Golden Knights | NHL Highlights | Dec 18, 2026 »
#   « Blackhawks vs. Senators | Global Series Germany | NHL Highlights | Dec 18, 2026 »
#   « San Francisco 49ers vs Los Angeles Chargers Highlights | 2026 NFL Season Week 15 »
#   « Tennessee Titans vs. Detroit Lions Game Highlights | NFL 2026 Season Week 14 »
# Everything else goes: lone goals and plays, shows, previews (« … | 2026 Week 15 Game Preview »), endings (« Bills vs
# Packers Week 14 Ending »), whole games (« Mahomes vs. Burrow! … FULL GAME | … »).
# The NHL's channel also posts some games' summaries in French, the day written the French way; they are the same
# game's French version (the user, 20 Dec 2026), the summaries only, not its French clips and shows:
#   « Canadiens vs Sabres 18/12/26 | Faits saillants »
#   « Blackhawks vs Sénateurs | Série globale de la LNH Allemagne 2026 | 18/12/26 | Faits saillants »
_NA_ALIASES = {lg: {normalize(a).strip(): key for key, (_name, aliases) in TEAMS[lg].items() for a in aliases}
               for lg in OWN_TITLES}
_NA_ALIAS_RE = {lg: _phrase_re(al) for lg, al in _NA_ALIASES.items()}
_NA_REJECT_RE = _phrase_re(["preview", "preseason", "pre season", "pro bowl", "all star", "throwback", "full game",
                            "mic d up", "micd up", "rookie", "prospect", "prospects", "draft", "combine",
                            "presaison", "pre saison", "preparatoire", "match des etoiles", "espoirs", "recrues"])
_NHL_FR_DAY_RE = re.compile(r"(?:^| )(\d{1,2})/(\d{1,2})/(\d{2})$")
_NHL_DAY_RE = re.compile(r"^([A-Z][a-z]{2})[a-z]*\.? (\d{1,2}), (\d{4})$")
_MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
# The NFL's play-off rounds, as the feed names them; the Super Bowl before the conference it may name.
_NFL_STAGES = [("SUPER_BOWL", r" super bowl "), ("WILD_CARD", r" wild ?card "), ("DIVISIONAL", r" divisional "),
               ("CONFERENCE", r" (?:afc|nfc|conference) championship ")]
_NFL_WEEK_RE = re.compile(r" week (\d{1,2}) ")


def nfl_season(when: datetime) -> int:
    """The NFL's season by its first year: September to the Super Bowl in February."""
    return when.year if when.month >= 6 else when.year - 1


def _na_fixture(league: str, segment: str) -> tuple[str, str] | None:
    """« Away vs. Home », then nothing but « Highlights » or « Game Highlights »: the two teams' keys. A misspelt
    city before the nickname passes (« Indianapolis Colts vs Philadephia Eagles »), a headline does not."""
    sides = re.split(r" (?:vs|at) ", normalize(segment).strip())
    if len(sides) != 2:
        return None
    sides[1] = re.sub(r"(?: game)? highlights$", "", sides[1])
    keys = []
    for side in sides:
        hits = list(_NA_ALIAS_RE[league].finditer(side))
        if len(hits) != 1 or hits[0].end() != len(side) or len(side[:hits[0].start()].split()) > 2:
            return None
        keys.append(_NA_ALIASES[league][hits[0].group(1)])
    return (keys[0], keys[1]) if keys[0] != keys[1] else None


def north_america(title: str, source: Source, duration: int | None, published: datetime | None) -> Classified | None:
    league = source.leagues[0]
    if duration is not None and duration < MIN_DURATION:
        return None
    parts = [p.strip() for p in title.split("|")]
    norm = normalize(title)
    if len(parts) < 2 or _NA_REJECT_RE.search(norm):
        return None
    md = stage = day = None
    lang = source.lang
    if league == "nhl" and parts[-1].lower() == "faits saillants":
        # The French summary: its day ends the first part, or stands alone before « Faits saillants ».
        dated = [(i, m) for i, p in enumerate(parts[:-1]) if (m := _NHL_FR_DAY_RE.search(p)) and (i == 0 or m.start() == 0)]
        if len(dated) != 1:
            return None
        i, m = dated[0]
        try:
            day = f"{datetime(2000 + int(m[3]), int(m[2]), int(m[1])):%Y%m%d}"
        except ValueError:
            return None
        if i == 0:
            parts[0] = parts[0][:m.start()]
        lang = "fr"
    teams = _na_fixture(league, parts[0])
    if not teams:
        return None
    if league == "nhl" and lang == "fr":
        pass
    elif league == "nhl":
        if "NHL Highlights" not in parts[1:]:
            return None
        m = _NHL_DAY_RE.match(parts[-1])
        if m and m[1].lower() in _MONTHS:
            day = f"{m[3]}{_MONTHS.index(m[1].lower()) + 1:02d}{int(m[2]):02d}"
    else:
        if " highlights " not in norm:
            return None
        rest = normalize(" | ".join(parts[1:]))
        if published is not None:  # « (Chiefs vs. Patriots Week 6 2018) »: another season's game
            season = nfl_season(published)
            if any(int(y) not in (season, season + 1) for y in _YEAR_RE.findall(title)):
                return None
        stage = next((s for s, rx in _NFL_STAGES if re.search(rx, rest)), None)
        week = _NFL_WEEK_RE.search(rest)
        md = int(week[1]) if week and not stage else None
        if not stage and not md:
            return None
    # Summaries of 10 to 15 minutes: « extended » by their length, as the NBA's.
    return Classified(league, teams, detect_format(norm, duration), lang, stage, md=md, day=day, home=teams[1])


# The national cups, named in the title or in the description's first line (beIN: « #CoupedeFrance »), or
# unnamed on the cup's own channel. Their clubs come from every division: the classifier names no team, the
# tie is found among the cup's fixtures (cups.resolve, in build._classified_videos).
NATIONAL = {
    "facup": ["fa cup", "emirates fa cup", "facup", "emiratesfacup", "كاس الاتحاد الانجليزي", "federasyon kupasi"],
    "carabao": ["carabao cup", "carabao", "carabaocup", "efl cup", "كاس الرابطه الانجليزيه", "كاس كاراباو", "คาราบาว คัพ", "ingiltere lig kupasi"],
    "copadelrey": ["copa del rey", "copadelrey", "copadelreymapfre", "coupe du roi", "كاس ملك اسبانيا", "kral kupasi"],
    "coppaitalia": ["coppa italia", "coppaitalia", "coppa italia frecciarossa", "coupe d italie", "copa italia",
                    "copa de italia", "italian cup", "كاس ايطاليا", "κυπελλο ιταλιας", "italya kupasi"],
    "cdf": ["coupe de france", "coupedefrance", "copa de francia", "french cup", "كاس فرنسا", "fransa kupasi"],
    "pokal": ["dfb pokal", "dfbpokal", "dfb cup", "german cup", "coupe d allemagne", "copa de alemania", "copa alemana",
              "كاس المانيا", "κυπελλο γερμανιας", "almanya kupasi"],
}
_named_too(NATIONAL)
_NATIONAL_RE = {cup: _phrase_re(kws) for cup, kws in NATIONAL.items()}
_NATIONAL_TERMS = {kw for kws in NATIONAL.values() for kw in kws} | set(_CUP_TERMS) | {"efl", "more", "pokal", "كاس", "κυπελλο", "kupasi", "kupa"}
# Other cups that share a name, the women's and youth cups, draws, shoot-outs shown whole, live shows.
_NATIONAL_REJECT_RE = _phrase_re([r for r in _REJECTS if r not in _NATIONAL_TERMS] + [
    "full game", "full match", "re live", "relive", "in voller lange", "chang fa cup", "chang", "ofb cup", "ofb pokal", "uniqa", "landespokal", "scottish", "scottish cup", "scottish league cup", "premier league cup", "fa trophy",
    "fa vase", "fa youth cup", "womens fa cup", "adobe", "copa de la reina", "copadelareina", "reina", "juvenil",
    "primera federacion", "primerafederacion", "segunda federacion", "futsal", "futbol sala", "supercopa",
    "draw", "sorteo", "tirage", "tirage au sort", "sorteggio", "shootout", "penalty shootout", "unedited",
    "live", "matchday live", "minuto a minuto", "inside", "behind the scenes", "ambiente", "previa", "avant match",
    "reactions", "rueda", "conferencia", "all goals", "every angle", "bts", "vlog", "shorts", "gambardella",
])
_KEY_MOMENTS_RE = _phrase_re(["key moments", "match highlights", "extended highlights"])


def national_cup(title: str, norm: str, first_line: str, source: Source, duration: int | None,
                 audio_lang: str | None, published: datetime | None) -> Classified | None | bool:
    """A national cup's summary: Classified without teams (see NATIONAL), None when the video is the cup's but
    no summary of a tie, False when it has nothing to do with a national cup."""
    named = [cup for cup, rx in _NATIONAL_RE.items() if rx.search(norm)]
    # A short first line (« [RÉSUMÉ VIDÉO] #CoupedeFrance »), not a paragraph that speaks of the cup in passing;
    # and not an ad for what the channel streams (check_description).
    if not named and source.check_description and len(first_line) < 120:
        named = [cup for cup, rx in _NATIONAL_RE.items() if rx.search(first_line)]
    own = source.leagues[0] if len(source.leagues) == 1 and source.leagues[0] in NATIONAL else None
    if len(named) > 1:  # « Copa del Rey + Carabao Cup Reaction »
        return None
    cup = named[0] if named else own
    if not cup:
        return False
    if source.only and cup not in source.only:
        return None
    if duration is not None and duration < MIN_DURATION:
        return None
    if _NATIONAL_REJECT_RE.search(norm) or _TITLE_REJECT_RE.search(norm):
        return None
    # The cup's own channel titles a summary with the score alone (« … | Guiseley 2-4 Notts County | … »).
    sure = bool(_STRONG_HIGHLIGHT_RE.search(norm) or _KEY_MOMENTS_RE.search(norm)
                or (own and source.official and _SCORE_RE.search(title)))
    if not (sure or _HIGHLIGHT_RE.search(norm)):
        return None
    if published is not None:
        current = season_start(published)
        if any(int(m.group(1)) != current for m in _SEASON_RE.finditer(title)):
            return None
    if is_talk(title, first_line):
        return None
    return Classified(cup, (), detect_format(norm, duration), detect_lang(norm, source, audio_lang),
                      # One club is enough to find the tie (« EXPLOIT de BAYONNE ») only for a summary that
                      # names its cup: « 91 Goals in 24 Games » and the EFL's league games need both.
                      None if named and sure else "BOTH")


# « 6-1 », « 2(4)-(5)1 », « 1-1 (2-3) », « 3-(2)-(2)2 »: the part of a title that carries the score (Source.score_part).
_SCORE_PART_RE = re.compile(r"\d\s*(?:\(\d+\)\s*)?-\s*(?:\(\d+\)\s*-\s*)?(?:\(\d+\)\s*)?\d")
_FIXTURE_LINE_RE = re.compile(r"\s*highlights from [^,]+,\s*([^,]+)", re.I)


def _unsquash(part: str, leagues: tuple) -> str:
    """« #Rosariocentral 2-0 #Boca » -> « rosario central 2-0 Boca »: a club written as a hashtag, in one word,
    gets back the name our tables know, among the clubs of these leagues."""
    def name(m: re.Match) -> str:
        tag = normalize(m.group(1)).replace(" ", "")
        for lg in leagues:
            for _, aliases in TEAMS.get(lg, {}).values():
                for alias in aliases:
                    if alias.replace(" ", "") == tag:
                        return f" {alias} "
        return f" {m.group(1)} "
    return re.sub(r"#([^\s#|]+)", name, part)


def classify(title: str, source: Source, *, duration: int | None = None,
             audio_lang: str | None = None, published: datetime | None = None,
             description: str = "") -> Classified | None:
    if source.score_part:
        if source.title_must and not re.search(source.title_must, normalize(title)):
            return None
        parts = [p.strip() for p in title.split("|")]
        scored = [p for p in parts if _SCORE_PART_RE.search(p)]
        if len(scored) != 1:
            return None
        named = [p for p in parts if p not in scored
                 and any(_LEAGUE_KW_RE[lg].search(normalize(p)) for lg in source.leagues if lg in _LEAGUE_KW_RE)]
        # A channel of one competition does not always name it; one of several is read by its clubs then.
        said = named or ([LEAGUE_KEYWORDS[source.leagues[0]][0]] if len(source.leagues) == 1 else [])
        # the shoot-out's figures go: « 3-(2)-(2)2 » between two clubs is no score our reading of the sides knows
        fixture = re.sub(r"-?\s*\(\d+\)\s*-?", " ", _unsquash(scored[0], source.leagues))
        found = _classify(" | ".join([fixture, "highlights", *said]),
                          replace(source, title_must=""), duration=duration, audio_lang=audio_lang,
                          published=published, description=description)
        return found if found and found.league in source.leagues else None
    if not source.fixture_line:
        return _classify(title, source, duration=duration, audio_lang=audio_lang, published=published,
                         description=description)
    # The competition is the one the description's first line names, and none other: « Lyon 35-22 Toulouse »
    # is football by its clubs and the Top 14 by that line.
    if source.title_must and not re.search(source.title_must, normalize(title)):
        return None
    m = _FIXTURE_LINE_RE.match(description.strip().split("\n", 1)[0]) if description else None
    if not m:
        return None
    said = normalize(m.group(1))
    named = [lg for lg in source.leagues if (_LEAGUE_KW_RE.get(lg) or _NATIONAL_RE[lg]).search(said)]
    if len(named) != 1:
        return None
    # The title's last part is a headline (« … | Sevilla outlast opponents in shootout »): it names other clubs and
    # words that mean something else elsewhere, and is left out.
    fixture = " | ".join(title.split("|")[:2]).strip()
    found = _classify(f"{fixture} | {m.group(1).strip()}", replace(source, leagues=(named[0],)), duration=duration,
                      audio_lang=audio_lang, published=published, description=description)
    return found if found and found.league == named[0] else None


def _classify(title: str, source: Source, *, duration: int | None = None,
              audio_lang: str | None = None, published: datetime | None = None,
              description: str = "") -> Classified | None:
    if source.tennis:
        return tennis(title, source, duration)
    if source.mma or (source.mma_titles and re.search(source.mma_titles, normalize(title))):
        return mma(title, source, duration)
    if source.leagues and all(lg in OWN_TITLES for lg in source.leagues):
        return north_america(title, source, duration, published)
    if source.tail:
        title = re.sub(source.tail, "", title)
    norm = normalize(title)
    cup_game = national_cup(title, norm, normalize(description.strip().split("\n", 1)[0]) if description else " ",
                            source, duration, audio_lang, published)
    if cup_game is not False:
        return cup_game
    if source.cups_only:
        return None
    if source.only:
        if duration is not None and not _CLUB_MIN <= duration <= _CLUB_MAX:
            return None
        if _CLUB_REJECT_RE.search(norm):
            return None
    elif duration is not None and duration < MIN_DURATION:
        return None
    rugby = any(_LEAGUE_KW_RE[lg].search(norm) for lg in _RUGBY) or \
        (len(source.leagues) == 1 and source.leagues[0] in _RUGBY)
    cup = None if rugby else detect_cup(norm)
    reject = _RUGBY_REJECT_RE if rugby else _CUP_REJECT_RE if cup else \
        _EFL_REJECT_RE if source.leagues == ("championship",) else _REJECT_RE
    if reject.search(norm) or _TITLE_REJECT_RE.search(norm):
        return None
    # The first line of the description often names the competition.
    first_line = normalize(description.strip().split("\n", 1)[0]) if description else " "
    if source.check_description and reject.search(first_line):
        return None
    # A league's own channel may title its highlights like a headline ("Höjbjerg FAIT CHAVIRER
    # l'OM ... | 13ème journée"): then its description says so and names the fixture.
    from_desc = False
    if not _HIGHLIGHT_RE.search(norm) and not (source.score_titles and _SCORE_RE.search(title)) \
            and not (source.summary_by_title and source.title_must and re.search(source.title_must, norm)) \
            and not (source.summary_shape and (duration or 0) >= source.summary_min
                     and re.search(source.summary_shape, title)):
        if not (source.official and _DESC_HIGHLIGHT_RE.search(first_line)):
            return None
        from_desc = True
    if published is not None:
        current = season_start(published)
        for m in _SEASON_RE.finditer(title):
            if int(m.group(1)) != current:
                return None
        if source.this_season_only and any(int(y) not in (current, current + 1)
                                           for y in _YEAR_RE.findall(title)):
            return None
    if not from_desc and is_talk(title, first_line):
        return None
    where = first_line if from_desc else norm
    if cup:
        teams = detect_cup_teams(where, cup)
        found = (cup, teams) if teams else None
    else:
        found = detect_teams(where, source.leagues)
    if not found:
        return None
    league, teams = found
    if source.title_must and not re.search(source.title_must, norm):
        return None
    if source.only and league not in source.only:
        return None
    return Classified(league, teams, detect_format(norm, duration), detect_lang(norm, source, audio_lang))


def team_name(league: str, key: str) -> str:
    if ":" in key:  # a cup game: the club's own league is in the key
        league, key = key.split(":", 1)
        if league == "club":  # a national cup's club from no league of ours: Wikipedia's name, made short
            from .cups import short_name
            return short_name(key)
        return {"europe": EUROPE, "nations": NATIONS}.get(league, TEAMS.get(league, {}))[key][0]
    return TEAMS[league][key][0]
