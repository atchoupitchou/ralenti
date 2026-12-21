"""The national cups: Wikipedia's ties, the clubs' keys, and the tie a video shows."""
from datetime import datetime, timezone

from highlights import cups
from highlights.catalog import SOURCES_BY_KEY as S
from highlights.classify import classify, team_name

EN = """
==Third round==
The draw was made on 7 December 2026.
{{Football box collapsible
|date=9 January 2027
|time=12:30 [[Greenwich Mean Time|GMT]]
|team1=[[Blackburn Rovers F.C.|Blackburn Rovers]] (2)
|score=
|team2=[[Newcastle United F.C.|Newcastle United]] (1)
|stadium=[[Ewood Park]]
}}
==Second round==
{{Football box collapsible
|date=5 December 2026
|time=15:00 [[Greenwich Mean Time|GMT]]
|team1=[[Guiseley A.F.C.|Guiseley]] (7)
|score=2–4
|aet=yes
|team2='''[[Notts County F.C.|Notts County]] (4)'''
|goals1=[[Someone]] {{goal|12}}
}}
{{Football box collapsible
|date=5 December 2026
|team1='''[[Crewe Alexandra F.C.|Crewe Alexandra]] (4)'''
|score=1–1
|penaltyscore=4–3
|team2=[[Plymouth Argyle F.C.|Plymouth Argyle]] (3)
}}
==Fourth round==
{{Football box collapsible
|date=13–15 February 2027
|team1=[[Chelsea F.C.|Chelsea]] (1) or [[Manchester United F.C.|Manchester United]] (1)
|score=
|team2=[[Guiseley A.F.C.|Guiseley]] (7)
}}
"""

FR = """
=== Trente-deuxièmes de finale ===
==== Rencontres ====
{{Feuille de match|enroulée = oui
|date = {{Date|18|12|2026}} | heure = 18h00
|équipe 1 = [[Club athlétique de Pontarlier|CA Pontarlier]] <small>([[National 1|N1]])</small>
|équipe 2 = '''[[Association sportive de Saint-Étienne|AS Saint-Étienne]] <small>([[Ligue 2|L2]])</small>'''
|score = 1 - 1
|score tab = 3 - 4
|rapport = [https://epreuves.fff.fr/competition/match/82021226-x Rapport]
}}
=== Finale ===
{{Feuille de match
| titre = Finale
| date = samedi 15 mai 2027
| équipe 1 =
| équipe 2 =
| score =
}}
"""


def test_english_page():
    ties = {t["id"]: t for t in cups.parse(EN, "facup", 2026)}
    assert set(ties) == {"2026-LAST_64-blackburn-rovers-newcastle-united", "2026-ROUND_2-guiseley-notts-county",
                         "2026-ROUND_2-crewe-alexandra-plymouth-argyle",
                         "2026-LAST_32-chelsea-or-manchester-united-guiseley"}
    t = ties["2026-ROUND_2-guiseley-notts-county"]
    assert t["score"] == (2, 4) and t["aet"] and t["away"]["won"] and not t["home"]["won"]
    assert t["home"] == {"name": "Guiseley", "tier": None, "level": 7, "won": False} and t["away"]["tier"] == "L2"
    assert t["kickoff"] == int(datetime(2026, 12, 5, 15, 0, tzinfo=timezone.utc).timestamp()) and t["timed"]
    pens = ties["2026-ROUND_2-crewe-alexandra-plymouth-argyle"]
    assert pens["pens"] == (4, 3) and pens["aet"] and not pens["timed"]
    undecided = ties["2026-LAST_32-chelsea-or-manchester-united-guiseley"]
    assert undecided["home"] == {"open": "Chelsea or Manchester United"} and not undecided["timed"]


def test_french_page():
    ties = cups.parse(FR, "cdf", 2026)
    assert len(ties) == 1  # the final's empty box waits
    t = ties[0]
    assert t["stage"] == "LAST_64" and t["score"] == (1, 1) and t["pens"] == (3, 4) and t["away"]["won"]
    assert t["home"] == {"name": "CA Pontarlier", "tier": "N1", "level": 4, "won": False}
    assert t["kickoff"] == int(datetime(2026, 12, 18, 17, 0, tzinfo=timezone.utc).timestamp())  # 18:00 in Paris


