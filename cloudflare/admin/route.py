#!/usr/bin/env python3
"""The user's answers on the roadmap, in the private admin (the user, 22 Dec 2026: « un espace de commentaire où je
peux répondre directement dans admin à des éléments de la feuille de route »). UX's mock-up: ux/maquettes/
route-commentaires. One thread per subject, hung on the roadmap's « Titre » column.

    route relever                  the user's new notes, read from the private bucket and handed to the orchestrator,
                                   word for word (cron, 5 min, after the notebook's)
    route repondre NOTE "texte"    the orchestrator's answer under a note; shows in the admin at once
    route renommer ANCIEN NOUVEAU  a subject's title changed in the roadmap: its thread follows (two titles, as written)
    route liste                    the threads
    route publier                  sends the index again

The same pipes as the capture notebook (carnet.py, whose storage code this uses): the page POSTs a note to the Worker,
which checks the Access token of the user's one account and writes it to a key it makes itself (route/notes/in/); this
tool reads it, keeps it in ~/.local/share/ralenti/route/route.json and hands it to the orchestrator. A note is data:
it was written through the admin's door, and only the orchestrator decides what follows. A note sent as « décision »
is the user's decision in his words; a « remarque » starts nothing.

Nothing of it goes into the repository. The R2 key is read from ~/.config/ralenti/admin.json and never printed. A
thread whose subject left the open sections (it went to « Fait ») stays 30 days, read only, then leaves the index.
"""
import argparse
import datetime as dt
import json
import os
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
import carnet  # noqa: E402  the bucket, the trial mode (CARNET_ESSAI), the orchestrator's address
import collect  # noqa: E402  the roadmap, as the admin page reads it
import page  # noqa: E402  a subject's title, as the admin page writes it
import reseaux  # noqa: E402  what the user did with an X draft comes through the same door

DATA = carnet.TRIAL / "data" if carnet.TRIAL else HOME / ".local/share/ralenti/route"
STORE = DATA / "route.json"
KEEP_DAYS = 30
KINDS = {"decision": "DÉCISION", "remarque": "remarque"}


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def load() -> dict:
    return json.loads(STORE.read_text()) if STORE.exists() else {"notes": [], "closed": {}, "titles": {}}


def save(store: dict):
    DATA.mkdir(parents=True, exist_ok=True)
    tmp = STORE.with_suffix(".tmp")
    tmp.write_text(json.dumps(store, ensure_ascii=False, indent=1))
    tmp.replace(STORE)


def subjects(today: dt.date) -> dict:
    """{thread key: title} of the roadmap's open subjects (every section but « Fait »), as page.py names them.
    None when the roadmap could not be read: nothing is closed on a missing file."""
    road = collect.roadmap(today)
    if not road.get("sections"):
        return None
    out = {}
    for s in road["sections"]:
        if s["title"].startswith("Fait") or "Sujet" not in s["columns"]:
            continue
        for r in s["rows"]:
            row = dict(zip(s["columns"], r))
            title = page.subject_title(row)
            out.setdefault(page.topic(title), title)
    return out


def index_of(store: dict, today: dt.date) -> dict:
    """route/index.json, what the admin page reads: the threads, the user's notes and the orchestrator's answers."""
    threads = {}
    for n in store["notes"]:
        closed = store["closed"].get(n["topic"])
        if closed and (today - dt.date.fromisoformat(closed)).days > KEEP_DAYS:
            continue
        t = threads.setdefault(n["topic"], {"title": store["titles"].get(n["topic"], n["title"]), "closed": closed, "notes": []})
        t["notes"].append({"id": n["id"], "at": n["at"], "kind": n["kind"], "text": n["text"], "read": n.get("read"),
                           "replies": n.get("replies", [])})
    return {"made": now(), "threads": threads}


def publish(store: dict):
    carnet.s3(carnet.r2_cfg(), "PUT", "route/index.json",
              json.dumps(index_of(store, dt.date.today()), ensure_ascii=False).encode(), "application/json; charset=utf-8")


