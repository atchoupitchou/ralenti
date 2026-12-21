# Section « Nouveautés » du site : maquette (20 décembre 2026)

Décisions de l'utilisateur, 20 déc., via l'orchestrateur (t1z) :
- « il va falloir écrire une section sur ralenti.app qui explique que le service est en bêta, en amélioration quotidienne, via l'ajout de nouvelles interfaces, l'ajout de nouvelles compétitions et la couverture de nouvelles plateformes applicatives. »
- puis, après avoir vu une première forme (une ligne dans « Qui est derrière Ralenti ») : « une vraie section nouveauté, avec une chronologie des changements apportés à l'expérience ralenti (donc pas les choix internes de codage ou d'hébergement, mais plutôt les changements d'interface, les nouvelles compétitions, les nouvelles langues etc.) »

Document montré à l'utilisateur : https://claude.ai/artifact/AKtRSyyhbfbVHHLKzEiXW6

**État au 20 déc. : validée, avec deux décisions de l'utilisateur.**
- « oui pour 5 entrées, qu'on peut déplier (ou défiler) en historique complet. » : l'historique se déplie sur place, sur l'accueil.
- « on garde les notes de version, qui sont pensées pour historiser l'application. » : la page /nouveautes/ reste ; l'écran `nouv-*` de la maquette n'est donc pas construit.

Confié à web (t17). Liste réelle : 25 entrées du 5 au 19 déc. Ses captures passent devant l'utilisateur avant la fusion.

| Fichier | Écran | À retenir |
|---|---|---|
| `home-*`, `home.html` | accueil | Section avant « Qui est derrière Ralenti ». Titre « En bêta, amélioré chaque jour », chapeau avec les quatre familles, 5 dernières entrées le long d'un filet, lien « Toute la chronologie ». La pastille « Bêta » du haut y mène. La 5e ligne de « Qui est derrière Ralenti » disparaît. |
| `nouv-*`, `nouveautes.html` | /nouveautes/ | Chronologie par date et par mois, filtre Tout / Écrans / Compétitions / Langues / Appareils avec les nombres. |

Une entrée : date, étiquette (couleur par famille), titre court, une phrase, écrits pour celui qui regarde.
N'entrent pas : code, hébergement, corrections invisibles. Entrent : les ajouts sans nouvelle version de
l'appli (coupes, NBA d'office, pages d'Explorer).

À régler : qui écrit l'entrée (celui qui publie, dans la même publication) ; les 14 langues ; reprise
des notes existantes depuis la première version. Dates et totaux de la maquette à vérifier.

- 20 déc. : section construite par web (t17, web-beta 0709c6d), relue en six langues à 1280 et 390, bon donné.
- 20 déc., l'utilisateur, sur les captures : « je valide ton footer et ta section nouveauté ». Publication confiée à android (t1q).
- Règle proposée : chaque publication qui change l'expérience ajoute son entrée (docs/site/news_texts.py).
- 20 déc., 11 h 50 UTC : en ligne (main f6bc55d, publiée par web t17). Vérifiée en ligne en huit langues à 1280 et 390 : section présente, pastille → section, 25 entrées, aucun débordement ; /nouveautes/ titrée « Notes de version ».
