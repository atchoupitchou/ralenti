"""The site's two themes, dark and light (the user, 20 Dec 2026: « une version claire du site », then « confie L3 à
web »; UX's mock-up ux/maquettes/theme-clair, « Retenu : L3 »). One source for the install site, the VPN pages, /web
and the match pages (matches.py, android):

    theme.HEAD          the inline <script> for <head>, before the styles: sets data-theme on <html> before the
                        first paint (no flash), from the visitor's choice, else from the device's own theme
    theme.VARS          the colour variables, dark then light; sitebar.CSS carries them, so every page with the bar
                        has them
    theme.button(lang)  the round moon / sun button; sitebar.site_bar() places it left of the language

The contract: <html data-theme="light" | "dark">; the choice in localStorage under « ralenti-theme » (light, dark;
absent: the device's theme, no third position). A page without HEAD stays dark. /tv and Android TV stay dark.

Variables: --bg, --panel (cards), --panel2 (chips, fields), --line, --ink (text), --muted, --accent (as a ground,
the same in both themes, --on-accent on it), --accent-ink (the accent as text), --accent-line (the accent as a
stroke), --card-line (a card's hairline: none in the dark, 1 px in the light, never a shadow); and a few smaller
ones: --ink2 (a quieter text), --chip-line, --btn-hover, --shade (a menu's shadow), --err.
What keeps its own colours in both themes: league and club badges, flags, thumbnails and the duration on them, the
YouTube player, the app's screenshots.
"""
from html import escape

KEY = "ralenti-theme"

HEAD = ("<script>(function(){var t=null;try{t=localStorage.getItem(\"" + KEY + "\")}catch(e){}"
        "if(t!==\"light\"&&t!==\"dark\")t=window.matchMedia&&matchMedia(\"(prefers-color-scheme: light)\").matches?\"light\":\"dark\";"
        "document.documentElement.setAttribute(\"data-theme\",t)})()</script>")

DARK = {"bg": "#0A1610", "panel": "#15221B", "panel2": "#1C2C23", "line": "#26362D", "ink": "#fff", "muted": "#A7B3AC",
        "accent": "#B6F000", "on-accent": "#0A1610", "accent-ink": "#B6F000", "accent-line": "#B6F000", "card-line": "transparent", "shade": "rgba(0,0,0,.5)",
        "ink2": "#e6ece8", "chip-line": "#3A5245", "btn-hover": "#fff", "err": "#FFB4A8"}
LIGHT = {"bg": "#FCFEFA", "panel": "#F7F9F5", "panel2": "#ECF0E9", "line": "#E4E8E0", "ink": "#0E1A14", "muted": "#55635B",
         "accent": "#B6F000", "on-accent": "#0A1610", "accent-ink": "#4A6B00", "accent-line": "#8DB600", "card-line": "#E4E8E0", "shade": "rgba(14,26,20,.12)",
         "ink2": "#26332C", "chip-line": "#D3DBD0", "btn-hover": "#C6F432", "err": "#B3261E"}


def _decl(colours: dict) -> str:
    return " ".join("--%s: %s;" % kv for kv in colours.items())


VARS = """
  /* The two themes (theme.py). html[data-theme] wins over a page's own :root. */
  :root { color-scheme: dark; %s }
  html[data-theme="light"] { color-scheme: light; %s }
""" % (_decl(DARK), _decl(LIGHT))

# « Switch to the light theme », « Switch to the dark theme »: the button's name for a screen reader, and its tooltip.
T = {
    "fr": ("Passer au thème clair", "Passer au thème sombre"), "en": ("Switch to the light theme", "Switch to the dark theme"),
    "de": ("Zum hellen Design wechseln", "Zum dunklen Design wechseln"), "es": ("Cambiar al tema claro", "Cambiar al tema oscuro"),
    "it": ("Passa al tema chiaro", "Passa al tema scuro"), "pt": ("Mudar para o tema claro", "Mudar para o tema escuro"),
    "pt-BR": ("Mudar para o tema claro", "Mudar para o tema escuro"), "nl": ("Naar het lichte thema", "Naar het donkere thema"),
    "tr": ("Açık temaya geç", "Koyu temaya geç"), "el": ("Αλλαγή σε φωτεινό θέμα", "Αλλαγή σε σκούρο θέμα"),
    "ja": ("ライトテーマに切り替える", "ダークテーマに切り替える"), "th": ("เปลี่ยนเป็นธีมสว่าง", "เปลี่ยนเป็นธีมมืด"),
    "vi": ("Chuyển sang giao diện sáng", "Chuyển sang giao diện tối"), "ar": ("التبديل إلى المظهر الفاتح", "التبديل إلى المظهر الداكن"),
    "zh-Hant": ("切換為淺色主題", "切換為深色主題"),
    "id": ("Ganti ke tema terang", "Ganti ke tema gelap"),
}

# The moon in the light theme (it leads to the dark), the sun in the dark one: both drawn, CSS shows one.
MOON = '<svg class="th-moon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M20.4 14.6A8.5 8.5 0 0 1 9.4 3.6a.75.75 0 0 0-.98-.92A10 10 0 1 0 21.3 15.6a.75.75 0 0 0-.9-1z"/></svg>'
SUN = ('<svg class="th-sun" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
       '<circle cx="12" cy="12" r="4.2" fill="currentColor" stroke="none"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.5 1.5M17.2 17.2l1.5 1.5M5.3 18.7l1.5-1.5M17.2 6.8l1.5-1.5"/></g></svg>')


def button(lang: str) -> str:
    """The round button: one touch switches, keeps the choice on the device, and renames the button."""
    to_light, to_dark = T.get(lang, T["en"])
    return (f'<button type="button" class="th-btn" data-light="{escape(to_light)}" data-dark="{escape(to_dark)}" aria-label="{escape(to_light)}" '
            f'title="{escape(to_light)}" onclick="ralentiTheme(this)">{MOON}{SUN}</button>')


# With the bar's script: names every button for the theme in place, and switches.
JS = """
function ralentiThemeName() {
  var light = document.documentElement.getAttribute("data-theme") === "light";
  var m = document.querySelector('meta[name="theme-color"]'); if (m) m.content = light ? "%s" : "%s";  // the browser's own bar
  [].forEach.call(document.querySelectorAll(".th-btn"), function (b) {
    var s = b.getAttribute(light ? "data-dark" : "data-light"); b.setAttribute("aria-label", s); b.title = s;
  });
}
function ralentiTheme() {
  var to = document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", to);
  try { localStorage.setItem("%s", to); } catch (e) { /* private mode: the choice lasts the page */ }
  ralentiThemeName();
}
ralentiThemeName();
""" % (LIGHT["bg"], DARK["bg"], KEY)

CSS = """
  .th-btn { flex: none; width: 2.75rem; height: 2.75rem; display: grid; place-items: center; padding: 0; border-radius: 999px; cursor: pointer;
    background: none; border: 1px solid var(--line); color: var(--ink); font: inherit; }
  .th-btn:hover { background: var(--panel2); }
  .th-btn:focus-visible { outline: 2px solid var(--accent-line); outline-offset: 2px; }
  .th-btn .th-moon, html[data-theme="light"] .th-btn .th-sun { display: none; }
  html[data-theme="light"] .th-btn .th-moon { display: block; }
"""
