"""The NBA on the match pages (UX, the user 16 Dec 2026: ux/revues/2026-12-16-nba.md, branch ux b47e3f2).

What the football pages call a round is a night here: games tip off between 1 and 4:30 a.m. in Paris, so a night is
named by the evening it starts and the morning it ends (« Nuit de lundi à mardi 16 déc. »). The backend numbers them
(backend/highlights/schedules.nba_night) and sends the points by quarter (balldontlie). Standings are counted from
the games: there is no official table in the source, and ties do not always follow the NBA's tie-breakers.
"""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")

# Tricode: full name, conference, the sigle's background, letter and bottom stripe (UX's table), arena
# (Wikipedia, List of NBA arenas, read 16 Dec 2026).
TEAMS = {
    "ATL": ("Atlanta Hawks", "E", "#E03A3E", "#FFFFFF", "#C1D32F", "State Farm Arena"),
    "BOS": ("Boston Celtics", "E", "#007A33", "#FFFFFF", "#BA9653", "TD Garden"),
    "BKN": ("Brooklyn Nets", "E", "#000000", "#FFFFFF", "#FFFFFF", "Barclays Center"),
    "CHA": ("Charlotte Hornets", "E", "#1D1160", "#00A3AD", "#00788C", "Spectrum Center"),
    "CHI": ("Chicago Bulls", "E", "#CE1141", "#000000", "#000000", "United Center"),
    "CLE": ("Cleveland Cavaliers", "E", "#860038", "#FDBB30", "#FDBB30", "Rocket Arena"),
    "DAL": ("Dallas Mavericks", "W", "#00538C", "#FFFFFF", "#B8C4CA", "American Airlines Center"),
    "DEN": ("Denver Nuggets", "W", "#0E2240", "#FEC524", "#FEC524", "Ball Arena"),
    "DET": ("Detroit Pistons", "E", "#C8102E", "#FFFFFF", "#1D42BA", "Little Caesars Arena"),
    "GSW": ("Golden State Warriors", "W", "#1D428A", "#FFC72C", "#FFC72C", "Chase Center"),
    "HOU": ("Houston Rockets", "W", "#CE1141", "#FFFFFF", "#C4CED4", "Toyota Center"),
    "IND": ("Indiana Pacers", "E", "#002D62", "#FDBB30", "#FDBB30", "Gainbridge Fieldhouse"),
    "LAC": ("Los Angeles Clippers", "W", "#C8102E", "#FFFFFF", "#1D428A", "Intuit Dome"),
    "LAL": ("Los Angeles Lakers", "W", "#FDB927", "#552583", "#552583", "Crypto.com Arena"),
    "MEM": ("Memphis Grizzlies", "W", "#5D76A9", "#12173F", "#12173F", "FedExForum"),
    "MIA": ("Miami Heat", "E", "#98002E", "#F9A01B", "#F9A01B", "Kaseya Center"),
    "MIL": ("Milwaukee Bucks", "E", "#00471B", "#EEE1C6", "#EEE1C6", "Fiserv Forum"),
    "MIN": ("Minnesota Timberwolves", "W", "#0C2340", "#78BE20", "#78BE20", "Target Center"),
    "NOP": ("New Orleans Pelicans", "W", "#0C2340", "#C8A24B", "#C8102E", "Smoothie King Center"),
    "NYK": ("New York Knicks", "E", "#006BB6", "#F58426", "#F58426", "Madison Square Garden"),
    "OKC": ("Oklahoma City Thunder", "W", "#007AC1", "#FFFFFF", "#EF3B24", "Paycom Center"),
    "ORL": ("Orlando Magic", "E", "#0077C0", "#FFFFFF", "#C4CED4", "Kia Center"),
    "PHI": ("Philadelphia 76ers", "E", "#006BB6", "#FFFFFF", "#ED174C", "Xfinity Mobile Arena"),
    "PHX": ("Phoenix Suns", "W", "#1D1160", "#E56020", "#E56020", "Mortgage Matchup Center"),
    "POR": ("Portland Trail Blazers", "W", "#000000", "#E03A3E", "#E03A3E", "Moda Center"),
    "SAC": ("Sacramento Kings", "W", "#5A2D81", "#FFFFFF", "#63727A", "Golden 1 Center"),
    "SAS": ("San Antonio Spurs", "W", "#000000", "#FFFFFF", "#C4CED4", "Frost Bank Center"),
    "TOR": ("Toronto Raptors", "E", "#CE1141", "#FFFFFF", "#000000", "Scotiabank Arena"),
    "UTA": ("Utah Jazz", "W", "#3E2680", "#FFFFFF", "#000000", "Delta Center"),
    "WAS": ("Washington Wizards", "E", "#002B5C", "#FFFFFF", "#E31837", "Capital One Arena"),
}

# Games away from both arenas (Wikipedia: 2026–27 NBA season, 2026 NBA Cup, read 16 Dec 2026), by UTC day: Mexico
# City, Paris, Manchester. The NBA Cup's final is one too (Hinkle Fieldhouse). No arena is shown for them.
NEUTRAL = {("2026-11-07", frozenset({"DEN", "IND"})), ("2027-01-14", frozenset({"NOP", "SAS"})),
           ("2027-01-17", frozenset({"NOP", "SAS"}))}
