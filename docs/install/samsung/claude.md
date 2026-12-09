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

Deux voies. Commence par A : elle crée le certificat sans Tizen Studio. Passe à B si A échoue.

### Voie A : TizenBrew Installer (le plus simple pour la personne)

Outil communautaire qui sait créer le certificat Samsung et installer une appli :
https://github.com/maikokuipers/TizenBrewInstaller

1. Prends la dernière version dans les Releases : `TizenBrewInstaller-macos-arm64.zip` sur un Mac
   Apple Silicon (`uname -m` affiche « arm64 »), sinon `TizenBrewInstaller-macos-x64.zip`.
   Décompresse-la dans `~/Applications`. L'appli n'est pas notariée par Apple : avec l'accord de la
   personne, retire la quarantaine avec `xattr -dr com.apple.quarantine "<app>"`, ou dis-lui de
   l'ouvrir la première fois par clic droit, puis Ouvrir.
2. Ouvre l'appli : elle affiche son assistant dans le navigateur, sur `http://localhost:8091`.
   La personne y choisit sa TV. Pour les TV Tizen 7 et plus récentes, elle se connecte une fois à
   son compte Samsung : c'est ce qui crée le certificat pour sa TV.
3. Installe ensuite `~/Ralenti-TV/ralenti.wgt` comme « fichier choisi » (installation d'un
   paquet `.wgt` personnel, avec nouvelle signature pour Tizen 7 et plus) :
   - lis le README et l'interface pour trouver l'option exacte, par exemple l'écran avancé
     `http://localhost:8091/ui/dist/index.html/advanced` ;
   - ou utilise le script `cli/send-to-tv.mjs` du dépôt : `node cli/send-to-tv.mjs <IP_TV> ~/Ralenti-TV/ralenti.wgt`.
   L'assistant propose aussi TizenBrew et TizenTube : ils ne sont pas nécessaires pour Ralenti.
4. Passe à l'étape 4 pour vérifier.

### Voie B : outils Samsung en ligne de commande (Tizen Studio)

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
   Utilise `tizen install -n`, pas `sdb install` : ce dernier copie le paquet sans enregistrer l'appli.
   Une erreur de certificat ou de privilège veut presque toujours dire que le certificat ne contient
   pas le DUID de cette TV.

## 4. Vérifier

1. Lance l'appli (`tizen run -p RalentiAPP.Ralenti -s <IP_TV>:26101` si tu as la voie B), ou demande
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
  disparaît, par exemple après une mise à jour de la TV ou quand le certificat expire : recommence alors l'étape 3.
- Garde `~/Ralenti-TV/` et le profil de certificat créé. Avec eux, une réinstallation prend deux minutes.

## Compte rendu

À la fin, écris pour la personne un court compte rendu à envoyer à l'ami qui lui a donné ce guide :

- le modèle de la TV, son année et le `model` de `/api/v2/` ;
- la voie utilisée (A ou B) ;
- ce qui a échoué, avec le message d'erreur exact ;
- le résultat des quatre vérifications de l'étape 4, surtout celle de l'appli YouTube.
