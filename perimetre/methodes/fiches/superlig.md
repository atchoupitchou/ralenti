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
- **Ce qui manque :** l'heure des journées lointaines, pas encore fixée. Pour la règle « publiée
  après le coup d'envoi », prendre minuit, heure de Turquie, quand `zaman` est vide.
- **Les clés d'équipes :** les liens Wikipédia, comme `[[Galatasaray (futbol takımı)|Galatasaray]]`,
  se rattachent par leur texte affiché aux alias existants.
- **Coût :** 1 appel par heure, gratuit.
- **Secours :** API-Football, si sa formule gratuite couvre la saison en cours.
- **Déjà utilisé :** le même modèle sert de source aux fenêtres de journées dans
  `calendars/2026-27.json`.
- **Statut :** confié à android le 11 décembre 2026.
