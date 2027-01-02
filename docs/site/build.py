"""Builds the ralenti.app install site in every language the app speaks.

French lives at the root (the address people type in Downloader), the others under /en/, /de/,
/es/, /it/, /pt/, /pt-br/, /nl/, /tr/, /el/, /ja/, /th/, /vi/. On a first visit to the root, a browser in another language is offered its own page
(English when we don't speak it) without being moved, so search engines index the French page;
a language picked on the site is remembered and honoured at once.

    python3 docs/site/build.py     # writes docs/install/index.html, docs/install/<lang>/index.html,
                                   # docs/install/sitemap.xml and docs/install/robots.txt
"""
import os
from pathlib import Path
from string import Template

OUT = Path(__file__).resolve().parent.parent / "install"
LIVE = ["fr", "en", "de", "es", "it", "pt", "pt-BR", "nl", "tr", "el", "ja", "th", "vi", "ar", "zh-Hant", "id"]
# Written and wired, not online: built only with RALENTI_PENDING=1 in the environment (the site has no test channel;
# build.py, legal.py, foot_pages.py and vpn.py all read LANGS from here). To put one online: move it to LIVE and
# take it out of sitebar.PENDING. Traditional Chinese went online on 21 Dec 2026 (the user: « Oui, tout, VPN chinois »).
# Indonesian went online on 26 Dec 2026 (the user, 26 Dec 2026: « site web, /match, /web et /tv en indonésien aujourd'hui »).
PENDING = []
LANGS = LIVE + (PENDING if os.environ.get("RALENTI_PENDING") else [])
# Without VPN pages of their own: their links lead to another language's (sitebar.VPN_FROM).
NO_VPN = {"id"}  # Indonesian reads the English ones (scope, 24 Dec 2026); Traditional Chinese has its own (vpn_zh_hant.py)
# hreflang: Traditional Chinese answers for Taiwan and Hong Kong too.
HREFLANG = {"zh-Hant": ["zh-Hant", "zh-TW", "zh-HK"]}


def hreflangs(lang: str) -> list:
    return HREFLANG.get(lang, [lang])
ROOT_LANG = "fr"


def path(lang: str) -> str:
    """Where the page of [lang] is served, from the site's root."""
    return "" if lang == ROOT_LANG else f"{lang.lower()}/"


