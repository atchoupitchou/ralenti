"""The page « Comment marche un VPN, à la maison » (ralenti.app/vpn/technique/), in the 14 languages.

Its text: perimetre/textes/vpn-technique.md (a373607), asked by the user: « une explication technique des VPN, limitée
à un usage domestique », « une page à part, plus technique ». The guide links to it after « Quand un VPN aide ».
One correction to the scope's text: Lightway is ExpressVPN's own protocol, not WireGuard.
"""


# The first part: the principle, the table, what it means for Ralenti, good to know. how_rows: (where, what goes through the VPN, the rest) for the browser, the device, the router.
# {web}: the link to ralenti.app/web.
HOW = {
    "fr": dict(
        how_t="Comment ça marche, à la maison",
        how1="Sur Internet, chaque appareil sort avec une <b>adresse IP</b>, attribuée par ta box. YouTube en déduit "
             "ton pays. Un VPN fait passer ta connexion par un serveur dans le pays que tu choisis : YouTube voit "
             "alors l’adresse de ce serveur, et c’est ce pays qui compte.",
        how_by="Ce qui passe par le VPN dépend de l’endroit où tu l’actives :",
        how_cols=("Où tu l’actives", "Ce qui passe par le VPN", "Le reste"),
        how_rows=[("<b>Une extension dans le navigateur</b> (Chrome, Firefox, Edge)", "Seulement ce navigateur, tous ses onglets",
                   "Les autres navigateurs, les applis et les autres appareils gardent ton adresse"),
                  ("<b>Le logiciel installé sur l’appareil</b> (ordinateur, téléphone, TV Android, Fire TV)",
                   "Tout l’appareil : navigateurs et applis", "Les autres appareils de la maison gardent ton adresse"),
                  ('<b>Le routeur</b> (ou une box qui le permet)',
                   'Tout le trafic Internet de la maison : chaque appareil branché dessus, même ceux qui n’ont pas d’appli VPN, comme une TV Samsung ou LG',
                   "Rien : toute la maison sort par le pays choisi")],
        how_r_t="Ce que ça veut dire pour Ralenti :",
        how_r=["<b>Sur ordinateur, avec {web} :</b> l’extension suffit.",
               "<b>Sur une TV Android, une Google TV ou un Fire TV :</b> installe le logiciel du VPN sur la TV elle-même. "
               "Le VPN de ton téléphone ou de ton ordinateur ne change rien pour la TV.",
               '<b>Sur une TV Samsung ou LG :</b> elles n’ont pas d’appli VPN. La solution est le VPN installé sur le routeur : la TV passe par lui sans rien régler, comme tout le reste de la maison. L’autre solution est de brancher un boîtier Android TV ou Fire TV et d’y installer le VPN.'],
        how_know=["<b>Ce qui est masqué :</b> ton adresse, donc ton pays, pour les sites que tu visites. Ton fournisseur "
                  "d’accès voit que tu utilises un VPN, mais pas ce que tu regardes.",
                  "<b>Ce qui ne change pas :</b> ton compte YouTube ou Google reste le même. Le VPN ne débloque que ce qui "
                  "dépend du pays de connexion.",
                  "<b>La vitesse :</b> un serveur proche est plus rapide. La France vers l’Italie ou l’Allemagne ne se sent "
                  "presque pas ; vers les États-Unis, la vidéo peut mettre un peu plus de temps à démarrer.",
                  "<b>Au routeur, tout est concerné :</b> toute la maison change de pays, y compris les services qui "
                  "affichent du contenu local (météo, télé de rattrapage, banque). Beaucoup de logiciels VPN permettent "
                  "d’exclure certaines applis ou certains sites ; au routeur, c’est plus rare."]),
    "en": dict(
        how_t="How it works at home",
        how1="On the internet, every device goes out with an <b>IP address</b>, given by your router. YouTube works out "
             "your country from it. A VPN sends your connection through a server in the country you pick: YouTube then "
             "sees that server’s address, and that country is what counts.",
        how_by="What goes through the VPN depends on where you turn it on:",
        how_cols=("Where you turn it on", "What goes through the VPN", "The rest"),
        how_rows=[("<b>An extension in the browser</b> (Chrome, Firefox, Edge)", "Only that browser, all its tabs",
                   "Other browsers, apps and other devices keep your address"),
                  ("<b>The app installed on the device</b> (computer, phone, Android TV, Fire TV)",
                   "The whole device: browsers and apps", "The other devices at home keep your address"),
                  ('<b>The router</b> (or an internet box that allows it)',
                   'All the home’s internet traffic: every device connected to it, even those without a VPN app, like a Samsung or LG TV',
                   "Nothing: the whole home goes out through the country you picked")],
        how_r_t="What it means for Ralenti:",
        how_r=["<b>On a computer, with {web}:</b> the extension is enough.",
               "<b>On an Android TV, Google TV or Fire TV:</b> install the VPN’s app on the TV itself. The VPN on your "
               "phone or computer changes nothing for the TV.",
               '<b>On a Samsung or LG TV:</b> they have no VPN app. The answer is a VPN installed on the router: the TV goes through it with nothing to set up, like everything else at home. The other way is to plug in an Android TV or Fire TV box and install the VPN on it.'],
        how_know=["<b>What is hidden:</b> your address, and so your country, from the sites you visit. Your internet "
                  "provider sees that you use a VPN, but not what you watch.",
                  "<b>What doesn’t change:</b> your YouTube or Google account stays the same. The VPN only unlocks what "
                  "depends on the country you connect from.",
                  "<b>Speed:</b> a nearby server is faster. A hop to a neighbouring country is barely felt; to the United "
                  "States, a video may take a little longer to start.",
                  "<b>On the router, everything is affected:</b> the whole home changes country, including services that "
                  "show local content (weather, catch-up TV, banking). Many VPN apps let you leave some apps or sites "
                  "out; on a router, that is rarer."]),
    "de": dict(
        how_t="Wie es zu Hause funktioniert",
        how1="Im Internet geht jedes Gerät mit einer <b>IP-Adresse</b> hinaus, die dein Router vergibt. Daraus schließt "
             "YouTube auf dein Land. Ein VPN leitet deine Verbindung über einen Server in dem Land, das du wählst: "
             "YouTube sieht dann die Adresse dieses Servers, und dieses Land zählt.",
        how_by="Was durch das VPN geht, hängt davon ab, wo du es einschaltest:",
        how_cols=("Wo du es einschaltest", "Was durch das VPN geht", "Der Rest"),
        how_rows=[("<b>Eine Erweiterung im Browser</b> (Chrome, Firefox, Edge)", "Nur dieser Browser, alle seine Tabs",
                   "Andere Browser, Apps und andere Geräte behalten deine Adresse"),
                  ("<b>Die App auf dem Gerät</b> (Computer, Handy, Android TV, Fire TV)",
                   "Das ganze Gerät: Browser und Apps", "Die anderen Geräte im Haus behalten deine Adresse"),
                  ('<b>Der Router</b> (oder eine Box, die es erlaubt)',
                   'Der ganze Internetverkehr des Zuhauses: jedes Gerät, das daran hängt, auch ohne VPN-App, wie ein Samsung- oder LG-Fernseher',
                   "Nichts: das ganze Zuhause geht über das gewählte Land hinaus")],
        how_r_t="Was das für Ralenti heißt:",
        how_r=["<b>Am Computer, mit {web}:</b> die Erweiterung reicht.",
               "<b>Auf Android TV, Google TV oder Fire TV:</b> installiere die App des VPN auf dem Fernseher selbst. Das "
               "VPN auf deinem Handy oder Computer ändert für den Fernseher nichts.",
               '<b>Auf einem Samsung- oder LG-Fernseher:</b> sie haben keine VPN-App. Die Lösung ist ein VPN auf dem Router: Der Fernseher läuft ohne Einstellung darüber, wie alles andere im Haus. Die andere Lösung: eine Android-TV- oder Fire-TV-Box anschließen und das VPN darauf installieren.'],
        how_know=["<b>Was verborgen wird:</b> deine Adresse, also dein Land, für die Seiten, die du besuchst. Dein "
                  "Internetanbieter sieht, dass du ein VPN nutzt, aber nicht, was du schaust.",
                  "<b>Was gleich bleibt:</b> dein YouTube- oder Google-Konto. Das VPN schaltet nur frei, was vom Land "
                  "der Verbindung abhängt.",
                  "<b>Die Geschwindigkeit:</b> ein naher Server ist schneller. In ein Nachbarland merkt man es kaum; in "
                  "die USA kann ein Video etwas länger zum Starten brauchen.",
                  "<b>Am Router betrifft es alles:</b> das ganze Zuhause wechselt das Land, auch Dienste mit lokalen "
                  "Inhalten (Wetter, Mediathek, Bank). Viele VPN-Apps können einzelne Apps oder Seiten ausnehmen; am "
                  "Router ist das seltener."]),
    "es": dict(
        how_t="Cómo funciona en casa",
        how1="En internet, cada aparato sale con una <b>dirección IP</b>, que le da tu router. De ella YouTube deduce tu "
             "país. Un VPN hace pasar tu conexión por un servidor en el país que eliges: YouTube ve entonces la "
             "dirección de ese servidor, y cuenta ese país.",
        how_by="Lo que pasa por el VPN depende de dónde lo actives:",
        how_cols=("Dónde lo activas", "Lo que pasa por el VPN", "El resto"),
        how_rows=[("<b>Una extensión en el navegador</b> (Chrome, Firefox, Edge)", "Solo ese navegador, todas sus pestañas",
                   "Los demás navegadores, las apps y los demás aparatos mantienen tu dirección"),
                  ("<b>La app instalada en el aparato</b> (ordenador, móvil, Android TV, Fire TV)",
                   "Todo el aparato: navegadores y apps", "Los demás aparatos de casa mantienen tu dirección"),
                  ('<b>El router</b> (o un router de tu operador que lo permita)',
                   'Todo el tráfico de internet de la casa: cada aparato conectado a él, incluso los que no tienen app de VPN, como una tele Samsung o LG',
                   "Nada: toda la casa sale por el país elegido")],
        how_r_t="Lo que significa para Ralenti:",
        how_r=["<b>En el ordenador, con {web}:</b> basta con la extensión.",
               "<b>En una Android TV, Google TV o Fire TV:</b> instala la app del VPN en la propia tele. El VPN de tu "
               "móvil o de tu ordenador no cambia nada para la tele.",
               '<b>En una tele Samsung o LG:</b> no tienen app de VPN. La solución es el VPN instalado en el router: la tele pasa por él sin ajustar nada, como el resto de la casa. La otra solución es conectar un aparato Android TV o Fire TV e instalar en él el VPN.'],
        how_know=["<b>Lo que se oculta:</b> tu dirección, y por tanto tu país, a los sitios que visitas. Tu operador ve "
                  "que usas un VPN, pero no lo que ves.",
                  "<b>Lo que no cambia:</b> tu cuenta de YouTube o de Google sigue siendo la misma. El VPN solo "
                  "desbloquea lo que depende del país de conexión.",
                  "<b>La velocidad:</b> un servidor cercano es más rápido. Hacia un país vecino apenas se nota; hacia "
                  "Estados Unidos, el vídeo puede tardar un poco más en empezar.",
                  "<b>En el router, afecta a todo:</b> toda la casa cambia de país, incluidos los servicios con "
                  "contenido local (tiempo, tele a la carta, banco). Muchas apps de VPN permiten dejar fuera algunas "
                  "apps o sitios; en el router es más raro."]),
    "it": dict(
        how_t="Come funziona, a casa",
        how1="Su internet ogni dispositivo esce con un <b>indirizzo IP</b>, assegnato dal tuo router. Da lì YouTube "
             "ricava il tuo paese. Una VPN fa passare la connessione da un server nel paese che scegli: YouTube vede "
             "allora l’indirizzo di quel server, e conta quel paese.",
        how_by="Cosa passa dalla VPN dipende da dove la attivi:",
        how_cols=("Dove la attivi", "Cosa passa dalla VPN", "Il resto"),
        how_rows=[("<b>Un’estensione nel browser</b> (Chrome, Firefox, Edge)", "Solo quel browser, tutte le sue schede",
                   "Gli altri browser, le app e gli altri dispositivi tengono il tuo indirizzo"),
                  ("<b>L’app installata sul dispositivo</b> (computer, telefono, Android TV, Fire TV)",
                   "Tutto il dispositivo: browser e app", "Gli altri dispositivi di casa tengono il tuo indirizzo"),
                  ('<b>Il router</b> (o un modem che lo permette)',
                   'Tutto il traffico internet di casa: ogni dispositivo collegato, anche quelli senza app VPN, come una TV Samsung o LG',
                   "Niente: tutta la casa esce dal paese scelto")],
        how_r_t="Cosa vuol dire per Ralenti:",
        how_r=["<b>Sul computer, con {web}:</b> basta l’estensione.",
               "<b>Su Android TV, Google TV o Fire TV:</b> installa l’app della VPN sulla TV stessa. La VPN del telefono "
               "o del computer non cambia nulla per la TV.",
               '<b>Su una TV Samsung o LG:</b> non hanno un’app VPN. La soluzione è la VPN installata sul router: la TV ci passa senza regolare nulla, come tutto il resto della casa. L’altra soluzione è collegare un box Android TV o Fire TV e installarci la VPN.'],
        how_know=["<b>Cosa viene nascosto:</b> il tuo indirizzo, quindi il tuo paese, ai siti che visiti. Il tuo "
                  "operatore vede che usi una VPN, ma non cosa guardi.",
                  "<b>Cosa non cambia:</b> il tuo account YouTube o Google resta lo stesso. La VPN sblocca solo ciò che "
                  "dipende dal paese di connessione.",
                  "<b>La velocità:</b> un server vicino è più rapido. Verso un paese vicino quasi non si sente; verso gli "
                  "Stati Uniti il video può metterci un po’ di più a partire.",
                  "<b>Sul router, tutto cambia:</b> tutta la casa cambia paese, compresi i servizi con contenuti locali "
                  "(meteo, TV on demand, banca). Molte app VPN permettono di escludere alcune app o siti; sul router è "
                  "più raro."]),
    "pt": dict(
        how_t="Como funciona, em casa",
        how1="Na internet, cada aparelho sai com um <b>endereço IP</b>, atribuído pelo teu router. É por ele que o "
             "YouTube sabe o teu país. Uma VPN faz passar a tua ligação por um servidor no país que escolheres: o "
             "YouTube vê então o endereço desse servidor, e é esse país que conta.",
        how_by="O que passa pela VPN depende de onde a ativas:",
        how_cols=("Onde a ativas", "O que passa pela VPN", "O resto"),
        how_rows=[("<b>Uma extensão no navegador</b> (Chrome, Firefox, Edge)", "Só esse navegador, todos os separadores",
                   "Os outros navegadores, as apps e os outros aparelhos mantêm o teu endereço"),
                  ("<b>A app instalada no aparelho</b> (computador, telemóvel, Android TV, Fire TV)",
                   "O aparelho todo: navegadores e apps", "Os outros aparelhos da casa mantêm o teu endereço"),
                  ('<b>O router</b> (ou uma box que o permita)',
                   'Todo o tráfego de internet da casa: cada aparelho ligado a ele, mesmo os que não têm app de VPN, como uma TV Samsung ou LG',
                   "Nada: a casa toda sai pelo país escolhido")],
        how_r_t="O que isto quer dizer para o Ralenti:",
        how_r=["<b>No computador, com {web}:</b> a extensão chega.",
               "<b>Numa Android TV, Google TV ou Fire TV:</b> instala a app da VPN na própria TV. A VPN do telemóvel ou "
               "do computador não muda nada na TV.",
               '<b>Numa TV Samsung ou LG:</b> não têm app de VPN. A solução é a VPN instalada no router: a TV passa por ela sem configurar nada, como o resto da casa. A outra solução é ligar uma box Android TV ou Fire TV e instalar lá a VPN.'],
        how_know=["<b>O que fica escondido:</b> o teu endereço, e portanto o teu país, para os sites que visitas. O teu "
                  "operador vê que usas uma VPN, mas não o que vês.",
                  "<b>O que não muda:</b> a tua conta do YouTube ou da Google continua a mesma. A VPN só desbloqueia o "
                  "que depende do país da ligação.",
                  "<b>A velocidade:</b> um servidor perto é mais rápido. Para um país vizinho quase não se nota; para os "
                  "Estados Unidos, o vídeo pode demorar um pouco mais a começar.",
                  "<b>No router, tudo muda:</b> a casa toda muda de país, incluindo serviços com conteúdo local "
                  "(meteorologia, TV em diferido, banco). Muitas apps de VPN deixam excluir algumas apps ou sites; no "
                  "router é mais raro."]),
    "pt-BR": dict(
        how_t="Como funciona em casa",
        how1="Na internet, cada aparelho sai com um <b>endereço IP</b>, dado pelo seu roteador. É por ele que o YouTube "
             "deduz o seu país. Uma VPN passa a sua conexão por um servidor no país que você escolher: o YouTube vê "
             "então o endereço desse servidor, e é esse país que conta.",
        how_by="O que passa pela VPN depende de onde você a ativa:",
        how_cols=("Onde você ativa", "O que passa pela VPN", "O resto"),
        how_rows=[("<b>Uma extensão no navegador</b> (Chrome, Firefox, Edge)", "Só esse navegador, todas as abas",
                   "Os outros navegadores, os apps e os outros aparelhos mantêm o seu endereço"),
                  ("<b>O app instalado no aparelho</b> (computador, celular, Android TV, Fire TV)",
                   "O aparelho todo: navegadores e apps", "Os outros aparelhos da casa mantêm o seu endereço"),
                  ('<b>O roteador</b> (ou um modem que permita)',
                   'Todo o tráfego de internet da casa: cada aparelho conectado a ele, mesmo os sem app de VPN, como uma TV Samsung ou LG',
                   "Nada: a casa toda sai pelo país escolhido")],
        how_r_t="O que isso significa para o Ralenti:",
        how_r=["<b>No computador, com {web}:</b> a extensão basta.",
               "<b>Numa Android TV, Google TV ou Fire TV:</b> instale o app da VPN na própria TV. A VPN do celular ou do "
               "computador não muda nada na TV.",
               '<b>Numa TV Samsung ou LG:</b> elas não têm app de VPN. A solução é a VPN instalada no roteador: a TV passa por ela sem configurar nada, como todo o resto da casa. A outra solução é conectar um aparelho Android TV ou Fire TV e instalar a VPN nele.'],
        how_know=["<b>O que fica oculto:</b> o seu endereço, e portanto o seu país, para os sites que você visita. A sua "
                  "operadora vê que você usa uma VPN, mas não o que você assiste.",
                  "<b>O que não muda:</b> a sua conta do YouTube ou do Google continua a mesma. A VPN só libera o que "
                  "depende do país da conexão.",
                  "<b>A velocidade:</b> um servidor próximo é mais rápido. Para um país vizinho quase não se sente; para "
                  "os Estados Unidos, o vídeo pode demorar um pouco mais para começar.",
                  "<b>No roteador, tudo muda:</b> a casa toda muda de país, inclusive serviços com conteúdo local "
                  "(previsão do tempo, TV sob demanda, banco). Muitos apps de VPN deixam excluir alguns apps ou sites; no "
                  "roteador é mais raro."]),
    "nl": dict(
        how_t="Hoe het thuis werkt",
        how1="Op internet gaat elk apparaat naar buiten met een <b>IP-adres</b>, dat je router uitdeelt. Daaruit leidt "
             "YouTube je land af. Een VPN stuurt je verbinding via een server in het land dat je kiest: YouTube ziet "
             "dan het adres van die server, en dat land telt.",
        how_by="Wat via de VPN gaat, hangt af van waar je hem aanzet:",
        how_cols=("Waar je hem aanzet", "Wat via de VPN gaat", "De rest"),
        how_rows=[("<b>Een extensie in de browser</b> (Chrome, Firefox, Edge)", "Alleen die browser, al zijn tabbladen",
                   "Andere browsers, apps en andere apparaten houden je adres"),
                  ("<b>De app op het apparaat</b> (computer, telefoon, Android TV, Fire TV)",
                   "Het hele apparaat: browsers en apps", "De andere apparaten in huis houden je adres"),
                  ('<b>De router</b> (of een modem die het toelaat)',
                   'Al het internetverkeer van het huis: elk apparaat dat erop is aangesloten, ook zonder VPN-app, zoals een Samsung- of LG-tv',
                   "Niets: het hele huis gaat naar buiten via het gekozen land")],
        how_r_t="Wat dat betekent voor Ralenti:",
        how_r=["<b>Op de computer, met {web}:</b> de extensie is genoeg.",
               "<b>Op een Android TV, Google TV of Fire TV:</b> installeer de app van de VPN op de tv zelf. De VPN op je "
               "telefoon of computer verandert niets voor de tv.",
               '<b>Op een Samsung- of LG-tv:</b> die hebben geen VPN-app. De oplossing is een VPN op de router: de tv gaat erdoor zonder iets in te stellen, net als de rest van het huis. De andere oplossing is een Android TV- of Fire TV-kastje aansluiten en daar de VPN op installeren.'],
        how_know=["<b>Wat verborgen blijft:</b> je adres, en dus je land, voor de sites die je bezoekt. Je provider ziet "
                  "dat je een VPN gebruikt, maar niet wat je kijkt.",
                  "<b>Wat niet verandert:</b> je YouTube- of Google-account blijft hetzelfde. De VPN ontgrendelt alleen "
                  "wat van het land van de verbinding afhangt.",
                  "<b>De snelheid:</b> een server dichtbij is sneller. Naar een buurland merk je het nauwelijks; naar de "
                  "Verenigde Staten kan een video iets langer nodig hebben om te starten.",
                  "<b>Op de router geldt het voor alles:</b> het hele huis verandert van land, ook diensten met lokale "
                  "inhoud (weer, uitzending gemist, bank). Veel VPN-apps kunnen sommige apps of sites uitzonderen; op een "
                  "router is dat zeldzamer."]),
    "tr": dict(
        how_t="Evde nasıl çalışır",
        how1="İnternette her cihaz, modeminin verdiği bir <b>IP adresiyle</b> çıkar. YouTube ülkeni buradan anlar. VPN "
             "bağlantını seçtiğin ülkedeki bir sunucudan geçirir: YouTube o sunucunun adresini görür ve o ülke geçerli "
             "olur.",
        how_by="VPN’den neyin geçtiği, onu nerede açtığına bağlıdır:",
        how_cols=("Nerede açarsın", "VPN’den ne geçer", "Gerisi"),
        how_rows=[("<b>Tarayıcıda bir eklenti</b> (Chrome, Firefox, Edge)", "Yalnızca o tarayıcı, tüm sekmeleri",
                   "Diğer tarayıcılar, uygulamalar ve diğer cihazlar adresini korur"),
                  ("<b>Cihaza kurulu uygulama</b> (bilgisayar, telefon, Android TV, Fire TV)",
                   "Bütün cihaz: tarayıcılar ve uygulamalar", "Evdeki diğer cihazlar adresini korur"),
                  ('<b>Yönlendirici</b> (ya da buna izin veren bir modem)',
                   'Evin bütün internet trafiği: ona bağlı her cihaz, Samsung ya da LG bir TV gibi VPN uygulaması olmayanlar bile',
                   "Hiçbir şey: bütün ev seçilen ülkeden çıkar")],
        how_r_t="Ralenti için anlamı:",
        how_r=["<b>Bilgisayarda, {web} ile:</b> eklenti yeterli.",
               "<b>Android TV, Google TV ya da Fire TV’de:</b> VPN uygulamasını TV’nin kendisine kur. Telefonundaki ya "
               "da bilgisayarındaki VPN, TV için hiçbir şeyi değiştirmez.",
               '<b>Samsung ya da LG bir TV’de:</b> VPN uygulamaları yok. Çözüm, yönlendiriciye kurulan VPN: TV hiçbir ayar yapmadan, evdeki her şey gibi onun üzerinden geçer. Diğer çözüm, bir Android TV veya Fire TV cihazı bağlayıp VPN’i ona kurmak.'],
        how_know=["<b>Gizlenen:</b> ziyaret ettiğin sitelerden adresin, dolayısıyla ülken. İnternet sağlayıcın VPN "
                  "kullandığını görür, ama ne izlediğini görmez.",
                  "<b>Değişmeyen:</b> YouTube ya da Google hesabın aynı kalır. VPN yalnızca bağlantı ülkesine bağlı "
                  "olanın önünü açar.",
                  "<b>Hız:</b> yakın bir sunucu daha hızlıdır. Komşu bir ülkeye geçiş neredeyse hissedilmez; ABD’ye "
                  "giderken videonun başlaması biraz daha uzun sürebilir.",
                  "<b>Modemde her şey etkilenir:</b> bütün ev ülke değiştirir; yerel içerik gösteren hizmetler de "
                  "(hava durumu, TV arşivi, banka). Birçok VPN uygulaması bazı uygulamaları ya da siteleri dışarıda "
                  "bırakabilir; modemde bu daha nadirdir."]),
    "el": dict(
        how_t="Πώς λειτουργεί, στο σπίτι",
        how1="Στο Internet κάθε συσκευή βγαίνει με μια <b>διεύθυνση IP</b>, που της δίνει το router σου. Από αυτήν το "
             "YouTube καταλαβαίνει τη χώρα σου. Ένα VPN περνά τη σύνδεσή σου από έναν server στη χώρα που διαλέγεις: "
             "το YouTube βλέπει τότε τη διεύθυνση αυτού του server, και μετρά αυτή η χώρα.",
        how_by="Τι περνά από το VPN εξαρτάται από το πού το ενεργοποιείς:",
        how_cols=("Πού το ενεργοποιείς", "Τι περνά από το VPN", "Τα υπόλοιπα"),
        how_rows=[("<b>Μια επέκταση στον browser</b> (Chrome, Firefox, Edge)", "Μόνο αυτός ο browser, όλες οι καρτέλες του",
                   "Οι άλλοι browser, οι εφαρμογές και οι άλλες συσκευές κρατούν τη διεύθυνσή σου"),
                  ("<b>Η εφαρμογή στη συσκευή</b> (υπολογιστής, κινητό, Android TV, Fire TV)",
                   "Όλη η συσκευή: browser και εφαρμογές", "Οι άλλες συσκευές του σπιτιού κρατούν τη διεύθυνσή σου"),
                  ('<b>Το router</b> (ή ένα modem που το επιτρέπει)',
                   'Όλη η κίνηση Internet του σπιτιού: κάθε συσκευή συνδεδεμένη σε αυτό, ακόμη και χωρίς εφαρμογή VPN, όπως μια τηλεόραση Samsung ή LG',
                   "Τίποτα: όλο το σπίτι βγαίνει από τη χώρα που διάλεξες")],
        how_r_t="Τι σημαίνει για το Ralenti:",
        how_r=["<b>Στον υπολογιστή, με το {web}:</b> αρκεί η επέκταση.",
               "<b>Σε Android TV, Google TV ή Fire TV:</b> εγκατάστησε την εφαρμογή του VPN στην ίδια την τηλεόραση. Το "
               "VPN του κινητού ή του υπολογιστή σου δεν αλλάζει τίποτα για την τηλεόραση.",
               '<b>Σε τηλεόραση Samsung ή LG:</b> δεν έχουν εφαρμογή VPN. Η λύση είναι το VPN στο router: η τηλεόραση περνά από αυτό χωρίς καμία ρύθμιση, όπως όλο το υπόλοιπο σπίτι. Η άλλη λύση είναι να συνδέσεις ένα κουτί Android TV ή Fire TV και να εγκαταστήσεις εκεί το VPN.'],
        how_know=["<b>Τι κρύβεται:</b> η διεύθυνσή σου, άρα η χώρα σου, από τους ιστότοπους που επισκέπτεσαι. Ο πάροχός "
                  "σου βλέπει ότι χρησιμοποιείς VPN, αλλά όχι τι βλέπεις.",
                  "<b>Τι δεν αλλάζει:</b> ο λογαριασμός σου στο YouTube ή στο Google μένει ίδιος. Το VPN ξεκλειδώνει μόνο "
                  "ό,τι εξαρτάται από τη χώρα σύνδεσης.",
                  "<b>Η ταχύτητα:</b> ένας κοντινός server είναι πιο γρήγορος. Προς μια γειτονική χώρα σχεδόν δεν "
                  "φαίνεται· προς τις ΗΠΑ, το βίντεο μπορεί να αργήσει λίγο να ξεκινήσει.",
                  "<b>Στο router, επηρεάζονται όλα:</b> όλο το σπίτι αλλάζει χώρα, μαζί και υπηρεσίες με τοπικό "
                  "περιεχόμενο (καιρός, τηλεόραση κατ’ απαίτηση, τράπεζα). Πολλές εφαρμογές VPN αφήνουν να εξαιρέσεις "
                  "κάποιες εφαρμογές ή ιστότοπους· στο router είναι πιο σπάνιο."]),
    "ar": dict(
        how_t="كيف يعمل في المنزل",
        how1="على الإنترنت، يخرج كل جهاز بـ<b>عنوان IP</b> يمنحه له الراوتر. ومنه يعرف YouTube بلدك. يمرّر الـVPN "
             "اتصالك عبر خادم في البلد الذي تختاره: فيرى YouTube عنوان ذلك الخادم، ويُحتسب ذلك البلد.",
        how_by="ما يمرّ عبر الـVPN يتوقّف على المكان الذي تشغّله فيه:",
        how_cols=("أين تشغّله", "ما يمرّ عبر الـVPN", "الباقي"),
        how_rows=[("<b>إضافة في المتصفح</b> (Chrome وFirefox وEdge)", "هذا المتصفح وحده، بكل علاماته",
                   "المتصفحات الأخرى والتطبيقات والأجهزة الأخرى تحتفظ بعنوانك"),
                  ("<b>التطبيق المثبّت على الجهاز</b> (كمبيوتر، هاتف، Android TV، Fire TV)",
                   "الجهاز كله: المتصفحات والتطبيقات", "أجهزة المنزل الأخرى تحتفظ بعنوانك"),
                  ('<b>الراوتر</b> (أو جهاز المودم إن كان يسمح بذلك)',
                   'كل حركة الإنترنت في المنزل: كل جهاز متصل به، حتى التي ليس فيها تطبيق VPN، مثل تلفزيون Samsung أو LG',
                   "لا شيء: المنزل كله يخرج من البلد الذي اخترته")],
        how_r_t="ماذا يعني ذلك لـRalenti:",
        how_r=["<b>على الكمبيوتر، مع {web}:</b> تكفي الإضافة.",
               "<b>على Android TV أو Google TV أو Fire TV:</b> ثبّت تطبيق الـVPN على التلفزيون نفسه. الـVPN على هاتفك "
               "أو الكمبيوتر لا يغيّر شيئًا للتلفزيون.",
               '<b>على تلفزيون Samsung أو LG:</b> لا يوجد لها تطبيق VPN. الحل هو الـVPN المثبّت على الراوتر: يمرّ التلفزيون عبره دون أي إعداد، مثل باقي المنزل. والحل الآخر هو توصيل جهاز Android TV أو Fire TV وتثبيت الـVPN عليه.'],
        how_know=["<b>ما يُخفى:</b> عنوانك، وبالتالي بلدك، عن المواقع التي تزورها. يرى مزوّد الإنترنت أنك تستخدم VPN، "
                  "لكن لا يرى ما تشاهده.",
                  "<b>ما لا يتغيّر:</b> حسابك على YouTube أو Google يبقى كما هو. لا يفتح الـVPN إلا ما يتوقّف على بلد "
                  "الاتصال.",
                  "<b>السرعة:</b> الخادم القريب أسرع. إلى بلد مجاور لا تكاد تلاحظ فرقًا؛ وإلى الولايات المتحدة قد "
                  "يتأخّر الفيديو قليلًا قبل أن يبدأ.",
                  "<b>على الراوتر يتأثّر كل شيء:</b> يغيّر المنزل كله بلده، بما في ذلك الخدمات ذات المحتوى المحلي (الطقس، "
                  "إعادة البث التلفزيوني، البنك). كثير من تطبيقات الـVPN تسمح باستثناء بعض التطبيقات أو المواقع؛ وعلى "
                  "الراوتر هذا أندر."]),
    "ja": dict(
        how_t="家ではどう動くか",
        how1="インターネットでは、どの機器もルーターが割り当てる<b>IPアドレス</b>で外に出ます。YouTubeはそこから国を判断します。"
             "VPNは接続を、選んだ国のサーバー経由にします。するとYouTubeにはそのサーバーのアドレスが見え、その国が基準になります。",
        how_by="VPNを通るものは、どこでオンにするかで決まります。",
        how_cols=("オンにする場所", "VPNを通るもの", "それ以外"),
        how_rows=[("<b>ブラウザの拡張機能</b>（Chrome、Firefox、Edge）", "そのブラウザだけ（すべてのタブ）",
                   "ほかのブラウザ、アプリ、ほかの機器はそのままのアドレス"),
                  ("<b>機器に入れたアプリ</b>（パソコン、スマホ、Android TV、Fire TV）",
                   "その機器全体（ブラウザもアプリも）", "家のほかの機器はそのままのアドレス"),
                  ('<b>ルーター</b>（対応するホームゲートウェイでも可）',
                   '家のインターネット通信すべて（つながっているすべての機器。SamsungやLGのテレビのようにVPNアプリがない機器も）',
                   "なし（家全体が選んだ国から出ます）")],
        how_r_t="Ralentiでは：",
        how_r=["<b>パソコンで {web} を使うなら：</b>拡張機能で足ります。",
               "<b>Android TV、Google TV、Fire TVでは：</b>テレビ本体にVPNのアプリを入れます。スマホやパソコンのVPNは、"
               "テレビには関係しません。",
               '<b>SamsungやLGのテレビでは：</b>VPNアプリがありません。答えはルーターに入れたVPNです。テレビは何も設定せずに、家のほかの機器と同じくそこを通ります。もう一つの方法は、Android TVかFire TVの端末をつないで、そこにVPNを入れることです。'],
        how_know=["<b>隠れるもの：</b>訪れるサイトから見たあなたのアドレス、つまり国。プロバイダーにはVPNを使っていることは"
                  "わかりますが、何を見ているかはわかりません。",
                  "<b>変わらないもの：</b>YouTubeやGoogleのアカウントはそのままです。VPNで開くのは、接続する国で決まるものだけ"
                  "です。",
                  "<b>速さ：</b>近いサーバーほど速くなります。近くの国ならほとんど変わりませんが、アメリカだと動画の"
                  "始まりが少し遅くなることがあります。",
                  "<b>ルーターでは全部が対象：</b>天気、見逃し配信、銀行など地域向けのサービスも含め、家全体の国が"
                  "変わります。多くのVPNアプリは一部のアプリやサイトを外せますが、ルーターではまれです。"]),
    "th": dict(
        how_t="ทำงานอย่างไรที่บ้าน",
        how1="บนอินเทอร์เน็ต ทุกอุปกรณ์ออกไปด้วย<b>ที่อยู่ IP</b> ที่เราเตอร์กำหนดให้ YouTube ดูประเทศของคุณจากที่อยู่นี้ VPN "
             "จะส่งการเชื่อมต่อผ่านเซิร์ฟเวอร์ในประเทศที่คุณเลือก YouTube จึงเห็นที่อยู่ของเซิร์ฟเวอร์นั้น และนับเป็นประเทศนั้น",
        how_by="สิ่งที่ผ่าน VPN ขึ้นอยู่กับว่าคุณเปิดมันที่ไหน:",
        how_cols=("เปิดที่ไหน", "สิ่งที่ผ่าน VPN", "ส่วนที่เหลือ"),
        how_rows=[("<b>ส่วนขยายในเบราว์เซอร์</b> (Chrome, Firefox, Edge)", "เฉพาะเบราว์เซอร์นั้น ทุกแท็บ",
                   "เบราว์เซอร์อื่น แอป และอุปกรณ์อื่นยังใช้ที่อยู่เดิม"),
                  ("<b>แอปที่ติดตั้งบนอุปกรณ์</b> (คอมพิวเตอร์ โทรศัพท์ Android TV Fire TV)",
                   "ทั้งอุปกรณ์: เบราว์เซอร์และแอป", "อุปกรณ์อื่นในบ้านยังใช้ที่อยู่เดิม"),
                  ('<b>เราเตอร์</b> (หรือกล่องอินเทอร์เน็ตที่รองรับ)',
                   'การใช้อินเทอร์เน็ตทั้งหมดในบ้าน: ทุกอุปกรณ์ที่ต่ออยู่ แม้ไม่มีแอป VPN เช่น ทีวี Samsung หรือ LG',
                   "ไม่มี: ทั้งบ้านออกไปผ่านประเทศที่เลือก")],
        how_r_t="ความหมายสำหรับ Ralenti:",
        how_r=["<b>บนคอมพิวเตอร์ กับ {web}:</b> ใช้ส่วนขยายก็พอ",
               "<b>บน Android TV, Google TV หรือ Fire TV:</b> ติดตั้งแอป VPN บนทีวีเอง VPN บนโทรศัพท์หรือคอมพิวเตอร์ไม่มีผลกับทีวี",
               '<b>บนทีวี Samsung หรือ LG:</b> ไม่มีแอป VPN ทางแก้คือ VPN ที่ติดตั้งบนเราเตอร์ ทีวีจะผ่าน VPN โดยไม่ต้องตั้งค่าอะไร เหมือนทุกอย่างในบ้าน อีกทางคือต่อกล่อง Android TV หรือ Fire TV แล้วติดตั้ง VPN บนกล่องนั้น'],
        how_know=["<b>สิ่งที่ถูกซ่อน:</b> ที่อยู่ของคุณ ซึ่งก็คือประเทศ จากเว็บไซต์ที่คุณเข้า ผู้ให้บริการอินเทอร์เน็ตเห็นว่าคุณใช้ VPN "
                  "แต่ไม่เห็นว่าคุณดูอะไร",
                  "<b>สิ่งที่ไม่เปลี่ยน:</b> บัญชี YouTube หรือ Google ยังเป็นบัญชีเดิม VPN ปลดล็อกได้เฉพาะสิ่งที่ขึ้นกับประเทศของการเชื่อมต่อ",
                  "<b>ความเร็ว:</b> เซิร์ฟเวอร์ที่ใกล้จะเร็วกว่า ไปประเทศใกล้เคียงแทบไม่รู้สึก ไปสหรัฐอเมริกา วิดีโออาจเริ่มช้าลงเล็กน้อย",
                  "<b>ที่เราเตอร์ ทุกอย่างได้รับผล:</b> ทั้งบ้านเปลี่ยนประเทศ รวมถึงบริการที่แสดงเนื้อหาท้องถิ่น (สภาพอากาศ ทีวีย้อนหลัง "
                  "ธนาคาร) แอป VPN หลายตัวยกเว้นบางแอปหรือบางเว็บได้ แต่ที่เราเตอร์ทำได้ยากกว่า"]),
    "vi": dict(
        how_t="Ở nhà, nó hoạt động thế nào",
        how1="Trên internet, mỗi thiết bị đi ra với một <b>địa chỉ IP</b> do router cấp. YouTube dựa vào đó để biết quốc "
             "gia của bạn. VPN cho kết nối đi qua một máy chủ ở quốc gia bạn chọn: YouTube khi đó thấy địa chỉ của máy "
             "chủ ấy, và quốc gia đó được tính.",
        how_by="Những gì đi qua VPN tùy vào nơi bạn bật nó:",
        how_cols=("Bật ở đâu", "Những gì đi qua VPN", "Phần còn lại"),
        how_rows=[("<b>Tiện ích trong trình duyệt</b> (Chrome, Firefox, Edge)", "Chỉ trình duyệt đó, mọi tab của nó",
                   "Các trình duyệt khác, ứng dụng và thiết bị khác giữ địa chỉ của bạn"),
                  ("<b>Ứng dụng cài trên thiết bị</b> (máy tính, điện thoại, Android TV, Fire TV)",
                   "Cả thiết bị: trình duyệt và ứng dụng", "Các thiết bị khác trong nhà giữ địa chỉ của bạn"),
                  ('<b>Router</b> (hoặc modem nhà mạng nếu cho phép)',
                   'Toàn bộ lưu lượng internet trong nhà: mọi thiết bị nối vào nó, kể cả thiết bị không có ứng dụng VPN, như TV Samsung hoặc LG',
                   "Không gì cả: cả nhà đi ra qua quốc gia đã chọn")],
        how_r_t="Điều đó có nghĩa gì với Ralenti:",
        how_r=["<b>Trên máy tính, với {web}:</b> tiện ích là đủ.",
               "<b>Trên Android TV, Google TV hoặc Fire TV:</b> cài ứng dụng VPN ngay trên TV. VPN trên điện thoại hay máy "
               "tính không thay đổi gì cho TV.",
               '<b>Trên TV Samsung hoặc LG:</b> không có ứng dụng VPN. Giải pháp là VPN cài trên router: TV đi qua nó mà không cần chỉnh gì, như mọi thứ khác trong nhà. Cách còn lại là cắm một hộp Android TV hay Fire TV và cài VPN lên đó.'],
        how_know=["<b>Những gì được che:</b> địa chỉ của bạn, tức là quốc gia, với các trang bạn truy cập. Nhà mạng thấy "
                  "bạn dùng VPN nhưng không thấy bạn xem gì.",
                  "<b>Những gì không đổi:</b> tài khoản YouTube hay Google của bạn vẫn như cũ. VPN chỉ mở khóa những gì "
                  "phụ thuộc vào quốc gia kết nối.",
                  "<b>Tốc độ:</b> máy chủ gần thì nhanh hơn. Sang một nước láng giềng gần như không thấy khác; sang Hoa "
                  "Kỳ, video có thể bắt đầu chậm hơn một chút.",
                  "<b>Ở router, mọi thứ đều bị ảnh hưởng:</b> cả nhà đổi quốc gia, kể cả các dịch vụ có nội dung địa "
                  "phương (thời tiết, truyền hình xem lại, ngân hàng). Nhiều ứng dụng VPN cho phép loại trừ một số ứng "
                  "dụng hay trang; ở router thì hiếm hơn."]),
}

