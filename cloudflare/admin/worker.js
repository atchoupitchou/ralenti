/**
 * admin.ralenti.app: the private admin page, read from a private R2 bucket (binding ADMIN). The page and its
 * numbers are made every hour on our own machine (collect.py) and never pass through the public repository.
 *
 * Two locks. Cloudflare Access stands in front of the address and lets one e-mail in. This Worker does not take
 * that on trust: it checks the signed token Access adds to each request (Cf-Access-Jwt-Assertion) — signature,
 * audience, expiry, e-mail — and refuses everything else, so a mistake in the Access settings shows a 403, not
 * the numbers. Read only (GET and HEAD), but for three things: a note the user writes in the capture notebook
 * (POST /carnet/note, the user, 22 Dec 2026: « J'écris »), an answer on a roadmap subject (POST /route/note) and what
 * he writes on a proposed text (POST /textes/note, 29 Dec 2026). Each
 * goes to a key this Worker makes itself, bounded in size, stored as text and never read back as a page; our machine
 * collects it.
 */
const TYPES = { html: "text/html; charset=utf-8", json: "application/json; charset=utf-8", js: "text/javascript; charset=utf-8",
  css: "text/css; charset=utf-8", svg: "image/svg+xml", png: "image/png", webp: "image/webp", woff2: "font/woff2", ttf: "font/ttf" };
