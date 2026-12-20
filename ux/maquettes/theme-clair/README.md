# Version claire du site (20 décembre 2026)

Demande directe de l'utilisateur, relayée par l'orchestrateur (t1z) : « j'aimerais une version
claire du site/aujourd'hui on n'a que la version sombre. et un toggle pour passer de l'un à
l'autre, comme cela se fait si souvent. »

Document montré : https://claude.ai/artifact/Sj5sJQDgP4EKPAaEC4SMxu — **validé en L3 le 20 décembre, confié à web (t17) ; publication sur un oui à part.** Voir « Retenu » en bas.
Les écrans sont les pages en ligne recolorées par `light.js` (direction, pas le détail).

## Palette proposée

| Rôle | Sombre (aujourd'hui) | Clair |
|---|---|---|
| fond | #0A1610 | #F5F7F2 |
| carte | #15221B | #FFFFFF |
| carte 2, pastille neutre | #1C2C23 | #EDF1EA |
| trait | #26362D / #2C3D33 | #D3DBD0 |
| texte | #FFFFFF | #0E1A14 |
| texte secondaire | #A7B3AC | #55635B |
| accent en fond (boutons) | #B6F000, texte #0A1610 | inchangé |
| accent en texte | #B6F000 | #4A6B00 |
| accent en trait | #B6F000 | #8DB600 |

Inchangés : pastilles de ligues et de clubs, drapeaux, vignettes, lecteur YouTube (jamais
recouvert), captures de l'appli (sombres).

## Bouton et comportement

- Rond dans la barre, à gauche de la langue : lune en clair, soleil en sombre ; un toucher bascule.
- Départ : le thème de l'appareil (`prefers-color-scheme`) ; pas de troisième position.
- Le choix est gardé sur l'appareil (localStorage), sans cookie.
- Thème posé par un script en ligne dans `<head>`, avant le premier dessin : pas d'éclair.

## Portée proposée

Site, pages de match, pages VPN : oui. /web : dans la foulée (question posée). /tv et Android TV :
restent sombres. Appli téléphone : plus tard.

## 20 décembre : carte et fond, quatre accords

Retour du user : « je trouve que le blanc de la carte s'intègre mal avec le fond blanc cassé. fais-moi d'autres propositions afin de créer une transition visuelle plus douce. »

Plus de blanc pur ni d'ombre sur les cartes. Captures `v-<variante>-<page>.png`, script `var.js` (palette passée à `light.js`).

| | Fond | Carte | Carte 2 | Trait |
|---|---|---|---|---|
| A | #FFFFFF | #F3F6F0 | #E7ECE3 | #DCE3D8 |
| B | #F5F7F2 | #FAFBF8 + filet #E1E7DD | #EDF1EA | #DCE3D8 |
| C (recommandée) | #F5F7F2 | #EBEFE7 | #DFE5DA | #D3DBD0 |
| D | #ECF0E8 | #F7F9F5 | #E3E9DF | #D0D9CC |

C reprend la logique du thème sombre à l'envers : même teinte que le fond, un cran plus foncé au lieu d'un cran plus clair. Question posée : A, B, C ou D.

## 20 décembre, suite : C plus clair, à la Cloudflare

Le user : « plutôt C, avec un fond et une carte un poil plus clair. Regarde un peu ce qui se fait du côté de CloudFlare en design d'interface, je trouve que c'est un modèle du genre en terme d'interface claire. »

Lu dans Kumo, le système de design de Cloudflare (github.com/cloudflare/kumo, `packages/kumo/src/styles/theme-kumo.css`), en OKLCH : fond de page à 98,75 % de clarté (jamais blanc pur), cartes à 98 %, zones en retrait à 96 %, blanc réservé aux champs et aux boutons. La carte tient grâce à un filet (93,5 %, ou noir à 10 %) et à une ombre réduite à presque rien. Neutres sans teinte, texte à 14,5 %, texte secondaire à 55,6 %.

| | Fond | Carte | Pastilles | Filet de carte |
|---|---|---|---|---|
| C1 | #F9FBF7 | #F0F3ED | #E4E8E1 | aucun |
| C2 (recommandée) | #F9FBF7 | #F0F3ED | #E4E8E1 | #E3E7E0 |

Captures `w-c1-*.png`, `w-c2-*.png`, script `var2.js`. Question posée : C1 ou C2.

## 20 décembre, suite : C2 encore plus clair, et /web

Le user : « 1. C2, essaie avec des variations encore plus claires. (tout en gardant ce léger ton vert bien entendu) 2. Oui » (2 = /web passe en clair en même temps que le site ; /tv et l'appli télé restent sombres).

| | Fond | Carte | Pastilles | Filet |
|---|---|---|---|---|
| L1 | #FAFCF8 | #F4F7F1 | #E8ECE4 | #E6EAE2 |
| L2 (recommandée) | #FBFDF9 | #F5F8F3 | #EAEEE7 | #E4E8E0 |
| L3 | #FCFEFA | #F7F9F5 | #ECF0E9 | #E4E8E0 |

Pas d'ombre, filet sur chaque carte. Captures `x-l*-*.png` (dont /web), script `var3.js`. Question posée : L1, L2 ou L3. Ensuite : confier à web (t17) le site, les pages de match, les pages VPN et /web.

## Retenu : L3 (20 décembre)

Le user : « L2 et L3 sont très similaires. » puis « confie L3 à web. » Oui pour confier, pas encore pour publier.

| Rôle | Sombre (aujourd'hui) | Clair retenu |
|---|---|---|
| fond | #0A1610 | #FCFEFA |
| carte | #15221B | #F7F9F5, filet 1 px #E4E8E0, pas d'ombre |
| carte 2, pastilles, champs neutres | #1C2C23 | #ECF0E9 |
| traits, séparateurs | #26362D / #2C3D33 | #E4E8E0 |
| texte | #FFFFFF | #0E1A14 |
| texte secondaire | #A7B3AC | #55635B |
| accent en fond (boutons) | #B6F000, texte #0A1610 | inchangé |
| accent en texte | #B6F000 | #4A6B00 |
| accent en trait | #B6F000 | #8DB600 |

Bouton, comportement : voir plus haut (rond à gauche de la langue, départ = thème de l'appareil,
localStorage, script dans `<head>`). Portée : site, pages VPN, /web (« Oui » du user) ; pages de match
(matches.py, android t1q) ; /tv et Android TV restent sombres.
