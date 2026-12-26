"""The bar at the top of every page of ralenti.app (the user's choice A, 10 Dec 2026): the logo (home), « Explorer »
(/match/), « Sur ma télé » (the home's install section), « Ralenti & VPN » (the language's vpn/), then the language
by its name and the button « Regarder » (/web/). On a phone: the logo, the language's code and a ☰ menu with the rest.
The labels are the user's (11 Dec 2026): « plus explicite », and « explorer / regarder, car l'implicite est explorer
(le catalogue) / regarder (tout de suite) »; then for vpn/ (12 Dec 2026) « Ralenti & VPN », the same in every
language: « Vidéo bloquée ? » « crée du doute, parle déjà d'un problème », and a VPN provider's name may take its place.

One source for the install site (build.py, vpn.py, the legal pages) and the match pages (matches.py):

    html, css = site_bar(lang, up)              # up: from the page to the site's root, "", "../", "/"…
    html, css = site_bar(lang, up, pages={...}) # pages: {lang: href} of this page in each language (default: the homes)

The css goes once in the page's <style>; the html (header and its small script) right after <body>. Both menus are
<details>, so they open without JavaScript and with the keyboard; the script adds Escape, the arrows, a click
elsewhere, and the line « This site is also in English · Switch » when the browser's language differs from the page's.
Right to left (Arabic), the bar turns round with the page's mirror (web/rtl_css.py).
"""
import json
import os
from html import escape

import theme

# The site's languages by their own names, in the app's order: Latin scripts first, then the others.
NAMES = [("id", "Bahasa Indonesia"), ("de", "Deutsch"), ("en", "English"), ("es", "Español"), ("fr", "Français"), ("it", "Italiano"),
         ("nl", "Nederlands"), ("pt", "Português (Portugal)"), ("pt-BR", "Português (Brasil)"), ("vi", "Tiếng Việt"),
         ("tr", "Türkçe"), ("el", "Ελληνικά"), ("ar", "العربية"), ("th", "ไทย"), ("ja", "日本語"), ("zh-Hant", "繁體中文")]
# In the tables, its pages not online yet: left out of the language menu until then (a caller's own pages decide otherwise).
PENDING = set() if os.environ.get("RALENTI_PENDING") else {"id"}  # the same switch as build.LANGS; Indonesian waits for
# the grouped send of January 2027 and the user's yes (scope, 24 Dec 2026)
# A language without its own VPN pages reads another's (Indonesian: the English ones; scope, 24 Dec 2026: « pas de
# traduction VPN au début »).
VPN_FROM = {"id": "en"}
FIRST_NON_LATIN = "el"

# explore (/match/), on my TV (install), watch (/web/), language (label), menu (label), « This site is also in … »,
# « Switch », « Ralenti & VPN » (vpn/).
T = {
    "fr": ("Explorer", "Sur ma télé", "Regarder", "Langue", "Menu", "Ce site existe aussi en français", "Y aller", "Ralenti & VPN"),
    "en": ("Explore", "On my TV", "Watch", "Language", "Menu", "This site is also in English", "Switch", "Ralenti & VPN"),
    "de": ("Entdecken", "Auf meinem TV", "Ansehen", "Sprache", "Menü", "Diese Seite gibt es auch auf Deutsch", "Wechseln", "Ralenti & VPN"),
    "es": ("Explorar", "En mi tele", "Ver", "Idioma", "Menú", "Este sitio también está en español", "Cambiar", "Ralenti & VPN"),
    "it": ("Esplora", "Sulla mia TV", "Guarda", "Lingua", "Menu", "Questo sito è anche in italiano", "Passa", "Ralenti & VPN"),
    "pt": ("Explorar", "Na minha TV", "Ver", "Língua", "Menu", "Este site também está em português de Portugal", "Mudar", "Ralenti & VPN"),
    "pt-BR": ("Explorar", "Na minha TV", "Assistir", "Idioma", "Menu", "Este site também está em português do Brasil", "Mudar", "Ralenti & VPN"),
    "nl": ("Ontdekken", "Op mijn tv", "Kijken", "Taal", "Menu", "Deze site is er ook in het Nederlands", "Wisselen", "Ralenti & VPN"),
    "tr": ("Keşfet", "Televizyonumda", "İzle", "Dil", "Menü", "Bu site Türkçe olarak da var", "Geç", "Ralenti & VPN"),
    "el": ("Εξερεύνησε", "Στην τηλεόραση", "Δες", "Γλώσσα", "Μενού", "Ο ιστότοπος υπάρχει και στα ελληνικά", "Αλλαγή", "Ralenti & VPN"),
    "ar": ("استكشف", "على تلفازي", "شاهد", "اللغة", "القائمة", "هذا الموقع متاح أيضًا بالعربية", "انتقل", "Ralenti & VPN"),
    "th": ("สำรวจ", "บนทีวีของฉัน", "ดูเลย", "ภาษา", "เมนู", "เว็บไซต์นี้มีภาษาไทยด้วย", "เปลี่ยน", "Ralenti & VPN"),
    "ja": ("さがす", "テレビで使う", "今すぐ見る", "言語", "メニュー", "このサイトは日本語でもご覧いただけます", "切り替える", "Ralenti & VPN"),
    "zh-Hant": ("探索", "在我的電視上", "觀看", "語言", "選單", "本站也有繁體中文版", "切換", "Ralenti & VPN"),
    "vi": ("Khám phá", "Trên TV của tôi", "Xem", "Ngôn ngữ", "Menu", "Trang này cũng có bằng tiếng Việt", "Chuyển", "Ralenti & VPN"),
    "id": ("Jelajahi", "Di TV saya", "Tonton", "Bahasa", "Menu", "Situs ini juga tersedia dalam bahasa Indonesia", "Ganti", "Ralenti & VPN"),
}
RTL = {"ar"}