# The rest of the page: its title and lead, the line that leads there from the guide, then leaks, settings and the router.
EXTRA = {
    "fr": dict(
        title="Comment marche un VPN, à la maison : navigateur, appareil ou routeur",
        description="Ce qui passe par un VPN selon l’endroit où tu l’actives, ce qui peut trahir ton vrai pays, les "
                    "réglages utiles et le VPN sur le routeur, pour regarder des résumés.",
        h1="Comment marche un VPN, <em>à la maison</em>",
        link="Comment ça marche, techniquement : navigateur, appareil ou routeur",
        back="Le guide VPN",
        leak_t="Ce qui peut trahir ton vrai pays",
        leak=["<b>Les fuites DNS.</b> Avant d’ouvrir un site, l’appareil demande son adresse à un annuaire, le DNS, "
              "souvent celui de ta box. Si cette question ne passe pas par le VPN, ton fournisseur d’accès la voit. Les "
              "bons logiciels VPN imposent leur propre DNS ; l’option s’appelle souvent « protection contre les fuites DNS ».",
              "<b>WebRTC, dans le navigateur.</b> Cette technique d’appel vidéo peut révéler ta vraie adresse, même avec "
              "une extension VPN. Les extensions sérieuses la bloquent ; vérifie que l’option est active.",
              "<b>IPv6.</b> Si ta box donne une adresse IPv6 et que le VPN ne gère que l’IPv4, une partie du trafic peut "
              "sortir sans le VPN. La plupart des logiciels VPN bloquent l’IPv6 ou le font passer par le tunnel.",
              "<b>La localisation de l’appareil.</b> Un téléphone peut aussi donner sa position par le GPS. Pour les "
              "vidéos, YouTube se fie surtout à l’adresse de connexion."],
        set_t="Les réglages utiles",
        set=["<b>Le protocole.</b> WireGuard (NordLynx chez NordVPN) et Lightway, le protocole d’ExpressVPN, sont les "
             "plus rapides, et le meilleur choix pour la vidéo. OpenVPN est plus ancien et plus lent, mais il marche sur "
             "presque tous les routeurs.",
             "<b>L’arrêt d’urgence (kill switch).</b> Il coupe Internet si le VPN tombe, pour que rien ne sorte avec ta "
             "vraie adresse.",
             "<b>Le tunnel partagé (split tunneling).</b> Il choisit les applis qui passent par le VPN : par exemple "
             "Ralenti par l’Italie, la banque et la télé de rattrapage par la France.",
             "<b>Le DNS intelligent (Smart DNS),</b> proposé par certains VPN. Il ne change pas ton adresse : il détourne seulement certains sites, ceux que le service a prévus, par ses serveurs dans l’autre pays. Il se règle sur une TV Samsung ou LG et il est rapide, mais <b>il ne débloque YouTube que si le service le prévoit, ce qui est rare.</b> Vérifie-le avant de t’abonner ; sinon, préfère le VPN sur le routeur. S’il marche, règle le pays à la main dans Ralenti (Réglages › Pays) : Ralenti, lui, voit encore ta vraie connexion."],
        rt_t="Le VPN sur le routeur, en pratique",
        rt=["<b>La box de l’opérateur</b> ne sait souvent pas faire client VPN. On branche alors derrière elle un "
            "routeur compatible WireGuard ou OpenVPN (Asus, GL.iNet, routeurs sous OpenWrt), et les appareils se "
            "connectent au wifi de ce routeur.",
            "<b>Deux wifi à la maison :</b> le wifi de la box sort par la France, celui du routeur VPN par le pays "
            "choisi. On branche la TV sur l’un ou l’autre selon ce qu’on veut regarder.",
            "<b>Changer de pays</b> demande d’aller dans l’interface du routeur : c’est moins souple qu’une appli.",
            "<b>Le débit</b> dépend de la puissance du routeur : avec WireGuard, un routeur récent suffit largement "
            "pour de la vidéo en 4K."]),
    "en": dict(
        title="How a VPN works at home: browser, device or router",
        description="What goes through a VPN depending on where you turn it on, what can give away your real country, "
                    "the useful settings and a VPN on the router, for watching highlights.",
        h1="How a VPN works, <em>at home</em>",
        link="How it works, technically: browser, device or router",
        back="The VPN guide",
        leak_t="What can give away your real country",
        leak=["<b>DNS leaks.</b> Before opening a site, the device asks a directory, the DNS, for its address, often "
              "your router’s. If that question doesn’t go through the VPN, your internet provider sees it. Good VPN apps "
              "force their own DNS; the option is often called “DNS leak protection”.",
              "<b>WebRTC, in the browser.</b> This video-call technology can reveal your real address, even with a VPN "
              "extension. Serious extensions block it; check that the option is on.",
              "<b>IPv6.</b> If your router gives out an IPv6 address and the VPN only handles IPv4, part of the traffic "
              "can go out without the VPN. Most VPN apps block IPv6 or send it through the tunnel.",
              "<b>The device’s location.</b> A phone can also give its position by GPS. For videos, YouTube mostly goes "
              "by the connection’s address."],
        set_t="Useful settings",
        set=["<b>The protocol.</b> WireGuard (NordLynx at NordVPN) and Lightway, ExpressVPN’s protocol, are the fastest "
             "and the best choice for video. OpenVPN is older and slower, but it works on almost every router.",
             "<b>The kill switch.</b> It cuts the internet if the VPN drops, so nothing goes out with your real address.",
             "<b>Split tunnelling.</b> It picks which apps go through the VPN: Ralenti through Italy, say, and banking "
             "and catch-up TV through your own country.",
             "<b>Smart DNS,</b> offered by some VPNs. It doesn’t change your address: it only sends some sites, the ones the service has planned for, through its servers in the other country. It can be set on a Samsung or LG TV and it is fast, but <b>it only unlocks YouTube if the service covers it, which is rare.</b> Check before you subscribe; otherwise, go for a VPN on the router. If it works, set the country by hand in Ralenti (Settings › Country): Ralenti itself still sees your real connection."],
        rt_t="A VPN on the router, in practice",
        rt=["<b>The provider’s router</b> often can’t act as a VPN client. You then plug a router that supports "
            "WireGuard or OpenVPN behind it (Asus, GL.iNet, routers running OpenWrt), and devices join that router’s wifi.",
            "<b>Two wifi networks at home:</b> the provider’s goes out through your own country, the VPN router’s "
            "through the country you picked. Put the TV on one or the other depending on what you want to watch.",
            "<b>Changing country</b> means going into the router’s settings page: less handy than an app.",
            "<b>Speed</b> depends on the router’s power: with WireGuard, a recent router is plenty for 4K video."]),
    "de": dict(
        title="Wie ein VPN zu Hause funktioniert: Browser, Gerät oder Router",
        description="Was durch ein VPN geht, je nachdem, wo du es einschaltest, was dein echtes Land verraten kann, "
                    "nützliche Einstellungen und das VPN auf dem Router, um Highlights zu schauen.",
        h1="Wie ein VPN funktioniert, <em>zu Hause</em>",
        link="Wie es technisch funktioniert: Browser, Gerät oder Router",
        back="Der VPN-Ratgeber",
        leak_t="Was dein echtes Land verraten kann",
        leak=["<b>DNS-Lecks.</b> Bevor eine Seite aufgeht, fragt das Gerät ein Verzeichnis, das DNS, nach ihrer Adresse, "
              "oft das deines Routers. Geht diese Frage nicht durch das VPN, sieht sie dein Internetanbieter. Gute "
              "VPN-Apps erzwingen ihr eigenes DNS; die Option heißt oft „Schutz vor DNS-Lecks“.",
              "<b>WebRTC, im Browser.</b> Diese Technik für Videoanrufe kann deine echte Adresse verraten, auch mit einer "
              "VPN-Erweiterung. Seriöse Erweiterungen blockieren sie; prüfe, ob die Option an ist.",
              "<b>IPv6.</b> Vergibt dein Router eine IPv6-Adresse und kann das VPN nur IPv4, kann ein Teil des Verkehrs "
              "am VPN vorbeigehen. Die meisten VPN-Apps blockieren IPv6 oder leiten es durch den Tunnel.",
              "<b>Der Standort des Geräts.</b> Ein Handy kann seine Position auch per GPS angeben. Für Videos richtet "
              "sich YouTube vor allem nach der Adresse der Verbindung."],
        set_t="Nützliche Einstellungen",
        set=["<b>Das Protokoll.</b> WireGuard (NordLynx bei NordVPN) und Lightway, das Protokoll von ExpressVPN, sind am "
             "schnellsten und die beste Wahl für Video. OpenVPN ist älter und langsamer, läuft aber auf fast jedem Router.",
             "<b>Der Notschalter (Kill Switch).</b> Er trennt das Internet, wenn das VPN ausfällt, damit nichts mit "
             "deiner echten Adresse hinausgeht.",
             "<b>Split Tunneling.</b> Es wählt, welche Apps durch das VPN gehen: etwa Ralenti über Italien, Bank und "
             "Mediathek über dein eigenes Land.",
             "<b>Smart DNS,</b> von manchen VPNs angeboten. Es ändert deine Adresse nicht: Es leitet nur bestimmte Seiten, die der Dienst vorgesehen hat, über seine Server im anderen Land. Es lässt sich auf einem Samsung- oder LG-Fernseher einstellen und ist schnell, aber <b>es schaltet YouTube nur frei, wenn der Dienst das vorsieht, und das ist selten.</b> Prüfe das vor dem Abo; sonst nimm lieber das VPN auf dem Router. Wenn es klappt, stell das Land in Ralenti von Hand ein (Einstellungen › Land): Ralenti selbst sieht weiter deine echte Verbindung."],
        rt_t="Das VPN auf dem Router, in der Praxis",
        rt=["<b>Der Router des Anbieters</b> kann oft kein VPN-Client sein. Dann hängt man einen Router mit WireGuard "
            "oder OpenVPN dahinter (Asus, GL.iNet, Router mit OpenWrt), und die Geräte verbinden sich mit dessen WLAN.",
            "<b>Zwei WLANs zu Hause:</b> das des Anbieters geht über dein eigenes Land hinaus, das des VPN-Routers über "
            "das gewählte Land. Den Fernseher verbindet man je nach dem, was man schauen will, mit dem einen oder anderen.",
            "<b>Das Land wechseln</b> heißt, in die Oberfläche des Routers zu gehen: weniger bequem als eine App.",
            "<b>Die Geschwindigkeit</b> hängt von der Leistung des Routers ab: Mit WireGuard reicht ein aktueller "
            "Router locker für 4K-Video."]),
    "es": dict(
        title="Cómo funciona un VPN en casa: navegador, aparato o router",
        description="Lo que pasa por un VPN según dónde lo actives, lo que puede delatar tu país real, los ajustes "
                    "útiles y el VPN en el router, para ver resúmenes.",
        h1="Cómo funciona un VPN, <em>en casa</em>",
        link="Cómo funciona, técnicamente: navegador, aparato o router",
        back="La guía VPN",
        leak_t="Lo que puede delatar tu país real",
        leak=["<b>Las fugas de DNS.</b> Antes de abrir un sitio, el aparato pregunta su dirección a un directorio, el "
              "DNS, a menudo el de tu router. Si esa pregunta no pasa por el VPN, tu operador la ve. Los buenos VPN "
              "imponen su propio DNS; la opción suele llamarse «protección contra fugas de DNS».",
              "<b>WebRTC, en el navegador.</b> Esta técnica de videollamada puede revelar tu dirección real, incluso con "
              "una extensión VPN. Las extensiones serias la bloquean; comprueba que la opción esté activada.",
              "<b>IPv6.</b> Si tu router da una dirección IPv6 y el VPN solo gestiona IPv4, parte del tráfico puede salir "
              "sin el VPN. La mayoría de los VPN bloquean IPv6 o lo pasan por el túnel.",
              "<b>La ubicación del aparato.</b> Un móvil también puede dar su posición por GPS. Para los vídeos, YouTube "
              "se fía sobre todo de la dirección de conexión."],
        set_t="Los ajustes útiles",
        set=["<b>El protocolo.</b> WireGuard (NordLynx en NordVPN) y Lightway, el protocolo de ExpressVPN, son los más "
             "rápidos y la mejor opción para vídeo. OpenVPN es más antiguo y más lento, pero funciona en casi todos los routers.",
             "<b>El interruptor de emergencia (kill switch).</b> Corta internet si el VPN se cae, para que nada salga con "
             "tu dirección real.",
             "<b>El túnel dividido (split tunneling).</b> Elige qué apps pasan por el VPN: por ejemplo Ralenti por "
             "Italia, y el banco y la tele a la carta por tu país.",
             "<b>El DNS inteligente (Smart DNS),</b> que ofrecen algunos VPN. No cambia tu dirección: solo desvía algunos sitios, los que el servicio ha previsto, por sus servidores en el otro país. Se configura en una tele Samsung o LG y es rápido, pero <b>solo desbloquea YouTube si el servicio lo prevé, y es raro.</b> Compruébalo antes de suscribirte; si no, mejor el VPN en el router. Si funciona, elige el país a mano en Ralenti (Ajustes › País): Ralenti sigue viendo tu conexión real."],
        rt_t="El VPN en el router, en la práctica",
        rt=["<b>El router del operador</b> a menudo no sabe hacer de cliente VPN. Se conecta entonces detrás un router "
            "compatible con WireGuard u OpenVPN (Asus, GL.iNet, routers con OpenWrt), y los aparatos se conectan a su wifi.",
            "<b>Dos wifi en casa:</b> el del operador sale por tu país, el del router VPN por el país elegido. La tele se "
            "conecta a uno u otro según lo que quieras ver.",
            "<b>Cambiar de país</b> obliga a entrar en la interfaz del router: es menos flexible que una app.",
            "<b>La velocidad</b> depende de la potencia del router: con WireGuard, un router reciente basta de sobra "
            "para vídeo en 4K."]),
    "it": dict(
        title="Come funziona una VPN a casa: browser, dispositivo o router",
        description="Cosa passa da una VPN secondo dove la attivi, cosa può tradire il tuo vero paese, le impostazioni "
                    "utili e la VPN sul router, per guardare gli highlights.",
        h1="Come funziona una VPN, <em>a casa</em>",
        link="Come funziona, tecnicamente: browser, dispositivo o router",
        back="La guida VPN",
        leak_t="Cosa può tradire il tuo vero paese",
        leak=["<b>Le fughe DNS.</b> Prima di aprire un sito, il dispositivo chiede il suo indirizzo a un elenco, il DNS, "
              "spesso quello del tuo router. Se questa domanda non passa dalla VPN, il tuo operatore la vede. Le buone VPN "
              "impongono il proprio DNS; l’opzione si chiama spesso «protezione dalle fughe DNS».",
              "<b>WebRTC, nel browser.</b> Questa tecnica per le videochiamate può rivelare il tuo vero indirizzo, anche "
              "con un’estensione VPN. Le estensioni serie la bloccano; controlla che l’opzione sia attiva.",
              "<b>IPv6.</b> Se il router dà un indirizzo IPv6 e la VPN gestisce solo IPv4, parte del traffico può uscire "
              "senza VPN. La maggior parte delle VPN blocca l’IPv6 o lo fa passare nel tunnel.",
              "<b>La posizione del dispositivo.</b> Un telefono può dare la sua posizione anche col GPS. Per i video, "
              "YouTube si basa soprattutto sull’indirizzo di connessione."],
        set_t="Le impostazioni utili",
        set=["<b>Il protocollo.</b> WireGuard (NordLynx su NordVPN) e Lightway, il protocollo di ExpressVPN, sono i più "
             "veloci e la scelta migliore per il video. OpenVPN è più vecchio e più lento, ma funziona su quasi tutti i router.",
             "<b>Il kill switch.</b> Taglia internet se la VPN cade, perché nulla esca col tuo vero indirizzo.",
             "<b>Lo split tunneling.</b> Sceglie quali app passano dalla VPN: per esempio Ralenti dall’Italia, la banca "
             "e la TV on demand dal tuo paese.",
             "<b>Lo Smart DNS,</b> offerto da alcune VPN. Non cambia il tuo indirizzo: devia solo alcuni siti, quelli previsti dal servizio, attraverso i suoi server nell’altro paese. Si imposta su una TV Samsung o LG ed è veloce, ma <b>sblocca YouTube solo se il servizio lo prevede, cosa rara.</b> Verificalo prima di abbonarti; altrimenti, meglio la VPN sul router. Se funziona, imposta il paese a mano in Ralenti (Impostazioni › Paese): Ralenti continua a vedere la tua vera connessione."],
        rt_t="La VPN sul router, in pratica",
        rt=["<b>Il modem dell’operatore</b> spesso non sa fare da client VPN. Allora gli si collega dietro un router "
            "compatibile WireGuard o OpenVPN (Asus, GL.iNet, router con OpenWrt), e i dispositivi si collegano al suo wifi.",
            "<b>Due wifi in casa:</b> quello del modem esce dal tuo paese, quello del router VPN dal paese scelto. La TV "
            "va sull’uno o sull’altro secondo cosa vuoi guardare.",
            "<b>Cambiare paese</b> vuol dire entrare nell’interfaccia del router: meno comodo di un’app.",
            "<b>La velocità</b> dipende dalla potenza del router: con WireGuard un router recente basta e avanza per il "
            "video in 4K."]),
    "pt": dict(
        title="Como funciona uma VPN em casa: navegador, aparelho ou router",
        description="O que passa por uma VPN conforme onde a ativas, o que pode denunciar o teu país real, as "
                    "definições úteis e a VPN no router, para ver resumos.",
        h1="Como funciona uma VPN, <em>em casa</em>",
        link="Como funciona, tecnicamente: navegador, aparelho ou router",
        back="O guia VPN",
        leak_t="O que pode denunciar o teu país real",
        leak=["<b>As fugas de DNS.</b> Antes de abrir um site, o aparelho pergunta o endereço a uma lista, o DNS, muitas "
              "vezes a do teu router. Se essa pergunta não passar pela VPN, o teu operador vê-a. As boas VPN impõem o "
              "seu próprio DNS; a opção chama-se muitas vezes «proteção contra fugas de DNS».",
              "<b>WebRTC, no navegador.</b> Esta técnica de videochamada pode revelar o teu endereço real, mesmo com uma "
              "extensão VPN. As extensões sérias bloqueiam-na; confirma que a opção está ativa.",
              "<b>IPv6.</b> Se o router der um endereço IPv6 e a VPN só tratar IPv4, parte do tráfego pode sair sem a VPN. "
              "A maioria das VPN bloqueia o IPv6 ou passa-o pelo túnel.",
              "<b>A localização do aparelho.</b> Um telemóvel também pode dar a posição por GPS. Para os vídeos, o "
              "YouTube confia sobretudo no endereço da ligação."],
        set_t="As definições úteis",
        set=["<b>O protocolo.</b> WireGuard (NordLynx na NordVPN) e Lightway, o protocolo da ExpressVPN, são os mais "
             "rápidos e a melhor escolha para vídeo. O OpenVPN é mais antigo e mais lento, mas funciona em quase todos "
             "os routers.",
             "<b>O corte de emergência (kill switch).</b> Corta a internet se a VPN cair, para nada sair com o teu "
             "endereço real.",
             "<b>O túnel dividido (split tunneling).</b> Escolhe as apps que passam pela VPN: por exemplo o Ralenti por "
             "Itália, o banco e a TV em diferido pelo teu país.",
             "<b>O DNS inteligente (Smart DNS),</b> oferecido por algumas VPN. Não muda o teu endereço: só desvia alguns sites, os que o serviço previu, pelos seus servidores no outro país. Configura-se numa TV Samsung ou LG e é rápido, mas <b>só desbloqueia o YouTube se o serviço o previr, o que é raro.</b> Confirma antes de subscrever; caso contrário, prefere a VPN no router. Se funcionar, escolhe o país à mão no Ralenti (Definições › País): o Ralenti continua a ver a tua ligação real."],
        rt_t="A VPN no router, na prática",
        rt=["<b>A box do operador</b> muitas vezes não funciona como cliente VPN. Liga-se então atrás dela um router "
            "compatível com WireGuard ou OpenVPN (Asus, GL.iNet, routers com OpenWrt), e os aparelhos ligam-se ao wifi dele.",
            "<b>Dois wifi em casa:</b> o da box sai pelo teu país, o do router VPN pelo país escolhido. Liga-se a TV a "
            "um ou a outro conforme o que queres ver.",
            "<b>Mudar de país</b> obriga a entrar na interface do router: é menos prático do que uma app.",
            "<b>O débito</b> depende da potência do router: com WireGuard, um router recente chega bem para vídeo em 4K."]),
    "pt-BR": dict(
        title="Como funciona uma VPN em casa: navegador, aparelho ou roteador",
        description="O que passa por uma VPN conforme onde você a ativa, o que pode entregar o seu país real, os "
                    "ajustes úteis e a VPN no roteador, para assistir aos resumos.",
        h1="Como funciona uma VPN, <em>em casa</em>",
        link="Como funciona, tecnicamente: navegador, aparelho ou roteador",
        back="O guia de VPN",
        leak_t="O que pode entregar o seu país real",
        leak=["<b>Vazamentos de DNS.</b> Antes de abrir um site, o aparelho pergunta o endereço a uma lista, o DNS, muitas "
              "vezes a do seu roteador. Se essa pergunta não passar pela VPN, a sua operadora a vê. As boas VPNs impõem o "
              "próprio DNS; a opção costuma se chamar “proteção contra vazamento de DNS”.",
              "<b>WebRTC, no navegador.</b> Essa técnica de chamada de vídeo pode revelar o seu endereço real, mesmo com "
              "uma extensão de VPN. As extensões sérias a bloqueiam; confira se a opção está ativa.",
              "<b>IPv6.</b> Se o roteador der um endereço IPv6 e a VPN só cuidar do IPv4, parte do tráfego pode sair sem a "
              "VPN. A maioria das VPNs bloqueia o IPv6 ou o passa pelo túnel.",
              "<b>A localização do aparelho.</b> Um celular também pode informar a posição pelo GPS. Para os vídeos, o "
              "YouTube confia sobretudo no endereço da conexão."],
        set_t="Os ajustes úteis",
        set=["<b>O protocolo.</b> WireGuard (NordLynx na NordVPN) e Lightway, o protocolo da ExpressVPN, são os mais "
             "rápidos e a melhor escolha para vídeo. O OpenVPN é mais antigo e mais lento, mas funciona em quase todos "
             "os roteadores.",
             "<b>O kill switch.</b> Corta a internet se a VPN cair, para nada sair com o seu endereço real.",
             "<b>O split tunneling.</b> Escolhe quais apps passam pela VPN: por exemplo o Ralenti pela Itália, o banco "
             "e a TV sob demanda pelo seu país.",
             "<b>O Smart DNS,</b> oferecido por algumas VPNs. Ele não muda o seu endereço: só desvia alguns sites, os que o serviço previu, pelos servidores dele no outro país. Dá para configurar numa TV Samsung ou LG e é rápido, mas <b>só libera o YouTube se o serviço prevê isso, o que é raro.</b> Confira antes de assinar; senão, prefira a VPN no roteador. Se funcionar, escolha o país manualmente no Ralenti (Configurações › País): o Ralenti continua vendo a sua conexão real."],
        rt_t="A VPN no roteador, na prática",
        rt=["<b>O modem da operadora</b> muitas vezes não funciona como cliente VPN. Conecta-se então atrás dele um "
            "roteador compatível com WireGuard ou OpenVPN (Asus, GL.iNet, roteadores com OpenWrt), e os aparelhos usam o "
            "wi-fi dele.",
            "<b>Dois wi-fi em casa:</b> o do modem sai pelo seu país, o do roteador VPN pelo país escolhido. Conecte a TV "
            "em um ou no outro conforme o que quer assistir.",
            "<b>Trocar de país</b> exige entrar na interface do roteador: é menos prático que um app.",
            "<b>A velocidade</b> depende da potência do roteador: com WireGuard, um roteador recente dá conta folgado de "
            "vídeo em 4K."]),
    "nl": dict(
        title="Hoe een VPN thuis werkt: browser, apparaat of router",
        description="Wat er via een VPN gaat, afhankelijk van waar je hem aanzet, wat je echte land kan verraden, de "
                    "handige instellingen en een VPN op de router, om samenvattingen te kijken.",
        h1="Hoe een VPN werkt, <em>thuis</em>",
        link="Hoe het technisch werkt: browser, apparaat of router",
        back="De VPN-gids",
        leak_t="Wat je echte land kan verraden",
        leak=["<b>DNS-lekken.</b> Voordat een site opengaat, vraagt het apparaat het adres op bij een register, de DNS, "
              "vaak die van je router. Gaat die vraag niet via de VPN, dan ziet je provider hem. Goede VPN-apps dwingen "
              "hun eigen DNS af; de optie heet vaak ‘bescherming tegen DNS-lekken’.",
              "<b>WebRTC, in de browser.</b> Deze techniek voor videobellen kan je echte adres verraden, ook met een "
              "VPN-extensie. Serieuze extensies blokkeren hem; controleer of de optie aan staat.",
              "<b>IPv6.</b> Geeft je router een IPv6-adres en kan de VPN alleen IPv4 aan, dan kan een deel van het "
              "verkeer buiten de VPN om gaan. De meeste VPN-apps blokkeren IPv6 of sturen het door de tunnel.",
              "<b>De locatie van het apparaat.</b> Een telefoon kan zijn positie ook via gps doorgeven. Voor video’s "
              "gaat YouTube vooral af op het adres van de verbinding."],
        set_t="Handige instellingen",
        set=["<b>Het protocol.</b> WireGuard (NordLynx bij NordVPN) en Lightway, het protocol van ExpressVPN, zijn het "
             "snelst en de beste keuze voor video. OpenVPN is ouder en trager, maar werkt op bijna elke router.",
             "<b>De noodschakelaar (kill switch).</b> Die sluit internet af als de VPN wegvalt, zodat er niets met je "
             "echte adres naar buiten gaat.",
             "<b>Split tunneling.</b> Daarmee kies je welke apps via de VPN gaan: bijvoorbeeld Ralenti via Italië, en "
             "de bank en uitzending gemist via je eigen land.",
             "<b>Smart DNS,</b> dat sommige VPN’s aanbieden. Het verandert je adres niet: het stuurt alleen bepaalde sites, die de dienst heeft voorzien, via zijn servers in het andere land. Het is in te stellen op een Samsung- of LG-tv en het is snel, maar <b>het ontgrendelt YouTube alleen als de dienst dat voorziet, en dat is zeldzaam.</b> Controleer het voor je een abonnement neemt; kies anders een VPN op de router. Werkt het, stel het land dan zelf in in Ralenti (Instellingen › Land): Ralenti ziet zelf nog je echte verbinding."],
        rt_t="Een VPN op de router, in de praktijk",
        rt=["<b>Het modem van de provider</b> kan vaak geen VPN-client zijn. Dan sluit je erachter een router aan die "
            "WireGuard of OpenVPN aankan (Asus, GL.iNet, routers met OpenWrt), en verbinden de apparaten met de wifi daarvan.",
            "<b>Twee wifinetwerken thuis:</b> dat van het modem gaat via je eigen land naar buiten, dat van de VPN-router "
            "via het gekozen land. Zet de tv op het ene of het andere, naargelang wat je wilt kijken.",
            "<b>Van land wisselen</b> betekent de beheerpagina van de router openen: minder handig dan een app.",
            "<b>De snelheid</b> hangt af van hoe krachtig de router is: met WireGuard is een recente router ruim genoeg "
            "voor 4K-video."]),
    "tr": dict(
        title="VPN evde nasıl çalışır: tarayıcı, cihaz ya da modem",
        description="Nerede açtığına göre VPN’den neyin geçtiği, gerçek ülkeni neyin ele verebileceği, işe yarayan "
                    "ayarlar ve modemde VPN; özet izlemek için.",
        h1="VPN nasıl çalışır, <em>evde</em>",
        link="Teknik olarak nasıl çalışır: tarayıcı, cihaz ya da modem",
        back="VPN rehberi",
        leak_t="Gerçek ülkeni ne ele verebilir",
        leak=["<b>DNS sızıntıları.</b> Bir siteyi açmadan önce cihaz, adresini bir rehbere, DNS’e sorar; çoğu zaman "
              "modeminkine. Bu soru VPN’den geçmezse internet sağlayıcın onu görür. İyi VPN uygulamaları kendi DNS’lerini "
              "kullandırır; seçenek çoğu zaman “DNS sızıntı koruması” diye geçer.",
              "<b>Tarayıcıda WebRTC.</b> Bu görüntülü arama tekniği, VPN eklentisi olsa bile gerçek adresini gösterebilir. "
              "Ciddi eklentiler onu engeller; seçeneğin açık olduğunu kontrol et.",
              "<b>IPv6.</b> Modemin IPv6 adresi veriyor ve VPN yalnızca IPv4’ü yönetiyorsa trafiğin bir kısmı VPN’siz "
              "çıkabilir. VPN uygulamalarının çoğu IPv6’yı engeller ya da tünelden geçirir.",
              "<b>Cihazın konumu.</b> Bir telefon konumunu GPS ile de verebilir. Videolar için YouTube daha çok bağlantı "
              "adresine bakar."],
        set_t="İşe yarayan ayarlar",
        set=["<b>Protokol.</b> WireGuard (NordVPN’de NordLynx) ve ExpressVPN’in protokolü Lightway en hızlılarıdır ve "
             "video için en iyi seçimdir. OpenVPN daha eski ve daha yavaştır ama neredeyse her yönlendiricide çalışır.",
             "<b>Acil durdurma (kill switch).</b> VPN düşerse interneti keser; böylece gerçek adresinle hiçbir şey çıkmaz.",
             "<b>Bölünmüş tünel (split tunneling).</b> Hangi uygulamaların VPN’den geçeceğini seçer: örneğin Ralenti "
             "İtalya üzerinden, banka ve TV arşivi kendi ülken üzerinden.",
             "<b>Akıllı DNS (Smart DNS),</b> bazı VPN’lerin sunduğu. Adresini değiştirmez: yalnızca hizmetin öngördüğü bazı siteleri diğer ülkedeki sunucularından geçirir. Samsung ya da LG bir TV’de ayarlanabilir ve hızlıdır, ama <b>YouTube’un önünü ancak hizmet bunu öngörüyorsa açar; bu da nadirdir.</b> Abone olmadan önce kontrol et; yoksa modemde VPN’i tercih et. İşe yararsa ülkeyi Ralenti’de elle seç (Ayarlar › Ülke): Ralenti gerçek bağlantını görmeye devam eder."],
        rt_t="Yönlendiricide VPN, uygulamada",
        rt=["<b>Operatörün modemi</b> çoğu zaman VPN istemcisi olamaz. O zaman arkasına WireGuard ya da OpenVPN destekli "
            "bir yönlendirici bağlanır (Asus, GL.iNet, OpenWrt’li yönlendiriciler) ve cihazlar onun Wi-Fi’sine bağlanır.",
            "<b>Evde iki Wi-Fi:</b> modeminki kendi ülkenden, VPN yönlendiricisininki seçilen ülkeden çıkar. TV’yi ne "
            "izlemek istediğine göre birine ya da diğerine bağlarsın.",
            "<b>Ülke değiştirmek</b> için yönlendiricinin arayüzüne girmek gerekir: bir uygulamadan daha az pratiktir.",
            "<b>Hız</b> yönlendiricinin gücüne bağlıdır: WireGuard ile yeni bir yönlendirici 4K video için fazlasıyla yeter."]),
    "el": dict(
        title="Πώς λειτουργεί ένα VPN στο σπίτι: browser, συσκευή ή router",
        description="Τι περνά από ένα VPN ανάλογα με το πού το ενεργοποιείς, τι μπορεί να προδώσει την πραγματική σου "
                    "χώρα, οι χρήσιμες ρυθμίσεις και το VPN στο router, για να βλέπεις περιλήψεις.",
        h1="Πώς λειτουργεί ένα VPN, <em>στο σπίτι</em>",
        link="Πώς λειτουργεί, τεχνικά: browser, συσκευή ή router",
        back="Ο οδηγός VPN",
        leak_t="Τι μπορεί να προδώσει την πραγματική σου χώρα",
        leak=["<b>Διαρροές DNS.</b> Πριν ανοίξει έναν ιστότοπο, η συσκευή ρωτά τη διεύθυνσή του σε έναν κατάλογο, το DNS, "
              "συχνά του router σου. Αν η ερώτηση δεν περάσει από το VPN, τη βλέπει ο πάροχός σου. Τα καλά VPN επιβάλλουν "
              "το δικό τους DNS· η επιλογή λέγεται συχνά «προστασία από διαρροές DNS».",
              "<b>WebRTC, στον browser.</b> Αυτή η τεχνική βιντεοκλήσεων μπορεί να αποκαλύψει την πραγματική σου "
              "διεύθυνση, ακόμη και με επέκταση VPN. Οι σοβαρές επεκτάσεις την μπλοκάρουν· έλεγξε ότι η επιλογή είναι ενεργή.",
              "<b>IPv6.</b> Αν το router δίνει διεύθυνση IPv6 και το VPN χειρίζεται μόνο IPv4, μέρος της κίνησης μπορεί να "
              "βγει χωρίς VPN. Τα περισσότερα VPN μπλοκάρουν το IPv6 ή το περνούν από το τούνελ.",
              "<b>Η τοποθεσία της συσκευής.</b> Ένα κινητό μπορεί να δώσει τη θέση του και με GPS. Για τα βίντεο, το "
              "YouTube βασίζεται κυρίως στη διεύθυνση της σύνδεσης."],
        set_t="Οι χρήσιμες ρυθμίσεις",
        set=["<b>Το πρωτόκολλο.</b> Το WireGuard (NordLynx στο NordVPN) και το Lightway, το πρωτόκολλο του ExpressVPN, "
             "είναι τα πιο γρήγορα και η καλύτερη επιλογή για βίντεο. Το OpenVPN είναι παλαιότερο και πιο αργό, αλλά "
             "δουλεύει σχεδόν σε κάθε router.",
             "<b>Ο διακόπτης έκτακτης ανάγκης (kill switch).</b> Κόβει το Internet αν πέσει το VPN, ώστε τίποτα να μη "
             "βγει με την πραγματική σου διεύθυνση.",
             "<b>Το split tunneling.</b> Διαλέγει ποιες εφαρμογές περνούν από το VPN: για παράδειγμα το Ralenti από την "
             "Ιταλία, την τράπεζα και την τηλεόραση κατ’ απαίτηση από τη χώρα σου.",
             "<b>Το Smart DNS,</b> που προσφέρουν κάποια VPN. Δεν αλλάζει τη διεύθυνσή σου: περνά μόνο ορισμένους ιστότοπους, όσους έχει προβλέψει η υπηρεσία, από τους server της στην άλλη χώρα. Ρυθμίζεται σε τηλεόραση Samsung ή LG και είναι γρήγορο, αλλά <b>ξεκλειδώνει το YouTube μόνο αν το προβλέπει η υπηρεσία, κάτι σπάνιο.</b> Έλεγξέ το πριν γραφτείς· αλλιώς προτίμησε το VPN στο router. Αν δουλεύει, διάλεξε τη χώρα με το χέρι στο Ralenti (Ρυθμίσεις › Χώρα): το ίδιο το Ralenti βλέπει ακόμη την πραγματική σου σύνδεση."],
        rt_t="Το VPN στο router, στην πράξη",
        rt=["<b>Το modem του παρόχου</b> συχνά δεν μπορεί να λειτουργήσει ως πελάτης VPN. Τότε συνδέεις πίσω του ένα router "
            "συμβατό με WireGuard ή OpenVPN (Asus, GL.iNet, router με OpenWrt), και οι συσκευές μπαίνουν στο wifi του.",
            "<b>Δύο wifi στο σπίτι:</b> του modem βγαίνει από τη χώρα σου, του router VPN από τη χώρα που διάλεξες. "
            "Συνδέεις την τηλεόραση στο ένα ή στο άλλο, ανάλογα με το τι θέλεις να δεις.",
            "<b>Η αλλαγή χώρας</b> θέλει να μπεις στη σελίδα ρυθμίσεων του router: λιγότερο βολικό από μια εφαρμογή.",
            "<b>Η ταχύτητα</b> εξαρτάται από τη δύναμη του router: με WireGuard, ένα σύγχρονο router αρκεί άνετα για "
            "βίντεο 4K."]),
    "ar": dict(
        title="كيف يعمل الـVPN في المنزل: المتصفح أو الجهاز أو الراوتر",
        description="ما يمرّ عبر الـVPN حسب المكان الذي تشغّله فيه، وما قد يكشف بلدك الحقيقي، والإعدادات المفيدة، "
                    "والـVPN على الراوتر، لمشاهدة الملخصات.",
        h1="كيف يعمل الـVPN، <em>في المنزل</em>",
        link="كيف يعمل تقنيًا: المتصفح أو الجهاز أو الراوتر",
        back="دليل الـVPN",
        leak_t="ما قد يكشف بلدك الحقيقي",
        leak=["<b>تسرّب DNS.</b> قبل فتح أي موقع، يسأل الجهاز دليلًا، هو الـDNS، عن عنوانه، وغالبًا ما يكون دليل الراوتر. "
              "إذا لم يمرّ هذا السؤال عبر الـVPN، يراه مزوّد الإنترنت. تفرض تطبيقات الـVPN الجيدة خادم DNS خاصًا بها؛ "
              "وغالبًا ما يُسمّى الخيار «الحماية من تسرّب DNS».",
              "<b>WebRTC في المتصفح.</b> قد تكشف تقنية مكالمات الفيديو هذه عنوانك الحقيقي، حتى مع إضافة VPN. تحجبها "
              "الإضافات الجادّة؛ تأكّد أن الخيار مفعّل.",
              "<b>IPv6.</b> إذا كان الراوتر يعطي عنوان IPv6 والـVPN لا يتعامل إلا مع IPv4، فقد يخرج جزء من الحركة دون "
              "الـVPN. معظم تطبيقات الـVPN تحجب IPv6 أو تمرّره عبر النفق.",
              "<b>موقع الجهاز.</b> قد يعطي الهاتف موقعه أيضًا عبر GPS. لكن YouTube يعتمد في الفيديوهات أساسًا على عنوان "
              "الاتصال."],
        set_t="الإعدادات المفيدة",
        set=["<b>البروتوكول.</b> WireGuard (‏NordLynx لدى NordVPN) وLightway، بروتوكول ExpressVPN، هما الأسرع والخيار "
             "الأفضل للفيديو. OpenVPN أقدم وأبطأ، لكنه يعمل على كل الراوترات تقريبًا.",
             "<b>مفتاح الإيقاف (kill switch).</b> يقطع الإنترنت إذا انقطع الـVPN، حتى لا يخرج شيء بعنوانك الحقيقي.",
             "<b>النفق المجزّأ (split tunneling).</b> يختار التطبيقات التي تمرّ عبر الـVPN: مثلًا Ralenti عبر إيطاليا، "
             "والبنك والتلفزيون حسب الطلب عبر بلدك.",
             "<b>الـDNS الذكي (Smart DNS)</b>، الذي تقدّمه بعض خدمات الـVPN. لا يغيّر عنوانك: يمرّر فقط بعض المواقع، التي أعدّتها الخدمة، عبر خوادمها في البلد الآخر. يمكن ضبطه على تلفزيون Samsung أو LG وهو سريع، لكنه <b>لا يفتح YouTube إلا إذا كانت الخدمة تشمله، وهذا نادر.</b> تحقّق من ذلك قبل الاشتراك؛ وإلا ففضّل الـVPN على الراوتر. إذا نجح، فاختر البلد يدويًا في Ralenti (الإعدادات › البلد): فـRalenti نفسه ما زال يرى اتصالك الحقيقي."],
        rt_t="الـVPN على الراوتر، عمليًا",
        rt=["<b>مودم مزوّد الخدمة</b> لا يعمل غالبًا كعميل VPN. فيُوصَل خلفه راوتر يدعم WireGuard أو OpenVPN (Asus، "
            "GL.iNet، راوترات بنظام OpenWrt)، وتتصل الأجهزة بشبكة الواي فاي الخاصة به.",
            "<b>شبكتا واي فاي في المنزل:</b> شبكة المودم تخرج من بلدك، وشبكة راوتر الـVPN من البلد الذي اخترته. توصل "
            "التلفزيون بإحداهما حسب ما تريد مشاهدته.",
            "<b>تغيير البلد</b> يتطلّب الدخول إلى واجهة الراوتر: أقل مرونة من التطبيق.",
            "<b>السرعة</b> تتوقّف على قوة الراوتر: مع WireGuard يكفي راوتر حديث بسهولة لفيديو بدقة 4K."]),
    "ja": dict(
        title="家でのVPNのしくみ：ブラウザ、機器、ルーター",
        description="VPNをどこでオンにするかで何が通るか、本当の国がわかってしまう原因、役に立つ設定、ルーターでのVPN。"
                    "ハイライトを見るために。",
        h1="VPNのしくみ、<wbr><em>家では</em>",
        link="技術的なしくみ：ブラウザ、機器、ルーター",
        back="VPNガイド",
        leak_t="本当の国が<wbr>わかってしまう<wbr>原因",
        leak=["<b>DNSリーク。</b>サイトを開く前に、機器はDNSという案内役にそのアドレスを尋ねます。多くはルーターのDNSです。"
              "この問い合わせがVPNを通らないと、プロバイダーに見えます。よいVPNアプリは自前のDNSを使わせます。設定名は"
              "「DNSリーク保護」などです。",
              "<b>ブラウザのWebRTC。</b>ビデオ通話のためのこの技術は、VPN拡張機能を使っていても本当のアドレスを明かすことが"
              "あります。まともな拡張機能はこれを止めます。設定がオンか確かめてください。",
              "<b>IPv6。</b>ルーターがIPv6アドレスを出していて、VPNがIPv4しか扱わないと、通信の一部がVPNを通らずに出ることが"
              "あります。たいていのVPNアプリはIPv6を止めるか、トンネルに通します。",
              "<b>機器の位置情報。</b>スマホはGPSでも位置を伝えます。ただ動画については、YouTubeはおもに接続のアドレスを見ます。"],
        set_t="役に立つ<wbr>設定",
        set=["<b>プロトコル。</b>WireGuard（NordVPNではNordLynx）と、ExpressVPNのプロトコルLightwayがいちばん速く、動画に"
             "最適です。OpenVPNは古くて遅めですが、ほとんどのルーターで動きます。",
             "<b>キルスイッチ。</b>VPNが切れたらインターネットを止め、本当のアドレスで何も出ないようにします。",
             "<b>スプリットトンネリング。</b>VPNを通すアプリを選べます。たとえばRalentiはイタリア経由、銀行や見逃し配信は"
             "自分の国のまま、という使い方です。",
             "<b>スマートDNS</b>（一部のVPNが提供）。アドレスは変わりません。サービスが用意した一部のサイトだけを、もう一方の国のサーバー経由にします。SamsungやLGのテレビでも設定でき、速いのですが、<b>YouTubeが開けるのはサービスが対応している場合だけで、それはまれです。</b>契約の前に確かめ、対応していなければルーターのVPNを選んでください。うまくいったら、Ralentiで国を手動で選んでください（設定 › 国）。Ralenti自体には、本当の接続が見えたままだからです。"],
        rt_t="ルーターで<wbr>VPNを<wbr>使うには",
        rt=["<b>プロバイダーのルーター</b>は、VPNクライアントになれないことが多いです。その場合は後ろにWireGuardかOpenVPN対応の"
            "ルーター（Asus、GL.iNet、OpenWrtのルーターなど）をつなぎ、機器はそのWi-Fiに接続します。",
            "<b>家にWi-Fiが二つ：</b>プロバイダーのWi-Fiは自分の国から、VPNルーターのWi-Fiは選んだ国から出ます。見たいものに"
            "合わせて、テレビをどちらかにつなぎます。",
            "<b>国を変える</b>にはルーターの管理画面に入る必要があり、アプリより手間がかかります。",
            "<b>速度</b>はルーターの性能しだいです。WireGuardなら、最近のルーターで4K動画にも十分です。"]),
    "th": dict(
        title="VPN ทำงานอย่างไรที่บ้าน: เบราว์เซอร์ อุปกรณ์ หรือเราเตอร์",
        description="อะไรผ่าน VPN บ้างตามที่คุณเปิดใช้ อะไรอาจเปิดเผยประเทศจริงของคุณ การตั้งค่าที่มีประโยชน์ และ VPN "
                    "บนเราเตอร์ สำหรับดูไฮไลต์",
        h1="VPN ทำงานอย่างไร <em>ที่บ้าน</em>",
        link="ทำงานอย่างไรในทางเทคนิค: เบราว์เซอร์ อุปกรณ์ หรือเราเตอร์",
        back="คู่มือ VPN",
        leak_t="อะไรที่อาจเปิดเผยประเทศจริงของคุณ",
        leak=["<b>DNS รั่ว</b> ก่อนเปิดเว็บไซต์ อุปกรณ์จะถามที่อยู่จากสมุดรายชื่อที่เรียกว่า DNS ซึ่งมักเป็นของเราเตอร์ "
              "ถ้าคำถามนี้ไม่ผ่าน VPN ผู้ให้บริการอินเทอร์เน็ตจะเห็น แอป VPN ที่ดีจะบังคับใช้ DNS ของตัวเอง ตัวเลือกนี้มักชื่อว่า "
              "“ป้องกัน DNS รั่ว”",
              "<b>WebRTC ในเบราว์เซอร์</b> เทคโนโลยีวิดีโอคอลนี้อาจเปิดเผยที่อยู่จริงของคุณ แม้ใช้ส่วนขยาย VPN "
              "ส่วนขยายที่ดีจะบล็อกไว้ ตรวจดูว่าเปิดตัวเลือกนี้แล้ว",
              "<b>IPv6</b> ถ้าเราเตอร์ให้ที่อยู่ IPv6 แต่ VPN รองรับแค่ IPv4 ข้อมูลบางส่วนอาจออกไปโดยไม่ผ่าน VPN "
              "แอป VPN ส่วนใหญ่จะบล็อก IPv6 หรือส่งผ่านอุโมงค์",
              "<b>ตำแหน่งของอุปกรณ์</b> โทรศัพท์อาจบอกตำแหน่งผ่าน GPS ได้ด้วย แต่สำหรับวิดีโอ YouTube ดูที่อยู่ของการเชื่อมต่อเป็นหลัก"],
        set_t="การตั้งค่าที่มีประโยชน์",
        set=["<b>โปรโตคอล</b> WireGuard (NordLynx ของ NordVPN) และ Lightway โปรโตคอลของ ExpressVPN เร็วที่สุด "
             "และเหมาะกับวิดีโอที่สุด OpenVPN เก่ากว่าและช้ากว่า แต่ใช้ได้กับเราเตอร์เกือบทุกรุ่น",
             "<b>Kill switch</b> ตัดอินเทอร์เน็ตเมื่อ VPN หลุด เพื่อไม่ให้มีอะไรออกไปด้วยที่อยู่จริงของคุณ",
             "<b>Split tunneling</b> เลือกว่าแอปไหนผ่าน VPN เช่น Ralenti ผ่านอิตาลี ส่วนธนาคารและทีวีย้อนหลังผ่านประเทศของคุณ",
             "<b>Smart DNS</b> ที่ VPN บางเจ้ามีให้ ไม่เปลี่ยนที่อยู่ของคุณ แค่ส่งบางเว็บไซต์ที่บริการกำหนดไว้ผ่านเซิร์ฟเวอร์ในอีกประเทศ ตั้งค่าบนทีวี Samsung หรือ LG ได้และเร็ว แต่<b>ปลดล็อก YouTube ได้ก็ต่อเมื่อบริการรองรับ ซึ่งมีน้อย</b> ตรวจสอบก่อนสมัคร ถ้าไม่รองรับ ให้เลือก VPN บนเราเตอร์ ถ้าใช้ได้ ให้เลือกประเทศเองใน Ralenti (การตั้งค่า › ประเทศ) เพราะ Ralenti ยังเห็นการเชื่อมต่อจริงของคุณ"],
        rt_t="VPN บนเราเตอร์ ในทางปฏิบัติ",
        rt=["<b>เราเตอร์ของผู้ให้บริการ</b> มักทำหน้าที่เป็นไคลเอนต์ VPN ไม่ได้ จึงต้องต่อเราเตอร์ที่รองรับ WireGuard หรือ "
            "OpenVPN ไว้ข้างหลัง (Asus, GL.iNet, เราเตอร์ที่ใช้ OpenWrt) แล้วให้อุปกรณ์ต่อ Wi-Fi ของเราเตอร์ตัวนั้น",
            "<b>Wi-Fi สองวงในบ้าน:</b> Wi-Fi ของผู้ให้บริการออกทางประเทศของคุณ ของเราเตอร์ VPN ออกทางประเทศที่เลือก "
            "ต่อทีวีกับวงใดวงหนึ่งตามสิ่งที่อยากดู",
            "<b>การเปลี่ยนประเทศ</b> ต้องเข้าหน้าตั้งค่าของเราเตอร์ ไม่สะดวกเท่าแอป",
            "<b>ความเร็ว</b> ขึ้นกับกำลังของเราเตอร์ ด้วย WireGuard เราเตอร์รุ่นใหม่ก็เหลือเฟือสำหรับวิดีโอ 4K"]),
    "vi": dict(
        title="VPN hoạt động thế nào ở nhà: trình duyệt, thiết bị hay router",
        description="Những gì đi qua VPN tùy nơi bạn bật nó, điều gì có thể lộ quốc gia thật của bạn, các thiết lập "
                    "hữu ích và VPN trên router, để xem video tóm tắt.",
        h1="VPN hoạt động thế nào, <em>ở nhà</em>",
        link="Về mặt kỹ thuật: trình duyệt, thiết bị hay router",
        back="Hướng dẫn VPN",
        leak_t="Điều gì có thể lộ quốc gia thật của bạn",
        leak=["<b>Rò rỉ DNS.</b> Trước khi mở một trang, thiết bị hỏi địa chỉ của nó ở một danh bạ là DNS, thường là của "
              "router. Nếu câu hỏi này không đi qua VPN, nhà mạng sẽ thấy. VPN tốt bắt dùng DNS riêng của họ; tùy chọn "
              "thường tên là “chống rò rỉ DNS”.",
              "<b>WebRTC trong trình duyệt.</b> Công nghệ gọi video này có thể lộ địa chỉ thật của bạn, kể cả khi có tiện "
              "ích VPN. Tiện ích đáng tin sẽ chặn nó; hãy kiểm tra tùy chọn đã bật.",
              "<b>IPv6.</b> Nếu router cấp địa chỉ IPv6 mà VPN chỉ xử lý IPv4, một phần lưu lượng có thể đi ra ngoài VPN. "
              "Phần lớn ứng dụng VPN chặn IPv6 hoặc cho nó đi qua đường hầm.",
              "<b>Vị trí của thiết bị.</b> Điện thoại cũng có thể báo vị trí qua GPS. Với video, YouTube chủ yếu dựa vào "
              "địa chỉ kết nối."],
        set_t="Các thiết lập hữu ích",
        set=["<b>Giao thức.</b> WireGuard (NordLynx ở NordVPN) và Lightway, giao thức của ExpressVPN, là nhanh nhất và tốt "
             "nhất cho video. OpenVPN cũ hơn và chậm hơn, nhưng chạy được trên gần như mọi router.",
             "<b>Kill switch.</b> Ngắt internet khi VPN rớt, để không gì đi ra với địa chỉ thật của bạn.",
             "<b>Split tunneling.</b> Chọn ứng dụng nào đi qua VPN: ví dụ Ralenti qua Ý, còn ngân hàng và truyền hình xem "
             "lại qua quốc gia của bạn.",
             "<b>Smart DNS,</b> một số VPN có cung cấp. Nó không đổi địa chỉ của bạn: chỉ chuyển một số trang mà dịch vụ đã định sẵn qua máy chủ ở nước kia. Cài được trên TV Samsung hoặc LG và nhanh, nhưng <b>chỉ mở được YouTube nếu dịch vụ có hỗ trợ, mà điều này hiếm.</b> Hãy kiểm tra trước khi đăng ký; nếu không, hãy chọn VPN trên router. Nếu nó chạy, hãy tự chọn quốc gia trong Ralenti (Cài đặt › Quốc gia): bản thân Ralenti vẫn thấy kết nối thật của bạn."],
        rt_t="VPN trên router, trong thực tế",
        rt=["<b>Modem của nhà mạng</b> thường không làm được client VPN. Khi đó cắm phía sau nó một router hỗ trợ WireGuard "
            "hoặc OpenVPN (Asus, GL.iNet, router chạy OpenWrt), và các thiết bị kết nối Wi-Fi của router đó.",
            "<b>Hai mạng Wi-Fi trong nhà:</b> Wi-Fi của modem đi ra qua quốc gia của bạn, của router VPN qua quốc gia đã "
            "chọn. Cho TV vào mạng này hay mạng kia tùy thứ bạn muốn xem.",
            "<b>Đổi quốc gia</b> phải vào trang quản trị của router: kém tiện hơn một ứng dụng.",
            "<b>Tốc độ</b> tùy sức mạnh của router: với WireGuard, một router đời mới thừa sức cho video 4K."]),
}

import vpn_zh_hant as _zh  # noqa: E402

HOW["zh-Hant"], EXTRA["zh-Hant"] = _zh.HOW, _zh.EXTRA
T = {l: {**HOW[l], **EXTRA[l]} for l in HOW}
