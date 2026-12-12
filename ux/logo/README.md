# Nouveau logo de Ralenti (12 décembre 2026)

Le ▶ creux est posé sur l'arc d'un ballon, et l'ensemble forme un R. Les pieds de l'arc sont coupés à plat par le sol, avec des coins arrondis de 2 points.
Choisi par l'utilisateur le 12 décembre 2026. Maquette : https://claude.ai/artifact/NAR4YVfRgWr1sNauNCpCUz
Elle se trouve aussi en local, dans `reference.html` : ouvre-la dans un navigateur, elle a ses polices dans `assets/`.

## Fichiers

| Fichier | Usage |
|---|---|
| `ralenti-mark.svg` | Le logo en vert (#B6F000), cadré serré, les pieds au bas exact du cadre. |
| `ralenti-mark-dark.svg` | Le même, en #0A1610, pour les fonds clairs. |
| `ralenti-mark-white.svg` | Le même, en blanc : petite icône de notification et icône à thème (Android). |
| `ralenti-icon-square.svg` | L'icône d'appli : carré #0A1610 et logo centré avec sa marge. Pour l'icône adaptative, garde le logo dans la zone sûre. |
| `ralenti-favicon.svg` | Le carré à marge réduite, pour le favicon et les tailles de 16 à 32 px. |
| `ballon-foot.svg`, `ballon-basket.svg` | Le premier temps de l'animation : le ballon entier, avec le ▶ au-dessus. |

Couleurs : vert #B6F000, fond #0A1610, blanc. Il n'y a pas d'autre teinte.

## Logo et mot « RALENTI »

- Le mot s'écrit en Big Shoulders ExtraBold (800), en capitales, la police du site.
- **Les pieds de l'arc reposent sur la ligne de base des lettres.**
- La hauteur du logo, du haut du triangle aux pieds, est égale à la hauteur des capitales.
- L'espace entre le logo et le R vaut 0,22 fois la taille du texte.
- Le mot est blanc sur fond sombre et #0A1610 sur fond clair ; le logo reste vert sur fond sombre.

## Animation de lancement

Elle est validée par l'utilisateur. L'implémentation de référence est dans `reference.html`, fonctions `setT`, `bandD` et `ballPattern`.

1. **Départ (0,3 s d'attente) :** un ballon entier et creux, au-dessus du sol. Le ▶ est hors champ, en haut.
2. **Chute (0,85 s) :** le ▶ tombe en accélérant, avec une courbe cubique « ease-in ». Il est lourd et ne rebondit pas.
3. **Contact (0,22 s) :** le ▶ s'écrase de 7 % à la verticale et s'élargit d'autant, autour de sa base. La découpe que fait l'ombre du ▶ dans l'arc apparaît à cet instant.
4. **Le ballon s'enfonce (2,1 s, contact compris) :** il descend sous la ligne du sol, avec une courbe cubique « ease-out » : d'abord vite, puis de plus en plus lentement. Il s'arrête quand seul l'arc dépasse. Le sol coupe le ballon à plat, avec des coins arrondis de 2 points.
5. **Coutures :** elles restent visibles presque tout le temps. Elles ne s'estompent que sur les 55 % de la fin de l'enfoncement.
6. **Fin :** le mot « RALENTI » apparaît en fondu, en 0,5 s, sous le logo.

L'animation dure environ 3,3 secondes, et le dernier état est exactement le logo.

Règles :
- **Pour qui a demandé à réduire les animations, on montre directement le logo final.**
- **Appli du téléphone :** le ballon change à chaque lancement, foot puis basket, puis foot. Ce sont les mots de l'utilisateur : « garde le foot, et fais tourner foot et basket dans l'appli ».
- **Site, en tête de l'accueil :** le foot seulement ; c'est la signature D prévue pour l'accueil.
- **Télé (Android TV et /tv) :** aucune animation. Le logo est immobile.

Écartés : le rugby, parce qu'un ovale dans un rond se lit mal, et le volley, parce que Ralenti ne le couvre pas.
