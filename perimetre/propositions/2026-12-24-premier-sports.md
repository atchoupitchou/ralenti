# Proposition : Premier Sports, deuxième source du Top 14 et de la Champions Cup (24 déc. 2026)

- **Statut :** acceptée, confiée à android (t1q) le 24 déc. Rien ne s'écrit avant le 7 janv.
- **Demande :** l'utilisateur, le 24 déc., via l'orchestrateur : « Q2) oui ». Il s'agit d'écrire
  cette proposition, pas encore de la faire.

**[M]** = mesuré, **[H]** = hypothèse.

## Le point de départ

- **Top 14.** La chaîne officielle « TOP 14 - Officiel » publie maintenant un résumé par match,
  lisible partout, et le robot la suit déjà. Les 28 matchs de Top 14 du flux ont donc tous une
  version. Il leur manque une deuxième version.
- **Champions Cup.** Les matchs ont aujourd'hui une seule source.
- **Betclic Élite.** Aucun diffuseur étranger ne publie de résumés sur YouTube : rien à
  proposer ici.

## La chaîne

Premier Sports (`UCTj2CVogkBMbPejYWPh9GmA`) diffuse au Royaume-Uni et en Irlande.

**[M]** Lu avec la clé d'études le 24 déc. (10 unités), sur ses envois du 15 nov. au 22 déc. :

- **245 vidéos, dont 87 résumés de match.** Les titres ont tous la même forme :
  « HIGHLIGHTS | Équipe A score Équipe B | phrase ».
- **Lisibles au Royaume-Uni et en Irlande seulement** : 86 sur 87. Une seule l'est partout.
- **Toutes intégrables.**
- **Durée** : 3 à 9,5 min, 6 min en médiane. Hors football, cela tombe dans « résumé court ».
- **Le reste des vidéos** : interviews et réactions, surtout le rugby irlandais et écossais
  (URC), et des émissions. Le robot les laisse déjà de côté, parce qu'il ne garde que les
  titres en « highlights ».

## Ce qu'elle ajouterait au flux

**[M]** Résumés de Premier Sports rapprochés des matchs du flux du 24 déc., par les noms des
deux équipes et une date à 3 jours près :

| Compétition | Matchs du flux depuis le 15 nov. | Avec un résumé Premier Sports | Dont sans aucune vidéo lisible au Royaume-Uni aujourd'hui |
|---|---|---|---|
| Champions Cup | 12 | **12** | 0 |
| Top 14 | 21 | **11** (environ 4 sur 7 par journée) | 0 |
| LaLiga | 53 | **38** | **14** |
| Coupe du Roi | 17 | 5 | 0 |
| Coupe d'Italie | 5 | **5** | 0 |
| Challenge Cup | 9 | 2 | 0 |
| Serie A | 40 | 1 | 0 |
| LPF (Argentine) | 12 | 1 | 0 |
| Premier League, Nations Championship | 53 | 0 | 0 |

- **Ce qu'on gagne surtout :** une deuxième version pour la Champions Cup, pour environ la
  moitié du Top 14 et pour la Coupe d'Italie. Et, au Royaume-Uni et en Irlande, **une première
  vidéo lisible pour 14 matchs de LaLiga sur 53**, qui n'en avaient aucune.
- **La Serie A n'apparaît presque pas** : Premier Sports n'en publie que de rares résumés. On ne
  l'ajoute pas pour elle.
- **13 résumés ne correspondent à aucun match du flux** : Premiership écossaise (6), Brasileirão
  (2), Supercoupe d'Italie, Bundesliga (1), rugby à XIII, et un match de Top 14 que mon
  rapprochement a raté (Racing 92 - Pau). Le robot ne garde que les ligues qu'on lui donne : il
  ne retiendrait pas l'Écosse. La Premiership écossaise ne fait pas partie de cette proposition.
- **[H]** Mon rapprochement est grossier (noms d'équipes, date). Celui du robot fera mieux ou
  pareil.

## Ce que ça coûte

| | Aujourd'hui | Avec Premier Sports |
|---|---|---|
| Quota YouTube du robot | ≈ 3 000 unités par jour pour 90 chaînes (mesure du 12 déc.), seuil 6 000 | +25 à 35 unités par jour [H], d'après le coût mesuré d'une chaîne ajoutée |
| Taille de `feed.json` | 1,68 Mo [M], seuil 2 Mo, à revoir quand on l'atteint (l'utilisateur, 19 déc.) | +≈ 20 Ko [H] : ≈ 77 versions à 252 octets en moyenne [M], soit +1,2 % |
| Passage du robot | médiane 248 s, au plus 289 s [M], repère 7 min | négligeable [H] : une chaîne de plus à lire |
| Pages | — | ≈ 77 pages de match mises à jour quand leur résumé arrive, puis 10 à 20 par semaine [H]. Aucune page neuve et rien de réécrit en masse. |

- **La date.** Android ne touche à aucune page de match jusqu'au 6 janv., et la facturation
  Cloudflare court du 7 déc. au 6 janv. Rien ne s'écrit donc avant le 7 janv. L'ajout peut
  partir dans l'envoi groupé de janvier ou juste après : son coût en écritures est faible.
- **Pays où c'est lisible :** Royaume-Uni et Irlande seulement. Partout ailleurs, la version
  s'affiche comme les autres vidéos bloquées dans le pays : le pays choisi la masque ou la
  signale, comme aujourd'hui.

## Qui fait quoi, si l'utilisateur dit oui

| Qui | Quoi |
|---|---|
| android (t1q) | Une ligne `Source(...)` dans `catalog.py`, en anglais, pays `GB`, pour `top14`, `championscup`, `challengecup`, `laliga`, `copadelrey` et `coppaitalia`. Un filtre de titre `highlights` (les interviews ressemblent aux résumés). Vérifier le rapprochement sur une journée pleine. |
| web (t17) | Rien : le flux ne change pas de forme. |
| ux (t1w) | Rien de neuf : une version de plus sur des pages qui en ont déjà. |

Pas de nouvel écran ni de nouvelle chaîne de texte.

## Ce qui n'est pas vérifié

- Le coût réel en quota, qu'on lira le premier jour.
- Si Premier Sports garde ses droits de Top 14 et de Champions Cup au-delà de cette saison.
- FloRugby (États-Unis), qui a publié au moins un match de Top 14 : à relever séparément si
  l'utilisateur veut une version américaine.

## Décision

2026-12-24, l'utilisateur, directement, relayé mot pour mot par l'orchestrateur : « Q1) oui »,
en réponse à « je confie Premier Sports à android, et on publie dès ton bon, à partir du
7 janv. ? ».

- Confié à android (t1q) le même jour, par l'orchestrateur, avec périmètre en copie.
- Rien ne s'écrit avant le 7 janv.
- La publication attend le bon de l'utilisateur : il le redonnera au moment de publier.
- À vérifier après la première journée pleine : le rapprochement des matchs, et le coût réel en
  quota.
