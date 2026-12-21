"""MMA: Wikipedia's nights and cards, and the bout or the night a video shows."""
import sqlite3
from datetime import datetime, timezone

from highlights import build, mma
from highlights.catalog import SOURCES_BY_KEY as S
from highlights.classify import classify

LIST = """
==Scheduled events==
{| class="wikitable"
! Event !! Date !! Venue
|-
|UFC Fight Night
|{{dts|2027}}
|[[Almaty Arena]]
|-
|[[UFC 336|UFC 336: Van vs. Kape]]
|{{dts|2027|Jan|30}}
|[[Scotiabank Arena]]
|}
==Past events==
{| class="wikitable"
! # !! Event !! Date
|-
|801
|[[UFC 335|UFC 335: Oliveira vs. Lopes]]
|{{dts|2026|Dec|12}}
|[[T-Mobile Arena]]
|-
|800
|[[UFC Fight Night: Adesanya vs. Kopylov]]
|{{dts|2026|Dec|5}}
|[[anb Arena]]
|}
"""
UFC335 = """
{{Infobox MMA event
|name= UFC 335: Oliveira vs. Lopes
|date= {{start date|2026|12|12}}
|venue= [[T-Mobile Arena]]
|city= [[Paradise, Nevada]], United States
}}
==Results==
{{MMAevent}}
{{MMAevent card|Main card (Paramount+ / CBS)}}
{{MMAevent bout
|Lightweight
|[[Diego Lopes (fighter)|Diego Lopes]]
|def.
|[[Charles Oliveira]] (c)
|KO (punches)
|1
|0:58
|For the symbolic [[List of UFC champions#BMF Title|"BMF" title]].
}}
{{MMAevent bout
|Heavyweight
|[[Alex Pereira]]
|def.
|[[Sergei Pavlovich]]
|KO (punches)
|2
|3:10
|
}}
{{MMAevent card|Preliminary card (Paramount+)|header=no}}
{{MMAevent bout
|Women's Strawweight
|[[Zhang Weili]] (c)
|def.
|[[Tatiana Suarez]]
|Decision (unanimous) (50–45, 50–45, 49–46)
|5
|5:00
|For the [[UFC Women's Strawweight Championship]].
}}
{{MMAevent bout
|Catchweight (160 lb)
|Miguel Haro
|vs.
|Joshua Abraham
|Draw (majority)
|3
|5:00
|
}}
{{MMAevent end}}
"""
YEAR = """
==List of events==
{| class="wikitable"
|-
| align=center| 17
| [[#Cage Warriors 216|Cage Warriors 216]]
| {{dts|2026|Dec|5}}
| Newcastle
|-
| align=center| 18
| [[#Oktagon 96: Gogoladze vs. Klinkhammer|Oktagon 96: Gogoladze vs. Klinkhammer]]
| {{dts|2026|Oct|31}}
| Munich
|}
== Cage Warriors 216 ==
{{Infobox MMA event
|name= Cage Warriors 216
|date= December 5, 2026
|venue= Rainton Arena
|city= [[Newcastle]], England
}}
{{MMAevent}}
{{MMAevent card|Main card (UFC Fight Pass)}}
{{MMAevent bout
|Middleweight
|Justin Burlinson
|def.
|Farshad Nazarnia
|Submission (rear-naked choke)
|1
|2:01
|
}}
{{MMAevent end}}
== Oktagon 96: Gogoladze vs. Ayari ==
{{MMAevent}}
{{MMAevent bout
|Welterweight
|Amiran Gogoladze
|vs.
|Someone Ayari
|
|
|
|
}}
{{MMAevent end}}
"""
NOW = datetime(2026, 12, 19, 10, tzinfo=timezone.utc)
T = lambda d, h=0: int(datetime(2026, 12, d, h, tzinfo=timezone.utc).timestamp())  # noqa: E731


