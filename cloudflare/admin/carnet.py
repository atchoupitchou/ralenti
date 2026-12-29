#!/usr/bin/env python3
"""The capture notebook of the private admin (admin.ralenti.app/carnet.html): the one tool every agent uses to file a
capture and get back a link the user opens from any device (the user, 22 Dec 2026: no more paths into a machine's
/tmp). UX's mock-up: ux/maquettes/carnet.

A capture is filed under a mark (« repère »): one screen, on one device, in one edition. Each new version adds a capture
to its mark, so two dates can be compared.

    carnet ajouter FILE.png --repere "Barre du lecteur" --appareil "Fire TV Stick" --edition "Android TV" \\
                            --version 0.28.0-test.3 --par android
    carnet prendre --page URL [--comme tv|ordi|tel] [--attendre 1500]  --repere … --edition … --par …
    carnet prendre --adb SERIAL --appareil "Fire TV Stick"             --repere … --edition … --par …

« prendre » reads the version on what it captures (the page's own number and build, the installed package's on a TV):
a version typed by hand makes the history lie (UX, 22 Dec 2026). --version is for « ajouter », and for a page that
states none. A page is opened as the device it is meant for: /tv as a Samsung TV, 1920 × 1080 (a computer is sent
to /web, and that capture would compare nothing); the device's name says what was imitated.
    carnet repondre NOTE "texte" --par web [--fait]     an agent's answer under the user's note
    carnet relever      the user's new notes, read from the private bucket and handed to the orchestrator (cron, 5 min)
    carnet publier      sends the page and the index again
    carnet liste        the marks and their captures

Where things live. Originals (PNG) stay on this machine, in ~/.local/share/ralenti/carnet/originaux/. A WebP copy
1920 wide goes to the admin's private R2 bucket (carnet/img/…), with carnet/index.json and carnet.html. NOTHING of it
goes into the repository: captures of the private reference edition are among them. The R2 key is read from
~/.config/ralenti/admin.json and never printed.

Never file a capture that shows one of the user's accounts (a TV's home screen, YouTube signed in, a VPN's screens):
« prendre --adb » refuses unless Ralenti is in the foreground.
"""
import argparse
import os
import datetime as dt
import hashlib
import hmac
import json
import pathlib
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HOME = pathlib.Path.home()
TOOL = HOME / ".local/share/ralenti/carnet"  # the browser driver lives here (node_modules)
# CARNET_ESSAI=/some/folder: a trial run. Nothing leaves the machine: the store goes to folder/data and what would be
# sent to the bucket is written under folder/site, which a local web server can show.
TRIAL = pathlib.Path(os.environ["CARNET_ESSAI"]).resolve() if os.environ.get("CARNET_ESSAI") else None
DATA = TRIAL / "data" if TRIAL else TOOL
STORE = DATA / "carnet.json"
CFG = HOME / ".config/ralenti/admin.json"
HERE = pathlib.Path(__file__).resolve().parent
NODE = HOME / ".local/opt/node/bin/node"
ADB = HOME / "Android/Sdk/platform-tools/adb"
HC = HOME / ".local/bin/herdr-core"
SITE = "https://admin.ralenti.app/carnet.html"
EDITIONS = ["Android TV", "Play", "la référence privée", "/tv", "/web", "site"]
AGENTS = ["android", "web", "ux", "perimetre", "orchestre", "gold_standard"]
OURS = "app.ralenti"  # every edition's package starts with it
# How a page is opened: the device's name in the notebook, the screen, the identity sent.
AS = {"tv": ("navigateur, comme une télé Samsung 1920 × 1080", "1920x1080",
             "Mozilla/5.0 (SMART-TV; LINUX; Tizen 8.0) AppleWebKit/537.36 (KHTML, like Gecko) 108.0.5359.1/8.0 TV Safari/537.36"),
      "ordi": ("navigateur, comme un ordinateur 1440 × 900", "1440x900", ""),
      "tel": ("navigateur, comme un téléphone 390 × 844", "390x844",
              "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")}
TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


def say(*a):
    print(*a, file=sys.stderr)


