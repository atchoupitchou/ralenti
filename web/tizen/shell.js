/*
 * The Samsung TV app around ralenti.app/tv. The page runs in a frame and tells it, by postMessage:
 *   {ralenti: "ready"}             the page is up: the cover goes;
 *   {ralenti: "youtube", id}       open this video in the TV's YouTube app (Ralenti stays open behind it);
 *   {ralenti: "playing", on}       a video plays: no screen saver meanwhile;
 *   {ralenti: "exit"}              the user confirmed "Leave Ralenti?" on the home screen.
 * The frame tells the page {ralenti: "visibility", hidden} when the app goes to the background and back.
 * Without a connection, the frame shows its own message with Retry (Samsung's review asks for one).
 * APP_URL and YOUTUBE_APP are filled by build.py (a test build points them elsewhere).
 */
(function () {
  "use strict";
  var APP_URL = "@APP_URL@";
  var YOUTUBE_APP = "@YOUTUBE_APP@";
  var ORIGIN = APP_URL.replace(/^(https?:\/\/[^/]+).*$/, "$1");
  var VIDEO_ID = /^[A-Za-z0-9_-]{11}$/;
  var frame = document.getElementById("app");
  var splash = document.getElementById("splash");
  var offline = document.getElementById("offline");
  var retry = document.getElementById("retry");
  var ready = false;

  // The offline message in the TV's language (the page's own texts aren't there without a connection).
  var TEXTS = {
    en: ["No internet connection", "Ralenti needs the internet to show the highlights. Check the TV's network, then try again.", "Try again"],
    fr: ["Pas de connexion à Internet", "Ralenti a besoin d'Internet pour montrer les résumés. Vérifie le réseau de la TV, puis réessaie.", "Réessayer"],
    de: ["Keine Internetverbindung", "Ralenti braucht Internet, um die Zusammenfassungen zu zeigen. Prüf das Netzwerk des Fernsehers und versuch es noch einmal.", "Erneut versuchen"],
    es: ["Sin conexión a Internet", "Ralenti necesita Internet para mostrar los resúmenes. Revisa la red de la tele y vuelve a intentarlo.", "Reintentar"],
    it: ["Nessuna connessione a Internet", "Ralenti ha bisogno di Internet per mostrare gli highlights. Controlla la rete della TV e riprova.", "Riprova"],
    pt: ["Sem ligação à Internet", "O Ralenti precisa de Internet para mostrar os resumos. Verifica a rede da TV e tenta outra vez.", "Tentar outra vez"],
    "pt-BR": ["Sem conexão com a Internet", "O Ralenti precisa de Internet para mostrar os resumos. Verifique a rede da TV e tente de novo.", "Tentar de novo"],
    th: ["ไม่มีการเชื่อมต่ออินเทอร์เน็ต", "Ralenti ต้องใช้อินเทอร์เน็ตเพื่อแสดงไฮไลต์ ตรวจสอบเครือข่ายของทีวีแล้วลองอีกครั้ง", "ลองอีกครั้ง"],
    vi: ["Không có kết nối Internet", "Ralenti cần Internet để hiển thị video tóm tắt. Hãy kiểm tra mạng của TV rồi thử lại.", "Thử lại"],
    nl: ["Geen internetverbinding", "Ralenti heeft internet nodig om de samenvattingen te tonen. Controleer het netwerk van de tv en probeer het opnieuw.", "Opnieuw proberen"],
    tr: ["İnternet bağlantısı yok", "Ralenti’nin özetleri göstermesi için internet gerekir. Televizyonun ağını kontrol et, sonra tekrar dene.", "Tekrar dene"],
    ja: ["インターネットに接続されていません", "Ralentiでハイライトを表示するにはインターネットが必要です。テレビのネットワークを確認して、もう一度お試しください。", "再試行"],
    el: ["Δεν υπάρχει σύνδεση στο Internet", "Το Ralenti χρειάζεται Internet για να δείξει τα στιγμιότυπα. Έλεγξε το δίκτυο της τηλεόρασης και δοκίμασε ξανά.", "Δοκίμασε ξανά"]
  };
  var lang = String(navigator.language || "en");
  var text = TEXTS[/^pt-BR$/i.test(lang) ? "pt-BR" : lang.split("-")[0].toLowerCase()] || TEXTS.en;
  document.getElementById("off-t").textContent = text[0];
  document.getElementById("off-h").textContent = text[1];
  retry.textContent = text[2];

  function fit() { frame.style.width = window.innerWidth + "px"; frame.style.height = window.innerHeight + "px"; }
  fit(); window.addEventListener("resize", fit);

  // The remote's media keys reach the page only once asked for. Return and the arrows always do.
  try {
    tizen.tvinputdevice.registerKeyBatch(["MediaPlayPause", "MediaPlay", "MediaPause", "MediaRewind", "MediaFastForward"]);
  } catch (e) { /* not a Samsung TV */ }

  function load() {
    ready = false;
    frame.src = APP_URL + (APP_URL.indexOf("?") < 0 ? "?" : "&") + "shell=tizen";
    // A page that hasn't answered in 15 s counts as no connection (a network that lets nothing through).
    setTimeout(function () { if (!ready) showOffline(); }, 15000);
  }
  function showOffline() {
    offline.classList.remove("hidden");
    retry.focus();
  }
  function hideOffline() {
    offline.classList.add("hidden");
    frame.focus();
  }
  retry.addEventListener("click", function () {
    if (navigator.onLine === false) return;
    hideOffline();
    if (!ready) { splash.classList.remove("hidden"); load(); }
  });
  window.addEventListener("offline", showOffline);
  window.addEventListener("online", function () { if (ready) hideOffline(); });
  document.addEventListener("keydown", function (e) {
    if (offline.classList.contains("hidden")) return;
    if (e.keyCode === 13) { retry.click(); e.preventDefault(); }
    else if (e.keyCode === 10009) {  // Return on the message: leave, as from the home screen
      e.preventDefault();
      try { tizen.application.getCurrentApplication().exit(); } catch (err) { /* not a Samsung TV */ }
    }
  });

  /** Out of the app to YouTube's TV interface, when its app can't be opened. */
  function openInBrowser(id) {
    location.href = "https://www.youtube.com/tv#/watch?v=" + id;
  }
  function openYouTube(id) {
    try {
      // YouTube on Samsung (Cobalt) reads the video from PAYLOAD: {"values": "v=ID"}.
      var data = new tizen.ApplicationControlData("PAYLOAD", [JSON.stringify({ values: "v=" + id })]);
      var control = new tizen.ApplicationControl("http://tizen.org/appcontrol/operation/view",
        "https://www.youtube.com/watch?v=" + id, null, null, [data]);
      tizen.application.launchAppControl(control, YOUTUBE_APP, null, function () { openInBrowser(id); });
    } catch (e) { openInBrowser(id); }
  }
  function screenSaver(on) {
    try {
      webapis.appcommon.setScreenSaver(on ? webapis.appcommon.AppCommonScreenSaverState.SCREEN_SAVER_ON
        : webapis.appcommon.AppCommonScreenSaverState.SCREEN_SAVER_OFF);
    } catch (e) { /* not a Samsung TV */ }
  }

  window.addEventListener("message", function (e) {
    if (e.origin !== ORIGIN || !e.data || typeof e.data !== "object") return;
    var m = e.data;
    if (m.ralenti === "ready") {
      ready = true;
      splash.classList.add("hidden");
      if (navigator.onLine === false) showOffline(); else frame.focus();
    } else if (m.ralenti === "youtube" && VIDEO_ID.test(m.id)) openYouTube(m.id);
    else if (m.ralenti === "playing") screenSaver(!m.on);
    else if (m.ralenti === "exit") {
      try { tizen.application.getCurrentApplication().exit(); } catch (err) { /* not a Samsung TV */ }
    }
  });

  // To the background and back: the page pauses and resumes its video, the screen saver comes back,
  // and the focus returns to the page so the remote works straight away.
  document.addEventListener("visibilitychange", function () {
    try { frame.contentWindow.postMessage({ ralenti: "visibility", hidden: document.hidden }, ORIGIN); } catch (e) { /* not loaded */ }
    if (document.hidden) screenSaver(true);
    else if (offline.classList.contains("hidden")) frame.focus();
  });

  load();
})();
