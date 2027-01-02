"""The blog of ralenti.app: /blog/ (the list), /blog/<slug>/ (an article) and /blog/feed.xml, and the same under a
language's folder once the blog exists in it (blog_texts.py). UX's mock-up: ux/maquettes/blog (2 Jan 2027).

    python3 docs/site/blog.py OUT_DIR      # writes the pages under OUT_DIR, to read them
    python3 docs/site/blog.py --publish    # writes them into docs/install

The frame is the legal pages' (vpn.page): the bar, the foot, both themes. A page's language menu lists only the
languages the article exists in. No picture of its own: a shared link shows the site's poster.
"""
import json
import re
import sys
from email.utils import format_datetime
from datetime import datetime, timezone
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vpn  # noqa: E402  (the same page frame as the VPN and legal pages)
import blog_texts as bt  # noqa: E402

MAIL = "contact@ralenti.app"
MAIL_A = f'<!--email_off--><a href="mailto:{MAIL}">{MAIL}</a><!--/email_off-->'  # as legal.py: readable without JavaScript
NNBSP = " "  # the narrow no-break space of French punctuation

CSS = """
  .doc .bl h1.art { font-size: clamp(2rem, 1.3rem + 2.6vw, 3.1rem); line-height: 1.02; margin: 0 0 .9rem; }
  .doc .bl .crumbs { margin-bottom: 1rem; }
  .doc .bl p.meta { color: var(--muted); font-size: .95rem; margin: 0 0 1.8rem; }
  .doc .bl.art p { color: var(--ink); font-size: 1.08rem; line-height: 1.65; }
  .doc .bl.art p.meta { color: var(--muted); font-size: .95rem; }
  .doc .bl.art p.chapo { font-size: 1.22rem; line-height: 1.5; }
  .doc .bl h2 { margin-top: 2.4rem; }
  .doc .bl.art p.sig { color: var(--muted); font-style: italic; margin-top: 1.6rem; }
  .doc .bl .bl-contact { border-top: 1px solid color-mix(in srgb, var(--muted) 35%, transparent); margin-top: 2.2rem; padding-top: 1rem; }
  .doc .bl .bl-contact p { margin: 0; }
  .doc .bl.art p.back { margin-top: 2.4rem; font-weight: 600; }
  .doc .bl p.intro { color: var(--muted); font-size: 1.1rem; margin: 0 0 2rem; }
  .doc .bl .post { border-top: 1px solid color-mix(in srgb, var(--muted) 35%, transparent); padding: 1.4rem 0 .4rem; }
  .doc .bl .post h2 { margin: .2rem 0 .5rem; font-size: clamp(1.5rem, 1.1rem + 1.6vw, 2.1rem); line-height: 1.05; }
  .doc .bl .post h2 a { color: var(--ink); text-decoration: none; }
  .doc .bl .post h2 a:hover { text-decoration: underline; }
  .doc .bl .post p { margin: .3rem 0 .6rem; }
  .doc .bl .post p.meta { margin: 0; }
"""


def typo(s: str, lang: str) -> str:
    """Escaped, with curly apostrophes and quotation marks; in French, narrow no-break spaces before : ; ? ! and
    inside « »."""
    s = escape(s, quote=False).replace("'", "’")
    s = re.sub(r'"([^"]+)"', "“\\1”", s)
    if lang == "fr":
        s = re.sub(r" ([:;?!»])", NNBSP + r"\1", s).replace("« ", "«" + NNBSP)
    return s


def read(post: dict, lang: str) -> dict:
    """An article's file: its title, its blocks (kind, text) and how many words it has."""
    blocks, title = [], ""
    for p in (HERE / "blog" / f'{post["slug"]}.{lang}.md').read_text(encoding="utf-8").strip().split("\n\n"):
        p = " ".join(p.split())
        if p.startswith("# "):
            title = p[2:]
        elif p.startswith("## "):
            blocks.append(("h2", p[3:]))
        elif p.startswith("> "):
            blocks.append(("contact", p[2:]))
        elif p.startswith("-- "):
            blocks.append(("sig", p[3:]))
        else:
            blocks.append(("p", p))
    words = sum(len(t.replace("**", "").split()) for k, t in blocks if k in ("p", "h2"))
    return {"title": title, "blocks": blocks, "minutes": max(1, round(words / 230)),
            "first": next(t for k, t in blocks if k == "p").replace("**", "")}