def test_nights_of_a_list():
    ns = mma.nights(LIST)
    assert [(n["name"], n["page"], f"{n['date']:%Y-%m-%d}") for n in ns] == [
        ("UFC 336: Van vs. Kape", "UFC 336", "2027-01-30"),  # the night without a day is left out
        ("UFC 335: Oliveira vs. Lopes", "UFC 335", "2026-12-12"),
        ("UFC Fight Night: Adesanya vs. Kopylov", "UFC Fight Night: Adesanya vs. Kopylov", "2026-12-05")]
    year = mma.nights(YEAR)
    assert [(n["name"], n["page"], n["anchor"]) for n in year][0] == ("Cage Warriors 216", None, "Cage Warriors 216")


def test_a_card():
    c = mma.card(UFC335)
    assert [(b["a"], b["b"], b["card"], b["order"]) for b in c] == [
        ("Diego Lopes", "Charles Oliveira", "main", 1), ("Alex Pereira", "Sergei Pavlovich", "main", 2),
        ("Zhang Weili", "Tatiana Suarez", "prelim", 3), ("Miguel Haro", "Joshua Abraham", "prelim", 4)]
    assert c[0]["weight"] == "LIGHTWEIGHT" and not c[0]["title"]  # the symbolic « BMF » title is no belt
    assert c[0]["result"] == {"won": 0, "how": "KO", "text": "KO (punches)", "round": 1, "time": "0:58"}
    assert c[2]["women"] and c[2]["title"] and c[2]["weight"] == "STRAWWEIGHT" and c[2]["result"]["how"] == "DEC_U"
    assert c[3]["weight"] == "CATCHWEIGHT" and c[3]["result"]["how"] == "DRAW" and c[3]["result"]["won"] is None


def test_names():
    assert mma.short("UFC 335: Oliveira vs. Lopes") == "UFC 335"
    assert mma.short("PFL Africa 4 (2026)") == "PFL Africa 4"
    assert mma.short("UFC Fight Night: Adesanya vs. Kopylov") == "UFC Fight Night: Adesanya vs. Kopylov"
    assert mma.surname("Charles Oliveira") == "Oliveira" and mma.surname("Costello van Steenis") == "van Steenis"
    assert mma.surname("Raul Rosas Jr.") == "Rosas"
    assert mma.norm("Jahn Błażejewski") == "jahn blazejewski"


def _db(league="ufc", pages=None):
    from highlights import schedules
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    pages = pages or {"List of UFC events": LIST, "UFC 335": UFC335}

    def fetch(title):
        if title not in pages:
            raise ValueError(title)
        return pages[title]
    from highlights.matches import ensure_schema
    ensure_schema(db)
    for gid, kickoff, _, _, home, away, status, _, _, d in mma.games(db, league, NOW, fetch):
        db.execute("INSERT INTO ext_matches (id, league, kickoff, home_key, away_key, updated, status, home_name, away_name, details) "
                   "VALUES (?,?,?,?,?,?,?,?,?,?)", (f"{league}:{gid}", league, kickoff, schedules._key(league, home),
                                                    schedules._key(league, away), 0, status, home[0], away[0],
                                                    __import__("json").dumps(d)))
    return db


