# Fiche index : NBA (`nba`)

- **Sources étudiées** le 11 décembre 2026 :
  - **`cdn.nba.com`** (le calendrier en JSON du site de la NBA) répond 403 à un client qui n'est
    pas un navigateur. Il n'a pas de licence explicite. **Écarté** : on ne se fait pas passer pour
    un navigateur.
  - **TheSportsDB, clé gratuite :** limitée à 15 matchs par saison, donc inutilisable. Premium à
    environ 9 $ par mois.
  - **balldontlie.io :** une API publique, avec une offre gratuite sur compte (5 requêtes par
    minute, NBA comprise, données de base dont les matchs). Une saison fait environ 1 300 matchs,
    soit 13 pages de 100, largement dans la limite avec une mise à jour par heure. **Retenu, à
    vérifier.**
- **À faire par l'utilisateur :** créer un compte gratuit balldontlie avec `contact@ralenti.app`,
  puis ranger la clé dans `~/.config/ralenti/balldontlie.key` sans la montrer. Android la mettra
  aussi dans les secrets GitHub.
- **À vérifier avec la clé :**
  - les matchs de la saison en cours, avec l'heure en UTC et les deux équipes ;
  - les reports ;
  - le score dans les 2 heures ;
  - les conditions d'usage (affichage public, et usage commercial plus tard).
- **La « journée » de la NBA :** la semaine du mardi au lundi, comme dans l'appli. Elle servira à la
  règle de durée de vie des pages.
- **Secours :** TheSportsDB Premium, à environ 9 $ par mois.
- **Vérifié par android le 11 décembre 2026** (commit `6f381e0` sur index-mode) :
  - 251 matchs de J−30 à J+7, heure UTC exacte (00:00 UTC = 19 h à New York, pas une heure
    manquante) ; les 30 équipes correspondent à nos clés (leurs abréviations) ;
  - reports : champ `postponed` dans la source ;
  - scores finaux le soir même (statut Final) ;
  - conditions (www.balldontlie.io/terms, 20/10/2026) : usage personnel ou commercial permis, applis
    gratuites ou payantes, sans attribution, cache permis. **Interdit :** bâtir une API ou un flux
    de données sportives qui remplacerait le leur. Notre flux de résumés n'en est pas un ; à revoir
    si on publiait un jour un calendrier brut ;
  - limite de 5 requêtes par minute atteinte en essai (429) : le robot réessaie au passage suivant ;
  - rattachement sur 28 jours : 456 vidéos sur 456, 0 rejet. 166 → 169 matchs : 3 doubles
    rencontres fusionnées à tort sont séparées (BKN–OKC 1er et 3/12, MIN–POR 17 et 18/11, NYK–TOR
    15 et 18/11).
- **Reste :** le secret GitHub `BALLDONTLIE_KEY`, à ajouter par l'utilisateur (nos jetons n'ont pas
  le droit d'écrire les secrets), puis le oui de publication.
- **Statut :** prêt, attend le secret et le oui.
