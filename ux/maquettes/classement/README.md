# Classement sur la page de compétition

Demande de l'orchestre, 22 déc. 2026 (décision de l'utilisateur). Bloc « Classement » sous la journée ouverte des pages /match/<ligue>/, chiffres inventés, source à trouver par le périmètre.

- `gen.py` insère le bloc dans des copies des pages en ligne (`*-live.html`) ; `img/` contient les rendus.
- Page annotée : `index.html`.
- Artefact : https://claude.ai/artifact/K36zUpPmodSvLtEjQ1RhMS

## Décision (22 déc. 2026) et cahier pour la construction

L'utilisateur : « b : le bloc en dessous de la journée affichée. possibilité de le réduire via un clic sur chevron dans la barre "classement", oui affichage G N P sur ordinateur. »

- Place : section `details#classement` entre la journée ouverte et `<div class="olds">`. Ouverte par défaut.
- Barre = `summary` : titre, « après la Ne journée », et, réduite seulement, « En tête : club, N pts ». Chevron rond à droite (› fermé, tourné ⌄ ouvert ; en arabe ‹ et rotation inverse). Choix retenu en stockage local, une seule clé pour toutes les compétitions.
- Colonnes : rang + barre de zone, club (lien page club), J, G N P (ordinateur seulement), +/−, Pts. Téléphone (≤ 760 px) : un seul tableau J +/− Pts ; ordinateur : deux colonnes.
- J d'un club en retard d'un match : en gras. « Ne journée » = nombre de matchs joués par la plupart des clubs.
- Source : « Source : Wikipédia (CC BY-SA) » avec lien vers la table, date « update » de la table (sinon date de dernière modification du modèle). Retard mesuré contre nos calendriers : 1 journée = on l'écrit ; 2 ou plus, ou pas de source = pas de bloc.
- Ligue des champions et coupes d'Europe : phase de ligue (3 zones), puis onglets « Phase de ligue · Tableau final ». Coupes nationales : tableau des coupes déjà validé. NBA, NHL, NFL : par conférence, à la place de « Les 30 franchises », « au 21 déc. ». Tennis, MMA : rien. Applis : rien.
- Textes : tableau des 15 langues dans `index.html` (section 6) ; « journée » reprise des tables des pages de match.
