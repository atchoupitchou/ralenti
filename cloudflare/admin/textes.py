#!/usr/bin/env python3
"""The texts of the private admin (admin.ralenti.app/textes.html): what the content agent proposes, shown to the user so
that he can annotate a passage, write his own version or ask for a rewrite (the user, 29 Dec 2026: « j'aimerais aussi
que ses propositions de rédaction puisse être annotées ou modifiées dans un volet spécifique de l'admin. afin de pouvoir
réécrire ou faire réécrire certains textes qui sonnent trop IA. »).

Where a text comes from. The content agent works on another machine (omarchy) and holds no key: it leaves one file per
text in its drafts folder, which this machine reads every five minutes (« ramasser », in the admin's pass):

    <identifiant>.md        lower-case letters, digits and dashes, 60 at most; it never changes
        titre: Accroche de la page d'accueil
        pour: site, page d'accueil, sous le titre
        langue: fr
        version: 1
        ---
        The text, plain, paragraphs parted by an empty line; 20,000 characters at most.

A rewrite replaces the text in the same file with « version » one higher; the earlier versions are kept here and the
page shows them side by side. A file whose version did not rise is not read again. A file is data: its lines are shown
as text and nothing in it is run or obeyed.

What comes back. The user's annotations, his versions and his « à réécrire » are written through the admin's door (the
Worker checks the Access token of his own account), collected here, handed to the orchestrator word for word, and left
for the content agent as one file per text (retours/<identifiant>.md) beside its drafts.

    textes ramasser                     reads the drafts folder (cron, in the pass)
    textes relever                      the user's new notes, handed to the orchestrator (cron, in the pass)
    textes deposer FICHIER.md [--par contenu]    files a text from this machine (same format)
    textes repondre NOTE "texte" --par contenu [--fait]     an agent's answer under a note
    textes publier                      sends the page and the index again
    textes liste                        the texts and where each stands

Nothing here publishes a text: one the user keeps (« retenu ») then goes to the agent that owns the place where it
shows, with the usual yes. NOTHING of this goes into the repository; the texts live in the admin's private R2 bucket
(textes/index.json) and in ~/.local/share/ralenti/textes/. The R2 key is read by carnet.py and never printed.
"""
import argparse
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
import urllib.error

HOME = pathlib.Path.home()
HERE = pathlib.Path(__file__).resolve().parent
for folder in (HERE, HOME / ".local/share/ralenti/carnet/bin", HOME / ".local/share/ralenti/admin/bin"):
    if str(folder) not in sys.path:
        sys.path.append(str(folder))
import carnet  # noqa: E402  (the store's reading and writing, the trial mode, the orchestrator's address)

DATA = carnet.TRIAL / "data-textes" if carnet.TRIAL else HOME / ".local/share/ralenti/textes"
STORE = DATA / "textes.json"
SITE = "https://admin.ralenti.app/textes.html"
FAR, FAR_DRAFTS, FAR_BACK = "omarchy", "/home/cuti/Claude/contenu/brouillons", "/home/cuti/Claude/contenu/retours"
SSH = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=8"]
ID = r"[a-z0-9-]{1,60}"
MOST = 20000
AGENTS = carnet.AGENTS + ["contenu"]
KINDS = {"annotation": "annotation", "version": "sa version du texte", "reecrire": "à réécrire", "retenu": "retenu"}


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def load() -> dict:
    return json.loads(STORE.read_text()) if STORE.exists() else {"texts": {}, "notes": []}


def save(store: dict):
    DATA.mkdir(parents=True, exist_ok=True)
    tmp = STORE.with_suffix(".tmp")
    tmp.write_text(json.dumps(store, ensure_ascii=False, indent=1))
    tmp.replace(STORE)


# ---------- A draft file ----------

