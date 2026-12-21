# MMA : maquettes (19 décembre 2026)

Demande de l'utilisateur, 19 déc. : « prépare les maquettes de MMA ».
Étude du périmètre : `perimetre/etudes/2026-12-18-mma.md` (UFC, PFL, Oktagon, Cage Warriors).
Document montré à l'utilisateur : https://claude.ai/artifact/FEV47SSa8Byjo4qWuHmXEW

**État au 19 décembre : validées par l'utilisateur** (« je valide la maquette. »).
1. Pas de page par combattant, seulement un filtre : « oui, d'accord ».
2. Étiquette « Le combat entier », réservée au MMA : « ok ».
3. Limite du flux : « on continue à construire, quand on sera arrivé à 2mo, on avisera. »

Confié le 19 déc. à t1q (flux et pages, après les coupes) et à t17 (/web, /tv, au signal de t1q).
Le public attend mon bon puis le oui de l'utilisateur. Mesures de chargement selon la taille du flux :
demandées à t1q (appli, à chaque ajout) et à t17 (/tv et /web à 1,4, 2 et 3 Mo).

Noms des soirées tirés de l'étude ; **cartes, combats et résultats inventés**.

| Fichier | Écran | À retenir |
|---|---|---|
| `hub-*` | /match/ | Groupe « MMA » ; la ligne donne la prochaine soirée ; la recherche accepte un combattant. |
| `ufc-*` | ligue presque toute bloquée | Encadré « bloqué depuis la France » (absent là où ça passe) ; cartes du haut = soirées ; bloc « La soirée » pour les vidéos de toute la soirée ; seuls les combats avec résumé sont listés, le reste de la carte se déplie. |
| `cw-*` | ligue qui publie tout | Carte entière dans son ordre : combat principal, carte principale, préliminaires. Ligne : catégorie, « pour le titre », combattants, résultat au milieu (KO · R2, Soum. · R1, Déc. unanime), vainqueur en gras. |
| `fight-1280` | page d'un combat | Résultat en une phrase sous le titre ; « Le combat » (catégorie, résultat, bilans, salle, diffuseur) ; étiquettes court / long / « Le combat entier » ; « La soirée » en bas. |

Appli : chaque ligue est une compétition ; carte « Topuria – Tsarukyan », dessous « UFC 335 · Poids
légers » ; résultat masqué comme un score ; ordre de la carte ; par défaut chez personne.

À régler avant de construire : poids du flux avec le tennis (2 Mo), second relevé après PFL Lyon,
source Wikipédia des cartes, rattachement d'une vidéo à un combat, traductions.

## Suivi

- 19 déc., étape 1 (flux + appli Android, branche mma) : relue en trois passes (f64fb01, 0310e89, cbf0d45).
  - Choix de t1q acceptés : dix chaînes (la tchèque d'Oktagon attend) ; entrée « La soirée » à part, avant le combat principal ; ni « femmes » ni « pour le titre » sous la carte ; anciens combats, pesées et conférences non repris.
  - Ordre des noms : celui de l'affiche (titre de la chaîne de la ligue), jamais le tableau des résultats de Wikipédia, qui met le vainqueur à gauche.
  - « vs » à la place du tiret, dans l'appli et sur le site (écart voulu avec la maquette).
  - Rangée d'une ligue : dernière soirée dans l'ordre de la carte, puis les précédentes, 15 cartes au plus.
  - Sous la carte : « UFC 335 · Poids légers », « Fight Night · Poids moyens », « Fight Night · Mi-lourds » ; la catégorie seule dans la vue de la ligue, dont le titre de rangée porte la soirée et le jour.
  - Pas de pastilles devant les combattants. Gant dessiné (t17) à la place de 🥊, sauf dans les libellés des réglages.
  - Bon donné pour le canal de test, sous réserve du volume réel et du temps de passage.
- /web et /tv : prêts sur la branche web-mma (a028913), pas encore sur le canal de test.
- 19 déc., mesures réelles (e4b601d) : flux 1,57 Mo (+5 %), 103 entrées sur 15 soirées ; détail dans `ux/etudes/2026-12-19-temps-de-chargement.md`.
- 20 déc., décision de l'utilisateur : « pas besoin de créer de flux de test tant que notre audience reste en dessous de 100 users par jour. » Le MMA entre donc dans le flux public.
  - Essai : /web et /tv publics chargés avec le flux MMA. Rien ne casse et le MMA n'apparaît qu'en « Tout ».
  - Mais l'ancien code met ⚽ devant UFC, PFL, Oktagon et Cage Warriors, et écrit « Semaine du 8… » pour une soirée.
  - Deux conditions à mon bon public : web-mma (a028913) publié avec le flux ; une capture de l'appli Android publique actuelle lisant ce flux.
- 20 déc., étape 2 (pages d'Explorer, branche mma) : relue en deux passes (67d88d3, bcc48fb), bon donné.
  - Écarts acceptés, faute de source : pas de bilans, pas de diffuseur en France, pas de « il garde le titre » ; résultat « Vainqueur : Diego Lopes · KO · round 1 (0:58) ».
  - Encadré « bloqué » calculé (français seulement, quand moins d'un tiers des versions passe).
  - Reprises faites : « Dernière soirée · 5 déc. » quand la prochaine est inconnue ; pays par leur nom en français ; « 13 combats, 9 avec résumé » ; « Données : » ; villes en français.
- 20 déc. : l'appli publique 0.25.1 affiche mal le flux MMA sans casser (« UFC 335 vs » et pastille vide, ⚽, « Le match condensé »).
  - Ordre de publication convenu avec android : appli 0.26.0 et web-mma sur /web et /tv d'abord, puis le flux et les pages.
  - Reste avant la demande : mon bon sur /web et /tv (web-mma) sur le canal de test.
- 20 déc., section bêta du site (web-beta, 66ed539) : bon donné avec deux retouches (lien en double retiré, « Bêta » en pastille). Publique à la fusion, sur le oui de l'utilisateur.
- 20 déc., /web-test et /tv-test (web-mma, a916490) vérifiés avec le flux d'essai (1,57 Mo), en fr, en, ar : bon.
  - Sans MMA dans le flux, rien ne change. Aucune erreur, aucun débordement.
  - Deux retouches demandées à web (t17) avant la publication : « vs » au lieu du tiret ; « Soirées précédentes ».
  - Mes trois bons sont donnés (appli, pages d'Explorer, /web et /tv). Reste le oui de l'utilisateur.
- 20 déc. : MMA public (appli 0.26.0, /web, /tv, flux 103 entrées / 15 soirées / 1,54 Mo, pages d'Explorer). Vérifié en ligne sur /web, /tv et Explorer ; écarts signalés à android (t1q) : focus de #chercher, « Football data » hors du français. Appli non revue sur les vraies télés depuis le bon de test.
