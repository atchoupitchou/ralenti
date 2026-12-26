// The match and team pages, from Cloudflare R2 (scope's 2026-12-11-taille-pages-match.md, lever 3; the user,
// 12 Dec 2026: « on peut passer à R2 aujourd'hui »). The feed workflow sends them (.github/r2_sync.py).
//
// Cloudflare's cache first (Cache API, 10 minutes, purged by r2_sync for the pages it sends), then the bucket;
// a page the bucket lacks is asked of GitHub Pages, which no longer carries these pages (27 Dec 2026) and answers
// with the site's 404.
// The addresses do not change: « /match/ligue1 » is sent to « /match/ligue1/ » as GitHub Pages does.
// Under /r2-test/ (before the routes are set), the bucket alone, to compare it with the live pages.

const TEST = "/r2-test";

export default {
  async fetch(request, env, ctx) {
    if (request.method !== "GET" && request.method !== "HEAD") return fetch(request);
    const url = new URL(request.url);
    // http: GitHub Pages answers, as before the switch, with its 301 to https.
    if (url.protocol === "http:") return fetch(request);
    let path = url.pathname;
    const test = path === TEST || path.startsWith(TEST + "/");
    if (test) path = path.slice(TEST.length) || "/";

    const cache = caches.default;
    const cacheKey = new Request(url.origin + url.pathname, { method: "GET" });
    let res = await cache.match(cacheKey);
    if (!res) {
      res = await fromBucket(env, path, test ? TEST : "");
      if (!res) {
        if (test) return new Response("not in the bucket\n", { status: 404 });
        return fetch(request);  // GitHub Pages: what the bucket does not have, and its 404
      }
      if (res.status === 200 || res.status === 301) ctx.waitUntil(cache.put(cacheKey, res.clone()));
    }
    // A browser's revalidation: Last-Modified, as GitHub Pages (the cache drops the ETag), or the ETag.
    const tag = res.headers.get("etag"), lm = res.headers.get("last-modified"), ims = request.headers.get("if-modified-since");
    if ((tag && request.headers.get("if-none-match") === tag) || (lm && ims && Date.parse(lm) <= Date.parse(ims))) {
      return new Response(null, { status: 304, headers: res.headers });
    }
    return request.method === "HEAD" ? new Response(null, { status: res.status, headers: res.headers }) : res;
  },
};

async function fromBucket(env, path, base) {
  let key;
  try { key = decodeURIComponent(path.replace(/^\/+/, "")); } catch { return null; }
  if (key === "" || key.endsWith("/")) key += "index.html";
  let obj = await env.PAGES.get(key);
  if (!obj && !/\.[a-z0-9]+$/i.test(key)) {
    // A folder without its slash: GitHub Pages' 301 to it.
    if (await env.PAGES.head(key + "/index.html")) {
      return new Response(null, { status: 301, headers: { location: base + path + "/", "cache-control": "public, max-age=600" } });
    }
  }
  if (!obj) return null;
  const headers = new Headers();
  obj.writeHttpMetadata(headers);
  headers.set("etag", obj.httpEtag);
  headers.set("last-modified", obj.uploaded.toUTCString());
  headers.set("cache-control", "public, max-age=600");
  return new Response(obj.body, { headers });
}
