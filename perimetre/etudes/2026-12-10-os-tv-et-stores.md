# Systèmes des TV connectées : parts de marché, magasins, ajustements, applis mobiles

- **Demandée le :** 2026-12-10, par l'utilisateur, en direct
- **Statut :** étude terminée ; présentation : https://claude.ai/artifact/628gVyQuptGVgUsgFahgPj

**Légende.** **[S]** : sourcé (lien). **[D]** : déduit par nous, à partir des parts des marques ou
de la règle d'un magasin. Les chiffres de parts de marché ne sont **pas audités**. Ils mesurent
selon les sources les ventes (livraisons), le parc installé, l'usage ou les impressions
publicitaires. On ne les additionne pas d'une source à l'autre.

## 0. Le point le plus important : les pages VPN et les règles de YouTube
Les règles de YouTube pour les développeurs s'appliquent à Ralenti. Nous sommes un « client de
l'API » : le crawler lit l'API YouTube Data, et les applis intègrent le lecteur officiel. Ces
règles disent, mot pour mot ([developer policies](https://developers.google.com/youtube/terms/developer-policies), lu le 10 déc. 2026) :

> « You and your API Clients must not, and must not encourage, enable, or require others to: […]
> circumvent, interfere with, or render ineffective, any geographical restrictions, including IP
> address-based restrictions imposed by YouTube or YouTube API Services. » [S]

Les conditions d'utilisation de YouTube interdisent aussi de contourner « les fonctions qui
limitent l'utilisation du Service ou du Contenu »
([conditions](https://www.youtube.com/t/terms)) [S].

**[D] Ce que ça veut dire pour nous :**
- **Les pages concernées.** Notre guide VPN (`/vpn/`, `/vpn/pays/…`), les liens « À quoi sert un
  VPN ? » des pages de match et le projet d'affiliation Proton **encouragent le contournement des
  restrictions géographiques**. C'est exactement ce que la règle interdit. Ce n'est pas seulement
  un problème de magasin : c'est vrai aujourd'hui, pour le site.
- **Le risque.** Google peut couper notre clé d'API. Le crawler s'arrêterait, et toute l'appli
  avec. Le risque est plus grand si on demande un jour un quota plus large : YouTube passe alors
  l'appli en revue.
- **Mon erreur.** J'ai proposé les pages VPN sans avoir lu cette règle. Il faut le corriger avant
  toute candidature à un magasin, et avant le recours Proton prévu lundi.

**Ce qu'on peut garder sans risque :** dire où une version est visible (« 🇹🇷 seulement »),
c'est-à-dire de l'information. Ce qu'on ne peut pas garder : expliquer ou vendre le moyen de
passer outre.

## 1. Parts de marché des systèmes de TV

### Monde
| Système | Part | Mesure, source |
|---|---|---|
| Android TV / Google TV | ~29 à 38 % | parc et ventes, chiffres attribués à Omdia par des sites secondaires [S faible] ([simturax](https://simturax.com/smart-tvs-operating-systems/), [Coherent](https://www.coherentmarketinsights.com/market-insight/smart-tv-market-4561)) |
| Tizen (Samsung) | ~17 à 21 % | ventes 2025 : 17 % [S faible] ([VoxBooster](https://voxbooster.com/blog/tv-market-statistics-2026/)) |
| webOS (LG) | ~12 à 15 % | idem |
| VIDAA, devenu « V » (Hisense) | ~6 % en 2025, ~8 % en 2029 | ventes [S faible] |
| Fire TV (Fire OS, Vega OS) | ~6 à 7 % | [S faible] |
| Roku | fort aux États-Unis, en Amérique latine et au Royaume-Uni, faible ailleurs | — |
| Titan OS (Philips, JVC) | ~5 % en Europe | ventes, Omdia [S] |
| Autres | le reste : la Chine (HyperOS, Coolita…), Vizio, tvOS | — |

### Par pays des compétitions couvertes
| Pays (compétitions) | Ce qu'on sait | Systèmes en tête |
|---|---|---|
| **États-Unis** (MLS, NBA) | Parks Associates, avril 2026, usage des TV connectées et des boîtiers : **Roku 28 %, Tizen 23 %** ; Fire TV 17 % et webOS 10 % à l'été 2025 [S] ([The Desk](https://thedesk.net/2026/04/parks-roku-samsung-are-dominate-connected-tv-platforms-in-u-s-homes/)) | Roku, Tizen, Fire TV, webOS |
| **Europe** (FR, DE, ES, IT, NL, PT, BE, GR, GB) | Omdia, ventes : **Android/Google TV ~30–32 %, Tizen < 25 %, webOS ~20 %**, V (VIDAA) passe devant webOS en 2026, Titan OS ~5 % [S] ([informitv](https://informitv.com/2026/04/25/the-invasion-of-v-on-tv/)). Les systèmes nés après 2022 (V, Titan, TiVo) passent de 21 % à 28–30 % en 2030 | Google TV, Tizen, webOS |
| **France** (Ligue 1) | GfK, volume 2025 : **Samsung 21,2 %, TCL 15,3 %, LG 10,9 %** ; Hisense ~8 % en valeur début 2026 [S] ([avcesar](https://www.avcesar.com/marche-tv-france-2025-le-top-8-des-marques-46796)) ; d'où Tizen ~21 %, Google TV ≥ 20 % (TCL, Sony, une partie de Philips), webOS ~11 %, VIDAA ~8 % [D] | Tizen, Google TV, webOS |
| **Royaume-Uni** (Premier League) | Pixalate : Samsung en tête de la zone EMEA (28 % des impressions publicitaires, 1er trim. 2026) [S] ; Roku et les clés Fire TV très répandues [D] | Tizen, Roku, Fire TV, Google TV |
| **Amérique latine** (Brasileirão, Liga MX, LPF) | Pixalate, impressions publicitaires, 1er trim. 2026 : **Roku 42 %**, LG 15 %, Aiwa 11 %, Samsung 9 % [S] ([Pixalate](https://www.globenewswire.com/news-release/2026/05/06/3289183/0/en/)) ; parc installé : Tizen, Android et webOS font 72 % [S, secondaire] | Roku (Mexique surtout), Tizen, Android, webOS |
| **Japon** (J1) | BCN, ventes : REGZA 1er (~25 %), Sharp ~20 %, Hisense ~15 %, TCL ~10 %, Sony ~8–9 %, Panasonic ~9 % [S] ([BCN](https://www.bcnretail.com/market/detail/20250205_491036.html)) ; d'où Google TV ~40 % (Sharp, Sony, TCL), REGZA et VIDAA ~40 % [D] | Google TV, système REGZA, VIDAA |
| **Thaïlande, Vietnam** | Pas de chiffre par système trouvé ; Samsung, LG, Sony, TCL et Xiaomi dominent [D] | Google TV, Tizen, webOS [D] |
| **Arabie saoudite, Turquie** | Pas de chiffre trouvé ; Samsung et LG en tête ; en Turquie, Vestel, Arçelik, Beko et Grundig (Google TV, VIDAA) [D] | Tizen, webOS, Google TV [D] |
| **Corée** (K League, février) | Samsung et LG presque tout le marché [D] | Tizen, webOS |

**Où Ralenti est aujourd'hui :**
- **Android et Google TV, Fire OS :** APK installé à la main.
- **Tizen et webOS :** `ralenti.app/tv` dans le navigateur de la TV.
- **Les autres systèmes :** le navigateur, s'il y en a un.
- **Absent :** Roku, tvOS, et les clés Fire TV sous Vega.

## 2. Accès aux magasins

| Magasin | Qui peut publier | Coût | Format | Ce qui bloque ou demande du travail |
|---|---|---|---|---|
| **Google Play** (Android TV, Google TV, téléphones) | particulier ou organisation (une organisation demande un D-U-N-S, jusqu'à 30 jours) | 25 $ une fois | notre APK, avec une bannière TV et une navigation sans écran tactile | un **compte personnel récent** doit faire tester l'appli par **12 testeurs pendant 14 jours** avant la mise en ligne [S] ([Google](https://support.google.com/googleplay/android-developer/answer/14151465)). L'appli ne peut **plus se mettre à jour elle-même** : la mise à jour passe par Play [D, règle connue de Play]. Play retire les applis qui utilisent un service « d'une manière contraire à ses conditions » [S] ([Play](https://support.google.com/googleplay/android-developer/answer/9888379)), donc les VPN posent problème |
| **Amazon Appstore** (Fire OS, Vega) | particulier ou entreprise | gratuit | APK pour Fire OS ; coquille WebView pour Vega | propriété intellectuelle et contenu d'utilisateurs (voir `2026-12-10-vega-os-amazon.md`) |
| **Samsung** (Tizen) | « Partner Seller », avec un contrat, et un numéro d'entreprise dans l'UE (DSA) | gratuit | paquet `.wgt` : les applis qui ne font qu'ouvrir un site sont refusées | une confirmation de sortie, la gestion de la perte de réseau, une certification à chaque version (voir `2026-12-09-store-samsung.md`) |
| **LG** (webOS) | **« Individual Seller » possible** [S] ([LG](https://webostv.developer.lge.com/distribute/app-approval-process)) | gratuit | paquet IPK (appli web) | un scénario d'interface et une liste d'autocontrôle, sinon l'appli est refusée sans test [S] |
| **V / VIDAA** (Hisense) | partenaire, sur candidature | ? | **appli hébergée recommandée**, donc `/tv` tel quel [S] ([guide VIDAA](https://www.vidaa.com/wp-content/uploads/2020/12/WebApp_Development_Guide_for_VIDAA.pdf)) | une signature et des conditions commerciales [S faible] |
| **Titan OS** (Philips, JVC) | partenaire, sur le Partner Portal | ? | **adresse HTML5 hébergée** [S] ([Titan OS](https://docs.titanos.tv/publishing)) | un test de lecture et de touches, puis les conditions commerciales [S] |
| **Roku** | — | — | BrightScript, pas de navigateur | **pas faisable** : pas de lecteur YouTube intégrable, et une chaîne Roku ne peut pas en ouvrir une autre [S] ([Roku](https://developer.roku.com/dev/docs/deep-linking)) |
| **Apple TV** (tvOS) | — | 99 $ par an | — | **pas faisable** : tvOS n'a pas de WebView, donc pas de lecteur YouTube intégré, et aucun lien fiable vers l'appli YouTube [S, forums Apple] |

**Commun à tous, côté légal :**
- **Le statut de « professionnel » (DSA, UE).** Le magasin affiche publiquement le nom, l'adresse,
  le téléphone et l'e-mail, plus un numéro d'immatriculation s'il y en a un. C'est déjà le cas
  dès qu'on gagne de l'argent, par exemple avec l'affiliation [D]. Cette question rejoint l'étude
  juridique en attente (forme de l'entreprise).
- **La politique de confidentialité** est en ligne. Il faut aussi la classification par âge
  (questionnaire de chaque magasin), et un moyen de signaler un contenu (Amazon).
- **La règle de développeur d'Android, hors magasin.** À partir du 30 septembre 2026, au Brésil,
  en Indonésie, à Singapour et en **Thaïlande**, un appareil Android certifié n'installe plus que
  les applis de développeurs **vérifiés**. Ce sera le cas partout en 2027 [S]
  ([Android](https://developer.android.com/developer-verification)).

  **[D]** Notre APK installé à la main est donc concerné, **même sans magasin**, au moins sur les
  téléphones. Pour les TV, la page parle d'« appareils certifiés » sans les détailler. Il faudra
  vérifier notre identité de développeur avant 2027 dans tous les cas.

## 3. Ajustements pour une appli de magasin
1. **Retirer la promotion des VPN : oui, et partout, pas seulement dans les applis des magasins**
   (section 0) :
   - plus de liens « À quoi sert un VPN ? » ;
   - plus d'offres ni d'affiliation ;
   - les pages `/vpn/` retirées, ou réduites à une information neutre sans mode d'emploi.

   C'est à décider par l'utilisateur, avec le recours Proton.
2. **Garder l'interrupteur « Mon pays / Partout » : oui [D].** Il informe : une version existe et
   passe dans tel pays. Il ne permet pas de passer outre, puisque la lecture reste soumise au
   blocage de YouTube. Conditions :
   - aucune mention de VPN ;
   - une version bloquée dit « Indisponible en France · 🇹🇷 seulement », sans proposer de solution ;
   - le choix du pays (📍) est présenté comme « où je regarde », pour un voyageur, pas comme un
     moyen d'accès ;
   - la description de l'interface envoyée aux testeurs (Samsung, LG) explique ce mode.
3. **Mettre à jour l'appli par le magasin :** retirer la mise à jour interne des versions de
   magasin. On garde une version « site » avec mise à jour interne pour les installations à la
   main.
4. **Respecter les règles du lecteur YouTube :** rien sur le lecteur, un lien vers les conditions
   de YouTube, un identifiant d'appli (« Referer ») attribué par le magasin. Une partie est déjà
   faite pour `/tv`.
5. **Règles propres aux TV :**
   - confirmation avant de quitter (Samsung) ;
   - message en cas de perte de réseau ;
   - reprise après la mise en arrière-plan ;
   - lancement en moins de 10 secondes.
6. **Fiche du magasin :** captures, description et classification par âge dans les langues de
   l'appli. Le texte peut reprendre `llms.txt` et `perimetre/textes/`.

## 4. Applis pour téléphones et tablettes
| | Aujourd'hui | Ce qu'il faudrait | Effort [D] |
|---|---|---|---|
| **Android** (téléphones, tablettes) | une interface téléphone existe dans le même APK (`phone/`, ~1 200 lignes contre ~3 900 pour la TV) | des mises en page pour la tablette et le portrait, et la fiche Play. La même appli que la TV : **le passage sur Play couvre les deux** | moyen : 1 à 2 semaines pour android, puis le test à 12 testeurs |
| **iPhone, iPad** | `ralenti.app/web`, à ajouter à l'écran d'accueil depuis Safari | une appli App Store. Une simple coquille autour de `/web` risque le refus (« repackaged website », règle 4.2 [S] ([Apple](https://developer.apple.com/app-store/review/guidelines/))). Une appli native (SwiftUI, `feed.json`, lecteur YouTube en WKWebView, autorisé) | **fort** : 3 à 5 semaines. Il faut un **Mac** pour compiler (notre machine est sous Linux : Mac dans le cloud ou intégration continue macOS), et 99 $ par an |
| **Web** (tous) | `/web` en ligne depuis le 10 décembre | une appli web installable (PWA : manifeste, icônes, hors connexion) | faible : quelques jours pour web |

## Recommandation, dans l'ordre
1. **Régler la question VPN d'abord** (section 0). C'est une décision de l'utilisateur, qui touche
   le site actuel, le recours Proton de lundi et l'affiliation.
2. **Vérifier notre identité de développeur Android** avant 2027, quoi qu'on décide pour les
   magasins. C'est déjà obligatoire en Thaïlande et au Brésil.
3. **Google Play :** Android TV et téléphones en une seule appli, les plus gros parcs d'Europe, du
   Japon et d'Asie. Démarrer le test à 12 testeurs, qu'on pourra trouver avec le Discord.
4. **Amazon Appstore** (même APK, puis Vega) et **LG** (un particulier peut publier).
5. **Samsung,** une fois l'entreprise créée (contrat de partenaire et numéro DSA).
6. **V (VIDAA) et Titan OS :** des candidatures de partenaire. Techniquement, c'est le plus simple
   (`/tv` tel quel), et c'est en croissance en Europe.
7. **Pas de Roku ni d'Apple TV**, faute de lecteur YouTube possible. iPhone et iPad restent sur
   `/web`, en appli installable (PWA), tant que l'audience ne justifie pas une appli native.

## Décision de l'utilisateur sur les VPN (10 décembre 2026, en direct)
> « On garde tel qu'on est aujourd'hui. Notre identité, notre offre, notre valeur ajoutée
> s'articulent aujourd'hui autour des résumés issus de partout. Quand on passera aux applications
> officielles, on commencera à diluer le message, afin d'être dans les clous du store
> d'applications. Chez eux, leurs règles. Pas le choix. Enfin, si on commence à avoir le regard
> insistant des diffuseurs et de youtube sur tout, on retirera alors toute mention aux VPNs. »
>
> « Seconde solution : Ralenti.app reste le projet open-source et passionnel. L'application sur le
> store prend un autre nom, est un fork de ralenti, mais devient une société et un projet
> parallèle. »

**Ce qui en découle :**
- **`ralenti.app`, le site et les applis actuelles :** rien ne change. Guide VPN, liens des pages
  de match et affiliation restent en place. Le recours Proton reste possible.
- **Les versions de magasin :** sans promotion de VPN, conformes aux règles de chaque magasin
  (section 3). Elles seront peut-être une appli à part, sous un autre nom, portée par une société :
  un fork de Ralenti.
- **Le signal de retrait :** une plainte ou une demande d'un diffuseur, d'une ligue ou de YouTube.
  Dans ce cas, on retire toute mention des VPN.
- **Conseillé quoi qu'il arrive :**
  - passer le projet de l'API YouTube du Gmail personnel de l'utilisateur à un compte dédié
    (aujourd'hui `contact@ralenti.app`, et le compte de la société pour un fork) ;
  - rester dans le quota gratuit de l'API, pour éviter une relecture de l'appli par YouTube.

**Migration de l'API YouTube, reportée au jeudi 17 décembre 2026** (« reprogramme cela dans une
semaine »). La clé actuelle vit dans le projet Google Cloud d'une autre activité de
l'utilisateur.
1. Créer un projet neuf `ralenti` sous `contact@ralenti.app`, activer YouTube Data API v3, puis
   créer une clé limitée à cette API.
2. **Avant de la remplacer**, l'utilisateur copie lui-même l'ancienne clé (celle de
   `backend/.env`) dans `~/.config/ralenti/youtube-etudes.key`.
3. L'utilisateur met la nouvelle clé lui-même dans le secret GitHub `YT_API_KEY` et dans
   `backend/.env`.
4. Périmètre teste la nouvelle clé et surveille le passage suivant du flux.
5. **L'ancienne clé n'est pas supprimée : elle devient la clé « études »** (décision de
   l'utilisateur, 18 décembre, relayée par t1z : « je voulais dire que j'aimerais que la clé
   Youtube api de mon compte perso serve à faire les études de perimètre quand j'aurai créé la clé
   youtube api de contact@ralenti.app »). Son quota est séparé de celui du robot, puisqu'elle
   reste dans l'autre projet. Règles pour périmètre :
   - ne l'utiliser qu'après que l'utilisateur a dit que le fichier est en place ;
   - la lire dans le fichier, ne l'afficher nulle part ;
   - compter les unités (`search.list` = 100 : 100 recherches épuisent 10 000) et prévenir t1z
     en approchant **50 % de la journée** (remise à zéro à minuit, heure du Pacifique), car ce
     projet sert aussi à une autre activité de l'utilisateur.

   **Fait le 18 décembre au soir** (relayé par t1z) : la nouvelle clé (projet sous
   `contact@ralenti.app`) est dans le secret `YT_API_KEY` (dit par l'utilisateur) et dans
   `backend/.env` (empreinte changée, vérifié par t1z). L'ancienne clé **n'est pas supprimée** :
   elle est dans `~/.config/ralenti/youtube-etudes.key` (40 octets, droits 600, copiée par
   l'utilisateur) et sert désormais aux études, avec les règles ci-dessus. Périmètre surveille les
   deux ou trois passages suivants du flux (keyInvalid, quotaExceeded, 403) et ne prévient t1z
   qu'en cas de problème.
6. **Ajouts du 12 décembre :**
   - **une deuxième clé, « études »** (remplacé le 18 décembre par le point 5 : c'est l'ancienne
     clé), dans le même projet ou un projet à part, rangée dans
     `~/.config/ralenti/youtube-etudes.key`, pour périmètre (et ux) : la clé du robot n'est plus
     utilisée pour les études, après l'épuisement du quota la nuit du 11 au 12 décembre (android :
     « demande une clé à part à l'utilisateur »). Attention : deux clés du même projet partagent
     le même quota ; pour un quota séparé, un projet séparé ;
   - **la marge du robot est presque nulle :** environ 8 600 unités par jour sur 10 000, rien que
     pour lister ses 90 chaînes (android, 12 décembre). Chaque chaîne ajoutée la réduit. À la
     migration, demander une hausse de quota (formulaire d'audit de l'API YouTube, gratuit, quelques
     semaines), ou demander à android de réduire la consommation (RSS d'abord, API seulement pour
     les nouvelles vidéos).
     **Réponse d'android (12 décembre) :** réaliste, une heure de travail. N'appeler l'API de
     listage que si les 15 vidéos du RSS sont toutes nouvelles (il a pu en manquer), plus un
     listage de filet par heure : de ~8 600 à **~2 200 unités par jour** pour le listage (chiffre
     corrigé par android ; ~700 avec un filet toutes les 3 heures). Oui de l'utilisateur le
     12 décembre (« oui, fais la correction du quota »), branche `quota`, en attente de sa
     confirmation directe à android ou à t1z. Prix : une
     vidéo peut arriver 15 à 30 min plus tard (retard du RSS). Proposé à l'utilisateur via t1z ; la
     hausse de quota reste en réserve.

**Google Play, précision de l'utilisateur (10 décembre 2026, relayée par t1z) :** « je réfléchis à
forker une entité commerciale séparée, afin de pouvoir proposer une appli sans mention de vpn et
qui ne se trouvera pas attaqué par google ou les diffuseurs s'ils voient que le site web en fait la
promotion. » C'est une réflexion, rien n'est lancé.
