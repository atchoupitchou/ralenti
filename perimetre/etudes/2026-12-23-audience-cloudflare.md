# Audience et Cloudflare, 16 au 22 décembre 2026

Relevé du 23 décembre 2026, vers 10 h UTC, à la demande de l'utilisateur (« petite étude audience +
cloudflare »). Sources : l'historique de l'admin (`days.json`), l'API GraphQL de Cloudflare
(lecture seule) et Search Console (lecture seule). Aucune unité YouTube n'a été dépensée. Aucune
adresse IP ne figure ici.

## 1. Audience

| | 7 au 13 déc. (étude du 14) | 16 au 22 déc. |
|---|---|---|
| Visites humaines du site (Web Analytics) | 10 à 15 par jour | **≈ 33 par jour** (≈ 230 sur la semaine) |
| Impressions Google | ≈ 420 | **3 362** (16 au 21 déc.) |
| Clics Google | 5 | **57** (16 au 21 déc.), 12 les meilleurs jours |
| Visites venues de Google | 10 | 69 |
| Appareils qui lisent le flux (applis, /web, /tv) | 9 à 33 par jour | 4 à 30 par jour (le 22 déc. faussé, voir plus bas) |
| Vrais téléchargements de l'APK | 25 | ≈ 27 (16 au 21 déc.) |

Visites par jour, une fois nos navigateurs automatiques retirés : 11, 30, 28, 50, 51, ≈ 21 et 48.

- **Pays des visites :** France 253, États-Unis 42, Turquie 22, Japon 20, Chine 20, Thaïlande 19,
  Italie 9, Brésil 8.
- **D'où viennent les visiteurs :** directs 316, Google 70, Baidu mobile 20 (nouveau), Facebook 13,
  Yandex Turquie 4, Bing 3, Yahoo Japon 2, Threads 1.
- **Pages visitées :** pages de match et d'équipe 257, accueils 69, guide VPN 31, /web 26, /tv 2.
- **Recherches Google qui rapportent des clics :** des recherches génériques, sans le nom du site,
  dans les langues des pages : « ไฮไลท์ฟุตบอลพรีเมียร์ลีก » (résumés de Premier League, en thaï ;
  203 impressions, position 6,7) et « laliga maç özeti » (en turc). Les pages en 14 langues font
  venir du monde.

**En une phrase :** l'audience humaine a été multipliée par 2 à 3 en une semaine, portée par Google.
Elle reste petite (≈ 30 visites par jour) et compte encore une part de nos propres visites : Web
Analytics ne donne pas l'adresse et ne peut donc pas les écarter.

### Les chiffres de l'admin trompent deux jours sur sept

- **21 déc., 211 visites :** 190 viennent de « ChromeHeadless », depuis la France à 19 h UTC. C'est
  notre propre navigateur automatique (la ronde du soir, ou un test). L'admin écarte ce navigateur
  pour le flux et l'APK, mais pas pour les visites. Le vrai chiffre est d'environ 21.
- **22 déc., 87 appareils et 36 APK :** à 17 h 57 UTC, 110 lectures du flux en une minute, dont 88
  par « Go-http-client » et d'autres par de vieux Chrome (version 70) ou des noms inventés
  (« win10chrome117 », Firefox 15). Les APK sont lus par 33 adresses, presque toutes des « Windows
  de bureau » aux États-Unis, dont 13 requêtes HEAD. Ce sont des **robots qui vérifient un lien**
  (antivirus, messageries, réseaux sociaux) après qu'un lien vers Ralenti a circulé quelque part.
  Des humains ne téléchargent pas un APK Android sur un PC Windows à 33 en une heure. Les vrais
  chiffres du 22 sont proches de ceux des autres jours.

À proposer à web (t17), qui a construit l'admin : retirer ChromeHeadless des visites, et écarter
du flux et de l'APK les vieux Chrome, les noms inventés et les requêtes HEAD.

## 2. Cloudflare

Ralenti est sur l'**offre gratuite** (vérifié par l'API). Je n'ai pas pu lire la facturation : mon
jeton reçoit un refus (403).

### Ce qui charge le site (22 déc.)

Environ 130 000 requêtes externes sur ralenti.app, plus ≈ 73 000 internes.

| Qui | Part | Remarque |
|---|---|---|
| Le cache du Worker des pages (interne) | ≈ 36 % du total compté | Requêtes sans navigateur, de Cloudflare vers lui-même : 504 « miss » puis PUT 204. **≈ 2 % seulement trouvent la page en cache.** |
| Nos navigateurs automatiques | ≈ 17 500 | 15 230 entre 19 h et 20 h UTC (la ronde du soir), depuis nos adresses. |
| Applebot | ≈ 17 600 | |
| Robots SEO (Ahrefs, Semrush) | ≈ 14 700 | Ils ne servent à rien pour nous. |
| Robots IA (ClaudeBot, GPTBot, Meta) | ≈ 12 600 | |
| Googlebot | ≈ 400 | Il lit peu, mais il revient (réponses 304). |
| Humains | < 1 % | |

