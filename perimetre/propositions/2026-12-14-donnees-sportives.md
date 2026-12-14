# Fournisseurs de données sportives (calendriers et scores)

- **Proposée le :** 2026-12-14, par l'utilisateur
- **Type :** source de données
- **Statut :** à l'étude

## L'idée

Après « est-ce que sofascore a une api payante ? » (non : Sofascore n'en vend pas, ses accords
avec ses fournisseurs l'en empêchent), l'utilisateur demande « fais la comparaison ».

Le besoin : pour chaque match, l'heure, le statut « fini », le score final, la journée ou la phase,
des identifiants d'équipe stables. Une mise à jour dans l'heure suffit, pas de direct. Environ une
requête par compétition et par heure, donc moins de 1 000 par jour. Le premier usage : les 13
compétitions qui n'ont aucune source de score (voir `2026-12-14-pages-match-toutes-competitions.md`).

## Ce qu'on a trouvé

Recherche du 14 décembre sur les pages officielles de tarifs, de couverture et de conditions.
Les pages d'API-Sports refusent les robots : lues dans leurs copies de web.archive.org (2026).
Rien n'a été testé avec une clé.

| Fournisseur | Prix publié | Couverture sur 31 | Licence pour un site gratuit et open source |
|---|---|---|---|
| **Highlightly** « All Sports » | gratuit (100 req./jour), **Pro 12,49 $/mois** (7 500/jour) | environ 28 annoncées ; Ligue des nations, Coupe ASEAN et Nations Championship non trouvées | **Bonne** : stockage et affichage aux utilisateurs permis en toutes lettres (§6.1) ; pas d'attribution exigée ; revente et fourniture des données « comme flux ou dataset » interdites |
| **API-Sports** (football, basket, rugby : un abonnement par sport) | football Pro 16 $, basket et rugby autour de 10–15 $ chacun : **environ 45 $/mois** en tout | 30 annoncées ; Nations Championship non trouvé | **Moyenne** : « We do not provide a "license" for the use and publication of the data » ; le risque sur les droits reste chez nous. Revente interdite |
| **TheSportsDB** | **9 $/mois** | probablement toutes ; Nations Championship vérifié | **Bonne** : usage commercial et stockage permis aux abonnés. Données en partie saisies par la communauté : fraîcheur incertaine pour les petites ligues (déjà vu le 8 déc. : clé gratuite inutilisable) |
| **football-data.org**, payant | 49 €, 99 €, 199 €/mois | 19 au plus (foot seulement ; ni Thaïlande, ni Vietnam, ni Saudi, ni ASEAN) | Attribution obligatoire (déjà faite) |
| **balldontlie** (déjà utilisé pour la NBA) | 9,99 $ par ligue et par mois | 10, dont la Betclic Élite et l'EuroLeague | Très bonne |
| **Sportmonks** | 29–249 €/mois | foot seulement | **Mauvaise** : « personal and non-commercial purposes », publication et stockage soumis à un accord écrit |
| **Sportradar** | sur devis | tout | **Exclu** : l'essai interdit tout affichage public |
| Goalserve, Statscore, SportsDataIO | 800 $/mois ou sur devis | large | Offres pour les entreprises, hors budget |

### Les 13 compétitions sans source aujourd'hui

| Compétition | Highlightly | API-Sports | TheSportsDB |
|---|---|---|---|
| Pro League, Super League (Grèce), Liga MX, Liga Profesional | oui | oui | Pro League, Grèce oui ; les autres pas vérifiées |
| Thai League 1, V.League 1 | oui | oui | oui |
| Coupe d'ASEAN | **non trouvée** | oui | pas vérifiée |
| Betclic Élite | oui (« LNB France ») | oui (« Pro A ») | oui |
| Top 14, Champions Cup, Challenge Cup, Six Nations | oui | oui | Top 14 oui ; les autres pas vérifiées |
| Nations Championship | **non trouvé** | **non trouvé** | oui |

### Avis et comparatifs (recherche du 14 décembre, à la demande de l'utilisateur)

Il y a peu d'avis indépendants, et la plupart des « comparatifs » sont écrits par un fournisseur
qui se classe premier (Highlightly, Sportmonks, iSports).

- **Highlightly**
  - Pas d'avis Trustpilot, pas de fil Reddit, pas de fiche Product Hunt (celle qui porte ce nom
    est un autre produit).
  - FAUN.dev, comparateur indépendant, lui donne 62/100 ; et 59 contre 71 pour Sportmonks dans le
    face-à-face. Point fort : la simplicité. Points faibles : la maturité, la stabilité, le
    support et la communauté.
  - Le site ne nomme pas la société qui est derrière. Il a une page d'état publique (disponibilité)
    et une fiche RapidAPI mise à jour il y a deux mois.
  - Ses articles de blog, sur Medium, dev.to et Vocal, sont écrits par lui-même : c'est de la
    publicité.
  - Les roundups le classent comme le fournisseur « données + vidéos », plus jeune que les autres.
