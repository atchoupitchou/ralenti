#!/usr/bin/env python3
"""Ralenti's Threads account (@ralenti.app): announces the big games' highlights, one message per game.

Run by the feed workflow after the site is deployed (the link must already work); never blocks it.
The scope's texts and rhythm (perimetre/textes/reseaux.md, perimetre/propositions/2026-12-10-communaute.md,
« rythme »), the user's yes of 10 and 15 Dec 2026:
- only the official Threads API; no score, ever; the link goes to the match page, never to YouTube;
- weeks 1 and 2: the big games only, at most 5 messages a day, 15 min apart at least, none at night (Paris);
- no automatic interaction (no reply, like, follow, mention);
- an error that says the account itself is refused (the token, a permission, the quota) stops it for good (state
  « stopped »), until someone looks. An error on one message (Meta's « Fatal » at the publication, a container in
  error) only sets that game aside: it is tried once more at a later run, then left; three games in a row that fail
  stop the account (the user, 25 Dec 2026: « c'est un problème récurrent à régler »: two such errors in six
  messages had each stopped everything, the second for five days, unseen).

It posts only when the repository variable THREADS_ENABLED is 1; otherwise it prints what it would post.

The token: the secret THREADS_TOKEN, the long-lived token of 60 days. Every 30 days the script renews it
(th_refresh_token) and keeps the new one in the state branch, which is public: encrypted with openssl, the
secret as the key. A new secret (a token made again by hand) wins over the stored one if that one fails.

Usage: threads_post.py --posts posts.json --state /tmp/state       (the workflow)
       threads_post.py --posts posts.json --sample 3                (messages to show, nothing sent)
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

API = "https://graph.threads.net/v1.0"
PARIS = ZoneInfo("Europe/Paris")
BIG = {"epl", "laliga", "seriea", "bundesliga", "ligue1", "ucl"}          # L'essentiel
LATE = {"uel", "uecl"}                                                      # from the quarter-finals
LATE_STAGES = {"QUARTER_FINALS", "SEMI_FINALS", "FINAL"}
PER_DAY = 10            # the user, 31 Dec 2026: « 10 posts par jour max pour l'instant » (5 the first two weeks)
GAP = 15 * 60           # between two messages
NIGHT = (1, 7)          # no message from 1:00 to 7:00, Paris (the user, 26 Dec 2026: « de 7h à 1h du matin »)
WAIT = 5 * 3600         # without an official version: 3 h after the end (kick-off + ~2 h)
# A game is announced only once a version plays in France, whatever its language (the user, 31 Dec 2026: « le bot
# threads de ralenti.app poste en Français et s'adresse aux Français. Les résumés diffusés le sont donc en France. »,
# « il faut toujours au moins un résumé visible en France (peu importe la langue) »): until then it waits, and it is
# left when its window ends. The total stays in the message, as a teaser.
# A game older than that is not announced any more (the user, 31 Dec 2026: « 72h pour la ligue 1 seulement. 24h pour
# le reste. », then « oui » to 48 h for the Champions League; 30 h until then, 48 h for a few hours): the version
# that plays in France comes a day later for Ligue 1, and later than a day for four in ten Champions League games.
WINDOW = 24 * 3600
WINDOWS = {"ligue1": 72 * 3600, "ucl": 48 * 3600}
# A game the feed notes 3 (the most to see) gets this line, alone above the versions' (the user, 31 Dec 2026: « oui »
# to the content agent's draft, threads-match-spectaculaire v2). It tells neither the score nor the winner.
MUST = "À ne pas rater."
# Which game goes first: the one with the most points, the oldest kick-off among equals (the user, 31 Dec 2026: « je
# valide ce système de points »; the most watched went first until then). Points: each club's standing, plus the
# feed's « note » (0 to 3). A mark for the clubs' rank in their league is to come, once the user has set its scale.
STANDING = {**dict.fromkeys(("PSG", "Marseille", "Lyon", "Real Madrid", "Barcelona", "Arsenal", "Man City", "Man United",
                             "Liverpool", "Chelsea", "Bayern", "Juventus", "Milan", "Inter"), 3),
            **dict.fromkeys(("Lens", "Lille", "Monaco", "Nice", "Rennes", "Strasbourg", "Atlético Madrid", "Dortmund",
                             "Tottenham", "Aston Villa", "Newcastle", "Napoli", "Roma", "Leverkusen"), 2)}
TRIES = 2               # a game whose message Threads refused is tried once more, then left
FIGURES = ("likes", "replies", "reposts", "quotes")  # what anyone sees under a message
FIGURES_EVERY = 6 * 3600  # between two readings of them
ROW = 3                 # that many games refused in a row: the account stops, someone must look
RENEW = 30 * 86400
# The NBA (the user, 16 Dec 2026: « post about spurs and top 4-seed game only »; 26 Dec 2026: « augmente la selection
# des matchs NBA aux équipes actuellement qualifiées pour les playoffs »): the Spurs' games, and the games between
# two teams qualified for the play-offs today, the first six of each conference (the seventh to the tenth only
# reach the play-in), from ESPN's public standings. The link is the game's page, whose picture is the game's (the
# user, 31 Dec 2026: « il faut faire pointer les posts NBA vers les pages de match. Et même attendre l'arrivée du
# résumé sur BeIN pour envoyer le post sur Threads. »): a game waits for beIN's video, and one that never gets it
# is not announced. Posted in the morning like the rest (the night rule stays).
SPURS = "SAS"
BEIN = "nbaextra"       # NBA Extra - beIN SPORTS France
QUALIFIED = 6  # a conference's seeds that go straight to the play-offs
ESPN = {"SA": "SAS", "NO": "NOP", "NY": "NYK", "GS": "GSW", "UTAH": "UTA", "WSH": "WAS"}


# One tag per message, the competition's: Threads keeps one topic per post (the user, 16 Dec 2026: « ok »).
TAGS = {"epl": "PremierLeague", "laliga": "LaLiga", "seriea": "SerieA", "bundesliga": "Bundesliga", "ligue1": "Ligue1",
        "ucl": "LigueDesChampions", "uel": "LigueEuropa", "uecl": "LigueConférence", "nba": "NBA"}


def message(p: dict) -> str:
    n, m = p["versions"], p["here"]
    if n == 1:
        count = "1 version, visible en France."
    else:
        count = f"{n} versions, dont {m} visible{'s' if m > 1 else ''} en France."
    name = f"{p['away']} @ {p['home']}" if p["league"] == "nba" else f"{p['home']} – {p['away']}"  # the NBA's own order
    return f"Résumé {name}\n{'#' + TAGS[p['league']] if p['league'] in TAGS else p['league_name']} · {p['round']}\n\n{MUST + chr(10) if p.get('note') == 3 else ''}{count}\n{p['url']}"


def window(p: dict) -> int:
    return WINDOWS.get(p["league"], WINDOW)


def points(p: dict) -> int:
    return STANDING.get(p["home"], 0) + STANDING.get(p["away"], 0) + (p.get("note") or 0)


def noted(posts: list[dict], feed: dict) -> None:
    """Gives each page's game the feed's « note »: a page and a feed's game are the same when they share a video."""
    notes = {v["id"]: m.get("note") or 0 for m in feed.get("matches", []) for v in m["videos"]}
    for p in posts:
        p["note"] = max((notes.get(i, 0) for i in p.get("ids", [])), default=0)