T: dict[str, dict[str, str]] = {
    "fr": dict(
        title="Ralenti, tous les résumés de tes matchs au même endroit",
        description="Ralenti rassemble les résumés que les ligues et les diffuseurs publient sur YouTube, sur"
                    " Android TV, téléphone, TV Samsung ou LG, iPhone et ordinateur. Gratuit, sans pub, sans "
                    "compte.",
        lang="Ralenti parle celle de ta TV et met en premier les résumés dans cette langue. Les deux se changent dans les Réglages.",
        languages="Langue",
        h1="Tous les résumés de tes matchs, <em>au même endroit</em>",
        lead="Plus besoin de chercher chaîne par chaîne. Ralenti rassemble les résumés que les ligues et les "
             "diffuseurs publient sur YouTube, pour les compétitions que tu suis. Gratuit, sans pub, sans "
             "compte.",
        download="Télécharger l’appli",
        how="Comment l’installer",
        get_atv="Pour Android TV et Google TV. S’installe depuis la télé en quelques minutes.",
        get_phone="Pour les téléphones Android. S’installe en une minute.",
        open="Regarder",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Rien à installer : Ralenti s’ouvre dans le navigateur de la télé. Ajoute-le aux favoris pour le"
               " retrouver.",
        get_ios="Rien à installer : ouvre Ralenti dans Safari, puis <b>Partager → Sur l’écran d’accueil</b>.",
        open_web="Regarder dans le navigateur",
        or_web="ou regarder dans le navigateur",
        install_tv="Installer sur ma télé",
        get_desk="Pour ta télé : tape <code>ralenti.app/tv</code> dans son navigateur (Samsung, LG), ou "
                 "installe l’appli sur Android TV.",
        other="Un autre appareil ?",
        open_src="Open source, sous <L>licence MIT</L>, à lire sur <G>GitHub</G>",
        shot_alt="L’accueil de Ralenti sur la TV : le dernier match en grand, puis une rangée par ligue",
        leagues="Choisis tes compétitions et leur ordre : sur la télé, une rangée sur l’accueil pour celles qui ont joué cette semaine ; sur le téléphone, un filtre par compétition.",
        leagues_t="Tes ligues",
        length="Ralenti voit d’où tu regardes. « Mon pays » montre ce qui passe chez toi, « Partout » ajoute le reste, avec un cadenas.",
        length_t="Ton pays",
        lang_t="Ta langue",
        version="Version {v} · {n} Mo",
        versions_alt="Les versions d’un match, de la meilleure pour toi à la moins adaptée",
        versions_cap="Toutes les versions d’un match, la meilleure pour toi en premier.",
        player_alt="Les réglages de lecture : lecteur, définition, sous-titres",
        player_cap="La lecture se fait dans l’appli quand la chaîne le permet, sinon dans YouTube. Tu choisis la définition, et tu peux masquer les scores.",
        cov="Football, basket, rugby et MMA : plus de {n} compétitions, et ça continue. À la première ouverture, Ralenti garde celles de ton pays ; tu ajoutes les autres dans les Réglages.",
        cov_t="Les compétitions",
        phone="La même appli s’installe sur un téléphone Android. Le fil range les matchs par jour, avec un "
              "filtre par ligue et par format. Sur la page d’un match, la vidéo est en haut et les autres "
              "versions en dessous. Tourne le téléphone pour la voir en plein écran.",
        phone_t="Aussi sur téléphone",
        feed_alt="Le fil de Ralenti sur un téléphone",
        feed_cap="Le fil, jour par jour.",
        game_alt="La page d’un match sur un téléphone : la vidéo en haut, les versions en dessous",
        game_cap="Un match et toutes ses versions.",
        web='Sur une télé Samsung ou LG, ouvre le navigateur et tape <code>ralenti.app/tv</code> : Ralenti s’ouvre, à la télécommande. Sur un iPhone, un téléphone ou un ordinateur, c’est <code>ralenti.app/web</code>.',
        web_t="La version web, sans rien installer",
        web_btn="Ouvrir ralenti.app/web",
        inst_t="Installer Ralenti",
        inst_lead="Choisis ton appareil, les étapes suivent.",
        tv_t="Sur Android TV ou Google TV",
        tv1="Sur la TV, installe l’appli <b>Downloader</b> (par AFTVnews) depuis le Play Store (sur Fire TV : l’Amazon Appstore).",
        tv1_fire='Sur la Fire TV, installe l’appli <b>Downloader</b> (par AFTVnews) depuis l’Amazon Appstore : cherche « Downloader ».',
        tv4_fire='Fire TV demande si Downloader peut installer des applis. C’est normal pour une appli hors de l’Appstore : accepte (Paramètres → Ma Fire TV → Options pour les développeurs → Installer des applis inconnues → Downloader).',
        tv2="Ouvre Downloader, tape <code>ralenti.app</code> dans le champ d’adresse, puis <b>Go</b>.",
        tv3="Sur cette page, choisis <b>Télécharger l’appli</b>.",
        tv4="Android demande si Downloader peut installer des applis. C’est normal pour une appli hors du Play "
            "Store : accepte (Paramètres → Applis → Sécurité → Sources inconnues → Downloader).",
        tv5="<b>Installer</b>, puis <b>Ouvrir</b>. C’est prêt tout de suite : tes ligues sont choisies d’après ton pays, et Ralenti parle ta langue. Tu changes tout quand tu veux.",
        tv_other_t="Sur la TV, autrement",
        tv_other1="<b>Depuis un téléphone</b> : télécharge le fichier sur le téléphone, puis envoie-le à la TV "
                  "avec l’appli « Send Files to TV ».",
        tv_other2="<b>Depuis un ordinateur</b> : active le débogage ADB sur la TV, puis <code>adb connect "
                  "IP_DE_LA_TV</code> et <code>adb install ralenti.apk</code>.",
        st_t="Sur une TV Samsung ou LG",
        st1="Ouvre le navigateur de la télé : <b>Internet</b> sur Samsung, <b>Navigateur Web</b> sur LG.",
        st2="Dans la barre d’adresse, tape <code>ralenti.app/tv</code> avec la télécommande.",
        st3="Ajoute la page aux favoris du navigateur. La prochaine fois, Ralenti est à deux clics.",
        st4="C’est prêt tout de suite : tes ligues sont choisies d’après ton pays, et Ralenti parle ta langue. Tu changes tout quand tu veux.",
        ios_t="Sur iPhone ou iPad",
        io1="Ouvre <code>ralenti.app/web</code> dans Safari.",
        io2="Touche <b>Partager</b>, puis <b>Sur l’écran d’accueil</b>.",
        io3="Ouvre Ralenti depuis sa nouvelle icône : il s’affiche en plein écran, comme une appli.",
        ph_t="Sur un téléphone Android",
        ph1="Sur le téléphone, ouvre <code>ralenti.app</code> dans le navigateur et choisis <b>Télécharger "
            "l’appli</b>.",
        ph2="Ouvre le fichier téléchargé. Android demande d’autoriser le navigateur à installer des applis : "
            "accepte.",
        ph3="<b>Installer</b>, puis <b>Ouvrir</b>. C’est prêt tout de suite.",
        desk_t="Sur un ordinateur",
        dk1="Ouvre <code>ralenti.app/web</code> dans ton navigateur. Rien à installer.",
        dk2="Pour regarder sur la télé, choisis plutôt ta télé dans la liste ci-dessus.",
        updates="Ralenti se met à jour depuis l’appli. Quand une version sort, un bouton vert apparaît en haut "
                "de l’accueil (ou dans Réglages → À propos). Android demande de confirmer, et tes réglages "
                "restent. La première fois, il faut autoriser Ralenti à installer des applis.",
        updates_t="Mises à jour",
        lim_t="Bon à savoir avant de commencer",
        lim1="Ralenti n’envoie pas de notifications : tu l’ouvres quand tu veux voir les résumés du jour.",
        lim2="Quelques résumés s’ouvrent dans YouTube, à la demande de leur chaîne : dans l’appli YouTube (ou SmartTube si tu l’as) ; la version web propose de les ouvrir là-bas.",
        lim3="Certains résumés ne passent que dans quelques pays. Ralenti te montre d’abord ceux que tu peux "
             "regarder.",
        vpn_t="Et le VPN, à quoi ça sert ?",
        vpn1="Pour la plupart des matchs, tu n’en as pas besoin. Mais certaines chaînes réservent leurs résumés"
             " à quelques pays : depuis la France, la vidéo d’une chaîne américaine peut être bloquée.",
        vpn2="Dans ce cas, Ralenti passe à une autre version du même match s’il y en a une. Sinon, un VPN fait "
             "passer ta connexion par un autre pays, et la vidéo s’ouvre comme si tu y étais.",
        vpn3='L’écran <b>VPN</b> de l’appli compare quelques offres et renvoie vers leurs sites officiels. Aujourd’hui, aucun lien n’est affilié : Ralenti ne touche rien. Si cela change, l’écran l’indiquera sur chaque offre concernée.',
        who_t="Qui est derrière Ralenti",
        who_lead='Un petit projet indépendant, gratuit et sans pub. Ralenti ne te demande rien, et tout son code est public : tu peux vérifier chacune de ces promesses.',
        who_code='Lire le code sur GitHub',
        who_p1_t='Indépendant',
        who_p1='Aucun lien avec une ligue, un club, un diffuseur ou YouTube. Personne ne paie pour passer en premier.',
        who_p2_t='Rien sur toi',
        who_p2='Ni compte, ni email, ni numéro. Tes réglages restent sur ton appareil.',
        who_p3_t='Ton pays, et c’est tout',
        who_p3='La version web demande seulement le pays de ta connexion, pour savoir quels résumés passent chez toi.',
        who_p4_t='Direct depuis YouTube',
        who_p4='Ralenti ne copie aucune vidéo : il lance celles que les ligues et les diffuseurs publient sur YouTube, avec les règles de YouTube.',
        beta='Bêta',
        who_ask_t='Une question, un bug, une idée ?',
        who_ask='Écris-nous sur GitHub. Questions et réponses y restent publiques, pour servir à tout le monde.',
        who_ask_btn='Poser ta question',
        source="code source",
        fonts="polices Big Shoulders et Barlow sous licence SIL Open Font",
        news='Nouveautés',
        dev_atv="Android TV, Google TV",
        dev_desk="Ordinateur",
        dev_ios="iPhone, iPad",
        dev_phone="Téléphone Android",
        dev_tv="TV Samsung ou LG",
        sport_basketball="Basket",
        sport_football="Football",
        sport_rugby="Rugby",
        sport_mma="MMA",
        sport_tennis="Tennis",
    ),
    "en": dict(
        title="Ralenti, all your games’ highlights in one place",
        description="Ralenti gathers the highlights that leagues and broadcasters post on YouTube, on Android"
                    " TV, phones, Samsung or LG TVs, iPhone and computers. Free, no ads, no account.",
        lang="Ralenti speaks your TV’s language and puts highlights in it first. You can change both in Settings.",
        languages="Language",
        h1="All your games’ highlights, <em>in one place</em>",
        lead="No more searching channel by channel. Ralenti gathers the highlights that leagues and "
             "broadcasters post on YouTube, for the competitions you follow. Free, no ads, no account.",
        download="Download the app",
        how="How to install it",
        get_atv="For Android TV and Google TV. Installs from the TV in a few minutes.",
        get_phone="For Android phones. Installs in a minute.",
        open="Watch",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Nothing to install: Ralenti opens in the TV’s browser. Bookmark it to find it again.",
        get_ios="Nothing to install: open Ralenti in Safari, then <b>Share → Add to Home Screen</b>.",
        open_web="Watch in the browser",
        or_web="or watch in the browser",
        install_tv="Install on my TV",
        get_desk="For your TV: type <code>ralenti.app/tv</code> in its browser (Samsung, LG), or install the "
                 "app on Android TV.",
        other="Another device?",
        open_src="Open source under the <L>MIT license</L>, on <G>GitHub</G>",
        shot_alt="Ralenti’s home screen on a TV: the latest game in large, then one row per league",
        leagues="Pick your competitions and their order: on the TV, a row on the home screen for those that played this week; on the phone, one filter per competition.",
        leagues_t="Your leagues",
        length="Ralenti sees where you watch from. “My country” shows what plays where you are, “Everywhere” adds the rest, with a lock.",
        length_t="Your country",
        lang_t="Your language",
        version="Version {v} · {n} MB",
        versions_alt="The versions of a game, from the best for you to the least suited",
        versions_cap="Every version of a game, the best for you first.",
        player_alt="Playback settings: player, definition, subtitles",
        player_cap="Videos play in the app when the channel allows it, otherwise in YouTube. You choose the resolution, and you can hide the scores.",
        cov="Football, basketball, rugby and MMA: {n}+ competitions (and counting). The first time you open it, Ralenti keeps your country’s; you add the others in Settings.",
        cov_t="The competitions",
        phone="The same app installs on an Android phone. The feed sorts games by day, with a filter per league"
              " and per format. On a game’s page, the video is on top and the other versions below. Turn the "
              "phone sideways to watch full screen.",
        phone_t="On your phone too",
        feed_alt="Ralenti’s feed on a phone",
        feed_cap="The feed, day by day.",
        game_alt="A game’s page on a phone: the video on top, the versions below",
        game_cap="A game and all its versions.",
        web='On a Samsung or LG TV, open the browser and type <code>ralenti.app/tv</code>: Ralenti opens, with the remote. On an iPhone, a phone or a computer, it’s <code>ralenti.app/web</code>.',
        web_t="The web version, nothing to install",
        web_btn="Open ralenti.app/web",
        inst_t="Install Ralenti",
        inst_lead="Pick your device, the steps follow.",
        tv_t="On Android TV or Google TV",
        tv1="On the TV, install the <b>Downloader</b> app (by AFTVnews) from the Play Store (on Fire TV: the Amazon Appstore).",
        tv1_fire='On the Fire TV, install the <b>Downloader</b> app (by AFTVnews) from the Amazon Appstore: search for “Downloader”.',
        tv4_fire='Fire TV asks whether Downloader may install apps. That’s normal for an app outside the Appstore: accept (Settings → My Fire TV → Developer options → Install unknown apps → Downloader).',
        tv2="Open Downloader, type <code>ralenti.app</code> in the address field, then <b>Go</b>.",
        tv3="On this page, choose <b>Download the app</b>.",
        tv4="Android asks whether Downloader may install apps. That’s normal for an app outside the Play Store:"
            " accept (Settings → Apps → Security → Unknown sources → Downloader).",
        tv5="<b>Install</b>, then <b>Open</b>. You’re set right away: your leagues are picked from your country, and Ralenti speaks your language. Change anything whenever you like.",
        tv_other_t="On the TV, other ways",
        tv_other1="<b>From a phone</b>: download the file on the phone, then send it to the TV with the “Send "
                  "Files to TV” app.",
        tv_other2="<b>From a computer</b>: turn on ADB debugging on the TV, then <code>adb connect TV_IP</code>"
                  " and <code>adb install ralenti.apk</code>.",
        st_t="On a Samsung or LG TV",
        st1="Open the TV’s browser: <b>Internet</b> on Samsung, <b>Web Browser</b> on LG.",
        st2="In the address bar, type <code>ralenti.app/tv</code> with the remote.",
        st3="Add the page to the browser’s bookmarks. Next time, Ralenti is two clicks away.",
        st4="You’re set right away: your leagues are picked from your country, and Ralenti speaks your language. Change anything whenever you like.",
        ios_t="On iPhone or iPad",
        io1="Open <code>ralenti.app/web</code> in Safari.",
        io2="Tap <b>Share</b>, then <b>Add to Home Screen</b>.",
        io3="Open Ralenti from its new icon: it shows full screen, like an app.",
        ph_t="On an Android phone",
        ph1="On the phone, open <code>ralenti.app</code> in the browser and choose <b>Download the app</b>.",
        ph2="Open the downloaded file. Android asks you to let the browser install apps: accept.",
        ph3="<b>Install</b>, then <b>Open</b>. You’re set right away.",
        desk_t="On a computer",
        dk1="Open <code>ralenti.app/web</code> in your browser. Nothing to install.",
        dk2="To watch on the TV, pick your TV in the list above instead.",
        updates="Ralenti updates itself from the app. When a version comes out, a green button shows at the top"
                " of the home screen (or in Settings → About). Android asks you to confirm, and your settings "
                "stay. The first time, you need to let Ralenti install apps.",
        updates_t="Updates",
        lim_t="Good to know before you start",
        lim1="Ralenti sends no notifications: you open it when you want to see the day’s highlights.",
        lim2="A few highlights open in YouTube, at their channel’s request: in the YouTube app (or SmartTube if you have it); the web version offers to open them there.",
        lim3="Some highlights only play in a few countries. Ralenti shows you the ones you can watch first.",
        vpn_t="And what is a VPN for?",
        vpn1="For most games, you don’t need one. But some channels keep their highlights to a few countries: "
             "from France, a video from an American channel may be blocked.",
        vpn2="When that happens, Ralenti moves to another version of the same game if there is one. If not, a "
             "VPN routes your connection through another country, and the video opens as if you were there.",
        vpn3='The app’s <b>VPN</b> screen compares a few offers and links to their official sites. Today none of these links is an affiliate link: Ralenti earns nothing. If that changes, the screen will say so on each offer concerned.',
        who_t="Who is behind Ralenti",
        who_lead='A small independent project, free and ad-free. Ralenti asks nothing of you, and all its code is public: you can check every one of these promises.',
        who_code='Read the code on GitHub',
        who_p1_t='Independent',
        who_p1='No ties to any league, club, broadcaster or YouTube. Nobody pays to be shown first.',
        who_p2_t='Nothing about you',
        who_p2='No account, no email, no phone number. Your settings stay on your device.',
        who_p3_t='Your country, nothing more',
        who_p3='The web version only asks which country your connection is in, to know which highlights play there.',
        who_p4_t='Straight from YouTube',
        who_p4='Ralenti copies no video: it plays the ones leagues and broadcasters post on YouTube, under YouTube’s rules.',
        beta='Beta',
        who_ask_t='A question, a bug, an idea?',
        who_ask='Write to us on GitHub. Questions and answers stay public, so they help everyone.',
        who_ask_btn='Ask your question',
        source="source code",
        fonts="Big Shoulders and Barlow fonts under the SIL Open Font License",
        news='What’s new',
        dev_atv="Android TV, Google TV",
        dev_desk="Computer",
        dev_ios="iPhone, iPad",
        dev_phone="Android phone",
        dev_tv="Samsung or LG TV",
        sport_basketball="Basketball",
        sport_football="Football",
        sport_rugby="Rugby",
        sport_mma="MMA",
        sport_tennis="Tennis",
    ),
    "de": dict(
        title="Ralenti, alle Highlights deiner Spiele an einem Ort",
        description="Ralenti sammelt die Highlights, die Ligen und Sender auf YouTube veröffentlichen, auf "
                    "Android TV, Handy, Samsung- oder LG-Fernseher, iPhone und Computer. Kostenlos, ohne "
                    "Werbung, ohne Konto.",
        lang="Ralenti spricht die deines Fernsehers und zeigt Zusammenfassungen in dieser Sprache zuerst. Beides änderst du in den Einstellungen.",
        languages="Sprache",
        h1="Alle Highlights deiner Spiele, <em>an einem Ort</em>",
        lead="Nie mehr Kanal für Kanal suchen. Ralenti sammelt die Highlights, die Ligen und Sender auf YouTube"
             " veröffentlichen, für die Wettbewerbe, denen du folgst. Kostenlos, ohne Werbung, ohne Konto.",
        download="App herunterladen",
        how="So wird’s installiert",
        get_atv="Für Android TV und Google TV. In wenigen Minuten vom Fernseher aus installiert.",
        get_phone="Für Android-Handys. In einer Minute installiert.",
        open="Ansehen",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Nichts zu installieren: Ralenti öffnet sich im Browser des Fernsehers. Leg ein Lesezeichen an, "
               "um es wiederzufinden.",
        get_ios="Nichts zu installieren: Öffne Ralenti in Safari, dann <b>Teilen → Zum Home-Bildschirm</b>.",
        open_web="Im Browser ansehen",
        or_web="oder im Browser ansehen",
        install_tv="Auf meinem Fernseher installieren",
        get_desk="Für deinen Fernseher: Gib <code>ralenti.app/tv</code> in seinem Browser ein (Samsung, LG) "
                 "oder installiere die App auf Android TV.",
        other="Anderes Gerät?",
        open_src="Open Source unter <L>MIT-Lizenz</L>, auf <G>GitHub</G>",
        shot_alt="Der Startbildschirm von Ralenti auf dem Fernseher: das neueste Spiel groß, darunter eine "
                 "Reihe pro Liga",
        leagues="Wähle deine Wettbewerbe und ihre Reihenfolge: auf dem Fernseher eine Reihe auf der Startseite für alle, die diese Woche gespielt haben; auf dem Handy ein Filter pro Wettbewerb.",
        leagues_t="Deine Ligen",
        length="Ralenti sieht, von wo du schaust. „Mein Land“ zeigt, was bei dir läuft, „Überall“ zeigt den Rest dazu, mit einem Schloss.",
        length_t="Dein Land",
        lang_t="Deine Sprache",
        version="Version {v} · {n} MB",
        versions_alt="Die Versionen eines Spiels, von der besten für dich bis zur am wenigsten passenden",
        versions_cap="Alle Versionen eines Spiels, die beste für dich zuerst.",
        player_alt="Die Wiedergabe-Einstellungen: Player, Auflösung, Untertitel",
        player_cap="Die Videos laufen in der App, wenn der Kanal es erlaubt, sonst in YouTube. Du wählst die Auflösung und kannst die Ergebnisse ausblenden.",
        cov="Fußball, Basketball, Rugby und MMA: über {n} Wettbewerbe, und es werden mehr. Beim ersten Öffnen behält Ralenti die deines Landes; die anderen fügst du in den Einstellungen hinzu.",
        cov_t="Die Wettbewerbe",
        phone="Dieselbe App lässt sich auf einem Android-Handy installieren. Der Feed ordnet die Spiele nach "
              "Tag, mit einem Filter pro Liga und pro Format. Auf der Seite eines Spiels ist das Video oben und"
              " die anderen Versionen darunter. Dreh das Handy quer für den Vollbildmodus.",
        phone_t="Auch auf dem Handy",
        feed_alt="Der Feed von Ralenti auf einem Handy",
        feed_cap="Der Feed, Tag für Tag.",
        game_alt="Die Seite eines Spiels auf einem Handy: das Video oben, die Versionen darunter",
        game_cap="Ein Spiel und alle seine Versionen.",
        web='Auf einem Samsung- oder LG-Fernseher öffnest du den Browser und gibst <code>ralenti.app/tv</code> ein: Ralenti öffnet sich, mit der Fernbedienung. Auf einem iPhone, einem Handy oder einem Computer ist es <code>ralenti.app/web</code>.',
        web_t="Die Web-Version, ohne Installation",
        web_btn="ralenti.app/web öffnen",
        inst_t="Ralenti installieren",
        inst_lead="Wähle dein Gerät, die Schritte folgen.",
        tv_t="Auf Android TV oder Google TV",
        tv1="Installiere auf dem Fernseher die App <b>Downloader</b> (von AFTVnews) aus dem Play Store (auf Fire TV: aus dem Amazon Appstore).",
        tv1_fire='Installiere auf dem Fire TV die App <b>Downloader</b> (von AFTVnews) aus dem Amazon Appstore: Suche nach „Downloader“.',
        tv4_fire='Fire TV fragt, ob Downloader Apps installieren darf. Das ist normal für eine App außerhalb des Appstores: Erlaube es (Einstellungen → Mein Fire TV → Entwickleroptionen → Unbekannte Apps installieren → Downloader).',
        tv2="Öffne Downloader, gib <code>ralenti.app</code> ins Adressfeld ein, dann <b>Go</b>.",
        tv3="Wähle auf dieser Seite <b>App herunterladen</b>.",
        tv4="Android fragt, ob Downloader Apps installieren darf. Das ist normal für eine App außerhalb des "
            "Play Store: Erlaube es (Einstellungen → Apps → Sicherheit → Unbekannte Quellen → Downloader).",
        tv5="<b>Installieren</b>, dann <b>Öffnen</b>. Sofort startklar: Deine Ligen werden nach deinem Land gewählt, und Ralenti spricht deine Sprache. Ändern kannst du alles jederzeit.",
        tv_other_t="Auf dem Fernseher, andere Wege",
        tv_other1="<b>Vom Handy</b>: Lade die Datei aufs Handy und schick sie mit der App „Send Files to TV“ an"
                  " den Fernseher.",
        tv_other2="<b>Vom Computer</b>: Aktiviere ADB-Debugging auf dem Fernseher, dann <code>adb connect "
                  "IP_DES_FERNSEHERS</code> und <code>adb install ralenti.apk</code>.",
        st_t="Auf einem Samsung- oder LG-Fernseher",
        st1="Öffne den Browser des Fernsehers: <b>Internet</b> bei Samsung, <b>Webbrowser</b> bei LG.",
        st2="Gib in der Adressleiste <code>ralenti.app/tv</code> mit der Fernbedienung ein.",
        st3="Füge die Seite zu den Lesezeichen des Browsers hinzu. Beim nächsten Mal ist Ralenti zwei Klicks "
            "entfernt.",
        st4="Sofort startklar: Deine Ligen werden nach deinem Land gewählt, und Ralenti spricht deine Sprache. Ändern kannst du alles jederzeit.",
        ios_t="Auf iPhone oder iPad",
        io1="Öffne <code>ralenti.app/web</code> in Safari.",
        io2="Tippe auf <b>Teilen</b>, dann auf <b>Zum Home-Bildschirm</b>.",
        io3="Öffne Ralenti über sein neues Symbol: Es läuft im Vollbild, wie eine App.",
        ph_t="Auf einem Android-Handy",
        ph1="Öffne auf dem Handy <code>ralenti.app</code> im Browser und wähle <b>App herunterladen</b>.",
        ph2="Öffne die heruntergeladene Datei. Android fragt, ob der Browser Apps installieren darf: erlaube "
            "es.",
        ph3="<b>Installieren</b>, dann <b>Öffnen</b>. Sofort startklar.",
        desk_t="Auf einem Computer",
        dk1="Öffne <code>ralenti.app/web</code> in deinem Browser. Nichts zu installieren.",
        dk2="Um auf dem Fernseher zu schauen, wähle oben lieber deinen Fernseher.",
        updates="Ralenti aktualisiert sich aus der App. Wenn eine Version erscheint, zeigt sich oben auf dem "
                "Startbildschirm ein grüner Knopf (oder unter Einstellungen → Info). Android fragt nach einer "
                "Bestätigung, und deine Einstellungen bleiben. Beim ersten Mal musst du Ralenti erlauben, Apps "
                "zu installieren.",
        updates_t="Updates",
        lim_t="Gut zu wissen, bevor du loslegst",
        lim1="Ralenti schickt keine Benachrichtigungen: Du öffnest es, wenn du die Highlights des Tages sehen "
             "willst.",
        lim2="Einige Zusammenfassungen öffnen sich in YouTube, auf Wunsch ihres Kanals: in der YouTube-App (oder in SmartTube, wenn du es hast); die Web-Version bietet an, sie dort zu öffnen.",
        lim3="Manche Highlights laufen nur in einigen Ländern. Ralenti zeigt dir zuerst die, die du ansehen "
             "kannst.",
        vpn_t="Und wozu ein VPN?",
        vpn1="Für die meisten Spiele brauchst du keins. Aber manche Kanäle zeigen ihre Highlights nur in "
             "einigen Ländern: Aus Deutschland kann das Video eines amerikanischen Kanals gesperrt sein.",
        vpn2="Dann wechselt Ralenti zu einer anderen Version desselben Spiels, wenn es eine gibt. Sonst leitet "
             "ein VPN deine Verbindung über ein anderes Land, und das Video läuft, als wärst du dort.",
        vpn3='Der Bildschirm <b>VPN</b> der App vergleicht einige Angebote und verlinkt auf ihre offiziellen Seiten. Derzeit ist kein Link ein Affiliate-Link: Ralenti verdient nichts daran. Ändert sich das, steht es beim jeweiligen Angebot.',
        who_t="Wer hinter Ralenti steht",
        who_lead='Ein kleines unabhängiges Projekt, kostenlos und ohne Werbung. Ralenti will nichts von dir, und der ganze Code ist öffentlich: Du kannst jedes dieser Versprechen nachprüfen.',
        who_code='Code auf GitHub lesen',
        who_p1_t='Unabhängig',
        who_p1='Keine Verbindung zu einer Liga, einem Verein, einem Sender oder YouTube. Niemand zahlt dafür, zuerst zu erscheinen.',
        who_p2_t='Nichts über dich',
        who_p2='Kein Konto, keine E-Mail, keine Telefonnummer. Deine Einstellungen bleiben auf deinem Gerät.',
        who_p3_t='Nur dein Land',
        who_p3='Die Web-Version fragt nur, in welchem Land deine Verbindung ist, um zu wissen, welche Highlights dort laufen.',
        who_p4_t='Direkt von YouTube',
        who_p4='Ralenti kopiert keine Videos: Es spielt die ab, die Ligen und Sender auf YouTube veröffentlichen, nach den Regeln von YouTube.',
        beta='Beta',
        who_ask_t='Eine Frage, ein Fehler, eine Idee?',
        who_ask='Schreib uns auf GitHub. Fragen und Antworten bleiben dort öffentlich und helfen so allen.',
        who_ask_btn='Frage stellen',
        source="Quellcode",
        fonts="Schriften Big Shoulders und Barlow unter der SIL Open Font License",
        news='Neuigkeiten',
        dev_atv="Android TV, Google TV",
        dev_desk="Computer",
        dev_ios="iPhone, iPad",
        dev_phone="Android-Handy",
        dev_tv="Samsung- oder LG-Fernseher",
        sport_basketball="Basketball",
        sport_football="Fußball",
        sport_rugby="Rugby",
        sport_mma="MMA",
        sport_tennis="Tennis",
    ),
    "es": dict(
        title="Ralenti, todos los resúmenes de tus partidos en un solo sitio",
        description="Ralenti reúne los resúmenes que las ligas y las cadenas publican en YouTube, en Android "
                    "TV, móvil, tele Samsung o LG, iPhone y ordenador. Gratis, sin anuncios, sin cuenta.",
        lang="Ralenti habla el de tu tele y pone primero los resúmenes en ese idioma. Los dos se cambian en Ajustes.",
        languages="Idioma",
        h1="Todos los resúmenes de tus partidos, <em>en un solo sitio</em>",
        lead="Se acabó buscar canal por canal. Ralenti reúne los resúmenes que las ligas y las cadenas publican"
             " en YouTube, de las competiciones que sigues. Gratis, sin anuncios, sin cuenta.",
        download="Descargar la app",
        how="Cómo instalarla",
        get_atv="Para Android TV y Google TV. Se instala desde la tele en unos minutos.",
        get_phone="Para móviles Android. Se instala en un minuto.",
        open="Ver",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Nada que instalar: Ralenti se abre en el navegador de la tele. Añádelo a favoritos para "
               "encontrarlo.",
        get_ios="Nada que instalar: abre Ralenti en Safari y luego <b>Compartir → Añadir a pantalla de "
                "inicio</b>.",
        open_web="Ver en el navegador",
        or_web="o ver en el navegador",
        install_tv="Instalar en mi tele",
        get_desk="Para tu tele: escribe <code>ralenti.app/tv</code> en su navegador (Samsung, LG) o instala la "
                 "app en Android TV.",
        other="¿Otro dispositivo?",
        open_src="Código abierto con <L>licencia MIT</L>, en <G>GitHub</G>",
        shot_alt="El inicio de Ralenti en la tele: el último partido en grande y una fila por liga",
        leagues="Elige tus competiciones y su orden: en la tele, una fila en el inicio para las que han jugado esta semana; en el móvil, un filtro por competición.",
        leagues_t="Tus ligas",
        length="Ralenti ve desde dónde miras. «Mi país» muestra lo que se ve donde estás, «Todo» añade el resto, con un candado.",
        length_t="Tu país",
        lang_t="Tu idioma",
        version="Versión {v} · {n} MB",
        versions_alt="Las versiones de un partido, de la mejor para ti a la menos adecuada",
        versions_cap="Todas las versiones de un partido, la mejor para ti primero.",
        player_alt="Los ajustes de reproducción: reproductor, definición, subtítulos",
        player_cap="Los vídeos se ven en la app cuando el canal lo permite; si no, en YouTube. Tú eliges la resolución, y puedes ocultar los resultados.",
        cov="Fútbol, baloncesto, rugby y MMA: más de {n} competiciones, y siguen llegando. La primera vez que la abres, Ralenti se queda con las de tu país; las demás las añades en Ajustes.",
        cov_t="Las competiciones",
        phone="La misma app se instala en un móvil Android. El feed ordena los partidos por día, con un filtro "
              "por liga y por formato. En la página de un partido, el vídeo está arriba y las otras versiones "
              "debajo. Gira el móvil para verlo a pantalla completa.",
        phone_t="También en el móvil",
        feed_alt="El feed de Ralenti en un móvil",
        feed_cap="El feed, día a día.",
        game_alt="La página de un partido en un móvil: el vídeo arriba, las versiones debajo",
        game_cap="Un partido y todas sus versiones.",
        web='En una tele Samsung o LG, abre el navegador y escribe <code>ralenti.app/tv</code>: Ralenti se abre, con el mando. En un iPhone, un móvil o un ordenador, es <code>ralenti.app/web</code>.',
        web_t="La versión web, sin instalar nada",
        web_btn="Abrir ralenti.app/web",
        inst_t="Instalar Ralenti",
        inst_lead="Elige tu dispositivo y sigue los pasos.",
        tv_t="En Android TV o Google TV",
        tv1="En la tele, instala la app <b>Downloader</b> (de AFTVnews) desde Play Store (en Fire TV: Amazon Appstore).",
        tv1_fire='En la Fire TV, instala la app <b>Downloader</b> (de AFTVnews) desde Amazon Appstore: busca «Downloader».',
        tv4_fire='Fire TV pregunta si Downloader puede instalar apps. Es normal para una app fuera de Appstore: acepta (Configuración → Mi Fire TV → Opciones para desarrolladores → Instalar aplicaciones desconocidas → Downloader).',
        tv2="Abre Downloader, escribe <code>ralenti.app</code> en el campo de dirección y pulsa <b>Go</b>.",
        tv3="En esta página, elige <b>Descargar la app</b>.",
        tv4="Android pregunta si Downloader puede instalar apps. Es normal para una app fuera de Play Store: "
            "acepta (Ajustes → Aplicaciones → Seguridad → Fuentes desconocidas → Downloader).",
        tv5="<b>Instalar</b> y luego <b>Abrir</b>. Listo al instante: tus ligas se eligen según tu país, y Ralenti habla tu idioma. Lo cambias todo cuando quieras.",
        tv_other_t="En la tele, de otra forma",
        tv_other1="<b>Desde un móvil</b>: descarga el archivo en el móvil y envíalo a la tele con la app «Send "
                  "Files to TV».",
        tv_other2="<b>Desde un ordenador</b>: activa la depuración ADB en la tele, luego <code>adb connect "
                  "IP_DE_LA_TELE</code> y <code>adb install ralenti.apk</code>.",
        st_t="En una tele Samsung o LG",
        st1="Abre el navegador de la tele: <b>Internet</b> en Samsung, <b>Navegador web</b> en LG.",
        st2="En la barra de direcciones, escribe <code>ralenti.app/tv</code> con el mando.",
        st3="Añade la página a los favoritos del navegador. La próxima vez, Ralenti está a dos clics.",
        st4="Listo al instante: tus ligas se eligen según tu país, y Ralenti habla tu idioma. Lo cambias todo cuando quieras.",
        ios_t="En iPhone o iPad",
        io1="Abre <code>ralenti.app/web</code> en Safari.",
        io2="Toca <b>Compartir</b> y luego <b>Añadir a pantalla de inicio</b>.",
        io3="Abre Ralenti desde su nuevo icono: se ve a pantalla completa, como una app.",
        ph_t="En un móvil Android",
        ph1="En el móvil, abre <code>ralenti.app</code> en el navegador y elige <b>Descargar la app</b>.",
        ph2="Abre el archivo descargado. Android pide permitir que el navegador instale apps: acepta.",
        ph3="<b>Instalar</b> y luego <b>Abrir</b>. Listo al instante.",
        desk_t="En un ordenador",
        dk1="Abre <code>ralenti.app/web</code> en tu navegador. Nada que instalar.",
        dk2="Para verlo en la tele, elige mejor tu tele en la lista de arriba.",
        updates="Ralenti se actualiza desde la app. Cuando sale una versión, aparece un botón verde arriba en "
                "el inicio (o en Ajustes → Acerca de). Android pide confirmar y tus ajustes se mantienen. La "
                "primera vez hay que permitir que Ralenti instale apps.",
        updates_t="Actualizaciones",
        lim_t="Conviene saber antes de empezar",
        lim1="Ralenti no envía notificaciones: lo abres cuando quieres ver los resúmenes del día.",
        lim2="Algunos resúmenes se abren en YouTube, a petición de su canal: en la app de YouTube (o en SmartTube si lo tienes); la versión web te propone abrirlos allí.",
        lim3="Algunos resúmenes solo se ven en ciertos países. Ralenti te muestra primero los que puedes ver.",
        vpn_t="¿Y para qué sirve una VPN?",
        vpn1="Para la mayoría de los partidos no la necesitas. Pero algunos canales reservan sus resúmenes a "
             "ciertos países: desde España, el vídeo de un canal estadounidense puede estar bloqueado.",
        vpn2="En ese caso, Ralenti pasa a otra versión del mismo partido si la hay. Si no, una VPN hace pasar "
             "tu conexión por otro país, y el vídeo se abre como si estuvieras allí.",
        vpn3='La pantalla <b>VPN</b> de la app compara algunas ofertas y enlaza a sus webs oficiales. Hoy ningún enlace es de afiliado: Ralenti no cobra nada. Si eso cambia, la pantalla lo indicará en cada oferta afectada.',
        who_t="Quién está detrás de Ralenti",
        who_lead='Un pequeño proyecto independiente, gratis y sin anuncios. Ralenti no te pide nada y todo su código es público: puedes comprobar cada una de estas promesas.',
        who_code='Leer el código en GitHub',
        who_p1_t='Independiente',
        who_p1='Sin vínculo con ninguna liga, club, cadena ni con YouTube. Nadie paga por salir primero.',
        who_p2_t='Nada sobre ti',
        who_p2='Sin cuenta, sin email, sin número de teléfono. Tus ajustes se quedan en tu dispositivo.',
        who_p3_t='Tu país, y nada más',
        who_p3='La versión web solo pregunta en qué país está tu conexión, para saber qué resúmenes se ven allí.',
        who_p4_t='Directo desde YouTube',
        who_p4='Ralenti no copia ningún vídeo: reproduce los que las ligas y las cadenas publican en YouTube, con las reglas de YouTube.',
        beta='Beta',
        who_ask_t='¿Una pregunta, un error, una idea?',
        who_ask='Escríbenos en GitHub. Las preguntas y las respuestas quedan públicas para que sirvan a todos.',
        who_ask_btn='Hacer una pregunta',
        source="código fuente",
        fonts="fuentes Big Shoulders y Barlow bajo licencia SIL Open Font",
        news='Novedades',
        dev_atv="Android TV, Google TV",
        dev_desk="Ordenador",
        dev_ios="iPhone, iPad",
        dev_phone="Móvil Android",
        dev_tv="Tele Samsung o LG",
        sport_basketball="Baloncesto",
        sport_football="Fútbol",
        sport_rugby="Rugby",
        sport_mma="MMA",
        sport_tennis="Tenis",
    ),
    "it": dict(
        title="Ralenti, tutti gli highlights delle tue partite in un solo posto",
        description="Ralenti raccoglie gli highlights che leghe ed emittenti pubblicano su YouTube, su "
                    "Android TV, smartphone, TV Samsung o LG, iPhone e computer. Gratis, senza pubblicità, "
                    "senza account.",
        lang="Ralenti parla quella della tua TV e mette prima le sintesi in quella lingua. Entrambe si cambiano nelle Impostazioni.",
        languages="Lingua",
        h1="Tutti gli highlights delle tue partite, <em>in un solo posto</em>",
        lead="Basta cercare canale per canale. Ralenti raccoglie gli highlights che leghe ed emittenti "
             "pubblicano su YouTube, per le competizioni che segui. Gratis, senza pubblicità, senza account.",
        download="Scarica l’app",
        how="Come installarla",
        get_atv="Per Android TV e Google TV. Si installa dalla TV in pochi minuti.",
        get_phone="Per smartphone Android. Si installa in un minuto.",
        open="Guarda",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Niente da installare: Ralenti si apre nel browser della TV. Aggiungilo ai preferiti per "
               "ritrovarlo.",
        get_ios="Niente da installare: apri Ralenti in Safari, poi <b>Condividi → Aggiungi alla schermata "
                "Home</b>.",
        open_web="Guarda nel browser",
        or_web="oppure guarda nel browser",
        install_tv="Installa sulla mia TV",
        get_desk="Per la tua TV: scrivi <code>ralenti.app/tv</code> nel suo browser (Samsung, LG) o installa "
                 "l’app su Android TV.",
        other="Un altro dispositivo?",
        open_src="Open source con <L>licenza MIT</L>, su <G>GitHub</G>",
        shot_alt="La home di Ralenti sulla TV: l’ultima partita in grande, poi una riga per lega",
        leagues="Scegli le tue competizioni e il loro ordine: sulla TV, una riga nella home per quelle che hanno giocato questa settimana; sullo smartphone, un filtro per competizione.",
        leagues_t="Le tue leghe",
        length="Ralenti vede da dove guardi. «Il mio paese» mostra ciò che si vede da te, «Ovunque» aggiunge il resto, con un lucchetto.",
        length_t="Il tuo paese",
        lang_t="La tua lingua",
        version="Versione {v} · {n} MB",
        versions_alt="Le versioni di una partita, dalla migliore per te alla meno adatta",
        versions_cap="Tutte le versioni di una partita, la migliore per te per prima.",
        player_alt="Le impostazioni di riproduzione: player, definizione, sottotitoli",
        player_cap="I video si guardano nell’app quando il canale lo consente, altrimenti su YouTube. Scegli tu la risoluzione, e puoi nascondere i risultati.",
        cov="Calcio, basket, rugby e MMA: oltre {n} competizioni, e continuano ad aumentare. Alla prima apertura Ralenti tiene quelle del tuo paese; le altre le aggiungi nelle Impostazioni.",
        cov_t="Le competizioni",
        phone="La stessa app si installa su uno smartphone Android. Il feed ordina le partite per giorno, con "
              "un filtro per lega e per formato. Nella pagina di una partita, il video è in alto e le altre "
              "versioni sotto. Gira lo smartphone per vederlo a schermo intero.",
        phone_t="Anche sullo smartphone",
        feed_alt="Il feed di Ralenti su uno smartphone",
        feed_cap="Il feed, giorno per giorno.",
        game_alt="La pagina di una partita su uno smartphone: il video in alto, le versioni sotto",
        game_cap="Una partita e tutte le sue versioni.",
        web='Su una TV Samsung o LG, apri il browser e scrivi <code>ralenti.app/tv</code>: Ralenti si apre, con il telecomando. Su un iPhone, uno smartphone o un computer, è <code>ralenti.app/web</code>.',
        web_t="La versione web, senza installare nulla",
        web_btn="Apri ralenti.app/web",
        inst_t="Installare Ralenti",
        inst_lead="Scegli il tuo dispositivo, seguono i passaggi.",
        tv_t="Su Android TV o Google TV",
        tv1="Sulla TV, installa l’app <b>Downloader</b> (di AFTVnews) dal Play Store (su Fire TV: dall’Amazon Appstore).",
        tv1_fire='Sulla Fire TV, installa l’app <b>Downloader</b> (di AFTVnews) dall’Amazon Appstore: cerca «Downloader».',
        tv4_fire='Fire TV chiede se Downloader può installare app. È normale per un’app fuori dall’Appstore: accetta (Impostazioni → La mia Fire TV → Opzioni sviluppatore → Installa app sconosciute → Downloader).',
        tv2="Apri Downloader, scrivi <code>ralenti.app</code> nel campo dell’indirizzo, poi <b>Go</b>.",
        tv3="In questa pagina, scegli <b>Scarica l’app</b>.",
        tv4="Android chiede se Downloader può installare app. È normale per un’app fuori dal Play Store: "
            "accetta (Impostazioni → App → Sicurezza → Origini sconosciute → Downloader).",
        tv5="<b>Installa</b>, poi <b>Apri</b>. Subito pronto: le leghe sono scelte in base al tuo paese, e Ralenti parla la tua lingua. Puoi cambiare tutto quando vuoi.",
        tv_other_t="Sulla TV, in altro modo",
        tv_other1="<b>Da uno smartphone</b>: scarica il file sullo smartphone, poi invialo alla TV con l’app "
                  "«Send Files to TV».",
        tv_other2="<b>Da un computer</b>: attiva il debug ADB sulla TV, poi <code>adb connect "
                  "IP_DELLA_TV</code> e <code>adb install ralenti.apk</code>.",
        st_t="Su una TV Samsung o LG",
        st1="Apri il browser della TV: <b>Internet</b> su Samsung, <b>Browser web</b> su LG.",
        st2="Nella barra degli indirizzi, scrivi <code>ralenti.app/tv</code> con il telecomando.",
        st3="Aggiungi la pagina ai preferiti del browser. La prossima volta Ralenti è a due clic.",
        st4="Subito pronto: le leghe sono scelte in base al tuo paese, e Ralenti parla la tua lingua. Puoi cambiare tutto quando vuoi.",
        ios_t="Su iPhone o iPad",
        io1="Apri <code>ralenti.app/web</code> in Safari.",
        io2="Tocca <b>Condividi</b>, poi <b>Aggiungi alla schermata Home</b>.",
        io3="Apri Ralenti dalla sua nuova icona: si vede a schermo intero, come un’app.",
        ph_t="Su uno smartphone Android",
        ph1="Sullo smartphone, apri <code>ralenti.app</code> nel browser e scegli <b>Scarica l’app</b>.",
        ph2="Apri il file scaricato. Android chiede di permettere al browser di installare app: accetta.",
        ph3="<b>Installa</b>, poi <b>Apri</b>. Subito pronto.",
        desk_t="Su un computer",
        dk1="Apri <code>ralenti.app/web</code> nel tuo browser. Niente da installare.",
        dk2="Per guardare sulla TV, scegli piuttosto la tua TV nell’elenco qui sopra.",
        updates="Ralenti si aggiorna dall’app. Quando esce una versione, compare un pulsante verde in alto "
                "nella home (o in Impostazioni → Info). Android chiede di confermare e le tue impostazioni "
                "restano. La prima volta bisogna permettere a Ralenti di installare app.",
        updates_t="Aggiornamenti",
        lim_t="Buono a sapersi prima di iniziare",
        lim1="Ralenti non invia notifiche: lo apri quando vuoi vedere gli highlights del giorno.",
        lim2="Alcuni highlights si aprono su YouTube, su richiesta del loro canale: nell’app YouTube (o in SmartTube se ce l’hai); la versione web propone di aprirli lì.",
        lim3="Alcuni highlights si vedono solo in pochi paesi. Ralenti ti mostra prima quelli che puoi "
             "guardare.",
        vpn_t="E a cosa serve una VPN?",
        vpn1="Per la maggior parte delle partite non ti serve. Ma alcuni canali riservano i loro highlights a "
             "pochi paesi: dall’Italia, il video di un canale americano può essere bloccato.",
        vpn2="In quel caso Ralenti passa a un’altra versione della stessa partita, se c’è. Altrimenti una VPN "
             "fa passare la tua connessione da un altro paese, e il video si apre come se fossi lì.",
        vpn3='La schermata <b>VPN</b> dell’app confronta alcune offerte e rimanda ai loro siti ufficiali. Oggi nessun link è di affiliazione: Ralenti non guadagna nulla. Se cambierà, la schermata lo indicherà su ogni offerta interessata.',
        who_t="Chi c’è dietro Ralenti",
        who_lead='Un piccolo progetto indipendente, gratuito e senza pubblicità. Ralenti non ti chiede nulla e tutto il suo codice è pubblico: puoi verificare ognuna di queste promesse.',
        who_code='Leggi il codice su GitHub',
        who_p1_t='Indipendente',
        who_p1='Nessun legame con leghe, club, emittenti o YouTube. Nessuno paga per apparire per primo.',
        who_p2_t='Niente su di te',
        who_p2='Niente account, email o numero di telefono. Le tue impostazioni restano sul tuo dispositivo.',
        who_p3_t='Il tuo paese, e basta',
        who_p3='La versione web chiede solo il paese della tua connessione, per sapere quali highlights si vedono lì.',
        who_p4_t='Direttamente da YouTube',
        who_p4='Ralenti non copia nessun video: avvia quelli che leghe ed emittenti pubblicano su YouTube, con le regole di YouTube.',
        beta='Beta',
        who_ask_t='Una domanda, un bug, un’idea?',
        who_ask='Scrivici su GitHub. Domande e risposte restano pubbliche, così servono a tutti.',
        who_ask_btn='Fai una domanda',
        source="codice sorgente",
        fonts="font Big Shoulders e Barlow con licenza SIL Open Font",
        news='Novità',
        dev_atv="Android TV, Google TV",
        dev_desk="Computer",
        dev_ios="iPhone, iPad",
        dev_phone="Smartphone Android",
        dev_tv="TV Samsung o LG",
        sport_basketball="Basket",
        sport_football="Calcio",
        sport_rugby="Rugby",
        sport_mma="MMA",
        sport_tennis="Tennis",
    ),
    "pt": dict(
        title="Ralenti, todos os resumos dos teus jogos num só lugar",
        description="O Ralenti reúne os resumos que as ligas e as televisões publicam no YouTube, na Android "
                    "TV, no telemóvel, em TV Samsung ou LG, no iPhone e no computador. Grátis, sem "
                    "publicidade, sem conta.",
        lang="O Ralenti fala a da tua TV e põe primeiro os resumos nessa língua. As duas mudam-se nas Definições.",
        languages="Língua",
        h1="Todos os resumos dos teus jogos, <em>num só lugar</em>",
        lead="Acabou procurar canal a canal. O Ralenti reúne os resumos que as ligas e as televisões publicam"
             " no YouTube, das competições que segues. Grátis, sem publicidade, sem conta.",
        download="Transferir a app",
        how="Como instalar",
        get_atv="Para Android TV e Google TV. Instala-se a partir da TV em poucos minutos.",
        get_phone="Para telemóveis Android. Instala-se num minuto.",
        open="Ver",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Nada para instalar: o Ralenti abre no navegador da TV. Adiciona-o aos favoritos para o "
               "encontrares.",
        get_ios="Nada para instalar: abre o Ralenti no Safari e depois <b>Partilhar → Adicionar ao ecrã "
                "principal</b>.",
        open_web="Ver no navegador",
        or_web="ou ver no navegador",
        install_tv="Instalar na minha TV",
        get_desk="Para a tua TV: escreve <code>ralenti.app/tv</code> no navegador dela (Samsung, LG) ou "
                 "instala a app na Android TV.",
        other="Outro dispositivo?",
        open_src="Código aberto sob <L>licença MIT</L>, no <G>GitHub</G>",
        shot_alt="O ecrã inicial do Ralenti na TV: o último jogo em destaque e uma fila por liga",
        leagues="Escolhe as tuas competições e a ordem delas: na TV, uma fila no início para as que jogaram esta semana; no telemóvel, um filtro por competição.",
        leagues_t="As tuas ligas",
        length="O Ralenti vê de onde estás a ver. «O meu país» mostra o que dá onde estás, «Tudo» junta o resto, com um cadeado.",
        length_t="O teu país",
        lang_t="A tua língua",
        version="Versão {v} · {n} MB",
        versions_alt="As versões de um jogo, da melhor para ti à menos adequada",
        versions_cap="Todas as versões de um jogo, a melhor para ti primeiro.",
        player_alt="As definições de reprodução: leitor, resolução, legendas",
        player_cap="Os vídeos veem-se na app quando o canal o permite; caso contrário, no YouTube. Escolhes a resolução, e podes esconder os resultados.",
        cov="Futebol, basquetebol, râguebi e MMA: mais de {n} competições, e a lista cresce. Na primeira vez que abres a app, o Ralenti fica com as do teu país; as outras acrescentas nas Definições.",
        cov_t="As competições",
        phone="A mesma app instala-se num telemóvel Android. O feed organiza os jogos por dia, com um filtro "
              "por liga e por formato. Na página de um jogo, o vídeo fica em cima e as outras versões por "
              "baixo. Roda o telemóvel para o ver em ecrã inteiro.",
        phone_t="Também no telemóvel",
        feed_alt="O feed do Ralenti num telemóvel",
        feed_cap="O feed, dia a dia.",
        game_alt="A página de um jogo num telemóvel: o vídeo em cima, as versões por baixo",
        game_cap="Um jogo e todas as suas versões.",
        web='Numa TV Samsung ou LG, abre o navegador e escreve <code>ralenti.app/tv</code>: o Ralenti abre, com o comando. Num iPhone, num telemóvel ou num computador, é <code>ralenti.app/web</code>.',
        web_t="A versão web, sem instalar nada",
        web_btn="Abrir ralenti.app/web",
        inst_t="Instalar o Ralenti",
        inst_lead="Escolhe o teu dispositivo e segue os passos.",
        tv_t="Na Android TV ou Google TV",
        tv1="Na TV, instala a app <b>Downloader</b> (da AFTVnews) a partir da Play Store (na Fire TV: a partir da Amazon Appstore).",
        tv1_fire='Na Fire TV, instala a app <b>Downloader</b> (da AFTVnews) a partir da Amazon Appstore: procura «Downloader».',
        tv4_fire='A Fire TV pergunta se o Downloader pode instalar apps. É normal para uma app fora da Appstore: aceita (Definições → A minha Fire TV → Opções de programador → Instalar apps desconhecidas → Downloader).',
        tv2="Abre o Downloader, escreve <code>ralenti.app</code> no campo do endereço e depois <b>Go</b>.",
        tv3="Nesta página, escolhe <b>Transferir a app</b>.",
        tv4="O Android pergunta se o Downloader pode instalar apps. É normal para uma app fora da Play Store:"
            " aceita (Definições → Apps → Segurança → Fontes desconhecidas → Downloader).",
        tv5="<b>Instalar</b> e depois <b>Abrir</b>. Fica logo pronto: as tuas ligas são escolhidas a partir do teu país, e o Ralenti fala a tua língua. Mudas tudo quando quiseres.",
        tv_other_t="Na TV, de outra forma",
        tv_other1="<b>A partir de um telemóvel</b>: transfere o ficheiro para o telemóvel e envia-o para a TV"
                  " com a app «Send Files to TV».",
        tv_other2="<b>A partir de um computador</b>: ativa a depuração ADB na TV e depois <code>adb connect "
                  "IP_DA_TV</code> e <code>adb install ralenti.apk</code>.",
        st_t="Numa TV Samsung ou LG",
        st1="Abre o navegador da TV: <b>Internet</b> na Samsung, <b>Navegador Web</b> na LG.",
        st2="Na barra de endereço, escreve <code>ralenti.app/tv</code> com o comando.",
        st3="Adiciona a página aos favoritos do navegador. Da próxima vez, o Ralenti está a dois cliques.",
        st4="Fica logo pronto: as tuas ligas são escolhidas a partir do teu país, e o Ralenti fala a tua língua. Mudas tudo quando quiseres.",
        ios_t="No iPhone ou iPad",
        io1="Abre <code>ralenti.app/web</code> no Safari.",
        io2="Toca em <b>Partilhar</b> e depois em <b>Adicionar ao ecrã principal</b>.",
        io3="Abre o Ralenti a partir do novo ícone: aparece em ecrã inteiro, como uma app.",
        ph_t="Num telemóvel Android",
        ph1="No telemóvel, abre <code>ralenti.app</code> no navegador e escolhe <b>Transferir a app</b>.",
        ph2="Abre o ficheiro transferido. O Android pede para autorizar o navegador a instalar apps: aceita.",
        ph3="<b>Instalar</b> e depois <b>Abrir</b>. Fica logo pronto.",
        desk_t="Num computador",
        dk1="Abre <code>ralenti.app/web</code> no teu navegador. Nada para instalar.",
        dk2="Para ver na TV, escolhe antes a tua TV na lista acima.",
        updates="O Ralenti atualiza-se a partir da app. Quando sai uma versão, aparece um botão verde no topo"
                " do ecrã inicial (ou em Definições → Sobre). O Android pede para confirmar e as tuas "
                "definições mantêm-se. Da primeira vez, é preciso autorizar o Ralenti a instalar apps.",
        updates_t="Atualizações",
        lim_t="Bom saber antes de começar",
        lim1="O Ralenti não envia notificações: abres a app quando queres ver os resumos do dia.",
        lim2="Alguns resumos abrem no YouTube, a pedido do seu canal: na app do YouTube (ou no SmartTube, se o tiveres); a versão web propõe abri-los lá.",
        lim3="Alguns resumos só passam em certos países. O Ralenti mostra-te primeiro os que podes ver.",
        vpn_t="E para que serve uma VPN?",
        vpn1="Para a maioria dos jogos, não precisas. Mas alguns canais reservam os resumos a certos países: "
             "a partir de Portugal, o vídeo de um canal americano pode estar bloqueado.",
        vpn2="Nesse caso, o Ralenti passa para outra versão do mesmo jogo, se houver. Se não houver, uma VPN "
             "faz passar a tua ligação por outro país, e o vídeo abre como se lá estivesses.",
        vpn3='O ecrã <b>VPN</b> da app compara algumas ofertas e liga para os sites oficiais. Hoje nenhum link é de afiliado: o Ralenti não recebe nada. Se isso mudar, o ecrã indica-o em cada oferta em causa.',
        who_t="Quem está por trás do Ralenti",
        who_lead='Um pequeno projeto independente, grátis e sem anúncios. O Ralenti não te pede nada e todo o seu código é público: podes verificar cada uma destas promessas.',
        who_code='Ler o código no GitHub',
        who_p1_t='Independente',
        who_p1='Sem ligação a nenhuma liga, clube, canal ou ao YouTube. Ninguém paga para aparecer primeiro.',
        who_p2_t='Nada sobre ti',
        who_p2='Sem conta, sem email, sem número de telefone. As tuas definições ficam no teu dispositivo.',
        who_p3_t='O teu país, e mais nada',
        who_p3='A versão web só pergunta em que país está a tua ligação, para saber que resumos passam aí.',
        who_p4_t='Diretamente do YouTube',
        who_p4='O Ralenti não copia nenhum vídeo: abre os que as ligas e os canais publicam no YouTube, com as regras do YouTube.',
        beta='Beta',
        who_ask_t='Uma pergunta, um erro, uma ideia?',
        who_ask='Escreve-nos no GitHub. Perguntas e respostas ficam públicas, para servirem a todos.',
        who_ask_btn='Fazer uma pergunta',
        source="código-fonte",
        fonts="tipos de letra Big Shoulders e Barlow com licença SIL Open Font",
        news='Novidades',
        dev_atv="Android TV, Google TV",
        dev_desk="Computador",
        dev_ios="iPhone, iPad",
        dev_phone="Telemóvel Android",
        dev_tv="TV Samsung ou LG",
        sport_basketball="Basquetebol",
        sport_football="Futebol",
        sport_rugby="Râguebi",
        sport_mma="MMA",
        sport_tennis="Ténis",
    ),
    "pt-BR": dict(
        title='Ralenti, todos os melhores momentos dos seus jogos em um só lugar',
        description='O Ralenti reúne os melhores momentos que as ligas e os canais publicam no YouTube, na Android TV, no celular, em TV Samsung ou LG, no iPhone e no computador. Grátis, sem anúncios, sem conta.',
        lang="O Ralenti fala o da sua TV e mostra primeiro os resumos nesse idioma. Você muda os dois nas Configurações.",
        languages='Idioma',
        h1='Todos os melhores momentos dos seus jogos, <em>em um só lugar</em>',
        lead='Chega de procurar canal por canal. O Ralenti reúne os melhores momentos que as ligas e os canais publicam no YouTube, das competições que você acompanha. Grátis, sem anúncios, sem conta.',
        download='Baixar o app',
        how='Como instalar',
        get_atv='Para Android TV e Google TV. Instala direto na TV em poucos minutos.',
        get_phone='Para celulares Android. Instala em um minuto.',
        open="Assistir",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv='Nada para instalar: o Ralenti abre no navegador da TV. Salve nos favoritos para achar depois.',
        get_ios='Nada para instalar: abra o Ralenti no Safari e depois <b>Compartilhar → Adicionar à Tela de Início</b>.',
        open_web="Assistir no navegador",
        or_web="ou assistir no navegador",
        install_tv='Instalar na minha TV',
        get_desk='Para a sua TV: digite <code>ralenti.app/tv</code> no navegador dela (Samsung, LG) ou instale o app na Android TV.',
        other='Outro aparelho?',
        open_src="Código aberto sob <L>licença MIT</L>, no <G>GitHub</G>",
        shot_alt='A tela inicial do Ralenti na TV: o último jogo em destaque e uma fileira por liga',
        leagues="Escolha suas competições e a ordem delas: na TV, uma fileira no início para as que jogaram esta semana; no celular, um filtro por competição.",
        leagues_t='Suas ligas',
        length="O Ralenti vê de onde você assiste. “Meu país” mostra o que passa onde você está, “Tudo” acrescenta o resto, com um cadeado.",
        length_t="Seu país",
        lang_t="Seu idioma",
        version='Versão {v} · {n} MB',
        versions_alt='As versões de um jogo, da melhor para você à menos adequada',
        versions_cap='Todas as versões de um jogo, a melhor para você primeiro.',
        player_alt='As configurações de reprodução: player, resolução, legendas',
        player_cap="Os vídeos rodam no app quando o canal permite; senão, no YouTube. Você escolhe a resolução, e pode esconder os placares.",
        cov="Futebol, basquete, rúgbi e MMA: mais de {n} competições, e a lista cresce. Na primeira vez que você abre o app, o Ralenti fica com as do seu país; as outras você adiciona nas Configurações.",
        cov_t='As competições',
        phone='O mesmo app instala em um celular Android. O feed organiza os jogos por dia, com um filtro por liga e por formato. Na página de um jogo, o vídeo fica em cima e as outras versões embaixo. Gire o celular para ver em tela cheia.',
        phone_t='Também no celular',
        feed_alt='O feed do Ralenti em um celular',
        feed_cap='O feed, dia a dia.',
        game_alt='A página de um jogo em um celular: o vídeo em cima, as versões embaixo',
        game_cap='Um jogo e todas as suas versões.',
        web='Em uma TV Samsung ou LG, abra o navegador e digite <code>ralenti.app/tv</code>: o Ralenti abre, com o controle remoto. Em um iPhone, um celular ou um computador, é <code>ralenti.app/web</code>.',
        web_t='A versão web, sem instalar nada',
        web_btn='Abrir ralenti.app/web',
        inst_t='Instalar o Ralenti',
        inst_lead='Escolha seu aparelho e siga os passos.',
        tv_t='Na Android TV ou Google TV',
        tv1='Na TV, instale o app <b>Downloader</b> (da AFTVnews) pela Play Store (na Fire TV: pela Amazon Appstore).',
        tv1_fire='Na Fire TV, instale o app <b>Downloader</b> (da AFTVnews) pela Amazon Appstore: procure “Downloader”.',
        tv4_fire='A Fire TV pergunta se o Downloader pode instalar apps. É normal para um app de fora da Appstore: aceite (Configurações → Minha Fire TV → Opções do desenvolvedor → Instalar apps desconhecidos → Downloader).',
        tv2='Abra o Downloader, digite <code>ralenti.app</code> no campo de endereço e depois <b>Go</b>.',
        tv3='Nesta página, escolha <b>Baixar o app</b>.',
        tv4='O Android pergunta se o Downloader pode instalar apps. É normal para um app de fora da Play Store: aceite (Configurações → Apps → Segurança → Fontes desconhecidas → Downloader).',
        tv5='<b>Instalar</b> e depois <b>Abrir</b>. Pronto na hora: suas ligas são escolhidas a partir do seu país, e o Ralenti fala o seu idioma. Você muda tudo quando quiser.',
        tv_other_t='Na TV, de outro jeito',
        tv_other1='<b>Pelo celular</b>: baixe o arquivo no celular e envie para a TV com o app “Send Files to TV”.',
        tv_other2='<b>Pelo computador</b>: ative a depuração ADB na TV e depois <code>adb connect IP_DA_TV</code> e <code>adb install ralenti.apk</code>.',
        st_t='Em uma TV Samsung ou LG',
        st1='Abra o navegador da TV: <b>Internet</b> na Samsung, <b>Navegador Web</b> na LG.',
        st2='Na barra de endereço, digite <code>ralenti.app/tv</code> com o controle remoto.',
        st3='Salve a página nos favoritos do navegador. Na próxima vez, o Ralenti está a dois cliques.',
        st4='Pronto na hora: suas ligas são escolhidas a partir do seu país, e o Ralenti fala o seu idioma. Você muda tudo quando quiser.',
        ios_t='No iPhone ou iPad',
        io1='Abra <code>ralenti.app/web</code> no Safari.',
        io2='Toque em <b>Compartilhar</b> e depois em <b>Adicionar à Tela de Início</b>.',
        io3='Abra o Ralenti pelo novo ícone: ele aparece em tela cheia, como um app.',
        ph_t='Em um celular Android',
        ph1='No celular, abra <code>ralenti.app</code> no navegador e escolha <b>Baixar o app</b>.',
        ph2='Abra o arquivo baixado. O Android pede para autorizar o navegador a instalar apps: aceite.',
        ph3='<b>Instalar</b> e depois <b>Abrir</b>. Pronto na hora.',
        desk_t='No computador',
        dk1='Abra <code>ralenti.app/web</code> no seu navegador. Nada para instalar.',
        dk2='Para assistir na TV, escolha antes a sua TV na lista acima.',
        updates='O Ralenti se atualiza pelo próprio app. Quando sai uma versão nova, aparece um botão verde no topo da tela inicial (ou em Configurações → Sobre). O Android pede para confirmar e suas configurações são mantidas. Na primeira vez, é preciso autorizar o Ralenti a instalar apps.',
        updates_t='Atualizações',
        lim_t='Bom saber antes de começar',
        lim1='O Ralenti não envia notificações: você abre o app quando quiser ver os melhores momentos do dia.',
        lim2="Alguns resumos abrem no YouTube, a pedido do canal: no app do YouTube (ou no SmartTube, se você tiver); a versão web oferece abrir lá.",
        lim3='Alguns melhores momentos só passam em certos países. O Ralenti mostra primeiro os que você pode assistir.',
        vpn_t='E para que serve uma VPN?',
        vpn1='Na maioria dos jogos, você não precisa. Mas alguns canais liberam os melhores momentos só em certos países: do Brasil, o vídeo de um canal europeu pode estar bloqueado.',
        vpn2='Nesse caso, o Ralenti passa para outra versão do mesmo jogo, se houver. Se não houver, uma VPN faz sua conexão passar por outro país, e o vídeo abre como se você estivesse lá.',
        vpn3='A tela <b>VPN</b> do app compara algumas ofertas e leva aos sites oficiais. Hoje nenhum link é de afiliado: o Ralenti não ganha nada. Se isso mudar, a tela vai indicar em cada oferta.',
        who_t='Quem está por trás do Ralenti',
        who_lead='Um pequeno projeto independente, grátis e sem anúncios. O Ralenti não pede nada a você e todo o código é público: você pode conferir cada uma destas promessas.',
        who_code='Ler o código no GitHub',
        who_p1_t='Independente',
        who_p1='Sem vínculo com nenhuma liga, clube, canal ou com o YouTube. Ninguém paga para aparecer primeiro.',
        who_p2_t='Nada sobre você',
        who_p2='Sem conta, sem e-mail, sem número de telefone. Suas configurações ficam no seu aparelho.',
        who_p3_t='Seu país, e mais nada',
        who_p3='A versão web só pergunta de que país vem a sua conexão, para saber quais vídeos passam aí.',
        who_p4_t='Direto do YouTube',
        who_p4='O Ralenti não copia nenhum vídeo: abre os que as ligas e os canais publicam no YouTube, com as regras do YouTube.',
        beta='Beta',
        who_ask_t='Uma dúvida, um erro, uma ideia?',
        who_ask='Escreva para nós no GitHub. Perguntas e respostas ficam públicas, para ajudar todo mundo.',
        who_ask_btn='Fazer uma pergunta',
        source='código-fonte',
        fonts='fontes Big Shoulders e Barlow sob licença SIL Open Font',
        news='Novidades',
        dev_atv='Android TV, Google TV',
        dev_desk='Computador',
        dev_ios='iPhone, iPad',
        dev_phone='Celular Android',
        dev_tv='TV Samsung ou LG',
        sport_basketball='Basquete',
        sport_football='Futebol',
        sport_rugby='Rúgbi',
        sport_mma="MMA",
        sport_tennis="Tênis",
    ),
    "th": dict(
        title="Ralenti ไฮไลท์ทุกแมตช์ที่คุณติดตาม รวมไว้ในที่เดียว",
        description="Ralenti รวบรวมไฮไลท์ที่ลีกและผู้ถ่ายทอดสดลงไว้บน YouTube ดูได้บน Android TV, มือถือ,"
                    " ทีวี Samsung หรือ LG, iPhone และคอมพิวเตอร์ ฟรี ไม่มีโฆษณา ไม่ต้องสมัครบัญชี",
        lang="Ralenti ใช้ภาษาเดียวกับทีวีของคุณ และแสดงไฮไลต์ในภาษานั้นก่อน เปลี่ยนทั้งสองอย่างได้ในการตั้งค่า",
        languages="ภาษา",
        h1="ไฮไลท์ทุกแมตช์ของคุณ <em>รวมไว้ในที่เดียว</em>",
        lead="ไม่ต้องไล่หาทีละช่องอีกต่อไป Ralenti รวบรวมไฮไลท์ที่ลีกและผู้ถ่ายทอดสดลงไว้บน YouTube"
             " สำหรับรายการที่คุณติดตาม ฟรี ไม่มีโฆษณา ไม่ต้องสมัครบัญชี",
        download="ดาวน์โหลดแอป",
        how="วิธีติดตั้ง",
        get_atv="สำหรับ Android TV และ Google TV ติดตั้งจากทีวีได้ในไม่กี่นาที",
        get_phone="สำหรับมือถือ Android ติดตั้งเสร็จในหนึ่งนาที",
        open="ดูเลย",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="ไม่ต้องติดตั้งอะไร Ralenti เปิดในเบราว์เซอร์ของทีวีได้เลย บุ๊กมาร์กไว้เพื่อกลับมาเปิดอีกครั้ง",
        get_ios="ไม่ต้องติดตั้งอะไร เปิด Ralenti ใน Safari แล้วแตะ <b>แชร์ → เพิ่มไปยังหน้าจอโฮม</b>",
        open_web="ดูในเบราว์เซอร์",
        or_web="หรือดูในเบราว์เซอร์",
        install_tv="ติดตั้งบนทีวีของฉัน",
        get_desk="สำหรับทีวี: พิมพ์ <code>ralenti.app/tv</code> ในเบราว์เซอร์ของทีวี (Samsung, LG)"
                 " หรือติดตั้งแอปบน Android TV",
        other="ใช้อุปกรณ์อื่นอยู่?",
        open_src="โอเพนซอร์ส ภายใต้<L>สัญญาอนุญาต MIT</L> อ่านได้บน <G>GitHub</G>",
        shot_alt="หน้าแรกของ Ralenti บนทีวี: แมตช์ล่าสุดแสดงขนาดใหญ่ ตามด้วยแถวของแต่ละลีก",
        leagues="เลือกรายการที่ติดตามและเรียงลำดับเองได้ บนทีวี รายการที่แข่งสัปดาห์นี้มีแถวของตัวเองในหน้าแรก บนมือถือมีตัวกรองตามรายการ",
        leagues_t="ลีกของคุณ",
        length="Ralenti รู้ว่าคุณดูจากที่ไหน «ประเทศของฉัน» แสดงสิ่งที่ดูได้ในประเทศคุณ «ทุกที่» เพิ่มส่วนที่เหลือพร้อมรูปกุญแจ",
        length_t="ประเทศของคุณ",
        lang_t="ภาษาของคุณ",
        version="เวอร์ชัน {v} · {n} MB",
        versions_alt="เวอร์ชันต่าง ๆ ของแมตช์ เรียงจากที่เหมาะกับคุณที่สุด",
        versions_cap="ทุกเวอร์ชันของแมตช์ เวอร์ชันที่เหมาะกับคุณที่สุดขึ้นก่อน",
        player_alt="การตั้งค่าการเล่น: เครื่องเล่น ความละเอียด คำบรรยาย",
        player_cap="วิดีโอเล่นในแอปเมื่อช่องอนุญาต ไม่เช่นนั้นจะเปิดใน YouTube คุณเลือกความละเอียดได้ และซ่อนผลการแข่งขันได้",
        cov="ฟุตบอล บาสเกตบอล รักบี้ และ MMA รวมกว่า {n} รายการ และเพิ่มขึ้นเรื่อย ๆ เมื่อเปิดครั้งแรก Ralenti จะเก็บรายการของประเทศคุณไว้ ส่วนรายการอื่นเพิ่มได้ในการตั้งค่า",
        cov_t="รายการแข่งขัน",
        phone="แอปเดียวกันติดตั้งบนมือถือ Android ได้ หน้าฟีดเรียงแมตช์ตามวัน มีตัวกรองตามลีกและตามรูปแบบ"
              " ในหน้าของแต่ละแมตช์ วิดีโออยู่ด้านบน เวอร์ชันอื่นอยู่ด้านล่าง หมุนมือถือเป็นแนวนอนเพื่อดูเต็มจอ",
        phone_t="บนมือถือก็ได้",
        feed_alt="ฟีดของ Ralenti บนมือถือ",
        feed_cap="ฟีด เรียงวันต่อวัน",
        game_alt="หน้าของแมตช์บนมือถือ: วิดีโออยู่ด้านบน เวอร์ชันอื่นอยู่ด้านล่าง",
        game_cap="หนึ่งแมตช์กับทุกเวอร์ชัน",
        web='บนทีวี Samsung หรือ LG เปิดเบราว์เซอร์แล้วพิมพ์ <code>ralenti.app/tv</code> Ralenti จะเปิดขึ้น ใช้รีโมตได้เลย บน iPhone โทรศัพท์ หรือคอมพิวเตอร์ ใช้ <code>ralenti.app/web</code>',
        web_t="เวอร์ชันเว็บ ไม่ต้องติดตั้ง",
        web_btn="เปิด ralenti.app/web",
        inst_t="ติดตั้ง Ralenti",
        inst_lead="เลือกอุปกรณ์ของคุณ แล้วทำตามขั้นตอนด้านล่าง",
        tv_t="บน Android TV หรือ Google TV",
        tv1="บนทีวี ติดตั้งแอป <b>Downloader</b> (โดย AFTVnews) จาก Play Store (บน Fire TV: จาก Amazon Appstore)",
        tv1_fire="บน Fire TV ติดตั้งแอป <b>Downloader</b> (โดย AFTVnews) จาก Amazon Appstore: ค้นหาคำว่า “Downloader”",
        tv4_fire="Fire TV จะถามว่าอนุญาตให้ Downloader ติดตั้งแอปหรือไม่ ซึ่งเป็นเรื่องปกติสำหรับแอปที่ไม่ได้มาจาก Appstore:"
                 " กดยอมรับ (การตั้งค่า → My Fire TV → ตัวเลือกสำหรับนักพัฒนา → ติดตั้งแอปที่ไม่รู้จัก → Downloader)",
        tv2="เปิด Downloader พิมพ์ <code>ralenti.app</code> ในช่องที่อยู่ แล้วกด <b>Go</b>",
        tv3="ในหน้านี้ เลือก <b>ดาวน์โหลดแอป</b>",
        tv4="Android จะถามว่าอนุญาตให้ Downloader ติดตั้งแอปหรือไม่ ซึ่งเป็นเรื่องปกติสำหรับแอปที่ไม่ได้มาจาก Play Store:"
            " กดยอมรับ (การตั้งค่า → แอป → ความปลอดภัย → แหล่งที่มาที่ไม่รู้จัก → Downloader)",
        tv5="กด <b>ติดตั้ง</b> แล้วกด <b>เปิด</b> พร้อมใช้งานทันที ลีกจะเลือกให้ตามประเทศของคุณ และ Ralenti ใช้ภาษาของคุณ เปลี่ยนได้ทุกเมื่อ",
        tv_other_t="วิธีอื่นสำหรับทีวี",
        tv_other1="<b>จากมือถือ</b>: ดาวน์โหลดไฟล์ลงมือถือ แล้วส่งไปที่ทีวีด้วยแอป “Send Files to TV”",
        tv_other2="<b>จากคอมพิวเตอร์</b>: เปิดการแก้ไขข้อบกพร่อง ADB บนทีวี แล้วใช้คำสั่ง <code>adb connect TV_IP</code>"
                  " และ <code>adb install ralenti.apk</code>",
        st_t="บนทีวี Samsung หรือ LG",
        st1="เปิดเบราว์เซอร์ของทีวี: <b>Internet</b> บน Samsung, <b>Web Browser</b> บน LG",
        st2="ในแถบที่อยู่ พิมพ์ <code>ralenti.app/tv</code> ด้วยรีโมต",
        st3="เพิ่มหน้านี้ในบุ๊กมาร์กของเบราว์เซอร์ ครั้งต่อไปเปิด Ralenti ได้ในสองคลิก",
        st4="พร้อมใช้งานทันที ลีกจะเลือกให้ตามประเทศของคุณ และ Ralenti ใช้ภาษาของคุณ เปลี่ยนได้ทุกเมื่อ",
        ios_t="บน iPhone หรือ iPad",
        io1="เปิด <code>ralenti.app/web</code> ใน Safari",
        io2="แตะ <b>แชร์</b> แล้วแตะ <b>เพิ่มไปยังหน้าจอโฮม</b>",
        io3="เปิด Ralenti จากไอคอนใหม่: แสดงผลเต็มจอเหมือนแอป",
        ph_t="บนมือถือ Android",
        ph1="บนมือถือ เปิด <code>ralenti.app</code> ในเบราว์เซอร์ แล้วเลือก <b>ดาวน์โหลดแอป</b>",
        ph2="เปิดไฟล์ที่ดาวน์โหลดมา Android จะขอให้อนุญาตเบราว์เซอร์ติดตั้งแอป: กดยอมรับ",
        ph3="กด <b>ติดตั้ง</b> แล้วกด <b>เปิด</b> พร้อมใช้งานทันที",
        desk_t="บนคอมพิวเตอร์",
        dk1="เปิด <code>ralenti.app/web</code> ในเบราว์เซอร์ ไม่ต้องติดตั้งอะไร",
        dk2="ถ้าจะดูบนทีวี ให้เลือกทีวีของคุณจากรายการด้านบนแทน",
        updates="Ralenti อัปเดตตัวเองจากในแอป เมื่อมีเวอร์ชันใหม่ ปุ่มสีเขียวจะปรากฏที่ด้านบนของหน้าแรก"
                " (หรือใน การตั้งค่า → เกี่ยวกับ) Android จะขอให้ยืนยัน และการตั้งค่าของคุณยังอยู่ครบ"
                " ครั้งแรกต้องอนุญาตให้ Ralenti ติดตั้งแอปก่อน",
        updates_t="การอัปเดต",
        lim_t="ควรรู้ก่อนเริ่มใช้",
        lim1="Ralenti ไม่ส่งการแจ้งเตือน: เปิดแอปเมื่อคุณอยากดูไฮไลท์ของวันนั้น",
        lim2="ไฮไลต์บางรายการจะเปิดใน YouTube ตามที่ช่องของคลิปนั้นกำหนด คือเปิดในแอป YouTube (หรือ SmartTube ถ้ามี) ส่วนเวอร์ชันเว็บจะเสนอให้เปิดที่นั่น",
        lim3="ไฮไลท์บางรายการดูได้เฉพาะในบางประเทศ Ralenti จะแสดงรายการที่คุณดูได้ขึ้นก่อน",
        vpn_t="แล้ว VPN มีไว้ทำอะไร?",
        vpn1="แมตช์ส่วนใหญ่ไม่ต้องใช้ แต่บางช่องจำกัดไฮไลท์ไว้เฉพาะบางประเทศ: จากประเทศไทย"
             " วิดีโอจากช่องในยุโรปหรืออเมริกาอาจถูกบล็อก",
        vpn2="เมื่อเป็นแบบนั้น Ralenti จะเปลี่ยนไปเล่นเวอร์ชันอื่นของแมตช์เดียวกันถ้ามี ถ้าไม่มี VPN"
             " จะส่งการเชื่อมต่อของคุณผ่านประเทศอื่น และวิดีโอจะเปิดได้เหมือนคุณอยู่ที่นั่น",
        vpn3="หน้า <b>VPN</b> ในแอปเปรียบเทียบบริการไว้สองสามเจ้า พร้อมลิงก์ไปยังเว็บไซต์ทางการ"
             " ตอนนี้ไม่มีลิงก์ใดเป็นลิงก์แอฟฟิลิเอต: Ralenti ไม่ได้รับเงินใด ๆ ถ้าวันหนึ่งเปลี่ยนไป"
             " หน้านั้นจะบอกไว้ที่บริการแต่ละเจ้า",
        who_t="ใครอยู่เบื้องหลัง Ralenti",
        who_lead="โปรเจกต์อิสระเล็ก ๆ ฟรีและไม่มีโฆษณา Ralenti ไม่ขออะไรจากคุณ และโค้ดทั้งหมดเปิดเผย:"
                 " คุณตรวจสอบคำสัญญาทุกข้อได้เอง",
        who_code="อ่านโค้ดบน GitHub",
        who_p1_t="อิสระ",
        who_p1="ไม่มีความเกี่ยวข้องกับลีก สโมสร ผู้ถ่ายทอดสด หรือ YouTube ไม่มีใครจ่ายเงินเพื่อให้ขึ้นก่อน",
        who_p2_t="ไม่เก็บข้อมูลของคุณ",
        who_p2="ไม่มีบัญชี ไม่ขออีเมล ไม่ขอเบอร์โทร การตั้งค่าของคุณอยู่ในเครื่องของคุณเท่านั้น",
        who_p3_t="แค่ประเทศ ไม่มีอะไรมากกว่านั้น",
        who_p3="เวอร์ชันเว็บถามแค่ว่าการเชื่อมต่อของคุณอยู่ประเทศไหน เพื่อรู้ว่าไฮไลท์ใดเล่นได้",
        who_p4_t="ตรงจาก YouTube",
        who_p4="Ralenti ไม่คัดลอกวิดีโอใด ๆ แต่เล่นวิดีโอที่ลีกและผู้ถ่ายทอดสดลงไว้บน YouTube ตามกฎของ YouTube",
        beta='Beta',
        who_ask_t="มีคำถาม เจอบั๊ก หรือมีไอเดีย?",
        who_ask="เขียนถึงเราบน GitHub คำถามและคำตอบเปิดเป็นสาธารณะ จึงช่วยทุกคนได้",
        who_ask_btn="ถามคำถาม",
        source="ซอร์สโค้ด",
        fonts="ฟอนต์ Big Shoulders และ Barlow ภายใต้สัญญาอนุญาต SIL Open Font License",
        news='มีอะไรใหม่',
        dev_atv="Android TV, Google TV",
        dev_desk="คอมพิวเตอร์",
        dev_ios="iPhone, iPad",
        dev_phone="มือถือ Android",
        dev_tv="ทีวี Samsung หรือ LG",
        sport_basketball="บาสเกตบอล",
        sport_football="ฟุตบอล",
        sport_rugby="รักบี้",
        sport_mma="MMA",
        sport_tennis="เทนนิส",
    ),
    "vi": dict(
        title="Ralenti, mọi video highlights trận đấu của bạn ở một nơi",
        description="Ralenti tập hợp video highlights mà các giải đấu và đài truyền hình đăng trên YouTube, xem"
                    " trên Android TV, điện thoại, TV Samsung hoặc LG, iPhone và máy tính. Miễn phí, không quảng"
                    " cáo, không cần tài khoản.",
        lang="Ralenti dùng ngôn ngữ của TV và ưu tiên video bằng ngôn ngữ đó. Cả hai đổi được trong Cài đặt.",
        languages="Ngôn ngữ",
        h1="Mọi highlights trận đấu của bạn, <em>ở cùng một nơi</em>",
        lead="Không còn phải tìm từng kênh một. Ralenti tập hợp video highlights mà các giải đấu và đài truyền"
             " hình đăng trên YouTube, cho các giải bạn theo dõi. Miễn phí, không quảng cáo, không cần tài khoản.",
        download="Tải ứng dụng",
        how="Cách cài đặt",
        get_atv="Cho Android TV và Google TV. Cài ngay trên TV trong vài phút.",
        get_phone="Cho điện thoại Android. Cài trong một phút.",
        open="Xem",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Không cần cài gì: Ralenti mở trong trình duyệt của TV. Lưu dấu trang để mở lại.",
        get_ios="Không cần cài gì: mở Ralenti trong Safari, rồi chọn <b>Chia sẻ → Thêm vào MH chính</b>.",
        open_web="Xem trên trình duyệt",
        or_web="hoặc xem trên trình duyệt",
        install_tv="Cài trên TV của tôi",
        get_desk="Cho TV của bạn: gõ <code>ralenti.app/tv</code> trong trình duyệt của TV (Samsung, LG), hoặc"
                 " cài ứng dụng trên Android TV.",
        other="Thiết bị khác?",
        open_src="Mã nguồn mở theo <L>giấy phép MIT</L>, xem trên <G>GitHub</G>",
        shot_alt="Màn hình chính của Ralenti trên TV: trận mới nhất hiển thị lớn, sau đó mỗi giải một hàng",
        leagues="Chọn các giải bạn theo dõi và thứ tự của chúng: trên TV, giải nào đá trong tuần này có một hàng ở trang chủ; trên điện thoại, mỗi giải một bộ lọc.",
        leagues_t="Giải đấu của bạn",
        length="Ralenti biết bạn xem từ đâu. « Nước tôi » hiện những gì xem được chỗ bạn, « Mọi nơi » thêm phần còn lại, kèm ổ khóa.",
        length_t="Quốc gia của bạn",
        lang_t="Ngôn ngữ của bạn",
        version="Phiên bản {v} · {n} MB",
        versions_alt="Các bản video của một trận, từ phù hợp nhất với bạn đến ít phù hợp nhất",
        versions_cap="Mọi bản video của một trận, bản hợp với bạn nhất ở đầu.",
        player_alt="Cài đặt phát video: trình phát, độ phân giải, phụ đề",
        player_cap="Video phát ngay trong ứng dụng khi kênh cho phép, nếu không thì mở trong YouTube. Bạn chọn độ phân giải, và có thể ẩn tỉ số.",
        cov="Bóng đá, bóng rổ, bóng bầu dục và MMA: hơn {n} giải đấu, và còn tiếp tục thêm. Lần đầu mở, Ralenti giữ các giải của nước bạn; bạn thêm các giải khác trong Cài đặt.",
        cov_t="Các giải đấu",
        phone="Cùng ứng dụng đó cài được trên điện thoại Android. Bảng tin xếp các trận theo ngày, có bộ lọc theo"
              " giải và theo định dạng. Ở trang của mỗi trận, video ở trên và các bản khác ở dưới. Xoay ngang"
              " điện thoại để xem toàn màn hình.",
        phone_t="Cả trên điện thoại",
        feed_alt="Bảng tin của Ralenti trên điện thoại",
        feed_cap="Bảng tin, theo từng ngày.",
        game_alt="Trang của một trận trên điện thoại: video ở trên, các bản khác ở dưới",
        game_cap="Một trận và mọi bản video của nó.",
        web='Trên TV Samsung hoặc LG, mở trình duyệt và gõ <code>ralenti.app/tv</code>: Ralenti mở ra, dùng điều khiển. Trên iPhone, điện thoại hoặc máy tính, hãy dùng <code>ralenti.app/web</code>.',
        web_t="Bản web, không cần cài đặt",
        web_btn="Mở ralenti.app/web",
        inst_t="Cài đặt Ralenti",
        inst_lead="Chọn thiết bị của bạn, các bước ở bên dưới.",
        tv_t="Trên Android TV hoặc Google TV",
        tv1="Trên TV, cài ứng dụng <b>Downloader</b> (của AFTVnews) từ Play Store (trên Fire TV: từ Amazon Appstore).",
        tv1_fire="Trên Fire TV, cài ứng dụng <b>Downloader</b> (của AFTVnews) từ Amazon Appstore: tìm “Downloader”.",
        tv4_fire="Fire TV hỏi có cho phép Downloader cài ứng dụng không. Điều này bình thường với ứng dụng ngoài"
                 " Appstore: hãy đồng ý (Cài đặt → My Fire TV → Tùy chọn nhà phát triển → Cài ứng dụng không rõ"
                 " nguồn → Downloader).",
        tv2="Mở Downloader, gõ <code>ralenti.app</code> vào ô địa chỉ, rồi chọn <b>Go</b>.",
        tv3="Trên trang này, chọn <b>Tải ứng dụng</b>.",
        tv4="Android hỏi có cho phép Downloader cài ứng dụng không. Điều này bình thường với ứng dụng ngoài Play"
            " Store: hãy đồng ý (Cài đặt → Ứng dụng → Bảo mật → Nguồn không xác định → Downloader).",
        tv5="Chọn <b>Cài đặt</b>, rồi <b>Mở</b>. Dùng được ngay: giải đấu được chọn theo quốc gia của bạn, và Ralenti dùng ngôn ngữ của bạn. Bạn đổi lúc nào cũng được.",
        tv_other_t="Trên TV, các cách khác",
        tv_other1="<b>Từ điện thoại</b>: tải tệp về điện thoại, rồi gửi sang TV bằng ứng dụng “Send Files to TV”.",
        tv_other2="<b>Từ máy tính</b>: bật gỡ lỗi ADB trên TV, rồi chạy <code>adb connect TV_IP</code> và"
                  " <code>adb install ralenti.apk</code>.",
        st_t="Trên TV Samsung hoặc LG",
        st1="Mở trình duyệt của TV: <b>Internet</b> trên Samsung, <b>Web Browser</b> trên LG.",
        st2="Trên thanh địa chỉ, dùng điều khiển gõ <code>ralenti.app/tv</code>.",
        st3="Thêm trang vào dấu trang của trình duyệt. Lần sau, Ralenti chỉ cách hai lần bấm.",
        st4="Dùng được ngay: giải đấu được chọn theo quốc gia của bạn, và Ralenti dùng ngôn ngữ của bạn. Bạn đổi lúc nào cũng được.",
        ios_t="Trên iPhone hoặc iPad",
        io1="Mở <code>ralenti.app/web</code> trong Safari.",
        io2="Chạm <b>Chia sẻ</b>, rồi <b>Thêm vào MH chính</b>.",
        io3="Mở Ralenti từ biểu tượng mới: ứng dụng hiện toàn màn hình, như một ứng dụng thật.",
        ph_t="Trên điện thoại Android",
        ph1="Trên điện thoại, mở <code>ralenti.app</code> trong trình duyệt và chọn <b>Tải ứng dụng</b>.",
        ph2="Mở tệp vừa tải. Android yêu cầu cho phép trình duyệt cài ứng dụng: hãy đồng ý.",
        ph3="Chọn <b>Cài đặt</b>, rồi <b>Mở</b>. Dùng được ngay.",
        desk_t="Trên máy tính",
        dk1="Mở <code>ralenti.app/web</code> trong trình duyệt. Không cần cài gì.",
        dk2="Để xem trên TV, hãy chọn TV của bạn trong danh sách phía trên.",
        updates="Ralenti tự cập nhật từ trong ứng dụng. Khi có phiên bản mới, một nút màu xanh lá hiện ở đầu màn"
                " hình chính (hoặc trong Cài đặt → Giới thiệu). Android yêu cầu bạn xác nhận, và các cài đặt của"
                " bạn vẫn được giữ. Lần đầu, bạn cần cho phép Ralenti cài ứng dụng.",
        updates_t="Cập nhật",
        lim_t="Nên biết trước khi bắt đầu",
        lim1="Ralenti không gửi thông báo: bạn mở ứng dụng khi muốn xem highlights trong ngày.",
        lim2="Một số video tóm tắt mở trong YouTube, theo yêu cầu của kênh: trong ứng dụng YouTube (hoặc SmartTube nếu bạn có); bản web sẽ đề nghị mở ở đó.",
        lim3="Một số highlights chỉ xem được ở vài quốc gia. Ralenti đưa những video bạn xem được lên trước.",
        vpn_t="Vậy VPN để làm gì?",
        vpn1="Với hầu hết các trận, bạn không cần. Nhưng một số kênh chỉ cho xem highlights ở vài quốc gia: từ"
             " Việt Nam, video của một kênh châu Âu hay Mỹ có thể bị chặn.",
        vpn2="Khi đó, Ralenti chuyển sang một bản khác của cùng trận nếu có. Nếu không, VPN đưa kết nối của bạn"
             " qua một quốc gia khác, và video mở được như thể bạn đang ở đó.",
        vpn3="Màn hình <b>VPN</b> của ứng dụng so sánh vài dịch vụ và dẫn đến trang chính thức của họ. Hiện không"
             " liên kết nào là liên kết tiếp thị: Ralenti không nhận được gì. Nếu điều đó thay đổi, màn hình sẽ"
             " ghi rõ ở từng dịch vụ liên quan.",
        who_t="Ai đứng sau Ralenti",
        who_lead="Một dự án độc lập nhỏ, miễn phí và không quảng cáo. Ralenti không đòi hỏi gì ở bạn, và toàn bộ"
                 " mã nguồn đều công khai: bạn có thể tự kiểm chứng từng lời hứa này.",
        who_code="Đọc mã nguồn trên GitHub",
        who_p1_t="Độc lập",
        who_p1="Không liên quan đến giải đấu, câu lạc bộ, đài truyền hình hay YouTube nào. Không ai trả tiền để"
               " được hiện trước.",
        who_p2_t="Không gì về bạn",
        who_p2="Không tài khoản, không email, không số điện thoại. Cài đặt của bạn ở lại trên thiết bị của bạn.",
        who_p3_t="Chỉ quốc gia của bạn",
        who_p3="Bản web chỉ hỏi kết nối của bạn ở quốc gia nào, để biết highlights nào xem được ở đó.",
        who_p4_t="Lấy thẳng từ YouTube",
        who_p4="Ralenti không sao chép video nào: ứng dụng phát các video mà giải đấu và đài truyền hình đăng"
               " trên YouTube, theo quy định của YouTube.",
        beta='Beta',
        who_ask_t="Câu hỏi, lỗi, ý tưởng?",
        who_ask="Hãy viết cho chúng tôi trên GitHub. Câu hỏi và câu trả lời đều công khai, nên giúp được mọi người.",
        who_ask_btn="Đặt câu hỏi",
        source="mã nguồn",
        fonts="Phông chữ Big Shoulders và Barlow theo giấy phép SIL Open Font License",
        news='Có gì mới',
        dev_atv="Android TV, Google TV",
        dev_desk="Máy tính",
        dev_ios="iPhone, iPad",
        dev_phone="Điện thoại Android",
        dev_tv="TV Samsung hoặc LG",
        sport_basketball="Bóng rổ",
        sport_football="Bóng đá",
        sport_rugby="Bóng bầu dục",
        sport_mma="MMA",
        sport_tennis="Quần vợt",
    ),
    "nl": dict(
        title="Ralenti, alle samenvattingen van je wedstrijden op één plek",
        description="Ralenti verzamelt de samenvattingen die competities en zenders op YouTube zetten, op "
                    "Android TV, telefoon, Samsung- of LG-tv, iPhone en computer. Gratis, zonder reclame, "
                    "zonder account.",
        lang="Ralenti spreekt die van je tv en zet samenvattingen in die taal vooraan. Beide verander je in Instellingen.",
        languages="Taal",
        h1="Alle samenvattingen van je wedstrijden, <em>op één plek</em>",
        lead="Nooit meer kanaal voor kanaal zoeken. Ralenti verzamelt de samenvattingen die competities en "
             "zenders op YouTube zetten, voor de competities die jij volgt. Gratis, zonder reclame, zonder account.",
        download="Download de app",
        how="Zo installeer je hem",
        get_atv="Voor Android TV en Google TV. Installeer hem in een paar minuten vanaf de tv.",
        get_phone="Voor Android-telefoons. Installeren duurt een minuut.",
        open="Kijken",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Niets te installeren: Ralenti opent in de browser van de tv. Zet hem bij je bladwijzers om "
               "hem terug te vinden.",
        get_ios="Niets te installeren: open Ralenti in Safari en kies dan <b>Deel → Zet op beginscherm</b>.",
        open_web="Kijken in de browser",
        or_web="of kijk in de browser",
        install_tv="Installeren op mijn tv",
        get_desk="Voor je tv: typ <code>ralenti.app/tv</code> in de browser van de tv (Samsung, LG), of "
                 "installeer de app op Android TV.",
        other="Een ander apparaat?",
        open_src="Open source onder de <L>MIT-licentie</L>, op <G>GitHub</G>",
        shot_alt="Het startscherm van Ralenti op een tv: de laatste wedstrijd groot, daarna een rij per competitie",
        leagues="Kies je competities en hun volgorde: op de tv een rij op het startscherm voor de competities die deze week speelden, op de telefoon een filter per competitie.",
        leagues_t="Jouw competities",
        length="Ralenti ziet waar je vandaan kijkt. „Mijn land” toont wat bij jou speelt, „Overal” voegt de rest toe, met een slotje.",
        length_t="Je land",
        lang_t="Jouw taal",
        version="Versie {v} · {n} MB",
        versions_alt="De versies van een wedstrijd, van de beste voor jou tot de minst geschikte",
        versions_cap="Alle versies van een wedstrijd, de beste voor jou eerst.",
        player_alt="Afspeelinstellingen: speler, resolutie, ondertitels",
        player_cap="Video’s spelen in de app af als het kanaal dat toestaat, anders in YouTube. Jij kiest de resolutie, en je kunt de uitslagen verbergen.",
        cov="Voetbal, basketbal, rugby en MMA: meer dan {n} competities, en er komen er meer bij. De eerste keer houdt Ralenti die van jouw land; de andere voeg je toe in Instellingen.",
        cov_t="De competities",
        phone="Dezelfde app werkt op een Android-telefoon. De feed zet de wedstrijden per dag, met een filter "
              "per competitie en per vorm. Op de pagina van een wedstrijd staat de video bovenaan en de andere "
              "versies eronder. Draai de telefoon om op volledig scherm te kijken.",
        phone_t="Ook op je telefoon",
        feed_alt="De feed van Ralenti op een telefoon",
        feed_cap="De feed, dag per dag.",
        game_alt="De pagina van een wedstrijd op een telefoon: de video bovenaan, de versies eronder",
        game_cap="Een wedstrijd en al zijn versies.",
        web='Op een Samsung- of LG-tv open je de browser en typ je <code>ralenti.app/tv</code>: Ralenti opent, met de afstandsbediening. Op een iPhone, een telefoon of een computer is het <code>ralenti.app/web</code>.',
        web_t="De webversie, niets te installeren",
        web_btn="Open ralenti.app/web",
        inst_t="Ralenti installeren",
        inst_lead="Kies je apparaat, de stappen volgen.",
        tv_t="Op Android TV of Google TV",
        tv1="Installeer op de tv de app <b>Downloader</b> (van AFTVnews) uit de Play Store (op Fire TV: de Amazon Appstore).",
        tv1_fire='Installeer op de Fire TV de app <b>Downloader</b> (van AFTVnews) uit de Amazon Appstore: zoek op “Downloader”.',
        tv4_fire='Fire TV vraagt of Downloader apps mag installeren. Dat is normaal voor een app van buiten de Appstore: sta het toe (Instellingen → Mijn Fire TV → Opties voor ontwikkelaars → Onbekende apps installeren → Downloader).',
        tv2="Open Downloader, typ <code>ralenti.app</code> in het adresveld en kies <b>Go</b>.",
        tv3="Kies op deze pagina <b>Download de app</b>.",
        tv4="Android vraagt of Downloader apps mag installeren. Dat is normaal voor een app van buiten de Play "
            "Store: sta het toe (Instellingen → Apps → Beveiliging → Onbekende bronnen → Downloader).",
        tv5="<b>Installeren</b>, dan <b>Openen</b>. Je bent meteen klaar: je competities worden gekozen op basis van je land, en Ralenti spreekt jouw taal. Je verandert alles wanneer je wilt.",
        tv_other_t="Op de tv, andere manieren",
        tv_other1="<b>Vanaf een telefoon</b>: download het bestand op de telefoon en stuur het naar de tv met de "
                  "app “Send Files to TV”.",
        tv_other2="<b>Vanaf een computer</b>: zet ADB-foutopsporing aan op de tv, dan <code>adb connect TV_IP</code>"
                  " en <code>adb install ralenti.apk</code>.",
        st_t="Op een Samsung- of LG-tv",
        st1="Open de browser van de tv: <b>Internet</b> op Samsung, <b>Webbrowser</b> op LG.",
        st2="Typ met de afstandsbediening <code>ralenti.app/tv</code> in de adresbalk.",
        st3="Zet de pagina bij de bladwijzers van de browser. De volgende keer is Ralenti twee klikken ver.",
        st4="Je bent meteen klaar: je competities worden gekozen op basis van je land, en Ralenti spreekt jouw taal. Je verandert alles wanneer je wilt.",
        ios_t="Op iPhone of iPad",
        io1="Open <code>ralenti.app/web</code> in Safari.",
        io2="Tik op <b>Deel</b> en dan op <b>Zet op beginscherm</b>.",
        io3="Open Ralenti met het nieuwe icoon: hij opent op volledig scherm, als een app.",
        ph_t="Op een Android-telefoon",
        ph1="Open op de telefoon <code>ralenti.app</code> in de browser en kies <b>Download de app</b>.",
        ph2="Open het gedownloade bestand. Android vraagt je de browser apps te laten installeren: sta het toe.",
        ph3="<b>Installeren</b>, dan <b>Openen</b>. Je bent meteen klaar.",
        desk_t="Op een computer",
        dk1="Open <code>ralenti.app/web</code> in je browser. Niets te installeren.",
        dk2="Om op de tv te kijken, kies je hierboven liever je tv in de lijst.",
        updates="Ralenti werkt zichzelf bij vanuit de app. Als er een versie uitkomt, verschijnt bovenaan het "
                "startscherm een groene knop (of in Instellingen → Over). Android vraagt je te bevestigen, en je "
                "instellingen blijven. De eerste keer moet je Ralenti toestaan apps te installeren.",
        updates_t="Updates",
        lim_t="Goed om te weten voor je begint",
        lim1="Ralenti stuurt geen meldingen: je opent hem wanneer je de samenvattingen van de dag wilt zien.",
        lim2="Een paar samenvattingen openen in YouTube, op verzoek van hun kanaal: in de YouTube-app (of SmartTube als je die hebt); de webversie stelt voor ze daar te openen.",
        lim3="Sommige samenvattingen spelen maar in een paar landen. Ralenti laat je eerst zien wat je kunt bekijken.",
        vpn_t="En waar dient een vpn voor?",
        vpn1="Voor de meeste wedstrijden heb je er geen nodig. Maar sommige kanalen houden hun samenvattingen "
             "voor een paar landen: vanuit Nederland kan een video van een Amerikaans kanaal geblokkeerd zijn.",
        vpn2="Als dat gebeurt, gaat Ralenti naar een andere versie van dezelfde wedstrijd als die er is. Zo niet,"
             " dan stuurt een vpn je verbinding via een ander land, en opent de video alsof je daar was.",
        vpn3='Het scherm <b>VPN</b> van de app vergelijkt een paar aanbiedingen en linkt naar hun officiële sites. Vandaag is geen van die links een affiliatelink: Ralenti verdient er niets aan. Verandert dat, dan zegt het scherm het bij elke betrokken aanbieding.',
        who_t="Wie zit er achter Ralenti",
        who_lead='Een klein onafhankelijk project, gratis en zonder reclame. Ralenti vraagt je niets, en al zijn code is openbaar: je kunt elk van deze beloftes nagaan.',
        who_code='Lees de code op GitHub',
        who_p1_t='Onafhankelijk',
        who_p1='Geen banden met een competitie, club, zender of YouTube. Niemand betaalt om vooraan te staan.',
        who_p2_t='Niets over jou',
        who_p2='Geen account, geen e-mail, geen telefoonnummer. Je instellingen blijven op je apparaat.',
        who_p3_t='Je land, meer niet',
        who_p3='De webversie vraagt alleen in welk land je verbinding is, om te weten welke samenvattingen daar spelen.',
        who_p4_t='Rechtstreeks van YouTube',
        who_p4='Ralenti kopieert geen enkele video: hij speelt die af die competities en zenders op YouTube zetten, volgens de regels van YouTube.',
        beta='Beta',
        who_ask_t='Een vraag, een bug, een idee?',
        who_ask='Schrijf ons op GitHub. Vragen en antwoorden blijven openbaar, zo helpen ze iedereen.',
        who_ask_btn='Stel je vraag',
        source="broncode",
        fonts="Lettertypen Big Shoulders en Barlow onder de SIL Open Font License",
        news='Wat is er nieuw',
        dev_atv="Android TV, Google TV",
        dev_desk="Computer",
        dev_ios="iPhone, iPad",
        dev_phone="Android-telefoon",
        dev_tv="Samsung- of LG-tv",
        sport_basketball="Basketbal",
        sport_football="Voetbal",
        sport_rugby="Rugby",
        sport_mma="MMA",
        sport_tennis="Tennis",
    ),
    "tr": dict(
        title="Ralenti, maçlarının tüm özetleri tek bir yerde",
        description="Ralenti, liglerin ve yayıncıların YouTube’a yüklediği özetleri bir araya getirir: Android "
                    "TV, telefon, Samsung veya LG televizyon, iPhone ve bilgisayarda. Ücretsiz, reklamsız, "
                    "hesapsız.",
        lang="Ralenti TV’nin dilini konuşur ve önce o dildeki özetleri gösterir. İkisi de Ayarlar’dan değişir.",
        languages="Dil",
        h1="Maçlarının tüm özetleri, <em>tek bir yerde</em>",
        lead="Artık kanal kanal aramak yok. Ralenti, liglerin ve yayıncıların YouTube’a yüklediği özetleri, "
             "takip ettiğin turnuvalar için bir araya getirir. Ücretsiz, reklamsız, hesapsız.",
        download="Uygulamayı indir",
        how="Nasıl kurulur",
        get_atv="Android TV ve Google TV için. Televizyondan birkaç dakikada kurulur.",
        get_phone="Android telefonlar için. Bir dakikada kurulur.",
        open="İzle",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Kurulacak bir şey yok: Ralenti televizyonun tarayıcısında açılır. Tekrar bulmak için yer "
               "imlerine ekle.",
        get_ios="Kurulacak bir şey yok: Ralenti’yi Safari’de aç, sonra <b>Paylaş → Ana Ekrana Ekle</b>.",
        open_web="Tarayıcıda izle",
        or_web="ya da tarayıcıda izle",
        install_tv="Televizyonuma kur",
        get_desk="Televizyonun için: tarayıcısına <code>ralenti.app/tv</code> yaz (Samsung, LG) ya da "
                 "uygulamayı Android TV’ye kur.",
        other="Başka bir cihaz mı?",
        open_src="<L>MIT lisanslı</L> açık kaynak, <G>GitHub</G>’da",
        shot_alt="Ralenti’nin televizyondaki ana ekranı: en son maç büyük, ardından her turnuva için bir satır",
        leagues="Turnuvalarını ve sıralarını seç: televizyonda bu hafta oynayan her turnuva ana ekranda bir sıra alır, telefonda her turnuva için bir filtre var.",
        leagues_t="Senin turnuvaların",
        length="Ralenti nereden izlediğini görür. « Ülkem » senin ülkende oynayanları gösterir, « Her yer » geri kalanını da ekler, kilit simgesiyle.",
        length_t="Ülken",
        lang_t="Senin dilin",
        version="Sürüm {v} · {n} MB",
        versions_alt="Bir maçın versiyonları, sana en uygun olandan en az uygun olana",
        versions_cap="Bir maçın tüm versiyonları, sana en uygun olan önce.",
        player_alt="Oynatma ayarları: oynatıcı, çözünürlük, altyazı",
        player_cap="Videolar, kanal izin verdiğinde uygulamada, aksi halde YouTube’da oynar. Çözünürlüğü sen seçersin, skorları da gizleyebilirsin.",
        cov="Futbol, basketbol, ragbi ve MMA: {n}+ turnuva, ve artıyor. Uygulamayı ilk açtığında Ralenti ülkenin turnuvalarını tutar; diğerlerini Ayarlar’dan eklersin.",
        cov_t="Turnuvalar",
        phone="Aynı uygulama Android telefona da kurulur. Akış maçları güne göre sıralar, her turnuva ve her biçim "
              "için bir filtreyle. Bir maçın sayfasında video üstte, diğer versiyonlar altta. Tam ekran izlemek "
              "için telefonu yan çevir.",
        phone_t="Telefonunda da",
        feed_alt="Ralenti’nin telefondaki akışı",
        feed_cap="Akış, gün gün.",
        game_alt="Telefonda bir maçın sayfası: video üstte, versiyonlar altta",
        game_cap="Bir maç ve tüm versiyonları.",
        web='Samsung veya LG televizyonda tarayıcıyı açıp <code>ralenti.app/tv</code> yaz: Ralenti kumandayla açılır. iPhone’da, telefonda ya da bilgisayarda adres <code>ralenti.app/web</code>.',
        web_t="Web sürümü, kurulacak bir şey yok",
        web_btn="ralenti.app/web’yi aç",
        inst_t="Ralenti’yi kur",
        inst_lead="Cihazını seç, adımlar ardından gelir.",
        tv_t="Android TV veya Google TV’de",
        tv1="Televizyonda Play Store’dan (Fire TV’de: Amazon Appstore) <b>Downloader</b> uygulamasını (AFTVnews) kur.",
        tv1_fire='Fire TV’de Amazon Appstore’dan <b>Downloader</b> uygulamasını (AFTVnews) kur: “Downloader” diye ara.',
        tv4_fire='Fire TV, Downloader’ın uygulama kurmasına izin verip vermediğini sorar. Appstore dışından bir uygulama için bu normaldir: kabul et (Ayarlar → Fire TV’m → Geliştirici seçenekleri → Bilinmeyen uygulamaları yükle → Downloader).',
        tv2="Downloader’ı aç, adres alanına <code>ralenti.app</code> yaz, sonra <b>Go</b>.",
        tv3="Bu sayfada <b>Uygulamayı indir</b>’i seç.",
        tv4="Android, Downloader’ın uygulama kurmasına izin verip vermediğini sorar. Play Store dışından bir "
            "uygulama için bu normaldir: kabul et (Ayarlar → Uygulamalar → Güvenlik → Bilinmeyen kaynaklar → Downloader).",
        tv5="<b>Yükle</b>, sonra <b>Aç</b>. Hemen hazırsın: turnuvaların ülkene göre seçilir, Ralenti de senin dilini konuşur. İstediğin zaman hepsini değiştirebilirsin.",
        tv_other_t="Televizyonda başka yollar",
        tv_other1="<b>Telefondan</b>: dosyayı telefona indir, sonra “Send Files to TV” uygulamasıyla "
                  "televizyona gönder.",
        tv_other2="<b>Bilgisayardan</b>: televizyonda ADB hata ayıklamayı aç, sonra <code>adb connect TV_IP</code>"
                  " ve <code>adb install ralenti.apk</code>.",
        st_t="Samsung veya LG televizyonda",
        st1="Televizyonun tarayıcısını aç: Samsung’da <b>Internet</b>, LG’de <b>Web Tarayıcı</b>.",
        st2="Adres çubuğuna kumandayla <code>ralenti.app/tv</code> yaz.",
        st3="Sayfayı tarayıcının yer imlerine ekle. Bir dahaki sefere Ralenti iki tık uzağında.",
        st4="Hemen hazırsın: turnuvaların ülkene göre seçilir, Ralenti de senin dilini konuşur. İstediğin zaman hepsini değiştirebilirsin.",
        ios_t="iPhone veya iPad’de",
        io1="Safari’de <code>ralenti.app/web</code> adresini aç.",
        io2="<b>Paylaş</b>’a, sonra <b>Ana Ekrana Ekle</b>’ye dokun.",
        io3="Ralenti’yi yeni simgesinden aç: bir uygulama gibi tam ekran açılır.",
        ph_t="Android telefonda",
        ph1="Telefonda tarayıcıda <code>ralenti.app</code> adresini aç ve <b>Uygulamayı indir</b>’i seç.",
        ph2="İndirilen dosyayı aç. Android, tarayıcının uygulama kurmasına izin vermeni ister: kabul et.",
        ph3="<b>Yükle</b>, sonra <b>Aç</b>. Hemen hazırsın.",
        desk_t="Bilgisayarda",
        dk1="Tarayıcında <code>ralenti.app/web</code> adresini aç. Kurulacak bir şey yok.",
        dk2="Televizyonda izlemek için yukarıdaki listeden televizyonunu seç.",
        updates="Ralenti kendini uygulamanın içinden günceller. Yeni bir sürüm çıktığında ana ekranın üstünde "
                "(veya Ayarlar → Hakkında’da) yeşil bir düğme belirir. Android onaylamanı ister ve ayarların "
                "korunur. İlk seferde Ralenti’nin uygulama kurmasına izin vermen gerekir.",
        updates_t="Güncellemeler",
        lim_t="Başlamadan önce bilmen gerekenler",
        lim1="Ralenti bildirim göndermez: günün özetlerini görmek istediğinde onu açarsın.",
        lim2="Birkaç özet, kanalının isteğiyle YouTube’da açılır: YouTube uygulamasında (ya da varsa SmartTube’da); web sürümü onları orada açmayı önerir.",
        lim3="Bazı özetler yalnızca birkaç ülkede oynar. Ralenti önce izleyebileceklerini gösterir.",
        vpn_t="Peki VPN ne işe yarar?",
        vpn1="Çoğu maç için gerekmez. Ama bazı kanallar özetlerini birkaç ülkeyle sınırlar: Türkiye’den, "
             "Amerikan bir kanalın videosu engellenmiş olabilir.",
        vpn2="Böyle olduğunda Ralenti, varsa aynı maçın başka bir versiyonuna geçer. Yoksa bir VPN bağlantını "
             "başka bir ülke üzerinden geçirir ve video oradaymışsın gibi açılır.",
        vpn3='Uygulamanın <b>VPN</b> ekranı birkaç teklifi karşılaştırır ve resmî sitelerine bağlantı verir. Bugün bu bağlantıların hiçbiri satış ortaklığı bağlantısı değil: Ralenti hiçbir şey kazanmaz. Bu değişirse, ekran bunu ilgili her teklifte belirtir.',
        who_t="Ralenti’nin arkasında kim var",
        who_lead='Küçük, bağımsız, ücretsiz ve reklamsız bir proje. Ralenti senden hiçbir şey istemez ve tüm kodu herkese açıktır: bu sözlerin her birini kontrol edebilirsin.',
        who_code='Kodu GitHub’da oku',
        who_p1_t='Bağımsız',
        who_p1='Hiçbir lig, kulüp, yayıncı ya da YouTube ile bağı yok. Kimse önde görünmek için para ödemez.',
        who_p2_t='Senin hakkında hiçbir şey',
        who_p2='Hesap yok, e-posta yok, telefon numarası yok. Ayarların cihazında kalır.',
        who_p3_t='Ülken, o kadar',
        who_p3='Web sürümü yalnızca bağlantının hangi ülkede olduğunu sorar, orada hangi özetlerin oynadığını bilmek için.',
        who_p4_t='Doğrudan YouTube’dan',
        who_p4='Ralenti hiçbir videoyu kopyalamaz: liglerin ve yayıncıların YouTube’a yüklediklerini, YouTube’un kurallarına göre oynatır.',
        beta='Beta',
        who_ask_t='Bir soru, bir hata, bir fikir mi?',
        who_ask='Bize GitHub’da yaz. Sorular ve yanıtlar herkese açık kalır, böylece herkese yardımcı olur.',
        who_ask_btn='Sorunu sor',
        source="kaynak kodu",
        fonts="Big Shoulders ve Barlow yazı tipleri SIL Open Font License kapsamında",
        news='Yenilikler',
        dev_atv="Android TV, Google TV",
        dev_desk="Bilgisayar",
        dev_ios="iPhone, iPad",
        dev_phone="Android telefon",
        dev_tv="Samsung veya LG TV",
        sport_basketball="Basketbol",
        sport_football="Futbol",
        sport_rugby="Ragbi",
        sport_mma="MMA",
        sport_tennis="Tenis",
    ),
    "el": dict(
        title="Ralenti, όλα τα στιγμιότυπα των αγώνων σου σε ένα σημείο",
        description="Το Ralenti συγκεντρώνει τα στιγμιότυπα που ανεβάζουν στο YouTube οι λίγκες και οι "
                    "σταθμοί, σε Android TV, κινητό, τηλεόραση Samsung ή LG, iPhone και υπολογιστή. Δωρεάν, "
                    "χωρίς διαφημίσεις, χωρίς λογαριασμό.",
        lang="Το Ralenti μιλά τη γλώσσα της τηλεόρασής σου και βάζει πρώτα τα στιγμιότυπα σε αυτή τη γλώσσα. Και τα δύο αλλάζουν στις Ρυθμίσεις.",
        languages="Γλώσσα",
        h1="Όλα τα στιγμιότυπα των αγώνων σου, <em>σε ένα σημείο</em>",
        lead="Τέλος το ψάξιμο κανάλι με κανάλι. Το Ralenti συγκεντρώνει τα στιγμιότυπα που ανεβάζουν στο "
             "YouTube οι λίγκες και οι σταθμοί, για τις διοργανώσεις που παρακολουθείς. Δωρεάν, χωρίς "
             "διαφημίσεις, χωρίς λογαριασμό.",
        download="Κατέβασε την εφαρμογή",
        how="Πώς να την εγκαταστήσεις",
        get_atv="Για Android TV και Google TV. Εγκαθίσταται από την τηλεόραση σε λίγα λεπτά.",
        get_phone="Για κινητά Android. Εγκαθίσταται σε ένα λεπτό.",
        open="Δες",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Τίποτα για εγκατάσταση: το Ralenti ανοίγει στον browser της τηλεόρασης. Βάλ’ το στους "
               "σελιδοδείκτες για να το ξαναβρίσκεις.",
        get_ios="Τίποτα για εγκατάσταση: άνοιξε το Ralenti στο Safari, μετά <b>Κοινοποίηση → Προσθήκη στην "
                "οθόνη Αφετηρίας</b>.",
        open_web="Δες το στον browser",
        or_web="ή δες το στον browser",
        install_tv="Εγκατάσταση στην τηλεόρασή μου",
        get_desk="Για την τηλεόρασή σου: πληκτρολόγησε <code>ralenti.app/tv</code> στον browser της (Samsung, "
                 "LG) ή εγκατάστησε την εφαρμογή σε Android TV.",
        other="Άλλη συσκευή;",
        open_src="Ανοιχτός κώδικας με <L>άδεια MIT</L>, στο <G>GitHub</G>",
        shot_alt="Η αρχική οθόνη του Ralenti σε τηλεόραση: ο τελευταίος αγώνας σε μεγάλο μέγεθος, μετά μία "
                 "σειρά ανά λίγκα",
        leagues="Διάλεξε τις διοργανώσεις σου και τη σειρά τους: στην τηλεόραση, μια σειρά στην αρχική για όσες έπαιξαν αυτή την εβδομάδα· στο κινητό, ένα φίλτρο ανά διοργάνωση.",
        leagues_t="Οι λίγκες σου",
        length="Το Ralenti βλέπει από πού παρακολουθείς. «Η χώρα μου» δείχνει ό,τι παίζει εκεί που είσαι, το «Παντού» προσθέτει τα υπόλοιπα, με λουκέτο.",
        length_t="Η χώρα σου",
        lang_t="Η γλώσσα σου",
        version="Έκδοση {v} · {n} MB",
        versions_alt="Οι εκδόσεις ενός αγώνα, από την καλύτερη για σένα ως τη λιγότερο κατάλληλη",
        versions_cap="Όλες οι εκδόσεις ενός αγώνα, πρώτα η καλύτερη για σένα.",
        player_alt="Ρυθμίσεις αναπαραγωγής: πρόγραμμα αναπαραγωγής, ανάλυση, υπότιτλοι",
        player_cap="Τα βίντεο παίζουν μέσα στην εφαρμογή όταν το επιτρέπει το κανάλι, αλλιώς στο YouTube. Διαλέγεις την ανάλυση, και μπορείς να κρύψεις τα σκορ.",
        cov="Ποδόσφαιρο, μπάσκετ, ράγκμπι και MMA: πάνω από {n} διοργανώσεις, και συνεχίζουμε. Την πρώτη φορά, το Ralenti κρατά αυτές της χώρας σου· τις άλλες τις προσθέτεις στις Ρυθμίσεις.",
        cov_t="Οι διοργανώσεις",
        phone="Η ίδια εφαρμογή εγκαθίσταται σε κινητό Android. Η ροή ταξινομεί τους αγώνες ανά ημέρα, με ένα "
              "φίλτρο ανά λίγκα και ανά μορφή. Στη σελίδα ενός αγώνα, το βίντεο είναι πάνω και οι άλλες "
              "εκδόσεις από κάτω. Γύρισε το κινητό οριζόντια για πλήρη οθόνη.",
        phone_t="Και στο κινητό σου",
        feed_alt="Η ροή του Ralenti σε κινητό",
        feed_cap="Η ροή, μέρα με τη μέρα.",
        game_alt="Η σελίδα ενός αγώνα σε κινητό: το βίντεο πάνω, οι εκδόσεις από κάτω",
        game_cap="Ένας αγώνας και όλες οι εκδόσεις του.",
        web='Σε τηλεόραση Samsung ή LG, άνοιξε τον browser και πληκτρολόγησε <code>ralenti.app/tv</code>: το Ralenti ανοίγει, με το τηλεχειριστήριο. Σε iPhone, κινητό ή υπολογιστή, είναι το <code>ralenti.app/web</code>.',
        web_t="Η έκδοση web, τίποτα για εγκατάσταση",
        web_btn="Άνοιξε το ralenti.app/web",
        inst_t="Εγκατάσταση του Ralenti",
        inst_lead="Διάλεξε τη συσκευή σου, τα βήματα ακολουθούν.",
        tv_t="Σε Android TV ή Google TV",
        tv1="Στην τηλεόραση, εγκατάστησε την εφαρμογή <b>Downloader</b> (της AFTVnews) από το Play Store (σε Fire TV: το Amazon Appstore).",
        tv1_fire='Στο Fire TV, εγκατάστησε την εφαρμογή <b>Downloader</b> (της AFTVnews) από το Amazon Appstore: αναζήτησε «Downloader».',
        tv4_fire='Το Fire TV ρωτά αν το Downloader μπορεί να εγκαθιστά εφαρμογές. Είναι φυσιολογικό για εφαρμογή εκτός Appstore: αποδέξου (Ρυθμίσεις → Το Fire TV μου → Επιλογές για προγραμματιστές → Εγκατάσταση άγνωστων εφαρμογών → Downloader).',
        tv2="Άνοιξε το Downloader, πληκτρολόγησε <code>ralenti.app</code> στο πεδίο διεύθυνσης και πάτησε <b>Go</b>.",
        tv3="Σε αυτή τη σελίδα, διάλεξε <b>Κατέβασε την εφαρμογή</b>.",
        tv4="Το Android ρωτά αν το Downloader μπορεί να εγκαθιστά εφαρμογές. Είναι φυσιολογικό για εφαρμογή "
            "εκτός Play Store: αποδέξου (Ρυθμίσεις → Εφαρμογές → Ασφάλεια → Άγνωστες πηγές → Downloader).",
        tv5="<b>Εγκατάσταση</b>, μετά <b>Άνοιγμα</b>. Είσαι αμέσως έτοιμος: οι διοργανώσεις σου επιλέγονται με βάση τη χώρα σου, και το Ralenti μιλά τη γλώσσα σου. Αλλάζεις ό,τι θέλεις, όποτε θέλεις.",
        tv_other_t="Στην τηλεόραση, άλλοι τρόποι",
        tv_other1="<b>Από κινητό</b>: κατέβασε το αρχείο στο κινητό και στείλ’ το στην τηλεόραση με την "
                  "εφαρμογή «Send Files to TV».",
        tv_other2="<b>Από υπολογιστή</b>: ενεργοποίησε τον εντοπισμό σφαλμάτων ADB στην τηλεόραση, μετά "
                  "<code>adb connect TV_IP</code> και <code>adb install ralenti.apk</code>.",
        st_t="Σε τηλεόραση Samsung ή LG",
        st1="Άνοιξε τον browser της τηλεόρασης: <b>Internet</b> στη Samsung, <b>Web Browser</b> στην LG.",
        st2="Στη γραμμή διευθύνσεων, πληκτρολόγησε <code>ralenti.app/tv</code> με το τηλεχειριστήριο.",
        st3="Πρόσθεσε τη σελίδα στους σελιδοδείκτες του browser. Την επόμενη φορά, το Ralenti είναι δύο κλικ μακριά.",
        st4="Είσαι αμέσως έτοιμος: οι διοργανώσεις σου επιλέγονται με βάση τη χώρα σου, και το Ralenti μιλά τη γλώσσα σου. Αλλάζεις ό,τι θέλεις, όποτε θέλεις.",
        ios_t="Σε iPhone ή iPad",
        io1="Άνοιξε το <code>ralenti.app/web</code> στο Safari.",
        io2="Πάτησε <b>Κοινοποίηση</b>, μετά <b>Προσθήκη στην οθόνη Αφετηρίας</b>.",
        io3="Άνοιξε το Ralenti από το νέο του εικονίδιο: εμφανίζεται σε πλήρη οθόνη, σαν εφαρμογή.",
        ph_t="Σε κινητό Android",
        ph1="Στο κινητό, άνοιξε το <code>ralenti.app</code> στον browser και διάλεξε <b>Κατέβασε την εφαρμογή</b>.",
        ph2="Άνοιξε το αρχείο που κατέβηκε. Το Android σού ζητά να επιτρέψεις στον browser να εγκαθιστά "
            "εφαρμογές: αποδέξου.",
        ph3="<b>Εγκατάσταση</b>, μετά <b>Άνοιγμα</b>. Είσαι αμέσως έτοιμος.",
        desk_t="Σε υπολογιστή",
        dk1="Άνοιξε το <code>ralenti.app/web</code> στον browser σου. Τίποτα για εγκατάσταση.",
        dk2="Για να βλέπεις στην τηλεόραση, διάλεξε καλύτερα την τηλεόρασή σου στη λίστα παραπάνω.",
        updates="Το Ralenti ενημερώνεται μόνο του μέσα από την εφαρμογή. Όταν βγαίνει νέα έκδοση, ένα πράσινο "
                "κουμπί εμφανίζεται πάνω στην αρχική οθόνη (ή στις Ρυθμίσεις → Σχετικά). Το Android σού ζητά "
                "επιβεβαίωση, και οι ρυθμίσεις σου μένουν. Την πρώτη φορά, πρέπει να επιτρέψεις στο Ralenti να "
                "εγκαθιστά εφαρμογές.",
        updates_t="Ενημερώσεις",
        lim_t="Καλό να ξέρεις πριν ξεκινήσεις",
        lim1="Το Ralenti δεν στέλνει ειδοποιήσεις: το ανοίγεις όταν θέλεις να δεις τα στιγμιότυπα της ημέρας.",
        lim2="Λίγα στιγμιότυπα ανοίγουν στο YouTube, κατ’ επιλογή του καναλιού τους: στην εφαρμογή YouTube (ή στο SmartTube αν το έχεις)· η έκδοση web προτείνει να τα ανοίξεις εκεί.",
        lim3="Ορισμένα στιγμιότυπα παίζουν μόνο σε λίγες χώρες. Το Ralenti σού δείχνει πρώτα αυτά που μπορείς να δεις.",
        vpn_t="Και σε τι χρησιμεύει ένα VPN;",
        vpn1="Για τους περισσότερους αγώνες, δεν το χρειάζεσαι. Όμως ορισμένα κανάλια κρατούν τα στιγμιότυπά "
             "τους για λίγες χώρες: από την Ελλάδα, ένα βίντεο αμερικανικού καναλιού μπορεί να είναι μπλοκαρισμένο.",
        vpn2="Όταν συμβαίνει αυτό, το Ralenti περνά σε άλλη έκδοση του ίδιου αγώνα, αν υπάρχει. Αλλιώς, ένα VPN "
             "περνά τη σύνδεσή σου από άλλη χώρα και το βίντεο ανοίγει σαν να ήσουν εκεί.",
        vpn3='Η οθόνη <b>VPN</b> της εφαρμογής συγκρίνει μερικές προσφορές και παραπέμπει στους επίσημους ιστότοπούς τους. Σήμερα κανένας από αυτούς τους συνδέσμους δεν είναι σύνδεσμος συνεργάτη: το Ralenti δεν κερδίζει τίποτα. Αν αυτό αλλάξει, η οθόνη θα το λέει σε κάθε σχετική προσφορά.',
        who_t="Ποιος είναι πίσω από το Ralenti",
        who_lead='Ένα μικρό ανεξάρτητο έργο, δωρεάν και χωρίς διαφημίσεις. Το Ralenti δεν σου ζητά τίποτα, και όλος ο κώδικάς του είναι δημόσιος: μπορείς να ελέγξεις καθεμιά από αυτές τις υποσχέσεις.',
        who_code='Διάβασε τον κώδικα στο GitHub',
        who_p1_t='Ανεξάρτητο',
        who_p1='Κανένας δεσμός με λίγκα, ομάδα, σταθμό ή το YouTube. Κανείς δεν πληρώνει για να εμφανίζεται πρώτος.',
        who_p2_t='Τίποτα για σένα',
        who_p2='Χωρίς λογαριασμό, χωρίς email, χωρίς αριθμό τηλεφώνου. Οι ρυθμίσεις σου μένουν στη συσκευή σου.',
        who_p3_t='Η χώρα σου, τίποτε άλλο',
        who_p3='Η έκδοση web ρωτά μόνο σε ποια χώρα είναι η σύνδεσή σου, για να ξέρει ποια στιγμιότυπα παίζουν εκεί.',
        who_p4_t='Κατευθείαν από το YouTube',
        who_p4='Το Ralenti δεν αντιγράφει κανένα βίντεο: παίζει αυτά που ανεβάζουν στο YouTube οι λίγκες και οι σταθμοί, σύμφωνα με τους κανόνες του YouTube.',
        beta='Beta',
        who_ask_t='Μια ερώτηση, ένα σφάλμα, μια ιδέα;',
        who_ask='Γράψε μας στο GitHub. Οι ερωτήσεις και οι απαντήσεις μένουν δημόσιες, έτσι βοηθούν όλους.',
        who_ask_btn='Κάνε την ερώτησή σου',
        source="πηγαίος κώδικας",
        fonts="Γραμματοσειρές Big Shoulders και Barlow με άδεια SIL Open Font License",
        news='Τι νέο υπάρχει',
        dev_atv="Android TV, Google TV",
        dev_desk="Υπολογιστής",
        dev_ios="iPhone, iPad",
        dev_phone="Κινητό Android",
        dev_tv="Τηλεόραση Samsung ή LG",
        sport_basketball="Μπάσκετ",
        sport_football="Ποδόσφαιρο",
        sport_rugby="Ράγκμπι",
        sport_mma="MMA",
        sport_tennis="Τένις",
    ),
    "ar": dict(
        title="Ralenti، كل ملخصات مبارياتك في مكان واحد",
        description="يجمع Ralenti الملخصات التي تنشرها الدوريات والقنوات على YouTube، على Android TV والهواتف"
                    " وتلفزيونات Samsung وLG وiPhone والحواسيب. مجاني، بلا إعلانات، بلا حساب.",
        lang="يتحدث Ralenti لغة تلفزيونك ويعرض الملخصات بهذه اللغة أولًا. يمكنك تغيير الاثنين من الإعدادات.",
        languages="اللغة",
        h1="كل ملخصات مبارياتك، <em>في مكان واحد</em>",
        lead="لا مزيد من البحث قناةً قناة. يجمع Ralenti الملخصات التي تنشرها الدوريات والقنوات على YouTube، "
             "للمسابقات التي تتابعها. مجاني، بلا إعلانات، بلا حساب.",
        download="حمّل التطبيق",
        how="طريقة التثبيت",
        get_atv="لـAndroid TV وGoogle TV. يُثبَّت من التلفزيون في بضع دقائق.",
        get_phone="لهواتف Android. يُثبَّت في دقيقة.",
        open="شاهد",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="لا شيء لتثبيته: يفتح Ralenti في متصفح التلفزيون. أضفه إلى المفضلة لتجده مرة أخرى.",
        get_ios="لا شيء لتثبيته: افتح Ralenti في Safari، ثم <b>مشاركة ← إضافة إلى الشاشة الرئيسية</b>.",
        open_web="شاهد في المتصفح",
        or_web="أو شاهد في المتصفح",
        install_tv="ثبّته على تلفزيوني",
        get_desk="لتلفزيونك: اكتب <code>ralenti.app/tv</code> في متصفحه (Samsung، LG)، أو ثبّت التطبيق على Android TV.",
        other="جهاز آخر؟",
        open_src="مفتوح المصدر بموجب <L>رخصة MIT</L>، على <G>GitHub</G>",
        shot_alt="الشاشة الرئيسية لـRalenti على تلفزيون: آخر مباراة بحجم كبير، ثم صف لكل دوري",
        leagues="اختر مسابقاتك وترتيبها: على التلفزيون، صف في الشاشة الرئيسية للمسابقات التي لعبت هذا الأسبوع؛ على الهاتف، فلتر لكل مسابقة.",
        leagues_t="دورياتك",
        length="يعرف Ralenti من أين تشاهد. «بلدي» يعرض ما يعمل حيث أنت، و«الكل» يضيف الباقي، مع قفل.",
        length_t="بلدك",
        lang_t="لغتك",
        version="الإصدار {v} · {n} ميغابايت",
        versions_alt="نسخ مباراة، من الأنسب لك إلى الأقل ملاءمة",
        versions_cap="كل نسخ المباراة، والأنسب لك أولًا.",
        player_alt="إعدادات التشغيل: المشغّل، الدقة، الترجمة",
        player_cap="تعمل الفيديوهات داخل التطبيق عندما تسمح القناة بذلك، وإلا ففي YouTube. تختار الدقة، ويمكنك إخفاء النتائج.",
        cov="كرة القدم وكرة السلة والرغبي وMMA: أكثر من {n} مسابقة، والعدد يزداد. عند فتح التطبيق أول مرة، يحتفظ Ralenti بمسابقات بلدك، وتضيف الأخرى من الإعدادات.",
        cov_t="المسابقات",
        phone="التطبيق نفسه يُثبَّت على هاتف Android. القائمة ترتّب المباريات حسب اليوم، مع فلتر لكل دوري"
              " ولكل صيغة. في صفحة المباراة، الفيديو في الأعلى والنسخ الأخرى في الأسفل. أدِر الهاتف أفقيًا"
              " للمشاهدة بملء الشاشة.",
        phone_t="على هاتفك أيضًا",
        feed_alt="قائمة Ralenti على هاتف",
        feed_cap="القائمة، يومًا بيوم.",
        game_alt="صفحة مباراة على هاتف: الفيديو في الأعلى، والنسخ في الأسفل",
        game_cap="مباراة وكل نسخها.",
        web='على تلفزيون Samsung أو LG، افتح المتصفح واكتب <code>ralenti.app/tv</code>: يفتح Ralenti ويعمل بجهاز التحكم. على iPhone أو هاتف أو حاسوب، العنوان هو <code>ralenti.app/web</code>.',
        web_t="نسخة الويب، لا شيء لتثبيته",
        web_btn="افتح ralenti.app/web",
        inst_t="ثبّت Ralenti",
        inst_lead="اختر جهازك، وستظهر الخطوات.",
        tv_t="على Android TV أو Google TV",
        tv1="على التلفزيون، ثبّت تطبيق <b>Downloader</b> (من AFTVnews) من Play Store (على Fire TV: من Amazon Appstore).",
        tv1_fire='على Fire TV، ثبّت تطبيق <b>Downloader</b> (من AFTVnews) من Amazon Appstore: ابحث عن «Downloader».',
        tv4_fire='يسأل Fire TV إن كان مسموحًا لـDownloader بتثبيت التطبيقات. هذا طبيعي لتطبيق من خارج Appstore: وافق (الإعدادات ← My Fire TV ← خيارات المطوّر ← تثبيت تطبيقات غير معروفة ← Downloader).',
        tv2="افتح Downloader، واكتب <code>ralenti.app</code> في خانة العنوان، ثم <b>Go</b>.",
        tv3="في هذه الصفحة، اختر <b>حمّل التطبيق</b>.",
        tv4="يسأل Android إن كان مسموحًا لـDownloader بتثبيت التطبيقات. هذا طبيعي لتطبيق من خارج Play Store:"
            " وافق (الإعدادات ← التطبيقات ← الأمان ← مصادر غير معروفة ← Downloader).",
        tv5="<b>تثبيت</b>، ثم <b>فتح</b>. كل شيء جاهز فورًا: دورياتك مختارة حسب بلدك، وRalenti يتحدث لغتك. غيّر ما تشاء متى شئت.",
        tv_other_t="على التلفزيون، طرق أخرى",
        tv_other1="<b>من هاتف</b>: حمّل الملف على الهاتف، ثم أرسله إلى التلفزيون بتطبيق «Send Files to TV».",
        tv_other2="<b>من حاسوب</b>: فعّل تصحيح ADB على التلفزيون، ثم <code>adb connect TV_IP</code>"
                  " و<code>adb install ralenti.apk</code>.",
        st_t="على تلفزيون Samsung أو LG",
        st1="افتح متصفح التلفزيون: <b>Internet</b> على Samsung، <b>Web Browser</b> على LG.",
        st2="في شريط العنوان، اكتب <code>ralenti.app/tv</code> بجهاز التحكم.",
        st3="أضف الصفحة إلى مفضلة المتصفح. في المرة القادمة، Ralenti على بُعد نقرتين.",
        st4="كل شيء جاهز فورًا: دورياتك مختارة حسب بلدك، وRalenti يتحدث لغتك. غيّر ما تشاء متى شئت.",
        ios_t="على iPhone أو iPad",
        io1="افتح <code>ralenti.app/web</code> في Safari.",
        io2="اضغط <b>مشاركة</b>، ثم <b>إضافة إلى الشاشة الرئيسية</b>.",
        io3="افتح Ralenti من أيقونته الجديدة: يظهر بملء الشاشة، مثل تطبيق.",
        ph_t="على هاتف Android",
        ph1="على الهاتف، افتح <code>ralenti.app</code> في المتصفح واختر <b>حمّل التطبيق</b>.",
        ph2="افتح الملف الذي تم تحميله. يطلب منك Android السماح للمتصفح بتثبيت التطبيقات: وافق.",
        ph3="<b>تثبيت</b>، ثم <b>فتح</b>. كل شيء جاهز فورًا.",
        desk_t="على حاسوب",
        dk1="افتح <code>ralenti.app/web</code> في متصفحك. لا شيء لتثبيته.",
        dk2="للمشاهدة على التلفزيون، اختر تلفزيونك من القائمة أعلاه.",
        updates="يحدّث Ralenti نفسه من داخل التطبيق. عند صدور إصدار جديد، يظهر زر أخضر في أعلى الشاشة الرئيسية"
                " (أو في الإعدادات ← حول). يطلب منك Android التأكيد، وتبقى إعداداتك كما هي. في المرة الأولى، عليك"
                " السماح لـRalenti بتثبيت التطبيقات.",
        updates_t="التحديثات",
        lim_t="ما يجب معرفته قبل البدء",
        lim1="لا يرسل Ralenti أي إشعارات: تفتحه عندما تريد مشاهدة ملخصات اليوم.",
        lim2="بعض الملخصات تُفتح في YouTube بطلب من قناتها: في تطبيق YouTube (أو SmartTube إن كان لديك)؛ ونسخة الويب تقترح فتحها هناك.",
        lim3="بعض الملخصات لا تعمل إلا في عدد قليل من البلدان. يعرض لك Ralenti أولًا ما يمكنك مشاهدته.",
        vpn_t="وما فائدة الـVPN؟",
        vpn1="لمعظم المباريات، لا تحتاج إليه. لكن بعض القنوات تحصر ملخصاتها في عدد قليل من البلدان: "
             "من فرنسا مثلًا، قد يكون فيديو قناة أمريكية محجوبًا.",
        vpn2="عندما يحدث ذلك، ينتقل Ralenti إلى نسخة أخرى من المباراة نفسها إن وُجدت. وإلا، فإن الـVPN يمرّر "
             "اتصالك عبر بلد آخر، فيفتح الفيديو كأنك هناك.",
        vpn3='شاشة <b>VPN</b> في التطبيق تقارن بين بعض العروض وتربط بمواقعها الرسمية. حاليًا لا يوجد بين هذه الروابط أي رابط تسويق بالعمولة: Ralenti لا يربح شيئًا. إن تغيّر ذلك، ستذكره الشاشة على كل عرض معني.',
        who_t="من يقف وراء Ralenti",
        who_lead='مشروع مستقل صغير، مجاني وبلا إعلانات. لا يطلب منك Ralenti شيئًا، وكل شيفرته منشورة: يمكنك التحقق من كل وعد من هذه الوعود.',
        who_code='اقرأ الشيفرة على GitHub',
        who_p1_t='مستقل',
        who_p1='لا علاقة له بأي دوري أو نادٍ أو قناة أو بـYouTube. لا أحد يدفع ليظهر أولًا.',
        who_p2_t='لا شيء عنك',
        who_p2='لا حساب، لا بريد إلكتروني، لا رقم هاتف. إعداداتك تبقى على جهازك.',
        who_p3_t='بلدك، لا أكثر',
        who_p3='نسخة الويب لا تسأل إلا عن البلد الذي يأتي منه اتصالك، لتعرف أي الملخصات تعمل هناك.',
        who_p4_t='مباشرة من YouTube',
        who_p4='لا ينسخ Ralenti أي فيديو: إنه يشغّل ما تنشره الدوريات والقنوات على YouTube، وفق قواعد YouTube.',
        beta='Beta',
        who_ask_t='سؤال، خلل، فكرة؟',
        who_ask='اكتب لنا على GitHub. تبقى الأسئلة والأجوبة علنية، فتفيد الجميع.',
        who_ask_btn='اطرح سؤالك',
        source="الشيفرة المصدرية",
        fonts="خطّا Big Shoulders وBarlow بموجب ترخيص SIL Open Font License",
        news='الجديد',
        dev_atv="Android TV، Google TV",
        dev_desk="حاسوب",
        dev_ios="iPhone، iPad",
        dev_phone="هاتف Android",
        dev_tv="تلفزيون Samsung أو LG",
        sport_basketball="كرة السلة",
        sport_football="كرة القدم",
        sport_rugby="الرغبي",
        sport_mma="MMA",
        sport_tennis="تنس",
    ),
    "ja": dict(
        title="Ralenti、見ている試合のハイライトをひとつの場所に",
        description="Ralentiは、リーグや放送局がYouTubeに公開するハイライトをまとめます。Android TV、スマートフォン、"
                    "SamsungやLGのテレビ、iPhone、パソコンで。無料、広告なし、アカウント不要。",
        lang="Ralentiはテレビと同じ言語で表示され、その言語の動画を優先します。どちらも設定で変更できます。",
        languages="言語",
        h1="見ている試合のハイライトを、<em>ひとつの場所に</em>",
        lead="もうチャンネルをひとつずつ探す必要はありません。Ralentiは、リーグや放送局がYouTubeに公開するハイライトを、"
             "フォローしている大会ごとにまとめます。無料、広告なし、アカウント不要。",
        download="アプリをダウンロード",
        how="インストール方法",
        get_atv="Android TVとGoogle TV向け。テレビから数分でインストールできます。",
        get_phone="Androidスマートフォン向け。1分でインストールできます。",
        open="今すぐ見る",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="インストール不要：Ralentiはテレビのブラウザで開きます。ブックマークしておけば、すぐに戻れます。",
        get_ios="インストール不要：SafariでRalentiを開き、<b>共有 → ホーム画面に追加</b>を選びます。",
        open_web="ブラウザで見る",
        or_web="またはブラウザで見る",
        install_tv="テレビにインストール",
        get_desk="テレビで見るには：テレビのブラウザ（Samsung、LG）で<code>ralenti.app/tv</code>と入力するか、"
                 "Android TVにアプリをインストールします。",
        other="ほかのデバイス？",
        open_src="オープンソース（<L>MITライセンス</L>）、<G>GitHub</G>で公開",
        shot_alt="テレビでのRalentiのホーム画面：最新の試合を大きく、その下にリーグごとの列",
        leagues="大会とその順番を選べます。テレビでは今週試合のあった大会がホームに1列ずつ表示され、スマートフォンでは大会ごとにフィルターがあります。",
        leagues_t="好きなリーグ",
        length="Ralentiはどこから見ているかを判別します。「自分の国」はあなたの国で見られる動画を、「すべて」はそれ以外も鍵マーク付きで表示します。",
        length_t="あなたの国",
        lang_t="あなたの言語",
        version="バージョン {v} · {n} MB",
        versions_alt="試合のバージョン一覧。あなたに最適なものから順に",
        versions_cap="試合のすべてのバージョン。あなたに最適なものが最初に。",
        player_alt="再生の設定：プレーヤー、画質、字幕",
        player_cap="チャンネルが許可していれば動画はアプリ内で、そうでなければYouTubeで再生されます。画質を選べて、スコアを隠すこともできます。",
        cov="サッカー、バスケットボール、ラグビー、MMAの{n}以上の大会、さらに追加中。初めて開いたときは、あなたの国の大会を表示します。ほかの大会は設定で追加できます。",
        cov_t="大会",
        phone="同じアプリがAndroidスマートフォンにもインストールできます。フィードは試合を日ごとに並べ、"
              "リーグと形式ごとにフィルターできます。試合のページでは、上に動画、下にほかのバージョン。"
              "スマートフォンを横にすると全画面で見られます。",
        phone_t="スマートフォンでも",
        feed_alt="スマートフォンでのRalentiのフィード",
        feed_cap="日ごとのフィード。",
        game_alt="スマートフォンでの試合のページ：上に動画、下にバージョン",
        game_cap="ひとつの試合と、そのすべてのバージョン。",
        web='SamsungやLGのテレビでは、ブラウザを開いて<code>ralenti.app/tv</code>と入力すると、Ralentiがリモコンで使えます。iPhone、スマートフォン、パソコンでは<code>ralenti.app/web</code>です。',
        web_t="Web版、インストール不要",
        web_btn="ralenti.app/webを開く",
        inst_t="Ralentiをインストール",
        inst_lead="デバイスを選ぶと、手順が表示されます。",
        tv_t="Android TVまたはGoogle TV",
        tv1="テレビで、Playストア（Fire TVではAmazonアプリストア）から<b>Downloader</b>アプリ（AFTVnews）をインストールします。",
        tv1_fire='Fire TVで、Amazonアプリストアから<b>Downloader</b>アプリ（AFTVnews）をインストールします：「Downloader」で検索。',
        tv4_fire='Fire TVが、Downloaderにアプリのインストールを許可するか尋ねます。アプリストア以外のアプリでは普通のことです：許可してください（設定 → マイFire TV → 開発者オプション → 不明ソースからのアプリ → Downloader）。',
        tv2="Downloaderを開き、アドレス欄に<code>ralenti.app</code>と入力して<b>Go</b>を押します。",
        tv3="このページで<b>アプリをダウンロード</b>を選びます。",
        tv4="Androidが、Downloaderにアプリのインストールを許可するか尋ねます。Playストア以外のアプリでは普通のことです："
            "許可してください（設定 → アプリ → セキュリティ → 提供元不明のアプリ → Downloader）。",
        tv5="<b>インストール</b>、次に<b>開く</b>。すぐに使えます。リーグはあなたの国に合わせて選ばれ、Ralentiはあなたの言語で表示されます。あとからいつでも変更できます。",
        tv_other_t="テレビへのほかの方法",
        tv_other1="<b>スマートフォンから</b>：スマートフォンでファイルをダウンロードし、「Send Files to TV」アプリでテレビに送ります。",
        tv_other2="<b>パソコンから</b>：テレビでADBデバッグをオンにし、<code>adb connect TV_IP</code>、"
                  "<code>adb install ralenti.apk</code>を実行します。",
        st_t="SamsungまたはLGのテレビ",
        st1="テレビのブラウザを開きます：Samsungは<b>Internet</b>、LGは<b>Webブラウザ</b>。",
        st2="リモコンでアドレスバーに<code>ralenti.app/tv</code>と入力します。",
        st3="ページをブラウザのブックマークに追加します。次からはRalentiまで2クリックです。",
        st4="すぐに使えます。リーグはあなたの国に合わせて選ばれ、Ralentiはあなたの言語で表示されます。あとからいつでも変更できます。",
        ios_t="iPhoneまたはiPad",
        io1="Safariで<code>ralenti.app/web</code>を開きます。",
        io2="<b>共有</b>をタップし、<b>ホーム画面に追加</b>を選びます。",
        io3="新しいアイコンからRalentiを開きます：アプリのように全画面で表示されます。",
        ph_t="Androidスマートフォン",
        ph1="スマートフォンのブラウザで<code>ralenti.app</code>を開き、<b>アプリをダウンロード</b>を選びます。",
        ph2="ダウンロードしたファイルを開きます。Androidがブラウザにアプリのインストールを許可するよう求めます：許可してください。",
        ph3="<b>インストール</b>、次に<b>開く</b>。すぐに使えます。",
        desk_t="パソコン",
        dk1="ブラウザで<code>ralenti.app/web</code>を開きます。インストールは不要です。",
        dk2="テレビで見るなら、上の一覧からテレビを選んでください。",
        updates="Ralentiはアプリ内から自分で更新されます。新しいバージョンが出ると、ホーム画面の上（または設定 → 情報）に"
                "緑のボタンが表示されます。Androidが確認を求め、設定はそのまま残ります。初回のみ、Ralentiにアプリの"
                "インストールを許可する必要があります。",
        updates_t="アップデート",
        lim_t="始める前に知っておくこと",
        lim1="Ralentiは通知を送りません：その日のハイライトを見たいときに開いてください。",
        lim2="一部のハイライトは、チャンネルの希望によりYouTubeで開きます。YouTubeアプリ（あればSmartTube）で開き、Web版ではそこで開くよう案内します。",
        lim3="一部のハイライトは限られた国でしか再生できません。Ralentiは見られるものを先に表示します。",
        vpn_t="VPNは何のため？",
        vpn1="ほとんどの試合では必要ありません。ただ、ハイライトを一部の国に限定するチャンネルがあります："
             "日本からだと、アメリカのチャンネルの動画がブロックされることがあります。",
        vpn2="その場合、Ralentiは同じ試合のほかのバージョンがあればそれに切り替えます。なければ、VPNが接続を別の国経由にし、"
             "その国にいるかのように動画が開きます。",
        vpn3='アプリの<b>VPN</b>画面では、いくつかのサービスを比較し、公式サイトへリンクしています。現在これらのリンクはどれもアフィリエイトではなく、Ralentiの収入にはなりません。変わる場合は、該当するサービスごとに画面に表示します。',
        who_t="Ralentiをつくっているのは",
        who_lead='小さな独立プロジェクトで、無料、広告なしです。Ralentiはあなたに何も求めず、コードはすべて公開されています：ここにある約束をひとつずつ確かめられます。',
        who_code='GitHubでコードを読む',
        who_p1_t='独立',
        who_p1='リーグ、クラブ、放送局、YouTubeとの関係はありません。お金を払って上に表示されることもありません。',
        who_p2_t='あなたについては何も',
        who_p2='アカウントもメールアドレスも電話番号も不要です。設定はあなたのデバイスに残ります。',
        who_p3_t='国だけ、それ以上は何も',
        who_p3='Web版が尋ねるのは、接続がどの国からかだけです。そこで再生できるハイライトを知るためです。',
        who_p4_t='YouTubeから直接',
        who_p4='Ralentiは動画を一切コピーしません：リーグや放送局がYouTubeに公開した動画を、YouTubeのルールに従って再生します。',
        beta='Beta',
        who_ask_t='質問、不具合、アイデアは？',
        who_ask='GitHubで書いてください。質問と回答は公開されるので、みんなの役に立ちます。',
        who_ask_btn='質問する',
        source="ソースコード",
        fonts="フォントBig Shoulders、Barlow、Noto Sans JP（SIL Open Font License）",
        news='新着情報',
        dev_atv="Android TV、Google TV",
        dev_desk="パソコン",
        dev_ios="iPhone、iPad",
        dev_phone="Androidスマートフォン",
        dev_tv="SamsungまたはLGのテレビ",
        sport_basketball="バスケットボール",
        sport_football="サッカー",
        sport_rugby="ラグビー",
        sport_mma="MMA",
        sport_tennis="テニス",
    ),
    "id": dict(
        title="Ralenti, semua cuplikan pertandinganmu di satu tempat",
        description="Ralenti mengumpulkan cuplikan yang diunggah liga dan stasiun TV ke YouTube, di Android TV,"
                    " ponsel, TV Samsung atau LG, iPhone, dan komputer. Gratis, tanpa iklan, tanpa akun.",
        lang="Ralenti memakai bahasa TV-mu dan mendahulukan cuplikan dalam bahasa itu. Keduanya bisa diubah di Setelan.",
        languages="Bahasa",
        h1="Semua cuplikan pertandinganmu, <em>di satu tempat</em>",
        lead="Tak perlu lagi mencari dari channel ke channel. Ralenti mengumpulkan cuplikan yang diunggah liga dan "
             "stasiun TV ke YouTube, untuk kompetisi yang kamu ikuti. Gratis, tanpa iklan, tanpa akun.",
        download="Unduh aplikasi",
        how="Cara memasangnya",
        get_atv="Untuk Android TV dan Google TV. Dipasang dari TV dalam beberapa menit.",
        get_phone="Untuk ponsel Android. Terpasang dalam semenit.",
        open="Tonton",  # the bar's button, the same word (UX, 11 Dec 2026)
        get_tv="Tak ada yang perlu dipasang: Ralenti terbuka di browser TV. Simpan sebagai bookmark agar mudah dibuka lagi.",
        get_ios="Tak ada yang perlu dipasang: buka Ralenti di Safari, lalu <b>Bagikan → Tambah ke Layar Utama</b>.",
        open_web="Tonton di browser",
        or_web="atau tonton di browser",
        install_tv="Pasang di TV saya",
        get_desk="Untuk TV-mu: ketik <code>ralenti.app/tv</code> di browsernya (Samsung, LG), atau pasang "
                 "aplikasinya di Android TV.",
        other="Perangkat lain?",
        open_src="Sumber terbuka di bawah <L>lisensi MIT</L>, di <G>GitHub</G>",
        shot_alt="Layar utama Ralenti di TV: pertandingan terbaru tampil besar, lalu satu baris untuk tiap liga",
        leagues="Pilih kompetisimu dan urutannya: di TV, satu baris di layar utama untuk kompetisi yang bertanding pekan ini; di ponsel, satu filter untuk tiap kompetisi.",
        leagues_t="Liga-ligamu",
        length="Ralenti tahu dari mana kamu menonton. “Negara saya” menampilkan yang bisa ditonton di tempatmu, “Di mana saja” menambahkan sisanya, dengan tanda gembok.",
        length_t="Negaramu",
        lang_t="Bahasamu",
        version="Versi {v} · {n} MB",
        versions_alt="Versi-versi sebuah pertandingan, dari yang paling cocok untukmu sampai yang paling kurang cocok",
        versions_cap="Semua versi sebuah pertandingan, yang paling cocok untukmu lebih dulu.",
        player_alt="Setelan pemutaran: pemutar, resolusi, subtitel",
        player_cap="Video diputar di dalam aplikasi bila channelnya mengizinkan, kalau tidak di YouTube. Kamu memilih resolusinya, dan bisa menyembunyikan skor.",
        cov="Sepak bola, basket, rugbi, dan MMA: lebih dari {n} kompetisi, dan terus bertambah. Saat pertama dibuka, Ralenti memilih kompetisi negaramu; yang lain kamu tambahkan di Setelan.",
        cov_t="Kompetisinya",
        phone="Aplikasi yang sama bisa dipasang di ponsel Android. Linimasanya mengurutkan pertandingan per hari, "
              "dengan filter per liga dan per format. Di halaman sebuah pertandingan, videonya di atas dan versi "
              "lainnya di bawah. Miringkan ponsel untuk menonton layar penuh.",
        phone_t="Di ponselmu juga",
        feed_alt="Linimasa Ralenti di ponsel",
        feed_cap="Linimasa, hari demi hari.",
        game_alt="Halaman sebuah pertandingan di ponsel: video di atas, versi-versinya di bawah",
        game_cap="Satu pertandingan dan semua versinya.",
        web='Di TV Samsung atau LG, buka browser dan ketik <code>ralenti.app/tv</code>: Ralenti terbuka dan dikendalikan dengan remote. Di iPhone, ponsel, atau komputer, alamatnya <code>ralenti.app/web</code>.',
        web_t="Versi web, tanpa memasang apa pun",
        web_btn="Buka ralenti.app/web",
        inst_t="Memasang Ralenti",
        inst_lead="Pilih perangkatmu, langkah-langkahnya ada di bawah.",
        tv_t="Di Android TV atau Google TV",
        tv1="Di TV, pasang aplikasi <b>Downloader</b> (dari AFTVnews) dari Play Store (di Fire TV: dari Amazon Appstore).",
        tv1_fire='Di Fire TV, pasang aplikasi <b>Downloader</b> (dari AFTVnews) dari Amazon Appstore: cari “Downloader”.',
        tv4_fire='Fire TV bertanya apakah Downloader boleh memasang aplikasi. Itu wajar untuk aplikasi di luar Appstore: izinkan (Settings → My Fire TV → Developer options → Install unknown apps → Downloader).',
        tv2="Buka Downloader, ketik <code>ralenti.app</code> di kolom alamat, lalu pilih <b>Go</b>.",
        tv3="Di halaman ini, pilih <b>Unduh aplikasi</b>.",
        tv4="Android bertanya apakah Downloader boleh memasang aplikasi. Itu wajar untuk aplikasi di luar Play Store:"
            " izinkan (Setelan → Aplikasi → Keamanan → Sumber tidak dikenal → Downloader).",
        tv5="Pilih <b>Instal</b>, lalu <b>Buka</b>. Langsung siap dipakai: liga-ligamu dipilih menurut negaramu, dan Ralenti memakai bahasamu. Semuanya bisa kamu ubah kapan saja.",
        tv_other_t="Di TV, cara lain",
        tv_other1="<b>Dari ponsel</b>: unduh berkasnya di ponsel, lalu kirim ke TV dengan aplikasi “Send "
                  "Files to TV”.",
        tv_other2="<b>Dari komputer</b>: aktifkan debugging ADB di TV, lalu jalankan <code>adb connect TV_IP</code>"
                  " dan <code>adb install ralenti.apk</code>.",
        st_t="Di TV Samsung atau LG",
        st1="Buka browser TV: <b>Internet</b> di Samsung, <b>Web Browser</b> di LG.",
        st2="Di bilah alamat, ketik <code>ralenti.app/tv</code> dengan remote.",
        st3="Tambahkan halaman itu ke bookmark browser. Lain kali, Ralenti tinggal dua klik.",
        st4="Langsung siap dipakai: liga-ligamu dipilih menurut negaramu, dan Ralenti memakai bahasamu. Semuanya bisa kamu ubah kapan saja.",
        ios_t="Di iPhone atau iPad",
        io1="Buka <code>ralenti.app/web</code> di Safari.",
        io2="Ketuk <b>Bagikan</b>, lalu <b>Tambah ke Layar Utama</b>.",
        io3="Buka Ralenti dari ikon barunya: tampil layar penuh, seperti aplikasi.",
        ph_t="Di ponsel Android",
        ph1="Di ponsel, buka <code>ralenti.app</code> di browser dan pilih <b>Unduh aplikasi</b>.",
        ph2="Buka berkas yang terunduh. Android meminta izin agar browser boleh memasang aplikasi: izinkan.",
        ph3="Pilih <b>Instal</b>, lalu <b>Buka</b>. Langsung siap dipakai.",
        desk_t="Di komputer",
        dk1="Buka <code>ralenti.app/web</code> di browsermu. Tak ada yang perlu dipasang.",
        dk2="Untuk menonton di TV, pilih TV-mu di daftar di atas.",
        updates="Ralenti memperbarui diri dari dalam aplikasi. Saat versi baru keluar, sebuah tombol hijau muncul di"
                " bagian atas layar utama (atau di Setelan → Tentang). Android memintamu mengonfirmasi, dan "
                "setelanmu tetap tersimpan. Pertama kali, kamu perlu mengizinkan Ralenti memasang aplikasi.",
        updates_t="Pembaruan",
        lim_t="Yang perlu diketahui sebelum mulai",
        lim1="Ralenti tidak mengirim notifikasi: kamu membukanya saat ingin melihat cuplikan hari itu.",
        lim2="Beberapa cuplikan terbuka di YouTube, atas permintaan channelnya: di aplikasi YouTube (atau SmartTube kalau kamu punya); versi web menawarkan untuk membukanya di sana.",
        lim3="Sebagian cuplikan hanya bisa ditonton di beberapa negara. Ralenti menampilkan lebih dulu yang bisa kamu tonton.",
        vpn_t="Lalu, VPN untuk apa?",
        vpn1="Untuk sebagian besar pertandingan, kamu tidak memerlukannya. Tetapi beberapa channel membatasi cuplikannya "
             "untuk beberapa negara saja: dari Indonesia, video dari channel Eropa atau Amerika bisa saja diblokir.",
        vpn2="Kalau itu terjadi, Ralenti beralih ke versi lain dari pertandingan yang sama bila ada. Kalau tidak ada, "
             "VPN melewatkan koneksimu lewat negara lain, dan videonya terbuka seolah-olah kamu berada di sana.",
        vpn3='Layar <b>VPN</b> di aplikasi membandingkan beberapa penawaran dan menautkan ke situs resminya. Saat ini tidak satu pun tautan itu tautan afiliasi: Ralenti tidak mendapat apa-apa. Kalau itu berubah, layarnya akan menyebutkannya pada tiap penawaran yang bersangkutan.',
        who_t="Siapa di balik Ralenti",
        who_lead='Proyek kecil yang independen, gratis, dan tanpa iklan. Ralenti tidak meminta apa pun darimu, dan seluruh kodenya terbuka untuk umum: kamu bisa memeriksa sendiri setiap janji ini.',
        who_code='Baca kodenya di GitHub',
        who_p1_t='Independen',
        who_p1='Tidak terkait dengan liga, klub, stasiun TV mana pun, maupun YouTube. Tak ada yang membayar agar ditampilkan lebih dulu.',
        who_p2_t='Tak ada data tentangmu',
        who_p2='Tanpa akun, tanpa email, tanpa nomor telepon. Setelanmu tetap di perangkatmu.',
        who_p3_t='Negaramu, tidak lebih',
        who_p3='Versi web hanya menanyakan di negara mana koneksimu berada, untuk mengetahui cuplikan mana yang bisa ditonton di sana.',
        who_p4_t='Langsung dari YouTube',
        who_p4='Ralenti tidak menyalin video apa pun: ia memutar video yang diunggah liga dan stasiun TV ke YouTube, sesuai aturan YouTube.',
        beta='Beta',
        who_ask_t='Ada pertanyaan, bug, atau ide?',
        who_ask='Tulis kepada kami di GitHub. Pertanyaan dan jawabannya terbuka untuk umum, jadi berguna bagi semua orang.',
        who_ask_btn='Ajukan pertanyaanmu',
        source="kode sumber",
        fonts="Fon Big Shoulders dan Barlow di bawah SIL Open Font License",
        news='Yang baru',
        dev_atv="Android TV, Google TV",
        dev_desk="Komputer",
        dev_ios="iPhone, iPad",
        dev_phone="Ponsel Android",
        dev_tv="TV Samsung atau LG",
        sport_basketball="Basket",
        sport_football="Sepak bola",
        sport_rugby="Rugbi",
        sport_mma="MMA",
        sport_tennis="Tenis",
    ),
    "zh-Hant": dict(
        title="Ralenti，你關注的比賽精華全都在這裡",
        description="Ralenti 彙整各聯賽與轉播單位在 YouTube 上發布的精華，支援 Android TV、手機、Samsung 或 LG 電視、iPhone 和電腦。免費、無廣告、免註冊。",
        lang="Ralenti 使用你電視的語言，並優先顯示該語言的精華。兩者都可以在「設定」中更改。",
        languages="語言",
        h1="你關注的比賽精華，<em>全都在這裡</em>",
        lead="不必再一個頻道一個頻道地找。Ralenti 彙整各聯賽與轉播單位在 YouTube 上發布的精華，涵蓋你關注的賽事。免費、無廣告、免註冊。",
        download="下載應用程式",
        how="如何安裝",
        get_atv="適用於 Android TV 和 Google TV。直接在電視上安裝，只要幾分鐘。",
        get_phone="適用於 Android 手機。一分鐘就能裝好。",
        open="觀看",
        get_tv="不需安裝：Ralenti 直接在電視的瀏覽器中開啟。加入書籤，下次更好找。",
        get_ios="不需安裝：用 Safari 開啟 Ralenti，然後點選<b>分享 → 加入主畫面</b>。",
        open_web="用瀏覽器觀看",
        or_web="或用瀏覽器觀看",
        install_tv="安裝到我的電視",
        get_desk="在電視上看：在電視的瀏覽器（Samsung、LG）輸入 <code>ralenti.app/tv</code>，或在 Android TV 上安裝應用程式。",
        other="其他裝置？",
        open_src="開放原始碼，採用 <L>MIT 授權</L>，程式碼在 <G>GitHub</G>",
        shot_alt="Ralenti 在電視上的主畫面：最新的比賽放大顯示，接著每個聯賽一列",
        leagues="選擇你的賽事和順序：在電視上，本週有比賽的賽事各占主畫面一列；在手機上，每項賽事一個篩選器。",
        leagues_t="你的聯賽",
        length="Ralenti 知道你從哪裡觀看。「我的國家」顯示你所在地看得到的內容，「所有地區」再加上其餘的，並標上鎖頭。",
        length_t="你的國家",
        lang_t="你的語言",
        version="版本 {v} · {n} MB",
        versions_alt="一場比賽的各個版本，從最適合你的排到最不適合的",
        versions_cap="一場比賽的所有版本，最適合你的排在最前面。",
        player_alt="播放設定：播放器、解析度、字幕",
        player_cap="頻道允許時，影片直接在應用程式內播放，否則在 YouTube 播放。你可以選擇解析度，也可以隱藏比分。",
        cov="足球、籃球、橄欖球和 MMA：超過 {n} 項賽事，而且持續增加。第一次開啟時，Ralenti 會保留你所在國家的賽事；其他的可以在「設定」中加入。",
        cov_t="賽事",
        phone="同一個應用程式也能安裝在 Android 手機上。動態依日期排列比賽，可依聯賽和類型篩選。在比賽頁面上，影片在上方，其他版本在下方。把手機橫放即可全螢幕觀看。",
        phone_t="手機上也能用",
        feed_alt="Ralenti 在手機上的動態",
        feed_cap="動態，一天一天排列。",
        game_alt="手機上的比賽頁面：影片在上方，各版本在下方",
        game_cap="一場比賽和它的所有版本。",
        web="在 Samsung 或 LG 電視上，開啟瀏覽器並輸入 <code>ralenti.app/tv</code>：Ralenti 就會開啟，用遙控器操作。在 iPhone、手機或電腦上，請用 <code>ralenti.app/web</code>。",
        web_t="網頁版，不需安裝",
        web_btn="開啟 ralenti.app/web",
        inst_t="安裝 Ralenti",
        inst_lead="選擇你的裝置，步驟就在下方。",
        tv_t="在 Android TV 或 Google TV 上",
        tv1="在電視上，從 Play 商店安裝 <b>Downloader</b> 應用程式（AFTVnews 出品；Fire TV 請用 Amazon Appstore）。",
        tv1_fire="在 Fire TV 上，從 Amazon Appstore 安裝 <b>Downloader</b> 應用程式（AFTVnews 出品）：搜尋「Downloader」。",
        tv4_fire="Fire TV 會詢問是否允許 Downloader 安裝應用程式。不在 Appstore 上架的應用程式都會這樣，請接受（設定 → 我的 Fire TV → 開發人員選項 → 安裝未知的應用程式 → Downloader）。",
        tv2="開啟 Downloader，在網址欄輸入 <code>ralenti.app</code>，然後按 <b>Go</b>。",
        tv3="在這個頁面上，選擇<b>下載應用程式</b>。",
        tv4="Android 會詢問是否允許 Downloader 安裝應用程式。不在 Play 商店上架的應用程式都會這樣，請接受（設定 → 應用程式 → 安全性 → 不明來源 → Downloader）。",
        tv5="按<b>安裝</b>，再按<b>開啟</b>。馬上就能用：聯賽會依你的國家選好，Ralenti 也會使用你的語言。之後隨時都能更改。",
        tv_other_t="在電視上的其他方法",
        tv_other1="<b>從手機</b>：先在手機上下載檔案，再用「Send Files to TV」應用程式傳到電視。",
        tv_other2="<b>從電腦</b>：在電視上開啟 ADB 偵錯，然後執行 <code>adb connect TV_IP</code> 和 <code>adb install ralenti.apk</code>。",
        st_t="在 Samsung 或 LG 電視上",
        st1="開啟電視的瀏覽器：Samsung 是 <b>Internet</b>，LG 是 <b>Web Browser</b>。",
        st2="用遙控器在網址列輸入 <code>ralenti.app/tv</code>。",
        st3="把這個頁面加入瀏覽器的書籤。下次只要按兩下就能開啟 Ralenti。",
        st4="馬上就能用：聯賽會依你的國家選好，Ralenti 也會使用你的語言。之後隨時都能更改。",
        ios_t="在 iPhone 或 iPad 上",
        io1="用 Safari 開啟 <code>ralenti.app/web</code>。",
        io2="點選<b>分享</b>，再點選<b>加入主畫面</b>。",
        io3="從新的圖示開啟 Ralenti：它會像應用程式一樣全螢幕顯示。",
        ph_t="在 Android 手機上",
        ph1="在手機上用瀏覽器開啟 <code>ralenti.app</code>，選擇<b>下載應用程式</b>。",
        ph2="開啟下載的檔案。Android 會要求你允許瀏覽器安裝應用程式，請接受。",
        ph3="按<b>安裝</b>，再按<b>開啟</b>。馬上就能用。",
        desk_t="在電腦上",
        dk1="用瀏覽器開啟 <code>ralenti.app/web</code>。不需安裝。",
        dk2="想在電視上看，請改在上方清單中選擇你的電視。",
        updates="Ralenti 直接在應用程式內更新。有新版本時，主畫面上方（或「設定 → 關於」）會出現綠色按鈕。Android 會請你確認，你的設定會保留。第一次更新時，需要允許 Ralenti 安裝應用程式。",
        updates_t="更新",
        lim_t="開始前先知道",
        lim1="Ralenti 不會傳送通知：想看當天的精華時，自己開啟就好。",
        lim2="少數精華會依頻道的要求在 YouTube 開啟：使用 YouTube 應用程式（如果你有 SmartTube 也可以）；網頁版會提供在那裡開啟的選項。",
        lim3="有些精華只在少數國家播放。Ralenti 會優先顯示你看得到的。",
        vpn_t="那 VPN 是做什麼用的？",
        vpn1="大多數比賽都不需要。但有些頻道只對少數國家開放精華：例如在台灣，美國頻道的影片可能會被封鎖。",
        vpn2="遇到這種情況時，如果同一場比賽有其他版本，Ralenti 會改用另一個。如果沒有，VPN 可以讓你的連線經由另一個國家，影片就會像你人在當地一樣開啟。",
        vpn3="應用程式的 <b>VPN</b> 畫面會比較幾個方案，並連到它們的官方網站。目前這些連結都不是聯盟行銷連結：Ralenti 不從中賺錢。如果日後有變，該畫面會在相關方案上註明。",
        who_t="Ralenti 是誰做的",
        who_lead="一個小型的獨立專案，免費且無廣告。Ralenti 不向你要求任何東西，所有程式碼都公開：每一項承諾你都可以自行查證。",
        who_code="在 GitHub 上閱讀程式碼",
        who_p1_t="獨立",
        who_p1="與任何聯賽、球隊、轉播單位或 YouTube 都沒有關係。沒有人付錢換取優先顯示。",
        who_p2_t="不蒐集你的資料",
        who_p2="不需帳號、電子郵件或電話號碼。你的設定只留在你的裝置上。",
        who_p3_t="只看你的國家",
        who_p3="網頁版只會查詢你的連線位於哪個國家，以便知道哪些精華在當地看得到。",
        who_p4_t="直接來自 YouTube",
        who_p4="Ralenti 不複製任何影片：它播放的是各聯賽與轉播單位在 YouTube 上發布的影片，並遵守 YouTube 的規則。",
        beta="Beta",
        who_ask_t="有問題、發現錯誤，或有想法？",
        who_ask="到 GitHub 寫給我們。問題和回答都是公開的，對大家都有幫助。",
        who_ask_btn="提出問題",
        source="原始碼",
        fonts="Big Shoulders 和 Barlow 字型採用 SIL Open Font License",
        news="最新消息",
        dev_atv="Android TV、Google TV",
        dev_desk="電腦",
        dev_ios="iPhone、iPad",
        dev_phone="Android 手機",
        dev_tv="Samsung 或 LG 電視",
        sport_basketball="籃球",
        sport_football="足球",
        sport_rugby="橄欖球",
        sport_mma="MMA",
        sport_tennis="網球",
    ),
}

