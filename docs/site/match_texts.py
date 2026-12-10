"""The match pages' texts in each language but French (matches.py keeps French in its own code).

One table per language, all with the same keys. A tuple is (singular, plural), picked by plural().
Texts with {…} are filled by matches.py. A new language: copy "en", translate, add it to LANGS in
matches.py. The pages of a language other than French say where each version plays, with no country
taken as the reader's own; a small script adds "plays in your country" from geo.ralenti.app.
"""

EN = {
    "html_lang": "en", "og_locale": "en_GB", "home": "/en/", "vpn": "/en/vpn/",
    # Dates: weekdays from Monday, months from January.
    "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "days_short": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September",
               "October", "November", "December"],
    "months_short": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "long_date": "{wd} {d} {month} {y}",          # Saturday 13 December 2026
    "date": "{d} {month} {y}",                    # 13 December 2026
    "kickoff": "{date}, {hm} UTC",                # times are in UTC, said so
    "day_mon": "{d} {mon}",                       # 13 Dec
    "wd_day_mon": "{wd} {d} {mon}",               # Sat 13 Dec
    "wd_day": "{wd} {d}",                         # Saturday 13
    "span_month": "{a} – {b} {mon}",              # 4 – 6 Dec
    "span": "{a} – {b}",                          # 30 Oct – 2 Nov
    "about_hm": "about {h} hr {m} min", "about_h": "about {h} hr", "about_m": "about {m} min",
    "clock_midnight": "around midnight UTC", "clock": "around {h:02d}:00 UTC",
    # Words.
    "and": " and ", "fmt": {"short": "Goals", "extended": "Highlights", "condensed": "Condensed game"},
    "video": "Video",
    "lang": {"fr": "French", "en": "English", "es": "Spanish", "pt": "Portuguese", "de": "German",
             "it": "Italian", "nl": "Dutch", "tr": "Turkish", "ar": "Arabic", "th": "Thai", "vi": "Vietnamese",
             "el": "Greek", "ja": "Japanese"},
    # Our league key -> its name, and the same as said in a sentence ("the Premier League").
    "leagues": {"ligue1": ("Ligue 1", "Ligue 1"), "epl": ("Premier League", "the Premier League"),
                "laliga": ("LaLiga", "LaLiga"), "seriea": ("Serie A", "Serie A"),
                "bundesliga": ("Bundesliga", "the Bundesliga"), "eredivisie": ("Eredivisie", "the Eredivisie"),
                "ligaportugal": ("Liga Portugal", "Liga Portugal"), "brasileirao": ("Brasileirão", "the Brasileirão"),
                "ucl": ("Champions League", "the Champions League"), "uel": ("Europa League", "the Europa League"),
                "uecl": ("Conference League", "the Conference League")},
    "countries": {"ligue1": "France", "epl": "England", "laliga": "Spain", "seriea": "Italy",
                  "bundesliga": "Germany", "eredivisie": "Netherlands", "ligaportugal": "Portugal",
                  "brasileirao": "Brazil", "ucl": "Europe", "uel": "Europe", "uecl": "Europe"},
    # Where a version plays.
    "everywhere": "Plays everywhere", "plays_in": "Plays in {places}", "plays_in_n": "Plays in {n} countries",
    "all_but": "Everywhere but {places}", "all_but_n": "Everywhere but {n} countries",
    "more": "{list} and {n} more",
    # Countries said as English says them in a sentence (the others: country_names.json).
    "country_fix": {"US": "the US", "GB": "the UK", "NL": "the Netherlands", "DO": "the Dominican Republic",
                    "CF": "the Central African Republic", "CD": "DR Congo", "CG": "Congo", "AE": "the UAE",
                    "PH": "the Philippines", "BS": "the Bahamas", "GM": "the Gambia"},
    # A country and its territories, said once: (all of these, any of these, the words).
    "country_groups": [(["US"], ["GU", "MP", "PR", "VI", "AS", "UM"], "the US and its territories"),
                       (["GB", "IE"], ["GG", "JE", "IM"], ["the UK", "Ireland", "the Channel Islands"]),
                       (["FR"], ["GF", "GP", "MQ", "RE", "YT", "PM", "BL", "MF", "NC", "PF", "WF", "TF"],
                        "France and its overseas territories")],
    # Rounds.
    "matchday": "Matchday {n}", "md_short": "MD{n}", "league_phase": "League phase · Matchday {n}",
    "week_of": "Week of {date}",
    "stages": {"PLAYOFFS": "Play-offs", "LAST_16": "Round of 16", "QUARTER_FINALS": "Quarter-finals",
               "SEMI_FINALS": "Semi-finals", "FINAL": "Final"},
    "n_games": ("{n} game", "{n} games"), "n_goals": ("{n} goal", "{n} goals"),
    "n_versions": ("{n} version", "{n} versions"), "n_channels": ("{n} channel", "{n} channels"),
    "n_competitions": ("{n} competition", "{n} competitions"),
    "soon": {"FINISHED": "soon", "IN_PLAY": "live", "PAUSED": "live", "POSTPONED": "postponed",
             "SUSPENDED": "suspended", "CANCELLED": "cancelled"},
    "to_come": "to come", "under_way": "under way", "postponed_to": "postponed to {date}",
    "versions_short": "{n} v.",
    # The match page.
    "title": "{name}{score} highlights, {date} · {league}",
    "title_official": "{name}{score}, official highlights, {date} · {league}",
    "desc": "Every video of {name}, {league}, {date}: {n} versions, their language, length, and where each one plays.",
    "h1": "{name} highlights",
    "crumbs": "Breadcrumb", "matches": "Matches",
    "watch": "Watch", "official": "official",
    "others": ("{n} other version is in the table below.", "{n} other versions are in the table below."),
    "nowhere_all": 'Each version plays in some countries only: the channels keep their videos to their own. '
                   '<a href="{vpn}">What is a VPN for?</a>',
    "geo_some": ("{k} of the {n} versions plays in {c}.", "{k} of the {n} versions play in {c}."),
    "geo_none": 'None of the {n} versions plays in {c}. <a href="{vpn}">What is a VPN for?</a>',
    "geo_tag": "your country",
    "all_versions": "All versions ({n})",
    "th": ["Version", "Language", "Length", "Where it plays"],
    "summary": "The {name} highlights come in {versions}, posted by {channels} in {langs}. "
               "The longest runs {dur} ({channel}; {where}). ",
    "free": ("{n} of them plays everywhere.", "{n} of them play everywhere."),
    "free_none": "Each one plays in some countries only.",
    "checked": "Countries checked on {date}. A channel may change its restrictions or remove a video.",
    "cta_match": "All the highlights of {the} on your TV, without searching channel by channel.",
    "cta_list": "All these highlights on your TV, in the order of your leagues.",
    "discover": "Get Ralenti",
    "video_desc": "{name} ({league}): {fmt}, posted by {channel}.",
    # The game's sheet.
    "the_game": "The game", "stadium": "Stadium", "referee": "Referee", "halftime": "Half-time",
    "scorers": "Scorers", "table": "Table", "next": "Next game", "rank": "{pos}, {pts} pts",
    "goal_kind": {"PENALTY": " (pen.)", "OWN_GOAL": " (o.g.)"},
    # The stadiums' cities come in French (football-data, perimetre/stades.json): those English says otherwise.
    "cities": {"Londres": "London", "Athènes": "Athens", "Augsbourg": "Augsburg", "Bakou": "Baku",
               "Barcelone": "Barcelona", "Bologne": "Bologna", "Brême": "Bremen", "Côme": "Como",
               "Francfort": "Frankfurt", "Fribourg-en-Brisgau": "Freiburg", "Gênes": "Genoa", "Groningue": "Groningen",
               "Hambourg": "Hamburg", "La Corogne": "A Coruña", "La Haye": "The Hague", "Lisbonne": "Lisbon",
               "Malaga": "Málaga", "Mayence": "Mainz", "Nimègue": "Nijmegen", "Pampelune": "Pamplona",
               "Parme": "Parma", "Saint-Sébastien": "San Sebastián", "Séville": "Seville", "Valence": "Valencia",
               "Venise": "Venice"},
    # The round.
    "dont_miss": "Don’t miss:", "all_of": "All the highlights of {the}",
    # When the highlights in the page's language come (league page and /match/).
    "own_line": "highlights in English <em>{w}</em>",
    "own_short": "In English: <em>{w}</em>",
    "own_code": "EN",
    "after_game": "{about} after the game",
    "per_round": (", for {k} game a matchday", ", for {k} games a matchday"),
    "eta_first": "First videos, in {lang}: {about} after kick-off",
    "eta_others": "The other versions, in {lang}: {about} after kick-off",
    "schedule": "Schedule",
    # The league page.
    "season": "Season {y} · ",
    "earlier": "Earlier matchdays", "rounds": "Matchdays",
    "league_h1": "{name} highlights",
    "league_title": "{name} highlights: every video of every game · Ralenti",
    "league_desc": "The highlights of every {name} game, matchday by matchday, with all their versions and where each one plays.",
    "filter": "Filter by team", "filter_ph": "⌕ Filter by team…", "all_teams": "All teams", "pick_team": "Pick a team",
    # /match/.
    "listed": "listed · updated every 15 min",
    "find": "Find your team", "find_ph": "⌕ Find your team: PSG, Arsenal, Inter…",
    "weekend": "This weekend", "week": "This week", "week_sub": "When the highlights in English come",
    "season_over": "Season over",
    "groups": ["Leagues", "European cups", "Season over"],
    "index_h1": "Football highlights, game by game",
    "index_title": "Football highlights, game by game · Ralenti",
    "index_desc": "Premier League, LaLiga, Champions League… every game with all its video versions, and where each one plays.",
    "footer": 'Ralenti gathers the videos that leagues and broadcasters post on YouTube; it hosts none of them. '
              'Football data: <a href="https://www.football-data.org/">Football-Data.org</a>. · '
              '<a href="{home}">ralenti.app</a> · <a href="https://github.com/atchoupitchou/ralenti">source code</a>',
}