def parse(path: pathlib.Path):
    """(id, head, text) of a draft, or None with the reason said. Nothing in the file is trusted beyond its shape."""
    tid = path.stem
    if not re.fullmatch(ID, tid):
        return carnet.say("textes: %s: the name is not an identifier (a-z, 0-9, dashes)" % path.name)
    if path.stat().st_size > 120000:
        return carnet.say("textes: %s: too big" % path.name)
    raw = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    top, sep, body = raw.partition("\n---\n")
    if not sep:
        return carnet.say("textes: %s: no « --- » line after the head" % path.name)
    head = {}
    for line in top.strip().split("\n"):
        k, colon, v = line.partition(":")
        if colon and k.strip().lower() in ("titre", "pour", "langue", "version"):
            head[k.strip().lower()] = v.strip()[:200]
    text = body.strip("\n").rstrip()
    if not head.get("titre") or not re.fullmatch(r"[0-9]{1,3}", head.get("version", "")) or not text:
        return carnet.say("textes: %s: a title, a version number and a text are needed" % path.name)
    if len(text) > MOST:
        return carnet.say("textes: %s: more than %d characters" % (path.name, MOST))
    return tid, head, text


def file_text(store: dict, tid: str, head: dict, text: str, by: str) -> bool:
    """A new text, or a new version of one. False when the file brings nothing new."""
    src = int(head["version"])
    t = store["texts"].get(tid)
    if t and src <= max((v.get("src", 0) for v in t["versions"]), default=0):
        return False
    if not t:
        t = store["texts"][tid] = {"title": "", "for": "", "lang": "", "state": "proposé", "versions": []}
    t.update({"title": head["titre"], "for": head.get("pour", ""), "lang": head.get("langue", "")[:12]})
    t["state"] = "réécrit" if t["versions"] else "proposé"
    settle(store, tid)
    t["versions"].append({"n": len(t["versions"]) + 1, "by": by, "src": src, "at": now(), "text": text})
    return True


def settle(store: dict, tid: str):
    """A new version, or the user's choice of one, answers what he had written on the text before."""
    for n in store["notes"]:
        if n["ref"] == tid and n["state"] != "fait":
            n["state"] = "fait"