def inline(s: str, lang: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", typo(s, lang))
    return s.replace(MAIL, MAIL_A)


def head_extra(html: str, extra: str) -> str:
    """The blog's styles and a page's own head lines, into the frame."""
    return html.replace("</style>", CSS + "</style>", 1).replace("</head>", extra + "</head>", 1)


def feed_link(lang: str, up: str) -> str:
    return f'<link rel="alternate" type="application/rss+xml" title="Ralenti · {bt.UI[lang][0]}" href="{up}{vpn.build.path(lang)}blog/feed.xml">\n'


def article(post: dict, lang: str) -> str:
    name, _, _, _, mins, back, by = bt.UI[lang]
    a = read(post, lang)
    path = f'blog/{post["slug"]}/'
    up = vpn.up_to_root(lang, path)
    byline = by.format(author=post["author"])
    out, chapo = [], True
    for kind, text in a["blocks"]:
        if kind == "h2":
            out.append(f"<h2>{typo(text, lang)}</h2>")
        elif kind == "contact":
            out.append(f'<aside class="bl-contact"><p>{inline(text, lang)}</p></aside>')
        elif kind == "sig":
            out.append(f'<p class="sig">{typo(text, lang)}</p>')
        else:
            out.append(('<p class="chapo">' if chapo else "<p>") + inline(text, lang) + "</p>")
            chapo = False
    iso = "%04d-%02d-%02d" % post["date"]
    body = (f'<div class="bl art">\n<p class="crumbs"><a href="../../">Ralenti</a> › <a href="../">{escape(name)}</a></p>\n'
            f'<h1 class="art">{typo(a["title"], lang)}</h1>\n'
            f'<p class="meta">{escape(byline)} · <time datetime="{iso}">{vpn.date_s(lang, *post["date"])}</time> · {mins.format(n=a["minutes"])}</p>\n'
            + "\n".join(out) + f'\n<p class="back"><a href="../">{escape(back)}</a></p>\n</div>')
    url = f"{vpn.SITE}/{vpn.build.path(lang)}{path}"
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": a["title"], "datePublished": iso, "dateModified": iso,
          "inLanguage": lang, "mainEntityOfPage": url, "image": f"{vpn.SITE}/assets/og-{lang.lower()}.jpg",
          "author": {"@type": "Person", "name": post["author"]},
          "publisher": {"@type": "Organization", "name": "Ralenti", "url": vpn.SITE + "/", "logo": vpn.SITE + "/assets/icon.svg"}}
    html = vpn.page(lang, path, f'{post["short"][lang]} · {name}', a["first"].replace("'", "’"), body, up, langs=post["langs"])
    return head_extra(html, f'<meta property="article:published_time" content="{iso}">\n{feed_link(lang, up)}'
                            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')


def index(lang: str) -> str:
    name, intro, desc, read_it, mins, _, _ = bt.UI[lang]
    up = vpn.up_to_root(lang, "blog/")
    items = []
    for post in bt.posts(lang):
        a = read(post, lang)
        iso = "%04d-%02d-%02d" % post["date"]
        items.append(f'<article class="post">\n<p class="meta"><time datetime="{iso}">{vpn.date_s(lang, *post["date"])}</time> · {mins.format(n=a["minutes"])}</p>\n'
                     f'<h2><a href="{post["slug"]}/">{typo(a["title"], lang)}</a></h2>\n<p>{typo(a["first"], lang)}</p>\n'
                     f'<p><a href="{post["slug"]}/">{typo(read_it, lang)}</a></p>\n</article>')
    body = (f'<div class="bl">\n<p class="crumbs"><a href="../">Ralenti</a> › {escape(name)}</p>\n<h1>{escape(name)}</h1>\n'
            f'<p class="intro">{typo(intro, lang)}</p>\n' + "\n".join(items) + "\n</div>")
    return head_extra(vpn.page(lang, "blog/", name, desc.replace("'", "’"), body, up, langs=bt.LANGS), feed_link(lang, up))


def feed(lang: str) -> str:
    """RSS 2.0: the articles in lang, newest first, title and first sentence."""
    name, _, desc = bt.UI[lang][:3]
    root = f"{vpn.SITE}/{vpn.build.path(lang)}blog/"
    items = []
    for post in bt.posts(lang):
        a = read(post, lang)
        when = format_datetime(datetime(*post["date"], 8, 0, tzinfo=timezone.utc))
        items.append(f'<item><title>{escape(a["title"].replace("'", "’"))}</title><link>{root}{post["slug"]}/</link><guid isPermaLink="true">{root}{post["slug"]}/</guid>'
                     f'<pubDate>{when}</pubDate><description>{escape(a["first"].replace("'", "’"))}</description></item>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
            f'<title>Ralenti · {escape(name)}</title><link>{root}</link><description>{escape(desc.replace("'", "’"))}</description><language>{lang}</language>\n'
            f'<atom:link href="{root}feed.xml" rel="self" type="application/rss+xml"/>\n' + "\n".join(items) + "\n</channel></rss>\n")


def main(argv):
    out = vpn.OUT if argv[:1] == ["--publish"] else Path(argv[0] if argv else "blog-drafts")
    for lang in bt.LANGS:
        base = out / (vpn.build.path(lang) + "blog")
        pages = {base / "index.html": index(lang), base / "feed.xml": feed(lang)}
        pages.update({base / p["slug"] / "index.html": article(p, lang) for p in bt.posts(lang)})
        for f, text in pages.items():
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
            print(f.relative_to(out))


if __name__ == "__main__":
    main(sys.argv[1:])
