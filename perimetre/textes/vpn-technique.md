# Guide VPN : section « Comment ça marche, à la maison » (proposition, 10 décembre 2026)

Demande directe de l'utilisateur : « une explication technique des VPN, limitée à un usage
domestique ». Elle se place dans `/vpn/`, juste après « Quand un VPN aide » et avant « Sur la TV,
en trois étapes ». Texte français, à traduire dans les 14 langues du site.

---

## Comment ça marche, à la maison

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
