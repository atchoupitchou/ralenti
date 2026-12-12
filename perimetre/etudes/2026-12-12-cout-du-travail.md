# Le coût du travail réalisé (5 au 12 décembre 2026)

Demandé par l'utilisateur : « évalue le coût du travail réalisé depuis le début du projet ».
Hypothèses éclairées, sauf les volumes, mesurés.

## Ce qui a été fait (mesuré)

- 8 jours (premier commit le 5 décembre), 1 341 commits, un seul auteur humain.
- Code : ~7 100 lignes de Kotlin (appli Android TV), ~17 300 de Python (robot, index des
  matchs, site, pages de match), ~3 400 de JavaScript (lecteur web), ~1 000 de CSS ; workers
  Cloudflare et workflows GitHub en plus.
- Textes : appli en 8 langues (~1 200 mots par langue), site et pages de match en 14 langues,
  ~6 000 lignes d'études, propositions, revues UX et feuille de route.
- 31 compétitions, 17 avec calendrier officiel, ~10 700 pages de match, 3 interfaces.

## 1. Ce que l'IA aurait coûté au tarif de l'API

Tokens relevés dans les journaux des sessions Claude Code des cinq agents (et leurs sous-agents),
prix publics de l'API Anthropic.

| Modèle | Sortie | Écriture du cache | Lecture du cache | Coût |
|---|---|---|---|---|
| Opus 5.5 (4 $ / 20 $ par million, lecture du cache 0,20 $) | 8,8 M | 30 M | 2 600 M | ~850 à 940 $ |
| Fable 5.2 (8 $ / 40 $, lecture 0,20 $) | 0,7 M | 1,5 M | 281 M | ~100 à 110 $ |
| Haiku 5.5 | 0,1 M | 1,3 M | 0,8 M | < 1 $ |
| **Total** | | | | **~950 à 1 050 $** |

La lecture du cache (le contexte relu à chaque tour) fait plus de la moitié de la somme. Avec un
abonnement Claude, le coût réel est la part de l'abonnement sur la semaine : quelques dizaines
d'euros, sans rapport avec ce montant.

## 2. Ce que le même travail aurait coûté avec des prestataires humains

Estimation en jours-homme, au tarif journalier d'indépendants en France (450 à 650 € pour un
développeur, ~400 à 600 € pour l'étude produit et l'UX).

| Poste | Jours-homme |
|---|---|
| Appli Android TV (lecteur, accueil, réglages, mises à jour, 8 langues) | 40 à 60 |
| Lecteur web pour TV et navigateurs (/web, /tv, Tizen, RTL) | 25 à 35 |
| Robot, 31 compétitions, index des calendriers et des scores | 25 à 40 |
| Site, pages de match en 14 langues, référencement, IndexNow, formulaire | 20 à 30 |
| Infrastructure (Cloudflare, APK, flux, CI) | 8 à 12 |
| Études de marché, de concurrence, juridiques, sources de scores | 15 à 25 |
| Revues UX sur appareils réels, maquettes | 8 à 12 |
| Coordination | 8 à 12 |
| **Total** | **~150 à 235 jours** |

Soit **~70 000 à 140 000 €** de développement et d'étude, et **7 à 10 mois** pour une personne,
ou 2 à 3 mois pour une équipe de trois.

La traduction professionnelle des interfaces et du site en 13 langues ajouterait **~10 000 à
25 000 €** (0,10 à 0,15 € le mot). Elle a été faite par l'IA, sans relecture native : ce n'est
pas un travail équivalent, d'où la relecture native qui reste à faire.

## Ce qu'il faut en retenir

- **Le coût réel** : l'abonnement, le domaine (6 €), et le temps de l'utilisateur pour diriger,
  tester et décider, non compté ici.
- **Le coût de remplacement** : ~80 000 à 165 000 € avec traductions, ce que coûterait de tout
  refaire en payant des gens. **Corrigé le 12 décembre :** ce n'est pas une valeur à citer à un
  investisseur. Le code est ouvert : n'importe qui peut le reprendre gratuitement, donc un acheteur
  ne paierait pas ce prix. Le chiffre sert à mesurer l'effort, à évaluer l'apport du projet si une
  société est créée (avec les règles de l'apport en nature), ou dans une demande de subvention.
  Ce qui a une valeur marchande, c'est ce qui ne se copie pas : le nom, le domaine, l'audience, le
  référencement acquis, les comptes et les données accumulées.
- **Ce que l'IA n'a pas remplacé** : les relectures natives, les comptes (stores, Search
  Console), les décisions, et la maintenance qui va suivre.
