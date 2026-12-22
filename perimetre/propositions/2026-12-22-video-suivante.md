# La vidéo suivante, proposée en fin de lecture

**Idée de l'utilisateur (22 déc.), relayée par l'orchestrateur (t1z), ses mots :** « je pense
qu'une fonctionnalité de proposition de vidéo suivante serait intéressante à la fin de la vidéo :
sur une présentation sur 2 lignes, match le même jour, match plein de rebondissement (=nombre de
buts, faute de meilleur indicateur) ». Il précise : « ces suggestions s'appliquent […] également
aux autres versions de l'application ».

**Les règles à respecter :**
- une fonction doit valoir pour toutes les vidéos, pas pour une partie (11 déc.) ;
- les sources doivent être gratuites (20 déc.) ;
- tout ajout à l'interface passe par des maquettes d'ux et le choix de l'utilisateur.

**Méthode :** lecture du flux public (`feed.json`, 22 déc.) et de la base `state`, en lecture
seule. Aucun appel à YouTube.

## L'avis en cinq lignes
1. **La ligne « le même jour » est simple :** le flux a déjà la date de chaque match. On prend les
   ligues de l'utilisateur d'abord, la même ligue en tête.
2. **Pour la ligne « rebondissements », on a déjà mieux que le nombre de buts, et gratuitement :**
   - la minute de chaque but pour 576 matchs (sites des organisateurs) ;
   - le score à la mi-temps pour les ligues de football-data.org ;
   - le score par quart-temps en NBA.
   
   On peut donc compter les **retournements** : égalisations, changements de mené, remontées
   après la mi-temps.
3. **Le score ne couvre pas tout :** environ deux matchs sur trois de la dernière semaine.
   EuroLeague, Saudi Pro League, MMA, rugby, Betclic Élite, V.League, Thai League, Pro League
   et GSL n'en ont pas. Pour rester universel, il faut un **indicateur de repli pour tous :
   les vues** de la vidéo, comparées à celles de sa chaîne. Elles sont déjà dans le flux, pour
   100 % des vidéos.
4. **Le risque de spoiler :** une ligne « plein de rebondissements » dit déjà quelque chose du
   match. Un 0-0 n'y apparaît jamais. L'appli a un mode sans spoilers (`spoilerFree`), et cette
   ligne doit s'y plier. C'est une question pour l'utilisateur.
5. **Les limites de l'écran de fin :**
   - il n'existe qu'avec le lecteur de Ralenti. Quand la vidéo part dans l'appli YouTube (ou dans
     SmartTube lancé à part), Ralenti ne voit pas sa fin ;
   - il ne doit rien couvrir du lecteur YouTube (règle de YouTube). Il vient donc après la fin,
     dans notre propre écran.

## 1. Ce que disent nos données
**Les matchs du flux sur les 7 derniers jours : 300.** Ceux qui ont un score gratuit dans la
base (football-data.org, fixturedownload, les organisateurs, Wikipédia, balldontlie) :

| Avec un score | Matchs |
|---|---|
| NBA | 55 / 55 |
| Coupe de France, Copa del Rey, Coppa Italia, Carabao | 52 / 52 (via Wikipédia) |
| Ligue Conférence | 18 / 18 |
| Premier League, LaLiga, Serie A, Bundesliga, Eredivisie | 48 / 48 |
| J1, Süper Lig, Liga Portugal, MLS | 28 / 29 |
| **Total** | **≈ 201 / 300** |

| Sans score aujourd'hui | Matchs |
|---|---|
| EuroLeague, Saudi Pro League, PFL et Oktagon (MMA), Pro League, Betclic Élite, GSL, V.League, Top 14, Thai League, LPF, Liga MX | ≈ 99 |

Dans le flux public, **aucun match n'a de score**. Les scores restent dans la base du robot. Il
faudrait ajouter au flux une note de « rebondissements », sans le score lui-même. Cela coûte
quelques octets par match, ce qui est négligeable au regard du seuil de 2 Mo.

