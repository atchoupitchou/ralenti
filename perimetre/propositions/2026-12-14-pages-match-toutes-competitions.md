# Des pages de match pour toutes les compétitions

- **Proposée le :** 2026-12-14, par l'utilisateur
- **Type :** site (pages de match), source de données
- **Statut :** acceptée (étape 1)

## L'idée

« étudie comment intégrer toutes les compétitions à nos pages ralenti.app/match/ ». Aujourd'hui le
hub dit lui-même « 11 compétitions ont leurs pages ici · l'appli en suit 31 ».

## Ce qu'on a trouvé

### Pourquoi 11 seulement

Une page de match n'est publiée (`docs/site/matches.py`, `publishable`) que si le match est fini,
que **son score vient d'une source sûre** (football-data.org ou uefa.com, en dur dans le code), qu'il
a au moins deux versions vérifiées (une suffit si elle complète une journée) et qu'aucun titre de
vidéo ne donne un autre score.

Les 11 : les 9 compétitions de football-data.org (gratuit) et la Ligue Europa et la Ligue
Conférence, dont les scores viennent de l'API de l'UEFA (`backend/highlights/matches.py`).

Les 20 autres ont déjà leur calendrier, mais seulement pour grouper les vidéos par journée
(`backend/highlights/schedules.py`, table `ext_matches`). Cette table **ne garde ni le statut ni
le score**, même quand la source les donne.

### Les sources qu'on lit déjà donnent les scores

Vérifié aujourd'hui, une requête par source, avec l'user-agent du crawler :

| Compétition | Source déjà branchée | Score et statut |
|---|---|---|
| Ligue des nations | API de l'UEFA (la même que la Ligue Europa) | oui (`status: FINISHED`, `score.total`) |
| EuroLeague | API officielle de l'EuroLeague | oui (`played`, `local.score` / `road.score`) |
| MLS | API de la MLS | oui (`match_status: finalWhistle`, buts, tirs au but) |
| Saudi Pro League | jeu fantasy de la ligue | oui (`finished`, `team_h_score`) |
| J1 League | site de données de la J.League | oui (« 3-4 » dans le tableau) |
| NBA | balldontlie | oui d'après leur documentation (`home_team_score`), pas testé ici pour ne pas utiliser la clé du crawler |
| Süper Lig | modèle Wikipédia turc, confirmé par la feuille de match de la TFF | oui : android a comparé les 108 scores du modèle aux feuilles TFF, tous identiques (14 déc.) ; un score n'est pris qu'une fois confirmé par tff.org, la source affichée |

Il reste **13 compétitions sans aucune source de score** : Pro League (Belgique), Super League
(Grèce), Liga MX, Liga Profesional (Argentine), Thai League 1, V.League 1, Coupe d'ASEAN,
Betclic Élite, Top 14, Champions Cup, Challenge Cup, Six Nations, Nations Championship. Pour
elles, il faut un fournisseur payant : voir `2026-12-14-donnees-sportives.md`.

### La règle des deux versions écarte des ligues entières

Dans le flux d'aujourd'hui (matchs sur les journées gardées), part des matchs qui ont au moins deux
versions :

| Bien couvertes (2 versions ou plus) | Presque jamais |
|---|---|
| J1 37/37, Pro League 37/37, Champions Cup 24/24, Challenge Cup 18/18, EuroLeague 36/40, Saudi 35/39, NBA 61/74, Süper Lig 28/35, Thai League 23/29, V.League 20/27, Ligue des nations 69/104, Liga Profesional 10/17 | Betclic Élite 0/29, Top 14 0/28, Liga MX 0/22, MLS 2/27, Super League 2/17, Nations Championship 4/28 |

Ces six ligues n'ont qu'un diffuseur qui publie une seule vidéo par match. Avec la règle actuelle,
elles n'auraient de pages que pour le match qui complète une journée. C'est une **décision pour
l'utilisateur** : garder la règle, ou accepter une seule version quand la ligue n'a qu'une chaîne.

### Ce que les pages supposent du football

- `matches.py` ne connaît que 11 noms de ligue (`LEAGUES`) et leurs articles ; les traductions des
  13 autres langues sont dans `match_texts.py`.
- Les données structurées disent `"sport": "Football"` ; le pied de page dit « Données foot :
  Football-Data.org » ; le hub s'appelle « Les résumés de foot, match par match ».
