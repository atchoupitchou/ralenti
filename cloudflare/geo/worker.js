// geo.ralenti.app: the visitor's country, for the web version (ralenti.app/tv). A browser can't
// ask YouTube where it places us, as the Android app does; Cloudflare's guess is the next best.
// Answers {"country": "FR"} (null when unknown). Nothing is logged or kept.

const ALLOWED = /^https:\/\/(ralenti\.app|atchoupitchou\.github\.io)$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;

export default {
  async fetch(request) {
    const origin = request.headers.get("Origin") || "";
    const headers = {
      "Content-Type": "application/json",
      "Cache-Control": "no-store",
      "Vary": "Origin",
    };
    if (ALLOWED.test(origin)) headers["Access-Control-Allow-Origin"] = origin;
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers });
    if (request.method !== "GET") return new Response(null, { status: 405, headers });
    const cc = request.cf && request.cf.country;
    const country = typeof cc === "string" && /^[A-Z]{2}$/.test(cc) && cc !== "XX" && cc !== "T1" ? cc : null;
    return new Response(JSON.stringify({ country }), { headers });
  },
};
