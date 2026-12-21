# Le chinois traditionnel (繁體中文), pour Hong Kong et Taïwan

- **Proposée le :** 2026-12-19, par l'utilisateur
- **Type :** langue d'interface, et chaînes
- **Statut :** acceptée (20 déc.), confiée à android, web et ux

## L'idée
L'utilisateur, le 19 déc. :
- « que penses-tu de traduire le site en mandarin : cela servira au moins à HK et Taiwan comme me
  l'a justement indiqué mon ami vivant à Dongguan » ;
- puis : « ok lance l'étude, chinois traditionnel d'abord. » ;
- puis : « nom des clubs en latin ».

Le chinois simplifié viendra plus tard s'il sert (Singapour, Malaisie, diaspora). La Chine
continentale n'est pas visée : YouTube y est bloqué, et nos pages VPN y seraient un risque juridique.

## Ce qu'on a trouvé (19 déc.)

### L'audience déjà là
- **Aucune.** Search Console du 1er au 19 déc. : 0 impression à Taïwan et à Hong Kong, sur 1 537
  au total.
- **Cloudflare :** un seul visiteur de Taïwan, le 14 déc. Il est arrivé par Instagram et a vu
  une quinzaine de pages.
- **Les 20 visites « Chine » des 18 et 19 déc. ne sont pas des personnes** :
  - une page chacune, toujours depuis m.baidu.com ;
  - des pages en néerlandais, thaï, arabe, turc, portugais… ;
  - des matchs obscurs (Alverca–Moreirense, championnat saoudien).

  C'est le robot de Baidu, qui exécute les pages.

### Ce que cherchent Taïwan et Hong Kong (Google Trends, 12 mois)
- **Taïwan :**
  - la NBA domine de loin, la MLB suit, puis le baseball taïwanais (中職) ;
  - le football est presque absent : 英超 (Premier League) et 歐冠 (Ligue des champions) sont
    au ras du sol.
- **Hong Kong :**
  - la NBA d'abord ;
  - la Premier League (英超) ensuite, à peu près au tiers ;
  - le reste presque nul.
- « NBA 精華 », « 英超 精華 » (精華 = les meilleurs moments) : volume trop faible pour Trends. On
  cherche les résumés sur YouTube, pas sur Google. Le levier, ce sont nos pages de match en chinois,
  comme pour le japonais.

### Ce que le flux offre déjà sur place
Part des matchs du flux qui ont au moins une vidéo visible, flux du 19 déc. :

| Pays | Tout | Premier League | LaLiga | Serie A | Ligue 1 | Ligue des ch. | **NBA** |
|---|---|---|---|---|---|---|---|
| Hong Kong | 60 % | 27/33 | 52/97 | 31/32 | 36/38 | 45/73 | 31/84 |
| Taïwan | 58 % | 27/33 | 52/97 | 31/32 | 36/38 | 45/73 | **4/84** |
| France, pour comparer | 68 % | 30/33 | 90/97 | 32/32 | 37/38 | 48/73 | 36/84 |

- **À Taïwan, la NBA, le sport le plus cherché, est presque vide** : la chaîne de la NBA y est
  bloquée, parce que 緯來 a les droits.
- **LaLiga** n'a qu'un match sur deux, à Hong Kong comme à Taïwan.

### Les diffuseurs locaux sur YouTube
Relevé avec l'API sur les 50 à 200 dernières vidéos de chaque chaîne :