def test_club_keys():
    assert cups.key("facup", "Wolverhampton Wanderers") == "epl:WOL"
    assert cups.key("cdf", "Stade brestois 29") == "ligue1:SB29"
    assert cups.key("cdf", "Stade rennais FC") == "ligue1:SRFC"
    assert cups.key("copadelrey", "Atlético Madrileño") == "club:Atlético Madrileño"  # not Atlético
    assert cups.key("copadelrey", "Rayo Majadahonda") == "club:Rayo Majadahonda"      # not Rayo Vallecano
    assert team_name("facup", "club:Notts County") == "Notts County" and team_name("facup", "epl:LIV") == "Liverpool"


def _ties(cup, pairs, kickoff):
    return [(kickoff, hk, ak, cups.spellings(hk, hn), cups.spellings(ak, an))
            for hk, ak, hn, an in ((cups.key(cup, h), cups.key(cup, a), h, a) for h, a in pairs)]


def test_the_tie_of_a_video():
    k = 1_797_600_000
    cdf = _ties("cdf", [("CA Pontarlier", "AS Saint-Étienne"), ("Clermont Foot 63", "Red Star FC"),
                        ("Stade de Reims", "FC Rouen 1899"), ("Paris FC", "FC Sochaux-Montbéliard")], k)

    def cdf_tie(title, **kw):
        return cups.resolve(cdf, title, k + 7200, cup="cdf", **kw)

    assert cdf_tie("Résumé : Saint-Étienne TREMBLE mais se QUALIFIE contre Pontarlier (N1)") == ("club:CA Pontarlier", "ligue1:ASSE")
    assert cdf_tie("Résumé : 6-1, Clermont ÉCRASE le Red Star !") == ("club:Clermont Foot", "club:Red Star FC")
    assert cdf_tie("Résumé : Reims ÉLIMINE AUX TIRS AU BUT Rouen !") == ("ligue1:SDR", "club:FC Rouen")
    assert cdf_tie("Résumé : EXPLOIT de SOCHAUX qui élimine une LIGUE 1 !") is None  # « sochaux » alone is half a name
    assert cdf_tie("Résumé : Sochaux RENVERSE et ÉLIMINE Paris dans un match DINGUE !") == ("ligue1:PFC", "club:FC Sochaux-Montbéliard")
    both_paris = cdf + _ties("cdf", [("Saint-Pierre de Milizac", "Paris Saint-Germain")], k - 86400)
    for title, tie in (("Résumé : Sochaux RENVERSE et ÉLIMINE Paris dans un match DINGUE !", ("ligue1:PFC", "club:FC Sochaux-Montbéliard")),
                       ("Coupe de France : le résumé de Paris FC vs FC Sochaux-Montbéliard (32e de finale)", ("ligue1:PFC", "club:FC Sochaux-Montbéliard")),
                       ("Résumé : Le PSG SE RÉGALE face à la Saint-Pierre de Milizac", ("club:Saint-Pierre de Milizac", "ligue1:PSG")),
                       ("Saint-Pierre Milizac - Paris Saint-Germain | MAÇ ÖZETİ", ("club:Saint-Pierre de Milizac", "ligue1:PSG"))):
        assert cups.resolve(both_paris, title, k + 7200, cup="cdf") == tie, title
    assert cdf_tie("Résumé : le RED STAR s'incline lourdement") == ("club:Clermont Foot", "club:Red Star FC")
    assert cdf_tie("Résumé : le RED STAR s'incline lourdement", both=True) is None
    assert cdf_tie("Résumé : Saint-Étienne - Marseille") is None  # another club of the country: not this tie
    assert cups.resolve(cdf, "Résumé : Reims - Rouen", k - 86400, cup="cdf") is None  # before the game
    assert cups.resolve(cdf, "Résumé : Reims - Rouen", k + 9 * 86400, cup="cdf") is None  # more than a week after


