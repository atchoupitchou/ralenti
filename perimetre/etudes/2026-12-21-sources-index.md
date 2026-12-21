# Les sources croisées de l'index : les 9 ligues et les 6 coupes

**Décision de l'utilisateur (21 déc.), relayée par android (t1q), ses mots :** « l'index des
matchs doit être construit sur un croisement de sources : wikipedia, l'organisateur de la
compétition, une api gratuite (en attendant une payante), un journal sportif. »

**Contexte :** Paris FC – Sochaux (Coupe de France, 20 déc.) a été rangé sous le PSG. Android l'a
corrigé (1108ad7b).

**Demande d'android :** par compétition, les sources gratuites des quatre familles que le robot
a le droit de lire, avec l'adresse du calendrier et ce qu'elle donne.

**Comment j'ai vérifié (21 déc.) :**
- avec l'agent du robot, `ralenti-crawler (+https://ralenti.app)` ;
- en lisant le robots.txt et les conditions d'utilisation de chaque site, et en appelant chaque
  adresse pour de vrai ;
- sans compte, sans contournement d'un blocage, sans quota YouTube.

**Le budget du robot :** un passage dure au plus 7 minutes, donc quelques appels par heure et par
source.

## En bref
- **Wikipédia et les API gratuites passent partout. Les organisateurs presque jamais, les
  journaux jamais.**
  - Sur 15 compétitions, une seule source d'organisateur est permise : le calendrier ICS de la
    Liga Portugal, et encore, sous réserve.
  - Aucun journal sportif ne permet la lecture automatique.
- **Les 9 ligues peuvent croiser 3 sources ou plus.** Ce sont football-data.org,
  fixturedownload.com, OpenLigaDB et Wikipédia.
- **4 coupes n'ont qu'une source : Wikipédia.** Ce sont la FA Cup, la Carabao Cup, la Coupe du Roi
  et la Coppa Italia. Le Pokal en a deux (Wikipédia et OpenLigaDB), la Coupe de France aussi
  (Wikipédia et TheSportsDB).
- **Deux trous à soumettre à l'utilisateur :**
  - la famille « journal sportif » : aucun n'est permis ;
  - la famille « organisateur » : sans un accord écrit, on ne peut pas en lire un seul.

## Les sources, famille par famille

### 1. Wikipédia (CC BY-SA, citer la source)
- **Ce que dit le robots.txt :** `/wiki/` est permis, mais `/w/` (donc `/w/api.php`) est interdit
  pour `User-agent: *`.
  - `cups.py` et `mma.py` lisent aujourd'hui `/w/api.php?action=parse`.
  - L'API est faite pour les robots qui suivent l'étiquette de Wikimedia : l'UA avec un contact,
    c'est déjà le cas. Mais `…/wiki/<Page>?action=raw` passe aussi par le robots.txt et donne le
    même wikitext.
  - **Je propose de passer à `?action=raw`,** pour n'avoir rien à expliquer.
- **Ce que la page donne dépend de la langue :**

| Compétition | Page | Donne |
|---|---|---|
| LaLiga | `es.wikipedia.org/wiki/Primera_División_de_España_2026-27` | Journées : clubs, date, heure espagnole, score |
| Eredivisie | `nl.wikipedia.org/wiki/Eredivisie_2026/27_(mannenvoetbal)/Wedstrijden` | `Footballbox2` : date, heure, clubs, score |
| Serie A | `it.wikipedia.org/wiki/Serie_A_2026-2027` (« Calendario ») | Clubs, date sans heure, score |
| Premier League, Bundesliga, Ligue 1, Liga Portugal, Brasileirão | les pages en/de/fr/pt de la saison | Grille des scores seulement, sans date : sert à confirmer un score |
| Ligue des champions | `en.wikipedia.org/wiki/2026–27_UEFA_Champions_League_league_phase` (puis les phases suivantes) | Date, heure CET, score |
| FA Cup, Carabao Cup | `en…/2026–27_FA_Cup`, `en…/2026–27_EFL_Cup` | Boîtes de match par tour : date, heure avec fuseau, score |
| Coupe du Roi | `en…/2026–27_Copa_del_Rey` | Date, ou une plage de dates tant que l'heure n'est pas fixée ; score |
| Coppa Italia | `it…/Coppa_Italia_2026-2027_(fase_finale)` et `…_(turni_eliminatori)` | Date, heure CET, score |
| DFB-Pokal | `de…/DFB-Pokal_2026/27` | Date, heure allemande, score, tour |
| Coupe de France | `fr…/Coupe_de_France_de_football_2026-2027` | Rencontres par tour : date, heure, score, tirs au but |

