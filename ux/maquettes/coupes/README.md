# Coupes nationales : maquettes (18 décembre 2026)

Demande de l'utilisateur, 18 déc. : « prépare des maquettes pour l'intégration ce week-end des coupes
nationales (des 5 grandes nations), mention spéciale si tu arrives à mettre dans "explorer" la
possibilité de voir le tableau final. »

Document montré à l'utilisateur : https://claude.ai/artifact/N96HCW7gH8FUtemdcFsMr5
Étude du périmètre : `perimetre/etudes/2026-12-18-coupes.md`.

**État au 19 décembre : validées par l'utilisateur.** « oui pour l'arbre et la coupe de son pays par défaut » :
1. le tableau final est un arbre à partir des 8es, avec les sigles des clubs sur téléphone ;
2. par défaut, chacun reçoit la coupe de son pays avec sa ligue (FR Coupe de France, GB FA Cup, ES Coupe
   du Roi, IT Coupe d'Italie, DE Coupe d'Allemagne quand elle aura une chaîne) ; les autres, et la
   Carabao Cup, restent dans « + Ajouter des ligues ».

Confié à t1q le 19 déc. La version publique attend mon bon puis le oui de l'utilisateur.

Les images (`*.png`) et les pages (`*.html`, rendues avec la feuille de style du site en ligne) sont
dans ce dossier. Clubs réels ; **scores, dates, tirages et divisions inventés**.

## Ce que montrent les maquettes

| Fichier | Écran | À retenir |
|---|---|---|
| `hub-1280`, `hub-390` | /match/ | Groupe « Coupes nationales » après « Les cinq grands ». Une ligne par coupe : sigle, tour suivant, dates, « cette sem. ». « chez toi » sur la coupe du pays. |
| `cup-1280`, `cup-390` | page d'une coupe | Onglets « Les tours » / « Le tableau final » (`.tabs`, comme la NBA). Cartes = tours ; « tirage le … » si pas tiré. Bandeau vert = tour suivant. Division en petit après le club (N3, L2, L1). « Exploit : » à la place de « À ne pas rater » quand un club de division inférieure élimine un plus grand. Tirs au but sous le score (« 3-4 t.a.b. »). |
| `bracket-1280` | tableau final | Arbre 8es → finale, de gauche à droite. Case = lien vers la page du match. Vainqueur en blanc, perdant estompé. Match tiré non joué : pointillés et date. Tour non tiré : « Lens – Nice ou Rennes ». Onglet « dès les 8es » avant. |
| `bracket-phone-390` | tableau final, téléphone | Sigles aux couleurs des clubs à la place des noms : 4 colonnes dans 390 px, sans défilement latéral. Club sans sigle : 3 premières lettres sur gris. |
| `match-1280` | page de match | Sous le score : « Lens qualifié aux tirs au but (3-4) ». « Les deux clubs » (division en clair) remplace « Classement ». « Tour suivant » remplace « Prochain match ». Club sans page d'équipe : pas de lien. |
| `match-2legs-1280` | demi-finale retour | « Match retour · Barcelona qualifié, 3-2 sur les deux matchs » et lien vers l'aller. |
| `team-1280`, `team-390` | page d'un club | Filtre « Coupe de France · n », pastille carrée (ligue : rond plein ; Europe : anneau). Case « tour suivant » à côté du prochain match. |

Dans l'appli (Android TV, /web, /tv) : une coupe est une compétition comme les autres (puce, rangée,
« + Ajouter des ligues ») ; sur la carte, le tour remplace la journée (« 32es »). Pas de tableau dans
l'appli. Étiquettes du foot inchangées.

## Écarts avec l'étude du périmètre

- L'étude ajoute la **Carabao Cup** (EFL), absente des maquettes : même modèle, une ligne de plus.
- **Coupe d'Allemagne : aucune chaîne intégrable.** La ligne ne doit pas apparaître tant qu'il n'y a
  pas de vidéos.
- Les maquettes supposent une source pour les scores, les tours, les tirages et les divisions.
  L'étude ne porte que sur les chaînes. Sans cette source : pas de division, pas de « Exploit », pas
  de tableau ; la page d'une coupe se réduit aux tours déduits des vidéos.

