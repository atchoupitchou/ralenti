# Méthode : l'index des matchs d'une compétition

Version 1, 11 décembre 2026. Demande de l'utilisateur : « ce serait utile d'avoir une méthodologie
réplicable pour les compétitions manquantes mais aussi celles qu'on sera amené à ajouter », et
« avoir un index fiable évite de créer des matchs fantômes ».

Elle s'applique à chaque compétition, déjà suivie ou nouvelle. Périmètre la déroule et écrit la
fiche. Android code la source.

## Le principe : pas de match sans fixture
Un **match** n'existe dans Ralenti (flux, appli, pages) que s'il figure dans l'**index** de sa
compétition. Une ligne de l'index contient :
- l'identifiant de l'organisateur ;
- les deux équipes, avec nos clés ;
- le coup d'envoi en UTC ;
- la journée ou le tour ;
- le statut (à venir, joué, reporté) ;
- le score, s'il est disponible.

**Une vidéo ne se rattache à un match que si quatre conditions sont réunies :**
1. ses deux équipes sont celles d'une fixture de l'index ;
2. elle est publiée **après** le coup d'envoi ;
3. elle est publiée **moins de 7 jours** après le coup d'envoi ;
4. elle n'est pas une compilation : « en güzel 10 gol », « top 10 », « all goals vs », « best
   goals », « throwback », « classic »… **À ajouter** (android, 11/12) : la présaison, « pré-temporada »
   (et ses équivalents, « preseason », « pretemporada », « hazırlık maçı »…), qui passe le filtre ;
   le mode index l'écarte, mais pas dans les ligues sans index.

Une vidéo qui ne remplit pas ces conditions n'est pas un résumé de match : elle n'en crée jamais
un.

**Ce qui fait les matchs fantômes aujourd'hui** (exemples du flux du 11 décembre) :
- **Compétitions sans index :** l'appli crée des matchs à partir des titres des vidéos.
  - « Beşiktaş'ın Galatasaray'a Attığı En Güzel 10 Gol », publiée le 26 novembre, est devenue un
    match Beşiktaş – Galatasaray le 26 novembre, en plus du vrai, joué le 3 décembre.
  - « Fenerbahçe'nin Trabzonspor'a Attığı En Güzel 10 Gol », publiée le 10 décembre, est devenue un
    match Fenerbahçe – Trabzonspor, alors que la rencontre n'est pas encore jouée.
- **Les doublons :** des résumés publiés une semaine plus tard (une chaîne anglaise de Süper Lig, le
  14 novembre) ont créé un second Alanyaspor – Trabzonspor et un second Çorum – Fenerbahçe.

Les conditions 2 et 3 les auraient tous écartés.

## Les étapes, pour chaque compétition
1. **Chercher l'index,** dans cet ordre de préférence :
   1. **l'API ou les données de l'organisateur**, sans clé et publiques (comme UEFA, la
      EuroLeague, la MLS, la J.League et la Saudi Pro League déjà branchées dans
      `backend/highlights/schedules.py`) ;
   2. **une API sportive gratuite ou bon marché, avec des conditions claires :**
      - football-data.org, gratuit pour 12 compétitions ; 49 € par mois pour 30 ; 99 € pour 50 ;
      - API-Football, 100 appels par jour gratuits, 19 $ par mois au-delà ;
      - TheSportsDB, gratuit et limité, environ 9 $ par mois ;
   3. **une source ouverte** (openfootball, Wikipédia), seulement pour le calendrier de la
      saison, jamais pour les scores du jour ;
   4. **à écarter :** les API cachées de sites de médias (ESPN, etc.), sans conditions d'usage.
      Leur risque juridique est le même que celui de la lecture des pages de YouTube.
2. **Vérifier la source** sur une journée passée et la prochaine. Une date sans heure peut être
   une date de journée, et non celle du match (leçon de la Süper Lig) :
   - toutes les fixtures sont là, avec des heures justes ;
   - les reports sont signalés ;
   - les scores arrivent en moins de 2 heures ;
   - les noms d'équipes se rattachent à nos clés (les manquants vont dans les alias) ;
   - les conditions d'usage permettent un affichage public non commercial, puis commercial.
3. **Estimer le coût en appels :**
   - une fois par heure en temps normal ;
   - toutes les 15 minutes les jours de match, s'il faut les scores ;
   - le total doit tenir dans l'offre gratuite, ou le coût mensuel est donné.
4. **Écrire la fiche** dans `perimetre/methodes/fiches/<clé>.md`, avec la source, son URL, ses
   conditions, le coût, le résultat de la vérification et le secours.
