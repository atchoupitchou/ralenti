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
- **Statut :** attend le compte de l'utilisateur.
