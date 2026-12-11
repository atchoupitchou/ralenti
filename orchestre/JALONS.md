# Jalons d'audience : de 100 à 10 millions d'utilisateurs par jour

Écrit par l'orchestrateur le 10 décembre 2026, à la demande de l'utilisateur. Ce n'est pas un
plan décidé : c'est une hypothèse éclairée, à faire affiner par périmètre.

**Point de départ** (`perimetre/etudes/2026-12-09-trafic.md`) : 10 à 20 vrais visiteurs par jour,
venus de main en main, aucun depuis un moteur de recherche.

**Les probabilités** sont celles d'atteindre le jalon **d'ici deux ans** (décembre 2028). Ce sont
des estimations, pas des mesures. Elles partent de trois constats :
- la demande existe (les résumés de matchs font partie des vidéos les plus vues de YouTube) ;
- la plupart des applis faites par une personne seule ne dépassent jamais 1 000 utilisateurs par jour ;
- Ralenti dépend entièrement de YouTube et des ayants droit, et n'est dans aucun store.

**Probabilités recalculées par périmètre le 11 décembre 2026**, à la demande de l'utilisateur
(`perimetre/etudes/2026-12-11-probabilites.md`) : 14 langues au lieu de 8, pages de match en 14
langues, /web et /tv sans installation, 17 compétitions avec un calendrier officiel. Ce qui ne bouge
pas : aucun store, et un trafic encore sans visite venue d'un moteur. Ce sont des hypothèses
éclairées, pas des mesures.

| Utilisateurs par jour | Probabilité d'ici 2 ans | Ce qui y mène | Ce qu'il faut avoir fait avant | Ce qui change à ce niveau |
|---|---|---|---|---|
| **100** | ~72 % (65 % le 9 déc.) | bouche-à-oreille, premières pages de match trouvées dans Google et Bing, mentions (AlternativeTo, AFTVnews, Reddit) | ce qui est en cours : fiches de match, données structurées, IndexNow, 0.16 (appli TV web), langues | rien techniquement ; on commence à pouvoir mesurer (d'où viennent les gens, ce qu'ils regardent) |
| **1 000** | ~30 % (25 % le 9 déc.) | référencement des pages de match (une requête « résumé A B » par match), un store au moins (Amazon Appstore pour Fire TV, Samsung ou LG), un article ou une vidéo qui en parle | forme de l'entreprise et mentions légales réglées, un store, une mesure d'audience fiable, les championnats que les gens cherchent | premiers revenus d'affiliation VPN possibles (quelques dizaines d'euros par mois) ; premiers retours d'utilisateurs à traiter |
| **10 000** | ~8 % (7 % le 9 déc.) | Google Play (TV et téléphone), présence régulière dans les moteurs et les assistants, 12 à 15 langues, partage de liens qui tourne tout seul | phrase sur les cookies (décidé : à ce jalon), conformité des stores (règles YouTube, lecteur intégré), une réponse prête aux demandes des ligues, sauvegarde des clés de signature | Ralenti devient visible des ligues et des diffuseurs ; l'affiliation peut payer les frais ; le support prend du temps chaque semaine |
| **100 000** | ~1,5 % | une place dans les classements des stores, la presse sportive, un événement (Coupe du monde, Euro, CAN), un partenariat avec une ligue ouverte (J.League, MLS, Pro League) | une société, un conseil juridique, des accords écrits ou au moins des contacts avec des ligues, une aide humaine (traductions relues, support) | risque réel de demande de retrait ou de blocage par YouTube ou un ayant droit ; revenus de l'ordre d'un salaire ; l'hébergement gratuit (GitHub Pages) ne suffit plus pour les pages, à passer sur Cloudflare seul |
| **1 000 000** | ~0,2 % | une distribution installée d'office (constructeur de TV, opérateur), ou un succès viral dans un grand pays (Brésil, Inde, Indonésie, Nigeria) | une équipe, des accords avec les ligues ou les diffuseurs, une infrastructure payée, une stratégie de revenus au-delà du VPN | Ralenti est un média : négociation de droits, concurrence directe avec OneFootball, FotMob, SofaScore et les applis des diffuseurs |
| **10 000 000** | < 0,02 % | n'arrive pas par croissance naturelle : rachat, levée de fonds, ou accord de distribution mondial | tout ce qui précède, plus des capitaux | c'est la taille des plus grandes applis de sport du monde ; ce n'est plus le même projet |

## Ce qui fait bouger les probabilités
**Vers le haut :**
- un store ouvert (surtout Google Play et Amazon) : aujourd'hui il faut installer un APK à la main ;
- le référencement des pages de match, qui n'a commencé que le 10 décembre ;
- un grand tournoi avec des résumés officiels ouverts (Coupe du monde 2026 passée, Euro et CAN à venir) ;
- un partenariat avec une ligue ouverte, qui a intérêt à être vue.

**Vers le bas :**
- YouTube change les règles du lecteur intégré, ou une grande ligue demande le retrait ;
- les diffuseurs ferment davantage leurs résumés par pays (la valeur de Ralenti baisse sans VPN) ;
- un seul mainteneur : une panne du flux non réparée fait partir les utilisateurs.

## Ce que la technique permet déjà
Le flux est un fichier statique derrière Cloudflare, et le quota YouTube est consommé par le
crawler, pas par les utilisateurs. Le coût ne monte donc presque pas avec l'audience jusqu'à
100 000 utilisateurs par jour. Les limites viennent d'ailleurs : la distribution, le droit, et le
temps d'une seule personne.

## À faire affiner
- par périmètre : les probabilités, avec des chiffres d'applis comparables, et l'ordre des stores ;
- après un mois de Search Console (vers le 10 janvier 2027) : la pente réelle du trafic.
