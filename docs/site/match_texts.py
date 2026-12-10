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
    "and": " and ", "and_again": ", and ", "fmt": {"short": "Goals", "extended": "Highlights", "condensed": "Condensed game"},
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
                       (["GB", "IE"], ["GG", "JE", "IM"], "the UK, Ireland and the Channel Islands"),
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

TEXTS = {"en": EN}
