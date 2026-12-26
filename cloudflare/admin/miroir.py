#!/usr/bin/env python3
"""The admin's local mirror: what the private store serves behind the door, copied to a private folder of this machine
and shown on 127.0.0.1 only, so that an agent can look at the admin in a headless browser (the user, 23 Dec 2026, to
« qu'un agent puisse voir l'admin, qu'il ne soit pas coincé derrière Cloudflare »: the local mirror, no token).

    miroir.py sync      copy what changed in the store to the mirror folder, drop what left it
    miroir.py serve     show the folder on http://127.0.0.1:8790/ (reading only: any writing is refused)

The folder (~/.local/share/ralenti/admin/miroir/) is outside every repository. Nothing new leaves the machine and no
new key exists: the store is read with the key the carnet tool already uses, which is never shown. The user's notes
still waiting to be collected (…/notes/in/) are not copied: they are his words to the tools, not pages.
A capture of the mirror shows the admin's figures: it goes to the carnet only, never into a repository.
"""
import functools
import http.server
import json
import pathlib
import sys
import xml.etree.ElementTree as ET

HOME = pathlib.Path.home()
sys.path.insert(0, str(HOME / ".local/share/ralenti/carnet/bin"))
DIR = HOME / ".local/share/ralenti/admin/miroir"
STATE = DIR / ".etat.json"
HOST, PORT = "127.0.0.1", 8790
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"


def listing(carnet, r2: dict) -> dict:
    """Every key of the store with its ETag, a thousand at a time."""
    out, token = {}, None
    while True:
        q = {"list-type": "2"}
        if token:
            q["continuation-token"] = token
        root = ET.fromstring(carnet.s3(r2, "GET", query=q))
        for c in root.iter(NS + "Contents"):
            out[c.find(NS + "Key").text] = c.find(NS + "ETag").text
        token = root.findtext(NS + "NextContinuationToken")
        if not token:
            return out


def kept(key: str) -> bool:
    return "/notes/in/" not in key and not key.startswith(".") and ".." not in key


def sync(listed: dict = None, fresh=()):
    """`listed`: the bucket's listing when the caller already has it (passe.py lists once for every task); `fresh`: the
    keys written since that listing, copied again whatever their mark says."""
    import carnet
    r2 = carnet.r2_cfg()
    DIR.mkdir(parents=True, exist_ok=True)
    DIR.chmod(0o700)
    old = json.loads(STATE.read_text()) if STATE.exists() else {}
    now = {k: e for k, e in (listing(carnet, r2) if listed is None else listed).items() if kept(k)}
    now.update({k: None for k in fresh if kept(k)})  # no mark kept: the next pass reads its new one and copies it once more
    got = gone = 0
    for key, etag in now.items():
        f = DIR / key
        if etag is not None and old.get(key) == etag and f.exists():
            continue
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(carnet.s3(r2, "GET", key))
        got += 1
    for key in set(old) - set(now):
        (DIR / key).unlink(missing_ok=True)
        gone += 1
    STATE.write_text(json.dumps(now))
    if got or gone:
        print("miroir:", len(now), "files,", got, "copied,", gone, "dropped")


class Reader(http.server.SimpleHTTPRequestHandler):
    """Reading only. The admin's two writing addresses answer 405 here: an agent cannot write in the user's place."""

    def do_POST(self):
        self.send_error(405, "the mirror only reads: notes are written behind the door, by the user")

    do_PUT = do_DELETE = do_PATCH = do_POST

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404)

    def send_head(self):
        if "/." in self.path:  # the state file is not a page
            self.send_error(404)
            return None
        return super().send_head()

    def log_message(self, *a):
        pass


def serve():
    DIR.mkdir(parents=True, exist_ok=True)
    http.server.ThreadingHTTPServer((HOST, PORT), functools.partial(Reader, directory=str(DIR))).serve_forever()


if __name__ == "__main__":
    {"sync": sync, "serve": serve}[sys.argv[1] if len(sys.argv) > 1 else "sync"]()
