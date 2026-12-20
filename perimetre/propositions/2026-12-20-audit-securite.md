# Audit de sécurité de départ (gratuit, une seule fois), et le cadre de l'agent « cyber »

**Demande :** l'utilisateur, le 20 déc. 2026, par l'orchestrateur (t1z). Il voulait un agent
« cyber » dès 10 000 utilisateurs par jour. L'orchestrateur a proposé un audit tout de suite et
l'agent plus tôt. L'utilisateur : « 1. ok 2. périmètre, c'est lui qui est chargé des études. »

**Statut :** les deux questions sont réglées le 20 déc. (voir la fin).

**Méthode :** j'ai lu des fichiers et des réglages :
- l'API GitHub, avec le jeton de `gh` ;
- l'API Cloudflare, avec la clé de lecture ;
- les droits des fichiers sur la machine.

Aucun test, aucune requête vers nos sites autre que la lecture des statistiques.

**Ce que je n'ai pas pu lire, et que l'utilisateur vérifie lui-même :**
- la double authentification de ses comptes ;
- les alertes de secrets de GitHub ;
- la présence d'une copie hors ligne de la clé de signature.

**Ce dossier est public :** ce dépôt est publié sur GitHub. La liste des clés, avec leur
emplacement et la façon de les renouveler, est donc dans un fichier privé, sur la machine, hors du
dépôt : `~/.local/share/ralenti/securite/cles.md` (droits 600). Ici, seulement ce qui est déjà
visible de l'extérieur ou sans danger à écrire.

## En bref : les sept choses à faire, par ordre d'importance

| # | Quoi | Pourquoi | Qui | Temps |
|---|---|---|---|---|
| 1 | **Copie hors ligne de la clé de signature de l'APK**, chiffrée, à deux endroits | Si elle est perdue, aucun appareil déjà installé ne peut recevoir de mise à jour : il faudrait désinstaller et réinstaller partout | l'utilisateur | 15 min |
| 2 | **Double authentification** sur l'e-mail, GitHub, Cloudflare, Google, Meta, le bureau d'enregistrement du domaine. Codes de secours rangés hors de la machine | Ces comptes donnent l'appli, le site et le domaine. L'e-mail permet de réinitialiser tous les autres | l'utilisateur | 30 min |
| 3 | **Protéger la branche `main`** : pas de suppression, pas de réécriture de l'historique | `main` publie tout : le site, `version.json`, le flux | android (t1q) propose, l'utilisateur coche | 5 min |
| 4 | **Alertes Dependabot et mises à jour de sécurité** ; actions GitHub épinglées à leur empreinte | Elles sont aujourd'hui fermées ; nos actions suivent une étiquette qui peut changer | android | 30 min |
| 5 | **Cloudflare : HTTPS partout, TLS 1.2 au minimum, HSTS** (sans les sous-domaines au départ) | Ces trois réglages gratuits sont aujourd'hui désactivés ou au plus bas | l'utilisateur, avec web (t17) qui vérifie les TV | 10 min |
| 6 | **Un dossier de clés propre** : une clé par usage, droits restreints, celles sans usage retirées | Cinq agents partagent le même compte sur la machine | android, l'utilisateur | 1 h |
| 7 | **Compter les tentatives dans l'admin** (étape 1 ou 2) | Voir venir, sans rien payer | web, avec l'admin | inclus |

Tout est gratuit.

## 1. Comptes : la double authentification

| Compte | Ce qu'il donne | Lu par moi | À faire |
|---|---|---|---|
| E-mail de l'utilisateur | la réinitialisation de tous les autres | non | 2FA par application ou clé physique, pas par SMS ; codes de secours sur papier |
| GitHub (`atchoupitchou`) | le code, la publication du site et du flux, les releases de l'APK, les secrets du robot | non : le jeton de la machine n'y a pas accès | vérifier dans Settings → Password and authentication ; GitHub l'exige de toute façon pour qui publie du code |
| Cloudflare | le domaine (DNS), le cache, R2 où est l'APK (`dl.ralenti.app`), les Workers, bientôt l'admin | non | My Profile → Authentication → 2FA |
| Bureau d'enregistrement de ralenti.app | le domaine lui-même | non | 2FA et verrou de transfert ; vérifier la date d'expiration et le renouvellement automatique |
| Google | les clés YouTube, Search Console, la Play Console | non | 2FA ; la Play Console l'exige |
| Meta (Threads) | le compte @ralenti.app et son jeton | non | 2FA |

