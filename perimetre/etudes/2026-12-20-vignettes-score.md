# Le score sur les vignettes : qui le met, qui ne le met pas (20 déc. 2026)

**Demande :**
- L'idée vient de l'utilisateur, relayée par android : « la vignette contient le score par
  contre, peut-être peut-on étudier les diffuseurs qui mettent des vignettes de score et ceux qui
  ne le font pas ».
- Il me l'a confiée le 20 déc. : « oui, étudie les chaines dont les vignettes publient le score et
  les diffuseurs qui ne le font pas : cela nous permettra de mieux choisir le fournisseur de
  vignette lors de la publication d'un lien de match. »

**Méthode :**
- Les 109 chaînes du flux du 20 déc. au soir. Pour chacune, j'ai regardé à l'œil ses 3 vidéos les
  plus récentes, image publique `i.ytimg.com`, sans clé YouTube.
- « Avec le score » veut dire que la chaîne écrit le score final dans sa vignette de façon
  délibérée.
- « Par hasard » veut dire une image tirée du match, où le bandeau télé montre un score, souvent
  celui du moment.
- Limite : 3 vignettes par chaîne. Une chaîne peut changer d'habitude selon la compétition ou la
  saison, et quelques-unes alternent (Everton, Slavia, TV Azteca).

## Les chaînes

- **Avec le score (44) :** Arsenal, Aston Villa, Atlético de Madrid, Brighton & Hove Albion, Bundesliga, CazéTV, Chelsea FC, Coventry City, DAZN España, ESPN Deportes, ESPN Fans (LatAm), ESPN MX, FC Barcelona, FC Bayern, Fenerbahçe, Fulham, Galatasaray, ge tv, German Football, Hull City, LaLiga, LIGA BBVA MX, Liga Profesional de Fútbol, Liverpool FC, Man City, Manchester United, Newcastle United, Nottingham Forest, PAOK FC, Pro League, RB Leipzig, Real Madrid, SKWEEK, Sky Sport Italia, Sky Sports Football, Sky Sports Premier League, SPORT TV, Sporting CP, Sunderland AFC, The Emirates FA Cup, Thmanyah Sports, Tottenham Hotspur, TrueVisions, Villarreal CF.
- **Sans le score (58) :** AD Sports, AIS PLAY, AS Roma, beIN SPORTS Australia, beIN SPORTS France, beIN SPORTS NZ, beIN SPORTS Türkiye, beIN SPORTS USA, Brentford FC, Cage Warriors, CANAL+ Sport, CANAL+ Sport Afrique, CBS Sports Golazo, Club Brugge, DAZN Football, DAZN France, EFL, ESPN FC, ESPN NL, EuroLeague, Feyenoord, FPT Bóng Đá, FPT Bóng Đá Việt, France tv sport, Investec Champions Cup & EPCR Challenge Cup, J.LEAGUE International, Jリーグ公式ハイライト, L'ÉQUIPE, Ligue 1 McDonald's, LOSC, Magenta Sport GR, Major League Soccer, MLS Español, Monomax Sports, Nations Championship, NBA, NBA Brasil, NBA Extra - beIN SPORTS France, NBC Sports, OKTAGON MMA Deutschland, OKTAGON MMA Global, Panathinaikos FC, PFL Europe, PFL MENA, PFL MMA, Prime Video Sport France, RMC Sport Combat, S Sport, Serie A, Sky Sport DE, SL Benfica, Stan Sport, Thai League, UFC, UFC on Paramount+, UFC op Eurosport, V.League, ΣΠΟΡ FM TV.
- **Par hasard ou parfois (7) :** AEK FC (image brute, bandeau télé), Everton (une sur trois), Novasports (image brute, bandeau télé (score en cours)), RFEF (image brute, score du bandeau télé parfois visible), SK Slavia Praha (une sur trois), TOP 14 (image brute, bandeau télé (score en cours, souvent pas le final)), TV Azteca Deportes (une sur trois (résumé final oui, étendu non)).

**Ce qui ressort :**
- **Le score est surtout une habitude du football et des comptes officiels :**
  - les ligues : LaLiga, Bundesliga, Pro League, Liga MX, LPF ;
  - les coupes : DFB-Pokal, FA Cup ;
  - presque tous les clubs ;
  - les diffuseurs : Sky Sports, Sky Italia, DAZN España, ESPN Amérique latine, TrueVisions,
    CazéTV, ge tv, SPORT TV, Thmanyah, SKWEEK.
- **beIN ne le met nulle part, dans aucun pays.** Ni DAZN France, ni DAZN international, ni
  CANAL+, ni Stan, ni CBS Golazo, ni NBC.
