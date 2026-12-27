# Sources de classement (22 déc. 2026)

Demande de l'utilisateur (via orchestre), mot pour mot : « sur une page de compétition (avec
classement ou avec tableau final), je trouve que c'est le genre d'information qui est parfaitement
cohérente avec son environnement ». Étude des sources seulement ; rien n'est construit.

## Source principale : les tables de classement de Wikipédia anglais
Lues par l'API de Wikipédia (`/w/api.php`, celle que le robot utilise déjà pour les calendriers),
une fois par jour. Coût : 0 unité de quota YouTube, une quinzaine d'appels (quelques secondes).

| Compétition | Page ou modèle exact | Mis à jour | Dernier match dans le flux |
|---|---|---|---|
| Premier League | 2026–27 Premier League | 21 déc. | 21 déc. |
| La Liga | Template:2026–27 La Liga table | 21 déc. | 21 déc. |
| Serie A | 2026–27 Serie A | 20 déc. | 20 déc. |
| Bundesliga | Template:2026–27 Bundesliga table | 20 déc. | 20 déc. |
| Ligue 1 | Template:2026–27 Ligue 1 table | 13 déc. | 13 déc. (trêve) |
| Ligue des champions | Template:2026–27 UEFA Champions League league phase table | 9 déc. | 9 déc. |
| Europa League | 2026–27 UEFA Europa League league phase | 10 déc. | 10 déc. |
| Conference League | 2026–27 UEFA Conference League league phase | « complete » | 17 déc. |
| Thai League | Template:2026–27 Thai League 1 table | 22 déc. | 22 déc. |
| V.League | Template:2026–27 V.League 1 table | 22 déc. | 22 déc. |
| Pro League | 2026–27 Belgian Pro League | 20 déc. | 21 déc. (1 jour de retard) |
| Grèce | 2026–27 Super League Greece | 20 déc. | 20 déc. |
| Betclic Élite | 2026–27 LNB Élite season | 21 déc. | 20 déc. |
| Liga MX | 2026–27 Liga MX season | Apertura « complete » | 15 déc. (finale) |

**Ce que donne une table** (`{{#invoke:Sports table}}`) : l'ordre des équipes, victoires, nuls,
défaites, buts pour et contre, points retirés (`adjust_points`, présent en Ligue 1 aujourd'hui),
notes d'égalité et de qualification, et la date `update`. Matchs joués et points se déduisent.

**À distinguer des tableaux de résultats** abandonnés pour les calendriers : sur la page de la
Pro League, le classement compte 135 matchs joués, la grille 121. Le classement est tenu à jour,
la grille non.

**Conditions lues :**
- Lignes directrices de la Wikimedia Foundation sur l'usage des API : « When using Wikimedia
  APIs, an operator must: Follow the User-Agent policy […] Follow the requirements of the content
  licenses when republishing ».
- robots.txt interdit `/w/` aux robots qui parcourent les pages. L'API relève des lignes
  directrices ci-dessus, avec un User-Agent identifié (`ralenti-crawler`).
- Licence CC BY-SA : mention « Source : Wikipédia (CC BY-SA) » avec un lien sous le bloc.

**Supposé :**
- Une table peut être fausse un moment (erreur, vandalisme). Pour s'en garder : afficher la date
  « à jour au … » et croiser avec les scores de nos sources d'index quand elles sont complètes
  (Thai League, proleague.be).

## Sources officielles possibles
- **Pro League :** chaque page de match de proleague.be porte le classement officiel
  (« Rangschikking »). Page HTML, chemins permis par robots.txt.
- **Thai League :** l'API publique déjà lue pour le calendrier donne tous les scores. Un classement
  peut s'en calculer, sauf les points retirés.
- **UEFA :** uefa.com/…/standings, déjà gardé en usage loyal ; pas étudié ici.
- **Autres championnats :** pas étudié. Wikipédia suffit.

## Tableau final des coupes
- Pour la Ligue des champions (phase finale), les coupes nationales et la Liga MX (Liguilla) : les
  pages Wikipédia de chaque coupe, qui ont des modèles de tableau (`{{#invoke:RoundN}}`).
- C'est la même source que pour le tirage, qui sert déjà à l'arbre des coupes validé le 19 déc.
- Supposé : les tours sont remplis le jour même ou le lendemain.

## Budgets
- **Quota :** 0.
- **Temps du robot :** quelques secondes, une lecture par jour.
- **Poids :** environ 70 octets par équipe, soit ≈1,3 Ko pour 18 équipes et ≈2,5 Ko pour les
  36 de la Ligue des champions. Pour 14 compétitions, environ 25 Ko, soit +1,5 % : le flux
  passerait de 1,70 à ≈1,72 Mo.
- **Option :** un fichier `classements.json` à part, lu seulement par la page de compétition,
  laisse le flux inchangé.

## Pour la maquette d'ux (22 déc. au soir)
- **Date :** le champ `update` des tables. Les modèles NBA et NFL n'en ont pas : prendre la date
  de dernière modification du modèle, donnée par l'API.
- **Journée couverte :** le nombre de matchs joués par la plupart des clubs.
- **« En retard » :** comparer avec la journée jouée selon nos calendriers en mode index.
- **NBA, NHL, NFL :** classements par conférence et par division, dans les modèles « 2026–27 NBA
  East standings » (et West), « 2026–27 NHL standings », « 2026 AFC standings » (et NFC).
  Seule la NHL a une date `update`.

## Décision (22 déc. 2026, en direct à orchestre)
Mot pour mot : « b : le bloc en dessous de la journée affichée. possibilité de le réduire via un
clic sur chevron dans la barre "classement", oui affichage G N P sur ordinateur. »
- ux met la maquette à jour et confie la construction.
- Périmètre fait garder « Source : Wikipédia (CC BY-SA) » à l'écran, avec un lien.
- Rien de public avant le bon de l'utilisateur sur une version à voir. Aucune dépense, quota 0.

## Correction (android, 22 déc. au soir, branche classement 8c16a231)
- Beaucoup de tables ne portent pas victoires, nuls et défaites (`win_`/`draw_`/`loss_`, vus sur
  la Pro League), mais les scores des matchs. C'est le module de Wikipédia qui calcule et ordonne
  les clubs (égalités, points retirés). Ce que j'écrivais plus haut est donc partiel.
- Android ne recalcule rien. Il demande à Wikipédia de dessiner la table (API, 2 appels par
  ligue et par jour) et lit les lignes dans ce dessin.
- Vu : Ligue 1 (Marseille 26 pts avec son point retiré), Premier League, Ligue des champions.
- Classements gardés dans `classements.json` à part : le flux ne grossit pas.
