"""A league page's title and description name its last round played (docs/site/title_texts.py, matches.py).

The user, 20 Dec 2026 (« ok pour le 1. »): /th/match/epl/ ranks 6 to 8 on « ไฮไลท์พรีเมียร์ลีก » and gets 2 clicks for
170 impressions under a title that says neither « latest » nor « free ». UX, the same day: one form everywhere —
« free » never in a title and first in every description, the round in full words, « · Ralenti » the first to go."""
import re
import sys
from pathlib import Path

import pytest

SITE = Path(__file__).resolve().parents[2] / "docs" / "site"
sys.path.insert(0, str(SITE))
import matches as site  # noqa: E402  docs/site/matches.py (not highlights.matches)
import title_texts as TITLE  # noqa: E402
sys.path.remove(str(SITE))

FREE = re.compile("gratuit|free|gratis|grátis|kostenlos|ücretsiz|無料|免費|ฟรี|miễn phí|δωρεάν|مجانا", re.I)


@pytest.fixture(autouse=True)
def back_to_french():
    yield
    site.set_lang("fr")


def game(md=17, date="2026-12-20T19:45:00Z", videos=1, score=(5, 6), **round_):
    return {"slug": f"{date[:10]}-a-b-{md}", "date": date, "status": "FINISHED", "league": "epl",
            "round": {"md": md, **round_} if md else round_, "home": {"key": "A", "name": "A", "slug": "a"},
            "away": {"key": "B", "name": "B", "slug": "b"}, "score": {"home": score[0], "away": score[1]},
            "videos": [{"id": "x", "dur": 300}] * videos}


def meta(league: str, g: dict | None = None) -> tuple[str, str]:
    """A league's title and description after the game g (matchday 17 on 20 December, 5-6), with its own sentence."""
    lname, the = site.league_names(league)
    g = g or game()
    return site.latest_meta(lname, the, site.round_names(g, site.when(g["date"])), "plain · Ralenti", site.league_desc(league))


def event(league: str, name: str, date="2026-12-12T20:00:00Z") -> tuple[str, str]:
    lname, the = site.league_names(league)
    return site.event_meta(lname, the, site.mma_short(name).strip("⁨⁩"),
                           site.mma_label(league, name).strip("⁨⁩"), site.when(date), "plain · Ralenti",
                           site.league_desc(league))


def test_every_language_has_the_words():
    assert set(TITLE.TEXTS) - site.HELD == set(site.LANGS) - site.HELD  # a held language may be written before its pages are online
    for lang, t in TITLE.TEXTS.items():
        assert {"head", "event", "free", "lead", "night"} <= set(t), lang
        assert "{round}" in t["lead"] and "{span}" in t["night"] and FREE.search(t["free"]), lang
        for key in ("head", "event"):
            assert any(k in t[key] for k in ("{the}", "{name}", "{of}")), lang


def test_the_title_reads_as_asked():
    site.set_lang("th")
    assert meta("epl")[0] == "ไฮไลท์พรีเมียร์ลีก ล่าสุด · นัดที่ 17 (20 ธ.ค.) · Ralenti"
    assert meta("epl")[1].startswith("ดูฟรี ล่าสุด: นัดที่ 17 (20 ธ.ค.) ไฮไลท์ทุกนัดของพรีเมียร์ลีก")
    site.set_lang("en")
    assert meta("epl") == ("Latest Premier League highlights · Matchday 17 (20 Dec) · Ralenti",
                           "Free. Latest: Matchday 17 (20 Dec). The highlights of every Premier League game, matchday "
                           "by matchday, with all their versions and where each one plays.")
    site.set_lang("ja")
    assert meta("epl")[0] == "プレミアリーグ 最新ハイライト · 第17節（12/20） · Ralenti"
    assert meta("epl")[1].startswith("無料。最新：第17節（12/20）。プレミアリーグの")
    site.set_lang("fr")
    assert meta("ligue1")[0] == "Derniers résumés de la Ligue 1 · J17 (20 déc.) · Ralenti"
    assert meta("brasileirao")[0] == "Derniers résumés du Brasileirão · J17 (20 déc.) · Ralenti"
    assert meta("ligue1")[1] == ("Gratuit. Dernier en date : J17 (20 déc.). Les résumés de chaque match de la Ligue 1, "
                                 "avec toutes leurs versions et celles qui passent en France.")


