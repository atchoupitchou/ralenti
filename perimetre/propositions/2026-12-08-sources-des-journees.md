# Où trouver les numéros de journée officiels

- **Proposée le :** 2026-12-08, par l'utilisateur
- **Type :** source de données (calendriers)
- **Statut :** acceptée

## L'idée

football-data.org donne les journées de 8 compétitions. Pour les autres, trouver une autre source
du numéro de journée officiel : une API, Wikipédia ou les pages officielles des compétitions. Ce
numéro sert à grouper les matchs par journée et à garder 4 journées (voir
`2026-12-08-quatre-journees.md`).

## Ce qu'on a trouvé

Tests faits le 8 décembre 2026, une requête par source, sans se faire passer pour un navigateur.

| Source | Ce qu'elle couvre | Résultat |
|---|---|---|
| **football-data.org** (déjà utilisé) | Le Brasileirão (`BSA`) est dans l'offre gratuite, comme le Championship, l'Euro et la Coupe du monde | Brasileirão : **à ajouter tout de suite** à `COMPETITIONS` (`matches.py`) |
| **API de l'UEFA** (`match.uefa.com/v5/matches`, celle du site uefa.com, sans clé) | Ligue Europa, Ligue Conférence, Ligue des nations, et aussi la Ligue des champions | Fonctionne. Donne la journée (« MD5 »), la phase (« League Phase »), l'heure du coup d'envoi, et les noms traduits (« Journée 5 »). Ligue Europa testée ; les numéros des autres compétitions sont à confirmer |
| **API officielle de l'EuroLeague** (`api-live.euroleague.net/v2`, publique et documentée) | EuroLeague | Fonctionne : `round` (« Round 13 ») et date de chaque match |
| **API de la MLS** (`stats-api.mlssoccer.com`, celle du site, sans clé) | MLS, saison et playoffs | Fonctionne : `match_day` (28), et la phase (« Cup Playoffs ») |
| **TheSportsDB** (clé gratuite) | Presque tout (Liga MX, Thai League, V.League, Saudi Pro League, Top 14…) avec `intRound` | Clé gratuite limitée à 15 matchs par saison et à 30 requêtes par minute (j'ai été bloqué deux fois). Inutilisable sans la clé payante (environ 9 $ par mois) |
| **API-Football** (api-sports.io) | Plus de 1 000 compétitions, avec la journée (« Regular Season - 17 ») | Testée le 8 décembre avec le compte gratuit de l'utilisateur. La clé marche, mais l'offre gratuite n'ouvre que les saisons 2022 à 2024 (« Free plans do not have access to this season »). Inutilisable pour la saison en cours sans une offre payante |
| **Wikipédia** | Liga MX : tableau de chaque journée, match par match (« Por jornada », wiki espagnol). Saudi, Thai, V.League : seulement le classement après chaque journée, pas les matchs. Top 14 (wiki français) : leader par journée. Coupes d'Europe de rugby : poules avec les dates | Utile pour vérifier, pas comme source automatique : pages écrites à la main, structure différente d'une page à l'autre, et limite de requêtes (j'ai reçu des erreurs 429) |
| **Pages officielles** | Top 14 (top14.lnr.fr : « journée 11 »). LNB, EPCR, Liga MX, Ligue professionnelle argentine, Six Nations : pages remplies en JavaScript, ou adresses introuvables | Lisibles seulement en analysant le HTML, page par page : fragile |
| ESPN, Sofascore, FotMob | Tout | Écartés : ces sites refusent les robots, et on ne se fait pas passer pour un navigateur (même règle que pour nba.com) |

## Ce que ça touche

- **Android**, dans `matches.py` et `rounds.py` :
  - le Brasileirão dans football-data ;
  - trois clients (UEFA, EuroLeague, MLS) sur le modèle de football-data ;
  - un petit fichier de calendrier rempli à la main, saison par saison, pour le reste.
- Rien pour web : les numéros de journée arrivent par le flux (`round`).

## Recommandation

1. **Tout de suite, quatre sources officielles et gratuites** : football-data pour le Brasileirão,
   l'UEFA pour les coupes d'Europe et la Ligue des nations, l'EuroLeague, la MLS. On gagne 6
   compétitions, avec en plus l'heure exacte des matchs.
2. **Pour le reste, un calendrier par saison écrit à la main** (journée → dates du week-end), à
   partir de la page officielle de chaque compétition, et vérifié sur Wikipédia. Ces
   championnats jouent leurs journées le week-end, donc un match tombe dans la bonne journée par sa
   date. Cela concerne : Top 14, Liga MX, Liga Profesional, Saudi Pro League, Süper Lig, Thai
   League, V.League, coupes d'Europe de rugby (4 journées de poules), Six Nations, Nations
   Championship, ASEAN Cup. Environ un quart d'heure par compétition et par saison, et rien qui
   puisse casser. Limite : un match reporté tombe dans la journée de sa nouvelle date.
3. **La Betclic Élite** est la seule qui résiste : le basket joue aussi en semaine, et le site de la
   LNB se remplit en JavaScript. Elle reste groupée par semaine, sauf si l'utilisateur ouvre un
   compte API-Football.

**Option (payante)** : une offre API-Football payante remplacerait le calendrier écrit
à la main par une source automatique pour Liga MX, Liga Profesional, Saudi, Süper Lig, Thai League
et V.League (le basket est dans une API séparée du même fournisseur). L'offre gratuite ne suffit pas (saisons 2022 à 2024 seulement). Ce n'est pas indispensable.

## Décision

2026-12-08, l'utilisateur : oui aux deux.
- Les quatre sources officielles (football-data pour le Brasileirão, UEFA, EuroLeague, MLS) :
  confiées à l'agent Android.
- Le calendrier saisi à la main : préparé par l'agent périmètre dans `perimetre/calendriers/`,
  puis repris par l'agent Android dans le crawler.
- La clé API-Football reste dans `backend/.env`. L'utilisateur prendra une offre payante si
  Ralenti rapporte de l'argent un jour.

## Calendriers préparés (2026-12-08)

Dans `perimetre/calendriers/2026-27.json` :
- **Avec les dates de chaque journée** : Süper Lig (34 journées, d'après la page Wikipédia
  turque qui liste chaque match avec sa journée), V.League (journées 1 à 21, plus 3 matchs
  déplacés), Top 14 (26 journées), Champions Cup et Challenge Cup (poules et phase finale), Six
  Nations 2027.
- **Source automatique trouvée en cours de route** : la Saudi Pro League. Son jeu de fantasy
  officiel (`en.fantasy.spl.com.sa/api/fixtures/`) donne chaque match avec sa journée. C'est
  indispensable : ses journées se chevauchent en semaine.
- **À compléter dès publication** : Liga MX Clausura 2027 (mi-décembre), Liga Profesional
  Apertura 2027.
- **Restent groupées par semaine** : Thai League (pas de source fiable) et Betclic Élite.
- Nations Championship : terminé, prochaine édition en 2028.

