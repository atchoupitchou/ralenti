# Concurrent : DailyGoal (dailygoal.tv)

11 décembre 2026, à la demande de l'utilisateur, qui l'a trouvé en demandant à DeepSeek où voir des
résumés de football. Sources : le site (accueil, une page de match, la page Ligue des champions,
« about », conditions, confidentialité, `robots.txt`, les sitemaps), la fiche App Store (US), et
un échantillon de 8 pages de match récentes dont les vidéos ont été identifiées par l'oEmbed de
YouTube. La fiche Google Play n'a pas pu être lue.

## Qui

- **Éditeur :** Lightcoding, une société civile polonaise de deux associés (« LIGHTCODING PAWEL
  DABROWSKI, TOMASZ POPLAWSKI S. C. ») ; droit polonais dans les conditions. Autre appli : Music
  Tube.
- **Depuis :** appli 1.0.3 le 16 février 2026, 25 versions depuis (1.25 en décembre) ; politique
  de confidentialité du 25 octobre 2025 ; matchs dans le sitemap depuis le 19 janvier 2026.
  Environ dix mois d'avance, à deux.
- « Started as a project between friends ».

## L'offre

| | DailyGoal |
|---|---|
| Sports | Football seulement |
| Compétitions | « 50+ » ; environ 90 liens de ligues (avec doublons), dont les grands championnats, les coupes nationales, Libertadores, Sudamericana, qualifications, et des ligues que nous n'avons pas (Ekstraklasa, Botola, Liga 1 d'Indonésie, K League, A-League, Championship, Iran…) |
| Volume | 21 594 matchs dans le sitemap (janvier à décembre 2026), 13 411 vidéos, des fiches de joueurs (36 000 adresses dans le premier fichier sur trois), environ 11 000 pages fixes (équipes, ligues) |
| Langues du site | 6 : en, es, fr, de, it, ar, avec `hreflang` et sitemaps par langue (environ 108 000 adresses de match traduites) |
| Langue de l'appli | Anglais seulement (App Store) |
| Page de match | Score dans le titre (« VfB Stuttgart 0-1 Lille Highlights — Ueda Goals »), buteurs et minutes, passeurs, résumé de texte généré, statistiques (possession, xG, tirs), compositions, liens vers les matchs récents des deux équipes, une vidéo YouTube intégrée |
| Données | Logos et données d'api-sports.io (API-Football, payante) : classements, buteurs, statistiques, compositions |
| Vidéos | Intégrations YouTube. Échantillon de 8 pages récentes : 4 sans vidéo, 2 de chaînes officielles (MLS, Bundesliga), 3 de chaînes de fans ou de reposts (« Plot Twist Replay », un Short ; « Shūkyū JAPAN » ; « DJ Buhh9 » ; une chaîne iranienne). Pages « Preview & Highlights » avant le match |
| Format | Le but à l'unité (« Every goal as its own 30-60s clip — no long recaps! »), un fil vertical façon Shorts, le but du jour, un classement des plus beaux buts |
| Plateformes | Site, iPhone/iPad/Mac (App Store), Android (Google Play). Pas d'appli TV |
| Compte | Pas de compte sur le site ; équipes favorites et alertes de buts dans l'appli |
| Modèle | Publicité (AdSense sur le site, AdMob dans l'appli, suivi publicitaire déclaré) et Premium (4 achats : 1,99 $, 2,99 $, 19,99 $, 32,99 $ ; « full match history ») |
| Référencement | Données structurées riches : `SportsEvent`, `VideoObject`, `Clip` (un par but, pour les « moments clés » de Google), `BreadcrumbList`, `SportsTeam`. Sitemaps mis à jour toutes les heures. `robots.txt` ouvert aux moteurs et aux robots de réponse IA (ChatGPT, Perplexity, Claude), fermé à l'entraînement |
| Pays | Rien sur la disponibilité par pays, pas de VPN |
| Traction visible | 1 note sur l'App Store américain (5,0). Pas de presse trouvée. Il est cité par DeepSeek, donc il est déjà dans les index |

## Ce qu'il fait mieux que nous

1. **Les stores.** iPhone et Android depuis février. C'est la distribution qui nous manque.
2. **Le volume de pages et leur richesse.** Environ 250 000 adresses, avec des données par match
   (buteurs, statistiques, compositions) que nous n'avons pas. Une page « Stuttgart Lille »
   chez lui répond à plus de requêtes que la nôtre (« buteurs », « composition », « xG »).
3. **Le format court**, adapté au téléphone : un but, 30 secondes.
4. **Le football mondial**, plus large que le nôtre (environ 50 compétitions contre 25 pour nous).
5. **Un modèle de revenus déjà en place** (pub et abonnement).

## Ce que nous faisons et qu'il ne fait pas

1. **La télé.** Android TV, Fire TV, et `/tv` pour Samsung et LG, avec la télécommande. Il n'a
   aucune appli TV. Notre usage de départ (« regarder les résumés sur la télé, sans chercher chaîne
   par chaîne ») n'a pas de concurrent chez lui.
2. **Des sources choisies.** 84 chaînes retenues une à une, officielles ou détentrices des droits.
   Lui prend ce qu'il trouve, y compris des reposts de fans : plus de matchs couverts, mais des
   vidéos qui disparaissent (retraits pour droits d'auteur) et des pages sans vidéo. C'est aussi ce
   qui nous rend présentables à une ligue ou à un store.
3. **Le pays.** Nous savons quelle vidéo est visible où (« visible dans ton pays ») et nous
   proposons une solution quand elle ne l'est pas. Lui n'en dit rien.
4. **La langue des commentaires.** 12 langues de commentaire, choisies par l'utilisateur. Lui en
   montre une vidéo par match, quelle que soit sa langue.
5. **Trois sports.** NBA, EuroLeague, Betclic Élite, Top 14, Champions Cup, Six Nations… Il est
   football seulement.
6. **Le résumé entier,** de 5 à 10 minutes, et plusieurs versions par match.
7. **Gratuit, sans pub, sans compte, sans suivi.**
8. **Des pages sûres.** Pas de page sans vidéo (règle de durée de vie, 404), pas de match fantôme
   (index). Chez lui, la moitié de l'échantillon n'avait pas de vidéo.
9. **Les langues du site :** 14 contre 6. Nous sommes seuls, entre les deux, en portugais
   (Portugal et Brésil), néerlandais, turc, japonais, thaï, vietnamien et grec.

## La différenciation proposée

**Ralenti n'essaie pas d'être DailyGoal en moins bien.** Il est le résumé officiel, sur la télé,
dans ta langue et visible dans ton pays. DailyGoal est le but en 30 secondes sur le téléphone.
Les deux usages ne se recouvrent qu'en partie : lui, c'est le scroll du midi ; nous, c'est le
canapé du dimanche soir.

**Où ne pas le suivre :**
- les statistiques et les compositions (une API payante, un autre métier) ;
- les clips à l'unité et le fil vertical ;
- les reposts de fans pour gonfler la couverture ;
- la publicité, qui contredirait « sans pub ».

**Où se placer :**
1. **La télé d'abord, dans les mots du site et des stores** : « les résumés de foot sur ta
   télé ». C'est le terrain qu'il n'occupe pas. Le jour où Ralenti ouvre un store, ce sera
   Amazon (Fire TV) ou Google TV, où il n'est pas.
2. **Les langues où il n'est pas,** pour les pages de match : portugais du Brésil, turc, japonais,
   thaï, vietnamien, indonésien plus tard. Sur « highlights » en anglais, il a dix mois d'avance et
   dix fois plus de pages ; sur « melhores momentos » ou « maç özeti », la place est libre.
3. **« Officiel » et « visible dans ton pays »** comme promesse visible, dans les pages et le
   site.
4. **Le basket et le rugby**, où il n'existe pas.

**À lui emprunter (sans changer de modèle) :**
- les données structurées `Clip` et `VideoObject` sur nos pages de match, si nos résumés ont des
  moments connus (à vérifier avec android) ;
- les buteurs dans le titre de la page (« Stuttgart 0-1 Lille — but d'Ueda »), quand la source
  les donne : c'est une requête fréquente ;
- le `robots.txt` ouvert aux robots de réponse IA : c'est par DeepSeek que l'utilisateur l'a
  trouvé. Le nôtre est ouvert à tous (`Allow: /`), et `llms.txt` est à jour : rien à faire.

## Ce qui reste à vérifier

- Sa traction réelle : la fiche Google Play n'a pas pu être lue (nombre d'installations).
- Les vidéos bloquées par pays sur ses pages (essai depuis plusieurs pays, comme pour nos
  `geo.ralenti.app`).
- Le contenu de Premium.
