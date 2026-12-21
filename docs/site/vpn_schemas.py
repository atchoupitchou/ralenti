"""Three diagrams for /vpn/technique/ (UX t1w, « oui, passe les schémas à web »): where the VPN is turned on decides what
goes through it. One per row of the table: (1) an extension in the browser, (2) the app on the device, (3) the router.

A thick green line goes through the VPN, a grey dotted one is the plain connection. Each diagram exists twice: wide
(UX's drawing, 1080 × 330) for a computer, tall (360 wide) for a phone, so the words stay at 14 px or more; the CSS
shows one. Right to left (Arabic), the drawing is mirrored. The home country is the language's; the VPN goes to Italy
(to the United States in Italian).
"""
from html import escape

# Per language: labels, then (title, caption, aria-label) for each diagram.
L = {
    "fr": dict(home="Chez toi · France", net="Internet", box="Box", router="Routeur", srv="Serveur VPN", vpn="Italie",
               browser="Navigateur", ext="+ extension VPN", others="Autres applis", atv="TV Android", app="+ appli VPN",
               phone="Téléphone", computer="Ordinateur", samsung="TV Samsung / LG", plus="+ VPN",
               r1=("navigateur : Italie", "le reste : France"), r2=("TV : Italie", "téléphone : France"),
               r3=("toute la maison :", "Italie"),
               legend="Trait vert épais : ce qui passe par le VPN. Pointillé gris : la connexion normale.",
               d=[("Une extension dans le navigateur",
                   "Seulement ce navigateur passe par l’Italie. Le reste de l’ordinateur, et les autres appareils, restent en France.",
                   "Avec une extension VPN, seul le navigateur passe par le serveur en Italie ; le reste sort par la box, en France"),
                  ("Le logiciel VPN sur l’appareil",
                   "Toute la TV passe par l’Italie, applis comprises. Le téléphone, sans VPN, reste en France.",
                   "Avec le logiciel VPN sur la TV Android, toute la TV passe par le serveur en Italie ; le téléphone sort par la box, en France"),
                  ("Le VPN sur le routeur",
                   "Toute la maison passe par l’Italie, même une TV Samsung ou LG qui n’a pas d’appli VPN.",
                   "Avec le VPN sur le routeur, tous les appareils de la maison passent par le serveur en Italie")]),
    "en": dict(home="At home · United Kingdom", net="Internet", box="Router", router="Router", srv="VPN server", vpn="Italy",
               browser="Browser", ext="+ VPN extension", others="Other apps", atv="Android TV", app="+ VPN app",
               phone="Phone", computer="Computer", samsung="Samsung / LG TV", plus="+ VPN",
               r1=("browser: Italy", "the rest: UK"), r2=("TV: Italy", "phone: UK"), r3=("the whole home:", "Italy"),
               legend="Thick green line: what goes through the VPN. Grey dotted line: the normal connection.",
               d=[("An extension in the browser",
                   "Only this browser goes through Italy. The rest of the computer, and the other devices, stay in the UK.",
                   "With a VPN extension, only the browser goes through the server in Italy; the rest goes out through the router, in the UK"),
                  ("The VPN app on the device",
                   "The whole TV goes through Italy, apps included. The phone, without a VPN, stays in the UK.",
                   "With the VPN app on the Android TV, the whole TV goes through the server in Italy; the phone goes out through the router, in the UK"),
                  ("The VPN on the router",
                   "The whole home goes through Italy, even a Samsung or LG TV that has no VPN app.",
                   "With the VPN on the router, every device at home goes through the server in Italy")]),
    "de": dict(home="Zu Hause · Deutschland", net="Internet", box="Router", router="Router", srv="VPN-Server", vpn="Italien",
               browser="Browser", ext="+ VPN-Erweiterung", others="Andere Apps", atv="Android TV", app="+ VPN-App",
               phone="Handy", computer="Computer", samsung="Samsung- / LG-TV", plus="+ VPN",
               r1=("Browser: Italien", "der Rest: Deutschland"), r2=("TV: Italien", "Handy: Deutschland"),
               r3=("das ganze Zuhause:", "Italien"),
               legend="Dicke grüne Linie: was durch das VPN geht. Graue Punkte: die normale Verbindung.",
               d=[("Eine Erweiterung im Browser",
                   "Nur dieser Browser geht über Italien. Der Rest des Computers und die anderen Geräte bleiben in Deutschland.",
                   "Mit einer VPN-Erweiterung geht nur der Browser über den Server in Italien; der Rest geht über den Router hinaus, in Deutschland"),
                  ("Die VPN-App auf dem Gerät",
                   "Der ganze Fernseher geht über Italien, Apps inklusive. Das Handy ohne VPN bleibt in Deutschland.",
                   "Mit der VPN-App auf dem Android TV geht der ganze Fernseher über den Server in Italien; das Handy geht über den Router hinaus, in Deutschland"),
                  ("Das VPN auf dem Router",
                   "Das ganze Zuhause geht über Italien, auch ein Samsung- oder LG-Fernseher ohne VPN-App.",
                   "Mit dem VPN auf dem Router gehen alle Geräte im Haus über den Server in Italien")]),
    "es": dict(home="En casa · España", net="Internet", box="Router", router="Router", srv="Servidor VPN", vpn="Italia",
               browser="Navegador", ext="+ extensión VPN", others="Otras apps", atv="Android TV", app="+ app VPN",
               phone="Móvil", computer="Ordenador", samsung="Tele Samsung / LG", plus="+ VPN",
               r1=("navegador: Italia", "el resto: España"), r2=("tele: Italia", "móvil: España"),
               r3=("toda la casa:", "Italia"),
               legend="Línea verde gruesa: lo que pasa por el VPN. Punteado gris: la conexión normal.",
               d=[("Una extensión en el navegador",
                   "Solo este navegador pasa por Italia. El resto del ordenador, y los demás aparatos, siguen en España.",
                   "Con una extensión VPN, solo el navegador pasa por el servidor en Italia; el resto sale por el router, en España"),
                  ("La app VPN en el aparato",
                   "Toda la tele pasa por Italia, apps incluidas. El móvil, sin VPN, sigue en España.",
                   "Con la app VPN en la Android TV, toda la tele pasa por el servidor en Italia; el móvil sale por el router, en España"),
                  ("El VPN en el router",
                   "Toda la casa pasa por Italia, incluso una tele Samsung o LG sin app de VPN.",
                   "Con el VPN en el router, todos los aparatos de casa pasan por el servidor en Italia")]),
    "it": dict(home="A casa · Italia", net="Internet", box="Modem", router="Router", srv="Server VPN", vpn="Stati Uniti",
               browser="Browser", ext="+ estensione VPN", others="Altre app", atv="Android TV", app="+ app VPN",
               phone="Telefono", computer="Computer", samsung="TV Samsung / LG", plus="+ VPN",
               r1=("browser: Stati Uniti", "il resto: Italia"), r2=("TV: Stati Uniti", "telefono: Italia"),
               r3=("tutta la casa:", "Stati Uniti"),
               legend="Linea verde spessa: ciò che passa dalla VPN. Puntinato grigio: la connessione normale.",
               d=[("Un’estensione nel browser",
                   "Solo questo browser passa dagli Stati Uniti. Il resto del computer, e gli altri dispositivi, restano in Italia.",
                   "Con un’estensione VPN, solo il browser passa dal server negli Stati Uniti; il resto esce dal modem, in Italia"),
                  ("L’app VPN sul dispositivo",
                   "Tutta la TV passa dagli Stati Uniti, app comprese. Il telefono, senza VPN, resta in Italia.",
                   "Con l’app VPN sulla Android TV, tutta la TV passa dal server negli Stati Uniti; il telefono esce dal modem, in Italia"),
                  ("La VPN sul router",
                   "Tutta la casa passa dagli Stati Uniti, anche una TV Samsung o LG senza app VPN.",
                   "Con la VPN sul router, tutti i dispositivi di casa passano dal server negli Stati Uniti")]),
    "pt": dict(home="Em casa · Portugal", net="Internet", box="Box", router="Router", srv="Servidor VPN", vpn="Itália",
               browser="Navegador", ext="+ extensão VPN", others="Outras apps", atv="Android TV", app="+ app VPN",
               phone="Telemóvel", computer="Computador", samsung="TV Samsung / LG", plus="+ VPN",
               r1=("navegador: Itália", "o resto: Portugal"), r2=("TV: Itália", "telemóvel: Portugal"),
               r3=("a casa toda:", "Itália"),
               legend="Traço verde grosso: o que passa pela VPN. Pontilhado cinzento: a ligação normal.",
               d=[("Uma extensão no navegador",
                   "Só este navegador passa por Itália. O resto do computador, e os outros aparelhos, ficam em Portugal.",
                   "Com uma extensão VPN, só o navegador passa pelo servidor em Itália; o resto sai pela box, em Portugal"),
                  ("A app VPN no aparelho",
                   "A TV toda passa por Itália, apps incluídas. O telemóvel, sem VPN, fica em Portugal.",
                   "Com a app VPN na Android TV, a TV toda passa pelo servidor em Itália; o telemóvel sai pela box, em Portugal"),
                  ("A VPN no router",
                   "A casa toda passa por Itália, mesmo uma TV Samsung ou LG sem app de VPN.",
                   "Com a VPN no router, todos os aparelhos da casa passam pelo servidor em Itália")]),
    "pt-BR": dict(home="Em casa · Brasil", net="Internet", box="Modem", router="Roteador", srv="Servidor VPN", vpn="Itália",
                  browser="Navegador", ext="+ extensão VPN", others="Outros apps", atv="Android TV", app="+ app VPN",
                  phone="Celular", computer="Computador", samsung="TV Samsung / LG", plus="+ VPN",
                  r1=("navegador: Itália", "o resto: Brasil"), r2=("TV: Itália", "celular: Brasil"),
                  r3=("a casa toda:", "Itália"),
                  legend="Linha verde grossa: o que passa pela VPN. Pontilhado cinza: a conexão normal.",
                  d=[("Uma extensão no navegador",
                      "Só este navegador passa pela Itália. O resto do computador, e os outros aparelhos, continuam no Brasil.",
                      "Com uma extensão de VPN, só o navegador passa pelo servidor na Itália; o resto sai pelo modem, no Brasil"),
                     ("O app de VPN no aparelho",
                      "A TV toda passa pela Itália, apps incluídos. O celular, sem VPN, continua no Brasil.",
                      "Com o app de VPN na Android TV, a TV toda passa pelo servidor na Itália; o celular sai pelo modem, no Brasil"),
                     ("A VPN no roteador",
                      "A casa toda passa pela Itália, até uma TV Samsung ou LG sem app de VPN.",
                      "Com a VPN no roteador, todos os aparelhos da casa passam pelo servidor na Itália")]),
    "nl": dict(home="Thuis · Nederland", net="Internet", box="Modem", router="Router", srv="VPN-server", vpn="Italië",
               browser="Browser", ext="+ VPN-extensie", others="Andere apps", atv="Android TV", app="+ VPN-app",
               phone="Telefoon", computer="Computer", samsung="Samsung- / LG-tv", plus="+ VPN",
               r1=("browser: Italië", "de rest: Nederland"), r2=("tv: Italië", "telefoon: Nederland"),
               r3=("het hele huis:", "Italië"),
               legend="Dikke groene lijn: wat via de VPN gaat. Grijze stippellijn: de gewone verbinding.",
               d=[("Een extensie in de browser",
                   "Alleen deze browser gaat via Italië. De rest van de computer, en de andere apparaten, blijven in Nederland.",
                   "Met een VPN-extensie gaat alleen de browser via de server in Italië; de rest gaat via het modem naar buiten, in Nederland"),
                  ("De VPN-app op het apparaat",
                   "De hele tv gaat via Italië, apps inbegrepen. De telefoon, zonder VPN, blijft in Nederland.",
                   "Met de VPN-app op de Android TV gaat de hele tv via de server in Italië; de telefoon gaat via het modem naar buiten, in Nederland"),
                  ("De VPN op de router",
                   "Het hele huis gaat via Italië, ook een Samsung- of LG-tv zonder VPN-app.",
                   "Met de VPN op de router gaan alle apparaten in huis via de server in Italië")]),
    "tr": dict(home="Evde · Türkiye", net="İnternet", box="Modem", router="Yönlendirici", srv="VPN sunucusu", vpn="İtalya",
               browser="Tarayıcı", ext="+ VPN eklentisi", others="Diğer uygulamalar", atv="Android TV", app="+ VPN uygulaması",
               phone="Telefon", computer="Bilgisayar", samsung="Samsung / LG TV", plus="+ VPN",
               r1=("tarayıcı: İtalya", "gerisi: Türkiye"), r2=("TV: İtalya", "telefon: Türkiye"),
               r3=("bütün ev:", "İtalya"),
               legend="Kalın yeşil çizgi: VPN’den geçen. Gri noktalı çizgi: normal bağlantı.",
               d=[("Tarayıcıda bir eklenti",
                   "Yalnızca bu tarayıcı İtalya’dan geçer. Bilgisayarın geri kalanı ve diğer cihazlar Türkiye’de kalır.",
                   "VPN eklentisiyle yalnızca tarayıcı İtalya’daki sunucudan geçer; geri kalanı modemden, Türkiye’den çıkar"),
                  ("Cihazdaki VPN uygulaması",
                   "Bütün TV, uygulamalarıyla birlikte İtalya’dan geçer. VPN’siz telefon Türkiye’de kalır.",
                   "Android TV’deki VPN uygulamasıyla bütün TV İtalya’daki sunucudan geçer; telefon modemden, Türkiye’den çıkar"),
                  ("Yönlendiricide VPN",
                   "Bütün ev İtalya’dan geçer; VPN uygulaması olmayan Samsung ya da LG bir TV bile.",
                   "Yönlendiricideki VPN ile evdeki bütün cihazlar İtalya’daki sunucudan geçer")]),
    "el": dict(home="Στο σπίτι · Ελλάδα", net="Internet", box="Router", router="Router", srv="Server VPN", vpn="Ιταλία",
               browser="Browser", ext="+ επέκταση VPN", others="Άλλες εφαρμογές", atv="Android TV", app="+ εφαρμογή VPN",
               phone="Κινητό", computer="Υπολογιστής", samsung="TV Samsung / LG", plus="+ VPN",
               r1=("browser: Ιταλία", "τα υπόλοιπα: Ελλάδα"), r2=("TV: Ιταλία", "κινητό: Ελλάδα"),
               r3=("όλο το σπίτι:", "Ιταλία"),
               legend="Χοντρή πράσινη γραμμή: ό,τι περνά από το VPN. Γκρι διακεκομμένη: η κανονική σύνδεση.",
               d=[("Μια επέκταση στον browser",
                   "Μόνο αυτός ο browser περνά από την Ιταλία. Ο υπόλοιπος υπολογιστής και οι άλλες συσκευές μένουν στην Ελλάδα.",
                   "Με μια επέκταση VPN, μόνο ο browser περνά από τον server στην Ιταλία· τα υπόλοιπα βγαίνουν από το router, στην Ελλάδα"),
                  ("Η εφαρμογή VPN στη συσκευή",
                   "Όλη η τηλεόραση περνά από την Ιταλία, μαζί με τις εφαρμογές. Το κινητό, χωρίς VPN, μένει στην Ελλάδα.",
                   "Με την εφαρμογή VPN στο Android TV, όλη η τηλεόραση περνά από τον server στην Ιταλία· το κινητό βγαίνει από το router, στην Ελλάδα"),
                  ("Το VPN στο router",
                   "Όλο το σπίτι περνά από την Ιταλία, ακόμη και μια τηλεόραση Samsung ή LG χωρίς εφαρμογή VPN.",
                   "Με το VPN στο router, όλες οι συσκευές του σπιτιού περνούν από τον server στην Ιταλία")]),
    "ar": dict(home="في منزلك · السعودية", net="الإنترنت", box="الراوتر", router="الراوتر", srv="خادم VPN", vpn="إيطاليا",
               browser="المتصفح", ext="+ إضافة VPN", others="تطبيقات أخرى", atv="Android TV", app="+ تطبيق VPN",
               phone="الهاتف", computer="الكمبيوتر", samsung="تلفزيون Samsung / LG", plus="+ VPN",
               r1=("المتصفح: إيطاليا", "الباقي: السعودية"), r2=("التلفزيون: إيطاليا", "الهاتف: السعودية"),
               r3=("المنزل كله:", "إيطاليا"),
               legend="الخط الأخضر العريض: ما يمرّ عبر الـVPN. الخط الرمادي المنقّط: الاتصال العادي.",
               d=[("إضافة في المتصفح",
                   "هذا المتصفح وحده يمرّ عبر إيطاليا. باقي الكمبيوتر والأجهزة الأخرى تبقى في السعودية.",
                   "مع إضافة VPN، يمرّ المتصفح وحده عبر الخادم في إيطاليا؛ والباقي يخرج عبر الراوتر، في السعودية"),
                  ("تطبيق الـVPN على الجهاز",
                   "التلفزيون كله يمرّ عبر إيطاليا، بما فيه التطبيقات. الهاتف، بلا VPN، يبقى في السعودية.",
                   "مع تطبيق الـVPN على Android TV، يمرّ التلفزيون كله عبر الخادم في إيطاليا؛ والهاتف يخرج عبر الراوتر، في السعودية"),
                  ("الـVPN على الراوتر",
                   "المنزل كله يمرّ عبر إيطاليا، حتى تلفزيون Samsung أو LG الذي ليس فيه تطبيق VPN.",
                   "مع الـVPN على الراوتر، تمرّ كل أجهزة المنزل عبر الخادم في إيطاليا")]),
    "ja": dict(home="自宅 · 日本", net="インターネット", box="ルーター", router="ルーター", srv="VPNサーバー", vpn="イタリア",
               browser="ブラウザ", ext="+ VPN拡張機能", others="ほかのアプリ", atv="Android TV", app="+ VPNアプリ",
               phone="スマホ", computer="パソコン", samsung="Samsung / LGテレビ", plus="+ VPN",
               r1=("ブラウザ：イタリア", "それ以外：日本"), r2=("テレビ：イタリア", "スマホ：日本"),
               r3=("家全体：", "イタリア"),
               legend="太い緑の線：VPNを通るもの。灰色の点線：ふつうの接続。",
               d=[("ブラウザの拡張機能",
                   "イタリアを通るのはこのブラウザだけ。パソコンのほかの部分や、ほかの機器は日本のままです。",
                   "VPN拡張機能では、ブラウザだけがイタリアのサーバーを通り、それ以外はルーターから日本として出ます"),
                  ("機器に入れたVPNアプリ",
                   "アプリも含めてテレビ全体がイタリアを通ります。VPNのないスマホは日本のままです。",
                   "Android TVにVPNアプリを入れると、テレビ全体がイタリアのサーバーを通り、スマホはルーターから日本として出ます"),
                  ("ルーターのVPN",
                   "VPNアプリのないSamsungやLGのテレビも含めて、家全体がイタリアを通ります。",
                   "ルーターにVPNを入れると、家のすべての機器がイタリアのサーバーを通ります")]),
    "th": dict(home="ที่บ้าน · ไทย", net="อินเทอร์เน็ต", box="เราเตอร์", router="เราเตอร์", srv="เซิร์ฟเวอร์ VPN", vpn="อิตาลี",
               browser="เบราว์เซอร์", ext="+ ส่วนขยาย VPN", others="แอปอื่น", atv="Android TV", app="+ แอป VPN",
               phone="โทรศัพท์", computer="คอมพิวเตอร์", samsung="ทีวี Samsung / LG", plus="+ VPN",
               r1=("เบราว์เซอร์: อิตาลี", "ที่เหลือ: ไทย"), r2=("ทีวี: อิตาลี", "โทรศัพท์: ไทย"),
               r3=("ทั้งบ้าน:", "อิตาลี"),
               legend="เส้นเขียวหนา: สิ่งที่ผ่าน VPN เส้นประสีเทา: การเชื่อมต่อปกติ",
               d=[("ส่วนขยายในเบราว์เซอร์",
                   "มีแค่เบราว์เซอร์นี้ที่ผ่านอิตาลี ส่วนอื่นของคอมพิวเตอร์และอุปกรณ์อื่นยังอยู่ในไทย",
                   "เมื่อใช้ส่วนขยาย VPN มีแค่เบราว์เซอร์ที่ผ่านเซิร์ฟเวอร์ในอิตาลี ที่เหลือออกทางเราเตอร์ในไทย"),
                  ("แอป VPN บนอุปกรณ์",
                   "ทีวีทั้งเครื่องผ่านอิตาลี รวมทั้งแอป โทรศัพท์ที่ไม่มี VPN ยังอยู่ในไทย",
                   "เมื่อติดตั้งแอป VPN บน Android TV ทีวีทั้งเครื่องผ่านเซิร์ฟเวอร์ในอิตาลี โทรศัพท์ออกทางเราเตอร์ในไทย"),
                  ("VPN บนเราเตอร์",
                   "ทั้งบ้านผ่านอิตาลี แม้แต่ทีวี Samsung หรือ LG ที่ไม่มีแอป VPN",
                   "เมื่อใช้ VPN บนเราเตอร์ ทุกอุปกรณ์ในบ้านผ่านเซิร์ฟเวอร์ในอิตาลี")]),
    "vi": dict(home="Ở nhà · Việt Nam", net="Internet", box="Modem", router="Router", srv="Máy chủ VPN", vpn="Ý",
               browser="Trình duyệt", ext="+ tiện ích VPN", others="Ứng dụng khác", atv="Android TV", app="+ ứng dụng VPN",
               phone="Điện thoại", computer="Máy tính", samsung="TV Samsung / LG", plus="+ VPN",
               r1=("trình duyệt: Ý", "phần còn lại: Việt Nam"), r2=("TV: Ý", "điện thoại: Việt Nam"),
               r3=("cả nhà:", "Ý"),
               legend="Đường xanh đậm: những gì đi qua VPN. Đường chấm xám: kết nối bình thường.",
               d=[("Tiện ích trong trình duyệt",
                   "Chỉ trình duyệt này đi qua Ý. Phần còn lại của máy tính và các thiết bị khác vẫn ở Việt Nam.",
                   "Với tiện ích VPN, chỉ trình duyệt đi qua máy chủ ở Ý; phần còn lại đi ra qua modem, ở Việt Nam"),
                  ("Ứng dụng VPN trên thiết bị",
                   "Cả TV đi qua Ý, kể cả các ứng dụng. Điện thoại không có VPN vẫn ở Việt Nam.",
                   "Với ứng dụng VPN trên Android TV, cả TV đi qua máy chủ ở Ý; điện thoại đi ra qua modem, ở Việt Nam"),
                  ("VPN trên router",
                   "Cả nhà đi qua Ý, kể cả TV Samsung hoặc LG không có ứng dụng VPN.",
                   "Với VPN trên router, mọi thiết bị trong nhà đi qua máy chủ ở Ý")]),
}