- **API-Football** : présenté partout comme l'entrée de gamme sûre pour un petit projet. Je n'ai
  trouvé aucun avis mesuré sur ses retards ou ses erreurs de score, seulement les piques de
  Sportmonks.
- **TheSportsDB** : conseillé pour les projets personnels plutôt qu'en production, car ses données
  sont tenues par une communauté.
- **Sportmonks** : réputé le plus profond pour le foot, mais sa licence ne nous va pas (voir plus
  haut).

Ce qui en ressort : rien n'écarte Highlightly. Le vrai risque, c'est un petit acteur jeune et
anonyme qui peut disparaître ou changer ses prix. C'est une raison de plus pour garder les sources
officielles en secours, et pour faire la semaine de test gratuit avant de payer, en mesurant
nous-mêmes le délai et les erreurs.

Sources des avis :
- [FAUN, Highlightly](https://faun.dev/toolbox/highlightly/)
- [FAUN, Highlightly contre Sportmonks](https://faun.dev/toolbox/highlightly-vs-sportmonks/)
- [API Evangelist, profil GitHub](https://github.com/api-evangelist/highlightly)
- [RapidAPI, Highlightly](https://rapidapi.com/organization/highlightly-api)
- [abstractapi, meilleures API sport](https://www.abstractapi.com/guides/other/best-sports-apis)
- [Sportmonks, alternative à API-Football](https://www.sportmonks.com/football-api/alternatives/api-football/)
- [Highlightly, meilleures API sport 2026 (écrit par lui-même)](https://highlightly.net/blogs/best-sport-apis-in-2026)

### Deux points qui touchent Ralenti

1. **`feed.json` est public.** Highlightly, API-Sports et balldontlie interdisent de redistribuer
   leurs données comme un flux. Afficher les scores sur nos pages est permis ; le flux et les
   pages doivent garder seulement ce qui sert (date, score, journée), jamais une copie brute de
   leurs réponses.
2. **La clé reste un secret du workflow**, comme celle de football-data.org. Aucune licence
   n'interdit que le code soit ouvert.

Aucun de ces fournisseurs ne garantit de délai. Pour les 7 compétitions déjà couvertes par des
sources officielles (UEFA, EuroLeague, MLS, J.League, ligue saoudienne), je garderais ces
sources : elles sont gratuites, officielles, et servent de secours quand un fournisseur perd un
match, comme football-data.org ce matin.

## Ce que ça touche

- L'utilisateur : créer un compte (le sien, c'est lui qui paie), puis donner la clé à android en
  secret du workflow.
- Android : un module de plus dans `backend/highlights/` à côté de `matches.py` et
  `schedules.py`, puis l'étape 3 de l'étude des pages de match.
- Coût : 12,49 $/mois (Highlightly), ou environ 45 $/mois (API-Sports).

## Recommandation

**Highlightly, mais d'abord une semaine avec la clé gratuite** (100 requêtes par jour, assez pour
un échantillon). Elle vérifierait :
- les trois compétitions non trouvées ;
- le délai entre le coup de sifflet et le statut « fini » ;
- la stabilité des identifiants d'équipe.

C'est le moins cher, un seul abonnement couvre les trois sports, et c'est la seule licence qui
autorise en toutes lettres ce qu'on fait.

Si le test déçoit, prendre API-Sports (environ 45 $), plus complet mais à la licence floue.

Pour le Nations Championship, TheSportsDB (9 $) en complément, si besoin.

Rien ne presse : l'étape 1 des pages de match (5 compétitions de foot) ne demande aucun
fournisseur. Ce choix ne compte qu'à l'étape 3.

## Sources

- Sofascore : [aide, disponibilité d'une API](https://sofascore.helpscoutdocs.com/article/129-sports-data-api-availability)
- Highlightly : [All Sports](https://highlightly.net/sport-api/), [conditions](https://highlightly.net/terms/)
- API-Sports : [tarifs (archive)](https://web.archive.org/web/2026/https://www.api-football.com/pricing), [conditions (archive)](https://web.archive.org/web/2026/https://www.api-football.com/terms), [couverture (archive)](https://web.archive.org/web/2026/https://www.api-football.com/coverage)
- TheSportsDB : [tarifs](https://www.thesportsdb.com/pricing), [conditions](https://www.thesportsdb.com/docs_terms_of_use.php)
- football-data.org : [tarifs](https://www.football-data.org/pricing), [couverture](https://www.football-data.org/coverage)
- balldontlie : [conditions](https://www.balldontlie.io/terms.html)
- Sportmonks : [conditions](https://www.sportmonks.com/terms-of-service/)
- Sportradar : [conditions d'essai](https://developer.sportradar.com/terms-and-conditions)

## Décision

2026-12-14, l'utilisateur : « ok, on va essayer highlightly. mais avant trouve des reviews et comparatif sur le sujet. » Avis ajoutés le jour même ; prochaine étape : la semaine de test avec la clé gratuite.