def test_a_league_with_no_round_played_keeps_its_plain_title():
    for lang in site.LANGS:
        site.set_lang(lang)
        assert site.last_round([game(videos=0)], [game(md=18, videos=0)]) is None
        title, desc = site.latest_meta("X", "X", [], "plain · Ralenti", "The plain one.")
        assert title == "plain · Ralenti"
        assert desc.endswith("The plain one.") and FREE.search(desc[:-14]), (lang, desc)  # free all the same


def test_the_last_round_is_the_last_one_with_a_video():
    site.set_lang("en")
    played = [game(17, "2026-12-20T19:45:00Z"), game(17, "2026-12-19T14:00:00Z"), game(16, "2026-12-13T14:00:00Z")]
    to_come = [game(18, "2026-12-27T14:00:00Z", videos=0)]
    g, d = site.last_round(played + to_come)
    assert (g["round"]["md"], d.day) == (17, 20)
    # A game of matchday 12 put off to 22 Dec, one of matchday 19 brought forward to 23 Dec: neither is the last round.
    rest12 = [game(12, f"2026-11-0{k}T14:00:00Z", videos=0) for k in (7, 7, 8, 8)]
    rest19 = [dict(game(19, f"2027-01-0{k}T14:00:00Z", videos=0), status="TIMED") for k in (9, 9, 9, 9)]
    g, d = site.last_round(played + [game(12, "2026-12-22T19:00:00Z"), game(19, "2026-12-23T19:00:00Z")], rest12 + rest19)
    assert (g["round"]["md"], d.day) == (17, 20)


def test_a_round_closed_without_a_page_is_the_last_round():
    """The Championship after its matchday 25: no game with a page since matchday 22, and a title that said « J22 »
    above a closed matchday 25. A round still being played, or to come, changes nothing."""
    site.set_lang("fr")
    played = [game(22, "2026-12-19T15:00:00Z")]
    closed = [game(25, "2027-01-01T15:00:00Z", videos=0), game(25, "2027-01-01T12:30:00Z", videos=0)]
    to_come = [dict(game(26, "2027-01-04T20:00:00Z", videos=0), status="TIMED")]
    g, d = site.last_round(played, closed + to_come)
    assert (g["round"]["md"], d.day) == (25, 1)
    half = [closed[0], dict(closed[1], status="IN_PLAY")]
    assert site.last_round(played, half + to_come)[0]["round"]["md"] == 22
    assert site.last_round([], closed) is None  # a league without a video keeps its plain title


GAMES = (game(38, "2026-09-28T19:00:00Z"), game(6, "2026-12-10T19:00:00Z", stage="LEAGUE_STAGE"),
         game(None, "2027-02-17T19:00:00Z", stage="QUARTER_FINALS"), game(None, "2026-12-19T03:00:00Z", night=79))


def test_one_form_in_every_title():
    """The longest names of each language (« Ligue des champions », « Şampiyonlar Ligi », « كأس الاتحاد الإنجليزي »…),
    a two-digit matchday, the longest month: the league, then the round and its date, then « Ralenti » if it fits."""
    for lang in site.LANGS:
        site.set_lang(lang)
        sep = TITLE.TEXTS[lang].get("sep", " · ")
        for league in site.LEAGUES:
            lname, the = site.league_names(league)
            for g in GAMES:
                title, _ = meta(league, g)
                names = site.round_names(g, site.when(g["date"]))
                head = site.title_head(lname, the)
                assert TITLE.width(title) <= TITLE.TITLE_MAX, (lang, title)
                assert title.startswith(head + sep), (lang, title)  # the league's name, and a round, always
                assert not FREE.search(title[len(head):]), (lang, title)  # « free » is the description's
                body = title.removesuffix(sep + "Ralenti")
                k = [sep.join([head, n]) for n in names].index(body)  # one of the round's names, whole
                # What went, went in order: « · Ralenti » before the round's full name, its full name before its date
                if body == title:
                    assert TITLE.width(title + sep + "Ralenti") > TITLE.TITLE_MAX, (lang, title)
                assert all(TITLE.width(sep.join([head, n])) > TITLE.TITLE_MAX for n in names[:k]), (lang, title)


