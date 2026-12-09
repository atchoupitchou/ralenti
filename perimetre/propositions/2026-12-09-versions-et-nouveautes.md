# Maîtriser les versions, et un journal des nouveautés lisible par tous

- **Proposée le :** 2026-12-09, par l'utilisateur
- **Type :** plateforme (processus de publication) et écran
- **Statut :** en ligne (canal de test et journal ; 0.12.0 publique en attente du « oui »)

## L'idée
1. « Je veux mieux maîtriser le versionning » : des versions intermédiaires qui ne partent pas chez
   tout le monde, et qu'on lui demande avant de monter de version.
2. « Ajouter la possibilité de lire le changelog des différentes versions de Ralenti : c'est un
   service qui change beaucoup et les curieux peuvent vouloir lire ce qui a changé. »

## Ce qu'on a trouvé
- 26 versions publiées du 5 au 9 décembre (0.2.0 → 0.11.0), dont 11 le 8 décembre. Chaque
  release GitHub est aussitôt reprise par le workflow du feed dans `version.json` : toutes les
  applis installées montrent le bouton vert, même pour une retouche d'une heure.
- Personne ne demande à l'utilisateur avant de monter de version : Android applique seul la règle
  du `CLAUDE.md` (2e chiffre pour ce qui se voit, 3e pour les corrections).
- Les notes de version existent déjà, en français seulement : le texte de chaque release GitHub
  (`gh release view vX.Y.Z`), écrit pour l'utilisateur (« S'installe depuis l'appli… »).
  `version.json` ne garde que la dernière ; l'historique n'est lisible nulle part dans Ralenti.
- L'appli parle 8 langues : un journal lu dans l'appli doit exister dans les 8.
- Pas besoin d'un agent de versions : construire, signer, pousser et purger se font depuis `main`,
  par Android. Un agent de plus serait un intermédiaire et une session de plus dans 12 Go. Il
  deviendra utile s'il faut coordonner plusieurs rythmes (store Samsung, Play Store, 1.0).

## Ce que ça touche

### A. Canal de test (Android, puis web)
- Android publie autant de versions de test qu'il veut, numérotées `0.12.0-test.1`, `-test.2`…
  dans un `version-test.json` (même format que `version.json`), jamais dans `version.json`.
- L'appli Android ne lit `version-test.json` que si « Versions de test » est activé : réglage
  caché (par exemple 7 appuis sur le numéro de version dans Réglages, comme Android le fait pour
  le mode développeur). Activé sur la TV Philips, le Fire TV Stick et le téléphone de l'utilisateur.
- Le comparateur de versions de `Updater.kt` doit savoir que `0.12.0-test.3` < `0.12.0`, et
  le `versionCode` doit toujours monter, pour qu'une appli de test passe ensuite à la publique.
- Web : l'appli de test servie à part (par exemple `ralenti.app/tv-test/`), publiée depuis `main`
  comme le reste ; `ralenti.app/tv/` ne change qu'avec la version publique.

### B. L'utilisateur seul fait monter la version publique (Android)
Quand une version de test est prête, Android envoie à l'utilisateur une demande courte :
- le numéro proposé et pourquoi (2e ou 3e chiffre) ;
- ce qui change pour l'utilisateur, en trois lignes : c'est le texte du journal (C) ;
- l'avis de l'agent UX sur cette version (il relit déjà chaque version avant publication).

La release publique (`gh release create`, donc `version.json`) ne se fait qu'après son « oui ».
Plusieurs corrections du même jour se regroupent en une seule version publique.

Règle à ajouter au `CLAUDE.md` (par Android, sur `main`), à la suite de la ligne « Versions » :
« Every build goes first to the test channel (`version-test.json`, `/tv-test/`). A public
version (a GitHub release, `version.json`, `/tv/`) only after the user says yes to a short
request: number and why, what changes in three lines, the UX agent's view. »

### C. Journal des nouveautés (Android, puis web)
- **Source** : un fichier dans `main`, par exemple `tv/changelog.json` (à Android de choisir
  l'endroit) : une entrée par version publique, avec la date et le texte dans les 8 langues.
  Le corps de la release GitHub et les `notes` de `version.json` en sont tirés, et non l'inverse.
  Les versions de test n'y entrent pas.
- **Historique** : reprendre les 26 releases. Les corrections (3e chiffre) se lisent sous leur
  version (0.5.1 à 0.5.14 sous 0.5), pour que le journal reste lisible. Traduire en 8 langues.
- **Publié** par le workflow du feed en `ralenti.app/changelog.json`, à côté de `version.json`.
- **Appli Android** : Réglages › « Nouveautés » (titre dans les 8 langues), la liste des versions,
  la plus récente en haut, ouvrable à la télécommande. Le numéro de version en bas des Réglages y
  mène aussi.
- **Appli web** : la même entrée dans ses Réglages, lue depuis le même `changelog.json`
  (le web suit Android).
- **Site d'installation** : une page `ralenti.app/nouveautes/` (web, `docs/site/build.py`), dans
  la langue du navigateur, liée depuis le pied de page. C'est elle que les curieux trouveront.
- Option, à décider par l'utilisateur plus tard : montrer les nouveautés une fois, au premier
  lancement après une mise à jour.

### Versions qui en résultent
Le journal est un écran que l'utilisateur voit : 2e chiffre (0.12.0). Le canal de test ne se
voit pas pour le public.

## Recommandation
Faire A, B et C ensemble, à partir de 0.12.0, sans nouvel agent : la première version de test
de 0.12.0 sera celle qui apporte le journal, et la première demande « je monte en 0.12.0 ? »
inaugurera la règle.

## Décision
2026-12-09 : l'utilisateur accepte (« oui, écris la proposition et confie-la à android et web »)
et veut le journal lisible aujourd'hui. Confiée à Android (A, B, C côté appli, workflow et
`CLAUDE.md`) et à web (appli web, `/tv-test/`, page du site).

2026-12-09, plus tard (android) : 0.12.0-test.1 et test.2 sur le canal de test (`version-test.json`,
prereleases GitHub) ; journal en 9 textes (pt-BR en plus) sur `ralenti.app/changelog.json` et
`ralenti.app/nouveautes/` ; règle de publication ajoutée au `CLAUDE.md`. Côté web : Réglages ›
Nouveautés et `/tv-test/`. La 0.12.0 publique attend la demande courte à l'utilisateur.
