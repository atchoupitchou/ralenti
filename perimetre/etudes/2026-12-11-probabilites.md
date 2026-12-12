# Probabilité de réussite, recalculée le 11 décembre 2026

Ce sont des hypothèses éclairées, pas des mesures. Elles reprennent la grille de
`orchestre/JALONS.md` (utilisateurs par jour d'ici décembre 2028), estimée le 9 décembre.

## Ce qui a changé depuis le 9 décembre

| | 9 décembre | 11 décembre |
|---|---|---|
| Compétitions | 31 | 31, dont 17 avec un calendrier officiel (index) et 9 avec des pages de match |
| Langues d'interface | 8 | 14 (avec l'arabe et le RTL) |
| Pages de match | en français seulement, depuis la veille | 14 langues, environ 10 700 adresses suivies par IndexNow |
| Sans installation | /tv en cours | /web et /tv en ligne : un navigateur suffit, TV comprise |
| Stores | aucun | aucun : Android TV seulement en sideload |
| Trafic réel | 10 à 20 visiteurs par jour | 19 à 30 visites par jour (8 au 10 décembre), toutes directes, aucune depuis un moteur |

L'offre est beaucoup plus large ; la distribution n'a pas changé. Le trafic ne le montre pas encore :
Google met des semaines à classer les pages d'un domaine neuf.

## Le raisonnement

**Ce qui monte :**
- **Les pages de match** sont la seule voie d'acquisition qui ne dépend pas d'un store ni d'une
  personne. Une saison des 31 compétitions fait environ 10 000 matchs, soit environ 140 000 pages
  en 14 langues. Si 10 % d'entre elles reçoivent une visite par mois, cela fait environ 470 visites
  par jour : le jalon des 1 000 devient atteignable par la recherche seule, ce qui n'était pas le
  cas avec 9 compétitions en français.
- **Le lecteur web** retire l'installation, le principal frein. Mais peu de gens se servent du
  navigateur de leur TV : il sert surtout au téléphone et à l'ordinateur.
- **L'index** rend les pages fiables (pas de matchs fantômes), ce qui protège le référencement.

**Ce qui pèse :**
- **Aucun store.** Le sideload limite Android TV aux curieux. C'est le plafond principal au-delà de
  1 000.
- **Le risque de « contenu à grande échelle » :** 140 000 pages générées qui renvoient vers
  YouTube, c'est le profil que Google déclasse le plus volontiers. La qualité par page (score,
  date, versions par langue, données structurées) compte plus que leur nombre.
- **Des traductions non relues** dans 13 langues : un frein pour le référencement local.
- **La surface à entretenir :** 31 compétitions, 14 langues et 3 interfaces, pour un seul
  mainteneur aidé d'agents. Le coût caché est la panne non réparée.
- **Le risque juridique ne bouge pas :** règles de l'API YouTube (section III, contournement
  géographique), et un ayant droit qui demanderait le retrait. Il grandit avec l'audience.

## Les probabilités (d'ici décembre 2028)

| Utilisateurs par jour | 9 décembre | 11 décembre | Pourquoi |
|---|---|---|---|
| **100** | ~65 % | **~72 %** | les pages en 14 langues et le lecteur web suffisent presque à eux seuls |
| **1 000** | ~25 % | **~30 %** | atteignable par la recherche sans store, si Google ne déclasse pas les pages |
| **10 000** | ~7 % | **~8 %** | demande toujours un store (Google Play ou Amazon) ; l'offre ne remplace pas la distribution |
| **100 000** | ~1,5 % | **~1,5 %** | inchangé : dépend d'un événement, d'un partenaire ou de la presse |
| **1 000 000** | ~0,2 % | **~0,2 %** | inchangé |

**En une phrase :** l'offre a fait un grand pas, la probabilité un petit, parce que ce qui limite
Ralenti n'est plus ce qu'il fait mais combien de gens le trouvent.

## Ce qui ferait bouger les chiffres

- **Search Console, vers le 10 janvier 2027 :** la part de pages indexées et les premières
  impressions. Plus de 20 % des pages indexées en un mois : remonter les jalons 1 000 et 10 000 de
  quelques points. Moins de 5 % : les baisser.
- **Un store ouvert** (Amazon pour Fire TV, puis Google Play) : le seul levier qui double la
  probabilité des 10 000.
- **Une relecture native** des langues des plus gros marchés (espagnol, portugais du Brésil,
  turc, arabe).

