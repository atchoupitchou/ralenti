# Le risque d'un refus sur Google Play : relecture de l'avis de Gemini

12 décembre 2026. L'utilisateur a demandé à Gemini le risque de bannissement d'une appli Ralenti
sur Google Play (Android et Android TV). Réponse de Gemini : 8,5 sur 10 sans précision, puis
**2,5 sur 10** pour une appli native, des chaînes officielles seulement et l'intégration YouTube
officielle. Cette note confronte cet avis à ce que fait vraiment l'appli d'aujourd'hui
(`tv/app`, main, version 0.20.0).

## Ce que Gemini a juste

- Chaînes officielles seulement, lecteur YouTube officiel, appli native : c'est le cas de Ralenti.
- **Montrer qu'une vidéo est bloquée dans un pays est sans risque.** Proposer de contourner le
  blocage (VPN, proxy, DNS) fait refuser l'appli. C'est la décision du 10 décembre : appli des
  stores sans VPN, peut-être sous un autre nom.
- Pas d'abonnement payant devant les vidéos YouTube ; pas de logos de ligues dans la fiche du store.

## Ce que Gemini ne savait pas : quatre points de l'appli actuelle à retirer pour le store

1. **Le renvoi vers SmartTube.** L'appli propose SmartTube comme lecteur (`Launcher.kt`). C'est un
   client YouTube non officiel qui bloque les publicités. Une appli du Play Store qui y renvoie
   aide à contourner les publicités de YouTube : refus probable, et contraire aux règles de l'API
   YouTube. **À retirer de la version store.**
2. **Le renvoi vers l'appli VPN de l'utilisateur** (`Launcher.kt`, « the user's own VPN app ») et
   les textes VPN. **À retirer**, comme décidé.
3. **Le script injecté dans le lecteur YouTube** (`PlayerScreen.kt`, `frameScript` : il cache au
   lecteur certains codecs vidéo que le matériel décode mal). Il ne touche ni l'affichage ni les
   publicités, mais les règles de l'API YouTube interdisent de modifier le lecteur. Un
   relecteur ne le verra sans doute pas, un audit de l'API pourrait le voir. **À faire revoir par
   android :** le garder, le rendre facultatif, ou le retirer de la version store.
4. **L'intégration dans une WebView** est permise (lecteur intégré officiel, nos commandes par
   l'API de l'iframe, le lecteur jamais couvert). Mais, comme le dit Gemini, on n'y est pas
   connecté à YouTube : pas de YouTube Premium, pas d'historique. Ce n'est pas un motif de refus,
   c'est un défaut d'usage. Le renvoi vers l'appli YouTube TV existe déjà quand la lecture
   intégrée échoue.

**Avec ces quatre points traités, l'estimation de 2,5 sur 10 de Gemini me paraît juste.** Sans eux,
plutôt 6 à 7 sur 10 : SmartTube et le VPN suffisent chacun à un refus.

## Ce que Gemini n'a pas dit : la vérification des développeurs (corrigé après lecture de Google)

Lu le 12 décembre dans la documentation de Google (guide, FAQ, Android Developer Console) :
- **Ce qui est en vigueur depuis le 30 septembre 2026** (Brésil, Indonésie, Singapour, Thaïlande) :
  seulement les **installations depuis certains stores** (Google Play, Galaxy Store, les stores
  de Xiaomi, OPPO, vivo, HONOR, Transsion). La FAQ : « if users sideload your app directly, these
  new verification requirements won't apply to your app yet ». **Notre APK téléchargé sur
  ralenti.app n'est donc pas bloqué en Thaïlande aujourd'hui.**
- **Appareils :** téléphones et tablettes seulement dans cette phase (« enforcement will only apply
  to mobile and tablet form factors »). La TV n'est pas citée ; Google conseille d'enregistrer
  toutes les formes d'appareils par précaution.
