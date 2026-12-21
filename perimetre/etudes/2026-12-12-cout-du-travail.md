# Le coût du travail réalisé (5 au 16 décembre 2026)

## Mise à jour du 16 décembre (demandée : « peux-tu me faire un update budget dev ? »)

| | 14 décembre | **16 décembre** |
|---|---|---|
| Durée | 10 jours | **12 jours** |
| Commits sur `main` | 1 526 | **1 848** |
| IA au tarif de l'API | ~1 060 à 1 175 $ | **~1 300 à 1 460 $** |
| Prestataires en France (jours-homme) | 165 à 260 j | **185 à 290 j** |
| Prestataires en France (euros) | ~77 000 à 155 000 € | **~86 000 à 173 000 €** (milieu ~130 000 €) |
| Avec traductions | ~87 000 à 180 000 € | **~96 000 à 198 000 €** |

**Tokens mesurés** (mêmes journaux, mêmes prix) : Opus 5.5 11,2 M en sortie, 47 M écrits en
cache (presque tout pour 1 heure, donc le haut de la fourchette est le plus probable), 3 382 M
relus ; Fable 5.2 1,1 M, 2,3 M, 443 M ; Sonnet et Haiku 5.5 ~15 $. Sortie par jour : 1,35 M le 14,
0,4 M le 15 et le 16.

