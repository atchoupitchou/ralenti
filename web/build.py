"""Builds the two web apps of Ralenti from the same source (web/):
    ralenti.app/web/  for phones, tablets and computers;
    ralenti.app/tv/   for TVs (Samsung and LG frames, a TV's browser), screen for screen as Android TV.
Each sends a device that belongs to the other there, with the same #/… (index.html).

The texts come from the Android app (tv/app/src/main/res/values*/strings.xml), so both speak
alike; strings.web.json adds the few the web needs on its own.

    python3 web/build.py          the public versions: docs/install/web/ and docs/install/tv/
    python3 web/build.py --test   the test channel: docs/install/web-test/ and docs/install/tv-test/,
                                  marked TEST and kept out of search engines
    python3 web/build.py --app web [--test]   only one of the two

Every web change goes first to the test channel; /web/ and /tv/ are built again only for a public version,
when the user has said yes (CLAUDE.md, Versions).
"""
import sys
import hashlib
import json
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rtl_css  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs" / "site"))
import theme  # noqa: E402  the site's dark and light themes, /web's too (the user, 20 Dec 2026); /tv stays dark
import sitebar  # noqa: E402  the site's bar, also at the top of /web (the user's option A, 11 Dec 2026)

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "web"
TEST = "--test" in sys.argv[1:]
# --app web (or tv): build only that one, the other's folder left as it is (/web/ published before the
# TV screens are done, for instance).
_only = sys.argv[sys.argv.index("--app") + 1] if "--app" in sys.argv[1:-1] else None
APPS = (_only,) if _only in ("web", "tv") else ("web", "tv")
OUT = ROOT / "docs" / "install"  # each app in OUT/<app>[-test]
RES = ROOT / "tv" / "app" / "src" / "main" / "res"
# A language joins once the Android app has its texts (values-xx/strings.xml): the web takes most of them.
def res_folder(lang: str) -> str:
    """The Android folder of a language's texts: values-fr, values-pt-rBR, and values-b+zh+Hant for a script."""
    if lang == "en":
        return "values"
    if lang == "id":
        return "values-in"  # Android's own name for Indonesian (android, 24 Dec 2026); everywhere else the code is id
    return "values-b+" + lang.replace("-", "+") if len(lang.split("-")[-1]) == 4 else "values-" + lang.replace("-", "-r")


# On the test channel only (--test) until the user says yes to it in public: Traditional Chinese (scope, 20 Dec 2026:
# « ce oui vaut test seulement »). To open it: empty PENDING.
PENDING = set()  # Indonesian opened on 26 Dec 2026 (the user, 26 Dec 2026: « site web, /match, /web et /tv en indonésien aujourd'hui »)
LANGS = [l for l in ["en", "fr", "de", "es", "it", "pt", "pt-BR", "nl", "tr", "el", "ja", "th", "vi", "ar", "zh-Hant", "id"]
         if (RES / res_folder(l) / "strings.xml").exists() and (TEST or l not in PENDING)]

# The Android texts the web uses.
KEYS = """
back games best_for_you fav_length leagues loading no_highlights not_in
order_title phone_leagues_h
retry settings tab_all tab_short tab_extended tab_condensed your_leagues next
versions_n fmt_short fmt_extended fmt_condensed today yesterday just_now
hours_ago days_ago player_other_version player_other_version_named player_other_version_same nowhere available_in latam intl len_short len_extended
len_condensed what_short what_extended what_condensed sport_football sport_basketball sport_rugby
feed_error tab_about player_loading
vpn_title vpn_headline vpn_per_month vpn_long_plan vpn_devices vpn_unlimited vpn_countries vpn_refund
vpn_free_limited vpn_affiliate vpn_official vpn_checked vpn_none vpn_speed vpn_apps vpn_on_where
vpn_on_more vpn_on_back perk_unblock perk_devices perk_simple perk_privacy perk_cheap
round_md round_week round_week_of stage_league_stage stage_playoffs stage_last_16 stage_quarter_finals
stage_semi_finals stage_final stage_play_in stage_first_round stage_conf_semis stage_conf_finals stage_finals
clubs clubs_all clubs_none clubs_count clubs_empty vpn_state_on vpn_state_off vpn_change_country
region_europe region_americas region_middle_east region_asia region_world sport_all sport_none
presets_t presets_h preset_essential preset_essential_h preset_scout preset_scout_h preset_all preset_all_h
preset_custom preset_custom_h preset_home preset_count group_big5
sport_tennis league_ao draw_ms draw_ws tennis_round_last_128 tennis_round_last_64 tennis_round_last_32
tennis_round_last_16 tennis_round_quarter_finals tennis_round_semi_finals tennis_round_final fmt_hl_short fmt_hl_long
stage_last_64 stage_last_32 stage_preliminary stage_round_n stage_round_1
sport_mma fmt_full mma_night w_atomweight w_strawweight w_flyweight w_bantamweight w_featherweight w_lightweight
w_welterweight w_middleweight w_light_heavyweight w_heavyweight w_catchweight
reset_title reset_h reset_btn reset_confirm_t reset_confirm_h cancel only_here only_here_off only_here_on hidden_here hidden_here_action
opens_youtube switch_to_intl switch_to_local blocked_only tab_news latest all_leagues best_channels
tab_leagues tab_highlights tab_vpn changes_apply leagues_h order_h order_moving fav_length_h version
match_versions official posted available_here player_fallback player_opening
sources_h no_channel_in available_langs mostly first_to_post after_first games_of
up_next up_next_in up_next_keys
player_speed player_versions_title
player_keys player_keys_paused player_keys_pill player_keys_list player_keys_versions player_slow player_slow_leaves player_stutter_leaves
end_done end_same_day end_most_watched_h end_keys end_not_to_miss end_all_today end_replay
switch_mine switch_all switch_mine_h switch_all_h country_from country_via country_what country_more country_pick_vpn not_in_place not_in_code not_here hidden_locked views views_millions available_only
home_more_t home_rest
spoilers spoilers_h show_everything show_everything_h spoiler_free spoiler_free_h tab_player
lang_t app_lang app_lang_auto vid_lang vid_lang_app
welcome_ready add_leagues more_leagues_n welcome_ok
versions_elsewhere country_line country_auto change setting_value see_other_country
group_north_america sport_hockey sport_american_football stage_wild_card stage_divisional stage_conference stage_super_bowl
""".split()


