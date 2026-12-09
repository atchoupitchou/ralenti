# J1 League (Japon) et K League 1 (Corée du Sud)

- **Proposée le :** 2026-12-09, par l'utilisateur (« regarde jleague et corée du sud stp »)
- **Type :** compétition
- **Statut :** acceptée

## L'idée
Étudier les championnats du Japon et de la Corée du Sud : leurs résumés, leur marché, et s'ils ont
leur place dans Ralenti.

## Ce qu'on a trouvé (API YouTube, 9 décembre 2026)

### Japon : Meiji Yasuda J1 League, 20 clubs
- **Chaîne officielle J.LEAGUE International** (UCmQp6ZaAejJKKkXc_Y_lh1A, **563 000 abonnés**) :
  - **un résumé d'environ 10 minutes par match**, **visible partout et intégrable** ;
  - **titres en anglais** : « Urawa Reds vs Nagoya Grampus HIGHLIGHTS | J.League » ;
  - la 18e journée (4 au 6 décembre) est complète, 10 matchs sur 10, publiés 2 à 4 heures après le
    coup de sifflet.
- À écarter sur la même chaîne :
  - les compilations « Every Goal In J3 », « U21 J.League » ;
  - l'émission « Weekly Highlights Show » ;
  - les formats courts.

  Il faut ne garder que les matchs entre clubs de J1.
- Les chaînes japonaises (DAZN Japan, Jリーグ公式ハイライト, スカパー!) sont **réservées au
  Japon** : inutiles pour Ralenti hors du Japon.
- **Calendrier :** la J.League est passée en 2026-27 à une saison d'août à mai, comme en Europe.
  Elle s'arrête l'hiver, de mi-décembre à février (date de reprise à confirmer). Il faudra un
  calendrier fait main dans `perimetre/calendriers/`.
- **Marché :**
  - record d'affluence en 2025 : 13,5 millions de spectateurs toutes divisions, dont **8,07 millions
    en J1 (plus de 21 000 par match)** ;
  - sponsor-titre : Meiji Yasuda (assurances) ;
  - diffuseur : DAZN, avec un contrat de long terme (montant non vérifié) ;
  - beaucoup de Japonais jouent en Europe (Ligue 1, Bundesliga, Premier League), ce qui donne un
    public curieux hors du Japon.

### Corée du Sud : Hana Bank K League 1, 12 clubs
- **Chaîne officielle K League International** (UCrfu1VaYOZ_-FBGQMzKFfMA, 15 500 abonnés) :
  - **un résumé long d'environ 15 minutes par match**, **visible partout et intégrable**, en anglais ;
  - chaque match existe en deux versions : « [Full ENG] », commenté en anglais, et « [AMBIENT
    SOUND] », sans commentaire. On garde la version anglaise.
- **Chaîne coréenne K리그 하이라이트** (UCYVxbD_KLbC39PPW9iTBcmQ, 34 600 abonnés) : des résumés de
  30 minutes, visibles partout. Elle peut servir de doublure.
- **Coupang Play** (diffuseur) : réservé à la Corée.
- Il faut écarter la K League 2 et les barrages de montée, publiés sur les mêmes chaînes, sauf si on
  veut les barrages.
- **Calendrier :** de mars à début décembre. **La saison 2026 vient de finir** (38e journée les 5
  et 6 décembre, barrages cette semaine). Elle reprend fin février ou en mars 2027.
- **Marché :**
  - records d'affluence en 2024 (3,43 millions sur les deux divisions) et en 2025 (environ
    11 000 par match en K League 1, chiffre d'une source secondaire) ;
  - sponsor-titre : Hana Bank (banque) ;
  - diffuseur : Coupang Play ;
  - quelques Coréens jouent en Europe (Lee Kang-in au PSG, Kim Min-jae au Bayern).

### Préréglages et langues
- Hors des règles de préréglages, comme `AJOUTS.md` le prévoit pour le Japon : **seulement
  dans Tout**. Ils deviendraient la ligue ajoutée d'office pour JP et KR.
- **Si tu veux les mettre dans Scout**, c'est une décision à prendre. Le niveau de la J1 et le
  nombre de Japonais en Europe pourraient le justifier.
- **Aucune langue nouvelle n'est nécessaire** : les deux chaînes officielles titrent en anglais,
  donc les noms des clubs sont en anglais dans `teams.py`. Le japonais et le coréen ne seraient
  utiles que pour un public sur place.

### Coût
Une chaîne par championnat, environ 200 unités de quota par jour pour les deux.

## Ce que ça touche
- **Android :**
  - les étapes de `AJOUTS.md` pour `j1` et `kleague1` : catalogue, clubs en anglais, rejet de
    J2/J3/U21, de la K League 2 et des versions sans commentaire, `rounds.py` (20 et 12 clubs ; J1
    d'août à mai, K League de mars à décembre) ;
  - préréglage Tout, ligue du pays pour JP et KR ;
  - une version au chiffre du milieu.
- **Périmètre :** le calendrier de la J1 2026-27, avec la trêve d'hiver.
- **Web :** suit pour l'appli web.

## Recommandation
- **J1 League : oui.** C'est le meilleur des cas étudiés depuis la Belgique : une chaîne officielle
  de 563 000 abonnés, tous les matchs, en anglais, visibles partout, publiés en quelques heures, et
  un championnat qui bat ses records d'affluence. Hors du lot européen, c'est l'ajout le plus
  solide. À faire maintenant, ou à la reprise de février.
- **K League 1 : oui, en février,** pour la reprise de mars. La chaîne est bonne, mais la saison
  vient de finir : l'ajouter maintenant ne montrerait que des matchs terminés.

## Décision
2026-12-09 : l'utilisateur décide :
- **la J1 maintenant, dans Scout** (et Tout ; ligue du pays pour JP) ;
- **la K League 1 en février**, pour la reprise de mars.

La J1 est confiée à android. Son calendrier (journées 7 à 18, 21 et 38, et la trêve du 21 décembre
au 12 février) est dans `perimetre/calendriers/2026-27.json` ; les journées 19-20 et 22-37 sont à
compléter. Le préréglage Scout est mis à jour dans `AJOUTS.md`, et l'agent ux est prévenu.
La K League reste à transmettre en février.

## Sources
- API YouTube Data v3, le 9 décembre 2026 (chaînes ci-dessus).
- Affluences de la J.League en 2025 : https://aboutj.jleague.jp/seasonreview2025/en/topics/attendances/
- K League 1 en 2025 : https://www.wikiwand.com/en/articles/2025_K_League_1
- Record de la K League en 2024 : https://www.kleagueunited.com/2024/12/news-k-league-announces-record-high.html

2026-12-09, plus tard : nouvelle règle de l'utilisateur, transmise par ux (`AJOUTS.md`, étape 6). La
langue officielle du pays d'une ligue ajoutée devient une langue de Ralenti. Donc : **japonais**
avec la J1, maintenant ; **coréen** avec la K League, en février. Il faut des polices qui ont ces
écritures, et une relecture par une personne de langue maternelle est conseillée.