**Travail ajouté depuis le 14 décembre** (322 commits ; ≈ 5 200 lignes d'études, 1 100 de robot,
800 d'appli, 800 de site, 400 de web, 300 de workflows) :

| Poste | Jours-homme ajoutés |
|---|---|
| Tennis à l'Open d'Australie : tableaux Wikipédia, ordre du tableau, cartes Android et web, mots en 8 et 14 langues | 6 à 9 |
| Robot Threads (@ralenti.app) : annonces des grands matchs, NBA, règles de tags | 2 à 4 |
| « Retirer pour la clarté », Explorer en sommaire, pastilles des clubs, image sans score, versions réservées à YouTube | 5 à 8 |
| Pages de match pour toutes les compétitions (étape 1), Ligue des nations par ligue, scores de la Süper Lig | 2 à 4 |
| Études : tennis et calendrier ATP 2027, conditions de Tennis Australia, cycle de l'année, acquisition, foot féminin, maquettes NBA | 4 à 6 |
| **Total** | **19 à 31** |

**À l'étranger, milieux de fourchette mis à l'échelle** (×1,23 par rapport au 12 décembre) :
États-Unis ~195 000 à 240 000 $ ; Inde ~80 000 à 92 000 $ ; Viêt Nam ~74 000 à 92 000 $ ;
Ukraine ~92 000 $ ; Brésil ~80 000 $ en direct, ~117 000 $ en agence ; Pologne ~112 000 $ en
direct, ~134 000 $ en agence ; Maroc ~95 000 € en direct, ~112 000 € en agence.

## Mise à jour du 14 décembre (demandée : « mets à jour le coût de développement de ralenti stp »)

| | 12 décembre | **14 décembre** |
|---|---|---|
| Durée | 8 jours | **10 jours** |
| Commits sur `main` | 1 341 | **1 526** |
| IA au tarif de l'API | ~950 à 1 050 $ | **~1 060 à 1 175 $** |
| Prestataires en France (jours-homme) | 150 à 235 j | **165 à 260 j** |
| Prestataires en France (euros) | ~70 000 à 140 000 € | **~77 000 à 155 000 €** (milieu ~115 000 €) |
| Avec traductions | ~80 000 à 165 000 € | **~87 000 à 180 000 €** |

**Tokens mesurés** (journaux Claude Code des cinq agents et de leurs sous-agents, depuis le
5 décembre) : Opus 5.5 9,7 M en sortie, 34 M écrits en cache, 2 863 M relus (~935 à 1 040 $) ;
Fable 5.2 0,87 M, 1,9 M, 337 M (~120 à 130 $) ; Haiku 5.5 < 3 $. Prix publics vérifiés : Opus
5.5 4 $ / 20 $ par million, relecture du cache 0,20 $ ; Fable 5.2 8 $ / 40 $, relecture 0,20 $ ;
fourchette selon que le cache est écrit pour 5 minutes ou 1 heure. Les 13 et 14 décembre ont été
plus calmes (≈ 0,25 M de sortie par jour, contre 1 à 3 M du 8 au 11).

**Travail ajouté depuis le 12 décembre** (≈ 17 600 lignes ajoutées hors pages générées : site
6 100, études 3 700, appli 3 500 surtout en textes et ressources, web 2 000, robot 1 000) :

| Poste | Jours-homme ajoutés |
|---|---|
| Pages de match et d'équipe servies depuis Cloudflare R2, redirections, cache | 3 à 5 |
| Variante Play Store (paquet distinct, télé seule, règles de confidentialité, fiche) | 5 à 8 |
| Animations des pages, nouveau logo, page GitHub | 3 à 5 |
| Études : diffuseurs du monde (191 chaînes), Search Console, trafic, chaîne pirate, AD Sports | 4 à 7 |
| **Total** | **15 à 25** |

**À l'étranger, milieux de fourchette mis à l'échelle** (×1,1, mêmes tarifs qu'au 12 décembre) :
États-Unis ~175 000 à 215 000 $ ; Inde ~72 000 à 83 000 $ ; Viêt Nam ~66 000 à 83 000 $ ;
Ukraine ~83 000 $ ; Brésil ~72 000 $ en direct, ~105 000 $ en agence ; Pologne ~100 000 $ en
direct, ~120 000 $ en agence ; Maroc ~85 000 € en direct, ~100 000 € en agence.

Le reste de l'étude (méthode, tarifs, ce que valent ces chiffres) est inchangé ; les sections
ci-dessous gardent les chiffres du 12 décembre.

---

# Le coût du travail réalisé : état du 12 décembre 2026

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

# Avec des prestataires étrangers : États-Unis, Inde, Viêt Nam (12 décembre 2026)

Demandé par l'utilisateur : « combien aurait coûté ce travail si j'étais passé par des
prestataires étrangers ? imaginons que je passe en direct ou que je demande à une plateforme
d'outsourcing. fais l'exercice avec US, Inde et Vietnam ».

## Base

- Le même travail : 150 à 235 jours, soit ~1 200 à 1 900 heures (milieu : ~1 540 h).
- **Surcoût de coordination à distance** quand on passe en direct avec un indépendant lointain :
  +25 à 40 % d'heures (cahiers des charges écrits, allers-retours, reprises, décalage horaire).
  Une agence l'absorbe en partie (chef de projet, tests inclus) : +15 %.
- **Plateforme** (type Upwork) : frais client de 5 % environ (3 à 8 % selon la formule).

## Tarifs relevés (dollars de l'heure, 2026, sources de marché souvent commerciales)

| | Indépendant en direct | Agence |
|---|---|---|
| États-Unis | 85 à 130 | 100 à 150 |
| Inde | 20 à 45 (senior) | 30 à 55 |
| Viêt Nam | 25 à 50 | 25 à 45 (médiane GoodFirms Android : 37) |

## Résultat (développement, études, UX, coordination ; hors traduction)

| | En direct | Par une plateforme (+5 %) | Par une agence | Milieu de fourchette |
|---|---|---|---|---|
| **France** (rappel) | ~70 000 à 140 000 € | | | ~105 000 € |
| **États-Unis** | 100 000 à 245 000 $ | 107 000 à 257 000 $ | 120 000 à 280 000 $ | ~160 000 à 195 000 $ |
| **Inde** | 31 000 à 110 000 $ | 33 000 à 115 000 $ | 41 000 à 119 000 $ | ~65 000 à 75 000 $ |
| **Viêt Nam** | 39 000 à 122 000 $ | 41 000 à 128 000 $ | 35 000 à 97 000 $ | ~60 000 à 75 000 $ |

Traductions en 13 langues en plus : ~15 000 à 40 000 $ aux États-Unis, ~5 000 à 17 000 $ par
des agences d'Asie.

## Ce que les chiffres ne disent pas

- **L'écart réel Inde ou Viêt Nam contre France est d'environ 30 %, pas de 4 à 5 fois** : les
  tarifs horaires sont 3 à 4 fois plus bas, mais les heures de coordination et de reprise montent,
  et un tel projet exige des profils seniors.
- **Ce projet se prête mal à la sous-traitance lointaine** : les études juridiques et de droits
  (Europe, VPN, règles de YouTube), les choix d'interface sur des TV précises et les décisions
  quotidiennes demandent un échange constant. Le Viêt Nam (6 h d'avance) garde la matinée
  française en commun ; l'Inde (4 h 30) l'après-midi ; les États-Unis (6 à 9 h de retard) la fin
  de journée.
- **La durée** : 7 à 10 mois pour une personne, 2 à 3 mois pour une équipe, au lieu de 8 jours.
- **La propriété du code** : en direct, la cession des droits doit être écrite au contrat ; les
  plateformes et les agences la prévoient en général.

Sources : [Arc, tarifs des indépendants 2026](https://arc.dev/employer-blog/freelance-developers-cost/),
[Index.dev](https://index.dev/blog/freelance-developer-rates),
[Clutch, guide des prix](https://clutch.co/developers/pricing),
[FullStack, guide 2026](https://www.fullstack.com/blog/software-development-price-guide-hourly-rate-comparison),
[Second Talent, Inde](https://www.secondtalent.com/cost-to-hire/india/),
[Debut Infotech, Android en Inde](https://www.debutinfotech.com/blog/how-to-hire-android-developers-in-india),
[Second Talent, Android au Viêt Nam](https://www.secondtalent.com/developer-rate-card/android-developer-vietnam/),
[GoodFirms, agences Android au Viêt Nam](https://www.goodfirms.co/directory/country/app-development/android/vietnam),
[Upwork, tarifs](https://www.upwork.com/pricing).

## Ukraine et Brésil (ajoutés le 12 décembre)

| | Indépendant en direct ($/h) | Agence ($/h) | Surcoût de coordination |
|---|---|---|---|
| Ukraine | 31 à 50 (senior) | 37 à 55 (médiane GoodFirms Android : 37) | +15 à 25 % en direct, +10 % en agence : 1 h d'avance sur Paris, droit européen proche |
| Brésil | 21 à 45 (senior) | 40 à 70 | +25 à 35 % en direct, +15 % en agence : 4 h de retard |

| | En direct | Par une plateforme (+5 %) | Par une agence | Milieu de fourchette |
|---|---|---|---|---|
| **Ukraine** | 43 000 à 118 000 $ | 45 000 à 124 000 $ | 49 000 à 114 000 $ | ~75 000 $ |
| **Brésil** | 32 000 à 114 000 $ | 33 000 à 120 000 $ | 55 000 à 151 000 $ | ~65 000 $ en direct, ~95 000 $ en agence |

- **Ukraine** : même coût que l'Inde ou le Viêt Nam au total, avec le moins de friction (fuseau,
  culture de travail européenne, habitude des clients de l'UE). Risque de continuité : coupures
  de courant, mobilisation ; les agences ont en général des équipes de secours hors du pays.
- **Brésil** : l'indépendant en direct est le moins cher des cinq pays ; les agences sont chères.
  Atout propre à Ralenti : le Brésil est un marché du football, et un Brésilien relirait le
  portugais du Brésil. Les horaires en commun se limitent à l'après-midi français.

Sources : [Second Talent, Ukraine](https://www.secondtalent.com/cost-to-hire/ukraine/),
[Lemon.io, Ukraine](https://lemon.io/rate-calculator/ukraine/),
[GoodFirms, agences Android en Ukraine](https://www.goodfirms.co/directory/country/app-development/android/ukraine),
[Lemon.io, Brésil](https://lemon.io/rate-calculator/brazil/),
[Second Talent, Brésil](https://www.secondtalent.com/cost-to-hire/brazil/),
[DesignRush, agences au Brésil](https://www.designrush.com/agency/software-development/outsourcing/br).

## Pologne et Maroc (ajoutés le 12 décembre)

| | Indépendant en direct | Agence | Surcoût de coordination |
|---|---|---|---|
| Pologne | 40 à 60 $/h (senior, contrat B2B) | 50 à 80 $/h (médiane GoodFirms : 75) | +10 à 20 % en direct, +5 à 10 % en agence : même fuseau, même droit européen |
| Maroc | 250 à 450 €/jour (confirmé à senior, client français) | 300 à 550 €/jour (équipes nearshore) | +10 à 20 % en direct, +10 % en agence : même fuseau, en français |

| | En direct | Par une plateforme (+5 à 10 %) | Par une agence | Milieu de fourchette |
|---|---|---|---|---|
| **Pologne** | 53 000 à 135 000 $ | 55 000 à 150 000 $ | 63 000 à 165 000 $ | ~90 000 $ en direct, ~110 000 $ en agence |
| **Maroc** | 41 000 à 127 000 € | 43 000 à 140 000 € | 50 000 à 142 000 € | ~77 000 € en direct, ~90 000 € en agence |

- **Pologne** : la qualité et la friction la plus faible hors de France, mais le prix s'en
  approche : environ 15 % de moins en direct, presque autant en agence.
- **Maroc** : ~25 % de moins que la France, avec le moins de coordination de tous les pays
  étudiés (français, même fuseau, habitude des clients français). Atout propre à Ralenti : une
  relecture native de l'arabe. Les seniors qui travaillent pour l'international facturent déjà
  500 à 800 € par jour : l'écart se resserre en haut de gamme.

Sources : [Lemon.io, Pologne](https://lemon.io/rate-calculator/poland/),
[Second Talent, Pologne](https://www.secondtalent.com/cost-to-hire/poland/),
[Hauer Power, Pologne](https://www.hauerpower.com/en/insights-posts/cost-of-hiring-polish-developers),
[Jobsquare, freelance au Maroc en 2026](https://www.jobsquare.ma/blog/119/freelance-au-maroc-en-2026-guide-complet-statut-tjm-plateformes-clients/),
[Kolonell, TJM nearshore à Rabat](https://kolonell.com/fr/blog/tjm-equipe-nearshore-developpement-saas-rabat-mad-2026).
