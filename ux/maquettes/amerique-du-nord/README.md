# NHL, NFL, MLB : maquettes (20 décembre 2026)

Demande de l'utilisateur, relayée par le périmètre (t1v), 20 déc. : « oui, rédige et demande les
maquettes à ux. » Proposition : `perimetre/propositions/2026-12-20-amerique-du-nord.md` (acdbf832).

Document montré : https://claude.ai/artifact/VEBRyzMmAgHMzdzFUstSYk (`index.html` en est la copie ;
`mock.js` et `mock2.js` refont les écrans à partir des pages NBA en ligne).

**État : montrée, PAS validée. Rien n'est confié.** Deux questions en attente :
1. un groupe « Amérique du Nord » (NBA, NHL, NFL, MLB) dans les Réglages et dans Explorer, plutôt
   qu'un groupe par sport ;
2. NHL et NFL (puis MLB) d'office aux États-Unis et au Canada, comme la NBA.

## Ce qui ne change pas (modèle NBA)

« visiteur @ domicile » ; pastilles à trois lettres sans logo ; nom court sur cartes et listes ;
« ton heure » et rangement par nuit ; carte sans score ; une version officielle par match.

## Propre à chaque sport

| | NHL | NFL | MLB |
|---|---|---|---|
| Sous le score | « prol. », « t.a.b. » | « prol. » | « 11 manches » au-delà de 9 |
| Rangement | par nuit | par semaine, puis jeudi / dimanche / lundi | par nuit, avec « m. 2/3 » (place dans la série) |
| Détail | par période : 1, 2, 3, Prol., TAB | par quart-temps + prolongation | par manche, P / CS / E, état de la série |
| Classement | points (« 22-8-3 · 47 pts ») | V-D, AFC / NFC | V-D, Ligue américaine / nationale |
| Onglets | Saison régulière, Playoffs | + Super Bowl | Saison régulière, Playoffs |

Page d'équipe : celle de la NBA (par mois) pour NHL et NFL ; par série pour la MLB.
Les pictogrammes hockey, football américain et baseball existent déjà dans /web.

## Plus tard

Taille du flux avant la MLB (≈ 1,9 Mo en avril d'après le périmètre) ; source des scores au choix
d'android (t1q).

## Suivi

- 20 déc., décision de l'utilisateur rapportée par le périmètre (t1v), pas reçue par moi directement : « 1. oui, un groupe Amérique du Nord. 2. Oui. » Le périmètre lui demande s'il valide les maquettes, puis confie le travail.
- 20 déc., l'utilisateur, sur l'ordre d'office aux États-Unis et au Canada : « NFL, NBA, NHL, MLB (quand ça sera en place) et MLS ». Confié à android (t1q, home_leagues) et web (t17, repli).
- 20 déc., décisions rapportées par le périmètre (t1v) : scores de la NHL : « Wikipédia » ; résumés NHL en français comme version française : « Oui ». La page de match NHL perd donc le tableau « Par période » de la maquette (Wikipédia ne le donne pas) ; elle garde le score final, « prol. » ou « t.a.b. », la patinoire, le classement et le prochain match. Rien d'autre ne change.
