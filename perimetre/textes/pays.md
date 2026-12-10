# Pages `ralenti.app/vpn/pays/` — « Ce qu'on voit depuis ton pays »

Rédigé par périmètre le 10 décembre 2026. Ce contenu sur les VPN est propre à Ralenti : il est
calculé à partir du flux, et personne d'autre ne l'a.

## Ce qu'on génère
- **Une page d'index** `/vpn/pays/` : un tableau des pays, avec la part des matchs visibles et la
  compétition la plus touchée. Trié par part décroissante.
- **Une page par pays** `/vpn/pays/<code>/` (fr, be, ch, ca, us, gb, de, es, it, pt, nl, br, ma,
  sn, ci, jp, th, vn… : les pays de nos langues et de nos ligues, une trentaine) :
  - un tableau par compétition : matchs avec un résumé visible / total, et le meilleur pays
    alternatif (celui qui voit le plus de matchs de cette compétition) ;
  - les chaînes visibles depuis ce pays, et celles qui y sont bloquées.
- Une mise à jour par jour suffit (le workflow du flux, comme `matches.py`).
- La page est dans la langue du pays, avec des liens vers les autres langues.

## Calcul
Un match compte comme « visible » si au moins une de ses vidéos, déjà vérifiée, est visible dans le
pays. C'est la même règle que `availableIn` dans `web/app.js` : `region.allowed` contient le pays,
ou `region.blocked` ne le contient pas, ou il n'y a pas de restriction. On ne compte que les matchs
qui ont une vidéo.

## Exemple, le 10 décembre 2026
| Pays | Matchs visibles | Ligue des champions | Premier League |
|---|---|---|---|
| Brésil | 845 / 1 285 | 42 / 74 | 36 / 40 |
| Canada | 811 / 1 285 | 61 / 74 | 36 / 40 |
| France | 810 / 1 285 | 45 / 74 | 40 / 40 |
| États-Unis | 801 / 1 285 | 72 / 74 | 40 / 40 |
| Italie | 791 / 1 285 | 67 / 74 | 36 / 40 |
| Espagne | 767 / 1 285 | 43 / 74 | 40 / 40 |
| Maroc | 767 / 1 285 | 42 / 74 | 36 / 40 |
| Japon | 761 / 1 285 | 42 / 74 | 36 / 40 |
| Belgique | 757 / 1 285 | 43 / 74 | 36 / 40 |
| Royaume-Uni | 748 / 1 285 | 43 / 74 | 40 / 40 |
| Sénégal, Côte d'Ivoire | 738 / 1 285 | 50 / 74 | 40 / 40 |
| Suisse | 730 / 1 285 | 42 / 74 | 36 / 40 |
| Allemagne | 711 / 1 285 | 43 / 74 | 36 / 40 |

## Textes de la page pays (gabarit)
**Titre :** Résumés de sport visibles depuis {{pays}} — Ralenti (football, basket, rugby)

**Chapeau :** Depuis {{pays}}, {{n_visibles}} des {{n_total}} matchs récents ont au moins un résumé
officiel visible ({{part}} %). Voici, compétition par compétition, ce qui s'ouvre chez toi et ce
qui ne s'ouvre qu'ailleurs.

**Sous le tableau :** Pour les matchs bloqués, Ralenti indique où le résumé est visible. En voyage,
ou avec un VPN réglé sur ce pays, il s'ouvre. [Comment faire sur la TV](/vpn/)

**Pied :** Calculé chaque jour à partir des vidéos officielles que suit Ralenti. Dernière mise à
jour : {{date}}.
