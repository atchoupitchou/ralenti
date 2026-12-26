"""The VPN pages' texts in the site's other twelve languages (French is in vpn.py, the source:
perimetre/textes/vpn.md and pays.md). {placeholders} are filled from the feed by vpn.py.

IN[lang] says "in <country>" the way each language does, articles and suffixes included: the
pages put it in titles and sentences ("Sports highlights you can watch in the Netherlands").
"""
import json
from pathlib import Path

_NAMES = json.loads((Path(__file__).resolve().parent / "countries.json").read_text(encoding="utf-8"))["names"]


def _from(lang, template, **over):
    return {c: over.get(c, template.format(n=n)) for c, n in _NAMES[lang].items()}


IN = {
    "en": _from("en", "in {n}", US="in the United States", GB="in the United Kingdom", NL="in the Netherlands"),
    "de": {"FR": "in Frankreich", "BE": "in Belgien", "CH": "in der Schweiz", "LU": "in Luxemburg", "MC": "in Monaco",
           "CA": "in Kanada", "US": "in den USA", "GB": "im Vereinigten Königreich", "IE": "in Irland",
           "DE": "in Deutschland", "AT": "in Österreich", "ES": "in Spanien", "PT": "in Portugal", "IT": "in Italien",
           "NL": "in den Niederlanden", "BR": "in Brasilien", "MX": "in Mexiko", "AR": "in Argentinien",
           "MA": "in Marokko", "DZ": "in Algerien", "TN": "in Tunesien", "SN": "im Senegal",
           "CI": "in der Côte d’Ivoire", "JP": "in Japan", "TW": "in Taiwan", "HK": "in Hongkong", "TH": "in Thailand", "VN": "in Vietnam",
           "TR": "in der Türkei", "GR": "in Griechenland", "SA": "in Saudi-Arabien", "AU": "in Australien"},
    "es": _from("es", "desde {n}", GB="desde el Reino Unido"),
    "it": _from("it", "in {n}", MC="a Monaco", US="negli Stati Uniti", GB="nel Regno Unito", NL="nei Paesi Bassi"),
    "pt": {"FR": "em França", "BE": "na Bélgica", "CH": "na Suíça", "LU": "no Luxemburgo", "MC": "no Mónaco",
           "CA": "no Canadá", "US": "nos Estados Unidos", "GB": "no Reino Unido", "IE": "na Irlanda",
           "DE": "na Alemanha", "AT": "na Áustria", "ES": "em Espanha", "PT": "em Portugal", "IT": "em Itália",
           "NL": "nos Países Baixos", "BR": "no Brasil", "MX": "no México", "AR": "na Argentina", "MA": "em Marrocos",
           "DZ": "na Argélia", "TN": "na Tunísia", "SN": "no Senegal", "CI": "na Costa do Marfim", "JP": "no Japão",
           "TW": "em Taiwan", "HK": "em Hong Kong", "TH": "na Tailândia", "VN": "no Vietname", "TR": "na Turquia", "GR": "na Grécia",
           "SA": "na Arábia Saudita", "AU": "na Austrália"},
    "pt-BR": {"FR": "na França", "BE": "na Bélgica", "CH": "na Suíça", "LU": "em Luxemburgo", "MC": "em Mônaco",
              "CA": "no Canadá", "US": "nos Estados Unidos", "GB": "no Reino Unido", "IE": "na Irlanda",
              "DE": "na Alemanha", "AT": "na Áustria", "ES": "na Espanha", "PT": "em Portugal", "IT": "na Itália",
              "NL": "na Holanda", "BR": "no Brasil", "MX": "no México", "AR": "na Argentina", "MA": "no Marrocos",
              "DZ": "na Argélia", "TN": "na Tunísia", "SN": "no Senegal", "CI": "na Costa do Marfim",
              "JP": "no Japão", "TW": "em Taiwan", "HK": "em Hong Kong", "TH": "na Tailândia", "VN": "no Vietnã", "TR": "na Turquia", "GR": "na Grécia",
              "SA": "na Arábia Saudita", "AU": "na Austrália"},
    "nl": _from("nl", "in {n}", US="in de Verenigde Staten", GB="in het Verenigd Koninkrijk"),
    "tr": {"FR": "Fransa’da", "BE": "Belçika’da", "CH": "İsviçre’de", "LU": "Lüksemburg’da", "MC": "Monako’da",
           "CA": "Kanada’da", "US": "ABD’de", "GB": "Birleşik Krallık’ta", "IE": "İrlanda’da", "DE": "Almanya’da",
           "AT": "Avusturya’da", "ES": "İspanya’da", "PT": "Portekiz’de", "IT": "İtalya’da", "NL": "Hollanda’da",
           "BR": "Brezilya’da", "MX": "Meksika’da", "AR": "Arjantin’de", "MA": "Fas’ta", "DZ": "Cezayir’de",
           "TN": "Tunus’ta", "SN": "Senegal’de", "CI": "Fildişi Sahili’nde", "JP": "Japonya’da", "TW": "Tayvan’da", "HK": "Hong Kong’da", "TH": "Tayland’da",
           "VN": "Vietnam’da", "TR": "Türkiye’de", "GR": "Yunanistan’da", "SA": "Suudi Arabistan’da",
           "AU": "Avustralya’da"},
    "el": {"FR": "στη Γαλλία", "BE": "στο Βέλγιο", "CH": "στην Ελβετία", "LU": "στο Λουξεμβούργο",
           "MC": "στο Μονακό", "CA": "στον Καναδά", "US": "στις ΗΠΑ", "GB": "στο Ηνωμένο Βασίλειο",
           "IE": "στην Ιρλανδία", "DE": "στη Γερμανία", "AT": "στην Αυστρία", "ES": "στην Ισπανία",
           "PT": "στην Πορτογαλία", "IT": "στην Ιταλία", "NL": "στην Ολλανδία", "BR": "στη Βραζιλία",
           "MX": "στο Μεξικό", "AR": "στην Αργεντινή", "MA": "στο Μαρόκο", "DZ": "στην Αλγερία",
           "TN": "στην Τυνησία", "SN": "στη Σενεγάλη", "CI": "στην Ακτή Ελεφαντοστού", "JP": "στην Ιαπωνία", "TW": "στην Ταϊβάν", "HK": "στο Χονγκ Κονγκ",
           "TH": "στην Ταϊλάνδη", "VN": "στο Βιετνάμ", "TR": "στην Τουρκία", "GR": "στην Ελλάδα",
           "SA": "στη Σαουδική Αραβία", "AU": "στην Αυστραλία"},
    "ja": _from("ja", "{n}で", US="アメリカで"),
    "th": _from("th", "ใน{n}"),
    "vi": _from("vi", "tại {n}"),
    "ar": _from("ar", "في {n}"),
}

# Each language's own country, for the guide's "today" figures.
HOME = {"en": "GB", "de": "DE", "es": "ES", "it": "IT", "pt": "PT", "pt-BR": "BR", "nl": "NL", "tr": "TR",
        "el": "GR", "ja": "JP", "th": "TH", "vi": "VN", "ar": "SA"}

