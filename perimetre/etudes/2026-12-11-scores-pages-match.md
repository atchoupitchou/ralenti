# Les scores des pages de match, ligue par ligue

11 décembre 2026. Demande d'android : pour ouvrir les pages de match des ligues passées en mode
index, il faut leurs scores ; `ext_matches` a les rencontres sans les scores, sauf la NBA. Chaque
source a été appelée une fois, le 11 décembre, avec l'agent du robot.

## La source du score

| Ligue | Source déjà branchée | Le score y est ? | Champ |
|---|---|---|---|
| Ligue Europa, Ligue Conférence, Ligue des nations | `match.uefa.com/v5/matches` | Oui (188 matchs terminés sur 200 en Ligue Europa) | `score.total.home/away` (`score.regular`, et les tirs au but à part) |
| EuroLeague | `api-live.euroleague.net` | Oui | `local.score`, `road.score`, avec `played` |
| MLS | `stats-api.mlssoccer.com` | Oui | `home_team_goals`, `away_team_goals`, `*_penalty_goals`, `match_status` = `finalWhistle` |
| Saudi Pro League | `en.fantasy.spl.com.sa/api/fixtures/` | Oui | `team_h_score`, `team_a_score`, `finished` |
| J1 | `data.j-league.or.jp` | Oui, dans la même ligne | 7e colonne, « 3-4 » |
| NBA | balldontlie | Oui (déjà lu) | `home_team_score`, `visitor_team_score`, statut Final |
| **Süper Lig** | Wikipédia turc | **En retard** | voir ci-dessous |

**Süper Lig :** sur les 126 matchs passés au 11 décembre, 108 ont un score sur Wikipédia. Les 18
autres sont les journées 13 et 14 (29 novembre et 6 décembre), sans score et sans heure. Wikipédia
a donc environ deux journées de retard. **Source du score proposée : la feuille de match de la
fédération turque,** dont le lien est déjà dans le modèle Wikipédia (`rapor`, `macID`) :
`tff.org/Default.aspx?pageID=29&macID=…`. Vérifié sur Galatasaray–Rizespor (journée 14) : score
3–2, et la date et l'heure exactes (4.12.2026 - 20:00), ce qui corrige aussi la date du dimanche.
- Pas de `robots.txt` (404), donc pas d'interdiction. Une requête par match terminé sans score,
  neuf par journée : rien pour leur serveur.
- La page est en windows-1254 ; les identifiants à lire contiennent `Takim1Skor` et `Takim2Skor`,
  la date et l'heure sont dans le bloc `MacBilgisi`.
- C'est l'organisateur : il passe avant Wikipédia, selon l'ordre de la méthode.

## Une page sans score ?

**Proposition : non.** Une page de match ne s'ouvre qu'avec le score final, comme aujourd'hui pour
les 9 compétitions de football-data.org.
- Toutes les sources ci-dessus donnent le score le soir même, sauf Wikipédia, que la TFF remplace.
- Une page sans score serait une page de moins de valeur pour la recherche (« Galatasaray Rizespor
  score » est ce que les gens tapent), et une seconde forme de page à maquetter.
- Un match à vidéos sans score n'est pas perdu : il reste dans l'appli, et sa page s'ouvre quand le
  score arrive.
- **Garde-fou :** un match terminé depuis plus de 48 heures sans score est signalé dans le
  rapport d'index d'android ; je le regarde au bilan du lundi.

## À faire

- Android : lire le score dans chacune des 7 sources déjà branchées, et la feuille TFF pour la
  Süper Lig.
- Ux : rien de neuf à maquetter si la proposition est retenue (une seule forme de page, l'option B).
- L'utilisateur : dire oui ou non à « pas de page sans score ».
