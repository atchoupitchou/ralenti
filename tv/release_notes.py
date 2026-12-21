"""The GitHub release body of a version, from the changelog (French, as the releases are written).

    python3 tv/release_notes.py 0.12.0   →   gh release create v0.12.0 … --notes "$(python3 tv/release_notes.py 0.12.0)"
"""
import json, re, sys
from pathlib import Path

version = sys.argv[1]
xy = ".".join(re.sub(r"-.*", "", version).split(".")[:2])
log = json.loads((Path(__file__).parent / "app/src/main/assets/changelog.json").read_text())
entry = next((e for e in log["versions"] if e["version"] == xy), None)
if entry is None:
    sys.exit(f"no changelog entry for {xy}: write it first")
notes = (entry.get("fixes") or {}).get(re.sub(r"-.*", "", version)) or entry["notes"]  # a fix's own notes, if any
print(notes["fr"] + "\n\nS'installe depuis l'appli (bouton vert en haut).")
