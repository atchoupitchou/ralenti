"""Leagues and YouTube sources (channels) the crawler watches.

A source is a YouTube channel with a language and a country. Most broadcasters
cover several leagues, so the league of each video is detected from its title
(see classify.py), not from the channel. `leagues` is only a hint used to break
ties (e.g. "Wolves vs Spurs" is both a Premier League and an NBA game).

To add a channel: find its id (python -m highlights resolve @handle) and add a
line below. Language codes are ISO 639-1; country is ISO 3166-1 alpha-2, or
LATAM / INT for multi-country channels.
"""

import os
from dataclasses import dataclass, field

# The NHL and the NFL (the user, 20 Dec 2026: « oui, un groupe Amérique du Nord »), built and waiting for their
# publication (the user's yes). While False their channels are not read, their schedule is not fetched, and nothing
# names them: LEAGUES, HOME_LEAGUES and so the feed and the site's counts are what they were before them.
# True opens both; NORTH_AMERICA_OPEN=1 in the environment does it for a trial build.
NORTH_AMERICA_OPEN = False or os.environ.get("NORTH_AMERICA_OPEN") == "1"
# One summary per game on each league's own channel; their teams in teams.py, their titles in classify.north_america.
NORTH_AMERICA = [
    {"key": "nhl", "name": "NHL", "sport": "hockey", "color": "#111111"},
    {"key": "nfl", "name": "NFL", "sport": "american_football", "color": "#013369"},
]
_NA_KEYS = [lg["key"] for lg in NORTH_AMERICA]

LEAGUES = [
    {"key": "nba", "name": "NBA", "sport": "basketball", "color": "#1D428A"},
    {"key": "epl", "name": "Premier League", "sport": "football", "color": "#3D195B"},
    {"key": "laliga", "name": "LaLiga", "sport": "football", "color": "#FF4B44"},
    {"key": "seriea", "name": "Serie A", "sport": "football", "color": "#008FD7"},
    {"key": "bundesliga", "name": "Bundesliga", "sport": "football", "color": "#D20515"},
    {"key": "ligue1", "name": "Ligue 1", "sport": "football", "color": "#091C3E"},
    {"key": "eredivisie", "name": "Eredivisie", "sport": "football", "color": "#E4002B"},
    # England's second division (the user, 27 Dec 2026, to scope: « 1. ok, c'est parti. »): the EFL's own channel,
    # read for the Carabao Cup already; its games at football-data.org (ELC).
    {"key": "championship", "name": "Championship", "sport": "football", "color": "#1F2A5C"},
    # Scotland's first division, with it: the league's own channel (blocked at home the day of the game), and the few
    # games Premier Sports shows the UK and Ireland; its games at fixturedownload.com (schedules.scotprem).
    {"key": "scotprem", "name": "Scottish Premiership", "sport": "football", "color": "#0B2A6F"},
    {"key": "ligaportugal", "name": "Liga Portugal", "sport": "football", "color": "#0A2240"},
    {"key": "saudi", "name": "Saudi Pro League", "sport": "football", "color": "#00843D"},
    {"key": "superlig", "name": "Süper Lig", "sport": "football", "color": "#E30A17"},
    {"key": "proleague", "name": "Pro League", "sport": "football", "color": "#1B1F4B"},
    {"key": "gsl", "name": "Super League", "sport": "football", "color": "#0D5EAF"},
    {"key": "ligamx", "name": "Liga MX", "sport": "football", "color": "#1B3A2F"},
    {"key": "mls", "name": "MLS", "sport": "football", "color": "#001F5B"},
    {"key": "lpf", "name": "Liga Profesional", "sport": "football", "color": "#6CACE4"},
    {"key": "brasileirao", "name": "Brasileirão", "sport": "football", "color": "#009C3B"},
    {"key": "j1", "name": "J1 League", "sport": "football", "color": "#E60012"},
    {"key": "thaileague", "name": "Thai League 1", "sport": "football", "color": "#1C2F6B"},
    {"key": "vleague", "name": "V.League 1", "sport": "football", "color": "#C8102E"},
    # Indonesia's Super League (the user, 27 Dec 2026: « oui, allons-y »; scope's 2026-12-27-super-league-indonesie.md).
    # Greece's is « Super League » already: this one keeps its sponsor's name, as its own channels write it.
    {"key": "idsl", "name": "BRI Super League", "sport": "football", "color": "#C8102E"},
    # Basketball in Europe: only counted when the title names the league (classify.KEYWORD_ONLY).
    {"key": "betclicelite", "name": "Betclic Élite", "sport": "basketball", "color": "#1A2A5E"},
    {"key": "euroleague", "name": "EuroLeague", "sport": "basketball", "color": "#F05A22"},
    # The UEFA cups: detected from the competition named in the title (classify.CUPS).
    {"key": "ucl", "name": "Champions League", "sport": "football", "color": "#0A1F5C"},
    {"key": "uel", "name": "Europa League", "sport": "football", "color": "#F26B1D"},
    {"key": "uecl", "name": "Conference League", "sport": "football", "color": "#16A34A"},
    {"key": "unl", "name": "Nations League", "sport": "football", "color": "#1E3A8A"},
    {"key": "aseancup", "name": "ASEAN Cup", "sport": "football", "color": "#0B6E4F"},
    # The national cups of the big five (the user, 19 Dec 2026), the DFB-Pokal among them although its own channel
    # refuses the embedded player (« ralenti enverra vers youtube, aucun problème avec cela »): their ties come
    # from Wikipedia's season pages (cups.py), a video joins one by its clubs' names.
    {"key": "facup", "name": "FA Cup", "sport": "football", "color": "#C8102E"},
    {"key": "carabao", "name": "Carabao Cup", "sport": "football", "color": "#00A650"},
    {"key": "copadelrey", "name": "Copa del Rey", "sport": "football", "color": "#B8860B"},
    {"key": "coppaitalia", "name": "Coppa Italia", "sport": "football", "color": "#00794C"},
    {"key": "cdf", "name": "Coupe de France", "sport": "football", "color": "#1F3A93"},
    {"key": "pokal", "name": "DFB-Pokal", "sport": "football", "color": "#1A8F3C"},
    # Rugby union: only counted when the title names the competition, or on its own channel.
    {"key": "top14", "name": "Top 14", "sport": "rugby", "color": "#0B3D91"},
    {"key": "championscup", "name": "Champions Cup", "sport": "rugby", "color": "#00205B"},
    {"key": "challengecup", "name": "Challenge Cup", "sport": "rugby", "color": "#6D2077"},
    {"key": "sixnations", "name": "Six Nations", "sport": "rugby", "color": "#0E4C92"},
    {"key": "nationschamp", "name": "Nations Championship", "sport": "rugby", "color": "#7A1E3A"},
    # Tennis: the Australian Open's singles, men and women; the players come from the organiser's draws
    # (schedules.ao), one video per game on its own channel.
    {"key": "ao", "name": "Australian Open", "sport": "tennis", "color": "#0091D2"},
    # MMA (the user, 19 Dec 2026: « je valide la maquette. »): each league is a competition; its nights and their
    # cards come from Wikipedia (mma.py), a video joins a bout by its two fighters' names. In nobody's defaults.
    {"key": "ufc", "name": "UFC", "sport": "mma", "color": "#D20A0A"},
    {"key": "pfl", "name": "PFL", "sport": "mma", "color": "#1565C0"},
    {"key": "oktagon", "name": "Oktagon", "sport": "mma", "color": "#F2A900"},
    {"key": "cagewarriors", "name": "Cage Warriors", "sport": "mma", "color": "#8B1E2D"},
]
if NORTH_AMERICA_OPEN:
    LEAGUES[1:1] = NORTH_AMERICA  # right after the NBA
