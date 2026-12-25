#!/usr/bin/env python3
"""The admin's « Réseaux » view: what our messages bring, and what waits to be published (the user, 25 Dec 2026:
« un panneau admin pour les réseaux sociaux (pour suivre les métriques d'engagement) mais aussi pour pouvoir poster sur
X à l'avenir », then « oui, ça me va » to UX's mock-up, ux/maquettes/reseaux).

What this module reads, for collect.py (every hour) and passe.py (every five minutes, the local files only):

    Threads   the robot's own state, threads.json of the public « state » branch: the messages posted, the stop and
              its reason, the ids of the messages; a message's figures at Meta by its id, when this machine holds a
              token allowed to read them (~/.config/ralenti/threads.token, read here and never shown: without it the
              view says so and shows the visits only)
    X         the drafts UX writes in a private file of this machine (brouillons-x.json), and what the user did with
              each (opened in X, published, not published, set aside), which comes back through the admin's door as
              the roadmap's answers do and is kept beside the drafts (etats-x.json). No API of X: it is paid.

The visits a network brings are counted by collect.py from the page a visitor comes from. Nothing of this goes into the
repository, and no key goes into the page.
"""
import datetime as dt
import json
import os
import pathlib
import re
import urllib.error
import urllib.parse
import urllib.request

HOME = pathlib.Path.home()
TRIAL = pathlib.Path(os.environ["CARNET_ESSAI"]).resolve() if os.environ.get("CARNET_ESSAI") else None
DATA = TRIAL / "reseaux" if TRIAL else HOME / ".local/share/ralenti/reseaux"
DRAFTS = DATA / "brouillons-x.json"   # UX's: {"brouillons": [{"id", "texte", "url", "ecrit"}]}; UX only adds
STATES = DATA / "etats-x.json"        # ours: {id: {"state": ouvert | publie | non | ecarte, "at": iso}}
FOLLOWERS = DATA / "abonnes.json"     # {day: followers}, to say « +3 en 7 j »
TOKEN = HOME / ".config/ralenti/threads.token"
STATE_URL = "https://raw.githubusercontent.com/atchoupitchou/ralenti/state/threads.json"
API = "https://graph.threads.net/v1.0"
NETWORKS = {"threads": ("threads.net", "threads.com"), "x": ("t.co", "x.com", "twitter.com")}
X_STATES = ("ouvert", "publie", "non", "ecarte")
X_TOPIC = "reseaux-x-"                # the subject of a draft's state, among the roadmap's answers
DRAFT_DAYS = 3                        # a draft never opened leaves after that (UX)
ID = re.compile(r"[a-z0-9-]{1,70}")


