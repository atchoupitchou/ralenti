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
    ("Sheffield United vs. West Ham United: Extended Highlights | EFL Championship | CBS Sports Golazo", "golazo", ""),
    ("BOLOGNA-ROMA 0-2 | CLASSIC HIGHLIGHTS SERIE A 2025/26", "seriea", ""),
    ("FC Barcelona 4 - 1 Celta 2019/20 PARTIDO COMPLETO", "laliga", ""),
    ("Can Chelsea turn around season with shocking win vs. Liverpool? 👀 Previews and predictions", "espnfc", ""),
    ("REFCAM Real Sociedad vs Real Madrid", "laliga", ""),
    ("Chacho Womack, Petersburg vs. Martin Sibal, Columbus | Adidas 305 Classic", "nba", ""),
    ("Samenvatting Vitesse - Willem II", "espnnl",
     "De samenvatting van Vitesse - Willem II, een wedstrijd in speelronde 18 van de Keuken Kampioen Divisie"),
    ("Highlights | #SLBenficaB 2-0 AFS | Liga Portugal 2 Meu Super", "benfica", ""),
    ("Beşiktaş'ın Galatasaray'a Attığı En Güzel 10 Gol | Trendyol Süper Lig", "beintr", ""),
    ("Fenerbahçe'nin İlk 11 Haftada Attığı Tüm Goller | Trendyol Süper Lig", "beintr", ""),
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


@pytest.mark.parametrize("title,src,cup,teams", [
    ("Le résumé de Paris SG / Roma - Ligue des champions 2026-27 (J5)", "canalsport", "ucl", ("ligue1:PSG", "seriea:ROM")),
    ("Club Brugge vs. Liverpool: Extended Highlights | UCL League Phase MD 5 | CBS Sports Golazo", "golazo", "ucl",
     ("proleague:CLB", "epl:LIV")),
    ("Lille-Bayern Monaco 2-1: gol e highlights | Champions League", "skyit", "ucl", ("ligue1:LOSC", "bundesliga:FCB")),
    ("Bodø/Glimt vs LASK | UEFA Champions League Highlights | Matchday 5 | 2026-2027", "daznfootball", "ucl",
     ("europe:BOD", "europe:LASK")),
    ("Resumo: Viktoria Plzen 4-0 Benfica - UEFA Europa League 2026/27 | sport tv", "sporttv", "uel",
     ("europe:PLZ", "ligaportugal:SLB")),
    ("MELHORES MOMENTOS: OLYMPIAKOS 2 x 4 MILAN | EUROPA LEAGUE 26/27 | 5ª RODADA", "cazetv", "uel",
     ("gsl:OLY", "seriea:MIL")),
    ("Gent v Crvena Zvezda | Highlights | UEFA Europa Conference League 2026/27", "stansport", "uecl",
     ("proleague:GNT", "europe:CZV")),
    ("Hearts v AS Monaco | Highlights | UEFA Europa Conference League 2026/27", "stansport", "uecl",
     ("scotprem:HEA", "ligue1:ASM")),
])
def test_detects_uefa_cups(title, src, cup, teams):
    r = c(title, src)
    assert r and (r.league, r.teams) == (cup, teams)


@pytest.mark.parametrize("title,src", [
    ("Club Africain vs Young Africans | HIGHLIGHTS CAF Champions League | 12/05/2026 | beIN SPORTS", "beinusa"),
    ("Dresdner SC–Conegliano 0–3: gli highlights | Champions League Volley", "skyit"),
    ("Conference League, la gol collection delle partite delle 21.00 di giovedì 26 novembre", "skyit"),
    ("Can FC Bayern and PSG still win the UCL despite their injury problems this season? | ESPN FC", "espnfc"),
    ("Liga Europa (Liga - Jornada 5) | Viktoria Plzeň 4-0 Benfica: Flash Interview Tomás Araújo", "sporttv"),
    # a cup game is never filed under a league, even between two clubs of one league
    ("Arsenal vs Chelsea | UEFA Champions League Highlights | Quarter-final", "daznfootball"),
])
def test_cup_rejects(title, src):
    r = c(title, src)
    assert r is None or r.league == "ucl"


def test_cup_team_names():
    from highlights.classify import team_name
    assert team_name("ucl", "europe:BOD") == "Bodø/Glimt"
    assert team_name("ucl", "laliga:FCB") == "Barcelona"
    assert team_name("ucl", "bundesliga:FCB") == "Bayern"


@pytest.mark.parametrize("title,src,teams", [
    ("Spain vs England | UEFA Nations League | Highlights", "daznfootball", ("nations:ESP", "nations:ENG")),
    ("Turkiye vs Belgium| UEFA Nations League | Highlights", "daznfootball", ("nations:TUR", "nations:BEL")),
    ("Le résumé de France / Turquie - Ligue des nations 2026-27", "canalsport", ("nations:FRA", "nations:TUR")),
])
def test_detects_nations_league(title, src, teams):
    r = c(title, src)
    assert r and (r.league, r.teams) == ("unl", teams)


def test_nations_league_rejects():
    assert c("ZIDANE déçu malgré la VICTOIRE, MBAPPÉ,... Les RÉACTIONS après la soirée de LIGUE des NATIONS", "beinfr") is None
    assert c("Spain vs England | Women's Nations League | Highlights", "daznfootball") is None
    assert c("USA vs Mexico | CONCACAF Nations League Highlights", "beinusa") is None


@pytest.mark.parametrize("title,src,teams", [
    ("Beşiktaş - Samsunspor - Highlights/Özet | Trendyol Süper Lig - 2026/27", "beintr", ("BJK", "SAM")),
    ("Çaykur Rizespor - Kasımpaşa | 13. HAFTA MAÇ ÖZETİ | Trendyol Süper Lig - 2026/27", "beintr", ("RIZ", "KAS")),
    ("İstanbul Başakşehir vs Fenerbahçe | EXTENDED HIGHLIGHTS | Turkish Süper Lig | 12/05/2026 | beIN",
     "beinusa", ("IBB", "FEN")),
    ("Gaziantep FK - Amed SF | 13. HAFTA MAÇ ÖZETİ | Trendyol Süper Lig - 2026/27", "beintr", ("GAZ", "AMD")),
])
def test_detects_super_lig(title, src, teams):
    r = c(title, src, duration=480)
    assert (r.league, r.teams) == ("superlig", teams)


@pytest.mark.parametrize("title,src", [
    ("Kayserispor - Bodrum FK | 17. Hafta Maç ÖZETİ | Trendyol 1. Lig - 2026/27", "beintr"),
    ("ÖZET | Fenerbahçe Tarfin - Trabzonspor | Türkiye Sigorta Basketbol Süper Ligi", "beintr"),
    ("Dusan Vlahovic'den Muhteşem Gol | Beşiktaş - Galatasaray | Trendyol Süper Lig", "beintr"),
    ("Geçmişten Günümüze Beşiktaş - Samsunspor Maçlarının Golleri | Trendyol Süper Lig", "beintr"),
])
def test_super_lig_rejects(title, src):
    assert c(title, src, duration=400) is None


def test_promoted_ligue1_clubs():
    r = c("Troyes vs Lyon | HIGHLIGHTS Ligue 1 | 12/06/2026 | beIN SPORTS USA", "beinusa", duration=680)
    assert (r.league, r.teams) == ("ligue1", ("ESTAC", "OL"))


@pytest.mark.parametrize("title,src,league,teams", [
    ("Résumé Strasbourg - Lyon-Villeurbanne | Betclic Élite 26-27 | DAZN", "daznfr", "betclicelite", ("SIG", "ASV")),
    ("Olympiacos - LDLC ASVEL | R15 Basketball Highlights 2026-27", "euroleague", "euroleague", ("OLY", "ASV")),
    ("Real Madrid - Barcelona | R14 Basketball Highlights 2026-27", "euroleague", "euroleague", ("RMA", "BAR")),
    ("FOURNIER FUELS A 15–0 RUN! OLYMPIACOS VS ASVEL | EUROLEAGUE HIGHLIGHTS", "skweek", "euroleague", ("OLY", "ASV")),
    ("Real Madrid - Barcelona - Maç Özeti - EuroLeague 2026/27 - 15. Hafta", "ssport", "euroleague", ("RMA", "BAR")),
])
def test_detects_european_basketball(title, src, league, teams):
    r = c(title, src)
    assert r and (r.league, r.teams) == (league, teams)