def test_ralenti_goes_first_then_the_round_shortens_and_the_date_goes_last():
    head = "Latest UEFA Europa Conference League highlights"  # 47
    rounds = ["Matchday 6 (10 Dec)", "MD6 (10 Dec)", "Matchday 6", "MD6", "10 Dec"]
    assert TITLE.title("en", "Latest Serie A highlights", rounds) == "Latest Serie A highlights · Matchday 6 (10 Dec) · Ralenti"
    assert TITLE.title("en", head, rounds, 72) == head + " · Matchday 6 (10 Dec)"
    assert TITLE.title("en", head, rounds, 65) == head + " · MD6 (10 Dec)"
    assert TITLE.title("en", head, rounds, 61) == head + " · Matchday 6"
    assert TITLE.title("en", head, rounds, 55) == head + " · MD6"
    assert TITLE.title("en", head, rounds, 50) == head
    assert TITLE.title("en", "Latest NBA highlights", ["Quarter-finals (17 Feb)"]) == \
        "Latest NBA highlights · Quarter-finals (17 Feb) · Ralenti"


def test_every_description_starts_free_and_fits():
    for lang in site.LANGS:
        site.set_lang(lang)
        for league in site.LEAGUES:
            plain = site.league_desc(league)
            for g in GAMES:
                names = site.round_names(g, site.when(g["date"]))
                _, desc = meta(league, g)
                assert TITLE.width(desc) <= TITLE.DESC_MAX, (lang, TITLE.width(desc), desc)
                assert desc.startswith(TITLE.TEXTS[lang]["free"]), (lang, desc)
                assert desc.endswith(plain) or desc.endswith(TITLE.trimmed(plain)), (lang, desc)  # never cut
                assert any(n in desc for n in names), (lang, desc)  # the round, with its date unless a cup's long name
        for league, name in (("ufc", "UFC 335"), ("ufc", "UFC Fight Night: Adesanya vs. Kopylov"), ("pfl", "PFL Africa 4"),
                             ("oktagon", "Oktagon 99"), ("cagewarriors", "Cage Warriors 216"),
                             ("cagewarriors", "Night of Champions")):
            _, desc = event(league, name)
            assert TITLE.width(desc) <= TITLE.DESC_MAX, (lang, TITLE.width(desc), desc)
            assert desc.startswith(TITLE.TEXTS[lang]["free"]) and desc.endswith(site.league_desc(league)), (lang, desc)
            assert "12" in desc, (lang, desc)


def test_the_description_gives_way_in_order():
    rounds = ["Matchday 17 (20 Dec)", "MD17 (20 Dec)", "Matchday 17", "MD17", "20 Dec"]
    plain = "The highlights of every game, matchday by matchday, with all their versions and where each one plays."
    short = "The highlights of every game, with all their versions and where each one plays."
    assert TITLE.trimmed(plain) == short and TITLE.trimmed(short) == short
    assert TITLE.trimmed("ملخصات كل مباريات الدوري، جولة بجولة، مع كل النسخ.") == "ملخصات كل مباريات الدوري، مع كل النسخ."
    assert TITLE.description("en", rounds, plain) == "Free. Latest: Matchday 17 (20 Dec). " + plain
    assert TITLE.description("en", rounds, plain, 130) == "Free. Latest: Matchday 17 (20 Dec). " + short
    assert TITLE.description("en", rounds, plain, 110) == "Free. Latest: MD17 (20 Dec). " + short
    assert TITLE.description("en", rounds, plain, 107) == "Free. Matchday 17 (20 Dec). " + short
    assert TITLE.description("en", rounds, plain, 100) == "Free. MD17 (20 Dec). " + short
    assert TITLE.description("en", rounds, plain, 99) == "Free. Matchday 17. " + short
    assert TITLE.description("en", rounds, plain, 90) == "Free. " + short
    assert TITLE.description("en", [], plain) == "Free. " + plain
    assert TITLE.description("ja", ["第17節（12/20）"], "全試合。") == "無料。最新：第17節（12/20）。全試合。"
    assert TITLE.description("fr", ["Nuit du 15 – 16 déc."], "Les résumés.") == \
        "Gratuit. Dernier en date : Nuit du 15 – 16 déc. Les résumés."


