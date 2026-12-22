"""The match pages have two themes, dark and light (docs/site/theme.py, web's): every colour in their CSS is one of
the theme's variables, so that a rule written for the dark pages alone (white text, a translucent white line, the
accent as a text colour) does not come back and go unseen on the light ones.

What keeps its own colours is listed here, and nowhere else: what is drawn over a picture (the player), and the
badges, which carry their league's or club's colours."""
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[2] / "docs" / "site"

# (the rule's selector, the literal): the only hard-coded colours of the pages' CSS.
ALLOWED = {
    (".player", "#000"),  # behind the thumbnail and the video
    (".player.ytc::after", "#0009"),  # the shade over the thumbnail
    (".player.ytc .yt", "#FF0000"),  # YouTube's mark, over the thumbnail
    (".player.ytc .yt::after", "#fff"),
    (".bd", "#fff"),  # a league's badge: its code in white on the league's colour
    (".wk .bd", "#fff"),
    # The standings' zone marks (ux/maquettes/classement): a code of colours, the same on the light and the dark ground
    (".cl .z1", "#2f9e44"), (".cl .z2", "#74b816"), (".cl .z3", "#fab005"), (".cl .z4", "#e8590c"),
    (".cl .z5", "#c92a2a"), (".cl .z6", "#ff8787"),
}
LITERAL = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\(|(?<![-\w])(?:white|black)(?![-\w])")
# The accent as a ground only: as a text it is --accent-ink, as a stroke --accent-line (lime on white cannot be read).
ACCENT_AS_GROUND = re.compile(r"(?:background|accent-color)\s*:[^;{}]*var\(--accent\)|color-mix\(in srgb, var\(--accent\)")
ACCENT_ALLOWED = {".tchips button.on"}  # a filled chip: its border has the colour of its ground


def sheets() -> dict:
    """The CSS of the match pages, by name: the constants of matches.py and nba.py, and each language's own."""
    sys.path.insert(0, str(SITE))
    try:
        import matches
        import nba
        import match_texts
    finally:
        sys.path.remove(str(SITE))
    out = {}
    for mod in (matches, nba):
        for name, value in vars(mod).items():
            if isinstance(value, str) and (name.endswith("CSS") or name == "STYLE"):
                out[f"{mod.__name__}.{name}"] = value
    for lang, texts in match_texts.TEXTS.items():
        if texts.get("css"):
            out[f"match_texts.css[{lang}]"] = texts["css"]
    assert {"matches.STYLE", "matches.LEAGUE_CSS", "matches.CUP_CSS", "matches.INDEX_CSS", "matches.TEAM_CSS",
            "matches.MMA_CSS", "matches.TIME_CSS", "matches.MOTION_CSS", "nba.CSS"} <= set(out)
    return out


def rules(css: str):
    """(selector, declarations) of every rule, media queries opened."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        yield " ".join(m.group(1).split()), m.group(2)


def test_no_hard_coded_colour_in_the_match_pages_css():
    found = [(name, sel, lit) for name, css in sheets().items() for sel, decl in rules(css)
             for lit in LITERAL.findall(decl) if (sel, lit) not in ALLOWED]
    assert not found, found


def test_the_accent_is_a_ground_never_a_text_or_a_stroke():
    found = []
    for name, css in sheets().items():
        for sel, decl in rules(css):
            if sel not in ACCENT_ALLOWED and "var(--accent)" in ACCENT_AS_GROUND.sub("", decl):
                found.append((name, sel, decl.strip()))
    assert not found, found


def test_the_inline_styles_carry_only_badge_colours():
    """In the HTML and the scripts these files write, a colour is set inline for a badge only (a league's, a club's,
    a franchise's, the dot of a competition), from the tables."""
    for f in ("matches.py", "nba.py"):
        src = (SITE / f).read_text(encoding="utf-8")
        for m in re.finditer(r"style=\\?[\"']([^\"'>]*)", src):
            assert not LITERAL.search(re.sub(r"\{[^{}]*\}", "", m.group(1))), (f, m.group(0))
        assert not re.search(r"\.style\.(?:color|background|borderColor)\b", src), f


def test_the_pages_take_the_theme_before_their_styles():
    """theme.HEAD sets data-theme before the first paint, and the colours come from theme.VARS alone (the bar's CSS
    carries them): a second set in the page's own :root would hide the light one."""
    sys.path.insert(0, str(SITE))
    try:
        import matches
        import theme
    finally:
        sys.path.remove(str(SITE))
    html = matches.page("t", "d", "https://ralenti.app/match/", "<h1>t</h1>", [])
    assert html.index(theme.HEAD) < html.index('rel="stylesheet"')
    names = set(theme.DARK)
    for name, css in sheets().items():
        declared = set(re.findall(r"(?<![\w-])--([a-z0-9-]+)\s*:", css))
        assert not declared & names, (name, declared & names)
    local = dict(dark=set(), light=set())
    for sel, decl in rules(matches.LOCAL_VARS):
        local["light" if "light" in sel else "dark"] |= set(re.findall(r"--([a-z0-9-]+)\s*:", decl))
    assert local["dark"] == local["light"] and not local["dark"] & names  # each of ours in both themes, none of theme.py's
