# Les opérations R2 : ce que c'est, ce qui en consomme, comment rester sous un million (24 déc. 2026)

Les deux demandes de l'utilisateur, le 24 déc., relayées par l'orchestrateur, mot pour mot :
- « demande à périmètre de m'expliquer les opérations de classe A et classe B dans R2. »
- « je suis prêt à payer pour 1 million d'opération en plus (pour passer à 3M) si besoin pour ce
  mois-ci. ce qui m'importe avant tout, c'est d'être frugal en tant normal, et de réussir à rester
  sous un million d'opération chaque mois. »

Sources :
- la page des tarifs de R2, lue le 24 déc. ;
- l'API de Cloudflare, en lecture seule, du 7 au 24 déc. ;
- les mesures d'android (`runs.json`, `r2_sync.py`, `worker.js`), le 24 déc. ;
- la section « Consommation » de l'admin (web), le 24 déc. ;
- celles de forge, du 23 et du 24 déc.

**[M]** = mesuré, **[E]** = estimé, **[N]** = pas regardé.

## 1. Ce que sont les deux classes

R2 est l'espace de stockage de Cloudflare où vivent nos pages de match, d'équipe et de coupe,
l'APK et les fichiers de l'admin. Cloudflare compte chaque opération sur ces fichiers.

| | Ce que c'est | Pour nous | Gratuit par mois | Au-delà |
|---|---|---|---|---|
| **Classe A** | **Écrire** : déposer un fichier, le copier, lister un dossier | Le robot qui dépose une page neuve ou modifiée | 1 million | 4,50 $ par million |
| **Classe B** | **Lire** : ouvrir un fichier, demander s'il existe | Une visite sur une page de match que le cache n'a pas gardée | 10 millions | 0,36 $ par million |
| Gratuit | **Effacer** | Le robot qui retire une page disparue | sans limite | — |

- **Facturation par million entamé.** Avec 1 000 001 écritures, on paie un million entier
  (4,50 $). Avec 2 000 001, on en paie deux (9 $).
- **Le stockage** (1,2 Go sur 10 Go gratuits) est compté à part et ne pose aucun problème.

## 2. Où en est la période (7 déc. au 6 janv.)

| | Mesuré au 24 déc. [M] | Limite gratuite |
|---|---|---|
| Classe A, écritures | **1 549 397**, dont 1 547 159 sur les pages | 1 million : **dépassée le 19 déc.** |
| Classe B, lectures | 435 994 | 10 millions : 4 % |

