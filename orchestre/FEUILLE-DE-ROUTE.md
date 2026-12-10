# Feuille de route de Ralenti

Une page pour savoir ce qui est en cours, ce qui attend l'utilisateur, ce qui est prévu et ce qui
vient d'être fait, tous agents confondus.

**Règles de tenue :**
- Mise à jour à chaque étape qui commence ou qui finit.
- Les agents signalent leurs étapes avec `hc send`.
- Le détail reste dans les propositions (`perimetre/propositions/`), les études et les commits.
  Ici, une ligne par sujet et un lien.

Jalons d'audience (100 à 10 millions d'utilisateurs par jour, avec des probabilités) : `orchestre/JALONS.md`.

Dernière mise à jour : 10 décembre 2026, par l'orchestrateur (t1z).

## En attente de l'utilisateur
| Sujet | Ce qu'il faut | Depuis | Détail |
|---|---|---|---|
| Être recommandé par les assistants : mentions ailleurs | les publier (AlternativeTo, Product Hunt, AFTVnews ; textes par périmètre) quand tu le voudras | 10 déc. | `perimetre/propositions/2026-12-10-visibilite-ia.md` |
| Étude juridique (forme de l'entreprise, domiciliation) | la faire maintenant, ou après la réponse de Proton | 10 déc. | — |
| Store Samsung | forme de l'entreprise, compte Seller Office, sauvegarde du certificat d'auteur, écran VPN dans la version store | 9 déc. | `perimetre/propositions/2026-12-09-store-samsung.md` |
| CLAUDE.md | la ligne « un seul émulateur à la fois, Android ou Tizen » | 9 déc. | — |
| Accès d'un agent à Search Console : l'ajout du compte de service est refusé (« user not found », défaut connu de Google pour les comptes de service récents) | choisir : s'en tenir au test public de Google, ou passer par une connexion OAuth avec ton propre compte | 10 déc. | — |
| Version publique 0.16.0 (Android TV, /tv/ et /web/) : demande d'android du 10 déc. | oui ou non ; Android jusqu'à 1f896b4 (0.16.0-test.8, validée par ux) ; /tv/ et /web/ reconstruits depuis main (les 22 commits web de la demande plus 6da468c, tous sur le canal de test) ; avis d'ux du 10 déc. : oui, bon, pour Android TV (test.8), /tv-test et /web-test (6da468c compris), « les trois interfaces disent la même chose » ; rien dessous sans accord ; la correction de matches.py part à part | 10 déc. | — |
| Search Console, rapport « Événements » : la correction est en ligne | cliquer « Valider la correction » sur les erreurs « location » et « startDate » ; l'utilisateur le fera quand les stades seront à jour (10 déc.) ; l'orchestrateur le lui rappelle alors | 10 déc. | — |
| Stade de chaque match (proposition de périmètre) | oui ou non pour qu'android la branche : stade et événement Google sur 722 pages au lieu de 91 | 10 déc. | `perimetre/propositions/2026-12-10-stades.md` |
| Étude de l'accueil (ux) | choisir entre les pistes A, B et C pour ~30 compétitions (les préréglages qui en sont sortis sont livrés, de 0.11 à 0.14) | 9 déc. | https://claude.ai/artifact/DJdimuuwmR7snYWrv3hkhf |

## En cours
| Sujet | Qui | État |
|---|---|---|
| Refonte « pays / ce que je vois » (étude d'ux, piste B4 variante 4 ; « Oui » de l'utilisateur à ux le 10 déc.) : suppression du tri par durée, bouton 📍 pays à gauche, interrupteur « Mon pays ● Partout », écran pays, « 🔒 Indisponible en France » | android, web | envoyée par ux à android et à web le 10 déc., pour la version de test ; oui confirmé par l'utilisateur à l'orchestrateur et transmis à android ; web a rédigé country_in.json (64 pays, 9 langues) pour android ; /tv et /web : fait par web le 10 déc. (df8c8d8), en ligne sur /tv-test/ ; versions bloquées dans la nouvelle forme d'android sur /tv et /web (b260df0, 7158b78), en ligne sur le canal de test ; sur /web la liste des versions dit « Indisponible en France · 🇹🇷 seulement » (accord d'ux) ; propre au web : /web dit « Tu regardes depuis » au lieu de « Ta TV regarde depuis », et sur téléphone 📍 montre drapeau et code ; Android TV : en test dans la 0.16.0-test.4 le 10 déc. (7968ec1 ; « Indisponible en… » pour 84 pays, sinon drapeau et code ; ordre des versions : l'actuel sans la durée, en attendant le classement par vues) ; 0.16.0-test.5 puis 0.16.0-test.7 en test (ed91b23, retouches d'ux : versions bloquées « 🇺🇸 seulement » / « visible dans 🇧🇫 🇧🇮 … +19 », dégradé plus sombre sous la barre du lecteur) ; version présélectionnée sans durée : tranché par l'utilisateur le 10 déc. (« oui aux deux, classement par vues et nombre affiché ») : versions classées par vues YouTube, langue d'abord, nombre de vues affiché sur chaque version ; ux l'envoie à android (backend et appli) et à web |
| /tv respecte les règles de YouTube (l'utilisateur, 10 déc. : « on laisse leurs éléments d'interface ») : retirer le cadre agrandi qui sort de l'écran le titre, la chaîne, le partage, « Plus de vidéos » et le logo ; ux regarde ce que ça change pour le disque central et les caches ; rien à porter sur Android TV | web, ux | détail envoyé par ux à web le 10 déc. : cadre normal, plus de bandeau ; disque central seulement là où il ne couvre aucun signe YouTube ; cache de chargement retiré dès que le lecteur est prêt ; « ▶ OK » et « 🔇 OK » dans notre barre du bas ; barre au-dessus de la rangée YouTube ; ux vérifiera à la revue de la 0.16 que le grand ▶ d'Android TV ne couvre aucun signe YouTube ; fait par web le 10 déc. (02ba55c : invites dans notre barre, barre au-dessus de la rangée de YouTube, disque central retiré), en ligne sur /tv-test/ et /web-test/ le 10 déc. ; essai Tizen d'ux fini le 10 déc. : respecte les règles de YouTube et fonctionne, un détail mineur corrigé par web (5680d13 : en sourdine, la barre se réduit à la pastille « 🔇 OK pour le son » après 5 s), poussé par android pour le canal de test ; écart du grand ▶ de pause : retiré aussi d'Android TV (oui de l'utilisateur) |
| Classement des versions par vues YouTube et nombre de vues affiché (oui de l'utilisateur le 10 déc.) | android, web, puis ux | en test le 10 déc. : Android TV dans la 0.16.0-test.6 (44e546d : versions visibles ici, puis langue, puis vues ; ordre habituel si une vue manque ou si la plus vue a moins de 5 000 ; étiquette « 283 k vues » ; grand ▶ de pause retiré) ; /tv-test/ et /web-test/ (54e375e, 79a66a2, mots relus par ux) ; 0.16.0-test.8 (8ec8081) : ordre aligné sur le web, l'anglais ne compte plus comme 2e langue (signalé par ux) ; « views » dans le flux pour 790 vidéos, relevé chaque heure sous 72 h, les anciennes au fil des revérifications hebdomadaires ; ux regardera l'ensemble quand le flux aura des vues |
| Pages de match : « Les autres matchs de la journée » au format des pages de compétition (journée entière, match mis en évidence, lien vers la journée suivante) ; oui direct de l'utilisateur à android | android | poussé, validé par ux sur captures ; en ligne à la prochaine publication |
| Indexation par Google (Search Console, 10 déc.) : 49 pages « explorées, actuellement non indexées » (dont l'accueil, /tv/, les accueils en, de, it, es, pt, 3 index de ligue et 39 pages de match, explorées les 8 et 9 déc.) ; 1 « page avec redirection » (normal) | périmètre | vu par périmètre le 10 déc. : état normal d'un domaine de quelques jours (pages en 200, canonical et hreflang en place, aucun noindex) ; rien à faire, ne pas cliquer « Valider la correction » ; suivi lundi 14 déc. dans l'étude de trafic, puis chaque semaine ; liste dans ~/search-console/2026-12-10-export.csv |
| Stade des matchs : connu sur 91 pages de match sur 722 seulement (source actuelle : l'API de l'UEFA, donc la Ligue des champions) ; question de l'utilisateur le 10 déc. (« tu ne connais pas le stade de Milan – Bologna ? ») | périmètre, puis android | proposition de périmètre le 10 déc. (`perimetre/propositions/2026-12-10-stades.md`) : stade du club qui reçoit, donné gratuitement par football-data.org pour les 152 clubs des 8 championnats, corrigé par une table `perimetre/stades.json` (~30 noms périmés, terrains neutres), 8 appels par jour ; table prête le 10 déc. (7b99576 et suivant, branche perimetre) : 48 clubs corrigés sur 152, avec sources, dont 3 qui jouent ailleurs (Betis à La Cartuja, Casa Pia à Rio Maior, Paris FC à Jean-Bouin) ; Rayo (deux stades) : rien affiché ; android attend le oui de l'utilisateur |
| Déclencheur du flux : passages de 02:30 et 02:45 UTC sautés le 10 déc., flux lancé à la main | android | sous surveillance |
| Version publique 0.16.0 : ux valide la 0.16.0-test.8 côté Android le 10 déc. (« rien d'autre de mon côté sur Android pour la 0.16 ») | web, ux, puis l'utilisateur | demande transmise à l'utilisateur le 10 déc. ; ux : Android bon, /tv-test et /web-test pas encore : 1) le premier lancement demande encore « Local ou international ? » au lieu de « Ce que tu vois · Mon pays ● Partout » ; 2) l'écran suivant cite encore la durée ; 3) /web dit « Bloqué ici (France) » au lieu de « Indisponible en France » ; 4) vues écrites « 283,3 k » au lieu de « 283 k » ; plus 7158b78 (el/tr) à reconstruire ; corrigés par web le 10 déc. (6da468c), en ligne sur le canal de test ; ux : oui, bon, le 10 déc. ; attend le oui de l'utilisateur |
| Nouvelle appli /tv/ copiée d'Android TV, pour la 0.16 (visée : vendredi 11 déc. à la mi-journée) : écrans et lecteur TV sur /tv-test/ et /web-test/, sans le choix de la définition (l'API YouTube ne le permet plus) ; démarrage de la lecture sur Tizen : quatre correctifs de web le 10 déc. (665db85, 422b8a0 qui bloquait tout, 4601312 en ligne en test) ; correctif suivant 6182255 (version mise en attente dans le lecteur avant l'OK, pour la relance et « À suivre »), en ligne sur /tv-test/ et /web-test/ ; 5e essai d'ux fini le 10 déc. : recul par rapport à 4601312, plus aucune lecture ne part seule, même la première (« ▶ OK » au bout de 8 s, puis OK lance) ; pas bloquant ; correctif suivant a069401 (préchargement en muet plutôt que mise en attente), en ligne sur /tv-test/ et /web-test/ ; 6e essai d'ux fini le 10 déc. : BLOQUANT, après « À suivre » le lecteur cale et n'obéit plus à aucune touche, Retour compris ; le reste va mieux (premier lancement et 2e version partent tout de suite, mais en muet) ; correctif suivant 259e28e (le focus ne reste jamais dans le cadre YouTube, le son est donné dans l'appui), en ligne sur /tv-test/ et /web-test/ ; 7e essai d'ux fini le 10 déc. : plus de blocage, Retour ressort partout, chaque vidéo finit par jouer (au pire après un OK de plus) ; le son demande souvent un 2e OK et « ▶ OK » arrive à 7 s au lieu de 2,5 s ; ux : « enfin utilisable » ; le 2e OK pour le son est une règle de Tizen (ux d'accord) ; web : lecteur TV de la 0.16 prêt ; reste : la demande de version publique | web, ux, android | 4e essai d'ux fini le 10 déc. (4601312) : ça joue partout, la première vidéo part seule en muet (🔇 OK), et quand ça cale « ▶ OK » arrive après 8-9 s ; restent : la relance de la même version et la fin du compte à rebours calent (un OK de plus), le suivant lancé par OK part en muet ; utilisable en test, ux attend le prochain correctif de web avant le public ; /tv/ et /web/ inchangés |
| Appli Samsung hors store (paquet 0.13.0 et guide sur ralenti.app/samsung/) : méthode A du guide : Apps2Samsung (depuis le 10 déc. ; TizenBrew Installer et Tizen Studio en repli) ; premier essai sur une vraie TV ; à vérifier : installation par Apps2Samsung, ouverture de l'appli YouTube, nouvelle signature d'un .wgt déjà signé ; paquet à reconstruire pour l'écran hors connexion en japonais | web | attend l'essai d'un ami de l'utilisateur ; testé seulement sur l'émulateur Tizen 10 |
| Japonais dans l'appli (ja) | android, web | le site est en japonais ; Android : commencé le 10 déc., avec la police Noto Sans JP, pour une prochaine version de test (pas dans 0.15.0) ; web : tout est prêt (textes web, police, dates), attend values-ja sur main, puis reconstruit /tv-test/ |
| Néerlandais, turc, grec dans l'appli (nl, tr, el) | android, web | le site est traduit ; Android : commencés le 10 déc., à faire avec ja (pas dans 0.15.0) ; web : prêt, attend values-nl/tr/el, puis retire « l'appli s'ouvre en anglais pour l'instant » des sites |

## Prévu
| Quand | Sujet | Qui | Détail |
|---|---|---|---|
| vendredi 11 déc., mi-journée | nouvel avis externe sur le site, demandé par l'utilisateur une fois la 0.16.0 déployée (le premier, du 10 déc. : https://claude.ai/artifact/Uf2fT1GANTBSbDPvVxSXGV, lu par l'orchestrateur, rien transmis) | utilisateur | — |
| à 10 000 utilisateurs (décidé le 10 déc.) | cookies : phrase « Les vidéos sont lues par YouTube, qui peut déposer ses propres cookies » avant la première vidéo, et vignettes i.ytimg.com dans la politique de confidentialité ; l'orchestrateur le rappelle | utilisateur, puis périmètre | réponse de périmètre du 10 déc. |
| un mois après Search Console (vers le 10 janv. 2027) | revoir l'offre payante d'API-Football (buteurs partout, ~19 $/mois) selon l'audience | périmètre, puis l'utilisateur | `perimetre/propositions/2026-12-10-fiches-match.md` |
| chaque mois | mesure de la recommandation par les assistants : 10 questions fixes à Gemini, ChatGPT et Perplexity, robots d'IA et visites venues des assistants dans Cloudflare | périmètre | `perimetre/propositions/2026-12-10-visibilite-ia.md` |
| vers le 10 janv. 2027 | premier contrôle mensuel de la table des droits, puis compléter les cases vides ; l'orchestrateur le rappelle à périmètre | périmètre | `perimetre/droits/2026-27.json` |
| après le premier contrôle mensuel de la table | ligne sur l'écran « Bloqué ici » de l'appli (qui diffuse chez toi, d'où vient le résumé), avec l'avis d'ux ; version mineure | android, web, ux | `perimetre/propositions/2026-12-10-detenteurs-droits.md` |
| prochaine étape d'android | score de chaque match dans le feed, seulement quand il est sûr (source : football-data), demandé par web et ux, pour la page d'un match | android | — |
| mi-décembre | calendriers Liga MX Clausura 2027 et LPF Apertura 2027 | périmètre | `perimetre/calendriers/2026-27.json` |
| lundi 14 déc. | refaire l'étude de trafic (page France, Web Analytics) et redonner à l'utilisateur le texte du recours Proton à jour | périmètre | `perimetre/etudes/2026-12-09-trafic.md` |
| lundi 14 déc. | recours Proton : l'utilisateur l'envoie à partners@proton.me (décidé le 10 déc. : attendre que l'audience progresse) ; l'orchestrateur le lui rappelle | utilisateur | `perimetre/propositions/2026-12-09-affiliation-proton.md` |
| à fixer | prise de contact avec Wiloo (Ligue des champions visible en France) | utilisateur | `perimetre/propositions/2026-12-09-c1-en-france.md` |
| quand le japonais est en ligne dans l'appli | arabe (ar, de droite à gauche), pour la Saudi Pro League ; périmètre le transmet alors | android, web | `perimetre/AJOUTS.md`, étape 6 |
| après Proton | autres affiliations : Surfshark, NordVPN, ExpressVPN | périmètre, puis l'utilisateur | `perimetre/propositions/2026-12-09-affiliation-proton.md` |
| quand le score est dans le feed | relecture en ligne de la page d'un match (fr + une autre langue) | ux | — |
| à la prochaine version de test | relecture : nl, tr, el et ja dans l'appli, heures de la J1 sur les cartes (sur la Philips) | ux | — |
| après la page d'un match sur le web | page des versions sur TV (score, journée, autres matchs), à proposer à l'utilisateur | ux | — |
| février 2027 | K League 1, et le coréen (ko) | périmètre, puis android et web | `perimetre/propositions/2026-12-09-japon-coree.md` |
| février 2027 | Eliteserien (Norvège), qui reprend en mars | périmètre | — |
| début février 2027 | rappeler à l'utilisateur K League 1 + coréen et Eliteserien | orchestrateur | — |
| à décider | prochains championnats : Écosse, Autriche, Croatie, Tchéquie, Hongrie | utilisateur | `perimetre/propositions/2026-12-09-uefa-11-20.md` |

## Fait récemment
| Date | Quoi |
|---|---|
| 10 déc. | Alerte Search Console « Événements » corrigée et en ligne (fdcf621, cache purgé, oui de l'utilisateur) : un seul SportsEvent par page de match, seulement quand le stade est connu, avec endDate, description, image, performer, organizer ; plus de superEvent ; vérifié en ligne par l'orchestrateur sur les deux pages de l'alerte |
| 10 déc. | Grand ▶ de pause : ajouté sur Android TV (0.16.0-test.1) puis retiré (0.16.0-test.6) sur le oui de l'utilisateur, YouTube affichant déjà le sien ; Android TV et /tv sont pareils |
| 10 déc. | Décision : « comme sur Android TV » abandonné dans la phrase du site sur l'appli web (transmis à web) |
| 10 déc. | Écarts entre interfaces vus par ux : ◀◀ ▶▶ du disque central, « ▶ OK » et « 🔇 OK », cadre YouTube agrandi : propres au web, rien à porter ; définition ▲ ▼ sur Android TV seulement : justifié ; ligne de diagnostic : ux vérifiera qu'elle n'est pas sur /tv public à la revue de la 0.16 |
| 10 déc. | Décision : Android TV n'est plus l'interface dont il faut se rapprocher ; Android TV, /tv et /web restent cohérentes de style et de sens, une bonne idée peut venir de n'importe laquelle, ux ou l'orchestrateur vérifie qu'elle arrive dans les autres (transmis aux quatre agents) |
| 10 déc. | Décision : les mises en ligne sur le canal de test se font sans le oui de l'utilisateur (règle dans CLAUDE.md) ; les versions publiques l'attendent toujours |
| 10 déc. | IndexNow fonctionne : Bing a vérifié la clé, 1 148 pages envoyées (matchs et VPN), puis seulement les pages qui changent |
| 10 déc. | Écrans TV de la nouvelle appli en ligne sur /tv-test/ (bce31e3, cache purgé) |
| 10 déc. | Pages des 9 matchs de Ligue des champions du 9 déc. en ligne, et classement dans les fiches de match (vérifié par l'orchestrateur) |
| 10 déc. | Guide Samsung en ligne : Apps2Samsung en voie principale, puis TizenBrew Installer, puis Tizen Studio (vérifié par l'orchestrateur) |
| 10 déc. | Branches orchestre, perimetre et ux fusionnées dans main (b4d6f99) : CLAUDE.md avec les trois règles, feuille de route à jour, revues ux |
| 10 déc. | Trois règles de coordination dans CLAUDE.md (décisions directes signalées à l'orchestrateur, demandes de publication précises, branches sans code fusionnées à chaque publication) ; tournée de l'orchestrateur chaque heure |
| 10 déc. | 0.15.0 vérifiée par ux sur la TV Philips (marque YouTube sur les cartes ; VPN de la télé passé des États-Unis à la France) |
| 10 déc. | Mentions légales : l'utilisateur garde son nom (« oui, le nom est bon, tu peux publier ») ; la variante anonyme reste en réserve |
| 10 déc. | Fiches d'info des pages /match/ en ligne (c6c220b, cache purgé) : arbitre, mi-temps, prochain match, diffuseur, titres avec le score, données structurées |
| 10 déc. | En ligne (ef08a99, cache purgé) : llms.txt, données structurées des accueils, page 404 qui renvoie les liens /tv/m/<id> vers /m/<id> |
| 10 déc. | Relecture ux en ligne de la 0.15.0 (note juste dans les 9 langues) et de /web/ (ouverture, liens du site, liens m/ sur iPhone et sur télé) : bon |
| 10 déc. | /web/ vérifié en ligne par web : appli sur téléphone, télés renvoyées vers /tv/, liens m/<id>, liens du site |
| 10 déc. | Version 0.15.0 publique (APK seul : marque YouTube, chaîne et jour sur les cartes) ; /web/ en ligne seul, /tv/ inchangé jusqu'à la 0.16 ; liens m/ vers /web/ sur téléphone ; « Ouvrir Ralenti » des pages /match/ vers /web/ (f71ff41, cache purgé) |
| 10 déc. | Cookies vérifiés par périmètre : pas de bandeau nécessaire ; rester sur youtube.com pour garder Premium |
| 10 déc. | Bloquant ux réglé : tant que /web/ n'est pas public, le Worker envoie les navigateurs vers /tv/ |
| 10 déc. | L'utilisateur ne recrée pas les routes /tv/m/* : les liens partagés depuis l'appli publique restent cassés jusqu'à la 0.15.0 publique (moins de 100 utilisateurs) |
| 10 déc. | Relecture ux de 0.15.0-test.1 : un bloquant (liens /m/ sur téléphone vers /web/, en 404 tant que /web/ n'est pas public), envoyé à android ; avis : pas de /tv/ et /web/ séparés en public avant les écrans TV restants de web (réglages, versions, lecture) |
| 10 déc. | Routes Cloudflare m/* et m-test/* créées par l'utilisateur : les liens de partage répondent (/web/ attend la 0.15.0 publique) |
| 10 déc. | Google Search Console et Bing Webmaster Tools en place, les 3 plans du site déclarés dans les deux (par l'utilisateur) |
| 10 déc. | Version de test 0.15.0-test.1 : marque YouTube sur les cartes, /web-test/ et /tv-test/ séparés (web eec013f), Worker de partage m/ déployé |
| 10 déc. | Correctif « journée en cours » en ligne (9ad8cf2, publié avec 1df1532, cache purgé) : /match/ucl/ montre la J7 à venir |
| 10 déc. | Colonne « Diffuseur en {pays} » vérifiée en ligne par périmètre (/vpn/pays/fr/, /en/vpn/pays/gb/, /vpn/pays/ch/) |
| 10 déc. | En ligne (a630a1a, cache purgé) : diffuseurs corrigés sur /vpn/pays/ (Ligue Europa en France : CANAL+, puis beIN le 1er janvier) et liste des pays sur téléphone |
| 10 déc. | Relecture ux en ligne de 62ba903 : haut des pages de compétition bon, deux défauts et des noms de diffuseurs à vérifier |
| 10 déc. | En ligne (62ba903, cache purgé) : colonne « Diffuseur en {pays} » sur /vpn/pays/ avec la table des droits ; nouveau haut des pages /match/<ligue>/ (titre et chiffres, « Filtrer par équipe », frise des journées, journée à venir sur une ligne) |
| 10 déc. | Colonne « Diffuseur en {pays} » des pages /vpn/pays/, 13 langues (c955921, aa53746, sur la branche web) |
| 10 déc. | État de l'appli Samsung hors store envoyé à l'utilisateur par web |
| 10 déc. | Table des détenteurs de droits TV (`perimetre/droits/2026-27.json`) : 120 cases, 79 affichables (59 de source officielle, 20 de presse), 12 indices du flux non affichés, 29 vides |
| 10 déc. | Branches perimetre et orchestre fusionnées dans main (ffaae0e) : CLAUDE.md avec l'orchestrateur (t1z), feuille de route dans orchestre/ |
| 10 déc. | Branche web fusionnée et publiée (02d1b25), cache purgé : « Prix en euros, relevés depuis la France » en ligne sous le tableau /vpn/ ; variante anonyme des mentions en réserve |
| 10 déc. | Étude « visibilité des résumés sur YouTube et droits TV par championnat », demandée par l'utilisateur (`perimetre/etudes/2026-12-10-visibilite-et-droits.md`, 77f644b, sur la branche perimetre) |
| 10 déc. | Remarque UX sur la devise traitée par web : « prix en euros, relevés depuis la France » sous le tableau VPN (77c5ceb, sur la branche web) |
| 10 déc. | Relecture UX en ligne : liens et pages /vpn/ traduites, /samsung/, « Regarder dans le navigateur » : bons |
| 10 déc. | Branche web fusionnée et en ligne (4f0ba0d) : page d'un match dans l'appli web (/tv-test/), lecteur pour match bloqué, /samsung/, bouton « Regarder dans le navigateur », liens vers /vpn/ |
| 10 déc. | Heures de coup d'envoi de la J1 dans le feed (champ kickoff, 37 matchs), lues une fois par jour sur data.j-league.or.jp |
| 10 déc. | Version 0.14.0 publique : J1 League dans Scout |
| 10 déc. | Site : page VPN, pages « ce qu'on voit depuis ton pays » (30 pays), mentions légales, confidentialité et à propos, en 13 langues |
| 9 déc. | Analyse du refus de Proton, plan de recours, liste de contrôle pour les affiliations |
| 9 déc. | Ligue des champions visible en France grâce aux chaînes officielles des clubs (15 chaînes) |
| 9 déc. | Pro League (Belgique) et Super League (Grèce) ; site en néerlandais, turc et grec |
| 9 déc. | Canal de test, accord de l'utilisateur avant chaque version publique, page des nouveautés |
| 9 déc. | Études : store Samsung, indice UEFA, championnats classés 11 à 20, Qatar, Japon et Corée |
