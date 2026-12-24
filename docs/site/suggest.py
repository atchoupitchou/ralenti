"""« Une erreur de traduction ? Propose mieux »: a quiet line at the foot of the pages that are not in French, which opens
a small form on the page (the user, 11 Dec 2026: « oui, lance le formulaire, juste le tri du lundi »; scope's
perimetre/propositions/2026-12-11-suggestions-traduction.md).

One source for the install site (build.py: homes; vpn.py: VPN guide and technique page) and the match pages
(matches.py, android):

    html, css = suggest(lang)              # html just before <footer>, css once in <style> (right to left included)
    html, css = suggest(lang, link=False)  # the form only, opened by window.sgOpen() (a French page, /web's Settings later)

The form, filled with the page's address and language, takes the current text (optional, from the selection if
there is one) and the visitor's version (required, 500 characters at most), then POSTs JSON to api.ralenti.app/suggest
(android's Worker: cloudflare/suggest/) with a Cloudflare Turnstile token. Turnstile's script is loaded only when the
form opens, so a page view sends nothing to it. No account, no name, no e-mail; a hidden field only robots fill.
Nothing is ever applied by itself: scope reads the suggestions each Monday.
"""
import hashlib
import json
from html import escape

from sitebar import _mirror

ENDPOINT = "https://api.ralenti.app/suggest"  # android's Worker on its own domain (Cloudflare tokens can make that, not a ralenti.app route); CORS allows ralenti.app
# Turnstile's site key: public (widget ralenti-suggest, invisible mode, domain ralenti.app, made by android).
# The secret lives only in the Worker (TURNSTILE_SECRET); from another domain the widget fails and the Worker answers 403.
SITE_KEY = "0x4AAAAAAGqy7wAf6IpQQb4U"
MAX = 500