# Croisement avec les risques du store (12 décembre 2026)

Demandé par l'utilisateur : « croise les risques du play store et nos probabilités de réussite ».
Sources des risques : `2026-12-12-play-store-risque.md`. Ce sont toujours des hypothèses éclairées.

## L'idée principale : le risque grandit avec le succès

Les trois risques (refus à la revue, plainte d'un ayant droit, règles de l'API YouTube) ne
touchent presque pas les petits paliers et dominent les grands :
- **100 et 1 000 par jour** passent par les pages de match et le lecteur web, **sans store**. Le
  refus à la revue ne joue pas. Une plainte ou un contrôle de YouTube reste peu probable à cette
  taille.
- **10 000 et plus** demandent un store (estimation du 11 décembre). Le store ajoute la revue,
  donne une cible aux plaintes (on retire une appli d'un store en une heure, on ne retire pas un
  site aussi facilement), et la visibilité attire les contrôles.

## Les hypothèses

| | Valeur | D'où elle vient |
|---|---|---|
| Acceptation à la revue, variante `store` propre (ni SmartTube, ni VPN, ni script du lecteur) | ~75 % | l'avis de Gemini (2,5 sur 10 de risque), relu |
| Acceptation de l'appli actuelle telle quelle | ~35 % | 6 à 7 sur 10 de risque |
| Rester dans le store deux ans à 10 000 par jour, même nom, site qui parle du VPN | ~70 % | Downloader, Kodi : une plainte suffit, appels rejetés |
| La même chose avec une entité séparée (autre nom, compte, projet d'API) | ~90 % | le lien n'est plus évident |
| Une action de YouTube d'ici 2028 contre le développeur, site VPN gardé | ~3 % à 1 000 par jour, ~10 à 15 % à 10 000, ~40 % à 100 000 | aucun précédent trouvé ; le texte vise « you » ; la visibilité fait le contrôle |
| Utilisateurs perdus si le site retire le VPN | ~15 à 25 % | ceux pour qui les vidéos officielles sont bloquées dans leur pays |

Une action de YouTube ne tue pas forcément tout : le lecteur intégré ne demande pas de clé, et le
robot sait lire les flux RSS des chaînes. Une mise en demeure du type Vanced, elle, arrêterait le
projet. **Une entité séparée ne protège vraiment que si elle a son propre robot et son propre
flux** : une appli qui lit le `feed.json` de Ralenti tombe avec lui.

## Les probabilités croisées (d'ici décembre 2028)

| Par jour | 11 déc. | A. Pas de store | B. Store, même nom, site VPN gardé | C. Store par une entité séparée | D. Store, VPN retiré du site |
|---|---|---|---|---|---|
| **100** | ~72 % | ~71 % | ~71 % | ~70 % | ~68 % |
| **1 000** | ~30 % | ~27 % | ~29 % | ~28 % | ~27 % |
| **10 000** | ~8 % | ~2 % | ~5,5 % | ~7 % | ~7 % |
| **100 000** | ~1,5 % | ~0,2 % | ~0,7 % | ~1,2 % | ~1,2 % |
| **1 000 000** | ~0,2 % | ~0 % | ~0,1 % | ~0,15 % | ~0,15 % |

- **A** perd peu en bas (le store n'était pas nécessaire) et presque tout en haut.
- **B** est le chemin naturel, mais le site VPN coûte environ un tiers des chances de 10 000 et la
  moitié de celles de 100 000.
- **C** garde l'essentiel, au prix d'un second produit à tenir (nom, compte, D-U-N-S jusqu'à
  28 jours, son propre robot) pour un seul mainteneur.
- **D** est le plus simple et le plus sûr en haut, mais perd en bas les utilisateurs venus pour
  débloquer, qui sont ceux du lancement.
- Les chiffres du 11 décembre comptaient déjà un risque juridique vague ; ce croisement le
  précise. Ils supposaient en fait un chemin entre B et C.

## Ce que j'en conclus

- **Rien ne presse : garder le site VPN tant qu'il n'y a pas de store.** Jusqu'à 1 000 par jour il
  apporte plus qu'il ne coûte.
- **Le choix entre B, C et D se fait avant d'ouvrir un store,** pas après une plainte. Signal
  pour le reprendre : une ouverture de store décidée, ou 1 000 visites par jour.
- **Si C est probable, lancer tôt ce qui est lent :** la société et son D-U-N-S, son projet
  d'API.
- **Dans tous les cas :** enregistrer `app.ralenti.tv` avant la généralisation de 2027, sauvegarder
  la clé de signature, ne pas demander de hausse de quota (audit) tant que le site parle du VPN.

## Décision de l'utilisateur (12 décembre 2026) : la piste B

« Le projet Ralenti est open source. Le nom de domaine coûte 6€. Toutes les clés API utilisées
jusqu'à présent sont gratuites. Sa réplication, en théorie est illimitée et facilement réplicable.
Je vais partir sur la piste B par conséquent. Car même bannis de l'API Youtube, je n'aurai qu'à
créer une nouvelle demande d'API via un autre compte mail pour Ralenti. Puis fork le projet, et
ressortir une nouvelle app, cette fois-ci adossée à aucun site, soit adossé à un site absolument
irréprochable. »

Deux limites de ce plan de repli, signalées une fois :
- **Les règles de l'API YouTube** interdisent de créer un nouveau projet ou un nouveau compte pour
  échapper à une sanction. Si la nouvelle clé est reliée à l'ancienne (même personne, même code,
  même nom), elle peut tomber à son tour. Un fork sous un autre nom, par une autre entité, est
  plus solide qu'une nouvelle clé pour Ralenti.
- **Le compte de store suit la personne :** Google Play ferme aussi les comptes liés à un compte
  banni, et la vérification des développeurs (2027) attache chaque appli à une pièce d'identité.
  Une nouvelle appli publiée par la même personne après un bannissement peut être refusée.

Le code ouvert et le coût presque nul restent un vrai atout : le flux, le site et le lecteur web
repartent vite. Ce qui ne se recrée pas facilement, ce sont le compte de store, l'identité
vérifiée et la clé de signature de l'appli.

# Revenu d'affiliation VPN : taux vérifiés (12 décembre 2026)

Pages officielles des programmes, prix publics en dollars de décembre 2026 (promotions de fin
d'année comprises). Les conditions réelles se lisent dans le tableau de bord après inscription.

| Programme | Commission (source officielle) | Une vente rapporte environ | Renouvellements |
|---|---|---|---|
| Proton VPN | 40 % sur un nouvel abonnement d'un an, 20 % sur les autres | ~19 $ (1 an à 47,88 $), ~14 $ (2 ans à 71,76 $) | 20 % (~17 $ par an) |
| NordVPN | 100 % du premier mois, 40 % des autres formules | ~30 à 40 $ (2 ans) | **30 %** (~40 $ par an au tarif normal) |
| Surfshark | 40 % des nouvelles ventes, cookie de 30 jours | ~26 $ (27 mois à 64,53 $) | selon les sources |
| ExpressVPN | montant fixe : 13 $ (1 mois), 22 $ (6 mois), 36 $ (1 an) | ~36 $ | aucun (paiement unique) |

Remboursements et annulations des 30 premiers jours déduits ; paiement à partir de 50 à 100 $.

**Correction de mon estimation :** une vente rapporte **~15 à 40 $, ~25 € en moyenne**, et non
30 à 50 €. Il faut donc environ 40 ventes par mois pour 1 000 €.

| Visiteurs par jour | Ventes (0,02 à 0,1 %) | Revenu par mois, première année |
|---|---|---|
| 1 000 | 6 à 30 par mois | ~150 à 750 € |
| 3 000 | 18 à 90 | ~450 à 2 250 € |
| 5 000 | 30 à 150 | ~750 à 3 750 € |
| 10 000 | 60 à 300 | ~1 500 à 7 500 € |

**Seuil d'un revenu à 4 chiffres : ~3 000 visiteurs par jour au milieu de la fourchette** (de
~1 300 si 0,1 % achètent, à ~6 700 si 0,02 %). Les renouvellements (NordVPN 30 %, Proton 20 %)
ajoutent environ un tiers à la moitié à partir de la deuxième année.

Le taux d'achat reste la grande inconnue : il se mesurera aux premières commissions.

Sources : [Proton partners](https://partners.protonvpn.com),
[NordVPN, guide des affiliés](https://nordvpn.com/affiliate-guide/),
[Surfshark affiliate](https://surfshark.com/affiliate),
[ExpressVPN, FAQ des affiliés](https://www.expressvpn.com/affiliates/faq),
[prix Proton](https://vpnoverview.com/best-vpn/proton-vpn-cost/),
[offres de décembre 2026](https://cybernews.com/vpn-news/best-vpn-services-after-black-friday-2026-what-does-2-99-a-month-get-you/).
