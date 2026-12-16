# Le tennis à l'Open d'Australie 2027

16 décembre 2026. Étude préalable : `etudes/2026-12-16-tennis.md`.

## Décision

L'utilisateur, le 16 décembre :
- à t1z : « je pense même qu'on peut envisager être prêt pour l'open d'australie » ;
- à périmètre, qui demandait s'il fallait viser l'Open d'Australie (simple messieurs, chaîne
  officielle seule) et confier le travail dès son accord : « oui » ;
- sur le tableau féminin : « on intègre le tableau féminin, car ralentie.app n'arrivera pas d'ici
  là. et ça peut être considérer pour sexiste de ne pas intégrer la moitié d'une compétition ».

Cet accord porte sur la remise du travail, pas sur la publication. La version publique attend son
propre oui, comme toujours.

## Ce qui entre

- **Le tournoi :** l'Open d'Australie, tableau principal, du **17 au 31 janvier 2027**. Les
  qualifications (≈ 11-16 janv.) n'entrent pas.
- **Les tableaux :** le simple messieurs et le simple dames, 127 matchs chacun, soit ~254 matchs.
  Les doubles, le fauteuil et les juniors n'entrent pas.
- **La chaîne :** Australian Open, `UCeTKJSW1NTAkf27nNmjWt5A`. En 2026 elle a publié deux
  versions par match : « Highlights » (3-4 min) et « Extended Highlights » (8 min). Les deux sont
  intégrables et ouvertes dans 249 pays.
- **Les préréglages :** Tout seulement. Ce n'est la « ligue du pays » d'aucune langue.

## La liste des matchs : les données de l'organisateur

C'est le premier choix de notre méthode (`methodes/index-des-matchs.md`), et elles sont publiques,
sans clé. Vérifié le 16 décembre sur l'édition 2026 :

- `https://prod-scores-api.ausopen.com/year/<année>/period/MD/day/<n>/results`, et `…/schedule`
  pour le programme du jour ;
- les matchs du jour avec leur heure, le court et l'épreuve (« Men's Singles », « Women's
  Singles », etc.) ;
- les tours (« 1st Round » … « Final ») ;
- les joueurs, avec le nom complet, le nom court, le sexe et la nationalité ;
- les scores par set, que Ralenti n'affiche pas.

Le 2e jour 2026 compte 56 matchs (28 messieurs, 28 dames), le 15e la finale.

**Les vidéos se rattachent par les titres,** qui suivent toujours le même modèle : « Carlos
Alcaraz v Novak Djokovic Highlights | Australian Open 2026 Quarterfinal ». Les deux noms se
cherchent parmi les joueurs du jour, le tour confirme.

**À vérifier par android :**
- les conditions d'usage d'ausopen.com ;
- le comportement de l'API pendant le tournoi ;
- le nom de l'année dans l'URL de l'édition 2027 : la réponse de 2026 dit déjà « AusOpen 2027 » en
  pré-tournoi.

**Le secours :** un index tiré des seuls titres. Il ne sait pas séparer le simple messieurs du
fauteuil ou des juniors sans la liste des joueurs.

## Le travail

**ux (t1w), tout de suite.** Il faut des maquettes, car c'est un 4e sport, avec un joueur contre
une joueuse ou un joueur au lieu de deux clubs :
- la carte : les deux noms, le tour à la place de la journée, la pastille 🎾 ;
- la page de match ;
- la place du tennis dans l'écran d'accueil et dans les réglages ;
- l'utilisateur choisit avant toute publication.

Délai visé : ≈ 22 décembre.

**android (t1q).** Le robot peut commencer avant les maquettes :
1. La source du tableau dans `schedules.py`, pour le simple messieurs et le simple dames.
2. La chaîne et la compétition dans le catalogue : sport tennis, clé à choisir, par exemple `ao`.
3. Le rattachement des titres aux matchs.
4. **Rejouer l'édition 2026** : 323 résumés et 256 résumés longs sont en ligne. On saura avant
   le 17 janvier combien de matchs ont leur vidéo.
5. Les pages de match en 14 langues.
6. L'appli Android TV, d'après les maquettes choisies.
7. Les mots du tennis dans les 8 langues de l'appli, et dans les 14 langues des pages de match :
   tennis, Open d'Australie, simple messieurs, simple dames, 1er à 4e tour, quart de finale,
   demi-finale, finale.

Le titre affiché est le nôtre (joueurs et tour) : beaucoup de titres YouTube donnent le vainqueur.

**web (t17).** L'affichage dans `/web` et `/tv`, d'après les mêmes maquettes. Les mêmes mots dans
les mêmes langues.

**Les versions.** Il faut un chiffre du milieu, puisque c'est un sport que l'utilisateur voit :
- une version de test vers le 10 janvier ;
- la demande de version publique, avec l'avis d'ux, avant le 17 janvier.

## Le budget (`methodes/budget-des-ajouts.md`)

| | Valeur |
|---|---|
| Chaînes | 1 : ~25 à 35 unités par jour ; l'historique se charge une fois |
| Matchs dans le flux | ~254 sur 15 jours, environ 250 Ko bruts au pic, dans la marge de 0,7 Mo |
| Pages | 254 × 14 ≈ 3 600 |
| Source de la liste | l'API publique de l'organisateur : ~15 jours d'appels toutes les 15 min, gratuits |
| Interface | 4e sport : maquettes d'ux |

## Mois remplis

Du 17 au 31 janvier seulement, et ce n'est pas un creux. C'est l'**essai** du tennis avant les
mois qui comptent : Roland-Garros (23 mai), Wimbledon et l'US Open. Ces trois-là sont à décider
en avril, avec le reste de l'été.

## Ce qui n'est pas dans cet ajout

- Tennis TV : l'United Cup, les tournois de janvier, les Masters 1000.
- Les résumés d'une journée.
- Les doubles.
- Des pages de joueur.
- Des résumés en français.