PLAYOFFS_FROM = datetime(2027, 4, 17, tzinfo=timezone.utc)  # the 2026–27 season's page on Wikipedia

# « Résumés du Thunder », « des Lakers »: French puts an article before a franchise's name.
FR_SINGULAR = {"Thunder", "Heat", "Magic", "Jazz"}


def fr_de(name: str) -> str:
    return ("du " if name in FR_SINGULAR else "des ") + name


def is_nba(g: dict) -> bool:
    return bool((g.get("round") or {}).get("night"))


def morning(g: dict) -> datetime:
    """The night's morning in Paris (a 6 p.m. game on Christmas Day belongs to that night too)."""
    d = datetime.fromisoformat(g["date"].replace("Z", "+00:00")).astimezone(PARIS)
    return (d + timedelta(hours=12)).replace(hour=0, minute=0, second=0, microsecond=0)


def neutral(g: dict) -> bool:
    if (g.get("round") or {}).get("cup") == "Championship":
        return True
    d = datetime.fromisoformat(g["date"].replace("Z", "+00:00"))
    pair = frozenset((g["home"]["key"], g["away"]["key"]))
    return any((f"{x:%Y-%m-%d}", pair) in NEUTRAL for x in (d, d - timedelta(days=1), d + timedelta(days=1)))


def arena(g: dict) -> str | None:
    t = TEAMS.get(g["home"]["key"])
    return None if not t or neutral(g) else t[5]


def counts(g: dict) -> bool:
    """A game of the regular season's standings: played, not a playoff game nor the NBA Cup's final."""
    sc = g.get("score") or {}
    r = g.get("round") or {}
    return (g.get("status") == "FINISHED" and sc.get("home") is not None and not r.get("post")
            and r.get("cup") != "Championship")


def standings(games: list[dict], until: str | None = None) -> dict[str, list[tuple[str, int, int]]]:
    """Conference -> [(tricode, wins, losses)], best first, from the games played up to `until` (an ISO date)."""
    rec = {k: [0, 0] for k in TEAMS}
    seen = set()
    for g in games:
        if not counts(g) or (until and g["date"] > until) or g["slug"] in seen:
            continue
        seen.add(g["slug"])
        h, a, sc = g["home"]["key"], g["away"]["key"], g["score"]
        if h not in rec or a not in rec:
            continue
        win, lose = (h, a) if sc["home"] > sc["away"] else (a, h)
        rec[win][0] += 1
        rec[lose][1] += 1
    out = {}
    for conf in ("W", "E"):
        rows = [(k, w, l) for k, (w, l) in rec.items() if TEAMS[k][1] == conf]
        rows.sort(key=lambda r: (-(r[1] / (r[1] + r[2]) if r[1] + r[2] else 0), -r[1], r[2], TEAMS[r[0]][0]))
        out[conf] = rows
    return out


def rank_of(table: dict, key: str) -> tuple[str, int, int, int] | None:
    """(conference, rank, wins, losses)."""
    for conf, rows in table.items():
        for i, (k, w, l) in enumerate(rows, 1):
            if k == key:
                return conf, i, w, l
    return None


def sigle(key: str, big: bool = False) -> str:
    t = TEAMS.get(key)
    if not t:
        return ""
    style = f"background:{t[2]};color:{t[3]}" + ("" if big else f";box-shadow:inset 0 -3px 0 {t[4]}")
    return f'<span class="tri{" big" if big else ""}" style="{style}" aria-hidden="true">{key}</span>'


CSS = """
.tri { display: inline-block; box-sizing: border-box; min-width: 30px; padding: 5px 3px 7px; border-radius: 4px; text-align: center;
  font: 800 13px/1 "Big Shoulders", Impact, sans-serif; letter-spacing: .06em; flex: none; }
.tri.big { min-width: 0; padding: 0 .3em; font-size: 30px; line-height: 1.25; border-radius: 8px; vertical-align: .12em; margin-inline-end: .35em; }
.nba .r { grid-template-columns: 3rem 1fr 4.6rem 1fr 3.2rem; }
.tabs { display: inline-flex; gap: .2rem; padding: .25rem; border: 1px solid color-mix(in srgb, var(--ink) 14.12%, transparent); border-radius: 99px; margin: 1rem 0 .2rem; flex-wrap: wrap; }
.tabs button { font: 600 .88rem/1 Barlow, system-ui, sans-serif; padding: .5rem .95rem; border-radius: 99px; border: 0; background: none; color: var(--ink2); cursor: pointer; }
.tabs button.on { background: var(--accent); color: var(--on-accent); } .tabs button[disabled] { cursor: default; color: var(--ink2); }
.tabs button small { font-weight: 400; color: var(--muted); font-size: .78rem; }
.st { display: grid; grid-template-columns: 1fr 1fr; column-gap: 1.6rem; margin-top: .6rem; }
.st h3 { font: 800 1.2rem/1.1 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; margin: .4rem 0 .5rem; }
.st ol { list-style: none; margin: 0; padding: 0; }
.st li a { display: grid; grid-template-columns: 1.8rem auto 1fr auto; align-items: center; gap: .7rem; padding: .45rem .25rem;
  border-bottom: 1px solid var(--rule); color: var(--ink); text-decoration: none; font-size: .95rem; }
.st li a:hover { background: var(--pill); } .st li i { font-style: normal; color: var(--muted); font-size: .85rem; }
.st li em { font-style: normal; color: var(--ink3); font-variant-numeric: tabular-nums; }
.st li:nth-child(6), .st li:nth-child(10) { border-bottom: 1.5px dashed color-mix(in srgb, var(--ink) 33.33%, transparent); }
.stn { color: var(--muted); font-size: .85rem; max-width: 46rem; line-height: 1.5; margin: .3rem 0 0; }
.qt { border-collapse: collapse; font-variant-numeric: tabular-nums; margin: 0; width: auto; }
.qt th, .qt td { padding: .15rem .55rem; text-align: center; border: 0; font-size: .9rem; }
.qt th { color: var(--muted); font-weight: 600; } .qt td:first-child, .qt th:first-child { text-align: start; padding-inline-start: 0; }
.qt td:last-child { font-weight: 700; color: var(--ink); }
.tmsub { color: var(--muted); margin: .1rem 0 0; }
@media (max-width: 40rem) { .nba .r { grid-template-columns: 2.4rem 1fr 3.9rem 1fr 1.8rem; } .st { grid-template-columns: 1fr; } }
"""