PAGE = Template("""<!DOCTYPE html>
<html lang="$code">
<head>
<meta charset="utf-8">
<script>(function(){var t=null;try{t=localStorage.getItem("ralenti-theme")}catch(e){}if(t!=="light"&&t!=="dark")t=window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";document.documentElement.setAttribute("data-theme",t)})()</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title</title>
<meta name="description" content="$description">
<meta name="theme-color" content="#0A1610">
<link rel="canonical" href="https://ralenti.app/$self">
<!-- Link previews (WhatsApp, Messages, social networks): the picture is made for each language. -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ralenti">
<meta property="og:url" content="https://ralenti.app/$self">
<meta property="og:title" content="$title">
<meta property="og:description" content="$description">
<meta property="og:locale" content="$og_locale">
<meta property="og:image" content="https://ralenti.app/assets/og-$og_code.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="$title">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">$jsonld</script>
$alternates
<link rel="icon" href="${up}assets/icon.svg?v=124e2392" type="image/svg+xml">
<link rel="icon" href="${up}assets/icon-32.png?v=124e2392" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="${up}apple-touch-icon.png?v=124e2392">
<script>
  // Which device the visitor is on, so the page leads with its own way in. A choice made on the page wins.
  (function () {
    var d, u = navigator.userAgent;
    try { d = localStorage.getItem("device"); } catch (e) {}
    if (!/^(atv|tv|ios|phone|desk)$$/.test(d || "")) {
      if (/Tizen|Web0S|webOS|SMART-TV|SmartTV|NetCast/i.test(u)) d = "tv";
      else if (/iPhone|iPad|iPod/.test(u) || (/Macintosh/.test(u) && navigator.maxTouchPoints > 1)) d = "ios";
      else if (/Android/.test(u)) d = /\\bTV\\b|AFT|BRAVIA|GoogleTV|Chromecast|SHIELD|MiBOX|SmartTV|Android TV/i.test(u) ? "atv" : "phone";
      else d = "desk";
    }
    document.documentElement.setAttribute("data-device", d);
    if (/AFT[A-Z0-9]|Amazon Fire TV|FireTV/.test(u)) document.documentElement.setAttribute("data-fire", "");
    // The page's motion (below) only once this script has run: without it, nothing is ever hidden.
    if ("IntersectionObserver" in window) document.documentElement.classList.add("mo");
  })();
</script>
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
  body { margin: 0; color: var(--ink); font: 400 var(--text)/1.6 Barlow, system-ui, sans-serif; -webkit-font-smoothing: antialiased; }
  /* Barlow and Big Shoulders have no Thai: the system's Thai font, and room for the marks above the line. */
  /* Big Shoulders and Barlow have no Greek letters: Fira Sans (Extra Condensed for the titles) has them, OFL too. */
  @font-face { font-family: "Fira Sans Extra Condensed"; src: url(${up}assets/fira_sans_extra_condensed_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; }
  @font-face { font-family: "Fira Sans"; src: url(${up}assets/fira_sans_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; }
  @font-face { font-family: "Fira Sans"; src: url(${up}assets/fira_sans_semibold.woff2) format("woff2"); font-weight: 600; font-display: swap; }
  /* The bar, the footer, the chips and the buttons name Barlow themselves, so the rule on body never reached them and
     their Greek letters fell to a system font (the user, 24 Dec 2026: one font with the Greek letters). As for Arabic:
     Fira under our families' names, for the Greek letters only, on every page (the language list says « Ελληνικά »). */
  @font-face { font-family: "Big Shoulders"; src: url(${up}assets/fira_sans_extra_condensed_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
  @font-face { font-family: Barlow; src: url(${up}assets/fira_sans_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
  @font-face { font-family: Barlow; src: url(${up}assets/fira_sans_semibold.woff2) format("woff2"); font-weight: 600; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
  html:lang(el) :is(body, .sb, .sb *, footer, .k, .sg h2, .sg-send, button, input, select, textarea, small) { font-family: "Fira Sans", Barlow, system-ui, sans-serif; }
  html:lang(el) :is(h1, h2, h3) { font-family: "Fira Sans Extra Condensed", "Big Shoulders", sans-serif; }
  /* The name in the bar is the mark: Big Shoulders in every language (UX, 24 Dec 2026). */
  html:lang(el) .sb .sb-brand span { font-family: "Big Shoulders", Impact, sans-serif; }
  /* Japanese: Noto Sans JP (OFL, cut to the characters of our Japanese texts; others come from the system),
     Latin letters still in Barlow and Big Shoulders. Lines break between phrases, never inside a word. */
  @font-face { font-family: "Noto Sans JP"; src: url(${up}assets/noto_sans_jp_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; }
  @font-face { font-family: "Noto Sans JP"; src: url(${up}assets/noto_sans_jp_semibold.woff2) format("woff2"); font-weight: 600; font-display: swap; }
  @font-face { font-family: "Noto Sans JP"; src: url(${up}assets/noto_sans_jp_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; }
  html:lang(ja) body { font-family: Barlow, "Noto Sans JP", "Hiragino Sans", "Yu Gothic UI", Meiryo, sans-serif; line-height: 1.75; }
  html:lang(ja) :is(h1, h2, h3) { font-family: "Big Shoulders", "Noto Sans JP", "Hiragino Sans", sans-serif; line-height: 1.25; letter-spacing: 0; }
  html:lang(ja) body { word-break: auto-phrase; line-break: strict; }
  /* Traditional Chinese: the system's font (none to download), lines never broken inside a Latin name. */
  html:lang(zh-Hant) body { font-family: Barlow, "PingFang TC", "Microsoft JhengHei", "Noto Sans CJK TC", "Noto Sans TC", sans-serif; line-height: 1.75; line-break: strict; }
  html:lang(zh-Hant) :is(h1, h2, h3) { font-family: "Big Shoulders", "PingFang TC", "Microsoft JhengHei", "Noto Sans CJK TC", "Noto Sans TC", sans-serif; line-height: 1.25; letter-spacing: 0; word-break: keep-all; overflow-wrap: anywhere; }
  html:lang(zh-Hant) .hero h1 { font-size: clamp(1.75rem, 1rem + 3.2vw, 3rem); }
  html:lang(zh-Hant) .hero h1 em { display: block; }
  html:lang(th) body { font-family: Barlow, "Noto Sans Thai", "Sukhumvit Set", "Leelawadee UI", Tahoma, sans-serif; }
  html:lang(th) :is(h1, h2, h3) { font-family: "Big Shoulders", "Noto Sans Thai", "Sukhumvit Set", "Leelawadee UI", sans-serif; line-height: 1.35; }
  img { max-width: 100%; height: auto; display: block; }
  .wrap { max-width: 74rem; margin: 0 auto; padding-left: max(var(--gutter), env(safe-area-inset-left)); padding-right: max(var(--gutter), env(safe-area-inset-right)); }
  h1, h2, h3 { font-family: "Big Shoulders", Impact, sans-serif; font-weight: 800; text-transform: uppercase; letter-spacing: .01em; line-height: 1; margin: 0; text-wrap: balance; }
  h2 { font-size: var(--h2); margin: 0 0 1.2rem; }
  h3 { font-size: 1.35rem; margin-bottom: .4rem; }
  p { margin: 0 0 1rem; }
  p, li { text-wrap: pretty; }
  .measure { max-width: 46rem; }
  a { color: var(--accent-ink); text-underline-offset: .18em; }
  .muted { color: var(--muted); }
  code { background: var(--panel); border: 1px solid var(--line); padding: .05rem .4rem; border-radius: 6px; font-size: .9em; overflow-wrap: anywhere; }
  :focus { outline: none; }
  :focus-visible { outline: 3px solid var(--accent-line); outline-offset: 3px; border-radius: 6px; }

  /* Buttons: at least 44 px high, side by side when they fit. */
  .actions { display: flex; flex-wrap: wrap; gap: .7rem; margin-top: 1.6rem; }
  .btn { display: inline-flex; align-items: center; justify-content: center; gap: .5rem; min-height: 3.2rem; background: var(--accent); color: var(--on-accent); font-weight: 600; font-size: 1.1rem; padding: .7rem 1.5rem; border-radius: 999px; text-decoration: none; transition: background-color .15s, transform .15s; }
  .btn.ghost { background: var(--panel); color: var(--ink); border: 1px solid var(--line); }
  .btn:active { transform: scale(.98); }
  @media (hover: hover) {
    .btn:hover { background: var(--btn-hover); color: var(--on-accent); }
  }
  @media (max-width: 30rem) { .actions .btn { flex: 1 1 100%; } }

  .shot { width: 100%; height: auto; border-radius: var(--radius); border: 1px solid var(--line); display: block; box-shadow: 0 30px 80px rgba(0,0,0,.45); background: var(--panel); }

  /* Two columns from tablets in landscape up; one below. */
  .split { display: grid; grid-template-columns: minmax(0, 1fr); gap: clamp(2rem, 1rem + 3vw, 3.5rem); align-items: center; }
  @media (min-width: 60rem) {
    .split { grid-template-columns: minmax(0, 1fr) minmax(0, 1.25fr); }
    .split.flip > :first-child { order: 2; }
  }
  .hero { padding: clamp(2rem, 1rem + 4vw, 4.5rem) 0 var(--space); }
  .hero h1 { font-size: var(--h1); }
  /* Side by side with the screenshot, a smaller title keeps the text column about as tall as the picture. */
  @media (min-width: 60rem) { .hero h1 { font-size: clamp(3rem, 1rem + 3.6vw, 3.6rem); } } /* capped: the column stops growing at 69rem */
  .hero h1 em { font-style: normal; color: var(--accent-ink); }
  /* The name above the sentence, inside the h1 (the user, 23 Dec 2026, choice A): search engines read « Ralenti Tous… » */
  .hero h1 .nm { display: block; font-size: .42em; line-height: 1; letter-spacing: .08em; color: var(--accent-ink); margin-bottom: .25em; }
  .hero .lead { font-size: clamp(1.08rem, 1rem + .4vw, 1.25rem); color: var(--muted); margin-top: 1.2rem; max-width: 32rem; }

  section { padding: var(--space) 0; border-top: 1px solid var(--line); }
  /* Grids that pick their own number of columns from the room they have. */
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr)); gap: clamp(.8rem, .5rem + 1vw, 1.2rem); }
  .card { background: var(--panel); border-radius: var(--radius); padding: 1.4rem 1.4rem .6rem; }
  .card p { color: var(--muted); font-size: 1rem; }
  .pair { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 22rem), 1fr)); gap: clamp(.8rem, .5rem + 1vw, 1.2rem); margin-top: 2rem; }
  .three { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr)); gap: clamp(.8rem, .5rem + 1vw, 1.2rem); margin: 2rem 0 1.6rem; }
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

  h4 { font-size: 1.05rem; margin: 1.6rem 0 .5rem; }

  /* The way in for the visitor's device. Without script, the Android TV one and every set of steps show. */
  .get .actions { margin-top: 1.6rem; }
  .or-web { margin: .5rem 0 0; font-size: .98rem; }
  /* Computer: the two buttons one under the other, as wide as the longer, in every language. */
  .hv.desk .actions { display: inline-grid; grid-template-columns: minmax(0, max-content); }
  @media (max-width: 30rem) { .hv.desk .actions { display: grid; grid-template-columns: 1fr; } }
  .or-web a { color: var(--muted); text-underline-offset: .2em; }
  .or-web a:hover { color: var(--ink); }
  .get .note { color: var(--muted); font-size: .98rem; margin: .8rem 0 0; max-width: 32rem; }
  .get .meta { font-size: .88rem; color: var(--muted); margin: .5rem 0 0; }
  .get .meta .version:not(:empty)::after { content: " · "; }
  .get .meta .bt { margin-inline-end: .5rem; }
  #nouveautes { scroll-margin-top: 5rem; }
  /* « En bêta, amélioré chaque jour »: the changes along a line, the newest first (UX's mock-up, ux/maquettes/nouveautes). */
  .nv-head { max-width: 46rem; }
  .nv-head .lead { color: var(--muted); font-size: clamp(1.05rem, 1rem + .3vw, 1.2rem); margin: .8rem 0 0; }
  .nv { list-style: none; margin: 1.6rem 0 0; padding: 0; border-inline-start: 2px solid var(--line); max-width: 52rem; }
  .nv li { position: relative; padding: 0 0 1.25rem; padding-inline-start: 1.4rem; display: grid; grid-template-columns: 5.2rem minmax(0, 1fr); gap: .2rem 1rem; }
  .nv li::before { content: ""; position: absolute; inset-inline-start: -6px; top: .5rem; width: 10px; height: 10px; border-radius: 50%; background: var(--accent); }
  .nv time { color: var(--muted); font-size: .9rem; padding-top: .15rem; }
  .nv b { display: block; color: var(--ink); font-size: 1.05rem; }
  .nv p { margin: .15rem 0 0; color: var(--muted); font-size: .95rem; line-height: 1.45; }
  .nv .k { display: inline-block; font: 600 .68rem Barlow, sans-serif; text-transform: uppercase; letter-spacing: .05em; border: 1px solid var(--line); color: var(--muted); border-radius: 99px; padding: .05rem .5rem; margin-inline-end: .5rem; vertical-align: .12em; }
  .nv .k.comp { border-color: var(--accent-line); color: var(--accent-ink); }
  .nv .k.lang { border-color: #6cb6ff; color: #9fd0ff; }
  .nv .k.device { border-color: #ffb86b; color: #ffcf9c; }
  /* A card's hairline: 1 px in the light theme, nothing in the dark (never a shadow; UX, L3). */
  .card, .sport, .ask { box-shadow: inset 0 0 0 1px var(--card-line); }
  html[data-theme="light"] .nv .k.lang { border-color: #5B9BDD; color: #1F5FA8; }
  html[data-theme="light"] .nv .k.device { border-color: #D9923B; color: #8A4F0B; }
  /* The light theme: the app's screenshots stay dark, under a lighter shadow. */
  html[data-theme="light"] .shot { box-shadow: 0 24px 60px rgba(14,26,20,.16); }
  .nv-all > summary { list-style: none; cursor: pointer; display: inline-flex; align-items: center; gap: .5rem; min-height: 2.75rem; margin-top: .2rem; color: var(--accent-ink); font-weight: 600; }
  .nv-all > summary::-webkit-details-marker { display: none; }
  .nv-all > summary::after { content: ""; width: .45rem; height: .45rem; border-right: 2px solid currentColor; border-bottom: 2px solid currentColor; transform: translateY(-.15rem) rotate(45deg); transition: transform .15s; }
  .nv-all[open] > summary::after { transform: translateY(.1rem) rotate(-135deg); }
  .nv-all .nv { margin-top: .6rem; }
  @media (max-width: 40rem) { .nv li { grid-template-columns: minmax(0, 1fr); } .nv time { padding: 0; } }
  .get .meta .beta { display: inline-block; padding: .05rem .5rem; border: 1px solid var(--accent-line); border-radius: 999px; color: var(--accent-ink); font-weight: 600; font-size: .8rem; text-decoration: none; vertical-align: .05em; }
  .get .meta .beta:hover { background: var(--accent); color: var(--on-accent); }
  .fi { display: none; }
  html[data-fire] .fi { display: inline; }
  html[data-fire] .nf { display: none; }
  html[data-device="tv"] .meta .version, html[data-device="ios"] .meta .version, html[data-device="desk"] .meta .version { display: none; }
  .more { margin-top: 1.1rem; }
  .more summary { cursor: pointer; color: var(--muted); font-size: .92rem; display: inline-flex; align-items: center; gap: .4rem; min-height: 2.75rem; list-style: none; }
  .more summary::-webkit-details-marker { display: none; }
  .more summary::after { content: ""; width: .45rem; height: .45rem; border-right: 2px solid currentColor; border-bottom: 2px solid currentColor; transform: translateY(-.15rem) rotate(45deg); transition: transform .15s; }
  .more[open] summary::after { transform: translateY(.1rem) rotate(-135deg); }
  .more .devices { margin-top: .3rem; }
  .hv { display: none; }
  html:not([data-device]) .hv.atv { display: block; }
  .devices { display: flex; flex-wrap: wrap; align-items: center; gap: .4rem; margin-top: 1.4rem; font-size: .92rem; }
  .devices a { color: var(--ink); text-decoration: none; border: 1px solid var(--line); border-radius: 999px; padding: .4rem .8rem; min-height: 2.2rem; display: inline-flex; align-items: center; }
  .devices.tabs { margin: 1.2rem 0 2rem; font-size: 1rem; }
  .devices.tabs a { padding: .55rem 1rem; min-height: 2.75rem; }
  .panel h3 { margin-bottom: 1rem; }
  html:not([data-device]) .panel { margin-bottom: 2rem; }
  html[data-device] .panel h3 { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
  @media (hover: hover) { .devices a:hover { background: var(--panel); } .more summary:hover { color: var(--ink); } }
$device_css

  /* On the root, for a browser in another language: a bar offering its own page. */

  /* Every competition, by sport. */
  /* Football in groups on the left, the other sports stacked on the right, each box as tall as its content (UX's A). */
  .sports { display: grid; grid-template-columns: minmax(0, 1fr); gap: clamp(.8rem, .5rem + 1vw, 1.2rem); margin-top: 1.6rem; align-items: start; }
  @media (min-width: 56rem) { .sports { grid-template-columns: minmax(0, 2fr) minmax(0, 1fr); } }
  .sports .side { display: grid; gap: inherit; }
  .sport { background: var(--panel); border-radius: var(--radius); padding: 1.3rem 1.4rem; }
  .sport h3 small { color: var(--muted); font: 600 1rem/1 Barlow, system-ui, sans-serif; margin-inline-start: .3rem; }
  .sport h4 { margin: 0 0 .5rem; font-size: .8rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }
  .sport .grp + .grp { margin-top: 1.1rem; }
  .sport ul { list-style: none; padding: 0; margin: .6rem 0 0; display: flex; flex-wrap: wrap; gap: .4rem; }
  .sport .grp ul { margin: 0; }
  .sport li { display: flex; }
  .sport li, .sport li a { align-items: center; gap: .45rem; background: var(--panel2); border-radius: 999px; padding: .3rem .8rem; font-size: .95rem; }
  .sport li:has(a) { padding: 0; background: none; }
  .sport li a { display: flex; color: inherit; text-decoration: none; box-shadow: inset 0 0 0 1px var(--chip-line); }
  .sport li a i { font-style: normal; color: var(--accent-ink); }
  @media (hover: hover) { .sport li a:hover { box-shadow: inset 0 0 0 1.5px var(--accent-line); } }
  .sport li a:focus-visible { outline: 2px solid var(--accent-line); outline-offset: 2px; }
  .sport .fl { width: 20px; height: 15px; border-radius: 2px; flex: none; object-fit: cover; }
  .sport span.fl { width: auto; height: auto; line-height: 1; }
  .about { display: grid; grid-template-columns: minmax(0, 1fr); gap: clamp(1.6rem, 1rem + 2vw, 3rem); align-items: start; }
  @media (min-width: 60rem) { .about { grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr); } }
  .about-head h2 { margin-bottom: .8rem; }
  .about-head .lead { color: var(--muted); font-size: clamp(1.05rem, 1rem + .3vw, 1.2rem); margin: 0 0 1.4rem; max-width: 30rem; }
  .promises { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr)); gap: 1.6rem 2rem; }
  .promises li { display: flex; gap: 1rem; align-items: flex-start; }
  .promises .ico { flex: none; width: 2.6rem; height: 2.6rem; padding: .6rem; border-radius: 50%; background: var(--panel); fill: none; stroke: var(--accent-ink); stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
  .promises b { display: block; font-size: 1.08rem; margin: .15rem 0 .3rem; }
  .promises p { color: var(--muted); margin: 0; font-size: .98rem; }
  .ask { margin-top: clamp(2rem, 1.4rem + 2vw, 3rem); display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem 2rem; background: var(--panel); border-radius: var(--radius); padding: 1.3rem 1.5rem; border-left: 3px solid var(--accent-line); }
  .ask p { margin: 0; color: var(--muted); max-width: 40rem; }
  .ask b { color: var(--ink); display: block; font-size: 1.1rem; margin-bottom: .2rem; }

  @media (prefers-reduced-motion: reduce) { *, *::before, *::after { transition: none !important; animation: none !important; } }
  /* Motion (the user, 12 Dec 2026: « oui, confie A, B »), only for those who did not ask for less, and only upright,
     so Arabic moves the same. A: once, at opening, the title, its line and the buttons rise 22 px one after the
     other, and the TV picture settles from 104.5 %. B: the sections' blocks and cards rise 26 px as they come on
     screen (the script at the bottom adds .in). Both wait for html.mo, which the script in <head> sets. */
  @media (prefers-reduced-motion: no-preference) {
    html.mo .hero h1, html.mo .hero .lead, html.mo .hero .get { animation: rise 1.1s cubic-bezier(.16, 1, .3, 1) backwards; }
    html.mo .hero .lead { animation-delay: .15s; }
    html.mo .hero .get { animation-delay: .3s; }
    html.mo .hero > .shot { animation: settle 1.6s cubic-bezier(.16, 1, .3, 1) .2s backwards; }
    @keyframes rise { from { opacity: 0; transform: translateY(22px); } to { opacity: 1; transform: none; } }
    @keyframes settle { from { opacity: 0; transform: scale(1.045); } to { opacity: 1; transform: none; } }
    html.mo :is(main > section > *, .cards .card, .pair figure, .three figure, .sport) { opacity: 0; transform: translateY(26px);
      transition: opacity .9s cubic-bezier(.16, 1, .3, 1), transform .9s cubic-bezier(.16, 1, .3, 1); transition-delay: calc(var(--i, 0) * 90ms); }
    html.mo :is(main > section > *, .cards .card, .pair figure, .three figure, .sport).in { opacity: 1; transform: none; }
  }
  /* The logo's signature, drawn by the script under the bar: the ball may rise a little above the logo and the ▶ comes
     in from above, inside the bar. */
  .sb-brand .sb-sig { height: calc(var(--wm) * .8); width: calc(var(--wm) * .8 * 69.54 / 62.71); overflow: visible; clip-path: inset(-60% -15% -4% -15%); }
</style>
<style>$sitebar_css$suggest_css$sitefoot_css</style>
</head>
<body>
$sitebar
<script>
  // The logo's signature (the user, 12 Dec 2026: « oui, confie et publie dès ton bon »; ux/logo/README.md and
  // reference.html, setT and bandD): on this page, once, the ▶ falls on a football, which sinks till only its arc
  // shows, then « RALENTI » fades in; the last frame is the logo itself. Nothing moves for those who asked for less.
  (function () {
    var a = document.querySelector(".sb-brand"), img = a && a.querySelector("img"), word = a && a.querySelector("span");
    if (!img || !word || !window.matchMedia || !matchMedia("(prefers-reduced-motion: no-preference)").matches) return;
    var box = document.createElement("span");
    box.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-35.02 -80.93 69.54 62.71" aria-hidden="true" class="sb-sig" width="70" height="63"><defs><mask id="k38" maskUnits="userSpaceOnUse" x="-999" y="-999" width="2000" height="2000"><rect x="-999" y="-999" width="2000" height="2000" fill="#fff"/><path class="mt" d="M-28.02 -73.93L19.98 -53.93L19.98 -53.93L17.98 -53.09L15.98 -52.26L13.98 -51.43L11.98 -50.59L9.98 -49.76L7.98 -48.93L5.98 -48.09L3.98 -47.26L1.98 -46.43L-0.02 -45.59L-2.02 -44.76L-4.02 -43.93L-6.02 -43.09L-8.02 -42.26L-10.02 -41.43L-12.02 -40.59L-14.02 -39.76L-16.02 -38.93L-18.02 -38.09L-20.02 -37.26L-22.02 -36.43L-24.02 -35.59L-26.02 -34.76L-28.02 -33.93Z" fill="#000" stroke="#000" stroke-width="12" stroke-linejoin="round"/><path d="M-28.79 -35.77L-26.79 -36.61L-24.79 -37.44L-22.79 -38.27L-20.79 -39.11L-18.79 -39.94L-16.79 -40.77L-14.79 -41.61L-12.79 -42.44L-10.79 -43.27L-8.79 -44.11L-6.79 -44.94L-4.79 -45.77L-2.79 -46.61L-0.79 -47.44L1.21 -48.27L3.21 -49.11L5.21 -49.94L7.21 -50.77L9.21 -51.61L11.21 -52.44L13.21 -53.27L15.21 -54.11L17.21 -54.94L19.21 -55.77L23.44 -45.62L21.44 -44.79L19.44 -43.95L17.44 -43.12L15.44 -42.29L13.44 -41.45L11.44 -40.62L9.44 -39.79L7.44 -38.95L5.44 -38.12L3.44 -37.29L1.44 -36.45L-0.56 -35.62L-2.56 -34.79L-4.56 -33.95L-6.56 -33.12L-8.56 -32.29L-10.56 -31.45L-12.56 -30.62L-14.56 -29.79L-16.56 -28.95L-18.56 -28.12L-20.56 -27.29L-22.56 -26.45L-24.56 -25.62Z" fill="#000"/><circle cx="-28.02" cy="-33.93" r="9.00" fill="#000"/><circle cx="19.98" cy="-53.93" r="9.00" fill="#000"/></mask></defs><g class="mv" transform="translate(0 -59.21)"><path class="band" fill="#B6F000" fill-rule="evenodd" data-m="url(#k38)" stroke="#B6F000" stroke-width="4" stroke-linejoin="round" d="M-37.00 0A37 37 0 1 1 37.00 0A37 37 0 1 1 -37.00 0ZM-29.00 0A29 29 0 1 1 29.00 0A29 29 0 1 1 -29.00 0Z"/></g><clipPath id="gc13"><rect x="-500" y="-500" width="1000" height="481.79"/></clipPath><g clip-path="url(#gc13)"><g class="mv" transform="translate(0 -59.21)"><clipPath id="ic14"><circle cx="0" cy="0" r="27.50"/></clipPath><g class="pat" clip-path="url(#ic14)" fill="#B6F000" stroke="#B6F000" stroke-width="2.40" stroke-linecap="round"><path d="M0.00 -10.80L10.27 -3.34L6.35 8.74L-6.35 8.74L-10.27 -3.34Z" stroke-linejoin="round"/><path d="M0.00 -19.98L-9.76 -27.07L-6.03 -38.54L6.03 -38.54L9.76 -27.07Z" stroke-linejoin="round"/><line x1="0.00" y1="-10.80" x2="0.00" y2="-19.98"/><line x1="9.76" y1="-27.07" x2="19.04" y2="-26.21"/><path d="M19.00 -6.17L22.73 -17.65L34.79 -17.65L38.52 -6.17L28.76 0.92Z" stroke-linejoin="round"/><line x1="10.27" y1="-3.34" x2="19.00" y2="-6.17"/><line x1="28.76" y1="0.92" x2="30.81" y2="10.01"/><path d="M11.74 16.16L23.81 16.16L27.53 27.64L17.77 34.72L8.02 27.64Z" stroke-linejoin="round"/><line x1="6.35" y1="8.74" x2="11.74" y2="16.16"/><line x1="8.02" y1="27.64" x2="0.00" y2="32.40"/><path d="M-11.74 16.16L-8.02 27.64L-17.77 34.72L-27.53 27.64L-23.81 16.16Z" stroke-linejoin="round"/><line x1="-6.35" y1="8.74" x2="-11.74" y2="16.16"/><line x1="-23.81" y1="16.16" x2="-30.81" y2="10.01"/><path d="M-19.00 -6.17L-28.76 0.92L-38.52 -6.17L-34.79 -17.65L-22.73 -17.65Z" stroke-linejoin="round"/><line x1="-10.27" y1="-3.34" x2="-19.00" y2="-6.17"/><line x1="-22.73" y1="-17.65" x2="-19.04" y2="-26.21"/></g></g></g><g class="mv" transform="translate(0 -59.21)"><g class="fall" transform="translate(0 -40)"><g class="tri" data-bx="-28.02" data-by="-33.93" transform="translate(-28.02 -33.93) scale(1.000 1.000) translate(28.02 33.93)"><path d="M-28.02 -73.93L19.98 -53.93L19.98 -53.93L17.98 -53.09L15.98 -52.26L13.98 -51.43L11.98 -50.59L9.98 -49.76L7.98 -48.93L5.98 -48.09L3.98 -47.26L1.98 -46.43L-0.02 -45.59L-2.02 -44.76L-4.02 -43.93L-6.02 -43.09L-8.02 -42.26L-10.02 -41.43L-12.02 -40.59L-14.02 -39.76L-16.02 -38.93L-18.02 -38.09L-20.02 -37.26L-22.02 -36.43L-24.02 -35.59L-26.02 -34.76L-28.02 -33.93Z" fill="none" stroke="#B6F000" stroke-width="12" stroke-linejoin="round"/></g></g></g></svg>';
    var el = box.firstChild, fall = el.querySelector(".fall"), tri = el.querySelector(".tri"), mvs = el.querySelectorAll(".mv"),
      band = el.querySelector(".band"), pat = el.querySelector(".pat");
    var R0 = 33, W = 12, RC = 2, YL = -R0 * Math.cos(113 / 2 * Math.PI / 180), DROP = R0 + W / 2 - YL + 2,
      TF = .85, TS = .22, TK = 1.9, END = TF + TS + TK, f2 = function (n) { return n.toFixed(2); };
    function circ(q) { return "M" + f2(-q) + " 0A" + q + " " + q + " 0 1 1 " + f2(q) + " 0A" + q + " " + q + " 0 1 1 " + f2(-q) + " 0Z"; }
    function bandD(yl) {
      var Ro = R0 + W / 2 - RC, Ri = R0 - W / 2 + RC, y = yl - RC;
      if (y >= Ro) return circ(Ro) + circ(Ri);
      var xo = Math.sqrt(Ro * Ro - y * y), lg = y > 0 ? 1 : 0, top = "M" + f2(-xo) + " " + f2(y) + "A" + f2(Ro) + " " + f2(Ro) + " 0 " + lg + " 1 " + f2(xo) + " " + f2(y);
      if (y >= Ri) return top + "Z" + circ(Ri);
      var xi = Math.sqrt(Ri * Ri - y * y);
      return top + "L" + f2(xi) + " " + f2(y) + "A" + f2(Ri) + " " + f2(Ri) + " 0 " + lg + " 0 " + f2(-xi) + " " + f2(y) + "Z";
    }
    function setT(T) {
      var fy = T < TF ? -(1 - Math.pow(T / TF, 3)) * 95 : 0, sq = 1, bx = tri.getAttribute("data-bx"), by = tri.getAttribute("data-by");
      if (T >= TF && T < TF + TS) sq = 1 - .07 * Math.sin(Math.PI * (T - TF) / TS);
      fall.setAttribute("transform", "translate(0 " + f2(fy) + ")");
      tri.setAttribute("transform", "translate(" + bx + " " + by + ") scale(" + (2 - sq).toFixed(3) + " " + sq.toFixed(3) + ") translate(" + -bx + " " + -by + ")");
      var u = T < TF ? 0 : Math.min(1, (T - TF) / (TS + TK)), y = -DROP * (1 - (T < TF ? 0 : 1 - Math.pow(1 - u, 3)));
      for (var i = 0; i < mvs.length; i++) mvs[i].setAttribute("transform", "translate(0 " + f2(y) + ")");
      band.setAttribute("d", bandD(YL - y));
      var FS = TF + TS + TK * .45;
      pat.style.opacity = T < FS ? 1 : Math.max(0, 1 - (T - FS) / (END - FS));
      if (T < TF) mvs[0].removeAttribute("mask"); else mvs[0].setAttribute("mask", band.getAttribute("data-m"));
      el.style.opacity = Math.min(1, T / .25);
    }
    setT(0);
    img.parentNode.replaceChild(el, img);
    word.style.opacity = 0;
    var t0 = performance.now() + 300;
    function step(t) {
      var T = Math.max(0, (t - t0) / 1000);
      setT(Math.min(T, END));
      if (T >= END - .5 && word.style.opacity === "0") { word.style.transition = "opacity .5s"; word.style.opacity = 1; }
      if (T < END) requestAnimationFrame(step); else el.parentNode.replaceChild(img, el);
    }
    requestAnimationFrame(step);
  })();
</script>

<main class="wrap">
  <div class="hero split">
    <div>
      <h1><span class="nm">Ralenti</span> $h1</h1>
      <p class="lead">$lead</p>
      <div class="get">
        <div class="hv atv">
          <div class="actions"><a class="btn" href="${up}ralenti.apk">$download</a><a class="btn ghost" href="#installer">$how</a></div>
          <p class="note">$get_atv</p>
          <p class="or-web"><a href="${up}web/">$or_web</a></p>
        </div>
        <div class="hv phone">
          <div class="actions"><a class="btn" href="${up}ralenti.apk">$download</a><a class="btn ghost" href="#installer">$how</a></div>
          <p class="note">$get_phone</p>
          <p class="or-web"><a href="${up}web/">$or_web</a></p>
        </div>
        <div class="hv tv">
          <div class="actions"><a class="btn" href="${up}tv/">$open</a></div>
          <p class="note">$get_tv</p>
        </div>
        <div class="hv ios">
          <div class="actions"><a class="btn" href="${up}web/">$open</a></div>
          <p class="note">$get_ios</p>
        </div>
        <div class="hv desk">
          <div class="actions"><a class="btn" href="${up}web/">$open_web</a><a class="btn ghost" href="#installer">$install_tv</a></div>
          <p class="note">$get_desk</p>
        </div>
        <p class="meta"><span class="bt"><a class="beta" href="#nouveautes">$beta</a></span><span class="version"></span><span class="src">$open_src</span></p>
        <details class="more"><summary>$other</summary><nav class="devices" aria-label="$other">$chips</nav></details>
      </div>
    </div>
    <img class="shot" src="${shots}accueil.jpg" alt="$shot_alt" width="1440" height="810" fetchpriority="high">
  </div>

  <section>
    <div class="cards">
      <div class="card"><h3>$leagues_t</h3><p>$leagues</p></div>
      <div class="card"><h3>$length_t</h3><p>$length</p></div>
      <div class="card"><h3>$lang_t</h3><p>$lang</p></div>
    </div>
    <div class="pair">
      <figure><img class="shot" src="${shots}versions.jpg" alt="$versions_alt" loading="lazy" width="1440" height="810"><figcaption>$versions_cap</figcaption></figure>
      <figure><img class="shot" src="${shots}reglages.jpg" alt="$player_alt" loading="lazy" width="1440" height="810"><figcaption>$player_cap</figcaption></figure>
    </div>
  </section>

  <section id="competitions">
    <h2>$cov_t</h2>
    <p class="measure muted">$cov</p>
    <div class="sports">$coverage</div>
  </section>

  <section id="explorer">
    <h2>$mp_t</h2>
    <p class="measure muted">$mp</p>
    <div class="three">
      <figure><img class="shot" src="${shots_exp}explorer_coupe.jpg" alt="" loading="lazy" width="960" height="600"><figcaption>$mp_cap1</figcaption></figure>
      <figure><img class="shot" src="${shots_exp}explorer_match.jpg" alt="" loading="lazy" width="960" height="600"><figcaption>$mp_cap2</figcaption></figure>
      <figure><img class="shot" src="${shots_exp}explorer_combat.jpg" alt="" loading="lazy" width="960" height="600"><figcaption>$mp_cap3</figcaption></figure>
    </div>
    <div class="actions"><a class="btn" href="match/">$mp_btn</a></div>
  </section>

  <section id="installer">
    <h2>$inst_t</h2>
    <p class="muted">$inst_lead</p>
    <nav class="devices tabs" aria-label="$inst_t">$chips</nav>
    <div class="panel atv" id="i-atv">
      <h3>$tv_t</h3>
      <ol class="steps"><li><span class="nf">$tv1</span><span class="fi">$tv1_fire</span></li><li>$tv2</li><li>$tv3</li><li><span class="nf">$tv4</span><span class="fi">$tv4_fire</span></li><li>$tv5</li></ol>
      <h4>$tv_other_t</h4>
      <ul class="plain"><li>$tv_other1</li><li>$tv_other2</li></ul>
    </div>
    <div class="panel tv" id="i-tv">
      <h3>$st_t</h3>
      <ol class="steps"><li>$st1</li><li>$st2</li><li>$st3</li><li>$st4</li></ol>
    </div>
    <div class="panel ios" id="i-ios">
      <h3>$ios_t</h3>
      <ol class="steps"><li>$io1</li><li>$io2</li><li>$io3</li></ol>
    </div>
    <div class="panel phone" id="i-phone">
      <h3>$ph_t</h3>
      <ol class="steps"><li>$ph1</li><li>$ph2</li><li>$ph3</li></ol>
    </div>
    <div class="panel desk" id="i-desk">
      <h3>$desk_t</h3>
      <ol class="steps"><li>$dk1</li><li>$dk2</li></ol>
    </div>
    <div class="panel atv phone">
      <h4>$updates_t</h4>
      <p class="measure">$updates</p>
    </div>
  </section>

  <section class="twocol">
    <div>
      <h2>$lim_t</h2>
      <ul class="plain"><li>$lim1</li><li>$lim2</li><li>$lim3</li></ul>
    </div>
    <div id="vpn">
      <h2>$vpn_t</h2>
      <p>$vpn1</p>
      <p>$vpn2</p>
      <p class="muted">$vpn3</p>
      <p><a href="${up}${vpn_self}vpn/">$vpn_more →</a></p>
    </div>
  </section>

  <section id="nouveautes">
    <div class="nv-head"><h2>$nv_t</h2><p class="lead">$nv_lead</p></div>
    $nv_list
  </section>

  <section id="ralenti">
    <div class="about">
      <div class="about-head">
        <h2>$who_t</h2>
        <p class="lead">$who_lead</p>
        <a class="btn ghost" href="https://github.com/atchoupitchou/ralenti">$who_code</a>
      </div>
      <ul class="promises">
        <li><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 21V4m0 0h11l-2 4 2 4H5"/></svg><div><b>$who_p1_t</b><p>$who_p1</p></div></li>
        <li><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg><div><b>$who_p2_t</b><p>$who_p2</p></div></li>
        <li><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/></svg><div><b>$who_p3_t</b><p>$who_p3</p></div></li>
        <li><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M10 9.2v5.6l4.8-2.8z"/></svg><div><b>$who_p4_t</b><p>$who_p4</p></div></li>
      </ul>
    </div>
    <div class="ask">
      <p><b>$who_ask_t</b> $who_ask</p>
      <a class="btn" href="https://github.com/atchoupitchou/ralenti/issues">$who_ask_btn</a>
    </div>
  </section>
</main>
$suggest
$sitefoot
<script>
  // Picking another device shows its button and its steps, here and on the next visit.
  document.querySelectorAll("[data-dev]").forEach(a => a.addEventListener("click", e => {
    e.preventDefault();
    document.documentElement.setAttribute("data-device", a.dataset.dev);
    const more = a.closest("details"); if (more) more.open = false;
    try { localStorage.setItem("device", a.dataset.dev); } catch (x) {}
  }));
  // The foot's « Sur mon téléphone » (…#i-phone): the phone's steps, whatever the visitor's device.
  function toPhone() {
    if (location.hash !== "#i-phone") return;
    document.documentElement.setAttribute("data-device", "phone");
    document.getElementById("installer").scrollIntoView();
  }
  toPhone(); addEventListener("hashchange", toPhone);
  // The version on offer, from the file the app itself checks.
  fetch("${up}version.json", {cache: "no-store"}).then(r => r.ok ? r.json() : null).then(v => {
    if (v && v.version) document.querySelectorAll(".version").forEach(s => s.textContent =
      $version_js.replace("{v}", v.version).replace("{n}", Math.round(v.size / 1e6)));
  }).catch(() => {});
  // Each block shows as it comes on screen, the ones side by side a little after each other (90 ms a step, at most 4).
  if (document.documentElement.classList.contains("mo")) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    }), {rootMargin: "0px 0px -8% 0px"});
    const rank = list => list.forEach((el, i) => { el.style.setProperty("--i", Math.min(i, 4)); io.observe(el); });
    document.querySelectorAll("main > section").forEach(s => {
      rank([...s.children]);
      s.querySelectorAll(".cards, .pair, .three, .sports").forEach(g => rank([...g.querySelectorAll(":scope > .card, :scope > figure, :scope > .sport, :scope > .side > .sport")]));
    });
  }
</script>
</body>
</html>
""")