- **2027 :** extension mondiale, et à tous les stores tiers ; l'installation directe hors store
  devrait suivre. Une app non enregistrée ne s'installera ni ne se mettra à jour sans le « parcours
  avancé » (mode développeur, une journée d'attente, puis confirmation) ou ADB.
- **Ce qu'il faut pour un APK hors Play Store :** un compte Android Developer Console.
  - **Distribution complète :** 25 $, pièce d'identité ; pour une société, un numéro D-U-N-S
    (jusqu'à 28 jours pour l'obtenir) et un site vérifié dans Search Console.
  - **Distribution limitée** (gratuite, sans pièce d'identité) : 50 appareils au plus, chacun
    autorisé un par un. Bon pour nos appareils de test, pas pour le public.
  - On enregistre le nom de paquet (`app.ralenti.tv`) et l'empreinte SHA-256 de notre clé de
    signature, puis on prouve qu'on la détient (un APK signé avec un fichier fourni par la console).
    **Perdre la clé empêche l'enregistrement** : sa sauvegarde devient vitale.

**Conséquence :** rien d'urgent pour nos utilisateurs thaïs aujourd'hui. Avant la généralisation de
2027, enregistrer `app.ralenti.tv` en distribution complète (25 $). L'identité qui l'enregistre est
à choisir par l'utilisateur : lui en personne (rapide), ou une société (D-U-N-S, jusqu'à un mois),
ce qui rejoint la question du fork commercial pour le Play Store.

**Avis d'android (12 décembre) sur le script du lecteur :** il fait deux choses. a) Il cache AV1 et
VP9 au navigateur quand la TV ne les décode pas en matériel ; b) il règle la définition et les
sous-titres par l'API interne du lecteur (`setOption`, `loadModule`), le plus exposé. Pour une
version store, android le retirerait en entier : sous-titres par les paramètres officiels de
l'iframe, définition laissée sur « Auto » (le réglage disparaît), et des saccades en AV1 sur les
TV faibles. L'APK hors store le garde. La version store se ferait par une variante de compilation
(`full` / `store`), une demi-journée à une journée, rien avant la décision du store.

## À faire

- Android : dire ce qu'il pense du point 3 (le script des codecs), et si la version store peut
  se construire sans SmartTube ni VPN (une variante de compilation).
- Fait : ce que demande la vérification (ci-dessus). À l'utilisateur : quelle identité enregistre
  `app.ralenti.tv`, avant 2027.

## Sources