def nba_qualified() -> set[str]:
    """The teams qualified for the play-offs today (their conference's first six); empty if ESPN does not answer (then the Spurs only)."""
    try:
        req = urllib.request.Request("https://site.api.espn.com/apis/v2/sports/basketball/nba/standings",
                                     headers={"User-Agent": "ralenti-feed-workflow"})
        data = json.load(urllib.request.urlopen(req, timeout=20))
        top = set()
        for conf in data["children"]:
            for e in conf["standings"]["entries"]:
                seed = next(x["value"] for x in e["stats"] if x["name"] == "playoffSeed")
                if seed and seed <= QUALIFIED:
                    a = e["team"]["abbreviation"]
                    top.add(ESPN.get(a, a))
        return top
    except Exception as e:
        print(f"threads: no NBA standings ({e}): the Spurs only")
        return set()


def nba_posts(feed: dict, pages: list[dict] = ()) -> list[dict]:
    """The NBA games worth a message, in the shape of matches.py --posts: those that have beIN's video and a page
    ([pages]: the NBA's entries of --posts; the page is the one of the same two teams, a day apart at most). The
    slug stays the feed's id: it is what the state remembers of a game already announced."""
    top, official = nba_qualified(), {k for k, v in feed.get("sources", {}).items() if v.get("official")}
    out = []
    for m in feed.get("matches", []):
        t = m.get("teams") or []
        if m["league"] != "nba" or len(t) != 2 or not (SPURS in t or all(x in top for x in t)):
            continue
        vs = m["videos"]
        ts = m.get("kickoff") or m["date"]
        page = next((p for p in pages if (p["home"], p["away"]) == (m["home"], m["away"])
                     and abs(kickoff(p) - ts) < 86400), None)
        if not page or not any(v["src"] == BEIN for v in vs):
            continue
        here = [v for v in vs if not v.get("region") or ("FR" in v["region"]["allowed"] if "allowed" in v["region"]
                                                          else "FR" not in v["region"].get("blocked", []))]
        out.append({"league": "nba", "league_name": "NBA", "slug": m["id"], "home": m["home"], "away": m["away"],
                    "url": page["url"], "round": "Saison régulière", "stage": None,
                    "kickoff": datetime.fromtimestamp(ts, timezone.utc).isoformat(), "versions": len(vs),
                    "here": len(here), "official": any(v["src"] in official for v in vs), "note": m.get("note") or 0,
                    "views": sum(v.get("views") or 0 for v in vs)})
    return out


