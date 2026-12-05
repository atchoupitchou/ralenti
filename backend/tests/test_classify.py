from datetime import datetime, timezone

import pytest

from highlights.catalog import SOURCES_BY_KEY as S
from highlights.classify import classify, detect_format, normalize

NOW = datetime(2026, 12, 5, tzinfo=timezone.utc)


def c(title, src, **kw):
    return classify(title, S[src], published=NOW, **kw)


@pytest.mark.parametrize("title,src,league,teams", [
    ("Olise the difference as Bayern return top | Bayern Munich 1-0 Paderborn | Bundesliga Highlights",
     "skyfootball", "bundesliga", ("FCB", "SCP")),
    ("Résumé Deportivo Alavés - Espanyol Barcelone | LALIGA 26-27 | DAZN", "daznfr", "laliga", ("ALA", "ESP")),
    ("Pobega Shocks Roma | BOLOGNA-ROMA | HIGHLIGHTS | Serie A 2026/27", "seriea", "seriea", ("BOL", "ROM")),
    ("PSG go 15 games unbeaten! 🤯 |  Toulouse 0-2 PSG | Ligue 1 Highlights", "skyfootball", "ligue1", ("TFC", "PSG")),
    ("EXTENDED: WIZARDS at HEAT | FULL GAME HIGHLIGHTS | December 3, 2026", "nba", "nba", ("WAS", "MIA")),
    ("🏀 NBA Highlights | Orlando Magic @ Dallas Mavericks | Sky Sport", "skyde", "nba", ("ORL", "DAL")),
    ("Bayern Múnich vs Paderborn (1-0) | Resumen y goles | Highlights Bundesliga", "dazns", "bundesliga", ("FCB", "SCP")),
    ("Bergvall leveller after controversial disallowed goal | Spurs 1-1 Fulham | Premier League Highlights",
     "skypl", "epl", ("TOT", "FUL")),
    ("MELHORES MOMENTOS: DEPORTIVO ALAVÉS 2 X 2 ESPANYOL | LALIGA 26/27 | 15ª RODADA", "cazetv", "laliga", ("ALA", "ESP")),
    ("Resumo: Sporting 3-2 Marítimo - Liga Portugal Betclic | sport tv", "sporttv", "ligaportugal", ("SCP", "MAR")),
    ("Toulouse - Paris Saint-Germain | 13. Hafta MAÇ ÖZETİ | Ligue 1 McDonald's - 2026/2027", "beintr", "ligue1", ("TFC", "PSG")),
    ("ملخص المباراة: الأهلي ضد الفيصلي 2-1 | الجولة 14 من دوري روشن السعودي", "thmanyah", "saudi", ("AHL", "FAI")),
    ("ملخص مباراة الهلال والنصر", "thmanyah", "saudi", ("HIL", "NAS")),
    ("UITGEREKEND RUI MENDES scoort tegen OUDE WERKGEVER | Samenvatting Telstar - FC Groningen", "espnnl",
     "eredivisie", ("TEL", "GRO")),
])
def test_detects_league_and_teams(title, src, league, teams):
    r = c(title, src)
    assert r and (r.league, r.teams) == (league, teams)


@pytest.mark.parametrize("title,src,desc", [
    ("Résumé : METZ met une CLAQUE à CLERMONT et passe QUATRIÈME !", "beinfr", "[📺RÉSUMÉ] ⚽️ #Ligue2BKT"),
    ("Résumé : TRIPLÉ D'EBNOUTALIB, Francfort COLLE CINQ BUTS à Dortmund !", "beinfr", "[📺 RÉSUMÉ VIDÉO] 🇩🇪 #DFBPokal"),
    ("Sheffield United vs. West Ham United: Extended Highlights | EFL Championship | CBS Sports Golazo", "golazo", ""),
    ("BOLOGNA-ROMA 0-2 | CLASSIC HIGHLIGHTS SERIE A 2025/26", "seriea", ""),
    ("FC Barcelona 4 - 1 Celta 2019/20 PARTIDO COMPLETO", "laliga", ""),
    ("Can Chelsea turn around season with shocking win vs. Liverpool? 👀 Previews and predictions", "espnfc", ""),
    ("REFCAM Real Sociedad vs Real Madrid", "laliga", ""),
    ("Chacho Womack, Petersburg vs. Martin Sibal, Columbus | Adidas 305 Classic", "nba", ""),
    ("Real Madrid - Barcelona - Maç Özeti - EuroLeague 2026/27 - 15. Hafta", "ssport", ""),
    ("Samenvatting Vitesse - Willem II", "espnnl",
     "De samenvatting van Vitesse - Willem II, een wedstrijd in speelronde 18 van de Keuken Kampioen Divisie"),
    ("MELHORES MOMENTOS: VASCO 3 X 0 VITÓRIA | BRASILEIRÃO 2026 | 38ª RODADA", "cazetv", ""),
    ("Highlights | #SLBenficaB 2-0 AFS | Liga Portugal 2 Meu Super", "benfica", ""),
])
def test_rejects(title, src, desc):
    assert c(title, src, description=desc) is None


def test_ambiguous_aliases_use_source_hint():
    # "Wolves" and "Spurs" are both Premier League and NBA teams
    assert c("Wolves vs Spurs | Highlights", "skypl").league == "epl"
    assert c("Wolves vs Spurs | Highlights", "nba").league == "nba"


def test_multi_language_source():
    assert c("Pobega Gela La Roma | BOLOGNA-ROMA | HIGHLIGHTS | SERIE A ENILIVE 2026/27", "seriea").lang == "it"
    assert c("Pobega Shocks Roma | BOLOGNA-ROMA | HIGHLIGHTS | Serie A 2026/27", "seriea").lang == "en"
    assert c("Bologna vs Roma | Highlights", "seriea", audio_lang="it-IT").lang == "it"


def test_format():
    n = normalize("Arsenal vs Chelsea | Highlights")
    assert detect_format(n, 200) == "short"
    assert detect_format(n, 9 * 60) == "extended"
    assert detect_format(n, 45 * 60) == "condensed"
    assert detect_format(normalize("Toulouse vs PSG | EXTENDED HIGHLIGHTS"), None) == "extended"
    assert c("Arsenal vs Chelsea | Highlights", "skypl", duration=40) is None  # a clip