- [Android developer verification, guide de Google](https://developer.android.com/developer-verification/guides?hl=en)
- [Understanding Android developer verification (Google)](https://support.google.com/android-developer-console/answer/16561738?hl=en)
- [Android Central, le calendrier mondial](https://www.androidcentral.com/apps-software/google-play-store/androids-sideloading-freedom-is-about-to-get-a-lot-more-complicated-worldwide)
- [Annonce de Google, août 2025](https://android-developers.googleblog.com/2025/08/elevating-android-security.html)

---

# Le site qui parle du VPN peut-il nuire à une appli de store exemplaire ?

12 décembre 2026. Question de l'utilisateur (relayée par t1z) : « quel risque y-a-t-il à ce que mon
site web, qui porte le même nom que l'appli, explique sans détour les avantages d'un VPN pour
utiliser Ralenti ? […] est-ce que les explications du site web peuvent porter préjudice à une appli
qui se comporte de manière exemplaire ? », puis « cherche les précédents, ou des situations
relativement analogues ».

## 1. Ce que les stores regardent hors de l'appli (textes)

- **Google Play.** Processus d'application des règles : la revue considère « app metadata (for
  example, app title, description), in-app experience, account information (for example, past
  history of policy violations) » ; « Repeated or serious violations … will result in termination of
  individual or related Google Play Developer accounts ». Règle Device and Network Abuse : pas
  d'applis qui « access or use a service or API in a manner that violates its terms of service ».
  **Le site du développeur n'est pas cité comme objet de revue** ; mais les liens de la fiche
  (site, politique de confidentialité) en font partie (voir le précédent Clover plus bas).
- **Apple** (pour mémoire, pas de projet iOS) : 5.6, « manipulative practices within or outside of
  the app » ; 2.3.1, marketing trompeur « within or outside of the App Store » ; 5.2.2, utiliser un
  service tiers seulement si ses conditions le permettent. Rien sur le site en général.
- **Amazon et Samsung :** pages de règles non lisibles par nos outils (erreurs DNS et 404). Le
  précédent Kodi (plus bas) montre qu'Amazon retire pour « facilitate piracy » sur la réputation,
  pas seulement le code. À relire à la main avant une soumission Amazon.

**Conclusion 1 :** à la soumission, un relecteur juge l'appli et sa fiche. Le site compte s'il est
lié depuis la fiche ou l'appli.

## 2. Les règles de l'API YouTube : le vrai point (texte du 6 novembre 2026)

Politiques des développeurs, section III : « You and your API Clients must not, and must not
encourage, enable, or require others to: […] circumvent, interfere with, or render ineffective,
any geographical restrictions, including IP address-based restrictions imposed by YouTube or
YouTube API Services ». Et : « Don't break the law or encourage or enable others to do so. »

- **« You », c'est le développeur,** pas seulement une appli. Un « API Client » est « a website or
  software application » : ralenti.app et `/web` en sont un, le robot aussi.
- **Ce que fait le site aujourd'hui** (expliquer qu'un VPN permet de voir dans notre lecteur une
  vidéo bloquée dans son pays) **tombe dans le texte** (« encourage, enable »). Ce risque existe
  **déjà, avec ou sans store** : c'est celui que l'utilisateur a accepté le 10 décembre.
- **Contrôles :** « YouTube reserves the right to survey, monitor, or audit » ; un **audit de
  conformité est obligatoire pour toute hausse de quota** au-delà de 10 000 unités, et il examine
  l'API Client déclaré (site, fiche de store). **Conséquence pratique : ne pas demander de hausse
  de quota tant que le site parle du VPN.** La correction du quota d'android (2 200 unités par
  jour) évite justement cet audit.
- **Ce que YouTube peut faire :** couper la clé du projet (le robot perd l'API, le flux se dégrade
  sur RSS comme cette nuit), ou une mise en demeure (cas Vanced, 2022 : ordre de cesser, de
  retirer les références à YouTube). Aucun cas trouvé de clé retirée à cause d'un site (t1z non
  plus).
- **Une règle à connaître pour le découplage :** « you must create exactly one (1) API Project for
  that API Client », et ne pas utiliser un projet pour plusieurs clients.

## 3. Précédents et cas analogues

| Cas | Ce qui s'est passé | Ce qu'il nous dit |
|---|---|---|
| **Kodi, Amazon Appstore, 2015** (vérifié) | Retiré : « it can be used to facilitate the piracy or illegal download of content ». Le code était propre ; la cause était les modules tiers et la réputation. Google Play l'acceptait au même moment. | Un store peut retirer une appli propre pour ce qui l'entoure. Amazon est le plus sévère, et c'est le store visé en premier (Fire TV). |
| **Downloader (AFTVnews), Google Play, 2023** (vérifié) | Suspendu deux fois sur plainte d'ayants droit (chaînes israéliennes, puis Warner Bros. Discovery via MarkScan) parce que son navigateur pouvait ouvrir un site pirate ; appel rejeté en une heure ; rétabli après contre-notification, environ 3 semaines hors store, près de la moitié des utilisateurs perdus (selon t1z). | Le danger vient d'une **plainte d'ayant droit**, pas de la revue. Un site du même nom qui explique le VPN serait une pièce facile à joindre. |
| **Vanced, 2022** (vérifié) | Mise en demeure de Google : arrêt, retrait des références à YouTube. | YouTube agit contre ce qui contourne son modèle (pubs, Premium). SmartTube est dans cette catégorie. |
| **Clover (client 4chan) et un jeu de Molleindustria, Google Play** (relayés par t1z, non vérifiés) | Retirés pour le site lié depuis la fiche, pas pour le code ; réintégration tentée en retirant le lien. | Le lien de la fiche est revu. |
| **Les VPN eux-mêmes** (Proton, ExpressVPN, Unlocator) (relayé par t1z) | Leurs sites vantent le déblocage de YouTube ; leurs applis restent dans les stores. | Parler de déblocage n'est pas en soi un motif de store. Mais ils ne sont pas des clients de l'API YouTube : ce sont les règles de YouTube, pas celles des stores, qui nous visent. |
| **Paris, 15 mai 2025** (relayé par t1z) | Canal+ et la LFP obtiennent que cinq VPN bloquent 203 domaines pirates. | Vise le piratage, pas le déblocage de vidéos officielles. Montre que les ayants droit du foot français agissent. |