# og:locale of each page.
OG_LOCALE = {"fr": "fr_FR", "en": "en_GB", "de": "de_DE", "es": "es_ES", "it": "it_IT", "pt": "pt_PT", "pt-BR": "pt_BR",
             "nl": "nl_NL", "tr": "tr_TR", "el": "el_GR", "ja": "ja_JP", "th": "th_TH", "vi": "vi_VN", "ar": "ar_AR",
             "zh-Hant": "zh_TW", "id": "id_ID"}

# Only on the root. A language picked before on the site is honoured at once. Otherwise nothing moves:
# search engines read the root in English with no stored choice, and must find the French page there; a browser
# in another language gets the bar's line offering its own page instead (sitebar.py).
REDIRECT = Template("""<script>
  (function () {
    var pages = $pages, pick;
    try { pick = localStorage.getItem("lang"); } catch (e) {}
    if (pick && pick !== "$root" && pick in pages) location.replace(pages[pick] + location.hash);
  })();
</script>
""")


DEVICES = ["atv", "tv", "ios", "phone", "desk"]

# For each device: its button in the hero, its steps, its chip lit.
DEVICE_CSS = "\n".join(
    f'  html[data-device="{d}"] .hv.{d} {{ display: block; }}\n'
    f'  html[data-device="{d}"] .panel:not(.{d}) {{ display: none; }}\n'
    f'  html[data-device="{d}"] .devices a[data-dev="{d}"] {{ background: var(--accent); color: var(--on-accent); border-color: var(--accent-line); }}'
    for d in DEVICES)


