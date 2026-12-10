# Feuille de route de Ralenti

Une page pour savoir ce qui est en cours, ce qui attend l'utilisateur, ce qui est prévu et ce qui
vient d'être fait, tous agents confondus.

**Règles de tenue :**
- Mise à jour à chaque étape qui commence ou qui finit.
- Les agents signalent leurs étapes avec `hc send`.
- Le détail reste dans les propositions (`perimetre/propositions/`), les études et les commits.
  Ici, une ligne par sujet et un lien.

Dernière mise à jour : 11 décembre 2026, par l'orchestrateur (t1z).

## En attente de l'utilisateur
| Sujet | Ce qu'il faut | Depuis | Détail |
|---|---|---|---|
| Cookies : informer avant la première vidéo (pas de bandeau nécessaire, selon périmètre) | accord pour confier à web et android : une ligne « Les vidéos sont lues par YouTube, qui peut déposer ses propres cookies » affichée une fois avant la première vidéo (web et appli) et près du bouton lecture des pages /match/ ; les vignettes i.ytimg.com citées dans la politique ; garder youtube.com (Premium) | 10 déc. | réponse de périmètre du 10 déc. |
| Liens /tv/m/ cassés d'ici la 0.16 | publier ou non le renvoi par la page 404 du site (cd188e0 sur web, sans aperçu WhatsApp), ou recréer les routes Cloudflare | 10 déc. | — |
| Être recommandé par les assistants : mentions ailleurs | les publier (AlternativeTo, Product Hunt, AFTVnews ; textes par périmètre) quand tu le voudras | 10 déc. | `perimetre/propositions/2026-12-10-visibilite-ia.md` |
| Étude juridique (forme de l'entreprise, domiciliation) | la faire maintenant, ou après la réponse de Proton | 10 déc. | — |
| Store Samsung | forme de l'entreprise, compte Seller Office, sauvegarde du certificat d'auteur, écran VPN dans la version store | 9 déc. | `perimetre/propositions/2026-12-09-store-samsung.md` |
| CLAUDE.md | la ligne « un seul émulateur à la fois, Android ou Tizen » | 9 déc. | — |
| Étude de l'accueil (ux) | choisir entre les pistes A, B et C pour ~30 compétitions (les préréglages qui en sont sortis sont livrés, de 0.11 à 0.14) | 9 déc. | https://claude.ai/artifact/DJdimuuwmR7snYWrv3hkhf |
| Mentions légales | garder le nom ou passer à la variante anonyme, prête sur la branche web (4c846b7, `legal.py --anonymous`) | 10 déc. | — |

## En cours
| Sujet | Qui | État |
|---|---|---|
| Être recommandé par les assistants : IndexNow dans le workflow du flux (accord de l'utilisateur le 11 déc.) | android | confié par périmètre le 11 déc. |
| Être recommandé par les assistants : llms.txt (texte de périmètre) et données structurées WebApplication de l'accueil (accord le 11 déc.) | web | confié par périmètre le 11 déc. |
| Fiches d'info des matchs sur les pages /match/ (données gratuites et sûres) avec les données structurées et les titres (décidé le 11 déc.) | android | confié par périmètre le 11 déc. |
| Déclencheur du flux : passages de 02:30 et 02:45 UTC sautés le 11 déc., flux lancé à la main | android | sous surveillance |
| Nouvelle appli /tv/ copiée d'Android TV, pour la 0.16 : réglages, versions et lecture TV, écran Meilleures chaînes (l'accueil est fait) | web, puis ux et android | repris le 11 déc. ; /web/ est déjà en ligne ; les liens /tv/m/ restent cassés jusque-là |
| Séparation des applis web (décidée par l'utilisateur, constat ux) : /web/ pour téléphones et navigateurs, /tv/ devient l'appli TV calquée sur Android TV ; liens de partage neutres ralenti.app/m/<id> par le Worker ; anciens liens /tv/m/ cassés, accepté | web (les applis), android (le Worker), ux relit | web : accueil TV (15e41b5, validé par ux) et construction en deux applis avec renvois et liens du site vers /web/ (eec013f) faits ; suite : réglages TV, versions et lecture TV, écran Meilleures chaînes ; android : Worker /m/<id> prêt, déployé quand /web-test/ existera |
| Appli Samsung hors store (paquet 0.13.0 et guide sur ralenti.app/samsung/) : premier essai sur une vraie TV ; à vérifier : ouverture de l'appli YouTube, TizenBrew Installer sur les TV 2025-26, nouvelle signature d'un .wgt déjà signé ; paquet à reconstruire pour l'écran hors connexion en japonais | web | attend l'essai d'un ami de l'utilisateur ; testé seulement sur l'émulateur Tizen 10 |
| Japonais dans l'appli (ja) | android, web | le site est en japonais ; Android : commencé le 10 déc., avec la police Noto Sans JP, dans la version de test 0.15.0-test.1 ; web : tout est prêt (textes web, police, dates), attend values-ja sur main, puis reconstruit /tv-test/ |
| Néerlandais, turc, grec dans l'appli (nl, tr, el) | android, web | le site est traduit ; Android : commencés le 10 déc., à faire avec ja dans 0.15.0-test.1 ; web : prêt, attend values-nl/tr/el, puis retire « l'appli s'ouvre en anglais pour l'instant » des sites |

## Prévu
| Quand | Sujet | Qui | Détail |
|---|---|---|---|
| un mois après Search Console (vers le 10 janv. 2027) | revoir l'offre payante d'API-Football (buteurs partout, ~19 $/mois) selon l'audience | périmètre, puis l'utilisateur | `perimetre/propositions/2026-12-10-fiches-match.md` |
| quand la Philips est allumée | APK 0.15 sur la TV Philips | ux | — |
| chaque mois | mesure de la recommandation par les assistants : 10 questions fixes à Gemini, ChatGPT et Perplexity, robots d'IA et visites venues des assistants dans Cloudflare | périmètre | `perimetre/propositions/2026-12-10-visibilite-ia.md` |
| vers le 10 janv. 2027 | premier contrôle mensuel de la table des droits, puis compléter les cases vides ; l'orchestrateur le rappelle à périmètre | périmètre | `perimetre/droits/2026-27.json` |
| après le premier contrôle mensuel de la table | ligne sur l'écran « Bloqué ici » de l'appli (qui diffuse chez toi, d'où vient le résumé), avec l'avis d'ux ; version mineure | android, web, ux | `perimetre/propositions/2026-12-10-detenteurs-droits.md` |
| après 0.15.0-test.1 | score de chaque match dans le feed, seulement quand il est sûr (source : football-data), demandé par web et ux, pour la page d'un match | android | — |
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
| 11 déc. | Relecture ux en ligne de la 0.15.0 (note juste dans les 9 langues) et de /web/ (ouverture, liens du site, liens m/ sur iPhone et sur télé) : bon |
| 11 déc. | /web/ vérifié en ligne par web : appli sur téléphone, télés renvoyées vers /tv/, liens m/<id>, liens du site |
| 11 déc. | Version 0.15.0 publique (APK seul : marque YouTube, chaîne et jour sur les cartes) ; /web/ en ligne seul, /tv/ inchangé jusqu'à la 0.16 ; liens m/ vers /web/ sur téléphone ; « Ouvrir Ralenti » des pages /match/ vers /web/ (f71ff41, cache purgé) |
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
