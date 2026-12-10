# Guide VPN : paragraphe « Sur ordinateur, avec /web » (proposition, 10 décembre 2026)

Demande de l'utilisateur, relayée par ux. Il se place dans `/vpn/` (`perimetre/textes/vpn.md`),
juste après « Sur la TV, en trois étapes ». Il est en français, à traduire dans les 14 langues du
site.

Ce texte suit la décision du 10 décembre : `ralenti.app` garde son guide VPN tel quel. Les
versions de magasin n'auront pas ce texte.

---

## Sur ordinateur, avec ralenti.app/web

Sur un ordinateur, pas besoin d'installer un VPN pour tout l'appareil : **un VPN dans le
navigateur suffit**. Le lecteur YouTube de Ralenti tourne dans la page. YouTube et Ralenti voient
donc le pays que tu as choisi dans le navigateur.

1. Active le VPN de ton navigateur et choisis un pays.
2. Ouvre `ralenti.app/web` dans ce navigateur. En haut, 📍 affiche le pays choisi.
3. Les résumés réservés à ce pays s'ouvrent.

**Quatre façons de faire :**
- **Firefox : gratuit, intégré.** Firefox a un VPN gratuit, avec un compte Mozilla et 50 Go par
  mois (environ 300 résumés en haute définition). Le choix du pays est limité à quelques pays,
  dont les États-Unis, le Royaume-Uni, l'Allemagne, la France et le Canada.
  - Les États-Unis suffisent pour la Ligue des champions.
  - Le service n'est pas encore ouvert dans tous les pays.
- **L'extension Proton VPN : gratuite, avec un compte Proton.** En gratuit, tu ne choisis pas le
  pays : Proton t'en attribue un parmi une dizaine. C'est pratique pour essayer, mais aléatoire pour
  un résumé précis. Le choix du pays est dans l'offre payante.
- **Brave : payant** (environ 10 € par mois), avec plus de 40 pays.
- **L'extension de ton VPN.** NordVPN, Surfshark et ExpressVPN ont une extension pour Chrome,
  Firefox et Edge, avec le même abonnement que leur appli TV. Choisis le pays dans l'extension.

**Bon à savoir :**
- **Le VPN du navigateur ne sert que dans ce navigateur.** Il ne change rien pour l'appli Ralenti
  sur Android TV, Google TV ou Fire TV, ni pour le navigateur d'une TV Samsung ou LG. Pour la TV,
  voir « Sur la TV, en trois étapes ».
- **Ferme et rouvre `ralenti.app/web`** après avoir changé de pays, pour que la liste des
  résumés se mette à jour.

---

## À vérifier avant publication (essai réel)
On ne peut pas l'essayer d'ici : il faut un compte Mozilla, et la page de Mozilla refuse les
lectures automatiques. À faire par l'utilisateur, ou par ux avec son accord.

1. **Firefox :**
   - la liste exacte des pays proposés (Paramètres › VPN), depuis la France ;
   - essayer 3 résumés « Indisponible en France » de `/web` : 2 de Ligue des champions et 1 de
     Ligue Europa, avec le pays réglé sur les États-Unis.
2. **L'extension Proton gratuite :** le pays attribué, et si les mêmes 3 résumés s'ouvrent.
3. **Dans les deux cas :** `/web` affiche-t-il le bon pays (📍) sans recharger ?
4. **Ensuite,** retirer de ce texte ce qui ne se vérifie pas : la liste des pays de Firefox, la
   phrase sur la fermeture de la page.

**Sources** (à confirmer par l'essai) :
- Firefox, choix du pays depuis Firefox 151 (avril 2026) :
  [TechRadar](https://www.techradar.com/vpn/vpn-services/firefoxs-free-vpn-now-lets-you-pick-your-favorite-server-location),
  [gHacks](https://www.ghacks.net/2026/04/29/firefox-151-adds-server-location-selection-to-built-in-vpn-with-five-countries-at-launch/),
  [Gizmodo](https://gizmodo.com/best-vpn/mozilla-vpn/firefox-vpn). Les listes de pays ne
  concordent pas.
- Proton, extension gratuite sans choix du pays, 10 pays gratuits :
  [natchecker](https://natchecker.com/blog/protonvpn-free-countries),
  [avisvpn](https://avisvpn.com/en/articles/proton-vpn-free/).
- Brave, 9,99 $ par mois, 40+ pays : [Brave](https://brave.com/en-in/firewall-vpn),
  [Gizmodo](https://gizmodo.com/best-vpn/brave-vpn).
- Les extensions qui n'agissent que sur le navigateur :
  [Tom's Guide](https://www.tomsguide.com/best-picks/best-vpn-extensions).
