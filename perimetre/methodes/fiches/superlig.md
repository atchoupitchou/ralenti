# Fiche index : Süper Lig (`superlig`)

- **Source :** Wikipédia en turc, le modèle `Şablon:2026-27 Süper Lig maçları/maçlar`, lu par l'API
  MediaWiki (`action=parse&prop=wikitext`).
- **Conditions :** licence CC BY-SA. Les faits (dates, équipes, scores) ne sont de toute façon pas
  protégeables. Envoyer un User-Agent identifiant, et lire une fois par heure au plus.
- **Contenu,** vérifié le 11 décembre 2026 :
  - les 306 matchs de la saison, chacun avec `tarih` (la date), `zaman` (l'heure de Turquie,
    UTC+3, remplie quand elle est fixée), `tur` (la journée), `takım1` et `takım2`, `sonuç` (le
    score) et le lien vers le match chez la fédération (`tff.org … macID`), un identifiant stable ;
  - 108 matchs ont un score. Les éditeurs ajoutent les résultats avec un peu de retard. Les
    fixtures, elles, sont toutes là, ce qui suffit pour l'index.
- **Ce qui manque,** corrigé par android le 11 décembre 2026 :
  - quand `zaman` est vide, `tarih` n'est pas la date du match, mais le **dimanche de la
    journée**, même une fois le match joué. C'est le cas de 198 matchs sur 306 ;
  - **règle retenue :** quand l'heure manque, la fenêtre s'ouvre le vendredi, soit `tarih` moins 3
    jours. Avec « minuit le jour dit », 16 vrais résumés étaient rejetés ;
  - **le risque :** un match reporté sans mise à jour de Wikipédia perdrait ses vidéos. À
    surveiller dans le bilan d'une semaine.
- **Les clés d'équipes :** les liens Wikipédia, comme `[[Galatasaray (futbol takımı)|Galatasaray]]`,
  se rattachent par leur texte affiché aux alias existants.
- **Coût :** 1 appel par heure, gratuit.
- **Secours :** API-Football, si sa formule gratuite couvre la saison en cours.
- **Déjà utilisé :** le même modèle sert de source aux fenêtres de journées dans
  `calendars/2026-27.json`.
- **Statut :** branché par android (index-mode, c48a831), pas publié. 306 matchs, 18 clubs, alias « Amed SFK » ajouté. Sur les données de la nuit : 45 matchs, aucun fantôme, 3 récapitulatifs de journée rejetés.
