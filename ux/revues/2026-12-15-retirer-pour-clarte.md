# Retirer pour gagner en clarté (15 décembre 2026)

Point de départ : Paul a pris « S'ouvre dans YouTube » pour un lien mort, puis le prix d'un VPN pour
le prix d'une vidéo. L'utilisateur : « qu'est-ce qu'on peut retirer dans l'interface pour gagner en
clarté et éviter la confusion ».

Revue : https://claude.ai/artifact/J5pcrP7Lt7VsEgokKNpQXz
Avant/après : https://claude.ai/artifact/PEXyeUWRD9ue3gVXYREdnv

Décision de l'utilisateur : « je valide la 8, confie le tout et publie dès ton accord. »

## Retenus

1. **Page du match /web et /tv, versions bloquées.**
   - En « Mon pays » : la liste des versions indisponibles disparaît. Une ligne la remplace :
     « 8 autres versions passent dans d'autres pays. » + « Voir dans un autre pays → ».
   - En « Partout » : la liste reste, avec le cadenas et les pays.
   - Dans les deux cas, plus jamais « Débloquer », ni dans les Réglages ni dans les textes de
     l'appli.
2. **Cartes VPN (/web, /tv, page VPN du site).** Plus de gros prix en tête de carte. Le prix descend
   en petit à côté de « Site officiel » : « Site officiel · abonnement VPN dès 3,49 €/mois ».
   L'utilisateur : « aucun incentive à afficher le prix d'offres VPN qui n'ont pas encore passé de
   partenariat avec moi ».
3. **Pays.** On garde l'information de la pastille, parce qu'elle rappelle où le VPN nous a placés.
   - La pastille « 📍 FR » entre dans l'interrupteur : [drapeau] France ● Partout.
   - Dans les Réglages : une ligne « Pays : France (automatique) · Changer ». La liste des 30 pays
     et l'explication Smart DNS n'apparaissent qu'après « Changer ».
4. **Langues, dans les Réglages.** Deux lignes, chacune avec le choix actuel et « Changer » :
   « Langue de l'appli : Comme le navigateur (français) » et « Résumés en premier dans : La langue
   de l'appli ». La liste ne s'ouvre qu'au clic.
6. **⚽ sur les filtres.** Le pictogramme n'apparaît que si on suit plusieurs sports.
8. **Pages de match du site (matches.py).** La colonne « En France » disparaît. La version visible
   dans le pays de la page garde un repère vert « ✓ Passe en France » (« En Belgique »…) dans la
   colonne « Où elle passe ». Les titres YouTube restent : leur score éventuel est une question à
   part.
9. **Accueil du site, « Bon à savoir ».** « Quelques chaînes n'autorisent leurs vidéos que sur
   YouTube… » devient « Quelques résumés s'ouvrent dans YouTube, à la demande de leur chaîne… »,
   dans les 14 langues.

## Écartés

- 5, la date sur les cartes : la carte dit « où, quand, qui ». Quand il y a beaucoup de matchs, le
  titre du jour n'est plus à l'écran.
- 7, « Ajouter des ligues » dans le bandeau : le bouton est pratique, et l'enlever ne fait pas
  gagner de ligne.
- 10, « Open source, sous licence MIT » : une ligne en petit, qui sonne comme un cachet.

## Qui

- **web (t17) :** points 1, 2, 3, 4 et 6 sur /web et /tv ; points 2 (page VPN) et 9 sur le site
  (build.py).
- **android (t1q) :** points 3, 4 et 6 dans l'appli Android TV ; le point 1 pour les textes de l'appli
  qui disent « Débloquer » ; le point 8 dans matches.py. Publication après le bon UX.
- Chaque nouveau texte existe dans toutes les langues.

## Suite

- Point 8 (pages de match) : branche clarte 2b86d67 + 6e9d325. Le pays n'apparaît qu'une fois ;
  de, pt, tr, it, nl et el disent « dans ton pays (X) ».
- Web : bcc2ac3, 3065afa et c720435, mis en ligne dans 0883a95.
- Appli Android TV : en 0.25.0, publiée le 15 décembre. Test.2 plantait sur Settings › VPN (padding
  négatif). Test.3 (33c32a1) est vérifié sur la Fire TV.
- Mis de côté : dans Réglages › Ligues, la flèche gauche depuis « Tout retirer » ne ramène pas au menu.