KEYS = ("link", "title", "current", "yours", "send", "thanks", "error", "note", "close", "sending")
T = {
    "fr": ("Une erreur de traduction ? Propose mieux", "Proposer une meilleure traduction", "Le texte actuel (facultatif)",
           "Ta version", "Envoyer", "Merci ! On regarde chaque proposition.",
           "L’envoi n’a pas marché. Réessaie dans un moment.", "Pas besoin de compte ni d’e-mail.", "Fermer", "Envoi…"),
    "en": ("A translation mistake? Suggest a better one", "Suggest a better translation", "The current text (optional)",
           "Your version", "Send", "Thank you! We read every suggestion.",
           "Sending didn’t work. Try again in a moment.", "No account or email needed.", "Close", "Sending…"),
    "de": ("Ein Übersetzungsfehler? Schlag etwas Besseres vor", "Eine bessere Übersetzung vorschlagen",
           "Der aktuelle Text (optional)", "Deine Version", "Senden", "Danke! Wir sehen uns jeden Vorschlag an.",
           "Das Senden hat nicht geklappt. Versuch es gleich noch einmal.", "Kein Konto und keine E-Mail nötig.", "Schließen", "Wird gesendet…"),
    "es": ("¿Un error de traducción? Propón algo mejor", "Proponer una traducción mejor", "El texto actual (opcional)",
           "Tu versión", "Enviar", "¡Gracias! Revisamos cada propuesta.",
           "No se pudo enviar. Inténtalo de nuevo en un momento.", "No hace falta cuenta ni correo.", "Cerrar", "Enviando…"),
    "it": ("Un errore di traduzione? Proponi di meglio", "Proponi una traduzione migliore", "Il testo attuale (facoltativo)",
           "La tua versione", "Invia", "Grazie! Leggiamo ogni proposta.",
           "L’invio non è riuscito. Riprova tra poco.", "Non servono account né e-mail.", "Chiudi", "Invio in corso…"),
    "pt": ("Um erro de tradução? Propõe melhor", "Propor uma tradução melhor", "O texto atual (opcional)",
           "A tua versão", "Enviar", "Obrigado! Vemos cada proposta.",
           "O envio não funcionou. Tenta de novo daqui a pouco.", "Não é preciso conta nem e-mail.", "Fechar", "A enviar…"),
    "pt-BR": ("Um erro de tradução? Sugira algo melhor", "Sugerir uma tradução melhor", "O texto atual (opcional)",
              "Sua versão", "Enviar", "Obrigado! A gente olha cada sugestão.",
              "O envio não funcionou. Tente de novo daqui a pouco.", "Não precisa de conta nem de e-mail.", "Fechar", "Enviando…"),
    "nl": ("Een vertaalfout? Stel iets beters voor", "Een betere vertaling voorstellen", "De huidige tekst (optioneel)",
           "Jouw versie", "Versturen", "Bedankt! We bekijken elk voorstel.",
           "Versturen is niet gelukt. Probeer het zo nog eens.", "Geen account of e-mail nodig.", "Sluiten", "Bezig met versturen…"),
    "tr": ("Bir çeviri hatası mı var? Daha iyisini öner", "Daha iyi bir çeviri öner", "Şu anki metin (isteğe bağlı)",
           "Senin önerin", "Gönder", "Teşekkürler! Her öneriye bakıyoruz.",
           "Gönderilemedi. Biraz sonra yeniden dene.", "Hesap ya da e-posta gerekmez.", "Kapat", "Gönderiliyor…"),
    "el": ("Λάθος στη μετάφραση; Πρότεινε κάτι καλύτερο", "Πρότεινε καλύτερη μετάφραση", "Το τωρινό κείμενο (προαιρετικό)",
           "Η δική σου εκδοχή", "Αποστολή", "Ευχαριστούμε! Διαβάζουμε κάθε πρόταση.",
           "Η αποστολή απέτυχε. Δοκίμασε ξανά σε λίγο.", "Δεν χρειάζεται λογαριασμός ούτε e-mail.", "Κλείσιμο", "Αποστολή…"),
    "ja": ("翻訳の間違いを見つけたら、よりよい訳を提案", "よりよい翻訳を提案する", "いまの文（任意）",
           "あなたの訳", "送信", "ありがとうございます。すべての提案に目を通します。",
           "送信できませんでした。少したってからもう一度お試しください。", "アカウントやメールアドレスは不要です。", "閉じる", "送信中…"),
    "th": ("เจอคำแปลผิดไหม? เสนอคำแปลที่ดีกว่า", "เสนอคำแปลที่ดีกว่า", "ข้อความปัจจุบัน (ไม่บังคับ)",
           "คำแปลของคุณ", "ส่ง", "ขอบคุณ! เราอ่านทุกข้อเสนอ",
           "ส่งไม่สำเร็จ ลองใหม่อีกครั้งในอีกสักครู่", "ไม่ต้องมีบัญชีหรืออีเมล", "ปิด", "กำลังส่ง…"),
    "vi": ("Có lỗi dịch? Đề xuất bản tốt hơn", "Đề xuất bản dịch tốt hơn", "Văn bản hiện tại (không bắt buộc)",
           "Bản dịch của bạn", "Gửi", "Cảm ơn bạn! Chúng tôi xem từng đề xuất.",
           "Gửi không được. Hãy thử lại sau ít phút.", "Không cần tài khoản hay email.", "Đóng", "Đang gửi…"),
    "ar": ("خطأ في الترجمة؟ اقترح ترجمة أفضل", "اقترح ترجمة أفضل", "النص الحالي (اختياري)",
           "ترجمتك", "إرسال", "شكرًا! نقرأ كل اقتراح.",
           "لم يتم الإرسال. حاول مرة أخرى بعد قليل.", "لا حاجة إلى حساب أو بريد إلكتروني.", "إغلاق", "جارٍ الإرسال…"),
    "id": ("Ada terjemahan yang keliru? Usulkan yang lebih baik", "Usulkan terjemahan yang lebih baik", "Teks saat ini (opsional)",
           "Versimu", "Kirim", "Terima kasih! Kami membaca setiap usulan.",
           "Pengiriman gagal. Coba lagi sebentar lagi.", "Tidak perlu akun atau email.", "Tutup", "Mengirim…"),
    "zh-Hant": ("翻譯有誤？歡迎提供更好的譯法", "提供更好的翻譯", "目前的文字（選填）",
                "你的翻譯", "送出", "謝謝！每一則建議我們都會看。",
                "傳送失敗，請稍後再試。", "不需要帳號或電子郵件。", "關閉", "傳送中…"),
}
assert all(len(v) == len(KEYS) for v in T.values())

