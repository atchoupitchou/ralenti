"""« Sources des données » and « Licences » (/sources/, /licences/, and the same under each language's folder): the two
pages the foot of the site leads to (sitefoot.py), in the frame of the VPN and legal pages.

    python3 docs/site/foot_pages.py            # writes them into docs/install
    python3 docs/site/foot_pages.py OUT_DIR    # elsewhere, to read them

The texts are in foot_texts.py; the sources are the crawler's (android).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vpn  # noqa: E402  (the same page frame as the VPN and legal pages)
import foot_texts  # noqa: E402
import sitefoot  # noqa: E402

LINKS = {
    "fd": '<a href="https://www.football-data.org/">Football-Data.org</a>',
    "bdl": '<a href="https://www.balldontlie.io/">balldontlie.io</a>',
    "cc": '<a href="https://creativecommons.org/licenses/by-sa/4.0/" dir="ltr">CC BY-SA 4.0</a>',
    "gh": '<a href="https://github.com/atchoupitchou/ralenti">GitHub</a>',
    "fi": '<a href="https://github.com/lipis/flag-icons">flag-icons</a>',
}


def pages(lang: str) -> dict:
    """folder -> (title, description, body) in lang."""
    mit, ofl = foot_texts.NAMES[lang]
    links = dict(LINKS, mit=f'<a href="https://github.com/atchoupitchou/ralenti/blob/main/LICENSE">{mit}</a>',
                 ofl=f'<a href="https://openfontlicense.org/" dir="ltr">{ofl}</a>')

    def items(rows: list) -> str:
        return "<dl class=\"src\">\n" + "".join(f"<dt>{label}</dt><dd>{text.format(**links)}</dd>\n" for label, text in rows) + "</dl>"
    s_title, s_desc, s_lead, s_rows = foot_texts.SOURCES[lang]
    l_title, l_desc, l_rows = foot_texts.LICENCES[lang]
    return {sitefoot.SOURCES: (s_title, s_desc, f"<h1>{s_title}</h1>\n<p>{s_lead}</p>\n{items(s_rows)}"),
            sitefoot.LICENCES: (l_title, l_desc, f"<h1>{l_title}</h1>\n{items(l_rows)}")}


CSS = """
  dl.src { margin: 1.6rem 0 0; }
  dl.src dt { font-weight: 600; color: var(--ink); margin-top: 1.3rem; }
  dl.src dd { margin: .2rem 0 0; color: var(--muted); }
"""


def render(lang: str, folder: str) -> str:
    title, desc, body = pages(lang)[folder]
    html = vpn.page(lang, folder, title, desc, body, vpn.up_to_root(lang, folder))
    return html.replace("</style>", CSS + "</style>", 1)


def main(argv: list) -> None:
    out = Path(argv[0]) if argv else vpn.OUT
    for lang in vpn.LANGS:
        for folder in pages(lang):
            p = out / (vpn.build.path(lang) + folder) / "index.html"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(render(lang, folder), encoding="utf-8")
            print(p.relative_to(out))


if __name__ == "__main__":
    main(sys.argv[1:])
