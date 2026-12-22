# Bilan du mode index, du 11 au 20 décembre 2026

L'utilisateur l'a demandé le 20 déc. (« faisons un bilan du mode index »), par l'orchestrateur
(t1z). Ce bilan était prévu pour le 18 déc. dans `perimetre/methodes/index-des-matchs.md`
(étape 6).

## En bref
- **Mode index : aucun match fantôme.** 15 compétitions, 581 matchs, 1 393 vidéos. En neuf jours,
  seulement 5 nouvelles vidéos ont été écartées, toutes à juste titre : des archives de l'Open
  d'Australie.
- **Ligues lues chez football-data.org (non passées en mode index) : 20 matchs fantômes dans le
  flux.**
  - Ce sont des vidéos dont football-data.org n'a pas le match, et dont le robot fait un match à
    partir du titre.
  - Les plus visibles sont quatre « matchs » de LaLiga bâtis sur des archives, qui réunissent
    9 à 16 vidéos chacun.
- **Ligues sans index :** 11 compétitions, 273 matchs. 4 fantômes sûrs dans le Nations
  Championship, et 2 probables.
- **Ce que je propose :**
  1. passer en mode index les 9 ligues de football-data.org, avec le calendrier que nous avons
     déjà ;
  2. puis chercher une source gratuite pour les 11 compétitions sans index, en commençant par le
     rugby.

## Comment j'ai mesuré
Le 20 déc. vers 18 h, j'ai lu deux sources :
- le flux public, `feed.json`, avec 1 395 matchs ;
- la base du robot sur la branche `state`, `highlights.db`, avec ses tables `index_rejects` et
  `ext_matches`.

Je les ai lues seulement, sans rien modifier et sans dépenser de quota.

**Les trois tests :**
1. une vidéo publiée avant le coup d'envoi, ou plus de 7 jours après ;
2. un match sans coup d'envoi, ce qui veut dire qu'il a été fabriqué à partir d'un titre ;
3. deux matchs entre les mêmes équipes à moins de 10 jours d'écart.

Chaque cas a ensuite été relu à la main.

**Une limite :** `index_rejects` ne garde une vidéo qu'à son premier rejet. Les chiffres
ci-dessous comptent donc des vidéos, pas des passages du robot.

## 1. Les compétitions en mode index
UEL, UECL, Ligue des nations, EuroLeague, MLS, Saudi Pro League, J1, Süper Lig, NBA, et les six
coupes nationales (Coupe du Roi, Pokal, Coupe de France, Carabao, Coppa Italia, FA Cup).

- **Matchs hors index : 0.**
  - Les 12 paires de « doublons » sont de vrais matchs : la NBA rejoue parfois les mêmes équipes à
    deux jours d'écart, et les séries de barrages MLS se jouent au meilleur des trois.
  - Aucune vidéo n'est publiée avant le coup d'envoi, ni plus de 7 jours après.
- **Vidéos écartées, 400 au total :**

| Combien | Quoi | Verdict |
|---|---|---|
| 389 | NBA, vidéos d'avant le 11 nov. : la source lisait 30 jours en arrière, le robot 75 | Réglé : correctif d0cf223, en ligne |
| 3 | Süper Lig, beIN Sports Türkiye, qui publie ses résumés trois jours après le match | Faux rejets du premier passage (calendrier incomplet). Les trois sont rattachées aujourd'hui |
| 3 | un match de Bundesliga rangé en UEL ; deux matchs saoudiens hors championnat (S Sport) | Écartés à juste titre |
| 5 | archives de l'Open d'Australie (1992 à 2011) | Écartées à juste titre |

- **Depuis le 12 déc.,** seules les 5 archives de l'Open d'Australie (le 16 déc.) ont été écartées.
  La liste des compilations n'a pas besoin d'ajouts pour les ligues en mode index.
- **Reports en Süper Lig :** la source ne marque pas les matchs reportés. Ses statuts sont « joué »
  ou vides. Aucun report n'a eu lieu pendant ces neuf jours : c'est à revoir au premier report.

## 2. Les ligues de football-data.org (pas en mode index)
Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Eredivisie, Liga Portugal, Brasileirão,
Ligue des champions.

Quand football-data.org n'a pas le match, le robot en fait un à partir du titre, sans coup d'envoi.
20 matchs sont dans ce cas : 18 fantômes sûrs et 2 à vérifier.

