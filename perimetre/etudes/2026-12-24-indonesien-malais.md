# Indonésien ou malais : demande, contenu, coût (24 déc. 2026)

Question de l'utilisateur : « l'impact éventuel de l'indonésien ou du malaisien sur le site ?
demande potentielle, implémentation de la langue ».

**[M]** = mesuré, **[S]** = source publique, **[H]** = hypothèse.

## En bref

- **L'indonésien vaut la peine, le malais pas maintenant.** L'Indonésie est un marché du football
  et de YouTube environ huit fois plus grand que la Malaisie. Un Malaisien lit l'indonésien, et
  beaucoup lisent aussi l'anglais ou le chinois.
- **Le contenu est déjà là.** Depuis l'Indonésie et la Malaisie, 69 % des matchs du flux ont au
  moins une vidéo lisible, autant qu'au Viêt Nam et presque autant qu'en France. La Premier League
  y est lisible pour 37 matchs sur 40.
- **Le meilleur indice de demande, c'est le thaï.** La Thaïlande est le premier pays de Ralenti
  dans Google en décembre : 1 181 impressions sur 4 008, presque toutes sur des pages de match en
  thaï, pour des recherches de résumés de Premier League. L'Indonésie, sans pages dans sa langue,
  n'en a que 7.
- **Le coût Cloudflare impose la date.** Ajouter une langue réécrit toutes les pages, environ
  45 000 écritures. Cela doit partir avec l'envoi groupé de janvier d'android, après le 6 janv.,
  et non avant.

## 1. La demande

| | Indonésie | Malaisie | Thaïlande (comparaison) |
|---|---|---|---|
| Population | ~280 M | ~34 M | ~70 M |
| Langue | indonésien, langue de presque tous | malais ; l'anglais et le chinois sont très lus | thaï |
| Football à la télé | Premier League très suivie (droits : Vidio) ; Super League locale | Premier League (Astro) ; Malaysia Super League | Premier League très suivie |
| Impressions Google pour Ralenti, 1er au 23 déc. | **7** (pages en anglais, espagnol, italien) | **0** | **1 181** (929 sur des pages en thaï) |
| Visites dans l'admin depuis le début | 0 (5 appareils qui lisent le flux) | 0 | 21 |

Sources : population [S], ordres de grandeur connus ; Search Console et admin [M].

- **[M]** En Thaïlande, les recherches qui amènent Ralenti sont des résumés de Premier League en
  thaï, par exemple « ไฮไลท์ฟุตบอลพรีเมียร์ลีก » (219 impressions). Elles tombent sur des pages de
  match, pas sur des pages d'équipe (860 impressions contre 71).
- **[H]** L'Indonésie cherche la même chose dans sa langue : « highlight liga inggris »,
  « cuplikan gol ». Avec quatre fois la population de la Thaïlande et une passion comparable, des
  pages en indonésien pourraient amener autant d'impressions, ou plus.
- **[H]** Mais la concurrence y est plus forte : Vidio, qui a les droits de la Premier League, et
  de nombreux sites de résultats écrivent en indonésien. Le premier mois est imprévisible ; le
  thaï donne la forme de la courbe, pas sa hauteur.
- **[H]** La Malaisie : peu de recherches à attendre en malais. Les fans y cherchent souvent en
  anglais, que nous avons déjà. Si Search Console montre un jour des impressions malaisiennes, on
  y reviendra.

## 2. Ce qu'un visiteur pourrait regarder

Lu dans `feed.json` le 24 déc. [M] : pour chaque match, y a-t-il au moins une vidéo dont la zone
autorisée comprend le pays ?

| Pays | Matchs avec une vidéo lisible | Dont intégrable dans nos pages | Premier League | C1 | LaLiga | NBA |
|---|---|---|---|---|---|---|
| **Indonésie** | 927 / 1 352 (69 %) | 774 | 37/40 | 45/72 | 58/103 | 110/111 |
| **Malaisie** | 927 / 1 352 (69 %) | 774 | 37/40 | 45/72 | 58/103 | 110/111 |
| Viêt Nam | 933 | 788 | 40/40 | 45/72 | 58/103 | 110/111 |
| Thaïlande | 1 035 | 973 | 40/40 | 70/72 | 101/103 | 110/111 |
| France | 974 | 816 | 40/40 | 48/72 | 99/103 | 35/111 |

- **[M]** L'Indonésie et la Malaisie sont aussi bien servies que le Viêt Nam, déjà dans le site.
  La NBA y est presque entière. LaLiga et la C1 n'y sont lisibles qu'à moitié, comme au Viêt Nam.
- Ce qui avait écarté l'Indonésie le 8 déc. (`PERIMETRE.md`) était une **source** : Vidio Sports,
  ses extraits d'une minute et ses vidéos non intégrables. Cela reste vrai, mais la question
  d'aujourd'hui est la **langue**, et les autres chaînes couvrent déjà le pays.
- **Une ligue locale, plus tard et à part :** la Super League indonésienne passe partout (Liga1Match,
  Indosiar), comme la Malaysia Super League (Astro Arena, intégrable) (`diffuseurs/monde.md`). La
  règle « une ligue apporte sa langue » marche aussi dans l'autre sens : la Super League serait la
  suite logique de l'indonésien, avec sa propre fiche de budget.