def big(p: dict) -> bool:
    return p["league"] in BIG or p["league"] == "nba" or (p["league"] in LATE and p.get("stage") in LATE_STAGES)


def kickoff(p: dict) -> float:
    return datetime.fromisoformat(p["kickoff"].replace("Z", "+00:00")).timestamp()


def call(method: str, path: str, **params) -> dict:
    """The Threads API; raises ThreadsError with Meta's message (never the token)."""
    url = path if path.startswith("http") else f"{API}/{path}"
    data = urllib.parse.urlencode(params).encode()
    req = (urllib.request.Request(url, data=data, method="POST") if method == "POST"
           else urllib.request.Request(f"{url}?{data.decode()}"))
    req.add_header("User-Agent", "ralenti-feed-workflow")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
        except Exception:
            err = {}
        raise ThreadsError(e.code, err.get("code"), err.get("message", "")[:200])


class ThreadsError(Exception):
    def __init__(self, status, code, text):
        super().__init__(f"HTTP {status}, code {code}: {text}")
        self.status = status
        self.code = code


def refused(e: "ThreadsError") -> bool:
    """Meta refuses the account, not this message: the token (190), a permission (10, 200 to 299), too many calls
    (4, 17, 32, 613), or a plain 401 or 403."""
    return e.status in (401, 403) or e.code in (4, 10, 17, 32, 190, 613) or isinstance(e.code, int) and 200 <= e.code < 300


def openssl(args: list[str], data: str, key: str) -> str:
    r = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-a", "-A", *args, "-pass", "env:K"],
                       input=data, capture_output=True, text=True, env={**os.environ, "K": key}, timeout=30)
    if r.returncode:
        raise RuntimeError("openssl failed")
    return r.stdout.strip()


