# Champions Cup et Challenge Cup de rugby, WSL (foot féminin anglais)

- **Proposée le :** 2026-12-08, par l'utilisateur (les deux pistes vérifiées du rapport d'onboarding)
- **Type :** compétition
- **Statut :** rugby accepté, WSL écartée de Ralenti

## L'idée

Ajouter les deux pistes que le rapport d'onboarding marque comme vérifiées : les coupes d'Europe
de rugby (Investec Champions Cup et EPCR Challenge Cup), et la Barclays Women's Super League.
Deux questions : les résumés sont-ils faciles à récupérer et complets, et le public de Ralenti
peut-il s'y intéresser ?

## Ce qu'on a trouvé

Mesuré le 8 décembre 2026 avec l'API YouTube, sur les 50 dernières vidéos longues de chaque chaîne.

| | Champions Cup et Challenge Cup | WSL |
|---|---|---|
| Chaîne | Investec Champions Cup & EPCR Challenge Cup (`UCqn9RhigXvnvVUkKm5iAjxg`), officielle, 143 000 abonnés | Barclays Women's Super League (`UCnQpt1UxLq00NFULxTDHMww`), officielle, 442 000 abonnés |
| Résumés | Chaque match, en deux versions : « Résumés vidéo » en français, visibles **en France seulement** ; « Extended Highlights » en anglais, **bloqués** en France, aux États-Unis, au Canada, en Australie, en Nouvelle-Zélande, au Japon et en Afrique du Sud | Chaque match (6 par journée, 12 clubs), environ 9 min, **visibles partout** sauf en Australie et en Norvège |
| Durée | Environ 10 min | 6 à 10 min |
| Intégrables | Oui | Oui |
| Délai | Le jour même (journée 1 : tout publié le 18 octobre) | Le jour même |
| Titres | « Club A v Club B \| Investec Champions Cup Résumés vidéo » : la compétition est toujours nommée | « Club A v Club B \| Barclays WSL 26/27 » : la compétition est toujours nommée |
| Bruit sur la chaîne | Beaucoup de rétrospectives et de compilations entre deux journées (« Clermont vs Leicester 2022 »), à écarter par l'année | Magazines, coupe de la Ligue (Subway Players Cup), un match entier par semaine (100 min) |

**Calendrier.**
- Rugby : 4 journées de poules (16-18 octobre, **11-13 décembre**, 8-10 et 15-17 janvier), huitièmes
  le 2-4 avril, demi-finales le 30 avril-2 mai, finales à Lyon les 21 et 22 mai 2027. La
  Champions Cup compte 24 clubs (12 matchs par journée) et la Challenge Cup 18 (9 matchs) : environ
  20 matchs par week-end de poules, une centaine sur la saison.
- WSL : de septembre à mai, 6 matchs par week-end, 132 sur la saison.

**Public.**
- Rugby : c'est le public de Ralenti tel que le rapport d'onboarding le décrit, celui du Top 14 et
  de l'équipe du dimanche. Les clubs du Top 14 jouent tous l'une des deux coupes, Bordeaux-Bègles
  vise un troisième titre, et la finale se joue à Lyon. Les résumés en français passent en France,
  donc l'appli les lit sans VPN. Les versions anglaises servent l'Irlande, le Royaume-Uni et
  l'Italie, mais pas l'Afrique du Sud, alors que ses clubs jouent la Champions Cup.
- WSL : public en croissance, déjà présent dans l'appli par la Premier League. En France, la
  demande est plus faible que pour le rugby : commentaires en anglais seulement, aucune chaîne
  française.

**Quota.** Environ 100 unités par jour et par chaîne, soit 200 pour les deux, sur 10 000 par jour.

## Ce que ça touche

D'après `AJOUTS.md`, section « Une compétition ». Tout est côté Android, et seulement dans le flux :
pas besoin d'une nouvelle version de l'appli, sauf pour le code court du rail TV.

1. `catalog.py` : deux ligues (`epcr`, qui regroupe Champions Cup et Challenge Cup, ou deux clés
   séparées, à décider ; `wsl`), deux `Source` officielles. La chaîne EPCR mélange le français
   et l'anglais : langue `multi` (détectée vidéo par vidéo, comme la Serie A), ou détection par
   « Résumés vidéo » et « Extended Highlights » dans le titre.
2. `classify.py` :
   - **WSL** : « wsl » et « women » sont aujourd'hui dans la liste des rejets (`classify.py`,
     ligne 158). Il faut une exception pour la source `wsl`, sinon tout serait rejeté.
     `KEYWORD_ONLY`, parce que les clubs portent les noms des clubs de Premier League.
   - **EPCR** : `KEYWORD_ONLY` (mêmes clubs que le Top 14 et la Premiership). Écarter les titres qui
     portent une ancienne saison (« 2016 », « 2022 », « 2025/26 ») et les compilations.
3. `teams.py` : 42 clubs de rugby (Top 14, Premiership, URC, plus les Cheetahs et les Lions
   sud-africains en Challenge Cup), dont beaucoup existent déjà pour le Top 14. 12 clubs WSL,
   dont London City Lionesses, qui n'existe pas en Premier League.
4. `rounds.py` : manches par date (poules 1 à 4, puis tours à élimination directe).
5. Tests sur de vrais titres, crawl local.
6. Appli : code court du rail TV, liste hors ligne.

Version : **0.7.0** si l'appli change (nouvelles compétitions visibles), sinon le flux suffit.

## Recommandation

**Ajouter les deux. Le rugby d'abord, avant la 2e journée de ce week-end (11-13 décembre).**

- Le rugby est le meilleur ajout pour le public actuel de Ralenti : français, déjà fan du Top 14,
  et servi sans VPN. Après ce week-end, il n'y a plus de match avant le 8 janvier.
- La WSL est l'ajout le plus simple techniquement : une chaîne officielle, complète, visible
  presque partout. Son intérêt pour le public français est moindre, mais elle coûte peu, et c'est la
  première compétition féminine de Ralenti.

## Décision

2026-12-08, l'utilisateur :
- **Champions Cup et Challenge Cup : oui.** Confié à l'agent Android, à faire avant la 2e journée
  (11-13 décembre).
- **WSL : non, pas dans Ralenti.** L'utilisateur pense à un projet à part, **Ralentie.app**, centré
  sur le sport féminin. La WSL en serait une base naturelle : sa chaîne est complète et visible
  presque partout.

## Sources

- [Dates de la saison 2026/27 et finales à Lyon (EPCR)](https://epcrugby.com/challenge-cup/content/epcr-confirms-lyon-2027-finals-and-202627-season-dates-with-investec-champions-cup-and-epcr-challenge-cup)
- [Calendrier des poules 2026/27 (Planet Rugby)](https://www.planetrugby.com/news/investec-champions-cup-2026-27-pool-fixtures)