def test_basketball_never_falls_back_to_football():
    # Clubs of both sports, but the title says Betclic Élite: never a Ligue 1 game.
    r = c("Résumé Monaco - Paris | Betclic Élite 26-27 | DAZN", "daznfr")
    assert r and r.league == "betclicelite"
    # Without the league's name, a football channel's game stays football.
    r = c("Real Madrid vs Barcelona | LaLiga Highlights", "espnfc")
    assert r and r.league == "laliga"


@pytest.mark.parametrize("title,src", [
    ("Blois vs Fos-sur-Mer | Élite 2 26/27 - Journée 12 | Résumé", "daznfr"),
    ("TOP 10 PLAYS | ALLEY-OOPS, HUGE BLOCKS! | RS ROUND 15 | EUROLEAGUE BASKETBALL", "euroleague"),
    ("TOKO TAKES OVER KAUNAS! | Tornike Shengelia Highlights vs Zalgiris Kaunas", "euroleague"),
])
def test_european_basketball_rejects(title, src):
    assert c(title, src) is None


@pytest.mark.parametrize("title,src,league,teams", [
    ("TOP 14 Saison 2026-2027 - J11 - Résumé Castres Olympique - LOU Rugby", "top14", "top14", ("CO", "LOU")),
    ("TOP 14 Saison 2026-2027 - J11 - Résumé RC Vannes - Aviron Bayonnais", "top14", "top14", ("RCV", "AB")),
    ("Le résumé de Toulouse / La Rochelle - TOP 14 (J11)", "canalsport", "top14", ("ST", "SR")),
    ("HIGHLIGHTS | France v England | The Six Nations champions are crowned!", "sixnations", "sixnations", ("FRA", "ENG")),
    ("Le résumé de France / Irlande - Tournoi des 6 Nations 2027", "canalsport", "sixnations", ("FRA", "IRL")),
    ("HIGHLIGHTS | France v South Africa | THE GREATEST FINAL IN RUGBY'S HISTORY!", "nationschamp", "nationschamp", ("FRA", "RSA")),
    ("England vs New Zealand | Highlights | Nations Championship 2026", "skypl", "nationschamp", ("ENG", "NZL")),
])
def test_detects_rugby(title, src, league, teams):
    r = c(title, src)
    assert r and (r.league, r.teams) == (league, teams)


def test_rugby_and_football_clubs_stay_apart():
    # Same cities: the competition named in the title decides.
    assert c("Le résumé de Toulouse / Lyon - Ligue 1 2026-27 (J14)", "canalsport").league == "ligue1"
    # National teams without a rugby competition named: neither rugby nor a football league game.
    assert c("France - Angleterre : le résumé", "canalsport") is None


@pytest.mark.parametrize("title,src", [
    ("TOP 14 - Essai de Paul GRAOU (ST) - Stade Toulousain - Racing 92", "top14"),
    ("PRO D2 Saison 2026-2027 J13 - Résumé US Montauban - Valence Romans", "top14"),
    ("RE-WATCH | Ireland v France | 2023 | Nothing but epic tries and drama!", "sixnations"),
    ("HIGHLIGHTS | Wales v Italy | U20 Six Nations", "sixnations"),
    ("HIGHLIGHTS | England v France | Guinness Women's Six Nations", "sixnations"),
    ("TROPHY LIFT | France lifts the Nations Championship trophy!", "nationschamp"),
])
def test_rugby_rejects(title, src):
    assert c(title, src) is None


@pytest.mark.parametrize("title,src", [
    ("NFL Highlights | Miami Dolphins @ Denver Broncos | Week 13 | Sky Sport NFL", "skyde"),
    ("NHL Highlights | Boston Bruins @ Los Angeles Kings | Sky Sport", "skyde"),
])
def test_other_sports_rejected(title, src):
    assert c(title, src) is None


# Ligue 1's own channel titles its French highlights like headlines; the description names the game.
L1_FR = "Revivez les meilleurs moments de OLYMPIQUE DE MARSEILLE - OGC NICE (1-0)\n\nLigue 1 McDonald's - Saison 2026/2027"


@pytest.mark.parametrize("title,desc,teams", [
    ("Höjbjerg FAIT CHAVIRER l’OM avec un BIJOU et DOUCHE Nice | 13ème journée - Ligue 1 McDonald's 26/27",
     L1_FR, ("OM", "OGCN")),
    ("Sasso PIÈGE Lens, Bodart EN FEU, 1er SUCCÈS pour Le Havre | 13ème journée - Ligue 1 McDonald's 26/27",
     "Revivez les meilleurs moments de RC LENS - LE HAVRE AC (0-1)", ("RCL", "HAC")),
    ("OLYMPIQUE DE MARSEILLE - OGC NICE (1-0) | Week 13 - Ligue 1 McDonald's 26/27",
     "Relive the best moments of OLYMPIQUE DE MARSEILLE - OGC NICE (1-0) in video.", ("OM", "OGCN")),
])
def test_official_channel_headline_titles(title, desc, teams):
    r = c(title, "ligue1", description=desc, duration=780)
    assert r and (r.league, r.teams) == ("ligue1", teams)


@pytest.mark.parametrize("title,src,desc", [
    # Not an official channel: a headline alone is not enough.
    ("Höjbjerg FAIT CHAVIRER l’OM avec un BIJOU et DOUCHE Nice", "beinfr", L1_FR),
    # An official channel, but the description is not a game's highlights.
    ("PAIXÃO : « JE SUIS HEUREUX D'ÊTRE DANS UN CLUB GIGANTESQUE COMME L'OM » Nice", "ligue1",
     "IGOR PAIXÃO : « JE ME VOIS RESTER LONGTEMPS À MARSEILLE »"),
    ("Le TOP ARRÊTS de la 13ème journée | Ligue 1 McDonald's 26/27", "ligue1",
     "Bienvenue sur la chaîne YouTube officielle de la Ligue 1 McDonald's."),
    ("TOUS LES BUTS de la 13ème journée | Ligue 1 McDonald's 26/27", "ligue1",
     "Bienvenue sur la chaîne YouTube officielle de la Ligue 1 McDonald's."),
])
def test_official_channel_headline_rejects(title, src, desc):
    assert c(title, src, description=desc, duration=780) is None


@pytest.mark.parametrize("title,src,league,teams", [
    ("Chelsea 3-0 Liverpool | HIGHLIGHTS - Extended | Premier League 2026/27", "chelsea", "epl", ("CHE", "LIV")),
    ("Le résumé de Tottenham vs Arsenal  - Premier League 2026-27 (J14)", "canalafr", "epl", ("TOT", "ARS")),
    ("Résumé : SUNS @ ROCKETS, ŞENGÜN et BOOKER se livrent un DUEL XXL !", "nbaextra", "nba", ("PHX", "HOU")),
])
def test_new_sources(title, src, league, teams):
    r = c(title, src, duration=600)
    assert r and (r.league, r.teams) == (league, teams)


@pytest.mark.parametrize("title,src", [
    ("EMEGHA & ALONSO react post-Liverpool | Chelsea 3-0 Liverpool | Premier League 2026/27", "chelsea"),
    ("WSL highlights | Manchester United 2-0 Palace", "manutd"),
    ("Highlights | Chelsea 2-1 Arsenal | Premier League 2", "chelsea"),
    ("Pitchside highlights | Fulham 1-2 AFC Bournemouth", "fulham"),
    ("Stunning Sarr Brace 😍| Spurs 1-3 Crystal Palace | Classic Premier League Highlights", "spurs"),
])
def test_club_channel_rejects(title, src):
    assert c(title, src, duration=600) is None


