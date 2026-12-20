# Mise à jour de ralenti.app et de la page GitHub : maquette (20 décembre 2026)

Demande de l'utilisateur, relayée par l'orchestrateur (t1z), 20 déc. : « fais un état de la feuille de
route, des dernières nouveautés et demande à ux de préparer la maquette pour mettre à jour le site
ralenti.app et la page github. »

Document montré : https://claude.ai/artifact/1V7wXnTRwcA3ZMY6eb9pZW (`index.html` ici en est la copie).

**État au 20 déc. : validée.** L'utilisateur : « oui pour l'accueil et pour github, 100+ channels aussi. en revanche, on peut encore compter les sports aisément, on va quand même pas à arrondir à l'ordre de grandeur supérieur, ça n'aurait aucun sens. »
Donc : accueil comme proposé (deux sections retirées, « Chaque match a sa page ») ; GitHub : « 40+ competitions (and counting) · 100+ official channels · 4 sports ». Confié à web (t17, site) et à android (t1q, README, bandeau About, captures). Les captures du site passent devant l'utilisateur avant la mise en ligne.

## Périmé au 20 déc.

- Accueil : image du haut (football seul, épingle 📍 retirée le 15 déc., match japonais en vedette) ;
  captures téléphone et web (📍, « + 25 autres ligues ») ; rien sur Explorer.
- « À propos » et llms.txt : trois sports, sans MMA.
- GitHub : 31 compétitions / 85 chaînes / 3 sports (vrai : 41 / 108 / 4, d'après feed.json) ; ni coupes
  ni MMA ; football-data.org seule source ; rien sur la bêta.

## Proposé

- Haut de page : phrase « … publient sur YouTube : football, basket, rugby et MMA, 41 compétitions. » ;
  image de l'écran actuel avec plusieurs sports (`m-hero-1280.png`, provisoire : capture de /tv).
- Section « Chaque match a sa page » : trois images (coupe, match, combat), bouton « Ouvrir Explorer »
  (`m-explorer-*.png`), à la place des deux sections retirées.
- Captures des versions et des réglages à refaire sur 0.26 (android t1q).
- GitHub : About, ligne de chiffres, lien « What's new », ligne bêta, coupes et MMA au tableau, ligne
  Explorer dans « Where it runs », sources complètes.
- Pour ne plus se périmer : chiffres du README écrits par le robot ; captures refaites à chaque version
  qui change un écran montré.

Hors maquette : tennis, Play Store, foot féminin ; rien de nouveau sur le VPN.

- 20 déc., commentaire de l'utilisateur sur le bandeau About : « au lieu de compter les compétitions précisément, dire "40+ competitions (and counting)" ». Appliqué au bandeau et à la ligne de chiffres du README. Le site garde le nombre exact, écrit par le robot.

- 20 déc., l'utilisateur : « oui, mettons aussi 40+ sur le site ». Phrase du haut « plus de 40 compétitions », bloc « Les compétitions » « plus de 40 compétitions, et ça continue », llms.txt ; seuil par dizaine écrit par le robot ; compteurs par sport exacts. Transmis à web (t17).
- 20 déc. : accueil construit par web (t17), web-accueil-026 e8de564, captures Android TV 0.26 d'android (t1q) posées, légende des réglages retouchée. Relu, bon. Montré à l'utilisateur (même document, remplacé) avec deux questions : publier tel quel ; refaire lundi les captures d'accueil (match connu en vedette, UFC dans une rangée, vignette anglaise). **Pas en ligne.** GitHub : à jour (README et About poussés par android ; mots-clés cloudflare, github-actions, static-site remplacés par mma, ufc, rugby-union, limite de 20).
- 20 déc., l'utilisateur : « publier le site tel quel et on refera des captures plus tard ». Relayé à web (t17) pour web-accueil-026 e8de564.
- 20 déc. : en ligne (main 1aca3da), vérifié en fr, de, ar, th à 390 et 1280 : pas de débordement, pas d'image cassée, « plus de 40 compétitions », section « Chaque match a sa page ». Titres des pages VPN « VPN et résumés de sport » vérifiés en fr et es.
