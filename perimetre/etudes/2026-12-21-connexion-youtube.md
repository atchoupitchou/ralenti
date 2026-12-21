# Une connexion YouTube dans l'appli installée hors Play Store : le risque juridique

**Demande de l'utilisateur, 21 déc. (relayée par l'orchestrateur, t1z) :** « que se passe-t-il si
on permet le login youtube dans l'application sideload de ralenti ? au delà de l'interdiction de
google, est-ce que cela fonctionnerait ? »

**Méthode :** sources publiques seulement. Aucun code, aucun compte réel.

## L'avis en cinq lignes
1. **Ça ne fonctionnerait pas comme espéré.** La connexion Google est bloquée dans une WebView, et
   un jeton obtenu autrement ne retire pas la publicité du lecteur intégré.
2. **Le vrai risque est la clé de l'API du robot.** Google peut suspendre le projet sans préavis,
   et tout le flux s'arrête.
3. **Second risque : le compte Play Store.** La règle des comptes liés s'applique, et la
   vérification des développeurs rattache bientôt l'APK hors Play Store à notre identité.
4. **Le seul usage propre** serait une connexion par code TV, avec notre propre identifiant client
   et en lecture seule, pour l'historique et les abonnements. Sans effet sur la publicité, et avec
   une vérification de Google à passer.
5. **Le risque pour les comptes des gens** est faible : aucun cas documenté de compte fermé pour
   avoir utilisé un client tiers.

**Recommandation : ne pas le faire.** Le gain est nul sur la publicité, et c'est ce qui fait vivre
le flux qu'on exposerait.

## 1. Les règles de Google
- **La connexion dans une WebView est bloquée.**
  - Pour OAuth : les nouveaux clients depuis 2016, tous depuis 2017. Le blocage couvre toutes les
    WebViews depuis le 30 sept. 2021, avec l'erreur `disallowed_useragent`.
  - Pour la connexion web à un compte Google, dans tout navigateur intégré, depuis le 4 janv. 2021.
  - Google impose Custom Tabs, AppAuth ou ses propres SDK.
  - Sources :
    [blog 2016](https://developers.googleblog.com/2016/08/modernizing-oauth-interactions-in-native-apps.html),
    [blog 2021](https://developers.googleblog.com/2021/06/upcoming-security-changes-to-googles-oauth-2.0-authorization-endpoint.html),
    [politique OAuth « Use secure browsers »](https://developers.google.com/identity/protocols/oauth2/policies),
    [aide Google](https://support.google.com/accounts/answer/7675428).
- **La connexion par code (comme sur une TV) est permise** pour les scopes `youtube` et
  `youtube.readonly`
  ([doc](https://developers.google.com/identity/protocols/oauth2/limited-input-device)).
  - Elle donne un jeton pour l'API Data, pas une session de navigateur.
- **Réutiliser l'identifiant client d'une autre appli est interdit.** C'est le cas du client
  « YouTube TV » dont on dit que SmartTube se sert, sans source primaire.
  - [Conditions des API Google §4(b)](https://developers.google.com/terms) : les identifiants
    désignent *votre* client.
  - [Developer Policies III.D.1.a](https://developers.google.com/youtube/terms/developer-policies)
    interdisent de masquer son identité.
- **Conditions de l'API YouTube :**
  - il ne faut ni modifier ni bloquer les publicités (III.I.5), ni modifier le lecteur (III.I.6) ;
  - il ne faut ni demander ni garder les identifiants des gens (III.D.2.1.a) ;
  - **un projet d'API par client (III.D.1)** : une appli connectée ne peut pas partager le projet
    du robot ;
  - audit possible à tout moment, et suspension des accès, clés comprises, sans préavis
    ([ToS §3.1, §24](https://developers.google.com/youtube/terms/api-services-terms-of-service)).
- **Conditions de YouTube pour les utilisateurs :**
  - il est interdit de « détourner » le service ;
  - le compte peut être fermé en cas de manquement grave ou répété
    ([conditions](https://www.youtube.com/static?template=terms)) ;
  - aucun cas documenté pour un client tiers.

## 2. Est-ce que ça marcherait ?
- **Le lecteur intégré ne reconnaît Premium que s'il reçoit les cookies youtube.com.** C'est ce
  que dit l'aide YouTube : « make sure you're not blocking YouTube cookies »
  ([aide](https://support.google.com/youtube/answer/7437519)).
- **Dans une WebView Android, ces cookies manquent.** Les cookies tiers y sont refusés par défaut
  ([CookieManager](https://developer.android.com/reference/android/webkit/CookieManager)), et le
  stockage de la WebView n'est pas partagé avec Chrome.
- **Pour les avoir, il faudrait se connecter à Google dans la WebView**, ce qui est bloqué. Les
  contournements (faux agent de navigateur, copie de cookies) enfreignent la politique de Google et
  cassent au premier changement.
- **Un jeton OAuth ne sert à rien au lecteur intégré :** son API n'a aucun paramètre
  d'authentification. C'est une déduction, qu'aucune doc ne confirme.
- **Aucune page Google ne promet « pas de publicité dans les vidéos intégrées » aux abonnés
  Premium.** Je n'ai rien trouvé de public là-dessus.

## 3. Le Play Store
- **La règle « Abus d'appareil et de réseau »** vise les applis qui utilisent un service « in a
  manner that violates its terms of service »
  ([règle](https://support.google.com/googleplay/android-developer/answer/9888379)).
- **Les comptes liés :** une résiliation touche aussi les comptes « related »
  ([règle](https://support.google.com/googleplay/android-developer/answer/9899234)). Le compte qui
  possède le projet d'API et le compte Play sont le même.
- **La vérification des développeurs** commence le 30 sept. 2026 au Brésil, en Indonésie, à
  Singapour et en Thaïlande, puis partout en 2027
  ([guide](https://developer.android.com/developer-verification/guides)).
  - Elle rattache l'APK installé hors Play Store à notre identité.
  - Play Protect peut alors le désactiver à distance. C'est arrivé à SmartTube en nov. 2025, mais à
    cause d'une clé de signature volée
    ([Android Authority](https://www.androidauthority.com/google-disable-best-youtube-app-android-tv-3620176/)).

## 4. La page de confidentialité
Aujourd'hui, Ralenti ne traite aucune donnée de compte. Avec une connexion, il faudrait :
- **pour l'API YouTube (III.A.2, III.D.2.3) :**
  - une politique de confidentialité acceptée avant l'usage ;
  - le lien vers la page de sécurité Google, pour retirer l'accès ;
  - un bouton de déconnexion qui révoque le jeton tout de suite, et la suppression des données ;
- **pour les règles de Google sur les données des utilisateurs**
  ([User Data Policy](https://developers.google.com/terms/api-services-user-data-policy)) :
  décrire chaque usage, chiffrer le jeton, et respecter le « Limited Use » (pas de transfert, pas
  de publicité) ;
- **la vérification de l'écran de consentement par Google** pour les scopes YouTube, classés
  « sensibles » : vidéo de démonstration, domaine vérifié. Pas d'audit CASA, réservé aux scopes
  « restreints ». Ce classement vient d'une source partielle, à relire dans la Cloud Console ;
- **pour le RGPD :** déclarer le jeton comme donnée personnelle, avec sa base légale et sa durée de
  conservation.
