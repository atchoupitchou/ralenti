# Fiche index : les coupes nationales (`facup`, `carabao`, `copadelrey`, `coppaitalia`, `cdf`)

Vérifiée le 19 décembre 2026 pour l'intégration du week-end (demande de l'utilisateur, coordonnée par
t1z). Elle donne aux maquettes d'ux (`ux/maquettes/coupes/`, branche `ux`, ce02024) ce que les
chaînes ne donnent pas : les tours, les affiches, les scores, les tirs au but, les dates et les
divisions. Les chaînes sont dans `perimetre/etudes/2026-12-18-coupes.md`.

## La source : Wikipédia, une page par coupe et par saison

On la lit comme pour le tennis et la Süper Lig : l'API MediaWiki, `action=parse&prop=wikitext`,
une page par appel. Il n'existe pas d'autre source gratuite :
- football-data.org, gratuit, ne couvre pas les coupes : ses 12 compétitions sont celles de
  `matches.py` ;
- les sites des fédérations (thefa.com, efl.com, rfef.es, legaseriea.it, fff.fr) ont chacun leur
  format, et rien ne garantit qu'ils acceptent un robot.

| Coupe | Page | Modèle d'un match | Où en est la page le 19 déc. |
|---|---|---|---|
| FA Cup | en : `2026–27 FA Cup` | `Football box collapsible` | 1er et 2e tours joués avec leurs scores ; 3e tour tiré, avec ses 32 affiches et horaires (8–11 janv.) |
| Carabao Cup | en : `2026–27 EFL Cup` | idem | quarts joués (16–17 déc.) ; demies tirées, en aller-retour |
| Copa del Rey | en : `2026–27 Copa del Rey` | idem (`football box collapsible`, en minuscules) | 16es joués (15–17 déc.) ; 8es tirés le 18 déc. (8 affiches, « 5–7 January 2027 », sans heure) |
| Coppa Italia | en : `2026–27 Coppa Italia` | idem, plus `16TeamBracket` | 8es en cours (5 sur 8 joués) ; l'arbre est fixé d'avance, sans tirage |
| Coupe de France | **fr** : `Coupe de France de football 2026-2027` | `Feuille de match` | 32es en cours (18–20 déc.), les scores de la veille sont déjà là ; tirage des 16es le 20 déc. à 19 h 45 |

**Pour la Coupe de France, prendre la page en français.** La page anglaise a ses sections de 32es
vides.

La Coupe d'Allemagne n'en a pas besoin tant qu'elle n'a pas de chaîne intégrable (revérifié le
19 déc.). Le jour où elle en aura une, il faudra prendre la page **allemande**,
`DFB-Pokal 2026/27`, et non l'anglaise.
- La page allemande a tous les tours jusqu'aux quarts tirés, dans le modèle `OneLegResult` :
  - `6=` la date et l'heure ;
  - les deux équipes avec leur division en chiffres romains, `(I)` Bundesliga, `(II)` 2. BL,
    `(III)` 3. Liga, `(IV)` Regionalliga, `(V)` Oberliga ;
  - le qualifié est en gras ;
  - `3=` le score, avec `n. V.` pour les prolongations et `i. E.` pour les tirs au but.
- La page anglaise n'indique pas les divisions. Pire, son gras ne désigne pas le qualifié :
  Francfort 5–2 Dortmund y met Dortmund en gras.

## Les champs

### Pages anglaises (`Football box collapsible`)

- `date` (« 8 January 2027 », ou une plage comme « 5–7 January 2027 » tant que le jour n'est pas
  fixé) et `time` (« 19:30 [[Greenwich Mean Time|GMT]] », parfois vide).
- `team1`, `team2` : `[[Article|Nom affiché]] (n)`, où **n est le niveau de la division** (1 = la
  première). Pas encore décidé : `[[A]] (1) or [[B]] (2)`, ce qui donne directement le « Lens – Nice
  ou Rennes » des maquettes. Coppa Italia, demies : « Winner of Match 41 ».
- Le qualifié est écrit en gras : `'''[[…]] (1)'''`.
- `score` : « 2–1 », avec un tiret demi-cadratin, vide avant le match.
- Prolongation : le champ `aet` ou « a.e.t. » dans le score.
- Tirs au but : `penaltyscore` (« 4–5 »).
- Aller-retour (demies de la Carabao, de la Copa et de la Coppa) : une boîte par match, sous des
  sous-titres « First leg » et « Second leg ». Le cumul se calcule, ou se lit dans l'arbre de la
  Coppa (`RDx-scoreNN` avec `aggregate=y`).
