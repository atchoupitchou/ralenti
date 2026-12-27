# Ce que touche chaque type d'ajout

Pour chiffrer une proposition avant de la lancer, et pour la passer aux autres agents sans rien
oublier. « Android » = agent de `main` (crawler, appli Android, pages de
matchs, releases) ; « web » = agent de la branche `web` (appli web, site d'installation). Leurs
adresses herdr sont dans le `CLAUDE.md`. Les versions suivent la règle du `CLAUDE.md` : le 2e chiffre pour ce que
l'utilisateur voit, le 3e pour les corrections.

**Toute proposition qui ajoute quelque chose au site ou aux applis dit si l'interface doit changer,**
avec l'avis d'ux (consigne de l'utilisateur, 11 décembre 2026 : « de manière générale, les ajouts sur
le site web doivent être accompagnés d'une réflexion sur la nécessité ou non d'une nouvelle interface
utilisateur. »). Une section « Interface » dans la proposition : ce que l'ajout change à l'écran,
« rien » compris, et ce qu'en pense ux. Quand l'ajout touche la mise en page, ux prépare des
maquettes et l'utilisateur choisit avant toute publication.

## Une compétition

Exemple suivi : Thai League 1, V.League 1, ASEAN Cup (8 décembre 2026, une demi-journée).

**Étude (périmètre)**
1. Chercher les chaînes : API YouTube `search` (pays, langue, depuis un mois), puis pour chaque
   candidate ses 50 dernières vidéos : part de résumés, durée médiane, pays autorisés
   (`regionRestriction`), intégrables (`status.embeddable`), délai de publication.
2. Officielle ou non ; doublons entre chaînes d'un même groupe.
3. Volume : matchs par semaine, part couverte, saison (dates de début et de fin, trêves).
4. Quota : environ 100 unités par jour et par chaîne ajoutée, sur 10 000.
4 bis. **Calendrier (index)** (décision de l'utilisateur, 22 décembre 2026 : « s'applique également aux
   compétitions à venir ») : dire quelle source gratuite donne ses matchs (Wikipédia, API libre,
   organisateur qui le permet), si une deuxième peut la croiser, et ce qui reste en mode titres.
   Pas d'API payante. Méthode : `perimetre/propositions/2026-12-22-calendriers-mode-titres.md`.
5. Préréglages (décidés le 9 décembre 2026, détail dans `ux/etudes/2026-12-09-prereglages-ligues.md`) :
   dire dans lesquels elle entre. **L'essentiel** = les 5 grands championnats et la Ligue des
   champions ; **Scout** = tout le foot d'Europe et d'Amérique, plus l'Arabie saoudite, la
   Turquie et la J1 League japonaise (décidé le 9 décembre 2026) ; **Tout** = toutes. Dire aussi si elle devient « la ligue du pays » ajoutée d'office
   à L'essentiel et à Scout (exemple : TH → thaileague). Une compétition hors de ces règles (Qatar,
   Australie, Corée…) n'entre que dans Tout, sauf si l'utilisateur en décide autrement.
6. Langue (règle de l'utilisateur du 9 décembre 2026, transmise par ux) : si la langue officielle
   du pays de la ligue n'est pas encore une langue de Ralenti, **on crée la traduction** de l'appli
   Android, de l'appli web et du site. Ce sont alors les étapes de « Une langue d'interface »
   ci-dessous, avec en plus :
   - des polices qui ont l'écriture (le grec, le japonais et le coréen manquent aux nôtres ; l'arabe
     demande aussi une mise en page de droite à gauche) ;
   - la mise en page des textes longs ;
   - une relecture UX, et si possible une relecture par une personne de langue maternelle.

   Le dire dans la proposition, avec son coût.

**Travail (Android)**
1. `backend/highlights/catalog.py` : la ligue (`LEAGUES` : clé, nom, sport, couleur), les
   chaînes (`SOURCES`, `SHORT_NAMES`).
