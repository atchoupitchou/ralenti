# Rendre la page GitHub du projet plus attirante

Demande de l'utilisateur, relayée par t1z (13 décembre) : « qui s'occupe de rendre plus sexy la page
github du projet ? », puis « oui, transmets à périmètre ». Son oui porte sur le sujet, pas sur une
publication : le README et la page du dépôt sont publics, rien n'est poussé sans son oui.

Partage des rôles : le texte ici (périmètre), l'allure à ux (logo, captures, image de partage,
ordre de lecture), le geste à android (README à la racine, réglages du dépôt).

## État des lieux (13 décembre)

Dépôt public `atchoupitchou/ralenti`, licence MIT, 0 étoile, 0 fork.

| Élément | Aujourd'hui | Problème |
|---|---|---|
| Description | « Sports highlights from YouTube on Android TV, without the algorithm » | Oublie le téléphone, le web, les autres télés |
| Lien vers le site | vide | Le visiteur ne trouve pas ralenti.app |
| Mots-clés (topics) | aucun | Invisible dans les recherches GitHub |
| Image de partage | celle générée par GitHub (texte gris) | Rien de Ralenti quand le lien circule |
| README | 110 lignes, inchangé depuis le 8 décembre | Chiffres faux, pas de logo, pas de capture, pas de lien pour essayer |

Ce qui est faux ou daté dans le README :
- « 22 competitions … about 60 channels … in 11 languages » : le flux compte **31 compétitions,
  85 chaînes, vidéos en 13 langues** ; trois sports (football, basket, rugby).
- « The apps and the site speak … eight languages » : l'appli parle **14 langues** (ajout de
  l'arabe, du néerlandais, du turc, du grec, du japonais, du portugais du Brésil), le site aussi.