# The privacy page's item (legal.py), in the scope's words: (bold start, rest).
PRIVACY = {
    "fr": ("Suggestions de traduction.", " Si tu proposes une traduction par le formulaire en bas des pages, nous "
           "enregistrons la page, la langue, le texte que tu cites et ta proposition, avec la date. Rien d’autre : ni "
           "nom, ni adresse e-mail, ni adresse IP. Ces suggestions servent seulement à corriger nos textes, et nous les "
           "effaçons au bout d’un an. Pour vérifier qu’un humain écrit, le formulaire utilise Cloudflare Turnstile, qui "
           "peut analyser des signaux techniques du navigateur sans cookie publicitaire."),
    "en": ("Translation suggestions.", " If you suggest a translation with the form at the bottom of the pages, we "
           "record the page, the language, the text you quote and your suggestion, with the date. Nothing else: no name, "
           "no email address, no IP address. These suggestions only serve to correct our texts, and we delete them after "
           "a year. To check that a human is writing, the form uses Cloudflare Turnstile, which may analyse technical "
           "signals from the browser, without advertising cookies."),
    "de": ("Übersetzungsvorschläge.", " Wenn du über das Formular unten auf den Seiten eine Übersetzung vorschlägst, "
           "speichern wir die Seite, die Sprache, den Text, den du zitierst, und deinen Vorschlag, mit dem Datum. Sonst "
           "nichts: keinen Namen, keine E-Mail-Adresse, keine IP-Adresse. Die Vorschläge dienen nur dazu, unsere Texte zu "
           "verbessern, und wir löschen sie nach einem Jahr. Um zu prüfen, dass ein Mensch schreibt, nutzt das Formular "
           "Cloudflare Turnstile, das technische Signale des Browsers auswerten kann, ohne Werbe-Cookies."),
    "es": ("Sugerencias de traducción.", " Si propones una traducción con el formulario al pie de las páginas, "
           "guardamos la página, el idioma, el texto que citas y tu propuesta, con la fecha. Nada más: ni nombre, ni "
           "correo, ni dirección IP. Estas sugerencias solo sirven para corregir nuestros textos, y las borramos al cabo "
           "de un año. Para comprobar que escribe una persona, el formulario usa Cloudflare Turnstile, que puede analizar "
           "señales técnicas del navegador, sin cookies publicitarias."),
    "it": ("Suggerimenti di traduzione.", " Se proponi una traduzione con il modulo in fondo alle pagine, registriamo "
           "la pagina, la lingua, il testo che citi e la tua proposta, con la data. Nient’altro: né nome, né indirizzo "
           "e-mail, né indirizzo IP. Questi suggerimenti servono solo a correggere i nostri testi, e li cancelliamo dopo "
           "un anno. Per verificare che scriva una persona, il modulo usa Cloudflare Turnstile, che può analizzare "
           "segnali tecnici del browser, senza cookie pubblicitari."),
    "pt": ("Sugestões de tradução.", " Se propuseres uma tradução pelo formulário no fundo das páginas, guardamos a "
           "página, a língua, o texto que citas e a tua proposta, com a data. Mais nada: nem nome, nem endereço de "
           "e-mail, nem endereço IP. Estas sugestões servem apenas para corrigir os nossos textos, e apagamo-las ao fim "
           "de um ano. Para verificar que quem escreve é uma pessoa, o formulário usa o Cloudflare Turnstile, que pode "
           "analisar sinais técnicos do navegador, sem cookies publicitários."),
    "pt-BR": ("Sugestões de tradução.", " Se você sugerir uma tradução pelo formulário no fim das páginas, guardamos a "
              "página, o idioma, o texto que você cita e a sua sugestão, com a data. Mais nada: nem nome, nem e-mail, nem "
              "endereço IP. Essas sugestões servem só para corrigir nossos textos, e nós as apagamos depois de um ano. "
              "Para verificar que quem escreve é uma pessoa, o formulário usa o Cloudflare Turnstile, que pode analisar "
              "sinais técnicos do navegador, sem cookies de publicidade."),
    "nl": ("Vertaalsuggesties.", " Als je met het formulier onderaan de pagina’s een vertaling voorstelt, bewaren we de "
           "pagina, de taal, de tekst die je citeert en je voorstel, met de datum. Verder niets: geen naam, geen "
           "e-mailadres, geen IP-adres. Deze suggesties dienen alleen om onze teksten te verbeteren, en we wissen ze na "
           "een jaar. Om na te gaan dat er een mens schrijft, gebruikt het formulier Cloudflare Turnstile, dat technische "
           "signalen van de browser kan analyseren, zonder advertentiecookies."),
    "tr": ("Çeviri önerileri.", " Sayfaların altındaki formla bir çeviri önerirsen sayfayı, dili, alıntıladığın metni "
           "ve önerini tarihiyle birlikte kaydederiz. Başka hiçbir şey: ne ad, ne e-posta adresi, ne IP adresi. Bu "
           "öneriler yalnızca metinlerimizi düzeltmeye yarar ve bir yıl sonra silinir. Yazanın bir insan olduğunu "
           "doğrulamak için form, tarayıcının teknik sinyallerini reklam çerezi olmadan inceleyebilen Cloudflare "
           "Turnstile’ı kullanır."),
    "el": ("Προτάσεις μετάφρασης.", " Αν προτείνεις μια μετάφραση με τη φόρμα στο κάτω μέρος των σελίδων, καταγράφουμε "
           "τη σελίδα, τη γλώσσα, το κείμενο που παραθέτεις και την πρότασή σου, με την ημερομηνία. Τίποτα άλλο: ούτε "
           "όνομα, ούτε διεύθυνση e-mail, ούτε διεύθυνση IP. Οι προτάσεις χρησιμεύουν μόνο για να διορθώνουμε τα κείμενά "
           "μας, και τις διαγράφουμε μετά από έναν χρόνο. Για να ελέγξει ότι γράφει άνθρωπος, η φόρμα χρησιμοποιεί το "
           "Cloudflare Turnstile, που μπορεί να αναλύσει τεχνικά σήματα του προγράμματος περιήγησης, χωρίς διαφημιστικά "
           "cookies."),
    "id": ("Usulan terjemahan.", " Jika kamu mengusulkan terjemahan lewat formulir di bagian bawah halaman, kami mencatat "
           "halamannya, bahasanya, teks yang kamu kutip, dan usulanmu, beserta tanggalnya. Tidak ada yang lain: tanpa nama, "
           "tanpa alamat email, tanpa alamat IP. Usulan ini hanya dipakai untuk memperbaiki teks kami, dan kami "
           "menghapusnya setelah satu tahun. Untuk memastikan bahwa yang menulis adalah manusia, formulir ini memakai "
           "Cloudflare Turnstile, yang dapat menganalisis sinyal teknis dari browser, tanpa cookie iklan."),
    "zh-Hant": ("翻譯建議", "：當你用頁面底部的表單提供翻譯建議時，我們會記錄頁面、語言、你引用的文字和你的建議，以及日期。"
                "除此之外什麼都不記錄：沒有姓名、沒有電子郵件地址、沒有 IP 位址。這些建議只用來修正我們的文字，一年後刪除。"
                "為了確認是真人填寫，表單使用 Cloudflare Turnstile，它可能會分析瀏覽器的技術訊號，但不使用廣告 Cookie。"),
    "ja": ("翻訳の提案", "：ページ下部のフォームで翻訳を提案すると、ページ、言語、引用した文、あなたの提案を日付とともに記録します。"
           "それ以外は記録しません。名前、メールアドレス、IPアドレスも記録しません。提案は私たちの文章を直すためだけに使い、"
           "1年後に削除します。人が書いていることを確かめるため、フォームはCloudflare Turnstileを使います。Turnstileは"
           "広告用のCookieを使わずに、ブラウザーの技術的な情報を分析することがあります。"),
    "th": ("ข้อเสนอคำแปล", " ถ้าคุณเสนอคำแปลผ่านแบบฟอร์มท้ายหน้า เราจะบันทึกหน้า ภาษา ข้อความที่คุณยกมา และคำแปลที่คุณเสนอ "
           "พร้อมวันที่ ไม่มีอย่างอื่น ไม่มีชื่อ ไม่มีอีเมล ไม่มีที่อยู่ IP ข้อเสนอเหล่านี้ใช้เพื่อแก้ข้อความของเราเท่านั้น "
           "และเราจะลบทิ้งเมื่อครบหนึ่งปี เพื่อตรวจว่าผู้เขียนเป็นคน แบบฟอร์มใช้ Cloudflare Turnstile "
           "ซึ่งอาจวิเคราะห์สัญญาณทางเทคนิคของเบราว์เซอร์ โดยไม่ใช้คุกกี้โฆษณา"),
    "vi": ("Đề xuất bản dịch.", " Nếu bạn đề xuất bản dịch bằng biểu mẫu ở cuối trang, chúng tôi lưu trang, ngôn ngữ, "
           "đoạn văn bạn trích và đề xuất của bạn, kèm ngày. Không gì khác: không tên, không địa chỉ email, không địa chỉ "
           "IP. Các đề xuất chỉ dùng để sửa văn bản của chúng tôi, và được xóa sau một năm. Để kiểm tra người viết là "
           "người thật, biểu mẫu dùng Cloudflare Turnstile, có thể phân tích các tín hiệu kỹ thuật của trình duyệt, "
           "không dùng cookie quảng cáo."),
    "ar": ("اقتراحات الترجمة.", " إذا اقترحت ترجمة عبر النموذج في أسفل الصفحات، نسجّل الصفحة واللغة والنص الذي تقتبسه "
           "واقتراحك، مع التاريخ. لا شيء غير ذلك: لا اسم ولا بريد إلكتروني ولا عنوان IP. لا تُستخدم هذه الاقتراحات إلا "
           "لتصحيح نصوصنا، ونحذفها بعد سنة. للتحقق من أن من يكتب إنسان، يستخدم النموذج Cloudflare Turnstile، الذي قد "
           "يحلّل إشارات تقنية من المتصفح، دون ملفات تعريف ارتباط إعلانية."),
}
assert PRIVACY.keys() == T.keys()

