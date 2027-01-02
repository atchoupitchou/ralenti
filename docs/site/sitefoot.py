"""The foot of every page of ralenti.app (the user, 20 Dec 2026: « oui pour les quatre colonnes et le même pied de
page partout »; UX's mock-up ux/maquettes/pied-de-page): the name and the promise; four columns, Regarder, Explorer,
Ralenti, Participer; then, small, the independence sentence, the legal pages, the data's sources, the licences and
the public version. Two columns on a phone.

One source for the install site (build.py, vpn.py, legal.py) and the match pages (matches.py, android), as the bar:

    html, css = site_foot(lang, up)                  # up leads from the page to the site's root
    html, css = site_foot(lang, up, suggest=False)   # a page without the translation form (suggest.py)

« Proposer une traduction » calls window.sgOpen(), the form of suggest.py: the page must carry it (link=False on a
French page), or pass suggest=False. A link per sport and « Chercher un club » lead to Explorer's anchors (SPORTS);
no page lists every club, so no link pretends to.
"""
from html import escape

import blog_texts
import news_texts
import sitebar
import suggest as suggest_form
from sitebar import _mirror

ISSUES = "https://github.com/atchoupitchou/ralenti/issues"
CODE = "https://github.com/atchoupitchou/ralenti"
SOURCES, LICENCES = "sources/", "licences/"  # the two pages' folders, under each language's home