| Chaîne | Abonnés | Ce qu'elle publie | Pays | Lecteur |
|---|---|---|---|---|
| **緯來體育台** (Videoland Sports), UC3P83RUWwKbZ4bkhNti4ZuQ | 873 000 | NBA : « 全場賽事精華 », un résumé de match, 16 en 5 jours (les matchs qu'elle diffuse) ; UFC ; TPBL (basket taïwanais), partout ; émissions NBA | NBA et UFC : TW seul | intégré |
| **DAZN Taiwan**, UCUQvHq78zYlM5Da79heC4Gw | 143 000 | LaLiga : « Game Highlights » de 5 min, toute la journée (53 en 4 semaines) ; NFL ; clips de basket et de volley taïwanais | LaLiga : TW seul | intégré |
| 愛爾達體育家族 (ELTA Sports), UCCQvP4hsRW9emj0meGk15jg | 1,1 M | brèves de 1 à 2 min (Bundesliga, NBA, basket lycéen), pas de vrais résumés | TW seul | intégré |
| Now Sports (Hong Kong), UCIlbaShsSFZNJtrEG1gwj0g | 53 000 | aucun résumé de Premier League ; des résumés de 3 min pour la Coupe du monde 2026, sinon des émissions | HK | intégré |
| CPBL 中華職棒, UCDt9GAqyRzc2e5BNxPrwZrw | 526 000 | baseball taïwanais : un résumé par match, 10 à 17 min (en ce moment la ligue d'hiver asiatique) | partout | intégré |

- **Hong Kong n'a pas de diffuseur utile sur YouTube.** Now TV garde la Premier League pour son
  offre payante jusqu'en 2028. Hong Kong vivra des chaînes internationales du catalogue, déjà
  visibles à 60 %.
- **Taïwan en a deux**, qui comblent exactement nos deux trous :
  - 緯來 pour la NBA ;
  - DAZN Taiwan pour LaLiga.

  Ces vidéos sont commentées en mandarin : elles serviront aussi la préférence « résumés en premier
  dans ».

### Ce qu'il y a à traduire
Mots de la version anglaise, comptés dans le dépôt :
- **appli :** 316 chaînes de texte, environ 1 200 mots ;
- **/web et /tv :** environ 300 mots, plus les textes de l'accueil du site (`build.py`) ;
- **pages de match, d'équipe, de coupe, de MMA, actualités :** environ 1 700 mots ;
- **pages légales :** environ 600 mots ;
- **pages VPN :** environ 2 800 mots.

  À Hong Kong et Taïwan, YouTube n'est pas bloqué. Je propose de **ne pas traduire les pages
  VPN** au début, et de renvoyer vers la version anglaise.
- **les noms de clubs restent en lettres latines** (décision de l'utilisateur), ce qui supprime le
  plus gros piège : Hong Kong, Taïwan et la Chine continentale transcrivent chacun à leur façon.

Total sans les pages VPN : environ 4 000 mots, traduits par nous, puis relus par un natif.
- **Taïwan et Hong Kong ont quelques mots différents.** On écrit pour Taïwan, le plus grand
  public : 23 millions d'habitants contre 7,5. Un Hongkongais le lit sans gêne.
- **Codes :**
  - Android : `values-b+zh+Hant` ;
  - site : `zh-Hant`, avec un `hreflang` qui couvre zh-TW et zh-HK.
- **Relecture :** un natif de Taïwan ou de Hong Kong. L'ami de Dongguan écrit sans doute en
  simplifié, mais il peut relire le sens.

## Ce que ça touche
D'après `AJOUTS.md`, « Une langue » et « Une chaîne » :
1. **android (t1q)** :
   - l'appli dans une 15e langue (elle en a déjà 14) ;
   - `match_texts.py` et les autres tables des pages de match (15e langue) ;
   - au catalogue : `videoland` (UC3P83RUWwKbZ4bkhNti4ZuQ, NBA et UFC, TW) et `dazntw`
     (UCUQvHq78zYlM5Da79heC4Gw, LaLiga, TW), qui doivent reconnaître les titres chinois et les
     noms d'équipes en caractères chinois ;
   - deux chaînes, environ 50 unités de quota par jour.
2. **web (t17)** : /web, /tv et le site d'installation en zh-Hant.
3. **ux (t1w)** :
   - vérifier la typographie chinoise (police, coupure des lignes, cartes) sur l'Android TV et sur
     /web ;
   - avant la mise en ligne, et non après.
4. Version : un chiffre du milieu, puisque c'est une langue.

**Pas maintenant :**
- le basket taïwanais (TPBL) et le baseball taïwanais (CPBL) : de nouvelles ligues, qui demandent
  des maquettes ux ; à revoir avec l'étude Amérique du Nord, la MLB comprise ;
- ELTA et Now Sports.

## Recommandation
**Oui, en deux temps :**
1. Les pages de match en chinois traditionnel, et les deux chaînes taïwanaises au catalogue.
   - Les pages sont le seul moyen d'être trouvé : à Taïwan, la NBA en chinois n'existe chez nous
     qu'avec 緯來.
   - Mesure : impressions Search Console à Taïwan et à Hong Kong, 4 à 6 semaines après la mise en
     ligne.
2. L'appli et /web en chinois, dans la même version si android a la place, sinon juste après.
   La règle « une langue = l'appli + le site » vaut toujours : les deux temps ne doivent pas être
   séparés de plus d'une version.

Le chinois simplifié ensuite, par conversion automatique du traditionnel plus une relecture, si
Singapour ou la Malaisie apparaissent dans Search Console.

## Décision
20 déc. 2026, via t1z : « oui, lance le chinois traditionnel et l'intégration des chaines
taiwanaises des competitions qu'on couvre déjà, l'appli et /web suivront dans la foulée ».
- Les chaînes 緯來 (NBA, UFC) et DAZN Taiwan (LaLiga) entrent ; TPBL, CPBL, ELTA et Now Sports
  restent hors.
- Ce oui vaut confier et intégrer sur le canal de test. La mise en ligne publique aura sa propre
  question, posée par android, avec l'avis d'ux et la relecture d'un natif.
- Le détail est dans `AJOUTS.md`, à « Cas en cours : le chinois traditionnel ».
