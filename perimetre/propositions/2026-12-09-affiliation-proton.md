# Refus du programme partenaire Proton : analyse, recours, et base pour les autres affiliations

- **Proposée le :** 2026-12-09, par l'utilisateur
- **Type :** acquisition (revenus)
- **Statut :** acceptée (pages en cours)

## L'idée
Proton a refusé la candidature de Ralenti à son programme partenaire. L'utilisateur veut :
- comprendre pourquoi ;
- préparer un recours qui soit accepté ;
- en tirer une base pour les prochaines demandes d'affiliation : NordVPN, Surfshark, ExpressVPN
  et d'autres.

## La réponse de Proton (9 décembre 2026)
C'est un refus type, sans motif propre à Ralenti. Il cite trois causes habituelles :
1. le site n'est pas en ligne ;
2. le site n'a **aucun contenu sur les VPN** (ou les e-mails) ;
3. le contenu n'atteint pas **leurs critères minimaux de qualité**.

Proton exclut aussi les sites de codes promo, de revente, de fidélité et de cashback. On peut
demander un réexamen à partners@proton.me.

## Ce qu'un relecteur de Proton a vu sur ralenti.app (déduit, d'après le site en ligne)
| Cause citée | Ralenti aujourd'hui | Verdict |
|---|---|---|
| Site en ligne | oui, depuis le 5 décembre, en 12 langues | pas la cause |
| Contenu sur les VPN | **trois paragraphes** dans la FAQ de la page d'accueil (« Et le VPN, à quoi ça sert ? »). Le comparatif d'offres est **dans l'appli** (`/tv`, en JavaScript) : un relecteur ou un robot ne le voit pas. Aucune page consacrée aux VPN. Proton n'est nommé nulle part sur le site. | **cause probable n° 1** |
| Qualité | le site a quatre jours. Il n'a **ni mentions légales** (obligatoires en France), **ni politique de confidentialité**, **ni page « qui sommes-nous » ou contact**. Son but principal est de télécharger un APK hors store avec Downloader, ce qui peut sembler louche à un relecteur pressé. Le trafic est d'environ 35 à 50 vrais visiteurs par semaine (étude du 9 décembre). | **cause probable n° 2** |
| Exclusions (codes promo, cashback) | rien de tel | pas la cause |

Nos atouts, invisibles aujourd'hui pour Proton :
- **un vrai cas d'usage du VPN**, chiffré : en France, la Ligue des champions passait d'1 match
  visible sur 9 à 7 sur 9 avec les clubs. Selon le pays, 570 à 880 matchs sur 1 155 sont visibles
  (étude « seulement ici ») ;
- **uniquement des sources officielles** : aucun piratage, ce qu'un fournisseur de VPN tient à
  vérifier ;
- un public qui regarde **sur la TV**, alors que Proton VPN a une appli Android TV ;
- 12 langues, sans compte, sans publicité, et la transparence déjà écrite sur les liens
  d'affiliation.

**Le formulaire de candidature (d'après l'utilisateur, 10 décembre) :**
- adresse du site : `ralenti.app` ;
- audience : aucune déclarée, car le site avait deux jours.

Le recours peut donc donner un premier chiffre d'audience, sans contredire le formulaire.

## Plan d'action pour le recours

### 1. Avant d'écrire : rendre visible ce qui existe (web, site d'installation)
1. **Une page « VPN » sur le site**, dans toutes les langues, statique et lisible sans
   JavaScript :
   - à quoi sert un VPN pour les résumés : les chaînes officielles réservent leurs vidéos à certains
     pays, avec des exemples réels ;
   - le comparatif des offres, construit à partir de `feed.json › vpns` (prix, appareils, pays,
     remboursement, version gratuite, applis TV) ;
   - **Proton présenté honnêtement** : version gratuite, siège en Suisse, pas de journaux, code
     ouvert, appli Android TV ;
   - comment l'installer sur Android TV ou Fire TV, puis choisir un pays dans Ralenti ;
   - la mention d'affiliation, comme dans la FAQ.
