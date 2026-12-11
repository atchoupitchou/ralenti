# Pages de match pour les 31 compétitions, dans les 14 langues : la taille du site

Question de l'utilisateur (11 décembre 2026) : « peux-tu évaluer l'impact sur la taille du site si
on fait des pages pour chaque match de chaque compétition suivie dans chaque langue traduite ? »

## Mesures (en ligne, 11 décembre)
- **Pages de match aujourd'hui :** 9 compétitions, 732 matchs dans le sitemap français, 809 après
  la règle des journées.
- **Poids d'une page de match** (HTML non compressé, ce que compte GitHub Pages) : 17 à 25 Ko en
  français, 20 Ko en moyenne. Dans les autres langues : en 24 Ko, ja 26 Ko, ar 27 Ko, th 29 Ko.
  **Moyenne retenue : 25 Ko.** Dans une page, le script en ligne fait 4,8 Ko et les données
  structurées 2,4 Ko.
- **Aujourd'hui :** 809 matchs × 14 langues × 25 Ko ≈ **280 Mo**, plus ~17 Mo pour le reste du
  site.
- **Limite de GitHub Pages :** un site publié ne doit pas dépasser **1 Go**.

## Pourquoi 9 compétitions seulement
Ce n'est pas la taille : c'est la source des matchs. `backend/highlights/matches.py` prend le
calendrier, les scores et les journées chez football-data.org, dont l'offre gratuite ne couvre que
ces 9 compétitions, plus le Championship, l'Euro et la Coupe du monde.

**Les 22 autres** n'y sont pas : NBA, Liga MX, MLS, Süper Lig, Saudi Pro League, J1, Pro League,
Super League grecque, Liga Profesional, Thai League, V.League, Ligue Europa et Conférence, Ligue
des nations, rugby, Betclic Élite, EuroLeague…

Il leur faut d'autres sources de calendrier. C'est le vrai travail, avant toute question de taille.

## Combien de matchs pour 31 compétitions
| Hypothèse | Matchs gardés | Pages (× 14 langues) | Taille |
|---|---|---|---|
| Aujourd'hui (9 compétitions) | 809 | 11 300 | ~0,3 Go |
| 31 compétitions, chaînes courtes (~10 journées gardées, comme aujourd'hui) | 2 900 – 3 900 | 41 000 – 55 000 | **1,0 – 1,4 Go** |
| 31 compétitions, saisons entières (fin de saison, les grandes ligues gardent des vidéos partout) | ~9 000 | ~126 000 | **~3,2 Go** |

**Le détail du pire cas,** en matchs par saison :
- football, championnats : ~5 900 ;
- coupes UEFA et Ligue des nations : ~740 ;
- basket : ~2 000, dont 1 230 pour la NBA seule ;
- rugby : ~380.

**La règle des journées attenantes coupe la chaîne** dès qu'une journée n'a plus aucune vidéo. La
Bundesliga a perdu ses 3 premières journées de cette façon, mais une ligue très couverte, comme la
Premier League, peut garder toute sa saison. La NBA pèse le plus : il faudra définir ce qu'est sa
« journée » (une semaine, comme dans l'appli ?).

**Conclusion : avec toutes les compétitions dans les 14 langues, on dépasse la limite de 1 Go de
GitHub Pages**, dès le cas moyen. Le nombre de fichiers (40 000 à 126 000) ralentirait aussi
chaque publication, toutes les 15 minutes.

## Les leviers
1. **Alléger les pages** (android, facile) :
   - sortir le script en ligne dans un fichier commun, mis en cache par le navigateur ;
   - resserrer les données structurées.
   C'est environ −25 % (25 → ~18 Ko), et utile dans tous les cas, mais ça ne suffit pas.
2. **Choisir les langues par compétition :**
   - les grandes compétitions dans les 14 langues : Premier League, Ligue des champions, LaLiga,
     Serie A, Bundesliga, Ligue 1, NBA… Elles ont un public partout, et les fans thaïs ou
     vietnamiens de Premier League existent ;
   - les autres en français, en anglais et dans la langue du pays : J1 en japonais, Thai League en
     thaï, Süper Lig en turc.
   Gain : environ −40 % sur l'ensemble.
3. **Servir les pages de match hors de GitHub Pages** (la solution durable) :
   - le générateur ne change pas, mais ses pages vont dans un stockage Cloudflare R2, servi par un
     Worker sur `ralenti.app/*/match/*` ;
   - R2 gratuit : 10 Go stockés, 10 millions de lectures par mois ;
   - on n'envoie que les pages qui changent, ce que `indexnow.py` sait déjà calculer. Sinon,
     125 000 envois toutes les 15 minutes épuiseraient le million d'écritures gratuites du mois ;
   - plus de limite de taille, et une publication du site plus rapide.
   - **Écarté :** Cloudflare Pages et les fichiers statiques des Workers, plafonnés à 20 000
     fichiers en gratuit.

## Recommandation
- **Maintenant :** l'allègement des pages (levier 1).
- **Avant de passer de 9 à environ 15 compétitions :** les pages de match sur R2 (levier 3).
  Android estime le travail, sans doute 1 à 2 jours.
- **Les nouvelles compétitions arrivent par vagues,** au rythme des sources de calendrier trouvées.
  Une étude de périmètre dira, compétition par compétition, d'où viennent le calendrier, les
  scores et les journées, à quel prix et avec quelles conditions.
- **Le levier 2 (langues par compétition)** n'est à utiliser que si R2 n'est pas retenu. Sinon, il
  vaut mieux garder les 14 langues partout : chaque langue est une porte d'entrée de plus depuis
  les moteurs.

## Incertitudes
- **Le nombre de journées gardées** dépend de la vie des vidéos. Les compteurs de retrait d'android
  le diront au fil des semaines.
- **Le poids moyen des pages** a été mesuré sur 12 pages françaises et sur une page dans 5 langues.
- **Les chiffres de Cloudflare R2** sont ceux de l'offre gratuite publiée. Ils sont à vérifier au
  moment de choisir.
