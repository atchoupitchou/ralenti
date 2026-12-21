# Estimation du coût de développement de Ralenti, 10 décembre 2026 (0.19.0)

Même exercice que le 6 décembre (0.5.3, ~40 000 €) et le 9 décembre (0.11.0, fait par web,
~110 000 € HT au forfait). Même grille : un développeur senior Android, web et Python, en
freelance en France, 500 à 600 € HT par jour.

## Mesures (dépôt, branche main)
| | 9 déc. (0.11.0) | 10 déc. (0.19.0) |
|---|---|---|
| Kotlin | 5 800 | 6 770 |
| Crawler Python (tests compris) | 3 100 | 4 280 |
| Site, pages de match, guide VPN (générateurs et textes) | 2 100 | 7 980 |
| Appli web (`/tv`, `/web`) | 2 600 | 4 350 |
| Textes de l'interface (Android et web) | 2 500 | 5 140 |
| Workers Cloudflare | — | 210 |
| **Total** | **~16 000** | **~28 700** |
| Versions publiques | 0.11 | 0.19 (8 versions de plus) |
| Langues de l'interface | 8 (9 sur le web) | 14, dont l'arabe de droite à gauche |
| Commits sur main | ~260 | 841 (579 le 10 décembre) |

## Ajouté depuis le 9 décembre (jours-homme)
| Poste | Jours |
|---|---|
| Android : nouvel accueil (piste A, 8 rangées), filtre pays « Mon pays / Partout », panneau Langue, arabe et RTL | 15 – 22 |
| Web : `/web` pour ordinateur, séparation `/tv`, mêmes refontes, RTL | 15 – 22 |
| Six langues de plus (nl, tr, el, ja, ar…), intégration et polices | 6 – 9 |
| Crawler : J1, Pro League, Super League, données de match | 6 – 10 |
| Site : ~720 pages de match avec données structurées, table de 152 stades vérifiés, barre de site, guide VPN et page technique en 14 langues, `/ar/`, IndexNow, `llms.txt`, redirections | 12 – 18 |
| Recherche produit (magasins et OS TV, Vega, juridique, communauté, visibilité IA) | 8 – 12 |
| Revues UX | 5 – 8 |
| 8 versions : canal de test, essais sur appareils, publication | 6 – 10 |
| **Ajouté** | **75 – 110** |
| **Total du projet** | **215 – 320 jours, soit 10 à 15 mois à temps plein** |

Contrôle : les lignes ont été multipliées par 1,8. Le total du 9 décembre multiplié par 1,8 donne
250 à 380 jours. Le haut de ce contrôle est gonflé par les textes traduits, qui coûtent moins cher
que du code.

## Prix
| Formule | HT |
|---|---|
| Freelance en régie | 110 000 – 190 000 € |
| Freelance au forfait | 150 000 – 210 000 € |
| Agence | 280 000 – 400 000 € |

**Le plus réaliste : environ 165 000 € HT au forfait.**

**À ajouter :**
- la traduction professionnelle de 14 langues : 8 000 à 12 000 € ;
- la maintenance : 6 à 8 jours par mois, soit 3 500 à 5 000 € par mois, sur six surfaces (Android,
  `/tv`, `/web`, site et pages de match, crawler, 14 langues).

## Part d'associé
- **Slicing Pie :** le développeur apporterait 165 000 € × 2, soit 330 000 points. L'utilisateur,
  avec 30 à 40 jours de direction produit estimés, apporterait 70 000 à 80 000 points. Cela donne
  environ 81 % contre 19 %.
- **Ce qu'il demanderait vraiment :**
  - A, associé à plein temps : 40 à 50 %, avec vesting ;
  - B, formule mixte : environ 70 000 € plus 15 à 20 % ;
  - C, il livre puis s'en va : 20 à 30 %.
- **Inchangé :** la valeur tient de moins en moins au code et de plus en plus aux décisions :
  magasins, VPN, audience.