@pytest.mark.parametrize("title,src", [
    ("ARSENAL’S GABRIEL SCORES HUGE GOALS! | Spurs, Man City, Liverpool & More!", "arsenal"),
    ("GOALS, NUTMEGS & IN THE GYM | Inside Training | Arsenal v Manchester City", "arsenal"),
    ("Sunderland vs Tottenham Hotspur Through The Years: Archive Highlights", "sunderland"),
])
def test_club_channel_extras_rejected(title, src):
    assert c(title, src, duration=600) is None


@pytest.mark.parametrize("title,src,league,teams", [
    ("[Highlights] Premier League 2026/27 : สเปอร์ส vs อาร์เซน่อล (6-12-69)", "monomax", "epl", ("TOT", "ARS")),
    ("[Highlights] Premier League 2026/27 : แมนเชสเตอร์ ซิตี้ vs ฟูแล่ม (21-11-69)", "monomax", "epl", ("MCI", "FUL")),
    ("ไฮไลท์ฟุตบอล กัลโซ เซเรีย อา 26/27 สัปดาห์ที่ 14 : มิลาน พบ ปาร์มา", "truevisions", "seriea", ("MIL", "PAR")),
    ("ไฮไลท์ฟุตบอล ลาลีกา 2026/27 สัปดาห์ 14 : เอลเช พบ แอต. มาดริด", "truevisions", "laliga", ("ELC", "ATM")),
    ("ไฮไลท์ฟุตบอล ยูฟ่า แชมเปี้ยนส์ ลีก 26/27 รอบลีกเฟส นัด 5 : ลีลล์ พบ บาเยิร์น", "truevisions", "ucl",
     ("ligue1:LOSC", "bundesliga:FCB")),
    ("[ไฮไลต์] บาเยิร์น มิวนิค พบ พาเดอร์บอร์น 07 | บุนเดสลีกา", "aisplay", "bundesliga", ("FCB", "SCP")),
    ("ไฮไลต์ บุรีรัมย์ ยูไนเต็ด พบ การท่าเรือ เอฟซี | บีวายดี ซีไลออน ซิกส์ลีกหนึ่ง 26/27 | 6-12-2569",
     "thaileague", "thaileague", ("BUR", "POR")),
    ("[ไฮไลต์] ลำพูน วอริเออร์ พบ ชลบุรี เอฟซี | ไทยลีก 1", "aisplay", "thaileague", ("LAM", "CHO")),
    ("HIGHLIGHTS: EVERTON - FULHAM | 90 PHÚT ĐẦY KỊCH TÍNH, ĐÁNH RƠI 3 ĐIỂM", "fptbongda", "epl", ("EVE", "FUL")),
    ("HIGHLIGHTS: SHB ĐÀ NẴNG - THỂ CÔNG-VIETTEL | HIỆP 2 SÔI NỔI", "fptbongdaviet", "vleague", ("DNA", "TCV")),
    ("[HIGHLIGHTS] CÔNG AN TP. HCM VS HOÀNG ANH GIA LAI | NGƯỢC DÒNG KHÓ TIN | LPBANK VLEAGUE 1- 2026/2027",
     "vleague", "vleague", ("CAS", "HAG")),
    ("HIGHLIGHTS: CÔNG AN HÀ NỘI - HÀ NỘI | DERBY THỦ ĐÔ", "fptbongdaviet", "vleague", ("CAH", "HAN")),
    ("HIGHLIGHTS: VIỆT NAM - THÁI LAN | CHUNG KẾT ASEAN HYUNDAI CUP 2026", "fptbongdaviet", "aseancup",
     ("nations:VIE", "nations:THA")),
    ("ไฮไลท์ฟุตบอล อาเซียน คัพ 2026 : ไทย พบ มาเลเซีย", "truevisions", "aseancup", ("nations:THA", "nations:MAS")),
])
def test_southeast_asia(title, src, league, teams):
    r = classify(title, S[src], duration=400, published=datetime(2026, 12, 6, tzinfo=timezone.utc))
    assert r and (r.league, r.teams) == (league, teams), r


@pytest.mark.parametrize("title,src", [
    ("ไฮไลต์ พีที สตูล เอฟซี พบ พัทยา ยูไนเต็ด | บีวายดี ซีล ไฟว์ ลีกสอง 26/27 | 6-12-2569", "thaileague"),
    ("[ไฮไลต์] ชาลเก้ 04 พบ แฮร์ธา เบอร์ลิน | บุนเดสลีกา 2", "aisplay"),
    ("HIGHLIGHTS: U17 TÂY BAN NHA - U17 PHÁP | KỊCH BẢN KHÔNG NGỜ", "fptbongda"),
    ("ไฮไลท์มวยไทย มวยไทยพันธมิตร: สิงห์ดอย พุ่มพันธ์ม่วง พบ ดาร์กี้ เฮียตี๋โคราช", "truevisions"),
    ("[Highlights] EFL Championship 2026/27 : Sheffield United vs West Ham United (05-12-69)", "monomax"),
    ("TRANH CÃI CHECK VAR, NIỀM VUI ĐẾN VỚI ĐỘI CHỦ SÂN EMIRATES | FOCUS CAM", "fptbongda"),
])
def test_southeast_asia_rejects(title, src):
    assert classify(title, S[src], duration=400, published=datetime(2026, 12, 6, tzinfo=timezone.utc)) is None


def test_thai_and_vietnamese_normalize():
    assert normalize("แมนฯ ซิตี้") == normalize("แมน ซิตี")
    assert normalize("THANH HOÁ") == normalize("Thanh Hóa") == " thanh hoa "
    assert normalize("Đà Nẵng") == " da nang "


@pytest.mark.parametrize("title,league,teams,lang", [
    ("7 ESSAIS ! | ASM Clermont Auvergne - Leinster Rugby | Investec Champions Cup Résumés vidéo",
     "championscup", ("ASM", "LEN"), "fr"),
    ("Close contest | Stade Rochelais v 10bet Lions | Investec Champions Cup Extended Highlights",
     "championscup", ("SR", "LIO"), "en"),
    ("BATAILLE INTENSE | LOU Rugby v Hollywoodbets Sharks | EPCR Challenge Cup Temps forts",
     "challengecup", ("LOU", "SHA"), "fr"),
    ("Rewind the Madness! 🔁 | Scarlets vs. Newcastle Red Bulls | EPCR Challenge Cup Extended Highlights",
     "challengecup", ("SCA", "NEW"), "en"),
])
def test_epcr(title, league, teams, lang):
    r = classify(title, S["epcr"], duration=600, published=datetime(2026, 12, 12, tzinfo=timezone.utc))
    assert r and (r.league, r.teams, r.lang) == (league, teams, lang), r


@pytest.mark.parametrize("title", [
    "A BATTLE IN FRANCE | Clermont vs Leicester 2022 | Investec Champions Cup Highlights",
    "Cardiff Blues v Gloucester Rugby | Final Highlights 2018 | EPCR Challenge Cup",
    "What a Throwback! | Harlequins vs Stade Français 2011 | EPCR Challenge Cup",
    "Top 10 South African Tries vs Top 10 French Tries | Round 1 Investec Champions Cup Highlights",
])
def test_epcr_rejects(title):
    assert classify(title, S["epcr"], duration=600, published=datetime(2026, 12, 12, tzinfo=timezone.utc)) is None


