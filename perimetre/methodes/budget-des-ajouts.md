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

## Pas d'abonnement payant (l'utilisateur, 20 déc. 2026)

« part du principe que je vais refuser de payer des api payantes tant que le projet ne donne pas
des signes fort d'audience et de viabilité économique future. en gros, j'accepte de payer les
outils d'IA car ils me servent aussi à d'autres usages, j'accepte de payer pour développer sur les
plateformes d'application, mais je vais très probablement refuser de payer mensuellement des
fonctionnalités qui apportent du confort à une audience non-existante. »

- Chaque ajout se conçoit avec des sources gratuites : chaînes YouTube, offres gratuites
  d'API, Wikipédia, données ouvertes.
- Une option payante n'est jamais la recommandation. Si c'est la seule façon de faire, la
  proposition le dit, avec la version gratuite moins riche qu'on peut faire sans elle.
- Restent acceptés : les outils d'IA, et les frais des magasins d'applis (le compte développeur).
- Ce principe sera revu quand l'audience et la viabilité économique donneront des signes forts.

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

## Les mesures d'android (12 décembre) : elles remplacent mes estimations

**Quota.** ~25 à 35 unités par jour et par chaîne : 24 de liste horaire, plus ~1,4 par vidéo
publiée chaque jour (les vues des vidéos de moins de 72 h sont redemandées toutes les heures ; une
chaîne à 5 vidéos par jour ≈ 7). Historique, une fois : ~20 à 40 unités. **Aujourd'hui ~3 000 par
jour, pas 2 200.** Marge jusqu'au seuil de 6 000 : ~3 000, soit **~85 à 120 chaînes**.

**Durée de passage** (médiane de 12 passages, ~2 min 40 s) :

| Étape | Passage ordinaire | Passage horaire |
|---|---|---|
| RSS des 90 chaînes et enrichissement | 12 s | 28 s |
| Calendriers, scores, flux | 10 à 15 s | 50 s |
| Pages (15 582, 14 langues) | 72 à 104 s (5 à 7 ms par page) | idem |
| Pages VPN, IndexNow | 4 s | 4 s |
| Envoi et publication | 12 s | 12 s |

Une ligue de 300 matchs par saison (~4 200 pages) : **+20 à 30 s**. Une chaîne : ~1 s de RSS
(8 en parallèle). Les pages sont le poste qui grossit : la marge jusqu'à 7 min tient ~8 à 12
ligues de cette taille.

**Flux, sur la Fire TV Stick 4K** (l'appareil le plus lent mesuré ; la Philips ne l'est pas) :
téléchargement 150 à 900 ms en Wi-Fi, d'habitude une réponse 304 sans corps ; lecture ~0,29 s par
Mo (1,2 Mo : 0,34 s, 0,72 s appli froide ; 2 Mo : 0,58 s ; 3 Mo : 0,87 s). L'appli affiche d'abord
le flux gardé, puis vérifie. **Seuil de 2 Mo confirmé** (une demi-seconde de plus, invisible
derrière l'écran de chargement) ; 3 Mo devient sensible à froid (~1,3 s). Au-delà : moins de
journées par ligue, champs plus courts.

| | Aujourd'hui | Seuil validé | Marge |
|---|---|---|---|
| Quota | ~3 000 / jour | 6 000 | ~3 000 (~85 à 120 chaînes) |
| Passage | ~2 min 40 s (< 4 min au pire) | 7 min | ~8 à 12 ligues de 300 matchs |
| Flux | 1,3 Mo | 2 Mo | ~0,7 Mo (~5 à 10 ligues) |
