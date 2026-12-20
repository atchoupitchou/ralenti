# Version claire du site (20 décembre 2026)

Demande directe de l'utilisateur, relayée par l'orchestrateur (t1z) : « j'aimerais une version
claire du site/aujourd'hui on n'a que la version sombre. et un toggle pour passer de l'un à
l'autre, comme cela se fait si souvent. »

Document montré : https://claude.ai/artifact/Sj5sJQDgP4EKPAaEC4SMxu — **pas validé, rien confié.**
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