### 2. L'organisateur
| Organisateur | Ce qui existe | Verdict |
|---|---|---|
| **Liga Portugal** | `https://www.ligaportugal.pt/calendars-ics/ligaportugalbetclic.ics` : 306 matchs, heure UTC, journée, stade, sans score. 23:00Z quand l'heure n'est pas fixée. Robots : tout permis | **Possible :** le flux est publié pour qu'on s'y abonne, mais les conditions disent « uso pessoal e não comercial ». À confirmer |
| UEFA | `match.uefa.com/v5/matches?competitionId=1&seasonYear=2027` : JSON sans clé, complet | Interdit par les conditions (robots, spiders, scripts) |
| LFP (Ligue 1) | `ma-api.ligue1.fr/championship-matches/…` : JSON sans clé | Interdit (réutilisation sans accord) |
| Lega Serie A (et Coppa Italia) | `api-sdp.legaseriea.it/v1/serie-a/football/seasons/…/matches` : JSON complet | Interdit (« data mining, robot »), sauf accord écrit |
| LaLiga | `__NEXT_DATA__` des pages de journée | Usage personnel seulement |
| Premier League | API Pulselive sans clé | Interdit (« creating a database ») |
| DFL, DFB, Eredivisie CV, CBF | — | Interdit, ou API fermée |
| FA, EFL | — | Widgets Opta sous licence, API interne |
| FFF, RFEF | — | Bloquent notre robot (403) |

### 3. Les API gratuites
| Source | Couvre | Donne | Conditions | Verdict |
|---|---|---|---|---|
| **football-data.org** (clé déjà en place) | Les 9 ligues, aucune coupe | Tout, dont les reports (POSTPONED), en UTC ; scores un peu en retard sur l'offre gratuite | Silencieuses | **OK** (source actuelle) |
| **fixturedownload.com** `…/feed/json/<ligue>-2026` | Premier League, LaLiga, Liga Portugal, Serie A, Bundesliga, Ligue 1, Eredivisie, Ligue des champions ; pas les coupes | Clubs, heure UTC, journée, score à jour (par exemple 155 sur 380 en Serie A le 21 déc.) | Robots `Allow: /`, conditions introuvables | **OK sous réserve** : la deuxième source des ligues, sans clé |
| **OpenLigaDB** `api.openligadb.de/getmatchdata/{bl1,dfb,ERE}/2026` | Bundesliga, DFB-Pokal, Eredivisie | Heure locale et UTC, journée ou tour, score, match terminé | ODbL, gratuit pour un usage non commercial. Il faut afficher « Daten von OpenLigaDB, ODbL », peu d'appels | **OK** : ajouter la mention de la source (pied de page) |
| TheSportsDB (clé de test « 123 ») | En principe tout, Coupe de France comprise | `eventsround` donne une journée entière | Permises | **Peu fiable :** la clé « 3 » est coupée, la « 123 » est limitée à 15 matchs par saison, et elle a renvoyé des 429 dès le 5ᵉ appel. Secours seulement |
| openfootball (CC0) | Premier League, LaLiga, Liga Portugal, Serie A, Ligue 1, Eredivisie, Brasileirão ; pas les coupes | Saisi à la main, des semaines de retard sur les scores | CC0 | Secours, pour le calendrier seulement |
| API-Football | — | Il faut un compte, et l'offre gratuite ne couvrirait que les saisons passées | — | Non |

### 4. Les journaux sportifs
**Aucun n'est permis.**

| Statut | Journaux |
|---|---|
| Conditions qui interdisent la lecture automatique ou la réutilisation | BBC Sport, The Guardian, AS, Mundo Deportivo, Gazzetta, Corriere dello Sport, Tuttosport, 20 Minutes, Le Parisien, Globo (probable) |
| Bloquent notre robot | L'Équipe, Ouest-France, kicker, De Telegraaf, Marca, O Jogo |
| Données chargées en JavaScript, depuis des fournisseurs sous licence | Sport1, sportschau, NOS, Record |
| Conditions permissives mais données derrière `/livewire`, interdit par le robots.txt | A Bola |
| Restent à vérifier | **Lance!** (Brasileirão, Ligue des champions) : robots `Allow: /`, aucunes conditions trouvées, heure de Brasília sans fuseau, statut inutilisable. **Sky Sports** (Premier League) : robots permis, conditions illisibles par notre robot |

