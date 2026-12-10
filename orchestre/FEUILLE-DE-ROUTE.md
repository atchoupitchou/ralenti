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
| Vérification des développeurs Android : déjà obligatoire en Thaïlande et au Brésil depuis le 30 sept. 2026, mondiale en 2027 ; concerne notre APK installé à la main | faire vérifier ton identité de développeur avant 2027 | 10 déc. | même étude |
| Pages de match dans les 13 autres langues (en, es, pt, pt-br, de, it, nl, tr, ja, th, vi, el, ar) : toutes prêtes le 10 déc. sur la branche match-ar (f474995, toute la pile), relues par ux, retouches arabes faites ; rien en ligne | oui ou non pour l'ensemble de la pile match-ar avec les deux retouches de web : c'est la demande d'ux, qui a vérifié les retouches arabes et juge toute la pile bonne (elle remplace sa question sur en + es seuls) ; les deux retouches de web (c83d266 : « … em português de Portugal » ; 6335694 : majuscules turques) ; à savoir : le rendu du thaï n'avait été vu par personne ; police Noto Sans Thai installée sur debian-vitry par l'orchestrateur à la demande de l'utilisateur le 10 déc. (~/.local/share/fonts), ux prévenu pour regarder les pages thaïes, aucun locuteur natif n'a relu tr, ja, th, el, ar | 10 déc. | demande d'ux et d'android |
| Être recommandé par les assistants : mentions ailleurs | les publier (AlternativeTo, Product Hunt, AFTVnews ; textes par périmètre) quand tu le voudras | 10 déc. | `perimetre/propositions/2026-12-10-visibilite-ia.md` |
| Étude juridique (forme de l'entreprise, domiciliation) | la faire maintenant, ou après la réponse de Proton | 10 déc. | — |
| Fire TV sous Vega OS et magasin Amazon (étude de périmètre finie le 10 déc., 5ae672a) : les clés récentes n'installent rien hors magasin, Ralenti n'y est pas installable | choisir parmi : (1) prévenir sur le site (web, sans frais) ; (2) soumettre l'APK actuel au magasin Amazon (compte développeur, lié à la question de l'entreprise) ; (3) coquille Vega vers /tv, testée sur une vraie clé (~35 €) | 10 déc. | `perimetre/etudes/2026-12-10-vega-os-amazon.md` |
| Communauté : comptes à créer (« oui, threads et bluesky d'abord, puis le discord. semaine prochaine. peut-être avant pour threads », 10 déc.) | créer les comptes Instagram/Threads et Bluesky, et l'appli Meta (sa validation est le délai le plus long) ; périmètre confie ensuite le travail à android | 10 déc. | `perimetre/propositions/2026-12-10-communaute.md`, `perimetre/textes/reseaux.md` |
| Store Samsung | forme de l'entreprise, compte Seller Office, sauvegarde du certificat d'auteur, écran VPN dans la version store | 9 déc. | `perimetre/propositions/2026-12-09-store-samsung.md` |
| CLAUDE.md | la ligne « un seul émulateur à la fois, Android ou Tizen » | 9 déc. | — |
| Accès d'un agent à Search Console : l'ajout du compte de service est refusé (« user not found », défaut connu de Google pour les comptes de service récents) | choisir : s'en tenir au test public de Google, ou passer par une connexion OAuth avec ton propre compte | 10 déc. | — |
| Search Console, rapport « Événements » : la correction est en ligne | cliquer « Valider la correction » sur les erreurs « location » et « startDate » ; les stades sont en ligne depuis le 10 déc., rappel fait | 10 déc. | — |

## En cours
| Sujet | Qui | État |
|---|---|---|
| Indexation par Google (Search Console, 10 déc.) : 49 pages « explorées, actuellement non indexées » (dont l'accueil, /tv/, les accueils en, de, it, es, pt, 3 index de ligue et 39 pages de match, explorées les 8 et 9 déc.) ; 1 « page avec redirection » (normal) | périmètre | vu par périmètre le 10 déc. : état normal d'un domaine de quelques jours (pages en 200, canonical et hreflang en place, aucun noindex) ; rien à faire, ne pas cliquer « Valider la correction » ; suivi lundi 14 déc. dans l'étude de trafic, puis chaque semaine ; liste dans ~/search-console/2026-12-10-export.csv |
| Textes de /web et /tv sans Smart DNS pour les TV Samsung et LG (web 8cc1e03, sur main, en ligne sur /tv-test et /web-test seulement ; couverts par le « oui aux deux. » de l'utilisateur) ; 0.19.1 : équipes isolées dans les titres « A vs B » en arabe (6d1af44) | android | sortiront avec la prochaine version publique de l'appli, sur le oui de l'utilisateur |
| Pages de match en anglais, puis es, pt, pt-br, de, it, nl, tr, ja, th, vi, el, ar (ordre de périmètre ; l'arabe en dernier, de droite à gauche) (les ~720 pages /match/ sont en français seulement ; l'utilisateur le 10 déc. : « oui, asap. ») | android, web prévenu | cadré par périmètre et confié à android le 10 déc. (`perimetre/propositions/2026-12-10-pages-match-anglais.md`) ; les 13 langues faites le 10 déc. sans difficulté particulière ; toutes relues et jugées bonnes par ux ; retouches arabes faites (match-ar f474995) ; tout est prêt, attend le oui ; mise en ligne publique sur le oui de l'utilisateur |
| Déclencheur du flux : passages de 02:30 et 02:45 UTC sautés le 10 déc., flux lancé à la main | android | sous surveillance |
| Appli Samsung hors store (paquet 0.13.0 et guide sur ralenti.app/samsung/) : méthode A du guide : Apps2Samsung (depuis le 10 déc. ; TizenBrew Installer et Tizen Studio en repli) ; premier essai sur une vraie TV ; à vérifier : installation par Apps2Samsung, ouverture de l'appli YouTube, nouvelle signature d'un .wgt déjà signé ; paquet à reconstruire pour l'écran hors connexion en japonais | web | attend l'essai d'un ami de l'utilisateur ; testé seulement sur l'émulateur Tizen 10 |

## Prévu
| Quand | Sujet | Qui | Détail |
|---|---|---|---|
| dès maintenant (la 0.16.0 est en ligne depuis le 10 déc.) | nouvel avis externe sur le site, que l'utilisateur voulait demander une fois la 0.16.0 déployée (le premier, du 10 déc. : https://claude.ai/artifact/Uf2fT1GANTBSbDPvVxSXGV, lu par l'orchestrateur, rien transmis) | utilisateur | — |
| à 10 000 utilisateurs (décidé le 10 déc.) | cookies : phrase « Les vidéos sont lues par YouTube, qui peut déposer ses propres cookies » avant la première vidéo, et vignettes i.ytimg.com dans la politique de confidentialité ; l'orchestrateur le rappelle | utilisateur, puis périmètre | réponse de périmètre du 10 déc. |
| un mois après Search Console (vers le 10 janv. 2027) | revoir l'offre payante d'API-Football (buteurs partout, ~19 $/mois) selon l'audience | périmètre, puis l'utilisateur | `perimetre/propositions/2026-12-10-fiches-match.md` |
| chaque mois | mesure de la recommandation par les assistants : 10 questions fixes à Gemini, ChatGPT et Perplexity, robots d'IA et visites venues des assistants dans Cloudflare | périmètre | `perimetre/propositions/2026-12-10-visibilite-ia.md` |
| vers le 10 janv. 2027 | premier contrôle mensuel de la table des droits, puis compléter les cases vides ; l'orchestrateur le rappelle à périmètre | périmètre | `perimetre/droits/2026-27.json` |
| après le premier contrôle mensuel de la table | ligne sur l'écran « Bloqué ici » de l'appli (qui diffuse chez toi, d'où vient le résumé), avec l'avis d'ux ; version mineure | android, web, ux | `perimetre/propositions/2026-12-10-detenteurs-droits.md` |
| prochaine étape d'android | score de chaque match dans le feed, seulement quand il est sûr (source : football-data), demandé par web et ux, pour la page d'un match | android | — |
| semaine du 14 déc. (peut-être avant pour Threads) | communauté : Threads et Bluesky d'abord (script de publication dans le workflow, carte og:image des pages de match), puis Discord ; quand les comptes de l'utilisateur existent | l'utilisateur, périmètre, puis android | `perimetre/propositions/2026-12-10-communaute.md` |
| jeudi 17 déc. | migration de la clé de l'API YouTube vers un projet neuf sous contact@ralenti.app (elle est aujourd'hui dans le projet Google Cloud d'une autre activité pro de l'utilisateur ; ses mots, 10 déc. : « reprogramme cela dans une semaine ») : nouveau projet et clé limitée à YouTube Data API v3 ; l'utilisateur met la clé lui-même (secret GitHub YT_API_KEY et backend/.env) ; périmètre teste et surveille le flux ; puis suppression de l'ancienne clé. L'orchestrateur prévient périmètre et l'utilisateur le 17 | l'utilisateur, périmètre | fin de `perimetre/etudes/2026-12-10-os-tv-et-stores.md` |
| mi-décembre | calendriers Liga MX Clausura 2027 et LPF Apertura 2027 | périmètre | `perimetre/calendriers/2026-27.json` |
| lundi 14 déc., puis chaque lundi | chiffre de diffusion de la semaine (lundi 00:00 à dimanche 24:00 UTC ; l'utilisateur le 10 déc. : « oui, validé. ») : téléchargements de l'APK (requêtes réussies sur dl.ralenti.app hors versions de test, par l'API de Cloudflare, recoupées avec les compteurs des releases GitHub ; total et deux dernières versions publiques, car le total compte les mises à jour, nos appareils et des robots), visites de /web et /tv (Web Analytics), cinq premiers pays ; l'orchestrateur le tient dans la feuille de route | périmètre (relevé), orchestrateur | premier relevé avec l'étude de trafic |
| lundi 14 déc. | refaire l'étude de trafic (page France, Web Analytics) et redonner à l'utilisateur le texte du recours Proton à jour | périmètre | `perimetre/etudes/2026-12-09-trafic.md` |
| lundi 14 déc. | recours Proton : l'utilisateur l'envoie à partners@proton.me (décidé le 10 déc. : attendre que l'audience progresse) ; l'orchestrateur le lui rappelle | utilisateur | `perimetre/propositions/2026-12-09-affiliation-proton.md` |
| à fixer | prise de contact avec Wiloo (Ligue des champions visible en France) | utilisateur | `perimetre/propositions/2026-12-09-c1-en-france.md` |
| après Proton | autres affiliations : Surfshark, NordVPN, ExpressVPN | périmètre, puis l'utilisateur | `perimetre/propositions/2026-12-09-affiliation-proton.md` |
| quand le score est dans le feed | relecture en ligne de la page d'un match (fr + une autre langue) | ux | — |
| après la page d'un match sur le web | page des versions sur TV (score, journée, autres matchs), à proposer à l'utilisateur | ux | — |
| février 2027 | K League 1, et le coréen (ko) | périmètre, puis android et web | `perimetre/propositions/2026-12-09-japon-coree.md` |
| février 2027 | Eliteserien (Norvège), qui reprend en mars | périmètre | — |
| début février 2027 | rappeler à l'utilisateur K League 1 + coréen et Eliteserien | orchestrateur | — |
| à décider | prochains championnats : Écosse, Autriche, Croatie, Tchéquie, Hongrie | utilisateur | `perimetre/propositions/2026-12-09-uefa-11-20.md` |

## Fait récemment
| Date | Quoi |
|---|---|
| 10 déc. | Schémas de la page /vpn/technique/ en ligne (navigateur, appareil, routeur ; 14 langues ; dessin d'ux ; l'utilisateur : « oui, passe les schémas à web », puis « oui » à la publication ; web 5031c8a, e4a5490, dce4b11) ; vérifié en ligne par l'orchestrateur |
| 10 déc. | Diffusion, avis de l'utilisateur sur cinq propositions de l'orchestrateur : pages de match en d'autres langues « oui, asap. » ; chiffre hebdomadaire « oui, validé. » ; Google Play : « voir le dossier de périmètre sur le sujet : je réfléchis à forker une entité commerciale séparée, afin de pouvoir proposer une appli sans mention de vpn et qui ne se trouvera pas attaqué par google ou les diffuseurs s'ils voient que le site web en fait la promotion. » ; communautés par langue : « pas d'utilisateurs, pas de communauté, on s'y penche le temps venu. » ; licence : le dépôt est bien sous MIT (erreur de l'orchestrateur) |
| 10 déc. | Guide VPN en ligne (l'utilisateur à ux : « oui aux deux. » ; web 690641d, 93f79bd, 8801402, b28e75a, 61ce732, 8cc1e03, merge b3e9eb0 ; vérifié par l'orchestrateur) : paragraphe « Sur ordinateur, avec ralenti.app/web » (extension de son VPN ; essai de l'utilisateur : NordVPN dans Chrome marche ; Firefox, Mozilla VPN, Brave écartés) et page à part /vpn/technique/ « Comment marche un VPN, à la maison », en 14 langues ; barre à fond plein, ancres sous la barre, titres japonais, Smart DNS corrigé |
| 10 déc. | Site : nouvelle barre (piste A d'ux ; l'utilisateur : « oui pour A, avec le fil d'Ariane sur les matchs », « vpn plutôt que nouveautés alors », « oui, publie la barre », « oui aux deux. ») en ligne sur tout le site (web 3b28652, d4081fa ; source unique docs/site/sitebar.py) et sur les pages de match avec le fil d'Ariane Ralenti › Matchs › ligue › journée › match (android 4b840b3) ; vérifié en ligne par l'orchestrateur |
| 10 déc. | Site : redirections pour les adresses mal tapées en ligne (2481470, oui de l'utilisateur : « oui pour 2481470, préviens android ») : /<langue>/tv et /<langue>/web vers /tv/ et /web/, /mentions vers /mentions-legales/ ; vérifié en ligne par l'orchestrateur |
| 10 déc. | **0.19.0 publique, l'arabe** (oui de l'utilisateur : « oui pour la 0.19.0, préviens android » ; release GitHub v0.19.0, version.json, /tv/ et /web/ reconstruits avec dfa9b81, site /ar/ depuis site-019 9436c94, cache purgé ; vérifié en ligne par l'orchestrateur) : Ralenti en arabe, de droite à gauche, sur Android TV, /tv et /web ; chiffres latins, polices Noto ; site d'installation et guide VPN en arabe ; 14 langues ; bloquant Fire OS 6 trouvé par ux et corrigé en test.3 ; ux : « bon pour la 0.19 » (c1e3e61) ; non fait : relecture par un arabophone |
| 10 déc. | Pages légales du site republiées en 13 langues (e06f3a2, c0685ed, 4606868 ; merge 1a790e3 ; oui de l'utilisateur à ux, puis « on garde 4606868 ») : confidentialité avec « Mon pays ou Partout », À propos « En 13 langues » et ralenti.app/web ; llms.txt à 13 langues ; vérifié en ligne par l'orchestrateur |
| 10 déc. | **Décision sur les VPN** (l'utilisateur à périmètre, après l'alerte sur les règles de YouTube III.I, point 13) : « On garde tel qu'on est aujourd'hui. Notre identité, notre offre, notre valeur ajoutée s'articulent aujourd'hui autour des résumés issus de partout. Quand on passera aux applications officielles, on commencera à dilluer le message, afin d'être dans les clous du store d'applications. Chez eux, leurs règles. Pas le choix. Enfin, si on commence à avoir le regard insistant des diffuseurs et de youtube sur tout, en retirera alors toute mention aux VPNs. Seconde solution : Ralenti.app reste le projet open-source et passionnel. L'application sur le store prend un autre nom, est un fork de ralenti, mais devient une société et un projet parallèle. » Le guide VPN, les liens et le recours Proton de lundi 14 restent donc ; risque connu : coupure de la clé d'API |
| 10 déc. | Étude de périmètre : systèmes des TV connectées, magasins, ajustements, applis mobiles (`perimetre/etudes/2026-12-10-os-tv-et-stores.md`, présentation https://claude.ai/artifact/628gVyQuptGVgUsgFahgPj) ; ordre conseillé : question VPN, vérification du développeur Android, Google Play, Amazon et LG, Samsung après l'entreprise, VIDAA et Titan OS ; pas de Roku ni d'Apple TV |
| 10 déc. | **0.18.0 publique** (release GitHub v0.18.0, version.json, APK, /tv/ et /web/ reconstruits, site de site-018 8fb3222, cache purgé ; vérifié en ligne par l'orchestrateur) : plus de question de langue au premier lancement ; Réglages › Langue avec « Langue de l'appli » et « Résumés en premier dans » ; « Spoilers » dans Lecture, repère « Sans spoiler » sur l'accueil, réglage « Sans spoilers » sur /tv et /web ; japonais dans les langues du flux ; site : « Une question, et c'est prêt : tes ligues sont choisies d'après ton pays, et Ralenti parle ta langue » ; rechargement de /tv dans l'appli Samsung au changement de langue vérifié bon par ux après coup (f1ad163) |
| 10 déc. | Arabe, étape 1 finie : traductions de web (d35b6b2, e395df4, b1c48e3, fb46aeb, fusionnées dd685fc sans effet sur le généré) et d'android (values-ar, 271 textes, branche ar-019, 25c9500) ; rien d'activé ; étape 2 après la 0.18 publique |
| 10 déc. | **0.17.0 publique** (958134c, release GitHub v0.17.0, version.json, APK, /tv/ et /web/ reconstruits, site régénéré, cache purgé ; vérifié en ligne par l'orchestrateur) : l'appli en japonais, néerlandais, turc et grec ; accueil en rangées (piste A, plafond à 8) sur Android TV, /tv et /web dès la tablette ; icônes PNG pour Fire OS ; chaîne japonaise de J1 (37 matchs avec leur version japonaise) ; site : « Une question, et c'est prêt » et carte « Ton pays » à la place de la durée, « Tes ligues » en rangées. Incident réparé par android : version.json en 404 une dizaine de minutes (APK mal nommé dans la release) |
| 10 déc. | Décision : un oui de l'utilisateur relayé par ux compte comme le sien, comme ceux relayés par l'orchestrateur ; une version publique attend toujours son oui, direct ou par l'orchestrateur (règle dans CLAUDE.md) |
| 10 déc. | Fire TV Stick : Ralenti a son icône (demande de l'utilisateur). Défaut de l'appli : avant Android 8, l'icône n'existait qu'en dessin vectoriel, que l'Appstore d'Amazon ne charge pas ; corrigé par des icônes PNG dans la 0.17.0-test.3 (19a4d58), installée sur la clé ; pour tout le monde avec la 0.17.0 publique |
| 10 déc. | Stades en ligne (488292c, oui de l'utilisateur) : stade du club qui reçoit (football-data.org) corrigé par `perimetre/stades.json` (48 clubs), environ 717 pages de match sur 722 avec stade et événement Google, contre 91 ; les matchs du Rayo à domicile restent sans stade ; vérifié en ligne par l'orchestrateur (San Siro, Anfield, Stade Jean-Bouin) et par périmètre |
| 10 déc. | **0.16.0 publique** (649619d, release GitHub v0.16.0, version.json, APK, /tv/ et /web/ reconstruits, cache purgé ; vérifié en ligne par l'orchestrateur) : bouton 📍 pays et interrupteur « Mon pays ● Partout » à la place du tri par durée, écran Pays, versions classées par vues YouTube avec le nombre affiché, « 🔒 Indisponible en France », lecteur dans les règles de YouTube, /tv/ devenu l'appli TV web (lecteur essayé 8 fois par ux sur l'émulateur Tizen) ; sur Tizen un 2e OK donne le son ; pas de choix de la définition sur /tv (l'API YouTube ne le permet plus) |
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