def test_classifier():
    when = datetime(2026, 12, 18, tzinfo=timezone.utc)

    def cup(title, src, desc="", dur=300):
        c = classify(title, S[src], duration=dur, published=when, description=desc)
        return (c.league, c.stage) if c else None

    assert cup("Guiseley v Notts County | Key Moments | Emirates FA Cup 2026-27", "facup") == ("facup", None)
    assert cup("Smyth Double Sends Notts Through! 👏 | Guiseley 2-4 Notts County | Emirates FA Cup 2026-27", "facup") == ("facup", None)
    assert cup("LIVE DRAW | Third Round | Emirates FA Cup 2026-27", "facup") is None
    assert cup("The half volley 😱", "facup") is None
    assert cup("Fleetwood Town v Everton Highlights", "efl") == ("carabao", "BOTH")  # the cup is not named
    assert cup("Resumen #CopaDelReyMAPFRE | Real Ávila CF 1-3 Real Madrid CF | Dieciseisavos de final | T. 2026/27", "rfef") == ("copadelrey", None)
    assert cup("RESUMEN | #CopaDeLaReina | FC Levante LP Badalona 1 (2)-(3) 1 Sevilla FC | Octavos", "rfef") is None
    assert cup("Resumen #PrimeraFederación | UD Logroñés 3-0 Real Unión Club | Jornada 17", "rfef") is None
    assert cup("Résumé : Reims ÉLIMINE AUX TIRS AU BUT Rouen !", "beinfr", "[📺 RÉSUMÉ VIDÉO] 🇫🇷 #CoupedeFrance") == ("cdf", None)
    assert cup("Résumé Naples - Fiorentina | Coppa Italia 26-27 | DAZN", "daznfr") == ("coppaitalia", None)
    assert cup("Copa del Rey + Carabao Cup Reaction 🚨 Barca & City both win | ESPN FC", "espnfc") is None
    assert cup("[ไฮไลต์] จันทบุรี เอฟซี พบ พิจิตร ยูไนเต็ด 2025 | CHANG FA CUP รอบ 32 ทีมสุดท้าย", "aisplay") is None
    assert cup("Nottingham Forest Women 3-2 Sunderland Women | FA Cup Highlights 📺", "espnfc") is None
    assert cup("Barcelona Can’t Stop SCORING! 91 Goals in 24 Games | Copa del Rey", "golazo") == ("copadelrey", "BOTH")
    # a league game stays a league game
    c = classify("Highlights | Liverpool 2-0 Everton | Premier League", S["skyfootball"], duration=300, published=when)
    assert c and c.league == "epl"


def test_early_rounds_and_names():
    assert cups.key("cdf", "FC Versailles 78") == "club:FC Versailles"
    assert cups.early("ROUND_2") and cups.early("PRELIMINARY") and not cups.early("LAST_64") and not cups.early(None)


POKAL = """== 1. Hauptrunde ==
{{OneLegStart|Datum=1|2=|8=Austragungsort}}
{{OneLegResult|6=Fr., 21.08.2026, 18:00 Uhr|[[SC St. Tönis 11/20]] (V)|4='''[[Eintracht Frankfurt]]''' (I)|3=0:11 (0:10)|9=[[Grotenburg-Stadion]], [[Krefeld]]{{FN|(1)|gruppe=h1}}}}
{{OneLegResult|6=Sa., 22.08.2026, 15:30 Uhr|[[Viktoria Köln]] (III)|4='''[[1. FC Nürnberg]]''' (II)|3=1:1 n.&nbsp;V. (1:1, 0:0)<br /><small>(4:5 i.&nbsp;E.)</small>|9=[[Sportpark Höhenberg]], [[Köln]]}}
== Viertelfinale ==
{{OneLegResult|6=Mi., 03.02.2027, 20:45 Uhr|[[FC Augsburg]] (I)|4=[[FC Bayern München]] (I)|3=|9=[[WWK-Arena]], [[Augsburg]]}}
"""


def test_pokal_german_page():
    g = cups.parse(POKAL, "pokal", 2026)
    assert [x["stage"] for x in g] == ["LAST_64", "LAST_64", "QUARTER_FINALS"]
    assert g[0]["score"] == (0, 11) and g[0]["away"]["won"] and g[0]["home"]["tier"] == "OL" and g[0]["home"]["level"] == 5
    assert g[1]["score"] == (1, 1) and g[1]["pens"] == (4, 5) and g[1]["aet"]
    assert g[2]["score"] is None and g[2]["timed"]
    assert cups.key("pokal", "FC Bayern München") == "bundesliga:FCB"
    assert cups.key("pokal", "TSV 1860 München") == "club:TSV 1860 München"
    assert cups.key("cdf", "Clermont Foot 63") == "club:Clermont Foot"


