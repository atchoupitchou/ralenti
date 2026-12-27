# Une deuxième version venue de l'étranger, pour les compétitions qui n'en ont qu'une

- **Proposée le :** 2026-12-24, par l'utilisateur (sujet S2)
- **Type :** chaînes
- **Statut :** acceptée

## L'idée

Décision de l'utilisateur, le 24 déc., relayée par l'orchestrateur, mot pour mot : « S2 : la règle
des 2 versions me plait : mais elle doit nous inciter à trouver des diffuseurs à l'étranger qui
diffusent les résumés sur youtube plutôt que de nous empêcher de mettre à jour l'index ».

La règle reste : une page de match demande deux versions. Elle sert maintenant à chercher : pour
chaque compétition qui n'a qu'une version, quels diffuseurs étrangers publient des résumés sur
YouTube ?

## Les compétitions à une seule version

Lu dans le flux public du 24 déc. : part des matchs qui ont deux versions ou plus.

| Compétition | Deux versions | Seule chaîne aujourd'hui | Saison |
|---|---|---|---|
| Betclic Élite | 0/26 | DAZN France | en cours |
| Top 14 | 0/28 | TOP 14 Officiel | en cours |
| Cage Warriors, Oktagon (MMA) | 0/26, 0/10 | l'organisation elle-même | en cours |
| Liga MX | 4/23 | Liga MX, TV Azteca (Mexique) | reprend le 8 janv. |
| V.League 1 | 7/27 | FPT Bóng Đá | en cours |
| PFL (MMA) | 8/26 | les chaînes de la PFL | en cours |
| Liga Profesional (Argentine) | 7/12 | LPF, ESPN Fans | reprend fin janv. |
| Nations Championship | 8/24 | la compétition, Sky Italia | finie, reprend en juillet |
| Ligue Conférence | 14/72 | Stan Sport (Australie) | reprend en février |
| Coupe du Roi | 9/40 | RFEF | en cours |
| Super League (Grèce) | 11/22 | Novasports | en cours |
| Coupe de France | 11/30 | beIN France | en cours |
| Saudi Pro League | 37/40, mais 22 n'ont qu'une chaîne | Thmanyah | en cours |

## Ce que j'ai cherché, ce que j'ai trouvé

Méthode : les 100 à 400 dernières vidéos de 14 chaînes candidates, comparées aux matchs du flux
(mêmes équipes, publiées de la veille à quatre jours après), et une recherche YouTube par ligue
quand je ne connaissais pas de candidate. Quota de la clé d'études : environ 360 unités, soit
environ 1 900 sur la journée (19 %).