2. **Des pages « ce qu'on voit depuis ton pays »**, construites à partir de nos données :
   - par exemple « Ligue des champions : résumés visibles en France, en Belgique, aux
     Pays-Bas… », mises à jour par le flux ;
   - c'est du contenu propre à Ralenti, sur les VPN, que personne d'autre n'a, et il est bon pour
     les moteurs de recherche ;
   - c'est le meilleur argument contre l'objection « pas de contenu VPN ».
3. **Pages légales et confiance :**
   - mentions légales ;
   - politique de confidentialité (Ralenti ne collecte rien de personnel ; Cloudflare Web
     Analytics, sans cookie) ;
   - une page « À propos » : qui fait Ralenti, pourquoi, uniquement des sources officielles, contact
     `contact@ralenti.app`.

   La politique de confidentialité sert aussi pour le store Samsung.
4. **Présenter l'appli web d'abord** : « Regarder dans le navigateur » à côté de « Installer sur
   la TV ». Le site paraît alors moins dépendre d'un APK.

### 2. Attendre un peu d'audience (utilisateur)
Le recours sera plus solide avec quelques semaines de trafic réel et un chiffre à donner. La prise
de contact avec Wiloo peut en apporter : on peut l'envoyer avant ou après le recours. **Recommandé :
écrire le recours dès que le point 1 est en ligne, sans attendre l'audience.** Une page VPN de
qualité suffit souvent à passer le filtre, et le chiffre d'audience se donnera honnêtement.

### 3. Le message de recours (à partners@proton.me)
Court, en anglais, avec les liens des nouvelles pages. **Version du 14 décembre 2026**, à envoyer
telle quelle : les chiffres sont ceux de la page France en ligne ce matin (mise à jour du 14 déc.).

Changements depuis la version du 10 décembre :
- le guide VPN existe en 14 langues (13 avant) ;
- les chiffres de la page France sont ceux du jour : Ligue des champions 48 matchs sur 74 (45
  avant), Ligue Europa 5 sur 72 (4 avant), et le total : 779 matchs récents sur 1 210 (64 %) ;
- une phrase sur le code ouvert, avec le lien GitHub (MIT) : Proton publie lui aussi son code, et la
  page GitHub est soignée depuis le 13 décembre.

L'audience n'y figure toujours pas. Du 7 au 13 décembre, Web Analytics compte 119 visites (France
59, États-Unis 29), dont 10 venues d'un moteur de recherche, et environ 25 vrais téléchargements de
l'APK. C'est encore trop peu pour servir le dossier, et Proton ne l'a pas demandé : on le donnera
s'ils le demandent, honnêtement.

