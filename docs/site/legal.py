"""The legal notice, privacy and about pages of ralenti.app: DRAFTS, not published yet.

    python3 docs/site/legal.py OUT_DIR        # writes the drafts under OUT_DIR, to read them
    python3 docs/site/legal.py --publish      # writes them into docs/install (only once the
                                              # [brackets] are filled: it refuses otherwise)

The texts are perimetre/textes/legal.md (10 Dec 2026). The [brackets] are for the user to fill;
a draft shows them, marked, with a banner and noindex. French for now.
"""
import re
from datetime import date
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vpn  # noqa: E402  (the same page frame as the VPN pages)

ROOT = HERE.parent.parent
# The languages the app speaks: one strings.xml each.
N_LANGS = len(list((ROOT / "tv/app/src/main/res").glob("values*/strings.xml")))
# A private person, no address published (LCEN art. 6-III-2). Once affiliate links earn money,
# the publisher becomes professional and this needs a full identity.
EDITOR = "Antoine Nguyen"
MAIL = '<a href="mailto:contact@ralenti.app">contact@ralenti.app</a>'

PAGES = {
    "mentions-legales": ("Mentions légales", "Qui édite et héberge ralenti.app.", f"""<h1>Mentions légales</h1>
<h2>Éditeur</h2>
<p>{EDITOR}, particulier · {MAIL}<br>
Directeur de la publication : {EDITOR}</p>
<h2>Hébergement</h2>
<ul>
<li><b>Site et flux</b> : GitHub Pages, GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</li>
<li><b>Diffusion et fichiers d’installation</b> : Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, États-Unis.</li>
</ul>
<h2>Contenus</h2>
<p>Ralenti ne stocke ni ne diffuse aucune vidéo. Il renvoie vers des vidéos publiées sur YouTube par leurs ayants
droit (ligues, clubs, diffuseurs) et les affiche avec le lecteur officiel de YouTube. Les noms et logos des
compétitions et des clubs appartiennent à leurs propriétaires. Pour toute demande, écris à {MAIL}.</p>
<p>L’utilisation des vidéos est soumise aux <a href="https://www.youtube.com/t/terms">conditions d’utilisation de YouTube</a>.</p>"""),

    "confidentialite": ("Confidentialité", "Ralenti ne te demande rien, ne te connaît pas, et ne garde rien sur toi.",
                        f"""<h1>Confidentialité</h1>
<div class="figure"><p><b>En bref : Ralenti ne te demande rien, ne te connaît pas, et ne garde rien sur toi.</b></p></div>
<ul>
<li><b>Pas de compte, pas de publicité, aucun traceur publicitaire.</b></li>
<li><b>Tes réglages restent sur ton appareil</b> : langues, ligues, durée préférée, Local ou International. Ils sont
gardés dans la mémoire de l’appli (Android) ou du navigateur (<code>localStorage</code>). Ils ne sont envoyés nulle
part, et « Réinitialiser » les efface.</li>
<li><b>Pays de ta connexion.</b> Pour savoir quelles vidéos s’ouvrent chez toi, Ralenti lit le pays où YouTube place
ta connexion. Il ne lit pas ton adresse précise et ne garde pas ce pays ailleurs que sur ton appareil.</li>
<li><b>Vidéos.</b> Les vidéos sont lues avec le lecteur de YouTube, ou dans l’appli YouTube. Pendant la lecture,
c’est la <a href="https://policies.google.com/privacy">politique de confidentialité de Google</a> qui s’applique.</li>
<li><b>Mesure d’audience du site.</b> Le site (<code>ralenti.app</code> et l’appli web <code>/tv</code>) compte les
visites avec Cloudflare Web Analytics : un petit script, ajouté par Cloudflare, sans cookie, qui ne suit personne d’un
site à l’autre et ne garde pas l’adresse IP. L’appli Android n’en a pas.</li>
<li><b>Journaux techniques.</b> Nos hébergeurs (GitHub, Cloudflare) gardent, comme tout serveur, des journaux d’accès
techniques (adresse IP, heure) pour la sécurité. Nous n’en tirons aucun profil.</li>
<li><b>Liens vers des offres VPN.</b> Si un lien devient affilié, le fournisseur peut savoir que tu viens de Ralenti
quand tu cliques. Nous ne recevons jamais ton identité.</li>
<li><b>Tes droits (RGPD).</b> Comme nous ne gardons pas de données à ton sujet, il n’y a rien à consulter ni à effacer
chez nous. Pour toute question : {MAIL}. Tu peux aussi saisir la <a href="https://www.cnil.fr">CNIL</a>.</li>
</ul>
<p class="small">Dernière mise à jour : {{date}}.</p>"""),

    "a-propos": ("À propos de Ralenti", "Une appli gratuite, sans publicité et sans compte, qui rassemble les résumés "
                 "officiels publiés sur YouTube.", f"""<h1>À propos de Ralenti</h1>
<h2>Ralenti, c’est quoi ?</h2>
<p>Une appli gratuite, sans publicité et sans compte, qui rassemble les <b>résumés officiels</b> de football, de basket
et de rugby publiés sur YouTube. Elle les range par match et par journée, et lance la version qui te convient : dans
ta langue, à la durée que tu préfères, visible dans ton pays.</p>
<h2>Uniquement des sources officielles</h2>
<p>Ralenti ne montre que des vidéos publiées par les ligues, les clubs et les chaînes qui ont les droits. Jamais de
copie, jamais de lien pirate. Quand un résumé est réservé à un autre pays, Ralenti le dit plutôt que de le contourner.</p>
<h2>Où l’utiliser</h2>
<ul>
<li>Sur Android TV, Google TV et Fire TV.</li>
<li>Sur un téléphone Android.</li>
<li>Dans le navigateur d’une TV Samsung ou LG, d’un iPhone ou d’un ordinateur : <a href="{{up}}tv/">ralenti.app/tv</a>.</li>
<li>En {N_LANGS} langues.</li>
</ul>
<h2>Qui le fait</h2>
<p>[Une phrase de l’utilisateur : qui il est, pourquoi il a fait Ralenti.]</p>
<h2>Comment Ralenti pourra vivre</h2>
<p>Ralenti est gratuit. Il pourra un jour toucher une commission quand quelqu’un choisit une offre VPN depuis ses
pages. Chaque lien concerné le dira, et le classement des offres n’en dépendra pas.</p>
<h2>Contact</h2>
<p>{MAIL}</p>"""),
}