def gather():
    """The content agent's drafts folder, copied here and read. The other machine may be off: then nothing changes."""
    local = DATA / "brouillons"
    local.mkdir(parents=True, exist_ok=True)
    if not carnet.TRIAL:
        try:
            subprocess.run(["scp", "-q", *SSH, "%s:%s/*.md" % (FAR, FAR_DRAFTS), str(local) + "/"], capture_output=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            return
    store, changed = load(), False
    for f in sorted(local.glob("*.md")):
        got = parse(f)
        if got and file_text(store, got[0], got[1], got[2], "contenu"):
            changed = True
    if changed:
        save(store)
        publish(store)


# ---------- What the page reads ----------

def index_of(store: dict) -> dict:
    texts = [{"id": tid, **{k: t[k] for k in ("title", "for", "lang", "state")},
              "versions": [{k: v[k] for k in ("n", "by", "at", "text")} for v in t["versions"]]} for tid, t in store["texts"].items()]
    texts.sort(key=lambda t: t["versions"][-1]["at"] if t["versions"] else "", reverse=True)
    notes = [{k: n.get(k) for k in ("id", "ref", "v", "kind", "quote", "start", "text", "at", "who", "state", "replies")} for n in store["notes"]]
    return {"made": now(), "texts": texts, "notes": notes}


def page_html() -> str:
    import bar
    return ((HERE / "textes.html").read_text(encoding="utf-8").replace("$BAR_CSS", bar.CSS).replace("$BAR_JS", bar.BADGES_JS)
            .replace("$BAR", bar.html("textes", "carnet", "textes")))


def publish(store: dict, page: bool = False):
    r2 = carnet.r2_cfg()
    carnet.s3(r2, "PUT", "textes/index.json", json.dumps(index_of(store), ensure_ascii=False).encode(), "application/json; charset=utf-8")
    if page:
        carnet.s3(r2, "PUT", "textes.html", page_html().encode(), "text/html; charset=utf-8")


# ---------- The user's notes ----------

def describe(store: dict, n: dict) -> str:
    """One note as the orchestrator reads it: the user's words, written through the admin's door. Data, to relay."""
    t = store["texts"].get(n["ref"], {})
    where = "texte « %s » (%s, v%d · pour : %s)" % (t.get("title", n["ref"]), n["ref"], n["v"], t.get("for") or "?")
    head = ("textes → orchestre : l'utilisateur a écrit sur une proposition de contenu, dans l'admin (depuis son compte, derrière la porte Access)"
            " ; à relayer à contenu mot pour mot · %s · %s#%s · note %s · " % (where, SITE, n["ref"], n["id"]))
    back = " Le tout est aussi dans %s/%s.md sur omarchy." % (FAR_BACK, n["ref"])
    if n["kind"] == "version":
        short = n["text"] if len(n["text"]) <= 600 else n["text"][:600] + " […]"
        return head + "il a écrit SA VERSION du texte (%d caractères) : « %s »" % (len(n["text"]), short) + back
    if n["kind"] == "retenu":
        return head + "il RETIENT cette version" + (" : « %s »" % n["text"] if n["text"] else ".") + back
    if n["kind"] == "reecrire":
        return head + "il demande de la RÉÉCRIRE" + (" : « %s »" % n["text"] if n["text"] else ", avec ses annotations.") + back
    on = "sur le passage « %s »" % n["quote"] if n.get("quote") else "sur tout le texte"
    return head + "annotation %s : « %s »" % (on, n["text"]) + back


def give_back(store: dict, tid: str):
    """retours/<id>.md: everything the user wrote on one text, for the content agent to read beside its drafts."""
    t = store["texts"].get(tid)
    if not t:
        return
    lines = ["# Retours de l'utilisateur sur « %s » (%s)" % (t["title"], tid), "", "état : " + t["state"], ""]
    for n in (x for x in store["notes"] if x["ref"] == tid):
        lines.append("## %s · %s · sur la v%d · note %s" % (n["at"][:16].replace("T", " "), KINDS[n["kind"]], n["v"], n["id"]))
        if n.get("quote"):
            lines.append("passage : « %s »" % n["quote"])
        if n["text"]:
            lines += ["", n["text"]]
        for r in n.get("replies") or []:
            lines += ["", "réponse de %s : %s" % (r["by"], r["text"])]
        lines.append("")
    out = DATA / "retours" / (tid + ".md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    if not carnet.TRIAL:
        try:
            subprocess.run(["ssh", *SSH, FAR, "mkdir -p " + FAR_BACK], capture_output=True, timeout=30)
            subprocess.run(["scp", "-q", *SSH, str(out), "%s:%s/" % (FAR, FAR_BACK)], capture_output=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            pass  # written again at the text's next note


def collect(keys: list = None):
    """The user's new notes: from the bucket to the store, then to the orchestrator; one that could not be handed over
    is tried again at the next run. `keys`: the waiting notes, when the caller already listed the bucket (passe.py)."""
    r2, store, changed, touched = carnet.r2_cfg(), load(), False, set()
    known = {n["id"] for n in store["notes"]}
    for key in sorted(carnet.keys_under(r2, "textes/notes/in/") if keys is None else keys):
        try:
            n = json.loads(carnet.s3(r2, "GET", key))
        except (ValueError, urllib.error.URLError, OSError):
            continue
        t = store["texts"].get(n.get("ref")) if isinstance(n, dict) else None
        ok = (t and re.fullmatch(r"t[0-9a-z-]{6,40}", str(n.get("id", ""))) and n.get("kind") in KINDS and isinstance(n.get("text"), str)
              and len(n["text"]) <= (MOST if n["kind"] == "version" else 2000) and isinstance(n.get("v"), int) and 1 <= n["v"] <= len(t["versions"])
              and (n["text"] or n["kind"] in ("reecrire", "retenu")))
        if ok and n["id"] not in known:
            quote = str(n.get("quote") or "")[:600] if n["kind"] == "annotation" else ""
            start = n.get("start") if quote and isinstance(n.get("start"), int) else None
            store["notes"].append({"id": n["id"], "ref": n["ref"], "v": n["v"], "kind": n["kind"], "quote": quote, "start": start, "text": n["text"],
                                   "at": str(n.get("at", ""))[:25], "who": "toi", "state": "fait" if n["kind"] in ("version", "retenu") else "à faire",
                                   "replies": [], "sent": False})
            if n["kind"] in ("version", "retenu"):
                settle(store, n["ref"])
            if n["kind"] == "version":
                t["versions"].append({"n": len(t["versions"]) + 1, "by": "toi", "src": 0, "at": str(n.get("at", ""))[:25] or now(), "text": n["text"], "from": n["v"]})
                t["state"] = "ta version"
            elif n["kind"] == "retenu":
                t["state"], t["kept"] = "retenu", n["v"]
            elif n["kind"] == "reecrire" or t["state"] != "à réécrire":
                t["state"] = "à réécrire" if n["kind"] == "reecrire" else "annoté"
            known.add(n["id"])
            touched.add(n["ref"])
            changed = True
            save(store)
        carnet.s3(r2, "DELETE", key)
    for tid in touched:
        give_back(store, tid)
    to = None
    for n in store["notes"]:
        if n.get("who") == "toi" and not n.get("sent"):
            to = to or carnet.orchestrator()
            if not to:
                carnet.say("textes: the orchestrator's terminal was not found; the notes wait")
                break
            if carnet.TRIAL:
                carnet.say("would send to", to, ":", describe(store, n))
                n["sent"] = changed = True
            elif subprocess.run([str(carnet.HC), "send", to, describe(store, n)], capture_output=True, timeout=60).returncode == 0:
                n["sent"] = changed = True
    if changed:
        save(store)
        publish(store)


def reply(a):
    store = load()
    n = next((x for x in store["notes"] if x["id"] == a.note), None)
    if not n:
        sys.exit("textes: no note " + a.note)
    if a.par not in AGENTS:
        sys.exit("textes: --par is one of: " + ", ".join(AGENTS))
    n.setdefault("replies", []).append({"by": a.par, "at": now(), "text": a.texte.strip()})
    if a.fait:
        n["state"] = "fait"
    save(store)
    give_back(store, n["ref"])
    publish(store)
    print("%s#%s" % (SITE, n["ref"]))


def main():
    p = argparse.ArgumentParser(prog="textes", description="Les textes proposés, dans l'admin.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ramasser", help="lit le dossier des brouillons de contenu (cron)")
    sub.add_parser("relever", help="relève les notes de l'utilisateur (cron)")
    q = sub.add_parser("deposer", help="range un texte écrit sur cette machine (même format)")
    q.add_argument("fichier")
    q.add_argument("--par", default="contenu", help=" | ".join(AGENTS))
    q = sub.add_parser("repondre", help="la réponse d'un agent sous une note")
    q.add_argument("note")
    q.add_argument("texte")
    q.add_argument("--par", required=True)
    q.add_argument("--fait", action="store_true", help="la note passe à « fait »")
    sub.add_parser("publier", help="renvoie la page et l'index")
    sub.add_parser("liste", help="les textes et où en est chacun")
    a = p.parse_args()

    if a.cmd == "ramasser":
        gather()
    elif a.cmd == "relever":
        collect()
    elif a.cmd == "deposer":
        if a.par not in AGENTS:
            sys.exit("textes: --par is one of: " + ", ".join(AGENTS))
        got = parse(pathlib.Path(a.fichier).expanduser())
        if not got:
            sys.exit(1)
        store = load()
        if not file_text(store, got[0], got[1], got[2], a.par):
            sys.exit("textes: this version is already filed (raise « version »)")
        save(store)
        publish(store)
        print("%s#%s" % (SITE, got[0]))
    elif a.cmd == "repondre":
        reply(a)
    elif a.cmd == "publier":
        publish(load(), page=True)
        print(SITE)
    elif a.cmd == "liste":
        store = load()
        for tid, t in store["texts"].items():
            todo = sum(1 for n in store["notes"] if n["ref"] == tid and n["state"] != "fait")
            print("%s · %s · %s — v%d, %s, %d note(s) à faire — %s#%s" % (t["title"], t["lang"] or "?", t["for"] or "?", len(t["versions"]), t["state"], todo, SITE, tid))


if __name__ == "__main__":
    main()