GREEN, GREY, MUTED, PANEL, PANEL_ON, LINE, FRAME = "#C6F135", "#7E8C84", "#A7B3AC", "#15221B", "#1B2A21", "#3A4D42", "#0E1A14"
import vpn_zh_hant as _zh  # noqa: E402

L["zh-Hant"] = _zh.SCHEMA
WIDE_SCRIPT = {"ja", "th", "ar", "zh-Hant"}  # no capitals, no letter spacing


def _w(text, fs, lang):
    """A rough width of text at font size fs, enough to shrink a label that would overflow its box."""
    k = 1.0 if lang in ("ja", "zh-Hant") else 0.62 if lang in ("th", "ar") else 0.56
    return len(text) * fs * k


class _Svg:
    def __init__(self, width, rtl, lang, uid):
        self.W, self.rtl, self.lang, self.uid, self.parts = width, rtl, lang, uid, []

    def x(self, x):
        return self.W - x if self.rtl else x

    def rect(self, x, y, w, h, on=False, r=14, fill=None, stroke=None):
        self.parts.append(f'<rect x="{self.x(x + w) if self.rtl else x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
                          f'fill="{fill or (PANEL_ON if on else PANEL)}" stroke="{stroke or (GREEN if on else LINE)}" stroke-width="2"/>')

    def text(self, x, y, s, fs, color="#fff", weight=600, anchor="middle", fit=None, spacing=False):
        if fit:  # shrink to fit a box's width, never under 14
            fs = max(14, min(fs, fs * (fit - 18) / max(_w(s, fs, self.lang), 1)))
        # Right to left, the page's direction already turns « start » to the right end: the anchor stays.
        ls = ' letter-spacing="1"' if spacing and self.lang not in WIDE_SCRIPT else ""
        self.parts.append(f'<text x="{self.x(x):.0f}" y="{y}" text-anchor="{anchor}" font-size="{fs:.1f}" '
                          f'font-weight="{weight}" fill="{color}"{ls}>{escape(s)}</text>')

    def box(self, x, y, w, h, label, sub=None, on=False, fs=19, sub_fs=15):
        self.rect(x, y, w, h, on)
        cy = y + h / 2
        if sub:
            self.text(x + w / 2, f"{cy - 4:.0f}", label, fs, fit=w)
            self.text(x + w / 2, f"{cy + 20:.0f}", sub, sub_fs, color=GREEN, weight=400, fit=w)
        else:
            self.text(x + w / 2, f"{cy + 7:.0f}", label, fs, fit=w)

    def line(self, points, vpn):
        d = "M" + " L".join(f"{self.x(x):.0f} {y:.0f}" for x, y in points)
        if vpn:
            self.parts.append(f'<path d="{d}" fill="none" stroke="{GREEN}" stroke-width="6" stroke-linecap="round" '
                              f'stroke-linejoin="round" marker-end="url(#v{self.uid})"/>')
        else:
            self.parts.append(f'<path d="{d}" fill="none" stroke="{GREY}" stroke-width="2.5" stroke-dasharray="7 7" '
                              f'stroke-linejoin="round" marker-end="url(#g{self.uid})"/>')

    def svg(self, height, label, cls):
        defs = (f'<defs><marker id="v{self.uid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" '
                f'orient="auto"><path d="M0 0L10 5L0 10z" fill="{GREEN}"/></marker><marker id="g{self.uid}" viewBox="0 0 10 10" '
                f'refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="{GREY}"/></marker></defs>')
        return (f'<svg class="{cls}" role="img" aria-label="{escape(label)}" viewBox="0 0 {self.W} {height}" '
                f'width="{self.W}" height="{height}">{defs}{"".join(self.parts)}</svg>')


