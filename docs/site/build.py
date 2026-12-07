"""Builds the ralenti.app install site in every language the app speaks.

French lives at the root (the address people type in Downloader), the others under /en/, /de/,
/es/, /it/. On a first visit to the root, a browser in another language is sent to its own page
(English when we don't speak it); picking a language in the header is remembered.

    python3 docs/site/build.py     # writes docs/install/index.html and docs/install/<lang>/index.html
"""
from pathlib import Path
from string import Template

OUT = Path(__file__).resolve().parent.parent / "install"
LANGS = ["fr", "en", "de", "es", "it"]
ROOT_LANG = "fr"


def path(lang: str) -> str:
    """Where the page of [lang] is served, from the site's root."""
    return "" if lang == ROOT_LANG else f"{lang}/"


T: dict[str, dict[str, str]] = {
    "fr": dict(
        title="Ralenti, les résumés de tes matchs sur Android TV et téléphone",
        description="Ralenti rassemble les résumés que les ligues et les diffuseurs publient sur YouTube, "
                    "sur ta TV et ton téléphone. Gratuit, sans pub, code ouvert.",
        h1="Les résumés de tes matchs, <em>sur ta TV et ton téléphone</em>",
        lead="Ralenti va chercher les résumés que les ligues et les diffuseurs mettent sur YouTube, pour les "
             "compétitions que tu suis. Pas de recommandations, pas de pub.",
        download="Télécharger l’appli",
        platforms="Android TV, Google TV et téléphones Android · fichier .apk",
        version="Version {v} · Android TV, Google TV et téléphones · {n} Mo",
        shot_alt="L’accueil de Ralenti sur la TV : le dernier match en grand, puis une rangée par ligue",
        leagues_t="Tes ligues",
        leagues="Ligue 1, Premier League, Liga, Serie A, Ligue des champions, NBA, Top 14… Dans l’ordre que tu "
                "choisis : une rangée par ligue sur la TV, un filtre par ligue sur le téléphone.",
        length_t="Ta durée",
        length="Un match sort souvent en plusieurs formats : les buts, un résumé, le match condensé. Ralenti "
               "lance celui que tu préfères.",
        lang_t="Ta langue",
        lang="Chaque pays a ses commentateurs. Ralenti met ceux de ta langue en avant, et propose les autres "
             "versions si tu veux.",
        versions_alt="Les versions d’un match, de la meilleure pour toi à la moins adaptée",
        versions_cap="Toutes les versions d’un match, la meilleure pour toi en premier.",
        player_alt="Les réglages de lecture : lecteur, définition, sous-titres",
        player_cap="La lecture se fait dans l’appli, en 1080p, sans sous-titres sauf si tu les veux.",
        phone_t="Aussi sur téléphone",
        phone="La même appli s’installe sur un téléphone Android. Le fil range les matchs par jour, avec un "
              "filtre par ligue et par format. Sur la page d’un match, la vidéo est en haut et les autres "
              "versions en dessous. Tourne le téléphone pour la voir en plein écran.",
        feed_alt="Le fil de Ralenti sur un téléphone, filtré sur la Premier League",
        feed_cap="Le fil, jour par jour.",
        game_alt="La page d’un match sur un téléphone : la vidéo en haut, les versions en dessous",
        game_cap="Un match et toutes ses versions.",
        tv_t="Installer sur la TV",
        tv1="Sur la TV, installe l’appli <b>Downloader</b> (par AFTVnews) depuis le Play Store.",
        tv2="Ouvre Downloader, tape <code>ralenti.app</code> dans le champ d’adresse, puis <b>Go</b>.",
        tv3="Sur cette page, choisis <b>Télécharger l’appli</b>.",
        tv4="Android demande d’autoriser Downloader à installer des applis. Accepte (Paramètres → Applis → "
            "Sécurité → Sources inconnues → Downloader).",
        tv5="<b>Installer</b>, puis <b>Ouvrir</b>. Trois questions (ligues, durée, langue) et c’est prêt.",
        tv_other_t="Sur la TV, autrement",
        tv_other1="<b>Depuis un téléphone</b> : télécharge le fichier sur le téléphone, puis envoie-le à la TV "
                  "avec l’appli « Send Files to TV ».",
        tv_other2="<b>Depuis un ordinateur</b> : active le débogage ADB sur la TV, puis "
                  "<code>adb connect IP_DE_LA_TV</code> et <code>adb install ralenti.apk</code>.",
        ph_t="Installer sur un téléphone",
        ph1="Sur le téléphone, ouvre <code>ralenti.app</code> dans le navigateur et choisis "
            "<b>Télécharger l’appli</b>.",
        ph2="Ouvre le fichier téléchargé. Android demande d’autoriser le navigateur à installer des applis : "
            "accepte.",
        ph3="<b>Installer</b>, puis <b>Ouvrir</b>. Les mêmes trois questions, et c’est prêt.",
        updates_t="Mises à jour",
        updates="Ralenti se met à jour depuis l’appli. Quand une version sort, un bouton vert apparaît en haut "
                "de l’accueil (ou dans Réglages → À propos). Android demande de confirmer, et tes réglages "
                "restent. La première fois, il faut autoriser Ralenti à installer des applis.",
        updates_old="Si tu as une version plus ancienne que la 0.5, refais une dernière fois l’installation avec "
                    "Downloader. Elle remplace l’ancienne et garde tes réglages.",
        good_t="Bon à savoir",
        good1="Si une chaîne refuse la lecture hors de YouTube, la vidéo s’ouvre dans l’appli YouTube (ou dans "
              "SmartTube si tu l’as).",
        good2="Certains résumés ne passent que dans quelques pays. L’écran <b>VPN</b> de l’appli explique quoi "
              "faire et compare les offres.",
        good3="Ralenti n’est lié à aucune ligue, aucun club, aucun diffuseur, ni à YouTube.",
        source="code source",
        fonts="polices Big Shoulders et Barlow sous licence SIL Open Font",
        languages="Langue",
        hero_web='Version web, sans installer',
        web_t='Sur une TV Samsung ou LG, un iPhone, un ordinateur',
        web='Ralenti existe aussi en version web, sans rien installer. Sur une TV Samsung (Tizen) ou LG (webOS), ouvre le navigateur et tape <code>ralenti.app/tv</code> : la télécommande suffit. Sur iPhone ou iPad, ouvre la même adresse dans Safari, puis <b>Partager → Sur l’écran d’accueil</b> pour l’avoir comme une appli.',
        web_note='Quelques chaînes n’autorisent leurs vidéos que sur YouTube : la version web propose alors de les ouvrir là-bas.',
        web_btn='Ouvrir ralenti.app/tv',
    ),
    "en": dict(
        title="Ralenti, your games’ highlights on Android TV and phone",
        description="Ralenti gathers the highlights that leagues and broadcasters post on YouTube, on your TV "
                    "and your phone. Free, no ads, open source.",
        h1="Your games’ highlights, <em>on your TV and your phone</em>",
        lead="Ralenti fetches the highlights that leagues and broadcasters put on YouTube, for the competitions "
             "you follow. No recommendations, no ads.",
        download="Download the app",
        platforms="Android TV, Google TV and Android phones · .apk file",
        version="Version {v} · Android TV, Google TV and phones · {n} MB",
        shot_alt="Ralenti’s home screen on a TV: the latest game in large, then one row per league",
        leagues_t="Your leagues",
        leagues="Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Champions League, NBA, Six Nations… In "
                "the order you choose: one row per league on the TV, one filter per league on the phone.",
        length_t="Your length",
        length="A game often comes out in several formats: the goals, highlights, the condensed match. Ralenti "
               "plays the one you prefer.",
        lang_t="Your language",
        lang="Every country has its commentators. Ralenti puts those in your language first, and offers the "
             "other versions if you want them.",
        versions_alt="The versions of a game, from the best for you to the least suited",
        versions_cap="Every version of a game, the best for you first.",
        player_alt="Playback settings: player, definition, subtitles",
        player_cap="Videos play in the app, in 1080p, with no subtitles unless you want them.",
        phone_t="On your phone too",
        phone="The same app installs on an Android phone. The feed sorts games by day, with a filter per league "
              "and per format. On a game’s page, the video is on top and the other versions below. Turn the "
              "phone sideways to watch full screen.",
        feed_alt="Ralenti’s feed on a phone, filtered on the Premier League",
        feed_cap="The feed, day by day.",
        game_alt="A game’s page on a phone: the video on top, the versions below",
        game_cap="A game and all its versions.",
        tv_t="Install on the TV",
        tv1="On the TV, install the <b>Downloader</b> app (by AFTVnews) from the Play Store.",
        tv2="Open Downloader, type <code>ralenti.app</code> in the address field, then <b>Go</b>.",
        tv3="On this page, choose <b>Download the app</b>.",
        tv4="Android asks you to let Downloader install apps. Accept (Settings → Apps → Security → Unknown "
            "sources → Downloader).",
        tv5="<b>Install</b>, then <b>Open</b>. Three questions (leagues, length, language) and you’re set.",
        tv_other_t="On the TV, other ways",
        tv_other1="<b>From a phone</b>: download the file on the phone, then send it to the TV with the "
                  "“Send Files to TV” app.",
        tv_other2="<b>From a computer</b>: turn on ADB debugging on the TV, then "
                  "<code>adb connect TV_IP</code> and <code>adb install ralenti.apk</code>.",
        ph_t="Install on a phone",
        ph1="On the phone, open <code>ralenti.app</code> in the browser and choose <b>Download the app</b>.",
        ph2="Open the downloaded file. Android asks you to let the browser install apps: accept.",
        ph3="<b>Install</b>, then <b>Open</b>. The same three questions, and you’re set.",
        updates_t="Updates",
        updates="Ralenti updates itself from the app. When a version comes out, a green button shows at the top "
                "of the home screen (or in Settings → About). Android asks you to confirm, and your settings "
                "stay. The first time, you need to let Ralenti install apps.",
        updates_old="If you have a version older than 0.5, install with Downloader one last time. It replaces "
                    "the old one and keeps your settings.",
        good_t="Good to know",
        good1="If a channel refuses playback outside YouTube, the video opens in the YouTube app (or in "
              "SmartTube if you have it).",
        good2="Some highlights only play in a few countries. The app’s <b>VPN</b> screen explains what to do "
              "and compares the offers.",
        good3="Ralenti is not affiliated with any league, club or broadcaster, nor with YouTube.",
        source="source code",
        fonts="Big Shoulders and Barlow fonts under the SIL Open Font License",
        languages="Language",
        hero_web='Web version, nothing to install',
        web_t='On a Samsung or LG TV, an iPhone, a computer',
        web='Ralenti also comes as a web version, with nothing to install. On a Samsung (Tizen) or LG (webOS) TV, open the browser and type <code>ralenti.app/tv</code>: the remote is all you need. On an iPhone or iPad, open the same address in Safari, then <b>Share → Add to Home Screen</b> to keep it like an app.',
        web_note='A few channels only allow their videos on YouTube: the web version then offers to open them there.',
        web_btn='Open ralenti.app/tv',
    ),
    "de": dict(
        title="Ralenti, die Highlights deiner Spiele auf Android TV und Handy",
        description="Ralenti sammelt die Highlights, die Ligen und Sender auf YouTube veröffentlichen, auf "
                    "deinem Fernseher und deinem Handy. Kostenlos, ohne Werbung, Open Source.",
        h1="Die Highlights deiner Spiele, <em>auf dem Fernseher und dem Handy</em>",
        lead="Ralenti holt die Highlights, die Ligen und Sender auf YouTube stellen, für die Wettbewerbe, denen "
             "du folgst. Keine Empfehlungen, keine Werbung.",
        download="App herunterladen",
        platforms="Android TV, Google TV und Android-Handys · .apk-Datei",
        version="Version {v} · Android TV, Google TV und Handys · {n} MB",
        shot_alt="Der Startbildschirm von Ralenti auf dem Fernseher: das neueste Spiel groß, darunter eine "
                 "Reihe pro Liga",
        leagues_t="Deine Ligen",
        leagues="Bundesliga, Premier League, LaLiga, Serie A, Champions League, NBA, EuroLeague… In der "
                "Reihenfolge, die du wählst: eine Reihe pro Liga auf dem Fernseher, ein Filter pro Liga auf "
                "dem Handy.",
        length_t="Deine Länge",
        length="Ein Spiel erscheint oft in mehreren Formaten: die Tore, die Highlights, das ganze Spiel kompakt. "
               "Ralenti spielt das ab, das du am liebsten magst.",
        lang_t="Deine Sprache",
        lang="Jedes Land hat seine Kommentatoren. Ralenti zeigt die in deiner Sprache zuerst und bietet die "
             "anderen Versionen an, wenn du willst.",
        versions_alt="Die Versionen eines Spiels, von der besten für dich bis zur am wenigsten passenden",
        versions_cap="Alle Versionen eines Spiels, die beste für dich zuerst.",
        player_alt="Die Wiedergabe-Einstellungen: Player, Auflösung, Untertitel",
        player_cap="Die Videos laufen in der App, in 1080p, ohne Untertitel, außer du willst sie.",
        phone_t="Auch auf dem Handy",
        phone="Dieselbe App lässt sich auf einem Android-Handy installieren. Der Feed ordnet die Spiele nach "
              "Tag, mit einem Filter pro Liga und pro Format. Auf der Seite eines Spiels ist das Video oben "
              "und die anderen Versionen darunter. Dreh das Handy quer für den Vollbildmodus.",
        feed_alt="Der Feed von Ralenti auf einem Handy, gefiltert auf die Premier League",
        feed_cap="Der Feed, Tag für Tag.",
        game_alt="Die Seite eines Spiels auf einem Handy: das Video oben, die Versionen darunter",
        game_cap="Ein Spiel und alle seine Versionen.",
        tv_t="Auf dem Fernseher installieren",
        tv1="Installiere auf dem Fernseher die App <b>Downloader</b> (von AFTVnews) aus dem Play Store.",
        tv2="Öffne Downloader, gib <code>ralenti.app</code> ins Adressfeld ein, dann <b>Go</b>.",
        tv3="Wähle auf dieser Seite <b>App herunterladen</b>.",
        tv4="Android fragt, ob Downloader Apps installieren darf. Erlaube es (Einstellungen → Apps → "
            "Sicherheit → Unbekannte Quellen → Downloader).",
        tv5="<b>Installieren</b>, dann <b>Öffnen</b>. Drei Fragen (Ligen, Länge, Sprache) und fertig.",
        tv_other_t="Auf dem Fernseher, andere Wege",
        tv_other1="<b>Vom Handy</b>: Lade die Datei aufs Handy und schick sie mit der App „Send Files to TV“ "
                  "an den Fernseher.",
        tv_other2="<b>Vom Computer</b>: Aktiviere ADB-Debugging auf dem Fernseher, dann "
                  "<code>adb connect IP_DES_FERNSEHERS</code> und <code>adb install ralenti.apk</code>.",
        ph_t="Auf dem Handy installieren",
        ph1="Öffne auf dem Handy <code>ralenti.app</code> im Browser und wähle <b>App herunterladen</b>.",
        ph2="Öffne die heruntergeladene Datei. Android fragt, ob der Browser Apps installieren darf: erlaube es.",
        ph3="<b>Installieren</b>, dann <b>Öffnen</b>. Dieselben drei Fragen, und fertig.",
        updates_t="Updates",
        updates="Ralenti aktualisiert sich aus der App. Wenn eine Version erscheint, zeigt sich oben auf dem "
                "Startbildschirm ein grüner Knopf (oder unter Einstellungen → Info). Android fragt nach einer "
                "Bestätigung, und deine Einstellungen bleiben. Beim ersten Mal musst du Ralenti erlauben, Apps "
                "zu installieren.",
        updates_old="Hast du eine Version älter als 0.5, installiere ein letztes Mal mit Downloader. Sie ersetzt "
                    "die alte und behält deine Einstellungen.",
        good_t="Gut zu wissen",
        good1="Lässt ein Kanal die Wiedergabe außerhalb von YouTube nicht zu, öffnet sich das Video in der "
              "YouTube-App (oder in SmartTube, wenn du es hast).",
        good2="Manche Highlights laufen nur in einigen Ländern. Der Bildschirm <b>VPN</b> der App erklärt, was "
              "zu tun ist, und vergleicht die Angebote.",
        good3="Ralenti gehört zu keiner Liga, keinem Verein, keinem Sender und auch nicht zu YouTube.",
        source="Quellcode",
        fonts="Schriften Big Shoulders und Barlow unter der SIL Open Font License",
        languages="Sprache",
        hero_web='Web-Version, ohne Installation',
        web_t='Auf einem Samsung- oder LG-Fernseher, einem iPhone, einem Computer',
        web='Ralenti gibt es auch als Web-Version, ohne etwas zu installieren. Auf einem Samsung- (Tizen) oder LG-Fernseher (webOS) öffne den Browser und gib <code>ralenti.app/tv</code> ein: Die Fernbedienung genügt. Auf iPhone oder iPad öffne dieselbe Adresse in Safari, dann <b>Teilen → Zum Home-Bildschirm</b>, um sie wie eine App zu nutzen.',
        web_note='Einige Kanäle erlauben ihre Videos nur auf YouTube: Die Web-Version bietet dann an, sie dort zu öffnen.',
        web_btn='ralenti.app/tv öffnen',
    ),
    "es": dict(
        title="Ralenti, los resúmenes de tus partidos en Android TV y móvil",
        description="Ralenti reúne los resúmenes que las ligas y las cadenas publican en YouTube, en tu tele y "
                    "tu móvil. Gratis, sin anuncios, código abierto.",
        h1="Los resúmenes de tus partidos, <em>en tu tele y tu móvil</em>",
        lead="Ralenti busca los resúmenes que las ligas y las cadenas suben a YouTube, de las competiciones que "
             "sigues. Sin recomendaciones, sin anuncios.",
        download="Descargar la app",
        platforms="Android TV, Google TV y móviles Android · archivo .apk",
        version="Versión {v} · Android TV, Google TV y móviles · {n} MB",
        shot_alt="El inicio de Ralenti en la tele: el último partido en grande y una fila por liga",
        leagues_t="Tus ligas",
        leagues="LaLiga, Premier League, Serie A, Bundesliga, Ligue 1, Champions League, NBA, EuroLeague… En el "
                "orden que elijas: una fila por liga en la tele, un filtro por liga en el móvil.",
        length_t="Tu duración",
        length="Un partido suele salir en varios formatos: los goles, el resumen, el partido condensado. Ralenti "
               "pone el que prefieres.",
        lang_t="Tu idioma",
        lang="Cada país tiene sus comentaristas. Ralenti destaca los de tu idioma y te ofrece las otras "
             "versiones si quieres.",
        versions_alt="Las versiones de un partido, de la mejor para ti a la menos adecuada",
        versions_cap="Todas las versiones de un partido, la mejor para ti primero.",
        player_alt="Los ajustes de reproducción: reproductor, definición, subtítulos",
        player_cap="Los vídeos se ven en la app, en 1080p, sin subtítulos salvo que los quieras.",
        phone_t="También en el móvil",
        phone="La misma app se instala en un móvil Android. El feed ordena los partidos por día, con un filtro "
              "por liga y por formato. En la página de un partido, el vídeo está arriba y las otras versiones "
              "debajo. Gira el móvil para verlo a pantalla completa.",
        feed_alt="El feed de Ralenti en un móvil, filtrado por la Premier League",
        feed_cap="El feed, día a día.",
        game_alt="La página de un partido en un móvil: el vídeo arriba, las versiones debajo",
        game_cap="Un partido y todas sus versiones.",
        tv_t="Instalar en la tele",
        tv1="En la tele, instala la app <b>Downloader</b> (de AFTVnews) desde Play Store.",
        tv2="Abre Downloader, escribe <code>ralenti.app</code> en el campo de dirección y pulsa <b>Go</b>.",
        tv3="En esta página, elige <b>Descargar la app</b>.",
        tv4="Android pide permitir que Downloader instale apps. Acepta (Ajustes → Aplicaciones → Seguridad → "
            "Fuentes desconocidas → Downloader).",
        tv5="<b>Instalar</b> y luego <b>Abrir</b>. Tres preguntas (ligas, duración, idioma) y listo.",
        tv_other_t="En la tele, de otra forma",
        tv_other1="<b>Desde un móvil</b>: descarga el archivo en el móvil y envíalo a la tele con la app "
                  "«Send Files to TV».",
        tv_other2="<b>Desde un ordenador</b>: activa la depuración ADB en la tele, luego "
                  "<code>adb connect IP_DE_LA_TELE</code> y <code>adb install ralenti.apk</code>.",
        ph_t="Instalar en un móvil",
        ph1="En el móvil, abre <code>ralenti.app</code> en el navegador y elige <b>Descargar la app</b>.",
        ph2="Abre el archivo descargado. Android pide permitir que el navegador instale apps: acepta.",
        ph3="<b>Instalar</b> y luego <b>Abrir</b>. Las mismas tres preguntas, y listo.",
        updates_t="Actualizaciones",
        updates="Ralenti se actualiza desde la app. Cuando sale una versión, aparece un botón verde arriba en el "
                "inicio (o en Ajustes → Acerca de). Android pide confirmar y tus ajustes se mantienen. La "
                "primera vez hay que permitir que Ralenti instale apps.",
        updates_old="Si tienes una versión anterior a la 0.5, instala una última vez con Downloader. Reemplaza "
                    "la antigua y conserva tus ajustes.",
        good_t="Conviene saber",
        good1="Si un canal no permite la reproducción fuera de YouTube, el vídeo se abre en la app de YouTube "
              "(o en SmartTube si lo tienes).",
        good2="Algunos resúmenes solo se ven en ciertos países. La pantalla <b>VPN</b> de la app explica qué "
              "hacer y compara las ofertas.",
        good3="Ralenti no está vinculado a ninguna liga, club ni cadena, ni a YouTube.",
        source="código fuente",
        fonts="fuentes Big Shoulders y Barlow bajo licencia SIL Open Font",
        languages="Idioma",
        hero_web='Versión web, sin instalar',
        web_t='En una tele Samsung o LG, un iPhone, un ordenador',
        web='Ralenti también tiene versión web, sin instalar nada. En una tele Samsung (Tizen) o LG (webOS), abre el navegador y escribe <code>ralenti.app/tv</code>: basta con el mando. En iPhone o iPad, abre la misma dirección en Safari y luego <b>Compartir → Añadir a pantalla de inicio</b> para tenerla como una app.',
        web_note='Algunos canales solo permiten sus vídeos en YouTube: la versión web te propone abrirlos allí.',
        web_btn='Abrir ralenti.app/tv',
    ),
    "it": dict(
        title="Ralenti, gli highlights delle tue partite su Android TV e smartphone",
        description="Ralenti raccoglie gli highlights che leghe ed emittenti pubblicano su YouTube, sulla tua "
                    "TV e sul tuo smartphone. Gratis, senza pubblicità, open source.",
        h1="Gli highlights delle tue partite, <em>sulla TV e sullo smartphone</em>",
        lead="Ralenti va a prendere gli highlights che leghe ed emittenti mettono su YouTube, per le "
             "competizioni che segui. Niente consigli, niente pubblicità.",
        download="Scarica l’app",
        platforms="Android TV, Google TV e smartphone Android · file .apk",
        version="Versione {v} · Android TV, Google TV e smartphone · {n} MB",
        shot_alt="La home di Ralenti sulla TV: l’ultima partita in grande, poi una riga per lega",
        leagues_t="Le tue leghe",
        leagues="Serie A, Premier League, LaLiga, Bundesliga, Ligue 1, Champions League, NBA, Sei Nazioni… "
                "Nell’ordine che scegli: una riga per lega sulla TV, un filtro per lega sullo smartphone.",
        length_t="La tua durata",
        length="Una partita esce spesso in più formati: i gol, la sintesi, la partita condensata. Ralenti fa "
               "partire quello che preferisci.",
        lang_t="La tua lingua",
        lang="Ogni paese ha i suoi telecronisti. Ralenti mette in evidenza quelli nella tua lingua e ti propone "
             "le altre versioni se vuoi.",
        versions_alt="Le versioni di una partita, dalla migliore per te alla meno adatta",
        versions_cap="Tutte le versioni di una partita, la migliore per te per prima.",
        player_alt="Le impostazioni di riproduzione: player, definizione, sottotitoli",
        player_cap="I video si guardano nell’app, in 1080p, senza sottotitoli a meno che tu non li voglia.",
        phone_t="Anche sullo smartphone",
        phone="La stessa app si installa su uno smartphone Android. Il feed ordina le partite per giorno, con un "
              "filtro per lega e per formato. Nella pagina di una partita, il video è in alto e le altre "
              "versioni sotto. Gira lo smartphone per vederlo a schermo intero.",
        feed_alt="Il feed di Ralenti su uno smartphone, filtrato sulla Premier League",
        feed_cap="Il feed, giorno per giorno.",
        game_alt="La pagina di una partita su uno smartphone: il video in alto, le versioni sotto",
        game_cap="Una partita e tutte le sue versioni.",
        tv_t="Installare sulla TV",
        tv1="Sulla TV, installa l’app <b>Downloader</b> (di AFTVnews) dal Play Store.",
        tv2="Apri Downloader, scrivi <code>ralenti.app</code> nel campo dell’indirizzo, poi <b>Go</b>.",
        tv3="In questa pagina, scegli <b>Scarica l’app</b>.",
        tv4="Android chiede di permettere a Downloader di installare app. Accetta (Impostazioni → App → "
            "Sicurezza → Origini sconosciute → Downloader).",
        tv5="<b>Installa</b>, poi <b>Apri</b>. Tre domande (leghe, durata, lingua) ed è pronto.",
        tv_other_t="Sulla TV, in altro modo",
        tv_other1="<b>Da uno smartphone</b>: scarica il file sullo smartphone, poi invialo alla TV con l’app "
                  "«Send Files to TV».",
        tv_other2="<b>Da un computer</b>: attiva il debug ADB sulla TV, poi "
                  "<code>adb connect IP_DELLA_TV</code> e <code>adb install ralenti.apk</code>.",
        ph_t="Installare su uno smartphone",
        ph1="Sullo smartphone, apri <code>ralenti.app</code> nel browser e scegli <b>Scarica l’app</b>.",
        ph2="Apri il file scaricato. Android chiede di permettere al browser di installare app: accetta.",
        ph3="<b>Installa</b>, poi <b>Apri</b>. Le stesse tre domande, ed è pronto.",
        updates_t="Aggiornamenti",
        updates="Ralenti si aggiorna dall’app. Quando esce una versione, compare un pulsante verde in alto nella "
                "home (o in Impostazioni → Info). Android chiede di confermare e le tue impostazioni restano. "
                "La prima volta bisogna permettere a Ralenti di installare app.",
        updates_old="Se hai una versione precedente alla 0.5, reinstalla un’ultima volta con Downloader. "
                    "Sostituisce la vecchia e mantiene le tue impostazioni.",
        good_t="Buono a sapersi",
        good1="Se un canale non consente la riproduzione fuori da YouTube, il video si apre nell’app YouTube (o "
              "in SmartTube se ce l’hai).",
        good2="Alcuni highlights si vedono solo in pochi paesi. La schermata <b>VPN</b> dell’app spiega cosa "
              "fare e confronta le offerte.",
        good3="Ralenti non è legato ad alcuna lega, club o emittente, né a YouTube.",
        source="codice sorgente",
        fonts="font Big Shoulders e Barlow con licenza SIL Open Font",
        languages="Lingua",
        hero_web='Versione web, senza installare',
        web_t='Su una TV Samsung o LG, un iPhone, un computer',
        web='Ralenti esiste anche in versione web, senza installare nulla. Su una TV Samsung (Tizen) o LG (webOS), apri il browser e scrivi <code>ralenti.app/tv</code>: basta il telecomando. Su iPhone o iPad, apri lo stesso indirizzo in Safari, poi <b>Condividi → Aggiungi alla schermata Home</b> per averla come un’app.',
        web_note='Alcuni canali consentono i loro video solo su YouTube: la versione web propone allora di aprirli lì.',
        web_btn='Apri ralenti.app/tv',
    ),
}