def network(host: str) -> str:
    """« threads », « x » or "" for the site a visitor comes from."""
    host = (host or "").lower()
    for name, hosts in NETWORKS.items():
        if any(host == h or host.endswith("." + h) for h in hosts):
            return name
    return ""


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def read(path: pathlib.Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def write(path: pathlib.Path, value):
    DATA.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


# ---------- Threads ----------

LEAGUES = {"epl": "Premier League", "laliga": "La Liga", "seriea": "Serie A", "bundesliga": "Bundesliga", "ligue1": "Ligue 1",
           "ucl": "Ligue des champions", "uel": "Ligue Europa", "uecl": "Ligue Conférence", "nba": "NBA"}
NAMES = DATA / "noms.json"  # {key: name}, each read once on its public match page


def name_of(key: str) -> str:
    """« epl/2026-12-19-man-city-hull-city » → « Premier League · Man City Hull City »: the state file keeps the key
    alone, and a key does not say where one club's name ends."""
    league, _, slug = key.partition("/")
    slug = re.sub(r"^(\d{4}-\d{2}-\d{2}-|nba-)|-\d{8}$", "", slug)
    return LEAGUES.get(league, league.upper()) + " · " + " ".join(w.upper() if league == "nba" and len(w) <= 3 else w.capitalize() for w in slug.split("-") if w)


def named(key: str, given: dict) -> str:
    """A message's game as a reader names it (UX, 25 Dec 2026): the name the robot kept with the message when it has
    one; else the two clubs as the public match page writes them, « Liverpool – Tottenham », read once and kept; else
    the key, tidied (the NBA has no match page)."""
    if isinstance(given.get(key), str) and given[key].strip():
        return given[key].strip()[:120]
    kept = read(NAMES, {})
    if key not in kept and not key.startswith("nba/") and re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+", key):
        try:
            html = urllib.request.urlopen(urllib.request.Request("https://ralenti.app/match/" + key + "/", headers={"User-Agent": "ralenti-admin"}), timeout=20).read(20000).decode("utf-8", "replace")
            m = re.search(r'property="og:title" content="([^",]+ – [^",]+),', html)
            if m:
                import html as h
                kept[key] = LEAGUES.get(key.split("/")[0], key.split("/")[0].upper()) + " · " + h.unescape(m.group(1))
                write(NAMES, kept)
        except (urllib.error.URLError, OSError, ValueError):
            pass  # tried again at the next hour
    return kept.get(key) or name_of(key)


def stop_of(text: str) -> dict:
    """The robot's « stopped » line, « 2026-12-20 15:02: HTTP 400, code -1: Fatal (publish: epl/…) », in parts."""
    m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2}): (.*?)(?: \((\w+): ([^)]+)\))?$", text.strip())
    if not m:
        return {"raw": text}
    return {"raw": text, "day": m.group(1), "hour": "%d h %s" % (int(m.group(2)), m.group(3)), "why": m.group(4), "step": m.group(5), "key": m.group(6)}


def api(path: str, token: str, **params) -> dict:
    url = API + "/" + path + "?" + urllib.parse.urlencode({**params, "access_token": token})
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ralenti-admin"}), timeout=30))


def values(answer: dict) -> dict:
    """{metric: number} of an insights answer, whichever of Meta's two shapes it has (a total, or a value per day)."""
    out = {}
    for x in answer.get("data") or []:
        if isinstance(x.get("total_value"), dict):
            out[x["name"]] = x["total_value"].get("value") or 0
        else:
            out[x["name"]] = sum(v.get("value") or 0 for v in x.get("values") or [])
    return out


def threads() -> dict:
    """The account as the view shows it. « figures » says why a message's figures are missing: "" when they are there."""
    st = json.load(urllib.request.urlopen(urllib.request.Request(STATE_URL, headers={"User-Agent": "ralenti-admin"}), timeout=30))
    given = st.get("names") if isinstance(st.get("names"), dict) else {}
    out = {"posted": [{"key": k, "at": dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat(timespec="seconds"), "name": named(k, given)}
                      for k, t in sorted((st.get("posted") or {}).items(), key=lambda x: -x[1])],
           "stopped": stop_of(st["stopped"]) if st.get("stopped") else None,
           "last": dt.datetime.fromtimestamp(st["last"], dt.timezone.utc).isoformat(timespec="seconds") if st.get("last") else None}
    if out["stopped"] and out["stopped"].get("key"):
        out["stopped"]["name"] = named(out["stopped"]["key"], given)
    ids = st.get("ids") or {}
    if st.get("insights") is False:
        out["figures"] = "permission"  # the robot asked Meta once: its token may not read the figures
        return out
    try:
        token = TOKEN.read_text().strip()
    except OSError:
        token = ""
    if not token:
        out["figures"] = "token"  # never tried: this machine holds no token to read them with
        return out
    try:
        since = int((now() - dt.timedelta(days=7)).timestamp())
        week = values(api("me/threads_insights", token, metric="views,likes,replies,reposts,quotes", since=since, until=int(now().timestamp())))
        out["views"] = week.get("views")
        out["actions"] = sum(week.get(k) or 0 for k in ("likes", "replies", "reposts", "quotes"))
        out["followers"] = values(api("me/threads_insights", token, metric="followers_count")).get("followers_count")
        for p in out["posted"]:
            if ids.get(p["key"]):
                v = values(api(str(ids[p["key"]]) + "/insights", token, metric="views,likes,replies,reposts,quotes"))
                p["views"], p["actions"] = v.get("views"), sum(v.get(k) or 0 for k in ("likes", "replies", "reposts", "quotes"))
        out["figures"] = ""
    except (urllib.error.URLError, ValueError, KeyError, TypeError) as err:
        out["figures"] = "error"
        out["figures_error"] = type(err).__name__ + (" %s" % err.code if isinstance(err, urllib.error.HTTPError) else "")  # never the address: it holds the token
    if out.get("followers") is not None:
        kept = read(FOLLOWERS, {})
        kept[now().date().isoformat()] = out["followers"]
        kept = {d: kept[d] for d in sorted(kept)[-60:]}
        write(FOLLOWERS, kept)
        before = [kept[d] for d in sorted(kept) if d <= (now().date() - dt.timedelta(days=7)).isoformat()]
        out["followers_week"] = out["followers"] - before[-1] if before else None
    return out