**L'e-mail est le compte le plus important** : celui qui le tient réinitialise tout le reste.

## 2. Le dépôt GitHub

Lu le 20 déc. :

| Réglage | État | Proposition |
|---|---|---|
| Visibilité | public | normal : le code est ouvert |
| Collaborateurs | l'utilisateur seul | bien |
| Analyse des secrets | **activée** | bien |
| Blocage des secrets au moment du push | **activé** | bien : un push contenant une clé reconnue est refusé |
| Motifs génériques (mots de passe, clés sans format connu) | désactivé | l'activer, c'est gratuit sur un dépôt public |
| Alertes Dependabot (dépendances vulnérables) | **désactivées** | les activer |
| Mises à jour de sécurité Dependabot | désactivées | les activer pour `backend/` (pip) et pour les actions |
| Protection de `main` | **aucune** | règle : pas de suppression, pas de push forcé. Pas de revue obligatoire : l'utilisateur est seul, et android pousse directement |
| Droits par défaut des workflows | lecture | bien |
| Droits du workflow du flux | écriture du contenu, des Pages, jeton d'identité | nécessaires à la publication ; à garder, mais seulement dans ce workflow |
| Actions autorisées | toutes | n'autoriser que celles de GitHub et celles qu'on a vérifiées |
| Actions épinglées | à une étiquette (`checkout@v4`, `deploy-pages@v4`…) | les épingler à leur empreinte (SHA) : une étiquette peut être déplacée par qui prend le contrôle de l'action |
| Environnement `github-pages` | limité à certaines branches | bien |

**Si une clé fuit dans un commit :** le blocage au moment du push arrête la plupart des cas. Sinon :
1. **renouveler d'abord** (voir la section 5), effacer l'historique ensuite ;
2. une clé poussée sur un dépôt public est lue par des robots en quelques minutes.

## 3. La clé de signature de l'APK

**Ce qu'elle fait :** Android n'installe une mise à jour que si elle est signée par la même clé
que l'appli déjà installée.

- **Perdue :**
  - aucune mise à jour possible pour les appareils qui ont l'APK du site ;
  - il faudrait une nouvelle appli, que chacun désinstalle l'ancienne, perde ses réglages et
    réinstalle ;
  - il n'y a pas de recours.
- **Volée :**
  - le voleur peut signer une fausse mise à jour, que les appareils accepteraient ;
  - mais il lui faut aussi la livrer, par la chaîne de mise à jour (section 4) ;
  - les deux ensemble sont le vrai danger.
- **Play Store :** Google garde la clé de l'appli publiée (« signature d'application par
  Google Play »). La clé que nous gardons pour Google ne sert qu'à envoyer les versions ; si elle
  est perdue, Google la remplace. Le risque ci-dessus ne touche donc que l'APK du site.

**État :**
- la clé est sur la machine, dans un dossier lisible par le seul compte de l'utilisateur ;
- son mot de passe est dans un fichier à côté, comme le fait Gradle d'habitude ;
- **je ne connais aucune copie ailleurs.**

**Proposition :**
1. Deux copies chiffrées hors de la machine. Par exemple :
   - une clé USB rangée chez l'utilisateur ;
   - un gestionnaire de mots de passe ou un coffre chiffré dans un stockage en ligne.
2. Le mot de passe noté séparément de la clé.
3. Vérifier une fois qu'une copie restaurée signe bien : android compare l'empreinte du
   certificat avec celle de l'APK publié.
4. Noter l'empreinte SHA-256 du certificat dans ce dossier. Elle est publique : elle figure dans
   chaque APK.

## 4. La chaîne de mise à jour de l'appli

