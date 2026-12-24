# Proposition : l'indonésien, 16e langue de Ralenti (24 déc. 2026)

L'utilisateur, le 24 déc. : « oui, prépare la proposition de l'indonésien, fais mesurer ».
Étude de départ : `etudes/2026-12-24-indonesien-malais.md`.

**[M]** = mesuré, **[S]** = source publique, **[H]** = hypothèse.

## Ce que je propose

1. **L'indonésien (`id`) dans l'appli et sur le site**, en une seule fois, dans l'envoi groupé
   de janvier d'android, après le 6 janv.
2. **Pas de pages VPN en indonésien au début** : le menu y mène aux pages anglaises.
3. **Pas de malais.** La Malaisie cherche la Premier League en anglais, que nous avons déjà.
4. **Pas de nouvelle ligue ni de nouvelle chaîne dans cette étape.** La Super League
   indonésienne fera l'objet d'une proposition à part, si les pages en indonésien prennent.

## Pourquoi

### La demande, mesurée dans Google Trends (24 déc., sujet « Premier League », 12 derniers mois)

| Pays | Part des recherches (moyenne, Trends) | Internautes (ordre de grandeur) | Volume relatif estimé | Ce qu'on cherche (requêtes montantes) |
|---|---|---|---|---|
| **Indonésie** | 28 | ~220 M | **~2,4 × la Thaïlande** | « klasemen liga inggris », « jadwal liga inggris » : en indonésien |
| Thaïlande | 43 | ~60 M | 1 (référence) | en thaï |
| Malaisie | 45 | ~33 M | ~0,6 | « epl 2026/27 », « epl standings » : **en anglais** |
| Viêt Nam | 36 | ~80 M | ~1,1 | en vietnamien |
| France | 6 | ~60 M | ~0,1 | en anglais et en français |

- **[M]** Les parts viennent de Trends, comparées entre elles dans la même requête. Une part,
  c'est la place de la Premier League dans les recherches du pays, pas un nombre de recherches.
- **[H]** Le volume relatif multiplie cette part par le nombre d'internautes, un ordre de grandeur
  connu, non vérifié ici. Il dit seulement que l'Indonésie cherche la Premier League environ deux
  fois et demie plus que la Thaïlande.
- **[M]** La Thaïlande est le premier pays de Ralenti dans Google en décembre : 1 181 impressions
  sur 4 008, presque toutes sur des pages de match en thaï. L'Indonésie, sans pages dans sa langue,
  en a 7. La Malaisie en a 0.
- **[M]** Les Malaisiens cherchent en anglais : une langue malaise n'y ajouterait presque rien.

### Le contenu est déjà lisible là-bas

**[M]** Lu dans `feed.json` le 24 déc. : depuis l'Indonésie, 927 matchs sur 1 352 ont au moins une
vidéo lisible, dont 774 intégrables dans nos pages. C'est autant qu'au Viêt Nam, et presque autant
qu'en France. Le détail :

| Compétition | Matchs avec une vidéo lisible depuis l'Indonésie |
|---|---|
| Premier League | 37 sur 40 |
| NBA | 110 sur 111 |
| LaLiga | 58 sur 103 |
| Ligue des champions | 45 sur 72 |

## Ce que ça demande

| Qui | Quoi |
|---|---|
| android (t1q) | Les textes de l'appli (~1 500 mots) ; les tables des pages de match, d'équipe, de coupe et de MMA (~1 700 mots, dont `match_texts.py`) ; `changelog.json` en 16 langues ; la mise en ligne dans l'envoi groupé de janvier |
| web (t17) | /web et /tv (~300 mots, `strings.web.json`) ; le site (`build.py`, pages légales ~600 mots) ; `LIVE` dans `build.py` ; le renvoi des pages VPN vers l'anglais (`sitebar.VPN_FROM`) |
| ux (t1w) | Vérifier le menu des langues à 16 lignes sur la télé et le téléphone, et la longueur des mots indonésiens dans les boutons |
| forge (omarchy/t11) | La mesure ci-dessous, puis la vérification de la construction avant la mise en ligne |