5. **Confier à android :**
   - la source dans `schedules.py`, ou football-data.org, vers `ext_matches` ;
   - la compétition passe en **mode index** : plus aucun match n'est créé depuis les titres.
6. **Vérifier après une semaine :**
   - zéro match hors index ;
   - le taux de vidéos rattachées ;
   - les vidéos rejetées par les conditions 2 à 4, à relire pour ajuster la liste des
     compilations.
7. **Ouvrir ses pages de match,** une fois la compétition en mode index et vérifiée, **et après
   les maquettes d'ux et le choix de l'utilisateur** (consigne du 11 décembre 2026, ses mots :
   « avant de publier, demande à ux de préparer des maquettes graphiques prenant en compte
   l'inclusion des nouvelles ligues. Cela peut aller du simple ajout à la suite, jusqu'à la refonte
   complète de la page. »). Ux propose comment la compétition entre dans les pages (de l'ajout à la
   suite à la refonte) ; l'utilisateur choisit ; android et web construisent ensuite.
   **Choix du 11 décembre 2026 (relayé par ux) : option B** pour `/match/`, avec des filtres par
   sport, une grille et « Près de chez toi » selon la langue de la page
   (https://claude.ai/artifact/WhYj2TEDmrSSL6vSpGy4QN). Une compétition nouvelle entre dans ce
   cadre ; de nouvelles maquettes seulement si elle ne s'y range pas (un sport sans filtre, par
   exemple).

**Pour une compétition nouvelle,** l'étape 1 fait partie de la proposition d'ajout : pas d'index,
pas de pages de match. L'appli peut quand même montrer les vidéos de la compétition, avec la
garde des conditions 2 à 4 quand un calendrier de journées existe.

## L'état au 11 décembre 2026 (31 compétitions)
| Index | Compétitions |
|---|---|
| **football-data.org** (fixtures, scores) : pages de match en ligne | Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Eredivisie, Liga Portugal, Brasileirão, Ligue des champions |
| **Organisateur, déjà branché** (`schedules.py`), utilisé seulement pour les journées | Ligue Europa, Ligue Conférence, Ligue des nations (UEFA) ; EuroLeague ; MLS ; Saudi Pro League ; J1 |
| **Journées seulement** (fenêtres de dates à la main, `calendars/2026-27.json`) : risque de fantômes | Süper Lig, V.League, Top 14, Champions Cup, Challenge Cup, Six Nations, Nations Championship, Liga MX, Liga Profesional, Thai League, Betclic Élite |
| **Rien** | NBA, Pro League, Super League grecque, Coupe d'ASEAN |

**Avancement :**
- **en ligne le 11 décembre 2026 (main 542be3e) :** suppression des fantômes, mode index des 7
  compétitions de `schedules.py` (690 vidéos sur 692 rattachées), Süper Lig, NBA (456 sur 456) ;
- premier passage : 389 rejets NBA en trop (la source lisait 30 jours, le robot 75), sans effet
  visible ; correctif d0cf223, attend un oui ;
- **point de départ (passage du 11/12, 13 h 45 UTC) :** 31 vidéos rejetées, dont 25 NBA (présaison ou
  WNBA), 2 Saudi, 3 Süper Lig et 1 Ligue Europa ;
- **bilan d'une semaine : vendredi 18 décembre 2026** (matchs hors index, taux de rattachement,
  `index_rejects`, reports manqués en Süper Lig) ;
- pages de match de ces compétitions : dans le cadre de l'option B, après ce bilan.

**L'ordre de travail proposé :**
1. **Passer en mode index les 7 compétitions qui ont déjà une source d'organisateur** (UEFA,
   EuroLeague, MLS, Saudi, J1). Il faut vérifier que ces sources donnent les équipes de chaque
   fixture, et pas seulement les journées. C'est le gain le plus rapide.
2. **Süper Lig,** où les fantômes ont été vus, puis la NBA, la plus grosse.
3. **Les autres, par vagues,** selon la fiche de chacune.
4. **Une question pour l'utilisateur, à poser au moment de la vague 3 :** une API payante unique
   couvrirait d'un coup tout le football restant. API-Football à 19 $ par mois, ou football-data.org
   Standard à 49 € par mois. Il faut alors vérifier que ses 30 compétitions contiennent les nôtres.

## Sources
- API-Football : [prix](https://www.api-football.com/pricing). Le gratuit fait 100 appels par jour,
  mais il reste à vérifier qu'il couvre la saison en cours.
- football-data.org : les offres sont citées par
  [thestatsapi](https://www.thestatsapi.com/blog/football-data-org-free-tier-limits-2026), à
  vérifier sur football-data.org/pricing.
- TheSportsDB : [sportsapis.dev](https://sportsapis.dev/apis/thesportsdb).