| Maillon | Où | Qui peut y écrire |
|---|---|---|
| `version.json` (le numéro, l'adresse et l'empreinte SHA-256 de l'APK) | GitHub Pages, écrit par le workflow du flux depuis `main` | quiconque pousse sur `main` : l'utilisateur, et les agents par sa clé SSH ou son jeton |
| L'APK sur `dl.ralenti.app` | R2 de Cloudflare | la clé Cloudflare « infra » (droit d'écriture sur R2) |
| L'APK de repli | GitHub Pages (`ralenti.app/ralenti.apk`) et la release GitHub | quiconque pousse sur `main` ou crée une release |
| L'appli | vérifie l'empreinte SHA-256 donnée par `version.json` | — |
| Android | vérifie que la signature est la même que celle de l'appli installée | — |

**Ce qui protège vraiment, c'est la signature.**
- L'empreinte de `version.json` détecte un téléchargement abîmé, mais pas une attaque : celui qui
  écrit `version.json` écrit aussi l'empreinte.
- Une fausse mise à jour demande donc **la clé de signature et un accès en écriture** à `main`
  ou à R2.

**Propositions :**
- garder la clé de signature hors de portée des agents (section 6) ;
- protéger `main` (section 2) ;
- donner à R2 une clé limitée à l'espace de l'APK, pas à tout le compte ;
- pour android, une retouche à décider : l'appli accepte aujourd'hui une mise à jour sans
  empreinte si `version.json` n'en donne pas. Elle pourrait l'exiger, ce qui ne coûte rien.

## 5. Les clés et jetons à renouveler en cas de fuite

La liste complète, avec l'emplacement de chacun et la marche à suivre, est dans le fichier privé
`~/.local/share/ralenti/securite/cles.md`.

**En résumé, il y en a 17 :**
- YouTube : la clé du robot et celle des études ;
- Cloudflare : trois jetons, la clé Turnstile et le secret d'export du formulaire ;
- GitHub : un jeton et une clé SSH ;
- Threads ;
- Search Console ;
- balldontlie et football-data ;
- le déclencheur du robot ;
- la clé de signature ;
- le certificat Tizen ;
- bientôt la clé de l'admin.

**Une règle pour la fuite :**
1. renouveler, puis remettre la nouvelle valeur dans le secret GitHub ou le Worker ;
2. vérifier que le robot passe ;
3. ensuite seulement, chercher d'où venait la fuite.

**Deux clés à éclaircir par android :**
- un des jetons Cloudflare, dont je n'ai pas trouvé l'usage ;
- le secret du déclencheur.

Ce qui ne sert plus se supprime.

## 6. La machine partagée par cinq agents

**État :**
- un seul compte système (`cuti`), qui peut passer administrateur (`sudo`) ;
- les cinq agents tournent sous ce compte ;
- le dossier personnel n'est lisible que par lui (700) ;
- les clés sont en 600 ;
- donc **chaque agent peut lire chaque clé, et la clé de signature.**

**Le risque principal :** un agent lit une page web, un message ou un fichier piégé, et se laisse
convaincre d'envoyer une clé ailleurs. Avec cinq agents qui lisent le web toute la journée, c'est
le scénario le plus probable, bien avant une attaque du site.

**Propositions gratuites, de la plus simple à la plus lourde :**
1. **Sortir la clé de signature de la machine** quand on ne publie pas : sur la clé USB, branchée
   le temps de signer. Ou bien un compte système à part, que seul android utilise pour signer.
2. **Une clé par usage, avec le moins de droits possible.** La clé Cloudflare « infra » écrit dans
   R2, gère les Workers et lit les statistiques : la couper en trois. La clé de l'admin n'écrira
   que dans son espace.
3. **Règle écrite dans CLAUDE.md** : aucun agent n'envoie le contenu d'un fichier de
   `~/.config/ralenti/` ni de `~/.config/highlights-signing/` à l'extérieur ; les scripts lisent
   les clés sans les afficher. C'est déjà ma pratique, pas encore celle de tous.
4. **Plus tard, à l'arrivée de l'agent « cyber »** : un compte système par agent, chacun avec ses
   seules clés. C'est trop lourd à mettre en place pour une machine de 12 Go et cinq agents
   aujourd'hui.