2. `backend/highlights/teams.py` : les clubs de la saison, avec toutes les graphies vues dans les
   titres (y compris dans d'autres écritures : thaï, arabe…).
3. `backend/highlights/classify.py` : mots-clés de la ligue (`LEAGUE_KEYWORDS`, ou `CUPS` pour une
   coupe), rejets (divisions inférieures, coupes nationales, jeunes, femmes, autres sports),
   `KEYWORD_ONLY` si ses clubs portent des noms de clubs d'autres sports.
4. `backend/highlights/rounds.py` : nombre de clubs (`SIZES`), début de saison si ce n'est pas
   le 1er août ; `matches.py` si football-data.org la couvre (manches, pages de matchs).
5. Tests sur de vrais titres (`backend/tests/test_classify.py`), crawl local sur une copie de la
   base de production, vérifier le nombre de clubs trouvés.
6. Appli : code court du rail TV (`ui/Home.kt`, `leagueCode`), liste hors ligne
   (`ui/Settings.kt`), ligues présélectionnées si elle devient la ligue d'une langue
   (`data/Prefs.kt`, `defaultLeagues`).
7. Site : rien (la liste des compétitions vient du catalogue) ; README si les totaux changent.
8. Release si l'appli change ; sinon le flux suffit (en ligne au passage suivant, 15 min).

**Travail (web)** : présélection par langue si besoin ; le reste (nom, couleur, clubs) vient du
flux.

### Cas en cours : l'Amérique du Nord (NHL, NFL, puis MLB), confiée le 20 déc. 2026

- **Décision de l'utilisateur** (20 déc. 2026) : « oui, rédige et demande les maquettes à ux ».
  Aux deux questions d'ux : « 1. oui, un groupe Amérique du Nord. 2. Oui. »
- **Ce que couvre ce oui :** confier, puis publier dès son bon. Après le test, android pose la
  question de la mise en ligne publique, avec l'avis d'ux.
- **Proposition :** `propositions/2026-12-20-amerique-du-nord.md`.
- **Maquettes à suivre :** https://claude.ai/artifact/VEBRyzMmAgHMzdzFUstSYk (branche ux,
  `ux/maquettes/amerique-du-nord/`).

| Ligue | Clé, sport | Chaîne | Pays | Lecteur | Titres | Quand |
|---|---|---|---|---|---|---|
| NHL | `nhl`, hockey | NHL, UCqFMzb-4AUf6WAIbl132QKA | partout sauf RU et BY | intégré | « Islanders vs. Golden Knights \| NHL Highlights \| Dec 18, 2026 », 10 min, environ 56 par semaine | maintenant |
| NFL | `nfl`, football américain | NFL, UCDVYQ4Zhbm3S2dlz7P1GBDg | partout | intégré | « San Francisco 49ers vs Los Angeles Chargers Highlights \| 2026 NFL Season Week 15 », 14 min | maintenant : playoffs en janvier, Super Bowl mi-février |
| MLB | `mlb`, baseball | MLB, UCoLrcjPV5PbUrUyXq5mjc_A | partout | intégré | « … Game Highlights », à vérifier à la reprise | fin mars 2027, après la décision sur les 2 Mo |

- **Explorer et Réglages :**
  - un seul groupe « Amérique du Nord » pour la NBA, la NHL, la NFL et la MLB ;
  - la NHL et la NFL cochées d'office aux États-Unis et au Canada, comme la NBA.
- **Écriture des scores, comme sur les maquettes :**
  - « visiteur @ domicile », comme pour la NBA ;
  - hockey : « prol. » ou « t.a.b. » sous le score ;
  - NFL : la semaine, et les jours du match (jeudi, dimanche, lundi) ;
  - MLB : « m. 2/3 » pour le 2e match d'une série de trois, et « 11 manches » quand il y a des
    manches en plus ;
  - un tableau des points par période, quart-temps ou manche.
- **Les chaînes publient aussi autre chose, à écarter :**
  - NHL : les buts seuls et les émissions ;
  - NFL : les clips, la draft, les actualités ;
  - MLB : les rétrospectives et les signatures (les titres disent « career highlights »,
    « best… »).
