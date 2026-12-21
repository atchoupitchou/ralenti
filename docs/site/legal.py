"""The legal notice, privacy and about pages of ralenti.app (/mentions-legales/, /confidentialite/,
/a-propos/, and the same under each language's folder).

    python3 docs/site/legal.py OUT_DIR        # writes the drafts under OUT_DIR, to read them
    python3 docs/site/legal.py --publish [--anonymous]   # --anonymous: the notice without the name
    python3 docs/site/legal.py --publish      # writes them into docs/install (only once the
                                              # [brackets] are filled: it refuses otherwise)

The texts are perimetre/textes/legal.md (10 Dec 2026), in the 13 languages in legal_texts.py. A
[bracket] is left for the user to fill; a draft shows them, marked, with a banner and noindex.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vpn  # noqa: E402  (the same page frame as the VPN pages)
import legal_texts  # noqa: E402

ROOT = HERE.parent.parent
# How many languages Ralenti speaks, as the site lists them.
N_LANGS = len(vpn.LANGS)  # the languages the site and the app speak in public (Arabic with 0.19, on site-019)
# A private person, no address published (LCEN art. 6-III-2). Once affiliate links earn money,
# the publisher becomes professional and this needs a full identity.
EDITOR = "Antoine Nguyen"
# --anonymous: the same notice without the name (allowed while the publishing is not professional).
ANONYMOUS = "--anonymous" in sys.argv
MAIL = '<!--email_off--><a href="mailto:contact@ralenti.app">contact@ralenti.app</a><!--/email_off-->'  # Cloudflare's Email Obfuscation leaves it readable without JavaScript

# The day the texts last changed: the privacy page shows it. Move it when a text changes.
UPDATED = (2026, 12, 20)


def pages(lang):
    """slug -> (title, description, body) in lang."""
    t = {k: v for k, v in legal_texts.T[lang].items()}
    fill = lambda s: s.format(editor=EDITOR, mail=MAIL, n=N_LANGS,  # noqa: E731
                              tv='<a href="{up}tv/">ralenti.app/tv</a>', web='<a href="{up}web/">ralenti.app/web</a>', date=vpn.date_s(lang, *UPDATED))
    gh = "GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, " + t["usa"]
    cf = "Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, " + t["usa"]
    colon = "\u00a0: " if lang == "fr" else ("：" if lang == "ja" else ": ")
    legal = f"""<h1>{t['legal_title']}</h1>
<h2>{t['editor_h']}</h2>
<p>{fill(t['editor_anon'] if ANONYMOUS else t['editor'])}{'' if ANONYMOUS else '<br>' + chr(10) + fill(t['director'])}</p>
<h2>{t['host_h']}</h2>
<ul>
<li><b>{t['host_site']}</b>{colon}GitHub Pages, {gh}.</li>
<li><b>{t['host_cdn']}</b>{colon}{cf}.</li>
</ul>
<h2>{t['content_h']}</h2>
<p>{fill(t['content1'])}</p>
<p>{t['content2']}</p>"""
    # The translation suggestions' form (suggest.py), just before « your rights ».
    items = t["items"][:-1] + [vpn.build.suggest.PRIVACY[lang]] + t["items"][-1:]
    privacy = (f"<h1>{t['privacy_title']}</h1>\n<div class=\"figure\"><p><b>{t['brief']}</b></p></div>\n<ul>\n"
               + "".join(f"<li><b>{b}</b>{fill(rest)}</li>\n" for b, rest in items)
               + f"</ul>\n<p class=\"small\">{fill(t['updated'])}</p>")
    about = f"""<h1>{t['about_title']}</h1>
<h2>{t['what_t']}</h2>
<p>{t['what']}</p>
<h2>{t['official_t']}</h2>
<p>{t['official']}</p>
<h2>{t['where_t']}</h2>
<ul>{''.join(f'<li>{fill(x)}</li>' for x in t['where'])}</ul>
<h2>{t['who_t']}</h2>
<p>{t['who']}</p>
<h2>{t['live_t']}</h2>
<p>{t['live']}</p>
<h2>{t['contact_t']}</h2>
<p>{MAIL}</p>"""
    return {"mentions-legales": (t["legal_title"], t["legal_desc"], legal),
            "confidentialite": (t["privacy_title"], t["privacy_desc"], privacy),
            "a-propos": (t["about_title"], t["about_desc"], about)}


DRAFT_CSS = """
  .draft { background: #3a2a00; border: 1px solid #b38600; color: #ffd75e; border-radius: var(--radius); padding: .8rem 1rem; margin-bottom: 1.6rem; }
  mark.todo { background: #ffd75e; color: #1a1400; border-radius: 4px; padding: 0 .25rem; }
"""
BRACKETS = re.compile(r"\[[^\]<]+\]")


def render(lang, slug, draft):
    title, desc, body = pages(lang)[slug]
    up = vpn.up_to_root(lang, slug + "/")
    body = body.replace("{up}", up)
    if draft:
        body = ('<p class="draft">Brouillon, non publié : les passages surlignés sont à remplir.</p>\n'
                + BRACKETS.sub(lambda m: f'<mark class="todo">{m.group(0)}</mark>', body))
    html = vpn.page(lang, f"{slug}/", title, desc, body, up)
    if draft:
        html = html.replace('<meta name="theme-color"', '<meta name="robots" content="noindex">\n<meta name="theme-color"', 1)
        html = html.replace("</style>", DRAFT_CSS + "</style>", 1)
    return html


def main(argv):
    argv = [a for a in argv if a != "--anonymous"]
    publish = argv[:1] == ["--publish"]
    if publish:
        left = sorted({f"{lang}:{s}" for lang in vpn.LANGS for s, (_, _, b) in pages(lang).items() if BRACKETS.search(b)})
        if left:
            sys.exit("still to fill: " + ", ".join(left))
        out = vpn.OUT
    else:
        out = Path(argv[0] if argv else "legal-drafts")
    for lang in vpn.LANGS:
        for slug in pages(lang):
            p = out / (vpn.build.path(lang) + slug) / "index.html"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(render(lang, slug, not publish), encoding="utf-8")
            print(p.relative_to(out))


if __name__ == "__main__":
    main(sys.argv[1:])