## 3. Ce qu'il faut traduire

Mots de la version anglaise, comptés sur origin/main le 24 déc. [M], arrondis :

| Partie | Mots |
|---|---|
| Appli (Android TV) | ~1 500 |
| /web et /tv | ~300, plus l'accueil du site (`build.py`) |
| Pages de match, d'équipe, de coupe, de MMA | ~1 700 (dont ~1 000 dans `match_texts.py`) |
| Pages légales | ~600 |
| Pages VPN | ~2 800 |

- **Je propose de ne pas traduire les pages VPN au début.** Leurs liens mèneraient aux pages
  anglaises (`sitebar.VPN_FROM`), comme pour d'autres langues. En Indonésie, la Premier League est
  déjà lisible sans VPN pour 37 matchs sur 40, et l'État y bloque des sites [S] : mieux vaut ne
  pas mettre en avant les VPN dans la langue du pays.
- **Total sans les pages VPN : environ 4 300 mots**, traduits par nous. Comme pour le thaï, le
  vietnamien et le chinois traditionnel, il n'y aura pas de relecture par un natif tant qu'on n'en
  a pas trouvé un.
- **La règle « une langue = l'appli + le site »** (proposition du chinois traditionnel) : la
  16e langue s'ajoute à chaque texte futur, dans l'appli, le site et le journal des versions.
  C'est le vrai coût durable : chaque nouvelle phrase s'écrit en 16 langues.
- **L'interface ne change pas.** Le menu des langues gagne une ligne ; rien d'autre n'apparaît.
  Les noms de clubs restent en alphabet latin, ce qui ne pose aucun problème en indonésien.
- **Malais et indonésien ne sont pas interchangeables** sur le vocabulaire du sport : « résumé »
  se dit souvent « sorotan » en Malaisie et « cuplikan » ou « highlight » en Indonésie. On écrit
  pour l'Indonésie.

## 4. Ce que cela coûte chez Cloudflare

Chiffres de l'étude du 23 déc. (`2026-12-23-audience-cloudflare.md`) [M], extrapolés [H] :

| | Aujourd'hui (15 langues) | Avec l'indonésien |
|---|---|---|
| Pages du site | 41 965 | ~44 800 (+2 800) |
| Écritures R2 à la mise en ligne | — | **~45 000** : chaque page cite toutes ses langues (`hreflang`), donc toutes sont réécrites |
| Écritures R2 ordinaires par jour | 3 360 à 17 000 | +7 % environ |
| Stockage R2 | 923 Mo | ~985 Mo (sur 10 Go gratuits) |
| Requêtes Workers, jour le plus chargé | ~75 600 sur 100 000 | ~81 000 [H] : les robots lisent proportionnellement plus de pages |
| Durée du passage du robot | repère des 7 min | +7 % de la partie pages [H] |

- **45 000 écritures entameraient le troisième million de la période en cours** (4,50 $). Il faut
  donc attendre le 7 janv. et partir dans l'envoi groupé d'android. Ce dernier réécrit déjà toutes
  les pages, donc l'indonésien n'y ajouterait que ses 2 800 pages neuves.
- **Mieux encore après le chantier d'android** qui retire le numéro de version des textes des
  pages : une correction de texte indonésien ne réécrirait alors plus que les pages indonésiennes.
- **La marge des Workers se resserre.** À 81 000 requêtes les jours chargés, la règle d'android
  sur l'« échec ouvert » des routes, et le refus d'Ahrefs et de Semrush, deviennent plus urgents.
  Les deux attendent toujours le oui de l'utilisateur.

## 5. Les risques

- **[S] L'enregistrement des services numériques en Indonésie.** L'Indonésie oblige les services
  étrangers qui y servent du public à s'enregistrer, et elle a déjà bloqué de grands sites non
  enregistrés (2022). **[H]** Un site de notre taille a peu de chances d'être visé, mais c'est
  possible si l'audience devient forte. À regarder seulement si l'Indonésie décolle.
- **[S] La règle Android des développeurs vérifiés** est en vigueur en Indonésie depuis le
  30 sept. 2026, mais seulement pour les installations depuis un magasin. Notre APK installé à la
  main n'est pas concerné aujourd'hui ; il le sera partout en 2027 (`2026-12-12-play-store-risque.md`).
- **[H] La concurrence de Vidio** sur les recherches de Premier League en indonésien.

## 6. Recommandation

1. **L'indonésien (`id`), site et appli ensemble**, dans l'envoi groupé de janvier, après le
   6 janv. : environ 4 300 mots, pages VPN en anglais au début.
2. **Le malais, non pour l'instant.** On le reconsidère si Search Console montre des recherches
   malaisiennes, en anglais ou en malais.
3. **La Super League indonésienne, ensuite**, comme proposition à part avec sa fiche de budget,
   si les pages en indonésien prennent dans Google.
4. **Mesurer** comme pour le thaï : impressions de l'Indonésie dans Search Console à J+14 et J+28.

Ce qui reste à vérifier avant une proposition : les volumes de recherche dans Google Trends (dans
le Chrome de l'utilisateur, comme pour le chinois), le statut officiel de Liga1Match, et le coût
exact d'une langue de plus sur la durée du passage du robot (forge peut le mesurer).