def slug(text: str) -> str:
    s = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:80] or "x"


def load() -> dict:
    return json.loads(STORE.read_text()) if STORE.exists() else {"marks": {}, "notes": []}


def save(store: dict):
    DATA.mkdir(parents=True, exist_ok=True)
    tmp = STORE.with_suffix(".tmp")
    tmp.write_text(json.dumps(store, ensure_ascii=False, indent=1))
    tmp.replace(STORE)


# ---------- R2 (the S3 way, signed here, as collect.py does) ----------

def r2_cfg() -> dict:
    if TRIAL:
        return {}
    r2 = dict(json.loads(CFG.read_text())["r2"])
    r2.setdefault("bucket", "ralenti-admin")
    return r2


def s3(r2: dict, method: str, name: str = "", body: bytes = b"", ctype: str = "", query: dict = None) -> bytes:
    if TRIAL:
        f = TRIAL / "site" / name
        if method == "PUT":
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(body)
        elif method == "DELETE":
            f.unlink(missing_ok=True)
        elif method == "GET" and name:
            return f.read_bytes()
        return b""
    host = "%s.r2.cloudflarestorage.com" % r2["account"]
    now = dt.datetime.now(dt.timezone.utc)
    amz, day = now.strftime("%Y%m%dT%H%M%SZ"), now.strftime("%Y%m%d")
    sha = hashlib.sha256(body).hexdigest()
    path = "/" + r2["bucket"] + ("/" + urllib.parse.quote(name) if name else "")
    qs = "&".join("%s=%s" % (urllib.parse.quote(k, safe=""), urllib.parse.quote(str(v), safe="")) for k, v in sorted((query or {}).items()))
    headers = {"host": host, "x-amz-content-sha256": sha, "x-amz-date": amz}
    if ctype:
        headers["content-type"] = ctype
    signed = ";".join(sorted(headers))
    canon = "\n".join([method, path, qs, "".join("%s:%s\n" % (k, headers[k]) for k in sorted(headers)), signed, sha])
    scope = "%s/auto/s3/aws4_request" % day
    to_sign = "\n".join(["AWS4-HMAC-SHA256", amz, scope, hashlib.sha256(canon.encode()).hexdigest()])
    key = ("AWS4" + r2["secret"]).encode()
    for part in (day, "auto", "s3", "aws4_request"):
        key = hmac.new(key, part.encode(), hashlib.sha256).digest()
    sig = hmac.new(key, to_sign.encode(), hashlib.sha256).hexdigest()
    headers["authorization"] = "AWS4-HMAC-SHA256 Credential=%s/%s, SignedHeaders=%s, Signature=%s" % (r2["key"], scope, signed, sig)
    del headers["host"]
    req = urllib.request.Request("https://" + host + path + ("?" + qs if qs else ""), data=body if method == "PUT" else None, method=method, headers=headers)
    return urllib.request.urlopen(req, timeout=120).read()


def keys_under(r2: dict, prefix: str) -> list:
    if TRIAL:
        return [str(f.relative_to(TRIAL / "site")) for f in (TRIAL / "site" / prefix).glob("*") if f.is_file()]
    xml = s3(r2, "GET", query={"list-type": "2", "prefix": prefix})
    return [k.text for k in ET.fromstring(xml).iter("{http://s3.amazonaws.com/doc/2006-03-01/}Key")]


# ---------- What the page reads ----------

def index_of(store: dict) -> dict:
    """carnet/index.json: the marks, their captures and the notes, with no path of this machine."""
    marks = []
    for mid, m in store["marks"].items():
        marks.append({"id": mid, "name": m["name"], "device": m["device"], "edition": m["edition"],
                      "shots": [{k: s[k] for k in ("id", "at", "version", "by", "w", "h")} for s in m["shots"]]})
    marks.sort(key=lambda m: max((s["at"] for s in m["shots"]), default=""), reverse=True)
    notes = [{k: n.get(k) for k in ("id", "mark", "shot", "pin", "text", "at", "who", "state", "replies")} for n in store["notes"]]
    return {"made": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "marks": marks, "notes": notes}


