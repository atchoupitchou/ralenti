"""A league page's title and description name its last round played (docs/site/title_texts.py, matches.py).

The user, 20 Dec 2026 (« ok pour le 1. »): /th/match/epl/ ranks 6 to 8 on « ไฮไลท์พรีเมียร์ลีก » and gets 2 clicks for
170 impressions under a title that says neither « latest » nor « free »."""
import re
import sys
from pathlib import Path

import pytest

SITE = Path(__file__).resolve().parents[2] / "docs" / "site"
sys.path.insert(0, str(SITE))
import matches as site  # noqa: E402  docs/site/matches.py (not highlights.matches)
import title_texts as TITLE  # noqa: E402
sys.path.remove(str(SITE))


@pytest.fixture(autouse=True)
def back_to_french():
    yield
    site.set_lang("fr")


def game(md=17, date="2026-12-20T19:45:00Z", videos=1, score=(5, 6), **round_):
    return {"slug": f"{date[:10]}-a-b-{md}", "date": date, "status": "FINISHED", "league": "epl",
            "round": {"md": md, **round_} if md else round_, "home": {"key": "A", "name": "A", "slug": "a"},
            "away": {"key": "B", "name": "B", "slug": "b"}, "score": {"home": score[0], "away": score[1]},
            "videos": [{"id": "x", "dur": 300}] * videos}


def leagues() -> list[str]:
    return [*site.LEAGUES, *site.MMA.LEAGUES]


def meta(league: str, g: dict | None = None) -> tuple[str, str]:
    lname, the = site.league_names(league)
    g = g or game()
    return site.latest_meta(lname, the, site.round_names(g, site.when(g["date"])), "plain · Ralenti", "The plain one.")


def test_every_language_has_the_words():
    assert set(TITLE.TEXTS) == set(site.LANGS)
    for lang, t in TITLE.TEXTS.items():
        assert {"head", "free", "lead", "night"} <= set(t), lang
        assert "{round}" in t["lead"] and "{span}" in t["night"], lang
        assert any(k in t["head"] for k in ("{the}", "{name}", "{of}")), lang


def test_the_title_reads_as_asked():
    site.set_lang("th")
    assert meta("epl")[0] == "ไฮไลท์พรีเมียร์ลีก ล่าสุด · นัดที่ 17 (20 ธ.ค.) · ดูฟรี · Ralenti"
    site.set_lang("en")
    assert meta("seriea") == ("Latest Serie A highlights · Matchday 17 (20 Dec) · free · Ralenti",
                              "Latest: Matchday 17 (20 Dec). The plain one.")
    assert meta("epl")[0] == "Latest Premier League highlights · Matchday 17 (20 Dec) · Ralenti"  # 72 with « free »
    site.set_lang("ja")
    assert meta("epl")[0] == "プレミアリーグ 最新ハイライト · 第17節（12/20） · 無料 · Ralenti"
    site.set_lang("fr")
    assert meta("ligue1")[0] == "Derniers résumés de la Ligue 1 · J17 (20 déc.) · Ralenti"  # 66 with « gratuit »
    assert meta("mls")[0] == "Derniers résumés de la MLS · J17 (20 déc.) · gratuit · Ralenti"
    assert meta("brasileirao")[0].startswith("Derniers résumés du Brasileirão · ")


def test_a_league_with_no_round_played_keeps_its_plain_title():
    for lang in site.LANGS:
        site.set_lang(lang)
        assert site.last_round([game(videos=0)], [game(md=18, videos=0)]) is None
        assert site.latest_meta("X", "X", [], "plain · Ralenti", "The plain one.") == ("plain · Ralenti", "The plain one.")


def test_the_last_round_is_the_last_one_with_a_video():
    site.set_lang("en")
    played = [game(17, "2026-12-20T19:45:00Z"), game(17, "2026-12-19T14:00:00Z"), game(16, "2026-12-13T14:00:00Z")]
    to_come = [game(18, "2026-12-27T14:00:00Z", videos=0)]
    g, d = site.last_round(played + to_come)
    assert (g["round"]["md"], d.day) == (17, 20)
    # A game of matchday 12 put off to 22 Dec, one of matchday 19 brought forward to 23 Dec: neither is the last round.
    rest12 = [game(12, f"2026-11-0{k}T14:00:00Z", videos=0) for k in (7, 7, 8, 8)]
    rest19 = [game(19, f"2027-01-0{k}T14:00:00Z", videos=0) for k in (9, 9, 9, 9)]
    g, d = site.last_round(played + [game(12, "2026-12-22T19:00:00Z"), game(19, "2026-12-23T19:00:00Z")], rest12 + rest19)
    assert (g["round"]["md"], d.day) == (17, 20)


