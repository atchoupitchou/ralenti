# Un calendrier gratuit pour les 13 compétitions en mode titres

22 déc. 2026. Décision de l'utilisateur (22 déc., à l'orchestrateur, mot pour mot) : « oui pour
trouver une ou plusieurs sources de calendrier gratuites pour TOUTES les compétitions sans
calendriers (s'applique également aux compétitions à venir) + oui pour le relevé mensuel (mesurer
impact si le relevé est hebdomadaire) ».

Sources relevées le 22 déc. sans compte, sans clé, sans quota YouTube. Sources gratuites seulement.

## En bref
- **12 des 13 compétitions ont au moins une source gratuite et permise : Wikipédia.** La 13e, la
  Coupe d'Asie du Sud-Est, ne rejoue qu'en 2028.
- **Une idée simple couvre 6 championnats : le tableau des résultats de Wikipédia.** Dans un
  championnat où chaque équipe reçoit chacune des autres une fois, une case remplie (« A reçoit B :
  2-1 ») suffit à dire que le match a eu lieu, même sans date. Une vidéo dont la case est vide est
  un fantôme.
- **Le rugby a de meilleures sources que le reste** : Wikipédia en français et en anglais donne
  chaque match avec sa date et son heure.
- **L'API d'ESPN couvrirait presque tout, mais ses conditions interdisent les robots** (« robot,
  spider, script »). Je ne la propose pas.
- **Les 4 fantômes du Nations Championship peuvent être retirés tout de suite** : Wikipédia liste
  les 42 matchs de l'édition 2026, tous joués.

## Par compétition, dans l'ordre proposé

