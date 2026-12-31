"""A shared link's picture avoids thumbnails that write the score (the user, 20 Dec 2026: « Sans le score »)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "docs" / "site"))
import matches  # noqa: E402


def video(vid, src, **kw):
    return {"id": vid, "src": src, "channel": src, "lang": "fr", "fmt": "extended", "dur": 300, "official": True,
            "embed": True, "views": 10, **kw}


def setup(monkeypatch, labels, sizes=None):
    monkeypatch.setattr(matches, "L", "fr")
    monkeypatch.setattr(matches, "THUMB_SCORE", labels)
    monkeypatch.setattr(matches, "plays_here", lambda v: True)
    monkeypatch.setattr(matches, "_THUMB_CACHE", {k: (f"https://i.ytimg.com/vi/{k}/x.jpg", w, 1) for k, w in (sizes or {}).items()})


def test_the_first_video_when_its_source_never_writes_the_score(monkeypatch):
    setup(monkeypatch, {"clean": False, "other": False})
    vs = [video("a", "clean", dur=900), video("b", "other")]
    assert matches.share_candidates(vs) == [vs[0]]
    assert "/vi/a/" in matches.share_picture(vs)[0]


def test_another_source_without_the_score_the_largest_then_the_most_seen(monkeypatch):
    setup(monkeypatch, {"club": True, "c1": False, "c2": False, "c3": False, "chance": None},
          sizes={"b": 640, "c": 1280, "d": 1280})
    vs = [video("a", "club", dur=900), video("b", "c1"), video("c", "c2", views=5), video("d", "c3", views=50),
          video("e", "chance"), video("f", "unknown")]
    assert [v["id"] for v in matches.share_candidates(vs)] == ["b", "c", "d"]
    assert "/vi/d/" in matches.share_picture(vs)[0]


def test_no_clean_source_gives_no_picture_the_page_shows_the_poster(monkeypatch):
    """Never a score (UX's « A », 24 Dec 2026): by chance or unread counts as with the score."""
    setup(monkeypatch, {"club": True, "chance": None})
    vs = [video("a", "club", dur=900), video("e", "chance"), video("f", "unknown")]
    assert matches.share_candidates(vs) == []
    assert matches.share_picture(vs) is None
    assert matches.share_picture([]) is None


def test_every_label_is_a_source_of_the_catalogue():
    from highlights import catalog
    known = {s.key if hasattr(s, "key") else s for s in catalog.SOURCES} if not isinstance(catalog.SOURCES, dict) else set(catalog.SOURCES)
    labels = {k.split("/")[0] for k in matches.THUMB_SCORE if not k.startswith("_")}  # « source/league »: the source
    assert labels and all(v in (True, False, None) for k, v in matches.THUMB_SCORE.items() if not k.startswith("_"))
    assert not labels - known, sorted(labels - known)


def test_a_page_of_games_takes_the_first_game_with_a_thumbnail_without_a_score(monkeypatch):
    """A competition's, a night's or a team's page (the user, 24 Dec 2026, UX's « A »): never a score, the next game
    instead; a list of videos (an MMA night's long summary) stands for a game; nothing clean: the page's own."""
    setup(monkeypatch, {"clean": False, "score": True, "luck": None}, {"a": 1280, "b": 480, "c": 1280, "d": 480})
    scored = {"videos": [video("a", "score"), video("x", "luck"), video("y", "unread")]}
    game = {"videos": [video("b", "clean"), video("c", "score"), video("d", "clean", views=99)]}
    assert "/vi/d/" in matches.page_picture([None, scored, game])[0]
    assert "/vi/b/" in matches.page_picture([[video("b", "clean")], game])[0]
    assert matches.page_picture([None, scored, {"videos": []}, []]) is None
    assert matches.page_picture([]) is None


def test_a_page_of_games_prefers_its_language_then_english(monkeypatch):
    """UX, 24 Dec 2026: the page's language, then English, then the rest; a game with neither gives way to the next
    that has one; when none has, the first game gives what it has."""
    setup(monkeypatch, {"clean": False, "score": True}, {"th": 1280, "de": 480, "en": 480, "tr": 1280})
    thai = {"videos": [video("th", "clean", lang="th")]}
    both = {"videos": [video("tr", "clean", lang="tr"), video("en", "clean", lang="en"), video("de", "clean", lang="de")]}
    monkeypatch.setattr(matches, "L", "de")
    assert "/vi/de/" in matches.page_picture([thai, both])[0]
    monkeypatch.setattr(matches, "L", "fr")
    assert "/vi/en/" in matches.page_picture([thai, both])[0]
    monkeypatch.setattr(matches, "L", "th")
    assert "/vi/th/" in matches.page_picture([thai, both])[0]
    monkeypatch.setattr(matches, "L", "pt-BR")
    assert "/vi/p/" in matches.page_picture([thai, {"videos": [video("p", "clean", lang="pt")]}])[0]
    monkeypatch.setattr(matches, "L", "fr")
    assert "/vi/th/" in matches.page_picture([thai, {"videos": [video("tr", "clean", lang="tr")]}])[0]


def test_a_source_may_write_the_score_in_one_competition_only(monkeypatch):
    """Sky Germany: no score on the NBA's thumbnails, one on every DFB-Pokal summary (forge, 24 Dec 2026)."""
    setup(monkeypatch, {"skyde": False, "skyde/pokal": True, "clean": False}, {"a": 1280, "b": 480})
    vs = [video("a", "skyde", official=True), video("b", "clean", official=False)]
    assert "/vi/b/" in matches.share_picture(vs, "pokal")[0]
    assert "/vi/a/" in matches.share_picture(vs, "bundesliga")[0]


def test_an_nba_game_is_shared_with_beins_thumbnail_or_the_sites_poster(monkeypatch):
    """The user, 31 Dec 2026: NBA Brasil's thumbnail was taken even with beIN's there, and one showed the score."""
    setup(monkeypatch, {"nbabrasil": False, "nbaextra": False}, {"a": 1280, "b": 480})
    vs = [video("a", "nbabrasil", official=True), video("b", "nbaextra", official=False)]
    assert "/vi/b/" in matches.share_picture(vs, "nba")[0]
    assert matches.share_picture(vs[:1], "nba") is None  # the site's poster
    assert "/vi/a/" in matches.share_picture(vs, "epl")[0]  # the other competitions: as before


def test_a_page_of_games_reads_the_label_of_its_competition(monkeypatch):
    setup(monkeypatch, {"skyde": False, "skyde/pokal": True, "clean": False}, {"a": 1280, "b": 480})
    monkeypatch.setattr(matches, "L", "de")
    games = [{"videos": [video("a", "skyde", lang="de")]}, {"videos": [video("b", "clean", lang="en")]}]
    assert "/vi/b/" in matches.page_picture(games, "pokal")[0]
    assert "/vi/a/" in matches.page_picture(games, "nba")[0]


def test_a_page_of_games_goes_back_seven_days_at_most_for_its_language(monkeypatch):
    """UX, 24 Dec 2026: the Eredivisie's page in French kept a game of the 5th instead of the 20th's."""
    setup(monkeypatch, {"clean": False}, {"nl": 1280, "en": 1280})
    monkeypatch.setattr(matches, "L", "fr")
    last = {"date": "2026-12-20T15:00:00Z", "videos": [video("nl", "clean", lang="nl")]}
    old = {"date": "2026-12-05T15:00:00Z", "videos": [video("en", "clean", lang="en")]}
    week = {"date": "2026-12-14T15:00:00Z", "videos": [video("en", "clean", lang="en")]}
    assert "/vi/nl/" in matches.page_picture([last, old])[0]
    assert "/vi/en/" in matches.page_picture([last, old, week])[0]


def test_a_video_without_any_thumbnail_is_never_a_page_s_picture():
    """YouTube serves no size of it: the video is gone, the robot has not learnt it yet."""
    mm = matches
    src = next(k for k, v in mm.THUMB_SCORE.items() if v is False and "/" not in k)
    alive, dead = video("alive000001", src, views=1), video("dead0000001", src, views=99)
    old = dict(mm._THUMB_CACHE)
    try:
        mm._THUMB_CACHE.update({"alive000001": ("https://i.ytimg.com/vi/alive000001/hqdefault.jpg", 480, 360),
                                "dead0000001": ("", 0, 0)})
        assert mm.share_picture([dead, alive])[0].endswith("alive000001/hqdefault.jpg")
        assert mm.share_picture([dead]) is None
    finally:
        mm._THUMB_CACHE.clear(); mm._THUMB_CACHE.update(old)


def test_a_version_in_another_alphabet_never_leads_a_page_that_has_another(monkeypatch):
    """beIN SPORTS MENA's long Arabic summaries, open in 23 countries, led German and Indonesian pages whose other
    versions were each kept to a few countries (forge, 26 Dec 2026): Arabic leads the Arabic page only."""
    mena = {"region": {"allowed": ["QA", "SA"]}}
    ar = video("a", "beinmena", lang="ar", dur=550, official=False, **mena)
    en = video("b", "stansport", lang="en", fmt="short", dur=180, official=False, region={"allowed": ["AU"]})
    for page, first in (("de", "b"), ("id", "b"), ("ja", "b"), ("ar", "a")):
        monkeypatch.setattr(matches, "L", page)
        assert matches.best([ar, en])["id"] == first, page
    monkeypatch.setattr(matches, "L", "de")
    assert matches.best([ar])["id"] == "a"  # alone, it still plays
    assert matches.best([ar, video("c", "x", lang="en", embed=False)])["id"] == "a"  # one that plays in the page first


def test_a_hub_says_no_channel_only_when_the_catalog_follows_none_in_that_language():
    # Sky follows the Bundesliga in German although none of its videos is on the pages today: nothing to say
    assert matches.followed("bundesliga", "de") and matches.followed("idsl", "id")
    assert not matches.followed("idsl", "fr") and not matches.followed("j1", "fr")
    assert all("no_channel" in t for t in matches.TEXTS.values())


def test_a_championship_club_of_the_premier_league_s_table_keeps_one_page():
    assert matches.team_id("championship", "BUR") == "epl:BUR" == matches.team_id("carabao", "epl:BUR")
    assert matches.team_id("championship", "BLA") == "championship:BLA"


def test_a_round_played_after_the_latest_page_is_listed_closed_not_hidden():
    """The user, 27 Dec 2026: a round over is closed, whatever it misses. Its games wait for a second version
    without a page; the league page lists them all the same, without a link. An older round without a page
    (dropped) stays out."""
    def g(md, h, a, videos=()):
        return {"slug": f"{md}-{h}-{a}", "date": f"2026-12-{md:02d}T15:00:00Z", "status": "FINISHED", "matchday": md,
                "round": {"md": md}, "home": {"key": h, "name": h}, "away": {"key": a, "name": a},
                "videos": list(videos)}
    pages = [g(22, "A", "B", [{"id": "x"}, {"id": "y"}]), g(22, "C", "D", [{"id": "z"}, {"id": "w"}])]
    schedule = [g(21, "A", "C"), g(21, "B", "D"), g(22, "A", "B"), g(22, "C", "D"), g(23, "A", "D"), g(23, "B", "C")]
    listed = matches.with_schedule(pages, schedule)
    assert sorted(x["slug"] for x in listed if x["matchday"] == 23) == ["23-A-D", "23-B-C"]
    assert all(x["videos"] == [] for x in listed if x["matchday"] == 23)
    assert not [x for x in listed if x["matchday"] == 21]
    assert list(matches.whole_rounds(listed))[0].endswith("23")
    # ... and it stays listed when a game of the next round gets its page first (forge, 27 Dec 2026).
    later = matches.with_schedule(pages + [g(24, "A", "C", [{"id": "p"}, {"id": "q"}])], schedule + [g(24, "A", "C"), g(24, "B", "D")])
    assert sorted(x["slug"] for x in later if x["matchday"] == 23) == ["23-A-D", "23-B-C"]
    # The NBA's nights are no rounds: a night without a page is not listed.
    def night(md, h, a, videos=()):
        return dict(g(md, h, a, videos), round={"md": md, "night": True})
    nights = matches.with_schedule([night(22, "A", "B", [{"id": "x"}])], [night(22, "A", "B"), night(23, "C", "D")])
    assert not [x for x in nights if x["matchday"] == 23]


def _cur(day, status, home="A", away="B", score=None):
    return {"slug": f"2026-12-{day}-{home}-{away}".lower(), "date": f"2026-12-{day}T15:00:00Z" if day <= 31 else f"2027-01-{day - 31:02d}T15:00:00Z",
            "status": status, "matchday": 16, "round": {"md": 16}, "home": {"key": home, "name": home, "slug": home.lower()},
            "away": {"key": away, "name": away, "slug": away.lower()}, "score": score}


def test_a_round_under_way_is_named_in_the_title_while_it_is_current_and_counted_without_the_games_put_off():
    matches.set_lang("fr") if hasattr(matches, "set_lang") else setattr(matches, "L", "fr")
    played = [_cur(27, "FINISHED", "A", "B", {"home": 2, "away": 1}), _cur(28, "FINISHED", "C", "D", {"home": 0, "away": 0})]
    to_come = [_cur(30, "TIMED", "E", "F")]
    put_off = [_cur(36, "POSTPONED", "G", "H")]  # 5 January: far from the round's days
    done, usual = matches.under_way(played + to_come + put_off)
    assert (len(done), len(usual)) == (2, 3)  # « 2 matchs joués sur 3 », as the hub's box counts
    assert matches.live_names(played + to_come + put_off) == ["J16 en cours", "J16"]
    assert matches.live_names(played + put_off) == ["J16 en cours", "J16"]  # played out: under way while it is the current round (to its day's end)
    assert matches.live_names(to_come) == [] and matches.live_names([]) == []


def test_a_sitemap_dates_a_page_by_its_latest_version_not_by_the_run():
    game = {"date": "2026-10-03T19:00:00Z", "checked": 1798500000, "videos": [{"published": 1791060000}, {"published": 1791150000}]}
    assert matches.changed(game) == 1791150000  # October's game keeps October's date at every run
    assert matches.changed({"date": "2026-10-03T19:00:00Z", "videos": []}) == 1791054000  # no version yet: the game's own day
    assert matches.changed({"videos": []}) is None
    assert matches.changed({"videos": [{"published": 4102444800}]}) < 4102444800  # never a day to come