# promise, « Participer », in the browser, on my phone, every competition, what's new, a question or a bug,
# the independence sentence, the data's sources, licences, version, the nav's name
T = {
    "fr": ("Tous les résumés de tes matchs, au même endroit. Gratuit, sans pub, sans compte.", "Participer", "Dans le navigateur", "Sur mon téléphone",
           "Toutes les compétitions", "Nouveautés", "Une question, un bug ?",
           "Ralenti rassemble les vidéos que les ligues et les diffuseurs publient sur YouTube ; il n’en héberge aucune. Aucun lien avec une ligue, un club, un diffuseur ou YouTube.",
           "Sources des données", "Licences", "version {v}", "Pied de page"),
    "en": ("All your matches’ highlights, in one place. Free, no ads, no account.", "Take part", "In the browser", "On my phone",
           "All competitions", "What’s new", "A question, a bug?",
           "Ralenti gathers the videos that leagues and broadcasters post on YouTube; it hosts none of them. No tie to any league, club, broadcaster or YouTube.",
           "Data sources", "Licences", "version {v}", "Footer"),
    "de": ("Alle Highlights deiner Spiele an einem Ort. Kostenlos, ohne Werbung, ohne Konto.", "Mitmachen", "Im Browser", "Auf meinem Handy",
           "Alle Wettbewerbe", "Neuigkeiten", "Eine Frage, ein Fehler?",
           "Ralenti sammelt die Videos, die Ligen und Sender auf YouTube veröffentlichen; es speichert keines davon. Keine Verbindung zu einer Liga, einem Klub, einem Sender oder YouTube.",
           "Datenquellen", "Lizenzen", "Version {v}", "Fußzeile"),
    "es": ("Todos los resúmenes de tus partidos, en un solo lugar. Gratis, sin anuncios, sin cuenta.", "Participar", "En el navegador", "En mi móvil",
           "Todas las competiciones", "Novedades", "¿Una pregunta, un fallo?",
           "Ralenti reúne los vídeos que las ligas y las cadenas publican en YouTube; no aloja ninguno. Sin relación con ninguna liga, club, cadena ni con YouTube.",
           "Fuentes de los datos", "Licencias", "versión {v}", "Pie de página"),
    "it": ("Tutti gli highlights delle tue partite, in un unico posto. Gratis, senza pubblicità, senza account.", "Partecipa", "Nel browser", "Sul mio telefono",
           "Tutte le competizioni", "Novità", "Una domanda, un bug?",
           "Ralenti raccoglie i video che leghe ed emittenti pubblicano su YouTube; non ne ospita nessuno. Nessun legame con leghe, club, emittenti o YouTube.",
           "Fonti dei dati", "Licenze", "versione {v}", "Piè di pagina"),
    "pt": ("Todos os resumos dos teus jogos, no mesmo sítio. Grátis, sem anúncios, sem conta.", "Participar", "No navegador", "No meu telemóvel",
           "Todas as competições", "Novidades", "Uma pergunta, um erro?",
           "O Ralenti reúne os vídeos que as ligas e os canais publicam no YouTube; não aloja nenhum. Sem ligação a nenhuma liga, clube, canal ou ao YouTube.",
           "Fontes dos dados", "Licenças", "versão {v}", "Rodapé"),
    "pt-BR": ("Todos os melhores momentos dos seus jogos, em um só lugar. Grátis, sem anúncios, sem conta.", "Participar", "No navegador", "No meu celular",
              "Todas as competições", "Novidades", "Uma dúvida, um erro?",
              "O Ralenti reúne os vídeos que as ligas e os canais publicam no YouTube; não hospeda nenhum. Sem vínculo com nenhuma liga, clube, canal ou com o YouTube.",
              "Fontes dos dados", "Licenças", "versão {v}", "Rodapé"),
    "nl": ("Alle samenvattingen van jouw wedstrijden, op één plek. Gratis, zonder reclame, zonder account.", "Meedoen", "In de browser", "Op mijn telefoon",
           "Alle competities", "Wat is er nieuw", "Een vraag, een fout?",
           "Ralenti verzamelt de video’s die competities en zenders op YouTube zetten; het host er geen enkele. Geen band met een competitie, club, zender of YouTube.",
           "Gegevensbronnen", "Licenties", "versie {v}", "Voettekst"),
    "tr": ("Maçlarının bütün özetleri tek yerde. Ücretsiz, reklamsız, hesapsız.", "Katıl", "Tarayıcıda", "Telefonumda",
           "Bütün turnuvalar", "Yenilikler", "Bir soru, bir hata mı?",
           "Ralenti, liglerin ve yayıncıların YouTube’a yüklediği videoları bir araya getirir; hiçbirini barındırmaz. Hiçbir lig, kulüp, yayıncı veya YouTube ile bağı yoktur.",
           "Veri kaynakları", "Lisanslar", "sürüm {v}", "Alt bilgi"),
    "el": ("Όλα τα στιγμιότυπα των αγώνων σου, σε ένα μέρος. Δωρεάν, χωρίς διαφημίσεις, χωρίς λογαριασμό.", "Συμμετοχή", "Στον browser", "Στο κινητό μου",
           "Όλες οι διοργανώσεις", "Τι νέο υπάρχει", "Μια ερώτηση, ένα σφάλμα;",
           "Το Ralenti συγκεντρώνει τα βίντεο που ανεβάζουν στο YouTube οι λίγκες και οι σταθμοί· δεν φιλοξενεί κανένα. Καμία σχέση με λίγκα, ομάδα, σταθμό ή το YouTube.",
           "Πηγές δεδομένων", "Άδειες", "έκδοση {v}", "Υποσέλιδο"),
    "ja": ("あなたの試合のハイライトを、ひとつの場所に。無料、広告なし、アカウント不要。", "参加する", "ブラウザで", "スマートフォンで",
           "すべての大会", "新着情報", "質問や不具合は？",
           "Ralentiは、リーグや放送局がYouTubeに公開した動画をまとめます。動画そのものは一切保存しません。リーグ、クラブ、放送局、YouTubeとは関係ありません。",
           "データの提供元", "ライセンス", "バージョン {v}", "フッター"),
    "id": ("Semua cuplikan pertandinganmu, di satu tempat. Gratis, tanpa iklan, tanpa akun.", "Ikut serta", "Di browser", "Di ponsel saya",
           "Semua kompetisi", "Yang baru", "Ada pertanyaan atau bug?",
           "Ralenti mengumpulkan video yang diunggah liga dan stasiun TV ke YouTube; tidak satu pun disimpan di sini. Tidak terkait dengan liga, klub, stasiun TV mana pun, maupun YouTube.",
           "Sumber data", "Lisensi", "versi {v}", "Kaki halaman"),
    "zh-Hant": ("你關注的比賽精華，全都在這裡。免費、無廣告、免註冊。", "參與", "用瀏覽器看", "在我的手機上",
                "所有賽事", "最新消息", "有問題或發現錯誤？",
                "Ralenti 彙整各聯賽與轉播單位在 YouTube 上發布的影片，本身不存放任何影片。與任何聯賽、球隊、轉播單位或 YouTube 均無關聯。",
                "資料來源", "授權條款", "版本 {v}", "頁尾"),
    "th": ("ไฮไลต์ทุกนัดของคุณ รวมไว้ในที่เดียว ฟรี ไม่มีโฆษณา ไม่ต้องมีบัญชี", "มีส่วนร่วม", "ในเบราว์เซอร์", "บนโทรศัพท์ของฉัน",
           "ทุกรายการแข่งขัน", "มีอะไรใหม่", "มีคำถามหรือพบบั๊ก?",
           "Ralenti รวบรวมวิดีโอที่ลีกและผู้ถ่ายทอดสดลงไว้บน YouTube โดยไม่ได้เก็บวิดีโอใดไว้เอง ไม่มีความเกี่ยวข้องกับลีก สโมสร ผู้ถ่ายทอดสด หรือ YouTube",
           "แหล่งข้อมูล", "สัญญาอนุญาต", "เวอร์ชัน {v}", "ส่วนท้ายของหน้า"),
    "vi": ("Mọi bản tóm tắt các trận của bạn, ở cùng một nơi. Miễn phí, không quảng cáo, không cần tài khoản.", "Tham gia", "Trong trình duyệt", "Trên điện thoại của tôi",
           "Tất cả giải đấu", "Có gì mới", "Một câu hỏi, một lỗi?",
           "Ralenti tập hợp các video mà giải đấu và đài truyền hình đăng trên YouTube; không lưu trữ video nào. Không liên quan đến giải đấu, câu lạc bộ, đài truyền hình nào hay YouTube.",
           "Nguồn dữ liệu", "Giấy phép", "phiên bản {v}", "Chân trang"),
    "ar": ("كل ملخصات مبارياتك في مكان واحد. مجانًا، بلا إعلانات، بلا حساب.", "شارك", "في المتصفح", "على هاتفي",
           "كل المسابقات", "الجديد", "سؤال أو خلل؟",
           "يجمع Ralenti الفيديوهات التي تنشرها الدوريات والقنوات على YouTube؛ ولا يستضيف أيًّا منها. لا علاقة له بأي دوري أو نادٍ أو قناة أو بـYouTube.",
           "مصادر البيانات", "التراخيص", "الإصدار {v}", "تذييل الصفحة"),
}
# what plays in your country (the VPN guide's countries), about, legal notice, privacy, read the code, « Beta »
OLD = {
    "fr": ("Ce qu’on voit depuis ton pays", "À propos", "Mentions légales", "Confidentialité", "Lire le code sur GitHub", "Bêta"),
    "en": ("What plays in your country", "About", "Legal notice", "Privacy", "Read the code on GitHub", "Beta"),
    "de": ("Was in deinem Land läuft", "Über Ralenti", "Impressum", "Datenschutz", "Code auf GitHub lesen", "Beta"),
    "es": ("Lo que se ve desde tu país", "Acerca de", "Aviso legal", "Privacidad", "Leer el código en GitHub", "Beta"),
    "it": ("Cosa si vede dal tuo paese", "Chi siamo", "Note legali", "Privacy", "Leggi il codice su GitHub", "Beta"),
    "pt": ("O que se vê no teu país", "Sobre", "Informação legal", "Privacidade", "Ler o código no GitHub", "Beta"),
    "pt-BR": ("O que passa no seu país", "Sobre", "Aviso legal", "Privacidade", "Ler o código no GitHub", "Beta"),
    "nl": ("Wat er in jouw land speelt", "Over Ralenti", "Juridische informatie", "Privacy", "Lees de code op GitHub", "Beta"),
    "tr": ("Ülkende neler açılıyor", "Hakkında", "Yasal bilgiler", "Gizlilik", "Kodu GitHub’da oku", "Beta"),
    "el": ("Τι παίζει στη χώρα σου", "Σχετικά", "Νομικές πληροφορίες", "Απόρρητο", "Διάβασε τον κώδικα στο GitHub", "Beta"),
    "ja": ("あなたの国で見られるもの", "Ralentiについて", "運営者情報", "プライバシー", "GitHubでコードを読む", "Beta"),
    "id": ("Yang tersedia di negaramu", "Tentang", "Informasi hukum", "Privasi", "Baca kodenya di GitHub", "Beta"),
    "zh-Hant": ("你所在的國家看得到什麼", "關於 Ralenti", "法律資訊", "隱私權", "在 GitHub 上閱讀程式碼", "Beta"),
    "th": ("ดูอะไรได้บ้างในประเทศของคุณ", "เกี่ยวกับ", "ข้อมูลทางกฎหมาย", "ความเป็นส่วนตัว", "อ่านโค้ดบน GitHub", "Beta"),
    "vi": ("Xem được gì ở nước bạn", "Giới thiệu", "Thông tin pháp lý", "Quyền riêng tư", "Đọc mã nguồn trên GitHub", "Beta"),
    "ar": ("ما يعمل في بلدك", "حول", "معلومات قانونية", "الخصوصية", "اقرأ الشيفرة على GitHub", "Beta"),
}
# Explorer's anchors (android, online with 0.26: #football, #basket, #mma on each sport's first group, #chercher puts the
# cursor in the search field): football, basketball, MMA, « Chercher un club ». A sport enters here with its anchor.
SPORTS = {
    "fr": ("Football", "Basket", "MMA", "Chercher un club"), "en": ("Football", "Basketball", "MMA", "Find a club"),
    "de": ("Fußball", "Basketball", "MMA", "Einen Klub suchen"), "es": ("Fútbol", "Baloncesto", "MMA", "Buscar un club"),
    "it": ("Calcio", "Basket", "MMA", "Cerca un club"), "pt": ("Futebol", "Basquetebol", "MMA", "Procurar um clube"),
    "pt-BR": ("Futebol", "Basquete", "MMA", "Buscar um clube"), "nl": ("Voetbal", "Basketbal", "MMA", "Een club zoeken"),
    "tr": ("Futbol", "Basketbol", "MMA", "Kulüp ara"), "el": ("Ποδόσφαιρο", "Μπάσκετ", "MMA", "Βρες μια ομάδα"),
    "id": ("Sepak bola", "Basket", "MMA", "Cari klub"),
    "zh-Hant": ("足球", "籃球", "MMA", "搜尋球隊"),
    "ja": ("サッカー", "バスケットボール", "MMA", "クラブをさがす"), "th": ("ฟุตบอล", "บาสเกตบอล", "MMA", "ค้นหาสโมสร"),
    "vi": ("Bóng đá", "Bóng rổ", "MMA", "Tìm câu lạc bộ"), "ar": ("كرة القدم", "كرة السلة", "MMA", "ابحث عن نادٍ"),
}
assert set(T) == set(OLD) == set(SPORTS) == set(sitebar.T), "sitefoot: the same languages as the bar"