def test_the_cups_descriptions_join_their_articles():
    """Old defects of the cups' descriptions, on main until 20 Dec 2026: « de a Taça de França », « di la Coppa di
    Francia », « ของCoupe de France », « κάθε αγώνα: Coupe de France »."""
    for lang, said in (("pt", "de cada jogo da Taça de França,"), ("pt-br", "de cada jogo da Copa da França,"),
                       ("it", "di ogni partita della Coppa di Francia,"), ("th", "ของ Coupe de France แยกตามรอบ"),
                       ("el", "κάθε αγώνα Coupe de France,"), ("es", "de cada partido de la Copa de Francia,")):
        site.set_lang(lang)
        assert said in site.league_desc("cdf"), (lang, site.league_desc("cdf"))
    for lang in site.LANGS:
        site.set_lang(lang)
        for league in site.LEAGUES:
            assert not re.search(r"\b(de [ao]|di (la|il|lo)|de el) ", site.league_desc(league)), (lang, league)


def test_no_cup_title_loses_its_round_or_its_date():
    """UX, 20 Dec 2026: « Treintaidosavos de final (18 dic.) » does not fit after « Últimos resúmenes de la Copa de
    Francia », so the round is written « 1/32 de final (18 dic.) », then « 1/32 (18 dic.) », in the title only."""
    d = site.when("2026-09-18T19:00:00Z")  # the longest month
    for lang in site.LANGS:
        site.set_lang(lang)
        sep = TITLE.TEXTS[lang].get("sep", " · ")
        for league in [*site.CUP.CUPS, "ucl", "uel", "uecl"]:
            lname, the = site.league_names(league)
            head = site.title_head(lname, the)
            for stage in TITLE.FRACTIONS:
                g = {"round": {"stage": stage}, "date": "2026-09-18T19:00:00Z", "league": league}
                names = (site.title_names(site.round_label(g), site.cup_short(stage, league), d, stage)
                         if league in site.CUP.CUPS else site.round_names(g, d))
                title, desc = site.latest_meta(lname, the, names, "plain", site.league_desc(league))
                body = title.removesuffix(sep + "Ralenti")
                assert body in [sep.join([head, n]) for n in names[:3]], (lang, title)  # a round and its date
                assert site.title_date(d) in title and TITLE.width(title) <= TITLE.TITLE_MAX, (lang, title)
                assert TITLE.width(desc) <= TITLE.DESC_MAX and desc.startswith(TITLE.TEXTS[lang]["free"]), (lang, desc)
    d = site.when("2026-12-18T19:00:00Z")
    for lang, title in (("es", "Últimos resúmenes de la Copa de Francia · 1/32 de final (18 dic.)"),
                        ("it", "Ultimi highlights della Coppa di Francia · 1/32 (18 dic.)"),
                        ("de", "Aktuelle Highlights der Coupe de France · 1/32-Finale (18. Dez.)"),
                        ("nl", "Laatste samenvattingen van de Coupe de France · 1/32 (18 dec.)"),
                        ("pt-br", "Últimos melhores momentos da Copa da França · 1/32 (18 dez.)"),
                        ("en", "Latest Coupe de France highlights · Round of 64 (18 Dec)"),
                        ("fr", "Derniers résumés de la Coupe de France · 32es de finale (18 déc.)")):
        site.set_lang(lang)
        lname, the = site.league_names("cdf")
        g = {"round": {"stage": "LAST_64"}, "date": "2026-12-18T19:00:00Z", "league": "cdf"}
        names = site.title_names(site.round_label(g), site.cup_short("LAST_64", "cdf"), d, "LAST_64")
        assert site.latest_meta(lname, the, names, "plain", "x")[0] == title
    assert TITLE.fractions("it", "LAST_32") == ["16esimi di finale", "1/16"] and TITLE.fractions("en", "LAST_16") == ["Last 16", "1/8"]
    assert TITLE.fractions("fr", "SEMI_FINALS") == [] and set(TITLE.FRAC) - site.HELD == set(site.LANGS) - site.HELD