T = {
    "en": dict(
        title="VPNs and sports highlights: why some videos are blocked, and how to watch them",
        description="Official channels keep some of their highlights for certain countries. What you can watch where "
                    "you are, when a VPN helps, and which offers work on a TV.",
        h1="VPNs and highlights: <em>what plays where you are</em>",
        why_t="Why some highlights are blocked where you are",
        why1="The highlights Ralenti shows are published on YouTube by the leagues, the clubs and the TV channels that "
             "hold the rights. Many of these channels only open their videos in the country where they bought the "
             "rights: Sky Italia for Italy, CBS for the United States, CANAL+ for France, for example.",
        why2="So the same game can have five official highlights, and none you can watch where you are.",
        today="<b>Today, {from_c}</b>, Ralenti finds a highlight you can watch for <b>{n} of {total} games</b> "
              "({pct}). For the Champions League: <b>{ucl} of {ucl_total}</b>. {from_us_cap}, it’s "
              "{ucl_us} of {ucl_total}.",
        to_countries="What plays country by country",
        app_t="What Ralenti does, without a VPN",
        app1="For every game, Ralenti first looks for a version <b>you can watch in your country</b>, in your language "
             "if it can. The <b>My country</b> setting (the default) only shows the games you can watch where you are. The "
             "<b>Everywhere</b> setting shows everything, with a lock on the videos blocked where you are.",
        app2="Ralenti doesn’t get around anything itself. It only shows official videos, never a pirated copy.",
        help_t="When a VPN helps",
        help1="A VPN sends your connection through a server in another country. YouTube then sees you there, and the "
              "highlights kept for that country open.",
        help2="It’s useful:",
        help_li=["<b>when you travel</b>, to get the highlights from home;",
                 "<b>when your country has no official channel</b> for a competition;",
                 "<b>for a longer highlight, or one in another language</b>, than the one published where you are."],
        help3="Before you subscribe, check that using a VPN is allowed where you live, and that the terms of the "
              "services you watch accept it.",
        tv_t="On the TV, in three steps",
        tv_li=["Install the VPN’s app on your Android TV, Google TV or Fire TV (every offer below has one), or on your "
               "router.",
               "Pick a country: the United States for the Champions League, or Italy for Serie A, for example.",
               "Open Ralenti: it sees your connection’s country and offers the highlights that play there."],
        offers_t="The offers compared",
        offers_h="Checked in {month}. Monthly price on the longest plan.",
        prices_where='Prices in euros, as seen from France: from elsewhere they may differ, and come in another currency.',
        offers_order="In this order: first the offers with a free version, to try without paying, then from the "
                     "cheapest to the most expensive.",
        row_price="Price a month", row_devices="Devices at once", row_countries="Server countries",
        row_refund="Refund", row_free="Free version", row_tv="TV apps", row_site="Official site",
        unlimited="unlimited", days="{n} days", yes="yes", no="no", visit="See the offer",
        opinion_t="Our view, in one line each",
        opinion={"privacy": "the only offer with a <b>free version</b>, without ads. Based in Switzerland, no activity "
                            "logs, open-source apps. A good first try, with an Android TV app.",
                 "devices": "no limit on devices, apps on every TV.",
                 "unblock": "fast and very widespread, the most countries.",
                 "simple": "the easiest to get started with.",
                 "cheap": "the cheapest, no limit on devices."},
        links="<b>Links and transparency.</b> The links go to the official sites. <i>Today, none of them is an "
              "affiliate link: Ralenti earns nothing.</i> If one becomes one, it will say “affiliate link”, here and "
              "in the app. The order doesn’t depend on affiliation.",
        affiliate="affiliate link",
        faq_t="Questions",
        faq=[("Is Ralenti free?", "Yes, without ads and without an account. You don’t need a VPN to use it."),
             ("Is it legal?", "Ralenti only shows videos published by their rights holders. Using a VPN is legal in "
                              "most countries; some services forbid it in their terms."),
             ("Does Ralenti know where I am?", "It only reads your connection’s country, to know which videos play. "
                                               "Nothing about you is sent or kept (see the "
                                               "<a href=\"{up}confidentialite/\">privacy policy</a>).")],
        c_title="Sports highlights you can watch {from_c}",
        c_lead="{From_c}, {n} of the {total} recent games have at least one official highlight you can watch ({pct}). "
               "Here, competition by competition, is what plays there and what only plays elsewhere.",
        c_better="better {from_c}, {n}/{total}",
        r_col='Broadcaster {in_c}', r_highlights='{name} (highlights)', r_mena='(Middle East and North Africa)',
        r_foot='Broadcasters checked in {month}, for the main competitions. An empty cell hasn’t been checked yet.',
        r_under='Broadcaster: {x}', r_paren='{name} ({what})', r_langs=dict(fr='French', de='German', it='Italian'),
        c_comp="Competition", c_visible="Watchable", c_best="Most open in",
        c_after="For blocked games, Ralenti says where the highlight plays. When you travel there, or with a VPN set "
                "to that country, it opens.",
        c_how="How to do it on the TV",
        c_open_t="Channels you can watch {from_c}", c_closed_t="Channels blocked {from_c}",
        c_foot="Worked out every day from the official videos Ralenti follows. Last update: {date}.",
        i_title="What plays in each country",
        i_lead="The share of recent games with at least one official highlight you can watch, country by country, "
               "and the most blocked competition.",
        i_country="Country", i_share="Watchable games", i_worst="Most blocked",
        back="The VPN guide", home="Home", legal="Legal notice", privacy="Privacy", about="About",
    ),
    "de": dict(
        title="VPN und Sport-Highlights: warum manche Videos gesperrt sind und wie du sie siehst",
        description="Offizielle Kanäle behalten einen Teil ihrer Highlights bestimmten Ländern vor. Was bei dir läuft, "
                    "wann ein VPN hilft und welche Angebote auf dem Fernseher funktionieren.",
        h1="VPN und Highlights: <em>was bei dir läuft</em>",
        why_t="Warum manche Highlights bei dir gesperrt sind",
        why1="Die Highlights in Ralenti werden auf YouTube von den Ligen, den Vereinen und den Sendern veröffentlicht, "
             "die die Rechte haben. Viele dieser Sender geben ihre Videos nur in dem Land frei, für das sie die Rechte "
             "gekauft haben: Sky Italia für Italien, CBS für die USA, CANAL+ für Frankreich zum Beispiel.",
        why2="Deshalb kann dasselbe Spiel fünf offizielle Highlights haben, und keines läuft dort, wo du bist.",
        today="<b>Heute findet Ralenti {from_c}</b> für <b>{n} von {total} Spielen</b> ein Highlight, das läuft "
              "({pct}). Für die Champions League: <b>{ucl} von {ucl_total}</b>. {from_us_cap} sind es "
              "{ucl_us} von {ucl_total}.",
        to_countries="Was in welchem Land läuft",
        app_t="Was Ralenti ohne VPN macht",
        app1="Für jedes Spiel sucht Ralenti zuerst eine Version, <b>die in deinem Land läuft</b>, wenn möglich in deiner "
             "Sprache. Die Einstellung <b>Mein Land</b> (Standard) zeigt nur die Spiele, die du dort sehen kannst, wo du "
             "bist. <b>Überall</b> zeigt alles und markiert die bei dir gesperrten Videos mit einem Schloss.",
        app2="Ralenti umgeht selbst nichts. Es zeigt nur offizielle Videos, nie eine Raubkopie.",
        help_t="Wann ein VPN hilft",
        help1="Ein VPN leitet deine Verbindung über einen Server in einem anderen Land. YouTube sieht dich dann dort, "
              "und die Highlights, die diesem Land vorbehalten sind, laufen.",
        help2="Das ist praktisch:",
        help_li=["<b>auf Reisen</b>, um die Highlights von zu Hause zu sehen;",
                 "<b>wenn dein Land keinen offiziellen Sender</b> für einen Wettbewerb hat;",
                 "<b>für ein längeres Highlight oder eines in einer anderen Sprache</b> als das bei dir veröffentlichte."],
        help3="Prüfe vor dem Abo, ob ein VPN dort erlaubt ist, wo du wohnst, und ob die Bedingungen der Dienste, die du "
              "nutzt, es zulassen.",
        tv_t="Auf dem Fernseher, in drei Schritten",
        tv_li=["Installiere die App des VPN auf deinem Android TV, Google TV oder Fire TV (alle Angebote unten haben "
               "eine) oder auf deinem Router.",
               "Wähle ein Land, zum Beispiel die USA für die Champions League oder Italien für die Serie A.",
               "Öffne Ralenti: Es erkennt das Land deiner Verbindung und zeigt die Highlights, die dort laufen."],
        offers_t="Die Angebote im Vergleich",
        offers_h="Geprüft im {month}. Monatspreis bei der längsten Laufzeit.",
        prices_where='Preise in Euro, von Frankreich aus abgerufen: anderswo können sie abweichen und in einer anderen Währung erscheinen.',
        offers_order="Reihenfolge: zuerst die Angebote mit Gratisversion, zum Testen ohne zu zahlen, dann vom "
                     "günstigsten zum teuersten.",
        row_price="Preis pro Monat", row_devices="Geräte gleichzeitig", row_countries="Serverländer",
        row_refund="Erstattung", row_free="Gratisversion", row_tv="TV-Apps", row_site="Offizielle Website",
        unlimited="unbegrenzt", days="{n} Tage", yes="ja", no="nein", visit="Zum Angebot",
        opinion_t="Unsere Meinung, je eine Zeile",
        opinion={"privacy": "das einzige Angebot mit einer <b>Gratisversion</b> ohne Werbung. Sitz in der Schweiz, keine "
                            "Aktivitätsprotokolle, Open-Source-Apps. Gut zum Ausprobieren, mit Android-TV-App.",
                 "devices": "unbegrenzt viele Geräte, Apps für alle Fernseher.",
                 "unblock": "schnell und sehr verbreitet, die meisten Länder.",
                 "simple": "am einfachsten zu bedienen.",
                 "cheap": "das günstigste, unbegrenzt viele Geräte."},
        links="<b>Links und Transparenz.</b> Die Links führen zu den offiziellen Websites. <i>Heute ist keiner ein "
              "Affiliate-Link: Ralenti verdient nichts.</i> Wird einer dazu, steht dort „Affiliate-Link“, hier und in "
              "der App. Die Reihenfolge hängt nicht davon ab.",
        affiliate="Affiliate-Link",
        faq_t="Fragen",
        faq=[("Ist Ralenti kostenlos?", "Ja, ohne Werbung und ohne Konto. Du brauchst kein VPN, um es zu nutzen."),
             ("Ist das legal?", "Ralenti zeigt nur Videos, die ihre Rechteinhaber veröffentlicht haben. Ein VPN ist in "
                                "den meisten Ländern legal; manche Dienste verbieten es in ihren Bedingungen."),
             ("Weiß Ralenti, wo ich bin?", "Es liest nur das Land deiner Verbindung, um zu wissen, welche Videos "
                                           "laufen. Nichts über dich wird gesendet oder gespeichert (siehe "
                                           "<a href=\"{up}confidentialite/\">Datenschutz</a>).")],
        c_title="Sport-Highlights, die {from_c} laufen",
        c_lead="{From_c} haben {n} der {total} letzten Spiele mindestens ein offizielles Highlight, das läuft ({pct}). "
               "Hier, Wettbewerb für Wettbewerb, was dort läuft und was nur anderswo.",
        c_better="besser {from_c}, {n}/{total}",
        r_col='Sender {in_c}', r_highlights='{name} (Zusammenfassungen)', r_mena='(Nahost und Nordafrika)',
        r_foot='Sender geprüft im {month}, für die wichtigsten Wettbewerbe. Ein leeres Feld ist noch nicht geprüft.',
        r_under='Sender: {x}', r_paren='{name} ({what})', r_langs=dict(fr='Französisch', de='Deutsch', it='Italienisch'),
        c_comp="Wettbewerb", c_visible="Laufen", c_best="Am offensten in",
        c_after="Bei gesperrten Spielen sagt Ralenti, wo das Highlight läuft. Auf Reisen dort oder mit einem VPN in "
                "diesem Land öffnet es sich.",
        c_how="So geht’s auf dem Fernseher",
        c_open_t="Sender, die {from_c} laufen", c_closed_t="Sender, die {from_c} gesperrt sind",
        c_foot="Jeden Tag aus den offiziellen Videos berechnet, denen Ralenti folgt. Letzte Aktualisierung: {date}.",
        i_title="Was in jedem Land läuft",
        i_lead="Der Anteil der letzten Spiele mit mindestens einem offiziellen Highlight, das läuft, Land für Land, und "
               "der am stärksten gesperrte Wettbewerb.",
        i_country="Land", i_share="Spiele, die laufen", i_worst="Am stärksten gesperrt",
        back="Der VPN-Ratgeber", home="Startseite", legal="Impressum", privacy="Datenschutz", about="Über Ralenti",
    ),
    "es": dict(
        title="VPN y resúmenes deportivos: por qué algunos vídeos están bloqueados y cómo verlos",
        description="Los canales oficiales reservan parte de sus resúmenes a ciertos países. Lo que puedes ver desde "
                    "tu país, cuándo ayuda un VPN y qué ofertas funcionan en la tele.",
        h1="VPN y resúmenes: <em>lo que se ve desde tu país</em>",
        why_t="Por qué algunos resúmenes están bloqueados en tu país",
        why1="Los resúmenes que muestra Ralenti los publican en YouTube las ligas, los clubes y las cadenas de tele que "
             "tienen los derechos. Muchas de esas cadenas solo abren sus vídeos en el país donde compraron los "
             "derechos: Sky Italia para Italia, CBS para Estados Unidos, CANAL+ para Francia, por ejemplo.",
        why2="Resultado: el mismo partido puede tener cinco resúmenes oficiales y ninguno visible donde estás.",
        today="<b>Hoy, {from_c}</b>, Ralenti encuentra un resumen visible para <b>{n} de {total} partidos</b> "
              "({pct}). Para la Champions League: <b>{ucl} de {ucl_total}</b>. {from_us_cap}, son "
              "{ucl_us} de {ucl_total}.",
        to_countries="Lo que se ve país por país",
        app_t="Lo que hace Ralenti, sin VPN",
        app1="Para cada partido, Ralenti busca primero una versión <b>visible en tu país</b>, en tu idioma si puede. El "
             "ajuste <b>Mi país</b> (por defecto) solo muestra los partidos que puedes ver donde estás. El ajuste "
             "<b>Todo</b> lo muestra todo, con un candado en los vídeos bloqueados en tu país.",
        app2="Ralenti no se salta nada por sí mismo. Solo muestra vídeos oficiales, nunca una copia pirata.",
        help_t="Cuándo ayuda un VPN",
        help1="Un VPN hace pasar tu conexión por un servidor en otro país. YouTube te ve entonces allí y se abren los "
              "resúmenes reservados a ese país.",
        help2="Es útil:",
        help_li=["<b>de viaje</b>, para ver los resúmenes de casa;",
                 "<b>cuando tu país no tiene canal oficial</b> para una competición;",
                 "<b>para un resumen más largo o en otro idioma</b> que el publicado en tu país."],
        help3="Antes de suscribirte, comprueba que usar un VPN está permitido donde vives y que lo aceptan las "
              "condiciones de los servicios que ves.",
        tv_t="En la tele, en tres pasos",
        tv_li=["Instala la app del VPN en tu Android TV, Google TV o Fire TV (todas las ofertas de abajo tienen una), o "
               "en tu router.",
               "Elige un país: Estados Unidos para la Champions League o Italia para la Serie A, por ejemplo.",
               "Abre Ralenti: detecta el país de tu conexión y propone los resúmenes que se ven allí."],
        offers_t="Las ofertas comparadas",
        offers_h="Comprobado en {month}. Precio mensual en el plan más largo.",
        prices_where='Precios en euros, consultados desde Francia: desde otro país pueden cambiar y aparecer en otra moneda.',
        offers_order="En este orden: primero las ofertas con versión gratuita, para probar sin pagar, luego de la más "
                     "barata a la más cara.",
        row_price="Precio al mes", row_devices="Dispositivos a la vez", row_countries="Países con servidores",
        row_refund="Reembolso", row_free="Versión gratuita", row_tv="Apps de TV", row_site="Web oficial",
        unlimited="ilimitados", days="{n} días", yes="sí", no="no", visit="Ver la oferta",
        opinion_t="Nuestra opinión, en una línea",
        opinion={"privacy": "la única oferta con <b>versión gratuita</b> sin anuncios. Sede en Suiza, sin registros de "
                            "actividad, apps de código abierto. Buena para probar, con app para Android TV.",
                 "devices": "sin límite de dispositivos, apps para todas las teles.",
                 "unblock": "rápido y muy extendido, el que tiene más países.",
                 "simple": "el más fácil de usar.",
                 "cheap": "el más barato, sin límite de dispositivos."},
        links="<b>Enlaces y transparencia.</b> Los enlaces llevan a las webs oficiales. <i>Hoy ninguno es de "
              "afiliado: Ralenti no gana nada.</i> Si alguno lo pasa a ser, llevará la mención «enlace de afiliado», "
              "aquí y en la app. El orden no depende de la afiliación.",
        affiliate="enlace de afiliado",
        faq_t="Preguntas",
        faq=[("¿Ralenti es gratis?", "Sí, sin anuncios y sin cuenta. No necesitas un VPN para usarlo."),
             ("¿Es legal?", "Ralenti solo muestra vídeos publicados por sus titulares de derechos. Usar un VPN es legal "
                            "en la mayoría de los países; algunos servicios lo prohíben en sus condiciones."),
             ("¿Sabe Ralenti dónde estoy?", "Solo lee el país de tu conexión, para saber qué vídeos se ven. No se "
                                            "envía ni se guarda nada sobre ti (ver la "
                                            "<a href=\"{up}confidentialite/\">política de privacidad</a>).")],
        c_title="Resúmenes deportivos que se ven {from_c}",
        c_lead="{From_c}, {n} de los {total} partidos recientes tienen al menos un resumen oficial visible ({pct}). "
               "Aquí, competición por competición, lo que se ve y lo que solo se ve en otros países.",
        c_better="mejor {from_c}, {n}/{total}",
        r_col='Emisora en {country}', r_highlights='{name} (resúmenes)', r_mena='(Oriente Medio y Norte de África)',
        r_foot='Emisoras comprobadas en {month}, para las principales competiciones. Una casilla vacía aún no se ha comprobado.',
        r_under='Emisora: {x}', r_paren='{name} ({what})', r_langs=dict(fr='francés', de='alemán', it='italiano'),
        c_comp="Competición", c_visible="Visibles", c_best="Más abierto desde",
        c_after="Para los partidos bloqueados, Ralenti indica dónde se ve el resumen. De viaje allí, o con un VPN en ese "
                "país, se abre.",
        c_how="Cómo hacerlo en la tele",
        c_open_t="Canales que se ven {from_c}", c_closed_t="Canales bloqueados {from_c}",
        c_foot="Calculado cada día a partir de los vídeos oficiales que sigue Ralenti. Última actualización: {date}.",
        i_title="Lo que se ve desde cada país",
        i_lead="La parte de los partidos recientes con al menos un resumen oficial visible, país por país, y la "
               "competición más bloqueada.",
        i_country="País", i_share="Partidos visibles", i_worst="La más bloqueada",
        back="La guía VPN", home="Inicio", legal="Aviso legal", privacy="Privacidad", about="Acerca de",
    ),
    "it": dict(
        title="VPN e highlights sportivi: perché alcuni video sono bloccati e come vederli",
        description="I canali ufficiali riservano parte dei loro highlights ad alcuni paesi. Cosa vedi dal tuo paese, "
                    "quando serve una VPN e quali offerte funzionano sulla TV.",
        h1="VPN e highlights: <em>cosa vedi dove sei</em>",
        why_t="Perché alcuni highlights sono bloccati da te",
        why1="Gli highlights che mostra Ralenti sono pubblicati su YouTube dalle leghe, dai club e dalle TV che hanno i "
             "diritti. Molti di questi canali aprono i loro video solo nel paese in cui hanno comprato i diritti: Sky "
             "Italia per l’Italia, CBS per gli Stati Uniti, CANAL+ per la Francia, per esempio.",
        why2="Risultato: la stessa partita può avere cinque highlights ufficiali, e nessuno visibile dove sei.",
        today="<b>Oggi, {from_c}</b>, Ralenti trova un highlight visibile per <b>{n} partite su {total}</b> "
              "({pct}). Per la Champions League: <b>{ucl} su {ucl_total}</b>. {from_us_cap}, sono "
              "{ucl_us} su {ucl_total}.",
        to_countries="Cosa si vede paese per paese",
        app_t="Cosa fa Ralenti, senza VPN",
        app1="Per ogni partita, Ralenti cerca prima una versione <b>visibile nel tuo paese</b>, nella tua lingua se può. "
             "L’impostazione <b>Il mio paese</b> (predefinita) mostra solo le partite che puoi vedere dove sei. "
             "<b>Ovunque</b> mostra tutto, con un lucchetto sui video bloccati da te.",
        app2="Ralenti non aggira niente da solo. Mostra solo video ufficiali, mai copie pirata.",
        help_t="Quando serve una VPN",
        help1="Una VPN fa passare la tua connessione da un server in un altro paese. YouTube ti vede lì, e si aprono gli "
              "highlights riservati a quel paese.",
        help2="È utile:",
        help_li=["<b>in viaggio</b>, per ritrovare gli highlights di casa;",
                 "<b>quando il tuo paese non ha un canale ufficiale</b> per una competizione;",
                 "<b>per un highlight più lungo o in un’altra lingua</b> rispetto a quello pubblicato da te."],
        help3="Prima di abbonarti, verifica che usare una VPN sia permesso dove vivi e che le condizioni dei servizi che "
              "guardi lo accettino.",
        tv_t="Sulla TV, in tre passi",
        tv_li=["Installa l’app della VPN sulla tua Android TV, Google TV o Fire TV (tutte le offerte qui sotto ne hanno "
               "una), o sul router.",
               "Scegli un paese: gli Stati Uniti per la Champions League o l’Italia per la Serie A, per esempio.",
               "Apri Ralenti: riconosce il paese della connessione e propone gli highlights che si vedono lì."],
        offers_t="Le offerte a confronto",
        offers_h="Verificato a {month}. Prezzo mensile sul piano più lungo.",
        prices_where='Prezzi in euro, rilevati dalla Francia: da altri paesi possono cambiare ed essere in un’altra valuta.',
        offers_order="In quest’ordine: prima le offerte con una versione gratuita, per provare senza pagare, poi dalla "
                     "più economica alla più cara.",
        row_price="Prezzo al mese", row_devices="Dispositivi insieme", row_countries="Paesi dei server",
        row_refund="Rimborso", row_free="Versione gratuita", row_tv="App per TV", row_site="Sito ufficiale",
        unlimited="illimitati", days="{n} giorni", yes="sì", no="no", visit="Vedi l’offerta",
        opinion_t="Il nostro parere, una riga ciascuna",
        opinion={"privacy": "l’unica offerta con una <b>versione gratuita</b> senza pubblicità. Sede in Svizzera, "
                            "nessun registro delle attività, app open source. Buona per iniziare, con app Android TV.",
                 "devices": "dispositivi illimitati, app per tutte le TV.",
                 "unblock": "veloce e molto diffusa, il maggior numero di paesi.",
                 "simple": "la più semplice da usare.",
                 "cheap": "la più economica, dispositivi illimitati."},
        links="<b>Link e trasparenza.</b> I link portano ai siti ufficiali. <i>Oggi nessuno è un link di "
              "affiliazione: Ralenti non guadagna niente.</i> Se uno lo diventa, avrà la scritta «link di "
              "affiliazione», qui e nell’app. L’ordine non dipende dall’affiliazione.",
        affiliate="link di affiliazione",
        faq_t="Domande",
        faq=[("Ralenti è gratis?", "Sì, senza pubblicità e senza account. Non serve una VPN per usarlo."),
             ("È legale?", "Ralenti mostra solo video pubblicati dai titolari dei diritti. Usare una VPN è legale nella "
                           "maggior parte dei paesi; alcuni servizi lo vietano nelle loro condizioni."),
             ("Ralenti sa dove sono?", "Legge solo il paese della tua connessione, per sapere quali video si vedono. "
                                       "Niente su di te viene inviato o conservato (vedi la "
                                       "<a href=\"{up}confidentialite/\">privacy</a>).")],
        c_title="Highlights sportivi visibili {from_c}",
        c_lead="{From_c}, {n} delle {total} partite recenti hanno almeno un highlight ufficiale visibile ({pct}). "
               "Ecco, competizione per competizione, cosa si vede lì e cosa solo altrove.",
        c_better="meglio {from_c}, {n}/{total}",
        r_col='Emittente {in_c}', r_highlights='{name} (highlights)', r_mena='(Medio Oriente e Nord Africa)',
        r_foot='Emittenti verificate a {month}, per le principali competizioni. Una casella vuota non è ancora stata verificata.',
        r_under='Emittente: {x}', r_paren='{name} ({what})', r_langs=dict(fr='francese', de='tedesco', it='italiano'),
        c_comp="Competizione", c_visible="Visibili", c_best="Più aperto in",
        c_after="Per le partite bloccate, Ralenti indica dove si vede l’highlight. In viaggio lì, o con una VPN su quel "
                "paese, si apre.",
        c_how="Come fare sulla TV",
        c_open_t="Canali visibili {from_c}", c_closed_t="Canali bloccati {from_c}",
        c_foot="Calcolato ogni giorno dai video ufficiali che segue Ralenti. Ultimo aggiornamento: {date}.",
        i_title="Cosa si vede da ogni paese",
        i_lead="La quota di partite recenti con almeno un highlight ufficiale visibile, paese per paese, e la "
               "competizione più bloccata.",
        i_country="Paese", i_share="Partite visibili", i_worst="La più bloccata",
        back="La guida VPN", home="Home", legal="Note legali", privacy="Privacy", about="Chi siamo",
    ),
    "pt": dict(
        title="VPN e resumos de desporto: porque alguns vídeos estão bloqueados e como vê-los",
        description="Os canais oficiais reservam parte dos resumos a certos países. O que vês no teu país, quando uma "
                    "VPN ajuda e que ofertas funcionam na TV.",
        h1="VPN e resumos: <em>o que vês onde estás</em>",
        why_t="Porque alguns resumos estão bloqueados no teu país",
        why1="Os resumos que o Ralenti mostra são publicados no YouTube pelas ligas, pelos clubes e pelos canais de TV "
             "que têm os direitos. Muitos desses canais só abrem os vídeos no país onde compraram os direitos: a Sky "
             "Italia para Itália, a CBS para os Estados Unidos, o CANAL+ para França, por exemplo.",
        why2="Resultado: o mesmo jogo pode ter cinco resumos oficiais e nenhum visível onde estás.",
        today="<b>Hoje, {from_c}</b>, o Ralenti encontra um resumo visível para <b>{n} de {total} jogos</b> "
              "({pct}). Para a Liga dos Campeões: <b>{ucl} de {ucl_total}</b>. {from_us_cap}, são "
              "{ucl_us} de {ucl_total}.",
        to_countries="O que se vê país a país",
        app_t="O que o Ralenti faz, sem VPN",
        app1="Para cada jogo, o Ralenti procura primeiro uma versão <b>visível no teu país</b>, na tua língua se "
             "possível. A definição <b>O meu país</b> (por omissão) só mostra os jogos que podes ver onde estás. "
             "<b>Tudo</b> mostra tudo, com um cadeado nos vídeos bloqueados no teu país.",
        app2="O Ralenti não contorna nada sozinho. Só mostra vídeos oficiais, nunca cópias piratas.",
        help_t="Quando uma VPN ajuda",
        help1="Uma VPN faz passar a tua ligação por um servidor noutro país. O YouTube vê-te então lá, e abrem-se os "
              "resumos reservados a esse país.",
        help2="É útil:",
        help_li=["<b>em viagem</b>, para voltar a ver os resumos de casa;",
                 "<b>quando o teu país não tem canal oficial</b> para uma competição;",
                 "<b>para um resumo mais longo ou noutra língua</b> do que o publicado no teu país."],
        help3="Antes de assinar, confirma que usar uma VPN é permitido onde vives e que as condições dos serviços que "
              "vês o aceitam.",
        tv_t="Na TV, em três passos",
        tv_li=["Instala a app da VPN na tua Android TV, Google TV ou Fire TV (todas as ofertas abaixo têm uma), ou no "
               "router.",
               "Escolhe um país: os Estados Unidos para a Liga dos Campeões ou Itália para a Serie A, por exemplo.",
               "Abre o Ralenti: deteta o país da tua ligação e propõe os resumos que lá se veem."],
        offers_t="As ofertas comparadas",
        offers_h="Verificado em {month}. Preço mensal no plano mais longo.",
        prices_where='Preços em euros, consultados a partir de França: noutro país podem mudar e aparecer noutra moeda.',
        offers_order="Por esta ordem: primeiro as ofertas com versão gratuita, para experimentar sem pagar, depois da "
                     "mais barata para a mais cara.",
        row_price="Preço por mês", row_devices="Aparelhos ao mesmo tempo", row_countries="Países dos servidores",
        row_refund="Reembolso", row_free="Versão gratuita", row_tv="Apps de TV", row_site="Site oficial",
        unlimited="ilimitados", days="{n} dias", yes="sim", no="não", visit="Ver a oferta",
        opinion_t="A nossa opinião, numa linha",
        opinion={"privacy": "a única oferta com <b>versão gratuita</b> sem publicidade. Sede na Suíça, sem registos de "
                            "atividade, apps de código aberto. Boa para experimentar, com app para Android TV.",
                 "devices": "sem limite de aparelhos, apps para todas as TV.",
                 "unblock": "rápida e muito difundida, a com mais países.",
                 "simple": "a mais simples de usar.",
                 "cheap": "a mais barata, sem limite de aparelhos."},
        links="<b>Ligações e transparência.</b> As ligações levam aos sites oficiais. <i>Hoje, nenhuma é de "
              "afiliado: o Ralenti não ganha nada.</i> Se alguma passar a ser, terá a menção «ligação de afiliado», "
              "aqui e na app. A ordem não depende da afiliação.",
        affiliate="ligação de afiliado",
        faq_t="Perguntas",
        faq=[("O Ralenti é gratuito?", "Sim, sem publicidade e sem conta. Não precisas de VPN para o usar."),
             ("É legal?", "O Ralenti só mostra vídeos publicados pelos titulares dos direitos. Usar uma VPN é legal na "
                          "maioria dos países; alguns serviços proíbem-no nas suas condições."),
             ("O Ralenti sabe onde estou?", "Só lê o país da tua ligação, para saber que vídeos se veem. Nada sobre "
                                            "ti é enviado nem guardado (ver a "
                                            "<a href=\"{up}confidentialite/\">política de privacidade</a>).")],
        c_title="Resumos desportivos visíveis {from_c}",
        c_lead="{From_c}, {n} dos {total} jogos recentes têm pelo menos um resumo oficial visível ({pct}). Eis, "
               "competição a competição, o que se vê lá e o que só se vê noutros países.",
        c_better="melhor {from_c}, {n}/{total}",
        r_col='Emissora {in_c}', r_highlights='{name} (resumos)', r_mena='(Médio Oriente e Norte de África)',
        r_foot='Emissoras verificadas em {month}, para as principais competições. Uma célula vazia ainda não foi verificada.',
        r_under='Emissora: {x}', r_paren='{name} ({what})', r_langs=dict(fr='francês', de='alemão', it='italiano'),
        c_comp="Competição", c_visible="Visíveis", c_best="Mais aberto em",
        c_after="Nos jogos bloqueados, o Ralenti indica onde o resumo se vê. Em viagem lá, ou com uma VPN nesse país, "
                "abre-se.",
        c_how="Como fazer na TV",
        c_open_t="Canais visíveis {from_c}", c_closed_t="Canais bloqueados {from_c}",
        c_foot="Calculado todos os dias a partir dos vídeos oficiais que o Ralenti segue. Última atualização: {date}.",
        i_title="O que se vê em cada país",
        i_lead="A parte dos jogos recentes com pelo menos um resumo oficial visível, país a país, e a competição mais "
               "bloqueada.",
        i_country="País", i_share="Jogos visíveis", i_worst="A mais bloqueada",
        back="O guia VPN", home="Início", legal="Informação legal", privacy="Privacidade", about="Sobre",
    ),
    "pt-BR": dict(
        title="VPN e melhores momentos do esporte: por que alguns vídeos são bloqueados e como assistir",
        description="Os canais oficiais reservam parte dos resumos a alguns países. O que você vê no seu país, quando "
                    "uma VPN ajuda e quais ofertas funcionam na TV.",
        h1="VPN e resumos: <em>o que passa onde você está</em>",
        why_t="Por que alguns resumos são bloqueados no seu país",
        why1="Os resumos que o Ralenti mostra são publicados no YouTube pelas ligas, pelos clubes e pelos canais de TV "
             "que têm os direitos. Muitos desses canais só liberam os vídeos no país onde compraram os direitos: a "
             "Sky Italia para a Itália, a CBS para os Estados Unidos, o CANAL+ para a França, por exemplo.",
        why2="Resultado: o mesmo jogo pode ter cinco resumos oficiais e nenhum disponível onde você está.",
        today="<b>Hoje, {from_c}</b>, o Ralenti encontra um resumo disponível para <b>{n} de {total} jogos</b> "
              "({pct}). Na Champions League: <b>{ucl} de {ucl_total}</b>. {from_us_cap}, são "
              "{ucl_us} de {ucl_total}.",
        to_countries="O que passa em cada país",
        app_t="O que o Ralenti faz, sem VPN",
        app1="Para cada jogo, o Ralenti procura primeiro uma versão <b>disponível no seu país</b>, no seu idioma se "
             "der. O ajuste <b>Meu país</b> (padrão) só mostra os jogos que você pode assistir onde está. "
             "<b>Tudo</b> mostra tudo, com um cadeado nos vídeos bloqueados no seu país.",
        app2="O Ralenti não burla nada sozinho. Só mostra vídeos oficiais, nunca cópia pirata.",
        help_t="Quando uma VPN ajuda",
        help1="Uma VPN faz sua conexão passar por um servidor em outro país. O YouTube vê você lá, e os resumos "
              "reservados a esse país são liberados.",
        help2="É útil:",
        help_li=["<b>em viagem</b>, para ver os resumos de casa;",
                 "<b>quando seu país não tem canal oficial</b> para uma competição;",
                 "<b>para um resumo mais longo ou em outro idioma</b> do que o publicado no seu país."],
        help3="Antes de assinar, confira se o uso de VPN é permitido onde você mora e se os termos dos serviços que "
              "você assiste aceitam.",
        tv_t="Na TV, em três passos",
        tv_li=["Instale o app da VPN na sua Android TV, Google TV ou Fire TV (todas as ofertas abaixo têm um), ou no "
               "roteador.",
               "Escolha um país: os Estados Unidos para a Champions League ou a Itália para a Serie A, por exemplo.",
               "Abra o Ralenti: ele detecta o país da sua conexão e mostra os resumos que passam lá."],
        offers_t="As ofertas comparadas",
        offers_h="Verificado em {month}. Preço mensal no plano mais longo.",
        prices_where='Preços em euros, consultados a partir da França: em outro país podem mudar e aparecer em outra moeda.',
        offers_order="Nesta ordem: primeiro as ofertas com versão gratuita, para testar sem pagar, depois da mais "
                     "barata para a mais cara.",
        row_price="Preço por mês", row_devices="Aparelhos ao mesmo tempo", row_countries="Países dos servidores",
        row_refund="Reembolso", row_free="Versão gratuita", row_tv="Apps de TV", row_site="Site oficial",
        unlimited="ilimitados", days="{n} dias", yes="sim", no="não", visit="Ver a oferta",
        opinion_t="Nossa opinião, em uma linha",
        opinion={"privacy": "a única oferta com <b>versão gratuita</b> sem anúncios. Sede na Suíça, sem registros de "
                            "atividade, apps de código aberto. Boa para testar, com app para Android TV.",
                 "devices": "sem limite de aparelhos, apps para todas as TVs.",
                 "unblock": "rápida e muito difundida, a com mais países.",
                 "simple": "a mais fácil de usar.",
                 "cheap": "a mais barata, sem limite de aparelhos."},
        links="<b>Links e transparência.</b> Os links levam aos sites oficiais. <i>Hoje, nenhum é de afiliado: o "
              "Ralenti não ganha nada.</i> Se algum passar a ser, terá a menção “link de afiliado”, aqui e no app. A "
              "ordem não depende da afiliação.",
        affiliate="link de afiliado",
        faq_t="Perguntas",
        faq=[("O Ralenti é gratuito?", "Sim, sem anúncios e sem conta. Você não precisa de VPN para usar."),
             ("É legal?", "O Ralenti só mostra vídeos publicados pelos donos dos direitos. Usar VPN é legal na maioria "
                          "dos países; alguns serviços proíbem nos termos de uso."),
             ("O Ralenti sabe onde eu estou?", "Ele só lê o país da sua conexão, para saber quais vídeos passam. "
                                               "Nada sobre você é enviado nem guardado (veja a "
                                               "<a href=\"{up}confidentialite/\">política de privacidade</a>).")],
        c_title="Resumos esportivos disponíveis {from_c}",
        c_lead="{From_c}, {n} dos {total} jogos recentes têm pelo menos um resumo oficial disponível ({pct}). Veja, "
               "competição por competição, o que passa lá e o que só passa em outros países.",
        c_better="melhor {from_c}, {n}/{total}",
        r_col='Emissora {in_c}', r_highlights='{name} (resumos)', r_mena='(Oriente Médio e Norte da África)',
        r_foot='Emissoras verificadas em {month}, para as principais competições. Uma célula vazia ainda não foi verificada.',
        r_under='Emissora: {x}', r_paren='{name} ({what})', r_langs=dict(fr='francês', de='alemão', it='italiano'),
        c_comp="Competição", c_visible="Disponíveis", c_best="Mais aberto em",
        c_after="Nos jogos bloqueados, o Ralenti mostra onde o resumo passa. Viajando para lá, ou com uma VPN nesse "
                "país, ele é liberado.",
        c_how="Como fazer na TV",
        c_open_t="Canais disponíveis {from_c}", c_closed_t="Canais bloqueados {from_c}",
        c_foot="Calculado todo dia a partir dos vídeos oficiais que o Ralenti acompanha. Última atualização: {date}.",
        i_title="O que passa em cada país",
        i_lead="A parcela dos jogos recentes com pelo menos um resumo oficial disponível, país por país, e a "
               "competição mais bloqueada.",
        i_country="País", i_share="Jogos disponíveis", i_worst="A mais bloqueada",
        back="O guia de VPN", home="Início", legal="Aviso legal", privacy="Privacidade", about="Sobre",
    ),
    "nl": dict(
        title="VPN en sportsamenvattingen: waarom sommige video’s geblokkeerd zijn en hoe je ze ziet",
        description="Officiële kanalen houden een deel van hun samenvattingen voor bepaalde landen. Wat je ziet waar "
                    "je bent, wanneer een VPN helpt en welke aanbiedingen op de tv werken.",
        h1="VPN en samenvattingen: <em>wat bij jou speelt</em>",
        why_t="Waarom sommige samenvattingen bij jou geblokkeerd zijn",
        why1="De samenvattingen in Ralenti worden op YouTube gezet door de competities, de clubs en de zenders die de "
             "rechten hebben. Veel van die zenders geven hun video’s alleen vrij in het land waar ze de rechten "
             "kochten: Sky Italia voor Italië, CBS voor de Verenigde Staten, CANAL+ voor Frankrijk bijvoorbeeld.",
        why2="Gevolg: dezelfde wedstrijd kan vijf officiële samenvattingen hebben, en geen enkele die speelt waar je bent.",
        today="<b>Vandaag, {from_c}</b>, vindt Ralenti een samenvatting die speelt voor <b>{n} van de {total} "
              "wedstrijden</b> ({pct}). Voor de Champions League: <b>{ucl} van de {ucl_total}</b>. {from_us_cap} is "
              "dat {ucl_us} van de {ucl_total}.",
        to_countries="Wat er per land speelt",
        app_t="Wat Ralenti doet, zonder VPN",
        app1="Voor elke wedstrijd zoekt Ralenti eerst een versie <b>die in jouw land speelt</b>, in jouw taal als het "
             "kan. De instelling <b>Mijn land</b> (standaard) toont alleen de wedstrijden die je kunt zien waar je bent. "
             "<b>Overal</b> toont alles, met een slotje op de video’s die bij jou geblokkeerd zijn.",
        app2="Ralenti omzeilt zelf niets. Het toont alleen officiële video’s, nooit een illegale kopie.",
        help_t="Wanneer een VPN helpt",
        help1="Een VPN stuurt je verbinding via een server in een ander land. YouTube ziet je dan daar, en de "
              "samenvattingen voor dat land gaan open.",
        help2="Handig:",
        help_li=["<b>op reis</b>, om de samenvattingen van thuis te zien;",
                 "<b>als jouw land geen officieel kanaal heeft</b> voor een competitie;",
                 "<b>voor een langere samenvatting of een in een andere taal</b> dan die bij jou verschijnt."],
        help3="Kijk voor je een abonnement neemt of een VPN is toegestaan waar je woont, en of de voorwaarden van de "
              "diensten die je gebruikt het toelaten.",
        tv_t="Op de tv, in drie stappen",
        tv_li=["Installeer de app van de VPN op je Android TV, Google TV of Fire TV (alle aanbiedingen hieronder hebben "
               "er een), of op je router.",
               "Kies een land: de Verenigde Staten voor de Champions League of Italië voor de Serie A, bijvoorbeeld.",
               "Open Ralenti: het ziet het land van je verbinding en toont de samenvattingen die daar spelen."],
        offers_t="De aanbiedingen vergeleken",
        offers_h="Gecontroleerd in {month}. Maandprijs bij het langste abonnement.",
        prices_where='Prijzen in euro, bekeken vanuit Frankrijk: vanuit een ander land kunnen ze anders zijn, en in een andere munt.',
        offers_order="In deze volgorde: eerst de aanbiedingen met een gratis versie, om zonder betalen te proberen, "
                     "dan van goedkoop naar duur.",
        row_price="Prijs per maand", row_devices="Apparaten tegelijk", row_countries="Serverlanden",
        row_refund="Terugbetaling", row_free="Gratis versie", row_tv="Tv-apps", row_site="Officiële site",
        unlimited="onbeperkt", days="{n} dagen", yes="ja", no="nee", visit="Bekijk het aanbod",
        opinion_t="Onze mening, één regel per aanbod",
        opinion={"privacy": "het enige aanbod met een <b>gratis versie</b> zonder reclame. Gevestigd in Zwitserland, "
                            "geen activiteitslogs, opensource-apps. Goed om te proberen, met een Android TV-app.",
                 "devices": "onbeperkt aantal apparaten, apps voor elke tv.",
                 "unblock": "snel en heel bekend, de meeste landen.",
                 "simple": "het makkelijkst in gebruik.",
                 "cheap": "het goedkoopst, onbeperkt aantal apparaten."},
        links="<b>Links en transparantie.</b> De links gaan naar de officiële sites. <i>Vandaag is geen enkele een "
              "affiliatelink: Ralenti verdient niets.</i> Wordt er een dat, dan staat er „affiliatelink” bij, hier en "
              "in de app. De volgorde hangt daar niet van af.",
        affiliate="affiliatelink",
        faq_t="Vragen",
        faq=[("Is Ralenti gratis?", "Ja, zonder reclame en zonder account. Je hebt geen VPN nodig om het te gebruiken."),
             ("Is het legaal?", "Ralenti toont alleen video’s die de rechthebbenden zelf publiceren. Een VPN is in de "
                                "meeste landen legaal; sommige diensten verbieden het in hun voorwaarden."),
             ("Weet Ralenti waar ik ben?", "Het leest alleen het land van je verbinding, om te weten welke video’s "
                                           "spelen. Er wordt niets over jou verstuurd of bewaard (zie het "
                                           "<a href=\"{up}confidentialite/\">privacybeleid</a>).")],
        c_title="Sportsamenvattingen die {from_c} spelen",
        c_lead="{From_c} hebben {n} van de {total} recente wedstrijden minstens één officiële samenvatting die speelt "
               "({pct}). Hier per competitie wat er speelt en wat alleen elders speelt.",
        c_better="beter {from_c}, {n}/{total}",
        r_col='Zender {in_c}', r_highlights='{name} (samenvattingen)', r_mena='(Midden-Oosten en Noord-Afrika)',
        r_foot='Zenders gecontroleerd in {month}, voor de belangrijkste competities. Een leeg vak is nog niet gecontroleerd.',
        r_under='Zender: {x}', r_paren='{name} ({what})', r_langs=dict(fr='Frans', de='Duits', it='Italiaans'),
        c_comp="Competitie", c_visible="Spelen", c_best="Meest open in",
        c_after="Bij geblokkeerde wedstrijden zegt Ralenti waar de samenvatting speelt. Op reis daar, of met een VPN op "
                "dat land, gaat ze open.",
        c_how="Zo doe je het op de tv",
        c_open_t="Kanalen die {from_c} spelen", c_closed_t="Kanalen geblokkeerd {from_c}",
        c_foot="Elke dag berekend uit de officiële video’s die Ralenti volgt. Laatst bijgewerkt: {date}.",
        i_title="Wat er in elk land speelt",
        i_lead="Het deel van de recente wedstrijden met minstens één officiële samenvatting die speelt, per land, en "
               "de meest geblokkeerde competitie.",
        i_country="Land", i_share="Wedstrijden die spelen", i_worst="Meest geblokkeerd",
        back="De VPN-gids", home="Home", legal="Juridische informatie", privacy="Privacy", about="Over Ralenti",
    ),
    "tr": dict(
        title="VPN ve maç özetleri: bazı videolar neden engelli ve nasıl izlenir",
        description="Resmî kanallar özetlerinin bir kısmını belirli ülkelere ayırır. Bulunduğun yerde neyi "
                    "izleyebilirsin, VPN ne zaman işe yarar ve hangi teklifler televizyonda çalışır.",
        h1="VPN ve özetler: <em>bulunduğun yerde ne açılır</em>",
        why_t="Bazı özetler neden sende engelli",
        why1="Ralenti’nin gösterdiği özetleri YouTube’a, hakları olan ligler, kulüpler ve televizyon kanalları yükler. "
             "Bu kanalların çoğu videolarını yalnızca haklarını satın aldıkları ülkede açar: örneğin İtalya için Sky "
             "Italia, ABD için CBS, Fransa için CANAL+.",
        why2="Sonuç: aynı maçın beş resmî özeti olabilir ve hiçbiri bulunduğun yerde açılmayabilir.",
        today="<b>Bugün {from_c}</b> Ralenti, <b>{total} maçın {n} tanesi</b> için izlenebilir bir özet buluyor "
              "({pct}). Şampiyonlar Ligi’nde: <b>{ucl_total} maçta {ucl}</b>. {from_us_cap} bu sayı "
              "{ucl_total} maçta {ucl_us}.",
        to_countries="Ülke ülke neler açılıyor",
        app_t="Ralenti VPN olmadan ne yapar",
        app1="Ralenti her maç için önce <b>ülkende açılan</b> bir sürüm arar, mümkünse senin dilinde. <b>Ülkem</b> "
             "ayarı (varsayılan) yalnızca bulunduğun yerde izleyebileceğin maçları gösterir. <b>Her yer</b> "
             "ayarı her şeyi gösterir ve sende engelli videoları kilitle işaretler.",
        app2="Ralenti kendisi hiçbir engeli aşmaz. Yalnızca resmî videoları gösterir, asla korsan kopya değil.",
        help_t="VPN ne zaman işe yarar",
        help1="VPN bağlantını başka bir ülkedeki sunucu üzerinden geçirir. YouTube seni orada görür ve o ülkeye "
              "ayrılmış özetler açılır.",
        help2="Şu durumlarda kullanışlıdır:",
        help_li=["<b>seyahatteyken</b>, kendi ülkenin özetlerini izlemek için;",
                 "<b>ülkende bir turnuva için resmî kanal yoksa</b>;",
                 "<b>sende yayınlanandan daha uzun ya da başka dilde</b> bir özet için."],
        help3="Abone olmadan önce yaşadığın yerde VPN kullanımına izin verildiğini ve izlediğin hizmetlerin "
              "koşullarının bunu kabul ettiğini kontrol et.",
        tv_t="Televizyonda, üç adımda",
        tv_li=["VPN’in uygulamasını Android TV, Google TV veya Fire TV’ne (aşağıdaki tüm tekliflerin uygulaması var) "
               "ya da modemine kur.",
               "Bir ülke seç: örneğin Şampiyonlar Ligi için ABD, Serie A için İtalya.",
               "Ralenti’yi aç: bağlantının ülkesini algılar ve orada açılan özetleri gösterir."],
        offers_t="Tekliflerin karşılaştırması",
        offers_h="{month} itibarıyla kontrol edildi. En uzun planda aylık fiyat.",
        prices_where='Fiyatlar euro cinsinden, Fransa’dan bakılarak alındı: başka bir ülkeden farklı olabilir ve başka bir para biriminde görünebilir.',
        offers_order="Sıralama: önce ödemeden denemek için ücretsiz sürümü olan teklifler, sonra en ucuzdan en "
                     "pahalıya.",
        row_price="Aylık fiyat", row_devices="Aynı anda cihaz", row_countries="Sunucu ülkeleri",
        row_refund="İade", row_free="Ücretsiz sürüm", row_tv="TV uygulamaları", row_site="Resmî site",
        unlimited="sınırsız", days="{n} gün", yes="evet", no="hayır", visit="Teklife bak",
        opinion_t="Görüşümüz, her biri için bir satır",
        opinion={"privacy": "reklamsız <b>ücretsiz sürümü</b> olan tek teklif. Merkezi İsviçre’de, etkinlik kaydı yok, "
                            "açık kaynak uygulamalar. İlk deneme için iyi, Android TV uygulaması var.",
                 "devices": "cihaz sınırı yok, her televizyon için uygulama.",
                 "unblock": "hızlı ve çok yaygın, en çok ülke.",
                 "simple": "kullanımı en kolay.",
                 "cheap": "en ucuz, cihaz sınırı yok."},
        links="<b>Bağlantılar ve şeffaflık.</b> Bağlantılar resmî sitelere gider. <i>Bugün hiçbiri ortaklık "
              "bağlantısı değil: Ralenti hiçbir şey kazanmıyor.</i> Biri öyle olursa, burada ve uygulamada «ortaklık "
              "bağlantısı» yazacak. Sıralama ortaklığa bağlı değil.",
        affiliate="ortaklık bağlantısı",
        faq_t="Sorular",
        faq=[("Ralenti ücretsiz mi?", "Evet, reklamsız ve hesapsız. Kullanmak için VPN gerekmez."),
             ("Yasal mı?", "Ralenti yalnızca hak sahiplerinin yayınladığı videoları gösterir. VPN kullanmak çoğu "
                           "ülkede yasaldır; bazı hizmetler koşullarında bunu yasaklar."),
             ("Ralenti nerede olduğumu biliyor mu?", "Yalnızca hangi videoların açıldığını bilmek için bağlantının "
                                                     "ülkesini okur. Seninle ilgili hiçbir şey gönderilmez ya da "
                                                     "saklanmaz (bkz. <a href=\"{up}confidentialite/\">gizlilik "
                                                     "politikası</a>).")],
        c_title="{From_c} izlenebilen spor özetleri",
        c_lead="{From_c}, son {total} maçın {n} tanesinin en az bir izlenebilir resmî özeti var ({pct}). İşte turnuva "
               "turnuva orada neyin açıldığı ve neyin yalnızca başka yerde açıldığı.",
        c_better="{from_c} daha iyi, {n}/{total}",
        r_col='{country} yayıncısı', r_highlights='{name} (özetler)', r_mena='(Orta Doğu ve Kuzey Afrika)',
        r_foot='Yayıncılar {month} itibarıyla, başlıca turnuvalar için kontrol edildi. Boş bir hücre henüz kontrol edilmedi.',
        r_under='Yayıncı: {x}', r_paren='{name} ({what})', r_langs=dict(fr='Fransızca', de='Almanca', it='İtalyanca'),
        c_comp="Turnuva", c_visible="İzlenebilir", c_best="En açık olduğu ülke",
        c_after="Engelli maçlarda Ralenti özetin nerede açıldığını söyler. Oraya seyahatte ya da o ülkeye ayarlı bir "
                "VPN ile açılır.",
        c_how="Televizyonda nasıl yapılır",
        c_open_t="{From_c} izlenebilen kanallar", c_closed_t="{From_c} engelli kanallar",
        c_foot="Ralenti’nin takip ettiği resmî videolardan her gün hesaplanır. Son güncelleme: {date}.",
        i_title="Her ülkede neler açılıyor",
        i_lead="Ülke ülke, en az bir izlenebilir resmî özeti olan son maçların oranı ve en çok engellenen turnuva.",
        i_country="Ülke", i_share="İzlenebilir maçlar", i_worst="En çok engellenen",
        back="VPN rehberi", home="Ana sayfa", legal="Yasal bilgiler", privacy="Gizlilik", about="Hakkında",
    ),
    "el": dict(
        title="VPN και περιλήψεις αγώνων: γιατί κάποια βίντεο είναι μπλοκαρισμένα και πώς τα βλέπεις",
        description="Τα επίσημα κανάλια κρατούν μέρος των περιλήψεών τους για ορισμένες χώρες. Τι βλέπεις εκεί που "
                    "είσαι, πότε βοηθά ένα VPN και ποιες προσφορές δουλεύουν στην τηλεόραση.",
        h1="VPN και περιλήψεις: <em>τι παίζει εκεί που είσαι</em>",
        why_t="Γιατί κάποιες περιλήψεις είναι μπλοκαρισμένες για σένα",
        why1="Τις περιλήψεις που δείχνει το Ralenti τις ανεβάζουν στο YouTube οι λίγκες, οι σύλλογοι και τα κανάλια "
             "που έχουν τα δικαιώματα. Πολλά από αυτά ανοίγουν τα βίντεό τους μόνο στη χώρα όπου αγόρασαν τα "
             "δικαιώματα: για παράδειγμα το Sky Italia για την Ιταλία, το CBS για τις ΗΠΑ, το CANAL+ για τη Γαλλία.",
        why2="Έτσι ο ίδιος αγώνας μπορεί να έχει πέντε επίσημες περιλήψεις και καμία να μην παίζει εκεί που είσαι.",
        today="<b>Σήμερα, {from_c}</b>, το Ralenti βρίσκει περίληψη που παίζει για <b>{n} από {total} αγώνες</b> "
              "({pct}). Για το Champions League: <b>{ucl} από {ucl_total}</b>. {from_us_cap}, "
              "{ucl_us} από {ucl_total}.",
        to_countries="Τι παίζει σε κάθε χώρα",
        app_t="Τι κάνει το Ralenti, χωρίς VPN",
        app1="Για κάθε αγώνα, το Ralenti ψάχνει πρώτα μια έκδοση <b>που παίζει στη χώρα σου</b>, στη γλώσσα σου αν "
             "γίνεται. Η ρύθμιση <b>Η χώρα μου</b> (προεπιλογή) δείχνει μόνο τους αγώνες που μπορείς να δεις εκεί που "
             "είσαι. Η ρύθμιση <b>Παντού</b> δείχνει τα πάντα, με λουκέτο στα βίντεο που είναι μπλοκαρισμένα για σένα.",
        app2="Το Ralenti δεν παρακάμπτει τίποτα μόνο του. Δείχνει μόνο επίσημα βίντεο, ποτέ πειρατικά αντίγραφα.",
        help_t="Πότε βοηθά ένα VPN",
        help1="Ένα VPN περνά τη σύνδεσή σου από έναν διακομιστή σε άλλη χώρα. Το YouTube σε βλέπει τότε εκεί, και "
              "ανοίγουν οι περιλήψεις που προορίζονται για εκείνη τη χώρα.",
        help2="Είναι χρήσιμο:",
        help_li=["<b>στα ταξίδια</b>, για να βλέπεις τις περιλήψεις του τόπου σου·",
                 "<b>όταν η χώρα σου δεν έχει επίσημο κανάλι</b> για μια διοργάνωση·",
                 "<b>για μεγαλύτερη περίληψη ή σε άλλη γλώσσα</b> από αυτή που βγαίνει στη χώρα σου."],
        help3="Πριν γραφτείς, έλεγξε ότι η χρήση VPN επιτρέπεται εκεί που ζεις και ότι οι όροι των υπηρεσιών που "
              "βλέπεις τη δέχονται.",
        tv_t="Στην τηλεόραση, σε τρία βήματα",
        tv_li=["Εγκατάστησε την εφαρμογή του VPN στο Android TV, το Google TV ή το Fire TV σου (όλες οι προσφορές "
               "παρακάτω έχουν), ή στο router.",
               "Διάλεξε χώρα: για παράδειγμα τις ΗΠΑ για το Champions League ή την Ιταλία για τη Serie A.",
               "Άνοιξε το Ralenti: βλέπει τη χώρα της σύνδεσής σου και προτείνει τις περιλήψεις που παίζουν εκεί."],
        offers_t="Οι προσφορές συγκριτικά",
        offers_h="Ελέγχθηκε τον {month}. Μηνιαία τιμή στο μεγαλύτερο πρόγραμμα.",
        prices_where='Τιμές σε ευρώ, όπως φαίνονται από τη Γαλλία: από άλλη χώρα μπορεί να διαφέρουν και να εμφανίζονται σε άλλο νόμισμα.',
        offers_order="Με αυτή τη σειρά: πρώτα οι προσφορές με δωρεάν έκδοση, για να δοκιμάσεις χωρίς να πληρώσεις, "
                     "μετά από τη φθηνότερη στην ακριβότερη.",
        row_price="Τιμή τον μήνα", row_devices="Συσκευές ταυτόχρονα", row_countries="Χώρες διακομιστών",
        row_refund="Επιστροφή χρημάτων", row_free="Δωρεάν έκδοση", row_tv="Εφαρμογές TV", row_site="Επίσημος ιστότοπος",
        unlimited="απεριόριστες", days="{n} ημέρες", yes="ναι", no="όχι", visit="Δες την προσφορά",
        opinion_t="Η γνώμη μας, σε μία γραμμή",
        opinion={"privacy": "η μόνη προσφορά με <b>δωρεάν έκδοση</b> χωρίς διαφημίσεις. Έδρα στην Ελβετία, χωρίς "
                            "αρχεία δραστηριότητας, εφαρμογές ανοιχτού κώδικα. Καλή για πρώτη δοκιμή, με εφαρμογή "
                            "Android TV.",
                 "devices": "χωρίς όριο συσκευών, εφαρμογές για κάθε τηλεόραση.",
                 "unblock": "γρήγορο και πολύ διαδεδομένο, οι περισσότερες χώρες.",
                 "simple": "το πιο απλό στη χρήση.",
                 "cheap": "το φθηνότερο, χωρίς όριο συσκευών."},
        links="<b>Σύνδεσμοι και διαφάνεια.</b> Οι σύνδεσμοι οδηγούν στους επίσημους ιστότοπους. <i>Σήμερα κανένας "
              "δεν είναι σύνδεσμος συνεργάτη: το Ralenti δεν κερδίζει τίποτα.</i> Αν κάποιος γίνει, θα γράφει "
              "«σύνδεσμος συνεργάτη», εδώ και στην εφαρμογή. Η σειρά δεν εξαρτάται από αυτό.",
        affiliate="σύνδεσμος συνεργάτη",
        faq_t="Ερωτήσεις",
        faq=[("Είναι δωρεάν το Ralenti;", "Ναι, χωρίς διαφημίσεις και χωρίς λογαριασμό. Δεν χρειάζεσαι VPN για να "
                                          "το χρησιμοποιήσεις."),
             ("Είναι νόμιμο;", "Το Ralenti δείχνει μόνο βίντεο που ανεβάζουν οι κάτοχοι των δικαιωμάτων. Η χρήση VPN "
                               "είναι νόμιμη στις περισσότερες χώρες· κάποιες υπηρεσίες την απαγορεύουν στους όρους τους."),
             ("Ξέρει το Ralenti πού είμαι;", "Διαβάζει μόνο τη χώρα της σύνδεσής σου, για να ξέρει ποια βίντεο "
                                             "παίζουν. Τίποτα για σένα δεν στέλνεται ούτε κρατιέται (δες την "
                                             "<a href=\"{up}confidentialite/\">πολιτική απορρήτου</a>).")],
        c_title="Αθλητικές περιλήψεις που παίζουν {from_c}",
        c_lead="{From_c}, {n} από τους {total} πρόσφατους αγώνες έχουν τουλάχιστον μία επίσημη περίληψη που παίζει "
               "({pct}). Ανά διοργάνωση, τι παίζει εκεί και τι παίζει μόνο αλλού.",
        c_better="καλύτερα {from_c}, {n}/{total}",
        r_col='Κανάλι {in_c}', r_highlights='{name} (στιγμιότυπα)', r_mena='(Μέση Ανατολή και Βόρεια Αφρική)',
        r_foot='Τα κανάλια ελέγχθηκαν τον {month}, για τις κύριες διοργανώσεις. Ένα κενό κελί δεν έχει ελεγχθεί ακόμη.',
        r_under='Κανάλι: {x}', r_paren='{name} ({what})', r_langs=dict(fr='γαλλικά', de='γερμανικά', it='ιταλικά'),
        c_comp="Διοργάνωση", c_visible="Παίζουν", c_best="Πιο ανοιχτά σε",
        c_after="Για τους μπλοκαρισμένους αγώνες, το Ralenti λέει πού παίζει η περίληψη. Σε ταξίδι εκεί, ή με VPN σε "
                "εκείνη τη χώρα, ανοίγει.",
        c_how="Πώς γίνεται στην τηλεόραση",
        c_open_t="Κανάλια που παίζουν {from_c}", c_closed_t="Κανάλια μπλοκαρισμένα {from_c}",
        c_foot="Υπολογίζεται κάθε μέρα από τα επίσημα βίντεο που παρακολουθεί το Ralenti. Τελευταία ενημέρωση: {date}.",
        i_title="Τι παίζει σε κάθε χώρα",
        i_lead="Το ποσοστό των πρόσφατων αγώνων με τουλάχιστον μία επίσημη περίληψη που παίζει, ανά χώρα, και η πιο "
               "μπλοκαρισμένη διοργάνωση.",
        i_country="Χώρα", i_share="Αγώνες που παίζουν", i_worst="Η πιο μπλοκαρισμένη",
        back="Ο οδηγός VPN", home="Αρχική", legal="Νομικές πληροφορίες", privacy="Απόρρητο", about="Σχετικά",
    ),
    "ar": dict(
        title="الـVPN والملخصات الرياضية: لماذا تُحجب بعض الفيديوهات، وكيف تشاهدها",
        description="تحتفظ القنوات الرسمية ببعض ملخصاتها لبلدان معيّنة. ما يمكنك مشاهدته حيث أنت، ومتى يفيد الـVPN، "
                    "وأي العروض تعمل على التلفزيون.",
        h1="الـVPN والملخصات: <em>ما يعمل حيث أنت</em>",
        why_t="لماذا تُحجب بعض الملخصات حيث أنت",
        why1="الملخصات التي يعرضها Ralenti تنشرها على YouTube الدوريات والأندية والقنوات التلفزيونية التي تملك "
             "الحقوق. كثير من هذه القنوات لا تفتح فيديوهاتها إلا في البلد الذي اشترت فيه الحقوق: Sky Italia لإيطاليا، "
             "وCBS للولايات المتحدة، وCANAL+ لفرنسا، مثلًا.",
        why2="لذلك قد يكون للمباراة نفسها خمسة ملخصات رسمية، ولا يمكنك مشاهدة أي منها حيث أنت.",
        today="<b>اليوم، {from_c}</b>، يجد Ralenti ملخصًا يمكنك مشاهدته لـ<b>{n} من أصل {total} مباراة</b> "
              "({pct}). لدوري أبطال أوروبا: <b>{ucl} من أصل {ucl_total}</b>. {from_us_cap}، العدد "
              "{ucl_us} من أصل {ucl_total}.",
        to_countries="ما يعمل بلدًا بلدًا",
        app_t="ما يفعله Ralenti، بدون VPN",
        app1="لكل مباراة، يبحث Ralenti أولًا عن نسخة <b>يمكنك مشاهدتها في بلدك</b>، وبلغتك إن أمكن. خيار "
             "<b>«بلدي»</b> لا يعرض إلا ما يعمل حيث أنت. وخيار <b>«الكل»</b> يعرض كل شيء، مع قفل على "
             "الفيديوهات المحجوبة حيث أنت.",
        app2="Ralenti لا يتحايل على أي شيء بنفسه. لا يعرض إلا الفيديوهات الرسمية، ولا يعرض أبدًا نسخة مقرصنة.",
        help_t="متى يفيد الـVPN",
        help1="يمرّر الـVPN اتصالك عبر خادم في بلد آخر. فيراك YouTube هناك، وتُفتح الملخصات المخصصة لذلك البلد.",
        help2="يكون مفيدًا:",
        help_li=["<b>عندما تسافر</b>، لتحصل على ملخصات بلدك؛",
                 "<b>عندما لا تكون في بلدك قناة رسمية</b> لمسابقة ما؛",
                 "<b>لملخص أطول، أو بلغة أخرى</b>، من الملخص المنشور حيث أنت."],
        help3="قبل الاشتراك، تأكد من أن استخدام الـVPN مسموح حيث تعيش، وأن شروط الخدمات التي تشاهدها تقبله.",
        tv_t="على التلفزيون، في ثلاث خطوات",
        tv_li=["ثبّت تطبيق الـVPN على Android TV أو Google TV أو Fire TV (لكل عرض أدناه تطبيق)، أو على جهاز الراوتر.",
               "اختر بلدًا: الولايات المتحدة لدوري أبطال أوروبا، أو إيطاليا للدوري الإيطالي، مثلًا.",
               "افتح Ralenti: يرى بلد اتصالك ويعرض الملخصات التي تعمل هناك."],
        offers_t="مقارنة العروض",
        offers_h="تم التحقق في {month}. السعر الشهري على أطول اشتراك.",
        prices_where='الأسعار باليورو، كما تظهر من فرنسا: قد تختلف من مكان آخر، وتظهر بعملة أخرى.',
        offers_order="بهذا الترتيب: أولًا العروض التي لها نسخة مجانية، للتجربة دون دفع، ثم من الأرخص إلى الأغلى.",
        row_price="السعر شهريًا", row_devices="الأجهزة في وقت واحد", row_countries="بلدان الخوادم",
        row_refund="استرداد المبلغ", row_free="نسخة مجانية", row_tv="تطبيقات التلفزيون", row_site="الموقع الرسمي",
        unlimited="غير محدود", days="{n} يومًا", yes="نعم", no="لا", visit="اطّلع على العرض",
        opinion_t="رأينا، في سطر واحد لكل عرض",
        opinion={"privacy": "العرض الوحيد الذي له <b>نسخة مجانية</b>، بلا إعلانات. مقرّه في سويسرا، بلا سجلات "
                            "نشاط، وتطبيقاته مفتوحة المصدر. تجربة أولى جيدة، مع تطبيق لـAndroid TV.",
                 "devices": "بلا حد لعدد الأجهزة، وتطبيقات على كل التلفزيونات.",
                 "unblock": "سريع ومنتشر جدًا، وأكبر عدد من البلدان.",
                 "simple": "الأسهل للبدء.",
                 "cheap": "الأرخص، بلا حد لعدد الأجهزة."},
        links="<b>الروابط والشفافية.</b> الروابط تقود إلى المواقع الرسمية. <i>حاليًا، لا يوجد بينها أي رابط تسويق "
              "بالعمولة: Ralenti لا يربح شيئًا.</i> إن أصبح أحدها كذلك، سيُكتب «رابط تسويق بالعمولة»، هنا وفي "
              "التطبيق. الترتيب لا يعتمد على العمولة.",
        affiliate="رابط تسويق بالعمولة",
        faq_t="أسئلة",
        faq=[("هل Ralenti مجاني؟", "نعم، بلا إعلانات وبلا حساب. لا تحتاج إلى VPN لاستخدامه."),
             ("هل هو قانوني؟", "لا يعرض Ralenti إلا الفيديوهات التي ينشرها أصحاب حقوقها. استخدام الـVPN قانوني في "
                               "معظم البلدان؛ وبعض الخدمات تمنعه في شروطها."),
             ("هل يعرف Ralenti أين أنا؟", "لا يقرأ إلا بلد اتصالك، ليعرف أي الفيديوهات تعمل. لا يُرسَل ولا يُحفظ "
                                          "أي شيء عنك (انظر "
                                          "<a href=\"{up}confidentialite/\">سياسة الخصوصية</a>).")],
        c_title="ملخصات رياضية يمكنك مشاهدتها {from_c}",
        c_lead="{From_c}، {n} من أصل {total} مباراة حديثة لها ملخص رسمي واحد على الأقل يمكنك مشاهدته ({pct}). "
               "إليك، مسابقةً مسابقة، ما يعمل هناك وما لا يعمل إلا في مكان آخر.",
        c_better="أفضل {from_c}، {n}/{total}",
        r_col='القناة الناقلة {in_c}', r_highlights='{name} (ملخصات)', r_mena='(الشرق الأوسط وشمال أفريقيا)',
        r_foot='القنوات الناقلة تم التحقق منها في {month}، للمسابقات الرئيسية. الخانة الفارغة لم يتم التحقق منها بعد.',
        r_under='القناة الناقلة: {x}', r_paren='{name} ({what})', r_langs=dict(fr='بالفرنسية', de='بالألمانية', it='بالإيطالية'),
        c_comp="المسابقة", c_visible="متاح للمشاهدة", c_best="الأكثر انفتاحًا في",
        c_after="للمباريات المحجوبة، يذكر Ralenti أين يعمل الملخص. عندما تسافر إلى هناك، أو مع VPN مضبوط على ذلك "
                "البلد، يُفتح الملخص.",
        c_how="كيف تفعل ذلك على التلفزيون",
        c_open_t="قنوات يمكنك مشاهدتها {from_c}", c_closed_t="قنوات محجوبة {from_c}",
        c_foot="يُحسب كل يوم من الفيديوهات الرسمية التي يتابعها Ralenti. آخر تحديث: {date}.",
        i_title="ما يعمل في كل بلد",
        i_lead="نسبة المباريات الحديثة التي لها ملخص رسمي واحد على الأقل يمكنك مشاهدته، بلدًا بلدًا، "
               "والمسابقة الأكثر حجبًا.",
        i_country="البلد", i_share="المباريات المتاحة للمشاهدة", i_worst="الأكثر حجبًا",
        back="دليل الـVPN", home="الرئيسية", legal="معلومات قانونية", privacy="الخصوصية", about="حول",
    ),
    "ja": dict(
        title="VPNとスポーツのハイライト：見られない動画がある理由と、見る方法",
        description="公式チャンネルはハイライトの一部を特定の国だけに公開しています。今いる国で何が見られるか、VPNが役立つとき、テレビで使えるサービス。",
        h1="VPNとハイライト：<wbr><em>今いる場所で<wbr>見られるもの</em>",
        why_t="一部のハイライトが<wbr>見られない理由",
        why1="Ralentiが表示するハイライトは、放映権を持つリーグ、クラブ、テレビ局がYouTubeに公開したものです。"
             "多くのチャンネルは、放映権を買った国でしか動画を公開しません。たとえばイタリアならSky Italia、"
             "アメリカならCBS、フランスならCANAL+です。",
        why2="そのため、同じ試合に公式ハイライトが5本あっても、今いる場所では1本も見られないことがあります。",
        today="<b>今日、{from_c}</b>見られるハイライトがあるのは<b>{total}試合中{n}試合</b>（{pct}）。"
              "チャンピオンズリーグでは<b>{ucl_total}試合中{ucl}試合</b>。{from_us_cap}は{ucl_total}試合中{ucl_us}試合です。",
        to_countries="国ごとに見られるもの",
        app_t="VPNなしで<wbr>Ralentiが<wbr>すること",
        app1="Ralentiは試合ごとに、まず<b>あなたの国で見られる</b>動画を、できればあなたの言語で探します。"
             "<b>自分の国</b>設定（初期設定）では、今いる場所で見られる試合だけを表示します。"
             "<b>すべて</b>設定ではすべてを表示し、見られない動画には鍵のマークを付けます。",
        app2="Ralenti自身は制限を回避しません。公式動画だけを表示し、海賊版は一切表示しません。",
        help_t="VPNが役立つとき",
        help1="VPNは、あなたの接続を別の国のサーバー経由にします。するとYouTubeからはその国にいるように見え、"
              "その国向けのハイライトが見られるようになります。",
        help2="こんなときに便利です：",
        help_li=["<b>旅行中</b>、自分の国のハイライトを見たいとき",
                 "<b>自分の国に公式チャンネルがない</b>大会があるとき",
                 "<b>自分の国で公開されたものより長い、または別の言語の</b>ハイライトを見たいとき"],
        help3="契約する前に、住んでいる国でVPNの利用が認められているか、見ているサービスの規約で認められているかを確認してください。",
        tv_t="テレビでは3ステップ",
        tv_li=["Android TV、Google TV、Fire TV（下のサービスはすべてアプリあり）、またはルーターにVPNのアプリを入れます。",
               "国を選びます。たとえばチャンピオンズリーグならアメリカ、セリエAならイタリア。",
               "Ralentiを開きます。接続の国を判定し、その国で見られるハイライトを表示します。"],
        offers_t="サービスの比較",
        offers_h="{month}に確認。最長プランの月額料金。",
        prices_where='価格はフランスから確認したユーロ建てです。ほかの国からは金額や通貨が異なる場合があります。',
        offers_order="並び順：まず無料版のあるサービス（お金を払わずに試せます）、次に安い順。",
        row_price="月額", row_devices="同時接続台数", row_countries="サーバーのある国", row_refund="返金",
        row_free="無料版", row_tv="テレビ用アプリ", row_site="公式サイト",
        unlimited="無制限", days="{n}日", yes="あり", no="なし", visit="サービスを見る",
        opinion_t="ひとことコメント",
        opinion={"privacy": "広告なしの<b>無料版</b>がある唯一のサービス。本社はスイス、利用ログなし、アプリはオープンソース。"
                            "最初に試すのにおすすめで、Android TVアプリあり。",
                 "devices": "台数無制限、すべてのテレビにアプリあり。",
                 "unblock": "速くて広く使われている。国の数が最多。",
                 "simple": "いちばん使いやすい。",
                 "cheap": "いちばん安く、台数無制限。"},
        links="<b>リンクと透明性。</b>リンク先は公式サイトです。<i>現在、アフィリエイトリンクはひとつもなく、Ralentiの収入はありません。</i>"
              "アフィリエイトになった場合は、ここでもアプリでも「アフィリエイトリンク」と表示します。並び順はアフィリエイトに左右されません。",
        affiliate="アフィリエイトリンク",
        faq_t="よくある質問",
        faq=[("Ralentiは無料？", "はい。広告なし、アカウント不要です。使うのにVPNは必要ありません。"),
             ("合法？", "Ralentiは権利者が公開した動画だけを表示します。VPNの利用はほとんどの国で合法ですが、"
                       "規約で禁止しているサービスもあります。"),
             ("Ralentiは私の居場所を知っている？", "どの動画が見られるかを知るために、接続の国だけを読み取ります。"
                                               "あなたについての情報は送信も保存もしません（"
                                               "<a href=\"{up}confidentialite/\">プライバシーポリシー</a>）。")],
        c_title="{from_c}<wbr>見られる<wbr>スポーツの<wbr>ハイライト",
        c_lead="{From_c}は、最近の{total}試合のうち{n}試合に、見られる公式ハイライトが少なくとも1本あります（{pct}）。"
               "大会ごとに、そこで見られるものと、ほかの国でしか見られないものをまとめました。",
        c_better="{from_c}は{n}/{total}",
        r_sep="、", r_col="{country}の放送局", r_highlights='{name}（ハイライト）', r_mena='（中東・北アフリカ）',
        r_foot='放送局は{month}に、主な大会について確認しました。空欄はまだ確認していません。',
        r_under='放送局：{x}', r_paren='{name}（{what}）', r_langs=dict(fr='フランス語', de='ドイツ語', it='イタリア語'),
        c_comp="大会", c_visible="見られる", c_best="いちばん見られる国",
        c_after="見られない試合では、Ralentiがハイライトの見られる国を表示します。その国に旅行中、またはその国に設定したVPNで見られます。",
        c_how="テレビでの方法",
        c_open_t="{from_c}<wbr>見られる<wbr>チャンネル", c_closed_t="{from_c}<wbr>見られない<wbr>チャンネル",
        c_foot="Ralentiが追っている公式動画から毎日計算しています。最終更新：{date}。",
        i_title="国ごとに<wbr>見られるもの",
        i_lead="国ごとの、見られる公式ハイライトが少なくとも1本ある最近の試合の割合と、いちばん見られない大会。",
        i_country="国", i_share="見られる試合", i_worst="いちばん見られない大会",
        back="VPNガイド", home="ホーム", legal="運営者情報", privacy="プライバシー", about="Ralentiについて",
    ),
    "th": dict(
        title="VPN กับไฮไลต์กีฬา: ทำไมบางคลิปถูกบล็อก และดูได้อย่างไร",
        description="ช่องทางการสงวนไฮไลต์บางส่วนไว้ให้บางประเทศ ดูอะไรได้บ้างในที่ที่คุณอยู่ VPN ช่วยเมื่อไร "
                    "และบริการไหนใช้กับทีวีได้",
        h1="VPN กับไฮไลต์: <em>ดูอะไรได้ในที่ที่คุณอยู่</em>",
        why_t="ทำไมไฮไลต์บางคลิปถูกบล็อกในประเทศของคุณ",
        why1="ไฮไลต์ที่ Ralenti แสดงนั้นเผยแพร่บน YouTube โดยลีก สโมสร และช่องทีวีที่ถือลิขสิทธิ์ ช่องเหล่านี้หลายช่อง"
             "เปิดคลิปเฉพาะในประเทศที่ตนซื้อลิขสิทธิ์ไว้ เช่น Sky Italia สำหรับอิตาลี CBS สำหรับสหรัฐอเมริกา "
             "CANAL+ สำหรับฝรั่งเศส",
        why2="ผลคือ แมตช์เดียวกันอาจมีไฮไลต์ทางการห้าคลิป แต่ไม่มีคลิปไหนดูได้ในที่ที่คุณอยู่",
        today="<b>วันนี้{from_c}</b> Ralenti พบไฮไลต์ที่ดูได้สำหรับ <b>{n} จาก {total} แมตช์</b> ({pct}) "
              "สำหรับแชมเปียนส์ลีก: <b>{ucl} จาก {ucl_total}</b> {from_us_cap} ได้ {ucl_us} จาก {ucl_total}",
        to_countries="ดูอะไรได้บ้างในแต่ละประเทศ",
        app_t="Ralenti ทำอะไรได้บ้างโดยไม่ต้องใช้ VPN",
        app1="สำหรับทุกแมตช์ Ralenti จะหาเวอร์ชันที่<b>ดูได้ในประเทศของคุณ</b>ก่อน และเป็นภาษาของคุณถ้าทำได้ "
             "การตั้งค่า <b>ประเทศของฉัน</b> (ค่าเริ่มต้น) แสดงเฉพาะแมตช์ที่ดูได้ในที่ที่คุณอยู่ "
             "การตั้งค่า <b>ทุกที่</b> แสดงทั้งหมด และติดรูปแม่กุญแจที่คลิปที่ถูกบล็อก",
        app2="Ralenti ไม่หลบเลี่ยงอะไรเอง แสดงเฉพาะคลิปทางการ ไม่มีคลิปละเมิดลิขสิทธิ์",
        help_t="VPN ช่วยได้เมื่อไร",
        help1="VPN ส่งการเชื่อมต่อของคุณผ่านเซิร์ฟเวอร์ในอีกประเทศ YouTube จะเห็นว่าคุณอยู่ที่นั่น "
              "และไฮไลต์ที่สงวนไว้ให้ประเทศนั้นก็จะเปิดดูได้",
        help2="มีประโยชน์:",
        help_li=["<b>ตอนเดินทาง</b> เพื่อดูไฮไลต์จากบ้าน",
                 "<b>เมื่อประเทศของคุณไม่มีช่องทางการ</b>ของรายการแข่งขันนั้น",
                 "<b>เมื่ออยากดูไฮไลต์ที่ยาวกว่าหรือเป็นภาษาอื่น</b>จากที่เผยแพร่ในประเทศของคุณ"],
        help3="ก่อนสมัคร ตรวจสอบว่าการใช้ VPN ทำได้ในที่ที่คุณอยู่ และเงื่อนไขของบริการที่คุณดูอนุญาต",
        tv_t="บนทีวี ในสามขั้นตอน",
        tv_li=["ติดตั้งแอปของ VPN บน Android TV, Google TV หรือ Fire TV (ทุกบริการด้านล่างมีแอป) หรือบนเราเตอร์",
               "เลือกประเทศ เช่น สหรัฐอเมริกาสำหรับแชมเปียนส์ลีก หรืออิตาลีสำหรับเซเรียอา",
               "เปิด Ralenti: แอปจะรู้ประเทศของการเชื่อมต่อ และแสดงไฮไลต์ที่ดูได้ที่นั่น"],
        offers_t="เปรียบเทียบบริการ",
        offers_h="ตรวจสอบเมื่อ{month} ราคาต่อเดือนของแพ็กเกจที่ยาวที่สุด",
        prices_where='ราคาเป็นยูโร ตรวจสอบจากฝรั่งเศส จากประเทศอื่นราคาอาจต่างไปและแสดงเป็นสกุลเงินอื่น',
        offers_order="เรียงลำดับดังนี้: บริการที่มีเวอร์ชันฟรีก่อน เพื่อลองโดยไม่ต้องจ่าย จากนั้นเรียงจากถูกไปแพง",
        row_price="ราคาต่อเดือน", row_devices="อุปกรณ์พร้อมกัน", row_countries="ประเทศที่มีเซิร์ฟเวอร์",
        row_refund="คืนเงิน", row_free="เวอร์ชันฟรี", row_tv="แอปทีวี", row_site="เว็บไซต์ทางการ",
        unlimited="ไม่จำกัด", days="{n} วัน", yes="มี", no="ไม่มี", visit="ดูบริการ",
        opinion_t="ความเห็นของเรา บริการละบรรทัด",
        opinion={"privacy": "บริการเดียวที่มี<b>เวอร์ชันฟรี</b>ไม่มีโฆษณา สำนักงานใหญ่ที่สวิตเซอร์แลนด์ ไม่เก็บบันทึกการใช้งาน "
                            "แอปโอเพนซอร์ส เหมาะกับการลองครั้งแรก และมีแอป Android TV",
                 "devices": "ไม่จำกัดอุปกรณ์ มีแอปบนทีวีทุกแบบ",
                 "unblock": "เร็วและแพร่หลาย มีประเทศมากที่สุด",
                 "simple": "ใช้งานง่ายที่สุด",
                 "cheap": "ถูกที่สุด ไม่จำกัดอุปกรณ์"},
        links="<b>ลิงก์และความโปร่งใส</b> ลิงก์พาไปยังเว็บไซต์ทางการ <i>ตอนนี้ไม่มีลิงก์ไหนเป็นลิงก์พันธมิตร: Ralenti "
              "ไม่ได้รับอะไรเลย</i> ถ้ามีลิงก์ไหนเป็น จะเขียนว่า «ลิงก์พันธมิตร» ทั้งที่นี่และในแอป "
              "ลำดับไม่ขึ้นกับการเป็นพันธมิตร",
        affiliate="ลิงก์พันธมิตร",
        faq_t="คำถาม",
        faq=[("Ralenti ฟรีไหม", "ฟรี ไม่มีโฆษณา ไม่ต้องมีบัญชี และไม่ต้องใช้ VPN"),
             ("ถูกกฎหมายไหม", "Ralenti แสดงเฉพาะคลิปที่ผู้ถือลิขสิทธิ์เผยแพร่เอง การใช้ VPN ถูกกฎหมายในประเทศส่วนใหญ่ "
                              "แต่บางบริการห้ามไว้ในเงื่อนไข"),
             ("Ralenti รู้ไหมว่าฉันอยู่ที่ไหน", "แอปอ่านเฉพาะประเทศของการเชื่อมต่อ เพื่อรู้ว่าคลิปไหนดูได้ "
                                               "ไม่มีข้อมูลของคุณถูกส่งหรือเก็บไว้ (ดู"
                                               "<a href=\"{up}confidentialite/\">นโยบายความเป็นส่วนตัว</a>)")],
        c_title="ไฮไลต์กีฬาที่ดูได้{from_c}",
        c_lead="{From_c} {n} จาก {total} แมตช์ล่าสุดมีไฮไลต์ทางการที่ดูได้อย่างน้อยหนึ่งคลิป ({pct}) "
               "นี่คือสิ่งที่ดูได้ที่นั่น และสิ่งที่ดูได้เฉพาะที่อื่น แยกตามรายการแข่งขัน",
        c_better="ดีกว่า{from_c} {n}/{total}",
        r_col='ผู้ถ่ายทอด{in_c}', r_highlights='{name} (ไฮไลท์)', r_mena='(ตะวันออกกลางและแอฟริกาเหนือ)',
        r_foot='ตรวจสอบผู้ถ่ายทอดเมื่อ{month} สำหรับรายการหลัก ช่องที่ว่างอยู่ยังไม่ได้ตรวจสอบ',
        r_under='ผู้ถ่ายทอด: {x}', r_paren='{name} ({what})', r_langs=dict(fr='ภาษาฝรั่งเศส', de='ภาษาเยอรมัน', it='ภาษาอิตาลี'),
        c_comp="รายการแข่งขัน", c_visible="ดูได้", c_best="เปิดมากที่สุดใน",
        c_after="สำหรับแมตช์ที่ถูกบล็อก Ralenti จะบอกว่าไฮไลต์ดูได้ที่ไหน ถ้าเดินทางไปที่นั่น หรือใช้ VPN "
                "ตั้งเป็นประเทศนั้น ก็จะดูได้",
        c_how="วิธีทำบนทีวี",
        c_open_t="ช่องที่ดูได้{from_c}", c_closed_t="ช่องที่ถูกบล็อก{from_c}",
        c_foot="คำนวณทุกวันจากคลิปทางการที่ Ralenti ติดตาม อัปเดตล่าสุด: {date}",
        i_title="ดูอะไรได้บ้างในแต่ละประเทศ",
        i_lead="สัดส่วนแมตช์ล่าสุดที่มีไฮไลต์ทางการดูได้อย่างน้อยหนึ่งคลิป แยกตามประเทศ และรายการที่ถูกบล็อกมากที่สุด",
        i_country="ประเทศ", i_share="แมตช์ที่ดูได้", i_worst="ถูกบล็อกมากที่สุด",
        back="คู่มือ VPN", home="หน้าแรก", legal="ข้อมูลทางกฎหมาย", privacy="ความเป็นส่วนตัว", about="เกี่ยวกับ",
    ),
    "vi": dict(
        title="VPN và video tóm tắt thể thao: vì sao một số video bị chặn, và cách xem",
        description="Các kênh chính thức chỉ dành một phần video tóm tắt cho một số quốc gia. Bạn xem được gì ở nơi "
                    "bạn ở, khi nào VPN có ích, và dịch vụ nào dùng được trên TV.",
        h1="VPN và video tóm tắt: <em>xem được gì ở nơi bạn ở</em>",
        why_t="Vì sao một số video tóm tắt bị chặn ở chỗ bạn",
        why1="Các video tóm tắt Ralenti hiển thị được đăng lên YouTube bởi các giải đấu, câu lạc bộ và đài truyền hình "
             "có bản quyền. Nhiều kênh chỉ mở video ở quốc gia nơi họ mua bản quyền: ví dụ Sky Italia cho Ý, CBS "
             "cho Hoa Kỳ, CANAL+ cho Pháp.",
        why2="Kết quả: cùng một trận có thể có năm video tóm tắt chính thức mà không video nào xem được ở chỗ bạn.",
        today="<b>Hôm nay, {from_c}</b>, Ralenti tìm thấy video tóm tắt xem được cho <b>{n} trên {total} trận</b> "
              "({pct}). Với Champions League: <b>{ucl} trên {ucl_total}</b>. {from_us_cap}, con số là "
              "{ucl_us} trên {ucl_total}.",
        to_countries="Xem được gì ở từng quốc gia",
        app_t="Ralenti làm gì khi không có VPN",
        app1="Với mỗi trận, Ralenti tìm trước một phiên bản <b>xem được ở quốc gia của bạn</b>, bằng ngôn ngữ của bạn "
             "nếu có. Chế độ <b>Nước tôi</b> (mặc định) chỉ hiện các trận bạn xem được ở nơi bạn ở. Chế độ "
             "<b>Mọi nơi</b> hiện tất cả, kèm biểu tượng ổ khóa ở các video bị chặn.",
        app2="Ralenti không tự vượt rào gì cả. Ứng dụng chỉ hiện video chính thức, không bao giờ có bản lậu.",
        help_t="Khi nào VPN có ích",
        help1="VPN đưa kết nối của bạn đi qua một máy chủ ở quốc gia khác. YouTube sẽ thấy bạn ở đó, và các video tóm "
              "tắt dành cho quốc gia đó sẽ mở.",
        help2="Hữu ích khi:",
        help_li=["<b>đi du lịch</b>, để xem lại video tóm tắt ở nhà;",
                 "<b>quốc gia của bạn không có kênh chính thức</b> cho một giải đấu;",
                 "<b>muốn xem bản dài hơn hoặc bằng ngôn ngữ khác</b> so với bản đăng ở chỗ bạn."],
        help3="Trước khi đăng ký, hãy kiểm tra việc dùng VPN có được phép ở nơi bạn sống không, và điều khoản của các "
              "dịch vụ bạn xem có chấp nhận không.",
        tv_t="Trên TV, trong ba bước",
        tv_li=["Cài ứng dụng VPN trên Android TV, Google TV hoặc Fire TV (mọi dịch vụ bên dưới đều có), hoặc trên router.",
               "Chọn một quốc gia: ví dụ Hoa Kỳ cho Champions League, hoặc Ý cho Serie A.",
               "Mở Ralenti: ứng dụng nhận ra quốc gia của kết nối và đề xuất các video tóm tắt xem được ở đó."],
        offers_t="So sánh các dịch vụ",
        offers_h="Kiểm tra vào {month}. Giá mỗi tháng của gói dài nhất.",
        prices_where='Giá tính bằng euro, xem từ Pháp: từ nước khác giá có thể khác và hiển thị bằng loại tiền khác.',
        offers_order="Thứ tự: trước hết là các dịch vụ có bản miễn phí, để thử không mất tiền, rồi từ rẻ đến đắt.",
        row_price="Giá mỗi tháng", row_devices="Thiết bị cùng lúc", row_countries="Quốc gia có máy chủ",
        row_refund="Hoàn tiền", row_free="Bản miễn phí", row_tv="Ứng dụng TV", row_site="Trang chính thức",
        unlimited="không giới hạn", days="{n} ngày", yes="có", no="không", visit="Xem dịch vụ",
        opinion_t="Nhận xét của chúng tôi, mỗi dịch vụ một dòng",
        opinion={"privacy": "dịch vụ duy nhất có <b>bản miễn phí</b> không quảng cáo. Trụ sở ở Thụy Sĩ, không lưu nhật "
                            "ký hoạt động, ứng dụng mã nguồn mở. Hợp để thử lần đầu, có ứng dụng Android TV.",
                 "devices": "không giới hạn thiết bị, có ứng dụng trên mọi TV.",
                 "unblock": "nhanh và rất phổ biến, nhiều quốc gia nhất.",
                 "simple": "dễ dùng nhất.",
                 "cheap": "rẻ nhất, không giới hạn thiết bị."},
        links="<b>Liên kết và minh bạch.</b> Các liên kết dẫn tới trang chính thức. <i>Hiện chưa liên kết nào là liên "
              "kết tiếp thị: Ralenti không nhận gì cả.</i> Nếu có liên kết trở thành như vậy, nó sẽ ghi «liên kết "
              "tiếp thị», ở đây và trong ứng dụng. Thứ tự không phụ thuộc vào việc đó.",
        affiliate="liên kết tiếp thị",
        faq_t="Câu hỏi",
        faq=[("Ralenti có miễn phí không?", "Có, không quảng cáo và không cần tài khoản. Bạn không cần VPN để dùng."),
             ("Có hợp pháp không?", "Ralenti chỉ hiện video do chủ sở hữu bản quyền đăng. Dùng VPN hợp pháp ở hầu hết "
                                    "các nước; một số dịch vụ cấm trong điều khoản của họ."),
             ("Ralenti có biết tôi ở đâu không?", "Ứng dụng chỉ đọc quốc gia của kết nối, để biết video nào xem được. "
                                                  "Không có gì về bạn bị gửi đi hay lưu lại (xem "
                                                  "<a href=\"{up}confidentialite/\">chính sách quyền riêng tư</a>).")],
        c_title="Video tóm tắt thể thao xem được {from_c}",
        c_lead="{From_c}, {n} trên {total} trận gần đây có ít nhất một video tóm tắt chính thức xem được ({pct}). "
               "Dưới đây, theo từng giải, là những gì xem được ở đó và những gì chỉ xem được ở nơi khác.",
        c_better="tốt hơn {from_c}, {n}/{total}",
        r_col='Đài phát sóng {in_c}', r_highlights='{name} (tóm tắt)', r_mena='(Trung Đông và Bắc Phi)',
        r_foot='Các đài được kiểm tra vào {month}, cho các giải đấu chính. Ô trống là chưa được kiểm tra.',
        r_under='Đài: {x}', r_paren='{name} ({what})', r_langs=dict(fr='tiếng Pháp', de='tiếng Đức', it='tiếng Ý'),
        c_comp="Giải đấu", c_visible="Xem được", c_best="Mở nhiều nhất tại",
        c_after="Với các trận bị chặn, Ralenti cho biết video tóm tắt xem được ở đâu. Khi đi du lịch tới đó, hoặc dùng "
                "VPN đặt ở quốc gia đó, video sẽ mở.",
        c_how="Cách làm trên TV",
        c_open_t="Kênh xem được {from_c}", c_closed_t="Kênh bị chặn {from_c}",
        c_foot="Tính mỗi ngày từ các video chính thức Ralenti theo dõi. Cập nhật lần cuối: {date}.",
        i_title="Xem được gì ở từng quốc gia",
        i_lead="Tỉ lệ các trận gần đây có ít nhất một video tóm tắt chính thức xem được, theo từng quốc gia, và giải "
               "bị chặn nhiều nhất.",
        i_country="Quốc gia", i_share="Trận xem được", i_worst="Bị chặn nhiều nhất",
        back="Hướng dẫn VPN", home="Trang chủ", legal="Thông tin pháp lý", privacy="Quyền riêng tư", about="Giới thiệu",
    ),
}

