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

## 5. Lu dans Bing Webmaster (23 déc., session ouverte par l'utilisateur sur debian-vitry)

L'utilisateur précise que ses « 100k adresses » viennent de « l'outil indexnow ».

**IndexNow (« Indexing Insights ») :**
- **Totaux :** 1,2 million d'adresses envoyées, **0 explorée, 0 indexée**.
- **Les envois par jour, du 11 au 20 déc. :** 109,5K, 121,6K, 64,1K, 118,1K, 368,2K, 31,2K,
  100,8K, 46,7K, 176,5K et **100,5K**. Le rapport s'arrête au 20 déc. : il a environ trois jours
  de retard.
- **La seule source est « Self »,** c'est-à-dire notre clé, donc notre robot.
- **Sur les 10 dernières heures,** 2 000 adresses sont parties, notre plafond.

**Conclusion sur les 100 000 adresses :** ce n'est pas un nouvel envoi de l'utilisateur. C'est
la dernière barre du rapport, le 20 déc., la journée où l'ancien réglage tournait encore, avant
le plafond mis en ligne ce jour-là à 16 h 30 UTC. Depuis, le plafond de 2 000 par jour tient.

**Le reste :**
- **Soumission d'URL :** un quota de **100 par jour**, inchangé. Une seule adresse a été
  soumise : l'accueil, le 20 déc.
- **Site Explorer :** aucune page indexée.
- **Liens entrants :** aucun.
- **Notifications :** une seule, générique, datée d'il y a 12 jours : « Improve the search
  presence ». **Aucun avertissement ni sanction.**

**L'inspection de `https://ralenti.app/` dans l'index de Bing est la vraie trouvaille :**
- l'accueil est **toujours « Discovered but not crawled »** ;
- la dernière exploration date du **8 déc. 2024, et a échoué sur le DNS** ;
- Bing n'a pas réessayé depuis, ni après la demande d'indexation du 20 déc. Les lectures de
  Bingbot du 20 déc., visibles dans Cloudflare, étaient le test « Live URL », pas une
  exploration.

L'accueil de ce domaine est donc bloqué sur un échec vieux de deux ans, probablement celui d'un
ancien propriétaire du domaine.

**L'inspection de `/match/epl/` :** « Discovered but not crawled », découverte le 11 déc. 2026,
avec le message générique « has some issues which are preventing indexation ». C'est le cas
d'un site neuf sans aucun lien entrant.