# The words, French then the other languages of the match pages.
W = {
    "fr": {"night": "Nuit de {a} à {b} {d} {mon}", "night_long": "nuit du {a} au {b}", "dm": "{wd} {d}", "dmm": "{wd} {d} {month}",
           "standings": "Les 30 franchises", "west": "Conférence Ouest", "east": "Conférence Est",
           "note": "Le bilan de la saison régulière, compté d’après les matchs. Tirets : fin des places directes en playoffs (6) "
                   "puis du play-in (10). Chaque nom mène à la saison de la franchise.",
           "rs": "Saison régulière", "cup": "Coupe NBA", "po": "Playoffs", "po_from": "dès le {d} avril",
           "filter": "Filtrer par franchise", "filter_ph": "⌕ Filtrer par franchise…", "all_teams": "Toutes les franchises",
           "pick": "Choisir une franchise", "arena": "Salle", "quarters": "Par quart-temps", "ot": "Prol.",
           "record": "Bilan", "rec": "{team} {w}-{l}, {rank} {conf}", "w_in": "à l’Ouest", "e_in": "à l’Est",
           "team_rec": "{full} · bilan {w}-{l}, {rank} de la conférence {conf}", "w": "Ouest", "e": "Est",
           "window": "de {a} à {b}", "night_of": "La nuit", "groups": "Phase de groupes",
           "cup_none": "La Coupe NBA se joue de fin octobre à mi-décembre."},
    "en": {"night": "Night of {a} to {b} {d} {mon}", "night_long": "night of {a} to {b}", "dm": "{wd} {d}", "dmm": "{wd} {d} {month}",
           "standings": "The 30 franchises", "west": "Western Conference", "east": "Eastern Conference",
           "note": "Regular-season records, counted from the games. Dashes: end of the direct playoff places (6), then of the "
                   "play-in (10). Each name leads to the franchise’s season.",
           "rs": "Regular season", "cup": "NBA Cup", "po": "Playoffs", "po_from": "from {d} April",
           "filter": "Filter by franchise", "filter_ph": "⌕ Filter by franchise…", "all_teams": "All franchises",
           "pick": "Pick a franchise", "arena": "Arena", "quarters": "By quarter", "ot": "OT",
           "record": "Record", "rec": "{team} {w}-{l}, {rank} in the {conf}", "w_in": "West", "e_in": "East",
           "team_rec": "{full} · {w}-{l}, {rank} in the {conf}ern Conference", "w": "West", "e": "East",
           "window": "{a}–{b}", "groups": "Group stage", "cup_none": "The NBA Cup is played from late October to mid-December."},
    "es": {"night": "Noche del {a} al {b} {d} {mon}", "night_long": "noche del {a} al {b}", "dm": "{wd} {d}", "dmm": "{wd} {d} de {month}",
           "standings": "Las 30 franquicias", "west": "Conferencia Oeste", "east": "Conferencia Este",
           "note": "El balance de la temporada regular, contado a partir de los partidos. Guiones: fin de las plazas directas de "
                   "playoffs (6) y del play-in (10). Cada nombre lleva a la temporada de la franquicia.",
           "rs": "Temporada regular", "cup": "Copa NBA", "po": "Playoffs", "po_from": "desde el {d} de abril",
           "filter": "Filtrar por franquicia", "filter_ph": "⌕ Filtrar por franquicia…", "all_teams": "Todas las franquicias",
           "pick": "Elegir una franquicia", "arena": "Pabellón", "quarters": "Por cuartos", "ot": "Pró.",
           "record": "Balance", "rec": "{team} {w}-{l}, {rank} del {conf}", "w_in": "Oeste", "e_in": "Este",
           "team_rec": "{full} · balance {w}-{l}, {rank} de la Conferencia {conf}", "w": "Oeste", "e": "Este",
           "window": "de {a} a {b}", "groups": "Fase de grupos", "cup_none": "La Copa NBA se juega de finales de octubre a mediados de diciembre."},
    "pt": {"night": "Noite de {a} para {b} {d} {mon}", "night_long": "noite de {a} para {b}", "dm": "{wd} {d}", "dmm": "{wd} {d} de {month}",
           "standings": "As 30 franquias", "west": "Conferência Oeste", "east": "Conferência Este",
           "note": "O registo da época regular, contado a partir dos jogos. Traços: fim dos lugares diretos de playoffs (6) e do "
                   "play-in (10). Cada nome leva à época da franquia.",
           "rs": "Época regular", "cup": "Taça NBA", "po": "Playoffs", "po_from": "a partir de {d} de abril",
           "filter": "Filtrar por franquia", "filter_ph": "⌕ Filtrar por franquia…", "all_teams": "Todas as franquias",
           "pick": "Escolher uma franquia", "arena": "Pavilhão", "quarters": "Por período", "ot": "Prol.",
           "record": "Registo", "rec": "{team} {w}-{l}, {rank} no {conf}", "w_in": "Oeste", "e_in": "Este",
           "team_rec": "{full} · registo {w}-{l}, {rank} da Conferência {conf}", "w": "Oeste", "e": "Este",
           "window": "das {a} às {b}", "groups": "Fase de grupos", "cup_none": "A Taça NBA joga-se do fim de outubro a meados de dezembro."},
    "pt-br": {"night": "Noite de {a} para {b} {d} {mon}", "night_long": "noite de {a} para {b}", "dm": "{wd} {d}", "dmm": "{wd} {d} de {month}",
              "standings": "As 30 franquias", "west": "Conferência Oeste", "east": "Conferência Leste",
              "note": "A campanha da temporada regular, contada a partir dos jogos. Traços: fim das vagas diretas nos playoffs (6) e "
                      "do play-in (10). Cada nome leva à temporada da franquia.",
              "rs": "Temporada regular", "cup": "Copa NBA", "po": "Playoffs", "po_from": "a partir de {d} de abril",
              "filter": "Filtrar por franquia", "filter_ph": "⌕ Filtrar por franquia…", "all_teams": "Todas as franquias",
              "pick": "Escolher uma franquia", "arena": "Ginásio", "quarters": "Por quarto", "ot": "Prorr.",
              "record": "Campanha", "rec": "{team} {w}-{l}, {rank} no {conf}", "w_in": "Oeste", "e_in": "Leste",
              "team_rec": "{full} · campanha {w}-{l}, {rank} da Conferência {conf}", "w": "Oeste", "e": "Leste",
              "window": "das {a} às {b}", "groups": "Fase de grupos", "cup_none": "A Copa NBA é disputada do fim de outubro a meados de dezembro."},
    "de": {"night": "Nacht von {a} auf {b}, {d}. {mon}", "night_long": "Nacht von {a} auf {b}", "dm": "{wd}, {d}.", "dmm": "{wd}, {d}. {month}",
           "standings": "Die 30 Franchises", "west": "Western Conference", "east": "Eastern Conference",
           "note": "Die Bilanz der regulären Saison, aus den Spielen gezählt. Striche: Ende der direkten Playoff-Plätze (6), dann "
                   "des Play-in (10). Jeder Name führt zur Saison der Franchise.",
           "rs": "Reguläre Saison", "cup": "NBA Cup", "po": "Playoffs", "po_from": "ab {d}. April",
           "filter": "Nach Franchise filtern", "filter_ph": "⌕ Nach Franchise filtern…", "all_teams": "Alle Franchises",
           "pick": "Franchise wählen", "arena": "Halle", "quarters": "Nach Vierteln", "ot": "OT",
           "record": "Bilanz", "rec": "{team} {w}-{l}, {rank} im {conf}", "w_in": "Westen", "e_in": "Osten",
           "team_rec": "{full} · Bilanz {w}-{l}, {rank} der {conf}ern Conference", "w": "West", "e": "East",
           "window": "{a}–{b} Uhr", "groups": "Gruppenphase", "cup_none": "Der NBA Cup läuft von Ende Oktober bis Mitte Dezember."},
    "it": {"night": "Notte tra {a} e {b} {d} {mon}", "night_long": "notte tra {a} e {b}", "dm": "{wd} {d}", "dmm": "{wd} {d} {month}",
           "standings": "Le 30 franchigie", "west": "Western Conference", "east": "Eastern Conference",
           "note": "Il record della stagione regolare, contato dalle partite. Trattini: fine dei posti diretti ai playoff (6), poi "
                   "del play-in (10). Ogni nome porta alla stagione della franchigia.",
           "rs": "Stagione regolare", "cup": "NBA Cup", "po": "Playoff", "po_from": "dal {d} aprile",
           "filter": "Filtra per franchigia", "filter_ph": "⌕ Filtra per franchigia…", "all_teams": "Tutte le franchigie",
           "pick": "Scegli una franchigia", "arena": "Palazzetto", "quarters": "Per quarto", "ot": "Suppl.",
           "record": "Record", "rec": "{team} {w}-{l}, {rank} a {conf}", "w_in": "Ovest", "e_in": "Est",
           "team_rec": "{full} · record {w}-{l}, {rank} nella {conf}ern Conference", "w": "West", "e": "East",
           "window": "{a}–{b}", "groups": "Fase a gironi", "cup_none": "La NBA Cup si gioca da fine ottobre a metà dicembre."},
    "nl": {"night": "Nacht van {a} op {b} {d} {mon}", "night_long": "nacht van {a} op {b}", "dm": "{wd} {d}", "dmm": "{wd} {d} {month}",
           "standings": "De 30 franchises", "west": "Western Conference", "east": "Eastern Conference",
           "note": "De balans van het reguliere seizoen, geteld uit de wedstrijden. Streepjes: einde van de directe playoffplaatsen "
                   "(6), dan van de play-in (10). Elke naam leidt naar het seizoen van de franchise.",
           "rs": "Regulier seizoen", "cup": "NBA Cup", "po": "Play-offs", "po_from": "vanaf {d} april",
           "filter": "Filter op franchise", "filter_ph": "⌕ Filter op franchise…", "all_teams": "Alle franchises",
           "pick": "Kies een franchise", "arena": "Zaal", "quarters": "Per kwart", "ot": "Verl.",
           "record": "Balans", "rec": "{team} {w}-{l}, {rank} in het {conf}", "w_in": "Westen", "e_in": "Oosten",
           "team_rec": "{full} · balans {w}-{l}, {rank} in de {conf}ern Conference", "w": "West", "e": "East",
           "window": "{a}–{b}", "groups": "Groepsfase", "cup_none": "De NBA Cup wordt gespeeld van eind oktober tot half december."},
    "tr": {"night": "{a} gecesi, {b} {d} {mon}", "night_long": "{a} gecesi ({b})", "dm": "{d} {month} {wd}", "dmm": "{d} {month} {wd}",
           "standings": "30 takım", "west": "Batı Konferansı", "east": "Doğu Konferansı",
           "note": "Normal sezon dereceleri, maçlardan sayıldı. Çizgiler: doğrudan playoff yerlerinin (6), sonra play-in’in (10) "
                   "sonu. Her isim takımın sezonuna götürür.",
           "rs": "Normal sezon", "cup": "NBA Kupası", "po": "Playoff", "po_from": "{d} Nisan’dan itibaren",
           "filter": "Takıma göre filtrele", "filter_ph": "⌕ Takıma göre filtrele…", "all_teams": "Tüm takımlar",
           "pick": "Takım seç", "arena": "Salon", "quarters": "Çeyrekler", "ot": "Uz.",
           "record": "Derece", "rec": "{team} {w}-{l}, {conf} {rank}", "w_in": "Batı’da", "e_in": "Doğu’da",
           "team_rec": "{full} · {w}-{l}, {conf} Konferansı’nda {rank}", "w": "Batı", "e": "Doğu",
           "window": "{a}–{b}", "groups": "Grup aşaması", "cup_none": "NBA Kupası ekim sonundan aralık ortasına kadar oynanır."},
    "ja": {"night": "{d0}日（{a}）深夜〜{d}日（{b}）", "night_long": "{a}深夜〜{b}", "dm": "{d}日（{wd}）", "dmm": "{month}{d}日（{wd}）",
           "standings": "全30チーム", "west": "ウェスタン・カンファレンス", "east": "イースタン・カンファレンス",
           "note": "レギュラーシーズンの成績（試合結果から集計）。点線：プレーオフ直接出場圏（6位）とプレーイン圏（10位）の境目。"
                   "チーム名からそのシーズンのページへ。",
           "rs": "レギュラーシーズン", "cup": "NBAカップ", "po": "プレーオフ", "po_from": "4月{d}日から",
           "filter": "チームで絞り込む", "filter_ph": "⌕ チームで絞り込む…", "all_teams": "全チーム",
           "pick": "チームを選ぶ", "arena": "アリーナ", "quarters": "クォーター別", "ot": "OT",
           "record": "成績", "rec": "{team} {w}勝{l}敗（{conf}{rank}）", "w_in": "西", "e_in": "東",
           "team_rec": "{full} · {w}勝{l}敗、{conf}カンファレンス{rank}", "w": "ウェスタン・", "e": "イースタン・",
           "window": "{a}〜{b}", "groups": "グループステージ", "cup_none": "NBAカップは10月下旬から12月中旬に行われます。"},
    "th": {"night": "คืน{a} ต่อ{b} {d} {mon}", "night_long": "คืน{a} ต่อ{b}", "dm": "{wd} {d}", "dmm": "{wd} {d} {month}",
           "standings": "30 แฟรนไชส์", "west": "สายตะวันตก", "east": "สายตะวันออก",
           "note": "ผลงานฤดูกาลปกติ นับจากผลการแข่งขัน เส้นประ: สิ้นสุดอันดับเข้าเพลย์ออฟโดยตรง (6) และเพลย์อิน (10) "
                   "กดชื่อทีมเพื่อดูทั้งฤดูกาล",
           "rs": "ฤดูกาลปกติ", "cup": "เอ็นบีเอคัพ", "po": "เพลย์ออฟ", "po_from": "ตั้งแต่ {d} เม.ย.",
           "filter": "กรองตามทีม", "filter_ph": "⌕ กรองตามทีม…", "all_teams": "ทุกทีม",
           "pick": "เลือกทีม", "arena": "สนาม", "quarters": "รายควอเตอร์", "ot": "ต่อเวลา",
           "record": "ผลงาน", "rec": "{team} ชนะ {w} แพ้ {l} อันดับ {rank} {conf}", "w_in": "สายตะวันตก", "e_in": "สายตะวันออก",
           "team_rec": "{full} · ชนะ {w} แพ้ {l} อันดับ {rank} {conf}", "w": "สายตะวันตก", "e": "สายตะวันออก",
           "window": "{a}–{b}", "groups": "รอบแบ่งกลุ่ม", "cup_none": "เอ็นบีเอคัพแข่งตั้งแต่ปลายตุลาคมถึงกลางธันวาคม"},
    "vi": {"night": "Đêm {a} rạng sáng {b} {d} {mon}", "night_long": "đêm {a} rạng sáng {b}", "dm": "{wd}, {d}", "dmm": "{wd}, {d} {month}",
           "standings": "30 đội bóng", "west": "Miền Tây", "east": "Miền Đông",
           "note": "Thành tích mùa giải chính, tính từ các trận đấu. Gạch ngang: hết suất vào thẳng playoff (6), rồi hết suất "
                   "play-in (10). Mỗi tên dẫn tới mùa giải của đội.",
           "rs": "Mùa giải chính", "cup": "NBA Cup", "po": "Playoff", "po_from": "từ {d}/4",
           "filter": "Lọc theo đội", "filter_ph": "⌕ Lọc theo đội…", "all_teams": "Tất cả các đội",
           "pick": "Chọn đội", "arena": "Nhà thi đấu", "quarters": "Theo hiệp", "ot": "HP",
           "record": "Thành tích", "rec": "{team} {w}-{l}, hạng {rank} {conf}", "w_in": "miền Tây", "e_in": "miền Đông",
           "team_rec": "{full} · {w}-{l}, hạng {rank} {conf}", "w": "miền Tây", "e": "miền Đông",
           "window": "{a}–{b}", "groups": "Vòng bảng", "cup_none": "NBA Cup diễn ra từ cuối tháng 10 đến giữa tháng 12."},
    "el": {"night": "Νύχτα {a} προς {b} {d} {mon}", "night_long": "νύχτα {a} προς {b}", "dm": "{wd} {d}", "dmm": "{wd} {d} {month}",
           "standings": "Οι 30 ομάδες", "west": "Δυτική Περιφέρεια", "east": "Ανατολική Περιφέρεια",
           "note": "Το ρεκόρ της κανονικής περιόδου, μετρημένο από τους αγώνες. Παύλες: τέλος των απευθείας θέσεων πλέι οφ (6), "
                   "μετά του play-in (10). Κάθε όνομα οδηγεί στη σεζόν της ομάδας.",
           "rs": "Κανονική περίοδος", "cup": "NBA Cup", "po": "Πλέι οφ", "po_from": "από {d} Απριλίου",
           "filter": "Φίλτρο ανά ομάδα", "filter_ph": "⌕ Φίλτρο ανά ομάδα…", "all_teams": "Όλες οι ομάδες",
           "pick": "Διάλεξε ομάδα", "arena": "Γήπεδο", "quarters": "Ανά δεκάλεπτο", "ot": "Παρ.",
           "record": "Ρεκόρ", "rec": "{team} {w}-{l}, {rank} στη {conf}", "w_in": "Δύση", "e_in": "Ανατολή",
           "team_rec": "{full} · ρεκόρ {w}-{l}, {rank} στην {conf}", "w": "Δυτική Περιφέρεια", "e": "Ανατολική Περιφέρεια",
           "window": "{a}–{b}", "groups": "Φάση ομίλων", "cup_none": "Το NBA Cup παίζεται από τα τέλη Οκτωβρίου ως τα μέσα Δεκεμβρίου."},
    "ar": {"night": "ليلة {a} إلى {b} {d} {mon}", "night_long": "ليلة {a} إلى {b}", "dm": "{wd} {d}", "dmm": "{wd} {d} {month}",
           "standings": "الفرق الثلاثون", "west": "المؤتمر الغربي", "east": "المؤتمر الشرقي",
           "note": "سجل الموسم العادي، محسوبًا من المباريات. الخطوط المتقطعة: نهاية المراكز المؤهلة مباشرة إلى الأدوار الإقصائية (6) "
                   "ثم إلى الملحق (10). كل اسم يقود إلى موسم الفريق.",
           "rs": "الموسم العادي", "cup": "كأس NBA", "po": "الأدوار الإقصائية", "po_from": "من {d} أبريل",
           "filter": "تصفية حسب الفريق", "filter_ph": "⌕ تصفية حسب الفريق…", "all_teams": "كل الفرق",
           "pick": "اختر فريقًا", "arena": "الصالة", "quarters": "حسب الأرباع", "ot": "إضافي",
           "record": "السجل", "rec": "{team} {w}-{l}، {rank} في {conf}", "w_in": "الغرب", "e_in": "الشرق",
           "team_rec": "{full} · {w}-{l}، {rank} في {conf}", "w": "المؤتمر الغربي", "e": "المؤتمر الشرقي",
           "window": "{a}–{b}", "groups": "دور المجموعات", "cup_none": "تُلعب كأس NBA من أواخر أكتوبر إلى منتصف ديسمبر."},
    "zh-hant": {"night": "{a}深夜至{mon}{d}日 {b}", "night_long": "{a}深夜至{b}", "dm": "{d}日 {wd}", "dmm": "{month}{d}日 {wd}",
                "standings": "30支球隊", "west": "西區", "east": "東區",
                "note": "例行賽戰績，依比賽結果計算。虛線：季後賽直接晉級名額（前6名）與附加賽名額（前10名）的分界。"
                        "點選隊名可看該隊整季的比賽。",
                "rs": "例行賽", "cup": "NBA盃", "po": "季後賽", "po_from": "4月{d}日起",
                "filter": "依球隊篩選", "filter_ph": "⌕ 依球隊篩選…", "all_teams": "所有球隊",
                "pick": "選擇球隊", "arena": "球館", "quarters": "各節比分", "ot": "延長",
                "record": "戰績", "rec": "{team} {w}勝{l}敗（{conf}第{rank}）", "w_in": "西區", "e_in": "東區",
                "team_rec": "{full} · {w}勝{l}敗，{conf}第{rank}", "w": "西區", "e": "東區",
                "window": "{a}–{b}", "groups": "分組賽", "cup_none": "NBA盃在10月下旬至12月中旬舉行。"},
    "id": {"night": "Malam {a} ke {b} {d} {mon}", "night_long": "malam {a} ke {b}", "dm": "{wd}, {d}", "dmm": "{wd}, {d} {month}",
           "standings": "30 tim", "west": "Wilayah Barat", "east": "Wilayah Timur",
           "note": "Rekor musim reguler, dihitung dari hasil pertandingan. Garis putus-putus: batas tiket langsung ke playoff (6), "
                   "lalu batas play-in (10). Tiap nama menuju musim tim itu.",
           "rs": "Musim reguler", "cup": "NBA Cup", "po": "Playoff", "po_from": "mulai {d} April",
           "filter": "Filter berdasarkan tim", "filter_ph": "⌕ Filter berdasarkan tim…", "all_teams": "Semua tim",
           "pick": "Pilih tim", "arena": "Arena", "quarters": "Per kuarter", "ot": "OT",
           "record": "Rekor", "rec": "{team} {w}-{l}, peringkat {rank} {conf}", "w_in": "Wilayah Barat", "e_in": "Wilayah Timur",
           "team_rec": "{full} · {w}-{l}, peringkat {rank} {conf}", "w": "Wilayah Barat", "e": "Wilayah Timur",
           "window": "{a}–{b}", "groups": "Fase grup", "cup_none": "NBA Cup berlangsung dari akhir Oktober sampai pertengahan Desember."},
}