@pytest.mark.parametrize("title,src,league,teams", [
    ("CHIVAS 1-1 MONTERREY | ¡El Rebaño avanza a la Gran Final del AP26!", "ligamx", "ligamx", ("GDL", "MTY")),
    ("CRUZ AZUL 2 (6)- (2) 2 LEÓN CF VUELTA AP26| La Máquina VA POR EL BICAMPEONATO", "ligamx", "ligamx",
     ("CAZ", "LEO")),
    ("RAYADOS 3-2 SANTOS J1 AP 2026 l Matías Almeyda debuta con victoria", "ligamx", "ligamx", ("MTY", "SAN")),
    ("New England Revolution vs. Columbus Crew | Full Match Highlights | 2026 Audi MLS Cup Playoffs", "mls", "mls",
     ("NE", "CLB")),
    ("Inter Miami CF vs. Charlotte FC | Full Match Highlights | Decision Day Drama!", "mls", "mls", ("MIA", "CLT")),
    ("RACING 1 - 2 INDEPENDIENTE | Resumen del partido | #TorneoMercadoLibre Clausura 2026 🏆", "lpf", "lpf",
     ("RAC", "IND")),
    ("ESTUDIANTES DE RÍO CUARTO 0 - 1 ESTUDIANTES | Resumen del partido | #TorneoMercadoLibre Clausura 2026",
     "lpf", "lpf", ("ERC", "EST")),
    ("MELHORES MOMENTOS: VASCO 3 X 0 VITÓRIA | BRASILEIRÃO 2026 | 38ª RODADA", "cazetv", "brasileirao",
     ("VAS", "VIT")),
    ("SANTOS 4 X 0 BOTAFOGO | MELHORES MOMENTOS | 38ª RODADA | BRASILEIRÃO 2026 | ge tv", "getv", "brasileirao",
     ("SAN", "BOT")),
    ("ATLÉTICO-MG 2 X 1 INTERNACIONAL | MELHORES MOMENTOS | 37ª RODADA | BRASILEIRÃO 2026 | ge.globo", "getv",
     "brasileirao", ("CAM", "INT")),
])
def test_americas(title, src, league, teams):
    r = classify(title, S[src], duration=500, published=datetime(2026, 12, 6, tzinfo=timezone.utc))
    assert r and (r.league, r.teams) == (league, teams), r


@pytest.mark.parametrize("title,src", [
    ("VÉLEZ 0 - 4 BOCA I Resumen del partido I #TorneoProyección Clausura 2026", "lpf"),
    ("LEÓN 3-0 REAL SALT LAKE | ¡La Fiera golea y está en Semifinales! | LEAGUES CUP 2026", "ligamx"),
    ("Son Heung-Min Bags a First-Half Brace in Do-or-Die Playoff Clash! | 2026 Audi MLS Cup Playoffs", "mls"),
    ("GRÊMIO 1 X 2 PALMEIRAS | MELHORES MOMENTOS | FINAL DA COPA DO BRASIL 2026 | ge.globo", "getv"),
    ("TODOS OS GOLS DO ATHLETICO-PR NO BRASILEIRÃO 2026 | LISTAS | ge.globo", "getv"),
    ("SÃO PAULO 1 X 2 ATLÉTICO-MG | MELHORES MOMENTOS | COPA DO BRASIL SUB-20 2026 | sportv", "getv"),
])
def test_americas_rejects(title, src):
    assert classify(title, S[src], duration=500, published=datetime(2026, 12, 6, tzinfo=timezone.utc)) is None


def test_americas_descriptions_ignored():
    when = datetime(2026, 12, 6, tzinfo=timezone.utc)
    r = classify("TOLUCA 2-1 CRUZ AZUL SF IDA AP26 | ¡El DIABLO hace pesar el INFIERNO!", S["ligamx"], duration=595,
                 published=when, description="SIENTE TU LIGA también en YouTube. Suscríbete y no te pierdas detalle "
                 "de TODO lo que pasa en la #LigaBBVAMX y Liga BBVA Expansión MX")
    assert r and r.teams == ("TOL", "CAZ")
    r = classify("ARGENTINOS 1 - 2 INDEPENDIENTE | Resumen del partido | #TorneoMercadoLibre Clausura 2026", S["lpf"],
                 duration=600, published=when, description="¡El Rojo ganó en La Paternal y pasó a Cuartos de Final!")
    assert r and r.teams == ("ARG", "IND")


# Champions League clubs, kept for their C1 highlights only (Source.only).
@pytest.mark.parametrize("title,src,duration,teams", [
    ("HIGHLIGHTS | Real Madrid 4-1 RB Leipzig | Champions League", "realmadrid", 71, ("laliga:RMA", "bundesliga:RBL")),
    ("📺 ÖZET | Galatasaray 1-0 Aston Villa (Spikersiz Doğal Ambiyans) #GSvAVL #UCL", "galatasaray", 117,
     ("superlig:GAL", "epl:AVL")),
    ("#UCL HIGHLIGHTS | Slavia - Arsenal 1:2", "slavia", 119, ("europe:SLA", "epl:ARS")),
    ("Defeat at the Allianz Arena | FC Bayern vs. Slavia Praha 3-5 | Champions League Match Recap", "bayern", 120,
     ("bundesliga:FCB", "europe:SLA")),
    ("RETOUR EN FORCE EN LIGUE DES CHAMPIONS I PSG 6-1 BRATISLAVA", "psg", 90, ("ligue1:PSG", "europe:SLO")),
    ("Maç Özeti: Shakhtar Donetsk 0-1 Fenerbahçe | UEFA Şampiyonlar Ligi 5. hafta", "fenerbahce", 107,
     ("europe:SHA", "superlig:FEN")),
    ("Le résumé vidéo de LOSC - Real Betis en Champions League (2-3) 🎬🌟", "losc", 120, ("ligue1:LOSC", "laliga:BET")),
    ("CLUB BRUGGE - LIVERPOOL | HIGHLIGHTS | CHAMPIONS LEAGUE 2026-2027", "brugge", 120, ("proleague:CLB", "epl:LIV")),
])
def test_ucl_clubs(title, src, duration, teams):
    r = c(title, src, duration=duration)
    assert r and r.league == "ucl" and r.teams == teams


@pytest.mark.parametrize("title,src,duration", [
    ("HIGHLIGHTS | FC BARCELONA 6 vs 0 SERVETTE WOMEN | UEFA WOMEN'S CHAMPIONS LEAGUE🔵🔴", "barca", 190),
    ("BENFICA 2-3 ROMA | Uefa Women's Champions League 2026-27", "roma", 117),
    ("🔥MATCH PREVIEW: FC BARCELONA vs MANCHESTER CITY 🔥| UEFA CHAMPIONS LEAGUE 26/27", "barca", 499),
    ("Inside our trip to Lille! 🎥 | Behind the Scenes vs OSC Lille | Champions League", "bayern", 719),
    ("WARMING-UP 🔥 | Feyenoord - FC Porto | Champions League 26/27", "feyenoord", 475),
    ("CLUB BRUGGE | EUROPEAN TOUR | CHAMPIONS LEAGUE: PSV - CLUB BRUGGE | 2026-2027", "brugge", 148),
    ("#UCL OHLASY | David Jurásek po Villarrealu", "slavia", 93),
    ("Robben, Lewandowski & Co. ON FIRE! 🤯 | FC Bayern vs. Arsenal FC | Champions League Highlights 2017", "bayern", 240),
    ("Le LOSC tenu en échec par Bodø/Glimt en Champions League (0-0) malgré un domination globale 🤝", "losc", 129),
    # their league games: not this source's competition
    ("Olise the difference as Bayern return top | Bayern Munich 1-0 Paderborn | Bundesliga Highlights", "bayern", 120),
    ("VILLARREAL-SABAH | IÑIGO PÉREZ POST-PARTIDO | CHAMPIONS", "villarreal", 761),
])
def test_ucl_clubs_rejects(title, src, duration):
    assert c(title, src, duration=duration) is None


def test_handball_is_not_ligue1():
    assert c("Résumé : NANTES reste AU CONTACT DU PSG en s'imposant à NÎMES", "beinfr", duration=755,
             description="[📺 RÉSUMÉ VIDÉO] 🤾 #DaikinStarLigue \n👏 Le HBC Nantes s'impose") is None
    assert c("Résumé : MONTPELLIER s'offre le DERBY face à TOULOUSE !", "beinfr", duration=549,
             description="[📺RÉSUMÉ] 🤾‍♂️ #HandExtra \nLe derby d'Occitanie") is None


