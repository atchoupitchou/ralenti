# Être open source et gagner de l'argent avec Ralenti : les risques

15 décembre 2026, demandé par l'utilisateur : « évalue mon risque à être open source et gagner de
l'argent sur ralenti ». Hypothèses éclairées, pas un avis juridique. Le revenu envisagé est
l'affiliation VPN sur le site (`2026-12-14-objectifs-audience-revenus.md`). Le code est sous licence
MIT.

## En bref

L'open source en lui-même ne pose presque aucun risque. **Ce qui change avec l'argent, c'est le
regard qu'on porte sur ce que Ralenti fait déjà** : aider à contourner les blocages par pays, et
réutiliser les données d'autres sites. Tant que Ralenti ne gagne rien, c'est un projet de fan ;
dès qu'il gagne de l'argent grâce au VPN, c'est un acteur commercial qui pousse au contournement.

## Les risques, un par un

| Risque | Vient de | Probabilité d'ici fin 2028 (piste B) | Gravité | Ce qui le réduit |
|---|---|---|---|---|
| **1. YouTube coupe la clé d'API** (règles III.I, contournement géographique) | VPN + argent | ~3 % à 1 000 visites par jour, ~10 à 15 % à 10 000 (inchangé depuis le 12 déc.) ; l'argent l'augmente un peu, car il montre une intention | forte : plus de robot, mais le lecteur intégré et les flux RSS restent | garder le VPN sur des pages à part, jamais dans le lecteur ; ne pas demander de hausse de quota |
| **2. Un ayant droit se plaint** (DAZN, Canal+, beIN) | VPN + argent | ~5 % à 1 000 par jour, ~20 % à 10 000 | moyenne : mise en demeure, retrait des pages VPN | ne montrer que des vidéos officielles (déjà fait), retirer le VPN au premier courrier (décision du 10 déc.) |
| **3. Les conditions des sources de données** | argent | **probable sans action**, mais rarement poursuivi | faible à moyenne : coupure d'une source | voir plus bas |
| **4. Une copie (fork) qui gagne à notre place** | open source | ~10 % qu'un fork visible apparaisse | faible | le nom et le domaine ne sont pas dans la licence ; déposer « Ralenti » comme marque si un fork gêne |
| **5. Une copie qui vit sur notre flux** (`feed.json` public, notre quota) | open source | ~20 % | faible : de la bande passante, et notre quota YouTube n'est pas touché | conditions d'usage du flux ; limite d'accès chez Cloudflare si besoin |
| **6. Ne pas dire que les liens sont affiliés** | argent | certain si on oublie | forte : pratique commerciale trompeuse, jusqu'à 300 000 € d'amende | déjà prévu : la page dit « aucun lien n'est affilié… si cela change, l'écran l'indiquera » |
| **7. Le statut et les impôts** | argent | certain dès le premier versement | faible si fait à temps | micro-entreprise avant le premier paiement ; résidence fiscale France ou Thaïlande à clarifier |
| **8. Le code public sert de preuve** | open source | — | aggrave 1 et 2 : le dépôt montre noir sur blanc ce que fait le VPN | rédiger sobrement les commentaires et les textes : « vidéos visibles dans d'autres pays », pas « contourner » |

### Les sources de données (risque 3)

- **football-data.org (offre gratuite)** : attribution obligatoire, ce qui est fait. L'usage
  commercial n'est ni permis ni interdit dans les conditions de 2018. Des sites tiers le disent
  réservé à un usage personnel. **C'est à faire confirmer par écrit** (info@football-data.org)
  avant le premier euro.
- **Les sites des organisateurs** (uefa.com, MLS, ligue saoudienne, J.League, TFF) : leurs API ne
  sont pas publiques au sens d'une licence. Leurs conditions interdisent en général la réutilisation
  commerciale. Le risque est surtout une coupure d'accès.
- **Highlightly** autorise en toutes lettres le stockage et l'affichage, y compris commercial. **Le
  passer en source principale réduit ce risque**, c'est un argument de plus pour le test.
- **Wikipédia** (Süper Lig) : licence CC BY-SA, l'usage commercial est permis avec attribution.
- **YouTube** : la monétisation d'un client de l'API est permise. Interdits : bloquer ou masquer
  les publicités YouTube, et toucher au lecteur. Ralenti fait déjà attention à ces deux points.

## Ce que l'open source change, et ne change pas

- **Ne change pas :** le droit des vidéos (ce sont celles des diffuseurs, intégrées par YouTube) ni
  les règles de YouTube. Un code fermé ne protégerait pas mieux. Le site montre déjà tout.
- **Change en mieux :** la confiance (on voit qu'il n'y a ni pistage ni pub cachée), les
  contributions, et l'image auprès de Proton et d'Hacker News.