- **Données des matchs** (calendrier, scores, séries), au choix d'android :
  - balldontlie, déjà utilisé pour la NBA, s'il couvre ces ligues dans l'offre gratuite ;
  - sinon `api-web.nhle.com` et `statsapi.mlb.com`, après avoir lu leurs conditions.
- **Scores de la NHL : Wikipédia** (l'utilisateur, 20 déc. : « Wikipédia »). balldontlie fait
  payer la NHL, et les conditions de la NHL interdisent la collecte. On lit les pages de
  saison des équipes, par exemple « 2026–27 Montreal Canadiens season », section « Schedule and
  results », par l'API de Wikipédia et avec un User-Agent générique, comme pour le tennis :
  - on y trouve la date, l'adversaire, le score, « OT » ou « SO », et le bilan ;
  - le classement vient de la page « 2026–27 NHL season » ;
  - il n'y a pas le détail par période : le tableau de la maquette tombe pour la NHL ;
  - si une page est en retard, la carte reste sans score.
- **Résumés NHL en français : oui, comme version française** (l'utilisateur, 20 déc. : « Oui »).
  Ils viennent de la même chaîne, avec des titres comme « Canadiens vs Sabres 18/12/26 | Faits
  saillants ».
- **Coût :** environ 60 unités de quota par jour pour la NHL et 75 pour la NFL, mesurées par
  android ; le flux pèse +66 ko. La MLB attend la décision sur les 2 Mo.
- **Pas de nouvelle langue.**
- **Après :** les diffuseurs canadiens (Sportsnet, TSN), comme diffuseurs domestiques, dans un
  second temps.

### Cas en cours : l'admin privé (admin.ralenti.app), étapes 1 et 2, confié le 20 déc. 2026

- **Décision de l'utilisateur** (20 déc.) : « oui pour l'admin, lance les étapes 1 et 2. » Il
  ajoute : « je voudrais avoir une visualisation de la feuille de route, celle tenue par
  orchestre, avec les prochains objectifs, les projets en retard ».
- **Proposition :** `propositions/2026-12-20-admin.md`.
- **Règles :**
  - lecture seule ;
  - 0 € et 0 unité de quota ;
  - rien de privé dans le dépôt ni dans les journaux de GitHub ;
  - les adresses IP sont comptées en mémoire, jamais gardées.

| Qui | Quoi | Quand |
|---|---|---|
| ux (t1w) | La maquette, téléphone d'abord. En tête : « qu'ai-je à décider aujourd'hui ? » (la section « En attente de l'utilisateur » de la feuille de route). Puis **la feuille de route en image : les prochains objectifs, datés, et les projets en retard en rouge**. Puis l'audience : appareils par jour face au seuil de 100, visites par pays, page et origine, Google, APK. Puis les budgets du robot. Ensuite, le choix de l'utilisateur | maintenant |
| android (t1q) | Le compteur de quota YouTube dans le robot (unités par passage et par jour du Pacifique, le jour où Google remet le compteur à zéro). Un fichier de chiffres par passage sur la branche d'état : unités, durée, taille de `feed.json`, réussite ou échec | maintenant, sans attendre la maquette |
| web (t17) | `cloudflare/admin/` : le programme Cloudflare qui sert la page depuis un espace R2 privé, avec `workers_dev = false` et `preview_urls = false`. Le script qui fabrique la page toutes les heures sur notre machine et l'envoie dans l'espace R2 (point de départ : mes scripts d'audience, que je fournis). La phrase de la page de confidentialité sur le décompte des appareils | la plomberie maintenant, l'affichage après la maquette choisie |
| orchestrateur (t1z) | Rendre la feuille de route lisible par le script. Une colonne de date au format `2026-12-27` dans « Prévu » et « En cours » : une échéance quand il y en a une. Les noms de sections inchangés | maintenant |
| l'utilisateur | Créer l'application Cloudflare Access sur `admin.ralenti.app` avec son e-mail. Créer une clé R2 limitée à l'espace de stockage de l'admin, en écriture | quand web le lui demande |

- **Ce que montrent les étapes :**
  - **Étape 1 :**
    - ce qui attend l'utilisateur ;
    - la feuille de route : prochains objectifs, projets en retard (échéance passée, ou ligne
      « En cours » sans nouvelle depuis plus de 7 jours) ;
    - les appareils distincts qui lisent `feed.json` par jour, face au seuil de 100, sans nos
      deux TV de test ni les robots ;
    - les visites de Web Analytics par pays, page et origine ;
    - Search Console : courbe, principales recherches et pays ;
    - les téléchargements de l'APK depuis un navigateur.
  - **Étape 2 :**
    - le quota du jour face à 6 000 ;
    - la durée des passages face à 7 min ;
    - la taille du flux face à 2 Mo ;
    - les passages en échec sur 7 jours.
- **Les chiffres du site sont gardés jour par jour par le script** (des totaux, sans adresses),
  parce que Cloudflare n'en garde que 31 jours.
- **Avant d'y mettre des données, ux vérifie que la porte tient :**
  - sans être connecté, `admin.ralenti.app` demande le code ;
  - aucune adresse `workers.dev` ni `r2.dev` ne répond.

## Une coupe nationale (en plus de « Une compétition »)

En cours : les coupes des cinq grands, à intégrer le week-end du 19–20 décembre 2026. t1z
coordonne ; android part des études de scope et des maquettes d'ux.

- **Les chaînes :** `perimetre/etudes/2026-12-18-coupes.md`. Décision de l'utilisateur (19 déc.,
  via t1z) : « j'attends naturellement l'intégration des 5 coupes. de leur diffuseur domestique,
  mais également des diffuseurs étrangers. si le diffuseur domestique oblige l'ouverture de
  youtube, alors ralenti enverra vers youtube, aucun problème avec cela. »
  - **Les six coupes entrent**, la DFB-Pokal comprise.
  - Chaque coupe a son diffuseur domestique et ses diffuseurs étrangers, chacun avec ses pays.
  - Une chaîne qui refuse le lecteur intégré ouvre YouTube (`embed=False` dans `catalog.py`).
  - **Sky Sport DE refuse le lecteur pour 11 de ses 16 vidéos de Pokal, mais pas pour les autres.**
    Il faut donc lire `status.embeddable` vidéo par vidéo, et pas seulement l'indicateur de la
    chaîne.

  Le tableau ci-dessous a été relevé le 19 déc. sur les vidéos publiées depuis le 1er nov.
  (API `videos.list`, clé études) :
  - **lecteur** : « intégré » si la vidéo se lit dans Ralenti, « YouTube » si elle ouvre YouTube ;
  - **nouvelle** : la chaîne n'est pas encore au catalogue (la clé proposée est entre
    parenthèses) ;
  - **les autres** sont déjà au catalogue : il suffit que le crawler range leurs titres dans la
    coupe.

  | Coupe | Chaîne | Rôle | Pays | Lecteur | Ce qu'elle publie |
  |---|---|---|---|---|---|
  | FA Cup | `facup` | officielle | partout | intégré | un résumé par match |
  | FA Cup | TNT Sports Football, nouvelle (`tntfoot`, UC4i_9WvfPRTuRWEaWyfKuFw) | domestique (avec la BBC) | partout | intégré | une compilation par tour (27 min) chez les hommes, un résumé par match chez les femmes |
  | FA Cup | `espnfc` | étranger | US, UM, VI | intégré | un résumé par match, 12–14 min |
  | FA Cup | `stansport` | étranger | AU | intégré | un résumé par match, 3 min |
  | FA Cup | beIN SPORTS NZ, nouvelle (`beinnz`, UCHb1M5Q_v4O42HP8s-ysP0A) | étranger | NZ (quelques-unes partout) | intégré | un résumé par match, 3 min (20 pour le 2e tour) |
  | FA Cup | `beinfr` | étranger | FR et outre-mer (13) | intégré | des résumés la saison passée ; le 3e tour se joue en janvier |
  | Carabao | `efl` | officielle | partout | intégré | un résumé par match |
  | Carabao | `skyfootball` | domestique | GB, IE, îles (6) | intégré | un résumé par match, 3 min |
  | Carabao | `golazo` | étranger | US | intégré | « Extended Highlights », 8 min |
  | Carabao | `beinau`, et `beinnz` (nouvelle) | étranger | AU ; NZ | intégré | un résumé par match, 3 min |
  | Carabao | ESPN Deportes, nouvelle (`espndeportes`, UC08mnbiC4FykqpHqbEWgFcg) | étranger | 45 pays | intégré | une émission par match, 12–14 min |
  | Carabao | `espnfans` ; ESPN MX, nouvelle (`espnmx`, UC4vmPjKs8tJM0HMd9JmgZ-g) | étranger | Amérique latine (17) | intégré | 7–10 min, les grands matchs |
  | Carabao | `beinfr` | étranger | FR et outre-mer (13) | intégré | un résumé par match, 8 min |
  | Carabao | `monomax` | étranger | TH | intégré | un résumé par match, 4 min |
  | Carabao | `ssport` | étranger | TR | **YouTube** pour 2 sur 3, intégré pour l'autre | quarts de finale, 6–11 min ; titre « İngiltere Lig Kupası » (relevé du 19 déc., signalé par android) |
  | Copa del Rey | `rfef` | officielle | partout | intégré | un résumé par match, ~3 min |
  | Copa del Rey | RTVE, Movistar Plus | domestique | — | — | rien sur YouTube |
  | Copa del Rey | `espnfc` | étranger | US, UM, VI | intégré | un résumé par match, 10–20 min |
  | Copa del Rey | ESPN Deportes (nouvelle), `espnfans` | étranger | Amériques (11, dont US et CA) | intégré | 11–16 min, les grands matchs |
  | Copa del Rey | `daznfr` | étranger | FR (parfois 14 pays francophones) | intégré | un résumé par match, 8–12 min |
  | Coppa Italia | `seriea` | officielle | 248 pays | intégré | un résumé par match |
  | Coppa Italia | Mediaset | domestique | — | — | rien sur YouTube |
  | Coppa Italia | `golazo` | étranger | US | intégré | « Extended Highlights », 8–12 min |
  | Coppa Italia | `daznfr` | étranger | FR et francophones (14) | intégré | un résumé par match, 8–9 min |
  | Coppa Italia | `skyfootball` | étranger | GB (6) | intégré | 3 min |
  | Coppa Italia | `novasports` | étranger | GR | intégré | 4–9 min |
  | Coupe de France | `beinfr` | domestique (diffuse depuis le 18 déc.) | FR et outre-mer (13) | intégré | des résumés par match la saison passée ; pour les 32es, rien que des annonces au 19 déc. : à revérifier après le 20 |
  | Coupe de France | France TV Sport, nouvelle (`francetv`, UCRm-DLbhzojKd10edotYxMg) | domestique | FR et outre-mer (13) | **YouTube** | des résumés la saison passée, rien depuis fin octobre : à revérifier après le 20 |
  | Coupe de France | `beinusa` | étranger | US, CA, PR | intégré | un résumé par match, 12 min, le soir même |
  | Coupe de France | `beintr` | étranger | TR | intégré | un résumé par match, 3–4 min, dès les 64es ; titre « Fransa Kupası » (relevé du 19 déc., signalé par android) |
  | DFB-Pokal | German Football, nouvelle (`germanfootball`, UC7am34-1rGU_ky1vWYnoOJQ) | officielle | partout | **YouTube** | un résumé par match, ~3 min (les 8 huitièmes) |
  | DFB-Pokal | `skyde` | domestique | DE, AT, LI, LU (quelques-unes AT, CH, DE) | **YouTube** pour 11 sur 16, intégré pour les autres | les 8 huitièmes, 1–2 min ; plus des interviews |
  | DFB-Pokal | `adsports` | étranger | 18 pays arabes | intégré | 6 huitièmes sur 8, 1–8 min |
  | DFB-Pokal | ESPN MX (nouvelle) | étranger | partout ou Amérique latine (17) | intégré | 2 huitièmes sur 8 |
  | DFB-Pokal | L'ÉQUIPE, nouvelle (`lequipe`, UCyIV8rkza5Uk_sJIhqilBvQ) | étranger | FR et outre-mer (12) | intégré | 2 huitièmes sur 8, 6 min |
  | DFB-Pokal | `beinfr` | étranger | FR et outre-mer (13) | intégré | 1er tour seulement (Bayern) |

  - **Noms des coupes en turc**, pour ranger les titres de `beintr` et `ssport` :
    - « Fransa Kupası » (Coupe de France), « İngiltere Lig Kupası » (Carabao) ;
    - et, s'ils apparaissent : « Federasyon Kupası » ou « FA Cup », « Kral Kupası » (Copa del
      Rey), « İtalya Kupası », « Almanya Kupası » (DFB-Pokal).

    Ni l'une ni l'autre n'a publié de FA Cup, de Copa, de Coppa ou de Pokal depuis fin novembre.
  - **Clubs déjà au catalogue :** chacun publie le résumé de ses propres matchs de coupe, dans
    tous les pays, avec le lecteur intégré :
    - Carabao : `mancity`, `everton`, `liverpool`, `sunderland`, `chelsea`, `spurs`,
      `astonvilla` ;
    - Copa del Rey : `barca`, `realmadrid`, `atleti` ;
    - DFB-Pokal : `bayern`, `leipzig`.
  - **Écartées :**
    - la FFF : ce sont des matchs entiers en direct, pour 45 à 60 pays sans diffuseur ;
    - beIN SPORTS (Moyen-Orient) : des magazines de 50 min, et le lecteur est refusé ;
    - la chaîne nordique d'ESPN (UCk8gzAOGprcGAFMWGzZ2zQw) : SE ou DK seulement, en suédois et
      en danois, deux langues que l'appli n'a pas ;
    - les chaînes qui republient sans droits (Sponitor, SPORT HD, PRS SOUL…).
  - **Huit chaînes nouvelles :**
    - `germanfootball`, `francetv`, `tntfoot`, `beinnz`, `espndeportes`, `espnmx`, `lequipe` ;
    - plus `facup`, `efl` et `rfef`, déjà entrées à l'étape 1.

    Elles coûtent environ 25 unités par jour chacune. Pour chacune, il faut que la vidéo arrive
    plus souvent qu'elle n'encombre : ESPN MX, ESPN Deportes et L'Équipe publient surtout autre
    chose.
  - **Limite :** la recherche part d'une adresse française, donc une chaîne étrangère qui bloque
    la France peut m'échapper. Les chaînes du catalogue, elles, ont toutes été relues par l'API.