# Belgium (Pro League's channel, French and Dutch) and Greece (titles in Greek).
@pytest.mark.parametrize("title,src,teams,lang", [
    ("Résumé | Union SG - KAA Gent - 2026-2027", "proleague", ("USG", "GNT"), "fr"),
    ("Samenvatting | St. Liège - Club Brugge - 2026-2027", "proleague", ("STL", "CLB"), "nl"),
    ("Résumé | KVC Westerlo - RAAL - 2026-2027", "proleague", ("WES", "RAAL"), "fr"),
    ("Παναιτωλικός - Ατρόμητος 2 - 1 | Highlights - Stoiximan Super League - 07/12/2026 | MagentaTV", "magentagr",
     ("PNT", "ATR"), "el"),
    ("ΟΦΗ - ΠΟΤ Ηρακλής 2 - 0 | Highlights - Stoiximan Super League - 06/12/2026 | MagentaTV", "magentagr",
     ("OFI", "IRA"), "el"),
    ("Παναθηναϊκός - Άρης 2-0 | HIGHLIGHTS | Stoiximan Super League | ΣΠΟΡ FM TV", "sporfm", ("PAO", "ARI"), "el"),
    ("Τα στιγμιότυπα του ΠΑΟΚ-Βόλος- PAOK TV", "paok", ("PAOK", "VOL"), "el"),
    ("AEK – ΠΑΟΚ 3-2 | Highlights Super League 26/27 – MD12 | ΑΕΚ F.C.", "aek", ("AEK", "PAOK"), "el"),
])
def test_belgium_greece(title, src, teams, lang):
    league = "proleague" if src == "proleague" else "gsl"
    r = c(title, src, duration=360)
    assert r and r.league == league and r.teams == teams and r.lang == lang


@pytest.mark.parametrize("title,src", [
    ("Résumé | RSCA Futures - FCV Dender  - 2026-2027", "proleague"),
    ("Samenvatting | Jong Genk - Francs Borains - 2026-2027", "proleague"),
    ("TOUS LES BUTS | Journée 13 - Jupiler Pro League", "proleague"),
    ("Ντζίκι Βαρσοβίας - Ηρακλής 90 - 82 | HIGHLIGHTS | FIBA Europe Cup | ΣΠΟΡ FM TV", "sporfm"),
    ("Μύκονος Betsson BC – Παναθηναϊκός AKTOR 72-89 | HIGHLIGHTS | Stoiximan GBL | ΣΠΟΡ FM TV", "sporfm"),
    ("Καλαμάτα - ΠΑΟΚ 2-2 | HIGHLIGHTS |  Superbet Κύπελλο Ελλάδας | ΣΠΟΡ FM TV", "sporfm"),
    ("Super League K17: ΑΕΚ-Καλαμάτα 6-1 | AEK F.C.", "aek"),
    ("Η παρακάμερα του ΠΑΟΚ-Βόλος - PAOK TV", "paok"),
    ("Τα στιγμιότυπα του ΠΑΟΚ-Παρτιζάν - PAOK TV", "paok"),
    ("Μπάγερν Μονάχου - Σλάβια Πράγας 3-5 | Highlights - UEFA Champions League 26/27 - 8/12/26 | MagentaTV", "magentagr"),
    ("Βιγιαρεάλ - Ρεάλ Σοσιεδάδ 3 - 1 | Highlights - LaLiga EA SPORTS 2026/27 - 05/12/2026 | MagentaTV", "magentagr"),
])
def test_belgium_greece_rejects(title, src):
    assert c(title, src, duration=360) is None


def test_pro_league_language_from_title():
    # YouTube says "en" for both versions: the title's word decides.
    r = c("Samenvatting | Union SG - KAA Gent - 2026-2027", "proleague", duration=360, audio_lang="en")
    assert r and r.lang == "nl"
    r = c("Résumé | Union SG - KAA Gent - 2026-2027", "proleague", duration=360, audio_lang="en")
    assert r and r.lang == "fr"


# Japan: J.LEAGUE International, English titles, often after a hook ("LATE COMEBACK! | ...").
@pytest.mark.parametrize("title,teams", [
    ("Urawa Reds vs Nagoya Grampus HIGHLIGHTS | J.League", ("URA", "NAG")),
    ("LATE COMEBACK! | V-Varen Nagasaki vs Shimizu S-Pulse HIGHLIGHTS | J.League", ("NGS", "SHI")),
    ("The Tokyo Classic DELIVERS! 🤩 | FC Machida Zelvia vs Tokyo Verdy HIGHLIGHTS | J.League", ("MAC", "VER")),
    ("LATE DRAMA! 🤯 Yokohama F･Marinos vs Tokyo Verdy HIGHLIGHTS | J.League", ("YFM", "VER")),
    ("The Tamagawa Clasico! 🤩 | FC TOKYO vs Kawasaki Frontale HIGHLIGHTS | J.League", ("FCT", "KAW")),
])
def test_j1(title, teams):
    r = c(title, "jleague", duration=610)
    assert r and r.league == "j1" and r.teams == teams and r.lang == "en"


@pytest.mark.parametrize("title,dur", [
    ("EIGHT-GOAL THRILLER! 👀 | Albirex Niigata vs Ventforet Kofu HIGHLIGHTS | J.League 2", 610),
    ("GOALS GALORE ⚽️ | Every Goal In J3 - Match Week 21 | J.League", 677),
    ("TIGHT MATCHES ALL AROUND! 👌 | Every Goal In U21 J.League - Match Week 9", 532),
    ("LAST-MINUTE GOALKEEPER GOAL! 🤩 | Weekly Highlights Show - Matchweek 18 | J.League 2026/27", 842),
    ("Sanfrecce Hiroshima v Vissel Kobe - Full Match | J.League", 6230),
    ("KING KAZU RETURNS! 🥹 Fukushima United FC vs FC Ryukyu HIGHLIGHTS | J.League", 600),
    ("SUPER LATE DRAMA! | Kawasaki Frontale vs. Gamba Osaka | 2024 Throwback", 874),
    ("Yuya Osako fires Vissel Kobe ahead vs Sanfrecce Hiroshima! 👌  #jleague", 16),
    ("10 Minutes Of The BEST Goals From The Osaka Derby 🤯 Gamba Osaka v Cerezo Osaka | J.League", 606),
])
def test_j1_rejects(title, dur):
    assert c(title, "jleague", duration=dur) is None


# The J.League's Japanese channel: J1 kept, J2, J3 and the U-21 sides of J1 clubs dropped;
# "vs" glued to a Latin name (vsＦＣ東京, vsV・ファーレン).
@pytest.mark.parametrize("title,teams", [
    ("【公式】ハイライト：ＦＣ町田ゼルビアvsファジアーノ岡山 明治安田Ｊ１リーグ 第18節 2026/12/6", ("MAC", "OKA")),
    ("【公式】ハイライト：横浜Ｆ・マリノスvsＦＣ東京 明治安田Ｊ１リーグ 第17節 2026/11/29", ("YFM", "FCT")),
    ("【公式】ハイライト：水戸ホーリーホックvsV・ファーレン長崎 明治安田Ｊ１リーグ 第17節 2026/11/29", ("MIT", "NGS")),
    ("【公式】ハイライト：東京ヴェルディvs京都サンガF.C. 明治安田Ｊ１リーグ 第18節 2026/12/5", ("VER", "KYO")),
    ("【公式】ハイライト：U-21 浦和レッズvsU-21 ガンバ大阪 Ｕ－２１ Ｊリーグ 交流戦ラウンド 第3節 2026/11/29", None),
    ("【公式】ハイライト：ベガルタ仙台vs湘南ベルマーレ 明治安田Ｊ２リーグ 第21節 2026/12/6", None),
    ("【公式】ハイライト：レノファ山口ＦＣvsロアッソ熊本 明治安田Ｊ３リーグ 第21節 2026/12/9", None),
])
def test_j1_japanese(title, teams):
    r = c(title, "jleagueja", duration=185)
    if teams is None:
        assert r is None
    else:
        assert (r.league, r.teams, r.lang) == ("j1", teams, "ja")


def test_a_games_description_may_say_attigi():
    """« attığı » rejects a title (a list of goals), not a description (« Zabarnyi'nin attığı golle »)."""
    assert c("Paris Saint-Germain - Troyes | 10. Hafta MAÇ ÖZETİ | Ligue 1 McDonald's - 2026/2027", "beintr",
             description="Parc des Princes'te oynanan maçın 39. dakikasında Zabarnyi'nin attığı golle PSG önde.")