def describe(n: dict, title: str, known: bool) -> str:
    """One note as the orchestrator reads it. Its text is the user's, word for word."""
    return ("route → orchestre : réponse de l'utilisateur sur la feuille de route, dans l'admin (écrite depuis son compte, derrière la porte Access)"
            " · sujet « %s »%s · %s, mot pour mot : « %s » · pour lui répondre sous sa note : route repondre %s \"texte\""
            % (title, "" if known else " (titre introuvable dans les sections ouvertes de la feuille de route)", KINDS[n["kind"]], n["text"], n["id"]))


def collect_notes(keys: list = None):
    """The user's new notes: from the bucket to the store, then to the orchestrator; one that could not be handed over
    is tried again at the next run. Then the threads whose subject left the open sections are closed.
    `keys`: the waiting notes, when the caller already listed the bucket (passe.py)."""
    r2, store, changed = carnet.r2_cfg(), load(), False
    known = {n["id"] for n in store["notes"]}
    for key in sorted(carnet.keys_under(r2, "route/notes/in/") if keys is None else keys):
        try:
            n = json.loads(carnet.s3(r2, "GET", key))
        except (ValueError, urllib.error.URLError):
            continue
        ok = (isinstance(n, dict) and re.fullmatch(r"r[0-9a-z-]{6,40}", str(n.get("id", "")))
              and re.fullmatch(r"[a-z0-9-]{1,80}", str(n.get("topic", ""))) and n.get("kind") in KINDS
              and isinstance(n.get("text"), str) and 0 < len(n["text"]) <= 2000)
        if ok and reseaux.x_note(n["topic"], n["text"], str(n.get("at", ""))):
            carnet.s3(r2, "DELETE", key)  # a tap on an X draft (opened, published, set aside): kept beside the drafts, not a note
            continue
        if ok and n["id"] not in known:
            store["notes"].append({"id": n["id"], "topic": n["topic"], "title": str(n.get("title", ""))[:200], "kind": n["kind"],
                                   "text": n["text"], "at": str(n.get("at", "")), "replies": [], "sent": False})
            known.add(n["id"])
            changed = True
            save(store)
        carnet.s3(r2, "DELETE", key)
    today = dt.date.today()
    live = subjects(today)
    if live is not None:
        for topic in {n["topic"] for n in store["notes"]}:
            if topic in live:
                changed |= store["closed"].pop(topic, None) is not None or store["titles"].get(topic) != live[topic]
                store["titles"][topic] = live[topic]
            elif topic.startswith("reseaux-"):
                pass  # the « Réseaux » view's own thread: not a roadmap row, and never closed
            elif topic not in store["closed"]:
                store["closed"][topic] = today.isoformat()
                changed = True
    to = None
    for n in store["notes"]:
        if n.get("sent"):
            continue
        to = to or carnet.orchestrator()
        if not to:
            carnet.say("route: the orchestrator's terminal was not found; the notes wait")
            break
        text = describe(n, store["titles"].get(n["topic"]) or n["title"] or n["topic"], live is None or n["topic"] in live or n["topic"].startswith("reseaux-"))
        if carnet.TRIAL:
            carnet.say("would send to", to, ":", text)
        elif subprocess.run([str(carnet.HC), "send", to, text], capture_output=True, timeout=60).returncode != 0:
            continue
        n["sent"], n["read"] = True, now()
        changed = True
    if changed:
        save(store)
        publish(store)


REMIND_AFTER = 2 * 3600  # seconds a note may wait for its answer before the orchestrator is told, once
LATE = DATA / "echeances.json"  # the late rows already told to the orchestrator


def tell(to: str, text: str) -> bool:
    if carnet.TRIAL:
        carnet.say("would send to", to, ":", text)
        return True
    return subprocess.run([str(carnet.HC), "send", to, text], capture_output=True, timeout=60).returncode == 0