CSS = """
  /* « Une erreur de traduction ? Propose mieux » (suggest.py): a quiet line, then a small dialog. */
  .sg-line { max-width: 74rem; margin: 2.5rem auto 0; padding: 0 clamp(1.1rem, .6rem + 2.5vw, 2.5rem); text-align: center; }
  .sg-open { font: inherit; font-size: .95rem; color: var(--muted); background: none; border: 0; padding: .7rem .2rem; min-height: 44px;
    text-decoration: underline; text-underline-offset: .2em; cursor: pointer; }
  .sg-open:hover, .sg-open:focus-visible { color: var(--ink); }
  dialog.sg { width: min(34rem, calc(100vw - 2rem)); max-height: calc(100dvh - 2rem); padding: 0; color: var(--ink); background: var(--panel);
    border: 1px solid var(--line); border-radius: 16px; box-shadow: 0 20px 60px var(--shade); }
  dialog.sg::backdrop { background: rgba(5, 12, 8, .7); }
  .sg form { padding: 1.2rem 1.3rem 1.3rem; display: grid; gap: .9rem; }
  .sg-head { display: flex; align-items: flex-start; gap: .8rem; }
  .sg h2 { flex: 1; margin: .35rem 0 0; font: 600 1.25rem/1.3 Barlow, system-ui, sans-serif; text-transform: none; letter-spacing: 0; }
  .sg-x { flex: none; width: 44px; height: 44px; margin: -.3rem -.5rem 0 0; font-size: 1.6rem; line-height: 1; color: var(--muted);
    background: none; border: 0; border-radius: 50%; cursor: pointer; }
  .sg-x:hover, .sg-x:focus-visible { color: var(--ink); background: var(--panel2); }
  .sg label { display: grid; gap: .35rem; font-weight: 600; font-size: .95rem; }
  .sg textarea { font: inherit; font-weight: 400; color: var(--ink); background: var(--bg); border: 1px solid var(--line); border-radius: 10px;
    padding: .6rem .7rem; min-height: 4.5rem; resize: vertical; }
  .sg textarea:focus-visible { outline: 2px solid var(--accent-line); outline-offset: 1px; }
  .sg-hp { position: absolute; left: -100vw; width: 1px; height: 1px; overflow: hidden; }
  .sg-foot { display: flex; flex-wrap: wrap; align-items: center; gap: .6rem 1rem; }
  .sg-send { font: 600 1rem Barlow, system-ui, sans-serif; color: #0A1610; background: #C6F432; border: 0; border-radius: 999px;
    padding: .7rem 1.4rem; min-height: 44px; cursor: pointer; }
  .sg-send[disabled] { opacity: .6; cursor: progress; }
  .sg-note { color: var(--muted); font-size: .9rem; margin: 0; }
  .sg-msg { margin: 0; font-weight: 600; }
  .sg-msg[data-ok] { color: var(--accent-ink); }
  .sg-msg[data-err] { color: var(--err); }
  .sg-ts:empty { display: none; }
"""

