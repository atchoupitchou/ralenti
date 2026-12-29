#!/usr/bin/env python3
"""The admin's pass, every five minutes: ONE listing of the private store for every task (the user, 24 Dec 2026, Q7:
« oui, les 3 ensemble »). Before, the notebook's notes, the roadmap's notes and the mirror each listed the store:
about 860 listings a day, counted by Cloudflare as writes; now 288.

    1. the user's notes on the captures      (carnet.collect)
    2. the user's notes on the roadmap       (route.collect_notes)
    2b. the orchestrator told, once          (route.remind: a note two hours without an answer, a row whose date passed)
    2c. the texts proposed by the content agent (textes.gather: its drafts folder on the other machine, no listing;
                                              textes.collect: what the user wrote on them)
    3. the roadmap, if its file changed, and the X drafts, if UX added one or the user answered one
                                             (collect.refresh_roadmap: one page written per change, no measure asked again)
    4. the local mirror                      (miroir.sync, with what 1 to 3 just wrote)

A task that fails does not stop the others; it is tried again at the next pass. No key is printed.
"""
import pathlib
import sys
import traceback

HOME = pathlib.Path.home()
HERE = pathlib.Path(__file__).resolve().parent
for folder in (HERE, HOME / ".local/share/ralenti/carnet/bin", HOME / ".local/share/ralenti/admin/bin"):
    if str(folder) not in sys.path:
        sys.path.append(str(folder))
import carnet  # noqa: E402
import collect  # noqa: E402
import miroir  # noqa: E402
import route  # noqa: E402
import textes  # noqa: E402


def main():
    r2 = carnet.r2_cfg()
    listed = None if carnet.TRIAL else miroir.listing(carnet, r2)
    wrote, real = set(), carnet.s3

    def s3(cfg, method, name="", *a, **k):
        if method == "PUT":
            wrote.add(name)
        return real(cfg, method, name, *a, **k)

    carnet.s3 = s3

    def under(prefix):
        return None if listed is None else [k for k in listed if k.startswith(prefix)]

    def attempt(name, fn):
        try:
            return fn()
        except Exception:  # the next pass tries again
            carnet.say("passe:", name, "failed:", traceback.format_exc(limit=1).strip().splitlines()[-1][:200])

    attempt("carnet", lambda: carnet.collect(under("carnet/notes/in/")))
    attempt("route", lambda: route.collect_notes(under("route/notes/in/")))
    attempt("rappels", route.remind)
    attempt("brouillons", textes.gather)
    attempt("textes", lambda: textes.collect(under("textes/notes/in/")))
    if not carnet.TRIAL:
        if attempt("roadmap", collect.refresh_roadmap):
            wrote.add("index.html")
        attempt("miroir", lambda: miroir.sync(listed, wrote))


if __name__ == "__main__":
    main()