- « web version at ralenti.app/tv » : la version web publique est **ralenti.app/web/** ;
  `/tv/` est la copie pour les télés.
- Rien sur les pages de match (une par match, en 14 langues), le nouveau logo, la version 0.22.

## Ce que voit un visiteur, dans l'ordre

Un visiteur de GitHub décide en quelques secondes, sur le haut de page. Il doit y trouver, dans cet
ordre : ce que c'est (une phrase), à quoi ça ressemble (une image), comment l'essayer (des liens),
puis seulement comment c'est fait. Le README actuel commence par l'explication et finit par le
code ; on garde ce contenu, mais plus bas.

## Proposition

### 1. Réglages du dépôt (android, après le oui)

- **Description** (anglais, comme le dépôt) :
  « Every sports highlight on YouTube, sorted for you: 31 competitions, 85 official channels, one
  place. Android TV, phone and web. No account, no algorithm. »
- **Site** : `https://ralenti.app`
- **Mots-clés** (20 au plus) : `sports`, `highlights`, `youtube`, `football`, `soccer`,
  `basketball`, `rugby`, `nba`, `android-tv`, `android`, `kotlin`, `jetpack-compose`, `python`,
  `crawler`, `static-site`, `github-actions`, `cloudflare`, `no-algorithm`, `open-source`, `tv-app`.
- **Image de partage** (1280×640) : à dessiner par ux, depuis le nouveau logo.

### 2. Nouveau haut du README

Texte proposé (images d'ux, 134840f sur la branche ux, dans `ux/github/` ; android les copie dans `docs/brand/`) :

```markdown
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/readme-logo-dark.svg">
    <img src="docs/brand/readme-logo-light.svg" alt="Ralenti" width="240">
  </picture>
</p>

<p align="center"><b>Every sports highlight on YouTube, sorted for you.</b><br>
31 competitions · 85 official channels · 3 sports · 14 languages · no account, no algorithm</p>

<p align="center">
  <a href="https://ralenti.app/web/">Watch in your browser</a> ·
  <a href="https://ralenti.app/">Install on Android TV or phone</a> ·
  <a href="https://ralenti.app/match/">Match pages</a>
</p>

<p align="center"><img src="docs/brand/readme-screens.png" alt="Ralenti on a TV and a phone" width="800"></p>

After a game, its highlights come out on a dozen YouTube channels: the league's own, and
broadcasters in each country, in their language, at different lengths, and often blocked
outside their country. Ralenti gathers every version of each game, picks the one that suits
you (your language, your length, available where you are) and plays it in YouTube's own
player. You pick your leagues, then press OK.

## What it covers

| Sport | Competitions |
|---|---|
| ⚽ Football | Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Eredivisie, Liga Portugal, Süper Lig, Pro League, Super League, Saudi Pro League, MLS, Liga MX, Liga Profesional, Brasileirão, J1 League, Thai League 1, V.League 1, Champions League, Europa League, Conference League, Nations League, ASEAN Cup |
| 🏀 Basketball | NBA, EuroLeague, Betclic Élite |
| 🏉 Rugby | Top 14, Champions Cup, Challenge Cup, Six Nations, Nations Championship |

Highlights come from leagues, clubs and broadcasters in English, French, Spanish, German,
Italian, Portuguese, Dutch, Turkish, Greek, Arabic, Japanese, Thai and Vietnamese. The apps
and the site speak 14 languages.

## Where it runs

| | |
|---|---|
| Android TV, Google TV, Fire TV | APK from ralenti.app (D-pad, remote-first) |
| Android phones | the same APK (touch) |
| Samsung, LG, iPhone, iPad, computers | ralenti.app/web/ in the browser |
```

Puis, sans changement de fond : « How it works » (le schéma), « Principles », « What's in the
repository », « Running it », « Publishing », « Upkeep », avec ces corrections :
- `web/` : « The web version at ralenti.app/web/ (and its TV copy at /tv/) ».
- `docs/site/` : « install pages and match pages in 14 languages ».
- Les chiffres du premier paragraphe ne sont plus répétés plus bas.

Une section courte en fin de page, pour les visiteurs qui veulent aider :

```markdown
## Suggest a channel or a league

Missing a broadcaster or a competition? Use the form at the bottom of any page on
ralenti.app, or open an issue with the channel's link and the league it covers.
```

### 3. Ce que je déconseille

- **Badges** : aucun (avis d'ux : licence et version sont déjà visibles sur la page GitHub).
- **Le VPN dans le haut de page** : il reste dans « Principles » tel quel (« Honest about
  blocking »), comme aujourd'hui ; pas de lien d'affiliation sur GitHub. C'est cohérent avec la
  piste B (le VPN vit sur le site, pas dans la vitrine du code).
- **Chiffres en dur partout** : ils vieillissent vite (31 compétitions aujourd'hui). Une seule
  ligne de chiffres en haut, à mettre à jour à chaque version intermédiaire (x.y).

## Maquette d'ux (13 décembre)

https://claude.ai/artifact/6PCA2XkTVXCMutzqtkeSVG : README en thème clair et sombre, image de
partage. Fichiers : `readme-logo-dark.svg`, `readme-logo-light.svg` (logo et mot en tracés),
`readme-screens.png` (1600×940, captures anglaises du site), `social-preview.png` (1280×640).
Avis d'ux, repris ci-dessus : ordre de lecture bon ; pas de titre « Ralenti » sous le logo (le mot
est dans le logo) ; logo en `<picture>` selon le thème ; zéro badge. L'image de partage se règle
à la main dans Settings → Social preview (pas d'API).

## Ce qui reste à décider par l'utilisateur

1. Le texte ci-dessus (ou ses retouches).
2. Après la maquette d'ux : le haut de page et l'image de partage.
3. Puis un seul oui pour publier : README + description + lien + mots-clés + image de partage.

## Coût

Aucun pour le robot, le quota, le flux ou l'appli : ni le README ni les réglages du dépôt ne sont
lus par eux. Le README à la racine est copié tel quel ; les images vont dans `docs/brand/`
(quelques centaines de Ko), hors du site publié.