def _devices(t, n):
    """The devices of diagram n: (label, sub, through the VPN)."""
    return [[(t["browser"], t["ext"], True), (t["others"], None, False)],
            [(t["atv"], t["app"], True), (t["phone"], None, False)],
            [(t["samsung"], None, True), (t["phone"], None, True), (t["computer"], None, True)]][n]


def _upper(s, lang):
    """Capitals as the language writes them: Turkish i is İ."""
    return (s.replace("i", "İ") if lang == "tr" else s).upper()


def _home(t, lang):
    return t["home"] if lang in WIDE_SCRIPT or lang == "el" else _upper(t["home"], lang)


def wide(lang, n, rtl):
    """UX's drawing, 1080 × 330."""
    t = L[lang]
    s = _Svg(1080, rtl, lang, f"w{n}{lang}")
    s.rect(10, 20, 540, 300, r=22, fill=FRAME, stroke="#24352B")
    s.text(34, 52, _home(t, lang), 17, color=MUTED, anchor="start", spacing=True)
    s.text(790, 52, t["net"] if lang in WIDE_SCRIPT or lang == "el" else _upper(t["net"], lang), 17, color=MUTED, spacing=True)
    router = n == 2
    s.box(400, 140, 130, 90, t["router"] if router else t["box"], t["plus"] if router else None, on=router, fs=21, sub_fs=17)
    s.box(600, 70, 190, 84, t["srv"], t["vpn"], on=True, fs=21, sub_fs=17)
    s.box(860, 150, 190, 90, "YouTube", fs=21)
    devs = _devices(t, n)
    if len(devs) == 2:
        for (label, sub, vpn), y in zip(devs, (80, 205)):
            s.box(40, y, 250, 70, label, sub, on=bool(sub), fs=21, sub_fs=17)
        s.line([(290, 115), (345, 115), (345, 170), (394, 170)], True)
        s.line([(290, 240), (345, 240), (345, 200), (394, 200)], False)
        s.line([(530, 210), (854, 210)], False)
    else:
        for (label, sub, vpn), y, ey in zip(devs, (70, 155, 240), (160, 185, 210)):
            s.box(40, y, 250, 70, label, fs=21)
            s.line([(290, y + 35), (345, y + 35), (345, ey), (394, ey)], True)
    s.line([(530, 165), (565, 165), (565, 112), (594, 112)], True)
    s.line([(790, 112), (825, 112), (825, 180), (854, 180)], True)
    (a, b) = t[f"r{n + 1}"]
    s.text(955, 274, a, 17, color=GREEN)
    s.text(955, 300, b, 17, color=GREEN if n == 2 else MUTED)
    return s.svg(330, t["d"][n][2], "sch-wide")