- **Les tours, affiches, scores, tirs au but, dates, tirages et divisions :** Wikipédia, une page
  par coupe et par saison, lue par l'API MediaWiki comme le tennis et la Süper Lig. Le détail est
  dans `perimetre/methodes/fiches/coupes.md`.
  - **Pages anglaises** pour la FA Cup, la Carabao, la Copa del Rey et la Coppa Italia (modèle
    `Football box collapsible`).
  - **Page française** pour la Coupe de France (modèle `Feuille de match`) : la page anglaise a
    ses 32es vides.
  - **Divisions :** le niveau entre parenthèses après chaque club, « (3) », que la fiche traduit
    en sigles (N3, L2, L1…).
  - **Qualifié :** il est en gras. Les tours pas encore joués s'écrivent « A or B », ce qui donne
    le tableau final des maquettes.
- **Les maquettes :** `ux/maquettes/coupes/` (branche `ux`, ce02024), pas encore validées par
  l'utilisateur. Deux questions sont en attente : le tableau en arbre, et la coupe du pays par
  défaut.
- **Ce que la source ne donne pas :** un identifiant de match stable, sauf la feuille FFF pour la
  Coupe de France, et une date de tirage structurée (« tirage à venir » quand la phrase manque).

## Une langue de commentaire

1. Android : `LANGUAGES` dans `catalog.py`, mots d'un résumé dans la langue
   (`_HIGHLIGHT_RE`, `_EXTENDED_RE`…), et si l'écriture n'est pas latine, `normalize()` doit la
   garder.
