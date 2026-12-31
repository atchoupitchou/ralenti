"""Makes the private admin page (admin.ralenti.app) and sends it to its private R2 bucket. Runs every hour on our
own machine, never on GitHub: the repository is public, and so are its workflows' logs.

It only reads what already exists, with the read-only keys already on this machine, and keeps nothing personal:

- the roadmap, orchestre/FEUILLE-DE-ROUTE.md, as the orchestrator keeps it (what waits for the user, what is late);
- devices per day: the distinct addresses that asked for /feed.json that day, without ours and without robots.
  The addresses live in memory for the count and are never written, shown or kept: only the day's totals are;
- visits by day, country, page and referring site (Cloudflare Web Analytics, the cookieless script already there);
- APK downloads; Search Console's curve, countries and searches;
- the crawler's budgets: each run's length, failures, the feed's size (and the day's quota once the crawler writes it).

Cloudflare keeps the detailed requests 31 days: each day's totals are added to a private file that stays here.

Private files, outside the repository:
  ~/.config/ralenti/cloudflare-infra.token   read-only Cloudflare key (already there)
  ~/.config/ralenti/admin.json               {"own_prefixes": ["…"], "r2": {"account": "…", "key": "…", "secret": "…",
                                               "bucket": "ralenti-admin"}}: our own addresses' prefixes (the test
                                               TVs, the house), and the key that can only write to that one bucket
  ~/.local/share/ralenti/admin/days.json     the totals kept day after day (no address)

Usage: collect.py [--out DIR] [--no-upload] [--days N]
  --out DIR     also write data.json and index.html there (to look at them)
  --no-upload   make the page without sending it
  --days N      days of detailed requests to (re)count, default 3; 30 the first time
"""
import collections
import datetime as dt
import hashlib
import hmac
import json
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import reseaux  # noqa: E402  Threads' state and the X drafts, for the « Réseaux » view

HOME = pathlib.Path.home()
CFG = HOME / ".config/ralenti"
KEEP = HOME / ".local/share/ralenti/admin"
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROADMAP = [HOME / "git/youtube/.claude/worktrees/orchestre/orchestre/FEUILLE-DE-ROUTE.md",  # the orchestrator's own copy, to the minute
           HERE.parent.parent / "orchestre/FEUILLE-DE-ROUTE.md"]
# The words the agents use in front of the user, kept by the orchestrator (the user, 31 Dec 2026: « maintenir une copie
# accessible par les agents, afin que tous parlent le même argot. »); shown under « Lire », never on the public site.
GLOSSARY = [p.with_name("GLOSSAIRE.md") for p in ROADMAP]
REPO = "atchoupitchou/ralenti"
SITE = "ralenti.app"
ROBOT = re.compile(r"bot|crawl|spider|slurp|curl/|wget|python|go-http|headless|ralenti-feed-workflow|github|monitor|preview|scan|fetch/|axios|node", re.I)
# The thresholds the page compares with (perimetre/methodes/budget-des-ajouts.md; the user, 12 and 20 Dec 2026).
EXACT_FROM = "2026-12-12"
DOOR_FROM = "2026-12-20"  # the day admin.ralenti.app was created  # visits before that day are rounded figures: to show as such, or leave out
LIMITS = {"devices": 100, "quota": 6000, "run_seconds": 420, "feed_bytes": 2_000_000,
          # Cloudflare's free allowances (scope's study of 23 Dec 2026; the user the same day: « ce sont des états de
          # consommation qu'on doit suivre de près »). Past them R2 is billed; a Worker past its day is refused.
          "workers_day": 100_000, "r2_a_month": 1_000_000, "r2_b_month": 10_000_000, "r2_bytes": 10_000_000_000}
BILLING_DAY = 7  # the day of the month Cloudflare's billing period starts: read on the user's bill of 23 Dec 2026 (« Usage observed Dec 7 - Dec 23 », « this cycle »); SUPPOSED to start again each 7th; admin.json may say otherwise ("billing_day")
MARK, ALERT = .5, .8  # a mark at half an allowance, a word to the orchestrator at four fifths
# What R2 counts as a class A operation (writes and lists) and as class B (reads); deletions are free.
R2_A = {"ListBuckets", "PutBucket", "ListObjects", "PutObject", "CopyObject", "CompleteMultipartUpload", "CreateMultipartUpload",
        "LifecycleStorageTierTransition", "ListMultipartUploads", "UploadPart", "UploadPartCopy", "ListParts", "PutBucketEncryption",
        "PutBucketCors", "PutBucketLifecycleConfiguration"}
R2_FREE = {"DeleteObject", "DeleteObjects", "DeleteBucket", "AbortMultipartUpload"}


def note(*a):
    print(*a, file=sys.stderr)


# ---------- Cloudflare ----------

def cf_token() -> str:
    return (CFG / "cloudflare-infra.token").read_text().strip()


def cf_get(path: str) -> dict:
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/" + path, headers={"Authorization": "Bearer " + cf_token()})
    return json.load(urllib.request.urlopen(r, timeout=60))


def gql(query: str, **variables) -> dict:
    r = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=json.dumps({"query": query, "variables": variables}).encode(),
                               headers={"Authorization": "Bearer " + cf_token(), "Content-Type": "application/json"})
    out = json.load(urllib.request.urlopen(r, timeout=90))
    if out.get("errors"):
        raise RuntimeError("Cloudflare: " + "; ".join(e.get("message", "?") for e in out["errors"]))
    return out["data"]


def zone_and_account() -> tuple:
    z = cf_get("zones?name=" + SITE)["result"][0]
    return z["id"], z["account"]["id"]