# The league's name, with its article, in each language but French (matches.LEAGUES).
NAMES = {"en": ("NBA", "the NBA"), "es": ("NBA", "la NBA"), "pt": ("NBA", "a NBA"), "pt-br": ("NBA", "a NBA"),
         "de": ("NBA", "der NBA"), "it": ("NBA", "l’NBA"), "nl": ("NBA", "de NBA"), "tr": ("NBA", "NBA"),
         "ja": ("NBA", "NBA"), "th": ("NBA", "NBA"), "vi": ("NBA", "NBA"), "el": ("NBA", "NBA"), "ar": ("NBA", "NBA"),
         "zh-hant": ("NBA", "NBA"), "id": ("NBA", "NBA")}

# The footer's « Football data: » on an NBA page: the words for data alone.
DATA = {"fr": ("Données foot", "Données"), "en": ("Football data", "Data"), "es": ("Datos de fútbol", "Datos"),
        "pt": ("Dados de futebol", "Dados"), "pt-br": ("Dados de futebol", "Dados"), "de": ("Fußballdaten", "Daten"),
        "it": ("Dati calcio", "Dati"), "nl": ("Voetbaldata", "Data"), "tr": ("Futbol verileri", "Veriler"),
        "ja": ("サッカーデータ", "データ"), "th": ("ข้อมูลฟุตบอล", "ข้อมูล"), "vi": ("Dữ liệu bóng đá", "Dữ liệu"),
        "el": ("Δεδομένα ποδοσφαίρου", "Δεδομένα"), "ar": ("بيانات كرة القدم", "البيانات"),
        "zh-hant": ("足球資料來源", "資料來源"), "id": ("Data sepak bola", "Data")}