def token(folder: Path, st: dict, now: float, live: bool) -> str:
    """The current token: the renewed one in the state if it decrypts, else the secret; renewed every 30 days."""
    secret = os.environ["THREADS_TOKEN"].strip()
    tok, enc = secret, folder / "threads.enc"
    if enc.exists():
        try:
            tok = openssl(["-d"], enc.read_text(), secret) or secret
        except RuntimeError:
            print("threads: the stored token does not decrypt with the secret (a new secret?): the secret is used")
    print(f"::add-mask::{tok}")
    if live and now - st.get("renewed", 0) > RENEW:
        st["renewed"] = now  # also after a failure: one try a month, not one per run
        try:
            new = call("GET", "https://graph.threads.net/refresh_access_token",
                       grant_type="th_refresh_token", access_token=tok)["access_token"]
            print(f"::add-mask::{new}")
            enc.write_text(openssl([], new, secret) + "\n")
            tok = new
            print("threads: token renewed for 60 days")
        except (ThreadsError, RuntimeError, KeyError) as e:
            print(f"::warning title=Threads::the token was not renewed ({e}); it lasts 60 days from its last renewal")
    return tok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--posts", type=Path, required=True, help="matches.py --posts")
    ap.add_argument("--feed", type=Path, help="feed.json, for the NBA's choice of games")
    ap.add_argument("--state", type=Path, help="the state folder (threads.json, threads.enc)")
    ap.add_argument("--sample", type=int, help="print this many messages of big games, send nothing")
    a = ap.parse_args()
    posts = json.loads(a.posts.read_text(encoding="utf-8"))
    # The NBA comes from the feed only, with its rule (the Spurs, the qualified teams). Its match pages, live since
    # 17 Dec 2026, also arrive in --posts: every game of the league, and under another name than the feed's,
    # so a game would be announced twice. They are left out here, and give the feed's games their page's address.
    pages = [p for p in posts if p["league"] == "nba"]
    posts = [p for p in posts if p["league"] != "nba"]
    if a.feed and a.feed.exists():
        feed = json.loads(a.feed.read_text(encoding="utf-8"))
        noted(posts, feed)
        posts += nba_posts(feed, pages)

    if a.sample:
        for p in sorted(filter(big, posts), key=kickoff, reverse=True)[:a.sample]:
            print(message(p), end="\n\n---\n\n")
        return 0

    now = time.time()
    file = a.state / "threads.json"
    st = json.loads(file.read_text()) if file.exists() else {}
    st.setdefault("posted", {})
    live = os.environ.get("THREADS_ENABLED") == "1" and bool(os.environ.get("THREADS_TOKEN"))
    if os.environ.get("THREADS_TOKEN") and not live and not st.get("checked"):
        try:  # once, read-only: is the secret a working token, and whose
            me = call("GET", "me", fields="username", access_token=os.environ["THREADS_TOKEN"].strip())
            print(f"threads: the token works, account @{me.get('username')}")
            st["checked"] = now
            file.write_text(json.dumps(st, ensure_ascii=False, indent=1) + "\n")
        except (ThreadsError, urllib.error.URLError) as e:
            print(f"::warning title=Threads::the token does not work: {e}")
    if live and "insights" not in st:
        try:  # once, read-only: may this token read the account's figures (threads_manage_insights)? For the admin.
            call("GET", "me/threads_insights", metric="views", access_token=token(a.state, st, now, live))
            st["insights"] = True
        except ThreadsError as e:
            if refused(e):
                st["insights"] = False
            print(f"threads: the account's figures are not read: {e}")
        except urllib.error.URLError:
            pass
        if "insights" in st:
            file.write_text(json.dumps(st, ensure_ascii=False, indent=1) + "\n")
    if live and st.get("insights") and st.get("ids") and now - st.get("figures_at", 0) > FIGURES_EVERY:
        # What Threads shows to anyone under each of our messages, for the admin's « Réseaux » view (the user,
        # 25 Dec 2026: « Q1) A »): likes, replies, reposts, quotes. Never the account's own figures (followers,
        # views), nor the views of a message as long as nobody checked that Threads shows them to all.
        tok, figures = token(a.state, st, now, live), st.setdefault("figures", {})
        for key, tid in st["ids"].items():
            try:
                got = call("GET", f"{tid}/insights", metric=",".join(FIGURES), access_token=tok).get("data") or []
                read = {m["name"]: (m.get("values") or [m.get("total_value") or {}])[0].get("value") for m in got}
                figures[key] = {**{k: read[k] for k in FIGURES if isinstance(read.get(k), int)}, "t": int(now)}
            except (ThreadsError, urllib.error.URLError, KeyError, IndexError, TypeError, AttributeError) as e:
                print(f"threads: figures of {key} not read: {e}")
        st["figures"] = {k: f for k, f in figures.items() if k in st["ids"]}
        st["figures_at"] = now
        file.write_text(json.dumps(st, ensure_ascii=False, indent=1) + "\n")
    # A stop someone has looked at: THREADS_RESTART (the workflow) holds a Paris date and hour, « 2026-12-20 14:00 »;
    # a stop older than it is lifted, once, since the next stop will be newer (the user, 20 Dec 2026: « relance
    # Threads pour un essai »).
    restart = os.environ.get("THREADS_RESTART", "")
    if st.get("stopped") and restart and st["stopped"][:16] < restart:
        print(f"threads: starting again (THREADS_RESTART {restart}); it had stopped at {st['stopped']}")
        st["stopped_before"] = st.pop("stopped")
        file.write_text(json.dumps(st, ensure_ascii=False, indent=1) + "\n")  # said at once: the admin reads it
    if st.get("stopped"):
        print(f"::warning title=Threads::stopped since {st['stopped']}; nothing sent. Remove « stopped » from "
              "threads.json on the state branch to start again, slower.")
        return 0

    hour = datetime.fromtimestamp(now, PARIS).hour
    today = datetime.fromtimestamp(now, PARIS).date().isoformat()
    sent_today = sum(1 for t in st["posted"].values() if datetime.fromtimestamp(t, PARIS).date().isoformat() == today)
    failed = st.setdefault("failed", {})
    ready = [p for p in posts if big(p) and f"{p['league']}/{p['slug']}" not in st["posted"]
             and failed.get(f"{p['league']}/{p['slug']}", {}).get("n", 0) < TRIES
             and now - window(p) < kickoff(p) and (p["official"] or now > kickoff(p) + WAIT)
             and p["here"]]
    why = ("night in Paris" if NIGHT[0] <= hour < NIGHT[1] else
           f"{PER_DAY} messages today" if sent_today >= PER_DAY else
           "less than 15 min since the last one" if now - st.get("last", 0) < GAP else
           "nothing ready" if not ready else "")
    print(f"threads: {len(ready)} big game(s) ready, {sent_today} sent today" + (f"; waiting: {why}" if why else ""))
    if why:
        return 0
    p = max(ready, key=lambda p: (points(p), -kickoff(p)))  # the most points first, then the oldest kick-off
    text = message(p)
    if not live:
        print("threads: THREADS_ENABLED is not 1, would post:\n" + text)
        return 0

    tok = token(a.state, st, now, live)
    key = f"{p['league']}/{p['slug']}"
    step = "limit"  # said with the error: which call Threads refused
    try:
        use = call("GET", "me/threads_publishing_limit", fields="quota_usage,config", access_token=tok)
        used = (use.get("data") or [{}])[0].get("quota_usage", 0)
        if used > 50:  # we send a handful a day: something else is posting
            raise ThreadsError(0, None, f"quota_usage {used} in 24 h")
        if key in failed:  # a second try: Meta may have published the first while answering with an error
            step = "look"
            mine = call("GET", "me/threads", fields="text", limit=15, access_token=tok).get("data") or []
            if any(p["url"] in (t.get("text") or "") for t in mine):
                st["posted"][key] = failed.pop(key)["t"]
                st["failed_row"] = 0
                print(f"threads: {key} was published after all, nothing sent again")
                return 0
        step = "create"
        made = call("POST", "me/threads", media_type="TEXT", text=text, link_attachment=p["url"], access_token=tok)
        step = "publish"
        for _ in range(6):  # wait for the container to be ready (up to 30 s); a failure to ask changes nothing
            time.sleep(5)
            try:
                box = call("GET", made["id"], fields="status,error_message", access_token=tok)
            except (ThreadsError, urllib.error.URLError):
                break
            if box.get("status") in ("ERROR", "EXPIRED"):  # publishing it would only answer « Fatal »
                step = "container"
                raise ThreadsError(400, -1, f"container {box['status']}: {box.get('error_message', '')}"[:200])
            if box.get("status") != "IN_PROGRESS":
                break
        for attempt in range(3):  # the container may need a few seconds
            time.sleep(5 * (attempt + 1))
            try:
                done = call("POST", "me/threads_publish", creation_id=made["id"], access_token=tok)
                break
            except ThreadsError as e:
                if attempt == 2 or e.status < 500 and "not ready" not in str(e).lower():
                    raise
        st["posted"][key] = now
        st.setdefault("ids", {})[key] = done.get("id")  # a message's figures are read by it
        st.setdefault("names", {})[key] = text.split("\n", 1)[0].removeprefix("Résumé ")  # « Liverpool – Tottenham »
        st["last"] = now
        st["failed_row"] = 0
        failed.pop(key, None)
        print(f"threads: posted {done.get('id')}: {p['home']} – {p['away']}")
    except (ThreadsError, urllib.error.URLError, KeyError) as e:
        if isinstance(e, urllib.error.URLError) or getattr(e, "status", 0) >= 500:
            print(f"::warning title=Threads::network or server error, next run tries again: {e}")
        elif isinstance(e, ThreadsError) and step in ("create", "container", "publish") and not refused(e) \
                and st.get("failed_row", 0) + 1 < ROW:
            # this message, not the account: the game waits for a later run, the others go on
            n = failed.get(key, {}).get("n", 0) + 1
            failed[key] = {"n": n, "t": now, "why": f"{step}: {e}"}
            st["failed_row"] = st.get("failed_row", 0) + 1
            st["last"] = now  # the next one waits its quarter of an hour all the same
            print(f"::warning title=Threads::{key} not sent ({step}: {e}); "
                  + ("it is tried once more later" if n < TRIES else "it is left") + ", the account goes on")
        else:
            st["stopped"] = f"{datetime.fromtimestamp(now, PARIS):%Y-%m-%d %H:%M}: {e} ({step}: {key})"
            print(f"::warning title=Threads::stopped at {step}, {key}: {e}")
    finally:
        cutoff = now - 7 * 86400
        st["posted"] = {k: t for k, t in st["posted"].items() if t > cutoff}
        st["failed"] = {k: f for k, f in failed.items() if f["t"] > cutoff}
        st["ids"] = {k: i for k, i in st.get("ids", {}).items() if k in st["posted"]}
        st["names"] = {k: n for k, n in st.get("names", {}).items() if k in st["posted"]}
        file.write_text(json.dumps(st, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