### Les limites gratuites

| Ressource | Limite gratuite | Mesuré | État |
|---|---|---|---|
| Requêtes des Workers | 100 000 par jour | Jusqu'à ≈ 75 600 (le 20 déc.), dont 73 863 pour `ralenti-pages` ; 64 300 le 22 | **76 % au plus haut** |
| Stockage R2 | 10 Go | 1,17 Go (pages 923 Mo, APK 242 Mo, admin 5 Mo) | Large |
| Opérations R2 de classe A (écritures, listes) | 1 million par mois | **1 528 813 écritures** dans `ralenti-pages` du 12 au 23 déc. | **Dépassée** |
| Opérations R2 de classe B (lectures) | 10 millions par mois | ≈ 410 000 | Large |
| Requêtes de la zone, bande passante | Sans limite | 30 000 à 85 000 requêtes par jour, 0,6 à 1,7 Go par jour | — |

**Écritures R2 par jour :** 77 k, 72 k, 118 k, **462 k le 15** (pages réécrites dans toutes les
langues), 39 k, 94 k, 55 k, **223 k le 19**, 149 k, 109 k, 81 k, puis 49 k le 23 au matin. En temps
ordinaire, c'est ≈ 80 000 par jour, soit ≈ 2,4 millions par mois.

### Ce que cela veut dire

