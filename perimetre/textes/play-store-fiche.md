# Fiche Play Store de l'édition télé (brouillon)

Demande d'android (t1q, 14 décembre) : ce que la fiche attend de périmètre, pour le jour où
l'utilisateur dira oui à la soumission. Édition télé seule, paquet `app.ralenti`, compte au nom de
l'utilisateur (décisions du 14 décembre). **Brouillon : rien n'est soumis.**

Règles suivies : pas de logo ni de nom de ligue mis en avant, pas de VPN, pas de pays bloqués,
aucune affiliation laissée entendre avec YouTube ou les ligues (règles Google sur la propriété
intellectuelle, l'usurpation et les mots-clés en trop).

## Anglais (langue par défaut)

**Titre** (26/30) : `Ralenti: Sports Highlights`

**Description courte** (76/80) :
`Every match's highlights from official YouTube channels, sorted for your TV.`

**Description longue** :

```
After a game, its highlights come out on many YouTube channels: leagues, clubs and broadcasters,
in different languages and lengths. Ralenti gathers them in one place, made for the TV remote.

• Pick your competitions once, then press OK: the latest highlights are on the first screen.
• Football, basketball and rugby: more than 30 competitions from Europe, the Americas and Asia.
• Each match lists every version available where you are: language, length, channel.
• Highlights in your language first, when a broadcaster publishes one.
• No account, no sign-in, no ads in the app, no algorithm: your choices, in plain sight.
• 14 languages.

Videos play in YouTube's own player, from the official channels of leagues, clubs and
broadcasters. Ralenti hosts no video and collects no personal data.

Ralenti is an independent, open-source project. It is not affiliated with YouTube, Google, or any
league, club or broadcaster; their names belong to their owners.
```

## Français

**Titre** (26/30) : `Ralenti : résumés de sport`

**Description courte** (74/80) :
`Les résumés de chaque match, des chaînes YouTube officielles, sur ta télé.`

**Description longue** :

```
Après un match, ses résumés sortent sur beaucoup de chaînes YouTube : ligues, clubs et
diffuseurs, dans plusieurs langues et durées. Ralenti les rassemble en un seul endroit, pensé pour
la télécommande.

• Choisis tes compétitions une fois, puis appuie sur OK : les derniers résumés sont sur le
  premier écran.
• Football, basket et rugby : plus de 30 compétitions d'Europe, d'Amérique et d'Asie.
• Chaque match liste toutes les versions visibles chez toi : langue, durée, chaîne.
• Les résumés dans ta langue d'abord, quand un diffuseur en publie.
• Pas de compte, pas de connexion, pas de pub dans l'appli, pas d'algorithme : tes choix, à la vue.
• 14 langues.

Les vidéos se lisent dans le lecteur de YouTube, depuis les chaînes officielles des ligues, des
clubs et des diffuseurs. Ralenti n'héberge aucune vidéo et ne collecte aucune donnée personnelle.

Ralenti est un projet indépendant et open source, sans lien avec YouTube, Google, ni aucune ligue,
club ou diffuseur ; leurs noms appartiennent à leurs propriétaires.
```

Les 12 autres langues de l'appli : à traduire depuis l'anglais une fois le texte validé (même
tri que les autres traductions, relecture native quand c'est possible).

## Catégorie et coordonnées

- Catégorie : **Sports**. Type : application. Gratuite, sans achat, sans publicité.
- E-mail de contact : contact@ralenti.app. Site : https://ralenti.app. Règles de
  confidentialité : https://ralenti.app/confidentialite/ (à relire pour l'édition store : elle ne
  doit pas parler de VPN ; à demander à web).

## Classification du contenu (questionnaire IARC), réponses proposées

- Catégorie de l'appli : « Tout autre type d'application » (ni jeu, ni réseau social).
- Violence, sexe, langage grossier, drogues, jeux d'argent : **non**. Les résumés de sport ne
  montrent que du sport ; pas de sport de combat dans le catalogue.
- Interactions entre utilisateurs, partage de contenus, partage de la position : **non**.
- Achats numériques : **non**.
- Accès libre à Internet (navigateur) : **non** (seulement YouTube et le flux de Ralenti).
- Résultat attendu : tout public (PEGI 3, ESRB Everyone).

## Sécurité des données, réponses proposées

Ce que l'appli contacte (lu dans le code, **confirmé par android pour la variante store** le 14 décembre) :
- le flux `https://ralenti.app/feed.json` (lecture seule, rien n'est envoyé ; repli sur GitHub Pages si ralenti.app ne répond pas) ;
- `https://www.cloudflare.com/cdn-cgi/trace` pour connaître le pays (traité sur le moment, rien
  n'est gardé ni envoyé à Ralenti) ;
- le lecteur YouTube (`youtube.com/iframe_api`, `youtube-nocookie.com`, et le pays que YouTube
  donne) et les miniatures `i.ytimg.com`.
- Bibliothèques : AndroidX, OkHttp, Coil, kotlinx ; aucun SDK de mesure, de publicité ou de
  plantage. Permissions : Internet et état du réseau ; `REQUEST_INSTALL_PACKAGES` retirée du
  manifeste store (vérifié dans le manifeste final).
- Les réglages restent sur l'appareil.

Réponses :
- L'appli collecte ou partage-t-elle des données utilisateur ? **Non.**
- Le pays est déduit sur l'appareil à partir d'une réponse de Cloudflare et n'est envoyé nulle
  part : traitement éphémère, non déclaré comme collecte.
- Lecteur : l'API officielle du lecteur YouTube iframe dans une WebView, sans script ajouté ;
  sinon l'appli YouTube officielle. Ce que YouTube recueille relève de ses propres règles.
- Chiffrement en transit : oui (HTTPS). Suppression des données : sans objet (aucune donnée).

## Testeurs (test fermé, 14 jours)

Au moins 12 personnes avec une Android TV ou une Google TV (Chromecast avec Google TV, téléviseurs
Sony, TCL, Philips…), un compte Google chacune, qui gardent l'appli installée 14 jours. **C'est à
l'utilisateur de les trouver** (proches, collègues, clubs). Le Fire TV Stick ne compte pas (pas de
Play Store). Je peux préparer le message d'invitation.