# ralenti.app/nouveautes/: what changed, version by version, read from the published changelog.json
# (only public versions are in it), in the language picked on the site, else the browser's.
NEWS_T = {
    "fr": ["Nouveautés", "Ce qui a changé dans Ralenti, version par version.", "Le journal n’a pas pu être chargé."],
    "en": ["What’s new", "What changed in Ralenti, version by version.", "The changelog couldn’t be loaded."],
    "de": ["Neuigkeiten", "Was sich in Ralenti geändert hat, Version für Version.", "Die Neuigkeiten konnten nicht geladen werden."],
    "es": ["Novedades", "Lo que ha cambiado en Ralenti, versión a versión.", "No se pudieron cargar las novedades."],
    "it": ["Novità", "Cosa è cambiato in Ralenti, versione per versione.", "Impossibile caricare le novità."],
    "pt": ["Novidades", "O que mudou no Ralenti, versão a versão.", "Não foi possível carregar as novidades."],
    "pt-BR": ["Novidades", "O que mudou no Ralenti, versão por versão.", "Não foi possível carregar as novidades."],
    "nl": ["Wat is er nieuw", "Wat er in Ralenti veranderd is, versie per versie.", "Het overzicht kon niet worden geladen."],
    "tr": ["Yenilikler", "Ralenti’de neyin değiştiği, sürüm sürüm.", "Yenilikler yüklenemedi."],
    "el": ["Τι νέο υπάρχει", "Τι άλλαξε στο Ralenti, έκδοση προς έκδοση.", "Δεν ήταν δυνατή η φόρτωση των νέων."],
    "ja": ["新着情報", "Ralentiの変更点を、バージョンごとに。", "新着情報を読み込めませんでした。"],
    "id": ["Yang baru", "Perubahan Ralenti, versi demi versi.", "Catatan perubahan tidak dapat dimuat."],
    "zh-Hant": ["最新消息", "Ralenti 各版本的變更內容。", "無法載入變更紀錄。"],
    "th": ["มีอะไรใหม่", "สิ่งที่เปลี่ยนไปใน Ralenti ในแต่ละเวอร์ชัน", "โหลดรายการอัปเดตไม่ได้"],
    "vi": ["Có gì mới", "Những thay đổi của Ralenti qua từng phiên bản.", "Không tải được danh sách thay đổi."],
    "ar": ["الجديد", "ما تغيّر في Ralenti، إصدارًا بعد إصدار.", "تعذّر تحميل سجل التغييرات."],
}
NEWS_PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<script>(function(){var t=null;try{t=localStorage.getItem("ralenti-theme")}catch(e){}if(t!=="light"&&t!=="dark")t=window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";document.documentElement.setAttribute("data-theme",t)})()</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ralenti · Nouveautés</title>
<meta name="description" content="Ce qui a changé dans Ralenti, version par version.">
<meta name="theme-color" content="#0A1610">
<link rel="canonical" href="https://ralenti.app/nouveautes/">
<link rel="icon" href="../assets/icon.svg?v=124e2392" type="image/svg+xml">
<link rel="icon" href="../assets/icon-32.png?v=124e2392" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="../apple-touch-icon.png?v=124e2392">
<style>
  @font-face { font-family: "Big Shoulders"; src: url("../assets/big_shoulders_extrabold.ttf"); font-weight: 800; font-display: swap; }
  @font-face { font-family: Barlow; src: url("../assets/barlow_regular.ttf"); font-weight: 400; font-display: swap; }
  /* The bar's language and « Regarder » are semibold: without this face the browser thickened the regular one,
     wider than on the other pages (UX). */
  @font-face { font-family: Barlow; src: url("../assets/barlow_semibold.ttf"); font-weight: 600; font-display: swap; }
  :root { color-scheme: dark; }
  body { margin: 0; background: var(--bg); color: var(--ink); font: 17px/1.5 Barlow, system-ui, sans-serif; }
  /* The site's column, as under the bar on the other pages (UX: the title sat at 352 px, not on the logo's line); the
     reading width stays 46rem. */
  *, *::before, *::after { box-sizing: border-box; }
  .wrap { max-width: 74rem; margin: 0 auto; padding: 24px max(clamp(1.1rem, .6rem + 2.5vw, 2.5rem), env(safe-area-inset-right)) 60px max(clamp(1.1rem, .6rem + 2.5vw, 2.5rem), env(safe-area-inset-left)); }
  .wrap > * { max-width: 46rem; }
  h1 { font: 800 clamp(2.4rem, 6vw, 3.6rem)/1 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; margin: 32px 0 6px; }
  .sub, .when, li { color: var(--muted); }
  article { box-shadow: inset 0 0 0 1px var(--card-line); background: var(--panel); border-radius: 14px; padding: 16px 20px; margin-top: 16px; }
  article h2 { display: flex; align-items: baseline; gap: 12px; margin: 0; font: 800 1.7rem "Big Shoulders", Impact, sans-serif; }
  .when { font: 400 .95rem Barlow, system-ui, sans-serif; }
  article p { margin: 8px 0 4px; }
  ul { margin: 6px 0 0; padding-left: 1.2em; }
  a { color: var(--accent-ink); }
  @font-face { font-family: "Fira Sans Extra Condensed"; src: url(../assets/fira_sans_extra_condensed_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; }
  @font-face { font-family: "Fira Sans"; src: url(../assets/fira_sans_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; }
  @font-face { font-family: "Fira Sans"; src: url(../assets/fira_sans_semibold.woff2) format("woff2"); font-weight: 600; font-display: swap; }
  @font-face { font-family: "Noto Sans JP"; src: url(../assets/noto_sans_jp_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; }
  @font-face { font-family: "Noto Sans JP"; src: url(../assets/noto_sans_jp_semibold.woff2) format("woff2"); font-weight: 600; font-display: swap; }
  @font-face { font-family: "Noto Sans JP"; src: url(../assets/noto_sans_jp_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; }
  html:lang(ja) body, html:lang(ja) .when { font-family: Barlow, "Noto Sans JP", "Hiragino Sans", "Yu Gothic UI", Meiryo, sans-serif; }
  html:lang(ja) :is(h1, article h2) { font-family: "Big Shoulders", "Noto Sans JP", sans-serif; line-height: 1.25; }
  html:lang(ja) body { word-break: auto-phrase; line-break: strict; }
  /* Traditional Chinese: the system's font (none to download), lines never broken inside a Latin name. */
  html:lang(zh-Hant) body { font-family: Barlow, "PingFang TC", "Microsoft JhengHei", "Noto Sans CJK TC", "Noto Sans TC", sans-serif; line-height: 1.75; line-break: strict; }
  html:lang(zh-Hant) :is(h1, h2, h3) { font-family: "Big Shoulders", "PingFang TC", "Microsoft JhengHei", "Noto Sans CJK TC", "Noto Sans TC", sans-serif; line-height: 1.25; letter-spacing: 0; word-break: keep-all; overflow-wrap: anywhere; }
  html:lang(zh-Hant) .hero h1 { font-size: clamp(1.75rem, 1rem + 3.2vw, 3rem); }
  html:lang(zh-Hant) .hero h1 em { display: block; }
  /* The bar, the footer, the chips and the buttons name Barlow themselves, so the rule on body never reached them and
     their Greek letters fell to a system font (the user, 24 Dec 2026: one font with the Greek letters). As for Arabic:
     Fira under our families' names, for the Greek letters only, on every page (the language list says « Ελληνικά »). */
  @font-face { font-family: "Big Shoulders"; src: url(../assets/fira_sans_extra_condensed_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
  @font-face { font-family: Barlow; src: url(../assets/fira_sans_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
  @font-face { font-family: Barlow; src: url(../assets/fira_sans_semibold.woff2) format("woff2"); font-weight: 600; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
  html:lang(el) :is(body, .sb, .sb *, footer, .k, .sg h2, .sg-send, button, input, select, textarea, small, .when) { font-family: "Fira Sans", Barlow, system-ui, sans-serif; }
  html:lang(el) :is(h1, article h2) { font-family: "Fira Sans Extra Condensed", "Big Shoulders", sans-serif; }
  /* The name in the bar is the mark: Big Shoulders in every language (UX, 24 Dec 2026). */
  html:lang(el) .sb .sb-brand span { font-family: "Big Shoulders", Impact, sans-serif; }
</style>
</head>
<body>
$$BARS
<script>
// The page speaks the language picked on the site, else the browser's: its bar first (one <template> each).
(function () {
  var have = $$LANGS, langs = [];
  try { var picked = localStorage.getItem("lang"); if (picked) langs.push(picked); } catch (e) {}
  langs = langs.concat(navigator.languages || [navigator.language || "fr"]);
  var ui = "en";
  for (var i = 0; i < langs.length; i++) {
    var l = String(langs[i]), base = l.split("-")[0].toLowerCase();
    if (have.indexOf(l) >= 0) { ui = l; break; }
    if (/^pt-BR$/i.test(l)) { ui = "pt-BR"; break; }
    if (/^zh-(hant|tw|hk|mo)/i.test(l) && have.indexOf("zh-Hant") >= 0) { ui = "zh-Hant"; break; }
    if (have.indexOf(base) >= 0) { ui = base; break; }
  }
  window.NEWS_UI = ui;
  document.documentElement.lang = ui;
  if (ui === "ar") document.documentElement.dir = "rtl";
  var t = document.getElementById("sb-" + ui);
  t.parentNode.insertBefore(document.importNode(t.content, true), t);
})();
</script>
<div class="wrap">
  <h1 id="t">Notes de version</h1>
  <p class="sub" id="s">Ce qui a changé dans Ralenti, version par version.</p>
  <p class="you"><a id="y" href="../#nouveautes">Ce qui a changé pour toi →</a></p>
  <main id="list"></main>
</div>
<div id="ft"></div>
$$FEET
<script>
(function () {
  var T = $$TITLES;
  var ui = window.NEWS_UI;
  var text = T[ui], notesLang = ui.split("-")[0];
  document.title = "Ralenti · " + text[0];
  document.getElementById("t").textContent = text[0];
  document.getElementById("s").textContent = text[1];
  var you = document.getElementById("y"); you.textContent = text[3]; you.href = text[4];
  var ft = document.getElementById("sf-" + ui); if (ft) document.getElementById("ft").appendChild(document.importNode(ft.content, true));
  var list = document.getElementById("list");
  function add(parent, tag, cls, txt) {
    var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt;
    parent.appendChild(e); return e;
  }
  function day(iso) {
    var d = new Date(iso + "T12:00:00");
    try { return isNaN(d) ? iso : d.toLocaleDateString(ui, { day: "numeric", month: "long", year: "numeric" }); } catch (e) { return iso; }
  }
  fetch("../changelog.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (d) {
    (d.versions || []).forEach(function (v) {
      var notes = v.notes || {}, all = String(notes[ui] || notes[notesLang] || notes.en || notes.fr || "").split("\\n")
        .map(function (l) { return l.trim(); }).filter(Boolean);
      var r = v.releases || [];
      var art = add(list, "article"), h = add(art, "h2", null, v.version);
      add(h, "span", "when", [day(v.date), r.length > 1 ? r[0] + " – " + r[r.length - 1] : ""].filter(Boolean).join(" · "));
      add(art, "p", null, all.filter(function (l) { return !/^[-•]\\s/.test(l); }).join(" "));
      var items = all.filter(function (l) { return /^[-•]\\s/.test(l); });
      if (items.length) { var ul = add(art, "ul"); items.forEach(function (l) { add(ul, "li", null, l.replace(/^[-•]\\s*/, "")); }); }
    });
  }).catch(function () { add(list, "p", "sub", text[2]); });
})();
</script>
</body>
</html>
"""


def leagues_by_sport() -> dict[str, list[tuple[str, str]]]:
    """The competitions the crawler follows, (key, name), from its own catalog, so the page never lags behind it."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
    from highlights.catalog import LEAGUES
    sports: dict[str, list[tuple[str, str]]] = {"football": [], "basketball": [], "rugby": [], "mma": []}
    # Only the sports the site already speaks of: MMA since 0.26 (public 20 Dec 2026); tennis joins once public (the user's yes).
    for lg in LEAGUES:
        if lg["sport"] in sports:
            sports[lg["sport"]].append((lg["key"], lg["name"]))
    return sports


def leagues_with_pages() -> set[str]:
    """The leagues that have match pages: those the crawler gathers games for (backend/highlights/matches.py),
    whose folders docs/site/matches.py turns into /match/<key>/."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
    from highlights.matches import ALL
    from highlights import catalog, mma  # MMA's leagues have their pages by nights (mma.py), once MMA is open
    return set(ALL) | (set(mma.LEAGUES) if catalog.MMA_OPEN else set())


# « Les compétitions » (UX's option A, the user 2026-12-14: « la A, confie et publie dès ton bon »): football in five
# groups, basketball and rugby beside it. A league the groups don't name joins its region's (PLACES).
FOOTBALL_GROUPS = [
    ("big5", ["epl", "laliga", "seriea", "bundesliga", "ligue1"]),
    ("natcups", ["cdf", "facup", "carabao", "copadelrey", "coppaitalia", "pokal"]),  # « Coupes nationales », as Explorer's group (cup_texts)
    ("cups", ["ucl", "uel", "uecl", "unl"]),
    ("europe", ["eredivisie", "ligaportugal", "superlig", "proleague", "gsl", "championship", "scotprem"]),
    ("americas", ["ligamx", "mls", "lpf", "brasileirao"]),
    ("asia", ["saudi", "j1", "thaileague", "vleague", "idsl", "aseancup"]),
]
# Where a competition is played, its flag (web/app.js PLACES, from the app's Places.kt): a country (assets/flags/,
# flag-icons: Windows draws no emoji flags), EU, or a globe. The region places a league the groups don't name.
PLACES = {
    "cdf": ("europe", "fr"), "facup": ("europe", "gb-eng"), "carabao": ("europe", "gb-eng"), "copadelrey": ("europe", "es"),
    "coppaitalia": ("europe", "it"), "pokal": ("europe", "de"),
    "epl": ("europe", "gb-eng"), "championship": ("europe", "gb-eng"), "scotprem": ("europe", "gb-sct"), "laliga": ("europe", "es"), "seriea": ("europe", "it"), "bundesliga": ("europe", "de"),
    "ligue1": ("europe", "fr"), "eredivisie": ("europe", "nl"), "ligaportugal": ("europe", "pt"),
    "superlig": ("europe", "tr"), "proleague": ("europe", "be"), "gsl": ("europe", "gr"),
    "ucl": ("europe", "eu"), "uel": ("europe", "eu"), "uecl": ("europe", "eu"), "unl": ("europe", "eu"),
    "betclicelite": ("europe", "fr"), "euroleague": ("europe", "eu"), "top14": ("europe", "fr"),
    "championscup": ("europe", "eu"), "challengecup": ("europe", "eu"), "sixnations": ("europe", "🌍"),
    "nba": ("americas", "us"), "mls": ("americas", "us"), "ligamx": ("americas", "mx"), "lpf": ("americas", "ar"),
    "brasileirao": ("americas", "br"), "saudi": ("asia", "sa"), "thaileague": ("asia", "th"),
    "vleague": ("asia", "vn"), "idsl": ("asia", "id"), "j1": ("asia", "jp"), "aseancup": ("asia", "🌏"), "nationschamp": ("world", "🌍"),
}
# The groups' names: the big five, European cups and national teams, rest of Europe, the Americas, Asia and Middle East.
# « Coupes nationales » for a language the cups' pages (cup_texts.W) don't speak yet.
NATCUPS_T = {"zh-Hant": "國內盃賽", "id": "Piala nasional"}
GROUP_T = {
    "fr": ("Les cinq grands", "Coupes d’Europe et sélections", "Reste de l’Europe", "Amériques", "Asie et Moyen-Orient"),
    "en": ("The big five", "European cups and national teams", "Rest of Europe", "Americas", "Asia and Middle East"),
    "de": ("Die großen Fünf", "Europapokale und Nationalteams", "Übriges Europa", "Amerika", "Asien und Naher Osten"),
    "es": ("Las cinco grandes", "Copas de Europa y selecciones", "Resto de Europa", "América", "Asia y Oriente Medio"),
    "it": ("I cinque grandi campionati", "Coppe europee e nazionali", "Resto d’Europa", "Americhe", "Asia e Medio Oriente"),
    "pt": ("As cinco grandes", "Taças europeias e seleções", "Resto da Europa", "Américas", "Ásia e Médio Oriente"),
    "pt-BR": ("As cinco grandes", "Copas europeias e seleções", "Resto da Europa", "Américas", "Ásia e Oriente Médio"),
    "nl": ("De grote vijf", "Europese bekers en landenteams", "Rest van Europa", "Amerika", "Azië en Midden-Oosten"),
    "tr": ("Beş büyük lig", "Avrupa kupaları ve milli takımlar", "Avrupa’nın geri kalanı", "Amerika", "Asya ve Orta Doğu"),
    "el": ("Τα πέντε μεγάλα πρωταθλήματα", "Ευρωπαϊκά κύπελλα και εθνικές ομάδες", "Υπόλοιπη Ευρώπη", "Αμερική",
           "Ασία και Μέση Ανατολή"),
    "ja": ("5大リーグ", "欧州カップ戦と代表戦", "その他のヨーロッパ", "南北アメリカ", "アジアと中東"),
    "id": ("Lima liga besar", "Kompetisi Eropa dan tim nasional", "Eropa lainnya", "Amerika", "Asia dan Timur Tengah"),
    "zh-Hant": ("五大聯賽", "歐洲盃賽與國家隊", "歐洲其他聯賽", "美洲", "亞洲與中東"),
    "th": ("5 ลีกใหญ่", "ถ้วยยุโรปและทีมชาติ", "ยุโรปอื่น ๆ", "อเมริกา", "เอเชียและตะวันออกกลาง"),
    "vi": ("5 giải lớn", "Cúp châu Âu và đội tuyển", "Phần còn lại của châu Âu", "Châu Mỹ", "Châu Á và Trung Đông"),
    "ar": ("الدوريات الخمس الكبرى", "الكؤوس الأوروبية والمنتخبات", "بقية أوروبا", "الأمريكتان", "آسيا والشرق الأوسط"),
}
REGION_GROUP = {"europe": "europe", "americas": "americas", "asia": "asia", "world": "asia"}


def competitions(lang: str, up: str, strings: dict, sports: dict[str, list[tuple[str, str]]], pages: set[str]) -> str:
    """The competitions block: football by group on the left, the other sports stacked on the right. A league with
    match pages links to them (the language's own, as the site bar's « Explorer »)."""
    from html import escape

    mma = {k for k, _ in sports.get("mma", [])}

    def chip(key: str, name: str) -> str:
        fl = PLACES.get(key, ("world", "🌍"))[1]
        mark = ("" if key in mma  # no flag: the UFC or the PFL has no country (UX, as in /web's « Derniers matchs »)
                else f'<img class="fl" src="{up}assets/flags/{fl}.svg" alt="" width="20" height="15">' if fl.isascii()
                else f'<span class="fl" aria-hidden="true">{fl}</span>')
        if key in pages:
            href = f"match/{key}/" if lang in sitebar.MATCH_LANGS else f"{up}match/{key}/"
            return f'<li><a href="{href}">{mark}{escape(name)}<i aria-hidden="true">›</i></a></li>'
        return f"<li>{mark}{escape(name)}</li>"

    def box(sport: str, body: str, n: int, cls: str = "sport") -> str:
        return f'<div class="{cls}"><h3>{strings.get("sport_" + sport, sport.upper())} <small>{n}</small></h3>{body}</div>'

    names = dict(sports.get("football", []))
    groups = {g: [k for k in keys if k in names] for g, keys in FOOTBALL_GROUPS}
    for k in names:
        if not any(k in ks for ks in groups.values()):
            groups[REGION_GROUP.get(PLACES.get(k, ("world",))[0], "asia")].append(k)
    import cup_texts
    titles = dict(zip([g for g, _ in FOOTBALL_GROUPS if g != "natcups"], GROUP_T[lang]), natcups=(cup_texts.W.get(lang.lower()) or {"group": NATCUPS_T[lang]})["group"])
    football = "".join(f'<div class="grp"><h4>{titles[g]}</h4><ul>' + "".join(chip(k, names[k]) for k in ks) + "</ul></div>"
                       for g, ks in groups.items() if ks)
    side = "".join(box(s, "<ul>" + "".join(chip(k, n) for k, n in lst) + "</ul>", len(lst))
                   for s, lst in sports.items() if s != "football" and lst)
    return box("football", football, len(names), "sport fb") + f'<div class="side">{side}</div>'


def news_list(lang: str) -> str:
    """The home's timeline: the five latest changes, then the rest folded under « Tout l'historique · 25 » (a <details>,
    the whole list is in the page: the user, « 5 entrées, qu'on peut déplier (ou défiler) en historique complet »)."""
    import news_texts as nt
    fams = dict(zip(("screen", "comp", "lang", "device"), nt.UI[lang][3]))

    def item(key: str, iso: str, fam: str) -> str:
        title, text = nt.T[lang][key]
        return (f'<li><time datetime="{iso}">{nt.day(lang, iso)}</time><div><b><span class="k {fam}">{fams[fam]}</span>{title}</b>'
                f'<p>{text.replace("{cups}", nt.cups(lang))}</p></div></li>')
    items = [item(*e) for e in nt.ENTRIES]
    more = (f'<details class="nv-all"><summary>{nt.UI[lang][2].format(n=len(items))}</summary>'
            f'<ul class="nv">{"".join(items[nt.HOME:])}</ul></details>') if len(items) > nt.HOME else ""
    return f'<ul class="nv">{"".join(items[:nt.HOME])}</ul>{more}'


def app_languages() -> int:
    """How many languages Ralenti speaks in public: the site's (a language joins the site with its public version,
    while Android's strings for it are on main from its test versions on)."""
    return len(LANGS)


REPO = "https://github.com/atchoupitchou/ralenti"


def open_source(text: str) -> str:
    """« Open source, sous licence MIT, à lire sur GitHub »: the licence links to LICENSE, GitHub to the code."""
    return (text.replace("<L>", f'<a href="{REPO}/blob/main/LICENSE">').replace("</L>", "</a>")
            .replace("<G>", f'<a href="{REPO}">').replace("</G>", "</a>"))


def structured_data(lang: str, strings: dict) -> str:
    """The home page described for search engines and AI assistants (scope): the app, free, on which
    systems, in the page's language, and who publishes it. Inside <script>: no "</" can close it."""
    import json
    import re
    url = "https://ralenti.app/" + path(lang)
    data = [{
        "@context": "https://schema.org", "@type": "WebApplication", "name": "Ralenti", "url": url,
        "applicationCategory": "SportsApplication",
        "operatingSystem": "Android TV, Google TV, Fire OS, Android, Web",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
        "inLanguage": lang, "description": re.sub(r"<[^>]+>", "", strings["lead"]),
        "publisher": {"@id": "https://ralenti.app/#org"},
    }, {
        # The site's name as search engines should print it (scope, 22 Dec 2026: « Ralenti » on the first page):
        # "Ralenti", not the domain. Google reads the name on the root home page; the other languages say the same.
        "@context": "https://schema.org", "@type": "WebSite", "name": "Ralenti", "alternateName": "Ralenti.app",
        "url": url, "inLanguage": lang, "publisher": {"@id": "https://ralenti.app/#org"},
    }, {
        "@context": "https://schema.org", "@type": "Organization", "@id": "https://ralenti.app/#org",
        "name": "Ralenti", "url": "https://ralenti.app/", "email": "contact@ralenti.app",
        "logo": "https://ralenti.app/assets/icon.svg", "sameAs": sitefoot.SAME_AS,
    }]
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def shots_of(lang: str, kind: str = "shots") -> str:
    """The folder of a language's screenshots (assets/<lang>/), or its share picture's code (assets/og-<lang>.jpg):
    the English ones until the language has its own."""
    code = lang.lower()
    # "explorer": the three Explorer captures come from the match pages, which a language may not have yet
    # (Traditional Chinese, 21 Dec 2026): its TV captures are then its own and these stay the English ones.
    have = ((OUT / "assets" / f"og-{code}.jpg").exists() if kind == "og" else
            (OUT / "assets" / code / ("explorer_match.jpg" if kind == "explorer" else "accueil.jpg")).exists())
    return code if have else "en"


def tens(n: int) -> int:
    """« Plus de 40 compétitions », « 40+ »: the count rounded down to the ten, so the sentence stays true as leagues
    join (40 to 49 say 40, then 50). The sports stay named and each sport's own count exact (the user, 20 Dec 2026)."""
    return n // 10 * 10 if n >= 10 else n


def llms_txt() -> str:
    """ralenti.app/llms.txt (scope's text, docs/site/llms.txt), its counts taken from the sources."""
    import json
    from string import Template as T_
    here = Path(__file__).resolve().parent
    rights = sorted((here.parents[1] / "perimetre" / "droits").glob("*.json"))
    return T_((here / "llms.txt").read_text(encoding="utf-8")).substitute(
        competitions=tens(sum(len(v) for v in leagues_by_sport().values())), languages=app_languages(),
        countries=len(json.loads((here / "countries.json").read_text(encoding="utf-8"))["codes"]),
        rights=len(json.loads(rights[-1].read_text(encoding="utf-8"))["pays"]) if rights else 15)


# Right to left (Arabic): the pages get dir="rtl", the stylesheet its mirror behind html[dir=rtl] (web/rtl_css.py).
RTL = {"ar"}
import sys  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "web"))
import rtl_css  # noqa: E402
import theme  # noqa: E402  (the dark and light themes' variables, script and button)
import sitebar  # noqa: E402  (the bar on top of every page)
import news_texts  # noqa: E402  (the home's timeline, « En bêta, amélioré chaque jour »)
import home_texts
import sitefoot  # noqa: E402  (the foot of every page, shared with the match pages)
import suggest  # noqa: E402  (« Une erreur de traduction ? Propose mieux », not on French pages)


def latin_name(html: str, lang: str) -> str:
    """In Turkish, uppercase turns i into İ: « Ralenti » in a title (h1–h3, uppercased) is marked as a name in English,
    so it reads RALENTI while a Turkish word keeps its İ (UX)."""
    if lang != "tr":
        return html
    import re
    return re.sub(r"<(h[1-3])\b[^>]*>.*?</\1>",
                  lambda m: re.sub(r"(?<![\w\"=/.-])([Rr]alenti(?:\.app(?:/[a-z]+)?)?)(?![\w\"])", r'<span lang="en">\1</span>', m.group(0)),
                  html, flags=re.S)


def rtl_html(html: str, lang: str) -> str:
    """dir="rtl", and the arrows that say « go on » pointing that way (→ is not mirrored by browsers)."""
    if lang not in RTL:
        return html
    return html.replace(f'<html lang="{lang}">', f'<html lang="{lang}" dir="rtl">', 1).replace("→", "←")


def with_mirror(template: str) -> str:
    """A page template whose <style> gets the Arabic fonts and its right-to-left mirror."""
    a, b = template.index("<style>") + len("<style>"), template.index("</style>")
    css = Template(template[a:b]).safe_substitute(up="", device_css="").replace("$$", "$")
    return template[:b] + FONTS_AR + rtl_css.mirror(css).replace("$", "$$") + template[b:]


FONTS_AR = """
  /* Arabic: Noto Kufi Arabic (titles) and Noto Sans Arabic (text), OFL, cut to the Arabic letters, under our families'
     names for those letters only, as in the web app: Latin letters and digits stay ours. */
  @font-face { font-family: "Big Shoulders"; src: url(${up}assets/noto_kufi_arabic_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap;
    unicode-range: U+0600-06FF, U+0750-077F, U+0870-08FF, U+FB50-FDFF, U+FE70-FEFF; size-adjust: 78%; }
  @font-face { font-family: "Barlow"; src: url(${up}assets/noto_sans_arabic_regular.woff2) format("woff2"); font-weight: 400; font-display: swap;
    unicode-range: U+0600-06FF, U+0750-077F, U+0870-08FF, U+FB50-FDFF, U+FE70-FEFF; }
  @font-face { font-family: "Barlow"; src: url(${up}assets/noto_sans_arabic_semibold.woff2) format("woff2"); font-weight: 600; font-display: swap;
    unicode-range: U+0600-06FF, U+0750-077F, U+0870-08FF, U+FB50-FDFF, U+FE70-FEFF; }
  :lang(ar) * { letter-spacing: normal !important; }
"""
PAGE = Template(with_mirror(PAGE.template))
# The news page (a plain string, its own stylesheet): the same.
_a, _b = NEWS_PAGE.index("<style>") + len("<style>"), NEWS_PAGE.index("</style>")
NEWS_PAGE = NEWS_PAGE[:_b] + FONTS_AR.replace("${up}", "../") + rtl_css.mirror(NEWS_PAGE[_a:_b]) + NEWS_PAGE[_b:]


def build() -> list[Path]:
    import json
    from html import escape

    sports = leagues_by_sport()
    pages = leagues_with_pages()
    alternates = "\n".join(
        [f'<link rel="alternate" hreflang="{h}" href="https://ralenti.app/{path(l)}">' for l in LANGS for h in hreflangs(l)]
        + ['<link rel="alternate" hreflang="x-default" href="https://ralenti.app/en/">'])
    written = []
    for lang in LANGS:
        up = "" if lang == ROOT_LANG else "../"
        redirect = REDIRECT.substitute(
            pages=json.dumps({l: path(l) or "./" for l in LANGS}), root=ROOT_LANG,
) if lang == ROOT_LANG else ""
        strings = dict(T[lang])
        strings.update(zip(("vpn_more", "about", "legal", "privacy"), FOOT[lang]))
        chips = "".join(f'<a href="#i-{d}" data-dev="{d}">{strings["dev_" + d]}</a>' for d in DEVICES)
        coverage = competitions(lang, up, strings, sports, pages)
        count = sum(len(v) for v in sports.values())
        count = tens(count)
        strings["cov"] = strings["cov"].format(n=count)
        # The top sentence names the sports and counts, as « Les compétitions »; « Chaque match a sa page » (home_texts).
        strings["lead"] = home_texts.LEAD[lang].format(n=count)
        strings.update(zip(("mp_t", "mp", "mp_cap1", "mp_cap2", "mp_cap3", "mp_btn"), home_texts.MP[lang]))
        strings["mp"] = strings["mp"].format(langs=len(LANGS))
        bar, bar_css = sitebar.site_bar(lang, up)
        # The form on French pages too, without its line: the foot's « Proposer une traduction » opens it (UX, 20 Dec 2026).
        sg, sg_css = suggest.suggest(lang, link=lang != "fr", version=suggest.fingerprint(strings, suggest.T.get(lang)))
        foot, foot_css = sitefoot.site_foot(lang, up, blog=True)
        html = PAGE.substitute(
            dict(strings, open_src=open_source(strings["open_src"]), nv_t=news_texts.UI[lang][0], nv_lead=news_texts.UI[lang][1], nv_list=news_list(lang)), sitebar=bar, sitebar_css=bar_css, suggest=sg, suggest_css=sg_css, sitefoot=foot, sitefoot_css=foot_css, code=lang, current="BR" if lang == "pt-BR" else lang.upper(),
            og_locale=OG_LOCALE[lang], og_code=shots_of(lang, "og"), self=path(lang), vpn_self=path(sitebar.VPN_FROM.get(lang, lang)), up=up, shots=f"{up}assets/{shots_of(lang)}/", shots_exp=f"{up}assets/{shots_of(lang, 'explorer')}/", alternates=alternates,
            redirect=redirect, version_js=json.dumps(strings["version"], ensure_ascii=False),
            chips=chips, coverage=coverage, device_css=DEVICE_CSS, jsonld=structured_data(lang, strings))
        html = latin_name(rtl_html(html, lang), lang)
        out = OUT / path(lang) / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        written.append(out)
    news = OUT / "nouveautes" / "index.html"
    news.parent.mkdir(parents=True, exist_ok=True)
    # One bar per language, each in a <template>: the page picks its language when it opens. The menu stays here.
    bars = [sitebar.site_bar(l, "../", {k: "./" for k in LANGS}) for l in LANGS]
    news_t = {l: [news_texts.UI[l][4], v[1], v[2], news_texts.UI[l][5], "../" + path(l) + "#nouveautes"] for l, v in NEWS_T.items()}
    news_html = (NEWS_PAGE.replace("$$TITLES", json.dumps(news_t, ensure_ascii=False))
                 .replace("$$LANGS", json.dumps(LANGS))
                 .replace("$$BARS", "\n".join(f'<template id="sb-{l}">{b[0]}</template>' for l, b in zip(LANGS, bars)))
                 .replace("$$FEET", "\n".join(f'<template id="sf-{l}">{sitefoot.site_foot(l, "../", suggest=False, blog=True)[0]}</template>' for l in LANGS))
                 .replace("</style>\n</head>", f"</style>\n<style>{bars[0][1]}{sitefoot.site_foot('fr', '../')[1]}</style>\n</head>", 1))
    news.write_text(news_html, encoding="utf-8")
    written.append(news)
    # ralenti.app/samsung/: only the guide and the package lived there, so the bare address was a 404 (UX).
    samsung = OUT / "samsung" / "index.html"
    samsung.write_text(SAMSUNG_PAGE, encoding="utf-8")
    written.append(samsung)
    privacy = OUT / "privacy" / "index.html"
    privacy.parent.mkdir(parents=True, exist_ok=True)
    privacy.write_text(PRIVACY_APP_PAGE.replace("$UPDATED", PRIVACY_APP_UPDATED), encoding="utf-8")
    written.append(privacy)
    # The site's 404 (GitHub Pages serves it for any missing address). Links shared from the app before
    # 0.15, ralenti.app/tv/m/<id>, went to /m/<id> (the share Worker) once that answered: sent on here.
    (OUT / "404.html").write_text(not_found_page(), encoding="utf-8")
    # Addresses people type that were 404s (scope, from Cloudflare): /en/tv, /en/web/ (a language before the app)
    # and /mentions. GitHub Pages has no redirects: a page that sends on at once, keeping the #/… part.
    moved = {path(l) + app: app + "/" for l in LANGS if path(l) for app in ("tv", "web")}
    moved["mentions"] = "mentions-legales/"
    for src, dst in moved.items():
        page = OUT / src / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(MOVED_PAGE.replace("$to", "/" + dst), encoding="utf-8")
        written.append(page)
    # For AI assistants: what Ralenti is, in plain text (llmstxt.org).
    (OUT / "llms.txt").write_text(llms_txt(), encoding="utf-8")
    written.append(OUT / "llms.txt")
    written.append(OUT / "404.html")
    links ="".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="https://ralenti.app/{path(l)}"/>' for l in LANGS for h in hreflangs(l))
    links += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="https://ralenti.app/en/"/>'
    urls = [f"  <url>\n    <loc>https://ralenti.app/{path(l)}</loc>{links}\n  </url>" for l in LANGS]
    urls.append("  <url>\n    <loc>https://ralenti.app/web/</loc>\n  </url>")
    urls.append("  <url>\n    <loc>https://ralenti.app/tv/</loc>\n  </url>")
    urls.append("  <url>\n    <loc>https://ralenti.app/nouveautes/</loc>\n  </url>")
    urls.append("  <url>\n    <loc>https://ralenti.app/privacy/</loc>\n  </url>")
    # The blog (blog.py writes its pages): the list and each article, in the languages they exist in.
    import blog_texts
    for l in blog_texts.LANGS:
        urls.append(f"  <url>\n    <loc>https://ralenti.app/{path(l)}blog/</loc>\n  </url>")
        urls += [f"  <url>\n    <loc>https://ralenti.app/{path(l)}blog/{p['slug']}/</loc>\n    <lastmod>%04d-%02d-%02d</lastmod>\n  </url>" % p["date"]
                 for p in blog_texts.posts(l)]
    sitemap = OUT / "sitemap.xml"
    sitemap.write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                       'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n",
                       encoding="utf-8")
    robots = OUT / "robots.txt"
    # Two crawlers of paid SEO tools read thousands of match pages a day and bring no visitor: each of their requests
    # counts against the Workers' free daily allowance (the user, 24 Dec 2026: « tu peux bloquer AhrefsBot et SemrushBot »).
    robots.write_text("User-agent: AhrefsBot\nDisallow: /\n\nUser-agent: SemrushBot\nDisallow: /\n\n"
                      "User-agent: *\nAllow: /\n\nSitemap: https://ralenti.app/sitemap.xml\n", encoding="utf-8")
    return written + [sitemap, robots]


# The VPN and legal pages (docs/site/vpn.py, legal.py): the home's VPN section and the footer link to them.
FOOT = {
    "fr": ("Ce qu’on voit depuis ton pays", "À propos", "Mentions légales", "Confidentialité"),
    "en": ("What plays in your country", "About", "Legal notice", "Privacy"),
    "de": ("Was in deinem Land läuft", "Über Ralenti", "Impressum", "Datenschutz"),
    "es": ("Lo que se ve desde tu país", "Acerca de", "Aviso legal", "Privacidad"),
    "it": ("Cosa si vede dal tuo paese", "Chi siamo", "Note legali", "Privacy"),
    "pt": ("O que se vê no teu país", "Sobre", "Informação legal", "Privacidade"),
    "pt-BR": ("O que passa no seu país", "Sobre", "Aviso legal", "Privacidade"),
    "nl": ("Wat er in jouw land speelt", "Over Ralenti", "Juridische informatie", "Privacy"),
    "tr": ("Ülkende neler açılıyor", "Hakkında", "Yasal bilgiler", "Gizlilik"),
    "el": ("Τι παίζει στη χώρα σου", "Σχετικά", "Νομικές πληροφορίες", "Απόρρητο"),
    "ja": ("あなたの国で見られるもの", "Ralentiについて", "運営者情報", "プライバシー"),
    "id": ("Yang tersedia di negaramu", "Tentang", "Informasi hukum", "Privasi"),
    "zh-Hant": ("你所在的國家看得到什麼", "關於 Ralenti", "法律資訊", "隱私權"),
    "th": ("ดูอะไรได้บ้างในประเทศของคุณ", "เกี่ยวกับ", "ข้อมูลทางกฎหมาย", "ความเป็นส่วนตัว"),
    "vi": ("Xem được gì ở nước bạn", "Giới thiệu", "Thông tin pháp lý", "Quyền riêng tư"),
    "ar": ("ما يعمل في بلدك", "حول", "معلومات قانونية", "الخصوصية"),
}


# ralenti.app/privacy/: the privacy policy of the Google Play edition (Android TV, package app.ralenti), the address
# declared in the Play Console. The user, 2026-12-14: « page dédiée pour l'appli Play, ok ». English, standalone:
# no site bar and no link to the VPN pages. What it says follows the store edition's code (android t1q).
PRIVACY_APP_UPDATED = "14 December 2026"
PRIVACY_APP_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Privacy policy · Ralenti for Android TV</title>
<meta name="description" content="Ralenti for Android TV on Google Play has no account and collects no personal data. What the app connects to, and why.">
<link rel="canonical" href="https://ralenti.app/privacy/">
<meta name="theme-color" content="#0A1610">
<link rel="icon" href="/assets/icon.svg?v=124e2392" type="image/svg+xml">
<link rel="icon" href="/assets/icon-32.png?v=124e2392" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=124e2392">
<style>
  @font-face { font-family: "Big Shoulders"; src: url(/assets/big_shoulders_extrabold.ttf) format("truetype"); font-weight: 800; font-display: swap; }
  @font-face { font-family: "Barlow"; src: url(/assets/barlow_regular.ttf) format("truetype"); font-weight: 400; font-display: swap; }
  @font-face { font-family: "Barlow"; src: url(/assets/barlow_semibold.ttf) format("truetype"); font-weight: 600; font-display: swap; }
  :root { color-scheme: dark; }
  html { background: var(--bg); }
  body { margin: 0; color: var(--ink); font: 400 clamp(1rem, .94rem + .3vw, 1.125rem)/1.6 Barlow, system-ui, sans-serif; -webkit-font-smoothing: antialiased; }
  main { max-width: 42rem; margin: 0 auto; padding: clamp(1.5rem, 1rem + 2.5vw, 3rem) clamp(1.1rem, .6rem + 2.5vw, 2.5rem) 4rem; }
  .brand { display: flex; align-items: baseline; gap: calc(1.9rem * .22); margin: 0 0 clamp(2rem, 1.5rem + 2vw, 3rem); }
  .brand img { height: calc(1.9rem * .8); width: auto; }
  .brand span { font: 800 1.9rem/1 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; letter-spacing: .01em; }
  h1 { font: 800 clamp(2rem, 1.4rem + 2.6vw, 3rem)/1.05 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; letter-spacing: .01em; margin: 0 0 .6rem; text-wrap: balance; }
  h2 { font: 800 clamp(1.3rem, 1.1rem + .9vw, 1.6rem)/1.15 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; letter-spacing: .01em; margin: 2.2rem 0 .6rem; }
  p, li { color: var(--muted); }
  p { margin: 0 0 .8rem; }
  ul { margin: 0 0 .8rem; padding-inline-start: 1.2rem; }
  li { margin: 0 0 .5rem; }
  b, strong { color: var(--ink); font-weight: 600; }
  a { color: var(--accent-ink); }
  code { font-size: .92em; color: var(--ink); }
  .meta { color: var(--muted); font-size: .95em; margin-bottom: 1.6rem; }
  .lead { color: var(--ink); font-size: 1.1em; }
</style>
</head>
<body>
<main>
<div class="brand" dir="ltr"><img src="/assets/logo.svg" alt="" width="70" height="63"><span translate="no">Ralenti</span></div>
<h1>Privacy policy</h1>
<p class="meta">Ralenti for Android TV, on Google Play · Last updated $UPDATED</p>
<p class="lead">Ralenti has no account and collects no personal data. We don’t know who you are, and the app sends nothing about you to us.</p>

<h2>Your settings stay on your TV</h2>
<p>The app language, the language of the highlights, your leagues, and the choice between “My country” and “Everywhere” are saved on the device only. Uninstalling the app or clearing its data removes them.</p>

<h2>What the app connects to</h2>
<ul>
<li><b>ralenti.app</b>, to download the list of highlights (<code>feed.json</code>) and the app’s release notes (<code>changelog.json</code>), or their copy on GitHub Pages when ralenti.app doesn’t answer. These are plain downloads: nothing about you is sent with them. If you change the feed address in the settings, these downloads go to the server you chose instead.</li>
<li><b>YouTube</b>, to learn which country your connection is in, so the app shows the videos that play there. When YouTube doesn’t say, the app reads Cloudflare’s public page <code>www.cloudflare.com/cdn-cgi/trace</code>. Only the country is used; nothing is kept.</li>
<li><b>YouTube’s official player</b>, which plays the videos inside the app, and <b>i.ytimg.com</b>, which serves their thumbnails. If you choose “YouTube” as the player in the settings, videos open in the YouTube app instead, under its own terms.</li>
</ul>
<p>The app contains no analytics, advertising or crash-reporting software.</p>

<h2>Technical logs</h2>
<p>Like any server, the hosts of ralenti.app (GitHub and Cloudflare) keep technical access logs, such as IP addresses and dates, for security and operation. We don’t use them to identify anyone.</p>

<h2>YouTube API Services</h2>
<p>This app uses YouTube API Services. By watching videos in Ralenti, you agree to be bound by the <a href="https://www.youtube.com/t/terms">YouTube Terms of Service</a>. While a video plays, YouTube receives what it receives whenever you watch YouTube, and the <a href="https://policies.google.com/privacy">Google Privacy Policy</a> applies.</p>

<h2>Changes and contact</h2>
<p>If this policy changes, this page will say so and its date will change.</p>
<p>Questions: <!--email_off--><a href="mailto:contact@ralenti.app">contact@ralenti.app</a><!--/email_off--></p>
</main>
</body>
</html>
"""


SAMSUNG_PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<script>(function(){var t=null;try{t=localStorage.getItem("ralenti-theme")}catch(e){}if(t!=="light"&&t!=="dark")t=window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";document.documentElement.setAttribute("data-theme",t)})()</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ralenti sur une TV Samsung</title>
<meta name="theme-color" content="#0A1610">
<link rel="icon" href="../assets/icon.svg?v=124e2392" type="image/svg+xml">
<link rel="icon" href="../assets/icon-32.png?v=124e2392" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="../apple-touch-icon.png?v=124e2392">
<style>
  body { margin: 0; background: var(--bg); color: var(--ink); font: 1.1rem/1.6 system-ui, sans-serif; }
  main { max-width: 38rem; margin: 0 auto; padding: 3rem 1.4rem; }
  h1 { font-size: 1.6rem; margin: 0 0 1rem; }
  p { color: var(--muted); } a { color: var(--accent-ink); } code { color: var(--ink); }
</style>
</head>
<body>
<main>
<h1>Ralenti sur une TV Samsung</h1>
<p>Pour installer Ralenti sur une TV Samsung, ouvre <a href="../tv/"><code>ralenti.app/tv</code></a> dans son navigateur,
ou demande à Claude de suivre <a href="claude.md"><code>ralenti.app/samsung/claude.md</code></a>.</p>
<p lang="en">To get Ralenti on a Samsung TV, open <a href="../tv/"><code>ralenti.app/tv</code></a> in its browser,
or ask Claude to follow <a href="claude.md"><code>ralenti.app/samsung/claude.md</code></a>.</p>
<p><a href="../">ralenti.app</a></p>
</main>
</body>
</html>
"""


# An address that moved: sent on at once, with its ?… and #/… (the web apps' screens), kept out of search engines.
MOVED_PAGE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<link rel="canonical" href="https://ralenti.app$to">
<meta http-equiv="refresh" content="0; url=$to">
<script>location.replace("$to" + location.search + location.hash);</script>
<title>Ralenti</title>
</head>
<body><p><a href="$to">ralenti.app$to</a></p></body>
</html>
"""

# A match page that fell off the site (scope, 2026-12-11: plain 404, no redirect): the 404 page says so in the address's
# language, leads to the competition, and, quieter, to all the matches (UX). (message, competition, all matches); the
# arrow turns in Arabic. GitHub Pages serves this one page for any address: absolute links, one bar per language in
# <template>s (as on /nouveautes/), the address's language picked when it opens.
GONE_MATCH = {
    "fr": ("Ce match n’a plus de résumé en ligne.", "Voir les matchs de cette compétition →", "Tous les matchs →"),
    "en": ("This match no longer has highlights online.", "See this competition’s matches →", "All matches →"),
    "de": ("Für dieses Spiel gibt es keine Zusammenfassung mehr online.", "Zu den Spielen dieses Wettbewerbs →", "Alle Spiele →"),
    "es": ("Este partido ya no tiene resumen en línea.", "Ver los partidos de esta competición →", "Todos los partidos →"),
    "it": ("Questa partita non ha più gli highlights online.", "Vedi le partite di questa competizione →", "Tutte le partite →"),
    "pt": ("Este jogo já não tem resumo disponível.", "Ver os jogos desta competição →", "Todos os jogos →"),
    "pt-BR": ("Esta partida não tem mais os melhores momentos no ar.", "Ver as partidas desta competição →", "Todas as partidas →"),
    "nl": ("Van deze wedstrijd staat geen samenvatting meer online.", "Bekijk de wedstrijden van deze competitie →", "Alle wedstrijden →"),
    "tr": ("Bu maçın özeti artık yayında değil.", "Bu turnuvanın maçlarına bak →", "Tüm maçlar →"),
    "el": ("Αυτός ο αγώνας δεν έχει πια στιγμιότυπα online.", "Δες τους αγώνες αυτής της διοργάνωσης →", "Όλοι οι αγώνες →"),
    "id": ("Cuplikan pertandingan ini sudah tidak tersedia.", "Lihat pertandingan kompetisi ini →", "Semua pertandingan →"),
    "zh-Hant": ("這場比賽的精華已經下架。", "查看這項賽事的比賽 →", "所有比賽 →"),
    "ja": ("この試合のハイライトはもう公開されていません。", "この大会の試合を見る →", "すべての試合 →"),
    "th": ("แมตช์นี้ไม่มีไฮไลต์ออนไลน์แล้ว", "ดูแมตช์อื่นของรายการนี้ →", "แมตช์ทั้งหมด →"),
    "vi": ("Trận này không còn video tóm tắt trên mạng.", "Xem các trận của giải này →", "Tất cả các trận →"),
    "ar": ("لم يعد ملخص هذه المباراة متاحًا على الإنترنت.", "شاهد مباريات هذه البطولة ←", "كل المباريات ←"),
}
assert GONE_MATCH.keys() >= set(LANGS)


def not_found_page() -> str:
    import json
    by_dir = {path(l).rstrip("/"): [l, *GONE_MATCH[l]] for l in LANGS}
    bars = [sitebar.site_bar(l, "/") for l in LANGS]
    return (NOT_FOUND_PAGE.replace("$GONE", json.dumps(by_dir, ensure_ascii=False))
            .replace("$RTL", json.dumps(sorted(RTL)))
            .replace("$BARS", "\n".join(f'<template id="sb-{l}">{b[0]}</template>' for l, b in zip(LANGS, bars)))
            .replace("$BAR_CSS", bars[0][1]))


NOT_FOUND_PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<script>(function(){var t=null;try{t=localStorage.getItem("ralenti-theme")}catch(e){}if(t!=="light"&&t!=="dark")t=window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";document.documentElement.setAttribute("data-theme",t)})()</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Ralenti</title>
<meta name="theme-color" content="#0A1610">
<script>
  // An old shared link, /tv/m/<id> or /tv-test/m/<id>: the game's address now is /m/<id> (m-test/).
  (function () {
    var m = /^\\/tv(-test)?\\/m\\/([^\\/]+)\\/?$/.exec(location.pathname);
    if (m) location.replace((m[1] ? "/m-test/" : "/m/") + m[2]);
  })();
</script>
<link rel="icon" href="/assets/icon.svg?v=124e2392" type="image/svg+xml">
<link rel="icon" href="/assets/icon-32.png?v=124e2392" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=124e2392">
<style>
  @font-face { font-family: "Big Shoulders"; src: url(/assets/big_shoulders_extrabold.ttf) format("truetype"); font-weight: 800; font-display: swap; }
  @font-face { font-family: "Barlow"; src: url(/assets/barlow_regular.ttf) format("truetype"); font-weight: 400; font-display: swap; }
  @font-face { font-family: "Barlow"; src: url(/assets/barlow_semibold.ttf) format("truetype"); font-weight: 600; font-display: swap; }
  @font-face { font-family: "Fira Sans Extra Condensed"; src: url(/assets/fira_sans_extra_condensed_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; }
  @font-face { font-family: "Fira Sans"; src: url(/assets/fira_sans_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; }
  @font-face { font-family: "Noto Sans JP"; src: url(/assets/noto_sans_jp_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; }
  @font-face { font-family: "Noto Sans JP"; src: url(/assets/noto_sans_jp_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; }
  :root { color-scheme: dark; }
  html { background: var(--bg); }
  body { margin: 0; color: var(--ink); font: 400 clamp(1rem, .94rem + .3vw, 1.125rem)/1.6 Barlow, system-ui, sans-serif; -webkit-font-smoothing: antialiased; }
  main { max-width: 40rem; margin: 0 auto; padding: clamp(2rem, 1.4rem + 3vw, 4rem) clamp(1.1rem, .6rem + 2.5vw, 2.5rem) 4rem; }
  h1 { font: 800 clamp(2rem, 1.4rem + 2.6vw, 3rem)/1.05 "Big Shoulders", Impact, sans-serif; text-transform: uppercase; letter-spacing: .01em; margin: 0 0 1.2rem; text-wrap: balance; }
  p { color: var(--muted); margin: 0 0 .8rem; }
  a { color: var(--accent-ink); }
  .go { font-weight: 600; font-size: 1.15em; }
  .go a { display: inline-block; padding: .5rem 0; }
  .all a { color: var(--muted); display: inline-block; padding: .5rem 0; }
  /* The bar, the footer, the chips and the buttons name Barlow themselves, so the rule on body never reached them and
     their Greek letters fell to a system font (the user, 24 Dec 2026: one font with the Greek letters). As for Arabic:
     Fira under our families' names, for the Greek letters only, on every page (the language list says « Ελληνικά »). */
  @font-face { font-family: "Big Shoulders"; src: url(/assets/fira_sans_extra_condensed_extrabold.woff2) format("woff2"); font-weight: 800; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
  @font-face { font-family: Barlow; src: url(/assets/fira_sans_regular.woff2) format("woff2"); font-weight: 400; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
  @font-face { font-family: Barlow; src: url(/assets/fira_sans_semibold.woff2) format("woff2"); font-weight: 600; font-display: swap; unicode-range: U+0370-03FF, U+1F00-1FFF; }
  html:lang(el) :is(body, .sb, .sb *, footer, .k, .sg h2, .sg-send, button, input, select, textarea, small) { font-family: "Fira Sans", Barlow, system-ui, sans-serif; }
  html:lang(el) h1 { font-family: "Fira Sans Extra Condensed", "Big Shoulders", sans-serif; }
  /* The name in the bar is the mark: Big Shoulders in every language (UX, 24 Dec 2026). */
  html:lang(el) .sb .sb-brand span { font-family: "Big Shoulders", Impact, sans-serif; }
  html:lang(ja) body { font-family: Barlow, "Noto Sans JP", "Hiragino Sans", "Yu Gothic UI", Meiryo, sans-serif; word-break: auto-phrase; line-break: strict; }
  html:lang(ja) h1 { font-family: "Big Shoulders", "Noto Sans JP", sans-serif; line-height: 1.25; }
  html:lang(zh-Hant) body { font-family: Barlow, "PingFang TC", "Microsoft JhengHei", "Noto Sans CJK TC", "Noto Sans TC", sans-serif; line-break: strict; }
  html:lang(zh-Hant) h1 { font-family: "Big Shoulders", "PingFang TC", "Microsoft JhengHei", "Noto Sans CJK TC", "Noto Sans TC", sans-serif; line-height: 1.25; word-break: keep-all; overflow-wrap: anywhere; }
  html:lang(th) body { font-family: Barlow, "Noto Sans Thai", "Sukhumvit Set", "Leelawadee UI", Tahoma, sans-serif; }
  html:lang(th) h1 { font-family: "Big Shoulders", "Noto Sans Thai", "Sukhumvit Set", "Leelawadee UI", sans-serif; line-height: 1.35; }
</style>
<style>$BAR_CSS</style>
</head>
<body>
$BARS
<main>
<h1>Page introuvable</h1>
<p>Cette adresse n’existe pas, ou plus. <a href="/">Retour à ralenti.app</a> · <a href="/match/">Tous les matchs</a></p>
<p lang="en">This address doesn’t exist, or no longer does. <a href="/en/">Back to ralenti.app</a> · <a href="/en/match/">All matches</a></p>
</main>
<script>
  // The address's language (its first folder, else French) gives the bar. Under match/: the competition, when the
  // address names one and a match, then all the matches; the status stays 404.
  (function () {
    var G = $GONE, RTL = $RTL, p = location.pathname;
    var d = /^\\/([a-z]{2}(?:-[a-z]{2})?)\\//.exec(p), dir = d && G[d[1]] ? d[1] : "", t = G[dir];
    var h = document.documentElement, main = document.querySelector("main");
    var bar = document.getElementById("sb-" + t[0]);
    bar.parentNode.insertBefore(document.importNode(bar.content, true), bar);
    var m = new RegExp("^/" + (dir ? dir + "/" : "") + "match/(?:([^/]+)/(?:([^/]+)/?)?)?").exec(p);
    if (!m) return;
    var top = "/" + (dir ? dir + "/" : "") + "match/";
    function add(tag, cls, text, href) {
      var e = document.createElement(tag); if (cls) e.className = cls; e.lang = t[0];
      if (href) { var a = document.createElement("a"); a.href = href; a.textContent = text; e.appendChild(a); } else e.textContent = text;
      main.appendChild(e);
    }
    if (m[1] && m[2]) {  // a match: its language, the competition, then all the matches
      h.lang = t[0]; if (RTL.indexOf(t[0]) >= 0) h.dir = "rtl";
      main.innerHTML = "";
      add("h1", "", t[1]); add("p", "go", t[2], top + m[1] + "/");
    }
    if (m[2] || t[0] !== "fr" && t[0] !== "en") add("p", "all", t[3], top);  // else the page's own two links say it
  })();
</script>
</body>
</html>
"""
# Two pages without the site's bar, which brings the colour variables elsewhere: they take them here (theme.py).
SAMSUNG_PAGE = SAMSUNG_PAGE.replace("<style>", "<style>" + theme.VARS, 1)
PRIVACY_APP_PAGE = PRIVACY_APP_PAGE.replace("<style>", "<style>" + theme.VARS, 1)
_a, _b = NOT_FOUND_PAGE.index("<style>") + len("<style>"), NOT_FOUND_PAGE.index("</style>")
NOT_FOUND_PAGE = NOT_FOUND_PAGE[:_b] + FONTS_AR.replace("${up}", "/") + rtl_css.mirror(NOT_FOUND_PAGE[_a:_b]) + NOT_FOUND_PAGE[_b:]

if __name__ == "__main__":
    assert all(T[l].keys() == T[ROOT_LANG].keys() for l in LANGS), "a language misses a string"
    for p in build():
        print(p.relative_to(OUT.parent.parent))
