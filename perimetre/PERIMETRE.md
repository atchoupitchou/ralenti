# Ce que Ralenti couvre aujourd'hui

*État au 11 décembre 2026, appli 0.20.0 (premier lancement sans question : l'accueil s'ouvre directement, avec les grandes ligues et celle du pays ; calendriers officiels pour 17 compétitions, dont la NBA et la Süper Lig) ; avant : 0.19.0 (14 langues, dont l'arabe ; J1 en japonais), 0.13.0 (Belgique, Grèce, chaînes de clubs pour la C1, journal des nouveautés, canal de test). À tenir à jour à chaque ajout ou retrait.*

## En une phrase

Ralenti rassemble les résumés de matchs que les ligues, les clubs et les diffuseurs publient sur
YouTube, et lance la version qui convient le mieux : dans ta langue, à la durée que tu préfères,
visible dans ton pays. Gratuit, sans pub, sans compte.

## Langues

- **Interface (appli Android, appli web, site) : 14** depuis la 0.19.0 (10 décembre 2026) :
  - français, anglais, allemand, espagnol, italien ;
  - portugais du Portugal, portugais du Brésil (0.7.0) ;
  - thaï, vietnamien ;
  - japonais, néerlandais, turc, grec (0.17.0) ;
  - arabe, de droite à gauche (0.19.0).

  Le grec s'affiche dans la police du système, car nos polices n'ont pas de grec. Les traductions
  thaïe, vietnamienne, brésilienne, japonaise, néerlandaise, turque et grecque n'ont pas été relues
  par une personne de langue maternelle. Le journal des nouveautés est sur `ralenti.app/nouveautes/`.
- **À venir (règle du 9 décembre : une ligue apporte la langue de son pays) :**
  - le coréen, avec la K League, en février.
- **Commentaire des vidéos : 12.** Les langues de l'interface sauf le grec et le portugais du Brésil (compté avec le portugais) :
  français, anglais, allemand, espagnol, italien, portugais, thaï, vietnamien, néerlandais, turc,
  japonais (J1, 0.17.0), arabe.
- **Pages de matchs** (`ralenti.app/match/<ligue>/…`, 8 compétitions) : en français seulement, et elles répondent à la
  question « où voir ce match depuis la France ».

## Où on trouve Ralenti

| Support | Comment | Remarques |
|---|---|---|
| Android TV, Google TV | APK hors store, installé avec l'appli Downloader (`ralenti.app`) | Se met à jour seul depuis l'appli |
| Fire TV | Même APK, Downloader pris sur l'Amazon Appstore | |
| Téléphone et tablette Android | Même APK, interface téléphone | Téléchargé depuis le navigateur |
| TV Samsung (Tizen), LG (webOS) | Appli web dans le navigateur de la TV : `ralenti.app/tv` | Rien à installer, marque-page |
| iPhone, iPad | Appli web, « Sur l'écran d'accueil » depuis Safari | |
| Ordinateur | Appli web dans le navigateur | |
| Site | `ralenti.app`, en 12 langues (nl, tr, el depuis la 0.13.0) ; pages de matchs en français | Généré par `docs/site/build.py` |

Pas encore tenté : Play Store, Amazon Appstore (pour Ralenti lui-même), App Store, magasins
Samsung et LG, Roku, Apple TV.

Amazon Appstore, piste notée le 10 décembre 2026 sur un signal d'ux :
- **Pourquoi :** sur Fire TV, une appli installée hors magasin n'a que son icône carrée entre deux
  bandes grises ; une appli du magasin remplit la tuile. Le magasin est aussi un canal pour toucher
  les utilisateurs de Fire TV.
- **À étudier avant :**
  1. **Vega OS.** Depuis le Fire TV Stick 4K Select, les nouvelles clés Fire TV tournent sous
     Vega OS, un système Linux qui ne lit pas les APK, même installés à la main
     ([Amazon](https://developer.amazon.com/apps-and-games/blogs/2026/10/port-your-tv-app-to-react-native-with-adbt)).
     Notre APK ne marche que sur les Fire TV plus anciens (Fire OS). Pour Vega, il faudrait une
     appli React Native, ou une appli web si Vega en accepte.
  2. **La politique du magasin** sur les applis qui montrent des vidéos YouTube : la propriété
     intellectuelle et le contenu publié par des utilisateurs
     ([politique de contenu](https://developer.amazon.com/docs/policy-center/understanding-content-policy)).
  3. **Le compte développeur,** à faire avec la décision sur la forme de l'entreprise.

Les fichiers APK sont servis par `dl.ralenti.app`. Le flux (`feed.json`) est reconstruit toutes
les 15 minutes par GitHub Actions et servi par GitHub Pages derrière Cloudflare.

## Sports et compétitions : 3 sports, 31 compétitions, 86 chaînes

Mesuré dans le flux en ligne le 8 décembre 2026, appli 0.7.5. Le flux garde 4 journées par championnat (4 semaines quand la journée n'est pas connue), 2 semaines pour la NBA, et les tournois de sélections en entier : 1 154 matchs, 1,1 Mo.

| Compétition | Sport | Matchs dans le flux | Chaînes actives | Langues de commentaire |
|---|---|---|---|---|
| NBA (`nba`) | Basket | 81 | 7 | de, en, es, fr, pt, tr |
| Premier League (`epl`) | Football | 40 | 25 | en, es, fr, th, tr, vi |
| LaLiga (`laliga`) | Football | 33 | 11 | en, es, fr, pt, th, tr |
| Serie A (`seriea`) | Football | 45 | 12 | en, es, fr, it, pt, th, tr |
| Bundesliga (`bundesliga`) | Football | 41 | 11 | en, es, fr, pt, th |
| Ligue 1 (`ligue1`) | Football | 38 | 9 | en, es, fr, pt, th, tr |
| Eredivisie (`eredivisie`) | Football | 41 | 3 | en, nl, th, tr |
| Liga Portugal (`ligaportugal`) | Football | 40 | 6 | en, fr, pt, tr |
| Saudi Pro League (`saudi`) | Football | 41 | 3 | ar, en, tr |
| Süper Lig (`superlig`) | Football | 39 | 6 | en, es, fr, th, tr |
| Pro League belge (`proleague`), 0.13.0 | Football | 37 | 1 | fr, nl (37 sur 37 depuis le 9 déc.) |
| Super League grecque (`gsl`), 0.13.0 | Football | 18 | 4 | el |
| J1 League japonaise (`j1`), dans Scout, 9 déc. | Football | 37 | 1 | en |
| Thai League 1 (`thaileague`) | Football | 29 | 2 | th |
| V.League 1 (`vleague`) | Football | 27 | 2 | vi |
| Betclic Élite (`betclicelite`) | Basket | 31 | 1 | fr |
| EuroLeague (`euroleague`) | Basket | 42 | 4 | en, fr, tr |
| Champions League (`ucl`) | Football | 69 | 27 (15 chaînes de clubs en plus le 9 déc.) | en, es, fr, it, pt, th |
| Europa League (`uel`) | Football | 73 | 8 | en, es, fr, it, pt, th |
| Conference League (`uecl`) | Football | 72 | 5 | en, it, pt, th |
| Nations League (`unl`) | Football | 156 | 7 | en, es, it, pt, th |
| ASEAN Cup (`aseancup`) | Football | 0 | 0 | — |
| Top 14 (`top14`) | Rugby | 28 | 1 | fr |
| Six Nations (`sixnations`) | Rugby | 0 | 0 | — |
| Nations Championship (`nationschamp`) | Rugby | 28 | 2 | en, it |
| Liga MX (`ligamx`) | Football | 22 | 1 | es |
| MLS (`mls`) | Football | 40 | 3 | en, es |
| Liga Profesional, Argentine (`lpf`) | Football | 32 | 2 | es |
| Brasileirão (`brasileirao`) | Football | 40 | 2 | pt |
| Champions Cup (`championscup`) | Rugby | 12 | 2 | en, fr |
| Challenge Cup (`challengecup`) | Rugby | 9 | 1 | en, fr |

- Les coupes (Ligue des champions, Ligue Europa, Ligue Conférence, Ligue des nations, ASEAN Cup)
  sont reconnues au nom de la compétition dans le titre, quelle que soit la chaîne.
- Le Top 14, le Six Nations, le Nations Championship, la Betclic Élite et l'EuroLeague ne comptent
  que si le titre nomme la compétition (leurs clubs portent les noms de clubs de foot).
- L'ASEAN Cup a lieu tous les deux ans (2026 : du 24 juillet au 26 août) ; vide entre deux éditions.
- Le Six Nations se joue en février et mars.
- Ajoutés le 8 décembre 2026 (0.7.0) : Liga MX, MLS, Liga Profesional, Brasileirão, Champions Cup
  et Challenge Cup. Les quatre championnats d'Amérique s'arrêtent de mi-décembre à fin janvier.
  La Champions Cup et la Challenge Cup ont une seule chaîne : la version française n'est visible
  qu'en France, la version anglaise est bloquée en France.
- Les journées viennent de football-data.org (8 compétitions, plus le Brasileirão), des API
  officielles de l'UEFA, de l'EuroLeague et de la MLS, du jeu de fantasy de la Saudi Pro League,
  et des calendriers saisis à la main (`perimetre/calendriers/`, copiés dans
  `backend/highlights/calendars/`) pour la Süper Lig, la V.League, le Top 14, les coupes
  d'Europe de rugby et le Six Nations. Pas encore de journées pour la Liga MX et la Liga
  Profesional (calendriers 2027 attendus mi-décembre), ni pour la Thai League et la Betclic
  Élite (groupées par semaine). Les dates de la NBA 2026-27 sont estimées et à vérifier au
  printemps.

## Chaînes, par langue de commentaire

| Langue | Chaînes |
|---|---|
| English (`en`) | 32 : NBA (officielle), MLS (officielle), Premier League (officielle), Sky Sports Football, Sky Sports Premier League, NBC Sports, CBS Sports Golazo, beIN SPORTS USA, ESPN FC, DAZN Football, Bundesliga (officielle), Stan Sport, beIN SPORTS Australia, EuroLeague (officielle), SKWEEK, Six Nations Rugby (officielle), Nations Championship (officielle), Arsenal, Brentford FC, Brighton & Hove Albion, Chelsea FC, Coventry City, Everton, Fulham, Hull City, Liverpool FC, Man City, Manchester United, Newcastle United, Nottingham Forest, Sunderland AFC, Tottenham Hotspur |
| Français (`fr`) | 8 : beIN SPORTS France, DAZN France, CANAL+ Sport, Prime Video Sport France, NBA Extra - beIN SPORTS France, CANAL+ Sport Afrique, Ligue 1 McDonald's (officielle), TOP 14 (officielle) |
| Português (`pt`) | 6 : SPORT TV, Sporting CP, SL Benfica, CazéTV, NBA Brasil (officielle), ge tv |
| ไทย (`th`) | 4 : Monomax Sports, TrueVisions, AIS PLAY, Thai League (officielle) |
| Español (`es`) | 5 : LaLiga (officielle), DAZN España, ESPN Fans (LatAm), Liga MX (officielle), Liga Profesional (officielle) |
| Deutsch (`de`) | 3 : Sky Sport DE, Sportschau, DAZN Deutschland |
| Tiếng Việt (`vi`) | 3 : FPT Bóng Đá, FPT Bóng Đá Việt, V.League (officielle) |
| Türkçe (`tr`) | 2 : beIN SPORTS Türkiye, S Sport |
| détectée par vidéo (`multi`) | 2 : Serie A (officielle), EPCR (officielle, Champions Cup et Challenge Cup) |
| Italiano (`it`) | 1 : Sky Sport Italia |
| Nederlands (`nl`) | 1 : ESPN NL |
| العربية (`ar`) | 2 : Thmanyah Sports, AD Sports (Serie A, depuis le 14 décembre 2026 ; les résumés récents sont visibles partout, ceux des journées 12 à 14 limités à une vingtaine de pays arabes) |

Une chaîne n'entre que si elle publie des résumés de matchs reconnaissables dans le titre
(les deux équipes). Les chaînes de clubs de Premier League sont là parce que leurs longs résumés
passent partout quand ceux des diffuseurs sont bloqués.

## Pour qui

Pas encore défini noir sur blanc. Ce que l'appli suppose aujourd'hui :

- quelqu'un qui suit une ou plusieurs ligues et veut voir les résumés sans chercher chaîne par
  chaîne, surtout sur la télé, avec la télécommande ;
- capable d'installer une appli hors store sur Android TV (Downloader), ou d'ouvrir une adresse
  dans le navigateur de sa TV ;
- en France d'abord (pages de matchs), puis dans les pays des 9 langues ; la Thaïlande et le
  Vietnam ont été ouverts le 8 décembre 2026, le Mexique, l'Argentine, le Brésil et les
  États-Unis le même jour (0.7.0, ligues proposées selon le pays de l'appareil ou de la
  connexion) ;
- avec ou sans VPN. Depuis la 0.9.0, un bouton en haut à droite choisit entre **Local** (seulement
  les résumés visibles dans le pays où YouTube nous place, sans bouton VPN) et **International**
  (tous les diffuseurs ; l'appli montre l'état du VPN et le pays, et propose de changer de pays
  plutôt que d'acheter un VPN). Depuis la 0.10.0, le premier lancement fait choisir Local (par défaut) ou International, puis
  propose de regarder tout de suite ou de personnaliser. Sans VPN,
  le mode local garde de 570 à 880 matchs sur 1 155 selon le pays : les championnats presque en
  entier, beaucoup moins de coupes d'Europe.

À préciser avec l'utilisateur : profils visés, pays prioritaires, façon de les toucher.

## Décidé, pas encore en ligne

| Quoi | Où on en est | Date |
|---|---|---|
| Tennis : Open d'Australie 2027 (17-31 janv.), simple messieurs et simple dames, chaîne officielle | L'utilisateur a dit « oui » pour viser l'Open d'Australie, puis : « on intègre le tableau féminin, car ralentie.app n'arrivera pas d'ici là. et ça peut être considérer pour sexiste de ne pas intégrer la moitié d'une compétition ». Confié à ux (maquettes), android et web. Proposition `propositions/2026-12-16-tennis-open-australie.md`. | 2026-12-16 |

## Écarté ou pas encore fait, et pourquoi

| Quoi | Pourquoi | Date |
|---|---|---|
| Indonésie | Vidio Sports (Premier League) : extraits d'environ 1 min, aucun intégrable (0/50). Seule la Super League locale passe partout (Liga1Match, Indosiar). | 2026-12-08 |
| « BÓNG ĐÁ VIỆT NAM », « TRÊN ĐỈNH TRỜI ÂU » (Vietnam) | Statut officiel non vérifié ; semblent liées à FPT. | 2026-12-08 |
| Calendriers nba.com et ESPN | Refusent les robots ; on ne se fait pas passer pour un navigateur. Manches NBA estimées. | 2026-12 |
| WSL (foot féminin anglais) | Chaîne officielle complète, mais l'utilisateur la garde pour un projet à part centré sur le sport féminin (Ralentie.app). Le 16 déc., l'utilisateur : « si d'ici février 2027, je n'ai pas commencé le projet ralentie, alors on songera à intégrer le foot féminin dans ralenti » : point début février 2027. | 2026-12-08 |
| Chaînes PSV, RTBF Sport, Sporza | Étudiées le 8 décembre ; non ajoutées. La Pro League, Feyenoord et Club Brugge (pour la C1) sont entrés le 9 décembre. Aux Pays-Bas, Ziggo garde les résumés de Ligue des champions. | 2026-12-09 |
| Liens affiliés VPN | Aucun aujourd'hui ; l'appli et le site le disent. | 2026-12-08 |

## Défauts connus

- Le classement se trompe parfois : Liga Portugal 2 (équipes B) rangée en Liga Portugal,
  basket espagnol (Liga Endesa) rangé en LaLiga, Nantes–Nîmes lu comme Nantes–PSG.
- Ligue Conférence : 32 clubs reconnus sur 36.
- Le résumé court de Serie A en anglais refuse de s'afficher derrière un VPN réglé sur la France
  (à examiner).
