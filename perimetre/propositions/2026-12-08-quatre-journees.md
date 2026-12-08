# Garder 4 journées par championnat, et les grandes compétitions internationales en entier

- **Proposée le :** 2026-12-08, par l'utilisateur
- **Type :** ce que montre l'appli (durée de l'historique)
- **Statut :** acceptée

## L'idée

Remonter jusqu'à 4 journées en arrière pour chaque championnat, au lieu de 10 jours. Les grandes
compétitions internationales resteraient en ligne en entier, du premier au dernier match. Question :
est-ce que ça alourdit trop l'interface ?

## Ce qu'on a trouvé

**Aujourd'hui.** Le flux garde 10 jours de matchs (21 jours pour les coupes d'Europe, 35 pour la
Ligue des nations : `MATCH_WINDOW_DAYS` et `CUP_WINDOW_DAYS` dans `backend/highlights/build.py`).
Le 8 décembre, il contient 361 matchs : 420 Ko, soit 92 Ko compressés tels qu'ils sont téléchargés.
On y trouve 2 à 3 journées pour les grands championnats et une seule pour la plupart des autres.

**Les vidéos sont déjà là.** La base du crawler ne supprime rien : la limite des 10 jours vient
seulement du moment où le flux est construit. Allonger la fenêtre ne coûte donc pas de quota au
quotidien. Il faut seulement un rattrapage unique pour les chaînes ajoutées récemment (quelques
centaines d'unités au total, sur 10 000 par jour).

**Volume avec 4 journées.**

| | Matchs |
|---|---|
| 21 championnats et coupes de rugby, environ 200 matchs par journée en tout, × 4 | ≈ 800 |
| NBA, 4 « semaines » NBA (la NBA n'a pas de journées) | ≈ 200 |
| Coupes d'Europe en entier (Ligue des champions, Ligue Europa, Ligue Conférence), en fin de saison | ≈ 550 |
| **Total au plus fort** | **≈ 1 500** |

C'est 4 fois le flux actuel : environ 1,8 Mo, et 400 Ko compressés par téléchargement. Sans les
coupes d'Europe en entier, on tombe à 1 000 matchs, environ 260 Ko compressés.

**L'interface.**
- **Android TV** : l'accueil a déjà une rangée par journée et par ligue, la plus récente en haut.
  Avec 4 journées, un utilisateur qui suit 6 ligues aurait 24 rangées à descendre à la
  télécommande, contre 12 à 18 aujourd'hui. C'est là que ça pèse.
- **Téléphone et version web** : le fil est rangé par jour, avec toutes les cartes affichées d'un
  coup (les images se chargent au fil du défilement). Quatre semaines de fil, c'est long à faire
  défiler. Sur les navigateurs des télés Samsung et LG, qui sont lents, plusieurs centaines de
  cartes peuvent ralentir l'affichage si l'on suit beaucoup de ligues.
- **Mémoire et données** : 1,8 Mo de JSON se lit sans difficulté sur une box Android TV comme
  dans un navigateur de télé. 400 Ko par ouverture, c'est peu en Wi-Fi.

**Deux limites.**
- Les numéros de journée ne sont connus que pour 8 compétitions (football-data.org). Pour les
  autres (Thai League, V.League, Saudi Pro League, Süper Lig, rugby, Amériques…), « 4 journées »
  devient « 4 semaines », ce qui revient au même pour un championnat qui joue le week-end.
- Plus une vidéo est ancienne, plus elle risque d'avoir été retirée ou bloquée par la chaîne. Le
  crawler doit revérifier les vieilles vidéos, sinon l'appli montre des résumés morts.

## Ce que ça touche

- **Android** :
  - `build.py` : une fenêtre en journées (4) quand la manche est connue, sinon 28 jours ;
    l'édition entière pour les compétitions internationales ;
  - rattrapage des chaînes récentes ;
  - revérification des vidéos anciennes ;
  - appli : l'accueil ne montre que la dernière journée par ligue, les 4 sont sur la page de la
    ligue.
- **Web** : la même chose sur le fil, plus un affichage par morceaux (« voir les jours précédents »).

Version : **0.8.0** (changement que les utilisateurs voient).

## Recommandation

**Oui, à condition que l'accueil reste léger.**

- Le flux garde 4 journées (ou 4 semaines quand la journée n'est pas connue). La NBA garde 2 de
  ses semaines (environ 100 matchs), car 4 la feraient passer de 58 à 200 matchs.
- L'**accueil** ne montre que la dernière journée de chaque ligue suivie, comme aujourd'hui. Les
  journées précédentes s'ouvrent depuis la page de la ligue (Android TV, avec le volet latéral) ou
  par un bouton « Journées précédentes » (téléphone et web).
- « Grandes compétitions internationales en entier » : je l'entends comme les tournois de
  sélections (Coupe du monde, Euro, Copa América, CAN, ASEAN Cup, Six Nations, Ligue des
  nations). Ils sont courts, de 30 à 100 matchs. Pour les coupes d'Europe de clubs, je propose 4
  journées comme les championnats, sinon elles pèseraient 550 matchs en mai. À confirmer.

## Décision

2026-12-08, l'utilisateur accepte la recommandation telle quelle :
- 4 journées par championnat (4 semaines quand la journée n'est pas connue), 2 semaines pour la NBA ;
- l'accueil garde la dernière journée, les précédentes sont sur la page de la ligue ;
- les tournois de sélections restent en entier ; les coupes d'Europe de clubs gardent 4 journées ;
- en plus : remonter la 1re journée des coupes d'Europe de rugby (16-18 octobre).

Confié à l'agent Android (flux et appli) et à l'agent web (fil et page de ligue).
