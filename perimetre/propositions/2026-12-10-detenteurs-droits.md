# Dire aux visiteurs qui détient les droits TV, par championnat et par pays

- **Proposée le :** 2026-12-10, par l'utilisateur (transmise par l'orchestrateur)
- **Type :** pays
- **Statut :** en ligne (pages par pays, 10 décembre 2026)

## L'idée
Le visiteur doit savoir qui détient les droits TV de quel championnat dans son pays, par exemple
« en France, la Ligue 1 est sur Ligue 1+ ». L'orchestrateur a précisé ce que ça demande :
- une recherche par championnat et par pays ;
- une mise à jour chaque saison ;
- un endroit où l'afficher ;
- une règle pour ne jamais afficher une information périmée.

Les trois modèles de l'étude du 10 décembre (ouvert, riche, fermé) peuvent expliquer pourquoi un
résumé est bloqué.

## Ce qu'on a trouvé

### Le flux connaît déjà une partie de la réponse, mais pas assez sûrement
Un diffuseur qui publie des résumés réservés à un pays est presque toujours le détenteur des droits
dans ce pays. Par exemple :
- CANAL+ pour la Ligue des champions en France ;
- CBS pour la Ligue des champions aux États-Unis ;
- NBC pour la Premier League aux États-Unis ;
- DAZN pour LaLiga en France ;
- beIN pour la Bundesliga en France ;
- Sky Sports pour la Premier League au Royaume-Uni ;
- CazéTV pour LaLiga au Brésil.

Le 10 décembre, ce calcul donne un diffuseur pour **85 des 192 cases** (8 grandes compétitions × 24
pays). Il ne suffit pas pour trois raisons :
- **Des trous.** Un détenteur peut ne rien publier sur YouTube : Ligue 1+ en France, DAZN en
  Allemagne, la plupart des pays d'Afrique et d'Asie.
- **De faux positifs.** Les vidéos de CANAL+ Sport Afrique s'ouvrent en France, sans qu'il soit le
  détenteur français. Les chaînes de clubs (Arsenal) sont comptées comme des diffuseurs.
- **Des droits partagés.** Ligue 1+ et beIN pour la Ligue 1, ou plusieurs diffuseurs pour la Ligue
  des champions selon les pays, ce que le flux ne sait pas dire.

Le flux sert donc de **contrôle**, pas de source.

### Une table tenue à la main, datée, qui s'efface d'elle-même
- **Où :** un fichier `perimetre/droits/2026-27.json`, tenu par périmètre comme les calendriers.
- **Format d'une case :**
  ```json
  {"ligue": "ligue1", "pays": "FR", "diffuseurs": ["Ligue 1+", "beIN SPORTS"],
   "jusqua": "2027-06-30", "verifie": "2026-12-12", "source": "https://…"}
  ```
- **Sources :** pour chaque compétition, la liste officielle des diffuseurs (UEFA, Premier League,
  LaLiga, DFL, Lega Serie A, LFP, NBA, EPCR publient la leur), croisée avec la presse. Une page
  par compétition couvre tous les pays d'un coup.
- **Ne jamais afficher une information périmée :**
  - une case dont la date `jusqua` est passée, ou vérifiée il y a plus de 12 mois, **n'est pas
    affichée** : le générateur la saute ;
  - la date de vérification est affichée à côté (« vérifié en décembre 2026 ») ;
  - chaque mois, le flux sert de contrôle : si le diffuseur qui publie dans un pays change, la case
    est signalée à périmètre pour être revérifiée ;
  - les échéances connues sont notées pour être revérifiées à l'avance. Par exemple : l'appel
    d'offres Ligue 1 2027-2032, la Ligue des champions 2027-2031 à partir de l'été 2027, la Pro
    League (DAZN contestée en arbitrage).

### Le volume
- **Première version :** les compétitions de L'essentiel et quelques autres (Premier League, LaLiga,
  Serie A, Bundesliga, Ligue 1, Ligue des champions, Ligue Europa, NBA), dans les 15 pays du site
  qui comptent le plus (FR, BE, CH, CA, US, GB, DE, ES, IT, PT, NL, BR, MA, JP, TH). Environ **120
  cases**.
