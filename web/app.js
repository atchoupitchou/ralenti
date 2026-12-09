/*
 * Ralenti on the web (ralenti.app/tv): the feed by day, a game page with the player and its
 * versions, the first-run questions and the settings. Mirrors the Android app (tv/), with the
 * same ranking. Plain ES2017 without modules, so TV browsers from Tizen 4 / webOS 4 run it.
 */
(function () {
  "use strict";

  // ---------- Platform ----------

  var UA = navigator.userAgent;
  var TV = /Tizen|Web0S|webOS|SMART-TV|SmartTV|NetCast|BRAVIA|HbbTV|CrKey|AFT/i.test(UA) ||
    /[?&]tv=1/.test(location.search);
  if (TV) document.documentElement.classList.add("tv");
  var FEED_URL = "../feed.json";
  var STORE = "ralenti.web";
  var VIDEO_ID = /^[A-Za-z0-9_-]{11}$/;
  var FORMATS = ["short", "extended", "condensed"];
  var DEFAULT_BY_LANG = { fr: ["ligue1", "ucl", "top14"], en: ["epl", "ucl"], de: ["bundesliga", "ucl"],
    es: ["laliga", "ucl"], it: ["seriea", "ucl"], pt: ["ligaportugal", "ucl"], nl: ["eredivisie", "ucl"],
    tr: ["superlig", "ucl"], ar: ["saudi", "ucl"], th: ["thaileague", "epl", "ucl"], vi: ["vleague", "epl", "ucl"] };
  var DEFAULT_BY_COUNTRY = { MX: ["ligamx", "laliga", "ucl"], AR: ["lpf", "laliga", "ucl"], BR: ["brasileirao", "ucl"],
    US: ["mls", "epl", "ucl"] };
  var DEFAULT_LEAGUES = (function () {
    var l = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "en"];
    for (var i = 0; i < l.length; i++) { var c = String(l[i]).slice(0, 2).toLowerCase(); if (DEFAULT_BY_LANG[c]) return DEFAULT_BY_LANG[c]; }
    return DEFAULT_BY_LANG.en;
  })();
  var FEED_LANGS = ["en", "fr", "es", "de", "it", "pt", "nl", "tr", "ar", "th", "vi"];
  // Countries offered in Settings, besides those the feed's channels come from.
  var COUNTRIES = ["FR", "BE", "CH", "LU", "MC", "GB", "IE", "DE", "AT", "ES", "PT", "IT", "NL",
    "US", "CA", "BR", "MX", "AR", "TR", "SA", "AE", "MA", "DZ", "TN", "AU", "JP", "TH", "VN"];

  // ---------- Texts ----------

  var ALL = window.RALENTI_STRINGS || {};
  function browserLangs() { return navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "en"]; }
  var UI = (function () {
    var l = browserLangs();
    for (var i = 0; i < l.length; i++) {
      if (/^pt-br/i.test(l[i]) && ALL["pt-BR"]) return "pt-BR";
      var c = String(l[i]).slice(0, 2).toLowerCase(); if (ALL[c]) return c;
    }
    return "en";
  })();
  document.documentElement.lang = UI;
  var TXT = ALL[UI] || ALL.en || {};

  /** t("not_in", "France"): {1}, {2}… replaced. */
  function t(key) {
    var s = TXT[key]; if (s == null) s = (ALL.en || {})[key]; if (s == null) return key;
    var args = arguments;
    return String(s).replace(/\{(\d)\}/g, function (_, n) { return args[+n]; });
  }
  /** Plurals: days_ago and the like. */
  function tn(key, n) {
    var p = TXT[key] || (ALL.en || {})[key] || {};
    var form = "other";
    try { form = new Intl.PluralRules(UI).select(n); } catch (e) { form = n === 1 ? "one" : "other"; }
    var s = p[form] || p.other || p.one || key;
    return String(s).replace(/\{1\}/g, n);
  }

  // ---------- Preferences ----------

  function localeCountry() {
    var l = browserLangs();
    for (var i = 0; i < l.length; i++) { var m = /-([A-Za-z]{2})$/.exec(l[i]); if (m) return m[1].toUpperCase(); }
    return null;
  }
  function defaultLanguage() {
    var l = browserLangs();
    for (var i = 0; i < l.length; i++) { var c = String(l[i]).slice(0, 2).toLowerCase(); if (FEED_LANGS.indexOf(c) >= 0) return c; }
    return "en";
  }
  var prefs = (function () {
    // countryChoice: "auto" (geo.ralenti.app, else the browser's locale), "" (unknown) or a code.
    var d = { onboarded: false, leagues: DEFAULT_LEAGUES.slice(), format: "extended", language: defaultLanguage(),
      countryChoice: "auto", geo: null, geoVpn: null, failed: [], clubs: {}, onlyHere: false };
    try {
      var saved = JSON.parse(localStorage.getItem(STORE) || "{}");
      d.onlyHere = !Object.keys(saved).length;
      for (var k in d) if (saved[k] !== undefined) d[k] = saved[k];
    } catch (e) { /* private mode: defaults */ }
    return d;
  })();
  function updateCountry() {
    prefs.country = prefs.countryChoice === "auto" ? (prefs.geo || localeCountry()) : (prefs.countryChoice || null);
  }
  updateCountry();
  function save() {
    updateCountry();
    var keep = {};
    for (var k in prefs) if (k !== "country") keep[k] = prefs[k];
    try { localStorage.setItem(STORE, JSON.stringify(keep)); } catch (e) { /* ignore */ }
  }

  /** Where Cloudflare places this connection, a VPN's exit included. Kept for the next visit. */
  var GEO_URL = "https://geo.ralenti.app/";
  function loadGeo() {
    if (!window.fetch) return;
    fetch(GEO_URL, { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (g) {
      var cc = g && typeof g.country === "string" && /^[A-Z]{2}$/.test(g.country) ? g.country : null;
      var vpn = g && typeof g.vpn === "boolean" ? g.vpn : null;
      if (!cc || (cc === prefs.geo && vpn === prefs.geoVpn)) return;
      prefs.geo = cc; prefs.geoVpn = vpn; save();
      countryLeagues();
      render();
    }).catch(function () { /* offline or blocked: keep the last one */ });
  }

  /**
   * Videos the embedded player refused here (embedding off, country), as [id, when]: tried last
   * for a week, then given another chance (a refusal can be passing: network, a VPN switched off).
   */
  var FAILED_FOR = 7 * 86400 * 1000;
  prefs.failed = (prefs.failed || []).filter(function (f) { return Array.isArray(f) && Date.now() - f[1] < FAILED_FOR; });
  /** A version that only plays on YouTube: its channel says so, or YouTube refused to embed it here. */
  function youtubeOnly(v) {
    if (v.embed === false) return true;
    for (var i = 0; i < prefs.failed.length; i++) if (prefs.failed[i][0] === v.id && (prefs.failed[i][3] === 101 || prefs.failed[i][3] === 150)) return true;
    return false;
  }
  function markFailed(id, code) {
    prefs.failed = prefs.failed.filter(function (f) { return f[0] !== id; }).concat([[id, Date.now(), prefs.country, code]]).slice(-300);
    save();
  }
  /** A refusal only counts in the country it happened in (a VPN may make the video play elsewhere). */
  function triable(v) {
    if (v.embed === false) return false;
    for (var i = 0; i < prefs.failed.length; i++) {
      var f = prefs.failed[i];
      if (f[0] === v.id && (f[2] === undefined || f[2] === prefs.country)) return false;
    }
    return true;
  }

  // ---------- Feed ----------

  var feed = null, feedError = null, statsIndex = {}, leaguesByKey = {};

  function setFeed(f) {
    f.matches = (f.matches || []).map(function (m) {
      m.videos = (m.videos || []).filter(function (v) { return VIDEO_ID.test(v.id); });
      return m;
    }).filter(function (m) { return m.videos.length; });
    feed = f;
    statsIndex = {};
    (f.stats || []).forEach(function (s) {
      var k = s.league + "|" + s.src;
      if (!statsIndex[k] || statsIndex[k].matches < s.matches) statsIndex[k] = s;
    });
    leaguesByKey = {};
    (f.leagues || []).forEach(function (l) { leaguesByKey[l.key] = l; });
    countryLeagues();
  }
  /** Before the first visit's choices: the leagues of the connection's country, if the feed has them. */
  function countryLeagues() {
    if (prefs.onboarded || prefs.leaguesPicked || !prefs.geo || !feed) return;
    // A Spanish speaker in the United States: Liga MX first, as in the Android app.
    var list = prefs.geo === "US" && /^es/i.test(String(navigator.language)) ? ["ligamx", "mls"] : DEFAULT_BY_COUNTRY[prefs.geo];
    var want = (list || []).filter(function (k) { return leaguesByKey[k]; });
    if (!want.length || want.join() === prefs.leagues.join()) return;
    prefs.leagues = want; save();
  }

  var lastLoad = 0;
  function loadFeed() {
    lastLoad = Date.now();
    var firstFeed = !feed;
    return fetch(FEED_URL, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.text();
    }).then(function (text) {
      setFeed(JSON.parse(text)); feedError = null;
      // The text itself, kept for a quick start after YouTube: no second copy made by stringify.
      try { sessionStorage.setItem(STORE + ".feed", text); } catch (e) { /* too big or private */ }
    }).catch(function (e) { feedError = e.message || String(e); }).then(function () {
      render();
      // On a TV the first games arrive after the header got the focus: the remote starts on them.
      if (TV && firstFeed && feed && !resumeFocus()) focusFirst();
    });
  }

  // ---------- Ranking (tv/app/.../data/Ranking.kt) ----------

  function availableIn(v, country) {
    if (!country || !v.checked) return null;
    var r = v.region;
    if (!r) return true;
    if (r.allowed) return r.allowed.indexOf(country) >= 0;
    if (r.blocked) return r.blocked.indexOf(country) < 0;
    return true;
  }
  /** False for a video kept for other countries while "visible here only" is on. A video whose
   *  countries aren't known, or any video while this device's country isn't, stays. */
  function visibleHere(v) { return !prefs.onlyHere || availableIn(v, prefs.country) !== false; }
  function sourceScore(stat, format) {
    var fm = stat.formats || {}, total = 0;
    for (var k in fm) total += fm[k];
    var share = (fm[format] || 0) / Math.max(total, 1);
    var length = Math.min((stat.medianDur || 0) / 600, 1);
    var speed = 1 / (1 + (stat.medianDelayH || 0) / 6);
    return stat.coverage * 0.55 + share * 0.25 + length * 0.1 + speed * 0.1;
  }
  function videoScore(v, league, format) {
    var s = v.lang === prefs.language ? 100 : v.lang === "en" ? 20 : 0;
    var d = Math.abs(FORMATS.indexOf(v.fmt) - FORMATS.indexOf(format));
    s += d === 0 ? 40 : d === 1 ? 15 : 0;
    var a = availableIn(v, prefs.country);
    s += a === true ? 25 : a === false ? -80 : 0;
    var st = statsIndex[league + "|" + v.src];
    if (st) s += sourceScore(st, format) * 20;
    if (!triable(v)) s -= 60;
    return s;
  }
  function ranked(m, format) {
    var f = format || prefs.format;
    return m.videos.slice().sort(function (a, b) { return videoScore(b, m.league, f) - videoScore(a, m.league, f); });
  }

  // ---------- Small helpers ----------

  /** el("div", {class: "x", onclick: f}, child, "text", [children]): never innerHTML with feed text. */
  function el(tag, attrs) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) {
      var v = attrs[k];
      if (v == null || v === false) continue;
      if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), v);
      else if (k === "html") e.innerHTML = v;  // only our own SVG constants
      else e.setAttribute(k, v === true ? "" : v);
    }
    for (var i = 2; i < arguments.length; i++) add(e, arguments[i]);
    return e;
  }
  function add(parent, c) {
    if (c == null || c === false) return;
    if (Array.isArray(c)) { c.forEach(function (x) { add(parent, x); }); return; }
    parent.appendChild(typeof c === "object" ? c : document.createTextNode(String(c)));
  }
  function button(attrs) {
    attrs = attrs || {};
    attrs.class = "focusable " + (attrs.class || "");
    attrs.type = "button";
    var args = [ "button", attrs ].concat([].slice.call(arguments, 1));
    return el.apply(null, args);
  }
  var ICON = {
    gear: '<svg viewBox="0 0 24 24"><path d="M19.4 13a7.5 7.5 0 0 0 0-2l2.1-1.6-2-3.5-2.5 1a7.6 7.6 0 0 0-1.7-1L15 3h-4l-.4 2.9a7.6 7.6 0 0 0-1.7 1l-2.5-1-2 3.5L6.6 11a7.5 7.5 0 0 0 0 2l-2.1 1.6 2 3.5 2.5-1a7.6 7.6 0 0 0 1.7 1L11 21h4l.4-2.9a7.6 7.6 0 0 0 1.7-1l2.5 1 2-3.5zM13 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z" transform="translate(-1 0)"/></svg>',
    back: '<svg viewBox="0 0 24 24"><path d="M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z"/></svg>',
    up: '<svg viewBox="0 0 24 24"><path d="M7.4 15.4 12 10.8l4.6 4.6L18 14l-6-6-6 6z"/></svg>',
    down: '<svg viewBox="0 0 24 24"><path d="M7.4 8.6 12 13.2l4.6-4.6L18 10l-6 6-6-6z"/></svg>',
    lock: '<svg viewBox="0 0 24 24"><path d="M18 8h-1V6a5 5 0 0 0-10 0v2H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V10a2 2 0 0 0-2-2zm-9-2a3 3 0 0 1 6 0v2H9z"/></svg>',
    play: '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>',
    person: '<svg viewBox="0 0 24 24"><path d="M12 12a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9zm0 2c-4 0-9 2-9 5.5V21h18v-1.5C21 16 16 14 12 14z"/></svg>',
    pin: '<svg viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5z"/></svg>'
  };
  function flag(cc) {
    if (cc === "LATAM") return "🌎";
    if (!cc || cc.length !== 2) return "🌐";
    return String.fromCodePoint(0x1F1E6 + cc.charCodeAt(0) - 65, 0x1F1E6 + cc.charCodeAt(1) - 65);
  }
  var regionNames = null;
  try { regionNames = new Intl.DisplayNames([UI], { type: "region" }); } catch (e) { /* old browser */ }
  function countryName(cc) {
    if (cc === "LATAM") return t("latam");
    if (cc === "INT") return t("intl");
    try { return regionNames ? regionNames.of(cc) : cc; } catch (e) { return cc; }
  }
  function sportEmoji(s) { return s === "basketball" ? "🏀" : s === "rugby" ? "🏉" : "⚽"; }
  function duration(sec) { return sec > 0 ? Math.floor(sec / 60) + ":" + ("0" + sec % 60).slice(-2) : ""; }
  function ago(epoch) {
    var h = Math.floor((Date.now() / 1000 - epoch) / 3600);
    if (h < 1) return t("just_now");
    if (h < 24) return t("hours_ago", h);
    return tn("days_ago", Math.floor(h / 24));
  }
  function dayKey(epoch) { var d = new Date(epoch * 1000); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); }
  function dayLabel(epoch) {
    var k = dayKey(epoch), now = Date.now() / 1000;
    if (k === dayKey(now)) return t("today");
    if (k === dayKey(now - 86400)) return t("yesterday");
    var d = new Date(epoch * 1000), s = d.toLocaleDateString(UI, { weekday: "long", day: "numeric", month: "long" });
    if (UI === "fr" && d.getDate() === 1) s = s.replace(/\b1 /, "1er ");  // "mardi 1er décembre"
    return s.charAt(0).toUpperCase() + s.slice(1);
  }
  /**
   * When a game is played, short: "MAR 2/12 18h00" (fr), "TUE 2/12 18:00". The time only with a known
   * kick-off; otherwise the day comes from the first video, close enough.
   */
  /**
   * The short form each country uses for a game's date. With the time only when the kick-off is known.
   *   fr  DIM 6/12 17h30     de  SO 6.12. 17:30    es, it  DOM 6/12 17:30
   *   pt, pt-BR  DOM 6/12 17h30   vi  CN 6/12 17h30, T4 2/12   th  อา. 6/12 17:30
   *   en-US  SUN 12/6 5:30 PM     other English  SUN 6/12 17:30 (also the fallback)
   */
  var KICK_US = UI === "en" && /^en-US/i.test(String(browserLangs()[0]));
  var KICK_H = { fr: 1, pt: 1, "pt-BR": 1, vi: 1 };
  function kickLabel(m) {
    var d = new Date((m.kickoff || m.date) * 1000), wd = "", day = d.getDate(), mon = d.getMonth() + 1;
    // Thai and Vietnamese have short forms browsers don't give: อา. จ. … and CN T2 … T7.
    if (UI === "th") wd = ["อา.", "จ.", "อ.", "พ.", "พฤ.", "ศ.", "ส."][d.getDay()];
    else if (UI === "vi") wd = d.getDay() ? "T" + (d.getDay() + 1) : "CN";
    else try { wd = d.toLocaleDateString(KICK_US ? "en-US" : UI, { weekday: "short" }).replace(/\.$/, "").toUpperCase(); } catch (e) { /* old browser */ }
    var s = (wd ? wd + " " : "") + (UI === "de" ? day + "." + mon + "." : KICK_US ? mon + "/" + day : day + "/" + mon);
    if (m.kickoff) {
      var h = d.getHours(), mm = ("0" + d.getMinutes()).slice(-2);
      s += " " + (KICK_US ? (h % 12 || 12) + ":" + mm + (h < 12 ? " AM" : " PM")
        : ("0" + h).slice(-2) + (KICK_H[UI] ? "h" : ":") + mm);
    }
    return s;
  }
  function fmtLabel(f) { return t(f === "short" ? "fmt_short" : f === "condensed" ? "fmt_condensed" : "fmt_extended"); }
  function thumb(id) { return "https://i.ytimg.com/vi/" + id + "/hqdefault.jpg"; }
  // A thumbnail fetched when it nears the screen. TV browsers before Chromium 76 (Tizen 5.5, webOS 5)
  // ignore loading="lazy" and would decode a hundred images at once: an observer does it for them.
  var lazyIO = !("loading" in HTMLImageElement.prototype) && window.IntersectionObserver
    ? new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        lazyIO.unobserve(e.target); e.target.src = e.target.getAttribute("data-src");
      });
    }, { rootMargin: "600px 0px" }) : null;
  function thumbImg(id) {
    if (!lazyIO) return el("img", { src: thumb(id), alt: "", loading: "lazy" });
    var i = el("img", { alt: "", "data-src": thumb(id) });
    lazyIO.observe(i);
    return i;
  }
  function source(key) { return (feed && feed.sources && feed.sources[key]) || { name: key, country: "" }; }
  function followed() {
    return prefs.leagues.filter(function (k) { return leaguesByKey[k]; }).map(function (k) { return leaguesByKey[k]; });
  }

  // ---------- Teams and rounds ----------

  /** The teams a league is narrowed to, or null for all of them (nothing saved). */
  function clubsOf(league) {
    var c = prefs.clubs && prefs.clubs[league];
    return Array.isArray(c) ? c : null;
  }
  function teamShown(m) {
    var c = clubsOf(m.league);
    if (!c || !m.teams) return true;
    return c.indexOf(m.teams[0]) >= 0 || c.indexOf(m.teams[1]) >= 0;
  }
  function setClubs(league, list) {
    var lg = leaguesByKey[league];
    if (list && lg && list.length >= (lg.teams || []).length) list = null; // every team ticked: no filter
    prefs.clubs = prefs.clubs || {};
    if (list) prefs.clubs[league] = list; else delete prefs.clubs[league];
    save(); render();
  }
  function teamName(league, key) {
    var hit = ((leaguesByKey[league] || {}).teams || []).filter(function (x) { return x[0] === key; })[0];
    return hit ? hit[1] : key;
  }
  var STAGE_KEYS = { LEAGUE_STAGE: "stage_league_stage", PLAYOFFS: "stage_playoffs", LAST_16: "stage_last_16",
    QUARTER_FINALS: "stage_quarter_finals", SEMI_FINALS: "stage_semi_finals", FINAL: "stage_final",
    PLAY_IN: "stage_play_in", FIRST_ROUND: "stage_first_round", CONF_SEMIS: "stage_conf_semis",
    CONF_FINALS: "stage_conf_finals", FINALS: "stage_finals" };
  /** The row a game goes in inside a league: its matchday, stage or series, else its week (Tuesday to Monday). */
  function tierRank(m) {
    var i = "ABCD".indexOf((m.round || {}).tier || "-");
    return i < 0 ? 9 : i;
  }
  function roundLabel(m) {
    var r = m.round || {};
    var stage = STAGE_KEYS[r.stage] ? t(STAGE_KEYS[r.stage]) : null;
    if (stage && r.series) {
      var two = String(r.series).split("-");
      return stage + " · " + teamName(m.league, two[0]) + " – " + teamName(m.league, two[1]);
    }
    if (stage && r.md) return stage + " · " + t("round_md", r.md);
    if (stage) return stage;
    if (r.md) return t("round_md", r.md);
    if (r.week) return t("round_week", r.week);
    var d = new Date(m.date * 1000);
    d.setDate(d.getDate() - (d.getDay() + 5) % 7);
    // "1er décembre" in French on the first of the month, as the Android app writes it.
    var dm = UI === "fr" && d.getDate() === 1 ? "1er " + d.toLocaleDateString(UI, { month: "long" })
      : d.toLocaleDateString(UI, { day: "numeric", month: "long" });
    return t("round_week_of", dm);
  }
  var toastTimer = 0;
  function toast(msg) {
    var e = document.getElementById("toast");
    e.textContent = msg; e.className = "show";
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { e.className = ""; }, 3500);
  }

  // ---------- Router ----------

  var view = { name: "home" }, scrollMemory = {};
  function route() {
    var h = location.hash.replace(/^#\/?/, "");
    if (!prefs.onboarded && h.indexOf("welcome") !== 0) { location.replace("#/welcome"); return null; }
    if (h.indexOf("m/") === 0) return { name: "game", id: decodeURIComponent(h.slice(2)) };
    if (h === "settings") return { name: "settings" };
    if (h === "vpn") return { name: "vpn" };
    if (h.indexOf("teams/") === 0) return { name: "teams", league: decodeURIComponent(h.slice(6)) };
    if (h.indexOf("welcome") === 0) return { name: "welcome", step: +(h.split("/")[1] || 0) };
    return { name: "home" };
  }
  function go(hash) { location.hash = hash; }
  function back() {
    if (view.name === "home") return false;
    if (history.length > 1 && view.cameFromApp) history.back(); else go("#/");
    return true;
  }
  window.addEventListener("hashchange", function () {
    scrollMemory[view.key] = window.scrollY;
    if (lastFocusKey) focusMemory[view.key] = lastFocusKey;
    var cameFromApp = true;
    var r = route(); if (!r) return;
    r.cameFromApp = cameFromApp;
    // A short cross-fade where the browser has view transitions (not on TVs, not with reduced motion).
    var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    // (Not between the first-visit steps: they slide in on their own.)
    var steps = r.name === "welcome" && view.name === "welcome";
    if (document.startViewTransition && !TV && !calm && !steps) document.startViewTransition(function () { showView(r); });
    else showView(r);
  });

  var lastFocusKey = null, focusMemory = {};
  function showView(r) {
    if (view.name === "game" && r.name !== "game") destroyPlayer();
    r.key = location.hash || "#/";
    view = r;
    render();
    var y = scrollMemory[r.key];
    window.scrollTo(0, r.name === "home" && y ? y : 0);
    if (TV) {
      var was = focusMemory[r.key] && app.querySelector('[data-key="' + focusMemory[r.key] + '"]');
      if (was && focusables().indexOf(was) >= 0) was.focus({ preventScroll: true }); else focusFirst();
    }
  }

  // ---------- Rendering ----------

  var app = document.getElementById("app");
  var homeFilter = { league: null, fmt: null };
  try { homeFilter = JSON.parse(sessionStorage.getItem(STORE + ".filter")) || homeFilter; } catch (e) { /* keep */ }

  function render() {
    var focusedKey = document.activeElement && document.activeElement.getAttribute("data-key");
    if (view.name === "game" && player.view === view.id && document.getElementById("stage")) {
      renderGameSide(); // the player keeps running: only the text and versions are redrawn
    } else {
      app.textContent = "";
      add(app, view.name === "game" ? gameView() : view.name === "settings" ? settingsView()
        : view.name === "vpn" ? vpnView() : view.name === "teams" ? teamsView()
        : view.name === "welcome" ? welcomeView() : homeView());
    }
    if (focusedKey) {
      var again = app.querySelector('[data-key="' + focusedKey + '"]');
      if (again) again.focus({ preventScroll: true });
    }
  }

  function header() {
    return el("div", { class: "top" },
      el("div", { class: "brand" }, el("img", { src: "../assets/logo.svg", alt: "" }), el("span", null, "Ralenti")),
      // International: where you appear to be, and the way to the VPN screen (the app's 📍 button). Left of the switch, so the switch doesn't slide when it appears.
      prefs.onlyHere ? null : hasVpnOffers()
        ? (function () {
            var label = (prefs.country ? flag(prefs.country) + " " + prefs.country + " · " : "") +
              (vpnState() === "on" ? t("vpn_state_on") : vpnState() === "off" ? t("vpn_state_off") : "VPN");
            return button({ class: "where-btn icon-only" + (vpnState() === "on" ? " vpn-on" : ""), "data-key": "to-vpn-top",
              "aria-label": label, title: label, onclick: function () { go("#/vpn"); } },
              el("span", { class: "pin", html: ICON.pin }), el("span", { class: "tip", "aria-hidden": "true" }, label));
          })()
        : prefs.country ? el("span", { class: "where" }, flag(prefs.country) + " " + prefs.country) : null,
      // Local (only what plays in the country YouTube sees us in) or international (every broadcaster):
      // one press switches. Local is the light mode, for those without a VPN (Home.kt).
      // Both words side by side, the active one filled: what you're in, and what a press gives.
      button({ class: "mode-switch icon-only", "data-key": "mode", role: "switch", "aria-checked": prefs.onlyHere ? "true" : "false",
        "aria-label": t("only_here"), onclick: function () { setLocal(!prefs.onlyHere); } },
        el("span", { class: prefs.onlyHere ? "on" : "" }, (prefs.country ? flag(prefs.country) + " " : "") + t("only_here_on")),
        el("span", { class: prefs.onlyHere ? "" : "on" }, "\uD83C\uDF0D " + t("only_here_off")),
        el("span", { class: "tip", "aria-hidden": "true" }, t(prefs.onlyHere ? "switch_to_intl" : "switch_to_local"))),
      button({ class: "icon-btn", "aria-label": t("settings"), "data-key": "settings", html: ICON.gear, onclick: function () { go("#/settings"); } }));
  }

  function setLocal(on) { prefs.onlyHere = on; save(); render(); }

  function homeView() {
    var root = el("div", { class: "wrap" }, header());
    if (!feed) {
      root.appendChild(el("div", { class: "empty" }, feedError ? t("feed_error", feedError) : t("loading"),
        feedError ? el("div", null, button({ class: "btn", onclick: loadFeed }, t("retry"))) : null));
      return root;
    }
    var leagues = followed();
    if (homeFilter.league && prefs.leagues.indexOf(homeFilter.league) < 0) homeFilter.league = null;
    function setFilter(k, v) {
      homeFilter[k] = v; homeFilter.more = 0;
      try { sessionStorage.setItem(STORE + ".filter", JSON.stringify(homeFilter)); } catch (e) { /* ignore */ }
      render();
    }
    var fmtHas = {};
    feed.matches.forEach(function (m) {
      if (homeFilter.league ? m.league !== homeFilter.league : prefs.leagues.indexOf(m.league) < 0) return;
      if (!teamShown(m)) return;
      m.videos.forEach(function (v) { if (visibleHere(v)) fmtHas[v.fmt] = true; });
    });
    root.appendChild(el("div", { class: "filters" },
      el("div", { class: "chips" },
        button({ class: "chip" + (homeFilter.league ? "" : " on"), "data-key": "lg-all", onclick: function () { setFilter("league", null); } }, t("tab_all")),
        leagues.map(function (l) {
          return button({ class: "chip" + (homeFilter.league === l.key ? " on" : ""), "data-key": "lg-" + l.key,
            onclick: function () { setFilter("league", homeFilter.league === l.key ? null : l.key); } },
            el("span", { class: "em" }, sportEmoji(l.sport)), l.name);
        })),
      el("div", { class: "chips" }, teamsChip(homeFilter.league),
        [[null, "tab_all"], ["short", "tab_short"], ["extended", "tab_extended"], ["condensed", "tab_condensed"]].map(function (f) {
        // Lengths with nothing to show are left out: fewer words in the bar (Home.kt).
        if (f[0] && homeFilter.fmt !== f[0] && !fmtHas[f[0]]) return null;
        return button({ class: "chip" + (homeFilter.fmt === f[0] ? " on" : ""), "data-key": "fmt-" + f[0],
          onclick: function () { setFilter("fmt", f[0]); } }, t(f[1]));
      }))));

    var days = [], byDay = {}, hiddenBy = {}, hiddenAll = 0;
    feed.matches.slice().sort(function (a, b) { return b.date - a.date; }).forEach(function (m) {
      if (homeFilter.league ? m.league !== homeFilter.league : prefs.leagues.indexOf(m.league) < 0) return;
      if (!teamShown(m)) return;
      var vs = homeFilter.fmt ? m.videos.filter(function (v) { return v.fmt === homeFilter.fmt; }) : m.videos;
      if (!vs.length) return;
      var k = homeFilter.league ? roundLabel(m) : dayKey(m.date);
      vs = vs.filter(visibleHere);
      if (!vs.length) { hiddenBy[k] = (hiddenBy[k] || 0) + 1; hiddenAll++; return; }
      var best = ranked({ league: m.league, videos: vs }, homeFilter.fmt)[0];
      if (!byDay[k]) { byDay[k] = []; days.push(k); }
      byDay[k].push([m, best]);
    });
    // Nations League: within a round (or a day), league A first, then B, C, D, newest first in each
    // (Clubs.kt byTier). Only the tiered games move, among their own places.
    days.forEach(function (k) {
      var g = byDay[k], at = [];
      g.forEach(function (x, i) { if (tierRank(x[0]) < 9) at.push(i); });
      var tiered = at.map(function (i) { return [g[i], i]; })
        .sort(function (a, b) { return tierRank(a[0][0]) - tierRank(b[0][0]) || a[1] - b[1]; });
      at.forEach(function (i, j) { g[i] = tiered[j][0]; });
    });
    // A long feed (four rounds a league) would slow a TV's browser: the last 7 days (on a league's page,
    // its last round) first, then older ones a chunk at a time.
    var more = homeFilter.more || 0, shown = days.length, nextFocus = null;
    if (homeFilter.league) shown = Math.min(days.length, 1 + more);
    else if (days.length) {
      var newest = byDay[days[0]][0][0].date, cutoff = Math.min(Date.now() / 1000, newest) - 7 * 86400 * (1 + more);
      shown = 0;
      while (shown < days.length && byDay[days[shown]][0][0].date >= cutoff) shown++;
      shown = Math.max(shown, 1);
    }
    if (shown < days.length) nextFocus = "m-" + byDay[days[shown]][0][0].id;
    days = days.slice(0, shown);
    if (!days.length) {
      var where = homeFilter.league ? leaguesByKey[homeFilter.league].name : t("your_leagues");
      var none = homeFilter.league && clubsOf(homeFilter.league) && !clubsOf(homeFilter.league).length;
      if (!hiddenAll) root.appendChild(el("div", { class: "empty" }, none ? t("clubs_empty", where) : t("no_highlights", where)));
    }
    // So that an empty or thin league (under 3 games) doesn't look broken: why, and the way back. N: the
    // games hidden in the rounds (days) shown, all of them when nothing is (Android's league rows).
    var cardsShown = 0, hiddenShown = 0;
    days.forEach(function (k) { cardsShown += byDay[k].length; hiddenShown += hiddenBy[k] || 0; });
    if (!days.length) hiddenShown = hiddenAll;
    if (hiddenShown && (!days.length || (homeFilter.league && cardsShown < 3))) root.appendChild(el("div", { class: "vpn-note hidden-here" },
      el("span", null, tn("hidden_here", hiddenShown)),
      button({ class: "btn ghost", "data-key": "to-intl", onclick: function () { setLocal(false); } }, t("hidden_here_action"))));
    days.forEach(function (k) {
      root.appendChild(el("h2", { class: "day" }, homeFilter.league ? k : dayLabel(byDay[k][0][0].date)));
      root.appendChild(el("div", { class: "grid" }, byDay[k].map(function (p) { return card(p[0], p[1], !homeFilter.league); })));
    });
    if (nextFocus) root.appendChild(el("div", { class: "load-more" },
      button({ class: "btn ghost", "data-key": "more", onclick: function () {
        homeFilter.more = more + 1;
        try { sessionStorage.setItem(STORE + ".filter", JSON.stringify(homeFilter)); } catch (e) { /* ignore */ }
        render();
        var first = document.querySelector('[data-key="' + nextFocus + '"]');
        if (first) first.focus();
      } }, t(homeFilter.league ? "web_more_rounds" : "web_more_days"))));
    root.appendChild(footer());
    return root;
  }

  /** "Teams · all" on a league's page, to the team picker; nothing for a league without a team list. */
  function teamsChip(league) {
    var lg = league && leaguesByKey[league];
    if (!lg || !(lg.teams || []).length) return null;
    var c = clubsOf(league);
    var label = t("clubs") + " · " + (!c ? t("clubs_all") : c.length ? t("clubs_count", c.length, lg.teams.length) : t("clubs_none"));
    return button({ class: "chip teams-chip icon-only" + (c ? " on" : ""), "data-key": "teams", "aria-label": label, title: label,
      onclick: function () { go("#/teams/" + encodeURIComponent(league)); } },
      el("span", { class: "ic", html: ICON.person }), el("span", { class: "tip", "aria-hidden": "true" }, label));
  }

  function teamsView() {
    var page = el("div", { class: "page" });
    page.appendChild(el("div", { class: "bar" },
      button({ class: "icon-btn", "aria-label": t("back"), "data-key": "back", html: ICON.back, onclick: back })));
    var lg = feed && leaguesByKey[view.league];
    page.appendChild(el("h1", null, t("clubs")));
    if (!lg) { page.appendChild(el("p", { class: "muted" }, feed ? view.league : t("loading"))); return page; }
    var all = (lg.teams || []).map(function (x) { return x[0]; });
    var c = clubsOf(lg.key);
    page.appendChild(el("p", { class: "muted" }, sportEmoji(lg.sport) + " " + lg.name));
    page.appendChild(el("div", { class: "team-acts" },
      button({ class: "chip" + (c ? "" : " on"), "data-key": "teams-all", onclick: function () { setClubs(lg.key, null); } }, t("clubs_all")),
      button({ class: "chip" + (c && !c.length ? " on" : ""), "data-key": "teams-none", onclick: function () { setClubs(lg.key, []); } }, t("clubs_none"))));
    page.appendChild(el("div", { class: "team-grid" }, (lg.teams || []).map(function (x) {
      var on = !c || c.indexOf(x[0]) >= 0;
      return button({ class: "team" + (on ? " on" : ""), "aria-pressed": on ? "true" : "false", "data-key": "t-" + x[0],
        onclick: function () {
          var now = (clubsOf(lg.key) || all).slice(), i = now.indexOf(x[0]);
          if (i >= 0) now.splice(i, 1); else now.push(x[0]);
          setClubs(lg.key, now);
        } }, el("span", { class: "tick", "aria-hidden": "true" }, on ? "✓" : ""), x[1]);
    })));
    return page;
  }

  function card(m, v, showLeague) {
    var lg = leaguesByKey[m.league] || { name: m.league, color: "#888" };
    var blocked = availableIn(v, prefs.country) === false;
    // The league's own channel goes unsaid: the picture and the row already name the league.
    var meta = source(v.src).official ? [] : [source(v.src).short || source(v.src).name];
    return button({ class: "card", "data-key": "m-" + m.id, onclick: function () { go("#/m/" + encodeURIComponent(m.id)); } },
      el("div", { class: "thumb" },
        thumbImg(v.id),
        v.dur ? el("span", { class: "dur" }, duration(v.dur)) : null,
        blocked ? el("span", { class: "lock", html: ICON.lock }) : null),
      el("div", { class: "txt" },
        el("div", { class: "league" }, el("time", { class: "kick" }, kickLabel(m)),
          showLeague ? [el("i", { style: "background:" + safeColor(lg.color) }), el("span", { class: "lname" }, lg.name)] : null),
        el("div", { class: "teams" }, m.home + " – " + m.away),
        youtubeOnly(v) ? el("div", { class: "yt-note" }, t("opens_youtube")) : null,
        // Opens in YouTube: that line alone, never cut (Android cards).
        meta.length && !youtubeOnly(v) ? el("div", { class: "meta" }, meta.join(" · ")) : null));
  }
  function safeColor(c) { return /^#[0-9A-Fa-f]{3,8}$/.test(c || "") ? c : "#888"; }

  function footer() {
    return el("div", { class: "foot" },
      feed ? el("span", null, t("web_updated", ago(feed.generated))) : null,
      el("a", { href: "../", class: "focusable" }, t("web_android")),
      el("a", { href: "https://github.com/atchoupitchou/ralenti", class: "focusable" }, t("web_source")));
  }

  // ---------- Game page and player ----------

  var player = { view: null, yt: null, current: null, list: [], ready: false, wantFull: false };
  var ytApi = null;
  function loadYouTubeApi() {
    if (ytApi) return ytApi;
    ytApi = new Promise(function (resolve) {
      if (window.YT && window.YT.Player) return resolve(window.YT);
      var prev = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = function () { if (prev) prev(); resolve(window.YT); };
      document.head.appendChild(el("script", { src: "https://www.youtube.com/iframe_api", async: true }));
    });
    return ytApi;
  }
  function destroyPlayer() {
    if (player.yt && player.yt.destroy) try { player.yt.destroy(); } catch (e) { /* gone */ }
    player = { view: null, yt: null, current: null, list: [], ready: false, wantFull: false };
  }
  function findMatch(id) {
    if (!feed) return null;
    for (var i = 0; i < feed.matches.length; i++) if (feed.matches[i].id === id) return feed.matches[i];
    return null;
  }

  function gameView() {
    var m = findMatch(view.id);
    var root = el("div", { class: "wrap" });
    var lg = m && leaguesByKey[m.league];
    root.appendChild(el("div", { class: "bar" },
      button({ class: "icon-btn", "aria-label": t("back"), "data-key": "back", html: ICON.back, onclick: back }),
      el("span", null, lg ? lg.name : "")));
    if (!m) {
      root.appendChild(el("div", { class: "empty" }, feed ? t("no_highlights", "") : (feedError ? t("feed_error", feedError) : t("loading"))));
      return root;
    }
    player.view = m.id;
    player.list = ranked(m);
    var here = player.list.filter(visibleHere);
    if (here.length) player.list = here;
    var first = null;
    for (var i = 0; i < player.list.length; i++) {
      if (availableIn(player.list[i], prefs.country) !== false && triable(player.list[i])) { first = player.list[i]; break; }
    }
    player.current = first || player.list[0];
    var stage = player.stageEl = el("div", { class: "stage", id: "stage" });
    player.infoEl = el("div", { id: "game-info" });
    player.listEl = el("div", { class: "versions", id: "versions" });
    root.appendChild(el("div", { class: "game" }, el("div", null, stage, player.infoEl), player.listEl));
    if (first) startPlayer(stage, first);
    else { var yo = youtubeOnly(player.current); showPoster(stage, player.current, yo ? t("web_only_yt", source(player.current.src).name) : t("web_none_here"), yo); }
    renderGameSide();
    return root;
  }

  /** The title, actions and versions: redrawn without touching the player. */
  function renderGameSide() {
    var m = findMatch(player.view); if (!m) return;
    var info = player.infoEl, list = player.listEl;
    if (!info || !list) return;
    var cur = player.current;
    info.textContent = ""; list.textContent = "";
    var noneHere = m.videos.every(function (v) { return availableIn(v, prefs.country) === false; });
    var playing = !(player.stageEl && player.stageEl.querySelector(".poster"));
    add(info, [
      el("h1", null, m.home + " – " + m.away),
      el("div", { class: "sub" }, el("time", { class: "kick" }, kickLabel(m)), player.list.length > 1 ? " · " + t("versions_n", player.list.length) : null),
      noneHere && (hasVpnOffers() || vpnState() === "on") ? el("div", { class: "vpn-note" },
        el("span", null, t("web_vpn_all_blocked", countryName(prefs.country))),
        button({ class: "btn ghost", "data-key": "to-vpn", onclick: function () { go("#/vpn"); } },
          vpnState() === "on" ? t("vpn_change_country") : t("vpn_headline"))) : null,
      el("div", { class: "actions" },
        TV ? null : button({ class: "btn ghost", "data-key": "full", onclick: fullscreen }, t("web_fullscreen")),
        playing ? el("a", { class: "btn ghost focusable", "data-key": "yt", href: "https://www.youtube.com/watch?v=" + cur.id, target: TV ? null : "_blank", rel: "noopener" }, t("web_open_youtube")) : null),
      TV && playing ? el("div", { class: "hint" }, t("web_remote")) : null
    ]);
    add(list, player.list.map(function (v, i) {
      var src = source(v.src), a = availableIn(v, prefs.country);
      return button({ class: "version" + (v.id === cur.id ? " on" : ""), "data-key": "v-" + v.id,
        onclick: function () { switchTo(v); } },
        el("div", { class: "thumb" }, thumbImg(v.id),
          v.dur ? el("span", { class: "dur" }, duration(v.dur)) : null),
        el("div", { class: "txt" },
          el("div", { class: "name" }, flag(src.country) + " " + (src.short || src.name),
            i === 0 && player.list.length > 1 && a !== false && triable(v) ? el("span", { class: "badge" }, t("best_for_you")) : null),
          el("div", { class: "meta" }, flag(langCountry(v.lang, src.country)) + " · " + fmtLabel(v.fmt) + " · " + ago(v.published)),
          a === false ? el("div", { class: "blocked" }, "🔒 " + (onlyFrom(v) ? t("blocked_only", onlyFrom(v)) : t("not_in", countryName(prefs.country)))) : null,
          youtubeOnly(v) ? el("div", { class: "yt-note" }, t("opens_youtube")) : null));
    }));
  }
  /** A flag for a language: the channel's own country when it speaks it, else the usual one. */
  function langCountry(lang, srcCountry) {
    var usual = { en: "GB", fr: "FR", es: "ES", de: "DE", it: "IT", pt: "PT", nl: "NL", tr: "TR", ar: "SA", th: "TH", vi: "VN" };
    var same = { en: ["GB", "US", "AU", "IE", "CA"], fr: ["FR", "BE", "CH", "CA"], es: ["ES", "MX", "AR", "LATAM"],
      de: ["DE", "AT", "CH"], pt: ["PT", "BR"], ar: ["SA", "AE", "QA"] };
    return (same[lang] || []).indexOf(srcCountry) >= 0 ? srcCountry : (usual[lang] || "INT");
  }

  /** "United States 🇺🇸", "France, Belgium, Switzerland", flags only past three; null when not a short list. */
  function onlyFrom(v) {
    var a = v.region && v.region.allowed;
    if (!a || !a.length) return null;
    if (a.length === 1) return countryName(a[0]) + " " + flag(a[0]);
    if (a.length <= 3) return a.map(countryName).join(", ");
    return a.slice(0, 12).map(flag).join(" ");
  }
  function showPoster(stage, v, msg, ytOnly) {
    stage = stage || player.stageEl; if (!stage) return;
    stage.textContent = "";
    stage.appendChild(el("div", { class: "poster" + (ytOnly ? " yt-only" : ""), style: "background-image:url(" + thumb(v.id) + ")" },
      msg ? el("div", { class: "msg" }, ytOnly ? el("a", { class: "btn focusable", "data-key": "poster-yt", href: "https://www.youtube.com/watch?v=" + v.id, target: TV ? null : "_blank", rel: "noopener" },
          el("span", { class: "ico", html: ICON.play }), t("web_watch_yt")) : null,
        el("div", { class: "why" }, msg),
        ytOnly ? null : el("div", null,
          el("a", { class: "btn focusable", "data-key": "poster-yt", href: "https://www.youtube.com/watch?v=" + v.id, target: TV ? null : "_blank", rel: "noopener" }, t("web_open_youtube"))))
        : el("div", { class: "play", html: ICON.play })));
  }

  function startPlayer(stage, v) {
    stage.textContent = "";
    var holder = el("div", { id: "yt" });
    stage.appendChild(holder);
    if (TV) stage.appendChild(button({ class: "shield", "data-key": "player", "aria-label": t("web_play"), onclick: togglePlay }));
    var forView = player.view;
    loadYouTubeApi().then(function (YT) {
      if (player.view !== forView || !document.getElementById("yt")) return;
      player.yt = new YT.Player("yt", {
        videoId: v.id,
        playerVars: { autoplay: 1, playsinline: 1, rel: 0, iv_load_policy: 3, cc_load_policy: 0,
          controls: TV ? 0 : 1, fs: TV ? 0 : 1, disablekb: TV ? 1 : 0, hl: UI, origin: location.origin },
        events: {
          onReady: function (e) { player.ready = true; e.target.playVideo(); },
          onError: function (e) { if (window.console) console.warn("YouTube error " + e.data + " on " + player.current.id); refused(e.data); }
        }
      });
    });
  }

  /** YouTube refused the current version here (2 bad id, 5 HTML5, 100 gone, 101/150/153 not embeddable or blocked). */
  function refused(code) {
    var v = player.current;
    markFailed(v.id, code);
    var next = null;
    for (var i = 0; i < player.list.length; i++) {
      var o = player.list[i];
      if (o.id !== v.id && triable(o) && availableIn(o, prefs.country) !== false) { next = o; break; }
    }
    if (next) { toast(t("player_other_version")); switchTo(next); }
    else { showPoster(null, v, code === 101 || code === 150 ? t("web_only_yt", source(v.src).name) : t("web_none_here"), code === 101 || code === 150); renderGameSide(); }
  }

  function switchTo(v) {
    player.current = v;
    var stage = player.stageEl;
    if (!triable(v)) {
      showPoster(stage, v, youtubeOnly(v) ? t("web_only_yt", source(v.src).name) : t("web_none_here"), youtubeOnly(v));
      player.yt = null;
    } else if (player.yt && player.ready && player.yt.loadVideoById) {
      player.yt.loadVideoById(v.id);
    } else {
      startPlayer(stage, v);
    }
    renderGameSide();
    window.scrollTo(0, 0);
  }

  function togglePlay() {
    var p = player.yt; if (!p || !p.getPlayerState) return;
    if (p.getPlayerState() === 1) p.pauseVideo(); else p.playVideo();
  }
  function seek(sec) {
    var p = player.yt; if (!p || !p.getCurrentTime) return;
    p.seekTo(Math.max(0, p.getCurrentTime() + sec), true);
  }
  function fullscreen() {
    var s = player.stageEl; if (!s) return;
    var req = s.requestFullscreen || s.webkitRequestFullscreen;
    if (req) { req.call(s); return; }
    // iPhone Safari has no element full screen: YouTube's own button does it (controls=1, fs=1).
    s.classList.toggle("full");
  }

  // ---------- Settings ----------

  /** Where a competition is played, for the league pickers (Places.kt): a continent, then a flag. */
  var ENGLAND = "\uD83C\uDFF4\uDB40\uDC67\uDB40\uDC62\uDB40\uDC65\uDB40\uDC6E\uDB40\uDC67\uDB40\uDC7F";
  var PLACES = {
    epl: ["europe", ENGLAND], laliga: ["europe", "ES"], seriea: ["europe", "IT"], bundesliga: ["europe", "DE"],
    ligue1: ["europe", "FR"], eredivisie: ["europe", "NL"], ligaportugal: ["europe", "PT"], superlig: ["europe", "TR"],
    ucl: ["europe", "EU"], uel: ["europe", "EU"], uecl: ["europe", "EU"], unl: ["europe", "EU"],
    betclicelite: ["europe", "FR"], euroleague: ["europe", "EU"], top14: ["europe", "FR"],
    championscup: ["europe", "EU"], challengecup: ["europe", "EU"], sixnations: ["europe", "EU"],
    nba: ["americas", "US"], mls: ["americas", "US"], ligamx: ["americas", "MX"], lpf: ["americas", "AR"],
    brasileirao: ["americas", "BR"], saudi: ["asia", "SA"], thaileague: ["asia", "TH"], vleague: ["asia", "VN"],
    aseancup: ["asia", "\uD83C\uDF0F"], nationschamp: ["world", "\uD83C\uDF0D"] };
  function placeOf(key) {
    var p = PLACES[key] || ["world", "\uD83C\uDF0D"];
    return { region: p[0], flag: p[1].length === 2 && /^[A-Z]+$/.test(p[1]) ? flag(p[1]) : p[1] };
  }
  var AMERICAS = "US CA MX BR AR CO CL PE UY PY BO EC VE CR PA GT HN SV NI DO CU PR JM".split(" ");
  var ASIA = "TH VN SA AE QA KW BH OM JO ID MY SG PH KH LA MM JP KR CN TW HK IN PK BD AU NZ".split(" ");
  /** The continents in the pickers' order: this device's own first (its country), the world-wide ones last. */
  function regionOrder() {
    var c = prefs.country || "", home = AMERICAS.indexOf(c) >= 0 ? "americas" : ASIA.indexOf(c) >= 0 ? "asia" : "europe";
    return [home].concat(["europe", "americas", "asia"].filter(function (r) { return r !== home; }), ["world"]);
  }

  /** The leagues by sport, then by continent (this device's first), each with its flag; a button per
   *  sport takes all its leagues (Settings.kt LeaguePicker). plain: a tick instead of the rank (the
   *  first visit doesn't talk about order). */
  function leagueChips(onChange, plain) {
    var groups = {}, order = [];
    (feed ? feed.leagues : []).forEach(function (l) {
      if (!groups[l.sport]) { groups[l.sport] = []; order.push(l.sport); }
      groups[l.sport].push(l);
    });
    var SPORTS = ["football", "basketball", "rugby"];  // as in the app; unknown sports last
    order.sort(function (a, b) { return (SPORTS.indexOf(a) + 99) % 99 - (SPORTS.indexOf(b) + 99) % 99; });
    var changed = function () { prefs.leaguesPicked = true; save(); onChange(); };
    return order.map(function (sport) {
      var inSport = groups[sport], all = inSport.every(function (l) { return prefs.leagues.indexOf(l.key) >= 0; });
      return [el("div", { class: "sport" }, el("span", null, sportEmoji(sport) + " " + t("sport_" + sport)),
          button({ class: "chip small", "data-key": "all-" + sport, onclick: function () {
            var keys = inSport.map(function (l) { return l.key; });
            if (all) prefs.leagues = prefs.leagues.filter(function (k) { return keys.indexOf(k) < 0; });
            else keys.forEach(function (k) { if (prefs.leagues.indexOf(k) < 0) prefs.leagues.push(k); });
            changed();
          } }, t(all ? "sport_none" : "sport_all"))),
        regionOrder().map(function (r) {
          var here = inSport.filter(function (l) { return placeOf(l.key).region === r; });
          if (!here.length) return null;
          return el("div", { class: "region" }, el("span", { class: "rname" }, t("region_" + r)),
            el("div", { class: "wrapchips" }, here.map(function (l) {
              var n = prefs.leagues.indexOf(l.key);
              return button({ class: "chip" + (n >= 0 ? " on" : ""), "data-key": "pick-" + l.key, onclick: function () {
                var i = prefs.leagues.indexOf(l.key);
                if (i >= 0) prefs.leagues.splice(i, 1); else prefs.leagues.push(l.key);
                changed();
              } }, el("span", { class: "n" + (n >= 0 ? "" : " off"), "aria-hidden": "true" },
                n < 0 ? "" : plain ? "✓" : followed().map(function (x) { return x.key; }).indexOf(l.key) + 1),
                el("span", { class: "fl", "aria-hidden": "true" }, placeOf(l.key).flag), l.name);
            })));
        })];
    });
  }
  function formatOptions(onChange) {
    return el("div", { class: "options" }, FORMATS.map(function (f) {
      return button({ class: "option" + (prefs.format === f ? " on" : ""), "data-key": "f-" + f,
        onclick: function () { prefs.format = f; save(); onChange(); } },
        el("b", null, t("tab_" + f) + " · " + t("len_" + f)), el("span", null, t("what_" + f)));
    }));
  }
  function languageOptions(onChange) {
    var langs = feed && feed.languages ? feed.languages : { en: "English" };
    return el("div", { class: "wrapchips" }, Object.keys(langs).map(function (code) {
      return button({ class: "chip" + (prefs.language === code ? " on" : ""), "data-key": "l-" + code,
        onclick: function () { prefs.language = code; save(); onChange(); } }, langs[code]);
    }));
  }

  function settingsView() {
    var page = el("div", { class: "page" });
    page.appendChild(el("div", { class: "bar" },
      button({ class: "icon-btn", "aria-label": t("back"), "data-key": "back", html: ICON.back, onclick: back })));
    page.appendChild(el("h1", null, t("settings")));
    if (!feed) { page.appendChild(el("p", { class: "muted" }, t("loading"))); return page; }

    page.appendChild(el("div", { class: "section" }, el("h2", null, t("leagues")), el("p", null, t("phone_leagues_h")), leagueChips(render)));
    var shown = followed();
    if (shown.length > 1) {
      page.appendChild(el("div", { class: "section" }, el("h2", null, t("order_title")),
        el("div", { class: "order" }, shown.map(function (l, i) {
          return el("div", { class: "row" },
            el("span", { class: "muted" }, i + 1), el("span", { class: "lbl" }, sportEmoji(l.sport) + " " + l.name),
            button({ class: "icon-btn", "data-key": "up-" + l.key, "aria-label": "↑", html: ICON.up, disabled: i === 0, onclick: function () { move(l.key, -1); } }),
            button({ class: "icon-btn", "data-key": "down-" + l.key, "aria-label": "↓", html: ICON.down, disabled: i === shown.length - 1, onclick: function () { move(l.key, 1); } }));
        }))));
    }
    page.appendChild(el("div", { class: "section" }, el("h2", null, t("fav_length")), formatOptions(render)));
    page.appendChild(el("div", { class: "section" }, el("h2", null, t("fav_lang")), el("p", null, t("onb_lang_h")), languageOptions(render)));

    var countries = COUNTRIES.slice();
    Object.keys(feed.sources || {}).forEach(function (k) { var c = feed.sources[k].country; if (c && c.length === 2 && countries.indexOf(c) < 0) countries.push(c); });
    if (prefs.country && countries.indexOf(prefs.country) < 0) countries.push(prefs.country);
    countries.sort(function (a, b) { return countryName(a).localeCompare(countryName(b), UI); });
    var detected = prefs.geo || localeCountry();
    var choice = prefs.countryChoice;
    var sel = el("select", { class: "focusable", "data-key": "country", onchange: function (e) { prefs.countryChoice = e.target.value; save(); render(); } },
      el("option", { value: "auto", selected: choice === "auto" },
        t("web_country_auto") + (detected ? " · " + flag(detected) + " " + countryName(detected) : "")),
      el("option", { value: "", selected: choice === "" }, t("web_country_unknown")),
      countries.map(function (c) { return el("option", { value: c, selected: c === choice }, flag(c) + " " + countryName(c)); }));
    page.appendChild(el("div", { class: "section" }, el("h2", null, t("web_country")), el("p", null, t("web_country_h")), sel));
    page.appendChild(el("div", { class: "section" }, el("h2", null, t("only_here")),
      el("div", { class: "options" }, [true, false].map(function (on) {
        var n = on ? blockedGames() : 0, facts = on
          ? [prefs.country ? flag(prefs.country) + " " + prefs.country : null, n ? tn("hidden_here", n) : null].filter(Boolean).join(" · ") : "";
        return button({ class: "option" + (prefs.onlyHere === on ? " on" : ""), "data-key": on ? "only-here-on" : "only-here-off",
          onclick: function () { setLocal(on); } },
          el("b", null, (on ? (prefs.country ? flag(prefs.country) : "\uD83D\uDCCD") : "\uD83C\uDF0D") + " " + t(on ? "only_here_on" : "only_here_off")),
          el("span", null, t(on ? "mode_local_h" : "mode_intl_h")), facts ? el("span", { class: "facts" }, facts) : null);
      }))));
    if (hasVpnOffers()) page.appendChild(el("div", { class: "section" }, el("h2", null, t("vpn_title")), el("p", null, t("web_vpn_intro")),
      button({ class: "btn ghost", "data-key": "to-vpn", onclick: function () { go("#/vpn"); } }, t("vpn_headline"))));
    page.appendChild(el("div", { class: "section" }, el("h2", null, t("reset_title")), el("p", null, t("reset_h")),
      button({ class: "btn ghost", "data-key": "reset", onclick: confirmReset }, t("reset_btn"))));
    page.appendChild(footer());
    return page;
  }
  /** The followed games that no version plays here: what "only here" hides (or would). */
  function blockedGames() {
    if (!feed || !prefs.country) return 0;
    return feed.matches.filter(function (m) {
      return prefs.leagues.indexOf(m.league) >= 0 && teamShown(m) &&
        m.videos.every(function (v) { return availableIn(v, prefs.country) === false; });
    }).length;
  }
  /** "Erase everything?": Cancel has the focus, so a double OK from a remote erases nothing. */
  function confirmReset() {
    var back = document.activeElement;
    var close = function () { document.removeEventListener("keydown", esc, true); box.remove(); if (back) back.focus(); };
    var esc = function (e) { if (e.key === "Escape" || e.key === "Backspace" || e.keyCode === 10009 || e.keyCode === 461) { e.preventDefault(); e.stopPropagation(); close(); } };
    var cancel = button({ class: "btn", "data-key": "reset-cancel", onclick: close }, t("cancel"));
    var box = el("div", { class: "modal", role: "dialog", "aria-modal": "true", "aria-labelledby": "reset-t" },
      el("div", { class: "modal-box" }, el("h2", { id: "reset-t" }, t("reset_confirm_t")), el("p", null, t("reset_confirm_h")),
        el("div", { class: "modal-acts" }, cancel,
          button({ class: "btn ghost danger", "data-key": "reset-ok", onclick: function () { close(); resetPrefs(); } }, t("reset_btn")))));
    app.appendChild(box);  // inside #app: the remote's arrows move between its buttons
    document.addEventListener("keydown", esc, true);
    cancel.focus();
  }
  /** Every choice back to a first visit's, the first-run questions included. What the device found
   *  (its country, the videos that don't play here) stays. */
  function resetPrefs() {
    var keep = { geo: prefs.geo, geoVpn: prefs.geoVpn, failed: prefs.failed };
    try { localStorage.removeItem(STORE); sessionStorage.removeItem(STORE + ".filter"); } catch (e) { /* ignore */ }
    for (var k in prefs) delete prefs[k];
    prefs.onboarded = false; prefs.leagues = DEFAULT_LEAGUES.slice(); prefs.format = "extended";
    prefs.language = defaultLanguage(); prefs.countryChoice = "auto"; prefs.clubs = {}; prefs.onlyHere = true;
    for (k in keep) prefs[k] = keep[k];
    homeFilter = { league: null, fmt: null };
    save(); countryLeagues();
    location.replace("#/welcome");
  }
  /** Swaps a league with its visible neighbour (Prefs.kt moveLeague). */
  function move(key, dir) {
    var shown = followed().map(function (l) { return l.key; });
    var i = shown.indexOf(key), j = i + dir;
    if (i < 0 || j < 0 || j >= shown.length) return;
    var other = shown[j];
    prefs.leagues = prefs.leagues.map(function (k) { return k === key ? other : k === other ? key : k; });
    save(); render();
  }

  // ---------- VPN (tv/.../ui/VpnScreen.kt) ----------

  var VPN_LOGOS = { nordvpn: 1, surfshark: 1, expressvpn: 1, protonvpn: 1, pia: 1 };
  var VPN_APPS = { android: "Android TV", fire: "Fire TV", apple: "Apple TV" };
  var PERKS = { unblock: 1, devices: 1, simple: 1, privacy: 1, cheap: 1 };
  /** The country of the device's time zone, for the main zones of the countries Ralenti covers. */
  var TZ_COUNTRY = (function () {
    var m = {}, list = {
      FR: "Europe/Paris", BE: "Europe/Brussels", LU: "Europe/Luxembourg", MC: "Europe/Monaco", CH: "Europe/Zurich",
      GB: "Europe/London", IE: "Europe/Dublin", DE: "Europe/Berlin", AT: "Europe/Vienna", ES: "Europe/Madrid Atlantic/Canary Africa/Ceuta",
      PT: "Europe/Lisbon Atlantic/Madeira Atlantic/Azores", IT: "Europe/Rome", NL: "Europe/Amsterdam", TR: "Europe/Istanbul",
      PL: "Europe/Warsaw", CZ: "Europe/Prague", SE: "Europe/Stockholm", NO: "Europe/Oslo", DK: "Europe/Copenhagen",
      FI: "Europe/Helsinki", GR: "Europe/Athens", RO: "Europe/Bucharest", HU: "Europe/Budapest", RS: "Europe/Belgrade",
      HR: "Europe/Zagreb", UA: "Europe/Kiev Europe/Kyiv", MA: "Africa/Casablanca", DZ: "Africa/Algiers", TN: "Africa/Tunis",
      SN: "Africa/Dakar", CI: "Africa/Abidjan", CM: "Africa/Douala", NG: "Africa/Lagos", EG: "Africa/Cairo",
      SA: "Asia/Riyadh", AE: "Asia/Dubai", QA: "Asia/Qatar", IN: "Asia/Kolkata Asia/Calcutta", JP: "Asia/Tokyo", VN: "Asia/Ho_Chi_Minh Asia/Saigon",
      AU: "Australia/Sydney Australia/Melbourne Australia/Brisbane Australia/Perth Australia/Adelaide",
      CA: "America/Toronto America/Montreal America/Vancouver America/Edmonton America/Winnipeg America/Halifax",
      US: "America/New_York America/Chicago America/Denver America/Los_Angeles America/Phoenix America/Anchorage Pacific/Honolulu America/Detroit",
      MX: "America/Mexico_City", BR: "America/Sao_Paulo", AR: "America/Argentina/Buenos_Aires America/Buenos_Aires",
      CO: "America/Bogota", CL: "America/Santiago", PE: "America/Lima" };
    for (var cc in list) list[cc].split(" ").forEach(function (z) { m[z] = cc; });
    return m;
  })();
  /** "on": the connection looks like a VPN's (the provider says so, or the device's time zone is in
   *  another country); "off": it doesn't; null: can't tell (no country yet, or a country picked by hand). */
  function vpnState() {
    if (prefs.countryChoice !== "auto" || !prefs.geo) return null;
    if (prefs.geoVpn === true) return "on";
    var zone = null;
    try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone; } catch (e) { /* old browser */ }
    var home = zone && TZ_COUNTRY[zone];
    if (home && home !== prefs.geo) return "on";
    return home || prefs.geoVpn === false ? "off" : null;
  }
  function hasVpnOffers() { return !!(feed && feed.vpns && feed.vpns.offers && feed.vpns.offers.length); }
  function httpsUrl(u) { return typeof u === "string" && /^https:\/\/[^\s"<>]+$/.test(u) ? u : null; }
  /** "2026-12" -> "décembre 2026" in the page's language. */
  function monthName(yyyyMm) {
    var m = /^(\d{4})-(\d{2})$/.exec(yyyyMm || "");
    if (!m) return yyyyMm || "";
    try { return new Date(+m[1], +m[2] - 1, 1).toLocaleDateString(UI, { month: "long", year: "numeric" }); } catch (e) { return yyyyMm; }
  }
  /** The countries where most versions of the followed leagues blocked here would play (from allow lists). */
  function unlockCountries() {
    if (!prefs.country || !feed) return [];
    var count = {};
    feed.matches.forEach(function (m) {
      if (prefs.leagues.indexOf(m.league) < 0) return;
      m.videos.forEach(function (v) {
        if (availableIn(v, prefs.country) !== false || !v.region || !v.region.allowed) return;
        v.region.allowed.forEach(function (c) { if (/^[A-Z]{2}$/.test(c)) count[c] = (count[c] || 0) + 1; });
      });
    });
    return Object.keys(count).sort(function (a, b) { return count[b] - count[a]; }).slice(0, 3)
      .map(function (c) { return [c, count[c]]; });
  }

  function offerCard(o, i) {
    var link = httpsUrl(o.affiliate) || httpsUrl(o.url);
    var affiliate = !!httpsUrl(o.affiliate);
    var facts = [];
    if (o.tv && o.tv.length) facts.push(t("vpn_apps", o.tv.map(function (k) { return VPN_APPS[k] || k; }).join(" · ")));
    if (typeof o.devices === "number") facts.push(o.devices === 0 ? t("vpn_unlimited") : t("vpn_devices", o.devices));
    if (o.countries) facts.push(t("vpn_countries", o.countries));
    if (o.refund_days) facts.push(t("vpn_refund", o.refund_days));
    if (o.free_tier) facts.push(t("vpn_free_limited"));
    var price = typeof o.price === "number"
      ? o.price.toLocaleString(UI, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : null;
    return el("div", { class: "offer" + (i === 0 ? " pick" : "") },
      i === 0 ? el("span", { class: "badge pick-badge" }, "★ " + t("vpn_pick")) : null,
      el("div", { class: "head" },
        VPN_LOGOS[o.key] ? el("img", { src: "vpn/" + o.key + ".png", alt: "", width: 52, height: 52 })
          : el("span", { class: "logo-letter" }, String(o.name || "?").charAt(0)),
        el("div", null, el("b", null, o.name), PERKS[o.perk] ? el("span", null, t("perk_" + o.perk)) : null)),
      price ? el("div", { class: "price" }, el("span", { class: "display" }, price),
        el("span", null, " " + t("vpn_per_month", "").trim()), el("small", null, t("vpn_long_plan"))) : null,
      typeof o.speed === "number" ? el("div", { class: "speed" }, el("span", null, t("vpn_speed")),
        [1, 2, 3].map(function (n) { return el("i", { class: n <= o.speed ? "on" : "" }); })) : null,
      el("ul", { class: "facts" }, facts.map(function (f) { return el("li", null, f); })),
      link ? el("a", { class: "btn focusable", "data-key": "offer-" + o.key, href: link, target: "_blank",
        rel: affiliate ? "sponsored noopener" : "noopener" }, t("web_vpn_see")) : null,
      el("div", { class: "fine" }, t(affiliate ? "vpn_affiliate" : "vpn_official")));
  }

  function vpnView() {
    var page = el("div", { class: "page vpn" });
    page.appendChild(el("div", { class: "bar" },
      button({ class: "icon-btn", "aria-label": t("back"), "data-key": "back", html: ICON.back, onclick: back })));
    var on = vpnState() === "on";
    page.appendChild(el("h1", null, on ? t("vpn_change_country") : t("vpn_headline")));
    if (on) page.appendChild(el("p", { class: "lead" }, t("web_vpn_on_intro")));
    else {
      page.appendChild(el("p", { class: "lead" }, t("web_vpn_most")));
      page.appendChild(el("p", { class: "muted" }, t("web_vpn_intro")));
    }
    if (prefs.country) page.appendChild(el("p", { class: "where-now" + (vpnState() ? " " + vpnState() : "") },
      t("web_vpn_you_are", flag(prefs.country) + " " + countryName(prefs.country))
      + (vpnState() ? " · " + t(on ? "vpn_state_on" : "vpn_state_off") : "")));
    if (TV && !on) page.appendChild(el("p", { class: "hint" }, t("web_vpn_tv")));
    if (!feed) { page.appendChild(el("p", { class: "muted" }, t("loading"))); return page; }

    var where = unlockCountries();
    if (where.length) page.appendChild(el("div", { class: "section" }, el("h2", null, t("vpn_on_where")),
      el("p", null, on ? t("web_vpn_on_where_h") : t("web_vpn_where_h")),
      el("div", { class: "wrapchips" }, where.map(function (w) {
        return el("span", { class: "chip static" }, flag(w[0]) + " " + countryName(w[0]), el("span", { class: "more" }, tn("vpn_on_more", w[1])));
      }))));
    else if (on) page.appendChild(el("p", { class: "muted" }, t("web_vpn_on_nothing")));
    if (!hasVpnOffers()) { if (!on) page.appendChild(el("p", { class: "muted" }, t("vpn_none"))); return page; }
    // With a VPN already on, the offers stay folded: a small link, not the page.
    if (on) {
      page.appendChild(el("details", { class: "offers-fold" }, el("summary", { class: "focusable", tabindex: "0" }, t("web_vpn_offers")),
        el("div", { class: "offers" }, feed.vpns.offers.map(offerCard))));
      return page;
    }
    page.appendChild(el("div", { class: "offers" }, feed.vpns.offers.map(offerCard)));
    page.appendChild(el("p", { class: "muted small" }, t("vpn_on_back")));
    if (feed.vpns.checked) page.appendChild(el("p", { class: "muted small" }, t("vpn_checked", monthName(feed.vpns.checked))));
    return page;
  }

  // ---------- First run ----------

  var onbFrom = null; // the step shown last: where the bar starts from and which way the step slides in
  function onbDone() { prefs.onboarded = true; save(); location.replace("#/"); }
  /** Local (what YouTube shows in your country) or international (every country, a VPN for the rest).
   *  A tile chooses and moves on (Settings.kt ModePicker). */
  function modeOptions(onPick) {
    return el("div", { class: "options mode-opts" }, [[true, "only_here_on", "mode_local_h"], [false, "only_here_off", "mode_intl_h"]].map(function (o) {
      return button({ class: "option" + (prefs.onlyHere === o[0] ? " on" : ""), "data-key": o[0] ? "mode-local" : "mode-intl",
        onclick: function () { prefs.onlyHere = o[0]; save(); onPick(); } },
        el("b", null, (o[0] ? (prefs.country ? flag(prefs.country) : "\uD83D\uDCCD") : "\uD83C\uDF0D") + " " + t(o[1])), el("span", null, t(o[2])));
    }));
  }
  /** First run, as on Android TV (0.10.0): 0 local or international, 1 ready (watch, or customize first),
   *  2-4 leagues, length, language. */
  function welcomeView() {
    var step = view.step || 0, from = onbFrom;
    onbFrom = step;
    var moved = from !== null && from !== step;
    var custom = step >= 2, n = step - 1;  // customizing: 1 to 3
    var shell = el("div", { class: "onb" + (custom ? "" : " intro") });
    var fill = null;
    if (custom) {
      var pct = function (k) { return Math.round(Math.max(k, 0) / 3 * 100); };
      fill = el("i", { style: "width:" + pct(moved && from >= 2 ? from - 1 : n) + "%" });
      if (moved) requestAnimationFrame(function () { requestAnimationFrame(function () { fill.style.width = pct(n) + "%"; }); });
    }
    shell.appendChild(el("div", { class: "onb-top" },
      step > 0
        ? button({ class: "icon-btn", "aria-label": t("back"), "data-key": "prev", html: ICON.back, onclick: function () { history.back(); } })
        : el("img", { class: "onb-logo", src: "../assets/logo.svg", alt: "Ralenti" }),
      custom ? el("div", { class: "onb-bar", role: "progressbar", "aria-valuemin": "0", "aria-valuemax": "3", "aria-valuenow": String(n),
        "aria-label": t("step_n", n, 3) }, fill) : el("div", { class: "onb-space" }),
      el("span", { class: "onb-count", "aria-hidden": "true" }, custom ? n + " / 3" : "")));
    var body = el("div", { class: "onb-body" + (moved ? (step > from ? " fwd" : " back") : "") });
    var foot = el("div", { class: "onb-foot" });
    if (step === 0) {
      add(body, [el("p", { class: "lead" }, t("intro_sub")), el("h1", null, t("mode_t")),
        modeOptions(function () { go("#/welcome/1"); })]);
    } else if (step === 1) {
      add(body, [el("h1", null, t("ready_t")), el("p", { class: "lead" }, t("ready_h"))]);
      add(foot, [button({ class: "btn", "data-key": "go-watch", onclick: onbDone }, t("go_watch")),
        button({ class: "btn ghost", "data-key": "go-customize", onclick: function () { go("#/welcome/2"); } }, t("go_customize"))]);
    } else {
      var keys = [null, null, "onb_leagues", "onb_length", "onb_lang"][step];
      add(body, [el("h1", null, t(keys + "_t")), el("p", { class: "hint" }, t(keys + "_h"))]);
      if (!feed) body.appendChild(el("p", { class: "muted" }, feedError ? t("feed_error", feedError) : t("loading")));
      else add(body, step === 2 ? el("div", { class: "onb-leagues" }, leagueChips(render, true)) : step === 3 ? formatOptions(render) : languageOptions(render));
      var stuck = step === 2 && feed && !followed().length;
      add(foot, [button({ class: "btn" + (stuck ? " dim" : ""), "data-key": "next", "aria-disabled": stuck ? "true" : null,
        onclick: function () { if (stuck) return; if (step < 4) go("#/welcome/" + (step + 1)); else onbDone(); } },
        t(step < 4 ? "next" : "start_watching")),
        el("span", { class: "onb-err", role: "status" }, stuck ? t("pick_one_league") : "")]);
    }
    shell.appendChild(body);
    shell.appendChild(foot);
    return shell;
  }

  // ---------- Remote control: arrows move the focus, OK clicks, Back goes back ----------

  function focusables() {
    var scope = app.querySelector(".modal") || app;  // a window open: only its buttons
    return [].slice.call(scope.querySelectorAll(".focusable")).filter(function (e) {
      if (e.disabled) return false;
      var r = e.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    });
  }
  function focusFirst() {
    // In order of preference (one selector list would pick whichever comes first on the page).
    var order = [".card", ".shield", ".chip.on", ".option.on", ".btn", ".focusable"];
    for (var i = 0; i < order.length; i++) {
      var pick = app.querySelector(order[i]);
      if (pick) { pick.focus({ preventScroll: true }); return; }
    }
  }
  function moveFocus(dir) {
    var cur = document.activeElement;
    var list = focusables();
    if (!cur || list.indexOf(cur) < 0) { focusFirst(); return; }
    var a = cur.getBoundingClientRect();
    var ax = a.left + a.width / 2, ay = a.top + a.height / 2;
    var best = null, bestScore = Infinity;
    list.forEach(function (e) {
      if (e === cur) return;
      var b = e.getBoundingClientRect();
      var bx = b.left + b.width / 2, by = b.top + b.height / 2;
      // Gaps between the edges (0 when the two overlap on that axis); centres only break ties.
      var gx = Math.max(0, b.left - a.right, a.left - b.right), gy = Math.max(0, b.top - a.bottom, a.top - b.bottom);
      var main, side, off;
      if (dir === "left") { if (b.right > a.left + 1) return; main = gx; side = gy; off = Math.abs(by - ay); }
      else if (dir === "right") { if (b.left < a.right - 1) return; main = gx; side = gy; off = Math.abs(by - ay); }
      else if (dir === "up") { if (b.bottom > a.top + 1) return; main = gy; side = gx; off = Math.abs(bx - ax); }
      else { if (b.top < a.bottom - 1) return; main = gy; side = gx; off = Math.abs(bx - ax); }
      var score = main + side * 1.5 + off * 0.1;
      if (score < bestScore) { bestScore = score; best = e; }
    });
    if (best) {
      best.focus({ preventScroll: true });
      best.scrollIntoView({ block: "nearest", inline: "nearest" });
      var r = best.getBoundingClientRect();
      // Keep the sticky filters from hiding a card scrolled to the top.
      if (r.top < 140 && !best.classList.contains("chip")) window.scrollBy(0, r.top - 160);
    }
  }
  // ---------- Flexbox gap where the browser lacks it (Chromium < 84: Samsung TVs before 2022, Tizen 5.5 / 6.0) ----------

  var flexGap = (function () {
    var d = document.createElement("div");
    d.style.cssText = "display:flex;flex-direction:column;row-gap:1px;position:absolute";
    d.appendChild(document.createElement("div")); d.appendChild(document.createElement("div"));
    document.documentElement.appendChild(d);
    var ok = d.scrollHeight === 1;
    d.parentNode.removeChild(d);
    return ok;
  })();
  /** The gap of each flex box as margins on its children: before each one in a row, under each one
   *  in a column, and right and under each one when rows wrap. Margins set in the stylesheet stay. */
  function gapFallback(root) {
    if (flexGap) return;
    var all = [root].concat([].slice.call(root.querySelectorAll("*")));
    for (var i = 0; i < all.length; i++) {
      var box = all[i], cs = getComputedStyle(box);
      if (cs.display !== "flex" && cs.display !== "inline-flex") continue;
      var cg = parseFloat(cs.columnGap) || 0, rg = parseFloat(cs.rowGap) || 0;
      if (!cg && !rg) continue;
      var col = cs.flexDirection.indexOf("column") === 0, wrap = cs.flexWrap !== "nowrap";
      var kids = [].filter.call(box.children, function (k) { return getComputedStyle(k).position !== "absolute" && getComputedStyle(k).display !== "none"; });
      kids.forEach(function (k, j) {
        var ks = getComputedStyle(k);
        var set = function (side, v) { if (v && !parseFloat(ks["margin" + side]) && ks["margin" + side] !== "auto") k.style["margin" + side] = v + "px"; };
        if (col) { if (j) set("Top", rg); }
        else if (wrap) { if (j < kids.length - 1) set("Right", cg); set("Bottom", rg); }
        else if (j) set("Left", cg);
      });
      // Wrapped rows: the last row's margin taken back, so the box is no taller than with gap.
      if (!col && wrap && rg && kids.length && !box.style.marginBottom) box.style.marginBottom = (parseFloat(cs.marginBottom) || 0) - rg + "px";
    }
  }
  if (!flexGap) new MutationObserver(function (ms) {
    // Each box once, a box inside another already done skipped.
    var boxes = [];
    ms.forEach(function (m) { if (m.addedNodes.length && boxes.indexOf(m.target) < 0) boxes.push(m.target); });
    boxes.forEach(function (b) {
      if (!b.isConnected || boxes.some(function (o) { return o !== b && o.contains(b); })) return;
      gapFallback(b);
    });
  }).observe(document.getElementById("app"), { childList: true, subtree: true });

  // ---------- On a TV: the focus never lost, the pointer moves it, and back from YouTube where you were ----------

  var lastKey = 0;
  document.addEventListener("keydown", function () { lastKey = Date.now(); }, true);
  if (TV) {
    // A click on nothing, or the focused button redrawn away: the ring comes back at once.
    document.addEventListener("focusout", function () {
      setTimeout(function () {
        var a = document.activeElement;
        if (document.hidden || (a && a !== document.body && a !== document.documentElement)) return;
        if (!resumeFocus(true)) focusFirst();
      }, 50);
    });
    document.addEventListener("focusin", function (e) {
      var k = e.target && e.target.getAttribute && e.target.getAttribute("data-key");
      if (k) lastFocusKey = k;
    });
    // Samsung's pointer mode: what the pointer is on takes the focus, so the arrows go on from there.
    // Not while keys are pressed (the page scrolling under a still pointer).
    document.addEventListener("mousemove", function (e) {
      if (Date.now() - lastKey < 800) return;
      var f = e.target && e.target.closest && e.target.closest(".focusable");
      if (f && f !== document.activeElement && focusables().indexOf(f) >= 0) f.focus({ preventScroll: true });
    });
    // Leaving for YouTube in the same tab: the page, button and scroll to come back to.
    window.addEventListener("pagehide", function () {
      try { sessionStorage.setItem(STORE + ".resume", JSON.stringify({ hash: location.hash || "#/", key: lastFocusKey, y: window.scrollY })); } catch (e) { /* ignore */ }
    });
    window.addEventListener("pageshow", function (e) { if (e.persisted) resumeFocus(); });
  }
  /** Back from YouTube (or the focus lost): the button it was on, if this page has it. */
  function resumeFocus(lost) {
    var want = null, y = null;
    if (lost) want = lastFocusKey;
    else try {
      var r = JSON.parse(sessionStorage.getItem(STORE + ".resume") || "null");
      if (r && r.hash === (location.hash || "#/")) { want = r.key; y = r.y; }
    } catch (e) { /* ignore */ }
    var t = want && app.querySelector('[data-key="' + want + '"]');
    if (!t || focusables().indexOf(t) < 0) return false;
    if (y != null) window.scrollTo(0, y);
    t.focus({ preventScroll: y != null });
    if (!lost) try { sessionStorage.removeItem(STORE + ".resume"); } catch (e) { /* ignore */ }
    return true;
  }

  var BACK_KEYS = { 10009: 1, 461: 1, 8: 1, 27: 1, 166: 1 };  // Tizen, webOS, Backspace, Escape, BrowserBack
  document.addEventListener("keydown", function (e) {
    var tag = (e.target && e.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA") return;
    var k = e.key, code = e.keyCode;
    var onPlayer = document.activeElement && document.activeElement.classList.contains("shield");
    if (onPlayer && (k === "ArrowLeft" || code === 37)) { seek(-10); e.preventDefault(); return; }
    if (onPlayer && (k === "ArrowRight" || code === 39)) { seek(10); e.preventDefault(); return; }
    if (code === 415 || code === 19 || code === 10252 || k === "MediaPlayPause" || k === " " && onPlayer) { togglePlay(); e.preventDefault(); return; }
    if (code === 412) { seek(-10); return; }
    if (code === 417) { seek(10); return; }
    if (tag === "SELECT" && (code === 38 || code === 40)) return;  // the list itself
    var dir = { 37: "left", 38: "up", 39: "right", 40: "down" }[code];
    if (dir && (TV || document.activeElement !== document.body)) {
      if (TV || e.target.classList.contains("focusable")) { moveFocus(dir); e.preventDefault(); }
      return;
    }
    if (BACK_KEYS[code] || k === "GoBack" || k === "BrowserBack") {
      if (code === 8 && tag === "SELECT") return;
      if (back()) e.preventDefault();
    }
  });

  // ---------- Start ----------

  try { var cached = sessionStorage.getItem(STORE + ".feed"); if (cached) setFeed(JSON.parse(cached)); } catch (e) { /* ignore */ }
  var first = route();
  if (first) { first.key = location.hash || "#/"; view = first; render(); if (TV && !resumeFocus()) focusFirst(); }
  loadFeed(); loadGeo();
  // Fresh highlights when coming back to the tab, at most every five minutes.
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) return;
    loadGeo();  // a VPN switched on or off meanwhile: the country follows
    if (Date.now() - lastLoad > 5 * 60 * 1000) loadFeed();
  });
})();
