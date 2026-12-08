from highlights.build import trim

DAY = 86400
NOW = 1_800_000_000


def game(league, days_ago, rnd=None):
    m = {"league": league, "date": NOW - int(days_ago * DAY), "videos": []}
    if rnd:
        m["round"] = rnd
    return m


def kept(matches):
    feed = {"matches": matches}
    trim(feed, NOW)
    return {(m["league"], round((NOW - m["date"]) / DAY, 1)) for m in feed["matches"]}


def test_four_matchdays():
    ms = [game("epl", 7 * i + 1, {"md": 15 - i}) for i in range(6)]
    ms.append(game("epl", 20, None))  # football-data.org missed it: kept by its date
    assert kept(ms) == {("epl", 1), ("epl", 8), ("epl", 15), ("epl", 22), ("epl", 20)}


def test_unknown_rounds_count_weeks_with_games():
    # A cup's round 1, seven weeks ago, with nothing since: it stays.
    assert kept([game("championscup", 50), game("championscup", 51)]) == {
        ("championscup", 50), ("championscup", 51)}
    ms = [game("thaileague", 7 * i + 2) for i in range(6)]
    assert len(kept(ms)) == 4


def test_nba_two_weeks():
    assert kept([game("nba", 3), game("nba", 13), game("nba", 15)]) == {("nba", 3), ("nba", 13)}


def test_tournament_whole_edition():
    ms = [game("unl", d) for d in (5, 30, 60, 80, 140)]  # a 60-day pause before the last edition
    assert kept(ms) == {("unl", 5), ("unl", 30), ("unl", 60), ("unl", 80)}
    assert kept([game("aseancup", 40)]) == set()  # over a month after its last game