def _mirror(css: str) -> str:
    """The same rules turned round under html[dir=rtl] (web/rtl_css.py)."""
    import sys
    from pathlib import Path
    web = str(Path(__file__).resolve().parents[2] / "web")
    if web not in sys.path:
        sys.path.insert(0, web)
    import rtl_css
    return rtl_css.mirror(css)


def code(lang: str) -> str:
    """The short form on a phone: FR, EN… and PT-BR; Traditional Chinese by its usual short name, 繁中 (android saw « ZH-HANT »)."""
    return {"zh-Hant": "繁中"}.get(lang, lang.upper())


def home(lang: str) -> str:
    """The language's home, from the site's root (French at the root)."""
    return "" if lang == "fr" else lang.lower() + "/"


# The languages that have their own match pages (matches.py): there, « Explorer » leads to <lang>/match/, elsewhere to
# the French ones at /match/. Add a language once its pages are online.
# zh-Hant: its match pages are written and held back (matches.ZH_HANT_PAGES); no page in zh-Hant is built without them.
MATCH_LANGS = {"fr", "en", "es", "pt", "pt-BR", "de", "it", "nl", "tr", "ja", "th", "vi", "el", "ar", "zh-Hant", "id"}


def site_bar(lang: str, up: str, pages: dict = None, split: bool = False, current: str = None) -> tuple:
    """(html, css) of the bar for a page in lang; up leads from the page to the site's root, the script inline.
    split=True: (html, css, js), the js the same for every page and language, for a shared file loaded with defer
    (the match pages: 4.6 KB less on each). It reads the page's language from data-lang and the pages in the other
    languages from the language menu's links. current: "explore" (the match pages) or "watch" (/web), that link
    marked aria-current="page" and shown as where you are (the user, 11 Dec 2026)."""
    pages = pages if pages is not None else {l: up + home(l) for l, _ in NAMES if l not in PENDING or l == lang}
    m, i, o, lab, menu, _, _, v = T[lang]
    here = ' aria-current="page"'
    ex, wa = (here if current == "explore" else ""), (here if current == "watch" else "")
    links = (f'<a href="{up}{home(lang) if lang in MATCH_LANGS else ""}match/"{ex}>{escape(m)}</a>'
             f'<a href="{up}{home(lang)}#installer">{escape(i)}</a>'
             f'<a href="{up}{home(VPN_FROM.get(lang, lang))}vpn/">{escape(v)}</a>')
    items = []
    for l, name in NAMES:
        if l not in pages:
            continue
        cur = ' aria-current="page"' if l == lang else ""
        sep = ' class="sb-sep"' if l == FIRST_NON_LATIN else ""
        d = ' dir="rtl"' if l in RTL else ""
        items.append(f'<li{sep}><a href="{escape(pages[l])}" hreflang="{l}" lang="{l}"{cur}><span{d}>{escape(name)}</span></a></li>')
    name = dict(NAMES)[lang]
    hints = {l: T[l][5:7] for l in pages if l != lang}
    html = f"""<header class="sb" data-lang="{lang}">
  <div class="sb-row">
    <a class="sb-brand" href="{up}{home(lang)}" dir="ltr"><img src="{up}assets/logo.svg" alt="" width="70" height="63"><span lang="en" translate="no">Ralenti</span></a>
    <nav class="sb-links" aria-label="Ralenti">{links}</nav>
    <div class="sb-end">
      {theme.button(lang)}
      <details class="sb-lang">
        <summary aria-label="{escape(lab)}: {escape(name)}"><span class="sb-long">{escape(name)}</span><span class="sb-short">{code(lang)}</span></summary>
        <ul class="sb-menu">{"".join(items)}</ul>
      </details>
      <a class="sb-open" href="{up}web/"{wa}>{escape(o)}</a>
      <details class="sb-more">
        <summary aria-label="{escape(menu)}"><svg width="20" height="14" viewBox="0 0 20 14" aria-hidden="true"><path d="M1 1h18M1 7h18M1 13h18" stroke="currentColor" stroke-width="2"/></svg></summary>
        <div class="sb-panel">{links}<a class="sb-open-m" href="{up}web/"{wa}>{escape(o)}</a></div>
      </details>
    </div>
  </div>
</header>
"""
    css = theme.VARS + CSS + theme.CSS + _mirror(CSS)
    if split:
        return html, css, script(HINTS)
    return html + f"<script>{script(hints)}</script>\n", css