| Cause | Matchs fantômes |
|---|---|
| **Basket** (Liga Endesa) pris pour LaLiga | Girona–Barcelona (6 déc.), Girona–Athletic (7 nov.), Real Madrid–Athletic (18 oct.) |
| **Deuxième division et équipes B** (Liga Portugal 2, sport.tv) | Chaves–Porto B (15 déc.), Torreense–Sporting B (6 déc.), Tondela–Penafiel (5 déc.), Académico Viseu–Alverca (3 déc.), Penafiel–Benfica B (29 nov.), Chaves–Tondela (28 nov.) |
| **Archives et compilations** (LaLiga) | Atlético–Barcelona (5 nov., **12 vidéos**, « 10 años de goles »), Athletic–Real Sociedad (29 oct., **9**, « una década de goles »), Barcelona–Real Madrid (22 oct., **16**, match du 10 mai 2026), Real Madrid–Sevilla (16 oct., **11**, saison 17/18) |
| **Match d'une autre compétition** | Liverpool–Bournemouth (16 déc., Carabao Cup, dans la Premier League), Reims–Metz (12 déc., Ligue 2), Milan–Frosinone (22 nov., Serie A, rangé en Ligue des champions), Bayern–Leverkusen (5 déc., le titre parle de Leverkusen et du Bayern sans que ce soit leur match), Rayo–Barcelona (15 nov., aux tirs au but, une coupe) |
| **À vérifier** | Barcelona–Real Sociedad (9 déc., « jogo completo ») et Hamburg–Gladbach (7 déc., beIN Australie) : peut-être de vrais matchs que football-data.org a datés autrement |

**Pourquoi c'est le point à régler en premier :** ce sont nos ligues les plus regardées. Les
fantômes bâtis sur des archives y sont les plus visibles, parce qu'ils réunissent jusqu'à
16 vidéos.

## 3. Les compétitions sans index
Les onze suivantes font leurs matchs à partir des titres, et aucun de ces 273 matchs n'a de coup
d'envoi : Top 14, Champions Cup, Challenge Cup, Nations Championship, Betclic Élite, Liga MX, Liga
Profesional, Pro League, Super League grecque (`gsl`), Thai League, V.League.

- **Nations Championship : 4 doublons fantômes sûrs** (« 5 » écrit à tort jusqu'au 22 déc. : la liste n'en nommait que quatre). La chaîne italienne publie le jour du match
  (« gli highlights »). La chaîne anglaise publie trois jours plus tard, et le robot en fait un
  second match.
  - Les quatre : Ireland–Fiji, England–Japan, Wales–New Zealand, Italy–Argentina (14 et 15 nov.,
    puis 17 nov.).
  - Deux autres doublons sont probables : England–New Zealand (21 et 28 nov.) et Italy–Fiji (21 et
    27 nov.).
- **Liga MX :** les 7 paires sont de vrais matchs aller-retour de la Liguilla. Mais sans index, le
  robot ne peut pas les distinguer d'un doublon.
- **Les neuf autres compétitions : aucun doublon.** Ce test ne voit pas un fantôme dont la paire
  d'équipes est unique : il peut y en avoir.

**Les sports de combat** (UFC, PFL, Oktagon, Cage Warriors) sont rattachés par les cartes des
soirées, pas par le mode index. Les 20 vidéos publiées plus de 7 jours après le combat sont des
« free fights » remis en ligne plus tard. C'est voulu.

## Ce que je propose
1. **Passer les 9 ligues de football-data.org en mode index**, à confier à android (t1q) :
   - leurs fixtures sont déjà dans `fd_matches` ;
   - les 18 fantômes sûrs disparaissent, et la liste des compilations n'a plus besoin de suivre
     toutes les tournures (« 10 años », « una década », etc.) ;
   - **le risque :** un match que football-data.org n'a pas encore, ou qu'il date mal. Ses vidéos
     attendraient au lieu de créer un match, et elles iraient dans `index_rejects`, que je relis.
     Les deux cas « à vérifier » serviront de test.
2. **Chercher un index gratuit pour les 11 compétitions sans index**, avec une fiche chacune
   (étapes 1 à 4 de la méthode).
   - **Ordre :** d'abord le rugby, avec le Nations Championship où des fantômes ont été vus, puis
     le Top 14 et les coupes d'Europe. Ensuite Liga MX, Pro League, Super League grecque, Thai League, V.League, Liga
     Profesional, Betclic Élite.
   - **Sources gratuites seulement** (consigne du 20 déc.) : les organisateurs, TheSportsDB
     gratuit, Wikipédia pour le calendrier.
   - J'enlève de la méthode la question d'une API payante, prévue pour la vague 3.
3. **Refaire ce test chaque mois,** et à chaque nouvelle compétition.

## La question pour l'utilisateur
« Je confie à android le mode index pour les 9 ligues de football-data.org, et on publie dès ton
bon ? »

## Correction du 20 déc. et fichier pour l'admin
- **Correction (ux, t1w) :** `gsl` est la Super League grecque (football, sans calendrier), et non
  un sport de combat. Les compétitions sans index sont donc 11, avec 273 matchs.