# Ralenti's own accounts elsewhere: the site's Organization record (build.py, « sameAs ») and, later, the foot's links
# (the user, 20 Dec 2026). One list for the site and the match pages; the Play Store page and others join when they exist.
THREADS = "https://www.threads.com/@ralenti.app"
SAME_AS = [THREADS, "https://github.com/atchoupitchou/ralenti"]
# The last line of « Participer », a plain link opened in a new tab (the user's choice A, 20 Dec 2026: « A tant qu'il
# n'y a qu'un compte. B quand je trouve des trucs à dire sur X » — B, round icons, comes with a second account).
FOLLOW = {
    "id": "Ikuti Ralenti di Threads",
    "zh-Hant": "在 Threads 上追蹤 Ralenti",
    "fr": "Suivre Ralenti sur Threads", "en": "Follow Ralenti on Threads", "de": "Ralenti auf Threads folgen",
    "es": "Seguir a Ralenti en Threads", "it": "Segui Ralenti su Threads", "pt": "Seguir o Ralenti no Threads",
    "pt-BR": "Seguir o Ralenti no Threads", "nl": "Volg Ralenti op Threads", "tr": "Ralenti’yi Threads’te takip et",
    "el": "Ακολούθησε το Ralenti στο Threads", "ja": "ThreadsでRalentiをフォロー", "th": "ติดตาม Ralenti บน Threads",
    "vi": "Theo dõi Ralenti trên Threads", "ar": "تابع Ralenti على Threads",
}