# The browser-language line's texts for every language online, for the shared script: a held-back language (PENDING)
# stays out, or the script changes and every match page is rewritten for nothing (forge's measure, 26 Dec 2026).
HINTS = {l: T[l][5:7] for l, _ in NAMES if l not in PENDING}


def script(hints: dict) -> str:
    """The bar's script; hints: {lang: (line, switch)} of the languages it may offer."""
    return SCRIPT.replace("$hints", json.dumps(hints, ensure_ascii=False)) + theme.JS


SCRIPT = """
(function () {
  var bar = document.querySelector("header.sb");
  if (!bar) return;
  var all = bar.querySelectorAll("details"), lang = bar.getAttribute("data-lang");
  // A link to an anchor lands below the bar, whatever its height (one line or two).
  function pad() { document.documentElement.style.scrollPaddingTop = (bar.offsetHeight + 16) + "px"; }
  pad(); window.addEventListener("resize", pad);
  function close(d, focus) { if (d.open) { d.open = false; if (focus) d.querySelector("summary").focus(); } }
  [].forEach.call(all, function (d) {
    d.addEventListener("toggle", function () {
      if (!d.open) return;
      [].forEach.call(all, function (o) { if (o !== d) o.open = false; });
      var cur = d.querySelector("[aria-current]");
      if (cur && d.matches(":focus-within")) cur.focus();
    });
    d.addEventListener("keydown", function (e) {
      var items = [].slice.call(d.querySelectorAll(".sb-menu a, .sb-panel a")), at = items.indexOf(document.activeElement);
      if (e.key === "Escape") { close(d, true); e.preventDefault(); }
      else if (d.open && (e.key === "ArrowDown" || e.key === "ArrowUp" || e.key === "Home" || e.key === "End")) {
        var next = e.key === "Home" ? 0 : e.key === "End" ? items.length - 1
          : at < 0 ? (e.key === "ArrowDown" ? 0 : items.length - 1) : (at + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
        items[next].focus(); e.preventDefault();
      }
    });
  });
  document.addEventListener("click", function (e) { [].forEach.call(all, function (d) { if (!d.contains(e.target)) d.open = false; }); });
  // A language picked here is kept: the root sends there next time.
  [].forEach.call(bar.querySelectorAll(".sb-menu a"), function (a) {
    a.addEventListener("click", function () { try { localStorage.setItem("lang", a.hreflang); } catch (e) {} });
  });
  // The browser speaks another of the site's languages: one quiet line offers it, until a choice is made.
  // This page in the site's other languages: the language menu's links.
  var pages = {}, hints = $hints, pick;
  [].forEach.call(bar.querySelectorAll(".sb-menu a[hreflang]"), function (a) { pages[a.getAttribute("hreflang")] = a.getAttribute("href"); });
  try { pick = localStorage.getItem("lang"); } catch (e) {}
  if (pick) return;
  var want = (navigator.languages || [navigator.language || ""]).map(function (l) {
    return /^pt-br/i.test(l) ? "pt-BR" : /^zh-(hant|tw|hk|mo)/i.test(l) ? "zh-Hant" : String(l).slice(0, 2).toLowerCase(); }).filter(function (l) { return l in pages || l === lang; })[0];
  if (!want || want === lang || !hints[want]) return;
  var line = document.createElement("div"), go = document.createElement("a"), no = document.createElement("button");
  line.className = "sb-hint"; line.lang = want; if (want === "ar") line.dir = "rtl";
  line.appendChild(document.createTextNode(hints[want][0] + " · "));
  go.href = pages[want]; go.hreflang = want; go.textContent = hints[want][1];
  go.addEventListener("click", function () { try { localStorage.setItem("lang", want); } catch (e) {} });
  no.type = "button"; no.setAttribute("aria-label", "×"); no.textContent = "×";
  no.addEventListener("click", function () { try { localStorage.setItem("lang", lang); } catch (e) {} line.remove(); });
  line.appendChild(go); line.appendChild(no);
  bar.insertBefore(line, bar.firstChild); pad();
  no.addEventListener("click", pad);
})();
"""

