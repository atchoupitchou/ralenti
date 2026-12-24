"""The legal notice, privacy and about pages' texts, in the site's 13 languages.

French is the source (perimetre/textes/legal.md); the others are translations. The French legal
notice answers French law (LCEN); the translations say the same thing for readers of other languages.
In the texts: {editor}, {mail}, {tv} and {web} (the web apps' links), {n} (how many languages the app speaks).
"""

T = {
    "fr": dict(
        legal_title="Mentions légales", legal_desc="Qui édite et héberge ralenti.app.",
        editor_anon='Un particulier, qui a communiqué son identité à l’hébergeur, comme la loi le permet (LCEN, art. 6-III-2) · {mail}',
        editor_h="Éditeur", editor="{editor}, particulier · {mail}", director="Directeur de la publication : {editor}",
        host_h="Hébergement", host_site="Site et flux", host_cdn="Diffusion et fichiers d’installation",
        usa="États-Unis",
        content_h="Contenus",
        content1="Ralenti ne stocke ni ne diffuse aucune vidéo. Il renvoie vers des vidéos publiées sur YouTube par leurs "
                 "ayants droit (ligues, clubs, diffuseurs) et les affiche avec le lecteur officiel de YouTube. Les noms "
                 "et logos des compétitions et des clubs appartiennent à leurs propriétaires. Pour toute demande, écris "
                 "à {mail}.",
        content2="L’utilisation des vidéos est soumise aux <a href=\"https://www.youtube.com/t/terms\">conditions "
                 "d’utilisation de YouTube</a>.",
        privacy_title="Confidentialité",
        privacy_desc="Ralenti ne te demande rien, ne te connaît pas, et ne garde rien sur toi.",
        brief="En bref : Ralenti ne te demande rien, ne te connaît pas, et ne garde rien sur toi.",
        items=[("Pas de compte, pas de publicité, aucun traceur publicitaire.", ""),
               ("Tes réglages restent sur ton appareil", " : langue de l’appli, langue des résumés, ligues, Mon pays ou Partout. "
                "Ils sont gardés dans la mémoire de l’appli (Android) ou du navigateur (<code>localStorage</code>). Ils "
                "ne sont envoyés nulle part, et « Réinitialiser » les efface."),
               ("Pays de ta connexion.", " Pour savoir quelles vidéos s’ouvrent chez toi, Ralenti lit le pays où "
                "YouTube place ta connexion. Il ne lit pas ton adresse précise et ne garde pas ce pays ailleurs que sur "
                "ton appareil."),
               ("Vidéos.", " Les vidéos sont lues avec le lecteur de YouTube, ou dans l’appli YouTube. Pendant la "
                "lecture, c’est la <a href=\"https://policies.google.com/privacy\">politique de confidentialité de "
                "Google</a> qui s’applique."),
               ("Mesure d’audience du site.", " Le site (<code>ralenti.app</code> et les applis web <code>/web</code> et <code>/tv</code>) "
                "compte les visites avec Cloudflare Web Analytics : un petit script, ajouté par Cloudflare, sans cookie, "
                "qui ne suit personne d’un site à l’autre et ne garde pas l’adresse IP. L’appli Android n’en a pas."),
               ("Journaux techniques.", " Nos hébergeurs (GitHub, Cloudflare) gardent, comme tout serveur, des "
                "journaux d’accès techniques (adresse IP, heure) pour la sécurité. Nous n’en tirons aucun profil."
                " Chaque jour, nous y comptons les appareils qui ont chargé la liste des résumés, dont se servent les applis ; nous n’utilisons les adresses IP que pour ce décompte, et nous ne les gardons jamais."),
               ("Liens vers des offres VPN.", " Si un lien devient affilié, le fournisseur peut savoir que tu viens de "
                "Ralenti quand tu cliques. Nous ne recevons jamais ton identité."),
               ("Tes droits (RGPD).", " Comme nous ne gardons pas de données à ton sujet, il n’y a rien à consulter ni "
                "à effacer chez nous. Pour toute question : {mail}. Tu peux aussi saisir la "
                "<a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Dernière mise à jour : {date}.",
        about_title="À propos de Ralenti",
        about_desc="Une appli gratuite, sans publicité et sans compte, qui rassemble les résumés officiels publiés sur YouTube.",
        what_t="Ralenti, c’est quoi ?",
        what="Une appli gratuite, sans publicité et sans compte, qui rassemble les <b>résumés officiels</b> de football, "
             "de basket, de rugby et de MMA publiés sur YouTube. Elle les range par match et par journée, et lance la version "
             "qui te convient : dans ta langue, visible dans ton pays.",
        official_t="Uniquement des sources officielles",
        official="Ralenti ne montre que des vidéos publiées par les ligues, les clubs et les chaînes qui ont les droits. "
                 "Jamais de copie, jamais de lien pirate. Quand un résumé est réservé à un autre pays, Ralenti le dit "
                 "plutôt que de le contourner.",
        where_t="Où l’utiliser",
        where=["Sur Android TV, Google TV et Fire TV.", "Sur un téléphone Android.",
               "Dans le navigateur d’une TV Samsung ou LG : {tv} · d’un iPhone, d’un iPad ou d’un ordinateur : {web}.", "En {n} langues."],
        who_t="Qui le fait",
        who="Ralenti est fait par Antoine, passionné de sport, pour ceux qui n’ont pas le temps de regarder un match en "
            "entier et veulent trouver vite les résumés de leurs compétitions et de leurs équipes préférées.",
        live_t="Comment Ralenti pourra vivre",
        live="Ralenti est gratuit. Il pourra un jour toucher une commission quand quelqu’un choisit une offre VPN depuis "
             "ses pages. Chaque lien concerné le dira, et le classement des offres n’en dépendra pas.",
        contact_t="Contact",
    ),
    "en": dict(
        legal_title="Legal notice", legal_desc="Who publishes and hosts ralenti.app.",
        editor_anon='A private individual, who has given their identity to the host, as French law allows (LCEN, art. 6-III-2) · {mail}',
        editor_h="Publisher", editor="{editor}, private individual · {mail}", director="Publication director: {editor}",
        host_h="Hosting", host_site="Site and feed", host_cdn="Delivery and install files", usa="United States",
        content_h="Content",
        content1="Ralenti stores and broadcasts no video. It links to videos published on YouTube by their rights "
                 "holders (leagues, clubs, broadcasters) and shows them with YouTube’s official player. The names and "
                 "logos of competitions and clubs belong to their owners. For any request, write to {mail}.",
        content2="Watching the videos is subject to <a href=\"https://www.youtube.com/t/terms\">YouTube’s terms of "
                 "service</a>.",
        privacy_title="Privacy", privacy_desc="Ralenti asks you nothing, doesn’t know you, and keeps nothing about you.",
        brief="In short: Ralenti asks you nothing, doesn’t know you, and keeps nothing about you.",
        items=[("No account, no ads, no advertising trackers.", ""),
               ("Your settings stay on your device", ": app language, highlights language, leagues, My country or Everywhere. "
                "They are kept in the app’s memory (Android) or the browser’s (<code>localStorage</code>). They are "
                "sent nowhere, and “Reset” erases them."),
               ("Your connection’s country.", " To know which videos play where you are, Ralenti reads the country "
                "YouTube places your connection in. It doesn’t read your precise address and keeps that country "
                "nowhere but on your device."),
               ("Videos.", " Videos play in YouTube’s player, or in the YouTube app. While they play, "
                "<a href=\"https://policies.google.com/privacy\">Google’s privacy policy</a> applies."),
               ("Site analytics.", " The site (<code>ralenti.app</code> and the web apps <code>/web</code> and <code>/tv</code>) counts "
                "visits with Cloudflare Web Analytics: a small script, added by Cloudflare, without cookies, that "
                "follows nobody from one site to another and doesn’t keep IP addresses. The Android app has none."),
               ("Technical logs.", " Our hosts (GitHub, Cloudflare) keep, like any server, technical access logs (IP "
                "address, time) for security. We build no profile from them."
                " Each day we use them to count the devices that loaded the list of highlights the apps use; we use IP addresses only for that count and never keep them."),
               ("Links to VPN offers.", " If a link becomes an affiliate link, the provider may know you came from "
                "Ralenti when you click. We never receive your identity."),
               ("Your rights (GDPR).", " As we keep no data about you, there is nothing to see or erase on our side. "
                "For any question: {mail}. You can also contact the French data protection authority, the "
                "<a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Last update: {date}.",
        about_title="About Ralenti",
        about_desc="A free app, without ads or an account, that gathers the official highlights published on YouTube.",
        what_t="What is Ralenti?",
        what="A free app, without ads or an account, that gathers the <b>official highlights</b> of football, "
             "basketball, rugby and MMA published on YouTube. It sorts them by game and by matchday, and plays the version "
             "that suits you: in your language, watchable in your country.",
        official_t="Only official sources",
        official="Ralenti only shows videos published by the leagues, the clubs and the channels that hold the rights. "
                 "Never a copy, never a pirate link. When a highlight is kept for another country, Ralenti says so "
                 "rather than getting around it.",
        where_t="Where to use it",
        where=["On Android TV, Google TV and Fire TV.", "On an Android phone.",
               "In the browser of a Samsung or LG TV: {tv} · of an iPhone, an iPad or a computer: {web}.", "In {n} languages."],
        who_t="Who makes it",
        who="Ralenti is made by Antoine, a sports fan, for people who don’t have time to watch a whole game and want to "
            "find the highlights of their favourite competitions and teams quickly.",
        live_t="How Ralenti may pay its way",
        live="Ralenti is free. One day it may earn a commission when someone picks a VPN offer from its pages. Every "
             "such link will say so, and the order of the offers won’t depend on it.",
        contact_t="Contact",
    ),
    "de": dict(
        legal_title="Impressum", legal_desc="Wer ralenti.app herausgibt und hostet.",
        editor_anon='Eine Privatperson, die ihre Identität dem Hoster mitgeteilt hat, wie es das französische Recht erlaubt (LCEN, Art. 6-III-2) · {mail}',
        editor_h="Herausgeber", editor="{editor}, Privatperson · {mail}", director="Verantwortlich für den Inhalt: {editor}",
        host_h="Hosting", host_site="Website und Feed", host_cdn="Auslieferung und Installationsdateien", usa="USA",
        content_h="Inhalte",
        content1="Ralenti speichert und verbreitet keine Videos. Es verweist auf Videos, die ihre Rechteinhaber (Ligen, "
                 "Vereine, Sender) auf YouTube veröffentlicht haben, und zeigt sie mit dem offiziellen YouTube-Player. "
                 "Die Namen und Logos der Wettbewerbe und Vereine gehören ihren Inhabern. Für Anfragen schreib an {mail}.",
        content2="Für die Nutzung der Videos gelten die <a href=\"https://www.youtube.com/t/terms\">Nutzungsbedingungen "
                 "von YouTube</a>.",
        privacy_title="Datenschutz", privacy_desc="Ralenti fragt dich nichts, kennt dich nicht und speichert nichts über dich.",
        brief="Kurz gesagt: Ralenti fragt dich nichts, kennt dich nicht und speichert nichts über dich.",
        items=[("Kein Konto, keine Werbung, keine Werbetracker.", ""),
               ("Deine Einstellungen bleiben auf deinem Gerät", ": Sprache der App, Sprache der Zusammenfassungen, Ligen, Mein Land oder Überall. Sie liegen im Speicher der App (Android) oder des Browsers (<code>localStorage</code>). "
                "Sie werden nirgendwohin gesendet, und „Zurücksetzen“ löscht sie."),
               ("Land deiner Verbindung.", " Um zu wissen, welche Videos bei dir laufen, liest Ralenti das Land, in dem "
                "YouTube deine Verbindung verortet. Es liest nicht deine genaue Adresse und speichert dieses Land nur "
                "auf deinem Gerät."),
               ("Videos.", " Die Videos laufen im YouTube-Player oder in der YouTube-App. Währenddessen gilt die "
                "<a href=\"https://policies.google.com/privacy\">Datenschutzerklärung von Google</a>."),
               ("Besuchsstatistik der Website.", " Die Website (<code>ralenti.app</code> und die Web-Apps "
                "<code>/web</code> und <code>/tv</code>) zählt Besuche mit Cloudflare Web Analytics: ein kleines Skript, von Cloudflare "
                "eingefügt, ohne Cookies, das niemandem von Website zu Website folgt und keine IP-Adressen speichert. "
                "Die Android-App hat keins."),
               ("Technische Protokolle.", " Unsere Hoster (GitHub, Cloudflare) speichern wie jeder Server technische "
                "Zugriffsprotokolle (IP-Adresse, Uhrzeit) zur Sicherheit. Wir erstellen daraus keine Profile."
                " Jeden Tag zählen wir darin die Geräte, die die Liste der Highlights geladen haben, die die Apps nutzen; wir verwenden IP-Adressen nur für diese Zählung und speichern sie nie."),
               ("Links zu VPN-Angeboten.", " Wird ein Link zum Affiliate-Link, kann der Anbieter beim Klick sehen, "
                "dass du von Ralenti kommst. Wir erhalten nie deine Identität."),
               ("Deine Rechte (DSGVO).", " Da wir keine Daten über dich speichern, gibt es bei uns nichts einzusehen "
                "oder zu löschen. Für Fragen: {mail}. Du kannst dich auch an die französische Datenschutzbehörde "
                "<a href=\"https://www.cnil.fr\">CNIL</a> wenden.")],
        updated="Letzte Aktualisierung: {date}.",
        about_title="Über Ralenti",
        about_desc="Eine kostenlose App ohne Werbung und ohne Konto, die die offiziellen Highlights von YouTube sammelt.",
        what_t="Was ist Ralenti?",
        what="Eine kostenlose App ohne Werbung und ohne Konto, die die <b>offiziellen Highlights</b> aus Fußball, "
             "Basketball, Rugby und MMA von YouTube sammelt. Sie ordnet sie nach Spiel und Spieltag und startet die Version, "
             "die zu dir passt: in deiner Sprache, in deinem Land abspielbar.",
        official_t="Nur offizielle Quellen",
        official="Ralenti zeigt nur Videos, die Ligen, Vereine und Sender mit den Rechten veröffentlicht haben. Nie eine "
                 "Kopie, nie ein Piratenlink. Ist ein Highlight einem anderen Land vorbehalten, sagt Ralenti das, statt "
                 "es zu umgehen.",
        where_t="Wo du es nutzt",
        where=["Auf Android TV, Google TV und Fire TV.", "Auf einem Android-Handy.",
               "Im Browser eines Samsung- oder LG-Fernsehers: {tv} · eines iPhones, iPads oder Computers: {web}.", "In {n} Sprachen."],
        who_t="Wer es macht",
        who="Ralenti wird von Antoine gemacht, einem Sportbegeisterten, für alle, die keine Zeit für ein ganzes Spiel "
            "haben und schnell die Highlights ihrer Lieblingswettbewerbe und -teams finden wollen.",
        live_t="Wie Ralenti sich tragen kann",
        live="Ralenti ist kostenlos. Eines Tages kann es eine Provision erhalten, wenn jemand über seine Seiten ein "
             "VPN-Angebot wählt. Jeder solche Link wird das sagen, und die Reihenfolge der Angebote hängt nicht davon ab.",
        contact_t="Kontakt",
    ),
    "es": dict(
        legal_title="Aviso legal", legal_desc="Quién edita y aloja ralenti.app.",
        editor_anon='Un particular, que ha comunicado su identidad al proveedor de alojamiento, como permite la ley francesa (LCEN, art. 6-III-2) · {mail}',
        editor_h="Editor", editor="{editor}, particular · {mail}", director="Director de la publicación: {editor}",
        host_h="Alojamiento", host_site="Web y feed", host_cdn="Distribución y archivos de instalación", usa="Estados Unidos",
        content_h="Contenidos",
        content1="Ralenti no almacena ni emite ningún vídeo. Enlaza a vídeos publicados en YouTube por sus titulares de "
                 "derechos (ligas, clubes, cadenas) y los muestra con el reproductor oficial de YouTube. Los nombres y "
                 "logos de las competiciones y los clubes pertenecen a sus propietarios. Para cualquier solicitud, "
                 "escribe a {mail}.",
        content2="El uso de los vídeos está sujeto a las <a href=\"https://www.youtube.com/t/terms\">condiciones de "
                 "servicio de YouTube</a>.",
        privacy_title="Privacidad", privacy_desc="Ralenti no te pide nada, no te conoce y no guarda nada sobre ti.",
        brief="En resumen: Ralenti no te pide nada, no te conoce y no guarda nada sobre ti.",
        items=[("Sin cuenta, sin anuncios, sin rastreadores publicitarios.", ""),
               ("Tus ajustes se quedan en tu dispositivo", ": idioma de la app, idioma de los resúmenes, ligas, Mi país o Todo. "
                "Se guardan en la memoria de la app (Android) o del navegador (<code>localStorage</code>). No se envían "
                "a ningún sitio, y «Restablecer» los borra."),
               ("País de tu conexión.", " Para saber qué vídeos se ven en tu país, Ralenti lee el país donde YouTube "
                "sitúa tu conexión. No lee tu dirección exacta y solo guarda ese país en tu dispositivo."),
               ("Vídeos.", " Los vídeos se reproducen con el reproductor de YouTube o en la app de YouTube. Durante la "
                "reproducción se aplica la <a href=\"https://policies.google.com/privacy\">política de privacidad de "
                "Google</a>."),
               ("Medición de audiencia del sitio.", " El sitio (<code>ralenti.app</code> y las apps web <code>/web</code> y <code>/tv</code>) "
                "cuenta las visitas con Cloudflare Web Analytics: un pequeño script, añadido por Cloudflare, sin "
                "cookies, que no sigue a nadie de un sitio a otro y no guarda la dirección IP. La app de Android no lo "
                "tiene."),
               ("Registros técnicos.", " Nuestros proveedores de alojamiento (GitHub, Cloudflare) guardan, como "
                "cualquier servidor, registros técnicos de acceso (dirección IP, hora) por seguridad. No sacamos ningún "
                "perfil de ellos."
                " Cada día contamos en ellos los dispositivos que han cargado la lista de resúmenes, que usan las apps; solo usamos las direcciones IP para ese recuento y nunca las guardamos."),
               ("Enlaces a ofertas de VPN.", " Si un enlace pasa a ser de afiliado, el proveedor puede saber que vienes "
                "de Ralenti al hacer clic. Nunca recibimos tu identidad."),
               ("Tus derechos (RGPD).", " Como no guardamos datos sobre ti, no hay nada que consultar ni borrar. Para "
                "cualquier pregunta: {mail}. También puedes dirigirte a la autoridad francesa de protección de datos, "
                "la <a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Última actualización: {date}.",
        about_title="Acerca de Ralenti",
        about_desc="Una app gratuita, sin anuncios y sin cuenta, que reúne los resúmenes oficiales publicados en YouTube.",
        what_t="¿Qué es Ralenti?",
        what="Una app gratuita, sin anuncios y sin cuenta, que reúne los <b>resúmenes oficiales</b> de fútbol, "
             "baloncesto, rugby y MMA publicados en YouTube. Los ordena por partido y por jornada, y pone la versión que te "
             "conviene: en tu idioma, visible en tu país.",
        official_t="Solo fuentes oficiales",
        official="Ralenti solo muestra vídeos publicados por las ligas, los clubes y las cadenas que tienen los "
                 "derechos. Nunca una copia, nunca un enlace pirata. Cuando un resumen está reservado a otro país, "
                 "Ralenti lo dice en lugar de saltárselo.",
        where_t="Dónde usarlo",
        where=["En Android TV, Google TV y Fire TV.", "En un móvil Android.",
               "En el navegador de una tele Samsung o LG: {tv} · de un iPhone, un iPad o un ordenador: {web}.", "En {n} idiomas."],
        who_t="Quién lo hace",
        who="Ralenti lo hace Antoine, apasionado del deporte, para quienes no tienen tiempo de ver un partido entero y "
            "quieren encontrar rápido los resúmenes de sus competiciones y equipos favoritos.",
        live_t="Cómo podrá vivir Ralenti",
        live="Ralenti es gratis. Algún día podrá cobrar una comisión cuando alguien elija una oferta de VPN desde sus "
             "páginas. Cada enlace afectado lo dirá, y el orden de las ofertas no dependerá de ello.",
        contact_t="Contacto",
    ),
    "it": dict(
        legal_title="Note legali", legal_desc="Chi pubblica e ospita ralenti.app.",
        editor_anon='Un privato, che ha comunicato la propria identità al fornitore di hosting, come consente la legge francese (LCEN, art. 6-III-2) · {mail}',
        editor_h="Editore", editor="{editor}, privato · {mail}", director="Direttore della pubblicazione: {editor}",
        host_h="Hosting", host_site="Sito e feed", host_cdn="Distribuzione e file di installazione", usa="Stati Uniti",
        content_h="Contenuti",
        content1="Ralenti non conserva né trasmette alcun video. Rimanda a video pubblicati su YouTube dai titolari dei "
                 "diritti (leghe, club, emittenti) e li mostra con il player ufficiale di YouTube. I nomi e i loghi "
                 "delle competizioni e dei club appartengono ai loro proprietari. Per qualsiasi richiesta, scrivi a {mail}.",
        content2="L’uso dei video è soggetto ai <a href=\"https://www.youtube.com/t/terms\">termini di servizio di "
                 "YouTube</a>.",
        privacy_title="Privacy", privacy_desc="Ralenti non ti chiede niente, non ti conosce e non conserva niente su di te.",
        brief="In breve: Ralenti non ti chiede niente, non ti conosce e non conserva niente su di te.",
        items=[("Nessun account, nessuna pubblicità, nessun tracker pubblicitario.", ""),
               ("Le tue impostazioni restano sul tuo dispositivo", ": lingua dell’app, lingua delle sintesi, leghe, Il mio paese o Ovunque. Sono salvate nella memoria dell’app (Android) o del browser (<code>localStorage</code>). "
                "Non vengono inviate da nessuna parte, e «Ripristina» le cancella."),
               ("Paese della connessione.", " Per sapere quali video si vedono da te, Ralenti legge il paese in cui "
                "YouTube colloca la tua connessione. Non legge il tuo indirizzo preciso e conserva quel paese solo sul "
                "tuo dispositivo."),
               ("Video.", " I video sono riprodotti con il player di YouTube o nell’app YouTube. Durante la "
                "riproduzione si applica l’<a href=\"https://policies.google.com/privacy\">informativa sulla privacy "
                "di Google</a>."),
               ("Statistiche del sito.", " Il sito (<code>ralenti.app</code> e le app web <code>/web</code> e <code>/tv</code>) conta le "
                "visite con Cloudflare Web Analytics: un piccolo script, aggiunto da Cloudflare, senza cookie, che non "
                "segue nessuno da un sito all’altro e non conserva l’indirizzo IP. L’app Android non ne ha."),
               ("Log tecnici.", " I nostri fornitori di hosting (GitHub, Cloudflare) conservano, come ogni server, log "
                "tecnici di accesso (indirizzo IP, ora) per sicurezza. Non ne ricaviamo alcun profilo."
                " Ogni giorno vi contiamo i dispositivi che hanno caricato l’elenco degli highlights, usato dalle app; usiamo gli indirizzi IP solo per questo conteggio e non li conserviamo mai."),
               ("Link alle offerte VPN.", " Se un link diventa di affiliazione, il fornitore può sapere che arrivi da "
                "Ralenti quando clicchi. Non riceviamo mai la tua identità."),
               ("I tuoi diritti (GDPR).", " Poiché non conserviamo dati su di te, non c’è niente da consultare o "
                "cancellare. Per qualsiasi domanda: {mail}. Puoi anche rivolgerti all’autorità francese per la "
                "protezione dei dati, la <a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Ultimo aggiornamento: {date}.",
        about_title="Chi siamo",
        about_desc="Un’app gratuita, senza pubblicità e senza account, che raccoglie gli highlights ufficiali pubblicati su YouTube.",
        what_t="Cos’è Ralenti?",
        what="Un’app gratuita, senza pubblicità e senza account, che raccoglie gli <b>highlights ufficiali</b> di "
             "calcio, basket, rugby e MMA pubblicati su YouTube. Li ordina per partita e per giornata, e avvia la versione "
             "giusta per te: nella tua lingua, visibile nel tuo paese.",
        official_t="Solo fonti ufficiali",
        official="Ralenti mostra solo video pubblicati dalle leghe, dai club e dai canali che hanno i diritti. Mai copie, "
                 "mai link pirata. Quando un highlight è riservato a un altro paese, Ralenti lo dice invece di aggirarlo.",
        where_t="Dove usarlo",
        where=["Su Android TV, Google TV e Fire TV.", "Su un telefono Android.",
               "Nel browser di una TV Samsung o LG: {tv} · di un iPhone, un iPad o un computer: {web}.", "In {n} lingue."],
        who_t="Chi lo fa",
        who="Ralenti è fatto da Antoine, appassionato di sport, per chi non ha tempo di guardare una partita intera e "
            "vuole trovare in fretta gli highlights delle sue competizioni e squadre preferite.",
        live_t="Come potrà sostenersi Ralenti",
        live="Ralenti è gratuito. Un giorno potrà ricevere una commissione quando qualcuno sceglie un’offerta VPN dalle "
             "sue pagine. Ogni link interessato lo dirà, e l’ordine delle offerte non ne dipenderà.",
        contact_t="Contatti",
    ),
    "pt": dict(
        legal_title="Informação legal", legal_desc="Quem edita e aloja ralenti.app.",
        editor_anon='Um particular, que comunicou a sua identidade ao alojamento, como a lei francesa permite (LCEN, art. 6-III-2) · {mail}',
        editor_h="Editor", editor="{editor}, particular · {mail}", director="Diretor da publicação: {editor}",
        host_h="Alojamento", host_site="Site e feed", host_cdn="Distribuição e ficheiros de instalação", usa="Estados Unidos",
        content_h="Conteúdos",
        content1="O Ralenti não guarda nem transmite nenhum vídeo. Remete para vídeos publicados no YouTube pelos "
                 "titulares dos direitos (ligas, clubes, canais) e mostra-os com o leitor oficial do YouTube. Os nomes "
                 "e logótipos das competições e dos clubes pertencem aos seus proprietários. Para qualquer pedido, "
                 "escreve para {mail}.",
        content2="A utilização dos vídeos está sujeita aos <a href=\"https://www.youtube.com/t/terms\">termos de "
                 "utilização do YouTube</a>.",
        privacy_title="Privacidade", privacy_desc="O Ralenti não te pede nada, não te conhece e não guarda nada sobre ti.",
        brief="Em resumo: o Ralenti não te pede nada, não te conhece e não guarda nada sobre ti.",
        items=[("Sem conta, sem publicidade, sem rastreadores publicitários.", ""),
               ("As tuas definições ficam no teu aparelho", ": língua da app, língua dos resumos, ligas, O meu país ou Tudo. Ficam guardadas na memória da app (Android) ou do navegador (<code>localStorage</code>). "
                "Não são enviadas para lado nenhum, e «Repor» apaga-as."),
               ("País da tua ligação.", " Para saber que vídeos se veem no teu país, o Ralenti lê o país onde o YouTube "
                "situa a tua ligação. Não lê a tua morada exata e só guarda esse país no teu aparelho."),
               ("Vídeos.", " Os vídeos são reproduzidos com o leitor do YouTube ou na app do YouTube. Durante a "
                "reprodução aplica-se a <a href=\"https://policies.google.com/privacy\">política de privacidade da "
                "Google</a>."),
               ("Medição de audiência do site.", " O site (<code>ralenti.app</code> e as apps web <code>/web</code> e <code>/tv</code>) conta "
                "as visitas com o Cloudflare Web Analytics: um pequeno script, acrescentado pela Cloudflare, sem "
                "cookies, que não segue ninguém de um site para outro e não guarda o endereço IP. A app Android não o tem."),
               ("Registos técnicos.", " Os nossos alojamentos (GitHub, Cloudflare) guardam, como qualquer servidor, "
                "registos técnicos de acesso (endereço IP, hora) por segurança. Não tiramos deles nenhum perfil."
                " Todos os dias contamos neles os dispositivos que carregaram a lista de resumos, usada pelas apps; só usamos os endereços IP para essa contagem e nunca os guardamos."),
               ("Ligações para ofertas de VPN.", " Se uma ligação passar a ser de afiliado, o fornecedor pode saber que "
                "vens do Ralenti quando clicas. Nunca recebemos a tua identidade."),
               ("Os teus direitos (RGPD).", " Como não guardamos dados sobre ti, não há nada a consultar nem a apagar. "
                "Para qualquer pergunta: {mail}. Também podes recorrer à autoridade francesa de proteção de dados, a "
                "<a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Última atualização: {date}.",
        about_title="Sobre o Ralenti",
        about_desc="Uma app gratuita, sem publicidade e sem conta, que reúne os resumos oficiais publicados no YouTube.",
        what_t="O que é o Ralenti?",
        what="Uma app gratuita, sem publicidade e sem conta, que reúne os <b>resumos oficiais</b> de futebol, "
             "basquetebol, râguebi e MMA publicados no YouTube. Organiza-os por jogo e por jornada, e põe a versão que te "
             "convém: na tua língua, visível no teu país.",
        official_t="Só fontes oficiais",
        official="O Ralenti só mostra vídeos publicados pelas ligas, pelos clubes e pelos canais que têm os direitos. "
                 "Nunca uma cópia, nunca uma ligação pirata. Quando um resumo está reservado a outro país, o Ralenti "
                 "diz isso em vez de o contornar.",
        where_t="Onde o usar",
        where=["Em Android TV, Google TV e Fire TV.", "Num telemóvel Android.",
               "No navegador de uma TV Samsung ou LG: {tv} · de um iPhone, iPad ou computador: {web}.", "Em {n} línguas."],
        who_t="Quem o faz",
        who="O Ralenti é feito pelo Antoine, apaixonado por desporto, para quem não tem tempo de ver um jogo inteiro e "
            "quer encontrar depressa os resumos das suas competições e equipas preferidas.",
        live_t="Como o Ralenti poderá viver",
        live="O Ralenti é gratuito. Um dia poderá receber uma comissão quando alguém escolher uma oferta de VPN a partir "
             "das suas páginas. Cada ligação em causa dirá isso, e a ordem das ofertas não dependerá disso.",
        contact_t="Contacto",
    ),
    "pt-BR": dict(
        legal_title="Aviso legal", legal_desc="Quem publica e hospeda ralenti.app.",
        editor_anon='Uma pessoa física, que informou sua identidade à hospedagem, como a lei francesa permite (LCEN, art. 6-III-2) · {mail}',
        editor_h="Editor", editor="{editor}, pessoa física · {mail}", director="Responsável pela publicação: {editor}",
        host_h="Hospedagem", host_site="Site e feed", host_cdn="Distribuição e arquivos de instalação", usa="Estados Unidos",
        content_h="Conteúdo",
        content1="O Ralenti não armazena nem transmite nenhum vídeo. Ele aponta para vídeos publicados no YouTube pelos "
                 "donos dos direitos (ligas, clubes, emissoras) e os mostra com o player oficial do YouTube. Os nomes e "
                 "logos das competições e dos clubes pertencem aos seus donos. Para qualquer pedido, escreva para {mail}.",
        content2="O uso dos vídeos está sujeito aos <a href=\"https://www.youtube.com/t/terms\">termos de serviço do "
                 "YouTube</a>.",
        privacy_title="Privacidade", privacy_desc="O Ralenti não pede nada, não conhece você e não guarda nada sobre você.",
        brief="Resumindo: o Ralenti não pede nada, não conhece você e não guarda nada sobre você.",
        items=[("Sem conta, sem anúncios, sem rastreadores de publicidade.", ""),
               ("Seus ajustes ficam no seu aparelho", ": idioma do app, idioma dos resumos, ligas, Meu país ou Tudo. Eles "
                "ficam na memória do app (Android) ou do navegador (<code>localStorage</code>). Não são enviados para "
                "lugar nenhum, e “Redefinir” apaga tudo."),
               ("País da sua conexão.", " Para saber quais vídeos passam no seu país, o Ralenti lê o país onde o YouTube "
                "coloca a sua conexão. Ele não lê seu endereço exato e só guarda esse país no seu aparelho."),
               ("Vídeos.", " Os vídeos tocam no player do YouTube ou no app do YouTube. Durante a reprodução vale a "
                "<a href=\"https://policies.google.com/privacy\">política de privacidade do Google</a>."),
               ("Medição de audiência do site.", " O site (<code>ralenti.app</code> e os apps web <code>/web</code> e <code>/tv</code>) conta "
                "as visitas com o Cloudflare Web Analytics: um pequeno script, adicionado pela Cloudflare, sem cookies, "
                "que não segue ninguém de um site para outro e não guarda o endereço IP. O app Android não tem."),
               ("Registros técnicos.", " Nossas hospedagens (GitHub, Cloudflare) guardam, como qualquer servidor, "
                "registros técnicos de acesso (endereço IP, horário) por segurança. Não criamos nenhum perfil com eles."
                " Todos os dias contamos neles os dispositivos que carregaram a lista de resumos, usada pelos apps; só usamos os endereços IP para essa contagem e nunca os guardamos."),
               ("Links para ofertas de VPN.", " Se um link virar link de afiliado, o fornecedor pode saber que você veio "
                "do Ralenti ao clicar. Nunca recebemos a sua identidade."),
               ("Seus direitos.", " Como não guardamos dados sobre você, não há nada para consultar nem apagar. Para "
                "qualquer dúvida: {mail}. Você também pode recorrer à autoridade francesa de proteção de dados, a "
                "<a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Última atualização: {date}.",
        about_title="Sobre o Ralenti",
        about_desc="Um app gratuito, sem anúncios e sem conta, que reúne os resumos oficiais publicados no YouTube.",
        what_t="O que é o Ralenti?",
        what="Um app gratuito, sem anúncios e sem conta, que reúne os <b>resumos oficiais</b> de futebol, basquete, "
             "rúgbi e MMA publicados no YouTube. Ele organiza tudo por jogo e por rodada, e toca a versão certa para você: no "
             "seu idioma, disponível no seu país.",
        official_t="Só fontes oficiais",
        official="O Ralenti só mostra vídeos publicados pelas ligas, pelos clubes e pelos canais que têm os direitos. "
                 "Nunca uma cópia, nunca um link pirata. Quando um resumo é reservado a outro país, o Ralenti avisa em "
                 "vez de burlar.",
        where_t="Onde usar",
        where=["Na Android TV, Google TV e Fire TV.", "Num celular Android.",
               "No navegador de uma TV Samsung ou LG: {tv} · de um iPhone, iPad ou computador: {web}.", "Em {n} idiomas."],
        who_t="Quem faz",
        who="O Ralenti é feito pelo Antoine, apaixonado por esporte, para quem não tem tempo de ver um jogo inteiro e "
            "quer achar rápido os resumos das suas competições e times favoritos.",
        live_t="Como o Ralenti vai se manter",
        live="O Ralenti é gratuito. Um dia ele pode receber uma comissão quando alguém escolher uma oferta de VPN nas "
             "suas páginas. Cada link desse tipo vai avisar, e a ordem das ofertas não vai depender disso.",
        contact_t="Contato",
    ),
    "nl": dict(
        legal_title="Juridische informatie", legal_desc="Wie ralenti.app uitgeeft en host.",
        editor_anon='Een particulier, die zijn identiteit aan de host heeft doorgegeven, zoals de Franse wet toestaat (LCEN, art. 6-III-2) · {mail}',
        editor_h="Uitgever", editor="{editor}, particulier · {mail}", director="Verantwoordelijk uitgever: {editor}",
        host_h="Hosting", host_site="Site en feed", host_cdn="Levering en installatiebestanden", usa="Verenigde Staten",
        content_h="Inhoud",
        content1="Ralenti slaat geen video’s op en zendt er geen uit. Het verwijst naar video’s die de rechthebbenden "
                 "(competities, clubs, zenders) op YouTube zetten, en toont ze met de officiële speler van YouTube. De "
                 "namen en logo’s van competities en clubs zijn van hun eigenaars. Voor elk verzoek: schrijf naar {mail}.",
        content2="Voor het bekijken van de video’s gelden de <a href=\"https://www.youtube.com/t/terms\">"
                 "servicevoorwaarden van YouTube</a>.",
        privacy_title="Privacy", privacy_desc="Ralenti vraagt je niets, kent je niet en bewaart niets over je.",
        brief="Kort gezegd: Ralenti vraagt je niets, kent je niet en bewaart niets over je.",
        items=[("Geen account, geen reclame, geen advertentietrackers.", ""),
               ("Je instellingen blijven op je apparaat", ": taal van de app, taal van de samenvattingen, competities, Mijn land of Overal. "
                "Ze staan in het geheugen van de app (Android) of de browser (<code>localStorage</code>). Ze worden "
                "nergens heen gestuurd, en „Resetten” wist ze."),
               ("Land van je verbinding.", " Om te weten welke video’s bij jou spelen, leest Ralenti het land waar "
                "YouTube je verbinding plaatst. Het leest niet je precieze adres en bewaart dat land alleen op je apparaat."),
               ("Video’s.", " De video’s spelen in de speler van YouTube of in de YouTube-app. Tijdens het afspelen geldt "
                "het <a href=\"https://policies.google.com/privacy\">privacybeleid van Google</a>."),
               ("Bezoekersstatistiek van de site.", " De site (<code>ralenti.app</code> en de web-apps <code>/web</code> en <code>/tv</code>) "
                "telt bezoeken met Cloudflare Web Analytics: een klein script, toegevoegd door Cloudflare, zonder "
                "cookies, dat niemand van site naar site volgt en geen IP-adressen bewaart. De Android-app heeft het niet."),
               ("Technische logs.", " Onze hosts (GitHub, Cloudflare) bewaren, zoals elke server, technische "
                "toegangslogs (IP-adres, tijd) voor de veiligheid. Wij maken er geen profiel van."
                " Elke dag tellen we daarin de apparaten die de lijst met samenvattingen hebben geladen, die de apps gebruiken; wij gebruiken IP-adressen alleen voor die telling en bewaren ze nooit."),
               ("Links naar VPN-aanbiedingen.", " Wordt een link een affiliatelink, dan kan de aanbieder bij een klik "
                "zien dat je van Ralenti komt. Wij krijgen nooit je identiteit."),
               ("Je rechten (AVG).", " Omdat we geen gegevens over je bewaren, valt er bij ons niets in te zien of te "
                "wissen. Vragen: {mail}. Je kunt ook terecht bij de Franse privacytoezichthouder, de "
                "<a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Laatst bijgewerkt: {date}.",
        about_title="Over Ralenti",
        about_desc="Een gratis app, zonder reclame en zonder account, die de officiële samenvattingen van YouTube verzamelt.",
        what_t="Wat is Ralenti?",
        what="Een gratis app, zonder reclame en zonder account, die de <b>officiële samenvattingen</b> van voetbal, "
             "basketbal, rugby en MMA van YouTube verzamelt. Ze ordent ze per wedstrijd en per speelronde, en start de versie "
             "die bij je past: in jouw taal, te zien in jouw land.",
        official_t="Alleen officiële bronnen",
        official="Ralenti toont alleen video’s van de competities, clubs en zenders die de rechten hebben. Nooit een "
                 "kopie, nooit een illegale link. Is een samenvatting voor een ander land bedoeld, dan zegt Ralenti dat "
                 "in plaats van het te omzeilen.",
        where_t="Waar je het gebruikt",
        where=["Op Android TV, Google TV en Fire TV.", "Op een Android-telefoon.",
               "In de browser van een Samsung- of LG-tv: {tv} · van een iPhone, iPad of computer: {web}.", "In {n} talen."],
        who_t="Wie het maakt",
        who="Ralenti wordt gemaakt door Antoine, sportliefhebber, voor wie geen tijd heeft om een hele wedstrijd te "
            "kijken en snel de samenvattingen van zijn favoriete competities en teams wil vinden.",
        live_t="Hoe Ralenti kan blijven bestaan",
        live="Ralenti is gratis. Ooit kan het een commissie krijgen als iemand via zijn pagina’s een VPN-aanbod kiest. "
             "Elke zo’n link zal dat zeggen, en de volgorde van de aanbiedingen hangt er niet van af.",
        contact_t="Contact",
    ),
    "tr": dict(
        legal_title="Yasal bilgiler", legal_desc="ralenti.app’i kim yayınlıyor ve barındırıyor.",
        editor_anon='Kimliğini, Fransız yasasının izin verdiği gibi barındırıcıya bildirmiş bir birey (LCEN, md. 6-III-2) · {mail}',
        editor_h="Yayıncı", editor="{editor}, bireysel · {mail}", director="Yayın sorumlusu: {editor}",
        host_h="Barındırma", host_site="Site ve akış", host_cdn="Dağıtım ve kurulum dosyaları", usa="ABD",
        content_h="İçerik",
        content1="Ralenti hiçbir video saklamaz ya da yayınlamaz. Hak sahiplerinin (ligler, kulüpler, yayıncılar) "
                 "YouTube’a yüklediği videolara yönlendirir ve onları YouTube’un resmî oynatıcısıyla gösterir. "
                 "Turnuvaların ve kulüplerin adları ve logoları sahiplerine aittir. Her türlü talep için {mail} "
                 "adresine yaz.",
        content2="Videoların kullanımı <a href=\"https://www.youtube.com/t/terms\">YouTube Hizmet Şartları</a>’na tabidir.",
        privacy_title="Gizlilik", privacy_desc="Ralenti senden hiçbir şey istemez, seni tanımaz ve hakkında hiçbir şey saklamaz.",
        brief="Kısacası: Ralenti senden hiçbir şey istemez, seni tanımaz ve hakkında hiçbir şey saklamaz.",
        items=[("Hesap yok, reklam yok, reklam izleyicisi yok.", ""),
               ("Ayarların cihazında kalır", ": uygulama dili, özetlerin dili, turnuvalar, Ülkem ya da Her yer. "
                "Uygulamanın (Android) ya da tarayıcının (<code>localStorage</code>) belleğinde tutulur. Hiçbir yere "
                "gönderilmez ve «Sıfırla» onları siler."),
               ("Bağlantının ülkesi.", " Hangi videoların sende açıldığını bilmek için Ralenti, YouTube’un bağlantını "
                "yerleştirdiği ülkeyi okur. Tam adresini okumaz ve bu ülkeyi yalnızca cihazında tutar."),
               ("Videolar.", " Videolar YouTube oynatıcısıyla ya da YouTube uygulamasında oynatılır. Oynatma sırasında "
                "<a href=\"https://policies.google.com/privacy\">Google’ın gizlilik politikası</a> geçerlidir."),
               ("Site ziyaret ölçümü.", " Site (<code>ralenti.app</code> ve web uygulamaları <code>/web</code> ve <code>/tv</code>) ziyaretleri "
                "Cloudflare Web Analytics ile sayar: Cloudflare’in eklediği, çerezsiz, kimseyi siteden siteye izlemeyen "
                "ve IP adresini saklamayan küçük bir betik. Android uygulamasında yoktur."),
               ("Teknik kayıtlar.", " Barındırıcılarımız (GitHub, Cloudflare) her sunucu gibi güvenlik için teknik "
                "erişim kayıtları (IP adresi, saat) tutar. Bunlardan hiçbir profil çıkarmayız."
                " Her gün, uygulamaların kullandığı özet listesini yükleyen cihazları bu kayıtlardan sayarız; IP adreslerini yalnızca bu sayım için kullanırız ve asla saklamayız."),
               ("VPN tekliflerine bağlantılar.", " Bir bağlantı ortaklık bağlantısına dönüşürse, tıkladığında sağlayıcı "
                "Ralenti’den geldiğini bilebilir. Kimliğini asla almayız."),
               ("Hakların (GDPR).", " Hakkında veri saklamadığımız için bizde görülecek ya da silinecek bir şey yok. "
                "Her türlü soru için: {mail}. Fransız veri koruma kurumu <a href=\"https://www.cnil.fr\">CNIL</a>’e de "
                "başvurabilirsin.")],
        updated="Son güncelleme: {date}.",
        about_title="Ralenti hakkında",
        about_desc="YouTube’da yayınlanan resmî özetleri bir araya getiren ücretsiz, reklamsız ve hesapsız bir uygulama.",
        what_t="Ralenti nedir?",
        what="YouTube’da yayınlanan futbol, basketbol, ragbi ve MMA <b>resmî özetlerini</b> bir araya getiren ücretsiz, "
             "reklamsız ve hesapsız bir uygulama. Onları maça ve haftaya göre sıralar ve sana uyan sürümü açar: senin "
             "dilinde, ülkende izlenebilir.",
        official_t="Yalnızca resmî kaynaklar",
        official="Ralenti yalnızca hakları olan liglerin, kulüplerin ve kanalların yayınladığı videoları gösterir. Asla "
                 "kopya yok, asla korsan bağlantı yok. Bir özet başka bir ülkeye ayrılmışsa, Ralenti bunu aşmak yerine "
                 "söyler.",
        where_t="Nerede kullanılır",
        where=["Android TV, Google TV ve Fire TV’de.", "Bir Android telefonda.",
               "Samsung ya da LG televizyonun tarayıcısında: {tv} · iPhone, iPad ya da bilgisayarın tarayıcısında: {web}.", "{n} dilde."],
        who_t="Kim yapıyor",
        who="Ralenti’yi, bir maçın tamamını izlemeye vakti olmayan ve en sevdiği turnuvaların ve takımların özetlerini "
            "hızla bulmak isteyenler için, sporu çok seven Antoine yapıyor.",
        live_t="Ralenti nasıl ayakta kalabilir",
        live="Ralenti ücretsizdir. Bir gün, biri sayfalarından bir VPN teklifi seçtiğinde komisyon alabilir. Böyle her "
             "bağlantı bunu belirtecek ve tekliflerin sırası buna bağlı olmayacak.",
        contact_t="İletişim",
    ),
    "el": dict(
        legal_title="Νομικές πληροφορίες", legal_desc="Ποιος εκδίδει και φιλοξενεί το ralenti.app.",
        editor_anon='Ιδιώτης, που έχει δηλώσει την ταυτότητά του στον πάροχο φιλοξενίας, όπως επιτρέπει ο γαλλικός νόμος (LCEN, άρθ. 6-III-2) · {mail}',
        editor_h="Εκδότης", editor="{editor}, ιδιώτης · {mail}", director="Υπεύθυνος δημοσίευσης: {editor}",
        host_h="Φιλοξενία", host_site="Ιστότοπος και ροή", host_cdn="Διανομή και αρχεία εγκατάστασης", usa="ΗΠΑ",
        content_h="Περιεχόμενο",
        content1="Το Ralenti δεν αποθηκεύει ούτε μεταδίδει κανένα βίντεο. Παραπέμπει σε βίντεο που ανεβάζουν στο YouTube "
                 "οι κάτοχοι των δικαιωμάτων (λίγκες, σύλλογοι, κανάλια) και τα δείχνει με το επίσημο πρόγραμμα "
                 "αναπαραγωγής του YouTube. Τα ονόματα και τα λογότυπα των διοργανώσεων και των συλλόγων ανήκουν στους "
                 "κατόχους τους. Για κάθε αίτημα, γράψε στο {mail}.",
        content2="Η χρήση των βίντεο υπόκειται στους <a href=\"https://www.youtube.com/t/terms\">όρους παροχής "
                 "υπηρεσιών του YouTube</a>.",
        privacy_title="Απόρρητο", privacy_desc="Το Ralenti δεν σου ζητά τίποτα, δεν σε ξέρει και δεν κρατά τίποτα για σένα.",
        brief="Με λίγα λόγια: το Ralenti δεν σου ζητά τίποτα, δεν σε ξέρει και δεν κρατά τίποτα για σένα.",
        items=[("Χωρίς λογαριασμό, χωρίς διαφημίσεις, χωρίς διαφημιστικούς ιχνηλάτες.", ""),
               ("Οι ρυθμίσεις σου μένουν στη συσκευή σου", ": γλώσσα της εφαρμογής, γλώσσα των στιγμιότυπων, διοργανώσεις, Η χώρα μου ή Παντού. "
                "Φυλάσσονται στη μνήμη της εφαρμογής (Android) ή του browser (<code>localStorage</code>). Δεν "
                "στέλνονται πουθενά, και η «Επαναφορά» τις σβήνει."),
               ("Χώρα της σύνδεσής σου.", " Για να ξέρει ποια βίντεο παίζουν για σένα, το Ralenti διαβάζει τη χώρα όπου "
                "το YouTube τοποθετεί τη σύνδεσή σου. Δεν διαβάζει την ακριβή διεύθυνσή σου και κρατά αυτή τη χώρα "
                "μόνο στη συσκευή σου."),
               ("Βίντεο.", " Τα βίντεο παίζουν στο πρόγραμμα αναπαραγωγής του YouTube ή στην εφαρμογή YouTube. Κατά την "
                "αναπαραγωγή ισχύει η <a href=\"https://policies.google.com/privacy\">πολιτική απορρήτου της "
                "Google</a>."),
               ("Μέτρηση επισκεψιμότητας.", " Ο ιστότοπος (<code>ralenti.app</code> και οι web εφαρμογές <code>/web</code> και <code>/tv</code>) "
                "μετρά τις επισκέψεις με το Cloudflare Web Analytics: ένα μικρό script, που προσθέτει η Cloudflare, "
                "χωρίς cookies, που δεν ακολουθεί κανέναν από ιστότοπο σε ιστότοπο και δεν κρατά τη διεύθυνση IP. Η "
                "εφαρμογή Android δεν το έχει."),
               ("Τεχνικά αρχεία καταγραφής.", " Οι πάροχοι φιλοξενίας μας (GitHub, Cloudflare) κρατούν, όπως κάθε "
                "διακομιστής, τεχνικά αρχεία πρόσβασης (διεύθυνση IP, ώρα) για λόγους ασφαλείας. Δεν φτιάχνουμε "
                "κανένα προφίλ από αυτά."
                " Κάθε μέρα μετράμε σε αυτά τις συσκευές που φόρτωσαν τη λίστα των περιλήψεων, την οποία χρησιμοποιούν οι εφαρμογές· χρησιμοποιούμε τις διευθύνσεις IP μόνο για αυτή την καταμέτρηση και δεν τις φυλάσσουμε ποτέ."),
               ("Σύνδεσμοι σε προσφορές VPN.", " Αν ένας σύνδεσμος γίνει σύνδεσμος συνεργάτη, ο πάροχος μπορεί να ξέρει "
                "ότι έρχεσαι από το Ralenti όταν πατάς. Δεν λαμβάνουμε ποτέ την ταυτότητά σου."),
               ("Τα δικαιώματά σου (ΓΚΠΔ).", " Αφού δεν κρατάμε δεδομένα για σένα, δεν υπάρχει τίποτα να δεις ή να "
                "σβήσεις σε εμάς. Για κάθε ερώτηση: {mail}. Μπορείς επίσης να απευθυνθείς στη γαλλική αρχή προστασίας "
                "δεδομένων, την <a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Τελευταία ενημέρωση: {date}.",
        about_title="Σχετικά με το Ralenti",
        about_desc="Μια δωρεάν εφαρμογή, χωρίς διαφημίσεις και χωρίς λογαριασμό, που συγκεντρώνει τις επίσημες περιλήψεις του YouTube.",
        what_t="Τι είναι το Ralenti;",
        what="Μια δωρεάν εφαρμογή, χωρίς διαφημίσεις και χωρίς λογαριασμό, που συγκεντρώνει τις <b>επίσημες "
             "περιλήψεις</b> ποδοσφαίρου, μπάσκετ, ράγκμπι και MMA από το YouTube. Τις οργανώνει ανά αγώνα και αγωνιστική, "
             "και παίζει την έκδοση που σου ταιριάζει: στη γλώσσα σου, διαθέσιμη στη χώρα σου.",
        official_t="Μόνο επίσημες πηγές",
        official="Το Ralenti δείχνει μόνο βίντεο που ανεβάζουν οι λίγκες, οι σύλλογοι και τα κανάλια με τα δικαιώματα. "
                 "Ποτέ αντίγραφο, ποτέ πειρατικός σύνδεσμος. Όταν μια περίληψη προορίζεται για άλλη χώρα, το Ralenti το "
                 "λέει αντί να το παρακάμψει.",
        where_t="Πού το χρησιμοποιείς",
        where=["Σε Android TV, Google TV και Fire TV.", "Σε κινητό Android.",
               "Στον browser μιας τηλεόρασης Samsung ή LG: {tv} · ενός iPhone, iPad ή υπολογιστή: {web}.", "Σε {n} γλώσσες."],
        who_t="Ποιος το φτιάχνει",
        who="Το Ralenti το φτιάχνει ο Antoine, λάτρης του αθλητισμού, για όσους δεν έχουν χρόνο να δουν ολόκληρο αγώνα "
            "και θέλουν να βρίσκουν γρήγορα τις περιλήψεις των αγαπημένων τους διοργανώσεων και ομάδων.",
        live_t="Πώς θα μπορεί να ζήσει το Ralenti",
        live="Το Ralenti είναι δωρεάν. Κάποια μέρα μπορεί να παίρνει προμήθεια όταν κάποιος διαλέγει μια προσφορά VPN "
             "από τις σελίδες του. Κάθε τέτοιος σύνδεσμος θα το λέει, και η σειρά των προσφορών δεν θα εξαρτάται από αυτό.",
        contact_t="Επικοινωνία",
    ),
    "ar": dict(
        legal_title="معلومات قانونية", legal_desc="من ينشر ralenti.app ومن يستضيفه.",
        editor_anon='شخص طبيعي، قدّم هويته إلى جهة الاستضافة، كما يسمح القانون الفرنسي (LCEN، المادة 6-III-2) · {mail}',
        editor_h="الناشر", editor="{editor}، شخص طبيعي · {mail}", director="مدير النشر: {editor}",
        host_h="الاستضافة", host_site="الموقع والقائمة", host_cdn="التوزيع وملفات التثبيت", usa="الولايات المتحدة",
        content_h="المحتوى",
        content1="لا يخزّن Ralenti ولا يبثّ أي فيديو. إنه يربط بفيديوهات ينشرها على YouTube أصحاب حقوقها "
                 "(الدوريات، الأندية، القنوات الناقلة) ويعرضها بمشغّل YouTube الرسمي. أسماء المسابقات والأندية "
                 "وشعاراتها ملك لأصحابها. لأي طلب، اكتب إلى {mail}.",
        content2="مشاهدة الفيديوهات تخضع لـ<a href=\"https://www.youtube.com/t/terms\">شروط خدمة YouTube</a>.",
        privacy_title="الخصوصية", privacy_desc="لا يطلب منك Ralenti شيئًا، ولا يعرفك، ولا يحتفظ بأي شيء عنك.",
        brief="باختصار: لا يطلب منك Ralenti شيئًا، ولا يعرفك، ولا يحتفظ بأي شيء عنك.",
        items=[("لا حساب، لا إعلانات، لا أدوات تتبّع إعلانية.", ""),
               ("إعداداتك تبقى على جهازك", ": لغة التطبيق، لغة الملخصات، الدوريات، «بلدي» أو «الكل». تُحفظ في ذاكرة التطبيق "
                "(Android) أو المتصفح (<code>localStorage</code>). لا تُرسَل إلى أي مكان، و«إعادة الضبط» تمحوها."),
               ("بلد اتصالك.", " لمعرفة أي الفيديوهات تعمل حيث أنت، يقرأ Ralenti البلد الذي يضع فيه YouTube "
                "اتصالك. لا يقرأ عنوانك الدقيق ولا يحفظ هذا البلد في أي مكان سوى جهازك."),
               ("الفيديوهات.", " تعمل الفيديوهات في مشغّل YouTube، أو في تطبيق YouTube. أثناء تشغيلها، تنطبق "
                "<a href=\"https://policies.google.com/privacy\">سياسة خصوصية Google</a>."),
               ("إحصاءات الموقع.", " يحصي الموقع (<code>ralenti.app</code> وتطبيقا الويب <code>/web</code> و<code>/tv</code>) "
                "الزيارات باستخدام Cloudflare Web Analytics: سكربت صغير تضيفه Cloudflare، بلا ملفات تعريف ارتباط، "
                "لا يتتبّع أحدًا من موقع إلى آخر ولا يحتفظ بعناوين IP. تطبيق Android لا يحتوي على شيء من ذلك."),
               ("السجلات التقنية.", " تحتفظ جهات الاستضافة لدينا (GitHub، Cloudflare)، مثل أي خادم، بسجلات وصول "
                "تقنية (عنوان IP، الوقت) لأغراض الأمان. لا نبني منها أي ملف تعريفي."
                " كل يوم نعدّ فيها الأجهزة التي حمّلت قائمة الملخصات التي تستخدمها التطبيقات؛ نستعمل عناوين IP لهذا العدّ فقط ولا نحتفظ بها أبدًا."),
               ("روابط عروض الـVPN.", " إن أصبح رابط ما رابط تسويق بالعمولة، فقد يعرف المزوّد أنك أتيت من "
                "Ralenti عند النقر. لا نتلقى هويتك أبدًا."),
               ("حقوقك (اللائحة العامة لحماية البيانات GDPR).", " بما أننا لا نحتفظ بأي بيانات عنك، فلا شيء لدينا "
                "للاطلاع عليه أو محوه. لأي سؤال: {mail}. يمكنك أيضًا التواصل مع الهيئة الفرنسية لحماية البيانات، "
                "<a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="آخر تحديث: {date}.",
        about_title="حول Ralenti",
        about_desc="تطبيق مجاني، بلا إعلانات ولا حساب، يجمع الملخصات الرسمية المنشورة على YouTube.",
        what_t="ما هو Ralenti؟",
        what="تطبيق مجاني، بلا إعلانات ولا حساب، يجمع <b>الملخصات الرسمية</b> لكرة القدم وكرة السلة والرغبي وMMA "
             "المنشورة على YouTube. يرتّبها حسب المباراة والجولة، ويشغّل النسخة التي تناسبك: بلغتك، ومتاحة "
             "للمشاهدة في بلدك.",
        official_t="مصادر رسمية فقط",
        official="لا يعرض Ralenti إلا الفيديوهات التي تنشرها الدوريات والأندية والقنوات التي تملك الحقوق. لا نسخ "
                 "أبدًا، ولا روابط مقرصنة أبدًا. عندما يكون ملخص ما مخصصًا لبلد آخر، يقول Ralenti ذلك بدل التحايل عليه.",
        where_t="أين تستخدمه",
        where=["على Android TV وGoogle TV وFire TV.", "على هاتف Android.",
               "في متصفح تلفزيون Samsung أو LG: {tv} · وفي متصفح iPhone أو iPad أو الحاسوب: {web}.", "بـ{n} لغة."],
        who_t="من يصنعه",
        who="يصنع Ralenti أنطوان، وهو محبّ للرياضة، لمن لا يملكون وقتًا لمشاهدة مباراة كاملة ويريدون العثور "
            "بسرعة على ملخصات مسابقاتهم وفرقهم المفضلة.",
        live_t="كيف قد يموّل Ralenti نفسه",
        live="Ralenti مجاني. قد يربح يومًا عمولة عندما يختار أحدهم عرض VPN من صفحاته. كل رابط من هذا النوع سيذكر "
             "ذلك، وترتيب العروض لن يعتمد عليه.",
        contact_t="تواصل",
    ),
    "ja": dict(
        legal_title="運営者情報", legal_desc="ralenti.appの運営者とホスティング。",
        editor_anon='個人（フランス法LCEN第6条III-2に基づき、身元はホスティング事業者に届け出ています）· {mail}',
        editor_h="運営者", editor="{editor}（個人）· {mail}", director="編集責任者：{editor}",
        host_h="ホスティング", host_site="サイトとフィード", host_cdn="配信とインストール用ファイル", usa="アメリカ合衆国",
        content_h="コンテンツ",
        content1="Ralentiは動画を保存も配信もしません。権利者（リーグ、クラブ、放送局）がYouTubeに公開した動画へのリンクを示し、"
                 "YouTubeの公式プレーヤーで表示します。大会やクラブの名称とロゴは、それぞれの所有者に帰属します。"
                 "お問い合わせは{mail}まで。",
        content2="動画の利用には<a href=\"https://www.youtube.com/t/terms\">YouTubeの利用規約</a>が適用されます。",
        privacy_title="プライバシー", privacy_desc="Ralentiはあなたに何も求めず、あなたを知らず、あなたについて何も保存しません。",
        brief="要するに：Ralentiはあなたに何も求めず、あなたを知らず、あなたについて何も保存しません。",
        items=[("アカウントなし、広告なし、広告トラッカーなし。", ""),
               ("設定はあなたの端末に残ります", "：アプリの言語、動画の言語、リーグ、「自分の国」か「すべて」か。"
                "アプリ（Android）またはブラウザ（<code>localStorage</code>）のメモリに保存されます。どこにも送信されず、"
                "「リセット」で消えます。"),
               ("接続の国。", "どの動画が見られるかを知るため、RalentiはYouTubeがあなたの接続を置いている国を読み取ります。"
                "詳しい住所は読み取らず、その国もあなたの端末にしか保存しません。"),
               ("動画。", "動画はYouTubeのプレーヤーまたはYouTubeアプリで再生されます。再生中は"
                "<a href=\"https://policies.google.com/privacy\">Googleのプライバシーポリシー</a>が適用されます。"),
               ("サイトのアクセス解析。", "サイト（<code>ralenti.app</code>とウェブアプリ<code>/web</code>・<code>/tv</code>）は、Cloudflare "
                "Web Analyticsで訪問数を数えています。Cloudflareが追加する小さなスクリプトで、Cookieを使わず、"
                "サイトをまたいで人を追跡せず、IPアドレスも保存しません。Androidアプリにはありません。"),
               ("技術的なログ。", "ホスティング事業者（GitHub、Cloudflare）は、どのサーバーとも同じく、"
                "セキュリティのために技術的なアクセスログ（IPアドレス、時刻）を保存します。そこからプロファイルを作ることはありません。"
                "毎日、アプリが使うハイライト一覧を読み込んだ端末の数をこのログから数えます。当サイトはIPアドレスをこの集計にだけ使い、保存することはありません。"),
               ("VPNサービスへのリンク。", "リンクがアフィリエイトになった場合、クリックするとRalentiから来たことが事業者にわかることがあります。"
                "あなたの身元を受け取ることはありません。"),
               ("あなたの権利（GDPR）。", "あなたについてのデータを保存していないため、こちらで閲覧・削除するものはありません。"
                "ご質問は{mail}まで。フランスのデータ保護機関<a href=\"https://www.cnil.fr\">CNIL</a>に申し立てることもできます。")],
        updated="最終更新：{date}。",
        about_title="Ralentiについて",
        about_desc="YouTubeで公開された公式ハイライトをまとめる、無料で広告なし、アカウント不要のアプリ。",
        what_t="Ralentiとは？",
        what="YouTubeで公開されたサッカー、バスケットボール、ラグビー、MMAの<b>公式ハイライト</b>をまとめる、無料で広告なし、"
             "アカウント不要のアプリです。試合と節ごとに整理し、あなたに合ったものを再生します：あなたの言語で、あなたの国で見られるものを。",
        official_t="公式のものだけ",
        official="Ralentiは、権利を持つリーグ、クラブ、チャンネルが公開した動画だけを表示します。コピーや海賊版のリンクは一切ありません。"
                 "ハイライトがほかの国向けのときは、回避せずにそう伝えます。",
        where_t="使える場所",
        where=["Android TV、Google TV、Fire TV。", "Androidスマートフォン。",
               "SamsungやLGのテレビのブラウザ：{tv}・iPhone、iPad、パソコンのブラウザ：{web}。", "{n}言語に対応。"],
        who_t="作っている人",
        who="Ralentiを作っているのは、スポーツが大好きなAntoineです。試合を最初から最後まで見る時間はないけれど、"
            "好きな大会やチームのハイライトをすぐに見つけたい人のために作っています。",
        live_t="Ralentiの続け方",
        live="Ralentiは無料です。いつか、誰かがこのページからVPNサービスを選んだときに手数料を受け取るかもしれません。"
             "その場合はリンクごとに明記し、サービスの並び順はそれに左右されません。",
        contact_t="お問い合わせ",
    ),
    "th": dict(
        legal_title="ข้อมูลทางกฎหมาย", legal_desc="ใครเป็นผู้เผยแพร่และโฮสต์ ralenti.app",
        editor_anon='บุคคลธรรมดา ซึ่งแจ้งตัวตนไว้กับผู้ให้บริการโฮสต์ ตามที่กฎหมายฝรั่งเศสอนุญาต (LCEN มาตรา 6-III-2) · {mail}',
        editor_h="ผู้เผยแพร่", editor="{editor} บุคคลธรรมดา · {mail}", director="ผู้รับผิดชอบการเผยแพร่: {editor}",
        host_h="โฮสติ้ง", host_site="เว็บไซต์และฟีด", host_cdn="การส่งข้อมูลและไฟล์ติดตั้ง", usa="สหรัฐอเมริกา",
        content_h="เนื้อหา",
        content1="Ralenti ไม่เก็บและไม่เผยแพร่วิดีโอใด ๆ แอปลิงก์ไปยังวิดีโอที่ผู้ถือลิขสิทธิ์ (ลีก สโมสร ช่องทีวี) "
                 "เผยแพร่บน YouTube และแสดงด้วยเครื่องเล่นทางการของ YouTube ชื่อและโลโก้ของรายการแข่งขันและสโมสร"
                 "เป็นของเจ้าของ หากมีคำขอใด ๆ เขียนมาที่ {mail}",
        content2="การใช้วิดีโอเป็นไปตาม<a href=\"https://www.youtube.com/t/terms\">ข้อกำหนดในการให้บริการของ YouTube</a>",
        privacy_title="ความเป็นส่วนตัว", privacy_desc="Ralenti ไม่ขออะไรจากคุณ ไม่รู้จักคุณ และไม่เก็บอะไรเกี่ยวกับคุณ",
        brief="สรุปสั้น ๆ: Ralenti ไม่ขออะไรจากคุณ ไม่รู้จักคุณ และไม่เก็บอะไรเกี่ยวกับคุณ",
        items=[("ไม่มีบัญชี ไม่มีโฆษณา ไม่มีตัวติดตามโฆษณา", ""),
               ("การตั้งค่าของคุณอยู่บนอุปกรณ์ของคุณ", ": ภาษาของแอป ภาษาของไฮไลต์ ลีก ประเทศของฉันหรือทุกที่ "
                "เก็บไว้ในหน่วยความจำของแอป (Android) หรือเบราว์เซอร์ (<code>localStorage</code>) ไม่ถูกส่งไปที่ไหน "
                "และ «รีเซ็ต» จะลบทั้งหมด"),
               ("ประเทศของการเชื่อมต่อ", " เพื่อรู้ว่าวิดีโอไหนดูได้ Ralenti อ่านประเทศที่ YouTube ระบุให้การเชื่อมต่อของคุณ "
                "ไม่อ่านที่อยู่ที่แน่นอน และเก็บประเทศนั้นไว้บนอุปกรณ์ของคุณเท่านั้น"),
               ("วิดีโอ", " วิดีโอเล่นด้วยเครื่องเล่นของ YouTube หรือในแอป YouTube ระหว่างเล่นจะใช้"
                "<a href=\"https://policies.google.com/privacy\">นโยบายความเป็นส่วนตัวของ Google</a>"),
               ("การวัดผู้เข้าชมเว็บไซต์", " เว็บไซต์ (<code>ralenti.app</code> และเว็บแอป <code>/web</code> กับ <code>/tv</code>) นับการเข้าชมด้วย "
                "Cloudflare Web Analytics: สคริปต์เล็ก ๆ ที่ Cloudflare เพิ่ม ไม่มีคุกกี้ ไม่ติดตามใครข้ามเว็บไซต์ "
                "และไม่เก็บที่อยู่ IP แอป Android ไม่มีสคริปต์นี้"),
               ("บันทึกทางเทคนิค", " ผู้ให้บริการโฮสต์ของเรา (GitHub, Cloudflare) เก็บบันทึกการเข้าถึงทางเทคนิค "
                "(ที่อยู่ IP เวลา) เพื่อความปลอดภัยเหมือนเซิร์ฟเวอร์ทั่วไป เราไม่สร้างโปรไฟล์จากข้อมูลนี้"
                " ทุกวัน เรานับจำนวนอุปกรณ์ที่โหลดรายการไฮไลต์ซึ่งแอปใช้งานจากบันทึกนี้ เราใช้ที่อยู่ IP เพื่อการนับนี้เท่านั้น และเราไม่เก็บไว้เลย"),
               ("ลิงก์ไปยังบริการ VPN", " ถ้าลิงก์ใดกลายเป็นลิงก์พันธมิตร ผู้ให้บริการอาจรู้ว่าคุณมาจาก Ralenti เมื่อคลิก "
                "เราไม่เคยได้รับข้อมูลตัวตนของคุณ"),
               ("สิทธิของคุณ (GDPR)", " เพราะเราไม่เก็บข้อมูลเกี่ยวกับคุณ จึงไม่มีอะไรให้ดูหรือลบ หากมีคำถาม: {mail} "
                "คุณยังติดต่อหน่วยงานคุ้มครองข้อมูลของฝรั่งเศส <a href=\"https://www.cnil.fr\">CNIL</a> ได้")],
        updated="อัปเดตล่าสุด: {date}",
        about_title="เกี่ยวกับ Ralenti",
        about_desc="แอปฟรี ไม่มีโฆษณา ไม่ต้องมีบัญชี ที่รวมไฮไลต์ทางการที่เผยแพร่บน YouTube",
        what_t="Ralenti คืออะไร",
        what="แอปฟรี ไม่มีโฆษณา ไม่ต้องมีบัญชี ที่รวม<b>ไฮไลต์ทางการ</b>ของฟุตบอล บาสเกตบอล รักบี้ และ MMA ที่เผยแพร่บน YouTube "
             "จัดเรียงตามแมตช์และนัด แล้วเปิดเวอร์ชันที่เหมาะกับคุณ: เป็นภาษาของคุณ และดูได้ในประเทศของคุณ",
        official_t="แหล่งทางการเท่านั้น",
        official="Ralenti แสดงเฉพาะวิดีโอที่ลีก สโมสร และช่องที่ถือลิขสิทธิ์เผยแพร่ ไม่มีคลิปก๊อปปี้ ไม่มีลิงก์เถื่อน "
                 "ถ้าไฮไลต์สงวนไว้ให้ประเทศอื่น Ralenti จะบอก แทนที่จะหลบเลี่ยง",
        where_t="ใช้ได้ที่ไหน",
        where=["บน Android TV, Google TV และ Fire TV", "บนมือถือ Android",
               "ในเบราว์เซอร์ของทีวี Samsung หรือ LG: {tv} · ของ iPhone, iPad หรือคอมพิวเตอร์: {web}", "รองรับ {n} ภาษา"],
        who_t="ใครเป็นคนทำ",
        who="Ralenti ทำโดย Antoine คนที่หลงใหลกีฬา สำหรับคนที่ไม่มีเวลาดูแมตช์เต็ม ๆ "
            "และอยากหาไฮไลต์ของรายการแข่งขันและทีมที่ชอบได้อย่างรวดเร็ว",
        live_t="Ralenti จะอยู่ได้อย่างไร",
        live="Ralenti ฟรี วันหนึ่งอาจได้ค่าคอมมิชชันเมื่อมีคนเลือกบริการ VPN จากหน้าเว็บของเรา "
             "ทุกลิงก์แบบนั้นจะบอกไว้ และลำดับของบริการจะไม่ขึ้นกับเรื่องนี้",
        contact_t="ติดต่อ",
    ),
    "vi": dict(
        legal_title="Thông tin pháp lý", legal_desc="Ai xuất bản và lưu trữ ralenti.app.",
        editor_anon='Một cá nhân, đã cung cấp danh tính cho nhà cung cấp lưu trữ, như luật Pháp cho phép (LCEN, điều 6-III-2) · {mail}',
        editor_h="Người xuất bản", editor="{editor}, cá nhân · {mail}", director="Người chịu trách nhiệm xuất bản: {editor}",
        host_h="Lưu trữ", host_site="Trang web và nguồn dữ liệu", host_cdn="Phân phối và tệp cài đặt", usa="Hoa Kỳ",
        content_h="Nội dung",
        content1="Ralenti không lưu trữ và không phát bất kỳ video nào. Ứng dụng dẫn tới các video do chủ sở hữu bản "
                 "quyền (giải đấu, câu lạc bộ, đài truyền hình) đăng trên YouTube và hiển thị bằng trình phát chính thức "
                 "của YouTube. Tên và logo của các giải đấu và câu lạc bộ thuộc về chủ sở hữu. Mọi yêu cầu, hãy viết tới "
                 "{mail}.",
        content2="Việc xem video tuân theo <a href=\"https://www.youtube.com/t/terms\">Điều khoản dịch vụ của "
                 "YouTube</a>.",
        privacy_title="Quyền riêng tư", privacy_desc="Ralenti không đòi hỏi gì, không biết bạn là ai và không lưu gì về bạn.",
        brief="Tóm lại: Ralenti không đòi hỏi gì, không biết bạn là ai và không lưu gì về bạn.",
        items=[("Không tài khoản, không quảng cáo, không trình theo dõi quảng cáo.", ""),
               ("Cài đặt của bạn nằm trên thiết bị của bạn", ": ngôn ngữ ứng dụng, ngôn ngữ video, giải đấu, Nước tôi hay Mọi nơi. Chúng được lưu trong bộ nhớ của ứng dụng (Android) hoặc trình duyệt (<code>localStorage</code>). "
                "Không gửi đi đâu cả, và «Đặt lại» sẽ xóa chúng."),
               ("Quốc gia của kết nối.", " Để biết video nào xem được ở chỗ bạn, Ralenti đọc quốc gia mà YouTube gán "
                "cho kết nối của bạn. Ứng dụng không đọc địa chỉ chính xác và chỉ lưu quốc gia đó trên thiết bị của bạn."),
               ("Video.", " Video được phát bằng trình phát của YouTube hoặc trong ứng dụng YouTube. Khi phát, "
                "<a href=\"https://policies.google.com/privacy\">chính sách quyền riêng tư của Google</a> được áp dụng."),
               ("Đo lượng truy cập trang web.", " Trang web (<code>ralenti.app</code> và các ứng dụng web <code>/web</code> và <code>/tv</code>) "
                "đếm lượt truy cập bằng Cloudflare Web Analytics: một đoạn script nhỏ do Cloudflare thêm vào, không dùng "
                "cookie, không theo dõi ai từ trang này sang trang khác và không lưu địa chỉ IP. Ứng dụng Android không có."),
               ("Nhật ký kỹ thuật.", " Các nhà cung cấp lưu trữ (GitHub, Cloudflare) giữ nhật ký truy cập kỹ thuật "
                "(địa chỉ IP, thời gian) để bảo mật, như mọi máy chủ. Chúng tôi không tạo hồ sơ nào từ đó."
                " Mỗi ngày, chúng tôi đếm trong đó số thiết bị đã tải danh sách video tóm tắt mà các ứng dụng dùng; chúng tôi chỉ dùng địa chỉ IP cho việc đếm này và không bao giờ lưu lại."),
               ("Liên kết tới dịch vụ VPN.", " Nếu một liên kết trở thành liên kết tiếp thị, nhà cung cấp có thể biết "
                "bạn đến từ Ralenti khi bạn nhấn. Chúng tôi không bao giờ nhận danh tính của bạn."),
               ("Quyền của bạn (GDPR).", " Vì chúng tôi không lưu dữ liệu về bạn, không có gì để xem hay xóa. Mọi câu "
                "hỏi: {mail}. Bạn cũng có thể liên hệ cơ quan bảo vệ dữ liệu của Pháp, "
                "<a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Cập nhật lần cuối: {date}.",
        about_title="Giới thiệu Ralenti",
        about_desc="Ứng dụng miễn phí, không quảng cáo, không cần tài khoản, tập hợp video tóm tắt chính thức trên YouTube.",
        what_t="Ralenti là gì?",
        what="Một ứng dụng miễn phí, không quảng cáo, không cần tài khoản, tập hợp <b>video tóm tắt chính thức</b> bóng "
             "đá, bóng rổ, bóng bầu dục và MMA đăng trên YouTube. Ứng dụng sắp xếp theo trận và theo vòng đấu, và mở phiên "
             "bản hợp với bạn: bằng ngôn ngữ của bạn, xem được ở quốc gia của bạn.",
        official_t="Chỉ nguồn chính thức",
        official="Ralenti chỉ hiện video do các giải đấu, câu lạc bộ và kênh có bản quyền đăng. Không bao giờ có bản "
                 "sao, không bao giờ có liên kết lậu. Khi một video tóm tắt chỉ dành cho nước khác, Ralenti nói rõ thay "
                 "vì tìm cách vượt qua.",
        where_t="Dùng ở đâu",
        where=["Trên Android TV, Google TV và Fire TV.", "Trên điện thoại Android.",
               "Trong trình duyệt của TV Samsung hoặc LG: {tv} · của iPhone, iPad hoặc máy tính: {web}.", "Bằng {n} ngôn ngữ."],
        who_t="Ai làm ra",
        who="Ralenti do Antoine làm, một người mê thể thao, dành cho những ai không có thời gian xem trọn một trận và "
            "muốn tìm nhanh video tóm tắt của các giải đấu và đội bóng yêu thích.",
        live_t="Ralenti sẽ duy trì thế nào",
        live="Ralenti miễn phí. Một ngày nào đó, ứng dụng có thể nhận hoa hồng khi ai đó chọn một dịch vụ VPN từ các "
             "trang của mình. Mỗi liên kết như vậy sẽ ghi rõ, và thứ tự các dịch vụ không phụ thuộc vào điều đó.",
        contact_t="Liên hệ",
    ),
    "id": dict(
        legal_title="Informasi hukum", legal_desc="Siapa yang menerbitkan dan menghosting ralenti.app.",
        editor_anon='Seorang perorangan, yang telah memberikan identitasnya kepada penyedia hosting, sebagaimana diizinkan hukum Prancis (LCEN, pasal 6-III-2) · {mail}',
        editor_h="Penerbit", editor="{editor}, perorangan · {mail}", director="Penanggung jawab publikasi: {editor}",
        host_h="Hosting", host_site="Situs dan data", host_cdn="Distribusi dan berkas pemasangan", usa="Amerika Serikat",
        content_h="Konten",
        content1="Ralenti tidak menyimpan dan tidak menyiarkan video apa pun. Ralenti menautkan ke video yang diterbitkan di "
                 "YouTube oleh pemegang haknya (liga, klub, stasiun TV) dan menampilkannya dengan pemutar resmi YouTube. "
                 "Nama dan logo kompetisi serta klub adalah milik pemiliknya masing-masing. Untuk permintaan apa pun, "
                 "tulis ke {mail}.",
        content2="Penggunaan video tunduk pada <a href=\"https://www.youtube.com/t/terms\">persyaratan layanan "
                 "YouTube</a>.",
        privacy_title="Privasi", privacy_desc="Ralenti tidak meminta apa pun darimu, tidak mengenalmu, dan tidak menyimpan apa pun tentangmu.",
        brief="Singkatnya: Ralenti tidak meminta apa pun darimu, tidak mengenalmu, dan tidak menyimpan apa pun tentangmu.",
        items=[("Tanpa akun, tanpa iklan, tanpa pelacak iklan.", ""),
               ("Setelanmu tetap di perangkatmu", ": bahasa aplikasi, bahasa cuplikan, liga, Negara saya atau Di mana saja. "
                "Semuanya disimpan di memori aplikasi (Android) atau browser (<code>localStorage</code>). Tidak dikirim "
                "ke mana pun, dan “Reset” menghapusnya."),
               ("Negara koneksimu.", " Untuk mengetahui video mana yang bisa ditonton di tempatmu, Ralenti membaca negara "
                "tempat YouTube menempatkan koneksimu. Ralenti tidak membaca alamat persismu dan tidak menyimpan negara "
                "itu di mana pun selain di perangkatmu."),
               ("Video.", " Video diputar di pemutar YouTube, atau di aplikasi YouTube. Selama video diputar, "
                "<a href=\"https://policies.google.com/privacy\">kebijakan privasi Google</a> berlaku."),
               ("Statistik situs.", " Situs ini (<code>ralenti.app</code> serta aplikasi web <code>/web</code> dan <code>/tv</code>) menghitung "
                "kunjungan dengan Cloudflare Web Analytics: skrip kecil, ditambahkan oleh Cloudflare, tanpa cookie, yang "
                "tidak mengikuti siapa pun dari satu situs ke situs lain dan tidak menyimpan alamat IP. Aplikasi Android tidak memilikinya."),
               ("Log teknis.", " Penyedia hosting kami (GitHub, Cloudflare) menyimpan, seperti server mana pun, log akses "
                "teknis (alamat IP, waktu) demi keamanan. Kami tidak membuat profil apa pun darinya."
                " Setiap hari kami memakainya untuk menghitung perangkat yang memuat daftar cuplikan yang dipakai aplikasi; alamat IP hanya kami pakai untuk hitungan itu dan tidak pernah kami simpan."),
               ("Tautan ke penawaran VPN.", " Jika sebuah tautan menjadi tautan afiliasi, penyedianya bisa tahu bahwa kamu "
                "datang dari Ralenti saat kamu mengekliknya. Kami tidak pernah menerima identitasmu."),
               ("Hak-hakmu (GDPR).", " Karena kami tidak menyimpan data apa pun tentangmu, tidak ada yang bisa dilihat atau "
                "dihapus di pihak kami. Untuk pertanyaan apa pun: {mail}. Kamu juga bisa menghubungi otoritas "
                "perlindungan data Prancis, <a href=\"https://www.cnil.fr\">CNIL</a>.")],
        updated="Pembaruan terakhir: {date}.",
        about_title="Tentang Ralenti",
        about_desc="Aplikasi gratis, tanpa iklan dan tanpa akun, yang mengumpulkan cuplikan resmi yang diterbitkan di YouTube.",
        what_t="Apa itu Ralenti?",
        what="Aplikasi gratis, tanpa iklan dan tanpa akun, yang mengumpulkan <b>cuplikan resmi</b> sepak bola, "
             "basket, rugbi, dan MMA yang diterbitkan di YouTube. Ralenti mengurutkannya per pertandingan dan per pekan, "
             "lalu memutar versi yang cocok untukmu: dalam bahasamu, bisa ditonton di negaramu.",
        official_t="Hanya sumber resmi",
        official="Ralenti hanya menampilkan video yang diterbitkan oleh liga, klub, dan channel pemegang haknya. "
                 "Tidak pernah salinan, tidak pernah tautan bajakan. Bila sebuah cuplikan hanya tersedia untuk negara "
                 "lain, Ralenti mengatakannya, bukan mengakalinya.",
        where_t="Di mana memakainya",
        where=["Di Android TV, Google TV, dan Fire TV.", "Di ponsel Android.",
               "Di browser TV Samsung atau LG: {tv} · di browser iPhone, iPad, atau komputer: {web}.", "Dalam {n} bahasa."],
        who_t="Siapa pembuatnya",
        who="Ralenti dibuat oleh Antoine, seorang penggemar olahraga, untuk orang-orang yang tidak sempat menonton "
            "pertandingan secara utuh dan ingin cepat menemukan cuplikan kompetisi dan tim favoritnya.",
        live_t="Bagaimana Ralenti bisa bertahan",
        live="Ralenti gratis. Suatu hari Ralenti mungkin menerima komisi bila seseorang memilih penawaran VPN dari "
             "halamannya. Setiap tautan semacam itu akan menyebutkannya, dan urutan penawaran tidak akan bergantung padanya.",
        contact_t="Kontak",
    ),
    "zh-Hant": dict(
        legal_title="法律資訊",
        legal_desc="ralenti.app 由誰發行、由誰代管。",
        editor_anon="一位自然人，已依法國法律（LCEN 第 6-III-2 條）向主機代管業者提供身分 · {mail}",
        editor_h="發行人",
        editor="{editor}，自然人 · {mail}",
        director="發行負責人：{editor}",
        host_h="主機代管",
        host_site="網站與資料",
        host_cdn="傳送與安裝檔",
        usa="美國",
        content_h="內容",
        content1="Ralenti 不儲存也不播送任何影片。它連結到權利人（聯賽、球隊、轉播單位）在 YouTube 上發布的影片，並以 YouTube 官方播放器顯示。賽事和球隊的名稱與標誌屬於各自的所有人。如有任何請求，請寫信至 {mail}。",
        content2="觀看影片須遵守 <a href=\"https://www.youtube.com/t/terms\">YouTube 服務條款</a>。",
        privacy_title="隱私權",
        privacy_desc="Ralenti 不向你要求任何東西，不認識你，也不保存任何關於你的資料。",
        brief="簡單來說：Ralenti 不向你要求任何東西，不認識你，也不保存任何關於你的資料。",
        items=[["沒有帳號、沒有廣告、沒有廣告追蹤器。", ""], ["你的設定只留在你的裝置上", "：應用程式語言、精華語言、聯賽、「我的國家」或「所有地區」。它們保存在應用程式的儲存空間（Android）或瀏覽器的儲存空間（<code>localStorage</code>）。不會傳送到任何地方，「重設」即可清除。"], ["你連線所在的國家。", "為了知道哪些影片在你所在地看得到，Ralenti 會讀取 YouTube 判定你連線所在的國家。它不讀取你的確切位址，這個國家資訊也只保存在你的裝置上。"], ["影片。", "影片在 YouTube 的播放器或 YouTube 應用程式中播放。播放期間適用 <a href=\"https://policies.google.com/privacy\">Google 隱私權政策</a>。"], ["網站流量統計。", "網站（<code>ralenti.app</code> 以及網頁應用程式 <code>/web</code> 和 <code>/tv</code>）使用 Cloudflare Web Analytics 統計造訪次數：這是 Cloudflare 加入的一小段指令碼，不使用 Cookie，不會跨網站追蹤任何人，也不保存 IP 位址。Android 應用程式沒有任何統計。"], ["技術紀錄。", "我們的主機代管業者（GitHub、Cloudflare）和所有伺服器一樣，基於安全理由保存技術性的存取紀錄（IP 位址、時間）。我們不會據此建立任何個人檔案。"], ["VPN 方案的連結。", "如果某個連結成為聯盟行銷連結，當你點選時，該業者可能會知道你來自 Ralenti。我們絕不會收到你的身分。"], ["你的權利（GDPR）。", "由於我們不保存任何關於你的資料，我們這邊沒有任何東西可供查閱或刪除。如有任何問題：{mail}。你也可以聯絡法國的資料保護主管機關 <a href=\"https://www.cnil.fr\">CNIL</a>。"]],
        updated="最後更新：{date}。",
        about_title="關於 Ralenti",
        about_desc="一款免費、無廣告、免註冊的應用程式，彙整 YouTube 上發布的官方精華。",
        what_t="Ralenti 是什麼？",
        what="一款免費、無廣告、免註冊的應用程式，彙整 YouTube 上發布的足球、籃球、橄欖球和 MMA <b>官方精華</b>。它依比賽和輪次整理，並播放最適合你的版本：使用你的語言、在你的國家看得到。",
        official_t="只用官方來源",
        official="Ralenti 只顯示由聯賽、球隊和持有版權的頻道發布的影片。絕不使用翻拍，也絕不使用盜版連結。當某部精華只開放給其他國家時，Ralenti 會直接說明，而不是設法繞過。",
        where_t="在哪裡使用",
        where=["在 Android TV、Google TV 和 Fire TV 上。", "在 Android 手機上。", "在 Samsung 或 LG 電視的瀏覽器中：{tv} · 在 iPhone、iPad 或電腦的瀏覽器中：{web}。", "支援 {n} 種語言。"],
        who_t="誰做的",
        who="Ralenti 由熱愛運動的 Antoine 製作，獻給沒有時間看完整場比賽、想快速找到喜愛賽事和球隊精華的人。",
        live_t="Ralenti 可能如何維持營運",
        live="Ralenti 是免費的。未來有一天，當有人從它的頁面選擇 VPN 方案時，它可能會收取佣金。每個這類連結都會註明，方案的排列順序也不會因此改變。",
        contact_t="聯絡",
    ),
}
