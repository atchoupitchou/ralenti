# Communauté : bots sur X, Threads, Bluesky, et un Discord

- **Proposée le :** 2026-12-10, à la demande de l'utilisateur (« stratégie de communauté, réfléchis
  à un bot sur twitter, sur thread ou encore un discord »)
- **Type :** acquisition
- **Statut :** acceptée : Threads et Bluesky la semaine du 14 décembre (Threads peut-être avant), puis Discord

## Ce qu'on a à publier
Le flux sait, chaque quart d'heure, qu'un résumé officiel vient de sortir, pour quel match, dans
quelles langues et dans quels pays. Chaque match a sa page (`ralenti.app/match/…`), avec un titre
explicite.

- **Volume :** une cinquantaine de matchs par jour le week-end (57 le samedi 5 décembre, 54 le
  dimanche), une quinzaine en semaine.
- **Le bon lien à partager :** la page de match de Ralenti plutôt que YouTube. Elle montre toutes
  les versions et celle qui passe dans le pays du lecteur, ce qui est notre différence. Elle nous
  apporte aussi du trafic et des liens pour les moteurs.

Un bot qui publie chaque match noierait n'importe quel fil. Il faut donc trier :
- **par compétition :** une rubrique ou un fil par ligue, pour qu'on s'abonne à la sienne ;
- **par importance :** les grosses affiches tout de suite, le reste dans un récapitulatif du soir.