# The same for every page and language (the texts and their fingerprint ride on .sg-box): inline after the box, or in a
# shared file loaded with defer (split=True, the match pages).
JS = """(function () {
  // The suggestion form (suggest.py): opens on the page, sends to $endpoint with a Turnstile token.
  var box = document.querySelector(".sg-box");
  if (!box) return;
  var d = box.querySelector("dialog.sg"), f = d.querySelector("form");
  var open = box.querySelector(".sg-open"), msg = f.querySelector(".sg-msg"), send = f.querySelector(".sg-send");
  var key = $key, widget = null, token = "", waiting = null;
  function turnstile() {  // loaded once, when the form first opens
    if (!key || widget !== null) return;
    widget = "";
    window.sgTurnstile = function () {
      widget = window.turnstile.render(f.querySelector(".sg-ts"), { sitekey: key, appearance: "interaction-only",
        language: document.documentElement.lang,
        callback: function (t) { token = t; if (waiting) { var w = waiting; waiting = null; w(); } },
        "expired-callback": function () { token = ""; },
        "error-callback": function () { token = ""; if (waiting) { var w = waiting; waiting = null; w(); } } });
    };
    var s = document.createElement("script");
    s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?onload=sgTurnstile&render=explicit"; s.async = true;
    document.head.appendChild(s);
  }
  window.sgOpen = function () {
    var g = window.getSelection && window.getSelection(), sel = "";  // the text as written, not as the titles' capitals show it
    if (g && g.rangeCount && !g.isCollapsed) sel = g.getRangeAt(0).cloneContents().textContent.replace(/\\s+/g, " ").trim().slice(0, $max);
    if (sel && !f.current.value) f.current.value = sel;
    msg.textContent = ""; msg.removeAttribute("data-ok"); msg.removeAttribute("data-err");
    f.hidden = false; send.disabled = false;
    if (d.showModal) d.showModal(); else d.setAttribute("open", "");
    turnstile();
    (sel ? f.yours : f.current).focus();
  };
  if (open) open.addEventListener("click", window.sgOpen);
  d.querySelector(".sg-x").addEventListener("click", function () { d.close ? d.close() : d.removeAttribute("open"); });
  f.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!f.yours.value.trim()) { f.yours.focus(); return; }
    send.disabled = true; send.setAttribute("aria-busy", "true");  // the wait for Turnstile and the Worker can take seconds
    var label = send.textContent; send.textContent = box.dataset.sending;
    var go = function () {
      fetch("$endpoint", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({
        page: location.origin + location.pathname, lang: document.documentElement.lang, current: f.current.value.trim(),
        proposal: f.yours.value.trim(), website: f.website.value, token: token, v: box.dataset.v || "" }) })
        .then(function (r) { if (!r.ok) throw r.status;
          msg.textContent = box.dataset.thanks; msg.setAttribute("data-ok", ""); msg.removeAttribute("data-err");
          f.current.value = ""; f.yours.value = ""; token = "";
          if (window.turnstile && widget) window.turnstile.reset(widget); })
        .catch(function () {
          msg.textContent = box.dataset.error; msg.setAttribute("data-err", ""); msg.removeAttribute("data-ok");
          token = ""; if (window.turnstile && widget) window.turnstile.reset(widget); })
        .then(function () { send.disabled = false; send.removeAttribute("aria-busy"); send.textContent = label; });
    };
    if (token || !key || !window.turnstile) go(); else { waiting = go; setTimeout(function () { if (waiting) { waiting = null; go(); } }, 8000); }
  });
})();
"""