def test_games_and_the_bout_of_a_video():
    db = _db()
    box = mma.index(db)["ufc"]
    assert len(box["nights"]) == 3 and len(box["bouts"]) == 4  # the night six weeks away is listed (the strip's « à venir »); one without its page has no bout
    got = mma.resolve(box, "ufc", "Diego Lopes vs Charles Oliveira 🚨 | UFC 335", T(13, 6), False)
    assert got[0] == "ufc:20261212-ufc-335-charles-oliveira-diego-lopes" and got[3] == ("Diego Lopes", "Charles Oliveira")
    assert got[2]["order"] == 1 and got[2]["night"]["name"] == "UFC 335"
    # the title's order, surnames alone, another script's accents
    assert mma.resolve(box, "ufc", "CRAZY KO 😤 | OLIVEIRA vs. LOPES | Mini Fight Highlights", T(13, 6), False)[3] == (
        "Charles Oliveira", "Diego Lopes")
    assert mma.resolve(box, "ufc", "Weili Zhang vs Tatiana Suárez | UFC 335", T(13, 6), False)[2]["title"]
    # one letter off, with the first name and the opponent: « Miguel Hero » is « Miguel Haro »
    assert mma.resolve(box, "ufc", "Josh Abraham vs. Miguel Hero | Fight Highlights", T(13, 6), False)
    assert mma.resolve(box, "ufc", "Josh Abraham vs. Miguel Santos | Fight Highlights", T(13, 6), False) is None
    # before the bouts (the morning's preview), three weeks later, or an old bout shown again
    assert mma.resolve(box, "ufc", "Diego Lopes vs Charles Oliveira | UFC 335", T(12, 17), False) is None
    assert mma.resolve(box, "ufc", "Diego Lopes vs Charles Oliveira | UFC 335", T(12) + 30 * 86400, False) is None
    assert mma.resolve(box, "ufc", "Anderson Silva vs Daniel Cormier | FULL FIGHT", T(17), False) is None
    # two bouts of the night in one title: no bout's video
    assert mma.resolve(box, "ufc", "UFC 335 : Lopes éteint Oliveira, Pereira fracasse Pavlovich", T(13, 8), False) is None


def test_the_night_of_a_video():
    box = mma.index(_db())["ufc"]
    got = mma.resolve(box, "ufc", "Every Knockout & Submission From UFC 335 | UFC Highlights", T(13, 6), True)
    assert got[0] == "ufc:20261212-ufc-335" and got[3] is None and got[2]["night"]["name"] == "UFC 335"
    assert mma.resolve(box, "ufc", "Every Knockout From UFC 33 | Highlights", T(13, 6), True) is None
    # a Fight Night is known by its bill; another year's night of the same name is not this one
    assert mma.resolve(box, "ufc", "Adesanya vs Kopylov: Every Finish | UFC Riyadh", T(6, 6), True)[0].endswith("adesanya-vs-kopylov")
    assert mma.resolve(box, "ufc", "UFC 335 2025: Full Event", T(13, 6), True) is None
    cw = mma.index(_db("cagewarriors", {"2026 in Cage Warriors": YEAR}))["cagewarriors"]
    assert mma.resolve(cw, "cagewarriors", "Every Finish | CW 216 Newcastle", T(6), True)[0] == "cagewarriors:20261205-cage-warriors-216"
    assert mma.resolve(cw, "cagewarriors", "Justin Burlinson vs. Farshad Nazarnia | CW 216 Newcastle Fight Highlights", T(6), False)


def test_a_section_whose_bill_changed():
    assert "Ayari" in mma.section(YEAR, "Oktagon 96: Gogoladze vs. Klinkhammer")
    assert mma.section(YEAR, "Oktagon 97: Someone vs. Other") is None


def test_classify():
    ufc, pfl, rmc, cw = S["ufc"], S["pfl"], S["rmccombat"], S["cagewarriors"]
    assert classify("Diego Lopes vs Charles Oliveira 🚨 | UFC 335", ufc, duration=240).fmt == "short"
    assert classify("Every Knockout & Submission From UFC 335 | UFC Highlights", ufc, duration=660).stage == "NIGHT"
    assert classify("UFC 335 Compilation: Best of Highlights from FULL CARD 🍿", S["ufcparamount"]).stage == "NIGHT"
    assert classify("RUTHLESS GROUND & POUND 👊 | Chris Morris vs. Morgann Gbolou | CW 216 Newcastle Full Fight", cw).fmt == "full"
    assert classify("TAHA vs. SALDANHA | FREE FIGHT | OKTAGON 99", S["oktagonde"]).fmt == "full"
    assert classify("ALEX PEREIRA 🆚 SERGEI PAVLOVICH | UFC 335 Full Fight Highlights", S["ufceurosport"], duration=200).fmt == "short"
    assert classify("58 SECONDS! | Dakota Ditcheva v Hassna Jaber | Full Fight + Weigh-Ins + Interview", pfl).fmt == "full"
    for talk in ("Diego Lopes Post-Fight Press Conference | UFC 335", "Alex Pereira Octagon Interview | UFC 335",
                 "IT'S BACK | Joshua Van and Manel Kape Face Off", "Joshua Van vs Manel Kape 🚨 | Full Fight Marathon",
                 "GREATEST KNOCKOUTS From 2026! 🧨"):
        assert classify(talk, ufc) is None, talk
    assert classify("TOP FINISHES! | Dakota Ditcheva & Lewis McGrillen | Full Fight Compilation", pfl) is None
    # RMC Sport: its summaries and its « best of », not its talk shows
    assert classify("UFC 335 : Alex Pereira a-t-il réalisé l'EXPLOIT face à Sergei Pavlovich ? (Résumé)", rmc)
    assert classify("BEST OF : L'UFC 335 a livré un SPECTACLE de FOLIE à Las Vegas !", rmc).stage == "NIGHT"
    assert classify("PFL Lyon : Battle promet l'enfer à Atangana, McKee prévient Lapilus | RMC FIGHTER CLUB", rmc) is None


