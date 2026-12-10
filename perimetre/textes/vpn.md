# Page `ralenti.app/vpn/` — textes (français, à traduire dans les 12 langues du site)

Rédigé par périmètre le 10 décembre 2026, pour le recours auprès de Proton et pour les autres
programmes d'affiliation (voir `perimetre/propositions/2026-12-09-affiliation-proton.md`).

**Règles de la page :**
- elle est **statique**, lisible sans JavaScript ;
- elle est **liée depuis le menu et le pied de page** ;
- elle a un titre et une description pour les moteurs de recherche et les aperçus de partage.

Les chiffres entre `{{ }}` viennent du flux au moment de la génération, car ils changent chaque jour.
Les exemples ci-dessous sont ceux du 10 décembre 2026.

---

**Titre (balise title) :** VPN et résumés de foot : pourquoi certaines vidéos sont bloquées, et comment les voir — Ralenti

**Description :** Les chaînes officielles réservent une partie de leurs résumés à certains pays. Ce qu'on voit depuis ton pays, quand un VPN aide, et quelles offres marchent sur la TV.

## Pourquoi certains résumés sont bloqués chez toi

Les résumés que montre Ralenti sont publiés sur YouTube par les ligues, les clubs et les chaînes de
télé qui ont les droits. Beaucoup de ces chaînes n'ouvrent leurs vidéos que dans le pays où elles
ont acheté les droits. Par exemple, Sky Italia pour l'Italie, CBS pour les États-Unis, CANAL+ pour
la France.

Résultat : le même match peut avoir cinq résumés officiels, et aucun visible là où tu es.

**Aujourd'hui, depuis {{pays}}**, Ralenti trouve un résumé visible pour **{{n_visibles}} matchs sur
{{n_total}}** ({{part}} %). Pour la Ligue des champions : **{{ucl_visibles}} sur {{ucl_total}}**.
Depuis les États-Unis, c'est {{ucl_us}} sur {{ucl_total}}.

*(Le 10 décembre 2026, depuis la France : 810 matchs sur 1 285, et 45 sur 74 en Ligue des champions
contre 72 sur 74 depuis les États-Unis.)*

→ [Ce qu'on voit pays par pays](/vpn/pays/)

## Ce que fait Ralenti, sans VPN

Pour chaque match, Ralenti cherche d'abord une version **visible dans ton pays**, dans ta langue si
possible. Le réglage **Local** (par défaut) ne montre que les matchs que tu peux regarder là où tu
es. Le réglage **International** montre tout, et signale par un cadenas les vidéos bloquées chez
toi.

Ralenti ne contourne rien lui-même. Il ne montre que des vidéos officielles, jamais de copie
piratée.

## Quand un VPN aide

Un VPN fait passer ta connexion par un serveur dans un autre pays. YouTube te voit alors là-bas, et
les résumés réservés à ce pays s'ouvrent.

C'est utile :
- **en voyage**, pour retrouver les résumés de chez toi ;
- **quand ton pays n'a pas de chaîne officielle** pour une compétition ;
- **pour un résumé plus long ou dans une autre langue** que celui publié chez toi.

Avant de t'abonner, vérifie que l'usage d'un VPN est permis là où tu vis, et que les conditions des
services que tu regardes l'acceptent.

## Sur la TV, en trois étapes

1. Installe l'appli du VPN sur ta TV Android, ta Google TV ou ton Fire TV (toutes les offres
   ci-dessous en ont une), ou sur ta box ou ton routeur.
2. Choisis un pays, par exemple les États-Unis pour la Ligue des champions ou l'Italie pour la
   Serie A.
3. Ouvre Ralenti : il détecte le pays de ta connexion et propose les résumés qui s'y ouvrent.

## Les offres comparées

Tableau construit à partir de `feed.json › vpns`, vérifié chaque mois. Colonnes :
- prix mensuel sur la durée la plus longue ;
- appareils en même temps ;
- pays des serveurs ;
- remboursement ;
- version gratuite ;
- applis TV.

| | Proton VPN | Surfshark | NordVPN | ExpressVPN |
|---|---|---|---|---|
| … | (valeurs du flux) | | | |

**Ordre des offres (tableau et avis) :** d'abord celles qui ont une version gratuite, puis du
moins cher au plus cher ; à prix égal, ordre alphabétique. Calculé depuis le flux. Phrase sous le
tableau : « Rangées ainsi : d'abord les offres avec une version gratuite, pour essayer sans payer,
puis de la moins chère à la plus chère. » Le 10 décembre 2026, ça donne : Proton VPN (gratuit),
Private Internet Access (1,99), ExpressVPN (2,49), Surfshark (2,49), NordVPN (3,49).

**Notre avis, en une ligne chacun :**
- **Proton VPN** : la seule offre avec une **version gratuite** sans publicité. Siège en Suisse, pas
  de journaux d'activité, applis au code ouvert. Bon premier essai, et une appli Android TV.
- **Surfshark** : sans limite d'appareils, applis sur toutes les TV.
- **NordVPN** : rapide et très répandu, le plus de pays.
- **ExpressVPN** : le plus simple à prendre en main.
- **Private Internet Access** : le moins cher, sans limite d'appareils.

(Les avis s'appuient sur `vpns.offers[].perk` du flux : unblock, devices, simple, privacy, cheap.
Si une offre entre dans le flux, elle reçoit une ligne, sinon elle n'apparaît pas.)

**Liens et transparence.** Les liens mènent aux sites officiels. *Aujourd'hui, aucun n'est
affilié : Ralenti ne touche rien.* Si l'un le devient, il portera la mention « lien affilié », ici
et dans l'appli. Le classement ne dépend pas de l'affiliation.

## Questions

**Ralenti est-il gratuit ?** Oui, sans pub et sans compte. Un VPN n'est pas nécessaire pour
l'utiliser.

**Est-ce légal ?** Ralenti ne montre que des vidéos publiées par leurs ayants droit. L'usage d'un VPN
est légal dans la plupart des pays ; certains services l'interdisent dans leurs conditions.

**Ralenti sait-il où je suis ?** Il lit seulement le pays de ta connexion, pour savoir quelles vidéos
s'ouvrent. Rien n'est envoyé ni gardé à ton sujet (voir la
[politique de confidentialité](/confidentialite/)).