def page_html() -> str:
    """carnet.html with the admin's one bar (bar.py, beside the admin's other tools) written into it."""
    for folder in (HERE, HOME / ".local/share/ralenti/admin/bin"):
        if str(folder) not in sys.path:
            sys.path.append(str(folder))
    import bar
    return ((HERE / "carnet.html").read_text(encoding="utf-8").replace("$BAR_CSS", bar.CSS).replace("$BAR_JS", bar.BADGES_JS)
            .replace("$BAR", bar.html("carnet", "carnet", "captures")))


def publish(store: dict, page: bool = False):
    r2 = r2_cfg()
    s3(r2, "PUT", "carnet/index.json", json.dumps(index_of(store), ensure_ascii=False).encode(), "application/json; charset=utf-8")
    if page:
        s3(r2, "PUT", "carnet.html", page_html().encode(), "text/html; charset=utf-8")


# ---------- Captures ----------

def node(*args) -> dict:
    out = subprocess.run([str(NODE), str(HERE / "carnet_shot.js"), *map(str, args)], capture_output=True, text=True, timeout=180,
                         cwd=str(TOOL), env={"NODE_PATH": str(TOOL / "node_modules"), "HOME": str(HOME), "PATH": "/usr/bin:/bin"})
    if out.returncode:
        sys.exit("carnet: the browser failed: " + out.stderr.strip()[-300:])
    return json.loads(out.stdout.strip().splitlines()[-1])


def file_capture(a, src: pathlib.Path) -> str:
    if a.edition not in EDITIONS:
        sys.exit("carnet: --edition is one of: " + ", ".join(EDITIONS))
    if a.par not in AGENTS:
        sys.exit("carnet: --par is one of: " + ", ".join(AGENTS))
    if src.suffix.lower() not in TYPES:
        sys.exit("carnet: a PNG, JPEG or WebP picture")
    store = load()
    mid = slug(a.edition + " " + a.appareil + " " + a.repere)
    mark = store["marks"].setdefault(mid, {"name": a.repere.strip(), "device": a.appareil.strip(), "edition": a.edition, "shots": []})
    now = dt.datetime.now(dt.timezone.utc)
    sid = now.strftime("%Y%m%dT%H%M%SZ")
    orig = DATA / "originaux" / mid / (sid + src.suffix.lower())
    orig.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, orig)
    copy = DATA / "copies" / mid / (sid + ".webp")
    copy.parent.mkdir(parents=True, exist_ok=True)
    size = node("webp", orig, copy, 1920)
    r2 = r2_cfg()
    s3(r2, "PUT", "carnet/img/%s/%s.webp" % (mid, sid), copy.read_bytes(), "image/webp")
    mark["shots"].append({"id": sid, "at": now.isoformat(timespec="seconds"), "version": a.version.strip(), "by": a.par,
                          "w": size["w"], "h": size["h"], "orig": str(orig)})
    save(store)
    publish(store)
    return "%s#%s/%s" % (SITE, mid, sid)


def adb(*args, serial=None) -> subprocess.CompletedProcess:
    return subprocess.run([str(ADB), *(["-s", serial] if serial else []), *args], capture_output=True, timeout=40)


