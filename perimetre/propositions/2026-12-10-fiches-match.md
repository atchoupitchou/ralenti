# Fiches d'info des matchs, générées automatiquement

- **Proposée le :** 2026-12-10, par l'utilisateur (transmise par l'orchestrateur)
- **Type :** acquisition
- **Statut :** acceptée (pages /match/ en cours chez android)

## L'idée
Pour chaque match, une fiche d'informations **générée automatiquement**, sans rédaction à la main :
on verra plus tard s'il faut raconter quelque chose ou rester synthétique. On n'y met que des
données sûres.

## Ce qui existe déjà (10 décembre 2026)
Les 722 pages de match (`/match/<ligue>/<date>-<équipes>/`, faites par android dans
`matches.py`) donnent déjà :
- le score, la journée, la date et l'heure ;
- les versions vidéo (chaîne, langue, durée, pays où elles passent) ;
- « à voir depuis la France » ;
- une description du match pour les moteurs (`SportsEvent` avec les deux `SportsTeam`).

La fiche **enrichit ces pages**. Ce n'est pas une nouvelle page.

## Ce qu'on peut savoir, et à quel coût
| Donnée | Source | Compétitions | Coût | Fiable ? |
|---|---|---|---|---|
| Score final, score à la mi-temps | football-data.org (déjà utilisé, offre gratuite : 10 appels par minute) | Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Eredivisie, Liga Portugal, Brasileirão, Ligue des champions | gratuit, les appels se font déjà | oui, seulement si le statut est « FINISHED » |
| Arbitre, stade | football-data.org (le même appel) | les mêmes | gratuit | oui |
| Classement avant et après le match (rang, points, forme) | football-data.org, `standings` (1 appel par ligue et par heure) | les championnats ci-dessus | gratuit, environ 8 appels par heure | oui |
| Buteurs, cartons | **pas dans l'offre gratuite de football-data.org** (vérifié : la fiche d'un match n'a pas `goals`) | — | — | — |
| Buteurs | API des organisateurs, déjà lues par `schedules.py` : UEFA (Ligue Europa, Ligue Conférence, Ligue des nations), MLS, J.League, EuroLeague | ces compétitions | gratuit | à vérifier compétition par compétition |
| Buteurs partout | API-Football. L'offre gratuite (notre clé) **refuse la saison en cours** (vérifié : « Free plans do not have access to this season ») ; l'offre Pro coûte environ 19 $ par mois pour 7 500 appels par jour | toutes | **payant** | oui |
| Buteurs (ESPN) | API publique non documentée d'ESPN : elle a les buteurs et les stades, mais n'a pas de conditions d'utilisation pour des tiers | presque toutes | gratuit | **à écarter** : non officielle, elle peut casser ou être interdite |
| Prochain match des deux équipes | nos calendriers et `fd_matches` | toutes | gratuit | oui |
| Ce que Ralenti seul sait | le flux : versions, langues, durées, pays où chaque version passe, « le plus ouvert depuis », le diffuseur dans le pays (`droits/2026-27.json`) | toutes | gratuit | oui |

## Ce que contient la fiche (première version, sans rien payer)
Un bloc court et factuel, sans phrase rédigée :
- **Le match :** compétition, journée ou phase, date et heure, stade, arbitre.
- **Le résultat :** score final et score à la mi-temps, seulement quand une source officielle dit
  le match terminé. Sinon, rien.
- **Au classement :** le rang et les points de chaque équipe après le match, et l'écart.
- **À suivre :** le prochain match de chaque équipe, avec un lien vers sa page si elle existe.
- **Les résumés :** ce qui existe déjà (versions, pays), plus « Diffuseur en {pays} ».
- **Les buteurs :** seulement là où l'organisateur les donne gratuitement (coupes de l'UEFA, MLS,
  J1, EuroLeague). Ailleurs, rien, jusqu'à une décision sur l'offre payante.

## Où l'afficher
1. **Pages `/match/` du site (android)** : c'est là que la fiche sert le plus, pour les moteurs et
   les assistants. On complète la description du match avec `location` (le stade), `referee`,
   `homeTeam` et `awayTeam`, le résultat, et la vidéo officielle intégrée (`VideoObject`). C'est
   l'étape « données structurées » de la proposition « visibilité dans les assistants ».
2. **Page d'un match de l'appli web, et de l'appli TV : plus tard.** Ces applis ont un mode **sans
   spoiler** (« juste les écussons »). La fiche y respecte ce réglage : pas de score, de buteurs ni
   de classement d'après match quand il est actif. Elle vient après les pages du site, avec l'avis
   d'ux.

## Langues
Une fiche ne contient que des noms, des chiffres et des étiquettes courtes (« Stade », « Arbitre »,
« Mi-temps », « Classement », « Prochain match »). Il y a une dizaine de chaînes à traduire dans les
langues du site. Les pages `/match/` sont aujourd'hui en français : la fiche suit leur langue.

## Ce que ça touche
- **Android :**
  - `matches.py` : lire `halfTime`, `referees`, `venue`, et les classements (un appel par ligue
    et par heure) ;
  - écrire la fiche et les données structurées ;
  - les buteurs depuis les API d'organisateurs déjà lues.
- **Web :** plus tard, la fiche dans la page d'un match de l'appli web, en respectant le mode sans
  spoiler.
- **Périmètre :**
  - les étiquettes en français ;
  - vérifier, pour chaque API d'organisateur, si elle donne les buteurs ;
  - la décision sur l'offre payante, à préparer avec un chiffrage.
- **ux :** la place de la fiche dans la page de match, et le mode sans spoiler dans les applis.

## Recommandation
D'abord la **version gratuite sur les pages `/match/`**, menée avec les données structurées de la
proposition « visibilité dans les assistants » : c'est le même travail pour android. Pas d'offre
payante tant que l'audience ne le justifie pas : à revoir après un mois de Search Console. Les
applis ensuite, en respectant le mode sans spoiler.

## Décision
2026-12-10 : « oui, je suis la recommandation » (transmis par l'orchestrateur).
- Version gratuite sur les pages `/match/`, faite par android, menée avec les données
  structurées et les titres de la proposition « visibilité dans les assistants ».
- Pas d'offre payante : à revoir après un mois de Search Console, vers le 10 janvier 2027.
- Les applis ensuite, en respectant le mode sans spoiler.