| # | Compétition | Source 1 (permise) | Source 2 | Ce qui manque |
|---|---|---|---|---|
| 1 | Nations Championship | en.wikipedia « 2026 Nations Championship » et ses deux sous-pages (date, heure, score des 42 matchs) | fr.wikipedia « Championnat des nations 2026 » (42 matchs, heure de Paris) | rien ; pas d'édition en 2027 (Coupe du monde) |
| 2 | Top 14 | fr.wikipedia : chaque journée avec ses 7 matchs et ses scores, dates de la journée (pas l'heure) | TheSportsDB, clé publique de test : date, heure, journée (conditions floues, limite de débit sévère) | l'heure exacte si TheSportsDB n'est pas retenu |
| 3 | Champions Cup | fr.wikipedia « Champions Cup 2026-2027 » : 63 matchs, date et heure de Paris | en.wikipedia « … pool stage » : 48 matchs de poule | — |
| 4 | Challenge Cup | fr.wikipedia « Challenge Cup 2026-2027 » : 51 matchs | en.wikipedia « … pool stage » : 36 matchs de poule | — |
| 5 | Six Nations 2027 | en.wikipedia « 2027 Six Nations Championship » : 15 matchs datés | fixturedownload.com (« usage personnel et non commercial ») | la page française n'existe pas encore |
| 6 | V.League 1 | vi.wikipedia : 182 matchs, date, heure, score, lien vers le rapport de la VPF | en.wikipedia : tableau des résultats | — |
| 7 | Thai League 1 | API publique de la Thai League (celle du site officiel, sans connexion) : 240 matchs, date, heure, journée | en.wikipedia : tableau des résultats | conditions de l'API non écrites : même cas que l'UEFA, gardée en usage raisonnable |
| 8 | Liga MX (Clausura 2027) | es.wikipedia « Torneo Clausura 2027 (México) » : 153 matchs, date et heure | — (le site de la Liga MX n'a rien de lisible) | une seule source ; la Liguilla s'ajoute au tirage |
| 9 | Pro League (Belgique) | en, fr et nl.wikipedia : tableau des résultats | — (proleague.be interdit son API) | les play-offs (pas de tableau croisé) |
| 10 | Super League (Grèce) | en et el.wikipedia : tableau des résultats | — (slgr.gr bloque nos robots) | les play-offs |
| 11 | Betclic Élite | en.wikipedia : tableau des résultats (99 cases sur 240) | — (l'API de la LNB demande une autorisation) | les play-offs ; mise à jour de Wikipédia plus lente |
| 12 | Liga Profesional (Argentine) | es.wikipedia « Campeonato de Primera División 2027 » | — | le calendrier 2027 n'est pas encore publié ; à revoir mi-janvier |
| 13 | Coupe d'Asie du Sud-Est | en.wikipedia, page de l'édition | — | prochaine édition en 2028 |

**Ce qui reste fermé :** les sites de la LNR, de la Ligue de rugby, de World Rugby, des Six Nations,
de la Pro League, de la Super League grecque, d'ESPN et de la LNB interdisent la lecture
automatique ou demandent une clé. L'API de World Rugby couvrirait les 5 compétitions de rugby :
on pourrait lui écrire pour demander un accord, mais l'envoi demande le oui de l'utilisateur.

## Règle proposée
- **Une source avec dates et heures** (rugby, V.League, Thai League, Liga MX) : même mode index que
  les ligues de football ; une vidéo entre si un match du calendrier lui correspond.
- **Un tableau des résultats seul** (Pro League, Grèce, Betclic Élite) : une vidéo entre si sa case
  est remplie, ou si elle est vide mais que le match est à venir dans les 3 jours suivant sa
  publication (Wikipédia se met à jour avec retard). Les play-offs restent en mode titres.
- **Une seule source** : le match entre, marqué « source unique » dans l'admin, comme les coupes.
- **Toute compétition ajoutée à l'avenir** dit, dans sa proposition, quelle source gratuite lui sert
  de calendrier (étape ajoutée à `perimetre/AJOUTS.md`, « Une compétition »).

## Relevé mensuel ou hebdomadaire
Ce que coûte un relevé, mesuré sur celui du 22 déc. : environ 15 minutes d'agent, autour de 2 $ de
jetons, 0 unité de quota (tout se lit dans la base du robot).

| | Mensuel | Hebdomadaire |
|---|---|---|
| Relevés par mois | 1 | 4 à 5 |
| Coût par mois | ~2 $ | ~8 à 10 $ |
| Délai moyen avant de voir un fantôme | ~15 jours (30 au pire) | ~3 jours (7 au pire) |

**Ce qu'aurait changé l'hebdomadaire :** les fantômes du Nations Championship (vidéos des 14 au
17 nov.) ont été vus le 20 déc., 33 à 36 jours plus tard ; un relevé hebdomadaire les aurait vus
vers le 21 nov. Depuis le passage au mode index (20 déc.), aucun fantôme dans les 25 compétitions
concernées : les vidéos écartées l'ont toutes été à juste titre.

**Recommandation :** mensuel, plus un relevé une semaine après chaque nouvelle compétition ou
chaîne. Les nouvelles chaînes sont le vrai risque : les chaînes de Taïwan ont apporté 24 des 27
vidéos écartées de la semaine. Le relevé hebdomadaire ne vaudrait que tant qu'il reste des
compétitions en mode titres.

## Ce que je propose de confier à android (t1q)
Dans cet ordre, une compétition à la fois, chaque étape mesurée par un relevé :
1. le rugby (Nations Championship 2026 d'abord, ce qui retire ses 4 fantômes ; puis Top 14,
   Champions Cup, Challenge Cup, Six Nations) ;
2. V.League, Thai League, Liga MX ;
3. les tableaux des résultats : Pro League, Grèce, Betclic Élite ;
4. Argentine (dès que le calendrier 2027 paraît) et Coupe d'Asie du Sud-Est (2028).

Interface : rien ne change à l'écran ; l'admin gagne les 12 compétitions dans sa page index.
Ce qui touche au flux passe en ligne avec le oui de l'utilisateur, comme d'habitude.

## Pas vérifié
- les conditions de TheSportsDB, de fixturedownload et de l'API de la Thai League ne sont pas
  écrites clairement ;
- à quelle vitesse les pages Wikipédia de Grèce, de Belgique et de Betclic Élite sont mises à jour
  après un match (relevé : 99 à 122 cases remplies, cohérent avec la mi-saison) ;
- le décalage horaire à appliquer aux pages anglaises (heure locale du stade).

## Décision (22 déc. 2026)
L'utilisateur, dans l'admin, à l'orchestrateur : « Mise en place du mode index pour toutes les
compétitions en cours. » ; à la formule « C'est ma décision : oui, android fait le rugby puis les
autres dans cet ordre, publication dès mon bon » : « C'est ma décision. » Travail confié à android
(t1q) par l'orchestrateur ; la publication attend son bon. Relevé mensuel, plus un relevé une
semaine après chaque nouvelle compétition ou chaîne.

## Avancement (android, branche `calendriers`, pas publié)
| Étape | Commit | Compétitions | Sources | Effet simulé sur le flux |
|---|---|---|---|---|
| 1 | 515bc3fe | Nations Championship 2026 | en + fr.wikipedia, 42/42 identiques | 28 → 24 matchs (4 fantômes retirés) |
| 2 | c91faffb | Top 14, Champions Cup, Challenge Cup, Six Nations 2027 | fr.wikipedia (coupes croisées avec en) ; Top 14 et Six Nations source unique | aucun match perdu ; heures de coup d'envoi ajoutées |
| 3 | a4f9a38b | V.League, Thai League, Liga MX | vi.wikipedia ; API du site de la Thai League ; es.wikipedia | aucun changement de matchs ; heures ajoutées |

Désaccords tranchés par périmètre avec la page d'epcrugby.com (lue une fois à la main, 22 déc.) :
Saracens–Lions le 10 janv. 2027 (la page française a raison) ; Bayonne–Zebre, année mal tapée
côté anglais. Au-delà du dernier match daté d'une liste, une vidéo refait son match par le titre
au lieu d'être écartée. Reste : Pro League, Grèce, Betclic Élite (tableaux des résultats), Argentine.

## Étape 4 : les tableaux des résultats ne suffisent pas (22 déc. au soir)
Android a mesuré la règle « case vide après 3 jours = fantôme » : elle retirerait 53 matchs sur
197 (Pro League 21/63, Grèce 10/64, Betclic Élite 22/70), dont de vrais matchs. Les tableaux
retardent : sur la page anglaise de la Pro League, mise à jour le 20 déc., le classement compte
135 matchs joués et le tableau 121 cases. La règle proposée plus haut est abandonnée.

Remplaçant trouvé par périmètre : **openfootball** (GitHub, CC0, domaine public).
- **Grèce :** `openfootball/europe/greece/2026-27_gr1.txt`, 182 matchs datés avec l'heure ; deux
  exemples d'android vérifiés (Panathinaikos–AEK 1er nov., PAOK–Volos 6 déc.). Mis à jour le
  1er oct. : dates des journées suivantes telles que publiées alors. Proposé en mode index.
- **Belgique :** `openfootball/belgium/2026-27/be1.txt`, les 34 journées et toutes les affiches,
  mais dates seulement pour les journées 1 à 7. Index « par affiche » possible, pas par date.
- **Betclic Élite :** aucune source datée gratuite et permise. Reste en mode titres.

### Étape 4 construite (android, 38427a8d, branche calendriers, pas publiée)
- **Grèce en mode index** (openfootball) : jour seul, ±1 jour, pas d'heure affichée. Match
  reporté : une vidéo hors de tout jour prend le dernier match de son affiche resté sans vidéo
  (Atromitos–AEK, joué le 16 déc. au lieu du 16 oct.) ; règle aussi pour le Top 14. Simulé :
  71 → 69 matchs, les 2 retirés sont des matchs de coupe rangés en championnat ; 110 vidéos sur
  112 gardées, aucune vraie perdue.
- **Restent en mode titres :** Pro League (l'index « par affiche » n'est pas construit : sans
  date il ne retirerait presque rien), Betclic Élite, Argentine (calendrier 2027 mi-janvier),
  Coupe d'Asie du Sud-Est (2028).
- **Bilan :** 9 compétitions en index. Ensemble simulé : 6 matchs en moins (4 doublons du Nations
  Championship, 2 matchs de coupe grecs), aucune vidéo réelle écartée. Pas vu : un passage du
  robot avec ce code, Liga MX et Six Nations en conditions réelles (janvier, février).
- **Suite périmètre :** relevé une semaine après la mise en ligne des quatre commits.

### Betclic Élite : décision de l'utilisateur (22 déc. 2026, en direct à android)
Mot pour mot : « Rien ne s'oppose à consulter le site et récupérer les résultats depuis un agent
et un navigateur chrome ». Vérifié par android : les conditions de lnb.fr n'ont pas de clause sur
la lecture automatique ; robots.txt autorise tout sauf /api/ et /admin. Android construit
l'index à partir de la page calendrier, lue une fois par jour dans un navigateur, sans appeler
/api/ ; les matchs sont gardés au fil des jours et, hors de la période connue, le robot se rabat
sur les titres. Source unique. Le constat « aucune source permise » plus haut est dépassé pour la
Betclic Élite : il ne valait que pour l'API. Pas publié, attend le bon de l'utilisateur.
Construite (android, c113def1) : page calendrier lnb.fr lue une fois par jour dans Chrome,
~30 matchs gardés au fil des jours, repli sur les titres avant le 13 déc. et après le dernier match
connu, nouvel essai une heure après un échec. Simulé : 77 → 77 matchs, aucune vidéo écartée, dix
heures de coup d'envoi ajoutées, un côté domicile corrigé (Bourg – Strasbourg). Pas vu : le Chrome
des machines GitHub (s'il manque, la compétition reste en mode titres). **Dix compétitions en
index** ; restent en titres la Pro League, l'Argentine (mi-janvier) et la Coupe d'Asie du Sud-Est.
Date de la décision LNB corrigée en 22 déc. dans le code (0a9b5fb8) ; le message de c113def1
garde « 23 Dec ». **Six commits** attendent le bon : 515bc3fe, c91faffb, a4f9a38b, 38427a8d,
c113def1, 0a9b5fb8.

### Pro League belge : source datée trouvée (22 déc. 2026, question de l'utilisateur)
Question de l'utilisateur, mot pour mot : « il faut ajouter le championnat belge non ? ».
- **proleague.be, sans navigateur :** `/jpl-kalender` liste la journée en cours ; chaque page de
  match (`/wedstrijden/…`) porte les matchs de la journée avec jour, heure UTC, état et score, et
  les 5 derniers matchs de chaque club. Deux lectures par jour, matchs gardés au fil des jours.
- **Conditions :** robots.txt interdit `/api/`, `/preview/`, `/_next/`, pas le reste. Pas de
  conditions d'utilisation, seulement une politique de confidentialité et une politique de cookies ;
  « All rights reserved » en pied de page.
- **Écartés :** la page rendue dans un navigateur, qui appelle `/api/` ; rbfa.be, qui refuse les
  robots ; Wikipédia fr et nl, qui n'ont que des tableaux sans dates.
- **Supposé :** la page passe à la journée suivante après la journée jouée. Attend l'avis de
  l'utilisateur.
Construite (android, bed7fc46 et 710a8080) : simulation de forge sur la base réelle, 54 matchs lus
(journées 11 à 16), 72 → 72 matchs, 144 → 144 vidéos, 45 coups d'envoi ajoutés ; les journées 1
à 10 restent faites par les titres. Flux publié inchangé (1,70 Mo, +945 octets avant tri). L'index
ne retire rien aujourd'hui, il protège à partir de maintenant. Pas vu : le passage de la page à la
journée 17 après les 26 et 27 déc. ; périmètre le regarde le 28 déc. **Onze compétitions en
index** ; restent en titres l'Argentine (mi-janvier) et la Coupe d'Asie du Sud-Est (2028). Huit
commits attendent le bon de l'utilisateur.

## En ligne (22 déc. 2026)
- Bon de l'utilisateur, en direct à android : « tu as mon bon. » main = 710a8080 puis 862f54bb.
  Passage du robot réussi : 8 min, quota 0, flux 1,69 Mo.
- Vu dans le flux : Nations Championship 24 matchs (les 4 doublons partis), Top 14 28/28,
  Champions Cup 24/24, Challenge Cup 18/18, V.League 27/27, Thai League 25/25, Pro League 36/36,
  Grèce 27/28 avec coup d'envoi.
- **Écart :** sur la machine de GitHub, la lecture de lnb.fr a rendu 0 match. La Betclic Élite
  reste en mode titres, rien de cassé. Correctif 862f54bb : navigateur à l'heure de Paris, journal
  de ce que la page rend.
- Pas vu : Six Nations et Liga MX (janvier, février).
- Relevé à une semaine : 29 déc. ; journée 17 de la Pro League vérifiée le 28 déc.
- **Betclic Élite, cause :** lnb.fr répond « 403 Forbidden » aux machines de GitHub (passage
  51165508920) et se lit depuis la maison. Le robot ne demande plus la page (e62484db) et la ligue
  reste en mode titres. Lire la page depuis debian-vitry contournerait ce refus : android a posé la
  question à l'utilisateur. Avis de périmètre : non ; garder le mode titres, et demander à la LNB un
  accès ou un fichier si l'on y tient.
- **Betclic Élite, suite (22 déc. au soir, c18619a6) :** la page est lue par forge sur omarchy,
  puis le fichier `backend/highlights/lnb_games.json` est poussé depuis debian-vitry (cron 6 h 10).
  Le robot de GitHub lit ce fichier : 40 matchs, journées 11 à 17. La page ne dessine pas toujours
  les mêmes matchs (30 à 40) ; un match déjà connu reste donc dans le fichier. Mot de l'utilisateur
  demandé à android. Pas vu : le robot lisant le fichier, les déclenchements du matin.
- **Décision de l'utilisateur (22 déc. 2026, en direct à orchestre, relayée mot pour mot) :**
  « je suis pas en centre de données. on va demander à forge d'aller récupérer les résultats de
  matchs le lendemain sur chrome. tu as déjà la liste des matchs passés et du calendrier. on reste
  en mode index ». Seule omarchy (forge) lit lnb.fr, une fois par jour. debian-vitry prend la page
  chez forge et pousse le fichier. L'avis contraire de périmètre est dépassé.
- **Recul réparé (7a610c20) :** pendant deux passages, le flux n'a montré que 10 matchs de Betclic
  Élite sur 31. Le flux gardait les 4 dernières journées, et les matchs qui n'ont pas de numéro de
  journée n'étaient plus comptés. Betclic Élite et Pro League comptent désormais par semaines.
  Contrôle de périmètre sur le flux en ligne (22 déc. au soir) : Nations Championship 24, Top 14 28,
  Champions Cup 24, Challenge Cup 18, V.League 27, Thai League 25, Pro League 36, Grèce 28 (27 avec
  coup d'envoi), Betclic Élite 31 (10 avec coup d'envoi), Liga MX 23. Mêmes chiffres qu'android,
  aucun autre recul.
- **Décision de l'utilisateur (22 déc. 2026, en direct à android) :** « dans ce cas, on rapatrie le
  script de la lnb vers debian-vitry. il sera exécuté en local. » Le script de 6 h 10 de
  debian-vitry lit lui-même lnb.fr dans son Chrome, une fois par jour, et pousse le fichier. Le
  minuteur de forge est désactivé. Premier passage local : 23 déc.