## Les plateformes
| | X (Twitter) | Threads | Bluesky | Discord |
|---|---|---|---|---|
| Coût de l'API | **payant** depuis février 2026 : environ 0,015 $ par message, **0,20 $ avec un lien** ([Blotato](https://www.blotato.com/blog/twitter-api-pricing), [Outstand](https://www.outstand.so/blog/x-api-pricing)) | gratuit, environ 250 messages par jour et par compte ([Meta](https://developers.facebook.com/documentation/threads/overview)) | gratuit, très large (des milliers de messages par jour) ([Bluesky](https://docs.bsky.app/docs/advanced-guides/rate-limits)) | gratuit (bot ou simple webhook) |
| Bots acceptés | oui, en se déclarant automatisé | pas de règle propre trouvée | **bienvenus** s'ils se déclarent « bot » et ne répondent qu'à qui les mentionne ([Bluesky](https://docs.bsky.app/docs/starter-templates/bots)) | oui, sur son propre serveur |
| Public foot | le plus grand, mais en recul | grand, lié à Instagram | petit, mais actif et ouvert aux bots | une communauté à animer |
| Ce que ça demande | un compte, une carte de paiement | un compte Instagram, une appli Meta validée | un compte | un serveur, de la modération |

Pour X, à 0,20 $ par message avec lien, 10 messages par jour coûtent environ 60 $ par mois. Un
seul récapitulatif par jour en coûte 6.

## Les audiences (estimations, décembre 2026)
| | Utilisateurs par mois | Utilisateurs par jour | Tendance |
|---|---|---|---|
| **Threads** | ~500 M (Meta, juin 2026) ; **41 M dans l'UE** (chiffre DSA, 1er semestre 2026) | ~150 M (Meta, octobre 2025) | en hausse ; dépasse X en usage quotidien sur mobile depuis janvier 2026 |
| **X** | ~550 M en comptant Grok (dépôt S-1 de SpaceX, mars 2026) ; ~300 M pour l'appli (Similarweb) | ~124 M sur mobile (Similarweb, juillet 2026) | stable ou en léger recul |
| **Bluesky** | ~10 M sur mobile (Similarweb, juin 2026) ; 46 M de comptes créés | ~3 M | **en baisse** : −27 % sur un an, moitié de son pic de fin 2024 |

Sources :
- [Engadget, Threads à 150 M par jour](https://www.engadget.com/social-media/threads-reaches-150-million-daily-users-and-is-ramping-up-ads-214259945.html) ;
- [MacRumors, Threads devant X sur mobile](https://www.macrumors.com/2026/01/19/threads-usage-overtakes-x-on-mobile/) ;
- [eMarketer sur X](https://www.emarketer.com/content/x-outlasting-its-would-be-replacements) ;
- [Gigazine sur Bluesky](https://gigazine.net/gsc_news/en/20260812-blueskys-active-user/).

Aucun de ces chiffres n'est audité : Meta ne publie pas de compte vérifié, et Bluesky ne publie
pas ses actifs.

**Ce que ça change :** Threads touche environ 50 fois plus de monde par jour que Bluesky. Il
devient la cible principale. Bluesky reste un essai presque gratuit, puisque le même script
publie sur les deux.

## Ce que je propose
1. **Threads et Bluesky ensemble :** le même script publie sur les deux. Threads apporte
   l'audience, mais demande un compte Instagram et la validation de l'appli par Meta, ce qui
   prend du temps. Bluesky démarre tout de suite : gratuit, sans validation, accueillant pour les
   bots. Un compte `ralenti`
   en français et un en anglais, avec deux sortes de messages :
   - une affiche par message, pour les grandes compétitions (L'essentiel : 5 championnats et la
     Ligue des champions) : « Résumé Rennes – Brest, Ligue 1 : 6 versions, celle qui passe en
     France », avec le lien vers la page du match ;
   - un récapitulatif chaque soir pour le reste : « Les résumés du jour », avec un lien vers la
     journée.

   C'est un banc d'essai pour régler le ton, le volume et les spoilers.
2. **Discord, un petit serveur :**
   - un salon par compétition, rempli par un webhook (on rejoint les salons de ses ligues) ;
   - un salon « retours » et un salon « testeurs » pour le canal de test.

   Le Discord sert surtout à trouver **des testeurs et des relecteurs de langue maternelle** :
   arabe, japonais, thaï, vietnamien, grec. Ce manque revient dans chaque proposition de langue.
   La modération est la charge réelle : commencer petit, sur invitation depuis l'appli et le site.
3. **X, plus tard, et peu :** au plus un récapitulatif par jour, à cause du prix des liens. À
   revoir si les autres plateformes montrent que ça prend.

## Règles des messages
- **Spoilers.** Le score figure dans le titre de nos pages. Sur les réseaux, on publie **sans le
  score** : « Résumé Rennes – Brest, Ligue 1 ». La page le donne, mais celui qui n'a pas vu le
  match choisit de cliquer. C'est cohérent avec le mode sans spoiler de l'appli.
- **Images.** Les pages de match n'ont pas d'image d'aperçu (`og:image`). Il faut une **carte à
  nous** : les noms des équipes et la compétition, sur fond Ralenti. Pas de miniature YouTube, qui
  appartient à la chaîne, ni d'écusson, qui est une marque.
- **Rythme.** Au plus quelques messages par heure et par compte. Pas de réponse automatique,
  sauf quand quelqu'un mentionne le bot.
- **Langue.** Le français et l'anglais d'abord. Les autres langues seulement si un compte
  dans cette langue prend.
- **Ton.** Factuel. Le bot annonce, il ne commente pas. Les échanges avec la communauté restent
  humains.

## Ce que ça touche
- **L'utilisateur :** créer les comptes (Bluesky, Instagram et Threads, Discord, plus tard X), et
  décider s'il apparaît en personne ou seulement sous le nom « Ralenti ».
- **Android :** un script dans le workflow du flux, comme IndexNow : il repère les nouveaux
  résumés, publie sur Bluesky (et plus tard Threads), et envoie les webhooks Discord. Les clés
  vont dans les secrets GitHub. Un échec ne bloque jamais la publication du flux.
- **Web :** la carte d'aperçu `og:image` des pages de match, faite avec android puisque les pages
  sont les siennes. L'accueil et l'appli mentionnent les comptes.
- **Périmètre :** les modèles de messages dans les deux langues, la liste « grosses affiches »,
  puis une mesure par mois (abonnés, clics venus de chaque réseau dans Cloudflare).
- **ux :** relire la carte et le ton.

## Recommandation
Viser **Threads** pour l'audience, en démarrant **Bluesky** pendant la validation de Meta, et ouvrir
un **petit Discord** pour les testeurs et les relecteurs. Tout cela sans frais, avec des messages
sans score et une carte d'aperçu à nous. Juger après un mois sur les clics dans Cloudflare. X
seulement si les chiffres le justifient.

## Décision
2026-12-10, l'utilisateur en direct : « oui, threads et bluesky d'abord, puis le discord. semaine
prochaine. peut-être avant pour threads ».

2026-12-15, l'utilisateur en direct : « j'ai créé un compte threads, "personne" n'utilise bluesky
en france ». **Bluesky abandonné** ; Threads seul, puis Discord. Compte : **@ralenti.app**.

**Ordre de marche :**
1. **L'utilisateur :**
   - crée le compte Instagram et Threads « Ralenti » ;
   - crée le compte Bluesky ;
   - crée l'appli sur developers.facebook.com, pour l'accès à l'API Threads.

   La validation par Meta est le délai le plus long : c'est pour cela que Threads peut partir
   plus tôt.
2. **Périmètre :** les modèles de messages et la liste des grosses affiches
   (`perimetre/textes/reseaux.md`).
3. **Android :**
   - le script de publication dans le workflow du flux, avec les clés dans les secrets GitHub ;
   - la carte d'aperçu `og:image` des pages de match.
4. **Le Discord** ensuite.

## Rythme de publication sans se faire bannir (vérifié le 14 décembre 2026)

Question de l'utilisateur : « vérifie le rythme auquel un robot peut poster sur ces réseaux sans se faire ban ».

**Les plafonds techniques sont loin de nous :**
- **Threads** (documentation de Meta) : 250 publications par compte sur 24 heures glissantes,
  par l'API. Un carrousel compte pour une. Les réponses ont leur propre plafond : 1 000 par 24 h.
  L'API donne l'usage en cours (`threads_publishing_limit`).
- **Bluesky** (documentation officielle) : un budget de points par compte, 5 000 par heure et
  35 000 par jour. Une publication coûte 3 points, soit environ 1 600 par heure et 11 600 par jour.
- **Notre volume** (flux, 1er–14 déc.) : 8 à 70 matchs avec résumé par jour, 60 à 70 les samedis et
  dimanches ; les résumés arrivent surtout entre 19 h et 23 h UTC, et en paquets les soirs de coupe
  d'Europe (une quinzaine en deux heures).

**Le risque de bannissement ne vient pas des plafonds mais de la détection du spam :**
- un compte neuf qui publie beaucoup dès le premier jour ;
- beaucoup de messages qui se ressemblent, tous avec un lien ;
- des interactions automatiques avec les autres : mentions, réponses, likes, abonnements. Bluesky
  demande qu'un robot ne réponde ou ne like que si on l'a mentionné, et range en spam les
  interactions en masse ou l'achat d'abonnés.

Pour Threads, Meta ne publie pas de règle chiffrée. Ce qui suit vient de retours d'utilisateurs :
on juge le compte sur son air humain et la répétition, et une restriction temporaire se lève en
quelques jours quand le comportement change.

**Le rythme recommandé :**

| Période | Threads | Bluesky |
|---|---|---|
| Semaines 1 et 2 (compte neuf) | 3 à 5 par jour : les grosses affiches seulement | 5 à 10 par jour |
| Ensuite, si rien n'est restreint | 10 à 15 par jour au plus | 20 à 30 par jour |
| Toujours | au moins 15 min entre deux messages, aucun la nuit (heure de Paris) | au moins 5 min entre deux messages |

- **Regrouper plutôt qu'aligner :** un message par journée et par ligue (« Premier League,
  J15 : 10 résumés ») avec un lien vers la page de la ligue. On publie ainsi 5 à 10 fois moins de
  messages, qui se ressemblent moins et apportent plus. Le match par match est réservé aux
  grosses affiches (`textes/reseaux.md`).
- **Varier les formulations :** plusieurs modèles par langue. Pas de mot-dièse en série.
- **Ne jamais interagir automatiquement** : ni réponse, ni like, ni abonnement, ni mention de
  clubs ou de diffuseurs.
- **Se déclarer robot :** l'étiquette « bot » sur Bluesky (dans les réglages du compte depuis
  mars 2026) ; une bio « compte automatique de ralenti.app » sur Threads.
- **Seulement l'API officielle**, jamais un navigateur piloté.
- **Surveiller :** l'usage renvoyé par l'API Threads et les erreurs 429 de Bluesky. Couper le
  script au premier avertissement ou à la première restriction, puis reprendre plus lentement
  plusieurs jours après.

Sources :
- [Threads, aperçu de l'API](https://developers.facebook.com/docs/threads/overview)
- [Threads, publications](https://developers.facebook.com/docs/threads/posts/)
- [Bluesky, limites de débit](https://docs.bsky.app/docs/advanced-guides/rate-limits)
- [Bluesky, règles de la communauté](https://bsky.social/about/support/community-guidelines)
- [Bluesky, robots et automatisation (miroir de la documentation)](https://deepwiki.com/bluesky-social/bsky-docs/3.3-bots-and-automation)
- [retour d'utilisateur sur une restriction Threads](https://postgun.ai/blog/threads-restricted-my-account-recovery-steps)
