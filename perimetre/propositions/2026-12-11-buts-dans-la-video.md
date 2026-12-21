# Proposition : aller directement à chaque but dans le résumé

- **Date :** 11 décembre 2026.
- **Origine :** l'utilisateur, en regardant DailyGoal : « Les buteurs, dans l'échantillon que j'ai
  consulté, c'est plutôt bien fait : depuis une vidéo youtube du résumé, cliquer sur le buteur fait
  naviguer dans la timeline du résumé. »
- **Statut : idée notée, pas de proposition en cours.** Réponse de l'utilisateur (relayée par ux,
  11 décembre 2026) : « trop compliqué si on ne peut pas tout faire : on a un volume de vidéo trop
  élevé. faire une seule version d'une vidéo, c'est ajouter une feature non universelle ou
  réplicable. je notais simplement que j'aimais l'idée. » Pas d'essai, rien à construire ; l'avis
  d'ux ci-dessous est retiré avec la proposition. À rouvrir seulement si une source donne les
  moments de toutes les versions.

## Ce que fait DailyGoal

Sur sa page Nashville 3-1 Houston (résumé officiel de la MLS, 7 min 30), quatre buts avec leur
moment dans la vidéo : Mukhtar 2' à 0:23, Urso 40' à 4:05, Surridge 48' à 5:08, Najar 50' à 5:55.
Un clic appelle `seekTo` du lecteur YouTube. Les moments sont aussi décrits pour Google (un `Clip`
par but, avec `startOffset`), ce qui peut faire apparaître les « moments clés » dans les résultats
de recherche.

Ces moments ne viennent pas de la description de la vidéo : celle de la MLS n'a pas de chapitres.
Ils ne sont pas proportionnels à la minute du but non plus (2' à 0:23, 40' à 4:05 sur 7 min 30).
DailyGoal analyse donc la vidéo elle-même ; on ne sait pas comment.

## Les façons de l'obtenir

| Voie | Ce que ça donne | Verdict |
|---|---|---|
| Chapitres dans la description | Mesuré sur 200 vidéos de notre flux : **1 sur 200** en a (Real Madrid) | Inutilisable seule |
| Minute du but → moment, à la règle de trois | Faux de plusieurs dizaines de secondes | Non |
| Télécharger la vidéo pour l'analyser | Interdit par les conditions de YouTube | Non |
| Sous-titres automatiques | Lisibles seulement par le propriétaire de la vidéo dans l'API | Non |
| **Gemini, avec l'adresse YouTube** | Google accepte une vidéo YouTube publique en entrée de son API Gemini, sans téléchargement de notre part. On lui demande les buts : moment dans la vidéo, minute affichée à l'écran, équipe, buteur s'il est affiché | **Retenu pour un essai** |

**Gemini, les conditions (documentation Google, décembre 2026) :** vidéos publiques seulement, une
par requête, analyse à une image par seconde ; **8 heures de vidéo YouTube par jour en gratuit**,
sans limite en payant.

**Le volume :** une seule vidéo par match suffit (le résumé le plus long d'une chaîne officielle),
le moment d'un but est le même dans les autres versions de la même source seulement. Avec environ
50 matchs par jour et des résumés de 5 à 10 minutes, cela fait 4 à 8 heures par jour : à la limite
du gratuit, quelques euros par mois au-delà (à chiffrer pendant l'essai).

**Le garde-fou :** le nombre de buts trouvés doit être égal au score final (que l'index donne
maintenant). Sinon, on n'affiche rien pour ce match. Les buts annulés et les ralentis répétés sont
les deux pièges à mesurer.

## Interface

- **Pages de match :** la liste des buts sous le lecteur, chacun cliquable (« 23' Mukhtar ») ;
  description `Clip` pour Google.
- **Applis (Android TV, /tv, /web) :** « But suivant » dans notre barre, à la télécommande. Le
  lecteur YouTube n'est jamais couvert (règle YouTube).
- **Les spoilers :** une liste de buts montre le score. Les pages de match le montrent déjà ; dans
  les applis, la liste ne s'affiche que si l'utilisateur la demande.

**Avis d'ux (t1w, 11 décembre 2026) :** d'accord sur le principe et sur l'ordre (essai d'abord,
maquette ensuite). Six précisions :
1. **Une seule version.** Les moments ne valent que pour la vidéo analysée. Sur une page de match,
   la liste ne s'affiche que quand cette version est dans le lecteur ; elle disparaît si on en
   change. Le `Clip` pour Google pointe aussi sur cette version.
2. **Les noms.** « 23' Mukhtar » seulement si le buteur est lisible à l'écran et que Gemini est sûr
   de lui ; sinon « 23' » avec le badge de l'équipe. Penalties et contre-son-camp à mesurer pendant
   l'essai.
3. **Les spoilers.** Mode Sans spoiler activé : pas de « But suivant » du tout (un bouton qui
   disparaît après le dernier but trahit le score). Désactivé : « But suivant » reste jusqu'à la
   fin et ne fait rien après le dernier but. La liste à la demande, hors Sans spoiler seulement.
4. **La télécommande.** « But suivant » dans notre barre, jamais sur le lecteur, plus la touche ⏭
   des télécommandes qui en ont une (Fire TV, LG, Samsung). Pas d'appui long. La flèche droite
   garde son rôle YouTube (+10 s).
5. **Les pages de match.** La liste sous le lecteur, avant les versions ; chaque but est un vrai
   bouton (`aria-label` « Aller au but de la 23e minute ») ; après un clic, le lecteur prend le
   focus.
6. **Téléphone.** Une ligne qui défile horizontalement (« 2' · 40' · 48' · 50' »), pour que le
   lecteur reste visible.

À mesurer en plus pendant l'essai, d'après ces points : la confiance de Gemini sur les noms, les
penalties et les contre-son-camp.

## L'essai proposé

1. Android fait passer 20 résumés déjà connus (football, basket exclu au départ) dans Gemini.
2. On mesure : buts justes à ±5 secondes, buts manqués, buts en trop, coût.
3. Si au moins 18 sur 20 sont justes : ux maquette, l'utilisateur choisit, puis on construit.

**Il faut :** une clé Gemini. À créer dans le nouveau projet Google Cloud de `contact@ralenti.app`
(migration de la clé YouTube prévue le 17 décembre), rangée dans `~/.config/ralenti/gemini.key`
par l'utilisateur.
