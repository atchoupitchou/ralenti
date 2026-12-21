# Fire TV sous Vega OS, et le magasin d'Amazon

- **Demandée le :** 2026-12-10, par l'utilisateur (« oui pour l'étude Vega OS avec périmètre »,
  relayé par ux), sur un signal d'ux à propos de la tuile Fire TV.
- **Statut :** étude terminée, en attente d'une décision.

## Ce qui change chez Amazon
- **Vega OS** est le nouveau système des Fire TV. C'est un Linux, avec des applis React Native :
  pas d'APK et pas de moteur Android
  ([Amazon, guide de portage](https://developer.amazon.com/apps-and-games/blogs/2026/10/port-your-tv-app-to-react-native-with-adbt)).
- **Les clés concernées :**
  - le Fire TV Stick 4K Select (2025), premier sous Vega
    ([Amazon](https://developer.amazon.com/apps-and-games/blogs/2025/09/announcing-vega-os)) ;
  - d'après des guides non officiels, le Fire TV Stick HD (2026) et le Fire TV Stick 4K de
    3e génération (2026)
    ([zer0byte](https://zer0byte.cc/firestick/vega-os)).

  Les modèles 4K Plus, 4K Max et Cube restent sous Fire OS (Android). Amazon dit que **toutes les
  futures clés** seront sous Vega.
- **Aucune installation hors magasin sur Vega.** « Only apps from the Amazon Appstore are
  available for download » ; l'appli Downloader n'y existe pas
  ([Tom's Guide](https://www.tomsguide.com/entertainment/streaming-devices/amazon-kills-fire-stick-sideloading-apparently-malware-and-piracy-are-to-blame),
  [Digital Trends](https://www.digitaltrends.com/home/amazons-new-fire-sticks-are-turning-sideloading-into-a-thing-of-the-past/)).

**Conséquence :** quelqu'un qui achète une clé Fire TV aujourd'hui ne peut pas installer
Ralenti. Notre guide d'installation (Downloader + APK) ne marche que sur les Fire TV sous Fire OS.
Je n'ai pas pu confirmer qu'il existe un navigateur (Silk) sur Vega : une seule source, faible,
l'affirme. Si c'est vrai, `ralenti.app/tv` y serait une solution d'attente.

## L'appli web sur Vega : oui, en principe
La documentation de Vega prévoit les **applis web dans une WebView** (Chromium), y compris une
adresse HTTPS hébergée
([Build Web Apps with WebView](https://developer.amazon.com/docs/vega/0.24/develop-your-app-with-webview.html)).
- **La télécommande :** les flèches, OK et lecture/pause arrivent à la page. Le bouton Retour aussi,
  avec `allowSystemKeyEvents`.
- **Ce qui ne marche pas :** `window.open()`, l'ouverture d'un navigateur externe, les
  téléchargements.
- **Ce qui n'est pas dit :** rien sur un lecteur YouTube intégré (iframe) ni sur la lecture
  automatique. **C'est le point à tester en premier.**

Une appli Vega pour Ralenti serait donc une **coquille React Native minimale qui ouvre
`ralenti.app/tv`**. On n'aurait pas à réécrire l'appli : web garde une seule base de code pour
Tizen, webOS et Vega.

## Le magasin d'Amazon
- **Une seule fiche pour les deux systèmes.** L'APK actuel (Fire OS) et la coquille Vega partagent
  la même fiche, à condition d'avoir le même nom de paquet (`app.ralenti.tv`).
- **Ce que ça règle :** la tuile pleine sur Fire TV (le signal d'ux), et les mises à jour faites par
  le magasin, sans passer par le site.
- **La [politique de contenu](https://developer.amazon.com/docs/policy-center/understanding-content-policy)
  n'a pas de règle sur YouTube, ni sur les applis qui enveloppent un site.** Deux points demandent
  une réponse soignée :
  1. **La propriété intellectuelle** : « you must have permission to use third-party copyrighted
     content ».

     Notre réponse : Ralenti ne copie ni n'héberge aucune vidéo. Il lance le lecteur officiel de
     YouTube, sur des vidéos que les ligues, les clubs et les diffuseurs ont publiées eux-mêmes,
     dans les pays où ils les ont rendues visibles. C'est l'argument du recours Proton.
  2. **Le contenu publié par des utilisateurs** : il faut un filtre, une vérification d'âge et un
     moyen de signaler un contenu.

     Notre réponse : Ralenti ne montre que des chaînes officielles choisies par nous. Ce n'est pas
     du contenu d'utilisateurs, mais un examinateur peut voir les choses autrement. Prévoir un
     lien « signaler une vidéo » vers contact@ralenti.app.
- **Le compte développeur Amazon** est gratuit. Il demande une identité et des informations
  fiscales : c'est la même question que pour le magasin Samsung (forme de l'entreprise).

## Le simulateur pour ux
Le kit Vega fournit un appareil virtuel (Vega Virtual Device). Les conditions trouvées datent de la
version 0.21 : Ubuntu 20.04 ou plus récent, ou macOS, 20 Go de disque et KVM
([installation du kit](https://developer.amazon.com/docs/vega/0.21/install-vega-sdk.html)).

Notre machine a KVM et 28 Go libres, mais elle est sous Debian 13, pas Ubuntu, et la mémoire
demandée n'est pas indiquée. Le simulateur compte comme « un émulateur à la fois », et l'émulateur
appartient à android : à essayer seulement en dehors de ses sessions.

Les comportements de la WebView diffèrent entre le simulateur et une vraie clé
([firetv-webview-probe](https://github.com/simpleciki/firetv-webview-probe)). Le test qui compte
se fait donc sur une vraie clé Vega : un Fire TV Stick HD (2026) coûte environ 35 €.

## Recommandation
1. **Maintenant, sans frais :** sur le site, dire que les clés Fire TV récentes (4K Select, HD
   2026, 4K 3e génération) n'acceptent pas l'installation, et renvoyer vers `ralenti.app/tv` si
   un navigateur existe sur la clé. On évite ainsi qu'un visiteur suive le guide pour rien. Pour
   web.
2. **Ensuite, une seule étape :** soumettre l'**APK actuel au magasin d'Amazon** (Fire OS). On
   obtient la tuile pleine, les mises à jour automatiques et un canal, sans code. Il faut le compte
   développeur, donc la décision sur l'identité ou l'entreprise.
3. **Puis :** une **coquille Vega** qui ouvre `/tv`, d'abord testée sur une vraie clé Vega (à
   acheter, environ 35 €). Elle s'ajoute à la même fiche du magasin. Pour web (la page), avec
   android pour la coquille React Native s'il la prend.
4. Le simulateur, seulement si ux le veut, en dehors des sessions de l'émulateur d'android.
