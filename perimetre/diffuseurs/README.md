# Diffuseurs du monde et leurs résumés sur YouTube

Demande de l'utilisateur (14 décembre 2026) : « tiens à jour un tableau des diffuseurs dans chaque
pays au monde et la présence de résumés qu'ils distribueraient sur youtube. je veux voir si on a
des angles morts, c'est à dire des pays dont les diffuseurs sont très actifs sur youtube. »

- `monde.md` : l'analyse (angles morts) et le tableau complet, pays par pays.
- `sondage.json` : les mesures brutes (une entrée par chaîne).

## Méthode (sans l'API YouTube, aucun quota)

1. Liste des diffuseurs sportifs par pays (télés gratuites et payantes, plateformes, ligues
   officielles quand elles publient elles-mêmes), retrouvés par leur page ou la recherche publique
   de YouTube (`~/.local/share/ralenti/diffuseurs/cherche.py`).
2. `sonde.py` lit le flux RSS des 15 dernières vidéos longues de chaque chaîne : combien
   ressemblent à un résumé de match (mots « highlights », « résumé », « özet », « ハイライト »…,
   ou deux équipes et un score), sur combien de jours, et leurs vues médianes.
   **Rythme** = résumés par jour : très actif ≥ 2, actif ≥ 0,5, peu > 0, aucun.
3. `lecture.py` ouvre la page publique des deux derniers résumés de chaque chaîne active non suivie :
   intégrable ou non, nombre de pays autorisés (« 1 pays » = visible seulement chez le diffuseur).
4. `tableau.py` écrit le tableau ; `suivies.json` (tiré de `backend/highlights/catalog.py`) dit
   lesquelles Ralenti suit déjà.

Limites : le rythme compte tous les résumés, y compris d'autres sports ou de compétitions qu'on
ne couvre pas ; 15 vidéos ne disent rien d'une chaîne qui publie peu ; une chaîne mal identifiée
peut rester (vérifier l'exemple de titre). Les pays absents n'ont pas encore été sondés.

## Mise à jour

Une fois par mois, et à chaque proposition d'ajout : relancer `sonde.py` (reprend où il s'est
arrêté ; `"refaire": true` force une chaîne), `lecture.py` sur les chaînes actives non suivies,
puis `tableau.py`, et reprendre l'analyse de `monde.md`. Le lundi, le suivi hebdo note les
changements notables.
