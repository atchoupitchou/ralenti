# Des chaînes en plus pour les ligues à une seule version

- **Proposée le :** 2026-12-14, par l'utilisateur
- **Type :** chaîne
- **Statut :** acceptée

## L'idée

« je demandais si pour les ligues avec seulement un seul match, notre salut ne passerait pas par
la découverte et l'ajout d'annonceurs additionnels. » Une page de match demande deux versions
(`2026-12-14-pages-match-toutes-competitions.md`). Six ligues n'en ont presque jamais deux.

## Ce qu'on a trouvé

Méthode : recherche publique de YouTube, puis le flux RSS des 15 dernières vidéos longues de chaque
chaîne et la page publique des 2 derniers résumés (`~/.local/share/ralenti/diffuseurs/`). Pas de clé
YouTube. Le 14 décembre 2026.

| Ligue | Chaîne(s) suivie(s) | Candidate | Ce qu'elle publie | Lisible où |
|---|---|---|---|---|
| **MLS** | MLS (en) | **MLS Español** (123 000 abonnés) | « Resumen de Partido » match par match | partout (249 pays), intégrable |
| **Super League (Grèce)** | Magenta Sport GR, ΣΠΟΡ FM, PAOK, AEK | **Novasports** (370 000) | un résumé par match, rythme très élevé (15 vidéos en 0,4 jour) : « Ατρόμητος - Ολυμπιακός: 1-2 (MD 14) » ; mêle Premier League, Eredivisie… | Grèce seulement |
| | | **Panathinaikos** (club) | ses matchs, « Highlights » | partout, intégrable |
| **Liga MX** | Liga MX | **TV Azteca Deportes** (2,7 M) | « Resumen », « Resumen extendido » des matchs qu'Azteca diffuse (une partie des clubs, et la liguilla) | Mexique seulement |
| | | TUDN México (6,2 M), ESPN MX | TUDN a la plupart des clubs, mais ce mois-ci ses résumés sont du Mondial U17 et de la boxe ; ESPN MX surtout l'Europe | Mexique (TUDN), partout ou 17 pays (ESPN MX) |
| **Top 14** | Top 14 (courts) | CANAL+ Rugby (13 500) | un seul résumé pour toute une journée (22 min), pas match par match | 42 pays |
| | | Rugbyrama, Stade Toulousain | rien depuis des mois | |
| **Betclic Élite** | DAZN France | LNB Officiel (50 000) | aucun résumé : DAZN a l'exclusivité | |
| **Nations Championship** | la compétition, Sky Italia | Sky Sport NZ (très actif, partout) | à revoir à la prochaine édition (saison finie le 29 nov.) | |

Les versions réservées à un pays comptent déjà : les pages disent où chaque version se regarde.

Réponse à la question : **oui pour trois ligues**, MLS, Grèce, Liga MX. **Non pour deux**, Betclic
Élite et Top 14 : un seul diffuseur a les droits et publie une vidéo par match, et personne d'autre
ne publie match par match. Pour elles, seule la règle des deux versions peut changer les choses.

Le calendrier : MLS en pause jusqu'à fin février, Liga MX reprend le 8 janvier, la Grèce joue en ce
moment. Coût en quota : une chaîne de plus par ligue, sans commune mesure avec le seuil de 6 000
unités par jour.

## Ce que ça touche

- Android : ajouter les chaînes dans `backend/highlights/catalog.py` (MLS Español en espagnol, pays
  INT ; Novasports en grec, GR ; TV Azteca Deportes en espagnol, MX ; Panathinaikos en grec ou
  anglais, GR), avec leurs filtres de titres. Novasports et Azteca mêlent beaucoup d'autres
  contenus ; le classifieur trie déjà par équipes.
- Pas de nouvelle version de l'appli : le flux change seul. Pas de changement d'interface.

## Recommandation

Ajouter **MLS Español, Novasports et TV Azteca Deportes**, et Panathinaikos en appoint.
Mesurer la part de matchs à deux versions après une journée pleine : la Grèce dès ce week-end,
la Liga MX en janvier.

Garder TUDN México à l'œil pour janvier : si ses résumés de Liga MX reviennent, c'est la meilleure
source pour le Mexique.

Pour la Betclic Élite et le Top 14, la question reste la règle des deux versions.

## Décision

2026-12-14, l'utilisateur, directement : « oui, confie et publie dès ton bon ». Confié à android le jour même : MLS Español, Novasports, TV Azteca Deportes, Panathinaikos. Publication par le flux dès mon bon, après relecture des premiers matchs appariés.
