# Schéma graphique des services (maquette, 23 déc. 2026)

Demande de l'utilisateur (23 déc., relayée par orchestre (t1z)) : « j'aimerais aussi un schéma plus interactif, plus graphique : des flèches, des bulles. » La page des cartes reste ; celle-ci est un second onglet « Le dessin ».

- `gen.py` lit `~/.local/share/ralenti/schema-services/schema.json` (hors dépôt) et écrit `index.html`. Les cartes sont reprises mot pour mot ; les bulles (NODES) et les flèches (EDGES) sont la proposition d'ux.
- `page.html` : le gabarit. SVG dessiné dans la page, rien d'extérieur n'est chargé.
- `index.html` est produit par `gen.py`. Il n'est pas versionné : il recopie des textes de l'admin.

## Ce que fait la maquette (version 2, après la remarque de l'utilisateur sur le Q4)

- 21 bulles regroupent les 44 services. Chaque service appartient à une bulle et une seule (`gen.py` le vérifie).
- 26 flèches. Chacune suit l'information (de qui la donne vers qui la reçoit) et porte : quoi, comment, quand, catégorie, clé.
- Plus de tiroir à droite. Toucher une bulle ouvre un petit résumé posé à côté d'elle, à l'endroit qui cache le moins de bulles et de flèches allumées. La carte complète s'affiche sous le dessin. Au téléphone, le résumé monte du bas (36 % de l'écran au plus) et la page amène la bulle en haut.
- La légende sert aussi de filtre : toucher une catégorie n'affiche qu'elle, la retoucher montre tout.

## Les catégories de flèches

| Catégorie | Trait | Couleur (sombre / clair) |
|---|---|---|
| lit (sources lues) | plein fin | bleu #338ced / #257de0 |
| publie | plein épais | vert #00a888 / #00866c |
| sert au public | tirets, couleur de « publie » | idem |
| réveille, prévient | pointillé rond | ambre #d28e05 / #b88400 |
| fabrique et décide (atelier) | tirets courts gris | #a9b8b0 / #68756e |
| passe par une clé ou un accès | 🔒 rouge au milieu de la flèche, en plus de sa catégorie | #f2575a / #c8323f |

Pourquoi seulement 4 couleurs : le validateur de palette (daltonismes, contraste sur les deux fonds) n'en laisse passer que quatre dans un même dessin. Chaque catégorie a donc aussi son trait, et une flèche se lit sans la couleur.

Nomenclature suivie, vérifiée :
- C4 (c4model.com) : légende obligatoire ; chaque flèche nommée, dans un seul sens, avec ce qui passe et comment, jamais un vague « utilise ».
- Diagrammes de flux de données (DFD : Gane-Sarson, Yourdon) : entités externes, traitements, stockages, flux. Les « frontières de confiance » du threat modelling deviennent ici le 🔒 : la flèche montre où une clé est exigée, jamais la clé.
- Pas de flèche « sauvegarde » : aucune carte n'en décrit. C'est le « Risque connu » affiché en haut.

## Pour web (t17)

Ajouter à schema.json, par flèche : `from`, `to`, `what`, `how`, `when`, `cat` (lit | pub | sert | rev | atl), `key` (vrai ou faux : nom du service seulement, jamais de secret). Par bulle : `id`, `label`, `sub`, `zone`, la liste des cartes, la position (ordinateur, téléphone). Les positions sont dessinées à la main : c'est voulu, une disposition calculée brouillerait la lecture de gauche à droite. Pas de bibliothèque de graphes : du SVG écrit à la main, comme web le préférait.
