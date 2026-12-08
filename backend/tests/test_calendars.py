from datetime import datetime, timezone

from highlights.calendars import round_for


def ts(*a):
    return int(datetime(*a, tzinfo=timezone.utc).timestamp())


def test_round_by_dates():
    assert round_for("top14", ["ST", "RCT"], ts(2026, 9, 7, 10)) == {"md": 1}  # Monday after round 1
    assert round_for("challengecup", [], ts(2026, 10, 19)) == {"md": 1}       # the Champions Cup's dates
    assert round_for("championscup", [], ts(2027, 4, 4, 20)) == {"stage": "LAST_16"}
    assert round_for("thaileague", [], ts(2026, 12, 1)) is None


def test_far_from_any_round():
    assert round_for("sixnations", [], ts(2026, 12, 1)) is None


def test_nations_league_tier():
    from highlights import calendars
    assert calendars.tier("unl", ["nations:FRA", "nations:ITA"]) == "A"
    assert calendars.tier("unl", ["nations:SCO", "nations:HUN"]) == "B"
    # A promotion playoff goes with the higher tier.
    assert calendars.tier("unl", ["nations:MDA", "nations:AND"]) == "C"
    assert calendars.tier("unl", ["nations:XXX"]) is None
    assert calendars.tier("epl", ["epl:ARS", "epl:CHE"]) is None