# The NBA Cup's stages (balldontlie's ist_stage), French then the rest.
CUP_STAGE = {
    "fr": {"Group": "Phase de groupes", "Quarterfinal": "Quart de finale", "Semifinal": "Demi-finale", "Championship": "Finale"},
    "en": {"Group": "Group stage", "Quarterfinal": "Quarter-final", "Semifinal": "Semi-final", "Championship": "Final"},
    "es": {"Group": "Fase de grupos", "Quarterfinal": "Cuartos de final", "Semifinal": "Semifinal", "Championship": "Final"},
    "pt": {"Group": "Fase de grupos", "Quarterfinal": "Quartos de final", "Semifinal": "Meia-final", "Championship": "Final"},
    "pt-br": {"Group": "Fase de grupos", "Quarterfinal": "Quartas de final", "Semifinal": "Semifinal", "Championship": "Final"},
    "de": {"Group": "Gruppenphase", "Quarterfinal": "Viertelfinale", "Semifinal": "Halbfinale", "Championship": "Finale"},
    "it": {"Group": "Fase a gironi", "Quarterfinal": "Quarti di finale", "Semifinal": "Semifinale", "Championship": "Finale"},
    "nl": {"Group": "Groepsfase", "Quarterfinal": "Kwartfinale", "Semifinal": "Halve finale", "Championship": "Finale"},
    "tr": {"Group": "Grup aşaması", "Quarterfinal": "Çeyrek final", "Semifinal": "Yarı final", "Championship": "Final"},
    "ja": {"Group": "グループステージ", "Quarterfinal": "準々決勝", "Semifinal": "準決勝", "Championship": "決勝"},
    "th": {"Group": "รอบแบ่งกลุ่ม", "Quarterfinal": "รอบ 8 ทีม", "Semifinal": "รอบรองชนะเลิศ", "Championship": "รอบชิงชนะเลิศ"},
    "vi": {"Group": "Vòng bảng", "Quarterfinal": "Tứ kết", "Semifinal": "Bán kết", "Championship": "Chung kết"},
    "el": {"Group": "Φάση ομίλων", "Quarterfinal": "Προημιτελικός", "Semifinal": "Ημιτελικός", "Championship": "Τελικός"},
    "ar": {"Group": "دور المجموعات", "Quarterfinal": "ربع النهائي", "Semifinal": "نصف النهائي", "Championship": "النهائي"},
    "zh-hant": {"Group": "分組賽", "Quarterfinal": "8強", "Semifinal": "4強", "Championship": "冠軍賽"},
    "id": {"Group": "Fase grup", "Quarterfinal": "Perempat final", "Semifinal": "Semifinal", "Championship": "Final"},
}