def site_foot(lang: str, up: str, suggest: bool = True, version: str | None = "live", blog: bool = False) -> tuple:
    """(html, css) of the foot for a page in lang; up leads from the page to the site's root. version: "live" (the
    public version read from version.json when the page opens, as the home does: changelog.json also holds versions
    still on the test channel), a version to print as it is, or None for no version. blog=True: the « Blog » line under
    « À propos », in the languages the blog exists in (blog_texts.LANGS); the install site's pages ask for it, the match
    pages do not yet (each of them would be written again: to group with another rewrite)."""
    promise, part, browser, phone, comps, news, ask, indep, sources, licences, ver, aria = T[lang]
    country, about, legal, privacy, code, beta = OLD[lang]
    explore, on_tv, watch, _, _, _, _, vpn = sitebar.T[lang]
    root = up + sitebar.home(lang)
    vroot = up + sitebar.home(sitebar.VPN_FROM.get(lang, lang))  # no VPN pages of its own: another language's
    match = up + (sitebar.home(lang) if lang in sitebar.MATCH_LANGS else "") + "match/"
    e = escape

    def col(title: str, links: list) -> str:
        return f'<div><h3>{e(title)}</h3>' + "".join(f'<a href="{e(h)}"{x}>{t}</a>' for h, t, x in links) + "</div>"
    cols = [
        col(watch, [(up + "web/", e(browser), ""), (root + "#installer", e(on_tv), ""), (root + "#i-phone", e(phone), ""),
                    (vroot + "vpn/pays/", e(country), "")]),
        col(explore, [(match, e(comps), "")] + [(match + a, e(n), "") for a, n in zip(("#football", "#basket", "#mma", "#chercher"), SPORTS[lang])]),
        col("Ralenti", [(root + "#nouveautes", f'{e(news)} <span class="ft-b">{e(beta)}</span>', ""),
                        (up + "nouveautes/", e(news_texts.UI[lang][4]), ""), (root + "a-propos/", e(about), "")]
            + ([(root + "blog/", e(blog_texts.UI[lang][0]), "")] if blog and lang in blog_texts.LANGS else [])
            + [(vroot + "vpn/", e(vpn), "")]),
        col(part, [(ISSUES, e(ask), "")]
            + ([("#", e(suggest_form.T[lang][1]), ' onclick="if(window.sgOpen){sgOpen();return false}"')] if suggest else [])
            + [(CODE, e(code), ""), (THREADS, e(FOLLOW.get(lang, FOLLOW["en"])), ' target="_blank" rel="noopener"')]),
    ]
    small = [f'<a href="{root}mentions-legales/">{e(legal)}</a>', f'<a href="{root}confidentialite/">{e(privacy)}</a>',
             f'<a href="{root}{SOURCES}">{e(sources)}</a>', f'<a href="{root}{LICENCES}">{e(licences)}</a>']
    if version == "live":
        shown = (f'<span class="ft-v" data-t="{e(ver)}" hidden></span><script>fetch("{up}version.json").then(function(r){{return r.ok?r.json():null}})'
                 '.then(function(v){var s=document.querySelector(".ft-v");if(v&&v.version&&s){s.textContent=" · "+s.getAttribute("data-t").replace("{v}",v.version);s.hidden=false}})'
                 '.catch(function(){})</script>')
    else:
        shown = " · " + e(ver.format(v=version)) if version else ""
    html = f"""<footer class="ft"><div class="wrap">
<div class="ft-top"><a class="ft-brand" href="{root or "./"}" lang="en" translate="no" dir="ltr">Ralenti</a><p>{e(promise)}</p></div>
<nav class="ft-cols" aria-label="{e(aria)}">
{chr(10).join(cols)}
</nav>
<div class="ft-bot"><span>{e(indep)}</span>
<span class="ft-legal">{" · ".join(small)}{shown}</span></div>
</div></footer>
"""
    return html, CSS + _mirror(CSS)


