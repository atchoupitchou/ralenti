/*
 * The Samsung TV app around ralenti.app/tv. The page runs in a frame and asks, by postMessage:
 *   {ralenti: "youtube", id}  open this video in the TV's YouTube app (Ralenti stays open behind it);
 *   {ralenti: "exit"}         Return on the home screen: leave the app.
 * APP_URL and YOUTUBE_APP are filled by build.py (a test build points them elsewhere).
 */
(function () {
  "use strict";
  var APP_URL = "@APP_URL@";
  var YOUTUBE_APP = "@YOUTUBE_APP@";
  var ORIGIN = APP_URL.replace(/^(https?:\/\/[^/]+).*$/, "$1");
  var frame = document.getElementById("app");
  function fit() { frame.style.width = window.innerWidth + "px"; frame.style.height = window.innerHeight + "px"; }
  fit(); window.addEventListener("resize", fit);
  var VIDEO_ID = /^[A-Za-z0-9_-]{11}$/;

  // The remote's media keys reach the page only once asked for. Return and the arrows always do.
  try {
    tizen.tvinputdevice.registerKeyBatch(["MediaPlayPause", "MediaPlay", "MediaPause", "MediaRewind", "MediaFastForward"]);
  } catch (e) { /* not a Samsung TV */ }

  frame.src = APP_URL + (APP_URL.indexOf("?") < 0 ? "?" : "&") + "shell=tizen";
  frame.addEventListener("load", function () { frame.focus(); });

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

  window.addEventListener("message", function (e) {
    if (e.origin !== ORIGIN || !e.data || typeof e.data !== "object") return;
    if (e.data.ralenti === "youtube" && VIDEO_ID.test(e.data.id)) openYouTube(e.data.id);
    else if (e.data.ralenti === "exit") {
      try { tizen.application.getCurrentApplication().exit(); } catch (err) { /* not a Samsung TV */ }
    }
  });

  // Back from YouTube: the focus returns to the page, so the remote works straight away.
  document.addEventListener("visibilitychange", function () { if (!document.hidden) frame.focus(); });
})();