def test_pokal_titles():
    from highlights.classify import classify
    from highlights.catalog import SOURCES_BY_KEY as S
    c = classify("Résumé : TRIPLÉ D'EBNOUTALIB, Francfort COLLE CINQ BUTS à Dortmund !", S["beinfr"],
                 description="[📺 RÉSUMÉ VIDÉO] 🇩🇪 #DFBPokal")
    assert c and c.league == "pokal"
    assert classify("DFB-Pokal Frauen: Bayern - Wolfsburg | Highlights", S["skyde"]) is None
    c = classify("كأس ألمانيا | ملخص مباراة بايرن ميونخ وهيرتا برلين", S["adsports"])
    assert c and c.league == "pokal"


def test_short_names():
    for full, short in (("FC Versailles", "Versailles"), ("CA Pontarlier", "Pontarlier"), ("1. FC Magdeburg", "Magdeburg"),
                        ("TSV 1860 München", "1860 München"), ("Clermont Foot", "Clermont"), ("Red Star FC", "Red Star"),
                        ("Stade bordelais", "Stade bordelais"), ("Paris FC", "Paris FC"), ("Racing CF", "Racing CF"),
                        ("Rot-Weiss Essen", "Rot-Weiss Essen"), ("Dynamo Dresden", "Dynamo Dresden")):
        assert cups.short_name(full) == short, full


def test_two_legs_without_headings():
    page = """==Semi-finals==
{{Football box collapsible|date=11 January 2027|time=20:00 GMT|score=1–0|team1=[[Everton F.C.|Everton]] (1)|team2=[[Manchester City F.C.|Manchester City]] (1)}}
{{Football box collapsible|date=1 February 2027|time=20:00 GMT|score=2–2|team1=[[Manchester City F.C.|Manchester City]] (1)|team2=[[Everton F.C.|Everton]] (1)}}
"""
    a, b = cups.parse(page, "carabao", 2026)
    assert (a["leg"], b["leg"]) == (1, 2) and b["first"] == (0, 1)


def test_a_whole_name_wins_over_a_shortened_one():
    """« Paris FC » without its « FC » is « Paris », PSG's alias: the 32e de finale Paris FC – Sochaux went to PSG."""
    from highlights import cups
    from highlights.teams import TEAMS
    assert cups.key("cdf", "Paris FC") == "ligue1:PFC" and cups.key("cdf", "Paris Saint-Germain") == "ligue1:PSG"
    for cup, c in cups.CUPS.items():  # no club of our leagues is filed under another by any of its names
        for k, (name, aliases) in TEAMS[c[2]].items():
            for n in (name, *aliases):
                assert cups.key(cup, n) == f"{c[2]}:{k}", (cup, n)


def test_a_club_in_two_ties_of_one_round_is_reported():
    import sqlite3
    db = sqlite3.connect(":memory:")
    assert cups.doubles(db) == []
    db.execute("CREATE TABLE ext_matches (league, stage, home_key, away_key, home_name, away_name)")
    db.executemany("INSERT INTO ext_matches VALUES (?,?,?,?,?,?)", [
        ("cdf", "LAST_64", "ligue1:PSG", "club:FC Sochaux-Montbéliard", "Paris FC", "FC Sochaux-Montbéliard"),
        ("cdf", "LAST_64", "club:Saint-Pierre de Milizac", "ligue1:PSG", "Saint-Pierre de Milizac", "Paris Saint-Germain"),
        ("cdf", "LAST_32", "club:US Concarneau", "ligue1:PSG", "US Concarneau", "Paris Saint-Germain"),
        ("coppa", "SEMI_FINALS", "seriea:INT", "seriea:MIL", "Inter", "Milan"),  # two legs: the same two clubs
        ("coppa", "SEMI_FINALS", "seriea:MIL", "seriea:INT", "Milan", "Inter")])
    assert cups.doubles(db) == [{"cup": "cdf", "round": "LAST_64", "club": "ligue1:PSG", "written": ["Paris FC", "Paris Saint-Germain"]}]


def test_a_division_mark_before_the_club():
    """« (3) AS Cannes », the right-hand side of a French tie: the mark is the division, not the club's name."""
    assert cups._club("(3) AS Cannes", "cdf")["name"] == "AS Cannes" and cups._club("(3) AS Cannes", "cdf")["level"] == 3
    assert cups._club("'''(N2) US Créteil'''", "cdf") == {"name": "US Créteil", "tier": "N2", "level": cups.FR_LEVELS["N2"], "won": True}
    assert cups._club("Nîmes Olympique (N1)", "cdf")["name"] == "Nîmes Olympique"
    assert cups._club("Lens (1) ou Nice (1)", "cdf") == {"open": "Lens ou Nice"}
