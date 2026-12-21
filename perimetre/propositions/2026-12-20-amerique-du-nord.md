# L'Amérique du Nord : NHL, NFL, puis MLB

- **Proposée le :** 2026-12-19, par l'utilisateur
- **Type :** compétition (trois nouveaux sports : hockey, football américain, baseball)
- **Statut :** acceptée (20 déc.), confiée à android et web

## L'idée
L'utilisateur, le 19 déc. : « … NFL, MLB, NHL (on a déjà MLS et NBA). en vois-tu d'autres ? »

Le 20 déc. : « oui, rédige et demande les maquettes à ux. »

Ce qu'on a déjà :
- la NBA et la MLS ;
- la Liga MX, déjà intégrée à l'offre (« la liga mx est déjà intégrée à l'offre de Ralenti »,
  l'utilisateur, 20 déc.).

## Ce qu'on a trouvé (19 et 20 déc., API YouTube, clé études)

### Les trois grandes ligues

| | NHL | NFL | MLB |
|---|---|---|---|
| Chaîne officielle | NHL, UCqFMzb-4AUf6WAIbl132QKA | NFL, UCDVYQ4Zhbm3S2dlz7P1GBDg | MLB, UCoLrcjPV5PbUrUyXq5mjc_A |
| Complet ? | Oui : 56 résumés en une semaine, un par match | Oui : 18 par semaine pour 16 matchs | Hors saison en ce moment (rétrospectives, signatures). En saison, un résumé par match ; à remesurer en avril |
| Durée | 10 min | 14 min | ≈ 10 min |
| Où c'est visible | partout sauf RU et BY | partout | partout |
| Lecteur | intégré | intégré | intégré |
| Titres | « Islanders vs. Golden Knights \| NHL Highlights \| Dec 18, 2026 » | « San Francisco 49ers vs Los Angeles Chargers Highlights \| 2026 NFL Season Week 15 » | « … Game Highlights » (à confirmer en avril) |
| Saison | octobre → mi-avril, playoffs jusqu'à mi-juin | septembre → début janvier, playoffs en janvier, Super Bowl mi-février | fin mars → fin septembre, playoffs en octobre |

- **La MLB remplit le creux d'été** (`calendriers/saisons.md`) : de juin à août, il ne reste que
  la MLS, le Brasileirão et le tennis.
- **La MLB sert aussi l'Asie.** D'après Trends, elle est très suivie au Japon (Ohtani,
  Yamamoto, Sato) et à Taïwan (`propositions/2026-12-19-chinois-traditionnel.md`).

### Les autres ligues (19 déc.)
- **Plus tard :**
  - **WNBA** (mai → octobre) : partout, lecteur intégré. Elle remplit aussi l'été.
  - **Football et basket universitaires (NCAA, ESPN CFB) :** partout, mais des centaines
    d'équipes.
- **Non :**
  - **CFL :** public trop petit hors du Canada.
  - **NWSL :** à revoir avec le football féminin en février.
- **Les chaînes canadiennes :** TSN n'est visible qu'au Canada ; Sportsnet publie la NHL. Ce sont
  des diffuseurs domestiques à ajouter dans un second temps, comme pour les coupes. La règle du
  19 déc. s'applique : une chaîne qui refuse le lecteur ouvre YouTube.

### Le budget (`methodes/budget-des-ajouts.md`)
- **Quota :** environ 30 unités par jour par chaîne, soit environ 90 pour les trois, sur un
  plafond de 6 000.
- **Taille du flux :**
  - il pèse 1,55 Mo le 19 déc. : 1 352 matchs, environ 1 150 octets chacun ;
  - la NBA garde environ 13 jours de matchs. Sur la même fenêtre :
    - NHL ≈ 90 matchs, ≈ 100 ko ;
    - NFL ≈ 30, ≈ 35 ko ;
    - MLB ≈ 190 (15 matchs par jour), ≈ 220 ko.
  - **En avril, la MLB, la NHL et les playoffs NBA ensemble feraient environ 1,9 Mo**, soit le
    seuil où l'utilisateur a dit « on avisera ».
  - Il faut en décider avant la MLB : une fenêtre plus courte pour les sports à un match par jour,
    ou relever le seuil après une mesure sur la Fire TV.
