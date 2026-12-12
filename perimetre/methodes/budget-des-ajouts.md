# Le budget des ajouts : ce que coûte une source, une ligue, un sport

12 décembre 2026. Demande de l'utilisateur, relayée par t1z : « j'aimerais rajouter des sports, des
diffuseurs et des sources ce week-end et le long de la prochaine semaine. pour autant, je ne
voudrais pas que cela affecte le robot, l'api ou l'appli en performance afin de maintenir le
confort d'utilisation. » Puis : « oui, transmets à périmètre ». Consigne : chiffrer chaque ajout
en unités d'API par jour, en durée de passage du robot et en poids de `feed.json`, et dire la
marge qui reste, **avant** de le confier.

Contraintes qui tiennent : pas de hausse de quota demandée ; le robot reste sur GitHub (« la
solution la plus efficiente techniquement à l'heure actuelle ») ; pas la clé du robot pour les
recherches ; tout ajout au site passe par ux.

## Où on en est (12 décembre)

| Mesure | Valeur | Source |
|---|---|---|
| Chaînes YouTube suivies | 90 | `backend/highlights/catalog.py` |
| Quota YouTube | ~2 200 unités sur 10 000 par jour | android, après la correction du quota |
| Passage du robot | 2 min 30 à 3 min, toutes les 15 min | t1z |
| `feed.json` | 1,3 Mo, 0,27 Mo compressé | mesuré |
| Pages du site | ~16 000 | t1z |

Le flux, mesuré : **1 186 matchs font 1,31 Mo sur 1,34** ; le reste (ligues, sources,
statistiques) pèse ~90 Ko. Il garde ~75 jours de matchs par ligue. Un match pèse de 0,4 Ko (Top 14,
une version) à 3,3 Ko (Premier League, beaucoup de versions) : **le poids suit le nombre de
matchs et de versions, pas le nombre de chaînes**.

## Le barème (ce que le code dit)

**Une chaîne YouTube en plus :**
- Quota : **~25 unités par jour** : 24 pour la liste de sécurité horaire (`playlistItems`,
  1 unité), ~1 pour les détails de ses nouvelles vidéos (1 unité pour 50) ; **une fois**, jusqu'à
  20 unités pour son historique de 75 jours. Les 90 chaînes actuelles font bien 90 × 24 ≈ 2 200.
- Durée : la lecture des flux RSS se fait en parallèle, quelques dixièmes de seconde par chaîne.
  **À mesurer par android** (ce qui pèse sans doute le plus est la construction des pages).
- Flux : rien par lui-même ; seulement les matchs qu'elle rattache.

**Une ligue en plus** (calendrier, pages, matchs dans le flux) :
- Flux : (matchs sur 75 jours) × (poids d'un match). Ligue de football à 9 ou 10 matchs par
  semaine : ~100 matchs gardés, **~50 à 200 Ko bruts, ~10 à 40 Ko compressés**. Ligue à matchs
  quotidiens : **la NBA, déjà suivie, le mesure : 75 matchs dans le flux, ~81 Ko bruts** (seuls
  les matchs qui ont une vidéo y entrent). Mon estimation de ~500 Ko était fausse (corrigé le
  12 décembre).
- Pages : une page par match et par langue (14) : ~300 matchs par saison font ~4 200 pages.
  Durée de construction et envoi vers R2 : **à mesurer par android**.
- Source du calendrier ou des scores : appels à son API, ses propres limites (fiche par source).

**Un sport en plus :** la ligue, plus ce que l'interface doit montrer (ux), les mots du sport dans
les 14 langues, et la manière de lire ses scores.

## Les seuils (validés par l'utilisateur le 12 décembre : « oui, je valide les seuils. »)

| | Aujourd'hui | Seuil proposé | Marge |
|---|---|---|---|
| Quota YouTube | ~2 200 / jour | **6 000** (60 %) : le reste pour les soirs de coupe, les historiques, les reprises | ~3 800, soit **~150 chaînes** |
| Passage du robot | 2 min 30 à 3 min | **7 min** (la moitié de l'intervalle) | ~4 min |
| `feed.json` | 1,3 Mo (0,27 Mo compressé) | **en attente de la mesure d'android** sur la télé la plus faible ; d'ici là, 2 Mo bruts (0,4 Mo compressé) | ~0,7 Mo |

**Le flux est la limite la plus proche, pas le quota**, mais il laisse de la place : à ~50 à
200 Ko par ligue (la NBA : ~81 Ko), la marge de 0,7 Mo tient ~5 à 10 ligues. Si le flux approche du seuil, les leviers sont : moins
de jours gardés pour les ligues très chargées, ou un flux par sport (changement d'architecture,
à étudier avec android et ux).

## La fiche à remplir pour chaque ajout

| | Valeur |
|---|---|
| Chaînes ajoutées | n × 25 unités/jour, + historique une fois |
| Matchs gardés dans le flux | n × poids → Ko bruts et compressés |
| Pages ajoutées | matchs par saison × 14 |
| Durée de passage ajoutée | mesure d'android sur un passage d'essai |
| Source de calendrier et de scores | limites, clé, conditions |
| Interface | avis d'ux |
| Marge restante | quota, durée, flux |