def tall(lang, n, rtl):
    """For a phone: the home on top (devices on the left, the box on the right), then the VPN server and YouTube."""
    t = L[lang]
    s = _Svg(360, rtl, lang, f"t{n}{lang}")
    devs = _devices(t, n)
    dh, gap, top = 58, 12, 52
    block = len(devs) * dh + (len(devs) - 1) * gap
    frame_h = top + block + 16 - 8
    s.rect(6, 8, 348, frame_h, r=18, fill=FRAME, stroke="#24352B")
    s.text(20, 34, _home(t, lang), 14, color=MUTED, anchor="start", spacing=True)
    bh = 84
    by = top + block / 2 - bh / 2
    router = n == 2
    s.box(244, by, 100, bh, t["router"] if router else t["box"], t["plus"] if router else None, on=router, fs=16, sub_fs=14)
    entries = [by + bh / 2 + (i - (len(devs) - 1) / 2) * 20 for i in range(len(devs))]
    for i, ((label, sub, vpn), ey) in enumerate(zip(devs, entries)):
        y = top + i * (dh + gap)
        s.box(18, y, 184, dh, label, sub, on=bool(sub), fs=17, sub_fs=14)
        s.line([(202, y + dh / 2), (220, y + dh / 2), (220, ey), (238, ey)], vpn)
    f = 8 + frame_h
    s.text(18, f + 30, t["net"] if lang in WIDE_SCRIPT or lang == "el" else _upper(t["net"], lang), 14, color=MUTED, anchor="start", spacing=True)
    vy, yy, h = f + 44, f + 150, 64
    s.box(18, vy, 196, h, t["srv"], t["vpn"], on=True, fs=17, sub_fs=14)
    s.box(18, yy, 196, h, "YouTube", fs=17)
    s.line([(270, by + bh), (270, vy + h / 2), (220, vy + h / 2)], True)
    if n < 2:
        s.line([(318, by + bh), (318, yy + h / 2), (220, yy + h / 2)], False)
    s.line([(116, vy + h), (116, yy - 6)], True)
    (a, b) = t[f"r{n + 1}"]
    s.text(180, yy + h + 30, a, 15, color=GREEN)
    s.text(180, yy + h + 54, b, 15, color=GREEN if n == 2 else MUTED)
    return s.svg(int(yy + h + 66), t["d"][n][2], "sch-tall")


def figures(lang, rtl):
    """The three diagrams with their titles and captions, and the legend before them."""
    t = L[lang]
    out = [f'<p class="small sch-legend">{escape(t["legend"])}</p>']
    for n, (title, caption, _) in enumerate(t["d"]):
        out.append(f'<figure class="sch"><h3>{n + 1} · {escape(title)}</h3>{wide(lang, n, rtl)}{tall(lang, n, rtl)}'
                   f'<figcaption>{escape(caption)}</figcaption></figure>')
    return "\n".join(out)


CSS = """
  /* The diagrams of /vpn/technique/: wide on a computer, tall on a phone (the words stay at 14 px or more). */
  .doc > figure.sch { max-width: 64rem; margin: 1.6rem 0 2rem; }
  .sch h3 { font-size: 1.5rem; margin: 0 0 .6rem; }
  .sch svg { display: block; width: 100%; height: auto; font-family: inherit; }
  .sch .sch-tall { display: none; max-width: 24rem; }
  .sch figcaption { color: var(--muted); margin-top: .6rem; max-width: 46rem; }
  .sch-legend { margin-top: 1.4rem; }
  @media (max-width: 60rem) {
    .sch .sch-wide { display: none; }
    .sch .sch-tall { display: block; }
  }
"""