def test_a_width_counts_what_a_result_shows():
    assert TITLE.width("Ralenti") == 7
    assert TITLE.width("最新ハイライト") == 14  # full-width: two each
    assert TITLE.width("นัดที่") == 3  # the vowel above, the tone mark and the one under count none
    assert TITLE.width("a‏b⁨c⁩") == 3


def test_no_score_and_no_number_but_the_round_and_its_date():
    for lang in site.LANGS:
        site.set_lang(lang)
        for league in site.LEAGUES:
            lname, _ = site.league_names(league)
            for text in meta(league):  # matchday 17 on 20 December, 5-6
                numbers = set(re.findall(r"\d+", text.replace(lname, ""))) - set(re.findall(r"\d+", lname))
                assert numbers <= {"17", "20", "12"}, (lang, text)  # 12: December where the month is a number
                assert "17" in numbers, (lang, text)


def test_an_nba_night_has_its_two_dates():
    site.set_lang("en")
    assert meta("nba", GAMES[3])[0] == "Latest NBA highlights · Night of 18 – 19 Dec · Ralenti"
    site.set_lang("ja")
    assert meta("nba", GAMES[3])[0] == "NBA 最新ハイライト · 12月18日〜19日の夜 · Ralenti"


def test_an_mma_night_with_its_league_s_name_says_it_once():
    site.set_lang("fr")
    assert event("ufc", "UFC 335")[0] == "Résumés de l’UFC 335 (12 déc.) · Ralenti"
    assert event("cagewarriors", "Cage Warriors 216")[0] == "Résumés de Cage Warriors 216 (12 déc.) · Ralenti"
    site.set_lang("en")
    assert event("cagewarriors", "Cage Warriors 216")[0] == "Cage Warriors 216 highlights (12 Dec) · Ralenti"
    assert event("ufc", "UFC Fight Night: Adesanya vs. Kopylov")[0] == "UFC Fight Night highlights (12 Dec) · Ralenti"
    # A gala with a name of its own: the league, then the night
    assert event("cagewarriors", "Night of Champions")[0] == "Latest Cage Warriors highlights · Night of Champions (12 Dec)"
    for lang, title in (("pt", "Resumos do UFC 335 (12 dez.) · Ralenti"), ("it", "Highlights dell’UFC 335 (12 dic.) · Ralenti"),
                        ("de", "Highlights von UFC 335 (12. Dez.) · Ralenti"), ("ja", "UFC 335 ハイライト（12/12） · Ralenti"),
                        ("th", "ไฮไลท์ UFC 335 (12 ธ.ค.) · Ralenti"),
                        ("ar", "ملخصات UFC 335 ‏(12 ديسمبر) ‏· Ralenti")):
        site.set_lang(lang)
        assert event("ufc", "UFC 335")[0] == title
    for lang in site.LANGS:
        site.set_lang(lang)
        for league, name in (("ufc", "UFC 335"), ("pfl", "PFL Africa 4"), ("oktagon", "Oktagon 99"), ("cagewarriors", "Cage Warriors 216")):
            title, _ = event(league, name)
            assert title.count(name) == 1 and title.endswith("Ralenti") and not FREE.search(title), (lang, title)
            assert TITLE.width(title) <= TITLE.TITLE_MAX, (lang, title)
