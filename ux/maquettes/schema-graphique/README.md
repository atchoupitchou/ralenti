# Schéma graphique des services (maquette, 23 déc. 2026)

Demande de l'utilisateur (23 déc., relayée par orchestre (t1z)) : « j'aimerais aussi un schéma plus interactif, plus graphique : des flèches, des bulles. » La page des cartes reste ; celle-ci est un second onglet « Le dessin ».

- `gen.py` lit `~/.local/share/ralenti/schema-services/schema.json` (hors dépôt) et écrit `index.html`. Les cartes sont reprises mot pour mot ; les bulles (NODES) et les flèches (EDGES) sont la proposition d'ux.
- `page.html` : le gabarit. SVG dessiné dans la page, rien d'extérieur n'est chargé.
- `index.html` est produit par `gen.py`. Il n'est pas versionné : il recopie des textes de l'admin.

## Ce que fait la maquette

- 21 bulles regroupent les 44 services. Chaque service appartient à une bulle et une seule (`gen.py` le vérifie).
- 26 flèches. Chacune suit l'information et porte quatre champs : de qui, vers qui, quoi, fréquence. Le chemin d'un résumé est en trait plein, l'atelier en tirets.
- Toucher une bulle : ses flèches s'allument et s'animent dans le sens de l'information (sans animation si le système la réduit). Le tiroir ouvre la liste de ses flèches, puis ses cartes.
- Survoler ou toucher une flèche affiche une bulle d'aide (de, vers, quoi, quand).
- « ▶ Le trajet d'un résumé » : 7 étapes, du réveil jusqu'à l'écran, puis l'atelier.
- Filtres : Tout · l'IA · ce qui reste supposé · le chemin public · l'atelier.
- Repères visuels : anneau violet pour l'IA, contour pointillé pour une bulle toute supposée, pastilles vérifié/supposé.
- Au téléphone, les zones s'empilent et le tiroir monte du bas. Les longues flèches de l'atelier ne s'y montrent que si on touche leur bulle ou qu'on choisit le filtre « l'atelier ».

## Pour web (t17)

Ajouter à schema.json, par flèche : `from`, `to`, `what`, `when`, `kind` (public | atelier). Par bulle : `id`, `label`, `sub`, `zone`, la liste des cartes, et la position (ordinateur, téléphone). Les positions sont dessinées à la main : c'est voulu, une disposition calculée brouillerait la lecture de gauche à droite.
