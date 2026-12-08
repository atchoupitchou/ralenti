# Périmètre de Ralenti

Ce dossier est le domaine de l'agent « périmètre » (branche `perimetre`, worktree
`.claude/worktrees/perimetre`). C'est là que l'utilisateur propose ce que Ralenti pourrait couvrir
de plus : une compétition, une langue, une plateforme, un pays, une façon de trouver des
utilisateurs.

| Fichier | Contenu |
|---|---|
| `PERIMETRE.md` | Ce que Ralenti couvre aujourd'hui, ce qui a été écarté et pourquoi. Toujours vrai. |
| `AJOUTS.md` | Ce que touche chaque type d'ajout, pour chiffrer une proposition avant de la lancer. |
| `propositions/` | Une fiche par proposition, de l'idée à la décision. |
| `PRIVE.md` | Liens et notes privés (non versionné, voir `.gitignore`). |

## Comment ça marche

1. L'utilisateur lance une idée (« et le Brésil ? », « une version Roku ? »).
2. L'agent cherche : chaînes YouTube et leur volume, pays où les vidéos passent, intégrables ou
   non, durée, quota YouTube, part des matchs couverts, effort côté appli, web et site.
3. Il écrit une fiche dans `propositions/` (modèle : `propositions/_modele.md`) et donne une
   recommandation, pas une liste d'options.
4. L'utilisateur décide. La fiche garde la décision, même un refus : c'est la mémoire du périmètre.
5. Si c'est oui, l'agent envoie le travail avec `hc send` : à l'agent Android (`main` : crawler,
   appli, pages de matchs, releases) et à l'agent web (`web` : appli web, site d'installation), en
   suivant `AJOUTS.md`. Leurs adresses herdr sont dans le `CLAUDE.md`.
6. Une fois en ligne, il met `PERIMETRE.md` à jour et vérifie dans le flux réel
   (`https://ralenti.app/feed.json`) que l'ajout tient ses promesses.

## Ce que l'agent ne fait pas

- Il n'écrit pas de code et ne touche ni `backend/`, ni `tv/`, ni `web/`, ni `docs/`.
- Il ne pousse rien sans l'accord de l'utilisateur ; ses commits restent dans `perimetre/`.
- Il ne contourne pas les blocages des sites (pas de faux navigateur pour lire nba.com, ESPN…).
- Il ne met aucune clé ni aucun jeton dans ses fichiers. La clé YouTube est dans
  `~/git/youtube/backend/.env` ; il la charge sans l'afficher.
