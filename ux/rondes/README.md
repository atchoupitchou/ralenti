# La ronde du soir : comment elle se fait

Une ronde par soir (cron de 19:47 lancé par orchestre (t1z)). Une note par ronde dans ce dossier.

## Budget de requêtes (depuis le 23 déc. 2026)

La ronde du 22 déc. a fait environ 15 000 requêtes en une heure sur les pages, soit 20 % des Workers gratuits du jour. L'utilisateur, le 23 déc. : « on ne peut pas déjà dépenser des euros en frais d'hébergement en n'ayant même pas 100 utilisateurs par jour. »

- **Plafond : 1 500 requêtes vers ralenti.app par ronde.** Le script compte chaque requête vers ralenti.app et ses sous-domaines, et s'arrête à 1 500. Le total va dans la note de la ronde.
- **12 pages par ronde au plus**, chacune à une seule largeur. Les langues, les compétitions et les appareils changent chaque soir, à tour de rôle : 3 langues par soir, en commençant par celles vues le moins récemment. Chaque soir, une page lue jusqu'en bas dans une langue autre que le français ; /tv avec une identité de télé.
- **Pas de relevé de tous les liens.** Seuls les liens des pages visitées ce soir-là sont vérifiés, en HEAD, 50 au plus, une seconde entre deux. Le relevé complet a lieu au plus une fois par semaine, sur les adresses du sitemap (fichier local), pas en suivant les pages.
- **Une seconde entre deux pages.** Jamais `networkidle` sur /web ou /tv : la page interroge le flux en continu et la ronde attendrait pour rien. On attend `load`, puis 1,5 s.
- **Le flux et les vignettes YouTube ne se rechargent pas.** Un seul contexte de navigateur pour toute la ronde, sauf quand une langue ou un pays l'exige, pour garder le cache.
- **Rien pour la géolocalisation** : geo.ralenti.app est simulé dans le script, sans requête au Worker.
