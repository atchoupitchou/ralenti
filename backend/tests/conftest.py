import pytest

from highlights import lnb, lnr, proleague, rugby, schedules, standings


@pytest.fixture(autouse=True)
def no_network_for_the_calendars(monkeypatch, tmp_path):
    """schedules.fetch reads rugby's pages whatever the test is about: never on the network (a test that needs
    them gives its own pages)."""
    def closed(*a):
        raise OSError("no network in a test")
    monkeypatch.setattr(rugby, "wikitext", closed)
    monkeypatch.setattr(lnb, "STORED", tmp_path / "lnb_games.json")  # nor the LNB's reading of the day
    monkeypatch.setattr(lnr, "STORED", tmp_path / "lnr_games.json")  # nor the LNR's hours
    monkeypatch.setattr(proleague, "get", closed)  # nor proleague.be
    monkeypatch.setattr(standings, "wikitext", closed)  # nor the standings' tables
    monkeypatch.setattr(standings, "draw", closed)
    monkeypatch.setattr(schedules, "THAI_TOURNAMENTS", {})  # nor the Thai League's API: no season, no call
    monkeypatch.setattr(schedules, "_page", closed)  # nor ileague.id (the Super League's rounds)
    monkeypatch.setattr(schedules, "SCOTPREM_SEASONS", {})  # nor fixturedownload.com for Scotland: no season, no call