def _row(vid, src, title, published):
    return {"id": vid, "source": src, "title": title, "published": published, "enriched": 0, "duration": None,
            "views": None, "region": None, "embeddable": None}


def test_feed_entries():
    db = _db()
    box = mma.index(db)
    items = []
    for vid, src, title in (("a", "ufc", "Diego Lopes vs Charles Oliveira 🚨 | UFC 335"),
                            ("b", "ufcparamount", "CRAZY KO 😤 | Charles Oliveira vs. Diego Lopes | UFC 335 Mini Fight Highlights"),
                            ("c", "rmccombat", "UFC 335 : Oliveira parviendra-t-il à conserver sa ceinture face à Lopes ? (Résumé)"),
                            ("d", "ufc", "Every Knockout & Submission From UFC 335 | UFC Highlights")):
        c = classify(title, S[src])
        found = mma.resolve(box["ufc"], "ufc", title, T(13, 6), c.stage == "NIGHT")
        items.append((_row(vid, src, title, T(13, 6)), build.dataclasses.replace(c, teams=found[3] or (), stage=None, fixture=found[:3])))
    bout, night = build.group_matches(items)
    assert bout["id"] == "ufc-20261212-ufc-335-charles-oliveira-diego-lopes" and len(bout["videos"]) == 3
    # the league's own title gives the order, not most titles (and never the page's, the winner first)
    assert (bout["home"], bout["away"], bout["short"]) == ("Diego Lopes", "Charles Oliveira", ["Lopes", "Oliveira"])
    assert bout["teams"] == ["mma:diego-lopes", "mma:charles-oliveira"] and bout["kickoff"] == T(12, 12)
    # without the league's title: the night's name for its main event (« Oliveira vs. Lopes »)
    assert build.group_matches(items[1:3])[0]["home"] == "Charles Oliveira"
    assert bout["event"] == {"name": "UFC 335", "order": 1, "card": "main", "weight": "LIGHTWEIGHT"}
    assert bout["videos"][2]["embed"] is False  # RMC Sport refuses the embedded player: YouTube opens
    assert night["event"] == {"name": "UFC 335", "night": True} and (night["home"], night["away"], night["teams"]) == ("UFC 335", "", [])
    feed = {"matches": [bout, night]}
    build.trim(feed, T(19))
    assert len(feed["matches"]) == 2
    build.trim(feed, T(12) + 50 * 86400)  # a night leaves whole
    assert feed["matches"] == []


def test_previews_and_interviews_are_not_highlights():
    from highlights import catalog, classify
    by = {s.key: s for s in catalog.SOURCES}
    assert classify.mma("UFC 335: Oliveira vs Lopes | Cold Open", by["ufc"], 200) is None
    assert classify.mma("Damian Pinas has high hopes for his future after knocking out Chris Ewert in the first round", by["ufcparamount"], 150) is None
    assert classify.mma("ROUND 1 KO | Damian Pinas vs. Christopher Ewert | UFC 335 Mini Fight Highlights", by["ufcparamount"], 90) is not None