# AD Sports (Abu Dhabi, Arabic): the Serie A's summaries only, titled by their score (scope, 14 Dec 2026).
@pytest.mark.parametrize("title,expected", [
    ("نابولي 1 - 1 ميلان | الجولة 15 - الدوري الإيطالي موسم 2026 - 2027", ("NAP", "MIL")),
    ("انتر 3 - 3 تورينو | الجولة 15 - الدوري الإيطالي موسم 2026 - 2027", ("INT", "TOR")),
    ("لاتسيو 2 - 1 روما | الجولة 15 - الدوري الإيطالي موسم 2026 - 2027", ("LAZ", "ROM")),
    ("يوفنتوس 2 - 0 فيورنتينا | الجولة 15 - الدوري الإيطالي موسم 2026 - 2027 | المباراة كاملة", None),
    ("مباشر | الدوري الإيطالي", None),
    ("الظفرة 1 - 0 النصر | الجولة 11 - دوري أدنوك للمحترفين موسم 2026 - 2027", None),
    ("برنامج Full-Time | 13 ديسمبر 2026", None),
])
def test_ad_sports_keeps_serie_a_summaries_only(title, expected):
    c = classify(title, S["adsports"])
    assert (c and c.teams) == expected
    if c:
        assert (c.league, c.lang) == ("seriea", "ar")


def test_an_interview_is_no_highlight_on_any_channel():
    # Stan Sport, 13 Dec 2026: « goals » made it a highlight, played as the game's « Le résumé » (UX).
    title = "MAURICIO POCHETTINO: 'We DOMINATED but you NEED to score goals' 🗣️ Man United lose to Crystal Palace"
    desc = "Mauricio Pochettino speaks to the media after Manchester United's 2-1 loss to Crystal Palace in Matchweek 15."
    assert classify(title, S["stansport"], duration=443, description=desc) is None
    # A highlight that quotes someone stays one.
    assert classify("Arteta: 'We were brilliant' | Arsenal 3-0 Chelsea | Premier League Highlights", S["stansport"],
                    duration=443, description="Watch the highlights.")


def test_a_basketball_channel_never_files_into_football():
    """beIN's « NBA Extra » carries the NBA and the EuroLeague, and titles in French without the league's name:
    « REAL MADRID – VALENCE » was filed in LaLiga (the user, 18 Dec 2026)."""
    from highlights.catalog import SOURCES
    bein = next(s for s in SOURCES if s.key == "nbaextra")
    for title, league, teams in [
        ("Résumé : REAL MADRID – VALENCE, un exploit de Théo MALEDON et des Merengue ?", "euroleague", ("RMA", "VBC")),
        ("Résumé : PANATHINAIKOS - OLYMPIACOS, CHOC entre les MEILLEURES ÉQUIPES d'EUROPE", "euroleague", ("PAO", "OLY")),
        ("Résumé : BARÇA - PARIS, NADIR HIFI EN HÉROS dans un match de DINGUE !", "euroleague", ("BAR", "PRS")),
        ("Résumé : LAKERS @ WOLVES, DONCIC en mode HISTORIQUE", "nba", ("LAL", "MIN")),
    ]:
        c = classify(title, bein, duration=600)
        assert c and (c.league, c.teams) == (league, teams), title


def test_the_womens_league_by_its_name():
    """« Arkema Première Ligue » is the women's league: its OM – Montpellier is no Ligue 1 game (the user, 20 Dec 2026)."""
    from highlights.catalog import SOURCES_BY_KEY
    from highlights.classify import classify
    src = next(s for s in SOURCES_BY_KEY.values() if "ligue1" in s.leagues)
    assert classify("Une fin de match RENVERSANTE, le résumé de OM / Montpellier FC - Arkema Première Ligue 2026-27", src) is None


def test_a_cup_by_its_turkish_name():
    from highlights.catalog import SOURCES_BY_KEY
    from highlights.classify import classify
    a = classify("Nice - Toulouse | MAÇ ÖZETİ | Fransa Kupası Son 32 Turu - 2026/2027", SOURCES_BY_KEY["beintr"])
    b = classify("Liverpool - Bournemouth - Maç Özeti - İngiltere Lig Kupası | Çeyrek Final", SOURCES_BY_KEY["ssport"])
    assert (a.league, b.league) == ("cdf", "carabao")  # the cup's own game (the scope, 20 Dec 2026), not Ligue 1's
    # another cup in Turkish, one we do not follow: no league game either
    assert classify("Galatasaray - Fenerbahçe | MAÇ ÖZETİ | Ziraat Türkiye Kupası", SOURCES_BY_KEY["beintr"]) is None


def test_taiwan_s_channels():
    """緯來體育台 (the NBA and the UFC among Taiwanese sports) and DAZN Taiwan (LaLiga): Chinese team names read from
    the titles, the rest of what they post left out (the scope's hand-off of 20 Dec 2026)."""
    from highlights.catalog import LIVE_SOURCES, SOURCES_BY_KEY
    from highlights.classify import classify
    v, d = SOURCES_BY_KEY["videoland"], SOURCES_BY_KEY["dazntw"]
    c = classify("【2026-27 NBA】12/19#洛杉磯湖人 vs #明尼蘇達灰狼 全場賽事精華｜FULL GAME HIGHLIGHTS", v, duration=600)
    assert (c.league, set(c.teams), c.lang) == ("nba", {"LAL", "MIN"}, "zh")
    c = classify("【2026-27 NBA】12/18 #達拉斯獨行俠 vs #費城七六人 全場賽事精華｜ FULL GAME HIGHLIGHTS", v, duration=600)
    assert set(c.teams) == {"DAL", "PHI"}
    c = classify("【UFC終極格鬥冠軍賽】Charles Oliveira vs Diego Lopes 賽事精華｜20261213｜2026 UFC 鎖定緯來！", v, duration=300)
    assert c.league == "ufc"  # its bout is found on the night's card, as any MMA channel's
    c = classify("【西甲】第16輪 皇家馬德里 vs. 奧薩蘇納│Game Highlights", d, duration=300)
    assert (c.league, set(c.teams)) == ("laliga", {"RMA", "OSA"})
    for title, src in (("【2026-27 TPBL】12/19 #高雄全家海神 vs #新北國王 全場賽事精華｜#KaohsiungAquas vs #NewTaipeiKings FULL GAME HIGHLIGHTS", v),
                       ("2026.12.19 NBA Daily｜2026-27 NBA 賽季 請鎖定 緯來體育台 APP！", v),
                       ("12/19 115學年度高級中等學校籃球甲級聯賽女生組｜複賽｜永平高中 vs 北一女中 全場精華", v),
                       ("【西甲】第16輪五大進球│Top 5 Goals of the Week", d),
                       ("開賽不到5分鐘就破蛋 #McCaffrey 50碼達陣 2026.12.18 舊金山49人 vs 洛杉磯閃電", d)):
        assert classify(title, src, duration=300) is None, title
    assert {"videoland", "dazntw"} <= {s.key for s in LIVE_SOURCES}  # read since 21 Dec 2026