## Ce que chaque compétition peut croiser aujourd'hui
| Compétition | Sources permises | Combien |
|---|---|---|
| Premier League | football-data.org, fixturedownload, Wikipédia (scores) | 3 |
| LaLiga | football-data.org, fixturedownload, es.wikipedia | 3 |
| Serie A | football-data.org, fixturedownload, it.wikipedia (sans heure) | 3 |
| Bundesliga | football-data.org, fixturedownload, OpenLigaDB, Wikipédia (scores) | 4 |
| Ligue 1 | football-data.org, fixturedownload, Wikipédia (scores) | 3 |
| Eredivisie | football-data.org, fixturedownload, OpenLigaDB, nl.wikipedia | 4 |
| Liga Portugal | football-data.org, fixturedownload, ICS Liga Portugal (à confirmer), Wikipédia (scores) | 3 à 4 |
| Brasileirão | football-data.org, openfootball, Wikipédia (scores) ; Lance! à vérifier | 3 |
| Ligue des champions | football-data.org, fixturedownload, en.wikipedia | 3 |
| DFB-Pokal | Wikipédia, OpenLigaDB | 2 |
| Coupe de France | Wikipédia, TheSportsDB (peu fiable) | 1 à 2 |
| FA Cup, Carabao Cup, Coupe du Roi, Coppa Italia | Wikipédia | **1** |

**Pour une coupe, un second contrôle sans source de plus :** les deux clubs d'une fixture de coupe
doivent exister dans nos clés. Un club de Ligue 1 ou de Ligue 2 est connu, et un club amateur doit
être nommé tel quel, jamais rapproché d'un club voisin. C'est la règle qui aurait évité Paris FC
→ PSG. Elle est à confier à android avec le reste.

## Ce que je propose
1. **Android croise dès maintenant ce qui est permis :**
   - football-data.org et fixturedownload pour les ligues ;
   - OpenLigaDB pour la Bundesliga, le Pokal et l'Eredivisie, avec la mention « Daten von
     OpenLigaDB, ODbL » à ajouter au site et à l'appli ;
   - Wikipédia par `?action=raw` ;
   - **la règle de croisement :** un match entre dans l'index s'il est vu par deux sources. Avec
     une seule source (les coupes), il entre, mais il est marqué « source unique » dans l'admin.
2. **Deux questions pour l'utilisateur :**
   - **Les journaux :** aucun ne permet la lecture automatique. Faut-il laisser cette famille de
     côté, ou écrire pour demander une autorisation ? A Bola (conditions déjà ouvertes à la copie
     avec citation) et Lance! sont les plus faciles.
   - **Les organisateurs :** leurs données sont les meilleures mais interdites. Faut-il écrire à
     l'UEFA, à la LFP et à la Lega Serie A pour demander un accord écrit, en commençant par la
     Lega Serie A, que ses conditions prévoient ? Envoyer ces lettres demande son accord.

## Suite du 21 déc.
- **Fait par android (d7079943) :**
  - fixturedownload est croisé avec football-data.org sur les 8 ligues : 73 matchs identiques sur 73
    dans la fenêtre du jour ;
  - les différences sont dans `index.json`, à la clé « cross » ;
  - trois noms sont à ajouter (R. Racing Club, RC Deportivo, Académico).
- **La règle des coupes est en place :**
  - le nom entier d'un club est essayé avant tout raccourci (1108ad7b) ;
  - `cup_doubles` signale un club qui apparaît deux fois dans le même tour.
- **Wikipédia, on garde l'API.** Je me range à l'avis d'android :
  - l'étiquette de Wikimedia pour les robots demande justement l'API : un UA avec contact,
    `maxlag`, plusieurs titres par appel, les numéros de révision ;
  - le `Disallow: /w/` du robots.txt vise l'exploration des pages ;
  - `?action=raw`, page par page, ferait plus d'appels.
