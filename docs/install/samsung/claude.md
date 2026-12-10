# Installer Ralenti sur une TV Samsung, guide pour Claude

Ce guide s'adresse à Claude (Claude Code, avec un terminal sur le Mac de la personne). La personne
t'a demandé d'installer **Ralenti** sur sa TV Samsung. Fais le maximum toi-même. Ne lui demande que
ce qui se fait forcément à la main : quelques réglages sur la TV avec la télécommande, et la
connexion à son compte Samsung dans le navigateur.

Ralenti est une appli gratuite et open source de résumés de matchs (https://ralenti.app,
code sur https://github.com/atchoupitchou/ralenti). Sur Samsung, l'appli est un petit cadre qui
ouvre la version web, `ralenti.app/tv` : son contenu se met à jour tout seul, sans réinstaller.

## Ce qu'il faut savoir avant de commencer

- Hors du store Samsung, une appli s'installe en **mode développeur**. Elle doit être signée avec un
  **certificat Samsung lié à cette TV** (son identifiant, le DUID). Ce certificat se crée
  gratuitement en se connectant à un compte Samsung.
- **Les TV de 2025 et 2026 (Tizen 9 et 10) n'ont pas encore été essayées** avec ce guide : la
  personne est la première. Vérifie chaque étape avant de passer à la suivante. Si un outil ne marche
  pas, passe à l'autre voie, et note précisément ce qui s'est passé pour le compte rendu de la fin.
- Règles :
  - Ne demande jamais un mot de passe dans la conversation : la connexion Samsung se fait dans le navigateur.
  - N'affiche pas les mots de passe des certificats.
  - Demande l'accord de la personne avant d'installer un logiciel sur son Mac.
- Parle simplement à la personne : une seule consigne à la fois, avec le nom exact des boutons.

## Ce qu'il te faut

- La TV et le Mac sur le même réseau, la TV allumée.
- Le paquet de l'appli : https://ralenti.app/samsung/ralenti.wgt. Télécharge-le dans
  `~/Ralenti-TV/`. Il est signé par Ralenti ; il sera signé à nouveau avec le certificat de la personne.
- L'identifiant de l'appli : `RalentiAPP.Ralenti`.

## 1. Trouver la TV (sans rien demander)

1. Adresse du Mac : `ipconfig getifaddr en0` (sinon `en1`).
2. Si tu as accès à **Home Assistant** (un serveur MCP, ou l'API avec un jeton) : l'intégration
   Samsung TV donne l'adresse IP de la TV, et `media_player.turn_on` peut l'allumer. Sinon, cherche
   la TV sur le réseau. Les TV Samsung répondent sans authentification sur le port 8001 :
   ```sh
   NET=$(ipconfig getifaddr en0 | cut -d. -f1-3)
   for i in $(seq 1 254); do
     curl -s -m 0.4 "http://$NET.$i:8001/api/v2/" | grep -q '"type"' && echo "$NET.$i"
   done
   ```
3. Lis `http://<IP_TV>:8001/api/v2/` et garde ces champs de `device` :
   - `modelName` (par exemple QE85…) ;
   - `model`, qui commence par l'année : « 25_ » ou « 26_ » ;
   - `developerMode` et `developerIP`.

Si aucune TV ne répond, demande à la personne d'allumer la TV, puis recommence.

## 2. Le mode développeur (la personne, sur la TV)

S'il n'est pas déjà réglé (`developerMode` vaut « 1 » et `developerIP` est l'adresse du Mac),
dis à la personne, une consigne à la fois :

1. Sur la TV, ouvrir **Applications** (depuis l'accueil).
2. Taper **1 2 3 4 5** avec la télécommande. Sur une télécommande sans chiffres, le bouton **123**
   (ou un appui long sur le bouton du micro, selon le modèle) affiche un pavé numérique à l'écran.
3. Dans la fenêtre « Developer mode » : mettre **On**, puis entrer l'adresse du Mac (donne-la-lui)
   dans « Host PC IP », puis **OK**.
4. Redémarrer la TV : garder le bouton marche appuyé jusqu'à ce que le logo Samsung réapparaisse.

Vérifie ensuite toi-même avec `/api/v2/` que `developerMode` vaut « 1 » et que `developerIP` est
l'adresse du Mac. Si ce n'est pas le cas, recommence le point 3.

## 3. Le certificat et l'installation

Trois voies, dans cet ordre. Commence par A. Passe à la suivante si une voie échoue, et note
l'erreur exacte pour le compte rendu.

### Voie A : Apps2Samsung (la voie principale)

Outil open source (GPL-3.0) qui crée le certificat Samsung, signe et installe une appli. Il existe
en ligne de commande pour Mac, ce qui te permet de presque tout faire toi-même :
https://github.com/Apps2Samsung/Apps2Samsung

1. Avec l'accord de la personne, prends la dernière version **stable** dans les Releases :
   l'outil en ligne de commande (`Apps2Samsung.Cli-<version>-<plateforme>`, macOS arm64 si
   `uname -m` affiche « arm64 », sinon x64), et au besoin l'appli de bureau
   (`…-macos-arm64.dmg` ou `…-macos-x64.dmg`). Vérifie les noms exacts dans la liste des fichiers
   de la release.
2. Le binaire s'appelle `apps2samsung-cli`. macOS le bloque tant que la quarantaine n'est pas levée :
   `xattr -d com.apple.quarantine apps2samsung-cli`. Lance ensuite `apps2samsung-cli --help` et lis
   les commandes de la version installée : celles qui suivent viennent du README et peuvent avoir changé.
3. Vérifie que l'outil voit la TV : `apps2samsung-cli scan`, puis
   `apps2samsung-cli cert --tv <IP_TV>` (le certificat qui couvre cette TV).
4. Le certificat : la première fois, l'outil ouvre la **connexion Samsung** dans le navigateur du
   Mac (`--no-browser` affiche l'adresse au lieu de l'ouvrir). La personne s'y connecte avec son
   compte Samsung ; le certificat est ensuite réutilisé pour chaque installation.
5. L'installation de `~/Ralenti-TV/ralenti.wgt` :
   - essaie d'abord en ligne de commande : `apps2samsung-cli install ~/Ralenti-TV/ralenti.wgt --tv <IP_TV>`
     (le README ne montre `install` qu'avec un nom du catalogue ; regarde `--help` pour un fichier
     local). Lancé sans argument dans un terminal, l'outil ouvre aussi un menu qui affiche la
     commande de chaque étape avant de l'exécuter ;
   - sinon, `apps2samsung-cli sign ~/Ralenti-TV/ralenti.wgt -o ~/Ralenti-TV/ralenti-signe.wgt --tv <IP_TV>`
     signe le paquet seulement ; installe ensuite ce fichier signé avec la voie C, étape 4 ;
   - ou, en dernier recours, l'appli de bureau Apps2Samsung : la personne choisit la tuile
     **Custom WGT / TPK**, sélectionne `~/Ralenti-TV/ralenti.wgt`, puis **Install**.
6. Passe à l'étape 4 pour vérifier.

### Voie B : TizenBrew Installer

Outil communautaire (GPL-3.0) qui sait aussi créer le certificat Samsung et installer un `.wgt`
personnel (depuis sa version 1.1.3, avec nouvelle signature pour les TV Tizen 7 et plus récentes).
Le projet d'origine est https://github.com/reisxd/TizenBrewInstaller. La version Mac et un outil en
ligne de commande viennent d'une copie (fork) : https://github.com/maikokuipers/TizenBrewInstaller.

1. Prends `TizenBrewInstaller-macos-arm64.zip` sur un Mac Apple Silicon, sinon
   `TizenBrewInstaller-macos-x64.zip`, dans les Releases du projet (celles du fork, ou celles de
   reisxd vers lesquelles il renvoie). Décompresse-la dans `~/Applications`. L'appli n'est pas
   notariée par Apple : avec l'accord de la personne, retire la quarantaine avec
   `xattr -dr com.apple.quarantine "<app>"`, ou dis-lui de l'ouvrir la première fois par clic
   droit, puis Ouvrir.
2. Ouvre l'appli : elle affiche son assistant dans le navigateur, sur `http://localhost:8091`.
   La personne y choisit sa TV. Pour les TV Tizen 7 et plus récentes, elle se connecte une fois à
   son compte Samsung : c'est ce qui crée le certificat pour sa TV.
3. Installe ensuite `~/Ralenti-TV/ralenti.wgt` comme fichier personnel (« Custom WGT File » ou
   l'équivalent dans l'interface), ou avec le script du fork :
   `node cli/send-to-tv.mjs <IP_TV> ~/Ralenti-TV/ralenti.wgt`.
   L'assistant propose aussi TizenBrew et TizenTube : ils ne sont pas nécessaires pour Ralenti.
4. Passe à l'étape 4 pour vérifier.

### Voie C : outils Samsung en ligne de commande (Tizen Studio)

1. Installe Tizen Studio en version ligne de commande pour macOS (« CLI installer » sur
   https://developer.tizen.org/development/tizen-studio/download), puis, avec son gestionnaire
   de paquets (`package-manager-cli`), les extensions **Samsung Certificate Extension** et **TV Extensions**.
2. Connecte la TV : `sdb connect <IP_TV>` puis `sdb devices`. L'identifiant de la TV se lit avec
   `sdb -s <IP_TV>:26101 shell 0 getduid`.
3. Certificat : ouvre le **Certificate Manager** (`tools/certificate-manager/`). La personne crée
   un certificat **Samsung** de type TV, se connecte à son compte Samsung dans la fenêtre qui
   s'ouvre, et garde le DUID de la TV proposé (la TV doit être connectée). Note le nom du profil.
4. Signe le paquet à nouveau et installe-le :
   ```sh
   tizen package -t wgt -s <profil> -- ~/Ralenti-TV/ralenti.wgt
   tizen install -n ralenti.wgt -- ~/Ralenti-TV -s <IP_TV>:26101
   ```
   Un paquet déjà signé par Apps2Samsung (voie A, `sign`) s'installe directement avec la seconde
   commande. Utilise `tizen install -n`, pas `sdb install` : ce dernier copie le paquet sans
   enregistrer l'appli. Une erreur de certificat ou de privilège veut presque toujours dire que le
   certificat ne contient pas le DUID de cette TV.

## 4. Vérifier

1. Lance l'appli (`tizen run -p RalentiAPP.Ralenti -s <IP_TV>:26101` si tu as la voie C ; Apps2Samsung la lance souvent tout seul), ou demande
   à la personne de l'ouvrir dans **Applications**, où elle apparaît sous le nom Ralenti.
2. Demande-lui de confirmer :
   - l'accueil s'affiche en moins de 15 secondes, et la télécommande déplace la sélection ;
   - une vidéo se lit dans l'appli ;
   - une vidéo marquée « Ouvrir sur YouTube » (certaines chaînes refusent la lecture hors de
     YouTube) ouvre l'appli YouTube **sur la bonne vidéo**. C'est le point le moins sûr :
     note ce qui s'affiche ;
   - Retour sur l'accueil propose « Quitter Ralenti ? ».
3. Le mode développeur peut rester activé. Si la personne veut l'enlever : Applications, 1 2 3 4 5,
   Off. Mais une réinstallation le demandera de nouveau.

## 5. À savoir pour la suite

- Le contenu de Ralenti se met à jour tout seul. Réinstaller n'est utile que si l'appli
  disparaît, par exemple après une mise à jour de la TV ou quand le certificat expire : recommence alors l'étape 3, avec la même voie.
- Garde `~/Ralenti-TV/`, l'outil utilisé et le certificat créé. Avec eux, une réinstallation prend deux minutes.

## Compte rendu

À la fin, écris pour la personne un court compte rendu à envoyer à l'ami qui lui a donné ce guide :

- le modèle de la TV, son année et le `model` de `/api/v2/` ;
- la voie utilisée (A Apps2Samsung, B TizenBrew Installer ou C Tizen Studio), et la version de l'outil ;
- ce qui a échoué, avec le message d'erreur exact ;
- le résultat des quatre vérifications de l'étape 4, surtout celle de l'appli YouTube.