CSS = """
  /* The site's bar (sitebar.py). */
  /* A solid ground over its whole height, language line included: nothing shows through when the page scrolls (UX). */
  .sb { position: sticky; top: 0; z-index: 10; background: var(--bg); border-bottom: 1px solid var(--line);
    padding-top: env(safe-area-inset-top); font-family: Barlow, system-ui, sans-serif;
    /* Its own measures, the install site's (the colours are theme.py's, on every page), so it is the same bar on every page whatever the page defines
       (the news page had no --gutter and 17 px text: the logo sat 20 px off, UX). */
    --gutter: clamp(1.1rem, .6rem + 2.5vw, 2.5rem);
    font-size: clamp(1rem, .94rem + .3vw, 1.125rem); line-height: 1.6; }
  /* Its own keyboard outline, the site's: /web clears every outline (:focus) and the bar's links showed nothing (UX, 20 Dec 2026). */
  .sb :is(a, summary, button):focus-visible { outline: 3px solid var(--accent-line); outline-offset: 3px; }
  .sb-row { max-width: 74rem; margin: 0 auto; box-sizing: border-box; min-height: 4.2rem; display: flex; align-items: center; gap: .6rem 1.5rem;
    padding: .55rem max(var(--gutter, 1.25rem), env(safe-area-inset-right)) .55rem max(var(--gutter, 1.25rem), env(safe-area-inset-left)); }
  /* The logo (12 Dec 2026, ux/logo/README.md): its feet on the letters' baseline, as tall as the capitals (0.8 of Big
     Shoulders' size), 0.22 of the size before the R; left of the word in every language. */
  .sb-brand { --wm: clamp(1.7rem, 1.3rem + 1.4vw, 2.2rem); display: flex; align-items: baseline; gap: calc(var(--wm) * .22); min-height: 2.75rem;
    color: var(--ink); text-decoration: none; flex: none; }
  .sb-brand img { height: calc(var(--wm) * .8); width: auto; }
  .sb-brand span { font-family: "Big Shoulders", Impact, sans-serif; font-weight: 800; font-size: var(--wm); text-transform: uppercase; line-height: 1; }
  .sb-links { display: flex; gap: .2rem; flex: 1; }
  .sb-links a, .sb-panel a { color: var(--ink); text-decoration: none; font-weight: 500; font-size: 1.05rem; padding: 0 .85rem; min-height: 2.75rem; display: inline-flex; align-items: center; border-radius: 999px; white-space: nowrap; }
  .sb-end { display: flex; align-items: center; gap: .75rem; margin-left: auto; }
  .sb details { position: relative; }
  .sb summary { list-style: none; cursor: pointer; font-family: inherit; display: inline-flex; align-items: center; gap: .5rem; min-height: 2.75rem; box-sizing: border-box;
    color: var(--ink); border: 1px solid var(--line); border-radius: 999px; padding: 0 1.1rem; font-weight: 600; font-size: 1rem; }
  .sb summary::-webkit-details-marker { display: none; }
  .sb-lang summary::after { content: ""; width: .4rem; height: .4rem; border-right: 2px solid currentColor; border-bottom: 2px solid currentColor; transform: translateY(-.12rem) rotate(45deg); }
  .sb-lang[open] summary::after { transform: translateY(.1rem) rotate(-135deg); }
  .sb-short { display: none; }
  .sb-menu { position: absolute; right: 0; top: calc(100% + .45rem); z-index: 20; margin: 0; padding: .45rem; list-style: none; min-width: 15rem;
    background: var(--panel); border: 1px solid var(--line); border-radius: 14px; box-shadow: 0 18px 40px var(--shade, rgba(0,0,0,.5)); max-height: calc(100vh - 6rem); overflow: auto; }
  .sb-menu li.sb-sep { border-top: 1px solid var(--line); margin-top: .3rem; padding-top: .3rem; }
  .sb-menu a { display: flex; align-items: center; justify-content: space-between; gap: 1rem; min-height: 2.75rem; padding: 0 .8rem; border-radius: 8px; color: var(--ink); text-decoration: none; font-size: 1rem; }
  .sb-menu a[aria-current] { background: var(--accent); color: var(--on-accent); font-weight: 600; }
  .sb-menu a[aria-current]::after { content: "✓"; }
  .sb-open, .sb-open-m { display: inline-flex; align-items: center; min-height: 2.75rem; padding: 0 1.4rem; border-radius: 999px; background: var(--accent); color: var(--on-accent) !important; font-weight: 600; text-decoration: none; white-space: nowrap; }
  .sb-more { display: none; }
  .sb-more summary { width: 2.75rem; padding: 0; justify-content: center; background: var(--panel); border-color: transparent; }
  .sb-panel { position: absolute; right: 0; top: calc(100% + .45rem); z-index: 20; width: 15rem; display: flex; flex-direction: column; gap: .2rem; padding: .6rem;
    background: var(--panel); border: 1px solid var(--line); border-radius: 14px; box-shadow: 0 18px 40px var(--shade, rgba(0,0,0,.5)); }
  .sb-panel .sb-open-m { justify-content: center; margin-top: .4rem; }
  /* Where you are (the user: « Regarder » lit on /web, « Explorer » on the match pages): the text link on the panel's
     ground with a lime underline; the lime button keeps its colours inside a ring of the page's ground and lime. */
  .sb-links a[aria-current], .sb-panel a[aria-current]:not(.sb-open-m) { background: var(--panel); font-weight: 600;
    text-decoration: underline; text-decoration-color: var(--accent-line); text-decoration-thickness: 2px; text-underline-offset: .35em; }
  .sb-open[aria-current], .sb-open-m[aria-current] { box-shadow: 0 0 0 2px var(--bg), 0 0 0 4px var(--accent-line); }
  .sb-hint { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: .2rem .5rem; padding: .4rem 1rem; font-size: .92rem;
    color: var(--muted); border-bottom: 1px solid var(--line); }
  .sb-hint a { color: var(--accent-ink); font-weight: 600; display: inline-flex; align-items: center; min-height: 2.75rem; padding: 0 .3rem; }
  .sb-hint button { background: none; border: 0; color: var(--muted); font: inherit; font-size: 1.1rem; min-width: 2.75rem; min-height: 2.75rem; cursor: pointer; }
  @media (hover: hover) {
    .sb-links a:hover, .sb-panel a:not(.sb-open-m):hover, .sb-menu a:not([aria-current]):hover { background: var(--panel); }
    .sb summary:hover { border-color: var(--ink); }
    .sb-open:hover, .sb-open-m:hover { background: #fff; }
    html[data-theme="light"] :is(.sb-open, .sb-open-m):hover { background: #C6F432; }
  }
  /* Motion (the user, 12 Dec 2026: « oui pour tous sauf le logo »): the language menu and ☰ slide 6 px in 180 ms, the
     arrow turns; between the site's pages, the browser's own cross-fade where it has one (nothing elsewhere). */
  @view-transition { navigation: auto; }
  .sb details[open] > .sb-menu, .sb details[open] > .sb-panel { animation: sb-drop .18s cubic-bezier(.2, .7, .2, 1); }
  @keyframes sb-drop { from { opacity: 0; transform: translateY(-6px); } }
  .sb-lang summary::after { transition: transform .18s cubic-bezier(.2, .7, .2, 1); }
  .sb summary { transition: border-color .16s; }
  @media (prefers-reduced-motion: reduce) {
    @view-transition { navigation: none; }
    .sb details[open] > .sb-menu, .sb details[open] > .sb-panel { animation: none; }
    .sb-lang summary::after, .sb summary { transition: none; }
  }
  /* Just above the ☰ menu, the longer labels (« Δεν παίζει το βίντεο; », « Português (Portugal) ») need the room:
     the language shows its code already. */
  @media (max-width: 68rem) {
    .sb-long { display: none; }
    .sb-short { display: inline; }
  }
  /* Narrower: the links go into the ☰ menu, the language shows its code. */
  @media (max-width: 60rem) {
    .sb-links, .sb-open { display: none; }
    .sb-more { display: block; }
    .sb-long { display: none; }
    .sb-short { display: inline; }
    .sb-end { gap: .5rem; }
    .sb-lang summary { padding: 0 .9rem; }
  }
"""
