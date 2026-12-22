import pytest

from highlights import rugby


@pytest.fixture(autouse=True)
def no_wikipedia_for_rugby(monkeypatch):
    """schedules.fetch reads rugby's pages whatever the test is about: never on the network (a test that needs
    them gives its own pages)."""
    def closed(lang, page):
        raise OSError("no network in a test")
    monkeypatch.setattr(rugby, "wikitext", closed)