def test_premier_sports_takes_the_competition_from_its_description():
    """Premier Sports' titles name the two sides only: the description's first line names the competition
    (scope's reading of 24 Dec 2026, 87 summaries out of 87), and nothing else decides."""
    ps = S["premiersports"]

    def c(title, line, dur=360):
        return classify(title, ps, duration=dur, description=line + "\nSubscribe to Premier Sports")

    # Lyon and Toulouse are football clubs too: the line says the Top 14
    g = c("HIGHLIGHTS | Lyon 35-22 Toulouse | Hosts end Toulouse's winning streak",
          "Highlights from Lyon 35-22 Toulouse, TOP 14, 12/12/2026")
    assert g.league == "top14" and len(g.teams) == 2
    assert c("HIGHLIGHTS | Athletic Club 2-1 Real Betis | 10-men complete impressive comeback",
             "Highlights from Athletic Club 2-1 Real Betis, LALIGA EA Sports, 20/12/2026").league == "laliga"
    assert c("HIGHLIGHTS | Racing 92 52-24 Gloucester Rugby | Home side produce commanding performance",
             "Highlights from Racing 92 52-24 Gloucester Rugby, Investec Champions Cup, 13/12/2026").league == "championscup"
    assert c("HIGHLIGHTS | Ospreys 18-17 Harlequins | Hosts claim hard-fought win in Swansea",
             "Highlights from Ospreys 18-17 Harlequins, EPCR Challenge Cup, 13/12/2026").league == "challengecup"
    # the headline's « shootout » is not a shoot-out shown whole
    assert c("HIGHLIGHTS | Cartagena 1-1 Sevilla (0-2 on pens) | Sevilla outlast opponents in shootout",
             "Highlights from Cartagena 1-1 Sevilla (0-2 on pens), Copa del Rey, Round of 32, 17/12/2026").league == "copadelrey"
    assert c("HIGHLIGHTS | Bologna 1-1 Palermo (2-1 on pens) | Skorupski leads Rossoblu through Coppa shootout",
             "Highlights from Bologna 1-1 Palermo (2-1 on pens), Coppa Italia, 03/12/2026").league == "coppaitalia"
    # competitions it was not taken for, whatever the clubs
    assert c("HIGHLIGHTS | Bayern Munich 6-1 Hertha BSC | Michael Olise makes scoring return",
             "Highlights from Bayern Munich 6-1 Hertha BSC, DFB-Pokal, 02/12/2026") is None
    assert c("HIGHLIGHTS | Inter 1-2 Lazio | Gattuso ends Lazio's wait for a trophy with Supercoppa glory",
             "Highlights from Inter 1-2 Lazio, Supercoppa Italiana, 22/12/2026") is None
    assert c("HIGHLIGHTS | River Plate 3-1 Lanús | Thiago Almada seals River's place",
             "Highlights from River Plate 3-1 Lanús, Liga Profesional de Fútbol, 30/11/2026") is None
    assert c("HIGHLIGHTS | Dundee 2-0 Raith Rovers | Dundee through",
             "Highlights from Dundee 2-0 Raith Rovers, Scottish Gas Scottish Cup, 30/11/2026") is None
    # Scotland's Premiership, since 27 Dec 2026: the few games it shows the UK and Ireland
    old_firm = c("HIGHLIGHTS | Celtic 2-0 Rangers | Old Firm joy",
                 "Highlights from Celtic 2-0 Rangers, William Hill Premiership, 30/11/2026")
    assert (old_firm.league, old_firm.teams) == ("scotprem", ("CEL", "RAN"))
    # its other videos name clubs and scores too
    assert c("All ELEVEN goals from Atlético de Madrid vs Real Betis in under two mimutes 😱",
             "Highlights from Atlético de Madrid 6-5 Real Betis, LALIGA EA Sports, 06/12/2026") is None
    assert c("Raphinha makes it 4-1 | Barcelona v Real Madrid", "Watch LALIGA live on Premier Sports") is None
    # no line, no competition
    assert c("HIGHLIGHTS | Lyon 35-22 Toulouse | Hosts end Toulouse's winning streak", "Subscribe") is None


def test_second_versions_from_abroad_keep_their_summaries_only():
    """Fox Deportes, TNT Sports Argentina, FloRugby and SuperSport, on titles of scope's survey of 24 Dec 2026."""
    def c(key, title, dur=700):
        return classify(title, S[key], duration=dur)

    # Fox Deportes: the part with the score gives the sides, whatever the headline says
    g = c("foxdeportes", "CHIVAS 2(4)-(5)1 CRUZ AZUL (Global: 3-3) | ¡'La Máquina' es bicampeón! | HIGHLIGHTS | Liga MX")
    assert g.league == "ligamx" and len(g.teams) == 2
    assert c("foxdeportes", "RIVER PLATE 6-1 INDEPENDIENTE | El 'Millonario' jugará la gran final | HIGHLIGHTS | Liga Argentina").league == "lpf"
    assert c("foxdeportes", "Al-Ittihad 4-4 Al-Shabab | RESUMEN | Jornada 9 | Saudi Pro League").league == "saudi"
    # not ours: the super cups, the women's league, other countries, a league the user did not ask this channel for
    assert c("foxdeportes", "Al Ahly 1-3 Al-Nassr | RESUMEN | Final | Saudi Super Cup") is None
    assert c("foxdeportes", "CHIVAS 1-1 RAYADAS | Se dieron con todo en semifinal de Guadalajara | HIGHLIGHTS | Liga MX Femenil") is None
    assert c("foxdeportes", "MILLONARIOS 2-2 DEPORTIVO CALI | 'Millos' no logró clasificar a la final | HIGHLIGHTS | Liga Dimayor") is None
    assert c("foxdeportes", "Vancouver Whitecaps 1-0 New England Revolution | MLS CUP | Final 2026 | HIGHLIGHTS") is None
    assert c("foxdeportes", "GOL de Cristiano Ronaldo | Al Nassr 1-0 Al Qadsiah", dur=60) is None
    # TNT Sports Argentina: clubs as hashtags in one word, the league never named
    g = c("tntar", "CENTRAL BAJÓ A BOCA Y JUGARÁ LA FINAL DEL CLAUSURA | #Rosariocentral 2-0 #Boca | Resumen")
    assert g.league == "lpf" and set(g.teams) == {"ROS", "BOC"}
    assert set(c("tntar", "INDEPENDIENTE LE GANÓ A ARGENTINOS Y PASÓ A CUARTOS| #Argentinosjrs 1-2 #Independiente | Resumen").teams) == {"ARG", "IND"}
    assert c("tntar", "PALMEIRAS ES CAMPEÓN DE LA CONMEBOL LIBERTADORES 2026 | #Palmeiras 1-0 #Estudiantes(LP) | Resumen") is None
    # the Trofeo de Campeones is the Liga Profesional's own: kept with it (scope)
    assert c("tntar", "RIVER GOLEÓ A BELGRANO Y ES EL CAMPEÓN DEL TROFEO DE CAMPEONES | #River 4-0 #Belgrano | Resumen").league == "lpf"
    assert c("tntar", "EN VIVO: Leonardo Ponzio habla en conferencia de prensa tras River vs. Independiente") is None
    # FloRugby and SuperSport: the European cups' summaries
    assert c("florugby", "Exeter Chiefs vs Connacht Rugby Highlights | Round 2 Investec Champions Cup 2026-27", 315).league == "championscup"
    assert c("florugby", "Ulster Rugby vs. Aviron Bayonnais | Round 2 EPCR Challenge Cup Highlights (Dec. 12, 2026)", 315).league == "challengecup"
    assert c("supersport", "Bordeaux Begles v Stormers | Match Highlights | Champions Cup", 429).league == "championscup"
    assert c("supersport", "France v Springboks | Match Highlights | Nations Championship", 313) is None


def test_fox_deportes_shoot_out_written_inside_the_score():
    g = classify("Rosario Central  3-(2)-(2)2 Barracas Central | Cuartos de Final | Argentina 2026 | HIGHLIGHTS",
                 S["foxdeportes"], duration=1037)
    assert g and g.league == "lpf" and set(g.teams) == {"ROS", "BAR"}