def ordinal_en(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


EN["ordinal"] = ordinal_en

ES = dict(EN)
ES.update({
    "html_lang": "es", "og_locale": "es_ES", "home": "/es/", "vpn": "/es/vpn/",
    "days": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
    "days_short": ["lun.", "mar.", "mié.", "jue.", "vie.", "sáb.", "dom."],
    "months": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
               "octubre", "noviembre", "diciembre"],
    "months_short": ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sept.", "oct.", "nov.", "dic."],
    "long_date": "{wd} {d} de {month} de {y}",    # sábado 13 de diciembre de 2026
    "date": "{d} de {month} de {y}",
    "about_hm": "unas {h} h {m} min", "about_h": "unas {h} h", "about_m": "unos {m} min",
    "clock_midnight": "hacia medianoche UTC", "clock": "hacia las {h:02d}:00 UTC",
    "and": " y ",
    "contract": [("de el ", "del "), ("a el ", "al ")],
    "fmt": {"short": "Goles", "extended": "Resumen", "condensed": "Partido condensado"},
    "video": "Vídeo",
    "lang": {"fr": "francés", "en": "inglés", "es": "español", "pt": "portugués", "de": "alemán",
             "it": "italiano", "nl": "neerlandés", "tr": "turco", "ar": "árabe", "th": "tailandés",
             "vi": "vietnamita", "el": "griego", "ja": "japonés"},
    "leagues": {"ligue1": ("Ligue 1", "la Ligue 1"), "epl": ("Premier League", "la Premier League"),
                "laliga": ("LaLiga", "LaLiga"), "seriea": ("Serie A", "la Serie A"),
                "bundesliga": ("Bundesliga", "la Bundesliga"), "eredivisie": ("Eredivisie", "la Eredivisie"),
                "ligaportugal": ("Liga Portugal", "la Liga Portugal"), "brasileirao": ("Brasileirão", "el Brasileirão"),
                "ucl": ("Champions League", "la Champions League"), "uel": ("Europa League", "la Europa League"),
                "uecl": ("Conference League", "la Conference League")},
    "countries": {"ligue1": "Francia", "epl": "Inglaterra", "laliga": "España", "seriea": "Italia",
                  "bundesliga": "Alemania", "eredivisie": "Países Bajos", "ligaportugal": "Portugal",
                  "brasileirao": "Brasil", "ucl": "Europa", "uel": "Europa", "uecl": "Europa"},
    "everywhere": "Se ve en todas partes", "plays_in": "Se ve en {places}", "plays_in_n": "Se ve en {n} países",
    "all_but": "En todas partes salvo {places}", "all_but_n": "En todas partes salvo {n} países",
    "more": "{list} y {n} más",
    "country_fix": {"US": "Estados Unidos", "GB": "Reino Unido", "CG": "Congo", "CD": "R. D. del Congo"},
    "country_groups": [(["US"], ["GU", "MP", "PR", "VI", "AS", "UM"], "Estados Unidos y sus territorios"),
                       (["GB", "IE"], ["GG", "JE", "IM"], ["Reino Unido", "Irlanda", "las islas del Canal"]),
                       (["FR"], ["GF", "GP", "MQ", "RE", "YT", "PM", "BL", "MF", "NC", "PF", "WF", "TF"],
                        "Francia y sus territorios de ultramar")],
    "matchday": "Jornada {n}", "md_short": "J{n}", "league_phase": "Fase liga · Jornada {n}",
    "week_of": "Semana del {date}",
    "stages": {"PLAYOFFS": "Play-off", "LAST_16": "Octavos de final", "QUARTER_FINALS": "Cuartos de final",
               "SEMI_FINALS": "Semifinales", "FINAL": "Final"},
    "n_games": ("{n} partido", "{n} partidos"), "n_goals": ("{n} gol", "{n} goles"),
    "n_versions": ("{n} versión", "{n} versiones"), "n_channels": ("{n} canal", "{n} canales"),
    "n_competitions": ("{n} competición", "{n} competiciones"),
    "soon": {"FINISHED": "pronto", "IN_PLAY": "en juego", "PAUSED": "en juego", "POSTPONED": "aplazado",
             "SUSPENDED": "suspendido", "CANCELLED": "cancelado"},
    "to_come": "por jugar", "under_way": "en juego", "postponed_to": "aplazado al {date}",
    "title": "{name}{score}: resumen en vídeo, {date} · {league}",
    "title_official": "{name}{score}: resumen oficial en vídeo, {date} · {league}",
    "desc": "Todos los vídeos de {name}, {league}, {date}: {n} versiones, su idioma, su duración y dónde se ve cada una.",
    "h1": "Resumen {name}",
    "crumbs": "Ruta de navegación", "matches": "Partidos",
    "watch": "Ver", "official": "oficial",
    "others": ("{n} versión más en la tabla de abajo.", "{n} versiones más en la tabla de abajo."),
    "nowhere_all": 'Cada versión solo se ve en algunos países: los canales reservan sus vídeos a su país. '
                   '<a href="{vpn}">¿Para qué sirve una VPN?</a>',
    "geo_some": ("{k} de las {n} versiones se ve en {c}.", "{k} de las {n} versiones se ven en {c}."),
    "geo_none": 'Ninguna de las {n} versiones se ve en {c}. <a href="{vpn}">¿Para qué sirve una VPN?</a>',
    "geo_tag": "tu país",
    "all_versions": "Todas las versiones ({n})",
    "th": ["Versión", "Idioma", "Duración", "Dónde se ve"],
    "summary": "El resumen de {name} existe en {versions}, publicadas por {channels} en {langs}. "
               "La más larga dura {dur} ({channel}; {where}). ",
    "free": ("{n} de ellas se ve en todas partes.", "{n} de ellas se ven en todas partes."),
    "free_none": "Cada una solo se ve en algunos países.",
    "checked": "Países comprobados el {date}. Un canal puede cambiar sus restricciones o retirar un vídeo.",
    "cta_match": "Todos los resúmenes de {the} en tu tele, sin buscar canal por canal.",
    "cta_list": "Todos estos resúmenes en tu tele, en el orden de tus ligas.",
    "discover": "Descubrir Ralenti",
    "video_desc": "{name} ({league}): {fmt}, publicado por {channel}.",
    "the_game": "El partido", "stadium": "Estadio", "referee": "Árbitro", "halftime": "Descanso",
    "scorers": "Goleadores", "table": "Clasificación", "next": "Próximo partido", "rank": "{pos}, {pts} pts",
    "goal_kind": {"PENALTY": " (pen.)", "OWN_GOAL": " (p. p.)"},
    "cities": {"Athènes": "Atenas", "Augsbourg": "Augsburgo", "Bakou": "Bakú", "Barcelone": "Barcelona",
               "Bologne": "Bolonia", "Brême": "Bremen", "Bruges": "Brujas", "Cologne": "Colonia", "Côme": "Como",
               "Florence": "Florencia", "Francfort": "Fráncfort", "Fribourg-en-Brisgau": "Friburgo",
               "Gênes": "Génova", "Groningue": "Groninga", "Hambourg": "Hamburgo", "La Corogne": "A Coruña",
               "La Haye": "La Haya", "Le Havre": "El Havre", "Lisbonne": "Lisboa", "Malaga": "Málaga",
               "Marseille": "Marsella", "Mayence": "Maguncia", "Milan": "Milán", "Monaco": "Mónaco",
               "Munich": "Múnich", "Naples": "Nápoles", "Nice": "Niza", "Nimègue": "Nimega",
               "Pampelune": "Pamplona", "Paris": "París", "Parme": "Parma", "Prague": "Praga", "Rome": "Roma",
               "Saint-Sébastien": "San Sebastián", "Séville": "Sevilla", "Strasbourg": "Estrasburgo",
               "Turin": "Turín", "Valence": "Valencia", "Venise": "Venecia", "Bergamo": "Bérgamo"},
    "dont_miss": "Imprescindible:", "all_of": "Todos los resúmenes de {the}",
    "own_line": "resúmenes en español <em>{w}</em>",
    "own_short": "En español: <em>{w}</em>",
    "own_code": "ES",
    "after_game": "{about} después del partido",
    "per_round": (", para {k} partido por jornada", ", para {k} partidos por jornada"),
    "eta_first": "Primeros vídeos, en {lang}: {about} después del inicio",
    "eta_others": "Las demás versiones, en {lang}: {about} después del inicio",
    "schedule": "Calendario",
    "season": "Temporada {y} · ",
    "earlier": "Jornadas anteriores", "rounds": "Jornadas",
    "league_h1": "Resúmenes de {the}",
    "league_title": "Resúmenes de {the}: todos los vídeos de cada partido · Ralenti",
    "league_desc": "Los resúmenes de cada partido de {the}, jornada a jornada, con todas sus versiones y dónde se ve cada una.",
    "filter": "Filtrar por equipo", "filter_ph": "⌕ Filtrar por equipo…", "all_teams": "Todos los equipos",
    "pick_team": "Elegir un equipo",
    "listed": "recopiladas · actualizado cada 15 min",
    "find": "Busca tu equipo", "find_ph": "⌕ Busca tu equipo: Real Madrid, Barça, Arsenal…",
    "weekend": "Este fin de semana", "week": "Esta semana", "week_sub": "Cuándo llegan los resúmenes en español",
    "season_over": "Temporada terminada",
    "groups": ["Ligas", "Copas de Europa", "Temporada terminada"],
    "index_h1": "Resúmenes de fútbol, partido a partido",
    "index_title": "Resúmenes de fútbol, partido a partido · Ralenti",
    "index_desc": "LaLiga, Premier League, Champions League… cada partido con todas sus versiones en vídeo y dónde se ve cada una.",
    "footer": 'Ralenti reúne los vídeos que las ligas y los canales publican en YouTube; no aloja ninguno. '
              'Datos de fútbol: <a href="https://www.football-data.org/">Football-Data.org</a>. · '
              '<a href="{home}">ralenti.app</a> · <a href="https://github.com/atchoupitchou/ralenti">código fuente</a>',
    "ordinal": lambda n: f"{n}.º",
})

TEXTS = {"en": EN, "es": ES}
