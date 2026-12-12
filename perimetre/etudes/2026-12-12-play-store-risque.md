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