## 2. L'indicateur « rebondissements », selon le sport
Il est calculé par le robot. Il faut une note par match, de 0 à 3 par exemple, et jamais le score.

| Sport | Ce qu'on compte | Source gratuite |
|---|---|---|
| Football | Buts, plus les retournements : égalisations, changements de mené, mené à la mi-temps puis non-perdant | minute des buts (organisateurs), mi-temps (football-data.org), score final (Wikipédia, fixturedownload) |
| Basket (NBA) | Écart final serré, et changements de mené d'un quart-temps à l'autre | quarts-temps (balldontlie) |
| Hockey (NHL), football américain (NFL) | Buts ou points, écart final, prolongation | sources de l'index Amérique du Nord |
| Tennis | Nombre de sets, jeux décisifs | tableau sur Wikipédia |
| MMA, rugby, ligues sans score | **Repli : vues de la vidéo, rapportées à la médiane de sa chaîne au même âge** | déjà dans le flux |

Le nombre de buts seul, comme le propose l'utilisateur, marche pour le football. Mais un 4-0
« plein de buts » n'a pas de rebondissement, alors qu'un 2-2 arraché à la 90ᵉ en a. **Les
retournements sont le meilleur indicateur**, et on les a déjà pour la plupart des matchs de
football.

## 3. Ce qui reste à trancher
1. **Le mode sans spoilers :** dans ce mode, on cache la ligne « rebondissements », ou on la
   remplace par « Les plus regardés » (les vues, qui ne disent rien du score) ?
2. **L'indicateur :** les buts seuls, comme proposé, ou buts et retournements, avec les vues
   comme repli pour les sports sans score ?

## Qui fait quoi, si l'utilisateur est d'accord
- **ux (t1w) :** des maquettes de l'écran de fin, deux lignes. Écran Android TV, /tv, /web et
  téléphone.
- **android (t1q) :** la note « rebondissements » calculée par le robot et ajoutée au flux, et
  l'écran sur Android.
- **web (t17) :** l'écran sur /tv et /web.
- Rien n'est public sans le oui de l'utilisateur.

## Décision de l'utilisateur (22 déc.)
Ses mots :
1. « la ligne rebondissement dit juste que la vidéo suivante sera agréable, ça me convient. »
2. « buts et retournements, sinon les vues. »

Ce que cela veut dire :
- **Le mode sans spoilers :** la ligne « rebondissements » reste affichée, même dans ce mode.
- **L'indicateur :** la note compte les buts et les retournements (égalisations, changements de
  mené, remontées) quand un score gratuit existe. Sinon, elle prend les vues rapportées à la
  médiane de la chaîne.

Les trois questions sont tranchées. Prochaine étape : les maquettes d'ux, puis le choix de
l'utilisateur, puis la construction par android et web.

## Maquettes et confiance (22-23 déc.)
- **Maquettes d'ux :** `ux/maquettes/video-suivante/`. L'utilisateur y a répondu, relayé par ux :
  - pas de marque par carte ;
  - la carte suivante se lance seule au bout de 8 s sur téléphone, comme à la télé.
- **Le titre de la rangée 2 :** l'utilisateur, ses mots : « plutôt que "plein de rebondissements"
  qui est un terme peu usité, je mettrais juste "à ne pas rater" ». Il s'écrit dans les huit
  langues de l'appli.
- **Les scores visibles hors mode sans spoilers :** pas pour l'instant. Ils ne couvrent que deux
  tiers des matchs, et ce serait le seul endroit de l'appli à en montrer. Ce sera une étude à part
  si l'utilisateur la veut.
- **23 déc., l'utilisateur, à « je confie le travail à android et web sur cette base, et on
  publie dès ton bon ? » :** « OUI ».
  - **android (t1q) :** la note de rebondissements calculée par le robot, puis ajoutée au flux
    sans le score ; l'écran sur Android TV et sur téléphone.
  - **web (t17) :** l'écran sur /tv et /web.
  - **Publication :** dès le bon de l'utilisateur, avec le lecteur à deux lignes, après l'essai
    d'ux sur les télés.