- **À trancher avec l'utilisateur : match.uefa.com.**
  - Le robot le lit aujourd'hui pour la Ligue Europa, la Conférence, la Ligue des nations, et pour
    les détails des matchs.
  - Les conditions de l'UEFA interdisent les « robots, spiders, or scripts ».
  - **Il existe des remplaçants permis pour le calendrier :**
    - fixturedownload, avec `europa-league-2026` (144 matchs), `conference-league-2026` (108) et
      `nations-league-2026` (164), heure UTC et scores ;
    - en.wikipedia pour les phases à élimination directe ;
    - football-data.org pour la Ligue des champions.
  - **Ce qui serait perdu :** les détails des matchs.
  - **Deux choix :** remplacer l'UEFA maintenant, ou garder l'UEFA le temps de lui demander un
    accord écrit.
- **Décision de l'utilisateur (21 déc.), ses mots :** « on garde l'UEFA tant qu'on en fait un usage
  "fair". les dispositifs anti-robot ne sont pas tant pour empêcher toute lecture automatisée de
  robot mais c'est avant tout une mesure de protection pour éviter que seuls les robots utilisent la
  bande passante du site de l'UEFA. »
  - **Ce que veut dire un usage « fair » :** peu d'appels, avec un cache ; l'UA du robot avec
    contact ; aucune reprise des textes ni des images de l'UEFA.
  - **La surveillance :** fixturedownload reste le croisement et le secours, au cas où l'UEFA
    bloquerait le robot.

## Les organisateurs en usage « fair » (21 déc.)
**Décision de l'utilisateur, ses mots :** « oui, même usage "fair" pour les autres organisateurs de
compétition : on ne "pompe" pas les informations de manière répétée, on cherche avant tout à obtenir
une source officielle de qualité qui nous servira ensuite à croiser d'autres signaux faibles (wiki,
presse, RS si besoin). on n'utilise avant tout les informations factuelles, on n'enfreint pas leur
propriété intellectuelle. on n'aspire pas les données de leurs articles par exemple. »

**Les règles d'usage, pour android :**
- **Seulement les faits :** clubs, date, heure, tour ou journée, statut, score. Jamais de textes,
  d'images, d'articles ni de logos venus de leurs sites.
- **Peu d'appels :**
  - le calendrier une fois par jour ;
  - les jours de match, les rencontres du jour seulement, et pas plus d'un appel par heure et par
    organisateur ;
  - avec un cache.
- **L'UA du robot avec contact.** Pas de contournement : un site qui bloque (403, 401, session ou
  clé exigée) reste à l'écart.
- **L'organisateur est la source de référence, et les autres sont des signaux** (Wikipédia,
  football-data.org, fixturedownload, plus tard la presse). Une différence entre eux va dans
  `index.json`, à la clé « cross ».

**Ce qui devient lisible, par compétition :**

| Organisateur | Adresse (relevée le 21 déc.) | Compétitions |
|---|---|---|
| Lega Serie A | `api-sdp.legaseriea.it/v1/serie-a/football/seasons/<saison>/matches` (saisons `serie-a::Football_Season::ed7fdc2a…` et `…833a804d…` pour la coupe) | Serie A, **Coppa Italia** (qui passe ainsi de 1 à 2 sources) |
| LFP | `ma-api.ligue1.fr/championship-matches/championship/1/game-week/{N}` | Ligue 1 |
| Premier League | `sdp-prem-prod.premier-league-prod.pulselive.com/api/v2/matches?competition=8&season=2026` | Premier League |
| LaLiga | `__NEXT_DATA__` de `laliga.com/laliga-easports/resultados/2026-27/jornada-N` (URL espagnoles : le robots.txt bloque `/en-*`) | LaLiga |
| DFL | état JSON `ng-state` de `bundesliga.com/de/bundesliga/spieltag` | Bundesliga |
| Liga Portugal | `ligaportugal.pt/calendars-ics/ligaportugalbetclic.ics` | Liga Portugal (pas de score) |
| UEFA | `match.uefa.com` (déjà lu) | Ligue des champions, Ligue Europa, Conférence, Ligue des nations |

**Ce qui reste fermé :**
- la FFF (Coupe de France) et la RFEF (Coupe du Roi) bloquent notre robot ;
- l'API de la CBF (Brasileirão) exige une session ;
- la FA et l'EFL ne passent que par des widgets sous licence ou une API dont l'hôte nous refuse ;
- l'Eredivisie et le DFB (Pokal) n'ont rien de lisible côté serveur.

FA Cup, Carabao Cup et Coupe du Roi restent donc à une seule source : Wikipédia.

**La presse** reste un signal faible, comme le dit l'utilisateur. Demander une autorisation aux
journaux n'est plus nécessaire pour avancer.
