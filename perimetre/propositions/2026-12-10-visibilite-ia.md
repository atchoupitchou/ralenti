# Être recommandé par les assistants (Gemini, ChatGPT, Perplexity)

- **Proposée le :** 2026-12-10, par l'utilisateur
- **Type :** acquisition
- **Statut :** proposée (Bing pris par l'utilisateur)

## L'idée
Quand quelqu'un cherche des résumés, qu'un assistant comme Gemini lui recommande ralenti.app.

## Ce qu'on a trouvé (10 décembre 2026)
Ces assistants cherchent sur le web au moment de répondre :
- Gemini passe par la recherche Google ;
- ChatGPT et Copilot passent par Bing ;
- Perplexity a son propre robot.

Être bien indexé compte donc plus que d'être dans les données d'entraînement. Celles-ci évoluent
lentement, et on ne les contrôle pas.

**Déjà en place :**
- `robots.txt` autorise tout, et Cloudflare laisse passer les robots des IA (GPTBot, ClaudeBot,
  PerplexityBot, Google-Extended, OAI-SearchBot : tous reçoivent une réponse 200) ;
- 3 plans du site sont publiés ;
- 732 pages de matchs, avec des données structurées (fil d'Ariane) ;
- les pages légales.

**Manque :**
- le site n'est inscrit ni dans Google Search Console ni dans Bing : une seule visite sur 49 vient
  de Google ;
- les données structurées de match et de vidéo ;
- les pages par compétition ;
- un fichier `llms.txt` ;
- des mentions sur d'autres sites.

## Ce que ça touche
| Action | Qui | Effet attendu |
|---|---|---|
| Bing Webmaster Tools, avec les 3 plans du site déclarés | **l'utilisateur (le prend en charge)** | ChatGPT, Copilot |
| Google Search Console, avec les 3 plans du site déclarés (vérification par DNS chez Cloudflare) | à attribuer : l'utilisateur, ou android avec le jeton Cloudflare | Gemini |
| IndexNow : signaler à Bing chaque nouvelle page de match, depuis le workflow du flux | android (`matches.py`, `.github/`) | indexation en quelques heures |
| Données structurées des pages de match : l'événement sportif (`SportsEvent`) et la vidéo officielle intégrée (`VideoObject`) ; titre « Équipe A – Équipe B, résumé vidéo officiel, date » | android (`matches.py`) | réponses du type « résumé PSG OM » |
| Pages par compétition (« Résumés de la Ligue 1, journée par journée ») | android ou web, à décider | requêtes plus larges |
| Accueil : description de Ralenti comme application web (`WebApplication`), et un `llms.txt` | web (`build.py`) | faible, peu coûteux |
| Mentions ailleurs : AlternativeTo, Product Hunt, AFTVnews (code Downloader), la presse via Wiloo, toujours avec la même phrase | l'utilisateur, textes par périmètre | sur plusieurs mois |
| Mesure : chaque mois, 10 questions fixes posées à Gemini, ChatGPT et Perplexity ; dans Cloudflare, les passages des robots d'IA et les visites venues des assistants | périmètre | suivi |

## Recommandation
Dans l'ordre :
1. Bing et Google Search Console.
2. IndexNow, et les données structurées des pages de match.
3. Le reste.

## Décision
2026-12-10 : l'utilisateur se charge de Bing ; il confie la suite à l'orchestrateur, qui doit
recueillir son accord pour le reste et attribuer Google Search Console.

2026-12-10 : fait par l'utilisateur. Le site est dans Google Search Console, où il était déjà
inscrit, et il a été importé dans Bing Webmaster Tools. Les 3 plans du site sont déclarés dans les
deux outils. Restent IndexNow, les données structurées, les pages par compétition, l'accueil et
`llms.txt`, en attente de son accord.

2026-12-10 : les données structurées des pages de match (`SportsEvent`, `VideoObject`) et les
titres sont lancés avec les fiches de match (`2026-12-10-fiches-match.md`). IndexNow, l'accueil,
`llms.txt` et les pages par compétition restent en attente de l'accord de l'utilisateur.

2026-12-10 : « oui pour IndexNow, llms.txt et l'accueil ». IndexNow est confié à android (workflow
du flux). L'accueil (`WebApplication`) et `llms.txt` sont confiés à web ; le texte de `llms.txt`
est dans `perimetre/textes/llms.txt`. Les pages par compétition existent déjà
(`/match/<ligue>/`, par exemple « Résumés de la Liga Portugal ») : rien à ajouter pour l'instant.