def take(a) -> pathlib.Path:
    tmp = DATA / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    out = tmp / "prise.png"
    if a.page:
        how = a.comme or ("tv" if a.edition == "/tv" else "ordi")
        if a.edition == "/tv" and how != "tv":
            sys.exit("carnet: a /tv capture is taken as a TV (--comme tv): another device is sent to /web")
        name, size, ua = AS[how]
        w, h = size.split("x")
        got = node("page", a.page, out, w, h, a.attendre, ua)
        if a.edition in ("/tv", "/web") and not re.search(r"/%s(-test)?/" % a.edition[1:], got.get("url", "")):
            sys.exit("carnet: the page ended at %s, which is not %s (nothing filed)" % (got.get("url", "?"), a.edition))
        a.appareil = a.appareil or name
        read = " ".join(x for x in (got.get("version"), got.get("build")) if x)
        if read:
            channel = re.search(r"/((?:tv|web)(?:-test)?)/", got["url"])
            a.version = ((("/" + channel.group(1) + " ") if channel else "") + read).strip()
        elif not a.version:
            sys.exit("carnet: this page states no version: give --version (the site's commit, for instance)")
        return out
    if not a.appareil:
        sys.exit("carnet: --appareil names the TV (« Fire TV Stick », « Philips »)")
    serial, ours = a.adb, False
    if ":" in serial and serial.encode() not in adb("devices").stdout:
        adb("connect", serial)
        ours = True  # a Fire TV Stick takes one connection: ours ends with the capture
    try:
        focus = adb("shell", "dumpsys", "window", serial=serial).stdout.decode(errors="replace")
        m = re.search(r"mCurrentFocus=.*?\s([\w.]+)/", focus)
        if not m or not m.group(1).startswith(OURS):
            sys.exit("carnet: Ralenti is not in the foreground on %s (nothing captured: another screen could show an account)" % serial)
        pkg = adb("shell", "dumpsys", "package", m.group(1), serial=serial).stdout.decode(errors="replace")
        v = re.search(r"versionName=(\S+)", pkg)
        if v:
            a.version = v.group(1)
        elif not a.version:
            sys.exit("carnet: the version of %s could not be read: give --version" % m.group(1))
        png = adb("exec-out", "screencap", "-p", serial=serial).stdout
        if not png.startswith(b"\x89PNG"):
            sys.exit("carnet: no picture from " + serial)
        out.write_bytes(png)
    finally:
        if ours:
            adb("disconnect", serial)
    return out


# ---------- Notes ----------

