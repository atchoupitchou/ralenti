# Publier Ralenti dans le store des TV Samsung (Tizen)

- **Proposée le :** 2026-12-09, par l'utilisateur (relayée par web)
- **Type :** plateforme
- **Statut :** à l'étude

Suite de `2026-12-09-samsung.md` (étape 1, le navigateur, est faite). Ici, l'étape 3 : le store.

## L'idée
Web a fait une appli Samsung (branche `web`, `web/tizen/`) :
- c'est un cadre autour de `ralenti.app/tv`, chargé dans un iframe ;
- une vidéo non intégrable ouvre l'appli YouTube de la TV ;
- le certificat Samsung de l'utilisateur est prêt pour l'émulateur.

L'utilisateur veut savoir si cette appli peut entrer dans le store Samsung, et à quelles
conditions. Sept questions : le compte, l'appli hébergée, la relecture, le contenu YouTube,
l'écran VPN, la fiche du store, les délais.

**Légende.** **[S]** veut dire sourcé : écrit sur une page officielle, lue le 9 décembre 2026 (sources en bas).
**[D]** veut dire déduit : notre lecture, qui reste à confirmer.

## Ce qu'on a trouvé

### 1. Le compte : un particulier peut-il publier ?
- **[S]** Il existe deux sortes de vendeurs : le **Public Seller** et le **Partner Seller**.
  - Le Public Seller publie seulement aux États-Unis.
  - Le Partner Seller publie dans « tout pays » prévu par son contrat.
- **[S]** Pour devenir Partner Seller :
  - signer un contrat hors ligne avec Samsung (le siège ou une filiale locale) ;
  - envoyer une demande de partenariat depuis le Seller Office, avec l'adresse e-mail d'un
    « Content Manager » de Samsung ;
  - obtenir l'accord de ce Content Manager.

  Aucun frais ni aucun délai n'est indiqué. Si on ne connaît pas de Content Manager, on passe par
  le « 1:1 Q&A » du Seller Office.
- **[S]** Un compte de type « Individual » existe : pour lui, aucun numéro d'immatriculation n'est
  demandé dans les informations du vendeur.
- **[S]** Mais pour l'Union européenne :
  - la loi européenne sur les services numériques (DSA) impose « le numéro d'immatriculation de
    votre société ou entreprise » pour servir une appli dans un pays qu'elle couvre ;
  - il faut aussi une déclaration de conformité à la loi européenne sur l'accessibilité (EAA).
- **[D]** Donc, pour la France :
  - il faut une structure avec un numéro, une micro-entreprise suffit sans doute (SIRET) ;
  - et il faut le contrat de partenariat.

  Sans les deux, seuls les États-Unis sont possibles. On n'a trouvé aucun exemple de particulier
  devenu Partner.

### 2. L'appli hébergée (le site chargé dans un cadre)
- **[S]** Les applis hébergées, celles qui « chargent simplement une page web à une adresse
  donnée », ne sont pas acceptées, pour raison de sécurité :
  - elles sont admises seulement « dans certains cas particuliers » ;
  - il faut contacter son Content Manager avant d'envoyer l'appli ;
  - il faut être dans un groupe partenaire.
- **[S]** Une appli hébergée n'a pas accès aux API Tizen. Ses en-têtes de sécurité (CSP) ne
  doivent contenir ni `unsafe-inline` ni `unsafe-eval`.
- **[D]** Notre cadre est un paquet local qui charge `ralenti.app/tv` dans un iframe. Samsung le
  considérera très probablement comme une appli hébergée : tout ce qui s'affiche vient d'un site
  distant.
- **[D]** L'autre voie est d'**empaqueter l'appli web elle-même** dans le `.wgt` :
  - le HTML, le CSS et le JS sont dans le paquet ;
  - seuls `feed.json`, les vignettes et `changelog.json` viennent du réseau.

  C'est le cas normal d'une appli TV. Le prix à payer :
  - **[S]** chaque version (nouvelles fonctions, corrections) se publie avec un numéro plus élevé
    et repasse par la certification ;
  - **[S]** pendant une certification, on ne peut pas envoyer d'autre version pour le même groupe
    de modèles.

  Les matchs et les vidéos, eux, changent sans relecture, puisqu'ils viennent du feed.

### 3. Ce que la relecture vérifie
- **[S] Retour sur le premier écran :**
  - l'appli doit afficher **sa propre fenêtre de confirmation de sortie**, faite en HTML ;
  - elle ne quitte que si l'utilisateur répond « Oui » ;
  - Retour sur un écran de détail ramène à l'écran précédent ;
  - il ne faut pas intercepter l'appui long sur Retour, qui force la fermeture.
  - **[D]** Aujourd'hui, `web/tizen/shell.js` quitte directement depuis l'accueil (message `exit`).
    Il faut ajouter la confirmation.