# Its own names and sizes, as the bar's: the same foot on pages whose styles differ (home, VPN, match pages).
CSS = """
footer.ft { border-top: 1px solid var(--line); margin-top: 0; padding: 2.6rem 0 calc(2.4rem + env(safe-area-inset-bottom)); color: var(--muted);
  font: 400 .95rem/1.5 Barlow, system-ui, sans-serif; text-align: start; }
/* Its own gutter and full width, whatever the page gives its .wrap (the release notes' page narrowed the foot to 46 rem and
   set it 20 px off; UX, 20 Dec 2026). */
footer.ft { --gutter: clamp(1.1rem, .6rem + 2.5vw, 2.5rem); }
footer.ft .wrap > * { max-width: none; }
footer.ft .wrap { max-width: 74rem; margin: 0 auto; box-sizing: border-box; padding-top: 0; padding-bottom: 0; padding-left: max(var(--gutter, 1.25rem), env(safe-area-inset-left)); padding-right: max(var(--gutter, 1.25rem), env(safe-area-inset-right)); }
.ft-top { display: flex; gap: .4rem 1.4rem; align-items: baseline; flex-wrap: wrap; margin-bottom: 1.8rem; }
.ft-brand { font: 800 1.7rem "Big Shoulders", Impact, sans-serif; color: var(--ink); text-decoration: none; letter-spacing: .01em; text-transform: uppercase; }
.ft-top p { margin: 0; max-width: 34rem; }
.ft-cols { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1.6rem 2rem; }
.ft-cols h3 { font: 600 .78rem Barlow, system-ui, sans-serif; text-transform: uppercase; letter-spacing: .07em; color: var(--accent-ink); margin: 0 0 .6rem; }
.ft-cols a { display: block; color: var(--ink2); text-decoration: none; padding: .28rem 0; }
.ft-cols a:hover { color: var(--ink); text-decoration: underline; text-underline-offset: .2em; }
.ft-b { font: 600 .66rem Barlow, system-ui, sans-serif; border: 1px solid var(--accent-line); color: var(--accent-ink); border-radius: 99px; padding: 0 .4rem; margin-left: .3rem; vertical-align: .1em; }
.ft-bot { border-top: 1px solid var(--line); margin-top: 2rem; padding-top: 1.2rem; display: flex; gap: 1rem 2rem; justify-content: space-between; flex-wrap: wrap; font-size: .85rem; }
.ft-bot > span:first-child { max-width: 40rem; }
.ft-legal a { color: var(--muted); }
@media (max-width: 700px) { .ft-cols { grid-template-columns: 1fr 1fr; } .ft-cols a { padding: .5rem 0; } }
"""
