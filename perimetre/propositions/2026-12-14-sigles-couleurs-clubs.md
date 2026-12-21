# Sigles et couleurs des clubs (pastilles, pas d'écussons)

- **Proposée le :** 2026-12-14, par l'utilisateur (relayée par t1z, puis ux)
- **Type :** interface (données du flux, affichage sur Android TV, téléphone, /tv, /web)
- **Statut :** acceptée (table en cours)

## La demande
« sur l'application, il est temps d'utiliser des "écussons" plus cohérents pour les clubs. Par
exemple, le match d'hier OL-OM est noté LYO-MAR avec des pastilles de couleur non représentatives
des clubs en questions. » Puis : « l'idée n'est pas d'utiliser les vrais écussons, mais simplement
des sigles et des couleurs cohérentes. »

## Ce qui se passe aujourd'hui
- **Le flux a déjà les bons sigles,** ou presque : `leagues[].teams` donne un code pour chacune des
  589 équipes (650 avec les coupes) : OL, OM, PSG, LOSC, ARS, BVB, les codes NBA et MLS, ENG, FRA…
- **Les clients ne s'en servent pas :** Android (`ui/Theme.kt`) et le web (`web/app.js`) refont 3
  lettres à partir du nom (Lyon → LYO) et tirent la couleur d'une palette selon le nom.
- Deux doublons dans une même compétition : **FCB** (Barcelone et Bayern, Ligue des champions) et
  **CEL** (Celta Vigo et Celtic, Ligue Europa).
- Les « abbr » de `backend/highlights/alt_names.py` servent à la recherche (Arsenal = AFC, Man
  United = MUFC) : ce ne sont pas des sigles d'affichage. Il faut un champ séparé (accord d'ux).

## Les couleurs : d'où les tirer
Relevé du 14 décembre, sans clé YouTube : une page de saison Wikipedia par ligue, puis la fiche de
chaque club (60 requêtes en tout). Script : `~/.local/share/ralenti/clubs/wiki2.py`.

| Source | Ce qu'elle donne | Bilan |
|---|---|---|
| Wikidata, « couleur officielle » (P6364) | des couleurs génériques (OM : blanc, bleu ciel, azur ; OL : bleu 0000FF, rouge, blanc) | dit **quelles** couleurs, pas la teinte |
| Wikipedia, maillot domicile de l'infobox (body1, shorts1, socks1, pattern_b1) | des teintes en hexadécimal et le motif | **370 équipes sur 589** ont un maillot lisible, mais souvent faux : quand le maillot est une image (Juventus, Urawa, Newcastle), la couleur de fond ne dit rien |
| Wikipedia, couleurs de l'infobox (basket) | NBA, EuroLeague | 41 équipes |
| Correspondance automatique nom → page | | 569 sur 589, avec des erreurs : OM → la ville de Marseille, Toulouse (rugby) → la ville, Žalgiris → sa salle |

Ces couleurs sont des faits : pas de droit d'auteur, pas de marque reproduite (pas d'écusson, pas de
forme). Un sigle et deux couleurs, c'est ce qu'affichent déjà les bandeaux de score à la télévision.

**Conclusion : l'automatique ne donne qu'un brouillon.** Pour 589 équipes, il faut une table
relue à la main.

## Proposition
1. **Périmètre tient une table** `perimetre/clubs/pastilles.json` : pour chaque équipe, le sigle
   affiché (2 à 5 caractères, celui d'usage dans le pays : OL, OM, LOSC, BVB, SLB, FCP), la couleur 1
   (fond), la couleur 2 (sigle et liseré), et le motif (uni, rayé vertical, bande, cerceaux). C'est
   ce qu'ux demande pour ses maquettes. Brouillon automatique, puis relecture équipe par équipe
   (fiche Wikipedia, site du club), en commençant par les ligues les plus regardées.
2. **Android** l'ajoute au flux (avec les équipes de `leagues[].teams`) ; Android TV, téléphone,
   /tv et /web affichent le sigle et les couleurs, selon la maquette d'ux (sa règle de contraste :
   le sigle à 3:1 au moins sur le fond, sinon la couleur suivante du maillot, sinon noir ou blanc).
3. **Une équipe absente de la table** (club promu, nouvelle coupe) garde l'affichage actuel ; le
   robot la signale dans son journal, et je la complète au relevé du lundi.
4. Les doublons de coupe se règlent dans la table : Barcelone **BAR**, Bayern **FCB** ; Celta
   **CEL**, Celtic **CEC** (à confirmer avec ux).

**Coût :** la table, une demi-journée à une journée de mon côté ; le flux grossit d'environ 15 Ko.
Côté android et web, l'affichage.

**Maquettes d'ux :** https://claude.ai/artifact/5wmESwebRfEW8h7FGq7wq2

## La table (14 décembre)
`perimetre/clubs/pastilles.json` : **les 589 équipes du flux** (650 avec les coupes), mêmes clés que
`leagues[].teams`. Chaque équipe : sigle, c1 (fond), c2 (sigle et liseré), motif (gardé, non
affiché) ; `c2_maillot` quand la 2e couleur du club ne passe pas le contraste et que c2 est devenu
blanc ou noir (règle d'ux : jamais de teinte inventée).

**Méthode :** couleurs du maillot domicile et sigles d'usage écrits équipe par équipe, puis
comparés au maillot relevé dans Wikipedia (370 équipes). 129 écarts : la plupart viennent des
maillots dessinés en image dans Wikipedia (Barcelone, Inter, PSV, Celtic) ; 15 vraies corrections
faites (Édimbourg, Newcastle rugby, Inter Escaldes, Iraklis, Kifisia, Estudiantes de Río Cuarto,
Đà Nẵng, 7 clubs thaïlandais).

**Encore incertains, à revoir au premier relevé :** Zebre, Egnatia, Sabah, Atlético San Luis,
Juárez, Alverca, Andorre, Kazakhstan, NEOM, Al Diriyah, Hồng Lĩnh Hà Tĩnh, Ninh Bình. Ce sont des
équipes peu regardées : une couleur imparfaite y reste meilleure que le tirage au hasard actuel.

**Tenue :** au relevé du lundi, les équipes nouvelles du flux (promotions, coupes) sont ajoutées.

## Décision
2026-12-14, l'utilisateur, relayé par ux : « oui, sigle d'usage et pastille A ».
- Sigle : celui qu'utilisent les supporters ; à défaut, le code de 3 lettres.
- Pastille A : couleur 1 en fond, sigle et liseré en couleur 2 ; contraste du sigle d'au moins 3:1.
- **Pastille unie pour tous** : les rayures ne sont pas reprises. Le champ motif reste dans la table
  pour plus tard, sans être affiché.
- Doublons de coupe : Barcelone BAR, Bayern FCB ; Celta CEL, Celtic CEC (accord d'ux).
- La mise en œuvre (champ du flux, Theme.kt, app.js, pages de match) : ux demande à l'utilisateur
  s'il la confie et la publie dès son bon.
- Règle complétée par ux (14 déc.), sans exception au cas par cas : le liseré est décoratif et prend
  la couleur du club (`c2_maillot` quand elle existe, sinon `c2`) ; le sigle prend `c2`. L'OM : fond
  blanc, liseré bleu ciel, sigle noir ; le PSG garde un liseré rouge. Rien à changer dans la table.
