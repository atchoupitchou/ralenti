# Durée de vie des pages de match : la règle des journées attenantes

- **Décision de l'utilisateur,** relayée par t1z le 11 décembre 2026, ses mots :
  > « Ma proposition est de garder affichée une journée de championnat tant qu'il reste au moins un
  > match de cette journée avec une vidéo. Mais cette journée de championnat doit être attenante à
  > la précédente ou la suivante. Le but n'est pas d'avoir une vidéo d'archive d'un match de la
  > 14e journée de championnat en 2025-2026 par exemple. Le but reste avant tout de fournir une
  > navigation agréable dans la saison en cours, de pouvoir afficher les scores, les matchs, et les
  > résumés. On ne s'efforcera pas à garder l'historique de tous les matchs de championnats sur une
  > saison, si les premiers matchs de championnats n'ont plus leur résumé. Naturellement, en
  > récupérant le flux des nouvelles vidéos, on sait aussi quelles vidéos sont sorties du flux. »
- **Confié à :** android (t1q) : `backend/` et `docs/site/matches.py`.
- **Statut :** en ligne le 11 décembre 2026 (main ab22e2e) ; aucune page retirée au premier passage.

## La règle, précisément
1. **La journée de référence,** pour chaque compétition, est la dernière journée commencée de la
   saison en cours. Les journées à venir (calendrier) restent affichées comme aujourd'hui.
2. **On remonte d'une journée à la fois,** à partir de la journée de référence. Une journée est
   gardée si **au moins un de ses matchs a encore une vidéo valide**. La première journée sans
   aucune vidéo valide **arrête la chaîne** : elle tombe, et toutes les plus anciennes aussi, même
   s'il leur reste des vidéos. C'est le sens de « attenante » : la partie gardée de la saison est
   d'un seul tenant, jusqu'à aujourd'hui.
3. **Une vidéo valide** est une vidéo qui existe encore, publique et intégrable, d'après le dernier
   contrôle de l'API. Une vidéo bloquée dans tous les pays compte comme absente.
4. **Un match sans vidéo, dans une journée gardée** (à confirmer par l'utilisateur) :
   - **ma recommandation :** le match reste dans la liste de la journée, avec son score, mais sans
     lien et sans page à lui. Son ancienne adresse devient une petite page de redirection vers la
     journée, sur la page de la ligue, marquée `noindex`.
   - **Pourquoi :** une page de match sans vidéo est une page vide aux yeux de Google (une « soft
     404 »). Avec la redirection, un lien partagé ne casse pas.
5. **Coupes et compétitions européennes :** même règle, avec les tours dans l'ordre (journées de
   la phase de ligue, barrages, huitièmes aller et retour…). Un tour à deux matchs compte comme une
   journée.
6. **Changement de saison :**
   - la chaîne ne traverse pas la limite de saison ;
   - pendant l'intersaison, la fin de la saison passée reste affichée, selon la même règle, tant
     que la nouvelle saison n'a pas commencé ;
   - dès que la 1re journée de la nouvelle saison est jouée, la saison passée tombe en entier.

## Ce qu'il faut changer dans le crawler
- **Le contrôle des vidéos ne dépend plus de leur âge, mais des journées gardées.** Aujourd'hui,
  `RECHECK_WITHIN = 120` jours : au-delà, une vidéo n'est plus recontrôlée, et une vieille page
  peut garder un lecteur mort.
  - Désormais : toute vidéo d'un match d'une journée gardée est recontrôlée chaque semaine
    (`RECHECK_DAYS`), quel que soit son âge. Toute vidéo d'une journée tombée ne l'est plus.
  - **Quota :** 1 unité de l'API pour 50 vidéos. Quelques milliers de vidéos gardées font moins de
    100 unités par jour. Le volume reste sous `BACKLOG`.
- **Sur la remarque « on sait quelles vidéos sont sorties du flux » :**
  - le flux RSS d'une chaîne ne montre que ses 15 dernières vidéos. Une vidéo qui en sort a
    seulement vieilli : elle n'a pas disparu ;
  - ce qui dit qu'une vidéo est supprimée, privée ou non intégrable, c'est l'appel `videos.list`
    de l'API. Un identifiant absent de la réponse veut dire supprimé ou privé ;
  - le crawler le gère déjà (`crawl.py`, « deleted or private »). Il suffit de l'appliquer aux
    journées gardées.