## Suivi

- 19 déc., étape 1 (flux seul, branche coupes, 5abcfe5) : bon donné après trois réserves levées.
  - La Coupe de France manquait du flux d'essai : 7 matchs des 32es y sont maintenant rangés.
  - Avant les 32es, un match n'est gardé que si l'un des deux clubs est dans nos ligues.
  - Les chiffres sont retirés des noms de clubs. Les noms courts (« Versailles ») viendront avec les pages du site.
  - Publication : attend le oui de l'utilisateur, demandé par t1z.
- 19 déc. : étape 1 publiée (flux 1,46 Mo, 8 matchs de Coupe de France). Vu sur /web et /tv en « Tout », sans erreur.
  - Sigles des coupes sur /web (« COP » deux fois) : corrigés par t17 (829f4ff), pas encore sur le canal de test.
  - Noms des premiers tours sur /web : vus sur /web-test (8435a55), « 16es de finale · 16 matchs ».
- 19 déc. : DFB-Pokal ajoutée sur décision de l'utilisateur (branche pokal, 7c54e08, flux seul). Bon donné.
  - 18 matchs, vidéos Sky Sport DE, beIN FR et German Football, toutes ouvertes dans YouTube (embed refusé).
  - Sigles de division allemands acceptés : BL, 2. BL, 3. Liga, RL, OL.
  - Publication : attend le oui de l'utilisateur.
- 19 déc. : aperçus des pages des coupes relus (branche coupes, 50dc225, 13 pages et 3 arbres, fr/en/de, 1280 et 390).
  Fidèles aux maquettes, pas de débordement ni d'erreur. Sept reprises demandées avant le bon :
  1. la phrase « qualifié aux tirs au but » sous le score, pas dans le tableau ;
  2. division de Pontarlier (N2 chez nous, N1 dans le titre de beIN) ;
  3. choix de l'« Exploit » (division du battu, puis écart ; « t.a.b. » si score nul) ;
  4. anglais : « Round of 64 » comme l'appli, « Third round » pour la FA Cup et la Carabao Cup ;
  5. dates passées comme prochain rendez-vous (Coppa Italia) ;
  6. « 1 matchs · 1 versions » ;
  7. sigles de l'arbre en couleurs sur téléphone.
  Confirmé : noms français des coupes sur le site, noms d'origine dans l'appli.
- 19 déc. : pages des coupes reprises (d37b73e), relues, bon donné. Les sept reprises sont faites.
  - Pontarlier reste N2 : les deux pages de Wikipédia le disent, le titre de beIN diffère.
  - Les noms courts des clubs passent aussi dans le flux et les applis.
  - Reste non bloquant : dates de la Coupe d'Italie dans Explorer ; date du tirage.
  - Publication : attend le oui de l'utilisateur. La coupe du pays par défaut reste à part.
- 19 déc. : coupe du pays par défaut (coupes-home, 43d31c7), bon donné.
  - Vérifié sur /web public avec un flux modifié : FR, GB, ES, IT, DE ont 7 ligues, la coupe après les cinq grands et avant la Champions League.
  - US inchangé, liste personnalisée intacte. Place acceptée : la même que la MLS et la NBA aux États-Unis.
  - En Allemagne, la rangée DFB-Pokal arrive par défaut alors que toutes ses vidéos s'ouvrent dans YouTube.
  - t17 aligne sa table de secours. Publication : attend le oui de l'utilisateur.
- 19 déc. : pages des coupes et coupe du pays par défaut en ligne (main 524199a). Vérifié :
  - 18 pages (fr, en, de, es, it, ar, ja) à 1280 et 390, sans débordement ni erreur ; 668 liens internes, aucun cassé ;
  - /web FR, GB, DE, ES, IT et /tv FR, DE : 7 ligues avec la coupe du pays ; US inchangé.
  - Écart signalé à t1q, non urgent : en arabe les coupes gardent leur nom latin (« ملخصات COUPE DE FRANCE »), en thaï le nom est collé au mot précédent.