# ---------- X ----------

def weight(text: str) -> int:
    """A text's length as X counts it: most signs of other scripts and the emoji count double."""
    one = lambda c: c <= 0x10FF or 0x2000 <= c <= 0x200D or 0x2010 <= c <= 0x201F or 0x2032 <= c <= 0x2037
    return sum(1 if one(ord(ch)) else 2 for ch in text)


def x_drafts() -> dict:
    """The drafts to show and the week's count of published ones. A draft the user never opened leaves after three
    days; one he published or set aside leaves at once; « non » (opened, not posted) puts it back as it was."""
    states, out, today = read(STATES, {}), [], now()
    for d in (read(DRAFTS, {}).get("brouillons") or []):
        if not (isinstance(d, dict) and ID.fullmatch(str(d.get("id", ""))) and isinstance(d.get("texte"), str) and d["texte"].strip()):
            continue
        url = d.get("url") if isinstance(d.get("url"), str) and d["url"].startswith("https://ralenti.app/") else ""
        st = (states.get(d["id"]) or {}).get("state", "")
        if st in ("publie", "ecarte"):
            continue
        try:
            written = dt.datetime.fromisoformat(str(d.get("ecrit")))
            written = written if written.tzinfo else written.replace(tzinfo=dt.timezone.utc)
        except ValueError:
            written = None
        if st != "ouvert" and written and (today - written).days >= DRAFT_DAYS:
            continue
        text = d["texte"].strip()
        out.append({"id": d["id"], "text": text, "url": url, "written": written.isoformat(timespec="seconds") if written else "",
                    "state": "ouvert" if st == "ouvert" else "", "length": weight(text) + (24 if url else 0)})  # a link counts 23, and its space
    week = (today - dt.timedelta(days=7)).isoformat()
    return {"drafts": out, "published": sum(1 for s in states.values() if s.get("state") == "publie" and str(s.get("at", "")) >= week)}


def x_note(topic: str, text: str, at: str) -> bool:
    """What the user did with a draft, as the admin's page sent it (route.py hands it over). True when it was one."""
    name, state = topic[len(X_TOPIC):], text.strip()
    if not topic.startswith(X_TOPIC) or not ID.fullmatch(name) or state not in X_STATES:
        return False
    states = read(STATES, {})
    if str((states.get(name) or {}).get("at", "")) <= str(at):  # two taps collected together: the later one stays
        states[name] = {"state": state, "at": str(at) or now().isoformat(timespec="seconds")}
        write(STATES, states)
    return True


def gather(threads_too: bool = True) -> dict:
    out = {"x": x_drafts()}
    if threads_too:
        out["threads"] = threads()
    return out