- **Change en moins bien :** tout est lisible, y compris la façon dont on oriente vers le VPN, et
  n'importe qui peut reprendre le projet avec ses propres liens affiliés. Mais copier ne suffit pas :
  il faut faire tourner le robot, tenir les sources et se faire connaître.

## Recommandation

Rester open source et gagner de l'argent, à quatre conditions, **avant le premier versement** :
1. **Dire que les liens sont affiliés** à l'écran, dans les 14 langues (déjà prévu par le texte des
   pages VPN).
2. **Un statut** (micro-entreprise), et la question de la résidence fiscale réglée.
3. **Les sources de données** : confirmation écrite de football-data.org, ou passage sur
   Highlightly.
4. **Des mots sobres** dans le dépôt et le site : on montre où une vidéo est visible, on ne vante
   pas le contournement.

Plus tard, seulement si le besoin apparaît : déposer la marque « Ralenti » (environ 190 € à l'INPI
pour une classe), et des conditions d'usage pour `feed.json`.

Le risque principal ne vient pas de l'open source : il vient du VPN, que l'argent rend plus
visible. La décision du 10 décembre reste la bonne réponse : retirer le VPN au premier signe de
YouTube ou d'un diffuseur.

## Sources

- [football-data.org, conditions générales](https://api.football-data.org/register)
- [YouTube, guide des règles pour les développeurs](https://developers.google.com/youtube/terms/developer-policies-guide)
- [YouTube, règles pour les développeurs](https://developers.google.com/youtube/terms/developer-policies)
- [Ministère de l'Économie, loi influenceurs](https://www.economie.gouv.fr/node/3222759)
- [vie-publique.fr, loi du 9 juin 2023](https://www.vie-publique.fr/loi/288793-loi-influenceurs-proposition-de-loi-delaporte-vojetta)
- Études liées : `2026-12-12-play-store-risque.md`, `2026-12-10-visibilite-et-droits.md`,
  `2026-12-11-probabilites.md`

## L'open source est-il un obstacle pour gagner de l'argent ? (complément du 15 déc.)

Question de l'utilisateur : « ma question portait aussi sur le fait si rester open source pouvait
être un obstacle à gagner de l'argent avec le projet ».

**Pour l'argent envisagé, non.** La valeur de Ralenti n'est pas dans le code : elle est dans le
service qui tourne (robot, sources tenues à jour, quota), le domaine et son classement dans Google,
le nom, et bientôt la fiche Play Store. Un fork repart de zéro sur tout ça.

| Façon de gagner de l'argent | L'open source gêne ? | Pourquoi |
|---|---|---|
| Affiliation VPN sur le site | non | l'argent vient des visites sur ralenti.app ; un fork peut mettre ses propres liens, mais doit trouver son public |
| Dons (GitHub Sponsors, Liberapay, Ko-fi) | **aide** | c'est même le modèle habituel des projets ouverts |
| Image auprès des programmes et des communautés | **aide** | Proton, Hacker News, F-Droid valorisent l'open source ; l'argument est déjà dans le recours à Proton |
| Appli payante ou fonctions premium dans l'appli | **oui** | n'importe qui peut compiler une copie sans le péage ; beaucoup d'applis le font quand même (payantes sur le store, gratuites à compiler), car la plupart des gens paient pour la commodité |
| Service premium côté serveur (alertes, flux personnalisé, sans pub…) | peu | le code est ouvert, mais le service et son coût restent chez nous |
| Vendre les données (le flux) | sans objet | interdit de toute façon par les sources et par YouTube |
| Revente ou rachat du projet | un peu | le code a moins de valeur seul ; l'audience, le nom et le domaine en gardent |

**Ce qui garde les options ouvertes, sans rien fermer aujourd'hui :**
- **Rester le seul titulaire des droits sur le code.** Aujourd'hui, l'utilisateur est le seul
  auteur : il peut changer de licence pour le code à venir (par exemple AGPL, ou une partie
  fermée). Les versions déjà publiées sous MIT restent MIT. Si des contributions extérieures
  arrivent, leur demander d'accepter un accord (CLA) préserve cette liberté.
- **Le nom** : déposer la marque « Ralenti » le jour où un revenu commence. La licence MIT ne
  donne pas le droit d'utiliser le nom.
- **Le flux** : des conditions d'usage pour `feed.json`, pour qu'une copie ne vive pas sur notre
  service.

**Conclusion** : l'open source n'empêche pas de gagner de l'argent avec Ralenti tel qu'il est
pensé (affiliation, dons). Il ne gênerait que si l'on voulait vendre l'appli elle-même ou des
fonctions dans l'appli. Même là, rester seul titulaire des droits permet de changer d'avis plus
tard.
