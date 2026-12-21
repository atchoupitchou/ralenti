# Temps de chargement selon la taille du flux (19 décembre 2026)

Question de l'utilisateur, 19 déc. : « quelqu'un prend les mesures de temps de chargement selon la
taille de la base ? »

## Appli Android TV (t1q, 12 déc., Fire TV Stick 4K, l'appareil le plus lent mesuré)

Lecture du flux : ~0,29 s par Mo (1,2 Mo : 0,34 s ; 2 Mo : 0,58 s ; 3 Mo : 0,87 s). À froid : 0,72 s à
1,2 Mo, ~1,3 s à 3 Mo. L'appli affiche d'abord le flux gardé, puis vérifie. Détail dans
`perimetre/methodes/budget-des-ajouts.md`. À refaire à chaque ajout (demandé le 19 déc.).

Mesure du 19 déc., flux en ligne avec les six coupes : **1,50 Mo**.

| | À froid | À chaud |
|---|---|---|
| Téléchargement | 709 ms | 356 à 366 ms |
| Lecture | 813 ms | 406 ms |
| Total avant affichage | ~1,5 s | ~0,8 s |

La lecture suit la règle du 12 déc. (0,29 s par Mo donne 0,43 s à 1,5 Mo).

Mesure du 19 déc. avec le MMA (branche mma, e4b601d, 75 jours d'historique des dix chaînes) :
flux **1,572 Mo** (+77 Ko, +5 %), 103 entrées et 135 vidéos sur 15 soirées. Lecture sur le Stick :
850 ms la première fois, 426 ms ensuite (+5 %). Passage du robot : +6 s la première fois, puis +2,6 s
une fois par heure. Quota : ~250 unités par jour.

## /tv (t17, 19 déc., Chromium sans tête, processeur bridé, 5 lancements à froid, médiane)

De l'arrivée du flux à la première carte :

| Flux | Matchs | Bridé ×4 | Bridé ×6 | Lancement → 1re carte (×6) | Compressé |
|---|---|---|---|---|---|
| 1,4 Mo (réel) | 1 157 | 0,30 s | 0,47 s | 0,65 s | 294 Ko |
| 2 Mo | 1 700 | 0,36 s | 0,57 s | 0,78 s | 427 Ko |
| 3 Mo | 2 650 | 0,39 s | 0,64 s | 0,85 s | 632 Ko |

Téléchargement en plus : ~0,12 / 0,17 / 0,25 s à 20 Mbit/s ; ~0,5 / 0,7 / 1,0 s à 5 Mbit/s.

## Lecture

- De 1,4 à 3 Mo, /tv perd au pire 0,2 s de calcul ; l'appli sur Fire TV, ~0,5 s.
- Sur une connexion lente, le téléchargement pèse plus que la lecture (+0,5 s à 5 Mbit/s).
- Pas mesuré : un vrai téléviseur Tizen ou webOS (peut être plus lent que ×6), /web sur téléphone.