- Le tour vient du titre de section `==…==` : « Third round », « Round of 16 », « Quarter-finals »…
  La Coupe de France a des sous-sections par groupe géographique, à ignorer.

### Page française (`Feuille de match`)

- `date = {{Date|18|12|2026}}` ; `heure = 18h00`, à l'heure de Paris.
- `équipe 1`, `équipe 2` : `[[Article|Nom]] <small>(n)</small>`, avec le même niveau ; le
  qualifié est en gras.
- `score = 3 - 1`, avec un tiret simple entre deux espaces ; `score tab = 8 - 7` pour les tirs au
  but.
- `rapport` : le lien vers la feuille de la FFF, avec un numéro de match stable
  (`epreuves.fff.fr/competition/match/82021226-…`). C'est le seul identifiant stable des cinq
  coupes ; ailleurs, la clé est (coupe, tour, club 1, club 2).
- Tours : « Trente-deuxièmes de finale », « Seizièmes », « Huitièmes », « Quarts », « Demi-finales »,
  « Finale », chacune avec une sous-section « Rencontres ».

### Les divisions : du niveau au sigle des maquettes

| Niveau | Angleterre | Espagne | Italie | France 2026-27 |
|---|---|---|---|---|
| 1 | PL | LaLiga | Serie A | L1 |
| 2 | Champ. | LaLiga 2 | Serie B | L2 |
| 3 | L1 (League One) | 1ª RFEF | — | L3 (nouvelle cette saison) |
| 4 | L2 (League Two) | 2ª RFEF | — | N1 |
| 5 | NL | 3ª RFEF | — | N2 |
| 6 et + | non-League | régional | — | N3, puis R1… |

« Exploit » = le qualifié est d'un niveau plus bas que l'éliminé. La Coppa Italia ne réunit que la
Serie A et la Serie B.

### Les tirages

- **Copa del Rey :** un tableau « Schedule and format » avec une colonne « Draw date ».
- **Autres coupes :** une phrase en tête de section (« The third-round draw was made on 7 December
  2026 », « Le tirage au sort a lieu le 20 décembre 2026 à 19h45 »). Ces phrases suivent un modèle
  stable, mais ce n'est pas une donnée structurée.
- **Règle proposée :** « tirage le … » quand la phrase est trouvée, sinon « tirage à venir ». Les
  dates des tours viennent des tableaux de calendrier : « Main date » pour la FA Cup, « Week
  commencing » pour la Carabao, « Round dates » pour la Coppa, « Dates » pour la Coupe de France.

## Conditions, fréquence, coût

- Licence CC BY-SA ; les faits (affiches, scores) ne sont pas protégeables. Envoyer un User-Agent
  qui identifie Ralenti (`UA` de `schedules.py`).
- Fréquence : une lecture par heure, ou à chaque passage (15 min) les soirs de match, comme le
  tennis. Cinq pages, donc au plus 20 appels par heure. Gratuit, aucune unité YouTube.
- Fraîcheur constatée : les scores sont là le lendemain matin, souvent dès le soir.

## Les risques

- **Une erreur ou un vandalisme.** Les scores sont écrits à la main.
  - Ne garder un score qu'une fois stable sur deux lectures espacées d'au moins une heure.
  - Journaliser tout score qui change après 24 h, comme le contrôle TFF de la Süper Lig.
- **La structure des pages bouge,** au fil de la saison et des éditeurs.
  - Le robot doit tolérer les deux casses du modèle (`Football box` / `football box`) et les champs
    vides.
  - Il signale une coupe dont aucune boîte n'est lue, plutôt que de vider ses tours.
- **Les noms de clubs** (« Wolverhampton Wanderers », « Atlético Madrid ») se rattachent aux alias
  par le texte affiché, comme pour la Süper Lig. Les petits clubs (Europa, Barrow, Reipertswiller)
  n'ont pas d'alias, ni de page d'équipe : c'est le cas « club sans page d'équipe : pas de lien »
  prévu par les maquettes.

**Secours :** aucun gratuit qui couvre les cinq coupes. Si une page casse, on retombe sur la page
de coupe réduite aux tours déduits des vidéos, comme le décrivent les maquettes.

**Statut :** étudiée par scope le 19 décembre 2026, transmise à android via `AJOUTS.md`.
