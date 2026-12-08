# Ce que Ralenti couvre aujourd'hui

*État au 8 décembre 2026, appli 0.7.0. À tenir à jour à chaque ajout ou retrait.*

## En une phrase

Ralenti rassemble les résumés de matchs que les ligues, les clubs et les diffuseurs publient sur
YouTube, et lance la version qui convient le mieux : dans ta langue, à la durée que tu préfères,
visible dans ton pays. Gratuit, sans pub, sans compte.

## Langues

- **Interface (appli Android, appli web, site) : 9.** Français, anglais, allemand, espagnol,
  italien, portugais du Portugal, portugais du Brésil (0.7.0), thaï, vietnamien. Chaque texte
  existe dans les neuf. Les traductions thaïes, vietnamiennes et brésiliennes n'ont pas été
  relues par une personne de langue maternelle.
- **Commentaire des vidéos : 11.** Les huit ci-dessus, plus néerlandais, turc et arabe.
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
| Site | `ralenti.app`, en 8 langues ; pages de matchs en français | Généré par `docs/site/build.py` |

Pas encore tenté : Play Store, Amazon Appstore (pour Ralenti lui-même), App Store, magasins
Samsung et LG, Roku, Apple TV.

Les fichiers APK sont servis par `dl.ralenti.app`. Le flux (`feed.json`) est reconstruit toutes
les 15 minutes par GitHub Actions et servi par GitHub Pages derrière Cloudflare.

## Sports et compétitions : 3 sports, 28 compétitions, 68 chaînes

Mesuré dans le flux en ligne le 8 décembre 2026 (le flux garde 10 jours de matchs).

| Compétition | Sport | Matchs (10 derniers jours) | Chaînes actives | Langues de commentaire |
|---|---|---|---|---|
| NBA (`nba`) | Basket | 58 | 7 | de, en, es, fr, pt, tr |
| Premier League (`epl`) | Football | 29 | 25 | en, es, fr, th, tr, vi |
| LaLiga (`laliga`) | Football | 21 | 11 | en, es, fr, pt, th, tr |
| Serie A (`seriea`) | Football | 19 | 12 | en, es, fr, it, pt, th, tr |
| Bundesliga (`bundesliga`) | Football | 19 | 10 | en, es, fr, pt, th |
| Ligue 1 (`ligue1`) | Football | 18 | 9 | en, es, fr, pt, th, tr |
| Eredivisie (`eredivisie`) | Football | 16 | 3 | en, nl, tr |
| Liga Portugal (`ligaportugal`) | Football | 19 | 6 | en, fr, pt, tr |
| Saudi Pro League (`saudi`) | Football | 13 | 3 | ar, en, tr |
| Süper Lig (`superlig`) | Football | 17 | 6 | en, es, fr, th, tr |
| Thai League 1 (`thaileague`) | Football | 11 | 2 | th |
| V.League 1 (`vleague`) | Football | 9 | 2 | vi |
| Betclic Élite (`betclicelite`) | Basket | 7 | 1 | fr |
| EuroLeague (`euroleague`) | Basket | 12 | 4 | en, fr, tr |
| Champions League (`ucl`) | Football | 18 | 8 | en, fr, pt |
| Europa League (`uel`) | Football | 18 | 5 | en, fr, pt |
| Conference League (`uecl`) | Football | 16 | 2 | en |
| Nations League (`unl`) | Football | 6 | 1 | en |
| ASEAN Cup (`aseancup`) | Football | 0 | 0 | — |
| Top 14 (`top14`) | Rugby | 7 | 1 | fr |
| Six Nations (`sixnations`) | Rugby | 0 | 0 | — |
| Nations Championship (`nationschamp`) | Rugby | 4 | 2 | en, it |
| Liga MX (`ligamx`) | Football | 1 (correctif en attente) | 1 | es |
| MLS (`mls`) | Football | 9 | 1 | en |
| Liga Profesional, Argentine (`lpf`) | Football | 8 | 2 | es |
| Brasileirão (`brasileirao`) | Football | 8 | 1 (ge tv pas encore remonté) | pt |
| Champions Cup (`championscup`) | Rugby | 0 (2e journée les 11-13 décembre) | 1 | en, fr |
| Challenge Cup (`challengecup`) | Rugby | 0 | 1 | en, fr |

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
- Les manches (journée, tour, série de playoffs NBA) viennent de football-data.org pour 8
  compétitions ; les dates de la NBA 2026-27 sont estimées et à vérifier au printemps.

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
| العربية (`ar`) | 1 : Thmanyah Sports |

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
- éventuellement derrière un VPN pour les vidéos bloquées dans son pays (l'appli montre l'état du
  VPN et le pays, et propose de changer de pays plutôt que d'acheter un VPN).

À préciser avec l'utilisateur : profils visés, pays prioritaires, façon de les toucher.

## Écarté ou pas encore fait, et pourquoi

| Quoi | Pourquoi | Date |
|---|---|---|
| Indonésie | Vidio Sports (Premier League) : extraits d'environ 1 min, aucun intégrable (0/50). Seule la Super League locale passe partout (Liga1Match, Indosiar). | 2026-12-08 |
| « BÓNG ĐÁ VIỆT NAM », « TRÊN ĐỈNH TRỜI ÂU » (Vietnam) | Statut officiel non vérifié ; semblent liées à FPT. | 2026-12-08 |
| Calendriers nba.com et ESPN | Refusent les robots ; on ne se fait pas passer pour un navigateur. Manches NBA estimées. | 2026-12 |
| WSL (foot féminin anglais) | Chaîne officielle complète, mais l'utilisateur la garde pour un projet à part centré sur le sport féminin (Ralentie.app). | 2026-12-08 |
| Liens affiliés VPN | Aucun aujourd'hui ; l'appli et le site le disent. | 2026-12-08 |

## Défauts connus

- Le classement se trompe parfois : Liga Portugal 2 (équipes B) rangée en Liga Portugal,
  basket espagnol (Liga Endesa) rangé en LaLiga, Nantes–Nîmes lu comme Nantes–PSG.
- Ligue Conférence : 32 clubs reconnus sur 36.
- Le résumé court de Serie A en anglais refuse de s'afficher derrière un VPN réglé sur la France
  (à examiner).