LEAGUE_KEYS = [lg["key"] for lg in LEAGUES]

# The ready-made choices of Settings > Leagues, in the order of their home rows; "all" is every
# league (Scout's order, then the rest). The apps follow these lists from the feed, so a league
# added here reaches users of the preset without an app update. The first five of each are the
# big five: the user's country's league goes right after them (HOME_LEAGUES).
PRESETS = {
    "essential": ["epl", "laliga", "seriea", "bundesliga", "ligue1", "ucl"],
    # Starts like Essential, so the Champions League comes before the other leagues.
    "scout": ["epl", "laliga", "seriea", "bundesliga", "ligue1", "ucl",
              "eredivisie", "ligaportugal", "superlig", "proleague", "gsl",
              "uel", "uecl", "unl",
              "saudi", "j1",
              # Every CONCACAF and CONMEBOL league.
              "mls", "ligamx", "brasileirao", "lpf"],
}

# The United States' and Canada's own order (the user, 20 Dec 2026: « NFL, NBA, NHL, MLB (quand ça sera en place) et
# MLS »): the NFL first, so that it has its row on a TV's home, which shows eight.
_NA_HOME = [k for k in ("nfl", "nba", "nhl", "mls") if NORTH_AMERICA_OPEN or k not in _NA_KEYS]
# The country's own football league, by the device's country: one among the big five comes first,
# any other is added to Essential and Scout right after the big five.
# With it, the country's cup (the user, 19 Dec 2026: « oui pour l'arbre et la coupe de son pays par défaut »): the
# other cups, and the Carabao Cup, stay in « + Ajouter des ligues ».
HOME_LEAGUES = {
    "GB": ["epl", "facup", "championship", "scotprem"], "ES": ["laliga", "copadelrey"], "IT": ["seriea", "coppaitalia"],
    "DE": ["bundesliga", "pokal"], "FR": ["ligue1", "cdf"],
    "TH": ["thaileague"], "VN": ["vleague"], "ID": ["idsl"], "MX": ["ligamx"],
    # The NHL and the NFL as the NBA (the user, 20 Dec 2026, to UX's second question: « Oui. »), once they are open.
    "US": _NA_HOME,
    "CA": _NA_HOME,
    "BR": ["brasileirao"], "AR": ["lpf"], "PT": ["ligaportugal"], "NL": ["eredivisie"],
    "TR": ["superlig"], "SA": ["saudi"], "BE": ["proleague"], "GR": ["gsl"],
    "JP": ["j1"],
}
assert all(k in LEAGUE_KEYS for keys in [*PRESETS.values(), *HOME_LEAGUES.values()] for k in keys)


# The Super League's games on its two channels, on the normalised title (see the sources): never the third division,
# the women's league or the cup, whose rounds are « Matchweek » and « Gameweek ».
_IDSL = r"^(?!.*(?:nusantara|women|\bcup\b)).*\bvs\b.*"
_IDSL_OWN = _IDSL + r"(?:\b(?:pekan|week) ?\d|bri super league)"
_IDSL_TV = _IDSL + r"\bhighlights?\b.*bri super league"


@dataclass(frozen=True)
class Source:
    key: str
    name: str
    channel_id: str
    lang: str  # default language of the channel ("multi" = detect per video)
    country: str
    leagues: tuple = field(default_factory=tuple)
    official: bool = False  # league's own channel
    # The description's first line is checked for other competitions, unless it is an ad
    # for whatever the channel streams this week (FPT: "XEM TRỌN VẸN U17 WORLD CUP...").
    check_description: bool = True
    # Reject titles naming another year than this season's: channels that fill the gaps between
    # rounds with old games ("Clermont vs Leicester 2022 | ... Highlights").
    this_season_only: bool = False
    # Titles that only give the score ("CHIVAS 1-1 MONTERREY | ..."): a score counts as "highlights".
    score_titles: bool = False
    # A club's channel kept for one competition only ("ucl"): everything else it posts is dropped,
    # and so are its vlogs, warm-ups and interviews that name the competition (see classify).
    only: tuple = field(default_factory=tuple)
    # A broadcaster followed for the national cups alone (the foreign rights holders of scope's table): what it
    # posts of the leagues is left out, until someone decides to follow it for them too.
    cups_only: bool = False
    # False when the channel's videos are refused by the embedded player although the API calls them embeddable
    # (error 150 on playing): the apps then send them to YouTube straight away. Checked from France on 14 Dec 2026,
    # three recent videos per channel, all refused (UX's « prêt pour Wiloo » report, point 2).
    embed: bool = True
    # The channel's name at the end of each title ("... - PAOK TV"), cut before reading the teams:
    # a club's name in it would pass for the opponent.
    tail: str = ""
    # title_must alone says the video is a game's summary: the channel posts nothing else in that shape, and
    # spells the word loosely or leaves it out (Liga1Match: « Higlight », « Mini Match », « A vs B | Pekan 15 »).
    summary_by_title: bool = False
    # A regex on the title as written: a video in that shape, [summary_min] seconds long at least, is a game's
    # summary although no word says so (CANAL+ Sport: « Le DERNIER match de l'année, un RENVERSANT Aston Villa /
    # Liverpool - Premier League 2026-27 (J18) », 9 min, where it mostly writes « Le résumé de … »).
    summary_shape: str = ""
    summary_min: int = 420
    # Leagues tried when the video is nothing of the channel's own (the EFL: the cup first, then the Championship)
    also: tuple = field(default_factory=tuple)
    # A channel posting each game in several languages: a word of the title gives the language,
    # before YouTube's audio language (often "en", whatever is spoken). {"samenvatting": "nl"}
    title_langs: dict = field(default_factory=dict)
    # A regex the normalized title must match: a channel posting several divisions with the same
    # clubs (the J.League's Japanese channel: J1, J2, J3 and U-21 sides, " j1 " keeps the J1).
    title_must: str = ""
    # A broadcaster whose titles name the two sides but not the competition (Premier Sports: « HIGHLIGHTS | Lyon
    # 35-22 Toulouse | … », rugby): the description's first line does, always in the same words (« Highlights
    # from Lyon 35-22 Toulouse, TOP 14, 12/12/2026 »). The video is kept only when that line names one of
    # the channel's competitions, and for that one.
    fixture_line: bool = False
    # A broadcaster whose titles wrap the game in headlines (« ¡El 'Millonario' es campeón! », « POR PENALES, … »)
    # that name other clubs and words meaning something else elsewhere (Fox Deportes, TNT Sports Argentina): only
    # the part that carries the score (« RIVER PLATE 6-1 INDEPENDIENTE », « #River 6-1 #Independiente ») is read
    # for the sides, with the parts naming one of the channel's competitions; title_must still reads the whole.
    score_part: bool = False
    # A tennis channel: « X v Y Highlights | Australian Open 2026 Quarterfinal », the players matched
    # against the organiser's draws (classify.tennis, build.group_matches).
    tennis: bool = False
    # An MMA channel: its videos are matched against the cards of its leagues' nights (classify.mma, mma.resolve).
    mma: bool = False
    # A channel of several sports whose MMA videos are told by their title (緯來體育台: « 【UFC終極格鬥冠軍賽】… », beside
    # the NBA): a regex on the normalized title; those videos go the MMA way, on the channel's MMA leagues.
    mma_titles: str = ""


