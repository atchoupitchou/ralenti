# Option « seulement les vidéos visibles ici »

- **Proposée le :** 2026-12-08, par l'utilisateur
- **Type :** réglage
- **Statut :** en ligne

## L'idée
Un réglage pour ne pas afficher les vidéos réservées à d'autres pays, et ne garder que ce qui se
regarde dans le pays où l'on se trouve.

## Ce qu'on a trouvé
- Les deux applis connaissent déjà le pays où YouTube nous place : Android le demande à
  YouTube (`Geo.kt`), le web à Cloudflare. Ce pays suit le VPN. Chaque vidéo du flux porte ses pays
  (`region`), toutes vérifiées dans le flux du 8 décembre au soir (3 723 sur 3 723).
- Aujourd'hui, une vidéo bloquée reste affichée. L'ouvrir propose un VPN, d'autres versions, ou
  de lancer quand même.
- Matchs qui restent avec l'option, sur 1 155 dans le flux :

  | Pays | FR | BE | NL | DE | ES | IT | PT | US | BR | TH | VN |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | Matchs | 669 | 621 | 625 | 569 | 616 | 680 | 601 | 676 | 700 | 880 | 607 |

  Les championnats tiennent bien : par exemple Ligue 1 38 sur 38 en France, Premier League 36 sur
  40 aux Pays-Bas. Les coupes d'Europe fondent : Ligue des champions 24 sur 74 en France, 13 aux
  Pays-Bas, Ligue Europa 8 sur 73 en France.

## Ce que ça touche
Réglage dans les deux applis (Android, web), chaînes dans les 9 langues. Rien dans le flux.
Version suivante au chiffre du milieu.

## Recommandation
- **Désactivé par défaut**, dans les Réglages, près du pays et du VPN. Le VPN reste le moyen de
  tout voir, et la comparaison des VPN reste une piste de revenu.
- Quand il est activé : cacher les versions bloquées dans la fiche d'un match, puis les matchs
  sans aucune version visible, puis les journées et les ligues devenues vides.
- Une vidéo dont on ne connaît pas les pays reste affichée (sinon un retard de vérification
  viderait l'écran).
- Le pays utilisé est celui que YouTube voit : avec un VPN, l'option suit le pays du VPN.
- Si le pays n'est pas encore connu (premier lancement, pas de réseau), ne rien cacher.
- Sur une ligue vide, ou presque vide, dire pourquoi (« N matchs cachés : réservés à d'autres
  pays ») avec un lien vers l'option et le VPN, pour qu'on ne croie pas Ralenti en panne.

## Décision
2026-12-08 : l'utilisateur la demande. Confiée à Android (t1q) et web (t17) avec la
recommandation ci-dessus.

En ligne en 0.9.0 (Android et web), sous une autre forme : un bouton Local / International en haut
à droite plutôt qu'un réglage, la question « As-tu un VPN ? » au premier lancement, et pas de
bouton VPN en mode local.