## 6. La recommandation, revue
1. **Écrire au support de Bing Webmaster** (gratuit, formulaire « Contact us » dans l'outil) :
   - l'accueil est bloqué sur un échec DNS du 8 déc. 2024, qui précède notre domaine actuel ;
   - le site répond depuis, et le test « Live URL » réussit ;
   - 1,2 million d'adresses ont été envoyées par IndexNow, 0 explorée.
   
   **C'est le levier le plus direct.** Le message part au nom de l'utilisateur : il l'envoie
   lui-même, ou me donne son oui pour un texte que je rédige.
2. **IndexNow : baisser de 2 000 à environ 200 adresses par jour,** les pages nouvelles d'abord,
   jusqu'à ce que Bing explore. Il n'y a pas de sanction, mais 1,2 million d'envois et zéro
   exploration montrent qu'il n'en tient pas compte. C'est la part d'android, sur le oui de
   l'utilisateur.
3. **Soumission d'URL (100 par jour) :** chaque jour, une dizaine de pages clés : l'accueil, les
   pages de ligue, `/match/`. Je peux le faire dans sa session, avec son accord.
4. **Des liens entrants :** Bing n'en connaît aucun.
5. **Contrôle vers le 27 déc.,** comme prévu.

## 7. Le message au support de Bing (rédigé le 23 déc.)

**La demande :** l'utilisateur, relayé par l'orchestrateur, ses mots : « oui pour le message au
support de Bing, qui le rédige ? ». C'est moi qui rédige. L'utilisateur relit et envoie lui-même.

**La date de l'échec :**
- Bing affiche « 08 Dec 2024 » ;
- le registre de `.app` (RDAP) date l'enregistrement de ralenti.app du **6 déc. 2026** ;
- l'échec date donc très probablement du **8 déc. 2026**, deux jours après l'achat, quand le
  domaine ne répondait pas encore. L'année 2024 serait une erreur d'affichage de Bing, ou un
  ancien enregistrement du même nom.

Le message cite la date telle que Bing l'affiche, et signale l'écart.

**Comment l'envoyer :**
- Dans Bing Webmaster Tools, cliquer sur l'icône « ? » (Help) en haut à droite, puis « Contact
  us » ou « Get support ». On peut aussi passer par le lien « Bing Webmaster support » de
  l'Inspection d'URL de l'accueil.
- Choisir le site `ralenti.app`, catégorie « Indexing / Crawling ».
- Le texte ne contient ni clé, ni jeton, ni identifiant de compte.

**Le texte :**

> Subject: ralenti.app – home page stuck on an old DNS failure, nothing crawled
>
> Hello,
>
> Our site https://ralenti.app/ (verified in Bing Webmaster Tools) has no page crawled or
> indexed.
>
> - URL Inspection of https://ralenti.app/ shows "Discovered but not crawled". The last crawl
>   attempt is dated 08 Dec 2024, failed on DNS. The domain was registered on 6 Dec 2026, so
>   this attempt probably happened right after registration, before DNS was live. No new
>   attempt has been made since.
> - The site has been online since then. The Live URL test passes ("URL can be indexed by
>   Bing"), robots.txt allows everything, and our server logs show no blocked Bingbot request.
> - We requested indexing of the home page on 20 Dec 2026. Nothing has changed.
> - 16 sitemaps are submitted and read with status "Success" (about 21,000 URLs).
> - IndexNow reports 1.2M URLs submitted, 0 crawled, 0 indexed. We have since limited our
>   submissions to new or changed pages, at most 2,000 a day.
> - No message or penalty is shown in the account.
>
> Could you:
> 1. clear the old DNS failure and recrawl the home page, and
> 2. tell us if any rule or flag prevents the site from being crawled?
>
> Thank you.

## 8. Envoyé le 23 déc. 2026
L'utilisateur l'a envoyé lui-même par le formulaire de Bing Webmaster.
- **Catégorie :** « Crawling issue / Bing is not crawling my website ».
- **Ce qui s'est passé :** l'assistant Copilot du formulaire a résumé la demande, l'utilisateur
  a confirmé, et Copilot a répondu : « A support request has been created. You will receive a
  confirmation email shortly ». Aucun numéro de demande n'a été donné.
- **La réponse** arrivera à l'adresse de contact du site.

**Le formulaire est limité à environ 440 caractères.** Le texte réellement envoyé est donc plus
court que celui de la section 7 :

> Hello, ralenti.app (verified) has no page crawled. URL Inspection says "Discovered but not
> crawled": the only attempt failed on DNS (shown as 08 Dec 2024; domain registered 6 Dec 2026)
> and was never retried. Live URL test passes, robots.txt allows all. Please clear it, recrawl
> the home page, and tell us if a rule blocks crawling. Thanks.

Ne sont pas dans ce texte : le chiffre IndexNow, les plans du site et la demande d'indexation du
20 déc.

**Le suivi :**
- **Dans Cloudflare,** le passage de Bingbot sur l'accueil et sur des pages de match.
- **Dans Bing Webmaster,** l'état de l'accueil dans l'Inspection d'URL.
- **L'orchestrateur est prévenu** dès que quelque chose change, ou le 30 déc. s'il n'y a pas de
  réponse.

**24 déc. : première lecture de l'accueil.** Cloudflare montre que Bingbot a lu l'accueil (`/`) une fois, le 24 déc. vers 3 h UTC, et que le site a répondu normalement (code 200). C'est sa première vraie page, robots.txt et plans du site mis à part. Il n'a encore lu aucune page de match.

Rien ne relie cette lecture à la demande au support, envoyée la veille : la coïncidence est probable, mais elle n'est pas prouvée. L'Inspection d'URL de l'accueil dans Bing Webmaster n'a pas été relue, et l'indexation n'est pas confirmée.

Le suivi continue : lectures de pages de match dans Cloudflare, réponse du support d'ici le 30 déc.

**25 déc. : première page de match.** Cloudflare montre que Bingbot a lu `/ja/match/j1/` (la page de la J1 League en japonais) le 24 déc. vers 22 h UTC, puis `/it/vpn/pays/ca/` le 25 déc. vers 3 h UTC. Le site a répondu normalement (code 200) les deux fois. Avec l'accueil du 24 déc., cela fait trois pages en deux jours : Bingbot explore de nouveau, mais très lentement.

**26 déc. : il revient.** Bingbot a relu `/ja/match/j1/` le 26 déc. vers 8 h UTC, deux jours après sa première lecture. Il a aussi lu trois pages VPN par pays (`/de/vpn/pays/gb/`, `/tr/vpn/pays/us/`, `/nl/vpn/pays/us/`) et `/version.json`, toutes en code 200. Cela fait huit lectures depuis le 24 déc. : l'accueil, une page de match lue deux fois, quatre pages VPN et un fichier technique. Il revient sur une même page, ce qu'il fait quand il la garde en mémoire, mais il ne lit toujours que 2 à 3 pages par jour, sur environ 40 000.

L'indexation n'est toujours pas confirmée : l'Inspection d'URL n'a pas été relue, et le support n'a pas répondu. Le suivi continue jusqu'au 30 déc.