def test_bein_mena_reads_arabic_names_from_the_table():
    """beIN SPORTS MENA (the user, 26 Dec 2026: « crée une table de correspondance des noms des clubs et competitions
    dans différentes langues et alphabets »): clubs and competitions are read in Arabic from names.json; only the
    summaries of our competitions come in."""
    b = S["beinmena"]
    c = classify("ملخص مباراة تشلسي وأستون فيلا | الدوري الإنجليزي الممتاز - الجولة 16", b)
    assert (c.league, c.teams, c.lang) == ("epl", ("CHE", "AVL"), "ar")
    c = classify("ملخص مباراة أتلتيك بيلباو وريال بيتيس | الدوري الإسباني - الجولة 17#الدوري_الإسباني", b)
    assert (c.league, c.teams) == ("laliga", ("ATH", "BET"))
    # the Champions League's whole name is no reject, the Asian and African ones stay out
    c = classify("ملخص مباراة شتوتغارت وليل | دوري أبطال أوروبا - الجولة السادسة", b)
    assert (c.league, c.teams) == ("ucl", ("bundesliga:VFB", "ligue1:LOSC"))
    c = classify("ملخص مباراة ألمانيا وهولندا | دوري الأمم الأوروبية - الجولة السادسة", b)
    assert (c.league, c.teams) == ("unl", ("nations:GER", "nations:NED"))
    assert classify("‫🎬 ملخص مباراة ليفربول وتشلسي | كأس الرابطة الإنجليزية - دور الـ16‬", b).league == "carabao"
    for other in ("ملخص مباراة الهلال والعين | دوري أبطال آسيا للنخبة - الجولة السادسة",
                  "ملخص مباراة الزمالك ويانغ أفريكانز | دوري أبطال أفريقيا - الجولة 3",
                  "ملخص مباراة مصر ومالاوي | تصفيات كأس أمم إفريقيا 2027 - الجولة الثالثة",
                  "ملخص مواجهة فرنسا وقطر - المباراة الأولى | كأس العالم للبادل قطر 2026",
                  "آرسنال ينجو من فخ اليونايتد وليفربول يحسم قمة الأنفيلد! | وقت إضافي",
                  "إيليا غرويف يسجل بالخطأ في مرمى فريقه ليدز يونايتد، مانحاً أستون فيلا هدفاً! ⚽️"):
        assert classify(other, b) is None, other
    # the Saudi league's channel still keeps the cups out
    assert classify("ملخص مباراة الهلال والنصر | دوري أبطال آسيا", S["thmanyah"]) is None


def test_indonesia_s_super_league_on_its_own_channel_and_its_broadcaster():
    own, tv = S["liga1match"], S["indosiar"]
    for title, teams in (
            ("Persijap Jepara vs  PSM Makassar  | Highlight | Pekan 17", ("JAP", "PSM")),
            ("PSS Sleman vs PERSIJAP Jepara | Higlight | Pekan 15", ("PSS", "JAP")),  # the channel's own typo
            ("Isenmulang Kalteng FC vs PERSIJA Jakarta | Higahlight | Week 13", ("KFC", "PSJ")),
            ("Bhayangkara Lampung FC vs Borneo FC Samarinda | Pekan 15", ("BFC", "BOR")),  # no word at all
            ("Borneo Samarinda vs  Persita Tangerang  | Match Highlight | BRI SUper League | Week 6", ("BOR", "PTR")),
            ("PSS Sleman vs  Arema FC | Mini Match | Pekan 10", ("PSS", "AFC"))):
        got = classify(title, own, duration=180)
        assert got and (got.league, got.teams) == ("idsl", teams), title
    for title in ("PERSITA vs Garudayaksa FC | Indonesia Womens League 2026/27 | Week 12",  # the women's league
                  "Persiba Bantul vs Persekabpas | Liga Nusantara 2026/27 | Week 9",  # the third division
                  "Match Highlight | Garudayaksa FC vs PSS Sleman  | Round 1 Gameweek 2",  # the cup
                  "PSIS Semarang vs Java United | I League Cup | Round 1 Matchweek 2",
                  "I.League Cup Quarter Finals Official Draw"):
        assert classify(title, own, duration=180) is None, title
    got = classify("PSS Sleman vs Persija - Highlights | BRI Super League 2026/27", tv, duration=165)
    assert got and (got.league, got.teams) == ("idsl", ("PSS", "PSJ"))
    for title in ("PSS Sleman vs Persija - Hasil Akhir | BRI Super League 2026/27",
                  "PSS Sleman vs Persija - Line Up & Kick Off | BRI Super League 2026/27",
                  "Kenzo Selamatkan Mutiara dari Pernikahan Paksa?! | Merangkai Kisah Indah - Episode 528"):
        assert classify(title, tv, duration=165) is None, title


def test_the_championship_is_read_on_the_efl_s_channel_after_the_cup():
    from dataclasses import replace
    efl = S["efl"]
    assert efl.also == ("championship",) and classify("Bolton Wanderers v Burnley Highlights", efl, duration=150).league == "carabao"
    league = replace(efl, leagues=efl.also)  # build._classified_videos' second reading, when no tie of the cup fits
    for title, teams in (("Bolton Wanderers v Burnley Highlights", ("BOL", "BUR")),
                         ("TOP SCORING TEAMS! | West Ham v Norwich City extended highlights", ("WHU", "NOR")),
                         ("Preston North End v QPR Highlights | Sky Bet Championship", ("PNE", "QPR"))):
        got = classify(title, league, duration=150)
        assert got and (got.league, got.teams) == ("championship", teams), title
    for title in ("Wycombe Wanderers v Reading Highlights",  # League One: none of the 24
                  "Luton Town v Stockport County Highlights | Sky Bet League One",
                  "Fleetwood Town v Everton Highlights"):
        assert classify(title, league, duration=150) is None, title
    # two Premier League clubs in the cup: never a Championship game (build keeps the leagues of « also » only)
    got = classify("Crystal Palace v Sunderland Highlights", league, duration=150)
    assert got is None or got.league != "championship"
    # « derby » alone names no club
    assert classify("HIGHLIGHTS: CÔNG AN HÀ NỘI - HÀ NỘI | DERBY THỦ ĐÔ", S["fptbongdaviet"], duration=400).league == "vleague"


def test_scotland_s_premiership_on_the_league_s_own_channel():
    spfl = S["spfl"]
    got = classify("Celtic 1-1 Motherwell | HIGHLIGHTS | William Hill Premiership", spfl, duration=345)
    assert (got.league, got.teams) == ("scotprem", ("CEL", "MOT"))
    got = classify("Dundee United 2-2 St. Johnstone | HIGHLIGHTS | William Hill Premiership", spfl, duration=345)
    assert got.teams == ("DDU", "STJ")  # « Dundee United » is not Dundee
    got = classify("Dundee 3-2 St. Mirren | HIGHLIGHTS | William Hill Premiership", spfl, duration=345)
    assert got.teams == ("DUN", "STM")
    for title in ("Partick Thistle 0-0 Livingston | HIGHLIGHTS | William Hill Championship",  # the second division
                  "Celtic 1-3 Rangers | EXTENDED HIGHLIGHTS | Premier Sports Cup",
                  "Scottish Football Round-Up | 21st Dec 2026 | William Hill SPFL",
                  "GOAL of the WEEK: Celtic v Rangers"):
        assert classify(title, spfl, duration=345) is None, title
    # the clubs once met in the European cups only keep their place there, under the league's name
    got = classify("Celtic v Bayern Munich | Highlights | UEFA Champions League", S["stansport"], duration=200)
    assert got.teams[0] == "scotprem:CEL"


def test_the_efl_s_descriptions_would_set_its_championship_games_aside(tmp_path):
    """forge, 27 Dec 2026: 359 of the EFL's 436 descriptions begin with this line, whose « more » sets a video aside:
    the build's second reading (Source.also) leaves the description out."""
    import inspect
    from dataclasses import replace
    from highlights import build
    league = replace(S["efl"], leagues=S["efl"].also)
    line = "Subscribe to the channel for more of the best Official EFL videos!"
    assert classify("Bolton Wanderers v Burnley Highlights", league, duration=150, description=line) is None
    assert classify("Bolton Wanderers v Burnley Highlights", league, duration=150, description="").league == "championship"
    assert 'description="")' in inspect.getsource(build._classified_videos)


def test_canal_plus_summary_without_the_word():
    """CANAL+ Sport titled its nine minutes of Aston Villa – Liverpool like a headline (30 Dec 2026): the shape and
    the length say it is the game's summary; a short clip or a round's goals in the same words is not."""
    src = S["canalsport"]
    title = "Le DERNIER match de l'année, un RENVERSANT Aston Villa / Liverpool - Premier League 2026-27 (J18)"
    found = classify(title, src, duration=563)
    assert found and found.league == "epl" and set(found.teams) == {"AVL", "LIV"} and found.lang == "fr"
    assert classify(title, src, duration=95) is None
    assert classify(title, src) is None
    assert classify("Tous les buts du Boxing Day et du weekend de Noël - Premier League 2026/27 (J17)",
                             src, duration=908) is None
    assert classify("CE QUE VOUS N'AVEZ PAS VU DE ASTON VILLA / LIVERPOOL - Premier League 2026-27 (J18)",
                             src, duration=600) is None