- Les classements viennent de football-data.org (`fd_standings`) : les autres n'en auraient pas
  au début.
- La page de ligue est faite de journées entières. Ça marche pour EuroLeague, Saudi, J1, MLS, Süper
  Lig, Ligue des nations ; **pas pour la NBA**, qui n'a pas de journées (environ 1 230 matchs, jour par
  jour) : il lui faut un autre découpage, par semaine par exemple.
- Le basket (pas de nul, prolongations) et le rugby (essais, points de bonus) n'ont pas la même
  fiche de match que le foot.

### Le hub

L'utilisateur a choisi l'option B le 11 décembre pour quand le hub grandit : filtres par sport,
grille de compétitions, « Près de chez toi » selon la langue de la page (maquettes de ux). La
grille et « Près de chez toi » sont en ligne ; les filtres par sport n'ont pas encore de raison
d'être, tout est du foot. Ils deviennent nécessaires dès qu'on ajoute le basket.

### Volume

Aujourd'hui environ 16 900 adresses dans les sitemaps (14 langues). Une saison complète des 7
compétitions de l'étape 1 et 2 ajoute de l'ordre de 3 000 matchs, donc environ 40 000 pages en
14 langues sur la saison. R2 les sert sans souci. Le risque est côté Google : sur 54 adresses
tirées au hasard ce matin, la moitié n'étaient pas encore connues de Google. Ouvrir beaucoup de
pages d'un coup les dilue ; mieux vaut ouvrir par étapes et suivre l'indexation.

## Ce que ça touche

Rappel de la règle du 11 décembre : aucune nouvelle ligue n'ouvre ses pages avant que ux ait fait
des maquettes et que l'utilisateur ait choisi.

**Étape 1 : 5 compétitions de foot, sans rien payer.** Ligue des nations, Saudi Pro League, J1,
MLS, Süper Lig (cette dernière si Wikipédia donne bien les scores).
- Android : garder statut et score dans `ext_matches` ; accepter ces sources dans `publishable` ;
  pour la Ligue des nations, l'ajouter à `UEFA_GAMES`, ce qui suffit ; noms des 5 ligues dans
  `LEAGUES` et `match_texts.py`.
- ux : la grille du hub passe de 11 à 16 tuiles, dans l'option B déjà choisie. Une maquette légère
  suffit.
- Pas de nouvelle version de l'appli : c'est le site, publié par le flux.

**Étape 2 : le basket (NBA, EuroLeague).** Il faut une fiche de match basket, un découpage par
semaine pour la NBA, et les filtres par sport du hub. ux fait les maquettes, l'utilisateur choisit.

**Étape 3 : les 13 sans source.** Avec un fournisseur payant : Highlightly (12,49 $/mois) après un test gratuit d'une semaine, voir `2026-12-14-donnees-sportives.md`. Le rugby demande sa
propre fiche, comme le basket.

**Décision à part :** la règle des deux versions pour les ligues à une seule chaîne.

## Recommandation

Commencer par l'étape 1. Elle ne coûte rien, utilise des sources officielles déjà branchées, et
ne demande presque rien à l'interface. Puis le basket avec les maquettes de ux. Ne payer un
fournisseur qu'après, pour les 13 dernières, quand on aura vu si les pages de l'étape 1 se font
indexer.

## Décision

2026-12-14, l'utilisateur via l'orchestrateur, à la question sur l'étape 1 : « oui pour l'étape 1 ».
Confié le jour même : ux pour la maquette de la grille à 16 tuiles, android pour le robot et les pages.
Ce oui ne couvre pas la publication. Il faut d'abord la maquette d'ux, le choix de l'utilisateur et son oui pour publier. Il ne couvre pas non plus la règle des deux versions (inchangée), ni les étapes 2 et 3.

2026-12-14, l'utilisateur, directement : « oui, découpe par ligue et publie les 4 autres. » Ligue des nations :
journées découpées par ligue A, B, C, D, puisque les matchs de ligue D à une seule version bloquaient
toute la journée. Saudi Pro League, J1, MLS et Süper Lig sont publiées sans attendre.

2026-12-14 : Saudi Pro League, J1, MLS et Süper Lig publiées par android (15 compétitions sur /match/).
Ligue des nations découpée par ligue A–D (156 pages, bon d'ux sur 00e4f4b) ; l'utilisateur, via ux :
« oui et oui » pour l'ouvrir.
