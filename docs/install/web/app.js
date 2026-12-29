/*
 * Ralenti on the web, two apps from this file (web/build.py): ralenti.app/web for phones and computers
 * (the feed by day, a game page with the player and its versions, the first-run questions, the
 * settings) and ralenti.app/tv for TVs, screen for screen as Android TV. Mirrors the Android app (tv/),
 * with the same ranking. Plain ES2017 without modules, so TV browsers from Tizen 4 / webOS 4 run it.
 */
(function () {
  "use strict";

  // ---------- Platform ----------

  var UA = navigator.userAgent;
  // Which of the two apps this is (web/build.py writes it in index.html); without it, the device decides.
  var TV = window.RALENTI_APP ? window.RALENTI_APP === "tv"
    : /Tizen|Web0S|webOS|SMART-TV|SmartTV|NetCast|BRAVIA|HbbTV|CrKey|AFT/i.test(UA) || /[?&]tv=1/.test(location.search);
  if (TV) document.documentElement.classList.add("tv");
  // A mouse or a trackpad (a computer): "click", not "touch".
  var MOUSE = !TV && !!(window.matchMedia && matchMedia("(hover: hover) and (pointer: fine)").matches);
  // Inside the Samsung TV app (web/tizen): the frame opens the YouTube app and leaves the app.
  var SHELL = /[?&]shell=tizen/.test(location.search) && window.parent !== window;
  function toShell(msg) { window.parent.postMessage(msg, "*"); }
  var FEED_URL = "../feed.json";
  var STORE = "ralenti.web";
  var VIDEO_ID = /^[A-Za-z0-9_-]{11}$/;
  var FORMATS = ["short", "extended", "condensed"];
  // Ready-made league lists (Presets.kt). The feed's own lists win (a league added to the catalogue
  // joins its presets without an update); these serve until it is loaded. "custom": the user's own, frozen.
  var PRESETS = ["essential", "scout", "all"], CUSTOM = "custom";
  var BUILT_IN = {
    essential: ["epl", "laliga", "seriea", "bundesliga", "ligue1", "ucl"],
    scout: ["epl", "laliga", "seriea", "bundesliga", "ligue1", "ucl", "eredivisie", "ligaportugal", "superlig",
      "proleague", "gsl", "uel", "uecl", "unl", "saudi", "j1", "mls", "ligamx", "brasileirao", "lpf"] };
  /** What 0.10 and earlier picked on a first visit (by the browser's languages, then the connection's
   *  country): a saved list still equal to one of them was never chosen (Presets.kt legacyDefault). */
  function legacyDefaults(geo) {
    var byLang = { fr: ["ligue1", "ucl", "top14"], en: ["epl", "ucl"], de: ["bundesliga", "ucl"],
      es: ["laliga", "ucl"], it: ["seriea", "ucl"], pt: ["ligaportugal", "ucl"], nl: ["eredivisie", "ucl"],
      tr: ["superlig", "ucl"], ar: ["saudi", "ucl"], th: ["thaileague", "epl", "ucl"], vi: ["vleague", "epl", "ucl"] };
    var byCountry = { MX: ["ligamx", "laliga", "ucl"], AR: ["lpf", "laliga", "ucl"], BR: ["brasileirao", "ucl"],
      US: ["mls", "epl", "ucl"] };
    var l = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "en"], lang = byLang.en;
    for (var i = 0; i < l.length; i++) { var c = String(l[i]).slice(0, 2).toLowerCase(); if (byLang[c]) { lang = byLang[c]; break; } }
    return [lang, byCountry[geo], geo === "US" ? ["ligamx", "mls"] : null].filter(Boolean);
  }
  var HOME_FIRST = { US: 1, CA: 1 };
  var BUILT_IN_HOME = { GB: ["epl", "facup", "championship", "scotprem"], ES: ["laliga", "copadelrey"], IT: ["seriea", "coppaitalia"], DE: ["bundesliga", "pokal"], FR: ["ligue1", "cdf"],
    TH: ["thaileague"], VN: ["vleague"], ID: ["idsl"], MX: ["ligamx"], US: ["nfl", "nba", "nhl", "mlb", "mls"], CA: ["nfl", "nba", "nhl", "mlb", "mls"], BR: ["brasileirao"], AR: ["lpf"],
    PT: ["ligaportugal"], NL: ["eredivisie"], TR: ["superlig"], SA: ["saudi"], BE: ["proleague"], GR: ["gsl"], JP: ["j1"] };
  var FEED_LANGS = ["en", "fr", "es", "de", "it", "pt", "nl", "tr", "ar", "th", "vi", "el"];
  // Countries offered in Settings, besides those the feed's channels come from.
  var COUNTRIES = ["FR", "BE", "CH", "LU", "MC", "GB", "IE", "DE", "AT", "ES", "PT", "IT", "NL",
    "GR", "US", "CA", "BR", "MX", "AR", "TR", "SA", "AE", "MA", "DZ", "TN", "AU", "JP", "TH", "VN"];

  // ---------- Texts ----------

  var ALL = window.RALENTI_STRINGS || {};
  function browserLangs() { return navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "en"]; }
  var CHOSEN_UI = (function () { try { return JSON.parse(localStorage.getItem(STORE) || "{}").uiLang || null; } catch (e) { return null; } })();
  var AUTO_UI = (function () {
    var l = browserLangs();
    for (var i = 0; i < l.length; i++) {
      if (/^pt-br/i.test(l[i]) && ALL["pt-BR"]) return "pt-BR";
      // Traditional Chinese for Taiwan, Hong Kong and Macau; a browser in Simplified Chinese (zh-CN) stays in English.
      if (/^zh-(hant|tw|hk|mo)/i.test(l[i]) && ALL["zh-Hant"]) return "zh-Hant";
      var c = String(l[i]).slice(0, 2).toLowerCase(); if (c === "in") c = "id";  // Indonesian's old code, still given by some Android browsers
      if (ALL[c]) return c;
    }
    return "en";
  })();
  var UI = CHOSEN_UI && ALL[CHOSEN_UI] ? CHOSEN_UI : AUTO_UI;
  document.documentElement.lang = UI;
  /** Arabic: written right to left (app.css's mirror, made by rtl_css.py); digits stay Latin, as team names. */
  var RTL = /^(ar|he|fa|ur)$/.test(UI);
  document.documentElement.dir = RTL ? "rtl" : "ltr";
  var LOC = RTL ? UI + "-u-nu-latn" : UI;
  /** « Voir tout → » points forward, whichever way the language runs (‹ › need nothing: browsers mirror them). */
  var FWD = RTL ? " ←" : " →";
  /** How far a row is scrolled from its start (right to left: browsers count scrollLeft three ways). */
  var RTL_SCROLL = !RTL ? "ltr" : (function () {
    var d = document.createElement("div"), c = document.createElement("div");
    d.dir = "rtl"; d.style.cssText = "position:absolute;top:-99px;width:4px;height:1px;overflow:scroll";
    c.style.cssText = "width:8px;height:1px"; d.appendChild(c); document.documentElement.appendChild(d);
    var kind = d.scrollLeft > 0 ? "default" : (d.scrollLeft = 1, d.scrollLeft === 0 ? "negative" : "reverse");
    d.parentNode.removeChild(d);
    return kind;
  })();
  /** A Latin name inside an Arabic line, kept whole: « CANAL+ » would otherwise read « +CANAL » (FSI … PDI, as <bdi>). */
  function bidiName(name) { return RTL && name && name.charAt(0) !== "\u2068" ? "\u2068" + name + "\u2069" : name; }
  function fromStart(el) {
    var x = el.scrollLeft, max = el.scrollWidth - el.clientWidth;
    return RTL_SCROLL === "negative" ? -x : RTL_SCROLL === "default" ? max - x : x;
  }
  var TXT = ALL[UI] || ALL.en || {};

  /** « Indisponible ici » inside a line: « … · indisponible ici ». */
  function lowerFirst(str) { return str ? str.charAt(0).toLocaleLowerCase(UI) + str.slice(1) : str; }
  /** t("not_in", "France"): {1}, {2}… replaced. */
  function t(key) {
    var s = TXT[key]; if (s == null) s = (ALL.en || {})[key]; if (s == null) return key;
    var args = arguments;
    return String(s).replace(/\{(\d)\}/g, function (_, n) { return args[+n]; });
  }
  /** « en France », « aux États-Unis »: the country's "in" form in the app's language, or null. */
  function inPlace(cc) { return (TXT._in || {})[cc || prefs.country || ""] || null; }
  /** « Indisponible en France » / « Indisponible · 🇨🇮 CI » (country_in.json, a form per language). */
  function notInHere(cc) {
    cc = cc || prefs.country || "";
    if (!cc) return t("not_here");
    var f = (TXT._in || {})[cc];
    return f ? t("not_in_place", f) : tWith("not_in_code", [flag(cc), " " + cc]);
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
  /** The language whose highlights come first: the one chosen, else the app's. */
  function favLang() { return prefs.language || (UI === "pt-BR" ? "pt" : UI); }
  function defaultLanguage() {
    var l = browserLangs();
    for (var i = 0; i < l.length; i++) { var c = String(l[i]).slice(0, 2).toLowerCase(); if (FEED_LANGS.indexOf(c) >= 0) return c; }
    return "en";
  }
  var prefs = (function () {
    // countryChoice: "auto" (geo.ralenti.app, else the browser's locale), "" (unknown) or a code.
    var d = { onboarded: false, banner: false, preset: "essential", leagues: BUILT_IN.essential.slice(), customLeagues: [], format: "extended", language: null, uiLang: null, spoilers: "all",
      countryChoice: "auto", geo: null, geoVpn: null, failed: [], clubs: {}, onlyHere: false, homeCountry: null, homePending: false };
    try {
      var saved = JSON.parse(localStorage.getItem(STORE) || "{}");
      d.onlyHere = !Object.keys(saved).length;
      // Before the presets (0.10): a list still equal to the first visit's guess was never chosen, so
      // it becomes L'essentiel; any other is the user's own.
      if (saved.preset === undefined && saved.leagues) {
        var same = function (a) { return a.length === saved.leagues.length && a.every(function (k) { return saved.leagues.indexOf(k) >= 0; }); };
        if (!legacyDefaults(saved.geo).some(same)) { d.preset = CUSTOM; d.customLeagues = saved.leagues.slice(); }
      }
      for (var k in d) if (saved[k] !== undefined) d[k] = saved[k];
      // Before 0.18 the language was always set, first to the browser's: that one now follows the app's.
      if (d.language === defaultLanguage()) d.language = null;
      // The first visit opens on the home, filled (the user, 11 Dec 2026: no welcome screens); the banner says
      // once what was chosen. A visitor who stopped half-way through the old screens is a first visit too.
      if (!d.onboarded) { d.onboarded = true; d.banner = true; }
      // The country whose league joins L'essentiel, fixed once so a VPN never changes the list (UX, 0.20, as on
      // Android): on a first visit the first country 📍 sees (the device's region until then); for a visitor from
      // before 0.20, the device's region, as it was, so nobody's list moves.
      if (saved.homeCountry === undefined) {
        if (d.banner) d.homePending = true;
        else d.homeCountry = localeCountry() || d.geo || null;
      }
    } catch (e) { /* private mode: defaults */ }
    return d;
  })();
  function updateCountry() {
    prefs.country = prefs.countryChoice === "auto" ? (prefs.geo || localeCountry()) : (prefs.countryChoice || null);
  }
  updateCountry();
  function save() {
    updateCountry();
    settlePreset();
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
      prefs.geo = cc; prefs.geoVpn = vpn;
      if (prefs.homePending) { prefs.homeCountry = cc; prefs.homePending = false; }
      save();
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
  var LEAGUE_NAMES = { ao: "league_ao" };  // the feed's English name otherwise

  function setFeed(f) {
    f.matches = (f.matches || []).map(function (m) {
      m.videos = (m.videos || []).filter(function (v) { return VIDEO_ID.test(v.id); });
      return m;
    }).filter(function (m) { return m.videos.length; });
    if (RTL) Object.keys(f.sources || {}).forEach(function (k) {
      var src = f.sources[k];
      if (src.name) src.name = bidiName(src.name);
      if (src.short) src.short = bidiName(src.short);
    });
    feed = f;
    statsIndex = {};
    (f.stats || []).forEach(function (s) {
      var k = s.league + "|" + s.src;
      if (!statsIndex[k] || statsIndex[k].matches < s.matches) statsIndex[k] = s;
    });
    leaguesByKey = {};
    (f.leagues || []).forEach(function (l) {
      if (LEAGUE_NAMES[l.key] && t(LEAGUE_NAMES[l.key]) !== LEAGUE_NAMES[l.key]) l.name = t(LEAGUE_NAMES[l.key]);
      leaguesByKey[l.key] = l;
    });
    settlePreset();
  }
  /**
   * The leagues of [preset]: its list (Scout's, then every other league, for "all"), with the
   * country's leagues among the big five (the first five) moved first, and its others right after
   * the big five. Leagues the feed doesn't have are left out. added: the country's leagues the
   * preset itself lacks (Presets.kt presetLeagues).
   */
  function presetPlan(preset, country) {
    var known = feed ? feed.leagues.map(function (l) { return l.key; }) : null;
    var has = function (k) { return !known || known.indexOf(k) >= 0; };
    var lists = feed && feed.presets && Object.keys(feed.presets).length ? feed.presets : BUILT_IN;
    var base = preset === "all"
      ? uniq((lists.scout || []).concat(known || BUILT_IN.scout.concat(BUILT_IN.essential)))
      : (lists[preset] || []).slice();
    base = base.filter(has);
    var homes = feed && feed.home_leagues && Object.keys(feed.home_leagues).length ? feed.home_leagues : BUILT_IN_HOME;
    var home = (homes[country] || []).filter(has);
    var big = base.slice(0, 5);
    // The United States and Canada: their own leagues before the five big European ones (the user, 20 Dec 2026);
    // elsewhere a country's league leads only when it is one of the five.
    var front = HOME_FIRST[country] ? home : home.filter(function (k) { return big.indexOf(k) >= 0; });
    return { leagues: uniq(front.concat(big, home, base.slice(5))),
      added: home.filter(function (k) { return base.indexOf(k) < 0; }) };
  }
  function uniq(a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); }
  /** The leagues following their preset (left alone when the list is the user's own). */
  function settlePreset() {
    // On Custom the list is the user's own, kept aside so that trying a preset and coming back gives it back.
    if (prefs.preset === CUSTOM) { prefs.customLeagues = prefs.leagues.slice(); return; }
    if (PRESETS.indexOf(prefs.preset) < 0) prefs.preset = "essential";
    prefs.leagues = presetPlan(prefs.preset, presetCountry()).leagues;
  }
  /** The country whose league joins L'essentiel and Scout: the one picked in Settings, else the one fixed once
   *  (homeCountry), else, until 📍 is known, the browser's region. */
  function presetCountry() {
    return prefs.countryChoice !== "auto" ? prefs.country || "" : prefs.homeCountry || localeCountry() || prefs.geo || "";
  }
  /** Ticking, unticking or moving a league: the list becomes the user's own. */
  function ownList() { prefs.preset = CUSTOM; }
  /** How many games [keys] had in the feed's last 7 days. */
  function gamesPerWeek(keys) {
    if (!feed) return 0;
    var since = (feed.generated || Date.now() / 1000) - 7 * 86400;
    return feed.matches.filter(function (m) { return keys.indexOf(m.league) >= 0 && m.date >= since; }).length;
  }

  var lastLoad = 0, arrive = false;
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
      arrive = firstFeed && !!feed && !TV;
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
    var share = format ? (fm[format] || 0) / Math.max(total, 1) : 0;
    var length = Math.min((stat.medianDur || 0) / 600, 1);
    var speed = 1 / (1 + (stat.medianDelayH || 0) / 6);
    return stat.coverage * 0.55 + share * 0.25 + length * 0.1 + speed * 0.1;
  }
  function videoScore(v, league, format) {
    var s = v.lang === favLang() ? 100 : v.lang === "en" ? 20 : 0;
    if (format) { var d = Math.abs(FORMATS.indexOf(v.fmt) - FORMATS.indexOf(format)); s += d === 0 ? 40 : d === 1 ? 15 : 0; }
    var a = availableIn(v, prefs.country);
    s += a === true ? 25 : a === false ? -80 : 0;
    var st = statsIndex[league + "|" + v.src];
    if (st) s += sourceScore(st, format) * 20;
    if (!triable(v)) s -= 60;
    return s;
  }
  function ranked(m, format) {
    var f = format || null;
    var byScore = function (a, b) { return videoScore(b, m.league, f) - videoScore(a, m.league, f); };
    // By views (user's yes, 10 Dec. 2026): what plays here, then the user's language, then the most viewed;
    // while a version has no count or the most viewed has under 5,000, the order stays as it was.
    var vs = m.videos, top = 0, all = vs.every(function (v) { if (typeof v.views === "number") { top = Math.max(top, v.views); return true; } return false; });
    if (!all || top < 5000) return vs.slice().sort(byScore);
    return vs.slice().sort(function (a, b) {
      var ha = availableIn(a, prefs.country) !== false, hb = availableIn(b, prefs.country) !== false;
      if (ha !== hb) return ha ? -1 : 1;
      var la = a.lang === favLang(), lb = b.lang === favLang();
      if (la !== lb) return la ? -1 : 1;
      return b.views - a.views || byScore(a, b);
    });
  }
  /** « 120 k vues », « 8 400 vues »: compact from 10,000 on, in the app's language; null without a count. */
  function viewsLabel(v) {
    if (typeof v.views !== "number") return null;
    // As YouTube writes them (UX): « 120.000 » in Italian until a million; « 1,2 M » in European Portuguese.
    var n = v.views, txt, loc = UI === "pt" ? "pt-PT" : LOC, from = UI === "it" ? 1e6 : 10000;
    try { txt = new Intl.NumberFormat(loc, n >= from ? { notation: "compact", maximumFractionDigits: n >= 1e6 ? 1 : 0 } : {}).format(n); }
    catch (e) { txt = String(n); }
    // Millions take "de" in some languages: « 1,2 M de vues », but « 15,6 k vues ».
    if (n >= 1e6) return t("views_millions", txt);
    var p = TXT.views || (ALL.en || {}).views || {}, form = "other";
    try { form = new Intl.PluralRules(UI).select(n); } catch (e) { form = n === 1 ? "one" : "other"; }
    return String(p[form] || p.other || "{1}").replace("{1}", txt);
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
    list: '<svg viewBox="0 0 24 24"><path d="M3 13h2v-2H3v2zm0 4h2v-2H3v2zm0-8h2V7H3v2zm4 4h14v-2H7v2zm0 4h14v-2H7v2zM7 7v2h14V7H7z"/></svg>',
    cal: '<svg viewBox="0 0 24 24"><path d="M9 11H7v2h2v-2zm4 0h-2v2h2v-2zm4 0h-2v2h2v-2zm2-7h-1V2h-2v2H8V2H6v2H5c-1.11 0-2 .9-2 2v14c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 16H5V9h14v11z"/></svg>',
    bell: '<svg viewBox="0 0 24 24"><path d="M12 22c1.1 0 2-.9 2-2h-4c0 1.1.89 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.630 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z"/></svg>',
    info: '<svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z"/></svg>',
    gear: '<svg viewBox="0 0 24 24"><path d="M19.4 13a7.5 7.5 0 0 0 0-2l2.1-1.6-2-3.5-2.5 1a7.6 7.6 0 0 0-1.7-1L15 3h-4l-.4 2.9a7.6 7.6 0 0 0-1.7 1l-2.5-1-2 3.5L6.6 11a7.5 7.5 0 0 0 0 2l-2.1 1.6 2 3.5 2.5-1a7.6 7.6 0 0 0 1.7 1L11 21h4l.4-2.9a7.6 7.6 0 0 0 1.7-1l2.5 1 2-3.5zM13 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7z" transform="translate(-1 0)"/></svg>',
    back: '<svg viewBox="0 0 24 24"><path d="M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z"/></svg>',
    up: '<svg viewBox="0 0 24 24"><path d="M7.4 15.4 12 10.8l4.6 4.6L18 14l-6-6-6 6z"/></svg>',
    down: '<svg viewBox="0 0 24 24"><path d="M7.4 8.6 12 13.2l4.6-4.6L18 10l-6 6-6-6z"/></svg>',
    lock: '<svg viewBox="0 0 24 24"><path d="M18 8h-1V6a5 5 0 0 0-10 0v2H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V10a2 2 0 0 0-2-2zm-9-2a3 3 0 0 1 6 0v2H9z"/></svg>',
    play: '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>',
    person: '<svg viewBox="0 0 24 24"><path d="M12 12a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9zm0 2c-4 0-9 2-9 5.5V21h18v-1.5C21 16 16 14 12 14z"/></svg>',
    voice: '<svg viewBox="0 0 24 24"><circle cx="9" cy="9" r="4"/><path d="M9 15c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4zm7.76-9.64-1.68 1.69c.84 1.18.84 2.71 0 3.89l1.68 1.69c2.02-2.02 2.02-5.07 0-7.27zM20.07 2l-1.63 1.63c2.77 3.02 2.77 7.56 0 10.74L20.07 16c3.9-3.89 3.91-9.95 0-14z"/></svg>',
    home: '<svg viewBox="0 0 24 24"><path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/></svg>',
    star: '<svg viewBox="0 0 24 24"><path d="M12 17.3 18.2 21l-1.6-7L22 9.2l-7.2-.6L12 2 9.2 8.6 2 9.2 7.5 14l-1.7 7z"/></svg>',
    pin: '<svg viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5z"/></svg>'
  };
  /** A country's flag as a small picture (flags/, flag-icons): Windows and older TVs don't draw
   *  emoji flags. LATAM and the unknown get a globe. GB-ENG: England. */
  function flag(cc) {
    // Chinese: the character 中 in place of a flag, Taiwan and Hong Kong both read it (the user, 20 Dec 2026; as the Android app).
    if (cc === "ZH") return el("span", { class: "flag-g flag-zh", "aria-hidden": "true" }, "\u4E2D");
    if (cc === "LATAM") return el("span", { class: "flag-g", "aria-hidden": "true" }, "\uD83C\uDF0E");
    if (!cc || !/^[A-Z]{2}(-[A-Z]{3})?$/.test(cc)) return el("span", { class: "flag-g", "aria-hidden": "true" }, "\uD83C\uDF10");
    return el("img", { class: "flag", src: "flags/" + cc.toLowerCase() + ".svg", alt: "", "aria-hidden": "true", width: 20, height: 15 });
  }
  /** t(key, …) with pictures in it: the text split around its %1$s, [before, node, after]. */
  function tWith(key, node) {
    var parts = t(key, "\u0000").split("\u0000");
    return [parts[0], node, parts.slice(1).join("")];
  }
  var regionNames = null;
  try { regionNames = new Intl.DisplayNames([UI], { type: "region" }); } catch (e) { /* old browser */ }
  function countryName(cc) {
    if (cc === "LATAM") return t("latam");
    if (cc === "INT") return t("intl");
    try { return regionNames ? regionNames.of(cc) : cc; } catch (e) { return cc; }
  }
  // Tennis is drawn, a ball with its two seams (UX, 16 Dec 2026: the 🎾 shows as a grey racket without a colour emoji font).
  var TENNIS_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round">' +
    '<circle cx="12" cy="12" r="9"/><path d="M6.6 4.8c2.8 4 2.8 10.4 0 14.4M17.4 4.8c-2.8 4-2.8 10.4 0 14.4"/></svg>';
  // MMA too (UX, 19 Dec 2026): a glove in profile, thumb showing, UFC red, the same on Android TV; no octagon (a stop sign alone).
  var gloveN = 0, GLOVE_SVG = '<svg viewBox="0 0 24 24"><defs><mask id="rl-glove"><rect width="24" height="24" fill="#fff"/><path d="M3.6 12.2C3.6 10.3 5 9.2 6.6 9.2C8 9.2 8.9 10 9.3 11.1L9.6 12H13.4C14.6 12 15.4 12.8 15.4 13.8C15.4 14.8 14.6 15.6 13.4 15.6H7.2C5.1 15.6 3.6 14.2 3.6 12.2Z" fill="#000" stroke="#000" stroke-width="2.6"/></mask></defs><path d="M7 7C7 4.2 9 2.2 11.8 2.2H15.6C18.6 2.2 20.6 4.3 20.6 7.3V12.4C20.6 15 18.9 16.6 16.6 16.6H9.6C8 16.6 7 15.5 7 13.9Z" fill="#D20A0A" mask="url(#rl-glove)"/><path d="M3.6 12.2C3.6 10.3 5 9.2 6.6 9.2C8 9.2 8.9 10 9.3 11.1L9.6 12H13.4C14.6 12 15.4 12.8 15.4 13.8C15.4 14.8 14.6 15.6 13.4 15.6H7.2C5.1 15.6 3.6 14.2 3.6 12.2Z" fill="#D20A0A"/><path d="M9.2 18.2H18.4V21C18.4 21.6 17.9 22 17.3 22H10.3C9.7 22 9.2 21.6 9.2 21Z" fill="#D20A0A"/></svg>';
  function sportEmoji(s) {
    return s === "basketball" ? "🏀" : s === "rugby" ? "🏉" : s === "hockey" ? "🏒" : s === "american_football" ? "🏈" : s === "baseball" ? "⚾" : s === "tennis" ? el("span", { class: "sp-ic", "aria-hidden": "true", html: TENNIS_SVG }) : s === "mma" ? el("span", { class: "sp-ic glove", "aria-hidden": "true", html: GLOVE_SVG.replace(/rl-glove/g, "rl-glove" + (++gloveN)) }) : "⚽";
  }
  /** A tennis game: two players rather than two clubs (the Australian Open's singles). */
  function isTennis(m) { return ((leaguesByKey[m.league] || {}).sport) === "tennis"; }
  /** The name on a card: a club's, or a player's surname (the feed's m.short, « Bai », « Maristany Zuleta De Reales »). */
  function sideName(m, side) {
    var name = side ? m.away : m.home;
    return (isTennis(m) || m.event) && m.short && m.short[side] ? m.short[side] : name;
  }
  /** « Alcaraz – Djokovic »: the two sides, always in the feed's order (for tennis, the draw's, never the title's). */
  /** North American games read the American way, away @ home, as on their thumbnails (the user, 17 Dec 2026, for the
   *  NBA; the NHL, the NFL and MLB as it, 20 Dec 2026); others home – away. */
  /** North America's leagues (the user, 20 Dec 2026: « oui, un groupe Amérique du Nord »): one group in Settings, in
   *  this order, and their games read away @ home. */
  var NORTH_AMERICA = ["nba", "nhl", "nfl", "mlb"];
  function awayFirst(m) { return NORTH_AMERICA.indexOf(m.league) >= 0; }
  function ord(m) { return awayFirst(m) ? [1, 0] : [0, 1]; }
  function sep(m, dash) { return awayFirst(m) ? " @ " : m.event ? " vs " : dash || " – "; }
  function fullName(m, side) { return side ? m.away : m.home; }
  function scoreOf(m, side) { return side ? m.score.away : m.score.home; }
  /** MMA (event, backend/highlights/mma.py): a bout of a night (« UFC 335 »), or the night's own entry, its videos of the
   *  whole night, with one name (home: « UFC 335 », no away). */
  function isNight(m) { return !!(m.event && m.event.night); }
  /** The sides to draw: one for a night's own entry, else both in the reading order. */
  function drawnSides(m) { return isNight(m) ? [0] : ord(m); }
  var WEIGHTS = ["ATOMWEIGHT", "STRAWWEIGHT", "FLYWEIGHT", "BANTAMWEIGHT", "FEATHERWEIGHT", "LIGHTWEIGHT", "WELTERWEIGHT",
    "MIDDLEWEIGHT", "LIGHT_HEAVYWEIGHT", "HEAVYWEIGHT", "CATCHWEIGHT"];
  /** « UFC 335 · Poids légers » under a bout's card, « La soirée » under the night's own; an unknown class left out. */
  /** Under a card the night's name stops before « : » (« UFC Fight Night »); a page gives it whole. */
  function mmaLine(m, whole) {
    var e = m.event;
    if (!e) return null;
    if (e.night) return t("mma_night");
    return [bidiName(whole ? e.name : e.name.split(":")[0].trim()), WEIGHTS.indexOf(e.weight) >= 0 ? t("w_" + e.weight.toLowerCase()) : null].filter(Boolean).join(" · ");
  }
  /** What a card says of its game beside the day: tennis's round and draw, MMA's night and weight class (Strings.kt gameLine). */
  function gameLine(m, whole) { return isTennis(m) ? tennisLine(m) : mmaLine(m, whole); }
  /** The place on an MMA card: the night's own videos, then the main event (1) and down the card (Clubs.kt byTier). */
  function cardRank(m) { var e = m.event; return e ? (e.night ? 0 : e.order || 99) : 0; }
  function sides(m, dash) { if (isNight(m)) return bidiName(m.home); var o = ord(m); return bidiName(sideName(m, o[0])) + sep(m, dash) + bidiName(sideName(m, o[1])); }
  /** The same for a card that wraps: each side is one block, so a line breaks only around the dash, never inside
   *  a team's name unless the name alone is wider than the card (UX, 22 Dec 2026: in Arabic « Athletic Club – Real | Betis » read as another game). */
  function sidesEl(m) {
    if (isNight(m)) return bidiName(m.home);
    var o = ord(m);
    return [el("span", { class: "sd" }, bidiName(sideName(m, o[0]))), sep(m), el("span", { class: "sd" }, bidiName(sideName(m, o[1])))];
  }
  function fullSides(m) { if (isNight(m)) return bidiName(m.home); var o = ord(m); return bidiName(fullName(m, o[0])) + sep(m) + bidiName(fullName(m, o[1])); }
  function scoreLine(m, dash) { var o = ord(m); return scoreOf(m, o[0]) + (awayFirst(m) ? " @ " : dash) + scoreOf(m, o[1]); }
  /** « Quart de finale · Dames »: a tennis game's round and draw, in place of the channel on its card. */
  function tennisLine(m) {
    var d = m.draw === "WS" ? t("draw_ws") : m.draw === "MS" ? t("draw_ms") : null;
    return [roundLabel(m), d].filter(Boolean).join(" · ");
  }
  /** More than one sport followed: only then do the ⚽ 🏀 🏉 (and 🏆 on /tv's rows) say something (UX, 15 Dec). */
  function manySports() { var s = {}; followed().forEach(function (l) { s[l.sport || "football"] = 1; }); return Object.keys(s).length > 1; }
  function duration(sec) { return sec > 0 ? Math.floor(sec / 60) + ":" + ("0" + sec % 60).slice(-2) : ""; }
  function ago(epoch) {
    var h = Math.floor((Date.now() / 1000 - epoch) / 3600);
    if (h < 1) return t("just_now");
    if (h < 24) return t("hours_ago", h);
    return tn("days_ago", Math.floor(h / 24));
  }
  /** When a game was played: its kick-off, else the day its first video came out. The lists by day go by it: a channel
   *  that posts at 1 a.m. put Saturday's games under « Today » on Sunday (UX, 27 Dec 2026). */
  function playedAt(m) { return m.kickoff || m.date; }
  function dayKey(epoch) { var d = new Date(epoch * 1000); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); }
  function dayLabel(epoch) {
    var k = dayKey(epoch), now = Date.now() / 1000;
    if (k === dayKey(now)) return t("today");
    if (k === dayKey(now - 86400)) return t("yesterday");
    var d = new Date(epoch * 1000), s = d.toLocaleDateString(LOC, { weekday: "long", day: "numeric", month: "long" });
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
   *   ja  12/6(日) 17:30     zh-Hant  週日 12/6 17:30     id  MIN 6/12 17.30
   *   en-US  SUN 12/6 5:30 PM     other English  SUN 6/12 17:30 (also the fallback)
   */
  var KICK_US = UI === "en" && /^en-US/i.test(String(browserLangs()[0]));
  var KICK_H = { fr: 1, pt: 1, "pt-BR": 1, vi: 1 }, KICK_DOT = { id: 1 };  // Indonesia writes the hour with a point, as the Android app
  function kickLabel(m) {
    var d = new Date((m.kickoff || m.date) * 1000), wd = "", day = d.getDate(), mon = d.getMonth() + 1;
    // Thai and Vietnamese have short forms browsers don't give: อา. จ. … and CN T2 … T7.
    if (UI === "th") wd = ["อา.", "จ.", "อ.", "พ.", "พฤ.", "ศ.", "ส."][d.getDay()];
    else if (UI === "vi") wd = d.getDay() ? "T" + (d.getDay() + 1) : "CN";
    else try { wd = d.toLocaleDateString(KICK_US ? "en-US" : LOC, { weekday: "short" }).replace(/\.$/, "").toUpperCase();
      if (UI === "el") wd = wd.normalize("NFD").replace(/[\u0300-\u036f]/g, ""); } catch (e) { /* old browser */ }
    var s = UI === "ja" ? mon + "/" + day + (wd ? "(" + wd + ")" : "")
      : UI === "zh-Hant" ? (wd ? wd + " " : "") + mon + "/" + day  // 週六 12/20 20:45, as the Android app
      : (wd ? wd + " " : "") + (UI === "de" ? day + "." + mon + "." : KICK_US ? mon + "/" + day : day + "/" + mon);
    if (m.kickoff && !isTennis(m) && !m.event) {  // a tennis day's or an MMA night's: no hour
      var h = d.getHours(), mm = ("0" + d.getMinutes()).slice(-2);
      s += " " + (KICK_US ? (h % 12 || 12) + ":" + mm + (h < 12 ? " AM" : " PM")
        : ("0" + h).slice(-2) + (KICK_H[UI] ? "h" : KICK_DOT[UI] ? "." : ":") + mm);
    }
    return s;
  }
  /** A version's kind. Every sport but football (the user, 17 Dec 2026): the length decides, under 10 minutes the short
   *  summary, from 10 the long one; « Le match condensé » stays. Football keeps « Les buts » and « Le résumé ». */
  var FMT_SHORT = "fmt_hl_short", FMT_LONG = "fmt_hl_long", SHORT_MAX = 600;
  function fmtLabel(f, m, dur) {
    var lg = m && leaguesByKey[m.league];
    if (f === "full") return t("fmt_full");  // MMA: the whole bout
    if (lg && lg.sport && lg.sport !== "football" && f !== "condensed")
      return t(dur > 0 ? (dur < SHORT_MAX ? FMT_SHORT : FMT_LONG) : f === "short" ? FMT_SHORT : FMT_LONG);
    return t(f === "short" ? "fmt_short" : f === "condensed" ? "fmt_condensed" : "fmt_extended");
  }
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
  function thumbImg(id, m) {
    if (noSpoil() && (m = m || matchOf(id))) return spoilerPic(m);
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
  /** A national cup's round before its last 16 (round.cup, a field of its own so the published apps never show the code). */
  function cupRound(c) {
    if (!c) return null;
    if (c === "LAST_64") return t("stage_last_64");
    if (c === "LAST_32") return t("stage_last_32");
    if (c === "PRELIMINARY") return t("stage_preliminary");
    var n = /^ROUND_(\d+)$/.exec(c);
    return n ? (+n[1] === 1 ? t("stage_round_1") : t("stage_round_n", +n[1])) : null;
  }
  /** The row a game goes in inside a league: its matchday, stage or series, else its week (Tuesday to Monday). */
  function tierRank(m) {
    var i = "ABCD".indexOf((m.round || {}).tier || "-");
    return i < 0 ? 9 : i;
  }
  /** A stage's name: the app's text (stage_<code>), else the feed's code made readable (« Wild card »), so a stage
   *  this version doesn't know yet is never shown raw. */
  function stageText(code) {
    if (!code) return null;
    var key = STAGE_KEYS[code] || "stage_" + String(code).toLowerCase(), s = t(key);
    return s !== key ? s : STAGE_KEYS[code] ? s : null;
  }
  function stageOrCode(code) {
    var s = stageText(code);
    if (s || !code) return s;
    return String(code).toLowerCase().replace(/_/g, " ").replace(/(^| )[a-z]/g, function (c) { return c.toUpperCase(); });
  }
  /** The NFL counts weeks where football counts matchdays: the feed's round.md reads « Semaine 15 » (android, 20 Dec 2026). */
  function mdLabel(m, md) {
    return t(((leaguesByKey[m.league] || {}).sport) === "american_football" ? "round_week" : "round_md", md);
  }
  function roundLabel(m) {
    var r = m.round || {};
    // A tennis round, one game's, in the singular (« Quart de finale », « 1er tour »): no matchday
    if (r.stage && isTennis(m)) return t("tennis_round_" + r.stage.toLowerCase());
    if (m.event) return m.event.name;  // MMA: the night, « UFC 335 »
    var stage = stageOrCode(r.stage);
    if (stage && r.series) {
      var two = String(r.series).split("-");
      return stage + " · " + teamName(m.league, two[0]) + " – " + teamName(m.league, two[1]);
    }
    if (stage && r.md) return stage + " · " + mdLabel(m, r.md);
    if (stage) return stage;
    var cup = cupRound(r.cup);
    if (cup) return cup;
    if (r.md) return mdLabel(m, r.md);
    if (r.week) return t("round_week", r.week);
    var d = new Date(playedAt(m) * 1000);
    d.setDate(d.getDate() - (d.getDay() + 5) % 7);
    // "1er décembre" in French on the first of the month, as the Android app writes it.
    var dm = UI === "fr" && d.getDate() === 1 ? "1er " + d.toLocaleDateString(LOC, { month: "long" })
      : d.toLocaleDateString(LOC, { day: "numeric", month: "long" });
    return t("round_week_of", dm);
  }
  /** A game's address to send, the same for both apps: ralenti.app/m/<id> (m-test/ from a test
   *  build). The server sends a TV to /tv/ and anything else to /web/, and gives the link its preview. */
  function shareUrl(m) {
    return location.origin + (/-test\//.test(location.pathname) ? "/m-test/" : "/m/") + encodeURIComponent(m.id);
  }
  /** A phone's share sheet; with a mouse, the link is copied. */
  function canShare() { return !!navigator.share && !MOUSE; }
  function share(m) {
    var url = shareUrl(m);
    if (canShare()) { navigator.share({ title: fullSides(m), url: url }).catch(function () { /* closed */ }); return; }
    copyLink(m);
  }
  function copyLink(m) {
    var url = shareUrl(m);
    function copied() { toast(t("web_link_copied")); }
    function old() {
      var a = el("textarea", { readonly: "", style: "position:fixed;opacity:0" }); a.value = url;
      document.body.appendChild(a); a.select();
      try { document.execCommand("copy"); copied(); } catch (e) { /* nothing more to try */ }
      a.remove();
    }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(copied, old); else old();
  }
  var toastTimer = 0;
  function toastAction(msg, label, fn) {
    var e = document.getElementById("toast");
    e.textContent = "";
    e.appendChild(el("span", null, msg + " \u00B7 "));
    e.appendChild(el("button", { type: "button", class: "toast-act", onclick: function () { e.className = ""; fn(); } }, label));
    e.className = "show act";
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { e.className = ""; }, 5000);
  }
  function toast(msg, ms) {
    var e = document.getElementById("toast");
    e.textContent = msg; e.className = "show";
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { e.className = ""; }, ms || 3500);
  }

  // ---------- Router ----------

  var view = { name: "home" }, scrollMemory = {};
  function route() {
    var h = location.hash.replace(/^#\/?/, "");
    // The welcome screens are gone (first launch, 0.20): an old #/welcome… address becomes the home's.
    if (h.indexOf("welcome") === 0) { location.replace("#/"); return null; }
    if (h.indexOf("m/") === 0) {
      // TV: #/m/<id> lists the versions, #/m/<id>/p/<video> plays one full screen.
      var mp = h.slice(2).split("/p/");
      if (TV && mp.length === 2) return { name: "play", id: decodeURIComponent(mp[0]), vid: decodeURIComponent(mp[1]) };
      return { name: "game", id: decodeURIComponent(mp[0]) };
    }
    if (h === "settings") return { name: "settings" };
    if (h === "vpn") return { name: "vpn" };
    if (h === "sources" && TV) return { name: "sources" };
    if (h === "news") { if (TV) tvTab = "news"; return { name: TV ? "settings" : "news" }; }
    if (h.indexOf("teams/") === 0) return { name: "teams", league: decodeURIComponent(h.slice(6)) };
    return { name: "home" };
  }
  function go(hash) { location.hash = hash; }
  function back() {
    if (view.name === "home") {
      if (!SHELL) return false;
      confirmDialog("exit", t("web_exit_t"), null, t("web_exit_ok"), function () { toShell({ ralenti: "exit" }); });
      return true;
    }
    if (view.name === "play" && tvChained) {
      tvChained = false;
      // Leaving the player always leads to the page of the game being watched (UX, 27 Dec 2026), here the chained one:
      // it takes the place of the first game's page when that one was opened in the app (Back from it then goes
      // home), else the player's place.
      var to = "#/m/" + encodeURIComponent(view.id);
      if (tvListFromApp) { tvBackTo = to; history.back(); } else location.replace(to);
      return true;
    }
    tvChained = false;
    if (history.length > 1 && view.cameFromApp) history.back(); else go("#/");
    return true;
  }
  var tvBackTo = null;  // the page that replaces the one Back lands on (back(), after a chained video)
  window.addEventListener("hashchange", function () {
    if (tvBackTo) { var to = tvBackTo; tvBackTo = null; if (location.hash !== to) { location.replace(to); return; } }
    scrollMemory[view.key] = window.scrollY;
    if (lastFocusKey) focusMemory[view.key] = lastFocusKey;
    var cameFromApp = true;
    var r = route(); if (!r) return;
    r.cameFromApp = cameFromApp;
    // A short cross-fade where the browser has view transitions (not on TVs, not with reduced motion).
    var calm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (document.startViewTransition && !TV && !calm) document.startViewTransition(function () { showView(r); });
    else showView(r);
  });

  // focusOnShow: the button the next page opens on ("More competitions" → the chosen preset).
  var lastFocusKey = null, focusMemory = {}, focusOnShow = null;
  /** The first league not followed yet in Settings' list (the ways to more leagues open there). */
  function firstUnfollowed() { return app.querySelector(".ltile:not(.on)"); }
  function showView(r) {
    if (r.name === "game") tvListFromApp = !!r.cameFromApp;
    if ((r.name === "game" || r.name === "play") && prefs.banner) { prefs.banner = false; save(); }
    if (TV) { if (view.name === "play" && r.name !== "play") tvStop(); }
    else if (view.name === "game" && r.name !== view.name) destroyPlayer();
    r.key = location.hash || "#/";
    if (r.name !== "settings") settingsOpen = {};  // the « Changer » lists close on leaving
    view = r;
    render();
    var y = scrollMemory[r.key];
    window.scrollTo(0, r.name === "home" && y ? y : 0);
    if (TV) {
      // TV settings open on the menu, as on Android TV (the home's "More competitions" goes to the preset).
      var hostShield = r.name === "play" && tvHost && tvHost.querySelector(".poster .btn, .shield");
      if (hostShield) { hostShield.focus({ preventScroll: true }); focusOnShow = null; return; }
      var want = focusOnShow || (r.name === "settings" ? "tab-" + tvTab : focusMemory[r.key]);
      var was = want === "first-unfollowed" ? firstUnfollowed() : want && app.querySelector('[data-key="' + want + '"]');
      if (was && focusables().indexOf(was) >= 0) {
        was.focus({ preventScroll: true });
        if (want === "first-unfollowed") was.scrollIntoView({ block: "center" });
      } else focusFirst();
    } else if (focusOnShow === "first-unfollowed") {
      // In the browser the list is below the presets: scrolled to it.
      var fu = firstUnfollowed();
      if (fu) { fu.focus({ preventScroll: true }); fu.scrollIntoView({ block: "center" }); }
    } else if (focusOnShow) {
      var to = app.querySelector('[data-key="' + focusOnShow + '"]');
      if (to) to.focus({ preventScroll: true });
    }
    focusOnShow = null;
  }

  // ---------- Rendering ----------

  var app = document.getElementById("app");
  var homeFilter = { league: null, fmt: null };
  try { homeFilter = JSON.parse(sessionStorage.getItem(STORE + ".filter")) || homeFilter; } catch (e) { /* keep */ }

  function render() {
    var focusedKey = document.activeElement && document.activeElement.getAttribute("data-key");
    // TV settings: the tab keeps its scroll when a choice redraws it.
    var tvBody = app.querySelector(".tvs-body"), tvScroll = tvBody ? [tvBody.getAttribute("data-tab"), tvBody.scrollTop] : null;
    if (view.name === "play" && player.view === view.id && player.current && player.current.id === view.vid && (TV ? app.querySelector(".tvp-ph") : document.getElementById("stage"))) {
      // the player keeps running
    } else if (view.name === "game" && !TV && player.view === view.id && document.getElementById("stage")) {
      renderGameSide(); // the player keeps running: only the text and versions are redrawn
    } else {
      app.textContent = "";
      add(app, view.name === "play" ? tvPlayerView() : view.name === "game" ? (TV ? tvMatchView() : gameView()) : view.name === "settings" ? (TV ? tvSettingsView() : settingsView())
        : view.name === "sources" ? tvSourcesView() : view.name === "vpn" ? vpnView() : view.name === "teams" ? teamsView() : view.name === "news" ? (TV ? tvSettingsView() : newsView())
        : TV ? tvHomeView() : homeView());
    }
    tvBody = app.querySelector(".tvs-body");
    if (tvBody && tvScroll && tvScroll[0] === tvBody.getAttribute("data-tab")) tvBody.scrollTop = tvScroll[1];
    if (focusedKey) {
      var again = app.querySelector('[data-key="' + focusedKey + '"]');
      if (again) again.focus({ preventScroll: true });
      if (again && tvBody && tvBody.contains(again)) again.scrollIntoView({ block: "nearest" });
    }
  }

  /** « Regarder », lit in the site bar: back to the app's home, « Tout », at the top, the player or a window
   *  closed; Mon pays / Partout and the leagues untouched. Already there: the feed again (the user: a click at the
   *  top did nothing). */
  function toHome() {
    var filtered = !!homeFilter.league, scrolled = window.scrollY > 4;
    homeFilter.league = null; homeFilter.more = 0;
    try { sessionStorage.setItem(STORE + ".filter", JSON.stringify(homeFilter)); } catch (e) { /* ignore */ }
    if (view.name !== "home") { scrollMemory["#/"] = scrollMemory[""] = 0; go("#/"); return; }
    if (filtered || scrolled || app.querySelector(".modal")) { render(); window.scrollTo(0, 0); return; }
    loadFeed();
  }

  function header() {
    return el("div", { class: "top" },
      el("span", { class: "grow" }), spoilerMark(), scopeSwitch(),
      button({ class: "icon-btn", "aria-label": t("settings"), "data-key": "settings", html: ICON.gear, onclick: function () { go("#/settings"); } }));
  }

  function setLocal(on) { prefs.onlyHere = on; save(); render(); }

  // ---------- First visit: the banner, and the ways to more leagues ----------

  /** Settings' leagues, opened straight on the chosen preset (the banner, the chip, the card). The banner goes. */
  function openLeagues() {
    prefs.banner = false; save();
    focusOnShow = "first-unfollowed"; tvTab = "leagues"; go("#/settings");
  }
  /** On a TV the banner lasts one session at most (UX): shown once, then gone at the next start. */
  if (TV && prefs.banner) { var bannerSession = true; prefs.banner = false; save(); }
  function bannerOn() { return TV ? !!bannerSession : prefs.banner; }
  /** « C'est prêt. 6 ligues choisies pour ton pays, et seulement les résumés visibles chez toi. » + Add / OK
   *  (TV: « ▲ Ajouter des ligues », the up arrow leads to the button in the top bar). */
  function firstBanner() {
    if (!bannerOn() || !feed) return null;
    var text = el("span", { class: "fb-t" }, tn("welcome_ready", followed().length));
    if (TV) return el("div", { class: "first-banner tv", role: "status" }, text, el("span", { class: "fb-hint" }, "\u25B2 " + t("add_leagues")));
    return el("div", { class: "first-banner", role: "status" }, text,
      el("span", { class: "fb-acts" },
        button({ class: "btn small", "data-key": "fb-add", onclick: openLeagues }, "+ " + t("add_leagues")),
        button({ class: "btn ghost small", "data-key": "fb-ok", onclick: function () { prefs.banner = false; save(); render(); } }, t("welcome_ok"))));
  }
  /** The leagues of the feed the user doesn't follow, the busiest of the last 7 days first. */
  function unfollowed() {
    var mine = {}, n = {}, since = Date.now() / 1000 - 7 * 86400;
    prefs.leagues.forEach(function (k) { mine[k] = true; });
    feed.matches.forEach(function (m) { if (m.date >= since) n[m.league] = (n[m.league] || 0) + 1; });
    return feed.leagues.filter(function (l) { return !mine[l.key]; })
      .sort(function (a, b) { return (n[b.key] || 0) - (n[a.key] || 0); });
  }
  /** « + 25 autres ligues · NBA, Top 14, Europa League… » at the end of the first row; opens Settings' leagues. */
  function moreLeaguesCard() {
    var rest = unfollowed();
    if (!rest.length) return null;
    var names = rest.slice(0, 4).map(function (l) { return l.name; }).join(", ") + (rest.length > 4 ? "\u2026" : "");
    var kids = [el("span", { class: "ml-n" }, tn("more_leagues_n", rest.length)), el("span", { class: "ml-ex" }, names)];
    return TV ? button({ class: "tvc tvl more-card", "data-key": "more-card", onclick: openLeagues }, kids)
      : button({ class: "card more-card", "data-key": "more-card", onclick: openLeagues }, kids);
  }
  /** The chip after the leagues' chips, always there. */
  function addLeaguesChip() {
    return button({ class: "chip add", "data-key": "add-leagues", onclick: openLeagues }, "+ " + t("add_leagues"));
  }
  /** Mon pays ● Partout: off (orange), only what plays here; on (green), everything, locks included. The
   *  country itself names the left side, « 🇫🇷 France ● Partout »: the 📍 chip went into the switch, to recall where
   *  a VPN placed you; one button, one action (UX, 15 Dec: « retirer pour gagner en clarté »). */
  function scopeSwitch(cls) {
    var all = !prefs.onlyHere, cc = prefs.country;
    return button({ class: "scope-switch" + (all ? " all" : "") + (cc && vpnState() === "on" ? " vpn-on" : "") + (cls ? " " + cls : ""),
      "data-key": "mode", role: "switch", "aria-checked": all ? "true" : "false",
      "aria-label": cc ? countryName(cc) + ", " + t("switch_mine") + " / " + t("switch_all") : null,
      onclick: function () { setLocal(!prefs.onlyHere); } },
      el("span", { class: "mine" }, cc ? [flag(cc), " " + (countryName(cc).length <= 12 ? countryName(cc) : cc)] : t("switch_mine")),
      el("span", { class: "knob", "aria-hidden": "true" }, el("i")),
      el("span", { class: "everywhere" }, t("switch_all")));
  }

  function homeView() {
    var root = el("div", { class: "wrap" + (arrive ? " arrive" : "") }, header());
    arrive = false;
    if (!feed && !feedError && !TV) { root.appendChild(skeleton()); return root; }
    if (!feed) {
      root.appendChild(el("div", { class: "empty" }, feedError ? t("feed_error", feedError) : t("loading"),
        feedError ? el("div", null, button({ class: "btn", onclick: loadFeed }, t("retry"))) : null));
      return root;
    }
    var leagues = followed();
    var fb = firstBanner(); if (fb) root.appendChild(fb);
    homeFilter.fmt = null;  // no length filter any more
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
    // With the rows (wide screens), the competitions that played in the last 7 days first, the resting ones last.
    var chipLeagues = leagues;
    if (WIDE.matches) {
      var since = Date.now() / 1000 - 7 * 86400, played = {};
      feed.matches.forEach(function (m) { if (m.date >= since) played[m.league] = true; });
      chipLeagues = leagues.filter(function (l) { return played[l.key]; }).concat(leagues.filter(function (l) { return !played[l.key]; }));
    }
    var many = manySports();  // else the ⚽ says nothing (UX, 15 Dec)
    var chipTrack = el("div", { class: "chips" },
        button({ class: "chip" + (homeFilter.league ? "" : " on"), "data-key": "lg-all", onclick: function () { setFilter("league", null); } }, t("tab_all")),
        chipLeagues.map(function (l) {
          return button({ class: "chip" + (homeFilter.league === l.key ? " on" : ""), "data-key": "lg-" + l.key,
            onclick: function () { setFilter("league", homeFilter.league === l.key ? null : l.key); } },
            many ? el("span", { class: "em" }, sportEmoji(l.sport)) : null, l.name);
        }), addLeaguesChip());
    root.appendChild(el("div", { class: "filters" }, scrollRow(chipTrack, "chips-row"),
      el("div", { class: "chips" }, teamsChip(homeFilter.league))));

    // Tablet and computer: the rows of the TV home (track A); phones and a competition's page: by day.
    if (!homeFilter.league && WIDE.matches) {
      webRows(root);
      root.appendChild(footer());
      return root;
    }
    var days = [], byDay = {}, hiddenBy = {}, hiddenAll = 0;
    feed.matches.slice().sort(function (a, b) { return playedAt(b) - playedAt(a); }).forEach(function (m) {
      if (homeFilter.league ? m.league !== homeFilter.league : prefs.leagues.indexOf(m.league) < 0) return;
      if (!teamShown(m)) return;
      var vs = homeFilter.fmt ? m.videos.filter(function (v) { return v.fmt === homeFilter.fmt; }) : m.videos;
      if (!vs.length) return;
      var k = homeFilter.league ? roundLabel(m) : dayKey(playedAt(m));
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
      g.forEach(function (x, i) { if (tierRank(x[0]) < 9 || x[0].event) at.push(i); });
      var tiered = at.map(function (i) { return [g[i], i]; })
        .sort(function (a, b) { return tierRank(a[0][0]) - tierRank(b[0][0]) || cardRank(a[0][0]) - cardRank(b[0][0]) || a[1] - b[1]; });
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
      root.appendChild(el("h2", { class: "day" }, homeFilter.league ? k : dayLabel(playedAt(byDay[k][0][0]))));
      root.appendChild(el("div", { class: "grid" }, byDay[k].map(function (p) { return card(p[0], p[1], !homeFilter.league); })));
    });
    if (nextFocus) root.appendChild(el("div", { class: "load-more" },
      button({ class: "btn ghost", "data-key": "more", onclick: function () {
        homeFilter.more = more + 1;
        try { sessionStorage.setItem(STORE + ".filter", JSON.stringify(homeFilter)); } catch (e) { /* ignore */ }
        render();
        var first = document.querySelector('[data-key="' + nextFocus + '"]');
        if (first) first.focus();
      } }, t(homeFilter.league ? ((leaguesByKey[homeFilter.league] || {}).sport === "mma" ? "web_more_nights" : "web_more_rounds") : "web_more_days"))));
    root.appendChild(footer());
    return root;
  }


  /** From 520 px wide: the home in rows, as on TVs. */
  var WIDE = window.matchMedia ? window.matchMedia("(min-width: 520px)") : { matches: false };
  if (!TV && WIDE.addEventListener) WIDE.addEventListener("change", function () { if (view.name === "home") render(); });
  /** A track that scrolls sideways (trackpad, finger), with ‹ › discs on hover, hidden at either end. */
  function scrollRow(track, cls) {
    var arrow = function (dir) {
      var glyph = dir < 0 ? "‹" : "›";
      return button({ class: "hrow-arrow " + (dir < 0 ? "prev" : "next"), "aria-label": glyph, tabindex: "-1",
        onclick: function () { track.scrollBy({ left: (RTL ? -dir : dir) * track.clientWidth * 0.8, behavior: "smooth" }); } }, glyph);
    };
    var row = el("div", { class: "hrow" + (cls ? " " + cls : "") }, arrow(-1), track, arrow(1));
    var ends = function () {
      row.classList.toggle("at-start", fromStart(track) <= 2);
      row.classList.toggle("at-end", fromStart(track) + track.clientWidth >= track.scrollWidth - 2);
    };
    track.addEventListener("scroll", ends, { passive: true });
    requestAnimationFrame(ends);
    return row;
  }
  /** While the feed loads: two rows of grey cards that shimmer (UX, the user: « oui »), the word for screen readers. */
  function skeleton() {
    var row = function () {
      var cards = [];
      for (var i = 0; i < 6; i++) cards.push(el("div", { class: "card ph", "aria-hidden": "true" }, el("div", { class: "thumb shim" }),
        el("div", { class: "txt" }, el("i", { class: "l shim" }), el("i", { class: "l2 shim" }))));
      return el("section", { class: "home-row" }, el("i", { class: "row-h ph-h shim", "aria-hidden": "true" }),
        el("div", { class: "hrow" }, el("div", { class: "hrow-track" }, cards)));
    };
    return el("div", { class: "skeleton", role: "status", "aria-busy": "true" }, el("span", { class: "sr" }, t("loading")), row(), row());
  }
  function webRows(root) {
    var data = tvShelves(true), firstRow = true;
    data.shelves.forEach(function (s) {
      var pick = function () { homeFilter.league = s.league.key; homeFilter.more = 0;
        try { sessionStorage.setItem(STORE + ".filter", JSON.stringify(homeFilter)); } catch (e) { /* ignore */ } render(); scrollTo(0, 0); };
      var head = el("h2", { class: "row-h" }, s.league && !s.tiles
        ? button({ class: "link row-title", "data-key": "row-" + s.key, onclick: pick }, s.title, " ›") : s.title);
      var items = s.tiles
        ? s.tiles.map(function (x) { return webLeagueTile(x[0], x[1]); })
        : s.items.map(function (p) { return card(p[0], p[1], s.showLeague); });
      if (items.length && firstRow) { firstRow = false; var mc = moreLeaguesCard(); if (mc) items.push(mc); }
      if (!items.length) {
        root.appendChild(head);
        root.appendChild(s.hidden
          ? el("div", { class: "vpn-note hidden-here" }, el("span", null, tn("hidden_here", s.hidden)),
            button({ class: "btn ghost", "data-key": "intl-" + s.key, onclick: function () { setLocal(false); } }, t("hidden_here_action")))
          : el("p", { class: "muted" }, t("no_highlights", s.title)));
        return;
      }
      var row = scrollRow(el("div", { class: "hrow-track" + (s.tiles ? " tiles" : "") }, items));
      root.appendChild(el("section", { class: "home-row", "data-shelf": s.key }, head, row));
    });
    if (data.resting) root.appendChild(el("p", { class: "muted resting" }, t("home_rest_web")));
  }
  /** « Tes autres compétitions » in the browser: a tile per competition, opening its page. */
  function webLeagueTile(lg, games) {
    games = games.slice().sort(function (a, b) { return b.date - a.date; });
    var last = games[0];
    return button({ class: "card comp-tile", "data-key": "lt-" + lg.key, onclick: function () {
        homeFilter.league = lg.key; homeFilter.more = 0;
        try { sessionStorage.setItem(STORE + ".filter", JSON.stringify(homeFilter)); } catch (e) { /* ignore */ }
        render(); scrollTo(0, 0);
      } },
      el("div", { class: "txt" }, el("div", { class: "teams" }, el("span", { class: "code", style: "background:" + safeColor(lg.color) }, leagueCode(lg.key, lg.name)), el("span", { class: "nm" }, lg.name)),
        el("div", { class: "meta" }, gameDay(last)),
        el("div", { class: "meta" }, [roundLabel(last), tn("games", games.length)].filter(Boolean).join(" · "))));
  }

  // ---------- The TV home (ralenti.app/tv): Android TV's Home.kt, screen for screen ----------
  // A rail of leagues on the left, the focused game large at the top over its picture, then a row
  // per league that scrolls sideways (Derniers matchs first). Sizes in Android's dp: --dp is 1/960
  // of the screen's width, as a 1080p TV draws Android's 960 dp.

  var tvState = { league: null, fmt: null, hero: null };
  try { var tvSaved = JSON.parse(sessionStorage.getItem(STORE + ".tvhome")); if (tvSaved) tvState = tvSaved; } catch (e) { /* keep */ }
  function tvSave() { try { sessionStorage.setItem(STORE + ".tvhome", JSON.stringify(tvState)); } catch (e) { /* ignore */ } }

  /** The newest round of a league's games (Clubs.kt latestRound): its round label, else its day. */
  function latestRound(items) {
    if (!items.length) return items;
    var k = roundLabel(items[0][0]) || dayKey(playedAt(items[0][0]));
    return items.filter(function (p) { return (roundLabel(p[0]) || dayKey(playedAt(p[0]))) === k; });
  }
  /** An MMA league's row (Clubs.kt): the latest night in the card's order, then the nights before, 15 cards at most. */
  function nightsRow(items) {
    var nights = [];
    items.forEach(function (p) { var n = p[0].event.name; if (nights.indexOf(n) < 0) nights.push(n); });
    return items.map(function (p, i) { return [p, i]; })
      .sort(function (a, b) { return nights.indexOf(a[0][0].event.name) - nights.indexOf(b[0][0].event.name) || cardRank(a[0][0]) - cardRank(b[0][0]) || a[1] - b[1]; })
      .slice(0, 15).map(function (x) { return x[0]; });
  }
  function byTier(items) {
    return items.map(function (p, i) { return [p, i]; })
      .sort(function (a, b) { return tierRank(a[0][0]) - tierRank(b[0][0]) || cardRank(a[0][0]) - cardRank(b[0][0]) || a[1] - b[1]; })
      .map(function (x) { return x[0]; });
  }
  /** Theme.kt vivid: a dark league colour lightened so it shows on the background. */
  function vivid(c) {
    c = safeColor(c);
    var h = c.length === 4 ? c.replace(/^#(.)(.)(.)$/, "#$1$1$2$2$3$3") : c.slice(0, 7);
    var rgb = [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); });
    var lin = rgb.map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    if (0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2] >= 0.12) return h;
    return "rgb(" + rgb.map(function (v) { return Math.round(v + (255 - v) * 0.3); }).join(",") + ")";
  }
  var CUPS = ["ucl", "uel", "uecl", "unl", "facup", "carabao", "copadelrey", "coppaitalia", "cdf", "pokal"];  // a trophy; UEFA's, then the national cups
  // Theme.kt Crest: not the club's badge, a coloured roundel with its short name, the colour picked
  // from the name as Android does (Java's String.hashCode), so a club has the same colour on both.
  var CREST_PALETTE = ["#E53935", "#1E88E5", "#43A047", "#FB8C00", "#8E24AA", "#00ACC1",
    "#FDD835", "#6D4C41", "#3949AB", "#D81B60", "#00897B", "#546E7A"];
  var NOISE = ["fc", "cf", "ac", "as", "sc", "ss", "de", "la", "le", "the", "al"];
  var NBA_CODES = { Hawks: "ATL", Celtics: "BOS", Nets: "BKN", Hornets: "CHA", Bulls: "CHI", Cavaliers: "CLE", Mavericks: "DAL",
    Nuggets: "DEN", Pistons: "DET", Warriors: "GSW", Rockets: "HOU", Pacers: "IND", Clippers: "LAC", Lakers: "LAL", Grizzlies: "MEM",
    Heat: "MIA", Bucks: "MIL", Timberwolves: "MIN", Pelicans: "NOP", Knicks: "NYK", Thunder: "OKC", Magic: "ORL", "76ers": "PHI",
    Suns: "PHX", "Trail Blazers": "POR", Kings: "SAC", Spurs: "SAS", Raptors: "TOR", Jazz: "UTA", Wizards: "WAS" };
  function javaHash(str) { var h = 0; for (var i = 0; i < str.length; i++) h = (Math.imul(h, 31) + str.charCodeAt(i)) | 0; return h; }
  function teamAbbrev(name) {
    if (NBA_CODES[name]) return NBA_CODES[name];
    var w = name.split(/[ -]/).filter(function (x) { return x && NOISE.indexOf(x.toLowerCase()) < 0; });
    var a = !w.length ? name.slice(0, 3) : w.length === 1 ? w[0].slice(0, 3) : w.length === 2 ? w[0].slice(0, 1) + w[1].slice(0, 2)
      : w.slice(0, 3).map(function (x) { return x.slice(0, 1); }).join("");
    return a.toUpperCase();
  }
  /** A team of a match, from the feed: matches[].teams gives its code (« OL », in a cup « ligue1:OL »), the match's
   *  league's teams its row [code, name, initials, background, text] (the user, 14 Dec 2026: « sigle d'usage et
   *  pastille A »; the crawler picks the text colour by contrast, so every screen draws the same roundel). */
  function teamOf(m, side) {
    var code = m.teams && m.teams[side], lg = leaguesByKey[m.league];
    // A night has no fighter: its roundel carries the league's code (UFC), not « U33 » from « UFC 335 ».
    if (isNight(m)) return LEAGUE_CODES[m.league] ? { code: LEAGUE_CODES[m.league], row: null } : null;
    if (!code) return null;
    var row = null;
    if (lg && lg.teams) for (var i = 0; i < lg.teams.length; i++) if (lg.teams[i][0] === code) { row = lg.teams[i]; break; }
    // A player: the initials of the draw's name for a roundel (« carlos-alcaraz »: CA), like a club's code.
    if (isTennis(m) || m.event) { var w = code.slice(code.indexOf(":") + 1).split("-"); return { code: (w[0].charAt(0) + (w.length > 1 ? w[w.length - 1].charAt(0) : "")).toUpperCase(), row: row }; }
    return { code: code.slice(code.indexOf(":") + 1), row: row };
  }
  var HEX = /^#[0-9A-Fa-f]{6}$/;
  function crest(name, team) {
    var row = team && team.row;
    if (row && row[2] && HEX.test(row[3] || "") && HEX.test(row[4] || "")) {
      // The ring is decoration (UX): the club's own colour (row[5]) even when it doesn't contrast; the initials must.
      var s = String(row[2]), ring = HEX.test(row[5] || "") ? row[5] : row[4];
      return el("span", { class: "crest pa n" + Math.min(Math.max(s.length, 2), 5), style: "--c:" + row[3] + ";--t:" + row[4] + ";--r:" + ring,
        "aria-hidden": "true" }, el("span", null, s));
    }
    // Not in the clubs' table: the former roundel, with the feed's code rather than letters made from the name.
    var c = CREST_PALETTE[(javaHash(name) & 0x7fffffff) % CREST_PALETTE.length];
    var light = c === "#FDD835", t = team && team.code ? team.code : teamAbbrev(name);
    return el("span", { class: "crest" + (light ? " light" : "") + " n" + Math.min(Math.max(t.length, 2), 5), style: "--c:" + c,
      "aria-hidden": "true" }, el("span", null, t));
  }
  function maxres(id) { return "https://i.ytimg.com/vi/" + id + "/maxresdefault.jpg"; }
  /** « Sans spoilers » (Settings › Lecture): no YouTube thumbnail, title or score, since they often give it away. */
  function noSpoil() { return prefs.spoilers === "free"; }
  function teamColor(name) { return CREST_PALETTE[(javaHash(name) & 0x7fffffff) % CREST_PALETTE.length]; }
  /** In place of a thumbnail, as on Android TV: the league's colour, darkened, and the two teams' badges with « VS ». */
  function spoilerPic(m) {
    var lg = leaguesByKey[m.league] || { color: "#445" };
    return el("div", { class: "nospoil", style: "background-color:" + safeColor(lg.color), "aria-hidden": "true" },
      isNight(m) ? el("div", { class: "vs" }, crest(m.home, null))
        : el("div", { class: "vs" }, crest(fullName(m, ord(m)[0]), teamOf(m, ord(m)[0])), el("i", null, awayFirst(m) ? "@" : "VS"), crest(fullName(m, ord(m)[1]), teamOf(m, ord(m)[1]))));
  }
  var matchOfVideo = null;
  function matchOf(id) {
    if (!matchOfVideo) { matchOfVideo = {}; (feed ? feed.matches : []).forEach(function (m) { m.videos.forEach(function (v) { matchOfVideo[v.id] = m; }); }); }
    return matchOfVideo[id] || null;
  }

  var TV_ROWS_MAX = 8;
  function tvShelves(home) {
    tvState.fmt = null;  // no length filter any more
    var leagues = followed(), lk = home ? null : tvState.league, fmt = null;
    var inScope = feed.matches.slice().sort(function (a, b) { return b.date - a.date; }).filter(function (m) {
      return (lk ? m.league === lk : prefs.leagues.indexOf(m.league) >= 0) && teamShown(m);
    });
    var counts = {}, hidden = {}, picked = [];
    inScope.forEach(function (m) {
      var vs = fmt ? m.videos.filter(function (v) { return v.fmt === fmt; }) : m.videos;
      m.videos.forEach(function (v) { if (visibleHere(v)) counts[v.fmt] = (counts[v.fmt] || 0) + 1; });
      if (!vs.length) return;
      var here = vs.filter(visibleHere);
      if (!here.length) { hidden[m.league] = (hidden[m.league] || 0) + 1; return; }
      picked.push([m, ranked({ league: m.league, videos: here }, fmt)[0]]);
    });
    var shelves = [];
    if (!lk) {
      if (leagues.length > 1 && picked.length) shelves.push({ key: "latest", title: t("latest"), items: picked.slice(0, 15), latest: true, showLeague: true });
      // A row per competition that played in the last 7 days (the game's date), in the rail's order; the others keep
      // their place in the rail only. At most 8 rows: past that, the last row has a tile per remaining competition.
      var since = Date.now() / 1000 - 7 * 86400, recent = {};
      inScope.forEach(function (m) { if (m.date >= since) (recent[m.league] = recent[m.league] || []).push(m); });
      var active = leagues.filter(function (lg) { return recent[lg.key]; });
      var room = TV_ROWS_MAX - shelves.length, rest = [];
      if (active.length > room) { rest = active.slice(room - 1); active = active.slice(0, room - 1); }
      active.forEach(function (lg) {
        shelves.push({ key: lg.key, title: lg.name, league: lg, hidden: hidden[lg.key] || 0,
          items: (function (its) { return lg.sport === "mma" ? nightsRow(its.filter(function (p) { return p[0].event; })) : byTier(latestRound(its)); })(picked.filter(function (p) { return p[0].league === lg.key; })) });
      });
      if (rest.length) shelves.push({ key: "others", title: t("home_more_t"), items: [],
        tiles: rest.map(function (lg) { return [lg, recent[lg.key]]; }) });
      if (!active.length && !rest.length) shelves.resting = true;
    } else {
      var groups = [], byKey = {};
      picked.forEach(function (p) {
        var k = roundLabel(p[0]) || dayLabel(playedAt(p[0]));
        if (!byKey[k]) { byKey[k] = []; groups.push(k); }
        byKey[k].push(p);
      });
      groups.forEach(function (k) { shelves.push({ key: k, title: k, league: leaguesByKey[lk], items: byTier(byKey[k]), inLeague: true }); });
    }
    return { shelves: shelves, counts: counts, resting: !!shelves.resting };
  }

  function tvHomeView() {
    var root = el("div", { class: "tvh" });
    if (!feed) {
      root.appendChild(el("div", { class: "tvh-empty" }, el("img", { src: "../assets/logo.svg", alt: "" }),
        el("p", null, feedError ? t("feed_error", feedError) : t("loading")),
        feedError ? button({ class: "btn", onclick: loadFeed }, t("retry")) : null));
      return root;
    }
    if (tvState.league && prefs.leagues.indexOf(tvState.league) < 0) tvState.league = null;
    var data = tvShelves(), shelves = data.shelves;
    var byId = {};
    shelves.forEach(function (s) { s.items.forEach(function (p) { byId[p[0].id] = p; }); });
    var first = shelves.filter(function (s) { return s.items.length; })[0];
    var hero = (tvState.hero && byId[tvState.hero]) || (first && first.items[0]);

    var backdrop = el("div", { class: "tvh-bd" });
    var heroBox = el("div", { class: "tvh-hero" });
    function showHero(p) {
      backdrop.textContent = ""; heroBox.textContent = "";
      if (!p) return;
      var m = p[0], v = p[1], lg = leaguesByKey[m.league] || { name: m.league, color: "#888" };
      if (!noSpoil()) {
        var img = el("img", { alt: "", src: maxres(v.id) });
        img.onerror = function () { if (img.src !== thumb(v.id)) img.src = thumb(v.id); };
        backdrop.appendChild(img);
      }
      backdrop.appendChild(el("div", { class: "shade" }));
      var src = source(v.src), blocked = availableIn(v, prefs.country) === false;
      heroBox.appendChild(el("div", { class: "l1" },
        tvState.league ? null : el("span", { class: "lchip", style: "background:" + safeColor(lg.color) }, lg.name),
        el("span", { class: "when" }, (gameLine(m) ? gameLine(m) + " · " : "") + kickLabel(m))));
      var o = ord(m);
      heroBox.appendChild(isNight(m) ? el("div", { class: "l2" }, crest(m.home, null), el("span", null, m.home))
        : el("div", { class: "l2" }, crest(fullName(m, o[0]), teamOf(m, o[0])), el("span", null, fullName(m, o[0])), el("i", null, awayFirst(m) ? "@" : "VS"),
        crest(fullName(m, o[1]), teamOf(m, o[1])), el("span", null, fullName(m, o[1]))));
      // Channel, spoken language (a voice and a flag), length: a dot only between two of them (UX).
      var facts = [src.official ? null : el("span", null, src.short || src.name),
        v.lang ? el("span", { class: "lang", title: (feed.languages || {})[v.lang] || v.lang },
          el("span", { class: "voice", html: ICON.voice }), flag(langCountry(v.lang, src.country) || "")) : null,
        el("span", null, fmtLabel(v.fmt, m, v.dur) + (v.dur ? " " + duration(v.dur) : ""))].filter(Boolean);
      heroBox.appendChild(el("div", { class: "l3" },
        facts.map(function (f, i) { return i ? [el("i", null, "·"), f] : f; }),
        blocked ? el("span", { class: "pill warn" }, el("span", { class: "ico", html: ICON.lock }), notInHere())
          : youtubeOnly(v) ? el("span", { class: "pill" }, t("opens_youtube")) : null,
        m.videos.filter(visibleHere).length > 1 ? el("span", { class: "muted" }, t("versions_n", m.videos.filter(visibleHere).length)) : null));
    }
    showHero(hero);

    // Top bar: the lengths, then (International) where you are, Local/International, favourites, settings.
    var local = prefs.onlyHere;
    function topBtn(key, icon, label, onclick, extra) {
      return button({ class: "tvh-tb icon-only" + (extra || ""), "data-key": key, "aria-label": label, onclick: onclick },
        el("span", { class: "ic", html: icon }), el("span", { class: "tip", "aria-hidden": "true" }, label));
    }
    var bar = el("div", { class: "tvh-top" },
      el("div", { class: "tabs" }, tvState.league ? null : addLeaguesChip()),
      spoilerMark("tvh-spoil"), scopeSwitch("tvh-scope"),
      topBtn("sources", ICON.star, t("best_channels"), function () { go("#/sources"); }),
      topBtn("settings", ICON.gear, t("settings"), function () { go("#/settings"); }));

    var rows = el("div", { class: "tvh-rows" }, tvState.league ? null : firstBanner());
    var firstShelf = !tvState.league;
    shelves.forEach(function (s) {
      if (s.tiles) {
        rows.appendChild(el("section", { class: "tvh-shelf", "data-shelf": s.key }, el("h2", null, el("b", { style: "background:var(--muted)" }), s.title),
          el("div", { class: "tvh-row" }, s.tiles.map(function (x) { return tvLeagueTile(x[0], x[1]); }))));
        return;
      }
      if (!s.items.length && tvState.league) return;
      var color = s.latest ? "var(--accent)" : vivid(s.league && s.league.color);
      var box = el("section", { class: "tvh-shelf", "data-shelf": s.key },
        el("h2", null, el("b", { style: "background:" + color }), s.title,
          s.latest ? el("i", { class: "dot" }) : s.league && !s.inLeague && manySports() ? el("span", { class: "em" }, CUPS.indexOf(s.league.key) >= 0 ? "\uD83C\uDFC6" : sportEmoji(s.league.sport)) : null));
      if (!s.items.length) box.appendChild(s.hidden
        ? el("div", { class: "tvh-note" }, tn("hidden_here", s.hidden),
          button({ class: "btn ghost", "data-key": "intl-" + s.key, onclick: function () { setLocal(false); } }, t("hidden_here_action")))
        : el("div", { class: "tvh-note" }, t("no_highlights", s.title)));
      else {
        var cards = s.items.map(function (p) { return tvCard(p[0], p[1], s.showLeague); });
        if (firstShelf) { firstShelf = false; var mc = moreLeaguesCard(); if (mc) cards.push(mc); }
        box.appendChild(el("div", { class: "tvh-row" }, cards));
      }
      rows.appendChild(box);
    });
    if (data.resting) rows.appendChild(el("div", { class: "tvh-note" }, t("home_rest")));

    // The focused card: the banner describes it, its row scrolls to it, and the rows put it right under the banner.
    rows.addEventListener("focusin", function (e) {
      var c = e.target.closest && e.target.closest(".tvc");
      var shelf = e.target.closest && e.target.closest(".tvh-shelf");
      if (shelf) rows.scrollTop = shelf.offsetTop - rows.offsetTop;
      if (!c) return;
      var row = c.parentNode, rr = row.getBoundingClientRect(), cr = c.getBoundingClientRect();
      var cs = getComputedStyle(row), pad = parseFloat(RTL ? cs.paddingRight : cs.paddingLeft) || 0;
      if (cr.left < rr.left + pad || cr.right > rr.right - pad)
        row.scrollLeft += RTL ? cr.right - (rr.right - pad) : cr.left - (rr.left + pad);
      var id = c.getAttribute("data-id");
      if (id !== tvState.hero && byId[id]) { tvState.hero = id; tvSave(); showHero(byId[id]); }
    });

    var rail = el("nav", { class: "tvh-rail" },
      el("div", { class: "logo" }, el("img", { src: "../assets/logo.svg", alt: "Ralenti" })),
      railItem(null, el("span", { class: "ic", html: ICON.home }), t("all_leagues")),
      el("div", { class: "leagues" }, followed().map(function (lg) {
        return railItem(lg.key, el("span", { class: "code", style: "background:" + safeColor(lg.color) }, leagueCode(lg.key, lg.name)), lg.name);
      })));
    function railItem(key, icon, label) {
      return button({ class: "tvh-ri" + (tvState.league === key ? " on" : ""), "data-key": "rail-" + (key || "all"), "aria-label": label,
        onclick: function () {
          tvState.league = key; tvState.hero = null; tvSave(); render();
          var c = app.querySelector(".tvc"); if (c) c.focus();
        } }, icon, el("span", { class: "name" }, label));
    }

    root.appendChild(backdrop);
    root.appendChild(el("div", { class: "tvh-main" }, el("div", { class: "tvh-head" }, bar, heroBox), rows));
    root.appendChild(rail);
    return root;
  }

  /** « Tes autres compétitions »: the code on its colour, the name, the last game's date, then the round and games in 7 days;
   *  OK opens the competition, as its rail item does. */
  /** The day of a game, short and without its time: « MAR 8/12 ». */
  function gameDay(m) { return kickLabel({ date: m.kickoff || m.date }); }
  function tvLeagueTile(lg, games) {
    games = games.slice().sort(function (a, b) { return b.date - a.date; });
    var last = games[0], round = roundLabel(last);
    return button({ class: "tvc tvl", "data-key": "lt-" + lg.key, onclick: function () {
        tvState.league = lg.key; tvState.hero = null; tvSave(); render();
        var c = app.querySelector(".tvc"); if (c) c.focus();
      } },
      el("div", { class: "t1" }, el("span", { class: "code", style: "background:" + safeColor(lg.color) }, leagueCode(lg.key, lg.name)), el("span", { class: "nm" }, lg.name)),
      el("div", { class: "t2" }, gameDay(last)),
      el("div", { class: "t2" }, [round, tn("games", games.length)].filter(Boolean).join(" · ")));
  }
  /** A card as on Android TV: the picture with its length (and the league on Derniers matchs), then the teams and one line. */
  function tvCard(m, v, showLeague) {
    var lg = leaguesByKey[m.league] || { name: m.league, color: "#888" };
    var blocked = availableIn(v, prefs.country) === false;
    var src = source(v.src);
    var line = (isTennis(m) ? [roundLabel(m)] : m.event ? [mmaLine(m)] : src.official ? [] : [src.short || src.name]).concat(m.event ? [] : [kickLabel(m)]).join(" · ");
    return button({ class: "tvc", "data-key": "m-" + m.id, "data-id": m.id, onclick: function () { go("#/m/" + encodeURIComponent(m.id)); } },
      el("div", { class: "pic" }, thumbImg(v.id, m),
        showLeague ? el("span", { class: "lchip", style: "background:" + safeColor(lg.color) }, lg.name) : null,
        blocked ? el("span", { class: "lock", html: ICON.lock }) : youtubeOnly(v) ? ytMark() : null,
        v.dur ? el("span", { class: "dur" }, duration(v.dur)) : null),
      el("div", { class: "t1" }, sides(m, " vs ")),
      el("div", { class: "t2" }, line));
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
    page.appendChild(el("p", { class: "muted" }, sportEmoji(lg.sport), " " + lg.name));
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
    var tennis = isTennis(m);
    var meta = gameLine(m) ? [gameLine(m)] : source(v.src).official ? [] : [source(v.src).short || source(v.src).name];
    return button({ class: "card", "data-key": "m-" + m.id, onclick: function () { go("#/m/" + encodeURIComponent(m.id)); } },
      el("div", { class: "thumb" },
        thumbImg(v.id, m),
        v.dur ? el("span", { class: "dur" }, duration(v.dur)) : null,
        blocked ? el("span", { class: "lock", html: ICON.lock }) : youtubeOnly(v) ? ytMark() : null),
      el("div", { class: "txt" },
        el("div", { class: "league" }, el("time", { class: "kick" }, kickLabel(m)),
          showLeague ? el("span", { class: "lcode", title: lg.name }, tennis ? sportEmoji("tennis") : m.event ? null : placeOf(m.league).flag, (m.event ? "" : " ") + leagueCode(m.league, lg.name)) : null),
        el("div", { class: "teams" }, sidesEl(m)),
        meta.length ? el("div", { class: "meta" }, meta.join(" · ")) : null));
  }
  /** Only opens in YouTube: YouTube's red play mark in the picture's corner, where the lock goes (Home.kt). */
  function ytMark() {
    return el("span", { class: "ytmark", role: "img", "aria-label": t("opens_youtube"), title: t("opens_youtube"), html: ICON.play });
  }
  /** A league's short name on the cards (Home.kt leagueCode). */
  var LEAGUE_CODES = { nba: "NBA", nhl: "NHL", nfl: "NFL", mlb: "MLB", epl: "PL", laliga: "LL", seriea: "SA", bundesliga: "BL", ligue1: "L1",
    eredivisie: "ED", ligaportugal: "LP", saudi: "SPL", superlig: "SL", proleague: "JPL", gsl: "GSL", championship: "CHA", scotprem: "SCO", j1: "J1", betclicelite: "BE", euroleague: "EL",
    top14: "T14", sixnations: "6N", nationschamp: "NC", ucl: "UCL", uel: "UEL", uecl: "ECL", unl: "UNL",
    thaileague: "T1", vleague: "VL", idsl: "BRI", aseancup: "AFF", ligamx: "MX", mls: "MLS", lpf: "LPF", brasileirao: "BR",
    championscup: "CC", challengecup: "ChC", ao: "AO", facup: "FA", carabao: "EFL", copadelrey: "CdR", coppaitalia: "CI", cdf: "CdF", pokal: "DFB", ufc: "UFC", pfl: "PFL", oktagon: "OKT", cagewarriors: "CW" };
  function leagueCode(key, name) { return LEAGUE_CODES[key] || String(name || key).slice(0, 3).toUpperCase(); }
  /** Where "Open in YouTube" goes. A Samsung TV's browser gets YouTube's TV interface: the desktop site
   *  stops there at its cookie window. Return stays inside YouTube; the Tizen app will open the YouTube app. */
  function ytUrl(id) {
    return (/Tizen/i.test(UA) ? "https://www.youtube.com/tv#/watch?v=" : "https://www.youtube.com/watch?v=") + encodeURIComponent(id);
  }
  function safeColor(c) { return /^#[0-9A-Fa-f]{3,8}$/.test(c || "") ? c : "#888"; }

  function footer() {
    return el("div", { class: "foot" },
      feed ? el("span", null, t("web_updated", ago(feed.generated))) : null,
      el("a", { href: "../", class: "focusable", lang: "en", translate: "no" }, "ralenti.app"),  // the site: the logo now stays in the app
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
    clearTvp(); clearWend();
    if (player.yt && player.yt.destroy) try { player.yt.destroy(); } catch (e) { /* gone */ }
    if (SHELL) toShell({ ralenti: "playing", on: false });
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
    var stageName = m && stageOrCode((m.round || {}).stage);
    // Someone who opens a shared link sees where they are: Ralenti, then the way back (UX, match page).
    root.appendChild(el("div", { class: "bar" },
      button({ class: "icon-btn", "aria-label": t("back"), "data-key": "back", html: ICON.back, onclick: back }),
      el("span", { class: "crumb" }, el("b", null, lg ? lg.name : ""),
        m && gameLine(m, true) ? el("span", null, " · " + gameLine(m, true)) : stageName ? el("span", null, " · " + stageName) : null)));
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
    root.appendChild(moreGames(m));
    if (!TV && !SHELL) root.appendChild(el("p", { class: "web-foot" },
      el("a", { href: "../" }, "Ralenti"), " · " + t("web_tagline") + " · " + t("web_free_line") + " · ",
      el("a", { href: "../#installer" }, t("web_install_tv"))));
    if (first) startPlayer(stage, first);
    else if (availableIn(player.current, prefs.country) === false) showPoster(stage, player.current, notInHere(), false, true);
    else { var yo = youtubeOnly(player.current); showPoster(stage, player.current, yo ? t("web_only_yt", source(player.current.src).name) : t("web_none_here"), yo); }
    renderGameSide();
    return root;
  }

  // ---------- TV: a game's versions (MatchScreen.kt), then the full-screen player ----------

  var tvOpenedAt = 0;
  /** Every version of one game, best first for this user, with where each plays. OK plays one full
   *  screen; a version only YouTube may show opens there. */
  function tvMatchView() {
    var m = findMatch(view.id);
    var root = el("div", { class: "tvm" });
    if (!m) {
      root.appendChild(el("div", { class: "tvh-empty" }, el("p", null, feed ? t("no_highlights", "") : feedError ? t("feed_error", feedError) : t("loading"))));
      return root;
    }
    tvOpenedAt = Date.now();
    tvPrepare(ranked(m).filter(function (x) { return triable(x) && visibleHere(x); })[0]);
    var lg = leaguesByKey[m.league] || { name: m.league, color: "#888" };
    // Local: only what plays here, as on Android TV (the count too).
    var list = ranked(m).filter(visibleHere);
    var top = list[0] || ranked(m)[0];
    var bd = el("div", { class: "tvm-bd" });
    if (top && !noSpoil()) {
      var img = el("img", { alt: "", src: maxres(top.id) });
      img.onerror = function () { if (img.src !== thumb(top.id)) img.src = thumb(top.id); };
      bd.appendChild(img);
    }
    bd.appendChild(el("div", { class: "shade" }));
    var d = new Date(playedAt(m) * 1000), day;  // the day it was played, not the day its first video came out
    try { day = d.toLocaleDateString(LOC, { weekday: "long", day: "numeric", month: "long", year: "numeric" }); } catch (e) { day = d.toDateString(); }
    var head = el("div", { class: "tvm-head" }, bd,
      el("div", { class: "tvm-id" },
        el("div", { class: "l1" }, el("span", { class: "lchip", style: "background:" + safeColor(lg.color) }, lg.name),
          el("span", { class: "when" }, CUPS.indexOf(lg.key) >= 0 ? "\uD83C\uDFC6" : sportEmoji(lg.sport), "  " + day + (gameLine(m) ? " · " + gameLine(m) : ""))),
        drawnSides(m).map(function (i) { return el("div", { class: "tm" }, crest(fullName(m, i), teamOf(m, i)), el("span", null, fullName(m, i)), m.score && !noSpoil() ? el("b", null, scoreOf(m, i)) : null); }),
        el("div", { class: "n" }, tn("match_versions", list.length))));
    root.appendChild(head);
    var rows = el("div", { class: "tvm-rows" });
    list.forEach(function (v, i) {
      var src = source(v.src), a = availableIn(v, prefs.country);
      var langName = (feed.languages || {})[v.lang] || String(v.lang || "").toUpperCase();
      rows.appendChild(button({ class: "tvm-row", "data-key": "v-" + v.id, onclick: function () { tvPlay(m, v); }, onfocus: function () { tvCueSoon(v); } },
        el("div", { class: "pic" }, thumbImg(v.id, m), v.dur ? el("span", { class: "dur" }, duration(v.dur)) : null),
        el("div", { class: "txt" },
          el("div", { class: "nm" }, flag(src.country), el("span", null, src.name || v.src),
            i === 0 && list.length > 1 && a !== false ? el("span", { class: "pill best" }, "★ " + t("best_for_you")) : null,
            src.official ? el("span", { class: "pill" }, t("official")) : null),
          el("div", { class: "pills" }, el("span", { class: "pill" }, langName), el("span", { class: "pill" }, fmtLabel(v.fmt, m, v.dur)),
            el("span", { class: "pill" }, t("posted", ago(v.published))),
            viewsLabel(v) ? el("span", { class: "pill" }, viewsLabel(v)) : null,
            !triable(v) ? el("span", { class: "pill" }, t("opens_youtube")) : null),
          a === false ? el("div", null, el("span", { class: "pill warn" }, el("span", { class: "ico", html: ICON.lock }),
              notInHere(), whereAvailable(v)))
            : a === true ? el("div", { class: "ok" }, t("available_here")) : null,
          noSpoil() ? null : el("div", { class: "ti" }, v.title || ""))));
    });
    // « Mon pays »: the versions kept for other countries, in one line (Android TV, 3b238d0; UX « retirer », 15 Dec).
    var hiddenN = m.videos.length - list.length;
    if (hiddenN > 0) rows.appendChild(el("div", { class: "tvh-note tvm-hidden" }, tn("versions_elsewhere", hiddenN),
      button({ class: "btn ghost", "data-key": "to-vpn-hidden", onclick: function () { go("#/vpn"); } }, t("see_other_country") + FWD)));
    root.appendChild(rows);
    return root;
  }
  /** " · disponible dans : 🇫🇷 🇧🇪 +3" (Strings.kt whereAvailable). */
  function whereAvailable(v) {
    var a = v.region && v.region.allowed;
    if (!a) return null;
    if (!a.length) return " · " + t("nowhere");
    if (a.length === 1) return [" · ", tWith("available_only", [flag(a[0])])];
    return [" · ", tWith("available_in", a.slice(0, 8).map(function (c, i) { return [i ? " " : "", flag(c)]; })), a.length > 8 ? " +" + (a.length - 8) : ""];
  }
  /** OK on a version: the built-in player, or YouTube when the channel allows only YouTube. The OK
   *  that opened the page may come twice: nothing for a second (MatchScreen.kt). */
  function tvPlay(m, v) {
    if (Date.now() - tvOpenedAt < 1000) return;
    if (!triable(v)) {
      // The channel's name when the feed knows it, as on the « Voir sur YouTube » poster.
      var src = feed && feed.sources && feed.sources[v.src];
      toast(src && src.name ? t("player_fallback", src.name) : t("player_opening"));
      toYouTube(v.id); return;
    }
    // Started here, inside the key press: a TV browser lets a video start only close to one (UX, Tizen 10).
    tvStart(m, v, true);
    go("#/m/" + encodeURIComponent(m.id) + "/p/" + encodeURIComponent(v.id));
  }
  /** The full-screen player lives outside the pages, made once and kept: re-creating YouTube's frame
   *  for each video took longer than a TV browser keeps a key press valid, so nothing started alone. */
  var tvHost = null;
  function tvHostStage(cue) {
    if (!tvHost) {
      tvHost = el("div", { class: "tvp", id: "tvp-host" });
      var stage = el("div", { class: "stage tvp-stage", id: "stage" });
      tvHost.appendChild(stage);
      document.body.appendChild(tvHost);
      startPlayer(stage, null, cue);
      player.cued = cue ? cue.id : null;
    }
    return tvHost.firstChild;
  }
  /** The kept player never got ready (UX, Tizen 10: "Loading…" for good): a new one for this video. */
  function tvRebuild(v) {
    var stage = tvHostStage();
    if (player.yt && player.yt.destroy) try { player.yt.destroy(); } catch (e) { /* gone */ }
    player.yt = null; player.ready = false; player.pending = null; player.cued = null;
    player.rebuilt = (player.rebuilt || 0) + 1;
    startPlayer(stage, v);
    var m = findMatch(player.view); if (m) tvPlayerChrome(stage, m, v);
    // Without a key press it will likely wait for one: say so now (gone as soon as it plays).
    stage.classList.add("needs-ok");
  }
  function tvAlive() { var f = document.getElementById("yt"); return !!(player.yt && player.ready && f && f.tagName === "IFRAME" && tvHost && tvHost.contains(f)); }
  /** Made while the versions page shows, so OK finds it ready. */
  function tvPrepare(cue) {
    if (!TV) return;
    var had = !!tvHost;
    tvHostStage(cue);
    if (had && cue) tvCue(cue);
  }
  /** Cues v in the kept player while it waits off screen. */
  function tvCue(v) {
    if (!v || !tvAlive() || !tvOff() || player.cued === v.id || !triable(v)) return;
    tvPreload(v.id);
  }
  /** Loads id muted in the kept player and holds it at the start (paused if the browser lets it play). */
  function tvPreload(id) {
    try { player.yt.mute(); player.yt.loadVideoById(id); player.cued = id; } catch (e) { /* not now */ }
  }
  /** A preloaded video that started by itself, off screen or behind what's next: held at the start. */
  function tvHolding() { return tvOff() || !!(tvp && tvp.ended); }
  var tvCueTimer = null;
  function tvCueSoon(v) { clearTimeout(tvCueTimer); tvCueTimer = setTimeout(function () { tvCue(v); }, 250); }
  /** Plays v full screen; gesture: called from the key press itself. */
  function tvStart(m, v, gesture) {
    var stage = tvHostStage();
    if (!tvAlive() && !stage.querySelector("iframe, #yt")) { player.yt = null; player.ready = false; startPlayer(stage, null); }
    player.view = m.id;
    player.list = ranked(m).filter(function (x) { return triable(x); });
    player.current = v;
    player.infoEl = player.listEl = null;
    player.stageEl = stage;
    player.needsSound = false; player.userPaused = false;
    stage.classList.remove("needs-ok", "paused", "muted");
    tvHost.classList.add("on");
    tvPlayerChrome(stage, m, v);
    if (tvAlive()) {
      var p = player.yt;
      // With a key press the sound is allowed; else muted, which browsers allow (unmuted once it plays).
      // Preloaded already: play, which starts at once; else load. Started muted (always allowed), the
      // sound given in the same key press, as OK on 🔇 does (UX, 7th test: unmuted first, it stayed muted).
      var st = p.getPlayerState ? p.getPlayerState() : -1;
      p.mute();
      try { p.setPlaybackRate(1); } catch (e) { /* not ready */ }
      if (player.cued === v.id && st !== 0 && st !== 1) p.playVideo(); else p.loadVideoById(v.id);
      player.cued = null;
      // Where the sound at the start was refused before (Tizen: the page's key press does not reach YouTube's frame),
      // no new attempt: it cost 2 s and a second start (forge, 27 Dec 2026). Muted at once, OK gives the sound.
      if (tvSoundOk || (gesture && !tvSoundNo())) p.unMute();
      else if (tvSoundNo()) { player.needsSound = true; stage.classList.add("muted"); }
      startWatch(p, stage);
    } else {
      player.pending = v.id;  // played when the frame is ready
      clearTimeout(player.readyTimer);
      player.readyTimer = setTimeout(function () { if (!player.ready && player.current === v && !tvOff()) tvRebuild(v); }, 4000);
    }
  }
  function tvStop() {
    if (!tvHost) return;
    player.cued = null;
    clearTimeout(player.readyTimer);
    tvHost.classList.remove("on");
    clearTvp();
    player.pending = null;
    clearTimeout(player.watch);
    if (tvAlive()) try { player.yt.stopVideo(); } catch (e) { /* gone */ }
  }
  /** The kept player is off screen: nothing may start it again. */
  function tvOff() { return TV && tvHost && !tvHost.classList.contains("on"); }
  function toYouTube(id) {
    if (SHELL) { toShell({ ralenti: "youtube", id: id }); return; }
    location.href = ytUrl(id);
  }
  /** The full-screen player: OK pauses, ◀ ▶ seek, Back returns to the versions. At the end, back too. */
  function tvPlayerView() {
    var m = findMatch(view.id);
    var root = el("div", { class: "tvp" });
    var v = m && m.videos.filter(function (x) { return x.id === view.vid; })[0];
    if (!v) { root.appendChild(el("div", { class: "tvh-empty" }, el("p", null, feed ? t("no_highlights", "") : t("loading")))); return root; }
    // Already started by the OK (or by what's next): the page under it is only a black placeholder.
    if (!(tvp && tvp.v === v && player.current === v && tvHost && tvHost.classList.contains("on"))) tvStart(m, v, false);
    root.classList.add("tvp-ph");
    return root;
  }

  // ---------- TV: the best channels per league (Sources.kt), the home's star ----------

  var MEDALS = ["#FFC94D", "#CFD8DC", "#D7A15E"];
  var srcLang = null;
  /** "Which channel has the best highlights?", per league, in the chosen language: covered games,
   *  then the user's length, then speed (Ranking.bestSources). OK opens the channel on YouTube. */
  function tvSourcesView() {
    var root = el("div", { class: "tvsrc" });
    if (!feed) { root.appendChild(el("p", { class: "muted" }, t("loading"))); return root; }
    var lang = srcLang || favLang(), langs = feed.languages || {}, stats = feed.stats || [];
    root.appendChild(el("h1", null, t("best_channels")));
    root.appendChild(el("p", { class: "h" }, t("sources_h")));
    root.appendChild(el("div", { class: "langs" }, Object.keys(langs).map(function (code) {
      return button({ class: "chip" + (code === lang ? " on" : ""), "data-key": "sl-" + code,
        onclick: function () { srcLang = code; render(); } }, code === lang ? "\u2713 " + langs[code] : langs[code]);
    })));
    var order = function (k) { var i = prefs.leagues.indexOf(k); return i < 0 ? 99 : i; };
    feed.leagues.slice().sort(function (a, b) { return order(a.key) - order(b.key); }).forEach(function (lg) {
      var ranked = stats.filter(function (s) { return s.league === lg.key && s.lang === lang; })
        .sort(function (a, b) { return sourceScore(b) - sourceScore(a); });
      root.appendChild(el("h2", null, el("i", { style: "background:" + vivid(lg.color) }), el("span", null, lg.name),
        el("span", { class: "em" }, CUPS.indexOf(lg.key) >= 0 ? "🏆" : sportEmoji(lg.sport))));
      if (!ranked.length) {
        var seen = {}, others = stats.filter(function (s) { return s.league === lg.key; })
          .sort(function (a, b) { return sourceScore(b) - sourceScore(a); })
          .map(function (s) { return s.lang; }).filter(function (l) { return !seen[l] && (seen[l] = 1); }).slice(0, 3)
          .map(function (l) { return langs[l] || l; });
        root.appendChild(el("p", { class: "none" }, t("no_channel_in", langs[lang] || lang) + (others.length ? " " + t("available_langs", others.join(", ")) : "")));
      }
      ranked.slice(0, 4).forEach(function (s, i) {
        var src = source(s.src), fm = s.formats || {}, main = null;
        for (var f in fm) if (main === null || fm[f] > fm[main]) main = f;
        root.appendChild(button({ class: "tvsrc-row", "data-key": "src-" + lg.key + "-" + s.src + "-" + s.lang,
          onclick: function () { if (src.channel) location.href = "https://www.youtube.com/channel/" + encodeURIComponent(src.channel) + "/videos"; } },
          el("span", { class: "rank", style: i < 3 ? "background:" + MEDALS[i] + ";color:var(--bg)" : null }, String(i + 1)),
          el("div", { class: "txt" },
            el("div", { class: "nm" }, flag(s.country), el("b", null, src.name || s.src), el("span", { class: "c" }, countryName(s.country)),
              src.official ? el("span", { class: "pill" }, t("official")) : null),
            el("div", { class: "facts" }, [s.medianDur ? "~" + duration(s.medianDur) : null,
              main ? t("mostly", fmtLabel(main, { league: lg.key }, s.medianDur)) : null,
              (s.medianDelayH || 0) < 0.5 ? t("first_to_post") : t("after_first", String(s.medianDelayH))].filter(Boolean).join("  ·  "))),
          el("div", { class: "cov" }, el("b", null, t("games_of", s.matches, s.of)),
            el("i", { class: "fbar" }, el("i", { style: "width:" + Math.round(Math.max(0, Math.min(1, s.coverage || 0)) * 100) + "%" })))));
      });
    });
    return root;
  }

  // ---------- TV player controls (PlayerScreen.kt): Ralenti's bar, seeking that speeds up, what's next ----------

  var tvp = null, tvChained = false, tvListFromApp = false, tvSoundOk = false;  // chained: playing what came next, Back goes home (App.kt)  // { m, v, stage, ctl, bar, fill, time, icon, pos, dur, scrub, run, lastSeek, seekTimer, hideTimer, tick, started, ended, next, left }
  /** Ralenti's own bar over the video, a cover until the first frame (no spoiling title card), and
   *  at the end the next game of the league with a countdown. */
  function tvPlayerChrome(stage, m, v) {
    clearTvp();
    var tvKeysEl;
    var cover = el("div", { class: "tvp-cover" }, el("img", { src: "../assets/logo.svg", alt: "" }),
      el("b", null, fullSides(m)), el("span", null, t("player_loading")));
    var icon = el("span", { class: "pp" });
    // Muted by the browser's rule: in our bar, not over YouTube's title.
    var sndEl = el("span", { class: "snd" }, t("web_ok_for_sound"));
    var fill = el("i"), bar = el("div", { class: "prog" }, fill), time = el("span", { class: "time" });
    var src = source(v.src);
    // Two lines (the user, 22 Dec 2026): the timeline, then the pills (language, speed). All of it in our
    // bar, under the picture: nothing of YouTube's player is hidden or covered.
    // « Taking a while? » too is a pill of our bar, at the same place: as a box over the picture it reached the
    // edge of YouTube's own play button (forge, 27 Dec 2026), and nothing of YouTube's is ever covered.
    var slow = el("span", { class: "slow" }), pills = el("div", { class: "pills" }), list = el("div", { class: "tvp-list" });
    var ctl = el("div", { class: "tvp-ctl" },
      el("div", { class: "row" }, icon, el("b", { class: "ti" }, fullSides(m)), sndEl, slow, el("span", { class: "src" }, (src.short || src.name) + " · " + langOf(v))),
      bar, el("div", { class: "row pl" }, pills, time), tvKeysEl = el("div", { class: "keys" }, t("player_keys")), list);
    stage.appendChild(cover); stage.appendChild(ctl);
    tvp = { keys: tvKeysEl, snd: sndEl, m: m, v: v, stage: stage, ctl: ctl, bar: bar, fill: fill, time: time, icon: icon, cover: cover,
      slow: slow, pills: pills, list: list, zone: "time", pill: 0, items: null, sel: 0, rate: 1,
      at: Date.now(), pos: 0, dur: v.dur || 0, scrub: null, run: 0, lastSeek: 0, started: false, ended: false };
    tvp.tick = setInterval(tvpUpdate, 500);
    tvpDraw();
    tvpShow();
  }
  /** Without a picture after this long, the bar offers another version while the loading goes on; it leaves as soon
   *  as the video moves. 10 s (UX, 27 Dec 2026): starts measured from 0.9 to 8.4 s on the Samsung emulator (forge),
   *  and at 6 s the line showed over videos about to start. */
  var TVP_SLOW_MS = 10000;
  var langNames = null;
  /** A version's language, named in the app's language (« Anglais », not « English »: UX, 22 Dec 2026); the feed's
   *  own name where the browser cannot name languages (older TVs). */
  function langOf(v) {
    var own = (feed.languages || {})[v.lang] || String(v.lang || "").toUpperCase(), n = null;
    try { langNames = langNames || new Intl.DisplayNames([LOC], { type: "language" }); n = langNames.of(v.lang); } catch (e) { /* no Intl.DisplayNames */ }
    return n && n !== v.lang ? n.charAt(0).toLocaleUpperCase(LOC) + n.slice(1) : own;
  }
  /** The game's other versions that play here, as the versions page lists them; the one playing always among them. */
  function tvpVersions() {
    var l = ranked(tvp.m).filter(function (x) { return triable(x) && visibleHere(x) && availableIn(x, prefs.country) !== false; });
    if (l.indexOf(tvp.v) < 0) l.unshift(tvp.v);
    return l;
  }
  function rateLabel(r) {
    var s; try { s = new Intl.NumberFormat(LOC, { maximumFractionDigits: 2 }).format(r); } catch (e) { s = String(r); }
    return s + "×";
  }
  function tvpRates() {
    var r = []; try { r = player.yt.getAvailablePlaybackRates() || []; } catch (e) { /* not ready */ }
    return r.length ? r : [1];
  }
  function tvpPillList() {
    // No subtitles pill: for sports highlights YouTube's embedded player lists no track (tried on five channels with
    // the module loaded, 22 Dec 2026), and a list holding only « Off » is no setting. No definition either: the
    // embedded player ignores the request.
    return [{ k: "lang", label: t("lang_t"), value: langOf(tvp.v) },
      { k: "speed", label: t("player_speed"), value: rateLabel(tvp.rate) }];
  }
  /** The pills, the open list and the help line, from tvp.zone ("time", "pills", "list"). */
  function tvpDraw() {
    if (!tvp) return;
    var ps = tvpPillList(), on = null;
    tvp.pills.textContent = "";
    ps.forEach(function (p, i) {
      var e = el("span", { class: "pill" + (tvp.zone !== "time" && i === tvp.pill ? " on" : "") }, el("small", null, p.label), p.value);
      if (i === tvp.pill) on = e;
      tvp.pills.appendChild(e);
    });
    tvp.ctl.classList.toggle("dim", tvp.zone !== "time");
    tvp.ctl.classList.toggle("listing", tvp.zone === "list");
    tvp.list.textContent = "";
    if (tvp.zone === "list" && tvp.items) {
      tvp.list.appendChild(el("span", { class: "h" }, tvp.head));
      // Five lines at most, around the one chosen.
      var n = tvp.items.length, from = Math.max(0, Math.min(tvp.sel - 2, n - 5));
      tvp.items.slice(from, from + 5).forEach(function (it, i) {
        tvp.list.appendChild(el("div", { class: (it.cur ? "cur" : "") + (from + i === tvp.sel ? " f" : "") }, (it.cur ? "✓ " : "") + it.text, it.side ? el("span", null, it.side) : null));
      });
      if (on) {
        // Under its pill, but never near the screen's centre, where YouTube puts its play button: the list's inner edge
        // stays 60 px (at 1920) short of it (UX, 27 Dec 2026: a wide first pill pushed the speed list onto the button).
        var W = tvp.ctl.clientWidth, most = Math.max(0, W * 0.46875 - (tvp.list.offsetWidth || W * 0.27));
        if (RTL) { tvp.list.style.left = "auto"; tvp.list.style.right = Math.min(W - on.offsetLeft - on.offsetWidth, most) + "px"; }
        else tvp.list.style.left = Math.min(on.offsetLeft, most) + "px";
      }
    }
    tvpHelp();
  }
  function tvpHelp() {
    var k = tvp.zone === "list" ? tvpPillList()[tvp.pill].k : "";
    var keys = tvp.zone === "pills" ? t("player_keys_pill")
      : k === "lang" ? t("player_keys_versions") : k ? t("player_keys_list")
      : tvp.stage.classList.contains("needs-ok") ? t("player_keys").split(" \u00B7 ").pop()  // « Back exit »: the pill says the rest
      : t(tvpPlaying() || !tvp.started ? "player_keys" : "player_keys_paused");
    if (tvp.keys.textContent !== keys) tvp.keys.textContent = keys;
  }
  /** OK on a pill: its list, above the bar. */
  function tvpOpenList() {
    var k = tvpPillList()[tvp.pill].k, items;
    if (k === "lang") {
      tvp.head = t("lang_t") + " · " + t("player_versions_title");
      items = tvpVersions().map(function (x) {
        var s = source(x.src);
        return { text: langOf(x) + " · " + (s.short || s.name), side: x.dur ? duration(x.dur) : "", cur: x === tvp.v, go: function () { tvpSwitch(x); } };
      });
    } else {
      tvp.head = t("player_speed");
      items = tvpRates().map(function (r) { return { text: rateLabel(r), cur: r === tvp.rate, go: function () { tvpRate(r); } }; });
    }
    tvp.items = items; tvp.sel = 0;
    items.forEach(function (it, i) { if (it.cur) tvp.sel = i; });
    tvp.zone = "list";
    tvpDraw();
  }
  /** Another version of the game: another video, from its start. */
  function tvpSwitch(x) {
    if (!tvp || x === tvp.v) return;
    var m = tvp.m;
    tvStart(m, x, true);
    location.replace("#/m/" + encodeURIComponent(m.id) + "/p/" + encodeURIComponent(x.id));
  }
  /** One of YouTube's speeds, for this video only: the next one starts at 1× again (tvStart). */
  function tvpRate(r) {
    tvp.rate = r;
    try { player.yt.setPlaybackRate(r); } catch (e) { /* not ready */ }
  }
  /** A key outside the timeline: the focus goes back to it alone after 10 s without one (the definition pill's rule on
   *  Android TV, 21 Dec 2026, for every pill). */
  function tvpTouch() {
    if (!tvp) return;
    clearTimeout(tvp.zoneTimer);
    if (tvp.zone !== "time") tvp.zoneTimer = setTimeout(function () { if (tvp) { tvp.zone = "time"; tvpDraw(); tvpShow(); } }, 10000);
    tvpDraw();
    tvpShow();
  }
  function clearTvp() {
    if (!tvp) return;
    clearInterval(tvp.tick); clearInterval(tvp.count); clearTimeout(tvp.hideTimer); clearTimeout(tvp.seekTimer); clearTimeout(tvp.stall); clearTimeout(tvp.zoneTimer);
    [tvp.cover, tvp.ctl, tvp.card].forEach(function (x) { if (x && x.parentNode) x.remove(); });
    tvp = null;
  }
  function tvpPlaying() { var p = player.yt; return !!(p && p.getPlayerState && p.getPlayerState() === 1); }
  function tvpUpdate() {
    if (!tvp) return;
    var p = player.yt;
    // Only once the player holds THIS video: after a refused version, it still gave that one's length (forge, 27 Dec 2026).
    var vd = p && p.getVideoData ? p.getVideoData() : null, mine = !vd || !vd.video_id || vd.video_id === tvp.v.id;
    if (p && p.getCurrentTime) {
      tvp.pos = mine ? p.getCurrentTime() || 0 : 0;
      var d = mine && p.getDuration && p.getDuration(); if (d > 0) tvp.dur = d;
      // The cover goes at the first frame; if the browser waits for an OK, the cover says so (UX:
      // YouTube's own start screen showed through).
      if (!tvp.started && tvpPlaying() && tvp.pos > 0) tvp.started = true;
      // Loading (state 3), the video starts by itself: no « OK to start » before the slow line's delay (forge, 27 Dec
      // 2026: it showed over a video about to start). Not loading: startWatch asks once more first, then says so.
      var st1 = p.getPlayerState ? p.getPlayerState() : -1;
      if (tvp.started && tvpPlaying()) tvp.stage.classList.remove("needs-ok");
      else if (!tvp.started && !tvp.okAt && !tvpPlaying() && tvp.pos === (tvp.pos0 || 0) && Date.now() - tvp.at > 16000) tvp.stage.classList.add("needs-ok");
      tvp.pos0 = tvp.pos;
      // The cover only until YouTube shows its player for this video; then YouTube's player as it is.
      var st0 = p.getPlayerState ? p.getPlayerState() : -1;
      if (tvp.cover.parentNode && (tvp.started || st0 !== -1 || tvp.stage.classList.contains("needs-ok"))) tvp.cover.remove();
    }
    // Test builds: what the player says, on the cover, for the reports from the TVs.
    if (window.RALENTI_TEST && tvp.cover.parentNode) {
      var dg = tvp.cover.querySelector(".dg") || tvp.cover.appendChild(el("i", { class: "dg" }));
      dg.textContent = "api " + (window.YT && window.YT.Player ? "✓" : "✗") + " · ready " + (player.ready ? "✓" : "✗") + " · state " + (p && p.getPlayerState ? p.getPlayerState() : "–")
        + " · muted " + (p && p.isMuted ? (p.isMuted() ? "✓" : "✗") : "–") + " · rebuilt " + (player.rebuilt || 0) + " · " + Math.round((Date.now() - tvp.at) / 1000) + " s";
    }
    var at = tvp.scrub != null ? tvp.scrub : tvp.pos;
    tvp.fill.style.width = (tvp.dur > 0 ? Math.max(0, Math.min(1, at / tvp.dur)) * 100 : 0) + "%";
    tvp.time.textContent = (duration(Math.floor(at)) || "0:00") + " / " + duration(Math.floor(tvp.dur));
    tvp.ctl.classList.toggle("seeking", tvp.scrub != null);
    tvp.icon.className = "pp" + (tvpPlaying() || (!tvp.started && !tvp.stage.classList.contains("needs-ok")) ? " on" : "");
    // Paused, OK plays (Android TV, 0.16.0-test.2).
    tvpHelp();
    if (!tvpPlaying()) tvp.ctl.classList.add("show");
    // An offer in our bar, the loading left alone, the same conduct as Android TV (android, 22 Dec 2026). No picture
    // after 6 s: ▲ takes the game's other version that plays here (the mock-up the user validated), and only when
    // there is none, opens this video in YouTube (« Ça tarde ? »: nobody has seen a stutter yet, UX). The player
    // loading again in the middle for as long: ▲ opens THIS video in YouTube (the user, 22 Dec 2026: « oui, ▲ =
    // cette vidéo seulement »). On a Samsung or LG TV that leaves Ralenti, and the texts say so. /tv has no player
    // setting, so nothing is asked afterwards (UX, 22 Dec 2026).
    var st3 = !!(p && p.getPlayerState && p.getPlayerState() === 3);
    tvp.bufAt = tvp.started && st3 ? tvp.bufAt || Date.now() : 0;
    var late = !tvp.ended && !tvp.stage.classList.contains("needs-ok")  // one prompt at a time: where an OK can start it, only « OK to start » (UX, 27 Dec 2026)
      && (tvp.started ? !!tvp.bufAt && Date.now() - tvp.bufAt > TVP_SLOW_MS : !!tvp.okAt && Date.now() - tvp.okAt > TVP_SLOW_MS);
    if (late && !tvp.slowTo) {
      var other = tvp.started ? null : tvpVersions().filter(function (x) { return x !== tvp.v; })[0], os = other && source(other.src);
      tvp.slowTo = other || "yt";
      // ▲ never ends a line alone, apart from the word it goes with (seen in Arabic: forge, 27 Dec 2026).
      tvp.slow.textContent = (other ? t("player_slow", (os.short || os.name) + " · " + langOf(other)) : t(tvp.started ? "player_stutter_leaves" : "player_slow_leaves")).replace(/▲ /g, "▲\u00A0");
      tvp.ctl.classList.add("slow");
    } else if (!late && tvp.slowTo) { tvp.slowTo = null; tvp.ctl.classList.remove("slow"); }
    // The keys always reach the app: the shield takes the focus back from wherever it went.
    var sh = tvp.stage.querySelector(".shield"), ae = document.activeElement;
    if (sh && ae !== sh && view.name === "play" && !tvp.stage.querySelector(".poster")) sh.focus({ preventScroll: true });
    var st = p && p.getPlayerState ? p.getPlayerState() : -1;
    // YouTube shows its title and a big sign while paused, buffering or seeking: covered by ours.
    var muted = !!(player.needsSound && tvp.started && st === 1 && !tvp.ended);
    // « OK to start » is the one thing to do then: the same pill, in our bar (UX, 27 Dec 2026).
    var ask = !tvp.ended && tvp.stage.classList.contains("needs-ok"), pill = t(ask ? "web_ok_to_start" : "web_ok_for_sound");
    if (tvp.snd.textContent !== pill) tvp.snd.textContent = pill;
    tvp.ctl.classList.toggle("snd", muted || ask);
    if (muted || ask) tvp.ctl.classList.add("show");
    // Muted 5 s with no key: only the pill stays, so the bar doesn't sit on the video's lower third (UX).
    if (!muted) tvp.mutedAt = 0; else if (!tvp.mutedAt) tvp.mutedAt = Date.now();
    var quiet = Date.now() - Math.max(tvp.mutedAt || 0, tvp.keyAt || 0);
    tvp.ctl.classList.toggle("mini", muted && quiet > 5000 && tvp.scrub == null);
  }
  /** Any key shows the bar; it hides 3 s later while playing. */
  function tvpShow() {
    if (!tvp) return;
    tvp.keyAt = Date.now();
    tvp.ctl.classList.add("show");
    clearTimeout(tvp.hideTimer);
    tvp.hideTimer = setTimeout(function () { if (tvp && tvpPlaying() && tvp.scrub == null && tvp.zone === "time" && !tvp.ctl.classList.contains("snd")) { tvp.ctl.classList.remove("show"); tvpUpdate(); } }, 3000);
    tvpUpdate();
  }
  /** 10 s a press; 20 s from the 4th quick press; 30 s from the 7th or while held. The bar moves at
   *  once; YouTube gets one seek when the presses stop (PlayerScreen.kt nudge). */
  function tvpSeek(dir, held) {
    if (!tvp) return;
    var now = Date.now();
    tvp.run = now - tvp.lastSeek < 700 ? tvp.run + 1 : 0;
    tvp.lastSeek = now; tvp.seekDir = dir;
    var step = held || tvp.run >= 6 ? 30 : tvp.run >= 3 ? 20 : 10;
    var end = tvp.dur > 1 ? tvp.dur - 1 : 1e9;
    tvp.scrub = Math.max(0, Math.min(end, (tvp.scrub != null ? tvp.scrub : tvp.pos) + dir * step));
    tvpShow();
    clearTimeout(tvp.seekTimer);
    tvp.seekTimer = setTimeout(function () {
      if (!tvp) return;
      var target = tvp.scrub, p = player.yt;
      if (p && p.seekTo) p.seekTo(target, true);
      tvp.pos = target;
      tvp.seekTimer = setTimeout(function () { if (tvp && tvp.scrub === target) { tvp.scrub = null; tvpShow(); } }, 1500);
    }, 450);
  }
  /** The game's note by the crawler (goals and turnarounds, else the views: the user, 22 Dec 2026), 1 to 3, never the
   *  score; absent means 0 (android, 23 Dec 2026). */
  function endNote(x) { return typeof x.note === "number" ? x.note : 0; }
  /** The end's two rows (the user, 22 and 23 Dec 2026), each a list of [game, version]. « The same day »: that day's
   *  games, the same league first, then the followed leagues, then the rest. « Not to miss »: this week's, in the
   *  followed leagues, by the crawler's note, then by views; without the first row's games. A game watched to the end
   *  since the app was opened is offered in neither row: two games left alone played each other without end (android,
   *  22 Dec 2026). An empty row is left out. Both stay in the mode without spoilers. */
  var endSeen = {};  // the games watched to the end since the app was opened
  function endRows(m, v) {
    endSeen[m.id] = 1;
    var mine = followed().map(function (l) { return l.key; }), when = function (x) { return x.kickoff || x.date; };
    var day = dayKey(when(m)), weekAgo = Date.now() / 1000 - 7 * 86400, same = [], top = [], inSame = {};
    var pick = function (x) {
      var ok = ranked(x, v.fmt).filter(function (y) { return availableIn(y, prefs.country) !== false && triable(y) && visibleHere(y); });
      return ok.filter(function (y) { return y.src === v.src && y.fmt === v.fmt; })[0] || ok[0];
    };
    feed.matches.forEach(function (x, i) {
      if (endSeen[x.id] || !leaguesByKey[x.league] || dayKey(when(x)) !== day) return;
      var pk = pick(x);
      if (pk) same.push([x, pk, x.league === m.league ? 0 : mine.indexOf(x.league) >= 0 ? 1 : 2, i]);
    });
    same = same.sort(function (p, q) { return p[2] - q[2] || p[3] - q[3]; }).slice(0, 4);
    same.forEach(function (g) { inSame[g[0].id] = 1; });
    feed.matches.forEach(function (x, i) {
      if (endSeen[x.id] || inSame[x.id] || mine.indexOf(x.league) < 0 || when(x) < weekAgo) return;
      var pk = pick(x);
      if (pk) top.push([x, pk, endNote(x), Math.max.apply(null, x.videos.map(function (y) { return y.views || 0; })), i]);
    });
    top.sort(function (p, q) { return q[2] - p[2] || q[3] - p[3] || p[4] - q[4]; });
    // At most two games of one league among the four, then the next of another league; with nothing else (one league
    // followed), the row is still filled up to four (android and UX, 23 Dec 2026: a rule of the row, not of the note).
    var perLeague = {}, kept = [], rest = [];
    top.forEach(function (g) {
      var k = g[0].league;
      if (kept.length < 4 && (perLeague[k] || 0) < 2) { perLeague[k] = (perLeague[k] || 0) + 1; kept.push(g); } else rest.push(g);
    });
    top = kept.concat(rest).slice(0, 4);
    return { next: same[0] || null,
      list: [[t("end_same_day"), dayLabel(when(m)), same], [t("end_not_to_miss"), t("end_most_watched_h"), top]].filter(function (r) { return r[2].length; }) };
  }
  /** One card of the end: the crests, never the video's picture (a thumbnail often carries the score), no mark. */
  function endCard(g, count, tag, attrs) {
    var lg = leaguesByKey[g[0].league] || { name: g[0].league };
    attrs = attrs || {}; attrs.class = "card" + (count ? " next" : "");
    // The countdown in the text band, at the end of the league's line: never on a crest (UX, 23 Dec 2026).
    return el(tag || "div", attrs,
      el("div", { class: "th" }, spoilerPic(g[0])),
      el("div", { class: "tx" }, sides(g[0]), el("span", null, lg.name)), count || null);
  }
  /** The end on a TV, in place of the finished video: the two rows; the first card of « The same day » has a
   *  countdown of 8 s, which the first key stops. No row at all: « That's all for today ». Back returns to the game. */
  function tvpEnded() {
    if (!tvp || tvp.ended) return;
    var m = tvp.m, v = tvp.v, er = endRows(m, v), rows = er.list, n = er.next;
    tvp.ended = true; tvp.rows = rows.map(function (r) { return r[2]; }); tvp.er = 0; tvp.ec = 0;
    tvp.left = n ? 8 : 0;  // as on Android TV and in the mock-up
    var count = n ? el("span", { class: "count" }, t("up_next_in", tvp.left)) : null;
    tvp.cardEls = [];
    var end = el("div", { class: "tvp-end" }, el("h4", null, t("end_done", fullSides(m))), rows.map(function (r, ri) {
      var els = r[2].map(function (g, ci) { return endCard(g, n && g === n ? count : null); });
      tvp.cardEls.push(els);
      return el("div", { class: "row" }, el("p", null, el("b", null, r[0]), " · " + lowerFirst(r[1])), el("div", { class: "cards" }, els));
    }), rows.length ? el("div", { class: "keys" }, t("end_keys"))
      // No row: « Watch again » in focus, so that OK does something; Back returns to the game as everywhere (UX, 23 Dec 2026).
      : [el("p", { class: "none" }, t("end_all_today")), el("div", null, el("span", { class: "again" }, t("end_replay")))]);
    tvp.stage.appendChild(end);
    tvp.ctl.style.display = "none";  // our bar leaves with the video
    tvp.card = end; tvp.count_el = count;
    tvpEndDraw();
    if (n && tvAlive()) tvPreload(n[1].id);
    tvp.endedAt = Date.now();
    if (n) tvp.count = setInterval(function () {
      if (!tvp) return;
      tvp.left--;
      count.textContent = t("up_next_in", Math.max(0, tvp.left));
      if (tvp.left <= 0) { tvp.next = n; tvpGoNext(); }
    }, 1000);
  }

  // ---------- /web: the end, in the player's frame ----------

  var wend = null;  // { count, stop }
  function clearWend() {
    if (!wend) return;
    wend.stop();
    if (player.stageEl) player.stageEl.classList.remove("ended");
    wend = null;
  }
  /** The end on /web (the validated mock-up, 22 Dec 2026): the player's frame becomes the end's screen, at the same
   *  size, with « Watch again »; on a phone the frame keeps its place and the two rows scroll under it. YouTube's
   *  player is gone, so nothing of it is covered. The first card of « The same day » starts by itself after 8 s, as
   *  on a TV; the mouse moving on the screen, a touch, a key or the wheel stops the countdown. */
  function webEnded() {
    var m = findMatch(player.view), v = player.current, stage = player.stageEl;
    if (!m || !v || !stage || wend || view.name !== "game") return;
    var er = endRows(m, v), n = er.next, left = 8;
    if (player.yt && player.yt.destroy) try { player.yt.destroy(); } catch (e) { /* gone */ }
    player.yt = null; player.ready = false;
    stage.textContent = ""; stage.classList.remove("needs-ok"); stage.classList.add("ended");
    var open = function (g) { clearWend(); location.replace("#/m/" + encodeURIComponent(g[0].id)); };
    var count = n ? el("span", { class: "count" }, t("up_next_in", left)) : null;
    var cards = [];
    var rows = er.list.map(function (r) {
      var els = r[2].map(function (g) {
        return endCard(g, n && g === n ? count : null, "a",
          { href: "#/m/" + encodeURIComponent(g[0].id), onclick: function (e) { e.preventDefault(); open(g); } });
      });
      cards.push(els);
      return el("div", { class: "row" }, el("p", null, el("b", null, r[0]), " · " + lowerFirst(r[1])), el("div", { class: "cards" }, els));
    });
    var end = el("div", { class: "web-end" },
      el("div", { class: "head" }, el("h4", null, t("end_done", fullSides(m))),
        button({ class: "again", onclick: function () { clearWend(); startPlayer(stage, v); } }, t("end_replay"))),
      rows.length ? el("div", { class: "rows" }, rows) : el("p", { class: "none" }, t("end_all_today")));
    // The arrows go from card to card, Enter opens the one in focus.
    end.addEventListener("keydown", function (e) {
      var d = { 37: [0, -1], 39: [0, 1], 38: [-1, 0], 40: [1, 0] }[e.keyCode], r, c;
      for (r = 0; d && r < cards.length; r++) if ((c = cards[r].indexOf(document.activeElement)) >= 0) break;
      if (!d || r >= cards.length) return;
      r = Math.max(0, Math.min(cards.length - 1, r + d[0]));
      cards[r][Math.max(0, Math.min(cards[r].length - 1, c + d[1] * (RTL ? -1 : 1)))].focus();
      e.preventDefault(); e.stopPropagation();
    });
    stage.appendChild(end);
    var timer = null, evs = ["touchstart", "keydown", "wheel", "mousedown"];
    var quiet = function () { clearInterval(timer); timer = null; if (count && count.parentNode) { count.parentNode.classList.remove("next"); count.remove(); } };
    wend = { stop: function () {
      quiet(); evs.forEach(function (x) { document.removeEventListener(x, quiet, true); });
    } };
    evs.forEach(function (x) { document.addEventListener(x, quiet, true); });
    end.addEventListener("mousemove", quiet);
    if (n) timer = setInterval(function () {
      if (document.hidden) return;  // not while the page is out of sight
      left--;
      count.textContent = t("up_next_in", Math.max(0, left));
      if (left <= 0) open(n);
    }, 1000);
  }
  function tvpEndDraw() {
    tvp.cardEls.forEach(function (els, r) { els.forEach(function (e, c) { e.classList.toggle("f", r === tvp.er && c === tvp.ec); }); });
  }
  function tvpGoNext(gesture) {
    if (!tvp || !tvp.next) return;
    var n = tvp.next;
    clearTvp();
    tvChained = true;
    tvStart(n[0], n[1], !!gesture);
    // In place of this one: Back from the next game returns to the list it came from.
    location.replace("#/m/" + encodeURIComponent(n[0].id) + "/p/" + encodeURIComponent(n[1].id));
  }
  /** The remote on the full-screen player. True when the key was used. */
  function tvpKey(e, code, k) {
    if (!tvp) return false;
    var ok = code === 13 || k === "Enter" || code === 415 || code === 10252 || k === "MediaPlayPause" || k === " ";
    var left = code === 37 || k === "ArrowLeft", right = code === 39 || k === "ArrowRight", up = code === 38 || k === "ArrowUp", down = code === 40 || k === "ArrowDown";
    var isBack = BACK_KEYS[code] || k === "GoBack" || k === "BrowserBack", side = (right ? 1 : -1) * (RTL ? -1 : 1);
    if (tvp.ended) {
      if (ok) { if (Date.now() - tvp.endedAt > 400) { tvp.next = tvp.rows.length ? tvp.rows[tvp.er][tvp.ec] : [tvp.m, tvp.v]; tvpGoNext(true); } e.preventDefault(); return true; }
      if (isBack) return false;
      if ((left || right || up || down) && tvp.rows.length) {
        // The first key stops the countdown.
        clearInterval(tvp.count); if (tvp.count_el && tvp.count_el.parentNode) { tvp.count_el.parentNode.classList.remove("next"); tvp.count_el.remove(); }
        if (up || down) tvp.er = Math.max(0, Math.min(tvp.rows.length - 1, tvp.er + (down ? 1 : -1)));
        else tvp.ec += side;
        tvp.ec = Math.max(0, Math.min(tvp.rows[tvp.er].length - 1, tvp.ec));
        tvpEndDraw();
        e.preventDefault();
      }
      return true;
    }
    var now = Date.now();
    if (code === 412) { tvpSeek(-1, e.repeat); e.preventDefault(); return true; }
    if (code === 417) { tvpSeek(1, e.repeat); e.preventDefault(); return true; }
    if (tvp.zone === "list") {
      if (up || down) tvp.sel = Math.max(0, Math.min(tvp.items.length - 1, tvp.sel + (down ? 1 : -1)));
      else if (ok) { var it = tvp.items[tvp.sel]; tvp.zone = "pills"; if (it) it.go(); }
      else if (isBack) tvp.zone = "pills";
      else if (!(left || right)) return false;
      e.preventDefault(); tvpTouch(); return true;
    }
    if (tvp.zone === "pills") {
      if (left || right) tvp.pill = Math.max(0, Math.min(tvpPillList().length - 1, tvp.pill + side));
      else if (ok) tvpOpenList();
      else if (up || isBack) tvp.zone = "time";
      else if (!down) return false;
      e.preventDefault(); tvpTouch(); return true;
    }
    if (ok) {
      tvpShow();
      // A remote that repeats OK must not pause and resume at once.
      if (now - (tvp.lastToggle || 0) > 400) { tvp.lastToggle = now; togglePlay(); }
      e.preventDefault(); return true;
    }
    if (left) { tvpSeek(-1, e.repeat); e.preventDefault(); return true; }
    if (right) { tvpSeek(1, e.repeat); e.preventDefault(); return true; }
    if (down) { tvp.zone = "pills"; tvpTouch(); e.preventDefault(); return true; }
    if (up) { if (tvp.slowTo === "yt") location.href = ytUrl(tvp.v.id); else if (tvp.slowTo) tvpSwitch(tvp.slowTo); else tvpShow(); e.preventDefault(); return true; }
    return false;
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
    var lg = leaguesByKey[m.league];
    var seen = m.videos.filter(function (v) { return availableIn(v, prefs.country) !== false; }).length;
    add(info, [
      el("div", { class: "ctx" }, (lg ? lg.name + " · " : "") + (gameLine(m, true) || roundLabel(m))),
      isNight(m) ? el("h1", null, el("span", null, m.home)) : el("h1", null, el("span", null, fullName(m, ord(m)[0])), m.score && !noSpoil() ? el("b", { class: "score" }, scoreLine(m, " – ")) : el("span", { class: "vs" }, awayFirst(m) ? "@" : m.event ? "vs" : "–"), el("span", null, fullName(m, ord(m)[1]))),
      el("div", { class: "sub" }, el("time", null, longWhen(m)),
        " · " + (m.videos.length > 1 ? t("versions_n", m.videos.length) : t("web_one_version"))
        + (inPlace() && m.videos.length > 1 && seen && seen < m.videos.length
          ? ", " + (seen === 1 ? t("web_visible_one", inPlace()) : t("web_visible_n", seen, inPlace())) : "")),
      noneHere && (hasVpnOffers() || vpnState() === "on") ? el("div", { class: "vpn-note" },
        el("span", null, inPlace() ? t("web_none_in", inPlace()) : t("web_none_here")),
        button({ class: "btn ghost", "data-key": "to-vpn", onclick: function () { go("#/vpn"); } },
          vpnState() === "on" ? t("vpn_change_country") : t("vpn_headline"))) : null,
      // Share first; no Open on YouTube among the actions (the player has its own link), no full screen
      // (the player has its own; ours trapped the iPhone home-screen app, the user 14 Dec) (UX).
      // On a TV, as before: only YouTube, for the TVs that hand videos to their YouTube app.
      TV ? (playing ? el("div", { class: "actions" }, el("a", { class: "btn ghost focusable", "data-key": "yt", href: ytUrl(cur.id), rel: "noopener" }, t("web_open_youtube"))) : null)
      : el("div", { class: "actions" },
        canShare() ? button({ class: "btn", "data-key": "share", onclick: function () { share(m); } }, t("web_share")) : null,
        button({ class: "btn" + (canShare() ? " ghost" : ""), "data-key": "copy", onclick: function () { copyLink(m); } }, t("web_copy_link"))),
      TV && playing ? el("div", { class: "hint" }, t("web_remote")) : null
    ]);
    list.appendChild(el("h2", { class: "versions-t" }, t("web_versions_title")));
    add(list, player.list.map(function (v, i) {
      var src = source(v.src), a = availableIn(v, prefs.country);
      return button({ class: "version" + (v.id === cur.id ? " on" : ""), "data-key": "v-" + v.id,
        onclick: function () { switchTo(v); } },
        el("div", { class: "thumb" }, thumbImg(v.id, m),
          v.dur ? el("span", { class: "dur" }, duration(v.dur)) : null),
        el("div", { class: "txt" },
          el("div", { class: "name" }, flag(src.country), " " + (src.short || src.name),
            i === 0 && player.list.length > 1 && a !== false && triable(v) ? el("span", { class: "badge" }, t("best_for_you")) : null),
          el("div", { class: "meta" }, flag(langCountry(v.lang, src.country)), " · " + fmtLabel(v.fmt, m, v.dur) + " · " + ago(v.published) + (viewsLabel(v) ? " · " + viewsLabel(v) : "")),
          a === false ? el("div", { class: "blocked" }, "🔒 ", notInHere(), whereAvailable(v)) : null,
          youtubeOnly(v) ? el("div", { class: "yt-note" }, t("opens_youtube")) : null));
    }));
    // Local: the versions kept for other countries are not listed; say which, and where they play (UX).
    var hidden = player.list.length < m.videos.length ? ranked(m).filter(function (v) { return !visibleHere(v); }) : [];
    // Only how many, not which: « Partout » lists them with their lock and countries (UX, 15 Dec: « retirer »).
    if (hidden.length) list.appendChild(el("div", { class: "hidden-versions" },
      el("p", null, tn("versions_elsewhere", hidden.length)),
      button({ class: "link", "data-key": "to-vpn-hidden", onclick: function () { go("#/vpn"); } }, t("see_other_country") + FWD)));
  }

  /** "Mardi 8 décembre, 21:00": the day in full, and the time when we know it. */
  function longWhen(m) {
    var d = new Date((m.kickoff || m.date) * 1000), s = "";
    try { s = d.toLocaleDateString(LOC, { weekday: "long", day: "numeric", month: "long" }); } catch (e) { s = d.toDateString(); }
    s = s.charAt(0).toUpperCase() + s.slice(1);
    if (m.kickoff && !m.event) try { s += ", " + d.toLocaleTimeString(UI, { hour: "2-digit", minute: "2-digit" }); } catch (e) { /* old browser */ }
    return s;
  }

  // The leagues that have pages on ralenti.app/match/ (docs/site/matches.py), in French.
  var MATCH_PAGES = { ligue1: 1, epl: 1, laliga: 1, seriea: 1, bundesliga: 1, eredivisie: 1, ligaportugal: 1, brasileirao: 1, ucl: 1 };

  /** Under the game: the other games of its round (or week), then its teams' and its league's pages (UX). */
  function moreGames(m) {
    var box = el("section", { class: "more-games" });
    var label = roundLabel(m), tier = tierRank(m);
    var same = feed.matches.filter(function (x) {
      return x.league === m.league && x.id !== m.id && tierRank(x) === tier && roundLabel(x) === label;
    }).sort(function (a, b) { return (a.kickoff || a.date) - (b.kickoff || b.date); });
    // The /match/ pages are in French only: other languages keep to the grid (UX).
    var pages = !TV && !SHELL && UI === "fr" && MATCH_PAGES[m.league];
    if (same.length) {
      // The round is said just above the title: here its matchday is enough ("Les autres matchs · Journée 6").
      var md = (m.round || {}).md;
      box.appendChild(el("div", { class: "hd" }, el("h2", null, el("span", { class: "pre" }, t("web_others") + " · "), md ? mdLabel(m, md) : label),
        pages ? el("a", { href: "../match/" + m.league + "/" }, t("web_all_n", same.length + 1) + FWD) : null));
      box.appendChild(el("div", { class: "mini-grid" }, same.slice(0, 30).map(function (x) {
        var best = ranked(x).filter(function (v) { return availableIn(v, prefs.country) !== false; })[0];
        var blocked = !best;
        return el("a", { class: "mini focusable" + (blocked ? " bl" : ""), href: "#/m/" + encodeURIComponent(x.id), "data-key": "mini-" + x.id },
          el("div", { class: "th" }, thumbImg((best || ranked(x)[0]).id, x), blocked ? el("span", { class: "lk", html: ICON.lock }) : null),
          el("div", { class: "sc" }, el("span", null, sideName(x, ord(x)[0])),
            x.score && !noSpoil() ? el("b", null, scoreLine(x, "–")) : el("i", null, awayFirst(x) ? "@" : "–"), el("span", null, sideName(x, ord(x)[1]))),
          el("div", { class: "mt" }, kickLabel(x) + " · " + (x.videos.length > 1 ? t("versions_n", x.videos.length) : t("web_one_version"))
            + (blocked ? " · " + lowerFirst(t("not_here")) : "")));
      })));
    }
    if (pages) {
      var lg = leaguesByKey[m.league];
      var links = ord(m).filter(function (i) { return (m.teams || [])[i] != null; }).map(function (i) { var k = m.teams[i];
        return el("a", { href: "../match/" + m.league + "/?equipe=" + encodeURIComponent(String(k).split(":").pop()) },
          t("web_team_games", i ? m.away : m.home));
      });
      links.push(el("a", { href: "../match/" + m.league + "/" }, t(m.event ? "web_all_nights" : "web_all_rounds", lg ? lg.name : m.league) + FWD));
      box.appendChild(el("div", { class: "team-links" }, links));
    }
    return box;
  }
  /** A flag for a language: the channel's own country when it speaks it, else the usual one. */
  function langCountry(lang, srcCountry) {
    var usual = { en: "GB", fr: "FR", es: "ES", de: "DE", it: "IT", pt: "PT", nl: "NL", tr: "TR", ar: "SA", th: "TH", vi: "VN", el: "GR", ja: "JP", ko: "KR", zh: "ZH", id: "ID" };
    var same = { en: ["GB", "US", "AU", "IE", "CA"], fr: ["FR", "BE", "CH", "CA"], es: ["ES", "MX", "AR", "LATAM"],
      de: ["DE", "AT", "CH"], pt: ["PT", "BR"], ar: ["SA", "AE", "QA"] };
    return (same[lang] || []).indexOf(srcCountry) >= 0 ? srcCountry : (usual[lang] || "INT");
  }

  /** "United States 🇺🇸", "France, Belgium, Switzerland", flags only past three; null when not a short list. */
  function showPoster(stage, v, msg, ytOnly, blocked) {
    stage = stage || player.stageEl; if (!stage) return;
    clearWend();
    stage.classList.remove("needs-ok");
    if (TV && tvHost && tvHost.contains(stage)) {
      clearTvp(); [].slice.call(stage.querySelectorAll(".poster")).forEach(function (x) { x.remove(); });
      if (tvAlive()) try { player.yt.stopVideo(); } catch (e) { /* gone */ }
    } else stage.textContent = "";
    var pm = noSpoil() ? matchOf(v.id) : null;
    stage.appendChild(el("div", { class: "poster" + (ytOnly ? " yt-only" : "") + (blocked ? " blocked" : "") + (pm ? " spoilfree" : "") + (pm && msg ? " with-msg" : ""), style: pm ? null : "background-image:url(" + thumb(v.id) + ")" },
      pm ? spoilerPic(pm) : null,
      msg ? el("div", { class: "msg" }, ytOnly ? el("a", { class: "btn focusable", "data-key": "poster-yt", href: ytUrl(v.id), target: TV ? null : "_blank", rel: "noopener" },
          el("span", { class: "ico", html: ICON.play }), t("web_watch_yt")) : null,
        blocked ? el("span", { class: "ico", html: ICON.lock }) : null,
        el("div", { class: "why" }, msg),
        ytOnly || blocked ? null : el("div", null,
          el("a", { class: "btn focusable", "data-key": "poster-yt", href: ytUrl(v.id), target: TV ? null : "_blank", rel: "noopener" }, t("web_open_youtube"))))
        : el("div", { class: "play", html: ICON.play })));
    // Full screen on a TV: OK must reach « Voir sur YouTube », not the shield of a player that cannot play.
    var pb = TV && tvHost && tvHost.contains(stage) && !tvOff() && stage.querySelector(".poster .btn");
    if (pb) pb.focus({ preventScroll: true });
  }

  function startPlayer(stage, v, cue) {
    clearWend();
    stage.textContent = ""; stage.classList.remove("needs-ok");
    var holder = el("div", { id: "yt" });
    stage.appendChild(holder);
    if (TV) stage.appendChild(button({ class: "shield", "data-key": "player", "aria-label": t("web_play"), onclick: togglePlay },
      el("span", { class: "play", html: ICON.play })));
    var forView = player.view;
    loadYouTubeApi().then(function (YT) {
      if ((v && player.view !== forView) || !document.getElementById("yt")) return;
      player.yt = new YT.Player("yt", {
        videoId: v ? v.id : cue ? cue.id : undefined,
        playerVars: { autoplay: v ? 1 : 0, playsinline: 1, rel: 0, iv_load_policy: 3, cc_load_policy: 0, mute: TV && view.name === "play" && !tvSoundOk ? 1 : 0,
          controls: TV ? 0 : 1, fs: TV ? 0 : 1, disablekb: TV ? 1 : 0, hl: UI, origin: location.origin },
        events: {
          onReady: function (e) {
            player.ready = true;
            if (TV) { var fr = e.target.getIframe && e.target.getIframe(); if (fr) { fr.setAttribute("tabindex", "-1"); fr.setAttribute("inert", ""); } }
            if (!v) {
              // The kept TV player: a video was chosen before it was ready.
              clearTimeout(player.readyTimer);
              if (!player.pending && cue && tvOff()) tvPreload(cue.id);
              if (player.pending) {
                var id = player.pending; player.pending = null;
                if (!tvSoundOk) e.target.mute();
                if (!tvSoundOk && tvSoundNo()) { player.needsSound = true; stage.classList.add("muted"); }
                e.target.loadVideoById(id); startWatch(e.target, stage);
              }
              return;
            }
            e.target.playVideo();
            noCaptions(e.target);
            startWatch(e.target, stage);
          },
          onStateChange: function (e) {
            if (TV && e.data === -1 && tvRefusedQuietly(e.target)) return;
            if (e.data === 1) stage.classList.remove("needs-ok");
            if (TV) {
              stage.classList.toggle("paused", e.data === 2);
              if (e.data === 1 && tvHost && tvHost.contains(stage) && tvHolding()) { e.target.pauseVideo(); e.target.seekTo(0, true); return; }
              if (e.data === 1) { player.userPaused = false; noCaptions(e.target); soundBack(e.target, stage); }
            }
            if (e.data === 0 && view.name === "play" && tvp) tvpEnded();
            if (e.data === 0 && !TV) webEnded();
            if (SHELL) toShell({ ralenti: "playing", on: e.data === 1 || e.data === 3 });
          },
          onError: function (e) { if (!player.current) return;  // the kept /tv player's preload, before any choice
            if (window.console) console.warn("YouTube error " + e.data + " on " + player.current.id); refused(e.data); }
        }
      });
    });
  }

  /** The kept TV player, given a video its channel keeps for YouTube with loadVideoById, sends no
   *  onError: it shows YouTube's raw « Vidéo non disponible » and goes back to unstarted, its video data
   *  carrying an errorCode (UX, 14 Dec: never leave that on screen). Taken as a 150, once per video. */
  function tvRefusedQuietly(p) {
    var d = p.getVideoData ? p.getVideoData() : null, id = d && d.errorCode && d.video_id;
    if (!id) return false;
    for (var i = 0; i < prefs.failed.length; i++) if (prefs.failed[i][0] === id && prefs.failed[i][2] === prefs.country) return true;
    if (player.cued === id) player.cued = null;
    // On screen: our « Voir sur YouTube » poster, or the next version. Preloaded off screen: OK will open YouTube.
    if (!tvOff() && player.current && player.current.id === id) refused(150); else markFailed(id, 150);
    return true;
  }
  /** « Serie A ne joue pas ici · DAZN FR à la place »: the refused channel and the one that takes over, by their short
   *  names; one channel for both, « une autre de DAZN FR »; a name missing, the plain line (gold_standard and UX, 22 Dec 2026). */
  function replacedText(from, to) {
    var a = source(from.src), b = source(to.src), an = a.short || a.name, bn = b.short || b.name;
    if (!an || !bn) return t("player_other_version");
    return from.src === to.src || an === bn ? t("player_other_version_same", bn) : t("player_other_version_named", an, bn);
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
    if (next) { toast(replacedText(v, next), 5000); switchTo(next); }
    else { showPoster(null, v, code === 101 || code === 150 ? t("web_only_yt", source(v.src).name) : t("web_none_here"), code === 101 || code === 150); renderGameSide(); }
  }

  function switchTo(v) {
    player.current = v;
    // Full screen on a TV: the address follows the version playing (render() then keeps the player).
    if (view.name === "play") location.replace("#/m/" + encodeURIComponent(player.view) + "/p/" + encodeURIComponent(v.id));
    var stage = player.stageEl;
    if (!triable(v)) {
      showPoster(stage, v, youtubeOnly(v) ? t("web_only_yt", source(v.src).name) : t("web_none_here"), youtubeOnly(v));
      player.yt = null;
    } else if (TV && tvHost && view.name === "play") {
      var m0 = findMatch(player.view); if (m0) tvStart(m0, v, false);
    } else if (player.yt && player.ready && player.yt.loadVideoById) {
      player.yt.loadVideoById(v.id);
      if (TV) startWatch(player.yt, player.stageEl);
    } else {
      startPlayer(stage, v);
    }
    renderGameSide();
    window.scrollTo(0, 0);
  }

  /** Subtitles off, as on Android TV, whatever YouTube remembers (UX: English ones showed on Tizen). */
  function noCaptions(p) {
    try { if (p.unloadModule) { p.unloadModule("captions"); p.unloadModule("cc"); } } catch (e) { /* not loaded */ }
  }
  /** A TV browser may refuse to start a video by itself, and reports it as unstarted, cued, endless
   *  buffering or paused, depending on the browser (Tizen 10 left YouTube's start screen). So: look
   *  at what plays. Not playing with the sound: muted, which browsers allow; still not: the cover
   *  says OK starts it. */
  function startWatch(p, stage) {
    if (!TV) {
      setTimeout(function () { var st = p.getPlayerState ? p.getPlayerState() : -1; if (player.yt === p && st !== 1 && st !== 2 && st !== 0) stage.classList.add("needs-ok"); }, 3000);
      return;
    }
    clearTimeout(player.watch);
    // Forge's Tizen passes (27 Dec 2026): 0.1 to 2.7 s after the OK the video element pauses while YouTube still
    // reports state 3 (loading); the picture then comes with YouTube's own reload, 4.5 to 7 s after that pause.
    // The state says nothing, so the watch goes by what moves, every second. A pause then play, together at 2 s or
    // 0.3 s apart at 3 s, reached the player and changed nothing (fourth check): no kick, play is asked again at
    // 6 s, and « OK to start » comes at 10 s, alone.
    var n = 0, mutedAt = 0, last = -1;
    function pos() { return p.getCurrentTime ? p.getCurrentTime() || 0 : 0; }
    (function check() {
      player.watch = setTimeout(function () {
        if (player.yt !== p || !p.getPlayerState || tvOff() || stage.querySelector(".poster")) return;  // a poster: refused, nothing to start
        var st = p.getPlayerState(), at = pos(), moves = last >= 0 && at > last + 0.1;
        last = at;
        if (st === 0 || (st === 2 && player.userPaused)) return;
        if (st === 1 && (moves || at > 0.2)) { stage.classList.remove("needs-ok"); return; }
        if (st === 1 || moves) { check(); return; }  // playing or advancing, its first picture on the way: nothing to mute or ask
        n++;
        var since = n - mutedAt;  // seconds since the video was asked to play muted
        if (p.isMuted && !p.isMuted()) { if (n >= 2 && !mutedAt) { mutedAt = n; muteToPlay(p, stage, true); } }
        else if (since === 6) { try { p.playVideo(); } catch (e) { /* gone */ } }
        else if (since >= 10) {
          // Never over a picture that moves: the position YouTube reports lags, so it is read twice, 0.8 s apart
          // (forge: shown at 12.0 s over a picture that had started at 11.2 s).
          player.watch = setTimeout(function () {
            if (player.yt !== p || !p.getPlayerState || tvOff() || stage.querySelector(".poster")) return;
            if (p.getPlayerState() === 1 || pos() > at + 0.05) { last = pos(); check(); return; }
            if (!tvp || !tvp.okAt) stage.classList.add("needs-ok");
          }, 800);
          return;
        }
        check();
      }, 1000);
    })();
  }
  /** The sound at the start was refused on this TV: remembered (this visit and the next), so that the next videos
   *  start muted at once; forgotten the day a video starts with its sound. */
  var tvSoundRefused = null;
  function tvSoundNo(set) {
    if (set !== undefined) { tvSoundRefused = !!set; try { if (set) localStorage.setItem("ralenti.tv.mutedStart", "1"); else localStorage.removeItem("ralenti.tv.mutedStart"); } catch (e) { /* no storage */ } }
    if (tvSoundRefused === null) { try { tvSoundRefused = localStorage.getItem("ralenti.tv.mutedStart") === "1"; } catch (e) { tvSoundRefused = false; } }
    return tvSoundRefused;
  }
  function muteToPlay(p, stage, refused) {
    if (refused) tvSoundNo(true);
    tvSoundOk = false;
    player.needsSound = true;
    p.mute(); p.playVideo();
    stage.classList.add("muted");
  }
  /** Started muted to be allowed to start: the sound back once it plays; if that stops it, muted
   *  again and OK gives the sound. Once the sound played, the next videos start with it. */
  function soundBack(p, stage) {
    if (player.needsSound || !p.isMuted || !p.isMuted()) return;
    p.unMute();
    stage.classList.remove("muted");
    setTimeout(function () {
      if (player.yt !== p || !p.getPlayerState || tvOff()) return;
      if (p.getPlayerState() === 1) { tvSoundOk = true; tvSoundNo(false); } else if (!player.userPaused) muteToPlay(p, stage, true);
    }, 1200);
  }
  function togglePlay() {
    var p = player.yt;
    if (TV && tvHost && view.name === "play" && player.current && !(p && player.ready && p.getPlayerState)) { tvRebuild(player.current); return; }
    if (!p || !p.getPlayerState) return;
    // An OK given to « OK to start »: « Taking a while? » counts from it (the two prompts never follow closely).
    if (tvp && !tvp.started && player.stageEl && player.stageEl.classList.contains("needs-ok")) { tvp.okAt = Date.now(); player.stageEl.classList.remove("needs-ok"); }
    // Muted by the browser's rule: this OK is the gesture that brings the sound.
    if (player.needsSound && p.unMute) {
      player.needsSound = false; p.unMute(); player.stageEl && player.stageEl.classList.remove("muted");
      if (p.getPlayerState() !== 1) p.playVideo();
      return;
    }
    if (player.stageEl) player.stageEl.classList.remove("needs-ok");
    if (p.getPlayerState() === 1) { player.userPaused = true; p.pauseVideo(); } else { player.userPaused = false; p.playVideo(); }
  }
  function seek(sec) {
    var p = player.yt; if (!p || !p.getCurrentTime) return;
    p.seekTo(Math.max(0, p.getCurrentTime() + sec), true);
  }

  // ---------- Settings ----------

  /** Where a competition is played, for the league pickers (Places.kt): a continent, then a flag. */
  var PLACES = {
    epl: ["europe", "GB-ENG"], championship: ["europe", "GB-ENG"], scotprem: ["europe", "GB-SCT"], laliga: ["europe", "ES"], seriea: ["europe", "IT"], bundesliga: ["europe", "DE"],
    ligue1: ["europe", "FR"], eredivisie: ["europe", "NL"], ligaportugal: ["europe", "PT"], superlig: ["europe", "TR"],
    proleague: ["europe", "BE"], gsl: ["europe", "GR"], ao: ["world", "AU"],
    facup: ["europe", "GB-ENG"], carabao: ["europe", "GB-ENG"], copadelrey: ["europe", "ES"], coppaitalia: ["europe", "IT"], cdf: ["europe", "FR"], pokal: ["europe", "DE"],
    ucl: ["europe", "EU"], uel: ["europe", "EU"], uecl: ["europe", "EU"], unl: ["europe", "EU"],
    betclicelite: ["europe", "FR"], euroleague: ["europe", "EU"], top14: ["europe", "FR"],
    championscup: ["europe", "EU"], challengecup: ["europe", "EU"], sixnations: ["europe", "\uD83C\uDF0D"],
    ufc: ["americas", "US"], pfl: ["americas", "US"], oktagon: ["europe", "CZ"], cagewarriors: ["europe", "GB"],
    nba: ["americas", "US"], nhl: ["americas", "US"], nfl: ["americas", "US"], mlb: ["americas", "US"], mls: ["americas", "US"], ligamx: ["americas", "MX"], lpf: ["americas", "AR"],
    brasileirao: ["americas", "BR"], saudi: ["middle_east", "SA"], thaileague: ["asia", "TH"], vleague: ["asia", "VN"], idsl: ["asia", "ID"], j1: ["asia", "JP"],
    aseancup: ["asia", "\uD83C\uDF0F"], nationschamp: ["world", "\uD83C\uDF0D"] };
  function placeOf(key) {
    var p = PLACES[key] || ["world", "\uD83C\uDF0D"];
    return { region: p[0], flag: /^[A-Z]{2}(-[A-Z]{3})?$/.test(p[1]) ? flag(p[1]) : el("span", { class: "flag-g" }, p[1]) };
  }
  var REGIONS = ["europe", "americas", "middle_east", "asia", "world"];
  var SPORTS = ["football", "basketball", "hockey", "american_football", "baseball", "rugby", "tennis", "mma"];  // as in the app; unknown sports last
  function sportsOf() {
    var groups = {}, order = [];
    (feed ? feed.leagues : []).forEach(function (l) {
      if (!groups[l.sport]) { groups[l.sport] = []; order.push(l.sport); }
      groups[l.sport].push(l);
    });
    order.sort(function (a, b) { return (SPORTS.indexOf(a) + 99) % 99 - (SPORTS.indexOf(b) + 99) % 99; });
    return order.map(function (sp) { return [sp, groups[sp]]; });
  }
  /** The checklist's groups (Settings.kt leagueGroups): L'essentiel, then the other football by
   *  continent, then one group per other sport. Each: [label, emoji, leagues]. */
  function leagueGroups() {
    var football = feed ? feed.leagues.filter(function (l) { return l.sport === "football"; }) : [];
    var ess = presetPlan("essential", "").leagues.map(function (k) {
      return football.filter(function (l) { return l.key === k; })[0];
    }).filter(Boolean);
    var groups = [];
    // Its own name, not the preset's: on Scout or Tout it read as if L'essentiel were still on (the user: « Big5 et
    // Champions plutôt »); Europe stays for the other European leagues.
    if (ess.length) groups.push([t("group_big5"), sportEmoji("football"), ess]);
    var rest = football.filter(function (l) { return ess.indexOf(l) < 0; });
    REGIONS.forEach(function (r) {
      var here = rest.filter(function (l) { return placeOf(l.key).region === r; });
      if (here.length) groups.push([t("region_" + r), null, here]);
    });
    // « Amérique du Nord »: the NBA, the NHL, the NFL and MLB together, whatever their sport, after football's regions;
    // the other sports keep what is left (basketball: Betclic Élite, EuroLeague).
    var all = feed ? feed.leagues : [];
    var na = NORTH_AMERICA.map(function (k) { return all.filter(function (l) { return l.key === k; })[0]; }).filter(Boolean);
    if (na.length > 1) groups.push([t("group_north_america"), null, na]); else na = [];
    sportsOf().forEach(function (x) {
      var left = x[1].filter(function (l) { return na.indexOf(l) < 0; });
      if (x[0] !== "football" && left.length) groups.push([t("sport_" + x[0]), sportEmoji(x[0]), left]);
    });
    return groups;
  }

  /** The leagues to tick, in groups, each with its flag and its rank on the home screen; a button
   *  per group takes all its leagues (Settings.kt LeaguePicker). Any change makes the list the user's own. */
  function leagueChips(onChange) {
    var groups = leagueGroups();
    var changed = function () { ownList(); save(); onChange(); };
    var ranks = followed().map(function (x) { return x.key; });
    return groups.map(function (g, gi) {
      var inGroup = g[2], all = inGroup.every(function (l) { return prefs.leagues.indexOf(l.key) >= 0; });
      return [el("div", { class: "sport" }, el("span", null, g[1] ? [g[1], " "] : null, g[0]),
          inGroup.length > 1 ? button({ class: "glink", "data-key": "all-" + gi, onclick: function () {
            var keys = inGroup.map(function (l) { return l.key; });
            if (all) prefs.leagues = prefs.leagues.filter(function (k) { return keys.indexOf(k) < 0; });
            else keys.forEach(function (k) { if (prefs.leagues.indexOf(k) < 0) prefs.leagues.push(k); });
            changed();
          } }, t(all ? "sport_none" : "sport_all")) : null),
        // Four compact tiles a row (Settings.kt LeagueTile): followed, its colour, the green outline and
        // its place on the home screen; not followed, dark with a stripe of its colour.
        el("div", { class: "ltiles" }, inGroup.map(function (l) {
          var on = prefs.leagues.indexOf(l.key) >= 0;
          return button({ class: "ltile" + (on ? " on" : ""), "data-key": "pick-" + l.key, "aria-pressed": on ? "true" : "false",
            style: "--c:" + safeColor(l.color), onclick: function () {
            var i = prefs.leagues.indexOf(l.key);
            if (i >= 0) prefs.leagues.splice(i, 1); else prefs.leagues.push(l.key);
            changed();
          } }, el("span", { class: "fl", "aria-hidden": "true" }, placeOf(l.key).flag), el("span", { class: "nm" + (l.name.length > 18 ? " long" : "") }, l.name),
            on ? el("span", { class: "rk", "aria-hidden": "true" }, ranks.indexOf(l.key) + 1) : null);
        }))];
    });
  }

  /** The browser's presets: a line of three chips « L'essentiel · 6 », the one in use full, a sentence under it
   *  saying what it holds (or « Personnalisé · N compétitions » for a list of one's own). A click lights its
   *  leagues in the grid below, a short flash on those that change; over a list of one's own it offers to undo. */
  function presetBar(onChange) {
    var chips = el("div", { class: "pchips", role: "group", "aria-label": t("presets_t") }, PRESETS.map(function (k) {
      var on = prefs.preset === k, n = presetPlan(k, presetCountry()).leagues.length;
      return button({ class: "chip" + (on ? " on" : ""), "data-key": "preset-" + k, "aria-pressed": on ? "true" : "false",
        onclick: function () { pickPreset(k, onChange); } }, t("preset_" + k), el("span", { class: "pn" }, "\u00A0\u00B7 " + n));
    }));
    var desc;
    if (prefs.preset === CUSTOM) desc = t("preset_custom") + " \u00B7 " + t("preset_count", followed().length, gamesPerWeek(prefs.leagues));
    else {
      var plan = presetPlan(prefs.preset, presetCountry());
      var names = plan.added.filter(function (x) { return leaguesByKey[x]; }).map(function (x) { return leaguesByKey[x].name; });
      desc = t("preset_" + prefs.preset + "_h") + " \u00B7 " + t("preset_count", plan.leagues.length, gamesPerWeek(plan.leagues))
        + (names.length ? " \u00B7 " + t("preset_home", names.join(", ")) : "");
    }
    return [el("div", { class: "pchips-row" }, chips), el("p", { class: "pdesc" }, desc),
      TV && undoList ? el("div", { class: "pundo" }, el("span", null, t("web_list_replaced")),
        button({ class: "btn ghost", "data-key": "undo-list", onclick: undoList.undo }, t("web_undo"))) : null];
  }
  function pickPreset(k, onChange) {
    if (prefs.preset === k) return;
    var before = prefs.leagues.slice(), own = prefs.preset === CUSTOM;
    prefs.preset = k; save();
    var changed = before.filter(function (x) { return prefs.leagues.indexOf(x) < 0; })
      .concat(prefs.leagues.filter(function (x) { return before.indexOf(x) < 0; }));
    // A list made by hand isn't lost to a click: « Liste remplacée · Annuler » for 5 s; on the TV a line under the
    // chips that ▼ reaches (no long press; a toast can't take the remote's focus).
    var undo = function () {
      clearUndo(); prefs.preset = CUSTOM; prefs.leagues = before.slice(); save(); render(); flashLeagues(changed);
      if (TV) focusKey("preset-" + k);
    };
    if (own && TV) {
      clearUndo();
      undoList = { undo: undo, timer: setTimeout(function () {
        var had = document.activeElement && document.activeElement.getAttribute("data-key") === "undo-list";
        undoList = null;
        if (view.name === "settings") { render(); if (had) focusKey("preset-" + prefs.preset); }
      }, 5000) };
    }
    onChange(); flashLeagues(changed);
    if (own && !TV) toastAction(t("web_list_replaced"), t("web_undo"), undo);
  }
  var undoList = null;
  function clearUndo() { if (undoList) clearTimeout(undoList.timer); undoList = null; }
  /** A short glow on the tiles that just went on or off. */
  function flashLeagues(keys) {
    keys.forEach(function (k) {
      var e = app.querySelector('[data-key="pick-' + k + '"]');
      if (!e) return;
      e.classList.remove("flash"); void e.offsetWidth; e.classList.add("flash");
      setTimeout(function () { e.classList.remove("flash"); }, 700);
    });
  }

  /** The feed's commentary languages, and the app's own even with no video in it yet. */
  var OWN_NAMES = { en: "English", fr: "Français", de: "Deutsch", es: "Español", it: "Italiano", pt: "Português", nl: "Nederlands",
    tr: "Türkçe", el: "Ελληνικά", ja: "日本語", th: "ไทย", vi: "Tiếng Việt", ar: "العربية", zh: "中文", id: "Bahasa Indonesia" };
  function commentaryLanguages() {
    var langs = {}, from = feed && feed.languages ? feed.languages : { en: "English" }, own = UI.slice(0, 2);
    for (var k in from) langs[k] = from[k];
    if (!langs[own] && OWN_NAMES[own]) langs[own] = OWN_NAMES[own];
    return langs;
  }
  /** « Langue de l'appli »: [code, label, chosen]; null follows the TV's or the browser's. */
  var UI_NAMES = { pt: "Português (Portugal)", "pt-BR": "Português (Brasil)", "zh-Hant": "繁體中文" };
  function uiName(code) { return UI_NAMES[code] || OWN_NAMES[code] || code; }
  /** Both lists in one order (UX): by the name shown, Latin scripts first; others after. */
  var LANG_ORDER = ["id", "de", "en", "es", "fr", "it", "nl", "pt", "pt-BR", "vi", "tr", "el", "ar", "th", "ja", "zh-Hant", "zh"];
  function byLangOrder(a, b) {
    var i = LANG_ORDER.indexOf(a), j = LANG_ORDER.indexOf(b);
    return (i < 0 ? 99 : i) - (j < 0 ? 99 : j) || (a < b ? -1 : a > b ? 1 : 0);
  }
  function appLangChoices() {
    var auto = t(TV ? "app_lang_auto" : "web_app_lang_auto", uiName(AUTO_UI));
    return [[null, auto, !prefs.uiLang, AUTO_UI]].concat(Object.keys(ALL).sort(byLangOrder).map(function (code) { return [code, uiName(code), prefs.uiLang === code]; }));
  }
  /** « Résumés en premier dans »: null follows the app's language. */
  function vidLangChoices() {
    var langs = commentaryLanguages();
    return [[null, t("vid_lang_app"), !prefs.language, UI]].concat(Object.keys(langs).sort(byLangOrder).map(function (code) { return [code, langs[code], prefs.language === code]; }));
  }
  function setUiLang(code) {
    if ((prefs.uiLang || null) === code) return;
    prefs.uiLang = code; save();
    location.reload();  // every text is read once, at start
  }
  function spoilerChoices() {
    return [["all", t("show_everything"), t("show_everything_h")], ["free", t("spoiler_free"), t("spoiler_free_h")]].map(function (c) {
      return c.concat([prefs.spoilers === c[0]]);
    });
  }
  function setSpoilers(v, onChange) { prefs.spoilers = v; save(); onChange(); }
  /** Shown while spoiler-free, by the switch, so missing thumbnails don't look like a fault; opens the setting. */
  function spoilerMark(cls) {
    if (!noSpoil()) return null;
    return button({ class: "spoil-mark " + (cls || ""), "data-key": "spoil-mark",
      onclick: function () { if (TV) { tvTab = "player"; focusOnShow = "sp-free"; } else focusOnShow = "sp-free"; go("#/settings"); } }, t("spoiler_free"));
  }
  function setVidLang(code, onChange) { prefs.language = code; save(); onChange(); }
  /** Settings opened with « Changer » (UX, 15 Dec: the lists only once asked for); closed again on leaving. */
  var settingsOpen = {};
  /** « Pays : France (automatique) · Changer », and what Changer opens under it. */
  function choiceLine(key, label, value, open) {
    var line = el("div", { class: "choice-line" }, el("span", { class: "v" }, t("setting_value", label, value)),
      button({ class: "chip", "data-key": "change-" + key, "aria-expanded": settingsOpen[key] ? "true" : "false",
        onclick: function () { settingsOpen[key] = !settingsOpen[key]; render(); if (settingsOpen[key]) focusKey("change-" + key); } }, t("change")));
    return [line].concat(settingsOpen[key] ? open() : []);
  }
  function languageChips(onChange) {
    var row = function (choices, pick, key) {
      return el("div", { class: "wrapchips" }, choices.map(function (c) {
        return button({ class: "chip" + (c[2] ? " on" : ""), "data-key": key + (c[0] || "auto"), onclick: function () { pick(c[0]); } }, c[1]);
      }));
    };
    var chosen = function (choices) { return choices.filter(function (c) { return c[2]; }).map(function (c) { return c[1]; })[0] || ""; };
    var app = appLangChoices(), vid = vidLangChoices();
    return [el("div", { class: "section lang" },
        choiceLine("ui", t("app_lang"), chosen(app), function () { return [row(app, setUiLang, "ui-")]; }),
        choiceLine("vid", t("vid_lang"), chosen(vid), function () { return [row(vid, function (c) { setVidLang(c, onChange); }, "l-")]; })),
      el("div", { class: "section spoilers" }, el("h2", null, t("spoilers")), el("p", null, t("spoilers_h")),
        el("div", { class: "wrapchips" }, spoilerChoices().map(function (c) {
          return button({ class: "chip" + (c[3] ? " on" : ""), "data-key": "sp-" + c[0], onclick: function () { setSpoilers(c[0], onChange); } }, c[1]);
        })))];
  }

  /** Where YouTube sees the visitor: found from the network, none, or a country picked by hand. */
  function countrySelect() {
    var countries = COUNTRIES.slice();
    Object.keys(feed.sources || {}).forEach(function (k) { var c = feed.sources[k].country; if (c && c.length === 2 && countries.indexOf(c) < 0) countries.push(c); });
    if (prefs.country && countries.indexOf(prefs.country) < 0) countries.push(prefs.country);
    countries.sort(function (a, b) { return countryName(a).localeCompare(countryName(b), UI); });
    var detected = prefs.geo || localeCountry();
    var choice = prefs.countryChoice;
    var sel = el("select", { class: "focusable", "data-key": "country", onchange: function (e) { prefs.countryChoice = e.target.value; save(); render(); } },
      el("option", { value: "auto", selected: choice === "auto" },
        t("web_country_auto") + (detected ? " · " + countryName(detected) : "")),
      el("option", { value: "", selected: choice === "" }, t("web_country_unknown")),
      countries.map(function (c) { return el("option", { value: c, selected: c === choice }, countryName(c)); }));
    return sel;
  }
  /** « France (automatique) », « France », or « Je ne sais pas »: the country as chosen in Settings. */
  function countryLine() {
    var choice = prefs.countryChoice, detected = prefs.geo || localeCountry();
    if (choice === "auto") return detected ? countryName(detected) + " " + t("country_auto") : t("web_country_auto");
    return choice ? countryName(choice) : t("web_country_unknown");
  }
  function settingsView() {
    var page = el("div", { class: "page settings" });
    page.appendChild(el("div", { class: "bar" },
      button({ class: "icon-btn", "aria-label": t("back"), "data-key": "back", html: ICON.back, onclick: back })));
    page.appendChild(el("h1", null, t("settings")));
    if (!feed) { page.appendChild(el("p", { class: "muted" }, t("loading"))); return page; }

    // The presets on one line over the leagues they light up (the user: « ils doivent tenir sur une barre et chaque
    // clic illumine les ligues sélectionnées »), one section.
    page.appendChild(el("div", { class: "section" }, el("h2", null, t("leagues")), el("p", null, t("phone_leagues_h")),
      presetBar(render), leagueChips(render)));
    var shown = followed();
    if (shown.length > 1) {
      page.appendChild(el("div", { class: "section" }, el("h2", null, t("order_title")),
        el("div", { class: "order" }, shown.map(function (l, i) {
          return el("div", { class: "row" },
            el("span", { class: "muted" }, i + 1), el("span", { class: "lbl" }, manySports() ? [sportEmoji(l.sport), " "] : null, l.name),
            button({ class: "icon-btn", "data-key": "up-" + l.key, "aria-label": "↑", html: ICON.up, disabled: i === 0, onclick: function () { move(l.key, -1); } }),
            button({ class: "icon-btn", "data-key": "down-" + l.key, "aria-label": "↓", html: ICON.down, disabled: i === shown.length - 1, onclick: function () { move(l.key, 1); } }));
        }))));
    }
    languageChips(render).forEach(function (sec) { page.appendChild(sec); });

    page.appendChild(el("div", { class: "section" }, choiceLine("country", t("web_country"), countryLine(), function () {
      return [el("p", null, t("web_country_h")), countrySelect()];
    })));
    if (hasVpnOffers()) page.appendChild(el("div", { class: "section" }, el("h2", null, t("vpn_title")), el("p", null, t("web_vpn_intro")),
      button({ class: "btn ghost", "data-key": "to-vpn", onclick: function () { go("#/vpn"); } }, t("vpn_headline"))));
    page.appendChild(el("div", { class: "section" }, el("h2", null, t("reset_title")), el("p", null, t("web_reset_h")),
      button({ class: "btn ghost", "data-key": "reset", onclick: confirmReset }, t("reset_btn"))));
    // What changed, version by version (Settings › News on Android), from ralenti.app/changelog.json.
    var latest = changelog && changelog[0];
    // As in About on Android: the version on its own line, then a button that just says "What's new".
    page.appendChild(el("div", { class: "section" },
      latest ? el("p", { class: "muted" }, "Ralenti " + (latest.releases[latest.releases.length - 1] || latest.version)) : null,
      button({ class: "btn ghost", "data-key": "news", onclick: function () { go("#/news"); } }, t("tab_news"))));
    if (!changelog) loadChangelog();
    page.appendChild(footer());
    return page;
  }

  // ---------- TV settings (Settings.kt): the menu on the left, the chosen tab on the right ----------

  // No Lecture tab: the web app plays in YouTube's own player, with nothing to choose (no SmartTube,
  // no quality or subtitles of its own). Focusing a tab shows it; Right goes in, Left and Back come back.
  var TV_TABS = [["leagues", "tab_leagues", "list"], ["highlights", "lang_t", "voice"], ["player", "tab_player", "play"], ["vpn", "tab_vpn", "pin"],
    ["news", "tab_news", "bell"], ["about", "tab_about", "info"]];
  var tvTab = "leagues", tvHeld = null, tvPassing = false;
  try { tvTab = sessionStorage.getItem(STORE + ".tvtab") || tvTab; } catch (e) { /* ignore */ }
  function setTvTab(k) {
    if (tvTab === k) return;
    tvTab = k; tvHeld = null;
    try { sessionStorage.setItem(STORE + ".tvtab", k); } catch (e) { /* ignore */ }
    render();
  }
  function tvSection(title, hint, body) {
    return el("div", { class: "tvs-sec" }, el("h2", null, title), hint && hint.length ? el("p", null, hint) : null, body);
  }
  /** A tile with a title and a two-line hint (Settings.kt SmallTile). */
  function tvTile(key, on, title, hint, onClick, wide) {
    return button({ class: "option tvs-tile" + (on ? " on" : "") + (wide ? " wide" : ""), "data-key": key,
      "aria-pressed": on ? "true" : "false", onclick: onClick }, el("b", null, title), el("span", null, hint));
  }
  /** The home rows in order: OK picks a league up, ◀ ▶ move it, OK or Back drops it (Settings.kt LeagueOrder). */
  function tvOrder() {
    var shown = followed();
    return el("div", null, el("div", { class: "tvs-order" }, shown.map(function (l, i) {
      var held = tvHeld === l.key;
      return button({ class: "tvs-ord" + (held ? " held" : ""), "data-key": "ord-" + l.key,
        onclick: function () { tvHeld = held ? null : l.key; render(); } },
        held ? el("span", { class: "ar" }, "◀") : null, el("b", null, String(i + 1)),
        el("span", { class: "dot", style: "background:" + vivid(l.color) }), el("span", { class: "nm" }, l.name),
        held ? el("span", { class: "ar" }, "▶") : null);
    })), tvHeld ? el("p", { class: "tvs-moving" }, t("order_moving")) : null);
  }
  function tvLanguages(choices, pick, key) {
    return el("div", { class: "tvs-langs" }, choices.map(function (c) {
      var code = c[0] || c[3], cc = code === "pt-BR" ? "BR" : code === "zh-Hant" ? "ZH" : langCountry(code.slice(0, 2));  // Traditional Chinese: 中, no flag
      if (cc === "INT") cc = null;
      return button({ class: "option tvs-lang" + (c[0] ? "" : " auto") + (c[2] ? " on" : ""), "data-key": key + (c[0] || "auto"), onclick: function () { pick(c[0]); } },
        el("span", { class: "fl" }, cc ? flag(cc) : "🌐"), el("b", null, c[1]));
    }));
  }
  /** « Langue de l'appli : Comme la TV (français) · Changer »: a button; OK opens the list just under it, the focus
   *  on the current choice, and a choice closes it (Android TV, t1q 15 Dec; UX « retirer pour gagner en clarté »). */
  function tvChoiceLine(key, label, value, open, current) {
    var on = !!settingsOpen[key];
    return el("div", { class: "tvs-sec" }, button({ class: "option tvs-line", "data-key": "change-" + key, "aria-expanded": on ? "true" : "false",
      onclick: function () {
        settingsOpen[key] = !on; render();
        focusKey(settingsOpen[key] && current ? current : "change-" + key);
      } }, el("b", null, t("setting_value", label, value)), el("span", { class: "chg" }, "· " + t("change"))),
      on ? open() : null);
  }
  function tvTabBody() {
    if (!feed) return [el("p", { class: "muted" }, feedError ? t("feed_error", feedError) : t("loading"))];
    if (tvTab === "leagues") {
      var out = [tvSection(t("leagues"), t("leagues_h"), el("div", { class: "tvs-presets" }, presetBar(render),
        el("div", { class: "tvs-leagues" }, leagueChips(render))))];
      if (followed().length > 1) out.push(tvSection(t("order_title"), t("order_h"), tvOrder()));
      return out;
    }
    if (tvTab === "highlights") {
      var app = appLangChoices(), vid = vidLangChoices();
      var cur = function (choices, key) { var c = choices.filter(function (x) { return x[2]; })[0]; return c ? [c[1], key + (c[0] || "auto")] : ["", null]; };
      var a = cur(app, "ui-"), v = cur(vid, "l-");
      return [tvChoiceLine("ui", t("app_lang"), a[0], function () { return tvLanguages(app, setUiLang, "ui-"); }, a[1]),
        tvChoiceLine("vid", t("vid_lang"), v[0], function () {
          return tvLanguages(vid, function (c) { settingsOpen.vid = false; setVidLang(c, render); focusKey("change-vid"); }, "l-");
        }, v[1])];
    }
    if (tvTab === "player") return [tvSection(t("spoilers"), t("spoilers_h"), el("div", { class: "tvs-langs tvs-spoil" }, spoilerChoices().map(function (c) {
      return button({ class: "option tvs-lang" + (c[3] ? " on" : ""), "data-key": "sp-" + c[0], onclick: function () { setSpoilers(c[0], render); } },
        el("b", null, c[1]), el("span", { class: "sub" }, c[2]));
    })))];
    if (tvTab === "vpn") {
      var secs = [tvChoiceLine("country", t("web_country"), countryLine(), function () {
        return el("div", null, el("p", null, t("web_country_h")), countrySelect());
      }, "country")];
      if (hasVpnOffers()) secs.push(tvSection(t("vpn_title"), t("web_vpn_intro"),
        button({ class: "btn ghost", "data-key": "to-vpn", onclick: function () { go("#/vpn"); } }, t("vpn_headline"))));
      return secs;
    }
    if (tvTab === "news") {
      if (!changelog) { loadChangelog(); return [el("p", { class: "muted" }, t("loading"))]; }
      if (!changelog.length) return [tvSection(t("tab_news"), t("web_news_none"), null)];
      return [el("div", { class: "tvs-sec" }, el("h2", null, t("tab_news")), el("p", null, versionLine()))].concat(newsCards());
    }
    if (!changelog) loadChangelog();
    return [tvSection(t("version"), versionLine(), el("div", { class: "tvs-row" },
        button({ class: "btn ghost", "data-key": "about-news", onclick: function () { setTvTab("news"); focusKey("tab-news"); } }, t("tab_news")))),
      tvSection(t("reset_title"), t("web_reset_h"), el("div", { class: "tvs-row" },
        button({ class: "btn ghost", "data-key": "reset", onclick: confirmReset }, t("reset_btn"))))];
  }
  function versionLine() {
    var latest = changelog && changelog[0];
    var v = /^\d/.test(window.RALENTI_VERSION || "") ? window.RALENTI_VERSION : latest ? latest.releases[latest.releases.length - 1] || latest.version : "";
    return "Ralenti " + v;
  }
  function focusKey(k) { var e = app.querySelector('[data-key="' + k + '"]'); if (e) e.focus({ preventScroll: true }); }
  function tvSettingsView() {
    var menu = el("div", { class: "tvs-menu" }, el("h1", null, t("settings")),
      TV_TABS.map(function (x) {
        return button({ class: "tvs-tab" + (x[0] === tvTab ? " on" : ""), "data-key": "tab-" + x[0],
          onfocus: function () { if (!tvPassing) setTvTab(x[0]); }, onclick: function () { setTvTab(x[0]); } },
          el("i", { class: "mark" }), el("span", { class: "ic", html: ICON[x[2]] }), el("span", null, t(x[1])));
      }), el("p", { class: "tvs-saved" }, t("changes_apply")));
    return el("div", { class: "tvs" }, menu, el("div", { class: "tvs-body", "data-tab": tvTab }, tvTabBody()));
  }
  /** The remote in TV settings: a held league moves with ◀ ▶ and stays put on ▲ ▼; Right from the
   *  menu enters the tab; Left into the menu and Back inside a tab land on the tab; Back on the menu
   *  leaves, unless no league is followed (an empty home). True when the key was used. */
  function tvSettingsKey(dir, code, k, e) {
    var cur = document.activeElement, inMenu = cur && cur.closest && cur.closest(".tvs-menu");
    var isBack = BACK_KEYS[code] || k === "GoBack" || k === "BrowserBack";
    if (app.querySelector(".modal")) return false;
    if (tvHeld) {
      if (dir === "left" || dir === "right") { move(tvHeld, (dir === "left") !== RTL ? -1 : 1); focusKey("ord-" + tvHeld); }
      else if (isBack) { tvHeld = null; render(); }
      else if (!dir) return false;
      e.preventDefault(); return true;
    }
    if (inMenu && dir === "right") { if (tvSettingsEnter()) e.preventDefault(); return true; }
    if (!inMenu && isBack && cur && cur !== document.body) { focusKey("tab-" + tvTab); e.preventDefault(); return true; }
    if (inMenu && isBack && !prefs.leagues.length) { e.preventDefault(); return true; }
    if (!inMenu && dir === "left") {
      // Passing into the menu lands on the open tab, without opening the one level with the focus.
      tvPassing = true;
      moveFocus("left");
      tvPassing = false;
      var now = document.activeElement;
      if (now !== cur && now.closest && now.closest(".tvs-menu")) focusKey("tab-" + tvTab);
      e.preventDefault(); return true;
    }
    return false;
  }
  /** Right from the menu: the tab's checked choice (the preset in use), else its first button. */
  function tvSettingsEnter() {
    var body = app.querySelector(".tvs-body");
    var to = body && (body.querySelector(".option.on") || body.querySelector(".focusable"));
    if (to) { to.focus({ preventScroll: true }); to.scrollIntoView({ block: "nearest" }); }
    return !!to;
  }

  // ---------- News ----------

  var changelog = null, changelogLoading = false;
  /** The public versions, newest first: {version, releases, date, notes {lang: text}}. */
  function loadChangelog() {
    if (changelogLoading) return;
    changelogLoading = true;
    fetch("../changelog.json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      changelogLoading = false;
      changelog = d && Array.isArray(d.versions) ? d.versions.filter(function (v) { return v && v.version && v.notes; }) : [];
      if (view.name === "settings" || view.name === "news") render();
    }).catch(function () { changelogLoading = false; changelog = changelog || []; if (view.name === "news") render(); });
  }
  /** A version's text in the app's language: pt-BR its own, else pt; a missing language English. */
  function notesOf(v) {
    var n = v.notes, base = UI.split("-")[0];
    return n[UI] || n[base] || n.en || n.fr || "";
  }
  function shortDate(iso) {
    var d = new Date(iso + "T12:00:00");
    if (isNaN(d)) return iso || "";
    try { return d.toLocaleDateString(LOC, { day: "numeric", month: "short", year: "numeric" }); } catch (e) { return iso; }
  }
  function newsView() {
    var page = el("div", { class: "page news" });
    page.appendChild(el("div", { class: "bar" },
      button({ class: "icon-btn", "aria-label": t("back"), "data-key": "back", html: ICON.back, onclick: back })));
    page.appendChild(el("h1", null, t("tab_news")));
    if (!changelog) { loadChangelog(); page.appendChild(el("p", { class: "muted" }, t("loading"))); return page; }
    if (!changelog.length) { page.appendChild(el("p", { class: "muted" }, t("feed_error"))); return page; }
    add(page, newsCards());
    return page;
  }
  /** One focusable card per version, newest first, so the remote scrolls through them. */
  function newsCards() {
    return changelog.map(function (v) {
      var r = v.releases || [];
      // The summary first, then lines starting with "- ".
      var all = notesOf(v).split("\n").map(function (l) { return l.trim(); }).filter(Boolean);
      var lines = all.filter(function (l) { return /^[-•]\s/.test(l); });
      var parts = [all.filter(function (l) { return !/^[-•]\s/.test(l); }).join(" ")];
      // Focusable, so the remote scrolls through the versions one by one.
      return el("div", { class: "news-card focusable", tabindex: "0", "data-key": "v-" + v.version },
        el("div", { class: "news-head" }, el("b", null, v.version),
          el("span", { class: "muted" }, [shortDate(v.date), r.length > 1 ? r[0] + " – " + r[r.length - 1] : null].filter(Boolean).join(" · "))),
        el("p", { class: "lead" }, parts[0].trim()),
        lines.length ? el("ul", null, lines.map(function (l) { return el("li", null, l.replace(/^[-•]\s*/, "")); })) : null);
    });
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
  /** A question with Cancel (focused) and a button that does it; Return closes it. */
  function confirmDialog(id, title, text, okLabel, onOk) {
    if (document.getElementById(id + "-t")) return;
    var back = document.activeElement;
    var close = function () { document.removeEventListener("keydown", esc, true); box.remove(); if (back) back.focus(); };
    var esc = function (e) { if (e.key === "Escape" || e.key === "Backspace" || e.keyCode === 10009 || e.keyCode === 461) { e.preventDefault(); e.stopPropagation(); close(); } };
    var cancel = button({ class: "btn", "data-key": id + "-cancel", onclick: close }, t("cancel"));
    var box = el("div", { class: "modal", role: "dialog", "aria-modal": "true", "aria-labelledby": id + "-t" },
      el("div", { class: "modal-box" }, el("h2", { id: id + "-t" }, title), text ? el("p", null, text) : null,
        el("div", { class: "modal-acts" }, cancel,
          button({ class: "btn ghost danger", "data-key": id + "-ok", onclick: function () { close(); onOk(); } }, okLabel))));
    app.appendChild(box);  // inside #app: the remote's arrows move between its buttons
    document.addEventListener("keydown", esc, true);
    cancel.focus();
  }
  function confirmReset() { confirmDialog("reset", t("reset_confirm_t"), t("reset_confirm_h"), t("reset_btn"), resetPrefs); }
  /** Every choice back to a first visit's, the first visit's banner included. What the device found
   *  (its country, the videos that don't play here) stays. */
  function resetPrefs() {
    var keep = { geo: prefs.geo, geoVpn: prefs.geoVpn, failed: prefs.failed, homeCountry: prefs.homeCountry, homePending: prefs.homePending }, hadUi = prefs.uiLang;
    try { localStorage.removeItem(STORE); sessionStorage.removeItem(STORE + ".filter"); } catch (e) { /* ignore */ }
    for (var k in prefs) delete prefs[k];
    prefs.onboarded = true; prefs.banner = true; prefs.preset = "essential"; prefs.leagues = []; prefs.customLeagues = []; prefs.format = "extended";
    prefs.language = null; prefs.uiLang = null; prefs.countryChoice = "auto"; prefs.clubs = {}; prefs.onlyHere = true;
    for (k in keep) prefs[k] = keep[k];
    homeFilter = { league: null, fmt: null };
    save();
    if (TV) bannerSession = true;
    location.replace("#/");
    if (hadUi) location.reload();
  }
  /** Swaps a league with its visible neighbour (Prefs.kt moveLeague). */
  function move(key, dir) {
    var shown = followed().map(function (l) { return l.key; });
    var i = shown.indexOf(key), j = i + dir;
    if (i < 0 || j < 0 || j >= shown.length) return;
    var other = shown[j];
    prefs.leagues = prefs.leagues.map(function (k) { return k === key ? other : k === other ? key : k; });
    ownList(); save(); render();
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
  /** The offers in the order and by the rule of ralenti.app/vpn/ (vpn.py): a free version first, then the cheapest,
   *  then by name; no pick of ours (UX: the page's rule, one for the site and the apps). */
  function vpnOffers() {
    return feed.vpns.offers.slice().sort(function (a, b) {
      var pa = typeof a.price === "number" ? a.price : Infinity, pb = typeof b.price === "number" ? b.price : Infinity;
      return (b.free_tier ? 1 : 0) - (a.free_tier ? 1 : 0) || pa - pb
        || String(a.name || "").toLowerCase().localeCompare(String(b.name || "").toLowerCase());
    });
  }
  function hasVpnOffers() { return !!(feed && feed.vpns && feed.vpns.offers && feed.vpns.offers.length); }
  function httpsUrl(u) { return typeof u === "string" && /^https:\/\/[^\s"<>]+$/.test(u) ? u : null; }
  /** "2026-12" -> "décembre 2026" in the page's language. */
  function monthName(yyyyMm) {
    var m = /^(\d{4})-(\d{2})$/.exec(yyyyMm || "");
    if (!m) return yyyyMm || "";
    try { return new Date(+m[1], +m[2] - 1, 1).toLocaleDateString(LOC, { month: "long", year: "numeric" }); } catch (e) { return yyyyMm; }
  }
  /** The countries where most versions of the followed leagues blocked here would play (from allow lists). */
  function unlockCountries() {
    if (!prefs.country || !feed) return [];
    // One count, in matches (UX): the matches with a version blocked here that plays there.
    var count = {};
    feed.matches.forEach(function (m) {
      if (prefs.leagues.indexOf(m.league) < 0) return;
      var here = {};
      m.videos.forEach(function (v) {
        if (availableIn(v, prefs.country) !== false || !v.region || !v.region.allowed) return;
        v.region.allowed.forEach(function (c) { if (/^[A-Z]{2}$/.test(c)) here[c] = 1; });
      });
      Object.keys(here).forEach(function (c) { count[c] = (count[c] || 0) + 1; });
    });
    return Object.keys(count).sort(function (a, b) { return count[b] - count[a]; }).slice(0, 3)
      .map(function (c) { return [c, count[c]]; });
  }

  function offerCard(o) {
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
    return el("div", { class: "offer" },
      el("div", { class: "head" },
        VPN_LOGOS[o.key] ? el("img", { src: "vpn/" + o.key + ".png", alt: "", width: 52, height: 52 })
          : el("span", { class: "logo-letter" }, String(o.name || "?").charAt(0)),
        el("div", null, el("b", null, o.name), PERKS[o.perk] ? el("span", null, t("perk_" + o.perk)) : null)),
      typeof o.speed === "number" ? el("div", { class: "speed" }, el("span", null, t("vpn_speed")),
        [1, 2, 3].map(function (n) { return el("i", { class: n <= o.speed ? "on" : "" }); })) : null,
      el("ul", { class: "facts" }, facts.map(function (f) { return el("li", null, f); })),
      link ? el("a", { class: "btn focusable", "data-key": "offer-" + o.key, href: link, target: "_blank",
        rel: affiliate ? "sponsored noopener" : "noopener" }, t("web_vpn_see")) : null,
      // The price in small by the link, never as the card's headline (the user, 15 Dec: « aucun incentive à afficher
      // le prix d'offres VPN qui n'ont pas encore passé de partenariat avec moi »).
      el("div", { class: "fine" }, t(affiliate ? "vpn_affiliate" : "vpn_official") + (price ? " · " + t("web_vpn_from", t("vpn_per_month", price)) : "")));
  }

  /** The site's line on links, read before the first offer (UX, 14 Dec): only while no offer is affiliated,
   *  since an affiliated one says so on its card (vpn_affiliate). */
  function linksLine() {
    return vpnOffers().some(function (o) { return httpsUrl(o.affiliate); }) ? null
      : el("p", { class: "muted small vpn-links" }, t("web_vpn_links"));
  }

  function vpnView() {
    var page = el("div", { class: "page vpn" });
    page.appendChild(el("div", { class: "bar" },
      button({ class: "icon-btn", "aria-label": t("back"), "data-key": "back", html: ICON.back, onclick: back })));
    var on = vpnState() === "on", cc = prefs.country;
    // Where the TV watches from: the country on its own line, so no preposition to agree.
    page.appendChild(el("p", { class: "country-from" }, t(TV ? "country_from" : "web_country_from")));
    page.appendChild(el("h1", { class: "country-now" }, cc ? [flag(cc), " " + countryName(cc)] : "\uD83D\uDCCD ?"));
    if (vpnState()) page.appendChild(el("p", { class: "country-via" + (on ? " on" : "") }, t(on ? "vpn_state_on" : "vpn_state_off")));
    // What you see: the bar's switch, and what each side means.
    var what = el("div", { class: "section" }, el("h2", null, t("country_what")), scopeSwitch("big"),
      el("p", { class: "muted" }, t(prefs.onlyHere ? "switch_mine_h" : "switch_all_h")));
    page.appendChild(what);
    if (!feed) { page.appendChild(el("p", { class: "muted" }, t("loading"))); return page; }
    // The count stays in both states (UX): hidden with My country, with a lock with Everywhere.
    var nb = blockedGames();
    if (nb) what.appendChild(el("p", { class: "country-count" }, tn(prefs.onlyHere ? "hidden_here" : "hidden_locked", nb)));

    var where = unlockCountries();
    if (where.length) page.appendChild(el("div", { class: "section" }, el("h2", null, t("country_more")),
      el("p", null, on ? t("web_vpn_on_where_h") : t("web_vpn_where_h")),
      el("div", { class: "wrapchips" }, where.map(function (w) {
        return el("span", { class: "chip static" }, flag(w[0]), " " + countryName(w[0]), el("span", { class: "more" }, "+" + tn("games", w[1])));
      }))));
    else if (on) page.appendChild(el("p", { class: "muted" }, t("web_vpn_on_nothing")));
    if (!hasVpnOffers()) { if (!on) page.appendChild(el("p", { class: "muted" }, t("vpn_none"))); return page; }
    // With a VPN already on, the offers stay folded: a small link, not the page.
    if (on) {
      page.appendChild(el("details", { class: "offers-fold" }, el("summary", { class: "focusable", tabindex: "0" }, t("web_vpn_offers")),
        linksLine(), el("div", { class: "offers" }, vpnOffers().map(offerCard))));
      return page;
    }
    page.appendChild(el("div", { class: "section" }, el("h2", null, t("country_pick_vpn")),
      TV ? el("p", { class: "hint" }, t("web_vpn_tv")) : el("p", { class: "muted" }, t("web_vpn_intro")), linksLine()));
    page.appendChild(el("div", { class: "offers" }, vpnOffers().map(offerCard)));
    page.appendChild(el("p", { class: "muted small" }, t("vpn_on_back")));
    if (feed.vpns.checked) page.appendChild(el("p", { class: "muted small" }, t("vpn_checked", monthName(feed.vpns.checked))));
    return page;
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
    var order = [".tvs-tab.on", ".page.vpn .scope-switch", ".tvm-row", ".tvsrc .chip.on", ".tvc", ".card", ".shield", ".option.on", ".chip.on", ".btn", ".focusable"];
    for (var i = 0; i < order.length; i++) {
      var pick = app.querySelector(order[i]);
      if (pick) { pick.focus({ preventScroll: true }); return; }
    }
  }
  function moveFocus(dir) {
    var cur = document.activeElement;
    var list = focusables();
    if (!cur || list.indexOf(cur) < 0) { focusFirst(); return; }
    // In the TV home's top bar, ◀ ▶ stay in the bar: from 📍 to the switch, not down into the cards.
    var topBar = (dir === "left" || dir === "right") && cur.closest && cur.closest(".tvh-top");
    if (topBar) list = list.filter(function (e) { return topBar.contains(e); });
    // ▲ from the rows goes up to the top bar (« + Ajouter des ligues », as the first visit's banner says), never
    // sideways into the rail, which ◀ reaches.
    if (dir === "up" && cur.closest && cur.closest(".tvh-rows")) list = list.filter(function (e) { return !e.closest(".tvh-rail"); });
    var firstShelf = dir === "up" && cur.closest && cur.closest(".tvh-shelf");
    var addBtn = firstShelf && firstShelf === app.querySelector(".tvh-shelf") && app.querySelector('.tvh-top [data-key="add-leagues"]');
    if (addBtn) { addBtn.focus({ preventScroll: true }); return; }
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
    var rail = best && best.closest && best.closest(".tvh-rail");
    if (rail && !rail.contains(cur)) best = rail.querySelector(".tvh-ri.on") || best;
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

  if (TV) window.addEventListener("blur", function () {
    setTimeout(function () {
      var sh = view.name === "play" && player.stageEl && player.stageEl.querySelector(".shield");
      if (sh && document.activeElement && document.activeElement.tagName === "IFRAME") sh.focus({ preventScroll: true });
    }, 0);
  });
  var BACK_KEYS = { 10009: 1, 461: 1, 8: 1, 27: 1, 166: 1 };  // Tizen, webOS, Backspace, Escape, BrowserBack
  document.addEventListener("keydown", function (e) {
    var tag = (e.target && e.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA") return;
    var k = e.key, code = e.keyCode;
    if (TV && view.name === "play" && !(player.stageEl && player.stageEl.querySelector(".poster")) && tvpKey(e, code, k)) return;
    var onPlayer = document.activeElement && document.activeElement.classList.contains("shield");
    if (onPlayer && (k === "ArrowLeft" || code === 37)) { seek(-10); e.preventDefault(); return; }
    if (onPlayer && (k === "ArrowRight" || code === 39)) { seek(10); e.preventDefault(); return; }
    if (code === 415 || code === 19 || code === 10252 || k === "MediaPlayPause" || k === " " && onPlayer) { togglePlay(); e.preventDefault(); return; }
    if (code === 412) { seek(-10); return; }
    if (code === 417) { seek(10); return; }
    if (tag === "SELECT" && (code === 38 || code === 40)) return;  // the list itself
    var dir = { 37: "left", 38: "up", 39: "right", 40: "down" }[code];
    if (TV && view.name === "settings" && tvSettingsKey(dir, code, k, e)) return;
    if (dir && (TV || document.activeElement !== document.body)) {
      if (TV || e.target.classList.contains("focusable")) { moveFocus(dir); e.preventDefault(); }
      return;
    }
    if (BACK_KEYS[code] || k === "GoBack" || k === "BrowserBack") {
      if (code === 8 && tag === "SELECT") return;
      if (back()) e.preventDefault();
    }
  });

  // In the Samsung TV app, "Open in YouTube" opens the YouTube app, with Ralenti waiting behind it.
  if (SHELL) document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest("a[href*='youtube.com/']") : null;
    var m = a && /[?&]v=([A-Za-z0-9_-]{11})/.exec(a.getAttribute("href"));
    if (!m) return;
    e.preventDefault();
    try { if (player.yt && player.yt.pauseVideo) player.yt.pauseVideo(); } catch (err) { /* not ready */ }
    toShell({ ralenti: "youtube", id: m[1] });
  }, true);

  if (SHELL) {
    var pausedByHide = false;
    var onHidden = function (hidden) {
      var p = player.yt;
      if (!p || !p.getPlayerState) return;
      if (hidden && p.getPlayerState() === 1) { p.pauseVideo(); pausedByHide = true; }
      else if (!hidden && pausedByHide) { pausedByHide = false; p.playVideo(); }
    };
    document.addEventListener("visibilitychange", function () { onHidden(document.hidden); });
    window.addEventListener("message", function (e) {
      if (e.source === window.parent && e.data && e.data.ralenti === "visibility") onHidden(!!e.data.hidden);
    });
  }

  // ---------- The site's bar (the user's option A, 11 Dec 2026) ----------
  // The same bar as on ralenti.app (docs/site/sitebar.py), above the app's own: the logo leads to the site,
  // Explorer, Sur ma télé and Vidéo bloquée ? to its pages, « Regarder » is lit (here) and brings the app's home
  // back; the language menu changes the app's language, as Settings › Langue does. Not on TVs.
  function siteBar() {
    var SB = window.RALENTI_SITEBAR;
    if (!SB || TV || SHELL) return;
    var lang = SB.T[UI] ? UI : "en", w = SB.T[lang];
    var home = function (l) { return l === "fr" ? "" : l.toLowerCase() + "/"; };
    var up = "../" + home(lang);
    var links = function () {
      return [el("a", { href: "../" + (SB.match_langs.indexOf(lang) >= 0 ? home(lang) : "") + "match/" }, w[0]),
        el("a", { href: up + "#installer" }, w[1]), el("a", { href: "../" + home((SB.vpn_from || {})[lang] || lang) + "vpn/" }, w[7])];  // no VPN pages of its own: another language's
    };
    var watch = function (cls) {
      return el("a", { class: cls, href: "#/", "aria-current": "page", onclick: function (e) {
        e.preventDefault(); closeAll(); toHome(); } }, w[2]);
    };
    /** The round moon / sun button, as the site's (docs/site/theme.py): one touch switches the theme and keeps the
     *  choice on the device, under the same key as the site. */
    function themeButton(th, lang) {
      if (!th) return null;
      var words = th.T[lang] || th.T.en, root = document.documentElement;
      var b = el("button", { type: "button", class: "th-btn", html: th.icons });
      function name() {
        var light = root.getAttribute("data-theme") === "light", s = words[light ? 1 : 0];
        b.setAttribute("aria-label", s); b.title = s;
        var m = document.querySelector('meta[name="theme-color"]'); if (m) m.content = th.bg[light ? 1 : 0];
      }
      b.onclick = function () {
        var to = root.getAttribute("data-theme") === "light" ? "dark" : "light";
        root.setAttribute("data-theme", to);
        try { localStorage.setItem(th.key, to); } catch (e) { /* private mode: the choice lasts the page */ }
        name();
      };
      name();
      return b;
    }
    var name = "";
    var items = SB.names.filter(function (n) { return ALL[n[0]]; }).map(function (n) {
      if (n[0] === lang) name = n[1];
      return el("li", { class: n[0] === SB.first_non_latin ? "sb-sep" : null },
        el("a", { href: "#", hreflang: n[0], lang: n[0], "aria-current": n[0] === lang ? "page" : null, onclick: function (e) {
          e.preventDefault(); closeAll();
          if (n[0] !== lang) setUiLang(n[0] === AUTO_UI ? null : n[0]);
        } }, el("span", { dir: SB.rtl.indexOf(n[0]) >= 0 ? "rtl" : null }, n[1])));
    });
    var langMenu = el("details", { class: "sb-lang" },
      el("summary", { "aria-label": w[3] + ": " + name }, el("span", { class: "sb-long" }, name), el("span", { class: "sb-short" }, lang === "zh-Hant" ? "繁中" : lang.toUpperCase())),
      el("ul", { class: "sb-menu" }, items));
    var more = el("details", { class: "sb-more" },
      el("summary", { "aria-label": w[4], html: '<svg width="20" height="14" viewBox="0 0 20 14" aria-hidden="true"><path d="M1 1h18M1 7h18M1 13h18" stroke="currentColor" stroke-width="2"/></svg>' }),
      el("div", { class: "sb-panel" }, links(), watch("sb-open-m")));
    var bar = el("header", { class: "sb", "data-lang": lang },
      el("div", { class: "sb-row" },
        el("a", { class: "sb-brand", href: up, dir: "ltr" }, el("img", { src: "../assets/logo.svg", alt: "", width: "70", height: "63" }),
          el("span", { lang: "en", translate: "no" }, "Ralenti")),
        el("nav", { class: "sb-links", "aria-label": "Ralenti" }, links()),
        el("div", { class: "sb-end" }, themeButton(SB.theme, lang), langMenu, watch("sb-open"), more)));
    var all = [langMenu, more];
    function closeAll(focus) { all.forEach(function (d) { if (d.open) { d.open = false; if (focus === d) d.querySelector("summary").focus(); } }); }
    all.forEach(function (d) {
      d.addEventListener("toggle", function () {
        if (!d.open) return;
        all.forEach(function (o) { if (o !== d) o.open = false; });
        var cur = d.querySelector(".sb-menu [aria-current]");
        if (cur && d.matches(":focus-within")) cur.focus();
      });
      d.addEventListener("keydown", function (e) {
        var list = [].slice.call(d.querySelectorAll(".sb-menu a, .sb-panel a")), at = list.indexOf(document.activeElement);
        if (e.key === "Escape") { closeAll(d); e.preventDefault(); }
        else if (d.open && (e.key === "ArrowDown" || e.key === "ArrowUp")) {
          var next = at < 0 ? (e.key === "ArrowDown" ? 0 : list.length - 1) : (at + (e.key === "ArrowDown" ? 1 : -1) + list.length) % list.length;
          list[next].focus(); e.preventDefault();
        }
      });
    });
    document.addEventListener("click", function (e) { all.forEach(function (d) { if (!d.contains(e.target)) d.open = false; }); });
    document.body.insertBefore(bar, app);
    // The app's sticky rows (the chips, the player) sit under the bar, whatever its height.
    var pad = function () { document.documentElement.style.setProperty("--sb-h", bar.offsetHeight + "px"); };
    pad(); window.addEventListener("resize", pad);
  }
  siteBar();

  // ---------- Start ----------

  try { var cached = sessionStorage.getItem(STORE + ".feed"); if (cached) setFeed(JSON.parse(cached)); } catch (e) { /* ignore */ }
  var first = route();
  if (first) { first.key = location.hash || "#/"; view = first; render(); if (TV && !resumeFocus()) focusFirst(); }
  loadFeed(); loadGeo();
  if (SHELL) toShell({ ralenti: "ready" });
  // Fresh highlights when coming back to the tab, at most every five minutes.
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) return;
    loadGeo();  // a VPN switched on or off meanwhile: the country follows
    if (Date.now() - lastLoad > 5 * 60 * 1000) loadFeed();
  });
})();
