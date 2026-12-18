# Ce que touche chaque type d'ajout

Pour chiffrer une proposition avant de la lancer, et pour la passer aux autres agents sans rien
oublier. « Android » = agent de `main` (crawler, appli Android, pages de
matchs, releases) ; « web » = agent de la branche `web` (appli web, site d'installation). Leurs
adresses herdr sont dans le `CLAUDE.md`. Les versions suivent la règle du `CLAUDE.md` : le 2e chiffre pour ce que
l'utilisateur voit, le 3e pour les corrections.

**Toute proposition qui ajoute quelque chose au site ou aux applis dit si l'interface doit changer,**
avec l'avis d'ux (consigne de l'utilisateur, 11 décembre 2026 : « de manière générale, les ajouts sur
le site web doivent être accompagnés d'une réflexion sur la nécessité ou non d'une nouvelle interface
utilisateur. »). Une section « Interface » dans la proposition : ce que l'ajout change à l'écran,
« rien » compris, et ce qu'en pense ux. Quand l'ajout touche la mise en page, ux prépare des
maquettes et l'utilisateur choisit avant toute publication.

## Une compétition

Exemple suivi : Thai League 1, V.League 1, ASEAN Cup (8 décembre 2026, une demi-journée).

**Étude (périmètre)**
1. Chercher les chaînes : API YouTube `search` (pays, langue, depuis un mois), puis pour chaque
   candidate ses 50 dernières vidéos : part de résumés, durée médiane, pays autorisés
   (`regionRestriction`), intégrables (`status.embeddable`), délai de publication.
2. Officielle ou non ; doublons entre chaînes d'un même groupe.
3. Volume : matchs par semaine, part couverte, saison (dates de début et de fin, trêves).
4. Quota : environ 100 unités par jour et par chaîne ajoutée, sur 10 000.
5. Préréglages (décidés le 9 décembre 2026, détail dans `ux/etudes/2026-12-09-prereglages-ligues.md`) :
   dire dans lesquels elle entre. **L'essentiel** = les 5 grands championnats et la Ligue des
   champions ; **Scout** = tout le foot d'Europe et d'Amérique, plus l'Arabie saoudite, la
   Turquie et la J1 League japonaise (décidé le 9 décembre 2026) ; **Tout** = toutes. Dire aussi si elle devient « la ligue du pays » ajoutée d'office
   à L'essentiel et à Scout (exemple : TH → thaileague). Une compétition hors de ces règles (Qatar,
   Australie, Corée…) n'entre que dans Tout, sauf si l'utilisateur en décide autrement.
6. Langue (règle de l'utilisateur du 9 décembre 2026, transmise par ux) : si la langue officielle
   du pays de la ligue n'est pas encore une langue de Ralenti, **on crée la traduction** de l'appli
   Android, de l'appli web et du site. Ce sont alors les étapes de « Une langue d'interface »
   ci-dessous, avec en plus :
   - des polices qui ont l'écriture (le grec, le japonais et le coréen manquent aux nôtres ; l'arabe
     demande aussi une mise en page de droite à gauche) ;
   - la mise en page des textes longs ;
   - une relecture UX, et si possible une relecture par une personne de langue maternelle.

   Le dire dans la proposition, avec son coût.

**Travail (Android)**
1. `backend/highlights/catalog.py` : la ligue (`LEAGUES` : clé, nom, sport, couleur), les
   chaînes (`SOURCES`, `SHORT_NAMES`).