1. **R2 coûte probablement déjà quelque chose.**
   - Au tarif public (4,50 $ le million d'opérations de classe A au-delà du premier), décembre
     finirait vers 2,2 millions d'écritures, soit ≈ 5 $.
   - Un mois ordinaire coûterait ≈ 6 $.
   - Je ne peux pas le vérifier : la facturation m'est refusée. C'est à l'utilisateur de regarder
     dans le tableau de bord de Cloudflare (Facturation, R2).
   - Cela va contre la règle « pas de dépense mensuelle » ; ce n'est pas une décision, c'est une
     dérive.
   - **Piste pour android (t1q) :** n'écrire dans R2 que les pages dont le contenu a vraiment changé
     (comparer une empreinte), et ne pas réécrire toutes les langues d'un coup. Il faut rester sous
     ≈ 32 000 écritures par jour.
   - SUPPOSÉ : une bonne part des 80 000 écritures quotidiennes réécrivent une page identique. Je ne
     l'ai pas mesuré.
2. **Les Workers approchent la limite de 100 000 requêtes par jour.**
   - Au-delà, sur l'offre gratuite, les requêtes en trop échouent ou contournent le Worker, selon
     un réglage que je n'ai pas lu. Les pages de match pourraient alors répondre en erreur.
   - Trois leviers, sans rien payer, sont à voir avec android :
     - bloquer les robots SEO qui ne nous servent pas (Ahrefs, Semrush), par robots.txt ou par une
       règle Cloudflare gratuite ;
     - alléger la ronde du soir (15 000 requêtes en une heure) ;
     - faire servir les pages par le cache de Cloudflare avant le Worker : aujourd'hui, 2 % de
       réussite.
   - Les robots IA sont un choix pour l'utilisateur : ils peuvent faire connaître Ralenti dans les
     réponses des assistants.
3. **Rien ne presse pour le stockage ni pour les lectures.**

## 3. Ce que j'ai vérifié, ce que je suppose

- **VÉRIFIÉ :**
  - toutes les valeurs des tableaux, lues le 23 déc. ;
  - la nature interne des requêtes sans navigateur (champ `requestSource = edgeWorkerCacheAPI`) ;
  - que ChromeHeadless vient de nos adresses ;
  - les signes des robots vérificateurs du 22 déc.
- **SUPPOSÉ :**
  - le tarif R2 (tarif public, non relu aujourd'hui) ;
  - le comportement au-delà de la limite des Workers ;
  - la part de nos propres visites dans les ≈ 33 par jour ;
  - l'origine du lien qui a déclenché les robots du 22 (un partage, sans doute).

## Facturation vue par l'utilisateur (23 déc.)

L'utilisateur a envoyé une capture du tableau de bord de facturation de Cloudflare. Elle confirme le dépassement :

- **4,50 $ facturés**, tous en « R2 Storage Class A Operations », pour l'usage observé du 7 au 23 déc. ;
- la somme est comptée **le 19 déc.**, le jour où le cumul des écritures a passé le million (≈ 0,92 million jusqu'au 18, puis 223 000 le 19) ;
- la page affiche un coût moyen de 0,26 $ par jour.

Le montant correspond à un million entier au tarif public, ce qui laisse penser que la facturation se fait par tranche d'un million.

**À ce rythme :** le cumul en est à ≈ 1,53 million au 23 déc. et monte d'≈ 80 000 écritures par jour. Il passerait 2 millions vers le 29 déc., soit **4,50 $ de plus avant la fin du cycle**, puis environ 9 à 14 $ par mois si rien ne change.

## Correction d'android (23 déc.)

J'avais supposé qu'une bonne partie des écritures réécrivaient des pages identiques. C'était faux. Le robot n'envoie déjà que les fichiers dont l'empreinte a changé : les pages changent donc vraiment.

**D'où viennent les écritures** (chiffres du robot, `runs.json`) : 108 959 le 21 déc., 77 926 le 22, 49 124 le 23 en cours de journée. Trois causes :

1. **Chaque changement de texte ou de modèle réécrit toutes les pages.** C'est environ 37 000 à 40 000 écritures à chaque fois, soit 4 % du gratuit du mois :
   - le classement, le 22 au soir ;
   - le lien NBA, le 23 : un numéro de version porté par toutes les pages hors français ;
   - deux fois le 21.
2. **Le lien de nuit NBA réécrivait 7 000 pages chaque matin.** C'est corrigé ; android attend environ 700 écritures le 24.
3. **Le fond ordinaire :** 60 à 220 pages par passage, soit 10 000 à 15 000 par jour. Ce n'est pas encore expliqué : android a demandé à forge quelles pages changent entre deux passages.

**Pistes d'android :**
- sortir des pages ce qui change partout à la fois (numéro de version, adresse de la feuille de style) ;
- ne plus répéter sur chaque page de match le bloc de toute sa journée ;
- regrouper les mises en ligne de texte.

**Cache :** il ne peut pas réussir aujourd'hui. Il garde une page 10 minutes, tout envoi de plus de 600 pages le vide entièrement, et les robots visitent 40 000 pages différentes. Android vérifie ce que Cloudflare offre en gratuit pour servir ces pages sans passer par le Worker.

**Conséquence pour la suite :** toute modification d'un texte commun aux pages coûte environ 4 % du gratuit du mois. Elle compte donc dans le budget d'un ajout, au même titre que la durée du passage et la taille du flux.

## Mesure de forge et règle d'android (23 déc. au soir)

**Constat :** un passage ordinaire du robot n'écrit presque rien (1 fichier sur 41 785 entre deux passages). Une page envoyée correspond à une écriture facturée, à 4 % près (recoupé par web).

| D'où viennent les écritures | Part |
|---|---|
| Quatre réécritures complètes des pages (21, 21, 22, 23 déc.) | 60 % |
| Passages de 1 000 à 8 000 pages (bascule NBA du matin, corrigée ; les autres ne sont pas expliqués) | 25 % |
| Le reste | 15 % |

**Règle d'android jusqu'au 6 janv. inclus :**
- aucune mise en ligne qui touche le gabarit ou les textes des pages de match ;
- ces changements sont groupés et envoyés en une fois au début de la période suivante ;
- toute exception passe par l'utilisateur, avec son prix : 38 000 écritures, de quoi entamer le troisième million ;
- tout passage de plus de 1 000 pages fait l'objet d'une recherche de cause le jour même.

**Chantier de janvier, envoyé en une fois :**
- retirer la date « Pays vérifiés le … » (41 % des pages qui bougent en journée) ;
- retirer le compteur « N v. » des autres matchs de la journée (31 %) ;
- retirer le numéro de version des textes porté par toutes les pages hors français.

Ce dernier point est la clé : c'est lui qui rendra supportable un ajout de langue ou de ligue.

**Conséquence pour périmètre :**
- Jusqu'au chantier de janvier, un ajout qui change les textes des pages de match (nouvelle langue, nouveau libellé) coûte une réécriture complète, soit 38 000 écritures.
- Un ajout qui crée seulement de nouvelles pages ne coûte que ces pages (par exemple les pages d'une ligue).
- Toute proposition doit donner ce chiffre.
- L'objectif « nettement sous 32 000 par jour » est tenu en usage ordinaire (3 360 à 17 000 par jour), mais pas encore lors d'un ajout.

## Le fond est expliqué (24 déc.)

Forge a trouvé la cause des écritures de fond : la ligne « Pays vérifiés le <date> » des pages de match.

- Le robot revérifie chaque vidéo tous les 7 jours. Comme la date affichée change, la page est réécrite dans ses quinze langues, pour cette seule ligne.
- La preuve, par reconstruction : 5 040 pages calculées contre 5 056 envoyées le 24 déc. à 00 h 30 UTC.
- Sans correction, toutes les pages seraient réécrites une fois par semaine, soit environ 150 000 écritures par mois, dont 14 000 le 29 déc.

**La correction d'android** (branche date-pays, 6a19ef05, prête, pas en ligne) :
- la date ne change plus quand la revérification donne la même réponse ;
- aucune page n'est réécrite à la mise en ligne.

**Ce qu'elle change pour le lecteur :** la date veut désormais dire « depuis quand c'est ainsi », et non plus « dernière vérification ». Reformuler la phrase est renvoyé à l'envoi groupé de janvier, avec l'avis d'ux.

**Ce qu'il manque :** la vérification de forge, puis le oui de l'utilisateur.