## Ce qu'il faut changer dans les pages
- **Une journée tombée :**
  - ses pages de match ne sont plus écrites, dans aucune des 14 langues ;
  - elle sort des sitemaps et de la navigation « ‹ journées précédentes » de la page de la ligue ;
  - les pages disparues deviennent des 404, qui est le comportement normal. Pas de redirection,
    pour ne pas accumuler des fichiers à chaque saison.
- **Une vidéo morte dans une journée gardée :**
  - elle disparaît de la page à la mise à jour suivante ;
  - si c'était la dernière vidéo du match, on applique le n° 4.
- **`indexnow.py`** signale aussi les adresses retirées, ce que permet IndexNow.
- **Taille du site :** la règle plafonne le nombre de pages à quelques journées par compétition,
  multipliées par 14 langues. Elle répond aussi à la limite de 1 Go de GitHub Pages : le site fait
  20 Mo aujourd'hui.

## Vérification (ux)
- Une ligue avec une journée tombée :
  - la navigation s'arrête à la dernière journée gardée ;
  - l'ancienne page répond 404 ;
  - le sitemap ne la contient plus.
- Un match sans vidéo dans une journée gardée : comportement du n° 4.

## Les chiffres d'android (11 décembre 2026, base de la nuit, 30 215 vidéos)
- **Vidéos de moins de 120 jours,** recontrôlées chaque semaine : 54 mortes sur 29 806 (0,2 %).
  Presque toutes ont 0 à 4 jours : des chaînes qui retirent une vidéo puis la remettent.
- **Vidéos de plus de 120 jours,** qui ne sont plus recontrôlées : 65 indisponibles sur 400 (16 %,
  un plafond), testées par oEmbed. Dont 20 sur 78 publiées en août 2026, et 16 sur 19 en avril.
- **Ce qu'on en tire :** les vidéos meurent surtout avec l'âge. Sans contrôle au-delà de 120 jours,
  une page sur six de cet âge garderait un lecteur mort. La règle des journées attenantes et le
  recontrôle des journées gardées répondent exactement à ce cas.
- **Pages perdues faute de vidéo :** android ne peut pas les compter aujourd'hui. Il gardera
  désormais la liste des adresses publiées, pour les compter et les signaler à IndexNow.

## Codé par android (branche page-lifetime, 9a50b70, rien en ligne)
**Deux précisions,** que j'approuve :
- **(a) Une journée récente ne coupe pas la chaîne.** Si l'un de ses matchs a moins de 4 jours, ses
  vidéos peuvent encore arriver. Sans cette exception, une ligue disparaîtrait quelques heures
  chaque dimanche soir.
- **(b) Les journées sont rangées par leur date médiane.** Un match reporté ne déplace donc pas sa
  journée.

**Sur les données de la nuit :**
- 809 pages au lieu de 812 ;
- la Bundesliga commence à la 4e journée, la 3e n'ayant plus de vidéo jouable ;
- le Brasileirão commence à la 28e ;
- LaLiga garde sa 23e journée, à cause d'un match avancé en décembre ;
- le recontrôle chaque semaine porte sur 4 377 vidéos.

**Le n° 4** reste comme aujourd'hui (pas de page pour un match sans vidéo), en attendant
l'utilisateur.

## N° 4 tranché par l'utilisateur (11 décembre 2026)
Ses mots : « oui, d'accord pour le score sans page. l'ancienne adresse de la page (donc supprimée)
donc plutôt envoyer une 404 qu'une redirection d'après gemini, non ? »

**Retenu :**
- le match reste dans la liste de sa journée, avec son score, sans lien ;
- son ancienne adresse répond **404**, sans redirection.

C'est la réponse franche pour Google : une redirection en masse vers une page plus générale est
traitée comme une « soft 404 ». En plus, une redirection en HTML sur GitHub Pages répond 200.

**Pour que les liens partagés ne laissent pas le visiteur sans issue :** la page 404 du site
(`404.html`, générée par `docs/site/build.py`, côté web) lit l'adresse demandée.
- Pour `/<langue>/match/<ligue>/<slug>/`, elle affiche, dans la langue de l'adresse : « Ce match
  n'a plus de résumé en ligne. » et un lien vers la page de la ligue
  (`/<langue>/match/<ligue>/`).
- Le statut reste 404. La même aide sert aux journées tombées.

**Fait par web** (a1f18a8, pas publié) : sur les adresses de match, la 404 affiche « Ce match n'a plus de résumé en ligne. » et « Voir les matchs de cette compétition → », sans le nom de la ligue, dans les 14 langues (l'arabe de droite à gauche, avec ←). Testée en fr, ar, ja et pt-BR. Elle part avec la branche page-lifetime d'android.
