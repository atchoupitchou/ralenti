# Proposition : la Super League indonésienne (27 déc. 2026)

L'utilisateur, le 27 déc. : « oui, lance cette étude ».
Suite de `propositions/2026-12-24-indonesien.md`, qui gardait la ligue « si les pages prennent ».

**[M]** = mesuré, **[S]** = source publique, **[H]** = hypothèse.

## Ce que je propose

1. **La BRI Super League 2026/27 (ex-Liga 1)**, 18 clubs, saison en cours (17e journée le 26 déc.),
   avec deux chaînes : **Liga1Match** (la chaîne officielle de la ligue) et **Indosiar** (le
   diffuseur télé).
2. **Mode index** sur la page Wikipédia de la saison (grille des résultats et classement), comme
   les 11 compétitions en mode index, croisée avec la chaîne officielle.
3. **Les pages de la ligue sur le modèle de la Thai League**, après le regard d'ux (règle des
   ajouts au site) : pas de nouvelle interface prévue.
4. Défaut : Indonésie. Visible partout ailleurs par le choix des ligues.

## Les chaînes (mesuré le 27 déc., 200 dernières vidéos de chaque chaîne)

| Chaîne | Abonnés | Résumés de la ligue | Durée | Intégrables | Zones |
|---|---|---|---|---|---|
| Liga1Match (officielle) | 926 k | 84 du 18 nov. au 26 déc., environ toute la journée, publiés le soir même | ~3 min | 84/84 | monde entier |
| Indosiar (télé, groupe Emtek) | 35,8 M | 16 du 15 au 26 déc., les matchs qu'elle diffuse | ~2 min 45 | 16/16 | monde entier |
| Persija Jakarta (club) | 1,36 M | 13, ses matchs seulement | ~3 min | 13/13 | monde entier |
| Vidio Sports (Emtek) | 305 k | aucun ; ses résumés de Premier League sont bloqués hors d'Indonésie et non intégrables | | | |

- **[M]** Titres simples à lire : « A vs B | Highlight | Pekan 17 » (Liga1Match),
  « A vs B - Highlights | BRI Super League 2026/27 » (Indosiar). Les noms varient
  (« PERSIB » / « Persib Bandung », « PSIM Jogja » / « PSIM Yogyakarta ») : des alias à prévoir.
- **[M]** Deux versions pour une partie des matchs (Liga1Match + Indosiar), sans blocage par pays :
  la règle des deux versions est tenue sans chercher de diffuseur étranger.
- Je ne propose pas la chaîne de Persija ni celles des autres clubs : elles ne couvrent qu'un club.

## Ce que ça coûte

| | Avant | Après (estimé) | Seuil |
|---|---|---|---|
| Quota YouTube du crawler | ~1 100–3 000/jour | +50 à +70/jour (2 chaînes) [H] | 6 000 |
| feed.json | 1,77 Mo | ~1,80 Mo (la Thai League pèse 22 Ko pour 26 matchs) [H] | 2 Mo, « on avisera » |
| Pages de matchs | | ~150 matchs par saison et par langue [H] | |

- Étude faite avec la clé d'études : 541 unités le 27 déc., loin des 50 %.

## Pourquoi

- **[S]** La ligue au public le plus fervent d'Asie du Sud-Est (Persib, Persija, Arema) ; niveau
  sportif proche de la V.League, sous la Thai League, que Ralenti a déjà toutes les deux.
- **[M]** Google ne connaît encore aucune page `/id/` (inspection du 27 déc.) : une ligue
  nationale donne aux pages indonésiennes des recherches que personne ne sert en vidéo intégrée
  (« highlight persib », « klasemen liga 1 »).

## Qui fait quoi, si l'utilisateur dit oui

| Agent | Travail |
|---|---|
| android (t1q) | Ligue `idsl` (nom à choisir), 2 sources, 18 clubs avec codes et alias, mode index sur Wikipédia, pages de matchs, `changelog.json` |
| ux (t1w) | Regard sur les pages de la ligue (modèle Thai League), puis bon de publication si l'utilisateur le lui délègue |
| web (t17) | Le nombre de compétitions et la ligue dans les textes du site, si besoin |

## Ce qui reste à vérifier

- Les noms des 18 clubs et leurs alias, sur la page Wikipédia et dans les titres.
- La trêve : la saison s'arrête-t-elle autour de la Coupe d'Asie du Sud-Est ? À lire sur Wikipédia.
