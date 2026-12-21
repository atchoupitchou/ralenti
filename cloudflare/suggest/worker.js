// Translation suggestions sent from the site's pages, kept for scope's Monday sort.
//
// POST https://api.ralenti.app/suggest (JSON or form), from the pages of ralenti.app (CORS): page, lang, current (optional),
// proposal, v (site build date), token (Turnstile),
// website (a field only robots fill). Checks: Turnstile, the trap, 500 characters at most, no links, a page on
// ralenti.app, 5 sends an hour from one address (counted in memory, the address never written down).
// Stored: page, lang, current, text, date, site version. No address, no country, no cookie; deleted after a year.
// GET /suggest/export (Authorization: Bearer <EXPORT_KEY>) gives them all, newest first; ?since=<ms> the newer.
import { DurableObject } from "cloudflare:workers";

const MAX = 500;
const PER_HOUR = 5;
const YEAR = 365 * 86400 * 1000;
const LANGS = new Set(["fr", "en", "es", "pt", "pt-BR", "de", "it", "nl", "tr", "ja", "th", "vi", "el", "ar", "ko"]);
const LINK = /https?:|www\.|\.(com|net|org|ru|xyz|io)\b/i;

const CORS = { "access-control-allow-origin": "https://ralenti.app", "access-control-allow-methods": "POST",
  "access-control-allow-headers": "content-type", "access-control-max-age": "86400", "vary": "origin" };
const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...CORS } });

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const box = env.BOX.get(env.BOX.idFromName("all"));
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
    if (url.pathname === "/suggest/export") {
      const auth = request.headers.get("authorization") || "";
      if (!env.EXPORT_KEY || auth !== `Bearer ${env.EXPORT_KEY}`) return json({ error: "forbidden" }, 403);
      // DELETE ?at=<ms>,<ms>: the rows sorted out on Monday, or test sends; the same key as the export.
      if (request.method === "DELETE") {
        const ats = (url.searchParams.get("at") || "").split(",").map(Number).filter((n) => n > 0);
        return json({ deleted: await box.remove(ats) });
      }
      return json(await box.export(Number(url.searchParams.get("since")) || 0));
    }
    if (url.pathname !== "/suggest") return json({ error: "not found" }, 404);
    if (request.method !== "POST") return json({ error: "POST only" }, 405);

    let f;
    try {
      f = (request.headers.get("content-type") || "").includes("json")
        ? await request.json() : Object.fromEntries(await request.formData());
    } catch { return json({ error: "bad request" }, 400); }
    const s = (k) => (typeof f[k] === "string" ? f[k].trim() : "");
    const page = s("page"), current = s("current"), text = s("proposal") || s("text");
    const lang = s("lang").replace(/^pt-br$/i, "pt-BR");
    if (s("website")) return json({ ok: true });  // the trap: a robot hears nothing different
    if (!text || text.length > MAX || current.length > MAX) return json({ error: "length" }, 400);
    if (LINK.test(text) || LINK.test(current)) return json({ error: "links" }, 400);
    if (!/^https:\/\/ralenti\.app\//.test(page) || page.length > 300) return json({ error: "page" }, 400);
    if (!LANGS.has(lang)) return json({ error: "lang" }, 400);

    const ip = request.headers.get("cf-connecting-ip") || "";
    const check = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST", body: new URLSearchParams({ secret: env.TURNSTILE_SECRET || "", response: s("token"), remoteip: ip }) });
    if (!(await check.json()).success) return json({ error: "turnstile" }, 403);

    const ok = await box.add(ip, { page, lang, current, text, v: s("v").slice(0, 40) });
    return ok ? json({ ok: true }) : json({ error: "too many" }, 429);
  },
};

export class Suggestions extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS s (at INTEGER, page TEXT, lang TEXT, current TEXT, text TEXT, v TEXT)`);
    this.seen = new Map();  // address -> times of its sends this hour; memory only, never stored
  }

  async add(ip, x) {
    const now = Date.now();
    const times = (this.seen.get(ip) || []).filter((t) => now - t < 3600e3);
    if (times.length >= PER_HOUR) return false;
    times.push(now);
    this.seen.set(ip, times);
    if (this.seen.size > 5000) for (const [k, v] of this.seen) if (now - v[v.length - 1] > 3600e3) this.seen.delete(k);
    this.sql.exec("INSERT INTO s VALUES (?, ?, ?, ?, ?, ?)", now, x.page, x.lang, x.current, x.text, x.v);
    this.sql.exec("DELETE FROM s WHERE at < ?", now - YEAR);  // kept a year
    return true;
  }

  async remove(ats) {
    let n = 0;
    for (const at of ats) n += this.sql.exec("DELETE FROM s WHERE at = ?", at).rowsWritten;
    return n;
  }

  async export(since) {
    return this.sql.exec("SELECT at, page, lang, current, text, v FROM s WHERE at > ? ORDER BY at DESC", since)
      .toArray().map((r) => ({ ...r, date: new Date(r.at).toISOString() }));
  }
}
