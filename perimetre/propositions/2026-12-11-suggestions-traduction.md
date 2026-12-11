# Suggestions de traduction par les visiteurs

- **Demande de l'utilisateur,** relayée par ux le 11 décembre 2026 : « pourquoi pas mettre une
  rubrique où les utilisateurs du site peuvent envoyer leur traduction par message ? », puis, après
  les options d'ux : « formulaire sur la page ».
- **Raison :** il n'y a pas de relecteur natif pour l'espagnol, le turc, le japonais, le thaï, le
  grec et l'arabe. Les pages de match existent désormais dans 13 langues.
- **Statut :** accepté le 11 décembre 2026 (« oui, lance le formulaire, juste le tri du lundi ») ; confié à android et web. **En ligne le 11 décembre 2026 (main 63d085e),** essai de l'utilisateur réussi.
- **Ce qui a été construit (écarts au cadrage) :** stockage dans un Durable Object (SQLite) et non D1 ; envoi à `https://api.ralenti.app/suggest` ; export par `GET https://api.ralenti.app/suggest/export` avec `Authorization: Bearer <clé de ~/.config/ralenti/suggest.key>` ; suppression après tri par `DELETE` sur la même adresse avec `?at=<ms>,…`. Export vérifié le 11/12 (200, vide).

## Ce que voit le visiteur (proposition d'ux, reprise)
- **Où :** sur chaque page qui n'est pas en français (accueils, guide VPN, page technique, pages de
  match, `/web`), en bas de page.
- **Ce qu'il voit :** une ligne discrète dans la langue de la page, « Une erreur de traduction ?
  Propose mieux ».
- **Le formulaire,** ouvert sur place, déjà rempli avec l'adresse de la page et la langue :
  - **le texte actuel**, facultatif, repris de la sélection s'il y en a une ;
  - **ta version**, obligatoire, 500 caractères au plus ;
  - le bouton « Envoyer », puis « Merci, on regarde ».
- **Ce qu'on ne demande pas :** ni compte, ni nom, ni e-mail.

## Où arrivent les messages, et qui les lit
**Retenu : une petite base Cloudflare (D1), sans e-mail** (choix de l'utilisateur : « juste le tri du lundi »).
- Un Worker `cloudflare/suggest/`, côté android, reçoit l'envoi, le vérifie, puis l'enregistre
  dans une base D1. La base est gratuite à ce volume.
- **Le tri :** une fois par semaine, avec l'étude de trafic du lundi, périmètre lit la base par un
  point de lecture du Worker (`GET /api/suggest/export`), protégé par un secret partagé que
  android range dans `~/.config/ralenti/suggest.key` :
  - il classe les suggestions (juste, à discuter, spam) ;
  - il envoie les corrections à qui possède le texte :
    - android pour `strings.xml` et `docs/site/match_texts.py` ;
    - web pour `strings.web.json` et `docs/site/build.py` ;
  - il en rend compte à l'utilisateur.
- **Rien n'est appliqué automatiquement.** Une suggestion ne change jamais un texte en ligne
  d'elle-même : c'est la seule défense contre le vandalisme.
- **En cas de doute** entre deux propositions, on garde le texte actuel et on note la question pour
  un futur relecteur natif.

## Contre le spam
- **Cloudflare Turnstile,** en mode invisible : gratuit et sans casse-tête pour le visiteur. Le
  Worker vérifie le jeton avant tout enregistrement.
- **Un champ caché** que seuls les robots remplissent.
- **Des refus simples :**
  - plus de 500 caractères ;
  - des liens (`http`, `www.`) ;
  - une page qui n'est pas sur `ralenti.app`.
- **Une limite de débit :** 5 envois par heure et par adresse IP, par la règle de limitation
  gratuite de Cloudflare ou par un compteur dans le Worker. L'adresse sert au compteur, puis elle
  est oubliée.

## Ce qui est enregistré
L'adresse de la page, la langue, le texte actuel (s'il est donné), la version proposée, la date et
le jeton de version du site.

**Pas d'adresse IP, pas de pays, pas de cookie.** Turnstile est un service de Cloudflare, qui
héberge déjà le site.

## La ligne pour la page de confidentialité (`/confidentialite/`)
> **Suggestions de traduction.** Si tu proposes une traduction par le formulaire en bas des pages,
> nous enregistrons la page, la langue, le texte que tu cites et ta proposition, avec la date. Rien
> d'autre : ni nom, ni adresse e-mail, ni adresse IP. Ces suggestions servent seulement à corriger
> nos textes, et nous les effaçons au bout d'un an. Pour vérifier qu'un humain écrit, le formulaire
> utilise Cloudflare Turnstile, qui peut analyser des signaux techniques du navigateur sans cookie
> publicitaire.

## Les textes (français ; web les traduit dans les 14 langues comme les autres)
| Clé | Français |
|---|---|
| `suggest_link` | Une erreur de traduction ? Propose mieux |
| `suggest_title` | Proposer une meilleure traduction |
| `suggest_current` | Le texte actuel (facultatif) |
| `suggest_yours` | Ta version |
| `suggest_send` | Envoyer |
| `suggest_thanks` | Merci ! On regarde chaque proposition. |
| `suggest_error` | L'envoi n'a pas marché. Réessaie dans un moment. |
| `suggest_note` | Pas besoin de compte ni d'e-mail. |

Le lien n'est pas affiché sur les pages françaises, mais le formulaire marche aussi en français.

## Dans les applis
- **`/web` :** oui, dans Réglages › Langue, avec le même formulaire. On le fera après le site, avec
  le même Worker.
- **`/tv` et Android TV : non.** Taper un texte à la télécommande est pénible, et il y a peu de
  chances qu'un spectateur le fasse.
- **Le téléphone Android :** plus tard, si le formulaire du site sert vraiment.

## Partage du travail
| Qui | Quoi |
|---|---|
| **android** | Le Worker `cloudflare/suggest/` (Turnstile, contrôles, D1), sa route `ralenti.app/api/suggest` et le point de lecture `GET /api/suggest/export` protégé par un secret, la clé Turnstile, et la ligne dans le générateur des pages de match (`match_texts.py`) |
| **web** | La ligne et le formulaire (une seule source partagée, comme `sitebar.py`) sur les accueils, les pages VPN et technique, et `/web` ; les textes dans les 14 langues ; la ligne de la page de confidentialité |
| **ux** | La relecture sur téléphone et ordinateur, et un envoi d'essai dans chaque sens |
| **périmètre** | Le tri chaque lundi, par le point de lecture protégé |
| **L'utilisateur** | Rien, sauf si la clé Turnstile ne peut pas être créée par l'API : alors un clic dans le tableau de bord de Cloudflare |

## Coût
**0 €.** Turnstile, et D1 (5 Go et 5 millions de lectures par jour) sont gratuits à ce volume.