def today_fr():
    """The privacy page's update date: the day it is published."""
    d = date.today()
    return f"{d.day}{'er' if d.day == 1 else ''} {vpn.MONTHS_FR[d.month - 1]} {d.year}"


DRAFT_CSS = """
  .draft { background: #3a2a00; border: 1px solid #b38600; color: #ffd75e; border-radius: var(--radius); padding: .8rem 1rem; margin-bottom: 1.6rem; }
  mark.todo { background: #ffd75e; color: #1a1400; border-radius: 4px; padding: 0 .25rem; }
"""
BRACKETS = re.compile(r"\[[^\]<]+\]")


def render(slug, draft):
    title, desc, body = PAGES[slug]
    up = "../"
    body = body.replace("{up}", up).replace("{date}", today_fr())
    if draft:
        body = ('<p class="draft">Brouillon, non publié : les passages surlignés sont à remplir.</p>\n'
                + BRACKETS.sub(lambda m: f'<mark class="todo">{m.group(0)}</mark>', body))
    html = vpn.page("fr", f"{slug}/", title, desc, body, up)
    if draft:
        html = html.replace('<meta name="theme-color"', '<meta name="robots" content="noindex">\n<meta name="theme-color"', 1)
        html = html.replace("</style>", DRAFT_CSS + "</style>", 1)
    return html


def main(argv):
    publish = argv[:1] == ["--publish"]
    if publish:
        left = [s for s, (_, _, b) in PAGES.items() if BRACKETS.search(b)]
        if left:
            sys.exit("still to fill: " + ", ".join(left))
        out = vpn.OUT
    else:
        out = Path(argv[0] if argv else "legal-drafts")
    for slug in PAGES:
        p = out / slug / "index.html"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(render(slug, not publish), encoding="utf-8")
        print(p)


if __name__ == "__main__":
    main(sys.argv[1:])
