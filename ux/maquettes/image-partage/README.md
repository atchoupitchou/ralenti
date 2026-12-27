# Image de partage des pages de compétition, de soirée et d'équipe

Choix de l'utilisateur le 24 déc. 2026 : « A, on suit ta reco ».

Maquette : `index.html` (artefact « Image de partage des pages de compétition »). Dans le dépôt, la maquette garde des liens vers les vignettes, pas les images elles-mêmes.

## La règle (A)

Les pages de match gardent leur image actuelle : la vignette de la meilleure version, sans le score (`docs/site/thumb_score.json`, choix du 20 déc.).

Pour les autres pages, l'`og:image` (et `twitter:image`) devient la vignette d'un match de la page, choisie avec la même règle sans le score :

| Page | Match dont on prend la vignette |
|---|---|
| Compétition, journée en cours | le match « À ne pas rater » que la page affiche ; sinon le premier match de la journée qui a une version |
| Ligue de MMA (page de la ligue, dernière soirée) | le « résumé long » de la soirée s'il existe, sinon le combat principal, sinon le premier combat qui a une version |
| Coupe (tour en cours) | le match « À ne pas rater » du tour, sinon le premier match du tour qui a une version |

- Pages d'équipe : elles gardent leur carte du club (`/equipe/<club>/apercu.jpg`), qui nomme le club (décidé avec android le 24 déc.).
- Seules les sources étiquetées « sans score » donnent l'image ; « par hasard » ou pas encore lue, jamais.
- Si aucune version sans score n'existe pour ce match, on prend un autre match de la page. S'il n'y en a aucun, on garde l'affiche de l'appli : on ne montre jamais un score.
- Une page sans aucune vidéo (une compétition qui commence) garde l'affiche de l'appli `assets/og-<langue>.jpg`.
- L'accueil, Explorer (`/match/`), `/web` et `/tv` gardent l'affiche de l'appli.
- Le titre et la description de partage ne changent pas.
- Le changement part avec la réécriture unique de l'indonésien, pour ne pas ajouter d'écritures R2.

## Langue de la vignette (24 déc., après la première planche de forge)

- Parmi les versions sûres sans score du match choisi : d'abord la langue de la page, puis l'anglais, puis les autres.
- Si le match choisi n'en a aucune dans la langue de la page ni en anglais, on passe au match suivant de la page qui en a une. Si aucun n'en a, on revient au match choisi, dans la langue qui reste.
- Ce passage à un autre match ne remonte pas plus de 7 jours avant le match choisi (24 déc., après la seconde construction : en fr et de, l'Eredivisie montrait Willem II–Feyenoord du 5 déc. au lieu de Feyenoord–Twente du 20). Au-delà, on garde le match choisi dans sa langue : une image récente dans une autre langue trompe moins qu'un match vieux de deux semaines.
- Une pub dans la vignette (« BLADE » sur l'Arabie saoudite) ne compte pas : seule la règle du score s'applique.
- Les joueurs qui fêtent sont acceptés : la règle est « sans le score ».