2. Appli : `deviceLanguage()` et `defaultLeagues()` (`data/Prefs.kt`), nom et drapeau
   (`ui/Settings.kt`).
3. Web : même chose côté web (`FEED_LANGS`, drapeaux).
4. Pages de matchs : nom de la langue en français (`docs/site/matches.py`, `LANG`).

## Une langue d'interface

Exemple suivi : thaï et vietnamien (0.6.0).

1. Appli Android : `res/values-xx/strings.xml` avec toutes les clés de `values/`, `xx` dans
   `resourceConfigurations` (`tv/app/build.gradle.kts`, sinon Android ignore les textes) et dans
   `res/xml/locales_config.xml`.
2. Polices : Barlow et Big Shoulders couvrent le latin et le vietnamien, pas le thaï ni l'arabe ;
   vérifier le rendu (police système de repli, hauteur de ligne).
3. Appli web : ses propres textes, plus ceux qu'elle reprend de l'Android.
4. Site (agent web) : un bloc de textes dans `docs/site/build.py` (`LANGS`, `T`, `LANG_HINT`), puis
   `python3 docs/site/build.py`. Après publication depuis `main`, vider le cache Cloudflare de
   la nouvelle page.
5. Règle du `CLAUDE.md` (« every string exists in all N »), README.
6. Relecture par une personne de langue maternelle, avant toute communication dans le pays.