> Subject: Re-evaluation request – Ralenti (ralenti.app)
>
> Hello Proton Partners team,
>
> Thank you for reviewing our application. When we applied, ralenti.app had been live for two
> days, so we declared no audience yet, and the site did not show enough VPN content. We have since
> added it:
>
> – a VPN guide in 14 languages: https://ralenti.app/vpn/ (English: https://ralenti.app/en/vpn/)
> (why football fans need a VPN to watch official highlights, how to set it up on Android TV and
> Fire TV, and an honest comparison in which Proton VPN's free tier, Swiss jurisdiction and
> open-source apps are presented);
> – "What you can watch from your country" pages (https://ralenti.app/en/vpn/pays/), updated daily
> from our own data for 30 countries. For example, from France, official highlights are available
> for 48 of 74 recent Champions League games, against 72 from the United States, and for 5 of 72
> Europa League games, against 72 from Australia (https://ralenti.app/en/vpn/pays/fr/);
> – legal notice, privacy policy and an About page.
>
> Ralenti is a free, ad-free and open-source app (MIT, https://github.com/atchoupitchou/ralenti)
> for TVs, phones and browsers. It gathers official match highlights published on YouTube by
> leagues, clubs and broadcasters, and never shows pirated content. When a video is blocked in the
> viewer's country, we explain why and how a VPN helps. Affiliate links will be clearly disclosed:
> none is affiliated today, and the page says so.
>
> Could you take another look at our application?
>
> Best regards,
> Antoine, Ralenti – contact@ralenti.app

## Base pour les prochaines demandes d'affiliation
Avant de postuler où que ce soit, Ralenti doit avoir :
- [ ] une page VPN de contenu, statique, dans toutes les langues ;
- [ ] les pages « ce qu'on voit depuis ton pays » ;
- [ ] mentions légales, politique de confidentialité, page « À propos » avec contact ;
- [ ] la mention d'affiliation sur chaque offre affiliée, dans l'appli et sur le site ;
- [ ] un chiffre d'audience honnête (Cloudflare : visites par semaine, pays, part TV et
  téléphone) ;
- [ ] une phrase sur la façon de promouvoir : contenu éditorial, écran de comparaison dans l'appli,
  pas d'achat de mots-clés sur les marques, pas de codes promo ;
- [ ] un statut pour toucher l'argent : les plateformes (Impact, CJ, etc.) demandent souvent une
  identité fiscale. C'est à voir avec la structure (micro-entreprise), déjà évoquée pour le store
  Samsung.

**Ordre conseillé :**
1. Proton, en recours : leur offre gratuite est la plus simple à recommander honnêtement.
2. Surfshark, l'offre la moins chère du comparatif.
3. NordVPN.
4. ExpressVPN.

Les conditions exactes de chaque programme (plateforme, trafic minimum, pays acceptés) **restent à
vérifier** avant chaque demande. Aucune n'est vérifiée dans cette fiche.

## Ce que ça touche
- **Web :**
  - la page VPN ;
  - les pages par pays, construites à partir du flux (il faudra sans doute un petit script, comme
    les pages de matchs) ;
  - les pages légales et « À propos » ;
  - la mise en avant de l'appli web.
- **Android :** publier le site, et peut-être générer les pages par pays dans le workflow du flux,
  comme `matches.py`.
- **Périmètre :**
  - les textes de la page VPN et des pages par pays, en français d'abord ;
  - les chiffres par pays ;
  - la fiche des programmes d'affiliation.
- **Utilisateur :**
  - le formulaire envoyé à Proton ;
  - les mentions légales (nom ou structure de l'éditeur, hébergeur) ;
  - l'envoi du recours.

## Recommandation
Ne pas répondre tout de suite à Proton. D'abord, publier la page VPN, les pages par pays et les
pages légales : une à deux journées de travail pour web et pour moi. Ensuite, envoyer le recours
ci-dessus. Ces pages servent aussi pour toutes les autres demandes d'affiliation et pour le store
Samsung.

## Décision
2026-12-10 : l'utilisateur lance la page VPN et les pages légales (« oui, lance les pages VPN et les
pages légales »). Périmètre a écrit les textes dans `perimetre/textes/` :
- `vpn.md` : la page VPN ;
- `pays.md` : les pages par pays ;
- `legal.md` : mentions légales, confidentialité, à propos.

Web les construit, android publie. Restent à l'utilisateur :
- l'identité de l'éditeur dans les mentions légales ;
- la phrase « qui le fait » ;
- le formulaire envoyé à Proton ;
- l'envoi du recours.

2026-12-10 : l'utilisateur envoie le recours **en début de semaine prochaine (lundi 14 décembre)**,
pour laisser l'audience progresser d'elle-même. Ce jour-là, périmètre :
- relève de nouveau les chiffres de la page France ;
- relève l'audience dans Web Analytics, en même temps que l'étude de trafic ;
- ajoute au texte une ligne d'audience si le chiffre aide le dossier.

2026-12-14 : après l’estimation de périmètre (environ une chance sur deux), l’utilisateur décide d’envoyer le recours aujourd’hui (« allons y alors »). Il l’envoie lui-même à partners@proton.me, avec la version du 14 décembre ci-dessus. Si Proton refuse, nouvelle demande vers la mi-janvier 2027, avec un chiffre d’audience.
