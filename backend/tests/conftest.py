import pytest

from highlights import lnb, rugby, schedules


@pytest.fixture(autouse=True)
def no_network_for_the_calendars(monkeypatch):
    """schedules.fetch reads rugby's pages whatever the test is about: never on the network (a test that needs
    them gives its own pages)."""
    def closed(lang, page):
        raise OSError("no network in a test")
    monkeypatch.setattr(rugby, "wikitext", closed)
    monkeypatch.setattr(lnb, "chrome", lambda: None)  # nor a browser for the LNB's page
    monkeypatch.setattr(schedules, "THAI_TOURNAMENTS", {})  # nor the Thai League's API: no season, no call