def remind():
    """The admin writes to the orchestrator by itself (the user, 24 Dec 2026, « oui » to « Admin : rappels à
    l'orchestrateur »): ONE reminder for a note handed over two hours ago and still without an answer, and one message
    when a roadmap row's date passes. Only this machine's files are written: nothing goes to the store."""
    store, to, changed = load(), None, False
    for n in store["notes"]:
        if not n.get("read") or n.get("replies") or n.get("reminded") or n["topic"] in store["closed"]:
            continue
        if (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(n["read"])).total_seconds() < REMIND_AFTER:
            continue
        to = to or carnet.orchestrator()
        if not to:
            return
        if tell(to, "route → orchestre : RAPPEL, une seule fois. Une note de l'utilisateur attend ta réponse depuis plus de 2 h"
                    " (reçue le %s UTC) · sujet « %s » · %s, mot pour mot : « %s » · l'admin l'affiche « sans réponse » · pour lui répondre"
                    " sous sa note : route repondre %s \"texte\""
                    % (n["read"][:16].replace("T", " à "), store["titles"].get(n["topic"]) or n["title"] or n["topic"], KINDS[n["kind"]], n["text"], n["id"])):
            n["reminded"], changed = now(), True
    if changed:
        save(store)
    road = collect.roadmap(dt.date.today())
    if not road.get("sections"):
        return
    late = {"%s|%s" % (page.subject_title(x["row"]), x["due"]): x for x in road["late"]}
    if not LATE.exists():  # the first pass: the rows late today are known, the admin shows them
        told = sorted(late)
    else:
        told = json.loads(LATE.read_text())
        new = [k for k in late if k not in told]
        if new:
            to = to or carnet.orchestrator()
            lines = " ; ".join("« %s » (échéance %s, section « %s », qui : %s)" % (page.subject_title(late[k]["row"]), late[k]["due"], late[k]["section"],
                                                                               late[k]["row"].get("Qui") or late[k]["row"].get("Par") or "?") for k in new)
            if not (to and tell(to, "route → orchestre : échéance passée dans la feuille de route, dit une seule fois par ligne : %s. L'admin "
                                    "l'affiche « en retard » ; ferme la ligne, déplace sa date ou relance qui la tient." % lines)):
                return
        told = sorted(set(k for k in told if k in late) | set(new))
        if told == json.loads(LATE.read_text()):
            return
    DATA.mkdir(parents=True, exist_ok=True)
    LATE.write_text(json.dumps(told, ensure_ascii=False, indent=1))


def reply(a):
    store = load()
    n = next((x for x in store["notes"] if x["id"] == a.note), None)
    if not n:
        sys.exit("route: no note " + a.note)
    if not a.texte.strip():
        sys.exit("route: an empty answer")
    n.setdefault("replies", []).append({"at": now(), "text": a.texte.strip()})
    save(store)
    publish(store)
    print("https://admin.ralenti.app/#route · sujet « %s »" % (store["titles"].get(n["topic"]) or n["title"]))


def rename(a):
    store = load()
    old, new = page.topic(a.ancien), page.topic(a.nouveau)
    notes = [n for n in store["notes"] if n["topic"] == old]
    if not notes:
        sys.exit("route: no thread under « %s »" % a.ancien)
    for n in notes:
        n["topic"], n["title"] = new, a.nouveau
    store["titles"][new] = a.nouveau
    store["titles"].pop(old, None)
    store["closed"].pop(old, None)
    save(store)
    publish(store)
    print("%d note(s) → « %s »" % (len(notes), a.nouveau))


def main():
    p = argparse.ArgumentParser(prog="route", description="Les réponses de l'utilisateur sur la feuille de route, dans l'admin.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("relever", help="relève les notes de l'utilisateur (cron)")
    q = sub.add_parser("repondre", help="la réponse de l'orchestre sous une note")
    q.add_argument("note")
    q.add_argument("texte")
    q = sub.add_parser("renommer", help="le titre d'un sujet a changé : son fil le suit")
    q.add_argument("ancien")
    q.add_argument("nouveau")
    sub.add_parser("liste", help="les fils")
    sub.add_parser("publier", help="renvoie l'index")
    a = p.parse_args()
    if a.cmd == "relever":
        collect_notes()
    elif a.cmd == "repondre":
        reply(a)
    elif a.cmd == "renommer":
        rename(a)
    elif a.cmd == "publier":
        publish(load())
    else:
        store = load()
        for n in store["notes"]:
            print("%s · %s · « %s » · %s : %s%s" % (n["id"], n["at"][:16], store["titles"].get(n["topic"]) or n["title"], KINDS[n["kind"]],
                                                   n["text"][:90], " · %d réponse(s)" % len(n["replies"]) if n.get("replies") else ""))


if __name__ == "__main__":
    main()