| Chaîne | Compétitions | Ce qu'elle publie | Lisible où | Intégrable |
|---|---|---|---|---|
| **Fox Deportes** (1 M d'abonnés, États-Unis) | Liga MX (une partie des clubs et la liguilla), Liga Profesional, Saudi Pro League | « HIGHLIGHTS » ou « RESUMEN », 10 à 15 min, match par match | États-Unis seulement ; certaines vidéos dans 8 à 17 pays d'Amérique latine | oui |
| **TNT Sports Argentina** (1,6 M) | Liga Profesional | « Resumen », 10 à 20 min, match par match ; aussi des directs entiers, à écarter | Argentine ; parfois 9 à 17 pays d'Amérique du Sud | oui |
| Premier Sports (déjà trouvée, branche premier-sports) | Top 14 (environ la moitié), Champions Cup, Coupe du Roi | 5 à 7 min | Royaume-Uni et Irlande | oui |
| ESPN Deportes | Coupe du Roi | déjà suivie par le robot | 11 à 46 pays d'Amérique | oui |
| FloRugby (États-Unis) | Top 14, Champions Cup | Top 14 : seulement des actions de moins de 2 min. Champions Cup : des résumés de 5 min, mais la compétition a déjà 2 à 5 versions | États-Unis | oui |
| TyC Sports | Liga Profesional | des directs entiers et des buts isolés, pas de résumé | — | — |
| Movistar Plus+, DAZN Japon, RugbyPass, Skweek | Top 14, Betclic Élite | rien de match par match | — | — |

**Fox Deportes** donnerait une version aux États-Unis à environ 8 matchs saoudiens sur 22 qui n'en
ont qu'une, et à la Liga MX et à la Liga Profesional. **TNT Sports Argentina** donnerait une version
argentine à presque tous les matchs de la Liga Profesional : 8 sur les 12 de la fin de saison.

**Sans issue pour l'instant :**
- **Betclic Élite :** DAZN a l'exclusivité ; personne d'autre ne publie de résumé.
- **Top 14 :** Premier Sports est la seule piste.
- **V.League 1 et Super League grecque :** la recherche ne montre aucune chaîne officielle de plus,
  seulement des chaînes qui republient sans droits.
- **MMA :** je n'ai pas cherché ; les organisations publient elles-mêmes.

**À revoir à la reprise :**
- Nations Championship en juillet : Sky Sport NZ, Stan Sport, SuperSport ;
- Ligue Conférence en février.

## À savoir avant de décider

- **Le Top 14 et la Betclic Élite n'ont aucune page, même avec deux versions.** Android l'a rappelé
  le 24 déc. : le rugby et le basket ne sont pas dans la liste des compétitions qui ont des pages,
  et aucune source de score n'est branchée pour eux. Une deuxième version ne suffit donc pas. Il
  faut aussi des pages de rugby, avec le score lu sur Wikipédia, et la maquette d'ux. Android le
  propose, en commençant par les deux coupes d'Europe, qui ont déjà plusieurs versions.
- **Android propose aussi de lever la règle** pour le Top 14 et la Betclic Élite. Cela va contre
  la décision du jour, qui garde la règle. C'est à l'utilisateur de trancher.

## Ce que ça coûte

| | Fox Deportes | TNT Sports Argentina |
|---|---|---|
| Quota YouTube | +30 à 40 unités par jour (elle publie environ 27 vidéos par jour, la plupart hors de nos compétitions) | +25 à 35 unités par jour |
| Flux | quelques Ko | quelques Ko |
| R2 | seulement les pages des matchs concernés, en 15 langues ; aucune réécriture complète | pareil |
| Interface | rien de nouveau | rien de nouveau |

Le quota total reste loin du seuil de 6 000 unités par jour.

## Ce que ça touche

- Android : deux `Source` dans `backend/highlights/catalog.py`.
  - Fox Deportes : espagnol, pays US, compétitions `ligamx`, `lpf`, `saudi`. Garder « HIGHLIGHTS »
    et « RESUMEN » de plus de 5 min ; écarter « GOL », les débats et la Liga MX Femenil.
  - TNT Sports Argentina : espagnol, pays AR, `lpf`. Garder « Resumen » ; écarter « EN VIVO »,
    les conférences de presse et les buts isolés.
- Rien avant la reprise : Liga MX le 8 janv., Liga Profesional fin janv.

## Recommandation

Ajouter **Fox Deportes** et **TNT Sports Argentina**, prêts pour la reprise de janvier. Mesurer la
part de matchs à deux versions après la première journée pleine de chaque ligue.

Pour le Top 14, Premier Sports reste la seule piste (en attente du oui de l'utilisateur, Q4). Pour
la Betclic Élite, rien.

## Décision

2026-12-24, l'utilisateur, relayé par l'orchestrateur, mot pour mot : « Q9) oui, groupé avec
premier sports ». Fox Deportes et TNT Sports Argentina sont confiés à android le jour même. Ils
partent dans le même envoi que Premier Sports.

Même jour, Q8 : « oui, et en parallèle, demander à périmètre de trouver d'autres diffuseurs (dans
les pays amateurs de rugby AUS, NZ, AFS, WAL, SCO etc.) ». Étude en cours.
