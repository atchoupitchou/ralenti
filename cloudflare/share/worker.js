// ralenti.app/m/<id>: a game shared from Ralenti (ralenti.app/m-test/<id> from the test channel).
// A neutral address: link previews get the game's tags (title, date, versions, YouTube thumbnail,
// read from feed.json), then a person is sent on to the app that suits the device: the TV app
// (/tv/) on a television, the web app (/web/) anywhere else, opened on the game (#/m/<id>).
// The links made before (/tv/m/<id>) still open the game. Nothing is logged or kept.

const SITE = "https://ralenti.app";
// The app's French names where the feed's differ.
const FR = { ucl: "Ligue des champions", uel: "Ligue Europa", uecl: "Ligue Conférence", nations: "Ligue des nations" };
const MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."];

function plays(v, country) {
  const r = v.region || {};
  if (r.allowed) return r.allowed.includes(country);
  if (r.blocked) return !r.blocked.includes(country);
  return true;
}

function esc(s) {
  return String(s).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

// The tags for one game, or null.
function tags(feed, id, url) {
  const m = (feed.matches || []).find((x) => x.id === id);
  if (!m) return null;
  const league = (feed.leagues || []).find((l) => l.key === m.league);
  const vids = m.videos || [];
  // The version to watch from France (French first), else the first one.
  const here = vids.filter((v) => plays(v, "FR"));
  const best = here.find((v) => v.lang === "fr") || here[0] || vids[0];
  const d = new Date((m.kickoff || m.date) * 1000);
  const day = new Intl.DateTimeFormat("fr-FR", { timeZone: "Europe/Paris", day: "numeric" }).format(d);
  const month = MONTHS[Number(new Intl.DateTimeFormat("en", { timeZone: "Europe/Paris", month: "numeric" }).format(d)) - 1];
  const title = m.home && m.away ? `Résumé ${m.home} – ${m.away}` : best ? best.title : "Ralenti";
  const parts = [`${day} ${month}`, `${vids.length} version${vids.length > 1 ? "s" : ""}`,
    here.length ? "visible en France" : "pas visible en France"];
  const image = best ? `https://i.ytimg.com/vi/${best.id}/hqdefault.jpg` : `${SITE}/assets/og-fr.jpg`;
  const size = best ? [480, 360] : [1200, 630];
  return {
    video: best && best.id,
    title: league ? `${title} · ${FR[league.key] || league.name}` : title,
    description: parts.join(" · "),
    image, size, url,
  };
}

async function getFeed() {
  const res = await fetch(`${SITE}/feed.json`, { cf: { cacheTtl: 300, cacheEverything: true } });
  return res.ok ? res.json() : null;
}

// Televisions: Samsung (Tizen), LG (webOS), Android TV and Fire TV, Philips, Sony, HbbTV sets.
const TV = /Tizen|Web0S|webOS|SMART-?TV|SmartTV|HbbTV|Android TV|GoogleTV|AFT[A-Z]|BRAVIA|NetCast|Philips|VIDAA|Roku|CrKey/i;
const APPS = { m: { tv: "tv", web: "web" }, "m-test": { tv: "tv-test", web: "web-test" },
  // The links the apps made before ralenti.app/m/: /tv/ sends a browser on to /web/ by itself.
  "tv/m": { tv: "tv", web: "tv" }, "tv-test/m": { tv: "tv-test", web: "tv-test" } };

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const m = url.pathname.match(/^\/(m|m-test|tv\/m|tv-test\/m)\/([^/]+)\/?$/);
    if (!m) return fetch(request);
    const id = decodeURIComponent(m[2]);
    let app = APPS[m[1]][TV.test(request.headers.get("User-Agent") || "") ? "tv" : "web"];
    // Until the web app has its own address in public, /tv/ is still the web app.
    if (app === "web") {
      const web = await fetch(`${SITE}/web/index.html`, { method: "HEAD", cf: { cacheTtl: 300 } }).catch(() => null);
      if (!web || !web.ok) app = "tv";
    }
    const to = `/${app}/#/m/${encodeURIComponent(id)}`;
    let t = null;
    try {
      t = tags(await getFeed(), id, `${SITE}/${m[1]}/${m[2]}`);
    } catch (e) {}
    if (t && t.video) {
      // 16:9 without black bands when YouTube has it (most HD videos); else the 4:3 one.
      const hd = `https://i.ytimg.com/vi/${t.video}/maxresdefault.jpg`;
      const head = await fetch(hd, { method: "HEAD", cf: { cacheTtl: 86400 } }).catch(() => null);
      if (head && head.ok) { t.image = hd; t.size = [1280, 720]; }
    }
    const title = t ? t.title : "Ralenti";
    const meta = t ? [
      ["property", "og:type", "video.other"], ["property", "og:site_name", "Ralenti"],
      ["property", "og:title", t.title], ["property", "og:description", t.description],
      ["property", "og:url", t.url], ["property", "og:image", t.image],
      ["property", "og:image:width", t.size[0]], ["property", "og:image:height", t.size[1]],
      ["name", "twitter:card", "summary_large_image"], ["name", "twitter:title", t.title],
      ["name", "twitter:description", t.description], ["name", "twitter:image", t.image],
      ["name", "description", t.description],
    ].map(([k, n, v]) => `<meta ${k}="${n}" content="${esc(v)}">`).join("\n") : "";
    const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>${esc(title)} · Ralenti</title>
${meta}
<meta http-equiv="refresh" content="0; url=${esc(to)}">
<script>location.replace(${JSON.stringify(to)});</script>
</head><body style="background:#0a160f;color:#eef3ee;font-family:system-ui,sans-serif">
<p><a href="${esc(to)}" style="color:#b6f000">${esc(title)}</a></p></body></html>`;
    // The answer depends on the device: caches keep one per User-Agent.
    return new Response(html, { headers: {
      "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=300", "Vary": "User-Agent" } });
  },
};