def cup_stage(stage: str, lang: str) -> str:
    """« Coupe NBA · Phase de groupes » for « West Group B »."""
    key = "Group" if "Group" in stage else stage.split()[-1]
    return CUP_STAGE[lang].get(key, stage)

CSS += """
.cuponly .r:not([data-cup]), .cuponly .rd:not([data-cup]), .cuponly details.old:not([data-cup]), .cuponly .fc:not([data-cup]),
.cuponly details.nx, .cuponly .hl, .cuponly .sts { display: none; }
.cuponly .cupnote { display: block; }
.sts { margin-top: 2.2rem; } .sts .rh h2 { margin: 0; }
"""

# The league page's description.
DESC = {
    "fr": "Les résumés de chaque match de la NBA, nuit par nuit, avec toutes leurs versions et celles qui passent en France.",
    "en": "The highlights of every NBA game, night by night, with all their versions and where each one plays.",
    "es": "Los resúmenes de cada partido de la NBA, noche a noche, con todas sus versiones y dónde se ve cada una.",
    "pt": "Os resumos de cada jogo da NBA, noite a noite, com todas as versões e onde cada uma passa.",
    "pt-br": "Os melhores momentos de cada jogo da NBA, noite a noite, com todas as versões e onde cada uma passa.",
    "de": "Die Highlights jedes NBA-Spiels, Nacht für Nacht, mit allen Versionen und wo jede verfügbar ist.",
    "it": "Gli highlights di ogni partita NBA, notte per notte, con tutte le versioni e dove si vede ciascuna.",
    "nl": "De samenvattingen van elke NBA-wedstrijd, nacht na nacht, met alle versies en waar elke versie te zien is.",
    "tr": "Her NBA maçının özetleri, gece gece, tüm versiyonları ve her birinin nerede izlenebildiğiyle.",
    "ja": "NBA全試合のハイライトを夜ごとに。すべてのバージョンと、視聴できる国つき。",
    "th": "ไฮไลต์ทุกนัดของ NBA ทีละคืน พร้อมทุกเวอร์ชันและประเทศที่ดูได้",
    "vi": "Highlight mọi trận NBA, từng đêm một, với mọi phiên bản và nơi xem được từng bản.",
    "el": "Τα στιγμιότυπα κάθε αγώνα του NBA, νύχτα με τη νύχτα, με όλες τις εκδοχές και πού παίζει η καθεμία.",
    "ar": "ملخصات كل مباريات الدوري الأمريكي لكرة السلة، ليلة بليلة، بكل نسخها وأين تُعرض كل نسخة.",
    "zh-hant": "NBA每場比賽的精華，逐夜整理，附所有版本與各版本的可觀看地區。",
    "id": "Cuplikan tiap pertandingan NBA, malam demi malam, dengan semua versinya dan negara tempat tiap versi tersedia.",
}
# On a phone the night's name gives way (it pushed the arrow 20 px past a 390 px screen: UX, 20 Dec 2026).
CSS += """
.nba details.old summary b { width: 17rem; }
@media (max-width: 640px) { .nba details.old summary b { width: auto; font-size: 1rem; flex: 0 1 auto; } .nba details.old summary > span { white-space: nowrap; } }
"""
CSS += """
@media (max-width: 640px) { .tabs { flex-wrap: nowrap; gap: 0; } .tabs button { padding: .5rem .6rem; font-size: .82rem; white-space: nowrap; }
  .tabs button small { font-size: .7rem; display: block; margin-top: .15rem; } .tabs { align-items: center; } }
"""
