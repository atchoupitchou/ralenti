# Messages des comptes Ralenti (Threads, Bluesky)

Proposition : `perimetre/propositions/2026-12-10-communaute.md`. Deux comptes, l'un en français,
l'autre en anglais, ou un seul compte en anglais si l'utilisateur préfère commencer petit.

## Règles
- **Jamais de score**, ni de buteur, ni d'adjectif qui le trahit (« renversant », « festival »).
- **Le lien** mène à la page de match de Ralenti, jamais à YouTube.
- **Le message est factuel** et toujours construit pareil.
- **Un seul mot-dièse**, celui de la compétition, à la place de son nom en ligne 2
  (« #Ligue1 · Journée 14 ») ; jamais de sigles de clubs. Threads ne garde qu'un sujet par
  message, et une série de mots-dièses fait robot (l'utilisateur en direct à android, 16 déc.).
- **Pas plus de 2 messages par quart d'heure et par compte.** Au-delà, les matchs passent dans
  le récapitulatif du soir.
- **Pas de réponse automatique** : seulement à qui mentionne le compte, et ce sont des humains
  qui répondent.
- **Le profil** porte « bot » (étiquette de Bluesky) et dit : « Compte automatique. Les résumés
  officiels, dès leur sortie. »

## Grosses affiches (un message par match)
Les compétitions de L'essentiel : Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Ligue des
champions. Plus, à partir des quarts de finale, la Ligue Europa, la Ligue Conférence et les
phases finales de la NBA.

**NBA, saison régulière** (l'utilisateur en direct à android, 16 déc. : « post about spurs and top
4-seed game only ») : les matchs des Spurs, et ceux qui opposent deux équipes du top 4 de leur
conférence (classement ESPN). Faute de page de match NBA, le lien mène à `ralenti.app/web/#/m/<id>`.
La nuit reste fermée et le total reste à 5 messages par jour, NBA comprise.

Le message part quand la **première version officielle** (`official: true`) est dans le flux. À
défaut, il part 3 heures après la fin du match, avec ce qui existe.

### Français
```
Résumé {domicile} – {extérieur}
#{compétition} · {journée ou phase}

{n} versions, dont {m} visibles en France.
{lien}
```
Si aucune version n'est visible en France :
`{n} versions ; aucune ne passe en France sans VPN.`

### Anglais
```
{home} vs {away} highlights
#{competition} · {matchday or round}

{n} versions, {m} watchable in the UK.
{link}
```
Le pays de référence est la France pour le compte français et le Royaume-Uni pour le compte
anglais. Si une seule version existe, on écrit « 1 version ».

## Récapitulatif du soir (un message, à 23 h, heure de Paris)
### Français
```
Les résumés du jour sur Ralenti : {N} matchs.
{compétition 1} : {k} · {compétition 2} : {k} · …
{lien vers ralenti.app/match/}
```
### Anglais
```
Today's highlights on Ralenti: {N} matches.
{competition 1}: {k} · {competition 2}: {k} · …
{link}
```
Les compétitions sont rangées par nombre de matchs, puis par nom. Au plus 6 sont citées ; la fin
dit « et {r} autres » (« and {r} more »).

## Carte d'aperçu (og:image, 1200 × 630)
- **Le contenu :** le nom des équipes en grand, la compétition et la journée en dessous, le logo
  Ralenti, sur le fond sombre de la marque.
- **Ce qu'elle ne contient pas :** ni écusson, ni miniature YouTube, ni score.