# Dates. MONTHS[lang] = (names in a date, names in "month year").
_M = {
    "en": "January February March April May June July August September October November December",
    "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
    "it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre",
    "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro",
    "nl": "januari februari maart april mei juni juli augustus september oktober november december",
    "id": "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember",
    "tr": "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık",
    "ar": "يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر",
    "th": "มกราคม กุมภาพันธ์ มีนาคม เมษายน พฤษภาคม มิถุนายน กรกฎาคม สิงหาคม กันยายน ตุลาคม พฤศจิกายน ธันวาคม",
}
_EL_GEN = "Ιανουαρίου Φεβρουαρίου Μαρτίου Απριλίου Μαΐου Ιουνίου Ιουλίου Αυγούστου Σεπτεμβρίου Οκτωβρίου Νοεμβρίου Δεκεμβρίου".split()
_EL_ACC = "Ιανουάριο Φεβρουάριο Μάρτιο Απρίλιο Μάιο Ιούνιο Ιούλιο Αύγουστο Σεπτέμβριο Οκτώβριο Νοέμβριο Δεκέμβριο".split()


def date(lang, y, m, d=None):
    """A day ("9 December 2026"), or with d None a month ("December 2026"), as the language writes it."""
    if lang in ("ja", "zh-Hant"):
        return f"{y}年{m}月" + (f"{d}日" if d else "")
    if lang == "vi":
        return (f"{d} " if d else "") + f"tháng {m} năm {y}"
    if lang == "el":
        return f"{d} {_EL_GEN[m - 1]} {y}" if d else f"{_EL_ACC[m - 1]} {y}"
    name = _M["pt" if lang == "pt-BR" else lang].split()[m - 1]
    if lang in ("es", "pt", "pt-BR"):
        return (f"{d} de " if d else "") + f"{name} de {y}"
    if lang == "de":
        return (f"{d}. " if d else "") + f"{name} {y}"
    return (f"{d} " if d else "") + f"{name} {y}"