def fingerprint(*texts) -> str:
    """Which texts a suggestion was made on: a short hash of the page's texts. Not the build's date, which changed
    every page every night (copied to R2 again, told to IndexNow) though no word had (15 Dec 2026, t1q)."""
    raw = json.dumps(texts, ensure_ascii=False, sort_keys=True, default=str)
    return "t-" + hashlib.sha1(raw.encode()).hexdigest()[:10]


def suggest(lang: str, link: bool = True, version: str = "", split: bool = False) -> tuple:
    """(html, css) of the line and form in lang, the script inline after them. link=False: the form only, opened by
    window.sgOpen(). split=True: (html, css, js), the js the same for every page and language, for a shared file
    loaded with defer (it finds the form by .sg-box)."""
    version = version or fingerprint(T.get(lang))  # so the Monday sort sees which text was read; callers add the page's
    t = dict(zip(KEYS, T[lang]))
    e = {k: escape(v) for k, v in t.items()}
    line = f'<p class="sg-line"><button type="button" class="sg-open" aria-haspopup="dialog">{e["link"]}</button></p>' if link else ""
    form = f"""<dialog class="sg" aria-labelledby="sg-t" lang="{lang}">
  <form method="dialog" novalidate>
    <div class="sg-head"><h2 id="sg-t">{e["title"]}</h2><button type="button" class="sg-x" aria-label="{e["close"]}">×</button></div>
    <label>{e["current"]}<textarea name="current" dir="auto" maxlength="{MAX}" rows="2"></textarea></label>
    <label>{e["yours"]}<textarea name="yours" dir="auto" maxlength="{MAX}" rows="3" required></textarea></label>
    <label class="sg-hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
    <div class="sg-ts"></div>
    <div class="sg-foot"><button type="submit" class="sg-send">{e["send"]}</button><p class="sg-note">{e["note"]}</p></div>
    <p class="sg-msg" role="status" aria-live="polite"></p>
  </form>
</dialog>"""
    js = JS.replace("$endpoint", ENDPOINT).replace("$key", json.dumps(SITE_KEY)).replace("$max", str(MAX))
    html = (f'<div class="sg-box" data-v="{escape(version)}" data-thanks="{e["thanks"]}" data-error="{e["error"]}" data-sending="{e["sending"]}">'
            f'{line}{form}</div>')
    css = CSS + _mirror(CSS)
    return (html, css, js) if split else (f"{html}\n<script>\n{js}</script>", css)