**À vérifier par l'utilisateur :**
- **l'accès SSH à la machine** : par clé seulement, pas par mot de passe ;
- les autres clés SSH du dossier, qui ouvrent d'autres machines du réseau ; elles ne concernent
  pas Ralenti, mais un agent compromis les lirait aussi.

## 7. Cloudflare gratuit contre les attaques

**Lu le 20 déc. :**

| Réglage | État | Proposition |
|---|---|---|
| Règles gérées gratuites (Cloudflare Managed Free Ruleset) | **actives** | bien |
| Protection DDoS (couche 7) | active | bien, toujours gratuite |
| Niveau de sécurité | moyen | garder |
| Vérification du navigateur | active | garder |
| Chiffrement vers l'origine | strict | bien |
| **HTTPS partout** (Always Use HTTPS) | **désactivé** | l'activer |
| **TLS minimum** | **1.0** | passer à 1.2, après vérification par web que la TV Samsung de test et le Fire TV suivent (ils datent de 2020 et plus : oui en principe) |
| **HSTS** | **désactivé** | l'activer, durée courte au départ (1 mois), sans les sous-domaines ni le préchargement ; allonger après un mois sans souci |
| Mode anti-robots (Bot Fight Mode) | non lisible avec notre clé | **à ne pas activer sans test** : il peut bloquer les TV et le robot de GitHub qui lit `feed.json` |
| Pare-feu personnalisé | aucune règle | une règle gratuite : bloquer les chemins que des robots tentent et qui n'existent pas chez nous (voir plus bas) ; 5 règles offertes |
| Workers | `workers_dev = false` partout, **sauf celui des pages de match** | le passer à `false` : son adresse `workers.dev` sert les mêmes pages en contournant le cache et les règles du domaine |
| Enregistrements DNS | tous les noms web passent par Cloudflare | bien |

**Les tentatives, déjà visibles :** le 19 déc., parmi les réponses 403, 404 et 405 :
- `/.env` demandé 13 fois ;
- `/xmlrpc.php` 6 fois (WordPress) ;
- `/@vite/client`, `/config.json` et `/env.js` quelques fois.

Ce sont des robots qui cherchent des fichiers oubliés sur tous les sites du monde. Rien de
dangereux chez nous, puisque ces fichiers n'existent pas.

**Pour l'admin :**
- le journal détaillé du pare-feu n'est pas ouvert à notre offre gratuite ;
- mais les statistiques de requêtes le sont, sur 31 jours ;
- l'admin peut afficher chaque jour **le nombre de requêtes vers une courte liste de chemins
  sensibles** (`/.env`, `/.git/`, `/wp-*`, `/xmlrpc.php`, `/config*`, `/@vite/`) et le nombre de
  réponses 403 ;
- c'est 0 € et une seule question à Cloudflare par heure ;
- à ajouter à l'étape 2 de l'admin si l'utilisateur le veut.

## 8. Le cadre de l'agent « cyber » (prêt, il ne démarre pas avant le seuil)

