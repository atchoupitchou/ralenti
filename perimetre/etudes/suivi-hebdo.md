# Suivi de chaque lundi (périmètre)

## 1. Le chiffre de diffusion (validé par l'utilisateur le 10 décembre 2026 : « oui, validé. »)
Période : du lundi 00:00 au dimanche 24:00 UTC. Envoyé à t1z pour la feuille de route.
- **Téléchargements de l'APK :**
  - source : les requêtes **GET** 200 ou 206 sur `dl.ralenti.app/ralenti*.apk`, sans les versions
    `-test`, par l'API GraphQL de Cloudflare (zone ralenti.app, `requestSource: eyeball`) ;
  - **à exclure** (corrigé le 11 décembre 2026) : l'agent `ralenti-feed-workflow` (les requêtes
    HEAD de `.github/version_files.py` à chaque passage du flux : 489 des 599 « téléchargements »
    de la semaine du 5 au 11 décembre), `curl/` (nos agents) et les robots. Séparer `okhttp` (les
    mises à jour faites par l'appli) des navigateurs ;
  - recoupées avec le compteur des fichiers des versions GitHub (`gh api …/releases`) ;
  - donner le total et le chiffre des deux dernières versions publiques. Le total contient encore les
    mises à jour et nos propres appareils (la France pèse lourd à cause de nous).
- **Visites de `/web` et `/tv` :** Cloudflare Web Analytics, visites par chemin, sans `-test`.
- **Pays en tête :** Web Analytics, visites du site entier, les 5 premiers pays.

## 2. Search Console (« Oui transmettre. », 11 décembre 2026, repères de Gemini, pas de Google)
- **Pages indexées et « Explorée, actuellement non indexée »,** par dossier : `/match/`,
  `/en/match/`, `/es/match/`… et les accueils.
- **Statistiques d'exploration :** temps de réponse, 404, 5xx, volume par jour.
- **Impressions et clics** par pays et par langue.
- **S'inquiéter si :**
  - après 4 à 6 semaines (vers le 8 au 22 janvier 2027 pour les pages de match en 13 langues,
    mises en ligne le 10 décembre), moins de 5 à 10 % des pages sont indexées, alors que l'accueil,
    les ligues et les matchs récents ne le sont pas ;
  - ou si les soft 404 ou les 5xx augmentent.
- **Ne retirer aucune langue de l'index** tant que l'exploration des pages françaises ne
  s'effondre pas.
- **Accès :** l'utilisateur fournit les captures ou les exports. Search Console n'est pas
  accessible aux agents.

## 3. Les suggestions de traduction (si le formulaire est lancé)
Lire l'export (`GET https://api.ralenti.app/suggest/export`, `Authorization: Bearer` + `~/.config/ralenti/suggest.key`, jamais affichée), trier, transmettre à android (`strings.xml`, `match_texts.py`) ou à web (`strings.web.json`, `build.py`), puis effacer les suggestions traitées (`DELETE` sur la même adresse, `?at=<ms>,…`).
- Pages retirées par la règle des journées (compteur IndexNow d'android) : à reporter chaque lundi.

## 4. L'appli du Play Store (dès sa publication ; « je suis d'accord », 17 décembre 2026)

- **Play Console**, sans traceur dans l'appli : installations, désinstallations, appareils actifs
  par pays et modèle, visiteurs de la fiche et conversion, notes, Android vitals. Relevé en lecture
  seule (rapports mensuels en CSV dans Cloud Storage, API des données de stabilité, Play Developer
  Reporting API). L'utilisateur donnera un accès en lecture seule le jour venu.
- **Nos compteurs Cloudflare :** la variante Play s'identifie en téléchargeant le flux
  (`Ralenti-Play/<version>`, confié à android), ce qui donne un usage réel par jour. Pas
  d'identifiant d'appareil.
- **Pas de Firebase ni de Google Analytics :** ce serait un traceur, contraire à la page de
  confidentialité et à la promesse de Ralenti.

## Consommation Cloudflare, chaque lundi (depuis le 23 déc. 2026)

Décision de l'utilisateur du 23 déc. 2026 : « des états de consommation qu'on doit suivre de près afin de maitriser une éventuelle montée en charge ».

Chaque lundi, relever et noter dans l'étude de la semaine :

| Ressource | Limite gratuite |
|---|---|
| Requêtes Workers, par jour et par script | 100 000 par jour |
| Écritures R2 (classe A), cumul du mois et projection à la fin du mois | 1 million par mois |
| Lectures R2 (classe B) | 10 millions par mois |
| Stockage R2 | 10 Go |

Ajouter les requêtes de Worker et les écritures par visite humaine.

Au-delà de 50 % d'une limite, prévenir l'orchestrateur et android ; ne jamais attendre la facture. Scripts de relevé (hors dépôt, sans clé) : le collecteur de l'admin, importé.
