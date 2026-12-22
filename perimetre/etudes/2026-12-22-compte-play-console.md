# Créer le compte développeur Google Play (personnel), avant Noël

22 déc. 2026. Demandé par l'utilisateur (« me guider pour la création d'un compte développeur Play
Store. le but est de le faire avant noel »), par l'orchestrateur. Lu dans l'aide officielle de Play
Console (pages en fin de document). La page d'inscription elle-même demande une connexion : l'ordre
exact des écrans est celui de l'aide, il peut légèrement différer. C'est l'utilisateur qui tape son
identité et ses données de paiement ; aucun agent ne les voit ni ne les enregistre.

## Ce que permet « avant Noël »
- **Oui :** créer le compte, payer les 25 $, faire vérifier l'identité et l'appareil Android.
- **Non :** la mise en production. Un compte personnel récent doit d'abord faire un test fermé avec
  **au moins 12 testeurs inscrits pendant 14 jours d'affilée**, puis demander l'accès à la
  production (examen « en général 7 jours ou moins »). Au plus tôt, la production arrive donc 3 à
  4 semaines après la vérification : vers mi-janvier si le test fermé commence fin décembre.
- L'appli Play (TV, paquet `app.ralenti`, branche `store` d'android) attend de toute façon son
  propre oui avant toute mise en ligne, test fermé compris.

## À avoir sous la main
1. **Un compte Google.** Je conseille un compte Google dédié à Ralenti plutôt que le compte
   personnel : le propriétaire d'un compte développeur ne peut pas être changé ensuite.
2. **Une pièce d'identité** de l'EEE ou de Suisse : passeport, carte d'identité, permis de conduire
   ou titre de séjour ; valide, en couleur, lisible, pas une photocopie.
3. **Un justificatif de domicile de moins de 90 jours** : facture d'électricité, d'eau, de gaz ou
   d'internet, attestation d'assurance, relevé bancaire. Nom et adresse doivent être **exactement**
   ceux du profil de paiement.
4. **Une carte bancaire** Visa, Mastercard ou American Express. Les cartes prépayées sont refusées.
5. **Un téléphone** qui reçoit un SMS (code de vérification ; l'appel vocal est possible si le SMS
   tarde).
6. **Un appareil Android** physique, Android 10 ou plus, non rooté, avec l'appli « Play Console ».
   Il n'a pas besoin de porter le numéro de téléphone donné.
7. **L'e-mail de développeur, public sur la fiche :** je propose `contact@ralenti.app`, déjà
   affichée sur le site. Vérifier avant qu'elle reçoit bien le courrier (un code y sera envoyé).
8. **L'e-mail de contact, pour Google seulement** : une adresse que l'utilisateur lit vraiment ;
   Google demande qu'elle reste joignable toute la vie du compte.
9. **Site web** : `https://ralenti.app`.

## Les étapes, une à la fois
1. **Se connecter** au compte Google choisi, puis ouvrir `play.google.com/console/signup`.
2. **Type de compte : « Personnel »** (« Yourself » / « Pour vous »). Personnel peut devenir
   entreprise plus tard ; l'inverse est impossible.
3. **Profil de paiement** : créer ou choisir le profil Google de paiement, avec nom légal et
   adresse tels qu'ils figurent sur la pièce d'identité. C'est lui qui fixe le nom légal affiché.
4. **Nom de développeur** (public) : « Ralenti ». Il peut différer du nom légal ; Google l'examine.
5. **Coordonnées** : e-mail de contact, téléphone de contact, e-mail de développeur, site web ;
   chacun reçoit un code à recopier.
6. **Statut de commerçant (trader)**, demandé dans l'UE : Ralenti est gratuite, sans pub ni achat
   dans l'appli. Je suppose que la réponse est « non, je ne suis pas commerçant » ; une réponse
   « oui » rendrait publics l'adresse et le téléphone. À l'utilisateur de juger sa situation.
7. **Accepter le contrat de distribution** des développeurs, et **payer les 25 $** (non
   remboursés si l'identité est invalide).
8. **Vérification d'identité** : envoyer la photo de la pièce et du justificatif de domicile. Google
   ne donne pas de délai ; compter quelques jours.
9. **Vérification de l'appareil Android** : dans Play Console, tâche « Vérifier que vous avez accès
   à un appareil mobile Android » → « Afficher les détails » → scanner le QR code avec le
   téléphone → dans l'appli Play Console, choisir le compte et toucher « Vérifier ». Moins d'une
   minute.
10. **Téléphone de contact** : sa vérification ne s'ouvre qu'après l'identité et l'appareil.

Une fois ces étapes faites, le compte peut créer l'appli et lancer un test fermé ; la production
reste fermée jusqu'à l'accès accordé.

## Ce qui est public sur Google Play
Le nom légal, le pays et l'e-mail de développeur. L'adresse complète seulement si l'appli rapporte
de l'argent sur Google Play (ce n'est pas le cas de Ralenti).

## Après
- Quand le compte existe, périmètre note la date ici et prévient l'orchestrateur, qui avertit
  android (t1q).
- Il faudra 12 testeurs pour 14 jours : leur liste et leur recrutement sont une autre décision.
- Le même compte servira à la vérification des développeurs Android pour l'APK du site (partout
  en 2027).

## Pages lues
- Required information to create a Play Console developer account : https://support.google.com/googleplay/android-developer/answer/13628312
- Get started with Play Console : https://support.google.com/googleplay/android-developer/answer/6112435
- Identity verification : https://support.google.com/googleplay/android-developer/answer/10841920
- Documents accepted (France) : https://support.google.com/googleplay/android-developer/answer/15633622
- Contact details : https://support.google.com/googleplay/android-developer/answer/10840893
- Account type : https://support.google.com/googleplay/android-developer/answer/13634885
- Android device verification : https://support.google.com/googleplay/android-developer/answer/14316361
- Testing requirements : https://support.google.com/googleplay/android-developer/answer/14151465

## Sans téléphone Android (22 déc.)
L'utilisateur n'a ni téléphone ni tablette Android à lui. D'après l'aide (answer/14316361) :
l'appareil n'est exigé qu'avant de rendre une appli disponible ; il doit être physique, non rooté,
Android 10 ou plus ; un émulateur, une VM ou une télé Android ne comptent pas (l'appli Play
Console n'existe que pour téléphone, tablette et ordinateur) ; un même appareil peut vérifier
plusieurs comptes. Les étapes 1 à 8 se font donc avant Noël, l'étape 9 en janvier, avec
l'appareil d'un proche (gratuit) ou un téléphone d'occasion (environ 40 à 80 €). Un appareil du
travail seulement avec l'accord de l'employeur : déconseillé.