- **Plusieurs ligues officielles ne le mettent pas :** Serie A, Ligue 1, J.League, NBA, EuroLeague,
  EPCR.
- **En MMA, aucune vignette ne porte un résultat.** C'est voulu : on montre un affiche « A vs B ».

## Par compétition (matchs du flux du 20 déc.)

Sur 1 388 matchs :
- 656 (47 %) ont au moins une vignette avec le score ;
- 1 151 (83 %) ont au moins une vignette sans le score.

| Score toujours disponible | Score rare | Jamais de score |
|---|---|---|
| LaLiga, Ligue des champions, Premier League, Serie A, Brasileirão, Saudi Pro League, Pro League, Liga MX, LPF, Pokal, FA Cup, Coupe de la Ligue anglaise | NBA (27 sur 86, par ESPN LatAm et DAZN España), Ligue Europa (29 sur 72), Ligue Conférence (14 sur 72), Ligue 1 (15 sur 37), Super Lig (8 sur 34), Ligue des nations (21 sur 62) | J1, Eredivisie, Thai League, V.League, Coupe de France (beIN, France tv), Betclic Élite, Champions Cup et Challenge Cup de rugby, MLS (2 sur 26), Top 14 (seulement le bandeau télé), tout le MMA |

Le choix inverse, une vignette **sans** score, existe pour presque tous les matchs. Seuls 5
championnats n'en ont pas : Brasileirão, Pro League, Liga MX, LPF et Top 14.

## Ce que fait le site aujourd'hui

- L'image de partage d'une page de match (`og:image`, `docs/site/matches.py`) est la vignette de la
  vidéo mise en avant (`best()`).
- En français, c'est celle qui se lit en France, en français, officielle, le résumé le plus long.
  C'est donc souvent beIN, DAZN France, CANAL+ ou la Ligue 1 : **sans score**.
- Dans les autres langues, c'est la vidéo dans la langue de la page. Le score dépend alors de la
  chaîne, sans que personne l'ait choisi.

## Ce qu'on peut faire (le choix revient à l'utilisateur)

1. **Une étiquette par chaîne** dans le catalogue : la vignette montre-t-elle le score ? Je la tiens
   à jour à chaque nouvelle chaîne, comme pour les autres champs.
2. **Une règle pour l'image de partage**, distincte de la vidéo mise en avant :
   - **A, avec le score :** parmi les vidéos du match, prendre une vignette avec le score, la plus
     grande. Sinon, garder l'image actuelle. Pour 47 % des matchs, le lien partagé dit alors le
     résultat d'un coup d'œil.
   - **B, sans le score :** prendre une vignette sans le score, pour ne rien gâcher à qui n'a pas
     vu le match. C'est possible pour 83 % des matchs.
   - Dans les deux cas, la vidéo qu'on joue ne change pas ; seule l'image change. Le changement est
     dans `matches.py` (android) et ne coûte aucun quota.

## Décision (20 déc. 2026)

- **L'utilisateur choisit l'image sans le score : « Sans le score ».** Il répondait à la question
  « Quelle image veux-tu sur un lien partagé ? Je confie à android, et on publie dès ton bon ? ».
- C'est confié à android le 20 déc. Les étiquettes par chaîne sont dans
  `perimetre/etudes/2026-12-20-vignettes-score.json` : `true` avec le score, `false` sans,
  `null` par hasard.

## Suivi

- **20 déc., android :**
  - c'est construit sur la branche `image-sans-score`, commit 4f8d99ef ;
  - les étiquettes sont recopiées dans `docs/site/thumb_score.json`. Quand j'étiquette une
    nouvelle chaîne, je le dis à android, qui recopie ;
  - essai sur 751 pages : toutes ont une image sans score, et une seule a dû prendre une autre
    vidéo que celle mise en avant ;
  - la mise en ligne se fera de nuit, dès que l'orchestrateur relaie le oui de l'utilisateur.
- **20 déc., l'utilisateur, relayé par l'orchestrateur :** « oui aux deux », pour l'image sans score et pour le changement IndexNow. Android publie de nuit.
- **En ligne le 20 déc.** (main 67ccafd5, cache purgé). Vérifié sur
  `/match/bundesliga/2026-12-20-schalke-gladbach/` : l'image de partage vient d'AIS Play, sans
  score, et la vidéo lue n'a pas changé.
- **Pour chaque nouvelle chaîne :** donner son étiquette à android (t1q), qui la recopie dans
  `docs/site/thumb_score.json`.