def test_the_nights_for_the_pages(monkeypatch):
    from highlights import matches
    db = _db()
    box = mma.index(db)
    items = []
    for vid, src, title in (("a", "ufc", "Diego Lopes vs Charles Oliveira 🚨 | UFC 335"),
                            ("b", "ufcparamount", "CRAZY KO 😤 | Charles Oliveira vs. Diego Lopes | UFC 335 Mini Fight Highlights"),
                            ("d", "ufc", "Every Knockout & Submission From UFC 335 | UFC Highlights")):
        c = classify(title, S[src])
        found = mma.resolve(box["ufc"], "ufc", title, T(13, 6), c.stage == "NIGHT")
        items.append(({**_row(vid, src, title, T(13, 6)), "duration": 240, "region_checked": None},
                      build.dataclasses.replace(c, teams=found[3] or (), stage=None, fixture=found[:3])))
    monkeypatch.setattr(matches, "_classified_videos", lambda db, since: items)
    nights = matches.mma_nights(db, T(19))["ufc"]
    night = next(n for n in nights if n["name"] == "UFC 335")
    assert night["slug"] == "2026-12-12-ufc-335" and [v["id"] for v in night["videos"]] == ["d"]
    main = night["bouts"][0]
    # the bill's order (the league's own title), the winner told by its side, every bout of the card listed
    assert (main["a"], main["b"], main["slug"], main["order"]) == ("Diego Lopes", "Charles Oliveira", "lopes-oliveira", 1)
    assert [v["id"] for v in main["videos"]] == ["a", "b"]
    assert main["result"]["won"] in ("a", "b") and main["result"]["how"]
    assert len(night["bouts"]) == len([b for b in box["ufc"]["bouts"] if b[4]["night"]["name"] == "UFC 335"])
    assert any(not b["videos"] for b in night["bouts"])


def test_closed_until_its_publication(monkeypatch):
    """catalog.MMA_OPEN: the crawler reads no MMA channel and fetches no night while it is False."""
    from highlights import catalog, crawl, schedules
    assert catalog.MMA_OPEN or not any(s.mma for s in catalog.LIVE_SOURCES)
    assert crawl.crawl.__defaults__[1] is catalog.LIVE_SOURCES
    asked = []
    monkeypatch.setattr(mma, "games", lambda db, lg, now: asked.append(lg) or [])
    monkeypatch.setattr(catalog, "MMA_OPEN", False)
    for name in ("mls", "saudi", "j1", "superlig", "uefa", "ao", "nba"):  # no network in a test: the other jobs answer nothing
        if hasattr(schedules, name):
            monkeypatch.setattr(schedules, name, lambda *a, **k: [])
    monkeypatch.setattr(schedules.cups, "games", lambda *a, **k: [])
    monkeypatch.delenv("BALLDONTLIE_KEY", raising=False)
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    try:
        schedules.fetch(db, NOW.timestamp() if hasattr(NOW, "timestamp") else NOW)
    except NameError:
        raise
    except Exception:
        pass  # a job without network may fail; a missing name must not
    assert asked == []


def test_a_schedule_that_breaks_does_not_stop_the_run(monkeypatch):
    """One source's page changed its shape (a cup's Wikipedia page, 20 Dec 2026: TypeError in cups.parse) and the
    whole feed run stopped: any error in a schedule's job is logged and the others go on."""
    from highlights import schedules
    def boom(*a, **k):
        raise TypeError("normalize() argument 2 must be str, not None")
    monkeypatch.setattr(schedules.cups, "games", boom)
    for name in ("mls", "saudi", "j1", "superlig", "euroleague", "ao", "nba"):
        if hasattr(schedules, name):
            monkeypatch.setattr(schedules, name, boom)
    monkeypatch.setattr(mma, "games", boom)
    monkeypatch.setattr(schedules, "_get", boom)  # no network in a test
    monkeypatch.delenv("BALLDONTLIE_KEY", raising=False)
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    from highlights.matches import ensure_schema
    ensure_schema(db)
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    schedules.fetch(db, 1797700000)
