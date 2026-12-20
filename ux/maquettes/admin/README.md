# Admin privé (admin.ralenti.app) : maquette, 20 décembre 2026

Demande : l'utilisateur via le périmètre (t1v), 20 déc. : « oui pour l'admin, lance les étapes 1
et 2. » ; « je voudrais avoir une visualisation de la feuille de route, celle tenue par orchestre,
avec les prochains objectifs, les projets en retard ». Proposition :
`perimetre/propositions/2026-12-20-admin.md` (perimetre 114cc498).

Document montré : https://claude.ai/artifact/VqkHNyPrmG2goiahhatEhK — **validé le 20 déc. : « 1. plus anciens d'abord 2. oui, la frise » ; confié à web (t17).**
`body.html` est la page maquettée (chiffres d'exemple), `cap.js` la capture.

Ordre de la page, téléphone d'abord, lecture seule :
1. en tête « Mis à jour il y a … » (rouge au-delà de 2 h) et quatre raccourcis ;
2. « À décider » : 3 sujets (titre court, une phrase, âge ; rouge au-delà de 7 jours), le reste replié ;
3. feuille de route : « En retard » (échéance passée, ou en cours sans nouvelle depuis 7 jours),
   puis frise des prochaines dates ; en cours et sans date comptés et repliés ;
4. audience : appareils par jour (moyenne 7 jours d'abord) face au seuil de 100, visites, APK,
   Google, pays, origines, pages ;
5. robot : quota / 6 000, durée / 7 min, flux / 2 Mo, échecs sur 7 jours, état écrit en mots.

Besoin créé : un titre court (~40 caractères) et une date par ligne de la feuille de route (t1z).

Thème clair (demande du 20 déc. : « prépare aussi la maquette du thème clair (avec un toggle clair/sombre également) ») : palette L3 du site, bouton lune/soleil à côté de l'heure, départ = réglage de l'appareil, choix gardé. Captures img/clair-*.

Questions posées : ordre de « À décider » (tranché : les plus anciens d'abord) ; frise plutôt que diagramme à barres.
À faire ensuite : vérifier la porte sans être connecté quand web (t17) l'aura posée.

## En service (20 déc. 2026)

Faite par web (t17), branche web-admin 0a05074b. En ligne sur https://admin.ralenti.app derrière Cloudflare Access (choix de l'utilisateur : « cloudflare access, c'est parti. »). Porte vérifiée de dehors par ux : 302 partout, faux jetons compris, pas d'adresse workers.dev. Page refaite toutes les heures à la minute 23. L'utilisateur, connecté : « ça marche ».

Bloc « Porte » (tentatives) en ligne le 20 déc. (df95be3). Seuil rouge des refus : l'utilisateur, « 2, on attend quelques jours ». Cases sans couleur, N fixé vers le 27 déc. sur des jours ordinaires.