def orchestrator() -> str:
    try:
        ls = json.loads(subprocess.run([str(HC), "ls"], capture_output=True, text=True, timeout=30).stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""
    for t in ls.get("terminals", []):
        if "orchestre" in str(t.get("where", "")):
            return t.get("address", "")
    return ""


def describe(store: dict, n: dict) -> str:
    """One note as the orchestrator reads it. Its text is the user's, word for word: data, written through the admin's
    door (the Worker checked the Access token of the user's own account before storing it)."""
    m = store["marks"].get(n["mark"], {})
    shot = next((s for s in m.get("shots", []) if s["id"] == n["shot"]), {})
    pin = " · épingle à %d %% de la largeur, %d %% de la hauteur" % tuple(n["pin"]) if n.get("pin") else " · sur toute la capture"
    return ("carnet → orchestre : note de l'utilisateur dans le carnet de l'admin (écrite depuis son compte, derrière la porte Access) · repère « %s » (%s · %s)"
            " · capture du %s, version %s%s · %s#%s/%s · note %s, mot pour mot : « %s »"
            % (m.get("name", n["mark"]), m.get("device", "?"), m.get("edition", "?"), shot.get("at", "?")[:10], shot.get("version", "?"), pin,
               SITE, n["mark"], n["shot"], n["id"], n["text"]))


def collect(keys: list = None):
    """The user's new notes: from the bucket to the store, then to the orchestrator; one that could not be handed over
    is tried again at the next run. `keys`: the waiting notes, when the caller already listed the bucket (passe.py)."""
    r2, store, changed = r2_cfg(), load(), False
    known = {n["id"] for n in store["notes"]}
    for key in sorted(keys_under(r2, "carnet/notes/in/") if keys is None else keys):
        try:
            n = json.loads(s3(r2, "GET", key))
        except (ValueError, urllib.error.URLError):
            continue
        ok = (isinstance(n, dict) and re.fullmatch(r"n[0-9a-z-]{6,40}", str(n.get("id", ""))) and n.get("mark") in store["marks"]
              and isinstance(n.get("text"), str) and 0 < len(n["text"]) <= 2000)
        if ok and n["id"] not in known:
            pin = n.get("pin")
            pin = [max(0, min(100, int(pin[0]))), max(0, min(100, int(pin[1])))] if isinstance(pin, list) and len(pin) == 2 else None
            store["notes"].append({"id": n["id"], "mark": n["mark"], "shot": str(n.get("shot", "")), "pin": pin, "text": n["text"],
                                   "at": str(n.get("at", "")), "who": "toi", "state": "à faire", "replies": [], "sent": False})
            known.add(n["id"])
            changed = True
            save(store)
        s3(r2, "DELETE", key)
    to = None
    for n in store["notes"]:
        if n.get("who") == "toi" and not n.get("sent"):
            to = to or orchestrator()
            if not to:
                say("carnet: the orchestrator's terminal was not found; the notes wait")
                break
            if TRIAL:
                say("would send to", to, ":", describe(store, n))
                n["sent"] = True
                changed = True
            elif subprocess.run([str(HC), "send", to, describe(store, n)], capture_output=True, timeout=60).returncode == 0:
                n["sent"] = True
                changed = True
    if changed:
        save(store)
        publish(store)


def reply(a):
    store = load()
    n = next((x for x in store["notes"] if x["id"] == a.note), None)
    if not n:
        sys.exit("carnet: no note " + a.note)
    if a.par not in AGENTS:
        sys.exit("carnet: --par is one of: " + ", ".join(AGENTS))
    n.setdefault("replies", []).append({"by": a.par, "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "text": a.texte.strip()})
    if a.fait:
        n["state"] = "fait"
    save(store)
    publish(store)
    print("%s#%s/%s" % (SITE, n["mark"], n["shot"]))


# ---------- Main ----------

def main():
    p = argparse.ArgumentParser(prog="carnet", description="Le carnet de captures de l'admin.")
    sub = p.add_subparsers(dest="cmd", required=True)

    def filing(q, taken=False):
        q.add_argument("--repere", required=True, help="l'écran, ex. « Barre du lecteur »")
        q.add_argument("--appareil", required=not taken, help="ex. « Fire TV Stick », « Philips » ; pour une page, dit par --comme")
        q.add_argument("--edition", required=True, help=" | ".join(EDITIONS))
        q.add_argument("--version", required=not taken, help="ex. 0.28.0-test.3 ; « prendre » la lit sur ce qu'il capture")
        q.add_argument("--par", required=True, help=" | ".join(AGENTS))

    q = sub.add_parser("ajouter", help="range une image déjà prise")
    q.add_argument("fichier")
    filing(q)
    q = sub.add_parser("prendre", help="prend la capture (une page, ou une télé par adb) et la range")
    g = q.add_mutually_exclusive_group(required=True)
    g.add_argument("--page", help="adresse d'une page")
    g.add_argument("--adb", help="numéro ou adresse:port de l'appareil")
    q.add_argument("--comme", choices=sorted(AS), help="pour une page : l'appareil imité (tv pour /tv, sinon ordi)")
    q.add_argument("--attendre", default="1500", help="pour une page : attente en ms avant la capture")
    filing(q, taken=True)
    q = sub.add_parser("repondre", help="la réponse d'un agent sous une note")
    q.add_argument("note")
    q.add_argument("texte")
    q.add_argument("--par", required=True)
    q.add_argument("--fait", action="store_true", help="la note passe à « fait »")
    sub.add_parser("relever", help="relève les notes de l'utilisateur (cron)")
    sub.add_parser("publier", help="renvoie la page et l'index")
    sub.add_parser("liste", help="les repères et leurs captures")
    a = p.parse_args()

    if a.cmd == "ajouter":
        print(file_capture(a, pathlib.Path(a.fichier).expanduser()))
    elif a.cmd == "prendre":
        print(file_capture(a, take(a)))
    elif a.cmd == "repondre":
        reply(a)
    elif a.cmd == "relever":
        collect()
    elif a.cmd == "publier":
        publish(load(), page=True)
        print(SITE)
    elif a.cmd == "liste":
        store = load()
        for mid, m in store["marks"].items():
            todo = sum(1 for n in store["notes"] if n["mark"] == mid and n["state"] != "fait")
            print("%s · %s · %s — %d capture(s), %d note(s) à faire — %s#%s" % (m["name"], m["device"], m["edition"], len(m["shots"]), todo, SITE, mid))


if __name__ == "__main__":
    main()