def own(ip: str, prefixes: list) -> bool:
    # A whole IPv4 address is matched exactly (« 1.2.3.4 » must not set « 1.2.3.40 » aside); anything else is a prefix.
    return any(ip == p if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", p) else ip.startswith(p) for p in prefixes)


OURS = re.compile(r"^ralenti-[a-z]")  # ralenti-admin, ralenti-tournee, ralenti-research: our tools; the app says « Ralenti/1.2.3 »
DESKTOP = re.compile(r"Windows NT|Macintosh|X11; ")
TV = re.compile(r"tizen|web0s|webos|smart-?tv", re.I)


def checker(ua: str) -> bool:
    """A link checker or one of our own tools, not a person (scope's study, 23 Dec 2026: on 22 Dec a link to Ralenti
    went round and antivirus, mail and social robots read the feed and the APK: 87 « devices », 36 « downloads »).
    They give themselves away by a made-up name (« win10chrome117 »), or by a desktop browser years old (Chrome 70,
    Firefox 15, the first Edge). A TV keeps its old engine for life: televisions are never judged by their version."""
    if OURS.match(ua):
        return True
    if re.match(r"(Ralenti|okhttp|Dalvik)/", ua):
        return False
    if not ua.startswith("Mozilla/5.0 (") or "compatible;" in ua or "AppEngine" in ua:
        return True
    if DESKTOP.search(ua) and not TV.search(ua):
        chrome, firefox = re.search(r"Chrome/(\d+)", ua), re.search(r"Firefox/(\d+)", ua)
        return bool(chrome and int(chrome.group(1)) < 100 or firefox and int(firefox.group(1)) < 78)
    return False


def came_by(zone: str, day: dt.date, ips: set, extra: str) -> set:
    """Among these addresses, those that also opened a page of the site that day (the free plan gives no referrer, so
    this is how a person is told from a robot handed a bare link). Compared in memory, dropped with the function."""
    ips, out = sorted(ips), set()
    for i in range(0, len(ips), 200):
        d = gql("""query($zone:String!,$s:Time!,$e:Time!,$host:String!,$ips:[String!]){viewer{zones(filter:{zoneTag:$zone}){
          httpRequestsAdaptiveGroups(limit:10000,filter:{datetime_geq:$s,datetime_lt:$e,clientRequestHTTPHost:$host,requestSource:"eyeball",
            clientRequestHTTPMethodName:"GET",clientIP_in:$ips,%s}){count dimensions{clientIP}}}}}""" % extra,
                zone=zone, host=SITE, ips=ips[i:i + 200], s=day.isoformat() + "T00:00:00Z", e=(day + dt.timedelta(days=1)).isoformat() + "T00:00:00Z")
        out |= {x["dimensions"]["clientIP"] for x in d["viewer"]["zones"][0]["httpRequestsAdaptiveGroups"]}
    return out


def requests_of(zone: str, day: dt.date, host: str, extra: str) -> list:
    """The day's requests to a host, grouped; in two halves, under the 10,000 groups a question may return."""
    rows = []
    for h in (0, 12):
        s = dt.datetime(day.year, day.month, day.day, h)
        d = gql("""query($zone:String!,$s:Time!,$e:Time!,$host:String!){viewer{zones(filter:{zoneTag:$zone}){
          httpRequestsAdaptiveGroups(limit:10000,filter:{datetime_geq:$s,datetime_lt:$e,clientRequestHTTPHost:$host,requestSource:"eyeball",%s}){
            count dimensions{clientIP userAgent clientCountryName clientRequestPath}}}}}""" % extra,
                zone=zone, host=host, s=s.isoformat() + "Z", e=(s + dt.timedelta(hours=12)).isoformat() + "Z")
        part = d["viewer"]["zones"][0]["httpRequestsAdaptiveGroups"]
        if len(part) >= 10000:
            note("more than 10,000 groups on", day, host, ": the count is short")
        rows += part
    return rows


def devices(zone: str, day: dt.date, prefixes: list) -> dict:
    """Devices that read the feed that day. Addresses are compared in memory and dropped with this function."""
    seen, by_country, by_kind, requests = set(), collections.Counter(), collections.Counter(), 0
    rows = [r for r in requests_of(zone, day, SITE, 'clientRequestPath:"/feed.json",clientRequestHTTPMethodName:"GET",edgeResponseStatus_in:[200,304]')
            if r["dimensions"]["userAgent"] and not ROBOT.search(r["dimensions"]["userAgent"]) and not checker(r["dimensions"]["userAgent"])
            and not own(r["dimensions"]["clientIP"], prefixes)]
    # A browser reads the feed from /web or /tv: the feed read bare, with no app page opened that day, is a robot.
    browsers = {r["dimensions"]["clientIP"] for r in rows if r["dimensions"]["userAgent"].startswith("Mozilla/")}
    paged = came_by(zone, day, browsers, 'clientRequestPath_in:["/web/","/tv/","/web-test/","/tv-test/","/web/index.html","/tv/index.html"]') if browsers else set()
    for r in rows:
        k = r["dimensions"]
        ua = k["userAgent"] or ""
        if ua.startswith("Mozilla/") and k["clientIP"] not in paged:
            continue
        requests += r["count"]
        if k["clientIP"] not in seen:
            seen.add(k["clientIP"])
            by_country[k["clientCountryName"] or "?"] += 1
            by_kind["app" if "okhttp" in ua.lower() or "ralenti" in ua.lower() else "tv" if TV.search(ua) else "browser"] += 1
    return {"devices": len(seen), "feed_requests": requests, "device_countries": dict(by_country.most_common(12)), "device_kinds": dict(by_kind)}


def apk(zone: str, day: dt.date, prefixes: list) -> dict:
    """Downloads of the public APK that day: from a browser, and by the app updating itself."""
    out = collections.Counter()
    rows = []
    for r in requests_of(zone, day, "dl." + SITE, 'clientRequestHTTPMethodName:"GET",edgeResponseStatus_in:[200,206]'):
        k = r["dimensions"]
        p, ua = k["clientRequestPath"], k["userAgent"] or ""
        if not (p.startswith("/ralenti") and p.endswith(".apk")) or "-test" in p or ROBOT.search(ua) or checker(ua) or own(k["clientIP"], prefixes):
            continue
        rows.append(r)
    # A computer that fetches the APK without having opened one page of the site that day is a link checker (33 of
    # them within the hour on 22 Dec). A phone or a TV following a shared link still counts.
    desks = {r["dimensions"]["clientIP"] for r in rows if DESKTOP.search(r["dimensions"]["userAgent"] or "")}
    paged = came_by(zone, day, desks, 'clientRequestPath_notlike:"%.json"') if desks else set()
    for r in rows:
        k = r["dimensions"]
        ua = k["userAgent"] or ""
        if DESKTOP.search(ua) and k["clientIP"] not in paged:
            continue
        out["apk_app" if "okhttp" in ua.lower() else "apk_browser"] += r["count"]
    return {"apk_app": out["apk_app"], "apk_browser": out["apk_browser"]}


def door(zone: str, day: dt.date) -> dict:
    """Attempts on the admin's own address that day, counted and nothing else (the user, 20 Dec 2026: « oui pour le
    compte des tentatives »): sent back to the sign-in by Access (302: no session), and refused with a 403 (by the
    Worker, or by Access for an identity its policy does not allow). No address and no identity is asked for or kept;
    Access's own pages (/cdn-cgi/) are left out, a successful sign-in passing through them with a 302."""
    d = gql("""query($z:String!,$s:Time!,$e:Time!){viewer{zones(filter:{zoneTag:$z}){
      httpRequestsAdaptiveGroups(limit:100, filter:{datetime_geq:$s, datetime_lt:$e, clientRequestHTTPHost:"admin.ralenti.app",
        clientRequestPath_notlike:"/cdn-cgi/%"}){count dimensions{edgeResponseStatus}}}}}""",
            z=zone, s=day.isoformat() + "T00:00:00Z", e=(day + dt.timedelta(days=1)).isoformat() + "T00:00:00Z")
    by = {x["dimensions"]["edgeResponseStatus"]: x["count"] for x in d["viewer"]["zones"][0]["httpRequestsAdaptiveGroups"]}
    return {"door_login": by.get(302, 0), "door_refused": by.get(403, 0), "door_opened": by.get(200, 0) + by.get(304, 0)}


def page_kind(p: str) -> str:
    if p.startswith(("/web/", "/web-test/")):
        return "/web"
    if p.startswith(("/tv/", "/tv-test/")):
        return "/tv"
    if re.match(r"^/([a-z-]{2,5}/)?(match|equipe|team|equipo|equipa|time|squadra|takim)/", p):
        return "match and team pages"
    if "/vpn" in p:
        return "VPN pages"
    if re.match(r"^/([a-z]{2}(-[a-z]{2})?/)?$", p):
        return "home"
    return "other"


def visits(account: str, first: dt.date, last: dt.date) -> dict:
    """Web Analytics by day: page views, visits, and the visits by country, kind of page and referring site.
    One question per day: over a longer span Cloudflare answers from a sample, and a day's 28 visits come back
    as 30 or 70. Our own headless browsers (the evening round, the tests) are left out: Web Analytics gives no
    address to set them aside by, but it names the browser (scope, 23 Dec 2026: 190 of the 211 visits of 21 Dec)."""
    days = {}
    day = first
    while day <= last:
        end = day
        d = gql("""query($acct:String!,$s:Date!,$e:Date!){viewer{accounts(filter:{accountTag:$acct}){
          rumPageloadEventsAdaptiveGroups(limit:10000,filter:{date_geq:$s,date_leq:$e,userAgentBrowser_neq:"ChromeHeadless"}){count sum{visits}
            dimensions{date countryName refererHost requestPath}}}}}""", acct=account, s=day.isoformat(), e=end.isoformat())
        for x in d["viewer"]["accounts"][0]["rumPageloadEventsAdaptiveGroups"]:
            k, v = x["dimensions"], x["sum"]["visits"]
            t = days.setdefault(k["date"], {"pageviews": 0, "visits": 0, "countries": collections.Counter(), "pages": collections.Counter(), "referrers": collections.Counter(), "social": {}})
            t["pageviews"] += x["count"]
            t["visits"] += v
            if v:
                t["countries"][k["countryName"] or "?"] += v
                t["pages"][page_kind(k["requestPath"] or "/")] += v
                ref = (k["refererHost"] or "").lower()
                t["referrers"]["(direct)" if not ref or ref.endswith(SITE) else ref] += v
                net = reseaux.network(ref)  # what a network brings, page by page: the « Réseaux » view
                if net:
                    by = t["social"].setdefault(net, {})
                    by[k["requestPath"] or "/"] = by.get(k["requestPath"] or "/", 0) + v
        day = end + dt.timedelta(days=1)
    for t in days.values():
        for name in ("countries", "pages", "referrers"):
            t[name] = dict(t[name].most_common(15))
    return days


# ---------- What Cloudflare counts against its free allowances ----------

def period(today: dt.date, day: int) -> tuple:
    """(first day, last day) of the billing period today falls in."""
    first = today.replace(day=day) if today.day >= day else (today.replace(day=1) - dt.timedelta(days=1)).replace(day=day)
    nxt = (first.replace(day=28) + dt.timedelta(days=4)).replace(day=day)
    return first, nxt - dt.timedelta(days=1)


def usage(account: str, today: dt.date, billing_day: int = BILLING_DAY) -> dict:
    """Workers requests by day and script (9 days), R2 operations of the billing period by class, R2 storage by bucket.
    Counting from the 1st would show 0 % on 1 January while six billed days remain (scope, 23 Dec 2026)."""
    acct = lambda q, **v: gql(q, a=account, **v)["viewer"]["accounts"][0]
    w = acct("""query($a:String!,$s:Date!,$e:Date!){viewer{accounts(filter:{accountTag:$a}){
      workersInvocationsAdaptive(limit:5000,filter:{date_geq:$s,date_leq:$e}){sum{requests} dimensions{date scriptName}}}}}""",
             s=(today - dt.timedelta(days=8)).isoformat(), e=today.isoformat())["workersInvocationsAdaptive"]
    workers = {}
    for x in w:
        workers.setdefault(x["dimensions"]["date"], {})[x["dimensions"]["scriptName"]] = x["sum"]["requests"]
    first, last = period(today, billing_day)
    ops = acct("""query($a:String!,$s:Time!,$e:Time!){viewer{accounts(filter:{accountTag:$a}){
      r2OperationsAdaptiveGroups(limit:10000,filter:{datetime_geq:$s,datetime_lt:$e}){sum{requests} dimensions{date actionType bucketName}}}}}""",
               s=first.isoformat() + "T00:00:00Z", e=(today + dt.timedelta(days=1)).isoformat() + "T00:00:00Z")["r2OperationsAdaptiveGroups"]
    a_days, b_days, a_buckets = collections.Counter(), collections.Counter(), collections.Counter()
    for x in ops:
        k, c = x["dimensions"], x["sum"]["requests"]
        if k["actionType"] in R2_FREE:
            continue
        if k["actionType"] in R2_A:
            a_days[k["date"]] += c
            a_buckets[k["bucketName"] or "(compte)"] += c
        else:
            b_days[k["date"]] += c
    st = acct("""query($a:String!,$s:Time!,$e:Time!){viewer{accounts(filter:{accountTag:$a}){
      r2StorageAdaptiveGroups(limit:100,filter:{datetime_geq:$s,datetime_lt:$e}){max{payloadSize metadataSize objectCount} dimensions{bucketName}}}}}""",
              s=(today - dt.timedelta(days=1)).isoformat() + "T00:00:00Z", e=(today + dt.timedelta(days=1)).isoformat() + "T00:00:00Z")["r2StorageAdaptiveGroups"]
    storage = {x["dimensions"]["bucketName"]: {"bytes": x["max"]["payloadSize"] + x["max"]["metadataSize"], "objects": x["max"]["objectCount"]} for x in st}
    return {"workers": workers, "period": [first.isoformat(), last.isoformat()], "r2_a_days": dict(a_days), "r2_b_days": dict(b_days),
            "r2_a_buckets": dict(a_buckets), "storage": storage}


def shares(data: dict, today: dt.date) -> dict:
    """Each allowance's share used, for the page and for the alert: {name: (measured, limit, share, period)}."""
    u, lim, out = data.get("usage") or {}, data["limits"], {}
    if u:
        t = sum((u["workers"].get(today.isoformat()) or {}).values())
        out["Requêtes des Workers, aujourd’hui"] = (t, lim["workers_day"], t / lim["workers_day"], today.isoformat())
        for name, key, days in (("Opérations R2 de classe A, cette période", "r2_a_month", u["r2_a_days"]), ("Opérations R2 de classe B, cette période", "r2_b_month", u["r2_b_days"])):
            v = sum(days.values())
            out[name] = (v, lim[key], v / lim[key], u["period"][0])
        b = sum(x["bytes"] for x in u["storage"].values())
        out["Stockage R2"] = (b, lim["r2_bytes"], b / lim["r2_bytes"], u["period"][0])
    q = ((data.get("crawler") or {}).get("quota_today") or {}).get("units")
    if q is not None:
        out["Quota YouTube du jour"] = (q, lim["quota"], q / lim["quota"], today.isoformat())
    return out


def alert(data: dict, today: dt.date):
    """One message to the orchestrator the first time an allowance passes four fifths, per allowance and per period
    (scope, 23 Dec 2026: « une alerte à 80 % qui va à l'orchestrateur »). What was said is kept in alerts.json."""
    kept = KEEP / "alerts.json"
    said = json.loads(kept.read_text()) if kept.exists() else {}
    new = []
    for name, (v, limit, share, period) in shares(data, today).items():
        level = "dépassée" if share > 1 else "à 80 %" if share >= ALERT else None
        if level and said.get(name) != [period, level]:
            new.append((name, v, limit, share, level))
            said[name] = [period, level]
    if not new:
        return
    text = "admin (collecteur de web (t17)) → orchestre : consommation Cloudflare / YouTube, limite gratuite " + " ; ".join(
        "%s : %s sur %s (%d %%), %s" % (name, f"{int(v):,}".replace(",", " "), f"{int(limit):,}".replace(",", " "), round(100 * share), level)
        for name, v, limit, share, level in new) + ". Détail : section « Consommation » de l'admin. Un seul message par limite et par période."
    if "--no-upload" in sys.argv:  # a trial: say what would go, send nothing, remember nothing
        note("would tell the orchestrator:", text)
        return
    try:
        sys.path.insert(0, str(HOME / ".local/share/ralenti/carnet/bin"))
        import carnet
        to = carnet.orchestrator()
        if to and subprocess.run([str(carnet.HC), "send", to, text], capture_output=True, timeout=60).returncode == 0:
            kept.write_text(json.dumps(said, ensure_ascii=False))
        else:
            note("alert not sent (no orchestrator terminal): kept for the next run")
    except Exception as e:  # the page must still be made
        note("alert failed:", type(e).__name__, str(e)[:120])


# ---------- Search Console ----------

def search_console(today: dt.date) -> dict:
    sys.path.insert(0, str(HOME / ".local/share/ralenti"))
    import search_console as sc  # the read-only token of 12 Dec 2026
    tok = sc.access()

    def q(body: dict) -> list:
        r = urllib.request.Request("https://www.googleapis.com/webmasters/v3/sites/sc-domain%3A" + SITE + "/searchAnalytics/query",
                                   data=json.dumps(body).encode(), headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(r, timeout=60)).get("rows", [])
    span = {"startDate": (today - dt.timedelta(days=28)).isoformat(), "endDate": today.isoformat()}
    week = {"startDate": (today - dt.timedelta(days=9)).isoformat(), "endDate": today.isoformat()}  # the last full days it has
    row = lambda r: {"key": r["keys"][0], "impressions": r["impressions"], "clicks": r["clicks"], "position": round(r["position"], 1)}
    return {"days": [row(r) for r in q({**span, "dimensions": ["date"]})],
            "queries": [row(r) for r in q({**week, "dimensions": ["query"], "rowLimit": 15})],
            "countries": [row(r) for r in q({**week, "dimensions": ["country"], "rowLimit": 10})],
            "pages": [row(r) for r in q({**week, "dimensions": ["page"], "rowLimit": 10})]}


# ---------- The crawler's budgets ----------

def github(path: str):
    r = urllib.request.Request("https://api.github.com/repos/" + REPO + "/" + path, headers={"Accept": "application/vnd.github+json", "User-Agent": "ralenti-admin"})
    return json.load(urllib.request.urlopen(r, timeout=60))


def crawler() -> dict:
    """The feed workflow's last runs (the repository is public: no key), and the feed's size."""
    flows = github("actions/workflows")["workflows"]
    feed = next((w for w in flows if "feed" in (w["path"] + w["name"]).lower()), None)
    runs = []
    if feed:
        for r in github("actions/workflows/%s/runs?per_page=100" % feed["id"])["workflow_runs"]:
            if r["status"] != "completed":
                continue
            start, end = (dt.datetime.fromisoformat(r[k].replace("Z", "+00:00")) for k in ("run_started_at", "updated_at"))
            runs.append({"at": r["run_started_at"], "seconds": int((end - start).total_seconds()), "ok": r["conclusion"] == "success", "event": r["event"]})
    body = urllib.request.urlopen(urllib.request.Request("https://%s/feed.json" % SITE, headers={"User-Agent": "ralenti-admin"}), timeout=60).read()
    out = {"runs": runs, "feed_bytes": len(body)}
    try:
        f = json.loads(body)
        out["feed_generated"] = f.get("generated")
        out["matches"], out["leagues"] = len(f.get("matches", [])), len(f.get("leagues", []))
    except ValueError:
        pass
    # The crawler's own count (android, 20 Dec 2026): runs.json on the state branch, rewritten at each run that
    # succeeds, its history inside. Units per Pacific day (the robot's key only, not the studies' key); a run that
    # fails writes nothing there, so failures and whole lengths come from GitHub above; the first day is partial.
    try:
        raw = urllib.request.urlopen(urllib.request.Request("https://raw.githubusercontent.com/%s/state/runs.json" % REPO,
                                                            headers={"User-Agent": "ralenti-admin"}), timeout=60).read()
        r = json.loads(raw)
        out["quota_today"], out["quota"] = r.get("today"), r.get("quota")
        # Pages sent to the store by day (one page sent is one R2 write), and how many of them in runs that rewrote
        # every page: what the ordinary pace of writes is, without those (android and scope, 23 Dec 2026).
        sent = {}
        for x in r.get("runs", []):
            d = sent.setdefault((x.get("t") or "")[:10], {"sent": 0, "full": 0})
            d["sent"] += x.get("pages_sent") or 0
            d["full"] += (x.get("pages_sent") or 0) if x.get("pages_full") else 0
        out["pages_days"] = sent
        out["crawls"] = [{k: x.get(k) for k in ("t", "day", "units", "by", "seconds", "feed_bytes", "ok", "pages_full")} for x in r.get("runs", [])[-200:]]
        # A run that rebuilds every match page is long, and that is expected: the crawler says so itself (pages_full),
        # its record falling inside the workflow run. Without that word the page falls back on the length alone.
        for run in runs:
            end = (dt.datetime.fromisoformat(run["at"].replace("Z", "+00:00")) + dt.timedelta(seconds=run["seconds"] + 60)).strftime("%Y-%m-%dT%H:%M:%SZ")
            mine = [x for x in out["crawls"] if x.get("t") and run["at"] <= x["t"] <= end and x.get("pages_full") is not None]
            if mine:
                run["pages_full"] = bool(mine[-1]["pages_full"])
    except (urllib.error.URLError, ValueError) as e:
        out["quota_error"] = str(e)[:120]
    return out


# ---------- The index of matches ----------

GHOSTS = [HOME / "git/youtube/.claude/worktrees/perimetre/perimetre/etudes/fantomes.json",  # scope's own copy
          HERE.parent.parent / "perimetre/etudes/fantomes.json"]


def index() -> dict:
    """How each video finds its match, a league at a time (the user, 20 Dec 2026: « oui, page index »): the way and the
    videos set aside from the crawler's index.json (state branch), matches and videos counted in the feed, ghost matches
    from scope's survey (a league absent from it was not surveyed: None, never 0)."""
    get = lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ralenti-admin"}), timeout=60).read())
    idx = get("https://raw.githubusercontent.com/%s/state/index.json" % REPO)
    feed = get("https://%s/feed.json" % SITE)
    names = {"ao": "Open d’Australie"}  # not in the feed before its first match
    names.update({x["key"]: x["name"] for x in feed.get("leagues", [])})
    count = {}
    for m in feed.get("matches", []):
        c = count.setdefault(m.get("league"), [0, 0])
        c[0] += 1
        c[1] += len(m.get("videos") or [])
    ghosts, ghosts_date = {}, None
    path = next((p for p in GHOSTS if p.exists()), None)
    if path:
        g = json.loads(path.read_text())
        ghosts, ghosts_date = g.get("ligues") or {}, g.get("date")
    leagues = {}
    for key, x in (idx.get("leagues") or {}).items():
        g = ghosts.get(key)
        leagues[key] = {"name": names.get(key, key), "mode": x.get("mode"), "rejected_7d": x.get("rejected_7d") or 0,
                        # still set aside today; the 7 days' count stands in while the crawler does not give it
                        "rejected": x["rejected_now"] if x.get("rejected_now") is not None else (x.get("rejected_7d") or 0),
                        "matches": count.get(key, [0, 0])[0], "videos": count.get(key, [0, 0])[1],
                        "ghosts": g.get("surs") if g else None, "maybe": g.get("a_verifier") if g else None}
    # The table keeps every video set aside one day; "still" marks those that are so today, "current" counts them
    # (android, 20 Dec 2026). Absent while the crawler does not say: the page then shows the whole list.
    rejects = [{"league": names.get(r.get("league"), r.get("league")), "title": (r.get("title") or "")[:160], "seen": r.get("seen"),
                **({"still": bool(r["still"])} if "still" in r else {})} for k, r in enumerate(idx.get("rejects") or []) if k < 400 or r.get("still")]  # every video still set aside, however old
    # A club written in two games of one cup round (two clubs filed under one), and what the sources of a league's
    # calendar disagree on (android, 21 Dec 2026; the user: « l'index des matchs doit être construit sur un croisement
    # de sources »). None while the crawler does not give the key: the page then says nothing of it.
    clubs = {x["key"]: {t[0]: t[1] for t in x.get("teams") or [] if len(t) > 1} for x in feed.get("leagues", [])}

    def game(league, d) -> str:
        """« RCL – LOSC » with the feed's club names (UX); the crawler's keys stay where the feed has no name, and a
        « club » difference already carries the names its source wrote."""
        g = str(d.get("game") or "")
        if d.get("kind") != "club":
            g = " – ".join(clubs.get(league, {}).get(k, k) for k in g.split(" – "))
        return g[:120]
    doubles = None if "cup_doubles" not in idx else [
        {"cup": names.get(x.get("cup"), x.get("cup")), "round": x.get("round"), "club": (x.get("club") or "").split(":")[-1],
         "written": [str(w) for w in x.get("written") or []]} for x in idx["cup_doubles"] or []]
    cross = None if "cross" not in idx else [
        {"name": names.get(k, k), "sources": x.get("sources") or [], "read": "games" in x,  # false: its second source is not read yet
         "games": x.get("games") or 0, "confirmed": x.get("confirmed") or 0,
         "single": x.get("single") or 0, "n": len(x.get("differences") or []),
         "differences": [{"kind": d.get("kind"), "game": game(k, d), "kickoff": d.get("kickoff"),
                          "says": {str(s): (v if v is None or isinstance(v, (int, float)) else str(v)[:60]) for s, v in (d.get("says") or {}).items()}}
                         for d in (x.get("differences") or [])[:100]]}
        for k, x in (idx["cross"] or {}).items()]
    return {"generated": idx.get("generated"), "leagues": leagues, "rejects": rejects, "rejects_total": idx.get("rejects_total"), "current": idx.get("current"),
            "ghosts_date": ghosts_date, "cup_doubles": doubles, "cross": cross}


# ---------- The roadmap ----------

# Scope's periodic studies (the user, 23 Dec 2026: « j'aimerais que périmètre mette à jour l'admin avec les études que
# je lui demande périodiquement […] tous les 2 jours »). Scope leaves three Markdown files here, outside the repository:
# the admin's data never passes through it. Four header lines (titre, maj, resume, change), an empty line, the text.
STUDIES_DIR = HOME / ".local/share/ralenti/etudes"
STUDIES = [("cout-humain", "Coût humain hypothétique du projet"), ("cout-tokens", "Coût en tokens"),
           ("chances-reussite", "Chances de réussite (jalon audience)")]


def studies() -> list:
    out = []
    for key, title in STUDIES:
        f = STUDIES_DIR / (key + ".md")
        if not f.exists():
            out.append({"key": key, "title": title, "missing": True})
            continue
        head, _, body = f.read_text(encoding="utf-8", errors="replace")[:300_000].replace("\r\n", "\n").partition("\n\n")
        got = {"key": key, "title": title, "body": body.strip(),
               "file_day": dt.datetime.fromtimestamp(f.stat().st_mtime).date().isoformat()}
        for line in head.split("\n"):
            k, sep, v = line.partition(":")
            if sep and k.strip().lower() in ("titre", "maj", "resume", "change"):
                got[{"titre": "title", "maj": "maj", "resume": "summary", "change": "change"}[k.strip().lower()]] = v.strip()[:400]
            elif line.strip():  # not a header: the file has none, all of it is the text
                got["body"] = (head + "\n\n" + body).strip()
                break
        out.append(got)
    return out


def cells(line: str) -> list:
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def roadmap(today: dt.date) -> dict:
    """The orchestrator's file, section by section: each table's columns and rows, and what is late (a row whose
    « Échéance » is a date before today, in « En cours » or « Prévu »)."""
    path = next((p for p in ROADMAP if p.exists()), None)
    if not path:
        return {"error": "FEUILLE-DE-ROUTE.md not found"}
    sections, cur, intro = [], None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            cur = {"title": line[3:].strip(), "columns": [], "rows": [], "text": []}
            sections.append(cur)
        elif cur is None:
            intro.append(line)
        elif line.startswith("|"):
            c = cells(line)
            if not cur["columns"]:
                cur["columns"] = c
            elif not all(re.fullmatch(r":?-+:?", x) for x in c):
                cur["rows"].append(c + [""] * (len(cur["columns"]) - len(c)))
        elif line.strip():
            cur["text"].append(line)
    late = []
    for s in sections:
        if "Échéance" not in s["columns"] or s["title"].startswith("Fait"):
            continue
        i = s["columns"].index("Échéance")
        for r in s["rows"]:
            m = re.search(r"\d{4}-\d{2}-\d{2}", r[i] if i < len(r) else "")
            if m and m.group(0) < today.isoformat():
                late.append({"section": s["title"], "due": m.group(0), "row": dict(zip(s["columns"], r))})
    for s in sections:
        if s["title"].startswith("Fait"):
            s["more"], s["rows"] = max(0, len(s["rows"]) - 40), s["rows"][:40]  # the latest forty; the file has the rest
    return {"updated": dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).isoformat(timespec="seconds"),
            "intro": [l for l in intro if l.strip() and not l.startswith("# ")], "sections": sections, "late": sorted(late, key=lambda x: x["due"])}


