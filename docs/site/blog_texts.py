"""The blog's articles and its few words (the user, 31 Dec 2026: « un vrai blog », « français puis anglais, deux oui par
article de ma part, … adresse /blog/ »). No import here: build.py (the sitemap) and sitefoot.py (the foot's link)
read it, blog.py writes the pages.

An article is one file per language, docs/site/blog/<slug>.<lang>.md, the text as the user accepted it on the admin's
« Textes » page, with four marks and nothing else: « # » the title (first line), « ## » an intertitle, « **…** » bold,
« > » the closing contact line, « -- » the signature. A language is listed in an article's "langs" only once the
user said yes to that text, and in LANGS once the blog exists in it (its menu, its foot link, its feed).
"""

# Newest first. date: the day it went online. short: the browser tab and the shared link's title.
POSTS = [
    {"slug": "nos-choix", "date": (2027, 1, 2), "langs": ["fr", "en"], "author": "Antoine",
     "short": {"fr": "Pas de compte, pas de pub, code ouvert", "en": "No account, no ads, open code"}},
]

# name, the list's introduction (contenu's blog-introduction-fr v2 and -en v1), the list's description for search engines,
# « Lire l'article », reading time, « ← Tous les articles », the byline
UI = {
    "fr": ("Blog",
           "Ici, on réfléchit à voix haute : comment et pourquoi on fait Ralenti, et ce qu'on pense de l'actualité quand la tech se mêle de sport (ou l'inverse).",
           "Le blog de Ralenti : comment et pourquoi on fait Ralenti, et ce qu'on pense de l'actualité quand la tech se mêle de sport.",
           "Lire l'article", "{n} min de lecture", "← Tous les articles", "{author}, pour Ralenti"),
    "en": ("Blog",
           "This is where we think out loud: how and why we make Ralenti, and what we make of the news when tech gets mixed up in sport (or the other way round).",
           "The Ralenti blog: how and why we make Ralenti, and what we make of the news when tech gets mixed up in sport.",
           "Read the article", "{n} min read", "← All articles", "{author}, for Ralenti"),
}
LANGS = list(UI)


def posts(lang: str) -> list:
    return [p for p in POSTS if lang in p["langs"]]
