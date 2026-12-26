"""The home's texts added with 0.26 (UX's mock-up ux/maquettes/mise-a-jour-site-github, the user 20 Dec 2026: « oui pour
l'accueil et pour github »): the top sentence, which names the sports and says « plus de 40 compétitions » ({n}: the
crawler's count rounded down to the ten, build.tens; the user, 20 Dec 2026: « oui, mettons aussi 40+ sur le site »), and the section « Chaque match a sa page », which replaced « Aussi sur
téléphone » and « La version web, sans rien installer ». {langs} is the number of the site's languages.
LEAD replaces build.T's lead. MP: title, text, three captions (a cup, a game, a fight), the button. Explorer is
named as the bar names it (sitebar.T)."""

LEAD = {
    "fr": "Plus besoin de chercher chaîne par chaîne. Ralenti rassemble les résumés que les ligues et les diffuseurs publient sur YouTube : football, basket, rugby et MMA, plus de {n} compétitions. Gratuit, sans pub, sans compte.",
    "en": "No more searching channel by channel. Ralenti gathers the highlights that leagues and broadcasters post on YouTube: football, basketball, rugby and MMA, {n}+ competitions. Free, no ads, no account.",
    "de": "Nie mehr Kanal für Kanal suchen. Ralenti sammelt die Highlights, die Ligen und Sender auf YouTube veröffentlichen: Fußball, Basketball, Rugby und MMA, über {n} Wettbewerbe. Kostenlos, ohne Werbung, ohne Konto.",
    "es": "Se acabó buscar canal por canal. Ralenti reúne los resúmenes que las ligas y las cadenas publican en YouTube: fútbol, baloncesto, rugby y MMA, más de {n} competiciones. Gratis, sin anuncios, sin cuenta.",
    "it": "Basta cercare canale per canale. Ralenti raccoglie gli highlights che leghe ed emittenti pubblicano su YouTube: calcio, basket, rugby e MMA, oltre {n} competizioni. Gratis, senza pubblicità, senza account.",
    "pt": "Acabou procurar canal a canal. O Ralenti reúne os resumos que as ligas e as televisões publicam no YouTube: futebol, basquetebol, râguebi e MMA, mais de {n} competições. Grátis, sem publicidade, sem conta.",
    "pt-BR": "Chega de procurar canal por canal. O Ralenti reúne os melhores momentos que as ligas e os canais publicam no YouTube: futebol, basquete, rúgbi e MMA, mais de {n} competições. Grátis, sem anúncios, sem conta.",
    "th": "ไม่ต้องไล่หาทีละช่องอีกต่อไป Ralenti รวบรวมไฮไลท์ที่ลีกและผู้ถ่ายทอดสดลงไว้บน YouTube ทั้งฟุตบอล บาสเกตบอล รักบี้ และ MMA รวมกว่า {n} รายการ ฟรี ไม่มีโฆษณา ไม่ต้องสมัครบัญชี",
    "vi": "Không còn phải tìm từng kênh một. Ralenti tập hợp video highlights mà các giải đấu và đài truyền hình đăng trên YouTube: bóng đá, bóng rổ, bóng bầu dục và MMA, hơn {n} giải đấu. Miễn phí, không quảng cáo, không cần tài khoản.",
    "nl": "Nooit meer kanaal voor kanaal zoeken. Ralenti verzamelt de samenvattingen die competities en zenders op YouTube zetten: voetbal, basketbal, rugby en MMA, meer dan {n} competities. Gratis, zonder reclame, zonder account.",
    "tr": "Artık kanal kanal aramak yok. Ralenti, liglerin ve yayıncıların YouTube’a yüklediği özetleri bir araya getirir: futbol, basketbol, ragbi ve MMA, {n}+ turnuva. Ücretsiz, reklamsız, hesapsız.",
    "el": "Τέλος το ψάξιμο κανάλι με κανάλι. Το Ralenti συγκεντρώνει τα στιγμιότυπα που ανεβάζουν στο YouTube οι λίγκες και οι σταθμοί: ποδόσφαιρο, μπάσκετ, ράγκμπι και MMA, πάνω από {n} διοργανώσεις. Δωρεάν, χωρίς διαφημίσεις, χωρίς λογαριασμό.",
    "ar": "لا مزيد من البحث قناةً قناة. يجمع Ralenti الملخصات التي تنشرها الدوريات والقنوات على YouTube: كرة القدم وكرة السلة والرغبي وMMA، أكثر من {n} مسابقة. مجاني، بلا إعلانات، بلا حساب.",
    "id": "Tak perlu lagi mencari dari channel ke channel. Ralenti mengumpulkan cuplikan yang diunggah liga dan stasiun TV ke YouTube: sepak bola, basket, rugbi, dan MMA, lebih dari {n} kompetisi. Gratis, tanpa iklan, tanpa akun.",
    "zh-Hant": "不必再一個頻道一個頻道地找。Ralenti 彙整各聯賽與轉播單位在 YouTube 上發布的精華：足球、籃球、橄欖球和 MMA，超過 {n} 項賽事。免費、無廣告、免註冊。",
    "ja": "もうチャンネルをひとつずつ探す必要はありません。Ralentiは、リーグや放送局がYouTubeに公開するハイライトをまとめます。サッカー、バスケットボール、ラグビー、MMAの{n}以上の大会。無料、広告なし、アカウント不要。",
}

