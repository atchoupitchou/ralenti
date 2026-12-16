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

## La liste des matchs : Wikipédia, pas l'API de l'organisateur

**L'API de l'organisateur est écartée (16 déc.).** Elle est publique, sans clé et complète
(`prod-scores-api.ausopen.com`). Mais les conditions d'usage de Tennis Australia l'interdisent à
un robot. Ce sont les « Conditions of use » liées en bas d'ausopen.com, lues sur la copie
d'archive.org du 8 octobre 2026, car le site renvoie une vérification Cloudflare :
- « YOUR USE OF ONLINE SYSTEMS PROVIDED BY TA IS SUBJECT TO THESE CONDITIONS. »
- « in using the Online Systems you agree that you will not: […] (f.) copy or reverse-engineer
  any Online System; (g.) collect content from any Online System using automated means (such as
  harvesting bots, robots, spiders, or scrapers) »
- « You must not copy, modify or transmit any material from the Online Systems without TA's
  consent. […] You may save, print, copy or reproduce material from the Online Systems for your
  personal (non-commercial) education or information. »
- « You are not permitted to publish links to Online Systems on your own websites or systems
  without TA's express permission. »
- « If you breach these Conditions, TA may […] block your access to Online Systems »

Les conditions de billetterie (« Ticket Conditions of Sale and Entry », AO 2027), qu'android avait
lues, ne visent que les spectateurs. Elles ne valent pas autorisation pour le site.

**Retenu : les pages de tableau de Wikipédia,** « 2027 Australian Open – Men's singles » et
« – Women's singles ». Leur contenu est sous licence CC BY-SA, et l'accès par robot est permis
par l'API de MediaWiki : un User-Agent qui se nomme, peu d'appels. Le tableau donne les joueurs,
leur place et les tours, et des bénévoles le remplissent au fil des matchs. Vérifié sur la page
2026 : 136 lignes `RD1-team…`. L'épreuve se lit au nom de la page, ce qui règle messieurs et
dames. Il n'y a pas d'heures de match : la date de la vidéo suffit. Les scores sont sur la page,
mais Ralenti ne les prend pas. C'est un écart à notre méthode, qui réserve Wikipédia au calendrier
de la saison. Il est accepté ici parce qu'on ne prend que le tableau, jamais les scores.

**Les vidéos se rattachent par les titres,** qui suivent toujours le même modèle : « Carlos
Alcaraz v Novak Djokovic Highlights | Australian Open 2026 Quarterfinal ». Les deux noms se
cherchent dans le tableau, et le tour confirme. Le tableau est publié vers le 14 janvier.

**À suivre :** demander l'accord de Tennis Australia (« without TA's consent ») si l'on veut
leurs horaires plus tard. Ce ne sera pas pour 2027 : le délai est trop court.

## Le travail

**ux (t1w), tout de suite.** Il faut des maquettes, car c'est un 4e sport, avec un joueur contre
une joueuse ou un joueur au lieu de deux clubs :
- la carte : les deux noms, le tour à la place de la journée, la pastille 🎾 ;
- la page de match ;
- la place du tennis dans l'écran d'accueil et dans les réglages ;
- l'utilisateur choisit avant toute publication.

Délai visé : ≈ 22 décembre.

**android (t1q).** Le robot peut commencer avant les maquettes :
1. Le tableau tiré des pages Wikipédia (simple messieurs, simple dames), par l'API de MediaWiki.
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

## Le budget (`methodes/budget-des-ajouts.md`, refait le 16 décembre)

État mesuré le 16 décembre : le flux pèse 1,44 Mo, 0,31 Mo compressé, pour 1 202 matchs, soit
~1,2 Ko par match.

| | Pendant le tournoi (≈ 10-31 janv.) | Le reste de l'année | Seuil |
|---|---|---|---|
| Quota YouTube | ~24 + ~1,4 par vidéo publiée ; ~50 vidéos par jour en 2026 → **~100 unités par jour** ; ~30 d'historique une fois | ~25 à 35 par jour | 6 000 (aujourd'hui ~3 000) |
| Flux | ~254 matchs × ~1 Ko (2 versions) → **+~250 Ko : ~1,7 Mo** | retombe quand les matchs sortent du flux | 2 Mo |
| Pages | 254 × 14 ≈ **3 600** (le site en compte ~15 600) | les mêmes, gardées | — |
| Durée de passage | pages : +18 à 25 s (5 à 7 ms par page) ; Wikipédia : 2 lectures, ~1 s | idem | 7 min (aujourd'hui ~2 min 40) |
| Argent | **0 €** : chaîne officielle, Wikipédia, aucune API payante | 0 € | — |

**Le point serré, c'est le flux.** Fin janvier, il passerait à ~1,7 Mo, avec tout le football en
saison. Il ne reste alors que ~0,3 Mo pour d'autres ajouts. Si le flux garde 75 jours, le tennis y
reste jusqu'à mi-avril. Le levier : ne garder les matchs de tennis que ~30 jours, soit 3 semaines
d'Open d'Australie puis rien jusqu'à Roland-Garros. À décider par android.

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