const HEADERS = {
  "Cache-Control": "private, no-store",
  "X-Robots-Tag": "noindex, nofollow, noarchive",
  "Referrer-Policy": "no-referrer",
  "X-Content-Type-Options": "nosniff",
  "X-Frame-Options": "SAMEORIGIN",  // the home shows the notebook and the texts in a frame; no other site may
  "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'self'; base-uri 'none'; form-action 'none'",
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

/** The token's claims when it is a valid one for this application and this e-mail; otherwise the check that failed,
 * in a word and with no value: only someone Access let through reaches this, and it tells us which setting is off. */
async function signedIn(request, env) {
  const token = request.headers.get("Cf-Access-Jwt-Assertion");
  if (!token) return "no token";
  const parts = token.split(".");
  if (parts.length !== 3) return "token unreadable";
  let head, claims;
  try {
    head = JSON.parse(new TextDecoder().decode(b64url(parts[0])));
    claims = JSON.parse(new TextDecoder().decode(b64url(parts[1])));
  } catch (e) { return "token unreadable"; }
  if (head.alg !== "RS256") return "token algorithm";
  const team = String(env.ACCESS_TEAM).trim();  // a secret pasted with its line end must not close the door
  let jwk = (await accessKeys(team)).find((k) => k.kid === head.kid);
  if (!jwk) { keys = null; jwk = (await accessKeys(team)).find((k) => k.kid === head.kid); }  // keys rotate
  if (!jwk) return "signing key unknown to this team";
  const key = await crypto.subtle.importKey("jwk", jwk, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["verify"]);
  const ok = await crypto.subtle.verify("RSASSA-PKCS1-v1_5", key, b64url(parts[2]), new TextEncoder().encode(parts[0] + "." + parts[1]));
  if (!ok) return "signature";
  const now = Date.now() / 1000;
  const aud = Array.isArray(claims.aud) ? claims.aud : [claims.aud];
  if (!(claims.exp > now) || (claims.nbf && claims.nbf > now + 60)) return "token expired";
  if (aud.indexOf(String(env.ACCESS_AUD).trim()) < 0) return "audience (ACCESS_AUD)";
  if (claims.iss !== "https://" + team + ".cloudflareaccess.com") return "issuer (ACCESS_TEAM)";
  if (!claims.email) return "no e-mail in the token (" + (claims.type || "unknown type") + ")";
  if (claims.email.trim().toLowerCase() !== String(env.ACCESS_EMAIL).trim().toLowerCase()) return "another e-mail than ACCESS_EMAIL";
  return claims;
}

/** A note from the notebook's page. Only reached with a checked token of the one account. The caller chooses no
 * path: the key is made here. The text is kept as it is; the page writes it as text, never as HTML. */
async function note(request, env, url) {
  if (request.headers.get("Origin") !== url.origin) return refuse(403, "Another origin.");
  if (!/^application\/json\b/.test(request.headers.get("Content-Type") || "")) return refuse(415, "JSON only.");
  const raw = await request.text();
  if (raw.length > 12000) return refuse(413, "Too long.");
  let b;
  try { b = JSON.parse(raw); } catch (e) { return refuse(400, "Unreadable."); }
  if (!b || typeof b !== "object") return refuse(400, "Unreadable.");  // « null » or a number is valid JSON
  const text = typeof b.text === "string" ? b.text.trim() : "";
  if (!text || text.length > 2000) return refuse(400, "A note of 1 to 2,000 characters.");
  if (!/^[a-z0-9-]{1,80}$/.test(b.mark || "") || !/^[0-9A-Za-z]{1,40}$/.test(b.shot || "")) return refuse(400, "Unknown capture.");
  if (!(await env.ADMIN.head("carnet/img/" + b.mark + "/" + b.shot + ".webp"))) return refuse(400, "Unknown capture.");
  const pct = (v) => Math.max(0, Math.min(100, Math.round(Number(v))));
  const pin = Array.isArray(b.pin) && b.pin.length === 2 && b.pin.every((v) => Number.isFinite(Number(v))) ? [pct(b.pin[0]), pct(b.pin[1])] : null;
  const at = new Date().toISOString().replace(/\.\d+Z$/, "Z");
  const id = "n" + at.replace(/[-:TZ]/g, "") + "-" + [...crypto.getRandomValues(new Uint8Array(4))].map((x) => x.toString(16).padStart(2, "0")).join("");
  await env.ADMIN.put("carnet/notes/in/" + id + ".json", JSON.stringify({ id, at, mark: b.mark, shot: b.shot, pin, text }),
    { httpMetadata: { contentType: "application/json; charset=utf-8" } });
  return new Response(JSON.stringify({ id, at }), { status: 201, headers: { ...HEADERS, "Content-Type": "application/json; charset=utf-8" } });
}

/** An answer on a roadmap subject, from the admin's page (the user, 22 Dec 2026). Same door and same rule as a
 * notebook note: the key is made here, the text is kept as it is. « kind » says whether the user sends a decision or a
 * remark; the subject is a key the page made from the roadmap's title, checked for its shape only (the machine that
 * collects the notes knows the roadmap). */
async function routeNote(request, env, url) {
  if (request.headers.get("Origin") !== url.origin) return refuse(403, "Another origin.");
  if (!/^application\/json\b/.test(request.headers.get("Content-Type") || "")) return refuse(415, "JSON only.");
  const raw = await request.text();
  if (raw.length > 12000) return refuse(413, "Too long.");
  let b;
  try { b = JSON.parse(raw); } catch (e) { return refuse(400, "Unreadable."); }
  if (!b || typeof b !== "object") return refuse(400, "Unreadable.");
  const text = typeof b.text === "string" ? b.text.trim() : "";
  if (!text || text.length > 2000) return refuse(400, "A note of 1 to 2,000 characters.");
  if (typeof b.topic !== "string" || !/^[a-z0-9-]{1,80}$/.test(b.topic)) return refuse(400, "Unknown subject.");
  if (b.kind !== "decision" && b.kind !== "remarque") return refuse(400, "A decision or a remark.");
  const title = typeof b.title === "string" ? b.title.trim().slice(0, 200) : "";
  const at = new Date().toISOString().replace(/\.\d+Z$/, "Z");
  const id = "r" + at.replace(/[-:TZ]/g, "") + "-" + [...crypto.getRandomValues(new Uint8Array(4))].map((x) => x.toString(16).padStart(2, "0")).join("");
  await env.ADMIN.put("route/notes/in/" + id + ".json", JSON.stringify({ id, at, topic: b.topic, title, kind: b.kind, text }),
    { httpMetadata: { contentType: "application/json; charset=utf-8" } });
  return new Response(JSON.stringify({ id, at }), { status: 201, headers: { ...HEADERS, "Content-Type": "application/json; charset=utf-8" } });
}

/** What the user writes on a text proposed by the content agent, from the admin's « Textes » page (the user, 29 Dec
 * 2026: the proposals « annotées ou modifiées dans un volet spécifique de l'admin »). Same door and same rule as a
 * notebook note. Four kinds: an annotation (a remark, on a quoted passage or on the whole text), his own version of
 * the text, « à réécrire » (a remark may come with it) and « retenu ». The text's key is checked for its shape only:
 * the machine that collects the notes knows the texts. */
async function textNote(request, env, url) {
  if (request.headers.get("Origin") !== url.origin) return refuse(403, "Another origin.");
  if (!/^application\/json\b/.test(request.headers.get("Content-Type") || "")) return refuse(415, "JSON only.");
  const raw = await request.text();
  if (raw.length > 130000) return refuse(413, "Too long.");
  let b;
  try { b = JSON.parse(raw); } catch (e) { return refuse(400, "Unreadable."); }
  if (!b || typeof b !== "object") return refuse(400, "Unreadable.");
  if (typeof b.ref !== "string" || !/^[a-z0-9-]{1,60}$/.test(b.ref)) return refuse(400, "Unknown text.");
  if (["annotation", "version", "reecrire", "retenu"].indexOf(b.kind) < 0) return refuse(400, "Unknown kind.");
  const v = Number(b.v);
  if (!Number.isInteger(v) || v < 1 || v > 999) return refuse(400, "Unknown version.");
  const text = typeof b.text === "string" ? (b.kind === "version" ? b.text.replace(/\r\n?/g, "\n").replace(/^\n+|\s+$/g, "") : b.text.trim()) : "";
  const most = b.kind === "version" ? 20000 : 2000;
  if (text.length > most || (!text && (b.kind === "annotation" || b.kind === "version"))) return refuse(400, "A text of 1 to " + most + " characters.");
  let quote = "", start = null;
  if (b.kind === "annotation" && typeof b.quote === "string" && b.quote) {
    quote = b.quote.slice(0, 600);
    start = Number.isInteger(b.start) && b.start >= 0 && b.start <= 20000 ? b.start : null;
  }
  const at = new Date().toISOString().replace(/\.\d+Z$/, "Z");
  const id = "t" + at.replace(/[-:TZ]/g, "") + "-" + [...crypto.getRandomValues(new Uint8Array(4))].map((x) => x.toString(16).padStart(2, "0")).join("");
  await env.ADMIN.put("textes/notes/in/" + id + ".json", JSON.stringify({ id, at, ref: b.ref, v, kind: b.kind, quote, start, text }),
    { httpMetadata: { contentType: "application/json; charset=utf-8" } });
  return new Response(JSON.stringify({ id, at }), { status: 201, headers: { ...HEADERS, "Content-Type": "application/json; charset=utf-8" } });
}

const WRITERS = { "/carnet/note": note, "/route/note": routeNote, "/textes/note": textNote };

export default {
  async fetch(request, env) {
    if (!env.ACCESS_TEAM || !env.ACCESS_AUD || !env.ACCESS_EMAIL) return refuse(403, "Closed.");
    const method = request.method, url = new URL(request.url);
    const writing = method === "POST" && Object.prototype.hasOwnProperty.call(WRITERS, url.pathname);
    if (method !== "GET" && method !== "HEAD" && !writing) return refuse(405, "Read only.");
    let who = null;
    try { who = await signedIn(request, env); } catch (e) { return refuse(503, "The sign-in could not be checked."); }
    if (typeof who === "string") return refuse(403, "Sign in through Cloudflare Access. (" + who + ")");

    if (writing) return WRITERS[url.pathname](request, env, url);
    const path = url.pathname;
    const name = path === "/" ? "index.html" : decodeURIComponent(path.slice(1));
    if (!/^[\w.-]+(\/[\w.-]+)*$/.test(name) || name.indexOf("..") >= 0) return refuse(404, "Not found.");
    const object = await env.ADMIN.get(name);
    if (!object) return refuse(404, "Not found.");
    const type = TYPES[name.split(".").pop()] || "application/octet-stream";
    return new Response(request.method === "HEAD" ? null : object.body, { headers: { ...HEADERS, "Content-Type": type, "ETag": object.httpEtag } });
  },
};