MP = {
    "fr": ("Chaque match a sa page", "Dans Explorer, chaque match a sa page : toutes ses versions, leur durée, leur langue et les pays où elles passent. Les coupes ont leur tableau, les soirées de MMA leur carte. En {langs} langues.",
           "Une coupe, tour par tour.", "Un match et toutes ses versions.", "Un combat et sa soirée.", "Ouvrir Explorer"),
    "en": ("Every game has its page", "In Explore, every game has its page: all its versions, their length, their language and the countries where they play. Cups have their bracket, MMA events their card. In {langs} languages.",
           "A cup, round by round.", "A game and all its versions.", "A fight and its event.", "Open Explore"),
    "de": ("Jedes Spiel hat seine Seite", "In Entdecken hat jedes Spiel seine Seite: alle Versionen, ihre Länge, ihre Sprache und die Länder, in denen sie laufen. Pokale haben ihren Turnierbaum, MMA-Abende ihre Fight Card. In {langs} Sprachen.",
           "Ein Pokal, Runde für Runde.", "Ein Spiel und alle seine Versionen.", "Ein Kampf und sein Abend.", "Entdecken öffnen"),
    "es": ("Cada partido tiene su página", "En Explorar, cada partido tiene su página: todas sus versiones, su duración, su idioma y los países donde se ven. Las copas tienen su cuadro, las veladas de MMA su cartelera. En {langs} idiomas.",
           "Una copa, ronda a ronda.", "Un partido y todas sus versiones.", "Un combate y su velada.", "Abrir Explorar"),
    "it": ("Ogni partita ha la sua pagina", "In Esplora ogni partita ha la sua pagina: tutte le versioni, la durata, la lingua e i paesi in cui si vedono. Le coppe hanno il loro tabellone, le serate di MMA la loro card. In {langs} lingue.",
           "Una coppa, turno per turno.", "Una partita e tutte le sue versioni.", "Un incontro e la sua serata.", "Apri Esplora"),
    "pt": ("Cada jogo tem a sua página", "Em Explorar, cada jogo tem a sua página: todas as versões, a duração, a língua e os países onde passam. As taças têm o seu quadro, os eventos de MMA o seu cartaz. Em {langs} línguas.",
           "Uma taça, ronda a ronda.", "Um jogo e todas as suas versões.", "Um combate e o seu evento.", "Abrir Explorar"),
    "pt-BR": ("Cada jogo tem sua página", "Em Explorar, cada jogo tem sua página: todas as versões, a duração, o idioma e os países onde passam. As copas têm seu chaveamento, os eventos de MMA seu card. Em {langs} idiomas.",
              "Uma copa, fase por fase.", "Um jogo e todas as suas versões.", "Uma luta e seu evento.", "Abrir Explorar"),
    "th": ("ทุกแมตช์มีหน้าของตัวเอง", "ใน “สำรวจ” ทุกแมตช์มีหน้าของตัวเอง: ทุกเวอร์ชัน ความยาว ภาษา และประเทศที่ดูได้ ฟุตบอลถ้วยมีสายการแข่งขัน อีเวนต์ MMA มีรายการคู่ชก รองรับ {langs} ภาษา",
           "ฟุตบอลถ้วย ทีละรอบ", "หนึ่งแมตช์กับทุกเวอร์ชัน", "หนึ่งไฟต์กับอีเวนต์ของมัน", "เปิด “สำรวจ”"),
    "vi": ("Mỗi trận có trang riêng", "Trong Khám phá, mỗi trận có trang riêng: mọi phiên bản, thời lượng, ngôn ngữ và các nước xem được. Các cúp có sơ đồ thi đấu, các sự kiện MMA có danh sách trận. Bằng {langs} ngôn ngữ.",
           "Một cúp, từng vòng một.", "Một trận và mọi phiên bản.", "Một trận MMA và sự kiện của nó.", "Mở Khám phá"),
    "nl": ("Elke wedstrijd heeft zijn pagina", "In Ontdekken heeft elke wedstrijd zijn pagina: alle versies, hun lengte, hun taal en de landen waar ze te zien zijn. Bekers hebben hun schema, MMA-gala’s hun fight card. In {langs} talen.",
           "Een beker, ronde na ronde.", "Een wedstrijd en al zijn versies.", "Een gevecht en zijn gala.", "Ontdekken openen"),
    "tr": ("Her maçın kendi sayfası var", "Keşfet’te her maçın kendi sayfası var: tüm sürümleri, süreleri, dilleri ve izlenebildikleri ülkeler. Kupaların eşleşme tablosu, MMA gecelerinin dövüş kartı var. {langs} dilde.",
           "Bir kupa, tur tur.", "Bir maç ve tüm sürümleri.", "Bir dövüş ve gecesi.", "Keşfet’i aç"),
    "el": ("Κάθε αγώνας έχει τη σελίδα του", "Στο «Εξερεύνησε», κάθε αγώνας έχει τη σελίδα του: όλες οι εκδοχές, η διάρκεια, η γλώσσα και οι χώρες όπου παίζουν. Τα κύπελλα έχουν το ταμπλό τους, οι βραδιές MMA την κάρτα τους. Σε {langs} γλώσσες.",
           "Ένα κύπελλο, γύρο προς γύρο.", "Ένας αγώνας και όλες οι εκδοχές του.", "Μια μάχη και η βραδιά της.", "Άνοιξε το «Εξερεύνησε»"),
    "ar": ("لكل مباراة صفحتها", "في «استكشف»، لكل مباراة صفحتها: كل نسخها ومدتها ولغتها والبلدان التي تُعرض فيها. للكؤوس جدولها، ولأمسيات MMA بطاقة نزالاتها. بـ{langs} لغة.",
           "كأس، دورًا بدور.", "مباراة وكل نسخها.", "نزال وأمسيته.", "افتح «استكشف»"),
    "id": ("Setiap pertandingan punya halamannya", "Di Jelajahi, setiap pertandingan punya halamannya sendiri: semua versinya, durasinya, bahasanya, dan negara tempat versi itu bisa ditonton. Piala punya bagannya, acara MMA punya kartu pertarungannya. Dalam {langs} bahasa.",
           "Sebuah piala, babak demi babak.", "Satu pertandingan dan semua versinya.", "Satu pertarungan dan acaranya.", "Buka Jelajahi"),
    "zh-Hant": ("每場比賽都有專頁", "在「探索」中，每場比賽都有專屬頁面：所有版本、長度、語言，以及看得到的國家。盃賽有對戰表，MMA 賽事有對戰卡。支援 {langs} 種語言。", "一項盃賽，一輪一輪看。", "一場比賽和它的所有版本。", "一場對戰和它的賽事。", "開啟「探索」"),
    "ja": ("すべての試合に専用ページ", "「さがす」では、すべての試合に専用ページがあります。全バージョン、その長さ、言語、視聴できる国がわかります。カップ戦にはトーナメント表、MMAの大会には対戦カード。{langs}言語に対応。",
           "カップ戦をラウンドごとに。", "ひとつの試合と、その全バージョン。", "ひとつの試合と、その大会。", "「さがす」を開く"),
}