def test_the_title_stays_within_what_google_shows():
    """The longest names of each language (« UEFA Europa Conference League », « Coupe de France »,
    « Şampiyonlar Ligi », « كأس الاتحاد الإنجليزي »…), a two-digit matchday, the longest month."""
    for lang in site.LANGS:
        site.set_lang(lang)
        for league in leagues():
            lname, the = site.league_names(league)
            for g in (game(38, "2026-09-28T19:00:00Z"), game(6, "2026-12-10T19:00:00Z", stage="LEAGUE_STAGE"),
                      game(None, "2027-02-17T19:00:00Z", stage="QUARTER_FINALS")):
                title, desc = meta(league, g)
                names = site.round_names(g, site.when(g["date"]))
                assert TITLE.width(title) <= TITLE.TITLE_MAX, (lang, title)
                assert lname.strip("⁨⁩") in title or the.strip() in title, (lang, title)  # never the league's name
                assert title.endswith("Ralenti")
                if not any(n in title for n in names):  # the round goes whole only when its day alone does not fit
                    assert TITLE.width(title.replace("Ralenti", names[-1] + " · Ralenti")) > TITLE.TITLE_MAX, (lang, title)
                free = TITLE.TEXTS[lang]["free"]
                if free not in title:  # « free » goes only when it has no room
                    assert TITLE.width(title.replace("Ralenti", free + " · Ralenti")) > TITLE.TITLE_MAX, (lang, title)
                assert desc.endswith("The plain one.") and names[0] in desc


def test_free_goes_first_then_the_round_shortens_and_the_league_stays():
    long = "Latest UEFA Europa Conference League highlights"
    rounds = ["League phase · Matchday 6 (10 Dec)", "Matchday 6 (10 Dec)", "MD6 (10 Dec)", "Matchday 6", "MD6"]
    assert TITLE.title("en", "Latest Serie A highlights", rounds) == \
        "Latest Serie A highlights · Matchday 6 (10 Dec) · free · Ralenti"
    assert TITLE.title("en", "Latest Premier League highlights", rounds, 64) == \
        "Latest Premier League highlights · Matchday 6 (10 Dec) · Ralenti"
    assert TITLE.title("en", long, rounds, 70) == long + " · Matchday 6 · Ralenti"
    assert TITLE.title("en", long, rounds) == long + " · MD6 · Ralenti"
    assert TITLE.title("en", long, rounds, 63) == long + " · MD6 · Ralenti"
    assert TITLE.title("en", long, rounds, 40) == long + " · Ralenti"


def test_the_description_keeps_its_date_and_the_page_s_sentence():
    rounds = ["Matchday 17 (20 Dec)", "MD17 (20 Dec)", "Matchday 17", "MD17", "20 Dec"]
    plain = "The highlights of every game, with all their versions and where each one plays."
    assert TITLE.description("en", rounds, plain) == "Latest: Matchday 17 (20 Dec). " + plain
    assert TITLE.description("en", rounds, plain, 107) == "Latest: MD17 (20 Dec). " + plain
    assert TITLE.description("en", rounds, plain, 90) == "Latest: Matchday 17 (20 Dec). " + plain
    assert TITLE.description("ja", ["第17節（12/20）"], "全試合。") == "最新：第17節（12/20）。全試合。"
    assert TITLE.description("en", [], plain) == plain
    assert TITLE.description("fr", ["Nuit du 15 – 16 déc."], "Les résumés.") == "Dernier en date : Nuit du 15 – 16 déc. Les résumés."
    site.set_lang("fr")  # « J17 » is French's full name and its short one: the date stays all the same
    assert meta("ligue1", game())[1] == "Dernier en date : J17 (20 déc.). The plain one."
    assert site.latest_meta("X", "la X", site.round_names(game(), site.when("2026-12-20T19:45:00Z")), "t", "x" * 150)[1] \
        .startswith("Dernier en date : J17 (20 déc.). ")


def test_a_width_counts_what_a_result_shows():
    assert TITLE.width("Ralenti") == 7
    assert TITLE.width("最新ハイライト") == 14  # full-width: two each
    assert TITLE.width("นัดที่") == 3  # the vowel above, the tone mark and the one under count none
    assert TITLE.width("a‏b⁨c⁩") == 3


def test_no_score_and_no_number_but_the_round_and_its_date():
    for lang in site.LANGS:
        site.set_lang(lang)
        for league in leagues():
            lname, _ = site.league_names(league)
            title, desc = meta(league)  # matchday 17 on 20 December, 5-6
            for text in (title, desc):
                numbers = set(re.findall(r"\d+", text.replace(lname, ""))) - set(re.findall(r"\d+", lname))
                assert numbers <= {"17", "20", "12"}, (lang, text)  # 12: December where the month is a number
                assert "17" in numbers, (lang, text)  # the round, whatever else had to go


def test_an_nba_night_has_its_two_dates_and_an_mma_night_its_name():
    site.set_lang("en")
    night = game(None, "2026-12-19T03:00:00Z", night=79)
    assert site.round_names(night, site.when(night["date"]))[0] == "Night of 18 – 19 Dec"
    assert meta("nba", night)[0] == "Latest NBA highlights · Night of 18 – 19 Dec · free · Ralenti"
    site.set_lang("ja")
    assert meta("nba", night)[0] == "NBA 最新ハイライト · 12月18日〜19日の夜 · 無料 · Ralenti"
    site.set_lang("ar")  # a mark in each separator and before the bracket: the Latin names keep their place
    lname, the = site.league_names("ufc")
    title, _ = site.latest_meta(lname, the, [TITLE.paren("ar", "UFC 335", "12 ديسمبر")], "x", "y")
    assert title == "أحدث ملخصات UFC ‏· UFC 335 ‏(12 ديسمبر) ‏· مجاناً ‏· Ralenti"