- **Fichier pour l'admin :** `perimetre/etudes/fantomes.json` donne les fantômes par compétition,
  avec les clés du flux (`surs`, `a_verifier`). Je le mets à jour à chaque relevé. Web (t17) le lit
  pour la colonne « Fantômes » de la page index.

## Décision du 20 déc.
- **Proposition 1, mode index pour les 9 ligues de football-data.org :** l'utilisateur a répondu
  « oui, publie » (relayé par l'orchestrateur, t1z). L'orchestrateur l'a confié à android (t1q).
- **À la mise en ligne,** relire `index_rejects` pour ces 9 ligues, et trancher les deux cas
  « à vérifier » (Barcelona–Real Sociedad, Hamburg–Gladbach).
- **Propositions 2 et 3** (un index gratuit pour les 11 autres compétitions, un test chaque mois) :
  pas encore de réponse. L'orchestrateur les reposera.
- **En ligne le 20 déc.** (main f599c7c8), avec un nouveau relevé le soir même : il ne reste
  plus aucun match sans fixture dans les 9 ligues. Les 18 fantômes ont disparu.
- **Les deux cas « à vérifier » étaient aussi des fantômes,** d'après android :
  - Hamburg–Gladbach : un résumé de beIN Australie publié 31 jours après le match du 6 nov. ;
  - Barcelona–Real Sociedad : un direct CazéTV créé le 9 déc. pour le match du 19.
- **Ce qui est désormais écarté : 97 vidéos.** Parmi elles, 17 sont de vrais résumés publiés après
  la fenêtre de 7 jours : la chaîne Serie A (19 à 33 jours après, 10 vidéos), S Sport en
  Eredivisie (10 à 11 jours, 6 vidéos) et beIN Australie (1).
- **Décision de périmètre : la fenêtre reste à 7 jours, sans exception par chaîne.**
  - Ces matchs sont déjà joués depuis trois à cinq journées, et le flux ne les garde plus, ou plus
    pour longtemps.
  - Ces mêmes matchs ont déjà leurs résumés du jour.
  - Une fenêtre plus longue rattacherait des vidéos à un faux match. Exemple d'android : « Résumé :
    FRIBOURG revient à hauteur du BAYERN » se serait rattaché à Freiburg–Bayern.
  - À revoir seulement si une chaîne qui ne publie qu'en retard devient la seule source d'un pays.
- `fantomes.json` est mis à jour : 0 dans les 9 ligues.

## Relevé du 22 déc. (demandé par l'utilisateur, par l'orchestrateur)
Lecture seule du flux (1 399 matchs) et de la base du robot (branche `state`, 22 déc. 16 h 27 UTC),
sans quota.
- **25 compétitions en mode index, 1 027 matchs : 0 match sans coup d'envoi**, donc aucun fantôme
  de titre.
- **Vidéos écartées depuis le 20 déc. au soir : 27**, toutes à juste titre :
  - 24 viennent des chaînes de Taïwan ajoutées le 21 déc., qui ont remonté leurs archives : NBA de
    pré-saison (8 au 17 oct.), LaLiga des journées 9, 12 et 23 (hors fenêtre de 7 jours ou saison
    passée) ;
  - un match de basket (Bilbao–Barça, Liga Endesa) pris pour LaLiga ;
  - un résumé turc de Cleveland–Toronto, qui ne s'est pas joué ces jours-ci ;
  - une émission saoudienne de plateau.
  - Total depuis le début : 498.
- **Croisement des sources (`index.json`, clé « cross ») : 91 matchs vus par deux sources, 91
  identiques, 0 différence.** Premier League 20, Liga Portugal 13, Conférence 18, LaLiga 10,
  Serie A 10, Bundesliga 9, Eredivisie 9, Coppa Italia 2 (Wikipédia et la Lega Serie A). Ligue 1,
  Ligue des champions, Ligue Europa et Ligue des nations n'avaient aucun match dans la fenêtre.
  Aucun club en double dans un tour de coupe.
- **Compétitions en mode titres (13, 280 matchs) :** Nations Championship inchangé (4 fantômes
  sûrs, 2 probables) ; les 7 paires de Liga MX sont les matchs aller-retour de la Liguilla.
- **Pas mesuré :** un fantôme dont la paire d'équipes est unique dans une compétition sans index ;
  le croisement ne porte que sur la fenêtre du jour, pas sur la saison entière ; les reports en
  Süper Lig (aucun encore).

## Correction et étape 1 (22 déc. au soir)
Android a passé le Nations Championship 2026 en mode index (branche `calendriers`, 515bc3fe, pas
publié), avec les pages d'en.wikipedia croisées avec fr.wikipedia : 42 matchs identiques à la
minute. Simulation sur la base du robot : 28 matchs → 24 ; les **4** doublons disparaissent. Les
deux paires « probables » (England–New Zealand, Italy–Fiji) sont deux vrais matchs chacune. Mon
« 5 » était une erreur de compte.