def android_text(s: str) -> str:
    """Android escapes (\\' \\" \\n) undone; %1$s and %1$d become {1}."""
    s = re.sub(r"\\(['\"@?])", r"\1", s).replace("\\n", "\n")
    s = re.sub(r"%(\d)\$[sd]", r"{\1}", s)
    return re.sub(r"%[sd]", "{1}", s)  # a plural's bare %d (welcome_ready)


def strings(lang: str) -> dict:
    folder = RES / res_folder(lang)
    found = {}
    for e in ET.parse(folder / "strings.xml").getroot():
        name = e.get("name")
        if name not in KEYS:
            continue
        if e.tag == "string":
            found[name] = android_text("".join(e.itertext()))
        elif e.tag == "plurals":
            found[name] = {i.get("quantity"): android_text(i.text or "") for i in e}
    return found


def french_spaces(v):
    """A no-break space before ; : ! ? » and after « (French), so a line never starts with one."""
    if isinstance(v, dict):
        return {k: french_spaces(x) for k, x in v.items()}
    v = re.sub(r" ([;:!?»])", "\u00a0\\1", v)
    return v.replace("« ", "«\u00a0")


def build() -> None:
    for app in APPS:
        build_app(app)


RTL = {"ar", "he", "fa", "ur"}


def app_css() -> str:
    """app.css, and its right-to-left mirror once a language written right to left is built (rtl_css.py)."""
    css = (SRC / "app.css").read_text(encoding="utf-8")
    if RTL & set(LANGS):
        css += "\n/* Right to left: made by web/rtl_css.py from the rules above. */\n" + rtl_css.mirror(css)
    return css


def site_bar_data() -> str:
    """The site bar's words in every language, its languages' names and those with match pages: /web draws the
    same bar as the site (sitebar.py), in the app's language, and changes that language from its menu."""
    data = {"T": sitebar.T, "names": sitebar.NAMES, "first_non_latin": sitebar.FIRST_NON_LATIN,
            "match_langs": sorted(sitebar.MATCH_LANGS), "rtl": sorted(sitebar.RTL), "vpn_from": sitebar.VPN_FROM,
            "theme": {"T": theme.T, "icons": theme.MOON + theme.SUN, "key": theme.KEY, "bg": [theme.DARK["bg"], theme.LIGHT["bg"]]}}
    return "window.RALENTI_SITEBAR = " + json.dumps(data, ensure_ascii=False, sort_keys=True) + ";\n"


def tv_theme_css() -> str:
    """/tv stays dark and has no bar, but app.css reads the theme's variables (--ink, --accent-ink…) since the light
    theme: without them its texts fell back to the browser's black (20 to 22 Dec 2026)."""
    return "\n/* The dark theme's variables (docs/site/theme.py): /tv has no other. */\n:root { " + " ".join(
        "--%s: %s;" % kv for kv in theme.DARK.items()) + " }\n"


def site_bar_css() -> str:
    """The bar's own rules (they carry their right-to-left mirror)."""
    return "\n/* The site's bar (docs/site/sitebar.py), at the top of /web. */\n" + theme.VARS + sitebar.CSS + theme.CSS + sitebar._mirror(sitebar.CSS)


