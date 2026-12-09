// ralenti.app/tv/m/<id>: a game shared from the web app. Answers the app's own page (/tv/ or
// /tv-test/), whose script turns the address into /tv/#/m/<id> and opens the game, with link
// preview tags for that game (title, date, versions, YouTube thumbnail), read from feed.json.
// An id the feed doesn't know: the page as it is. Nothing is logged or kept.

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

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const m = url.pathname.match(/^\/(tv|tv-test)\/m\/([^/]+)\/?$/);
    if (!m) return fetch(request);
    const page = await fetch(`${SITE}/${m[1]}/index.html`, { cf: { cacheTtl: 60 } });
    let t = null;
    try {
      t = tags(await getFeed(), decodeURIComponent(m[2]), `${SITE}/${m[1]}/m/${m[2]}`);
    } catch (e) {}
    const headers = new Headers(page.headers);
    headers.set("Content-Type", "text/html; charset=utf-8");
    headers.set("Cache-Control", "public, max-age=300");
    // The page's own files are relative (app.js, app.css…): from /tv/m/<id> they must still come
    // from /tv/.
    const out = new HTMLRewriter()
      .on("head", { element: (el) => el.prepend(`<base href="/${m[1]}/">`, { html: true }) })
      .transform(new Response(page.body, { status: page.ok ? 200 : page.status, headers }));
    if (!t || !page.ok) return out;
    if (t.video) {
      // 16:9 without black bands when YouTube has it (most HD videos); else the 4:3 one.
      const hd = `https://i.ytimg.com/vi/${t.video}/maxresdefault.jpg`;
      const head = await fetch(hd, { method: "HEAD", cf: { cacheTtl: 86400 } }).catch(() => null);
      if (head && head.ok) { t.image = hd; t.size = [1280, 720]; }
    }
    const meta = [
      ["property", "og:type", "video.other"], ["property", "og:site_name", "Ralenti"],
      ["property", "og:title", t.title], ["property", "og:description", t.description],
      ["property", "og:url", t.url], ["property", "og:image", t.image],
      ["property", "og:image:width", t.size[0]], ["property", "og:image:height", t.size[1]],
      ["name", "twitter:card", "summary_large_image"], ["name", "twitter:title", t.title],
      ["name", "twitter:description", t.description], ["name", "twitter:image", t.image],
      ["name", "description", t.description],
    ].map(([k, n, v]) => `<meta ${k}="${n}" content="${esc(v)}">`).join("\n");
    return new HTMLRewriter()
      .on('meta[property^="og:"], meta[name^="twitter:"], meta[name="description"]', { element: (el) => el.remove() })
      .on("title", { element: (el) => el.setInnerContent(`${t.title} · Ralenti`) })
      .on("head", { element: (el) => el.append(meta, { html: true }) })
      .transform(out);
  },
};