- **Déjà payé :** 4,50 $, pour le deuxième million entamé (capture de l'utilisateur, 23 déc.).
- **Prochaine tranche :** elle commencerait à 2 000 000. Il reste environ 450 000 écritures
  d'ici là.
- **Fin de période [E] :** depuis la correction de la date « Pays vérifiés » (24 déc. à 10 h 15),
  un passage ordinaire n'envoie que 1 à 16 fichiers, et 300 environ quand un résumé arrive. Il
  reste 13 jours, avec le gel des pages de match d'android jusqu'au 6 janv. À 3 000 à
  6 000 écritures par jour, on finirait **vers 1,6 million**, sous les 2 millions, sans rien
  payer de plus.
- **La projection de l'admin (web) est plus prudente : 1,92 million.** Elle reprend la moyenne des
  trois derniers jours entiers hors réécritures complètes (28 407 par jour), donc des jours d'avant
  la correction. Les deux chiffres restent sous 2 millions, mais celui de l'admin laisse peu de
  marge : **une seule réécriture complète (≈ 40 000) ferait passer le deuxième million**, soit
  4,50 $ de plus. La mesure du 24 déc. entier (android, le 25 au matin) départagera.
- **Même compte des deux côtés :** web lit 1 549 397, au chiffre près.
- **Le « 3M » de l'utilisateur.** Je le comprends comme « jusqu'à 3 millions au total ce mois-ci »,
  soit 9 $ en tout (4,50 $ de plus). S'il voulait dire 2 millions au total, on y est déjà, sans
  dépense supplémentaire. Dans les deux cas, la marge ne devrait pas servir avant le 6 janv.,
  sauf exception décidée par lui.

## 3. Pourquoi on en a tant consommé

Le robot passe toutes les quinze minutes environ. À chaque passage, il :
1. reconstruit les 41 965 pages ;
2. calcule l'empreinte de chacune ;
3. lit la liste des empreintes déjà en ligne (1 lecture) ;
4. **dépose seulement les pages dont l'empreinte a changé** (1 écriture chacune) ;
5. efface les pages disparues (gratuit) ;
6. réécrit la liste des empreintes (1 écriture).

Il ne réécrit donc jamais une page identique. **Une écriture, c'est une page qui a vraiment
changé.**

**Le problème : une page existe en 15 langues, et beaucoup de choses sont écrites dans toutes les
pages à la fois.** Du 20 au 23 déc., android a compté 256 000 écritures [M] :

| Cause | Part | Exemple |
|---|---|---|
| **Réécritures complètes** : un changement commun (gabarit, texte, style) touche les ≈ 38 000 à 42 000 pages | **60 %** | Quatre en quatre jours : le classement, le lien NBA, la police… |
| **Défauts** qui faisaient bouger des milliers de pages pour rien | **25 %** | La date « Pays vérifiés le … », qui changeait à chaque revérification (5 056 pages réécrites d'un coup à minuit) ; le lien de la nuit NBA (7 000 pages chaque matin). **Corrigés tous les deux.** |
| **Le travail utile** : un résumé ou un score arrive, et la page du match, celles de sa ligue et de ses deux équipes changent, en 15 langues (≈ 300 écritures) | **15 %** | |

Le 15 déc., une seule réécriture de toutes les langues a coûté **462 000 écritures** [M], près
de la moitié du mois gratuit en un jour.

## 4. Ce que coûtera un mois ordinaire après l'envoi groupé de janvier

**Envoi groupé de janvier** (android, une seule fois, à partir du 7 janv.) :
- retirer de chaque page le compteur « N v. » des autres matchs de la journée (31 % des pages qui
  bougent en journée) ;
- retirer le numéro de version des textes, aujourd'hui porté par toutes les pages ;
- garder la date « Pays vérifiés » fixe tant que rien ne change (déjà en place).

| | Écritures |
|---|---|
| Un mois ordinaire [E, android] | **100 000 à 180 000** (3 000 à 6 000 par jour selon les matchs), soit 5 à 10 fois moins que le million |
| Le plancher, sans aucun match [M] | ≈ 190 par jour (la liste des empreintes et `thumbs.json`, réécrits à chaque passage), ≈ 5 800 par mois |
| L'envoi groupé lui-même | ≈ 42 000, une fois (avec l'indonésien : ≈ 45 000) |

**La journée entière du 24 déc.**, première après la correction, sera mesurée le 25 au matin par
android. Elle confirmera ou corrigera l'estimation.

## 5. Ce qui restera cher, et le budget pour rester sous un million

Avec un fond de 100 000 à 180 000 par mois, il reste **≈ 800 000 écritures par mois** pour les
changements, soit **environ 18 réécritures complètes**. Ce qui en coûte une :

| Changement | Coût | Après janvier |
|---|---|---|
| Gabarit HTML des pages (mise en page, nouveau bloc) | ≈ 42 000 [M], et ce nombre grandit avec les matchs | toujours tout |
| Texte commun ou feuille de style | ≈ 42 000 aujourd'hui | ≈ 8 fichiers par langue touchée [E, à mesurer] |
| Nouvelle langue | ≈ 42 700 une fois [M, forge], puis +7 % par jour | pareil, sauf piste A ci-dessous |
| Nouvelle ligue | ses pages × 16 langues, plus les index [N] ; tout, si le menu des ligues est dans chaque page | à vérifier avant la prochaine ligue |
| Bascule de saison | [N] ; hypothèse : les pages anciennes ne bougent pas | à mesurer par forge avant l'été |

**Règle simple proposée :** au plus **4 ou 5 réécritures complètes par mois** (≈ 200 000),
groupées. Avec le fond, cela fait 300 000 à 400 000 écritures par mois : une marge large sous le
million, même un mois chargé.

## 6. Comment consommer moins sans rien retirer au lecteur

| Piste | Gain | Effet pour le lecteur | Avis |
|---|---|---|---|
| **Grouper les changements de gabarit et de texte** (déjà la règle d'android jusqu'au 6 janv.) | 60 % de ce qu'on a consommé | aucun ; les nouveautés arrivent par lots | **à garder pour toujours** |
| **L'envoi groupé de janvier** | le fond divisé par 5 à 10 | la date « Pays vérifiés » change de sens ; le compteur « N v. » disparaît | décidé, à partir du 7 janv. |
| **`thumbs.json` dans un ordre stable**, et la liste des empreintes réécrite seulement si elle change | −190 par jour, ≈ −5 800 par mois | aucun | facile, à tout moment, aucune page touchée |
| **A. Liens entre langues (hreflang) dans les plans de site**, plus dans chaque page, et menu des langues dans le script commun | une langue nouvelle ne réécrirait plus les ≈ 40 000 pages | aucun ; Google l'accepte, Bing à vérifier | à étudier avant une 17e langue |
| B. Le bloc « autres matchs de la journée » en un seul fragment par journée | une écriture au lieu d'une par page de la journée | travail du Worker à chaque visite, ou bloc invisible sans JavaScript (une partie des robots ne le lirait plus) | pas avant d'avoir vu janvier |
| Écartée : construire moins de pages par langue | presque rien : une page qui ne change pas ne coûte rien | perte d'entrées Google (le thaï est notre premier pays) | non |
| **Les listes de l'admin** : trois tâches de web lisent le contenu de l'espace admin toutes les 5 min (≈ 860 par jour, ≈ 27 000 par mois, 2,7 % du million) | une seule liste partagée, ou toutes les 15 min : −18 000 à −27 000 par mois | aucun pour le lecteur ; le miroir de l'admin se met à jour moins vite | oui, petit gain sans risque |
| Sans effet sur les écritures : servir les pages sans Worker | aucun en classe A ; joue sur les requêtes Workers | — | sujet à part |

## 7. Les lectures (classe B), pour mémoire

Le Worker cherche d'abord la page dans le cache de Cloudflare, gardé 10 minutes par centre de
données. Sinon il la lit dans R2.

Les visiteurs sont surtout des robots, qui demandent des pages différentes : **presque chaque
requête devient une lecture** [M, android]. Cela fait ≈ 33 500 lectures par jour, ≈ 1 million par
mois, pour 10 millions gratuits. Aucun coût à prévoir tant que le trafic ne décuple pas.

## 8. En résumé

- **Ce mois-ci :** environ 1,6 million à la fin [E]. Rien de plus à payer que les 4,50 $ déjà
  facturés. La marge que l'utilisateur accepte ne devrait pas servir.
- **En temps normal, après le 7 janv. :** 100 000 à 180 000 écritures par mois [E], plus les
  réécritures complètes. On reste sous le million tant qu'on n'en fait pas plus de 4 ou 5 par
  mois, groupées.
- **Pour aller plus loin, sans rien changer pour le lecteur :** `thumbs.json` stable tout de
  suite ; une seule liste pour les trois tâches de l'admin ; les liens entre langues dans les plans de site avant toute nouvelle langue.
- **À suivre :** la mesure de la journée du 24 (android, 25 déc.), et la consommation
  hebdomadaire du lundi (périmètre), avec alerte à 50 % du million.

## Décision de l'utilisateur (24 déc.)

Mot pour mot : « jusqu'à 3M au total : le but n'est pas de se priver d'écrire si on implémente une
nouvelle langue ou une nouvelle compétition, ni de retarder de plusieurs jours si les modifications
sont déjà conséquence. en revanche, faire une réécriture totale pour un changement mineur pourra
attendre une mise à jour hebdo par exemple. »

Ce que j'en retiens :
- **Budget de la période en cours :** jusqu'à 3 millions d'écritures au total, soit 9 $ au plus
  (4,50 $ de plus que ce qui est déjà payé).
- **Une langue ou une compétition prête ne se retarde pas** pour économiser des écritures.
- **Un changement mineur qui réécrit tout attend un envoi groupé**, par exemple une fois par semaine.
- **Le but en temps normal reste inchangé :** être frugal et rester sous un million par mois.
- Cela assouplit le gel d'android jusqu'au 6 janv. pour les ajouts conséquents. Les publications
  attendent toujours le bon de l'utilisateur.

## Première journée entière mesurée (25 déc.)

Mesure d'android, lue dans `runs.json`, du 24 déc. 07:20 au 25 déc. 07:20 UTC [M] :
- **5 069 pages envoyées** en 100 passages, contre 53 399 les 24 heures d'avant.
- Dont **2 679 d'un seul passage** (police grecque des pages de match, voulu). Une journée
  ordinaire fait donc **environ 2 400 écritures**, sous la fourchette estimée (3 000 à 6 000).
- La nuit (22:30 → 07:15 UTC) : 415 pages en 37 passages.

Ce que cela change :
- **Fin de période :** à 2 400 à 6 000 par jour, on finit vers **1,5 à 1,6 million**. La
  projection de 1,6 million tient, celle de 1,92 million de l'admin était trop haute. L'envoi
  groupé (≈ 33 500 pages, plus l'indonésien ≈ 42 700) y ajoute ≈ 80 000, encore loin des 2 millions.
- **Mois ordinaire :** 2 400 par jour donnent ≈ 72 000 écritures par mois, quatorze fois sous le
  million.
