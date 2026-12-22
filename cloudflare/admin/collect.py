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
import sys
import urllib.error
import urllib.parse
import urllib.request

HOME = pathlib.Path.home()
CFG = HOME / ".config/ralenti"
KEEP = HOME / ".local/share/ralenti/admin"
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROADMAP = [HOME / "git/youtube/.claude/worktrees/orchestre/orchestre/FEUILLE-DE-ROUTE.md",  # the orchestrator's own copy, to the minute
           HERE.parent.parent / "orchestre/FEUILLE-DE-ROUTE.md"]
REPO = "atchoupitchou/ralenti"
SITE = "ralenti.app"
ROBOT = re.compile(r"bot|crawl|spider|slurp|curl/|wget|python|go-http|headless|ralenti-feed-workflow|github|monitor|preview|scan|fetch/|axios|node", re.I)
# The thresholds the page compares with (perimetre/methodes/budget-des-ajouts.md; the user, 12 and 20 Dec 2026).
EXACT_FROM = "2026-12-12"
DOOR_FROM = "2026-12-20"  # the day admin.ralenti.app was created  # visits before that day are rounded figures: to show as such, or leave out
LIMITS = {"devices": 100, "quota": 6000, "run_seconds": 420, "feed_bytes": 2_000_000}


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
    for r in requests_of(zone, day, SITE, 'clientRequestPath:"/feed.json",edgeResponseStatus_in:[200,304]'):
        k = r["dimensions"]
        ua = k["userAgent"] or ""
        if not ua or ROBOT.search(ua) or own(k["clientIP"], prefixes):
            continue
        requests += r["count"]
        if k["clientIP"] not in seen:
            seen.add(k["clientIP"])
            by_country[k["clientCountryName"] or "?"] += 1
            by_kind["app" if "okhttp" in ua.lower() or "ralenti" in ua.lower() else "tv" if re.search(r"tizen|web0s|webos|smart-?tv", ua, re.I) else "browser"] += 1
    return {"devices": len(seen), "feed_requests": requests, "device_countries": dict(by_country.most_common(12)), "device_kinds": dict(by_kind)}


def apk(zone: str, day: dt.date, prefixes: list) -> dict:
    """Downloads of the public APK that day: from a browser, and by the app updating itself."""
    out = collections.Counter()
    for r in requests_of(zone, day, "dl." + SITE, 'clientRequestHTTPMethodName:"GET",edgeResponseStatus_in:[200,206]'):
        k = r["dimensions"]
        p, ua = k["clientRequestPath"], k["userAgent"] or ""
        if not (p.startswith("/ralenti") and p.endswith(".apk")) or "-test" in p or ROBOT.search(ua) or own(k["clientIP"], prefixes):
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
    as 30 or 70."""
    days = {}
    day = first
    while day <= last:
        end = day
        d = gql("""query($acct:String!,$s:Date!,$e:Date!){viewer{accounts(filter:{accountTag:$acct}){
          rumPageloadEventsAdaptiveGroups(limit:10000,filter:{date_geq:$s,date_leq:$e}){count sum{visits}
            dimensions{date countryName refererHost requestPath}}}}}""", acct=account, s=day.isoformat(), e=end.isoformat())
        for x in d["viewer"]["accounts"][0]["rumPageloadEventsAdaptiveGroups"]:
            k, v = x["dimensions"], x["sum"]["visits"]
            t = days.setdefault(k["date"], {"pageviews": 0, "visits": 0, "countries": collections.Counter(), "pages": collections.Counter(), "referrers": collections.Counter()})
            t["pageviews"] += x["count"]
            t["visits"] += v
            if v:
                t["countries"][k["countryName"] or "?"] += v
                t["pages"][page_kind(k["requestPath"] or "/")] += v
                ref = (k["refererHost"] or "").lower()
                t["referrers"]["(direct)" if not ref or ref.endswith(SITE) else ref] += v
        day = end + dt.timedelta(days=1)
    for t in days.values():
        for name in ("countries", "pages", "referrers"):
            t[name] = dict(t[name].most_common(15))
    return days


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
        for d, t in (attempt("visits", lambda: visits(account, first, today)) or {}).items():
            days.setdefault(d, {}).update(t)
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
            "errors": errors}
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
    note("sent", len(html), "bytes;", len(errors), "source(s) down")


if __name__ == "__main__":
    main(sys.argv[1:])
