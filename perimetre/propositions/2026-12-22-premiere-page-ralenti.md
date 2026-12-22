# Apparaître en première page de Google sur « ralenti » (22 décembre 2026)

Demandé par l'utilisateur : « il me faut réussir à apparaitre en première page google sur une
recherche "ralenti". que peut-on mettre en place ? »

## Où on en est (mesuré le 22 déc.)

| Recherche | Pays | Où est ralenti.app | Source |
|---|---|---|---|
| « ralenti » | hors France (Italie, Portugal, Japon, Brésil, Belgique, Canada…) | **déjà en première page** : 121 impressions du 9 au 20 déc., position moyenne 6,4, 0 clic | Search Console |
| « ralenti » | France | **absent des deux premières pages** : 0 impression sur ce mot seul | Search Console |
| « site ralenti » | France | position ~29 (3e page), 33 impressions | Search Console |
| « ralenti app » | France | **2e et 6e résultat** (accueil français, puis anglais) | Google, lu dans le Chrome de l'utilisateur |
| « ralenti foot » | France | absent de la première page (FFF, L'Équipe, Cahiers du football, Wikipédia) | idem |

La première page de « ralenti » en France : Larousse, Wikipédia (l'effet de cinéma), l'Académie
française, Linternaute, Le Robert, un site de pièces auto, un bloc d'images de régulateurs de
ralenti, un bloc de courtes vidéos sur le ralenti moteur. **Google y lit trois sens communs du mot
(le moteur, le cinéma, l'adjectif) et aucune marque.**

## Ce qui décide (hypothèse, d'après le fonctionnement connu de Google)

Une marque qui porte un mot courant n'entre en première page que si **beaucoup de gens tapent ce
mot pour la trouver** et cliquent sur elle (Orange, Free, Bouygues). Ce n'est pas un réglage du
site : c'est la notoriété, que Google mesure par les recherches de la marque, les clics et les
sites qui la citent. Le site peut seulement aider Google à comprendre que « Ralenti » est aussi un
nom propre.

## Ce qu'on peut mettre en place (tout gratuit)

| # | Action | Qui | Effort | Effet attendu |
|---|---|---|---|---|
| 1 | **Données « WebSite »** sur l'accueil : `name` « Ralenti », `alternateName` « Ralenti.app », `url`. C'est ce que Google lit pour le nom du site dans les résultats. Aujourd'hui l'accueil n'a que `WebApplication` et `Organization` | web (t17) | une heure | nom « Ralenti » affiché au-dessus du lien ; Google relie le mot à une entité |
| 2 | **`Organization` complète** : logo, `sameAs` vers Threads, GitHub, et plus tard X, la fiche Play, une chaîne YouTube | web (t17) | une heure | même but : faire de Ralenti une entité |
| 3 | **Le nom dans le titre de la page vu à l'écran (h1)** : aujourd'hui « Tous les résumés de tes matchs, au même endroit », sans « Ralenti » | web, après une maquette d'ux | petit | un peu de pertinence ; à arbitrer avec la clarté |
| 4 | **Articles de presse avec un lien** : sites tech français qui parlent d'applis Android TV et de TV (Frandroid, Les Numériques, Numerama, 01net, Clubic), sites de foot | l'utilisateur envoie, périmètre rédige | quelques heures | **le levier le plus fort** : liens d'autorité et recherches du nom après lecture |
| 5 | **Fiches d'annuaires d'applis** : AlternativeTo, Product Hunt, la fiche Play quand elle sera publiée, fil Reddit (r/AndroidTV, r/soccer, r/france) | l'utilisateur (comptes à son nom) | une heure chacun | liens et premières recherches du nom |
| 6 | **Faire taper « ralenti »** : le nom bien visible sur l'image de partage, dans l'appli, dans les messages Threads et X (« cherche Ralenti ») | android, web, ux | petit | chaque recherche suivie d'un clic sur ralenti.app compte |
| 7 | **Une courte vidéo de démonstration** de l'appli, titrée « Ralenti » (YouTube, TikTok) : la première page de « ralenti » a un bloc de courtes vidéos | ux, sur ses captures | une demi-journée | une place possible dans le bloc vidéo ; sans résumé repris, que l'appli à l'écran |

Ce qu'il ne faut pas faire : acheter des liens, multiplier les pages « ralenti » (définitions,
ralenti moteur) pour attraper le mot, ou des échanges de liens. Google le sanctionne et ça
toucherait les pages de match.

## Ce qu'on peut viser, et quand (hypothèse)

| Objectif | Chance | Délai |
|---|---|---|
| 1er sur « ralenti app », « ralenti résumés », « ralenti foot » | élevée avec 1, 2, 4 | 1 à 2 mois |
| Première page de « ralenti » hors France | déjà vrai dans la plupart des pays ; à garder | |
| Première page de « ralenti » en France | **faible à moyenne** : demande quelques milliers de recherches du nom par mois et des articles qui citent Ralenti | 6 à 18 mois, liée à l'audience (le jalon 1 000 par jour, ~34 %) |

Ce qui ferait monter la chance : un article dans un grand média français, la fiche Play
(play.google.com pèse beaucoup), une bonne période (Ligue des champions au printemps).

## Mesure

Search Console, chaque semaine : impressions et position sur « ralenti » filtré sur la France ;
la ligne entre dans l'étude « Chances de réussite » de l'admin.

## Décision de l'utilisateur (22 déc. 2026)

« Oui, publie dès mon bon. » Pour les points 1 et 2 : web (t17) ajoute les données WebSite et
Organization à l'accueil ; ux (t1w) maquette le nom dans le titre de l'accueil, l'utilisateur
choisit, web construit. Confié à web et ux, orchestre (t1z) prévenu. Presse, annuaires et vidéo
restent proposés.

## En ligne (22 déc. 2026)
Points 1 et 2 en ligne (main 0d176e51, web) : donnée WebSite (« Ralenti », « Ralenti.app ») et
« Ralenti » en tête du h1 de l'accueil. Test des résultats enrichis de Google passé par périmètre
dans le Chrome de l'utilisateur : 2 éléments valides (Organization, application), avertissements
non bloquants sur l'application. WebSite n'est pas un résultat enrichi : le test ne l'affiche pas,
c'est normal. Point de départ de la mesure : en France, 0 impression sur « ralenti » seul ;
« site ralenti » position ~29 ; hors France position moyenne 6,4. Relevé chaque lundi.