# What Fox Deportes and TNT Sports Argentina post beside our leagues with the same clubs: the super cups, the
# continental cups, the reserves' and the women's leagues. The Trofeo de Campeones stays with the Liga Profesional,
# which organises it and files it on its own channel (scope, 24 Dec 2026).
_NOT_OURS = (r"(?!.*\b(super ?cup|supercopa|copa argentina|libertadores|sudamericana|recopa"
             r"|proyeccion|femenil|femenina|sub ?\d\d)\b)")

SOURCES = [
    # --- English ---------------------------------------------------------
    Source("nba", "NBA", "UCWJ2lWNubArHWmf3FIHbfcQ", "en", "US", ("nba",), True),
    Source("pl", "Premier League", "UCG5qGWdu8nIRZqJ_GgDwQ-w", "en", "GB", ("epl",), True),
    # The NHL's and the NFL's own channels: a summary of every game (« Islanders vs. Golden Knights | NHL Highlights |
    # Dec 18, 2026 », 10 min; « San Francisco 49ers vs Los Angeles Chargers Highlights | 2026 NFL Season Week 15 »,
    # 14 min) among lone goals, clips, shows, previews and whole games, all left out (classify.north_america).
    # Playable everywhere, the NHL's but in Russia and Belarus (scope's AJOUTS, 20 Dec 2026).
    Source("nhl", "NHL", "UCqFMzb-4AUf6WAIbl132QKA", "en", "US", ("nhl",), True),
    Source("nfl", "NFL", "UCDVYQ4Zhbm3S2dlz7P1GBDg", "en", "US", ("nfl",), True),
    Source("skyfootball", "Sky Sports Football", "UCZ7wY7MRDSygp63HIEfdQZA", "en", "GB",
           ("bundesliga", "ligue1", "laliga", "seriea")),
    # Premier Sports (the user, 24 Dec 2026, « Q1) oui »; scope's proposal 28ad0f14): a second version for the
    # Champions Cup, half of the Top 14 and the Coppa Italia, and LaLiga games readable in the UK and Ireland.
    # Only its « HIGHLIGHTS | … » titles: its interviews and reactions name clubs and scores too.
    Source("premiersports", "Premier Sports", "UCTj2CVogkBMbPejYWPh9GmA", "en", "GB",
           ("laliga", "top14", "championscup", "challengecup", "copadelrey", "coppaitalia", "scotprem"),
           fixture_line=True, title_must=r"^ ?highlights "),
    # The SPFL's own channel: « Celtic 1-1 Motherwell | HIGHLIGHTS | William Hill Premiership ». Its second division
    # (« William Hill Championship »), its League Cup, its weekly round-up and its clips are left out.
    Source("spfl", "SPFL", "UCakRszbIjjGYtFrDPeg5Ieg", "en", "GB", ("scotprem",), True,
           title_must=r" highlights william hill premiership"),
    # Second versions from abroad (scope's proposals of 24 Dec 2026, the user's « oui, groupé avec premier sports » and
    # « Q1) oui puis envoi groupé »). FloRugby (US, CA): 5-minute summaries of both European cups, « X vs Y Highlights |
    # Round 2 Investec Champions Cup 2026-27 »; its plays in capitals of under 2 minutes and its Top 14 clips are not
    # summaries. SuperSport (South Africa, 49 African countries): « X v Y | Match Highlights | Champions Cup », when a
    # South African side plays, among football and the URC.
    Source("florugby", "FloRugby", "UC3Mj0nm-7grOYZuqgo-LhmQ", "en", "US", ("championscup", "challengecup"),
           title_must=r" highlights ", this_season_only=True),
    Source("supersport", "SuperSport", "UCZH6G3Z5XINU6r92QN1l5Lw", "en", "ZA", ("championscup", "challengecup"),
           title_must=r" match highlights .*(champions|challenge) cup"),
    Source("skypl", "Sky Sports Premier League", "UCNAf1k0yIjyGu3k9BwAg3lg", "en", "GB", ("epl",)),
    Source("nbcsports", "NBC Sports", "UCqZQlzSHbVJrwrn5XvzrzcA", "en", "US", ("epl",)),
    Source("golazo", "CBS Sports Golazo", "UCET00YnetHT7tOpu12v8jxg", "en", "US", ("seriea",)),
    Source("beinusa", "beIN SPORTS USA", "UC0YatYmg5JRYzXJPxIdRd8g", "en", "US", ("ligue1", "superlig")),
    Source("espnfc", "ESPN FC", "UC6c1z7bA__85CIWZ_jpCK-Q", "en", "US", ("laliga", "bundesliga")),
    Source("daznfootball", "DAZN Football", "UCSZ21xyG8w_33KriMM69IxQ", "en", "INT",
           ("seriea", "bundesliga")),
    Source("bundesliga", "Bundesliga", "UC6UL29enLNe4mqwTfAyeNuw", "en", "DE", ("bundesliga",), True),
    Source("seriea", "Serie A", "UCBJeMCIeLQos7wacox4hmLQ", "multi", "IT", ("seriea",), True),
    # The cups' own channels (scope's study, 18 Dec 2026): one summary per tie, played in 249 countries, embeddable.
    # The EFL's titles do not name the cup (« Fleetwood Town v Everton Highlights »), and it posts its three
    # leagues too: a video joins a Carabao Cup tie only when both its clubs play it that week.
    Source("facup", "The Emirates FA Cup", "UCChcWqwYXCEs657MQ00qVWA", "en", "INT", ("facup",), True),
    # A video that is no tie of the cup is then read as a Championship game (also): both clubs among its 24, and a
    # fixture of the league that week (build.FD_INDEX) — League One's and League Two's games fit neither.
    Source("efl", "EFL", "UCCmo_NIuQR5eU4AvBa6sEQQ", "en", "INT", ("carabao",), True, also=("championship",)),
    Source("rfef", "RFEF", "UCQBxzdEPXjy05MtpfbdtMxQ", "es", "INT", ("copadelrey",), True),
    # The cups' domestic and foreign broadcasters (the user, 19 Dec 2026: « de leur diffuseur domestique, mais
    # également des diffuseurs étrangers »; scope's table in perimetre/AJOUTS.md). The DFB's and France TV's
    # videos refuse the embedded player: they open in YouTube. Sky Sport DE refuses it video by video
    # (status.embeddable, read for every video).
    Source("germanfootball", "German Football", "UC7am34-1rGU_ky1vWYnoOJQ", "en", "INT", ("pokal",), True, embed=False),
    Source("francetv", "France tv sport", "UCRm-DLbhzojKd10edotYxMg", "fr", "FR", ("cdf",), embed=False),
    # TNT Sports Football (UC4i_9WvfPRTuRWEaWyfKuFw) is left out: for the men's FA Cup it posts one compilation
    # per round (27 min), which belongs to no tie; its per-game summaries are the women's cup.
    Source("beinnz", "beIN SPORTS NZ", "UCHb1M5Q_v4O42HP8s-ysP0A", "en", "NZ", ("facup", "carabao"), cups_only=True),
    Source("espndeportes", "ESPN Deportes", "UC08mnbiC4FykqpHqbEWgFcg", "es", "US", ("carabao", "copadelrey"),
           cups_only=True),
    Source("espnmx", "ESPN MX", "UC4vmPjKs8tJM0HMd9JmgZ-g", "es", "MX", ("carabao", "pokal"), cups_only=True),
    Source("lequipe", "L'ÉQUIPE", "UCyIV8rkza5Uk_sJIhqilBvQ", "fr", "FR", ("pokal",), cups_only=True),
    Source("stansport", "Stan Sport", "UC0jPwNs4B7yJySNewHan5hQ", "en", "AU", ("epl",)),
    Source("beinau", "beIN SPORTS Australia", "UCsY7UM8d2sGHhWP_nj7WYjQ", "en", "AU",
           ("laliga", "seriea", "bundesliga")),
    Source("euroleague", "EuroLeague", "UCGr3nR_XH9r6E5b09ZJAT9w", "en", "INT", ("euroleague",), True),
    Source("skweek", "SKWEEK", "UCa1NaF2myQnKTLb-qdwstJw", "en", "INT", ("euroleague",)),
    # Both cups, French ("Résumés vidéo", "Temps forts": France only) and English ("Extended",
    # "Instant Highlights": blocked in France, the US, Canada, Australia, NZ, Japan, South Africa).
    Source("epcr", "Investec Champions Cup & EPCR Challenge Cup", "UCqn9RhigXvnvVUkKm5iAjxg", "multi", "INT",
           ("championscup", "challengecup"), True, this_season_only=True),
    Source("sixnations", "Six Nations Rugby", "UCL5bAcVfbxSAs-UM5f5ncWg", "en", "INT", ("sixnations",), True),
    Source("nationschamp", "Nations Championship", "UCMDN3VEKhM1LIJTDtGd7_Hw", "en", "INT", ("nationschamp",), True),
    # Premier League clubs: their extended highlights are open everywhere, when the broadcasters'
    # are geo-blocked. Not listed (Dec 2026): Aston Villa, Bournemouth, Crystal Palace, Ipswich and
    # Leeds post almost no highlights a title can match.
    Source("arsenal", "Arsenal", "UCpryVRk_VDudG8SHXgWcG0w", "en", "GB", ("epl",)),
    Source("brentford", "Brentford FC", "UCAalMUm3LIf504ItA3rqfug", "en", "GB", ("epl",)),
    Source("brighton", "Brighton & Hove Albion", "UCf-cpC9WAdOsas19JHipukA", "en", "GB", ("epl",)),
    Source("chelsea", "Chelsea FC", "UCU2PacFf99vhb3hNiYDmxww", "en", "GB", ("epl",)),
    Source("coventry", "Coventry City", "UCch_NWdo3JWKngAyO9XlycA", "en", "GB", ("epl",)),
    Source("everton", "Everton", "UCtK4QAczAN2mt2ow_jlGinQ", "en", "GB", ("epl",)),
    Source("fulham", "Fulham", "UC2VLfz92cTT8jHIFOecC-LA", "en", "GB", ("epl",)),
    Source("hullcity", "Hull City", "UC8MRV5E-Bi5qWomGjOF0ZQg", "en", "GB", ("epl",)),
    Source("liverpool", "Liverpool FC", "UC9LQwHZoucFT94I2h6JOcjw", "en", "GB", ("epl",)),
    Source("mancity", "Man City", "UCkzCjdRMrW2vXLx8mvPVLdQ", "en", "GB", ("epl",)),
    Source("manutd", "Manchester United", "UC6yW44UGJJBvYTlfC7CRg2Q", "en", "GB", ("epl",)),
    Source("newcastle", "Newcastle United", "UCywGl_BPp9QhD0uAcP2HsJw", "en", "GB", ("epl",)),
    Source("forest", "Nottingham Forest", "UCyAxjuAr8f_BFDGCO3Htbxw", "en", "GB", ("epl",)),
    Source("sunderland", "Sunderland AFC", "UCrw-7k6yJc0EMJdf-0BAkoQ", "en", "GB", ("epl",)),
    Source("spurs", "Tottenham Hotspur", "UCEg25rdRZXg32iwai6N6l0w", "en", "GB", ("epl",)),
    # Champions League clubs, for their C1 highlights only: 1-2 minutes, open everywhere and
    # playable in Ralenti, when CANAL+ (all the C1 rights in France) posts one or two games a round.
    Source("bayern", "FC Bayern", "UCZkcxFIsqW5htimoUQKA0iA", "en", "DE", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("leipzig", "RB Leipzig", "UCkZwB4IGoNBvRmVT2gaO4XA", "en", "DE", ("ucl",), this_season_only=True, only=("ucl",)),
    # PSG titles its highlights with the score only ("... I PSG 6-1 BRATISLAVA").
    Source("psg", "PSG", "UCt9a_qP9CqHCNwilf-iULag", "fr", "FR", ("ucl",), this_season_only=True, score_titles=True,
           only=("ucl",)),
    Source("realmadrid", "Real Madrid", "UCWV3obpZVGgJ3j9FVhEjF2Q", "en", "ES", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("barca", "FC Barcelona", "UC14UlmYlSNiQCBe9Eookf_A", "en", "ES", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("atleti", "Atlético de Madrid", "UCuzKFwdh7z2GHcIOX_tXgxA", "en", "ES", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("astonvilla", "Aston Villa", "UCICNP0mvtr0prFwGUQIABfQ", "en", "GB", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("losc", "LOSC", "UCae9u1pNGzaklyZC8OKkeCQ", "fr", "FR", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("galatasaray", "Galatasaray", "UCQpeujIamj2ZOKXZnrxTRhA", "tr", "TR", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("fenerbahce", "Fenerbahçe", "UCgqlho3-8a6FmDqQm7Q6gJw", "tr", "TR", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("villarreal", "Villarreal CF", "UC0MLWyQ0L7uEZY8wbkDSTkw", "es", "ES", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("roma", "AS Roma", "UCLttSYJ6kPtlcurY96kXkQw", "it", "IT", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("slavia", "SK Slavia Praha", "UCPi3_GbTljPZ6b2Laiw-Z5g", "multi", "CZ", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("feyenoord", "Feyenoord", "UCg_DGzRRIQlXpHxCrMMiAIQ", "nl", "NL", ("ucl",), this_season_only=True, only=("ucl",)),
    Source("brugge", "Club Brugge", "UCr4sbmZGQY9T4p4KcknxSNw", "en", "BE", ("ucl",), this_season_only=True, only=("ucl",)),
    # Tennis: the Australian Open's own channel, two versions per singles game (3-4 and 8 min), open everywhere.
    Source("ausopen", "Australian Open", "UCeTKJSW1NTAkf27nNmjWt5A", "en", "AU", ("ao",), True, tennis=True),
    # MMA (scope's perimetre/etudes/2026-12-18-mma.md): the leagues' own channels, and the UFC's broadcasters in
    # the United States, France and the Netherlands (the user, 19 Dec 2026: the domestic and the foreign
    # broadcasters; one that refuses the embedded player opens YouTube). The UFC's recent videos play in the
    # Americas only. Oktagon's Czech and Slovak channel waits for Czech among the languages.
    Source("ufc", "UFC", "UCvgfXK4nTYKudb0rFR6noLA", "en", "US", ("ufc",), True, mma=True),
    Source("ufcparamount", "UFC on Paramount+", "UCS-uZIRjDlmyYHw2jUyCxzQ", "en", "US", ("ufc",), mma=True,
           title_must=r" highlights "),  # « … | A vs. B | UFC 335 Mini Fight Highlights »; the rest is interviews and debates
    Source("ufceurosport", "UFC op Eurosport", "UCoTDQKmywlUKKARUBYt-gSg", "nl", "NL", ("ufc",), mma=True),
    # Taiwan (the scope's AJOUTS, « le chinois traditionnel », 20 Dec 2026): only what we already cover. 緯來 posts a
    # summary of each NBA game it shows and of each UFC bout, among Taiwanese basketball, volleyball and talk shows;
    # DAZN Taiwan a summary of every LaLiga game among clips of everything else. Team names are in Chinese (teams._CHINESE).
    Source("videoland", "緯來體育台", "UC3P83RUWwKbZ4bkhNti4ZuQ", "zh", "TW", ("nba", "ufc"), check_description=False,
           title_must=r" (?:nba .*全場賽事精華|ufc .*賽事精華) ", mma_titles=r" ufc "),
    Source("dazntw", "DAZN Taiwan", "UCUQvHq78zYlM5Da79heC4Gw", "zh", "TW", ("laliga",), check_description=False,
           title_must=r" 西甲 .* game highlights "),
    Source("rmccombat", "RMC Sport Combat", "UCDqrC9HH1w7hyZCspmukU6A", "fr", "FR", ("ufc", "pfl"), embed=False, mma=True,
           title_must=r" resume | best of "),  # its summaries (« … ? (Résumé) »); the rest is talk shows
    Source("pfl", "PFL MMA", "UCPrONRG9hO1f-OrxW-WH-xg", "en", "US", ("pfl",), True, mma=True),
    Source("pfleurope", "PFL Europe", "UCCpJFBYHhRV3crya1I9-GDQ", "en", "GB", ("pfl",), True, mma=True),
    Source("pflmena", "PFL MENA", "UC3pBazMiNcMv5Xg1ewXT7Yw", "en", "SA", ("pfl",), True, mma=True),
    Source("oktagonde", "OKTAGON MMA Deutschland", "UCPDA6plTpy144szEE_lAw3A", "de", "DE", ("oktagon",), True, mma=True),
    Source("oktagonglobal", "OKTAGON MMA Global", "UC7y1hgxxuSAb-0i5WChFNrw", "en", "CZ", ("oktagon",), True, mma=True),
    Source("cagewarriors", "Cage Warriors", "UCg5E4hWlXrJX7Ukx80941FA", "en", "GB", ("cagewarriors",), True, mma=True),
    # --- French ----------------------------------------------------------
    Source("beinfr", "beIN SPORTS France", "UCfj4kQ6_mYO5r4hzX5KloVw", "fr", "FR",
           ("bundesliga", "ligue1"), embed=False),
    Source("daznfr", "DAZN France", "UC3ABnxyYGryqn2bSLyQKkYQ", "fr", "FR", ("laliga", "seriea", "betclicelite")),
    Source("canalsport", "CANAL+ Sport", "UC8ggH3zU61XO0nMskSQwZdA", "fr", "FR", ("epl",),
           summary_shape=r"(?i)^(?!.*ce que vous n.avez pas vu).* / .+ - Premier League 20\d\d[-/]\d\d \(J\d+\)\s*$"),
    Source("primefr", "Prime Video Sport France", "UCAbK-X3uoh2v9ytK4K0J3_Q", "fr", "FR", ("nba",)),
    Source("nbaextra", "NBA Extra - beIN SPORTS France", "UCcMGbm0EYWh1SZZ8MsM75tw", "fr", "FR", ("nba", "euroleague"), embed=False),
    # French-speaking Africa; its Premier League highlights are also open in France (not its Ligue 1).
    Source("canalafr", "CANAL+ Sport Afrique", "UCAr8_yIBSIEsZ5fTIIqIKGQ", "fr", "FR", ("epl", "ligue1", "laliga")),
    Source("ligue1", "Ligue 1 McDonald's", "UCQsH5XtIc9hONE1BQjucM0g", "fr", "FR", ("ligue1",), True, embed=False),
    Source("top14", "TOP 14", "UCWrD2VhZdO-_W8QDBxiXmeg", "fr", "FR", ("top14",), True),
    # --- Spanish ---------------------------------------------------------
    Source("laliga", "LaLiga", "UCTv-XvfzLX3i4IGWAm4sbmA", "es", "ES", ("laliga",), True, embed=False),
    Source("dazns", "DAZN España", "UCK-mxP4hLap1t3dp4bPbSBg", "es", "ES",
           ("laliga", "epl", "seriea", "bundesliga")),
    Source("espnfans", "ESPN Fans (LatAm)", "UCFmMw7yTuLTCuMhpZD5dVsg", "es", "LATAM",
           ("laliga", "seriea")),
    # --- German ----------------------------------------------------------
    Source("skyde", "Sky Sport DE", "UCuOwl-VgqBHOzR8hWnonBcA", "de", "DE", ("nba", "bundesliga", "epl")),
    Source("sportschau", "Sportschau", "UCRFsyeKu07-LnHDG44O6uCA", "de", "DE", ("bundesliga",)),
    Source("daznde", "DAZN Deutschland", "UC-xsrwf4kG4b_SZDiKIhZqw", "de", "DE", ("bundesliga",)),
    # --- Italian ---------------------------------------------------------
    Source("skyit", "Sky Sport Italia", "UCAvNr5DMVncoJnJAotXOjOQ", "it", "IT",
           ("seriea", "bundesliga", "epl")),
    # --- Portuguese ------------------------------------------------------
    Source("sporttv", "SPORT TV", "UCINrlkmrXi4a-kOl6unb51A", "pt", "PT", ("ligaportugal",), embed=False),
    Source("sportingcp", "Sporting CP", "UCnJj6L93JX3Jrhzv81ayywA", "pt", "PT", ("ligaportugal",)),
    Source("benfica", "SL Benfica", "UC8zrah5cNf2c3jKKeD_Z3fw", "pt", "PT", ("ligaportugal",), embed=False),
    Source("cazetv", "CazéTV", "UCZiYbVptd3PVPf4f6eR6UaQ", "pt", "BR", ("laliga", "ligue1", "seriea")),
    Source("nbabrasil", "NBA Brasil", "UCsiCOcr5SZAWlJMfcw9P__w", "pt", "BR", ("nba",), True),
    # --- Belgium: the league's own channel, every game in French and Dutch, open everywhere ---
    # (it also posts the second division, Challenger Pro League: its clubs are not in TEAMS).
    Source("proleague", "Pro League", "UCZYeLruZnUvYvO6QRTiy88Q", "multi", "BE", ("proleague",), True,
           title_langs={"samenvatting": "nl", "doelpunten": "nl", "resume": "fr", "buts": "fr"}),
    # --- Greece: the rights are split club by club; about half the games, mostly in Greece -----
    # Magenta posts every sport in Greek (Greece only): its Super League only. ΣΠΟΡ FM TV
    # (Panathinaikos, Iraklis) also posts basketball with the same clubs' names.
    Source("magentagr", "Magenta Sport GR", "UCgMUmr7uLDalwVk63Sf6pBw", "el", "GR", ("gsl",),
           this_season_only=True, only=("gsl",)),
    Source("sporfm", "ΣΠΟΡ FM TV", "UCPRkLPtgLZR1jYPxcBluZJQ", "el", "GR", ("gsl",), this_season_only=True, only=("gsl",)),
    Source("paok", "PAOK FC", "UCInZnZ8JYwmIvs8gtNriwSQ", "el", "GR", ("gsl",), this_season_only=True, only=("gsl",),
           tail=r"[-|\s]*PAOK TV\s*$"),
    Source("aek", "AEK FC", "UCX8HprRO1BYnQ6Mu2nB9VsQ", "el", "GR", ("gsl",), this_season_only=True, only=("gsl",),
           tail=r"[-|\s]*(ΑΕΚ|AEK) F\.?C\.?\s*$"),
    # More versions for a league that seldom has two (the user to scope, 14 Dec 2026, perimetre/propositions/
    # 2026-12-14-chaines-ligues-une-version.md). Novasports (Greece only) posts one video a game, « Ατρόμητος -
    # Ολυμπιακός: 1-2 (MD 14, 13/12/2026) », and the Premier League, Bundesliga, Eredivisie... in Greek: its
    # Super League only. Panathinaikos posts « Panathinaikos v Aris (SLGR) | Highlights 06.12.26 », open everywhere.
    Source("novasports", "Novasports", "UCEIbXco8hU9oDHXGo1kwIlA", "el", "GR", ("gsl",), score_titles=True, this_season_only=True,
           only=("gsl",)),
    Source("pao", "Panathinaikos FC", "UCvDGYaeFq9sBdj0cGnZ_Uhg", "el", "GR", ("gsl",), this_season_only=True,
           only=("gsl",)),
    # --- Dutch -----------------------------------------------------------
    Source("espnnl", "ESPN NL", "UCXnPiEv1DoUCDAqDUXT9shQ", "nl", "NL", ("eredivisie",)),
    # --- Turkish ---------------------------------------------------------
    Source("beintr", "beIN SPORTS Türkiye", "UCPe9vNjHF1kEExT5kHwc7aw", "tr", "TR", ("superlig", "epl", "ligue1", "cdf")),
    Source("ssport", "S Sport", "UCpdSUUHlxMjO0c5824FGcsA", "tr", "TR", ("laliga", "nba", "carabao"), embed=False),
    # --- Arabic ----------------------------------------------------------
    Source("thmanyah", "Thmanyah Sports", "UCj-2hfXdYPPNcLqcBeW3y8g", "ar", "SA", ("saudi",)),
    # Abu Dhabi: Serie A in Arabic, playable everywhere (scope, 14 Dec 2026: « ad sports, bonne idée. à
    # intégrer. »). Titles give the score only (« نابولي 1 - 1 ميلان | الجولة 15 - الدوري الإيطالي … »);
    # the Serie A's name is required, and full games (« المباراة كاملة »), live streams (« مباشر ») and the
    # UAE league (« دوري أدنوك ») or the « Full-Time » show never name it.
    Source("adsports", "AD Sports", "UCF8Fpc7bPHC8Jrflci-mUiQ", "ar", "AE", ("seriea",), score_titles=True,
           title_must=r"^(?!.*(المباراه كامله|مباشر)).*الدوري الايطالي"),
    # beIN SPORTS MENA, Qatar: the Middle East and North Africa's rights holder, in Arabic, seen from its 23 countries
    # only (scope's proposal, the user, 26 Dec 2026: « oui, crée une table de correspondance des noms des clubs et
    # competitions dans différentes langues et alphabets »). Summaries are « ملخص مباراة A وB | competition - الجولة N »
    # (« ملخص لقاء » at times); the rest is clips, shows (« الحصاد ») and other sports. Names: names.json.
    Source("beinmena", "beIN SPORTS MENA", "UCJUCcJUeh0Cz2xyKwkw5Q1w", "ar", "QA",
           ("epl", "laliga", "superlig", "ligue1", "ucl", "uel", "uecl", "unl", "cdf", "carabao"),
           title_must=r"^ ملخص (مباراه|لقاء) "),
    # --- The Americas: the leagues' own channels, open everywhere; ge tv (Globo), Brazil only -------
    # Both descriptions open with boilerplate ("... y Liga BBVA Expansión MX") or the round
    # ("pasó a Cuartos"): the titles are enough.
    Source("ligamx", "LIGA BBVA MX", "UCq8BPLXtFeiSFOvmJrknWGg", "es", "MX", ("ligamx",), True, score_titles=True,
           check_description=False),
    Source("mls", "Major League Soccer", "UCSZbXT5TLLW_i-5W8FZpFsg", "en", "US", ("mls",), True),
    # The same, in Spanish (« Resumen de Partido: Vancouver Whitecaps FC vs. St. Louis CITY SC | … »), open everywhere.
    Source("mlses", "MLS Español", "UCiI2VXTiJW0erXRuuuo2ahQ", "es", "INT", ("mls",), True),
    # TV Azteca (Mexico only): the Liga MX games it airs, « Resumen | Cruz Azul vs Chivas | … | Liga MX » and
    # « RESUMEN EXTENDIDO »; not its halves (« RESUMEN PRIMER/SEGUNDO TIEMPO »).
    Source("aztecadeportes", "TV Azteca Deportes", "UCe3Ev4a4Sm9L5aO9sJJ_WXw", "es", "MX", ("ligamx",),
           check_description=False, title_must=r"^(?!.*\b(primer|segundo) tiempo\b)"),
    Source("lpf", "Liga Profesional de Fútbol", "UCJmCVoUfCBQb9lcfXIS8nXQ", "es", "AR", ("lpf",), True,
           score_titles=True, check_description=False),
    # Fox Deportes (the United States, in Spanish): « FC Juárez 3-3 Atlas FC | Jornada 17 | Liga MX | HIGHLIGHTS »,
    # « RIVER PLATE 4-0 BELGRANO | … | HIGHLIGHTS | Liga Argentina », « Al-Ittihad 4-4 Al-Shabab | RESUMEN | Jornada 9
    # | Saudi Pro League », 10 to 15 minutes, among lone goals (« GOL … »), shoot-outs, talk shows, the women's
    # Liga MX and the leagues of Colombia and Guatemala. TNT Sports Argentina (Argentina): « … | #River 6-1
    # #Independiente | Resumen », among streams of hours, press conferences, lone goals and the continental cups.
    Source("foxdeportes", "FOX Deportes", "UC-2hhqBG5Su7s91_HmhaODQ", "es", "US", ("ligamx", "lpf", "saudi"),
           score_part=True, check_description=False, title_must=r"^(?=.* (highlights|resumen) )" + _NOT_OURS),
    Source("tntar", "TNT Sports Argentina", "UCI5RY8G0ar-hLIaUJvx58Lw", "es", "AR", ("lpf",),
           score_part=True, check_description=False, title_must=r"^(?=.* resumen ?$)" + _NOT_OURS),
    Source("getv", "ge tv", "UCgCKagVhzGnZcuP9bSMgMCg", "pt", "BR", ("brasileirao",)),
    # --- Thai: most videos play in Thailand only (Monomax also in Cambodia, Laos, Myanmar) ----
    Source("monomax", "Monomax Sports", "UCRmaC25gopUxw-EOKbNm5Gg", "th", "TH", ("epl", "ligue1", "eredivisie")),
    Source("truevisions", "TrueVisions", "UCLFem49cKUGGzpZSUu9RhxQ", "th", "TH", ("seriea", "laliga")),
    Source("aisplay", "AIS PLAY", "UCdPDNbKJEjDZMDABQlZnedg", "th", "TH", ("thaileague", "bundesliga")),
    # --- Japan: the league's own international channel, every J1 game (about 10 min), in English,
    # open everywhere. It also posts J2, J3, U21, a weekly show, full matches and shorts.
    Source("jleague", "J.LEAGUE International", "UCmQp6ZaAejJKKkXc_Y_lh1A", "en", "JP", ("j1",), True,
           this_season_only=True, tail=r"^[^|]*\|\s*(?=[^|]+ vs\.? [^|]+ HIGHLIGHTS)"),  # the hook before the game
    # The league's own Japanese channel: one 3-minute highlight per game of J1, J2, J3 and U-21,
    # Japan only, Japanese commentary (no audio language declared: ja is set here). J1 only.
    Source("jleagueja", "Jリーグ公式ハイライト", "UCyzs0YrgWiL2wdROpajnO1Q", "ja", "JP", ("j1",), True,
           check_description=False, title_must=r" j1 リ"),
    Source("thaileague", "Thai League", "UCHTEwXoFZY8BZTGskr53zSQ", "th", "TH", ("thaileague",), True),
    # --- Vietnamese: FPT Play's channels, Vietnam only for the European games ------------
    Source("fptbongda", "FPT Bóng Đá", "UC4LvrpNXujjbGOS4RDvr41g", "vi", "VN", ("epl",), check_description=False),
    Source("fptbongdaviet", "FPT Bóng Đá Việt", "UCljFFNaQoJWeP91Bz4m_3bw", "vi", "VN", ("vleague",), check_description=False),
    Source("vleague", "V.League", "UC8YdpweymfuTSjIeFrIg3_A", "vi", "VN", ("vleague",), True),
    # --- Indonesian: the league's own channel and its broadcaster, both seen everywhere ---
    # Liga1Match also posts the women's league (« … | Indonesia Womens League 2026/27 | Week 12 »): the men's
    # summaries alone end with « | Highlight | Pekan 17 » (or « Higlight », « Week 13 », « Mini Match | Pekan 10 »
    # for a longer cut); its third division and its cup are left out (scope's survey, 27 Dec 2026). Indosiar posts twenty videos a day, soap operas and
    # talent shows, and three per game (« Line Up & Kick Off », « Hasil Akhir », « Highlights »).
    Source("liga1match", "Liga1Match", "UCyJejTAHiCrIRqWmFrbgQfQ", "id", "ID", ("idsl",), True,
           title_must=_IDSL_OWN, summary_by_title=True),
    Source("indosiar", "Indosiar", "UCYqOeAXJm8yV9sJ8Ud3cR7A", "id", "ID", ("idsl",),
           title_must=_IDSL_TV),
]

SOURCES_BY_KEY = {s.key: s for s in SOURCES}
# MMA is public since 0.26.0 (the user, 20 Dec 2026). False closes it again: its channels unread, its nights
# unfetched, the feed without it.
MMA_OPEN = True
# Channels built and waiting for their publication (the user's yes): not read, so the feed holds nothing of them.
# Taiwan's two (videoland, dazntw) are read since 21 Dec 2026 (the user: « Oui, tout, VPN chinois »).
PENDING_SOURCES: set = set()


def closed_leagues() -> set:
    """The leagues built and not published yet (NORTH_AMERICA_OPEN): the feed makes no game of them."""
    return set() if NORTH_AMERICA_OPEN else set(_NA_KEYS)


def live_sources() -> list:
    """The channels the crawler reads: not MMA's while it is closed, nor those of closed leagues alone."""
    closed = closed_leagues()
    return [s for s in SOURCES if (MMA_OPEN or not s.mma) and s.key not in PENDING_SOURCES
            and not (s.leagues and set(s.leagues) <= closed)]


LIVE_SOURCES = live_sources()
LANGUAGES = {"en": "English", "fr": "Français", "es": "Español", "de": "Deutsch", "it": "Italiano",
             "pt": "Português", "nl": "Nederlands", "tr": "Türkçe", "ar": "العربية",
             "th": "ไทย", "vi": "Tiếng Việt", "el": "Ελληνικά", "ja": "日本語", "zh": "中文", "id": "Bahasa Indonesia"}


# Short names for the TV screen, where the flag and language are shown separately.
SHORT_NAMES = {
    "ligamx": "Liga MX",
    "mls": "MLS",
    "lpf": "LPF",
    "getv": "ge tv",
    "monomax": "Monomax",
    "truevisions": "TrueVisions",
    "aisplay": "AIS PLAY",
    "thaileague": "Thai League",
    "fptbongda": "FPT Bóng Đá",
    "fptbongdaviet": "FPT Bóng Đá Việt",
    "vleague": "V.League",
    "liga1match": "Liga1Match",
    "nba": "NBA",
    "pl": "Premier League",
    "skyfootball": "Sky Sports",
    "skypl": "Sky Sports PL",
    "nbcsports": "NBC Sports",
    "golazo": "CBS Golazo",
    "germanfootball": "DFB", "francetv": "France tv", "beinnz": "beIN NZ",
    "espndeportes": "ESPN Deportes", "espnmx": "ESPN MX", "lequipe": "L'Équipe",
    "beinusa": "beIN US",
    "espnfc": "ESPN FC",
    "daznfootball": "DAZN",
    "bundesliga": "Bundesliga",
    "seriea": "Serie A",
    "stansport": "Stan Sport",
    "beinau": "beIN AU",
    "beinfr": "beIN FR",
    "daznfr": "DAZN FR",
    "euroleague": "EuroLeague",
    "skweek": "SKWEEK",
    "sixnations": "Six Nations",
    "epcr": "EPCR",
    "nationschamp": "Nations Championship",
    "top14": "TOP 14",
    "canalsport": "CANAL+",
    "primefr": "Prime Video",
    "ligue1": "Ligue 1",
    "nbaextra": "beIN FR NBA",
    "canalafr": "CANAL+ Afrique",
    "arsenal": "Arsenal",
    "brentford": "Brentford",
    "brighton": "Brighton",
    "chelsea": "Chelsea",
    "coventry": "Coventry",
    "everton": "Everton",
    "fulham": "Fulham",
    "hullcity": "Hull City",
    "liverpool": "Liverpool",
    "mancity": "Man City",
    "manutd": "Man United",
    "newcastle": "Newcastle",
    "forest": "Nottingham Forest",
    "sunderland": "Sunderland",
    "spurs": "Tottenham",
    "bayern": "FC Bayern", "leipzig": "RB Leipzig", "psg": "PSG", "realmadrid": "Real Madrid",
    "barca": "FC Barcelona", "atleti": "Atlético", "astonvilla": "Aston Villa", "losc": "LOSC",
    "galatasaray": "Galatasaray", "fenerbahce": "Fenerbahçe", "villarreal": "Villarreal", "roma": "AS Roma",
    "slavia": "Slavia Praha", "proleague": "Pro League", "jleague": "J.League", "magentagr": "Magenta GR", "sporfm": "ΣΠΟΡ FM",
    "paok": "PAOK", "aek": "AEK", "feyenoord": "Feyenoord", "brugge": "Club Brugge",
    "laliga": "LaLiga",
    "dazns": "DAZN ES",
    "espnfans": "ESPN LatAm",
    "skyde": "Sky DE",
    "sportschau": "Sportschau",
    "daznde": "DAZN DE",
    "skyit": "Sky IT",
    "sporttv": "SPORT TV",
    "sportingcp": "Sporting",
    "benfica": "Benfica",
    "cazetv": "CazéTV",
    "nbabrasil": "NBA Brasil",
    "espnnl": "ESPN NL",
    "beintr": "beIN TR",
    "ssport": "S Sport",
    "thmanyah": "Thmanyah",
    "adsports": "AD Sports",
}
