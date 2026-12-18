# Étiquettes des vidéos : résumé court / résumé long hors foot (17 décembre 2026)

Inventaire des endroits où l'étiquette apparaît : https://claude.ai/artifact/43S37jonMFpFWdLXziQ4mC

L'utilisateur : « le changement immédiat sera de coordonner tous les sports (hors foot) vers une appellation le petit résumé / le grand résumé ou le court résumé / le long résumé. regarder ce qui se traduit le mieux. et réussir mettre une barrière arbitraire (peut-être 10 minutes). » Puis : « oui, confie et publie dès ton bon ».

- **Le foot ne change pas :** Les buts / Le résumé / Le match condensé, avec la barrière à 6 min.
- **Les autres sports** (basket, rugby, tennis) :
  - moins de 10 min : « Le résumé court » ;
  - 10 min et plus : « Le résumé long » ;
  - au-delà de 25 min : « Le match condensé ».
- **Pourquoi « court / long » plutôt que « petit / grand » :** ces mots disent la durée et se traduisent tels quels dans toutes les langues. En anglais, « Extended highlights » est le terme courant.
- **Pourquoi 10 min :** au basket, cette barrière coupe le flux presque en deux (169 vidéos en dessous, 144 entre 10 et 25 min). C'est aussi la frontière des « FULL GAME HIGHLIGHTS » de la NBA.
- **Confié le 17 décembre :** à t1q pour l'appli et le site, à t17 pour /web et /tv, avec les mots des 14 langues. La publication se fait dès mon bon.

## Relecture de la version d'Android (6172d14, appli 0.25.1-test.2)

- **Site, vérifié en fr, en et ja :** lecteur, tableau des versions et aria-label sont bons. L'exception NBA a disparu. Les 973 vidéos NBA se répartissent en 314 courts, 609 longs et 50 condensés. Le foot n'est pas touché.
- **Appli, vue sur les captures de l'émulateur TV :** « Le résumé long 10:04 » sur l'affiche et sur les pastilles.
- **Une retouche demandée :** le site arrondit la durée, si bien qu'une vidéo de 9 min 40 s'affichait « Le résumé court · 10 min ». Le site doit décider l'étiquette sur la minute arrondie. L'appli affiche la durée à la seconde, donc sa barrière à 10:00 reste juste.
- **Les autres écarts sont acceptés :**
  - les puces de durée ne sont plus affichées ;
  - « surtout … » se décide sur la durée médiane de la chaîne ;
  - seule la NBA a des pages sur le site.
- **Bon donné :** pour le site après la retouche, et pour la version publique de l'appli, sur la parole de l'utilisateur : « oui, confie et publie dès ton bon ». Le téléphone n'a pas été vu à l'écran.
- **Web (d085759 + 931f742) : bon donné, rien à retoucher.**
  - Sur la page /web de Lakers @ Timberwolves, les vidéos de 2:04, 3:00 et 5:01 sont en court, et celles de 10:04 à 17:46 en long.
  - Sur l'écran du match /tv, les pastilles sont bonnes.
  - Le foot est épargné.
- **Publication :** la 0.25.1 est publique depuis le 18 décembre, sur le oui de l'utilisateur. Sur le site, la page Spurs @ Cavaliers est vérifiée en ligne. /web et /tv suivent au prochain passage du workflow.