- **Coût :** une à deux journées de recherche pour périmètre, puis environ une heure par mois de
  contrôle.
- **Ensuite :** le reste du périmètre (31 compétitions × 30 pays), par lots, en commençant par les
  championnats fermés, ceux où la question se pose le plus.

## Où l'afficher
1. **Pages par pays du site (`/vpn/pays/xx/`)** : une colonne « Diffuseur en {pays} » dans le
   tableau par compétition, à côté de « visibles » et de « le plus ouvert depuis ». C'est là que la
   question se pose, et c'est un contenu de plus pour le dossier Proton et les moteurs de
   recherche.
2. **Dans l'appli, sur un résumé bloqué** : l'écran « Bloqué ici » gagne une ligne, par exemple :
   > En France, la Ligue Europa est diffusée par CANAL+, qui ne publie pas ses résumés sur YouTube.
   > Ce résumé vient de Stan (Australie).

   C'est la réponse à « pourquoi bloqué ? ». Le modèle de la compétition (ouvert, riche, fermé)
   peut y ajouter une phrase d'explication.
3. **Page VPN :** un paragraphe sur les trois modèles, avec un lien vers les pages par pays. Pas de
   tableau en plus.

## Prudence
- Ralenti nomme des diffuseurs sans lien avec eux : c'est une information factuelle. Pas de logo,
  pas de lien d'abonnement pour l'instant. Un lien vers l'offre du diffuseur pourrait un jour
  devenir affilié (DAZN, CANAL+…), mais c'est une autre décision.
- Une case incertaine reste vide plutôt que fausse.

## Ce que ça touche
- **Périmètre :**
  - la table `droits/2026-27.json` et ses sources ;
  - le contrôle mensuel à partir du flux ;
  - les phrases sur les trois modèles, en français.
- **Web :**
  - la colonne dans les pages par pays (`vpn.py` lit la table et saute les cases périmées) ;
  - les traductions.
- **Android :**
  - la ligne sur l'écran « Bloqué ici » : la table doit voyager dans le flux, par exemple une clé
    `rights` ajoutée par le workflow ;
  - les chaînes dans les 9 langues de l'appli ;
  - c'est un ajout visible, donc une version mineure (0.x+1).
- **ux :** la relecture de la ligne sur l'écran « Bloqué ici », qui ne doit pas alourdir l'écran.

## Recommandation
D'abord la table sur les **8 grandes compétitions × 15 pays**, affichée dans les **pages par
pays**. Elle sert tout de suite au recours Proton, elle ne touche pas l'appli, et elle permet de
mesurer la tenue des données sur une saison. La ligne dans l'appli vient ensuite, quand la table a
passé un premier contrôle mensuel, avec l'avis d'ux.

## Décision
2026-12-10 : l'utilisateur suit la recommandation (« je suis la recommandation », transmis par
l'orchestrateur). Le plan :
1. Périmètre fait la table datée `perimetre/droits/2026-27.json` : 8 grandes compétitions × 15 pays,
   sans logo ni lien d'abonnement.
2. Web l'affiche dans les pages par pays, dans une colonne « Diffuseur en {pays} », en sautant les
   cases périmées.
3. La ligne sur l'écran « Bloqué ici » de l'appli vient après un premier contrôle mensuel et l'avis
   d'ux.

2026-12-10 : en ligne, publié par android (commit a630a1a, qui fusionne perimetre 1207e9c et web
30c476b). Vérifié en ligne sur `/vpn/pays/fr/`, `/en/vpn/pays/gb/` et `/vpn/pays/ch/`. La Ligue
Europa en France passe d'elle-même de CANAL+ à beIN SPORTS le 1er janvier 2027.

Suite :
- contrôle mensuel à partir du flux, le premier vers le 10 janvier 2027 ;
- compléter les 29 cases vides ;
- ensuite, la ligne sur l'écran « Bloqué ici », avec l'avis d'ux.
