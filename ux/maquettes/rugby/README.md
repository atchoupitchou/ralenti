# Page de match de rugby : maquette (24 déc. 2026, validée le 25 déc.)

L'utilisateur, 25 déc. : « q25) je valide ta maquette pour le rugby. »

Demande d'android (t1q) : « peux-tu préparer la page de match de rugby (score en points, essais ?) ».
Base : la page de match de foot en ligne (même gabarit, même CSS), avec un vrai match de Champions Cup :
Leinster 31 – 34 Sale Sharks, poule 1, 2e journée, 12 déc. 2026. Score, essais, stade, arbitre et
bonus viennent de Wikipédia (rugbybox des pages de poules EPCR) ; versions, chaînes et diffuseur sont
inventés.

- `match.html` : la maquette (base href vers ralenti.app/match/, donc le vrai CSS).
- `match-1280.png`, `match-390.png` : captures.

## Ce qui change par rapport au foot

1. **Score en points**, au même endroit et à la même taille : `31 – 34`.
2. **Une ligne d'essais sous le score**, en petit : `5 essais – 5 essais`. C'est ce qui raconte un
   match de rugby (34 points, c'est 5 essais ou 10 pénalités). Pas de marqueurs, pas de cartons :
   la page de foot ne liste pas les buteurs non plus.
3. **Ligne « Point de bonus »** dans « Le match », seulement quand il y en a un :
   « Leinster, battu de 3 points » (bonus défensif) ou « Glasgow, 7 essais contre 4 » (offensif,
   3 essais de plus que l'adversaire en Champions Cup). Absente sinon.
4. **Classement de poule** en points de classement (`6 pts`), pas en victoires.
5. **Versions** : « résumé court » (< 10 min) / « résumé long » (≥ 10 min), la règle hors foot.
6. **La journée** en bas : mêmes lignes que le foot ; l'en-tête compte les essais de la journée.

## Pour android

- Source des données : Wikipédia, pages « 2026–27 European Rugby Champions Cup pool stage » (et
  Challenge Cup), modèle `rugbybox` : `score`, `try1`/`try2` (une ligne par essai, minute avec `'`,
  « Penalty try » compte), `(1 BP)` collé au nom de l'équipe, `stadium`, `referee`.
- Le motif du bonus n'est pas dans Wikipédia : il se déduit (écart ≤ 7 → défensif ; 3 essais de plus
  → offensif). Si les deux sont possibles, écrire les deux.
- Match nul : « 36 – 36 », essais pareil, pas de ligne bonus sauf `(1 BP)`.
- Sans essais connus (source muette) : pas de ligne d'essais, jamais « 0 essai ».

Classement de poule complet (tableau avec bonus) : plus tard, avec les classements des coupes d'Europe.