# Numbers: thousands separator, decimal mark, how a percentage and a euro price are written.
_SEP = {"en": ",", "zh-Hant": ",", "ja": ",", "th": ",", "pt": " "}
_COMMA_DECIMAL = {"de", "es", "it", "pt", "pt-BR", "nl", "tr", "el", "vi"}


def num(lang, n):
    return f"{n:,}".replace(",", _SEP.get(lang, "."))


def percent(lang, p):
    if lang == "tr":
        return f"%{p}"
    if lang in ("de", "es"):
        return f"{p} %"
    return f"{p}%"


def price(lang, p):
    s = f"{p:.2f}"
    if lang in _COMMA_DECIMAL:
        return ("€ " if lang == "nl" else "") + s.replace(".", ",") + ("" if lang == "nl" else " €")
    return "€" + s


# « Sur ordinateur, avec ralenti.app/web » (perimetre/textes/vpn-ordinateur.md, 160eb44): right after the TV steps.
# {web}: the link to ralenti.app/web; {nord} {surf} {express}: the offers' links, as in the table; {tv}: the TV steps.
# Tried by the user: the NordVPN extension in Chrome works well; Firefox's VPN, Mozilla VPN and Brave are not named.
PC = {
    "fr": dict(
        pc_t="Sur ordinateur, avec ralenti.app/web",
        pc1="Sur un ordinateur, pas besoin d’installer un VPN pour tout l’appareil : <b>un VPN dans le navigateur "
            "suffit</b>. Le lecteur YouTube de Ralenti tourne dans la page. YouTube et Ralenti voient donc le pays "
            "que tu as choisi dans le navigateur.",
        pc_li=["Installe l’extension de ton VPN dans le navigateur, active-la et choisis un pays.",
               "Ouvre {web} dans ce navigateur. En haut, le drapeau affiche le pays choisi.",
               "Les résumés réservés à ce pays s’ouvrent."],
        pc_with="<b>Avec quoi :</b> l’extension de ton VPN. {nord}, {surf} et {express} en ont une pour Chrome, "
                "Firefox et Edge, comprise dans le même abonnement que leur appli TV. Choisis le pays dans "
                "l’extension, puis ouvre {web}.",
        pc_know_t="Bon à savoir :",
        pc_know=["<b>Le VPN du navigateur ne sert que dans ce navigateur.</b> Il ne change rien pour l’appli Ralenti "
                 "sur Android TV, Google TV ou Fire TV, ni pour le navigateur d’une TV Samsung ou LG. Pour la TV, "
                 "voir « {tv} ».",
                 "<b>Ferme et rouvre {web}</b> après avoir changé de pays, pour que la liste des résumés se mette à jour."]),
    "en": dict(
        pc_t="On a computer, with ralenti.app/web",
        pc1="On a computer, you don’t need a VPN for the whole device: <b>a VPN in the browser is enough</b>. "
            "Ralenti’s YouTube player runs inside the page, so YouTube and Ralenti both see the country you picked "
            "in the browser.",
        pc_li=["Install your VPN’s extension in the browser, turn it on and pick a country.",
               "Open {web} in that browser. At the top, the flag shows the country you picked.",
               "The highlights kept for that country open."],
        pc_with="<b>What to use:</b> your VPN’s extension. {nord}, {surf} and {express} have one for Chrome, Firefox "
                "and Edge, included in the same subscription as their TV app. Pick the country in the extension, "
                "then open {web}.",
        pc_know_t="Good to know:",
        pc_know=["<b>A browser VPN only works in that browser.</b> It changes nothing for the Ralenti app on "
                 "Android TV, Google TV or Fire TV, nor for the browser of a Samsung or LG TV. For the TV, see "
                 "“{tv}”.",
                 "<b>Close and reopen {web}</b> after changing country, so the list of highlights updates."]),
    "de": dict(
        pc_t="Am Computer, mit ralenti.app/web",
        pc1="Am Computer brauchst du kein VPN für das ganze Gerät: <b>ein VPN im Browser reicht</b>. Der "
            "YouTube-Player von Ralenti läuft in der Seite. YouTube und Ralenti sehen also das Land, das du im "
            "Browser gewählt hast.",
        pc_li=["Installiere die Erweiterung deines VPN im Browser, schalte sie ein und wähle ein Land.",
               "Öffne {web} in diesem Browser. Oben zeigt die Flagge das gewählte Land.",
               "Die Highlights, die diesem Land vorbehalten sind, laufen."],
        pc_with="<b>Womit:</b> mit der Erweiterung deines VPN. {nord}, {surf} und {express} haben eine für Chrome, "
                "Firefox und Edge, im selben Abo wie ihre TV-App enthalten. Wähle das Land in der Erweiterung und "
                "öffne dann {web}.",
        pc_know_t="Gut zu wissen:",
        pc_know=["<b>Das VPN des Browsers wirkt nur in diesem Browser.</b> Für die Ralenti-App auf Android TV, "
                 "Google TV oder Fire TV ändert es nichts, auch nicht für den Browser eines Samsung- oder LG-Fernsehers. "
                 "Für den Fernseher siehe „{tv}“.",
                 "<b>Schließe {web} und öffne es neu</b>, nachdem du das Land gewechselt hast, damit sich die Liste "
                 "der Highlights aktualisiert."]),
    "es": dict(
        pc_t="En el ordenador, con ralenti.app/web",
        pc1="En un ordenador no hace falta instalar un VPN para todo el equipo: <b>basta con un VPN en el "
            "navegador</b>. El reproductor de YouTube de Ralenti funciona dentro de la página. Así, YouTube y "
            "Ralenti ven el país que elegiste en el navegador.",
        pc_li=["Instala la extensión de tu VPN en el navegador, actívala y elige un país.",
               "Abre {web} en ese navegador. Arriba, la bandera muestra el país elegido.",
               "Se abren los resúmenes reservados a ese país."],
        pc_with="<b>Con qué:</b> la extensión de tu VPN. {nord}, {surf} y {express} tienen una para Chrome, Firefox "
                "y Edge, incluida en la misma suscripción que su app de tele. Elige el país en la extensión y "
                "luego abre {web}.",
        pc_know_t="Conviene saber:",
        pc_know=["<b>El VPN del navegador solo sirve en ese navegador.</b> No cambia nada para la app de Ralenti en "
                 "Android TV, Google TV o Fire TV, ni para el navegador de una tele Samsung o LG. Para la tele, "
                 "mira «{tv}».",
                 "<b>Cierra y vuelve a abrir {web}</b> después de cambiar de país, para que se actualice la lista "
                 "de resúmenes."]),
    "it": dict(
        pc_t="Sul computer, con ralenti.app/web",
        pc1="Sul computer non serve installare una VPN per tutto il dispositivo: <b>basta una VPN nel "
            "browser</b>. Il player YouTube di Ralenti gira dentro la pagina. YouTube e Ralenti vedono quindi il "
            "paese che hai scelto nel browser.",
        pc_li=["Installa l’estensione della tua VPN nel browser, attivala e scegli un paese.",
               "Apri {web} in quel browser. In alto, la bandiera mostra il paese scelto.",
               "Si aprono gli highlights riservati a quel paese."],
        pc_with="<b>Con cosa:</b> l’estensione della tua VPN. {nord}, {surf} ed {express} ne hanno una per Chrome, "
                "Firefox ed Edge, compresa nello stesso abbonamento della loro app per la TV. Scegli il paese "
                "nell’estensione, poi apri {web}.",
        pc_know_t="Buono a sapersi:",
        pc_know=["<b>La VPN del browser vale solo in quel browser.</b> Non cambia nulla per l’app Ralenti su Android "
                 "TV, Google TV o Fire TV, né per il browser di una TV Samsung o LG. Per la TV, vedi «{tv}».",
                 "<b>Chiudi e riapri {web}</b> dopo aver cambiato paese, perché l’elenco degli highlights si "
                 "aggiorni."]),
    "pt": dict(
        pc_t="No computador, com ralenti.app/web",
        pc1="No computador não precisas de instalar uma VPN para o aparelho todo: <b>basta uma VPN no "
            "navegador</b>. O leitor do YouTube do Ralenti funciona dentro da página. Assim, o YouTube e o Ralenti "
            "veem o país que escolheste no navegador.",
        pc_li=["Instala a extensão da tua VPN no navegador, ativa-a e escolhe um país.",
               "Abre {web} nesse navegador. No topo, a bandeira mostra o país escolhido.",
               "Abrem-se os resumos reservados a esse país."],
        pc_with="<b>Com quê:</b> a extensão da tua VPN. A {nord}, a {surf} e a {express} têm uma para Chrome, "
                "Firefox e Edge, incluída na mesma subscrição que a app de TV. Escolhe o país na extensão e depois "
                "abre {web}.",
        pc_know_t="Bom saber:",
        pc_know=["<b>A VPN do navegador só funciona nesse navegador.</b> Não muda nada na app Ralenti em Android TV, "
                 "Google TV ou Fire TV, nem no navegador de uma TV Samsung ou LG. Para a TV, vê «{tv}».",
                 "<b>Fecha e volta a abrir {web}</b> depois de mudares de país, para a lista de resumos se "
                 "atualizar."]),
    "pt-BR": dict(
        pc_t="No computador, com ralenti.app/web",
        pc1="No computador, você não precisa instalar uma VPN no aparelho todo: <b>uma VPN no navegador "
            "basta</b>. O player do YouTube do Ralenti roda dentro da página. Assim, o YouTube e o Ralenti veem o "
            "país que você escolheu no navegador.",
        pc_li=["Instale a extensão da sua VPN no navegador, ative-a e escolha um país.",
               "Abra {web} nesse navegador. No topo, a bandeira mostra o país escolhido.",
               "Os resumos reservados a esse país abrem."],
        pc_with="<b>Com o quê:</b> a extensão da sua VPN. {nord}, {surf} e {express} têm uma para Chrome, Firefox "
                "e Edge, incluída na mesma assinatura do app de TV. Escolha o país na extensão e depois abra {web}.",
        pc_know_t="Bom saber:",
        pc_know=["<b>A VPN do navegador só vale nesse navegador.</b> Não muda nada no app Ralenti em Android TV, "
                 "Google TV ou Fire TV, nem no navegador de uma TV Samsung ou LG. Para a TV, veja “{tv}”.",
                 "<b>Feche e abra de novo {web}</b> depois de trocar de país, para a lista se atualizar."]),
    "nl": dict(
        pc_t="Op de computer, met ralenti.app/web",
        pc1="Op een computer hoef je geen VPN voor het hele apparaat te installeren: <b>een VPN in de browser is "
            "genoeg</b>. De YouTube-speler van Ralenti draait in de pagina. YouTube en Ralenti zien dus het land dat "
            "je in de browser hebt gekozen.",
        pc_li=["Installeer de extensie van je VPN in de browser, zet hem aan en kies een land.",
               "Open {web} in die browser. Bovenaan toont de vlag het gekozen land.",
               "De samenvattingen die voor dat land bestemd zijn, gaan open."],
        pc_with="<b>Waarmee:</b> de extensie van je VPN. {nord}, {surf} en {express} hebben er een voor Chrome, "
                "Firefox en Edge, inbegrepen in hetzelfde abonnement als hun tv-app. Kies het land in de extensie "
                "en open dan {web}.",
        pc_know_t="Goed om te weten:",
        pc_know=["<b>De VPN van de browser werkt alleen in die browser.</b> Voor de Ralenti-app op Android TV, "
                 "Google TV of Fire TV verandert er niets, net zomin als voor de browser van een Samsung- of LG-tv. "
                 "Voor de tv: zie ‘{tv}’.",
                 "<b>Sluit {web} en open het opnieuw</b> nadat je van land bent gewisseld, zodat de lijst wordt "
                 "bijgewerkt."]),
    "tr": dict(
        pc_t="Bilgisayarda, ralenti.app/web ile",
        pc1="Bilgisayarda tüm cihaz için VPN kurmana gerek yok: <b>tarayıcıdaki bir VPN yeterli</b>. Ralenti’nin "
            "YouTube oynatıcısı sayfanın içinde çalışır. Yani YouTube ve Ralenti, tarayıcıda seçtiğin ülkeyi görür.",
        pc_li=["VPN’inin eklentisini tarayıcıya kur, aç ve bir ülke seç.",
               "{web} adresini bu tarayıcıda aç. Üstte bayrak seçtiğin ülkeyi gösterir.",
               "O ülkeye ayrılmış özetler açılır."],
        pc_with="<b>Ne ile:</b> VPN’inin eklentisiyle. {nord}, {surf} ve {express}’in Chrome, Firefox ve Edge için "
                "eklentisi var; TV uygulamalarıyla aynı aboneliğe dahil. Ülkeyi eklentide seç, sonra {web} "
                "adresini aç.",
        pc_know_t="Bilmekte fayda var:",
        pc_know=["<b>Tarayıcının VPN’i yalnızca o tarayıcıda işe yarar.</b> Android TV, Google TV ya da Fire TV’deki "
                 "Ralenti uygulamasında ve Samsung ya da LG bir TV’nin tarayıcısında hiçbir şeyi değiştirmez. TV "
                 "için “{tv}” bölümüne bak.",
                 "Ülkeyi değiştirdikten sonra <b>{web} sayfasını kapatıp yeniden aç</b>, özet listesi güncellensin."]),
    "el": dict(
        pc_t="Στον υπολογιστή, με το ralenti.app/web",
        pc1="Στον υπολογιστή δεν χρειάζεται VPN για όλη τη συσκευή: <b>αρκεί ένα VPN στον browser</b>. Το πρόγραμμα "
            "αναπαραγωγής YouTube του Ralenti τρέχει μέσα στη σελίδα. Έτσι το YouTube και το Ralenti βλέπουν τη "
            "χώρα που διάλεξες στον browser.",
        pc_li=["Εγκατάστησε την επέκταση του VPN σου στον browser, ενεργοποίησέ την και διάλεξε χώρα.",
               "Άνοιξε το {web} σε αυτόν τον browser. Πάνω, η σημαία δείχνει τη χώρα που διάλεξες.",
               "Παίζουν οι περιλήψεις που προορίζονται για αυτή τη χώρα."],
        pc_with="<b>Με τι:</b> με την επέκταση του VPN σου. Τα {nord}, {surf} και {express} έχουν επέκταση για "
                "Chrome, Firefox και Edge, μέσα στην ίδια συνδρομή με την εφαρμογή τους για TV. Διάλεξε τη χώρα "
                "στην επέκταση και μετά άνοιξε το {web}.",
        pc_know_t="Καλό να ξέρεις:",
        pc_know=["<b>Το VPN του browser ισχύει μόνο σε αυτόν τον browser.</b> Δεν αλλάζει τίποτα για την εφαρμογή "
                 "Ralenti σε Android TV, Google TV ή Fire TV, ούτε για τον browser μιας τηλεόρασης Samsung ή LG. "
                 "Για την τηλεόραση, δες «{tv}».",
                 "<b>Κλείσε και ξανάνοιξε το {web}</b> αφού αλλάξεις χώρα, για να ενημερωθεί η λίστα."]),
    "ar": dict(
        pc_t="على الكمبيوتر، مع ralenti.app/web",
        pc1="على الكمبيوتر لا تحتاج إلى VPN للجهاز كله: <b>يكفي VPN داخل المتصفح</b>. مشغّل YouTube في Ralenti "
            "يعمل داخل الصفحة، لذلك يرى YouTube وRalenti البلد الذي اخترته في المتصفح.",
        pc_li=["ثبّت إضافة الـVPN الخاصة بك في المتصفح، وشغّلها واختر بلدًا.",
               "افتح {web} في هذا المتصفح. في الأعلى يعرض العلم البلد الذي اخترته.",
               "تُفتح الملخصات المخصّصة لهذا البلد."],
        pc_with="<b>بماذا:</b> بإضافة الـVPN الخاصة بك. لدى {nord} و{surf} و{express} إضافة لـChrome وFirefox "
                "وEdge، ضمن الاشتراك نفسه مع تطبيق التلفزيون. اختر البلد في الإضافة، ثم افتح {web}.",
        pc_know_t="من المفيد أن تعرف:",
        pc_know=["<b>VPN المتصفح يعمل في هذا المتصفح فقط.</b> لا يغيّر شيئًا في تطبيق Ralenti على Android TV أو "
                 "Google TV أو Fire TV، ولا في متصفح تلفزيون Samsung أو LG. للتلفزيون، انظر «{tv}».",
                 "<b>أغلق {web} وافتحه من جديد</b> بعد تغيير البلد، لتتحدّث قائمة الملخصات."]),
    "ja": dict(
        pc_t="パソコンでは ralenti.app/web で",
        pc1="パソコンなら、端末全体にVPNを入れる必要はありません。<b>ブラウザのVPNだけで足ります</b>。RalentiのYouTube"
            "プレーヤーはページの中で動くので、YouTubeもRalentiも、ブラウザで選んだ国を見ます。",
        pc_li=["VPNの拡張機能をブラウザに入れてオンにし、国を選びます。",
               "そのブラウザで {web} を開きます。上の国旗に、選んだ国が出ます。",
               "その国向けのハイライトが開きます。"],
        pc_with="<b>使うもの：</b>VPNの拡張機能。{nord}、{surf}、{express}にはChrome、Firefox、Edge用の拡張機能があり、"
                "テレビ用アプリと同じ契約で使えます。拡張機能で国を選んでから、{web} を開きます。",
        pc_know_t="知っておくと便利：",
        pc_know=["<b>ブラウザのVPNが効くのは、そのブラウザの中だけです。</b>Android TV、Google TV、Fire TVのRalentiアプリにも、"
                 "SamsungやLGのテレビのブラウザにも関係しません。テレビは「{tv}」をご覧ください。",
                 "国を変えたら<b>{web} を閉じて開き直して</b>ください。ハイライトの一覧が更新されます。"]),
    "th": dict(
        pc_t="บนคอมพิวเตอร์ ด้วย ralenti.app/web",
        pc1="บนคอมพิวเตอร์ ไม่ต้องติดตั้ง VPN ให้ทั้งเครื่อง <b>ใช้ VPN ในเบราว์เซอร์ก็พอ</b> เครื่องเล่น YouTube ของ "
            "Ralenti ทำงานอยู่ในหน้าเว็บ YouTube และ Ralenti จึงเห็นประเทศที่คุณเลือกในเบราว์เซอร์",
        pc_li=["ติดตั้งส่วนขยายของ VPN ในเบราว์เซอร์ เปิดใช้งาน แล้วเลือกประเทศ",
               "เปิด {web} ในเบราว์เซอร์นั้น ด้านบน ธงจะแสดงประเทศที่เลือก",
               "ไฮไลต์ที่สงวนไว้สำหรับประเทศนั้นจะเปิดได้"],
        pc_with="<b>ใช้อะไร:</b> ส่วนขยายของ VPN ที่คุณใช้ {nord}, {surf} และ {express} มีส่วนขยายสำหรับ Chrome, Firefox "
                "และ Edge รวมอยู่ในสมาชิกเดียวกับแอปบนทีวี เลือกประเทศในส่วนขยาย แล้วเปิด {web}",
        pc_know_t="ควรรู้:",
        pc_know=["<b>VPN ของเบราว์เซอร์ใช้ได้เฉพาะในเบราว์เซอร์นั้น</b> ไม่มีผลกับแอป Ralenti บน Android TV, Google TV หรือ "
                 "Fire TV และไม่มีผลกับเบราว์เซอร์ของทีวี Samsung หรือ LG สำหรับทีวี ดู “{tv}”",
                 "<b>ปิดแล้วเปิด {web} ใหม่</b> หลังเปลี่ยนประเทศ เพื่อให้รายการไฮไลต์อัปเดต"]),
    "vi": dict(
        pc_t="Trên máy tính, với ralenti.app/web",
        pc1="Trên máy tính, bạn không cần cài VPN cho cả máy: <b>chỉ cần VPN trong trình duyệt</b>. Trình phát "
            "YouTube của Ralenti chạy ngay trong trang, nên YouTube và Ralenti thấy quốc gia bạn đã chọn trong "
            "trình duyệt.",
        pc_li=["Cài tiện ích mở rộng của VPN vào trình duyệt, bật lên và chọn một quốc gia.",
               "Mở {web} trong trình duyệt đó. Ở trên cùng, lá cờ hiện quốc gia đã chọn.",
               "Các video tóm tắt dành riêng cho quốc gia đó sẽ mở được."],
        pc_with="<b>Dùng gì:</b> tiện ích mở rộng của VPN. {nord}, {surf} và {express} có tiện ích cho Chrome, Firefox "
                "và Edge, nằm trong cùng gói với ứng dụng TV. Chọn quốc gia trong tiện ích, rồi mở {web}.",
        pc_know_t="Nên biết:",
        pc_know=["<b>VPN của trình duyệt chỉ có tác dụng trong trình duyệt đó.</b> Nó không thay đổi gì với ứng dụng "
                 "Ralenti trên Android TV, Google TV hay Fire TV, cũng như trình duyệt của TV Samsung hoặc LG. Với "
                 "TV, xem “{tv}”.",
                 "<b>Đóng rồi mở lại {web}</b> sau khi đổi quốc gia, để danh sách tóm tắt được cập nhật."]),
}


# Traditional Chinese: its texts live in vpn_zh_hant.py (one file for the guide, the technical page and the diagrams).
import vpn_zh_hant as _zh  # noqa: E402

T["zh-Hant"], PC["zh-Hant"], HOME["zh-Hant"] = _zh.T, _zh.PC, _zh.HOME
IN["zh-Hant"] = _zh.IN
