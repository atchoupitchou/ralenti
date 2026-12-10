# Page `ralenti.app/vpn/technique/` : « Comment marche un VPN, à la maison » (proposition, 10 décembre 2026)

Demande directe de l'utilisateur : « une explication technique des VPN, limitée à un usage
domestique », puis : « l'explication technique peut faire l'objet d'une page à part, plus
technique ».

- **Une page à part,** liée depuis `/vpn/` par une ligne placée après « Quand un VPN aide » :
  « Comment ça marche, techniquement : navigateur, appareil ou routeur → ».
- **L'adresse** est à choisir par web, sur le modèle des autres pages.
- **Le texte** est en français, à traduire dans les 14 langues.

---

## Comment marche un VPN, à la maison

Sur Internet, chaque appareil sort avec une **adresse IP**, attribuée par ta box. YouTube en
déduit ton pays. Un VPN fait passer ta connexion par un serveur dans le pays que tu choisis :
YouTube voit alors l'adresse de ce serveur, et c'est ce pays qui compte.

**Ce qui passe par le VPN dépend de l'endroit où tu l'actives :**

| Où tu l'actives | Ce qui passe par le VPN | Le reste |
|---|---|---|
| **Une extension dans le navigateur** (Chrome, Firefox, Edge) | Seulement ce navigateur, tous ses onglets | Les autres navigateurs, les applis et les autres appareils gardent ton adresse |
| **Le logiciel installé sur l'appareil** (ordinateur, téléphone, TV Android, Fire TV) | Tout l'appareil : navigateurs et applis | Les autres appareils de la maison gardent ton adresse |
| **Le routeur** (ou une box qui le permet) | Tout le trafic Internet de la maison : chaque appareil branché dessus, même ceux qui n'ont pas d'appli VPN, comme une TV Samsung ou LG | Rien : toute la maison sort par le pays choisi |

**Ce que ça veut dire pour Ralenti :**
- **Sur ordinateur, avec `/web` :** l'extension suffit.
- **Sur une TV Android, une Google TV ou un Fire TV :** installe le logiciel du VPN sur la TV
  elle-même. Le VPN de ton téléphone ou de ton ordinateur ne change rien pour la TV.
- **Sur une TV Samsung ou LG :** elles n'ont pas d'appli VPN. La solution est le VPN installé sur
  le routeur : la TV passe par lui sans rien régler, comme tout le reste de la maison. L'autre
  solution est de brancher un boîtier Android TV ou Fire TV et d'y installer le VPN.

**Bon à savoir :**
- **Ce qui est masqué :** ton adresse, donc ton pays, pour les sites que tu visites. Ton
  fournisseur d'accès voit que tu utilises un VPN, mais pas ce que tu regardes.
- **Ce qui ne change pas :** ton compte YouTube ou Google reste le même. Le VPN ne débloque que
  ce qui dépend du pays de connexion.
- **La vitesse :** un serveur proche est plus rapide. La France vers l'Italie ou l'Allemagne ne se
  sent presque pas ; vers les États-Unis, la vidéo peut mettre un peu plus de temps à démarrer.
- **Au routeur, tout est concerné :** toute la maison change de pays, y compris les services
  qui affichent du contenu local (météo, télé de rattrapage, banque). Beaucoup de logiciels VPN
  permettent d'exclure certaines applis ou certains sites ; au routeur, c'est plus rare.

## Ce qui peut trahir ton vrai pays

- **Les fuites DNS.** Avant d'ouvrir un site, l'appareil demande son adresse à un annuaire, le
  DNS, souvent celui de ta box. Si cette question ne passe pas par le VPN, ton fournisseur
  d'accès la voit. Les bons logiciels VPN imposent leur propre DNS ; l'option s'appelle souvent
  « protection contre les fuites DNS ».
- **WebRTC, dans le navigateur.** Cette technique d'appel vidéo peut révéler ta vraie adresse,
  même avec une extension VPN. Les extensions sérieuses la bloquent ; vérifie que l'option est
  active.
- **IPv6.** Si ta box donne une adresse IPv6 et que le VPN ne gère que l'IPv4, une partie du trafic
  peut sortir sans le VPN. La plupart des logiciels VPN bloquent l'IPv6 ou le font passer par le
  tunnel.
- **La localisation de l'appareil.** Un téléphone peut aussi donner sa position par le GPS. Pour
  les vidéos, YouTube se fie surtout à l'adresse de connexion.

## Les réglages utiles

- **Le protocole.** WireGuard (NordLynx chez NordVPN) et Lightway, le protocole d'ExpressVPN,
  sont les plus rapides, et les meilleurs choix pour la vidéo. OpenVPN est plus ancien et plus lent, mais il marche
  sur presque tous les routeurs.
- **L'arrêt d'urgence (kill switch).** Il coupe Internet si le VPN tombe, pour que rien ne sorte
  avec ta vraie adresse.
- **Le tunnel partagé (split tunneling).** Il choisit les applis qui passent par le VPN : par
  exemple Ralenti par l'Italie, la banque et la télé de rattrapage par la France.
- **Le DNS intelligent (Smart DNS),** proposé par certains VPN. Il ne change pas ton adresse :
  il détourne seulement certains sites, ceux que le service a prévus, par ses serveurs dans
  l'autre pays. Il se règle sur une TV Samsung ou LG et il est rapide, mais **il ne débloque
  YouTube que si le service le prévoit, ce qui est rare.** Vérifie-le avant de t'abonner ; sinon,
  préfère le VPN sur le routeur. S'il marche, règle le pays à la main dans Ralenti (Réglages ›
  Pays) : Ralenti, lui, voit encore ta vraie connexion.

## Le VPN sur le routeur, en pratique

- **La box de l'opérateur** ne sait souvent pas faire client VPN. On branche alors derrière elle
  un routeur compatible WireGuard ou OpenVPN (Asus, GL.iNet, routeurs sous OpenWrt), et les
  appareils se connectent au wifi de ce routeur.
- **Deux wifi à la maison :** le wifi de la box sort par la France, celui du routeur VPN par le
  pays choisi. On branche la TV sur l'un ou l'autre selon ce qu'on veut regarder.
- **Changer de pays** demande d'aller dans l'interface du routeur : c'est moins souple qu'une
  appli.
- **Le débit** dépend de la puissance du routeur : avec WireGuard, un routeur récent suffit
  largement pour de la vidéo en 4K.