def build_app(app: str) -> None:
    out = OUT / (app + ("-test" if TEST else ""))
    other = ("tv" if app == "web" else "web") + ("-test" if TEST else "")
    # The Android app's version (tv/app/build.gradle.kts): the web app shows it under Settings › About.
    gradle = (ROOT / "tv" / "app" / "build.gradle.kts").read_text(encoding="utf-8")
    version = re.search(r'versionName = "([0-9A-Za-z.+-]+)"', gradle).group(1)
    # A test version on main (0.24.0-test.1) is not for /web and /tv: the public build keeps the public number it
    # shows now, until Android's version is public too (android t1q, 14 Dec 2026).
    if not TEST and "-test" in version:
        built = out / "index.html"
        shown = re.search(r'RALENTI_VERSION = "([0-9.]+)"', built.read_text(encoding="utf-8")) if built.exists() else None
        if not shown:
            sys.exit(f"{app}: Android is at {version}, and no public version to keep in {built}")
        print(f"{app}: Android is at {version}; keeping the public {shown.group(1)}", file=sys.stderr)
        version = shown.group(1)
    web_only = json.loads((SRC / "strings.web.json").read_text(encoding="utf-8"))
    # Android's copy once it is on main (tv/app/src/main/assets), else the web's.
    ci = ROOT / "tv" / "app" / "src" / "main" / "assets" / "country_in.json"
    country_in = json.loads((SRC / "country_in.json").read_text(encoding="utf-8"))
    if ci.exists():  # Android's languages from its copy, a language it lacks yet (Arabic before 0.19) from the web's
        country_in.update(json.loads(ci.read_text(encoding="utf-8")))
    table = {}
    for lang in LANGS:
        s = strings(lang)
        missing = [k for k in KEYS if k not in s]
        if missing and lang == "en":
            raise SystemExit(f"strings.xml lacks {missing}")
        s.update(web_only[lang])
        if lang == "fr":
            s = {k: {f: french_spaces(w) for f, w in v.items()} if isinstance(v, dict) else french_spaces(v) for k, v in s.items()}
        # « en France », « aux États-Unis »…: the country's "in" form, for « Indisponible en France ».
        s["_in"] = country_in.get(lang, {})
        table[lang] = s
    keys = set(web_only["en"])
    for lang in web_only:
        if set(web_only[lang]) != keys:
            raise SystemExit(f"strings.web.json: {lang} differs from en: {set(web_only[lang]) ^ keys}")

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    files = {
        "strings.js": "window.RALENTI_STRINGS = " + json.dumps(table, ensure_ascii=False, sort_keys=True) + ";\n"
        + (site_bar_data() if app == "web" else ""),
        "app.css": app_css() + (site_bar_css() if app == "web" else tv_theme_css()),
        "app.js": (SRC / "app.js").read_text(encoding="utf-8"),
    }
    # Each file's own hash in its address: a new version is never served from a stale cache.
    stamp = {name: hashlib.sha256(text.encode()).hexdigest()[:10] for name, text in files.items()}
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")
    # Added to an iPhone's home screen or installed from a browser: an icon and a window of its own.
    # The app icon on the brand background (web/icon.png, made from assets/icon.svg).
    shutil.copyfile(ROOT / "web" / "icon.png", out / "ralenti-icon.png")
    # The VPN logos, the same as in the Android app.
    (out / "vpn").mkdir(exist_ok=True)
    for logo in sorted((RES / "drawable-nodpi").glob("vpn_*.png")):
        shutil.copyfile(logo, out / "vpn" / logo.name.removeprefix("vpn_"))
    # Flags as small pictures: Windows and older TVs don't draw emoji flags (flag-icons, MIT).
    shutil.copytree(SRC / "flags", out / "flags")
    (out / "icon.png").unlink(missing_ok=True)
    (out / "manifest.webmanifest").write_text(json.dumps({
        "name": "Ralenti", "short_name": "Ralenti", "start_url": "./", "scope": "./",
        "display": "standalone", "background_color": "#0A1610", "theme_color": "#0A1610",
        "icons": [{"src": "ralenti-icon.png", "sizes": "512x512", "type": "image/png", "purpose": "any"}],
    }, indent=1), encoding="utf-8")
    html = (SRC / "index.html").read_text(encoding="utf-8")
    # Without JavaScript the page can't tell the visitor's language: the sentence in each, English first.
    from html import escape
    html = html.replace("@NOSCRIPT@", '<div style="padding:2rem;line-height:1.5">' + "".join(
        f'<p lang="{l}"{" dir=rtl" if l in RTL else ""} style="margin:0 0 .6rem">{escape(table[l]["web_noscript"])}</p>'
        for l in ["en"] + [x for x in LANGS if x != "en"]) + "</div>")
    html = html.replace("@VERSION@", version).replace("@APP@", app).replace("@OTHER@", other).replace("@SELF@", out.name)
    for name, h in stamp.items():
        html = html.replace(f'"{name}"', f'"{name}?v={h}"')
    if app == "web":  # the theme before the first paint; /tv has no such script and stays dark
        html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + theme.HEAD, 1)
    if TEST:
        html = html.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
        html = html.replace("</head>", "<script>window.RALENTI_TEST = true;</script>\n</head>", 1)
        html = html.replace("</body>", '<div style="position:fixed;left:0;bottom:0;z-index:99;padding:2px 8px;'
                            'background:#ff3b30;color:#fff;font:700 12px sans-serif;pointer-events:none">TEST</div>\n</body>', 1)
    (out / "index.html").write_text(html, encoding="utf-8")
    for p in sorted(out.iterdir()):
        print(p.relative_to(ROOT))


if __name__ == "__main__":
    build()
