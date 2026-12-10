# Pages de match en anglais, puis dans les autres langues

- **Décision de l'utilisateur** (10 décembre 2026, relayée par t1z) : « oui, asap. »
- **Confié à :** android (t1q), qui possède `docs/site/matches.py`. La barre de site
  (`docs/site/sitebar.py`) est partagée avec web, qui est prévenu.
- **Statut :** en cours chez android (10 décembre 2026).

## Pourquoi
Les ~720 pages `/match/` n'existent qu'en français (`<html lang="fr">`, textes en dur). Or on y
arrive depuis Google, et on les partagera sur Threads et Bluesky. Le trafic du 10 décembre vient
pour moitié de l'étranger : États-Unis, Mexique, Hong Kong, entre autres.

## Ce qui change dans une page anglaise
1. **Adresses :**
   - `/en/match/<ligue>/<slug>/`, `/en/match/<ligue>/` et `/en/match/` ;
   - les mêmes slugs qu'en français : les noms d'équipes ne se traduisent pas ;
   - `sitemap-matches-en.xml`, ajouté à `robots.txt`.
2. **Liens entre langues :**
   - des `hreflang` réciproques `fr`, `en` et `x-default`, ce dernier vers l'anglais. Le français
     garde sa propre adresse canonique ;
   - un lien FR / EN dans la barre de site.
3. **Le point de vue « depuis la France » disparaît.** Les phrases « Depuis la France, aucune
   version ne passe sans VPN » et le classement `plays_here` sont faits pour un visiteur français.
   En anglais :
   - chaque version dit où elle passe (« Plays in 🇬🇧 🇮🇪 » ou « Plays everywhere ») ;
   - les versions en anglais d'abord, puis les versions qui passent partout, puis la durée ;
   - un petit script facultatif met en avant « Plays in your country » à partir du pays que donne
     déjà `geo.ralenti.app` (le Worker qu'utilise `/web`). Sans script, la page reste complète.
   - La phrase VPN et son lien vont vers la section VPN de l'accueil anglais (`/en/#vpn`), ou
     vers le guide anglais quand il existe, avec la même règle qu'en français (décision du
     10 décembre : le site garde ses mentions des VPN).
4. **Les textes :**
   - noms de compétition en anglais (`league_names`), avec « the » selon la ligue ;
   - dates au format anglais (`Saturday 13 December 2026`), heure en UTC avec mention ;
   - journées et tours (« Matchday 15 », « Round of 16 ») ;
   - titre et description, et `og:locale` en `en_GB` ;
   - les fils d'Ariane (« Matches ») et les données structurées (`inLanguage`) ;
   - la ligne du diffuseur : retirée en anglais, car c'est le diffuseur français.
5. **Ce qui ne change pas :** les miniatures, les stades (`stades.json`), le score, les liens vers
   les vidéos.
6. **À la mise en ligne :** IndexNow pour les nouvelles adresses, et `llms.txt` signale les pages
   anglaises.

## Ensuite
Une langue à la fois, avec la même mécanique : la liste de textes devient un tableau par langue.

**Ordre proposé**, selon les audiences et les ligues couvertes :
1. espagnol (LaLiga, Liga MX, Argentine ; visites du Mexique) ;
2. portugais (Liga Portugal, Brasileirão) ;
3. allemand ;
4. italien ;
5. puis les autres langues du site.

Chaque nouvelle langue multiplie le nombre de pages par une de plus. Ce n'est pas un problème pour
GitHub Pages, ni pour la construction : environ 720 pages par langue.

## Vérification (ux)
- Trois pages anglaises, une par sport, sur téléphone et sur ordinateur.
- Les `hreflang` validés.
- La page de ligue et la page `/en/match/`.
