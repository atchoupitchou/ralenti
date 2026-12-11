# Probabilité de réussite, recalculée le 11 décembre 2026

Ce sont des hypothèses éclairées, pas des mesures. Elles reprennent la grille de
`orchestre/JALONS.md` (utilisateurs par jour d'ici décembre 2028), estimée le 9 décembre.

## Ce qui a changé depuis le 9 décembre

| | 9 décembre | 11 décembre |
|---|---|---|
| Compétitions | 31 | 31, dont 17 avec un calendrier officiel (index) et 9 avec des pages de match |
| Langues d'interface | 8 | 14 (avec l'arabe et le RTL) |
| Pages de match | en français seulement, depuis la veille | 14 langues, environ 10 700 adresses suivies par IndexNow |
| Sans installation | /tv en cours | /web et /tv en ligne : un navigateur suffit, TV comprise |
| Stores | aucun | aucun : Android TV seulement en sideload |
| Trafic réel | 10 à 20 visiteurs par jour | 19 à 30 visites par jour (8 au 10 décembre), toutes directes, aucune depuis un moteur |

L'offre est beaucoup plus large ; la distribution n'a pas changé. Le trafic ne le montre pas encore :
Google met des semaines à classer les pages d'un domaine neuf.

## Le raisonnement

**Ce qui monte :**
- **Les pages de match** sont la seule voie d'acquisition qui ne dépend pas d'un store ni d'une
  personne. Une saison des 31 compétitions fait environ 10 000 matchs, soit environ 140 000 pages
  en 14 langues. Si 10 % d'entre elles reçoivent une visite par mois, cela fait environ 470 visites
  par jour : le jalon des 1 000 devient atteignable par la recherche seule, ce qui n'était pas le
  cas avec 9 compétitions en français.
- **Le lecteur web** retire l'installation, le principal frein. Mais peu de gens se servent du
  navigateur de leur TV : il sert surtout au téléphone et à l'ordinateur.
- **L'index** rend les pages fiables (pas de matchs fantômes), ce qui protège le référencement.

**Ce qui pèse :**
- **Aucun store.** Le sideload limite Android TV aux curieux. C'est le plafond principal au-delà de
  1 000.
- **Le risque de « contenu à grande échelle » :** 140 000 pages générées qui renvoient vers
  YouTube, c'est le profil que Google déclasse le plus volontiers. La qualité par page (score,
  date, versions par langue, données structurées) compte plus que leur nombre.
- **Des traductions non relues** dans 13 langues : un frein pour le référencement local.
- **La surface à entretenir :** 31 compétitions, 14 langues et 3 interfaces, pour un seul
  mainteneur aidé d'agents. Le coût caché est la panne non réparée.
- **Le risque juridique ne bouge pas :** règles de l'API YouTube (section III, contournement
  géographique), et un ayant droit qui demanderait le retrait. Il grandit avec l'audience.

## Les probabilités (d'ici décembre 2028)

| Utilisateurs par jour | 9 décembre | 11 décembre | Pourquoi |
|---|---|---|---|
| **100** | ~65 % | **~72 %** | les pages en 14 langues et le lecteur web suffisent presque à eux seuls |
| **1 000** | ~25 % | **~30 %** | atteignable par la recherche sans store, si Google ne déclasse pas les pages |
| **10 000** | ~7 % | **~8 %** | demande toujours un store (Google Play ou Amazon) ; l'offre ne remplace pas la distribution |
| **100 000** | ~1,5 % | **~1,5 %** | inchangé : dépend d'un événement, d'un partenaire ou de la presse |
| **1 000 000** | ~0,2 % | **~0,2 %** | inchangé |

**En une phrase :** l'offre a fait un grand pas, la probabilité un petit, parce que ce qui limite
Ralenti n'est plus ce qu'il fait mais combien de gens le trouvent.

## Ce qui ferait bouger les chiffres

- **Search Console, vers le 10 janvier 2027 :** la part de pages indexées et les premières
  impressions. Plus de 20 % des pages indexées en un mois : remonter les jalons 1 000 et 10 000 de
  quelques points. Moins de 5 % : les baisser.
- **Un store ouvert** (Amazon pour Fire TV, puis Google Play) : le seul levier qui double la
  probabilité des 10 000.
- **Une relecture native** des langues des plus gros marchés (espagnol, portugais du Brésil,
  turc, arabe).
