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
