/**
 * admin.ralenti.app: the private admin page, read from a private R2 bucket (binding ADMIN). The page and its
 * numbers are made every hour on our own machine (collect.py) and never pass through the public repository.
 *
 * Two locks. Cloudflare Access stands in front of the address and lets one e-mail in. This Worker does not take
 * that on trust: it checks the signed token Access adds to each request (Cf-Access-Jwt-Assertion) — signature,
 * audience, expiry, e-mail — and refuses everything else, so a mistake in the Access settings shows a 403, not
 * the numbers. Read only: GET and HEAD.
 */
const TYPES = { html: "text/html; charset=utf-8", json: "application/json; charset=utf-8", js: "text/javascript; charset=utf-8",
  css: "text/css; charset=utf-8", svg: "image/svg+xml", png: "image/png", woff2: "font/woff2", ttf: "font/ttf" };
const HEADERS = {
  "Cache-Control": "private, no-store",
  "X-Robots-Tag": "noindex, nofollow, noarchive",
  "Referrer-Policy": "no-referrer",
  "X-Content-Type-Options": "nosniff",
  "X-Frame-Options": "DENY",
  "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
};

let keys = null, keysAt = 0;  // Access's public keys, kept an hour

function refuse(status, why) {
  return new Response(why + "\n", { status, headers: { ...HEADERS, "Content-Type": "text/plain; charset=utf-8" } });
}

function b64url(s) {
  s = s.replace(/-/g, "+").replace(/_/g, "/");
  const bin = atob(s + "=".repeat((4 - (s.length % 4)) % 4));
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

async function accessKeys(team) {
  if (keys && Date.now() - keysAt < 3600e3) return keys;
  const r = await fetch("https://" + team + ".cloudflareaccess.com/cdn-cgi/access/certs");
  if (!r.ok) throw new Error("certs " + r.status);
  keys = (await r.json()).keys || []; keysAt = Date.now();
  return keys;
}

/** The token's claims when it is a valid one for this application and this e-mail; null otherwise. */
async function signedIn(request, env) {
  const token = request.headers.get("Cf-Access-Jwt-Assertion");
  if (!token) return null;
  const parts = token.split(".");
  if (parts.length !== 3) return null;
  let head, claims;
  try {
    head = JSON.parse(new TextDecoder().decode(b64url(parts[0])));
    claims = JSON.parse(new TextDecoder().decode(b64url(parts[1])));
  } catch (e) { return null; }
  if (head.alg !== "RS256") return null;
  let jwk = (await accessKeys(env.ACCESS_TEAM)).find((k) => k.kid === head.kid);
  if (!jwk) { keys = null; jwk = (await accessKeys(env.ACCESS_TEAM)).find((k) => k.kid === head.kid); }  // keys rotate
  if (!jwk) return null;
  const key = await crypto.subtle.importKey("jwk", jwk, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["verify"]);
  const ok = await crypto.subtle.verify("RSASSA-PKCS1-v1_5", key, b64url(parts[2]), new TextEncoder().encode(parts[0] + "." + parts[1]));
  if (!ok) return null;
  const now = Date.now() / 1000;
  const aud = Array.isArray(claims.aud) ? claims.aud : [claims.aud];
  if (!(claims.exp > now) || (claims.nbf && claims.nbf > now + 60)) return null;
  if (aud.indexOf(env.ACCESS_AUD) < 0) return null;
  if (claims.iss !== "https://" + env.ACCESS_TEAM + ".cloudflareaccess.com") return null;
  if (!claims.email || claims.email.toLowerCase() !== String(env.ACCESS_EMAIL).toLowerCase()) return null;
  return claims;
}

export default {
  async fetch(request, env) {
    if (!env.ACCESS_TEAM || !env.ACCESS_AUD || !env.ACCESS_EMAIL) return refuse(403, "Closed.");
    if (request.method !== "GET" && request.method !== "HEAD") return refuse(405, "Read only.");
    let who = null;
    try { who = await signedIn(request, env); } catch (e) { return refuse(503, "The sign-in could not be checked."); }
    if (!who) return refuse(403, "Sign in through Cloudflare Access.");

    const path = new URL(request.url).pathname;
    const name = path === "/" ? "index.html" : decodeURIComponent(path.slice(1));
    if (!/^[\w.-]+(\/[\w.-]+)*$/.test(name) || name.indexOf("..") >= 0) return refuse(404, "Not found.");
    const object = await env.ADMIN.get(name);
    if (!object) return refuse(404, "Not found.");
    const type = TYPES[name.split(".").pop()] || "application/octet-stream";
    return new Response(request.method === "HEAD" ? null : object.body, { headers: { ...HEADERS, "Content-Type": type, "ETag": object.httpEtag } });
  },
};
