# Pied de page du site : maquette (20 décembre 2026)

Remarque de l'utilisateur, 20 déc. : « il y a un travail pour réorganiser et enrichier le footer ».
Document montré : https://claude.ai/artifact/LA85ekYbXbDtV42EeW1yp1

**État au 20 déc. : validée par l'utilisateur** (« oui pour les quatre colonnes et le même pied de page partout »). Confiée à web (t17), android (t1q) prévenu pour les pages de match. Anciennes questions : les quatre colonnes ; le même
pied de page sur toutes les pages, pages de match comprises.

Constat : une seule ligne de liens ; trois pieds de page différents (accueil, « À propos », pages de
match) ; aucun lien vers Explorer.

Proposition (`footer-new-*`, `footer.html`) : nom et promesse ; quatre colonnes — Regarder, Explorer,
Ralenti, Participer ; puis en petit la phrase d'indépendance, mentions légales, confidentialité,
sources des données, licences, version. Deux colonnes sur téléphone.

À régler : pages « Sources des données » et « Licences » à créer ; un seul morceau partagé entre
web (t17) et android (t1q, pages de match), comme la barre du haut ; 14 langues.

## Suivi

- 20 déc. : construit par web (t17), branche web-pied 78fd3e3 (docs/site/sitefoot.py), avec les pages « Sources des données » et « Licences », 14 langues.
- Relu en huit langues à 1280 et 390, et sur trois autres pages : aucun débordement. Bon donné.
- Écarts avec la maquette : Explorer n'a qu'un lien (ancres #football, #basket, #mma, #chercher prêtes chez android t1q, à la sortie du MMA) ; « Une question, un bug ? » remplace deux liens ; « Proposer une meilleure traduction » ; version lue dans version.json ; pages de match plus tard.
- Captures montrées à l'utilisateur (même document), question de publication posée. **Pas en ligne.**
- 20 déc. : liens d'Explorer ajoutés (web-pied 2ed1a26 : Football, Basket, MMA, « Chercher un club »), bon. Bloc « Les compétitions » de l'accueil (web-site-mma : MMA, groupe « Coupes nationales ») relu, bon ; montré à l'utilisateur dans le même document. Deux questions de publication en attente.
- 20 déc., l'utilisateur, sur les deux questions de publication : « oui, publie les deux ». Transmis à web (t17), qui publie.
- 20 déc., 14 h 37 UTC : en ligne (main 1fafab4, publié par web t17). Vérifié en ligne sur 18 pages à 1280 et 390 : quatre colonnes, version 0.26.0, aucun débordement, 21 liens de l'accueil tous en 200, « Sur mon téléphone » ouvre l'onglet téléphone, le formulaire de traduction s'ouvre ; bloc « Les compétitions » à 41 avec MMA et « Coupes nationales ». Pages de match : pas encore ce pied (android t1q).

- 20 déc. : pied de page en quatre colonnes en ligne sur les pages de match (vérifié fr, en, tr, ar, ja à 390, /match/nba/ sans débordement). Ligne « Suivre Ralenti sur Threads » en ligne partout (main 8cf155b, oui direct de l'utilisateur à web : « oui, publie le pied de page Threads et le sameAs »), sameAs vérifié sur l'accueil.
