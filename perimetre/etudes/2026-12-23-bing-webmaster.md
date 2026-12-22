# Bing Webmaster, trois jours après (23 déc. 2026)

**La demande :** l'utilisateur, 23 déc., relayé par l'orchestrateur (t1z), ses mots : « confie
l'étude de bing webmaster : j'ai encore envoyé 100k adresses hier ».

**Ce qui précède :** l'étude du 20 déc. (`2026-12-20-bing.md`) :
- au 20 déc., 0 page indexée ;
- environ 960 000 adresses envoyées en 8 jours par IndexNow ;
- 16 plans du site déclarés, et l'indexation de l'accueil demandée ;
- depuis, nos envois IndexNow sont plafonnés à 2 000 par jour.

**Ce que j'ai pu lire.** Bing Webmaster ne m'est pas accessible aujourd'hui : le seul Chrome
connecté n'a pas de session Bing, et je ne me connecte pas à la place de l'utilisateur. J'ai donc
lu en lecture seule :
- les passages de Bingbot et de Googlebot dans les journaux de Cloudflare ;
- notre fichier public `ralenti.app/indexnow.json`.

**Une réserve :** je compte les visites par l'agent annoncé, « bingbot » et « Googlebot ». Un
robot qui se fait passer pour eux serait compté aussi. Cela ne change pas la conclusion, puisque
Bingbot ne vient presque pas.

## 1. Ce que Bingbot a lu, jour par jour (Cloudflare)

| Jour | Bingbot | Dont pages de match | Googlebot | Dont pages de match |
|---|---|---|---|---|
| 13 déc. | 4 | 0 | 2 209 | 1 713 |
| 14 déc. | 0 | 0 | 2 748 | 2 176 |
| 15 déc. | 3 | 0 | 4 597 | 3 776 |
| 16 déc. | 12 | 0 | 1 206 | 863 |
| 17 déc. | 0 | 0 | 5 454 | 4 822 |
| 18 déc. | 4 | 0 | 491 | 363 |
| 19 déc. | 4 | 0 | 337 | 254 |
| 20 déc. | 84 | 0 | 1 254 | 1 005 |
| 21 déc. | 2 | 0 | 333 | 236 |
| **22 déc.** (jour des 100 000) | **6** | **0** | 98 | 70 |
| 23 déc. (matin) | 0 | 0 | 0 | 0 |

**Ce que montrent ces journaux :**
- **En 11 jours, Bingbot n'a lu aucune page de match.** Il ne lit que `robots.txt` et les plans
  du site, sans erreur (statut 200).
- **Le 20 déc., entre 15 h et 17 h UTC,** il a lu puis affiché la page d'accueil : polices,
  drapeaux, captures d'écran. C'est la réponse à la demande d'indexation de l'accueil faite ce
  jour-là. Il a aussi lu les 13 nouveaux plans du site.
- **Le 22 déc., le jour où l'utilisateur a envoyé 100 000 adresses,** Bingbot n'a lu que 6 plans
  du site, et aucune page. Ces envois n'ont donc rien déclenché, du moins pas dans les 24 heures.
  Le lendemain matin non plus.
- **Le site ne bloque pas Bingbot :** aucune réponse 403, et `robots.txt` autorise tout. Les
  quelques 301 viennent de `www.ralenti.app` et d'une adresse en http, et c'est normal.

## 2. Nos envois IndexNow (`indexnow.json`)
- 34 565 pages suivies.
- Adresses envoyées :
  - **20 déc. :** les 29 315 pages déjà connues ont été notées comme envoyées, mais pas renvoyées,
    au passage au plafond ;
  - **21 déc. :** 1 422 ;
  - **22 déc. :** 2 000, le plafond est atteint.
- Le réglage marche comme prévu.

**Mon hypothèse :** les « 100 000 adresses » de l'utilisateur ne viennent pas de notre robot,
qui n'en a envoyé que 2 000. Il faut lui demander par quel canal il les a envoyées : le
formulaire « Soumettre des URL » de Bing, l'API de soumission, IndexNow par un autre outil, ou
un plan du site.

## 3. Ce que cela veut dire
1. **Le problème n'est pas que Bing ignore nos adresses.** Bing n'a pas encore décidé que le site
   valait d'être exploré. Il connaît nos 21 000 adresses par les plans du site depuis le 20 déc.
   Lui en envoyer davantage ne change rien.
2. **Les envois en masse peuvent nuire.** Un domaine sans page indexée qui envoie plus d'un
   million d'adresses en deux semaines ressemble, pour Bing, à une ferme de pages générées. Les
   consignes de Bing demandent de ne soumettre que les pages nouvelles ou modifiées. Je ne peux
   pas savoir si une sanction existe. Seuls les messages et l'état du site dans Bing Webmaster le
   diraient.
3. **Les quotas.** Ceux-ci sont à vérifier dans Bing, je ne les ai pas lus aujourd'hui :
   - **Formulaire « Soumettre des URL » :** un quota par jour, affiché dans l'outil, qui grandit
     avec l'âge et la réputation du site. Le 20 déc., on y lisait 100 par jour.
   - **API de soumission :** même quota que le formulaire.
   - **IndexNow :** pas de plafond annoncé, jusqu'à 10 000 adresses par envoi. Bing précise
     qu'IndexNow signale un changement, et ne garantit pas une exploration.
   
   Quel que soit le canal, notre plafond de 2 000 par jour reste bien plus haut que ce que Bing
   explore aujourd'hui, c'est-à-dire zéro page.
4. **Ce qui fait venir Bing.** Bing accorde plus de poids que Google aux liens venus d'autres
   sites et à l'âge du domaine. Le site a peu de liens entrants. Google, lui, explore déjà de 300
   à 5 000 pages par jour.

## 4. Recommandation
1. **Arrêter les envois manuels en masse.** Ils n'ont rien déclenché et peuvent abîmer la
   réputation du site. L'utilisateur décide.
2. **Baisser le plafond IndexNow de 2 000 à environ 200 adresses par jour**, les pages vraiment
   nouvelles d'abord, tant que Bing n'a rien indexé. On le relèvera quand il explorera. La
   modification revient à android (t1q), et ne part qu'avec le oui de l'utilisateur.
3. **Chaque jour, demander l'indexation d'une dizaine de pages clés** dans « Inspection
   d'URL » : l'accueil, les pages de ligue, /match/. Ce sont les pages qui portent les liens vers
   tout le reste. Je peux le faire, avec l'accord de l'utilisateur, dans une session Bing qu'il
   ouvre lui-même.
4. **Des liens entrants :**
   - les profils déjà ouverts (GitHub, Threads) pointent vers ralenti.app ;
   - les annonces prévues apporteront des liens, une fois l'appli annoncée ;
   - **c'est le levier qui compte le plus pour Bing.**
5. **Trois choses à lire dans Bing Webmaster,** quand l'utilisateur ouvre une session dans un
   Chrome relié à l'extension :
   - **les messages et l'état du site :** existe-t-il un avertissement ou une sanction ?
   - **le quota de soumission affiché ;**
   - **l'Inspection d'URL de l'accueil** et d'une page de match, et le Rapport d'exploration.
   
   Je complète ensuite cette étude.
6. **Le prochain contrôle reste fixé vers le 27 déc. :** l'accueil indexé ou non, les pages
   explorées. Puis au bilan de mi-janvier.

Le budget des ajouts n'est pas touché : aucun appel à YouTube, aucune taille ajoutée au flux.