### Cas en cours : le chinois traditionnel (zh-Hant), confié le 20 déc. 2026

Décision de l'utilisateur (20 déc., via t1z) : « oui, lance le chinois traditionnel et
l'intégration des chaines taiwanaises des competitions qu'on couvre déjà, l'appli et /web suivront
dans la foulée ». Et le 19 déc. : « nom des clubs en latin ».
Proposition : `perimetre/propositions/2026-12-19-chinois-traditionnel.md`.

- **Ce que couvre ce oui :** confier, et intégrer sur le canal de test. La mise en ligne publique
  aura sa propre question à l'utilisateur, posée par android, avec l'avis d'ux et la relecture d'un
  natif.
- **La langue s'écrit pour Taïwan.** Un lecteur de Hong Kong la lit sans gêne.
  - Code : `zh-Hant`.
  - Android : `values-b+zh+Hant`, et `b+zh+Hant` dans `resourceConfigurations` et
    `locales_config.xml`. Les appareils réglés sur zh-TW ou zh-HK doivent tomber dessus ; un
    appareil en chinois simplifié (zh-CN) reste en anglais.
  - Site : le dossier `/zh-hant/`, sur le modèle de `/pt-br/`. Le `hreflang` est `zh-Hant`, avec
    `zh-TW` et `zh-HK` qui pointent vers les mêmes pages.
  - Nom dans le sélecteur de langue : 繁體中文.