- **[S] Perte de réseau :**
  - une fenêtre doit prévenir l'utilisateur ;
  - il faut arrêter ce qui utilise le réseau, revenir à l'écran précédent et surveiller le retour
    de la connexion ;
  - l'appli ne doit pas geler.
- **[S] Multitâche :**
  - obligatoire sur TV ;
  - mise en arrière-plan pendant une lecture : même effet que Retour ;
  - au retour au premier plan : vérifier le réseau et retrouver l'état d'avant.
- **[S] Lancement :** 10 secondes au plus entre le clic sur l'icône et le premier écran,
  5 secondes idéalement.
- **[S] Autres règles obligatoires :**
  - pas d'économiseur d'écran pendant une vidéo ;
  - les données de l'appli sont effacées à la désinstallation ;
  - les privilèges sont déclarés dans `config.xml` ;
  - aucun plantage ni gel.
- **[S]** Il faut joindre un fichier « App UI Description », qui décrit l'interface aux testeurs.
  - **[S]** Si le contenu dépend du pays, il faut lister les pays concernés, et laisser entrer les
    testeurs par VPN ou autoriser leurs adresses IP (champ « Geo IP Block »).
- **[D]** Liens qui sortent de l'appli : les pages lues ne disent rien. Le repli actuel vers
  `youtube.com/tv` dans la même fenêtre quitte notre appli, et Retour ne la retrouve peut-être pas.
  Il faut le tester sur une vraie TV ou sur l'émulateur.

### 4. Le contenu : des vidéos YouTube de diffuseurs officiels
- **[S] Règles de YouTube pour les développeurs :**
  - Ne pas offrir un service « substantiellement similaire » à YouTube.
  - Ne pas recopier ses « expériences principales », sauf si l'appli apporte « une valeur
    indépendante significative ».
  - La règle sur l'**agrégation** porte sur les *données de l'API* (statistiques, mesures) de
    plusieurs propriétaires. Elle n'interdit pas d'afficher des vidéos de chaînes différentes.
  - **[D]** La valeur propre de Ralenti : classer par match et par journée, choisir ses ligues,
    tenir compte du pays. C'est défendable, mais c'est un humain qui en jugera.
- **[S] Lecteur intégré (règles minimales de YouTube) :**
  - Le lecteur doit s'identifier par l'en-tête `Referer`. Une appli distribuée par un store
    utilise l'identifiant que ce store lui attribue (Tizen est cité).
  - Rien ne doit couvrir le lecteur, ni cadre ni contrôle.
  - Le lecteur fait au moins 200 × 200 px.
  - Pas de lecture automatique tant que le lecteur n'est pas visible à plus de moitié.
  - Il faut un lien vers les conditions d'utilisation de YouTube.
  - **[D]** Dans un paquet local, l'en-tête `Referer` ne sera pas `ralenti.app`. Il faut vérifier
    que les vidéos intégrables se lisent toujours (erreur 152/153 sinon).
- **[S] Ouvrir l'appli YouTube :** Samsung documente `tizen.application.launchAppControl`, qui
  sert à lancer une autre appli. La façon de passer **une vidéo précise** à l'appli YouTube, elle,
  n'est documentée ni par Samsung ni par YouTube :
  - des développeurs la demandent sur le forum Tizen depuis 2022, sans réponse officielle ;
  - la charge `PAYLOAD` `{"values":"v=ID"}` vient de la communauté (Home Assistant, Cobalt).
  - **[D]** Ce n'est pas interdit, mais rien ne le garantit : YouTube peut changer son appli.
  - Le privilège demandé est `application.launch`. Nous n'avons pas pu confirmer qu'il est
    ouvert à un vendeur non partenaire.
  - Les identifiants vus : `111299001912` pour les anciennes TV, `9Ur5IzDKqV.TizenYouTube` sur
    Tizen. Aucun n'est confirmé par une source officielle.
- **[S] Samsung et le contenu de tiers :**
  - aucune règle trouvée sur le contenu de tiers ou les droits d'auteur ;
  - seule interdiction écrite : violence, pornographie et injures ;
  - une appli de vidéo à la demande ne peut pas servir certains pays, dont la Chine, sans accord ;
  - la catégorie « Videos » est réservée aux applis autorisées pour un service mondial ;
  - une catégorie « Sports Broad Casting » existe.

### 5. L'écran VPN et les liens d'affiliation
- **[S]** Aucune règle Samsung trouvée sur les VPN, le contournement géographique ou
  l'affiliation.
  - Ce qui s'en approche : déclarer toute publicité, sinon l'appli peut être refusée.
  - Samsung refuse depuis août 2026 les applis qui contiennent un **proxy résidentiel** (Android
    Authority). C'est une autre chose, mais ça montre que le sujet est surveillé.
