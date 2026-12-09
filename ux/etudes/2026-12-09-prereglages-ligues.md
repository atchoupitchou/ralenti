# Presets for competitions (decided 9 Dec 2026, updated 10 Dec)

Proposed by the user. Discussed in the home screen study, section "Préréglages de compétitions":
https://claude.ai/artifact/DJdimuuwmR7snYWrv3hkhf

## Why

There are 28 competitions in the feed, and a long list of checkboxes is slow to go through with a
remote. With presets, minor leagues (J-League, Qatar, Belgium, Switzerland…) can be added without
reaching people who only want the big ones. The preset also sets how many rows the home screen has.

## The presets

| Name (fr) | Explanation line (fr) | Competitions today |
|---|---|---|
| L'essentiel | Les 5 grands championnats et la Ligue des champions | epl, laliga, seriea, bundesliga, ligue1, ucl |
| Scout | Tout le foot d'Europe et d'Amérique, plus l'Arabie saoudite et la Turquie (the line must now mention Japan too) | the European leagues (the 5 above, eredivisie, ligaportugal, superlig, Belgian Pro League, Greek Super League), ucl, uel, uecl, unl, saudi, the Japanese J1 League (added 10 Dec), every CONCACAF and CONMEBOL league (mls, ligamx, brasileirao, lpf, and those added later) |
| Tout | Foot, basket, rugby | every competition in the feed (the Korean K League joins in February, in Tout only) |
| Personnalisé | (shown once the user ticks or unticks anything) | the user's own list |

In the feed of 9 December: L'essentiel has 6 competitions and 71 matches over 7 days, Scout 17 and 136,
Tout 28 and 207.

## Rules

1. **The country's football league comes on its own.** L'essentiel and Scout add the user's
   country's football league, and only that: TH → thaileague, VN → vleague, MX → ligamx,
   US/CA → mls, BR → brasileirao, AR → lpf, PT → ligaportugal, NL → eredivisie, TR → superlig,
   SA → saudi, BE → Pro League, GR → Super League, JP → J1 League. No rugby or basketball: in France
   nothing is added (Top 14 is rugby). The preset shows one more line, only when a league is added:
   « + Thai League 1 (ton pays) ». Home screen rows follow the preset's order, with the country's
   league right after the big five; Scout starts like L'essentiel.
2. **A preset is a living list.** A league added to the catalogue later joins the presets it
   belongs to, without an app update. The simplest way: each league in the feed says which
   presets it is in. That changes the feed format, so main decides.
3. **Retouching a preset makes it Personnalisé.** One tick or untick is enough. From then on, the list
   is frozen and leagues added later do not join it. Personnalisé stays offered while the user has
   a list of their own: one OK on it gives that list back after trying a preset.
4. **Defaults.** On first run, L'essentiel (plus the country's league) is already chosen. No new
   question is asked, and first run stays at 2 OK. On the update from 0.10, a list still equal to
   the first run's guess becomes L'essentiel; any other list is kept as Personnalisé.

## On screen (Settings › Leagues; TV first, same on the web)

- At the top, the three presets as big rows: name, explanation line, then "6 compétitions · ~70
  matchs par semaine". The current one is marked. Personnalisé shows as a fourth row only when it
  applies.
- OK on a preset applies it at once. Focus stays on the row, and the ticks below update. Entering
  Settings › Leagues puts the focus on the checked preset.
- Hint above the presets: TV « Un OK choisit tes ligues… », phone « Touche un préréglage… »,
  web with a mouse « Clique sur un préréglage… ».
- Below, the checklist, in groups: L'essentiel, Europe, Amériques, Moyen-Orient, Asie, Basket, Rugby.
  Tiles four a row and compact; colour only for followed leagues, the others dark with a stripe
  of their colour. Each group has a light « Tout choisir / Tout retirer » word, framed only with
  the focus.
- At the bottom of the home screen, one line: « Plus de compétitions : Réglages › Ligues ».
- Names in the other languages: "Scout" stays as is where it reads well (en, de, it). Personnalisé
  is « Eigene Auswahl » in German; the presets title is « Listas predefinidas » in Spanish.