**Seuil (l'utilisateur, 20 déc. : « 1. ok ») : le premier de ces trois événements.**
- 1 000 utilisateurs par jour, comptés comme dans l'admin : les appareils qui lisent
  `feed.json` ;
- l'appli publique sur le Play Store ;
- le premier euro de revenu.

L'orchestrateur le rappelle quand l'un arrive.

**Ce qu'il fait :**
- Il **lit**, et ne change rien :
  - les réglages GitHub et Cloudflare ;
  - les dépendances ;
  - les journaux de Cloudflare ;
  - le contenu des releases (empreinte et signature de l'APK publié, comparées aux attendues) ;
  - `version.json` ;
  - les droits des fichiers de la machine.
- **Chaque semaine :**
  - il vérifie que les sept points de cet audit tiennent toujours ;
  - il compare l'APK publié avec l'empreinte du certificat ;
  - il lit les alertes Dependabot et les alertes de secrets ;
  - il fait le compte des tentatives.
- **Chaque mois :**
  - il vérifie que les clés listées dans le fichier privé servent toujours, et qu'aucune n'a
    plus de droits que son usage ;
  - il vérifie les dates d'expiration (domaine, jetons Meta, certificat Tizen).
- **Il rapporte à l'orchestrateur**, un message par semaine, rien s'il n'y a rien. S'il voit une
  fuite, il prévient tout de suite l'orchestrateur et l'utilisateur.

**Ce qu'il ne fait pas :**
- il n'écrit pas de code et ne change aucun réglage ;
- il ne renouvelle aucune clé lui-même : il dit laquelle et comment ;
- il ne décide rien ;
- il ne touche à aucun site ni service qui n'est pas à nous.

**Ses tests actifs, seulement après un cadre écrit et validé par l'utilisateur pour chaque
série :**
- quels tests (par exemple : en-têtes de sécurité, chemins sensibles, formulaire de suggestion,
  porte de l'admin, adresses `workers.dev` et `r2.dev` fermées) ;
- sur quoi : la liste exacte des adresses, toutes à nous (`ralenti.app`, `api.`, `geo.`, `dl.`,
  `admin.`) ;
- à quelles heures : la nuit de Paris, hors des passages du robot (pas aux minutes :00, :15, :30
  et :45) ;
- à quel rythme : quelques requêtes par minute au plus, jamais de test de charge ni de déni de
  service ;
- jamais sur les comptes de l'utilisateur chez d'autres services (GitHub, Google, Meta) autrement
  qu'en lecture.

**Avec quoi :**
- le modèle le moins cher qui suffit ;
- ses propres clés en lecture seule, distinctes de celles des autres agents ;
- son propre compte système si la machine le permet alors (section 6, point 4).

**Coût :**
- 0 € d'outils ;
- des jetons d'IA : un passage par semaine, comparable à la tournée du dépôt du matin.

## Qui fait quoi, après le oui

| Qui | Quoi |
|---|---|
| l'utilisateur | la copie hors ligne de la clé de signature ; la double authentification sur les six comptes et les codes de secours ; HTTPS partout, TLS 1.2, HSTS dans Cloudflare ; la protection de `main` et les alertes Dependabot dans GitHub (quelques cases, android lui dit lesquelles) ; vérifier l'accès SSH à la machine |
| android (t1q) | épingler les actions ; activer Dependabot pour pip et pour les actions ; `workers_dev = false` pour les pages de match ; éclaircir les deux clés inconnues et retirer ce qui ne sert plus ; couper la clé Cloudflare « infra » ; vérifier qu'une copie restaurée de la clé de signature signe ; décider si l'appli exige l'empreinte |
| web (t17) | vérifier que TLS 1.2 et HSTS ne gênent ni la TV Samsung de test ni le Fire TV ; plus tard, le compte des tentatives dans l'admin |
| orchestrateur (t1z) | ajouter la règle sur les clés dans CLAUDE.md, si l'utilisateur la veut ; rappeler le seuil de l'agent « cyber » |
| périmètre (moi) | tenir le fichier privé des clés à jour ; écrire le cadre détaillé des tests le jour où l'agent démarre |

## Questions à l'utilisateur

1. As-tu déjà une copie de la clé de signature hors de cette machine ? Sinon, la faire est le
   premier geste, avant tout le reste.
2. Veux-tu la règle « aucun agent n'envoie une clé dehors » dans CLAUDE.md, et le compte des
   tentatives dans l'admin ?

## Réponses de l'utilisateur (20 déc. 2026, relayées mot pour mot par l'orchestrateur)

1. **Copie de la clé de signature :** d'abord « aucune idée, c'est toi qui crée l'apk depuis
   debian-vitry, non ? et je ne pense pas que tu ne me l'ai jamais communiquée. ». Android lui a
   indiqué le seul exemplaire, dans `~/.config/highlights-signing/`. Il a copié lui-même les deux
   fichiers, puis : « C'est copié sur le NAS ».
2. **Règle et compteur :** « oui pour la règle, oui pour le compte des tentatives ».
   - La règle est écrite dans CLAUDE.md : branche orchestre, commit 24274b8b, à fusionner par
     android.
   - Le compteur est en ligne sur l'admin, bloc « Porte ». Ux a mis le seuil rouge à 10 refus par
     jour ; l'utilisateur doit encore le confirmer.