# ---------- The page ----------

def page(data: dict) -> str:
    """The page, whole: UX's layout (page.py), filled here; nothing is fetched by the reader's browser."""
    import page as layout
    return layout.render(data)


# ---------- R2 (the S3 way, signed here: no tool to install) ----------

def put(r2: dict, name: str, body: bytes, ctype: str):
    host = "%s.r2.cloudflarestorage.com" % r2["account"]
    now = dt.datetime.now(dt.timezone.utc)
    amz, day = now.strftime("%Y%m%dT%H%M%SZ"), now.strftime("%Y%m%d")
    sha = hashlib.sha256(body).hexdigest()
    path = "/" + r2["bucket"] + "/" + urllib.parse.quote(name)
    headers = {"content-type": ctype, "host": host, "x-amz-content-sha256": sha, "x-amz-date": amz}
    signed = ";".join(sorted(headers))
    canon = "\n".join(["PUT", path, "", "".join("%s:%s\n" % (k, headers[k]) for k in sorted(headers)), signed, sha])
    scope = "%s/auto/s3/aws4_request" % day
    to_sign = "\n".join(["AWS4-HMAC-SHA256", amz, scope, hashlib.sha256(canon.encode()).hexdigest()])
    key = ("AWS4" + r2["secret"]).encode()
    for part in (day, "auto", "s3", "aws4_request"):
        key = hmac.new(key, part.encode(), hashlib.sha256).digest()
    sig = hmac.new(key, to_sign.encode(), hashlib.sha256).hexdigest()
    headers["authorization"] = "AWS4-HMAC-SHA256 Credential=%s/%s, SignedHeaders=%s, Signature=%s" % (r2["key"], scope, signed, sig)
    del headers["host"]
    urllib.request.urlopen(urllib.request.Request("https://" + host + path, data=body, method="PUT", headers=headers), timeout=120)


