// geo.ralenti.app: the visitor's country, for the web version (ralenti.app/tv). A browser can't
// ask YouTube where it places us, as the Android app does; Cloudflare's guess is the next best.
// Answers {"country": "FR", "vpn": false} (country null when unknown). Nothing is logged or kept.
// "vpn": the connection comes from a hosting or VPN company rather than a home or mobile
// operator, which is where VPN exits live. A hint, not a proof: the web app weighs it with the
// device's time zone. iCloud Private Relay (Cloudflare, Akamai, Fastly) keeps the country: not counted.

// Network operators (Cloudflare's asOrganization) that VPN exits run on.
const VPN_NETWORKS = new RegExp([
  "m247", "datacamp", "cdn77", "clouvider", "packethub", "tzulo", "leaseweb", "ovh", "hetzner",
  "digitalocean", "linode", "vultr", "choopa", "constant company", "contabo", "hostinger",
  "zenlayer", "gthost", "hostroyale", "xtom", "31173", "proton", "nordvpn", "tefincom", "surfshark",
  "expressvpn", "kape", "private internet access", "mullvad", "ipxo", "performive", "quadranet",
  "psychz", "sharktech", "hivelocity", "colocrossing", "server", "hosting", "data cent", "datacent",
  "amazon", "google cloud", "microsoft", "oracle", "alibaba", "tencent", "scaleway", "online s.a.s",
].join("|"), "i");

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
    const org = request.cf && request.cf.asOrganization;
    const vpn = typeof org === "string" && org ? VPN_NETWORKS.test(org) : null;
    return new Response(JSON.stringify({ country, vpn }), { headers });
  },
};