- **Les noms de clubs, de joueurs et de combattants restent en lettres latines**, partout : cartes,
  pages de match, d'équipe, tableau des coupes. Les ligues peuvent garder leur nom habituel ; par
  exemple 英超 pour la Premier League est un choix de traduction, à relire par le natif.
- **Ordre :**
  1. **android :** les pages de match, d'équipe, de coupe et de MMA, et les actualités
     (`match_texts.py` et les autres tables `*_texts.py`). Elles deviennent la 15e langue du site.
  2. **android :** l'appli dans la foulée, dans la même version ou la suivante. Elle devient sa
     15e langue.
  3. **web :** /web, /tv et le site d'installation (`build.py`, `strings.web.json`), en même temps
     que l'appli.
- **Pas traduit au début :** les pages VPN, qui renvoient vers leur version anglaise. YouTube n'est
  bloqué ni à Taïwan ni à Hong Kong.
- **Écriture :**
  - pas de police chinoise à télécharger : on prend celle du système (PingFang TC, Microsoft
    JhengHei, Noto Sans CJK TC) ;
  - vérifier la coupure des lignes (`line-break: strict`, pas de coupure au milieu d'un nom latin)
    et la hauteur des cartes ;
  - **ux** le vérifie sur l'Android TV et sur /web avant la question de mise en ligne.
- **Les dates** s'écrivent à la chinoise : 12月20日, 週六.
- **Volume :** environ 4 000 mots sans les pages VPN.

**Deux chaînes taïwanaises, et seulement pour des compétitions déjà couvertes :**

| Clé proposée | Chaîne | Compétitions | Pays | Lecteur | Ce qu'il faut prendre |
|---|---|---|---|---|---|
| `videoland` | 緯來體育台, UC3P83RUWwKbZ4bkhNti4ZuQ | `nba`, `ufc` | TW seul | intégré | NBA : les titres « 【2026-27 NBA】… 全場賽事精華｜FULL GAME HIGHLIGHTS », environ 3 par jour. UFC : « 【UFC終極格鬥冠軍賽】… 賽事精華 » |
| `dazntw` | DAZN Taiwan, UCUQvHq78zYlM5Da79heC4Gw | `laliga` | TW seul | intégré | « 【西甲】第16輪 皇家馬德里 vs. 奧薩蘇納│Game Highlights », 5 min, toute la journée |

- **Les deux chaînes sont nécessaires**, parce qu'à Taïwan :
  - la NBA n'a aujourd'hui que 4 matchs sur 84 visibles : la chaîne de la NBA y est bloquée ;
  - LaLiga n'en a que 52 sur 97.
- **Les titres nomment les équipes en caractères chinois.** Le crawler a besoin d'alias chinois
  pour les 30 équipes NBA et les 20 clubs de LaLiga, par exemple 洛杉磯湖人 (Lakers) et 皇家馬德里
  (Real Madrid). Ces alias ne servent qu'à reconnaître les titres ; l'affichage reste en latin.
  Les combattants de l'UFC sont déjà écrits en latin dans les titres.
- **À écarter sur ces chaînes :**
  - les clips de moins d'une minute ;
  - les émissions (« NBA Daily », « NBA Podcast », « 緯來運動 STUDIO LIVE ») ;
  - le basket et le volley taïwanais (TPBL, lycées), le baseball (CPBL), la NFL.
- **Langue de commentaire `zh`** (« Une langue de commentaire » ci-dessus) :
  - mots d'un résumé : 精華, 全場賽事精華, 賽事精華 ;
  - `normalize()` doit garder les caractères chinois.
- **Quota :** environ 50 unités par jour pour les deux.
- **Hors de ce oui :** TPBL, CPBL, ELTA, Now Sports ; et le chinois simplifié.

## Une chaîne seule

1. Étude : comme pour une compétition, points 1 et 2.
2. Android : une ligne `Source(...)` ; si sa description commence par une pub, la marquer
   `check_description=False` ; graphies des clubs qui manquent.
3. Vérifier dans un crawl local que ses vidéos arrivent dans les bons matchs.

## Une plateforme (TV, magasin d'applis…)

1. Étude : part de marché dans les pays visés, ce que le navigateur ou le système sait lire
   (lecteur YouTube intégré, télécommande), règles du magasin (contenu YouTube, mises à jour
   hors magasin).
2. Selon le cas : appli web (agent web), APK (agent Android), ou nouvelle cible.
3. Site (agent web) : une puce d'appareil et ses étapes d'installation (`docs/site/build.py`, 8 langues).

## Un pays ou un marché

1. Langue d'interface et de commentaire (voir plus haut).
2. Compétitions locales, chaînes locales, et ce qui passe dans ce pays parmi les chaînes déjà
   suivies (pays autorisés des vidéos du flux).
3. Ligues présélectionnées pour la langue.
4. Comment les utilisateurs de ce pays installent des applis sur leur TV.

## Une façon de trouver des utilisateurs

1. Étude : où sont les gens visés, ce que ça coûte, ce que ça demande à l'appli ou au site (pages
   de matchs, référencement, liens à partager…).
2. Rien ne part en public sans l'accord de l'utilisateur.