def glossary() -> dict:
    """The glossary's table, row by row (« Mot | Ce qu'il désigne | Dit par », read by header name), and the file's hour."""
    path = next((p for p in GLOSSARY if p.exists()), None)
    if not path:
        return {"error": "GLOSSAIRE.md not found"}
    head, rows = None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.lstrip().startswith("|"):
            continue
        c = cells(line)
        if all(re.fullmatch(r":?-{2,}:?", x) for x in c):
            continue
        if head is None:
            head = [x.lower() for x in c]
            continue
        row = dict(zip(head, c))
        word = row.get("mot") or c[0]
        if word:
            rows.append([word, row.get("ce qu'il désigne") or (c[1] if len(c) > 1 else ""), row.get("dit par") or ""])
    return {"updated": dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).isoformat(timespec="seconds"), "rows": rows}


# ---------- The roadmap, as soon as it changes ----------

def attempt_quiet(fn):
    """A reading that may fail without stopping the pass: its result, or None."""
    try:
        return fn()
    except Exception:  # a file half written: the next pass reads it
        return None


def refresh_roadmap() -> bool:
    """The page again with the last measures kept and the roadmap as it is now, when the orchestrator's file changed
    since the page was made (the user, 24 Dec 2026: « j'aimerais que l'admin soit mis à jour de manière plus réactive »).
    Called every five minutes by passe.py: no measure is asked again, one page is written per change at most. True when
    a page was sent."""
    last = KEEP / "last.json"
    path = next((p for p in ROADMAP if p.exists()), None)
    cfg = json.loads((CFG / "admin.json").read_text()) if (CFG / "admin.json").exists() else {}
    if not (path and last.exists() and cfg.get("r2", {}).get("account")):
        return False
    data = json.loads(last.read_text())
    at = dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).isoformat(timespec="seconds")
    tmp, touched, changed = last.with_suffix(".tmp"), False, []
    if (data.get("roadmap") or {}).get("updated") != at:
        was, data["roadmap"] = data.get("roadmap") or {}, roadmap(dt.datetime.now(dt.timezone.utc).date())
        touched = True  # the file was touched; changed or not (a merge), its hour is kept
        if not all(was.get(k) == data["roadmap"].get(k) for k in ("intro", "sections", "late")):
            changed.append("roadmap changed at " + at)
    # The X drafts and what the user did with them (the « Réseaux » view): this machine's own files, read at each pass.
    x = reseaux.x_drafts()
    if x != (data.get("social") or {}).get("x"):
        data.setdefault("social", {})["x"] = x
        changed.append("X drafts changed")
    gl = attempt_quiet(glossary)
    if gl and "rows" in gl and gl != data.get("glossary"):
        if gl["rows"] != (data.get("glossary") or {}).get("rows"):
            changed.append("glossary changed")
        data["glossary"], touched = gl, True
    if not changed:
        if touched:
            tmp.write_text(json.dumps(data, ensure_ascii=False))
            tmp.chmod(0o600)
            tmp.replace(last)
        return False
    html = page(data)
    r2 = dict(cfg["r2"])
    r2.setdefault("bucket", "ralenti-admin")
    put(r2, "index.html", html.encode(), "text/html; charset=utf-8")
    tmp.write_text(json.dumps(data, ensure_ascii=False))
    tmp.chmod(0o600)
    tmp.replace(last)
    note(" and ".join(changed), ": page sent,", len(html), "bytes")
    return True