- **Langues :** aucune à ajouter. L'anglais et le français couvrent les États-Unis et le Canada.
- **Données des matchs** (calendrier, scores, séries) pour les pages de match et le classement :
  - balldontlie, déjà utilisé pour la NBA, couvre aussi la NFL, la NHL et la MLB, mais pas
    forcément dans l'offre gratuite ;
  - la NHL et la MLB ont aussi leurs propres API publiques (`api-web.nhle.com`,
    `statsapi.mlb.com`), dont les conditions sont à lire avant de s'en servir ;
  - android choisira.

## Ce que ça touche
1. **ux (t1w) : maquettes d'abord**, comme pour la NBA et le tennis. Puis le choix de
   l'utilisateur.
2. **android (t1q) :**
   - les ligues `nhl`, `nfl`, `mlb` (sports `hockey`, `football_us`, `baseball`) ;
   - les trois chaînes ;
   - les données des matchs ;
   - les pages de match et d'équipe.
3. **web (t17) :** /web et /tv, comme l'appli.
4. Une version du milieu par sport ajouté.

## Recommandation
1. **La NHL et la NFL tout de suite après les maquettes**, pour attraper la fin de saison NHL et
   les playoffs NFL (janvier et février).
2. **La MLB pour la reprise, fin mars 2027**, avec la décision sur les 2 Mo prise avant.
3. **La WNBA en mai**, si l'été le demande.

## Décision
- 20 déc. 2026 : rédiger, et demander les maquettes à ux.
- Maquettes d'ux : https://claude.ai/artifact/VEBRyzMmAgHMzdzFUstSYk (`ux/maquettes/amerique-du-nord/`).
- Aux deux questions d'ux, l'utilisateur, le 20 déc. :
  - « 1. oui, un groupe Amérique du Nord. » Le groupe réunit la NBA, la NHL, la NFL et la MLB.
  - « 2. Oui. » La NHL et la NFL sont cochées d'office aux États-Unis et au Canada.
- À la question « je confie, et on publie dès ton bon ? », l'utilisateur a répondu « Confie et
  publie ». C'est confié à android et web le 20 déc. (AJOUTS, « Cas en cours : l'Amérique du
  Nord »).

## Constats d'android (20 déc., branche amnord edfe21e7, rien de public)
- **NHL, pas de données de match gratuites :**
  - balldontlie demande une offre payante pour la NHL (401). Ses prix au 20 déc. : All-Star
    9,99 $/mois par ligue, GOAT 39,99 $ ; le détail des champs par offre n'est pas publié.
  - Les conditions de la NHL (29 oct. 2025) interdisent la collecte automatique.
  - Sans données, les cartes viennent des titres ; la page de match n'a ni score, ni périodes,
    ni classement.
  - Question posée à l'utilisateur.
- **NFL :** dans l'offre gratuite de balldontlie.
- **Quota :** environ 60 unités par jour pour la NHL et 75 pour la NFL, pas 30 par chaîne. C'est
  135 sur 6 000.
- **Poids :** +66 ko, le flux passe à environ 1,65 Mo.
- **Résumés en français sur la chaîne NHL** (« Canadiens vs Sabres 18/12/26 | Faits saillants ») :
  écartés pour l'instant ; ils pourraient servir de version française.
- **Décision de l'utilisateur (20 déc.)** :
  - scores de la NHL : « Wikipédia » (plutôt que balldontlie payant ou une NHL sans score) ;
  - résumés NHL en français : « Oui », comme version française.

## NHL par Wikipédia, mesures d'android (20 déc., branche nhl-wikipedia efaf0898, fermée)
- **Ce qui est lu :** les 32 pages de saison, soit 1 344 matchs. Le classement vient du modèle
  « 2026–27 NHL standings ».
- **Fraîcheur, mesurée le 20 déc. vers 1 h UTC :**
  - tous les scores sont là jusqu'au 9 déc. ;
  - ensuite ils manquent de plus en plus : 12 sur 13 le 12 déc., 6 sur 8 le 17, 3 sur 9 le 19 ;
  - cinq pages d'équipe n'avaient pas bougé depuis 8 à 10 jours.

  Un score NHL peut donc manquer plusieurs jours.
- **Fiabilité :** 5 désaccords entre deux pages sur 555 matchs joués. Dans le doute, pas de score.
- **Coût :** 24 à 48 requêtes par jour à Wikipédia, rien sur le quota YouTube.
- **Version française :** seuls « Canadiens » et « Sénateurs » ont été vus en français ; un nom
  français inconnu est écarté.
- **Les playoffs (avril) ne sont pas encore lus :** à prévoir avant mi-avril 2027.
