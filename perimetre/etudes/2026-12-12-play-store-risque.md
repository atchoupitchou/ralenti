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

## Ce que Gemini n'a pas dit : l'installation hors store va changer

Google impose la **vérification des développeurs** : une appli dont le développeur n'est pas
vérifié auprès de Google ne s'installe plus sur les appareils Android certifiés, **même hors du
Play Store**.
- **Déjà en vigueur depuis le 30 septembre 2026 au Brésil, en Indonésie, à Singapour et en
  Thaïlande,** dont un de nos marchés (Thaïlande).
- **Partout en 2027** (application complète annoncée pour le 1er mars 2027).
- Les Fire TV (Fire OS, pas certifiées Google) ne sont pas concernées. Pour Android TV et Google TV,
  les sources ne disent pas encore si elles le sont : à vérifier.
- L'installation par ADB reste possible pour les utilisateurs avancés.

**Conséquence :** même sans Play Store, l'APK de Ralenti devra être signé par un développeur
vérifié auprès de Google d'ici mars 2027, sans quoi il ne s'installera plus sur les téléphones (et
peut-être les TV) certifiés. La vérification demande une identité (personne ou société) : elle
rejoint la question de l'entité qui publie (Ralenti open source, ou la société du fork).

## À faire

- Android : dire ce qu'il pense du point 3 (le script des codecs), et si la version store peut
  se construire sans SmartTube ni VPN (une variante de compilation).
- Périmètre : vérifier si Android TV est concerné par la vérification des développeurs, et ce
  qu'elle demande (coût, identité, délai). À l'utilisateur ensuite : quelle identité la porte.

## Sources

- [Android developer verification, guide de Google](https://developer.android.com/developer-verification/guides?hl=en)
- [Understanding Android developer verification (Google)](https://support.google.com/android-developer-console/answer/16561738?hl=en)
- [Android Central, le calendrier mondial](https://www.androidcentral.com/apps-software/google-play-store/androids-sideloading-freedom-is-about-to-get-a-lot-more-complicated-worldwide)
- [Annonce de Google, août 2025](https://android-developers.googleblog.com/2025/08/elevating-android-security.html)
