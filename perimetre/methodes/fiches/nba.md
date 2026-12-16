# Fiche index : NBA (`nba`)

- **Sources étudiées** le 11 décembre 2026 :
  - **`cdn.nba.com`** (le calendrier en JSON du site de la NBA) répond 403 à un client qui n'est
    pas un navigateur. Il n'a pas de licence explicite. **Écarté** : on ne se fait pas passer pour
    un navigateur.
  - **TheSportsDB, clé gratuite :** limitée à 15 matchs par saison, donc inutilisable. Premium à
    environ 9 $ par mois.
  - **balldontlie.io :** une API publique, avec une offre gratuite sur compte (5 requêtes par
    minute, NBA comprise, données de base dont les matchs). Une saison fait environ 1 300 matchs,
    soit 13 pages de 100, largement dans la limite avec une mise à jour par heure. **Retenu, à
    vérifier.**
- **À faire par l'utilisateur :** créer un compte gratuit balldontlie avec `contact@ralenti.app`,
  puis ranger la clé dans `~/.config/ralenti/balldontlie.key` sans la montrer. Android la mettra
  aussi dans les secrets GitHub.
- **À vérifier avec la clé :**
  - les matchs de la saison en cours, avec l'heure en UTC et les deux équipes ;
  - les reports ;
  - le score dans les 2 heures ;
  - les conditions d'usage (affichage public, et usage commercial plus tard).
- **La « journée » de la NBA :** la semaine du mardi au lundi, comme dans l'appli. Elle servira à la
  règle de durée de vie des pages.
- **Secours :** TheSportsDB Premium, à environ 9 $ par mois.
- **Vérifié par android le 11 décembre 2026** (commit `6f381e0` sur index-mode) :
  - 251 matchs de J−30 à J+7, heure UTC exacte (00:00 UTC = 19 h à New York, pas une heure
    manquante) ; les 30 équipes correspondent à nos clés (leurs abréviations) ;
  - reports : champ `postponed` dans la source ;
  - scores finaux le soir même (statut Final) ;
  - conditions (www.balldontlie.io/terms, 20/10/2026) : usage personnel ou commercial permis, applis
    gratuites ou payantes, sans attribution, cache permis. **Interdit :** bâtir une API ou un flux
    de données sportives qui remplacerait le leur. Notre flux de résumés n'en est pas un ; à revoir
    si on publiait un jour un calendrier brut ;
  - limite de 5 requêtes par minute atteinte en essai (429) : le robot réessaie au passage suivant ;
  - rattachement sur 28 jours : 456 vidéos sur 456, 0 rejet. 166 → 169 matchs : 3 doubles
    rencontres fusionnées à tort sont séparées (BKN–OKC 1er et 3/12, MIN–POR 17 et 18/11, NYK–TOR
    15 et 18/11).
- **Reste :** le secret GitHub `BALLDONTLIE_KEY`, à ajouter par l'utilisateur (nos jetons n'ont pas
  le droit d'écrire les secrets), puis le oui de publication.
- **Statut :** prêt, attend le secret et le oui.

## Version riche des pages NBA (16 décembre 2026)

Demandé par ux pour les maquettes d'Explorer. Les mots de l'utilisateur : « j'aime bien une
version riche pour le match, à condition qu'on trouve une api gratuite sur le sujet ».

| Besoin | Source gratuite et autorisée | Coût |
|---|---|---|
| Calendrier, heures, scores finaux | balldontlie, offre gratuite, déjà branchée (`schedules.nba`) | 0 appel de plus |
| Points par quart-temps | balldontlie, mêmes matchs : champs `home_q1`…`q4` et prolongations, disponibles depuis la saison 2023 | 0 appel de plus (à confirmer avec la clé) |
| Séries des playoffs | calculées à partir des matchs `postseason` de balldontlie (comme `rounds.py`) | 0 |
| Classement par conférence | calculé à partir des matchs de la saison (victoires et défaites ; la conférence vient de `/teams`). L'offre gratuite n'a pas de classement officiel, et nos égalités ne suivront pas toutes les règles de départage de la NBA | ~13 pages une fois, puis le passage habituel |
| Meilleurs marqueurs | **pas gratuit chez balldontlie.** Highlightly, offre Basic (100 requêtes par jour, feuille de match par match) : ~10 à 15 requêtes par jour, à vérifier avec une clé (l'essai Highlightly est déjà prévu). Sinon balldontlie ALL-STAR, 9,99 $ par mois | 0 € ou 9,99 $ par mois |
| Salle | table fixe des 30 salles, tirée de Wikipédia (CC BY-SA). Les matchs sur terrain neutre (finale de la NBA Cup, matchs à l'étranger) sont à marquer à la main ou à laisser sans salle | 0 |

**Conditions d'usage**
- **balldontlie** (lues par android le 11 décembre) : usage commercial permis, sans attribution,
  cache permis. Interdit : bâtir un flux de données qui remplacerait le leur. Des pages riches
  restent dans les clous. Une page de classement brut, en revanche, s'en rapprocherait.
- **Highlightly** (conditions du 3 novembre 2026, § 6.1) : « You may store the data … and use it
  to build and operate Your own applications, websites » et « displaying it to the end users ».
  On ne peut pas revendre les données à un tiers. Le § 4.1 précise que l'offre gratuite « is not
  subject to the same terms as paid plans », sans dire lesquelles : à faire préciser par écrit
  avant de construire.
- **Écartés :**
  - **nba.com** : § 1, « No Basketball Content … may be reproduced, republished » (scores et
    statistiques compris) « for public or commercial purposes ». Le § 9 limite les statistiques à
    l'actualité ou à un usage non commercial. De plus, `cdn.nba.com` répond 403 aux robots.
  - **ESPN** (conditions Disney, § 2.B.x) : il est interdit de « copy or extract … using a robot,
    spider, script ».
  - **TheSportsDB gratuit** : l'usage commercial est réservé aux offres payantes.

**Domicile et extérieur inversés.** ux a compté 86 matchs NBA inversés sur 88 dans le flux du
16 décembre. Les matchs NBA du flux n'ont pas d'heure de début (`kickoff` vide), donc ils ne sont
pas rattachés à balldontlie : l'équipe à domicile vient de l'ordre du titre. Or dans
« A at B » et « A @ B », c'est B qui reçoit. Deux corrections, à faire par android :
- lire « at » et « @ » dans le titre comme « extérieur, domicile » ;
- brancher l'index balldontlie, s'il ne l'est pas encore (le secret GitHub `BALLDONTLIE_KEY` est-il
  posé ?). Il donne `home_team` et `visitor_team`.