PAGE = Template("""<!DOCTYPE html>
<html lang="$code">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title</title>
<meta name="description" content="$description">
<meta name="theme-color" content="#0A1610">
<link rel="canonical" href="https://ralenti.app/$self">
$alternates
<link rel="icon" href="${up}assets/icon.svg" type="image/svg+xml">
$redirect<style>
  @font-face { font-family: "Big Shoulders"; src: url(${up}assets/big_shoulders_extrabold.ttf) format("truetype"); font-weight: 800; font-display: swap; }
  @font-face { font-family: "Barlow"; src: url(${up}assets/barlow_regular.ttf) format("truetype"); font-weight: 400; font-display: swap; }
  @font-face { font-family: "Barlow"; src: url(${up}assets/barlow_semibold.ttf) format("truetype"); font-weight: 600; font-display: swap; }
  :root {
    color-scheme: dark;
    --bg: #0A1610; --panel: #15221B; --panel2: #1C2C23; --line: #26362D; --muted: #A7B3AC; --accent: #B6F000; --on-accent: #0A1610;
    /* Fluid sizes: one scale from a 320 px phone to a 1440 px screen, no jumps between breakpoints. */
    --gutter: clamp(1.1rem, .6rem + 2.5vw, 2.5rem);
    --space: clamp(2.8rem, 1.8rem + 5vw, 5.5rem);
    --radius: clamp(12px, .5rem + .6vw, 18px);
    --text: clamp(1rem, .94rem + .3vw, 1.125rem);
    --h1: clamp(2.6rem, 1.4rem + 5.4vw, 5rem);
    --h2: clamp(1.8rem, 1.3rem + 2.2vw, 2.7rem);
  }
  *, *::before, *::after { box-sizing: border-box; }
  html { background: var(--bg); -webkit-text-size-adjust: 100%; text-size-adjust: 100%; scroll-padding-top: 5rem; }
  @media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }
  body { margin: 0; color: #fff; font: 400 var(--text)/1.6 Barlow, system-ui, sans-serif; -webkit-font-smoothing: antialiased; }
  img { max-width: 100%; height: auto; display: block; }
  .wrap { max-width: 74rem; margin: 0 auto; padding-left: max(var(--gutter), env(safe-area-inset-left)); padding-right: max(var(--gutter), env(safe-area-inset-right)); }
  h1, h2, h3 { font-family: "Big Shoulders", Impact, sans-serif; font-weight: 800; text-transform: uppercase; letter-spacing: .01em; line-height: 1; margin: 0; text-wrap: balance; }
  h2 { font-size: var(--h2); margin: 0 0 1.2rem; }
  h3 { font-size: 1.35rem; margin-bottom: .4rem; }
  p { margin: 0 0 1rem; }
  p, li { text-wrap: pretty; }
  .measure { max-width: 46rem; }
  a { color: var(--accent); text-underline-offset: .18em; }
  .muted { color: var(--muted); }
  code { background: var(--panel); border: 1px solid var(--line); padding: .05rem .4rem; border-radius: 6px; font-size: .9em; overflow-wrap: anywhere; }
  :focus { outline: none; }
  :focus-visible { outline: 3px solid var(--accent); outline-offset: 3px; border-radius: 6px; }

  /* Header: stays on top, translucent where the browser can blur behind it. */
  .top { position: sticky; top: 0; z-index: 10; background: rgba(10, 22, 16, .94); border-bottom: 1px solid transparent; padding-top: env(safe-area-inset-top); }
  @supports ((-webkit-backdrop-filter: blur(1px)) or (backdrop-filter: blur(1px))) {
    .top { background: rgba(10, 22, 16, .72); -webkit-backdrop-filter: blur(16px) saturate(1.4); backdrop-filter: blur(16px) saturate(1.4); }
  }
  .top .wrap { display: flex; align-items: center; justify-content: space-between; gap: .6rem 1rem; flex-wrap: wrap; min-height: 4.2rem; padding-top: .55rem; padding-bottom: .55rem; }
  .brand { display: flex; align-items: center; gap: .7rem; color: #fff; text-decoration: none; }
  .brand img { height: clamp(1.8rem, 1.4rem + 1.2vw, 2.4rem); width: auto; }
  .brand span { font-family: "Big Shoulders", Impact, sans-serif; font-weight: 800; font-size: clamp(1.7rem, 1.3rem + 1.4vw, 2.2rem); text-transform: uppercase; line-height: 1; }
  nav.langs { display: flex; gap: .15rem; }
  nav.langs a { color: var(--muted); text-decoration: none; font-weight: 600; font-size: .9rem; padding: .35rem .55rem; border-radius: 999px; min-width: 2.4rem; text-align: center; }
  nav.langs a[aria-current] { color: var(--on-accent); background: var(--accent); }

  /* Buttons: at least 44 px high, side by side when they fit. */
  .actions { display: flex; flex-wrap: wrap; gap: .7rem; margin-top: 1.6rem; }
  .btn { display: inline-flex; align-items: center; justify-content: center; gap: .5rem; min-height: 3.2rem; background: var(--accent); color: var(--on-accent); font-weight: 600; font-size: 1.1rem; padding: .7rem 1.5rem; border-radius: 999px; text-decoration: none; transition: background-color .15s, transform .15s; }
  .btn.ghost { background: var(--panel); color: #fff; border: 1px solid var(--line); }
  .btn:active { transform: scale(.98); }
  @media (hover: hover) {
    nav.langs a:not([aria-current]):hover { color: #fff; background: var(--panel); }
    .btn:hover { background: #fff; color: var(--on-accent); }
  }
  @media (max-width: 30rem) { .actions .btn { flex: 1 1 100%; } }
  .version { display: block; font-size: .9rem; color: var(--muted); margin-top: .8rem; }

  .shot { width: 100%; height: auto; border-radius: var(--radius); border: 1px solid var(--line); display: block; box-shadow: 0 30px 80px rgba(0,0,0,.45); background: var(--panel); }

  /* Two columns from tablets in landscape up; one below. */
  .split { display: grid; grid-template-columns: minmax(0, 1fr); gap: clamp(2rem, 1rem + 3vw, 3.5rem); align-items: center; }
  @media (min-width: 60rem) {
    .split { grid-template-columns: minmax(0, 1fr) minmax(0, 1.25fr); }
    .split.flip > :first-child { order: 2; }
  }
  .hero { padding: clamp(2rem, 1rem + 4vw, 4.5rem) 0 var(--space); }
  .hero h1 { font-size: var(--h1); }
  .hero h1 em { font-style: normal; color: var(--accent); }
  .hero .lead { font-size: clamp(1.08rem, 1rem + .4vw, 1.25rem); color: var(--muted); margin-top: 1.2rem; max-width: 32rem; }

  section { padding: var(--space) 0; border-top: 1px solid var(--line); }
  /* Grids that pick their own number of columns from the room they have. */
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr)); gap: clamp(.8rem, .5rem + 1vw, 1.2rem); }
  .card { background: var(--panel); border-radius: var(--radius); padding: 1.4rem 1.4rem .6rem; }
  .card p { color: var(--muted); font-size: 1rem; }
  .pair { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 22rem), 1fr)); gap: clamp(.8rem, .5rem + 1vw, 1.2rem); margin-top: 2rem; }
  figure { margin: 0; }
  figcaption { color: var(--muted); font-size: .95rem; margin-top: .6rem; }
  .split > div > p { color: var(--muted); max-width: 32rem; }
  .phones { display: grid; grid-template-columns: 1fr 1fr; gap: clamp(.7rem, .4rem + 1vw, 1.2rem); max-width: 34rem; margin: 0 auto; width: 100%; }
  .phones .shot { border-radius: calc(var(--radius) + 8px); }
  .web .shot { aspect-ratio: 16 / 10; object-fit: cover; object-position: top; }

  ol.steps { list-style: none; counter-reset: s; padding: 0; margin: 0; max-width: 46rem; }
  ol.steps li { counter-increment: s; position: relative; padding: 0 0 1.1rem 3.2rem; min-height: 2.6rem; }
  ol.steps li::before { content: counter(s); position: absolute; left: 0; top: -.1rem; width: 2.1rem; height: 2.1rem; border-radius: 50%; background: var(--accent); color: var(--on-accent); font: 800 1.15rem/2.1rem "Big Shoulders", Impact, sans-serif; text-align: center; }
  ul.plain { padding-left: 1.2rem; max-width: 46rem; } ul.plain li { margin: .45rem 0; }
  .twocol { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 24rem), 1fr)); gap: 0 clamp(2rem, 1rem + 3vw, 4rem); }
  footer { border-top: 1px solid var(--line); padding: 2rem 0 calc(3rem + env(safe-area-inset-bottom)); color: var(--muted); font-size: .9rem; }

  @media (prefers-reduced-motion: reduce) { *, *::before, *::after { transition: none !important; animation: none !important; } }
</style>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="./"><img src="${up}assets/logo.svg" alt="" width="96" height="32"><span>Ralenti</span></a>
    <nav class="langs" aria-label="$languages">$switcher</nav>
  </div>
</header>

<main class="wrap">
  <div class="hero split">
    <div>
      <h1>$h1</h1>
      <p class="lead">$lead</p>
      <div class="actions">
        <a class="btn" href="${up}ralenti.apk">$download</a>
        <a class="btn ghost" href="${up}tv/">$hero_web</a>
      </div>
      <span class="version" id="version">$platforms</span>
    </div>
    <img class="shot" src="${up}assets/accueil.jpg" alt="$shot_alt" width="1440" height="810" fetchpriority="high">
  </div>

  <section>
    <div class="cards">
      <div class="card"><h3>$leagues_t</h3><p>$leagues</p></div>
      <div class="card"><h3>$length_t</h3><p>$length</p></div>
      <div class="card"><h3>$lang_t</h3><p>$lang</p></div>
    </div>
    <div class="pair">
      <figure><img class="shot" src="${up}assets/versions.jpg" alt="$versions_alt" loading="lazy" width="1440" height="810"><figcaption>$versions_cap</figcaption></figure>
      <figure><img class="shot" src="${up}assets/reglages.jpg" alt="$player_alt" loading="lazy" width="1440" height="810"><figcaption>$player_cap</figcaption></figure>
    </div>
  </section>

  <section class="split">
    <div>
      <h2>$phone_t</h2>
      <p>$phone</p>
    </div>
    <div class="phones">
      <figure><img class="shot" src="${up}assets/tel_fil.jpg" alt="$feed_alt" loading="lazy" width="540" height="1105"><figcaption>$feed_cap</figcaption></figure>
      <figure><img class="shot" src="${up}assets/tel_match.jpg" alt="$game_alt" loading="lazy" width="540" height="1105"><figcaption>$game_cap</figcaption></figure>
    </div>
  </section>

  <section class="split flip web" id="web">
    <div>
      <h2>$web_t</h2>
      <p>$web</p>
      <p class="muted">$web_note</p>
      <div class="actions"><a class="btn" href="${up}tv/">$web_btn</a></div>
    </div>
    <a href="${up}tv/" tabindex="-1"><img class="shot" src="${up}assets/web.jpg" alt="" loading="lazy" width="1440" height="900"></a>
  </section>

  <section id="installer">
    <div class="twocol">
      <div>
        <h2>$tv_t</h2>
        <ol class="steps">
          <li>$tv1</li>
          <li>$tv2</li>
          <li>$tv3</li>
          <li>$tv4</li>
          <li>$tv5</li>
        </ol>
        <h3 style="margin-top:1.6rem">$tv_other_t</h3>
        <ul class="plain">
          <li>$tv_other1</li>
          <li>$tv_other2</li>
        </ul>
      </div>
      <div id="telephone">
        <h2>$ph_t</h2>
        <ol class="steps">
          <li>$ph1</li>
          <li>$ph2</li>
          <li>$ph3</li>
        </ol>
      </div>
    </div>
  </section>

  <section>
    <h2>$updates_t</h2>
    <p class="measure">$updates</p>
    <p class="muted measure">$updates_old</p>
  </section>

  <section>
    <h2>$good_t</h2>
    <ul class="plain">
      <li>$good1</li>
      <li>$good2</li>
      <li>$good3</li>
    </ul>
  </section>
</main>

<footer>
  <div class="wrap">Ralenti · <a href="${up}tv/">ralenti.app/tv</a> · <a href="https://github.com/atchoupitchou/ralenti">$source</a> · $fonts</div>
</footer>
<script>
  // A language picked in the header is kept for the next visit to the root.
  document.querySelectorAll("nav.langs a").forEach(a => a.addEventListener("click", () => {
    try { localStorage.setItem("lang", a.hreflang); } catch (e) {}
  }));
  // The version on offer, from the file the app itself checks.
  fetch("${up}version.json", {cache: "no-store"}).then(r => r.ok ? r.json() : null).then(v => {
    if (v && v.version) document.getElementById("version").textContent =
      $version_js.replace("{v}", v.version).replace("{n}", Math.round(v.size / 1e6));
  }).catch(() => {});
</script>
</body>
</html>
""")