- **Environ 4 300 mots à traduire, par nous**, sans relecture par un natif, comme le thaï, le
  vietnamien et le chinois traditionnel. On écrit pour l'Indonésie : « cuplikan » ou « highlight »,
  pas le « sorotan » malaisien.
- **Pas de nouvel écran.** Le menu des langues gagne une ligne. Les noms de clubs restent en
  alphabet latin.
- **Le coût qui dure :** chaque texte futur s'écrira en 16 langues.

## Ce que ça coûte chez Cloudflare

| | Aujourd'hui | Avec l'indonésien |
|---|---|---|
| Fichiers du site (sans les pages VPN) [M] | 41 965 | 44 636 (+2 671) |
| Poids du site [M] | 955 Mo | 1 023 Mo (+68 Mo, +7 %) |
| Construction des pages de match, d'équipe et de coupe [M] | 64 à 68 s | 68 à 72 s (+6 %) |
| Passage ordinaire du robot | médiane 248 s, au plus 289 s [M] | ≈ 4 min 20, au plus ≈ 5 min [H], sous les 7 min |
| Premier passage avec la langue | — | ≈ 15 min [H], au-dessus des 7 min, une fois |
| Écritures R2 ce jour-là | — | ≈ 42 700 [M] : toutes les pages existantes changent une fois (hreflang, menu des langues, script commun), plus les 2 670 neuves |
| Écritures par jour ensuite | 3 360 à 17 000 | +7 % environ [H] |
| Requêtes Workers, jour le plus chargé | ~75 600 sur 100 000 | ~81 000 [H] |

**Mesure de forge (24 déc., omarchy, main 3549c3e8, 16e langue factice copiée de l'anglais,
hors réseau).** Aussi touchés : 49 fichiers du site d'installation et 526 des 527 pages VPN, qui
changent alors même si elles restent en anglais. Pas vérifié : une vraie traduction (longueur
des textes), l'appli, le flux, le Worker, les plafonds de GitHub Pages ; le robot complet n'a pas
été lancé (il lui faut le réseau et des clés).

- **La date compte.** Partie seule avant le 7 janv., la langue entamerait le troisième million
  d'écritures de la période (4,50 $). Dans l'envoi groupé de janvier, elle ne coûte que ses
  pages neuves.
- Les pages en « échec ouvert » sont posées depuis le 24 déc. (android). Le refus d'Ahrefs et de
  Semrush attend toujours l'utilisateur ; il compte davantage avec 7 % de pages en plus à lire par
  les robots.

## Les risques

- **[S]** L'Indonésie oblige les services étrangers à s'enregistrer et a déjà bloqué de grands
  sites non enregistrés (2022). **[H]** Un site de notre taille a peu de chances d'être visé ; à
  revoir si l'Indonésie devient un gros pays pour Ralenti.
- **[S]** La règle des développeurs Android vérifiés s'y applique depuis le 30 sept. 2026, mais
  seulement aux installations depuis un magasin : notre APK n'est pas concerné aujourd'hui.
- **[H]** La concurrence sur les recherches en indonésien est forte : Vidio, qui a les droits de
  la Premier League, et beaucoup de sites de résultats. Les recherches montantes portent surtout
  sur le classement et le calendrier, que nos pages montrent aussi.

## Comment on mesurera

- Impressions et clics venus d'Indonésie dans Search Console, à J+14 et J+28 après la mise en
  ligne, comparés à la courbe du thaï.
- Si les pages prennent : proposer la Super League indonésienne (Liga1Match, Indosiar, à vérifier).

## Ce qu'il faut à l'utilisateur

Un seul oui, à partir du 7 janv. pour la mise en ligne (facturation du 7 déc. au 6 janv., gel des pages de match par android jusqu'au 6 janv.) : « je confie l'indonésien à android, web et ux, et on publie dès ton bon, dans
l'envoi groupé de janvier ? »

## Décision

2026-12-24, l'utilisateur, directement : « oui, confie l'indonésien ».

- Confié le même jour à android (t1q), web (t17) et ux (t1w).
- Mise en ligne dans l'envoi groupé de janvier, pas avant le 7 janv. ; elle attend le bon de
  l'utilisateur.