2. `backend/highlights/teams.py` : les clubs de la saison, avec toutes les graphies vues dans les
   titres (y compris dans d'autres écritures : thaï, arabe…).
3. `backend/highlights/classify.py` : mots-clés de la ligue (`LEAGUE_KEYWORDS`, ou `CUPS` pour une
   coupe), rejets (divisions inférieures, coupes nationales, jeunes, femmes, autres sports),
   `KEYWORD_ONLY` si ses clubs portent des noms de clubs d'autres sports.
4. `backend/highlights/rounds.py` : nombre de clubs (`SIZES`), début de saison si ce n'est pas
   le 1er août ; `matches.py` si football-data.org la couvre (manches, pages de matchs).
5. Tests sur de vrais titres (`backend/tests/test_classify.py`), crawl local sur une copie de la
   base de production, vérifier le nombre de clubs trouvés.
6. Appli : code court du rail TV (`ui/Home.kt`, `leagueCode`), liste hors ligne
   (`ui/Settings.kt`), ligues présélectionnées si elle devient la ligue d'une langue
   (`data/Prefs.kt`, `defaultLeagues`).
7. Site : rien (la liste des compétitions vient du catalogue) ; README si les totaux changent.
8. Release si l'appli change ; sinon le flux suffit (en ligne au passage suivant, 15 min).

**Travail (web)** : présélection par langue si besoin ; le reste (nom, couleur, clubs) vient du
flux.

## Une coupe nationale (en plus de « Une compétition »)

En cours : les coupes des cinq grands, à intégrer le week-end du 19–20 décembre 2026. t1z
coordonne ; android part des études de scope et des maquettes d'ux.

- **Les chaînes :** `perimetre/etudes/2026-12-18-coupes.md`.
  - À ajouter : FA Cup, EFL (Carabao Cup), RFEF (Copa del Rey).
  - Déjà suivies : Serie A pour la Coppa Italia, beIN FR pour la Coupe de France.
  - Pas de Coupe d'Allemagne : aucune chaîne intégrable.
- **Les tours, affiches, scores, tirs au but, dates, tirages et divisions :** Wikipédia, une page
  par coupe et par saison, lue par l'API MediaWiki comme le tennis et la Süper Lig. Le détail est
  dans `perimetre/methodes/fiches/coupes.md`.
  - **Pages anglaises** pour la FA Cup, la Carabao, la Copa del Rey et la Coppa Italia (modèle
    `Football box collapsible`).
  - **Page française** pour la Coupe de France (modèle `Feuille de match`) : la page anglaise a
    ses 32es vides.
  - **Divisions :** le niveau entre parenthèses après chaque club, « (3) », que la fiche traduit
    en sigles (N3, L2, L1…).
  - **Qualifié :** il est en gras. Les tours pas encore joués s'écrivent « A or B », ce qui donne
    le tableau final des maquettes.
- **Les maquettes :** `ux/maquettes/coupes/` (branche `ux`, ce02024), pas encore validées par
  l'utilisateur. Deux questions sont en attente : le tableau en arbre, et la coupe du pays par
  défaut.
- **Ce que la source ne donne pas :** un identifiant de match stable, sauf la feuille FFF pour la
  Coupe de France, et une date de tirage structurée (« tirage à venir » quand la phrase manque).

## Une langue de commentaire

1. Android : `LANGUAGES` dans `catalog.py`, mots d'un résumé dans la langue
   (`_HIGHLIGHT_RE`, `_EXTENDED_RE`…), et si l'écriture n'est pas latine, `normalize()` doit la
   garder.
2. Appli : `deviceLanguage()` et `defaultLeagues()` (`data/Prefs.kt`), nom et drapeau
   (`ui/Settings.kt`).
3. Web : même chose côté web (`FEED_LANGS`, drapeaux).
4. Pages de matchs : nom de la langue en français (`docs/site/matches.py`, `LANG`).

## Une langue d'interface

Exemple suivi : thaï et vietnamien (0.6.0).

1. Appli Android : `res/values-xx/strings.xml` avec toutes les clés de `values/`, `xx` dans
   `resourceConfigurations` (`tv/app/build.gradle.kts`, sinon Android ignore les textes) et dans
   `res/xml/locales_config.xml`.
2. Polices : Barlow et Big Shoulders couvrent le latin et le vietnamien, pas le thaï ni l'arabe ;
   vérifier le rendu (police système de repli, hauteur de ligne).
3. Appli web : ses propres textes, plus ceux qu'elle reprend de l'Android.
4. Site (agent web) : un bloc de textes dans `docs/site/build.py` (`LANGS`, `T`, `LANG_HINT`), puis
   `python3 docs/site/build.py`. Après publication depuis `main`, vider le cache Cloudflare de
   la nouvelle page.
5. Règle du `CLAUDE.md` (« every string exists in all N »), README.
6. Relecture par une personne de langue maternelle, avant toute communication dans le pays.

## Une chaîne seule

1. Étude : comme pour une compétition, points 1 et 2.
2. Android : une ligne `Source(...)` ; si sa description commence par une pub, la marquer
   `check_description=False` ; graphies des clubs qui manquent.
3. Vérifier dans un crawl local que ses vidéos arrivent dans les bons matchs.

## Une plateforme (TV, magasin d'applis…)

1. Étude : part de marché dans les pays visés, ce que le navigateur ou le système sait lire
   (lecteur YouTube intégré, télécommande), règles du magasin (contenu YouTube, mises à jour
   hors magasin).
2. Selon le cas : appli web (agent web), APK (agent Android), ou nouvelle cible.
3. Site (agent web) : une puce d'appareil et ses étapes d'installation (`docs/site/build.py`, 8 langues).

## Un pays ou un marché

1. Langue d'interface et de commentaire (voir plus haut).
2. Compétitions locales, chaînes locales, et ce qui passe dans ce pays parmi les chaînes déjà
   suivies (pays autorisés des vidéos du flux).
3. Ligues présélectionnées pour la langue.
4. Comment les utilisateurs de ce pays installent des applis sur leur TV.

## Une façon de trouver des utilisateurs

1. Étude : où sont les gens visés, ce que ça coûte, ce que ça demande à l'appli ou au site (pages
   de matchs, référencement, liens à partager…).
2. Rien ne part en public sans l'accord de l'utilisateur.