# Only on the root: a first visit from a browser in another language goes to its page.
REDIRECT = Template("""<script>
  (function () {
    var pages = $pages, pick;
    try { pick = localStorage.getItem("lang"); } catch (e) {}
    if (!pick) {
      var wanted = (navigator.languages || [navigator.language || ""]).map(function (l) { return l.slice(0, 2).toLowerCase(); });
      pick = wanted.filter(function (l) { return l in pages; })[0] || "en";
    }
    if (pick !== "$root" && pick in pages) location.replace(pages[pick] + location.hash);
  })();
</script>
""")


def build() -> list[Path]:
    import json

    alternates = "\n".join(
        [f'<link rel="alternate" hreflang="{l}" href="https://ralenti.app/{path(l)}">' for l in LANGS]
        + ['<link rel="alternate" hreflang="x-default" href="https://ralenti.app/en/">'])
    written = []
    for lang in LANGS:
        up = "" if lang == ROOT_LANG else "../"
        switcher = "".join(
            f'<a href="{up}{path(l)}" hreflang="{l}" lang="{l}"' + (' aria-current="page"' if l == lang else "")
            + f">{l.upper()}</a>" for l in LANGS)
        redirect = REDIRECT.substitute(
            pages=json.dumps({l: path(l) or "./" for l in LANGS}), root=ROOT_LANG) if lang == ROOT_LANG else ""
        strings = dict(T[lang])
        html = PAGE.substitute(
            strings, code=lang, self=path(lang), up=up, alternates=alternates, switcher=switcher,
            redirect=redirect, version_js=json.dumps(strings["version"], ensure_ascii=False))
        out = OUT / path(lang) / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        written.append(out)
    return written


if __name__ == "__main__":
    assert all(T[l].keys() == T[ROOT_LANG].keys() for l in LANGS), "a language misses a string"
    for p in build():
        print(p.relative_to(OUT.parent.parent))