# ---------- Main ----------

def main(argv: list):
    out = pathlib.Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
    cfg = json.loads((CFG / "admin.json").read_text()) if (CFG / "admin.json").exists() else {}
    prefixes = cfg.get("own_prefixes", [])
    if not prefixes:
        note("admin.json names no address of ours (own_prefixes): our own devices are counted")
    KEEP.mkdir(parents=True, exist_ok=True)
    kept = KEEP / "days.json"
    days = json.loads(kept.read_text()) if kept.exists() else {}
    today = dt.datetime.now(dt.timezone.utc).date()
    span = int(argv[argv.index("--days") + 1]) if "--days" in argv else (3 if days else 30)
    errors = {}

    def attempt(name: str, fn):
        try:
            return fn()
        except Exception as e:  # one source down must not blank the page: it says which, and keeps the rest
            errors[name] = "%s: %s" % (type(e).__name__, str(e)[:200])
            note(name, "failed:", errors[name])
            return None

    ids = attempt("cloudflare", zone_and_account)
    if ids:
        zone, account = ids
        for i in range(span):
            day = today - dt.timedelta(days=i)
            got = attempt("devices " + day.isoformat(), lambda: {**devices(zone, day, prefixes), **apk(zone, day, prefixes)})
            if got and (got["devices"] or got["feed_requests"] or day.isoformat() in days):  # no row for a day before the data
                days.setdefault(day.isoformat(), {}).update(got)
            if day.isoformat() >= DOOR_FROM and day.isoformat() in days:
                days[day.isoformat()].update(attempt("door " + day.isoformat(), lambda: door(zone, day)) or {})
        first = today - dt.timedelta(days=min(92, max(span, 3)))
        fresh = (today - dt.timedelta(days=7)).isoformat()
        for d, t in (attempt("visits", lambda: visits(account, first, today)) or {}).items():
            if d >= fresh or "visits" not in days.get(d, {}):  # older: Cloudflare only has a sample left, the count made in time stays
                days.setdefault(d, {}).update(t)
            elif "social" not in days[d]:  # a day counted before the « Réseaux » view: what is left of it, better than nothing
                days[d]["social"] = t["social"]
        if today.isoformat() in days:
            days[today.isoformat()]["partial"] = True  # the day is not over
        for d in days:
            if d != today.isoformat():
                days[d].pop("partial", None)
    for d in days:
        if d < EXACT_FROM and "visits" in days[d]:
            days[d]["visits_rounded"] = True  # asked too late: Cloudflare only had a sample left (scope, 20 Dec 2026)
    tmp = kept.with_suffix(".tmp")
    tmp.write_text(json.dumps(days, ensure_ascii=False, sort_keys=True))
    tmp.replace(kept)

    data = {"made": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "limits": LIMITS,
            "days": {d: days[d] for d in sorted(days)[-180:]},
            "search": attempt("search console", lambda: search_console(today)),
            "crawler": attempt("crawler", crawler),
            "roadmap": attempt("roadmap", lambda: roadmap(today)),
            "index": attempt("index", index),
            "studies": attempt("studies", studies),
            "glossary": attempt("glossary", glossary),
            "social": {"threads": attempt("threads", reseaux.threads), "x": attempt("x drafts", reseaux.x_drafts)},
            "usage": attempt("usage", lambda: usage(ids[1], today, int(cfg.get("billing_day", BILLING_DAY)))) if ids else None,
            "errors": errors}
    attempt("alert", lambda: alert(data, today))
    html = page(data)
    if out:
        out.mkdir(parents=True, exist_ok=True)
        (out / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
        (out / "index.html").write_text(html)
    if "--no-upload" in argv:
        return
    if not cfg.get("r2"):
        note("admin.json has no r2 key yet: nothing sent")
        return
    r2 = dict(cfg["r2"])
    r2.setdefault("bucket", "ralenti-admin")
    if not r2.get("account"):  # the account is the zone's own: no need to copy it by hand
        r2["account"] = zone_and_account()[1]
    put(r2, "index.html", html.encode(), "text/html; charset=utf-8")
    tmp = (KEEP / "last.json").with_suffix(".tmp")  # what the page was made of, for refresh_roadmap(); never leaves the machine
    tmp.write_text(json.dumps(data, ensure_ascii=False))
    tmp.chmod(0o600)
    tmp.replace(KEEP / "last.json")
    note("sent", len(html), "bytes;", len(errors), "source(s) down")


if __name__ == "__main__":
    main(sys.argv[1:])