- **[S]** YouTube interdit de vendre de la publicité ou des promotions sur un écran qui contient
  des données YouTube, sauf si d'autres contenus y apportent assez de valeur propre.
- **[D]** Un écran qui pousse à acheter un VPN pour voir des vidéos bloquées par pays expose à deux
  objections :
  - le Content Manager de Samsung peut y voir du contournement des droits des diffuseurs, qui sont
    ses partenaires ;
  - l'affiliation est une publicité à déclarer.

  Le plus sûr : **une version store sans écran VPN** (ou sans liens d'affiliation), avec seulement
  « pas disponible dans ton pays ».

### 6. La fiche du store
- **[S] Icônes :**
  - logo 1920 × 1080 en PNG 32 bits avec transparence ;
  - fond 1920 × 1080 en PNG ou JPG ;
  - icône 512 × 423 en PNG 24 bits ;
  - chacune pèse moins de 300 Ko.
- **[S] Captures :** au moins 4, en 1920 × 1080, au format JPG, moins de 500 Ko chacune (une autre
  page admet 1280 × 720). Il faut aussi une image de fond pour la page de détail : 1920 × 1080 en
  JPG, 2 Mo au plus.
- **[S] Textes :**
  - un titre et une description (4 000 caractères au plus) dans chaque langue servie ;
  - au moins 3 mots-clés par langue ;
  - une catégorie.
- **[S] Classification d'âge :**
  - le vendeur la déclare, Samsung l'approuve ;
  - le Brésil et la Corée demandent un certificat ;
  - les applis 18+ sont interdites en Corée.
  - **[D]** Pour des résumés de sport, on vise 12+. Des blessures ou des bagarres montrées
    pourraient pousser vers 16+.
- **[S] Politique de confidentialité :** son URL est obligatoire si l'appli collecte des données
  personnelles. Elle est en anglais, et aussi en coréen pour la Corée.
- **[S] Autres informations :**
  - une adresse e-mail de support, pour les réclamations des utilisateurs ;
  - les informations du vendeur, exigées par les lois coréennes et européennes.
  - **[D]** Ralenti ne collecte rien de personnel. Une politique publiée sur le site reste prudente
    et ne coûte rien. `contact@ralenti.app` existe.
- **[S] Pays et années de TV :** on choisit les pays et les groupes de modèles à la publication.
  **[D]** Tizen 5.5 correspond aux TV de 2020, la cible de web.

### 7. Durée de la relecture et mises à jour
- **[S]** Samsung ne donne pas de durée : elle dépend des testeurs disponibles et du nombre de
  tours de correction. On peut demander une relecture accélérée par le 1:1 Q&A.
- **[S], forum Samsung :**
  - un développeur cite « environ 4 jours » d'après la documentation ;
  - un modérateur dit « on essaie en une semaine » ;
  - plusieurs fils parlent de 1 à 3 mois ;
  - la mise en ligne peut prendre encore quelques jours après l'accord.
- **[S] Mises à jour :**
  - chaque mise à jour est un paquet de version plus élevée, qui passe en certification ;
  - elle doit être signée **avec le même certificat d'auteur**. Si on perd ce certificat, il faut
    enregistrer l'appli de nouveau, comme une nouvelle ;
  - une mise à jour peut être rendue obligatoire, et l'appli ne s'ouvre alors plus sans elle.

## Ce que ça touche
- **Web :**
  - une version empaquetée de l'appli web, plutôt que le cadre ;
  - la fenêtre de sortie sur Retour à l'accueil ;
  - la fenêtre de perte de réseau ;
  - le multitâche (pause et reprise) ;
  - l'économiseur d'écran coupé pendant la lecture ;
  - une version sans écran VPN pour le store ;
  - l'en-tête `Referer` du lecteur ;
  - les icônes et les captures ;
  - le fichier App UI Description ;
  - une page de politique de confidentialité sur le site.
- **Android :**
  - rien dans l'appli ;
  - publier depuis `main` la page de politique de confidentialité que web prépare.
- **UX :** relire le parcours TV à la télécommande seule (Retour, sortie, perte de réseau), sur les
  captures de l'émulateur Tizen.
- **Version :** une appli Samsung empaquetée suit les versions de l'appli web, avec une certification
  à chaque version publiée.

## Recommandation
**Ne pas soumettre maintenant, mais préparer.**

L'obstacle n'est pas technique. Il est administratif :
- en France, il faut un numéro d'entreprise et un contrat de partenaire ;
- l'appli hébergée est refusée sauf accord préalable du Content Manager.

Dans l'ordre :
1. **Tout de suite, sans Samsung :** distribuer le `.wgt` actuel aux curieux, en mode développeur
   ou par TizenBrew, comme Downloader sur Android TV. En même temps, faire les corrections de la
   relecture qui améliorent aussi cet usage : sortie confirmée, perte de réseau, reprise.
2. **Quand l'utilisateur le décide :**
   - ouvrir un compte Seller Office ;
   - écrire par le 1:1 Q&A pour demander à la fois le partenariat et si une appli hébergée de
     résumés YouTube officiels est envisageable.

   Leur réponse fixe la suite : un cadre accepté, un paquet complet, ou rien.
3. **Si Samsung dit oui :** faire la version empaquetée sans écran VPN, puis soumettre d'abord
   aux États-Unis, ce que permet le simple statut de Public Seller. Cela teste la relecture avant
   d'engager la France.

## Ce qui manque
- **Utilisateur :**
  - décider d'une structure (micro-entreprise) si la France est visée : le DSA demande un numéro ;
  - créer le compte Seller Office et la demande de partenariat ;
  - **sauvegarder le certificat d'auteur Samsung** hors de la machine : le perdre oblige à publier
    une nouvelle appli ;
  - valider le texte de la politique de confidentialité ;
  - dire si l'écran VPN peut disparaître de la version store.
- **Web :**
  - les corrections de la section 3 ;
  - la version empaquetée ;
  - le test sur l'émulateur de l'ouverture de l'appli YouTube avec une vidéo, de Retour et du repli
    vers `youtube.com/tv` ;
  - les icônes et captures ;
  - la page de politique de confidentialité ;
  - le fichier App UI Description.
- **Android :** publier la page de politique de confidentialité depuis `main`, rien d'autre.
- **UX :** relire le parcours TV Samsung une fois les corrections faites.
- **Périmètre :** relire la question une fois la réponse de Samsung reçue.
- **Non vérifié :**
  - le niveau du privilège `application.launch` ;
  - les identifiants de l'appli YouTube ;
  - si un iframe compte bien comme appli hébergée ;
  - les durées réelles de relecture.

## Décision
En attente de l'utilisateur.

## Sources
Toutes lues le 9 décembre 2026.

**Samsung**
- Applis hébergées : https://developer.samsung.com/smarttv/develop/faq/hosted-applications.html
- Membres du Seller Office (Public et Partner) : https://developer.samsung.com/tv-seller-office/guides/membership/becoming-seller-office-member.html
- Devenir partenaire : https://developer.samsung.com/tv-seller-office/guides/membership/becoming-partner.html
- Informations de l'appli (DSA, EAA, pays, publicité, Geo IP Block, catégories) : https://developer.samsung.com/tv-seller-office/guides/applications/entering-application-information.html
- Fonctions obligatoires : https://developer.samsung.com/smarttv/develop/development-checklist/mandatory-features.html
- Touche Retour et sortie : https://developer.samsung.com/smarttv/develop/guides/fundamentals/terminating-applications.html
- Liste de contrôle avant publication : https://developer.samsung.com/tv/distribute/launch-checklist
- Icônes et captures : https://developer.samsung.com/smarttv/design/app-icons-and-screenshots.html
- Classification d'âge : https://developer.samsung.com/tv-seller-office/checklists-for-distribution/age-rating.html
- Questions sur la certification : https://developer.samsung.com/tv-seller-office/faq/certification-process.html
- Questions sur les mises à jour : https://developer.samsung.com/tv-seller-office/faq/application-update.html
- API Application (launchAppControl) : https://developer.samsung.com/smarttv/develop/api-references/tizen-web-device-api-references/application-api.html

**Forums et presse**
- Forum Samsung, durée de relecture : https://forum.developer.samsung.com/t/the-length-of-tizen-app-approval-process/26479 et https://forum.developer.samsung.com/t/app-review-time-3-months-and-counting/20062
- Forum Tizen, ouvrir une vidéo dans l'appli YouTube : https://developer.tizen.org/forums/web-application-development/youtube-deeplink-tizen-app
- Ouvrir une vidéo YouTube sur une TV Samsung (Home Assistant) : https://community.home-assistant.io/t/play-youtube-videos-on-samsung-tv-without-extra-devices-no-chromecast-no-nothing/259880
- Samsung et les proxys résidentiels (août 2026) : https://www.androidauthority.com/samsung-smart-tv-residential-proxy-crackdown-3694334/
- Parcours de Jellyfin dans le Seller Office (cas VPN, défauts bloquants) : https://github.com/jellyfin/jellyfin-tizen/issues/222

**YouTube**
- Règles pour les développeurs (III.E agrégation, III.G publicité, III.I substitut) : https://developers.google.com/youtube/terms/developer-policies
- Fonctions minimales requises (lecteur intégré, Referer, identifiant de store) : https://developers.google.com/youtube/terms/required-minimum-functionality