**Aucun cas identique trouvé** (appli propre, site du même nom qui explique le VPN pour des vidéos
officielles).

## 4. Ce qui découple vraiment, et ce que cela protège

| Mesure | Protège de la revue du store | Protège d'une plainte d'ayant droit | Protège de YouTube (API) |
|---|---|---|---|
| Appli store sans VPN ni SmartTube (variante `store`) | Oui | En partie | Non (« you ») |
| Fiche et appli qui ne lient que des pages sans VPN (site de l'appli, confidentialité ; pas la barre du site) | Oui | En partie | Non |
| Autre nom et autre domaine pour l'appli store | Oui | Oui, le lien n'est plus évident | Non, si c'est le même développeur |
| Autre entité juridique (la société du fork), son propre compte de store et **son propre projet d'API** | Oui | Oui | **Oui** : « you » n'est plus le même |
| Garder le nom Ralenti, retirer le VPN du site | Oui | Oui | Oui |

## Avis

- **Le risque de refus à la revue, à cause du site seul : faible,** si la fiche et l'appli ne
  mènent jamais à une page qui parle du VPN.
- **Le risque d'une plainte d'ayant droit qui fait retirer l'appli : réel et croissant avec
  l'audience.** Le même nom et le même domaine rendent le lien immédiat ; les précédents montrent
  des retraits rapides, des appels rejetés et des semaines hors store.
- **Le risque principal n'est pas le store, c'est YouTube,** et il existe déjà aujourd'hui : le
  texte vise le développeur qui encourage à contourner, quel que soit l'endroit. Un store
  augmente la visibilité, donc la probabilité d'un contrôle.
- **Ce qui protège vraiment l'appli de store, c'est l'entité séparée** (la deuxième solution de
  l'utilisateur, 10 décembre) : autre nom, autre domaine, autre compte, **autre projet d'API**. Un
  simple changement de nom ne protège pas de YouTube.
- **En attendant :** ne pas demander de hausse de quota (audit) ; garder la correction du quota
  d'android.

## Sources (section 2 à 3)

- [YouTube API Services, Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- [Google Play, Enforcement Process](https://support.google.com/googleplay/android-developer/answer/9899234)
- [Google Play, Device and Network Abuse](https://support.google.com/googleplay/android-developer/answer/9888379)
- [App Store Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [TorrentFreak, Amazon bans Kodi (2015)](https://torrentfreak.com/amazon-bans-kodi-app-over-piracy-concerns-150616/)
- [AFTVnews, Downloader removed from Google Play](https://www.aftvnews.com/my-downloader-app-absurdly-removed-from-google-play-store-because-the-built-in-browser-can-load-a-piracy-website/)
- [Android Police, Google pulls app over thin connection to piracy](https://www.androidpolice.com/google-pulls-app-thin-connection-piracy/)
- [9to5Google, Vanced shutting down (2022)](https://9to5google.com/2022/03/13/youtube-vanced-shutting-down/)

## Décisions de l'utilisateur sur l'appli Play Store (14 décembre, relayées par t1z)

« compte à mon nom, paquet distinct, télé seule » : compte développeur à son nom (25 $, test fermé
de 12 testeurs pendant 14 jours), nom de paquet distinct de l'APK actuel (conseil d'android :
`app.ralenti`), édition pour la télé seulement. La construction n'est pas lancée : t1z lui pose la
question.
