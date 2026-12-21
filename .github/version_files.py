"""Writes the site's version.json and version-test.json (what the apps check to offer an update).

    python3 .github/version_files.py <repo> <site dir>

- version.json: the latest public release (a GitHub release that is not a prerelease). Its notes
  come from the changelog (tv/app/src/main/assets/changelog.json, the entry of its x.y), in every
  language, the French text also in "notes" for apps before 0.12; the release body otherwise.
- changelog.json: the changelog, without the entry of a version not public yet (the next x.y
  is written while its test versions go out).
- version-test.json: the newest test version (a prerelease tagged vX.Y.Z-test.N) when it is newer
  than the public one, else the public one. Read only by apps with the test channel on.

The APK is downloaded from R2 (dl.ralenti.app/ralenti-<version>.apk) when cloudflare/apk/upload.sh
put this very file there; otherwise from the copy next to version.json (public) or from GitHub
(test). The size and hash let the app catch a cut download.
"""
import hashlib
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

repo, site = sys.argv[1], Path(sys.argv[2])
CHANGELOG = Path("tv/app/src/main/assets/changelog.json")


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def texts_for(version, body):
    """The changelog entry of version's x.y, by language; {} when it has none."""
    try:
        entries = json.loads(CHANGELOG.read_text())["versions"]
    except (OSError, ValueError, KeyError):
        return {}
    base = re.sub(r"-.*", "", version)
    xy = ".".join(base.split(".")[:2])
    entry = next((e for e in entries if e["version"] == xy), None)
    if entry is None:
        return {}
    # A fix with its own notes (0.22.2: Arabic team order) tells them, not the x.y's news again.
    return (entry.get("fixes") or {}).get(base) or entry["notes"]


def on_r2(url, apk):
    try:
        # A HEAD is enough: R2's ETag is the file's MD5 (single-part upload, as upload.sh does).
        # Cloudflare refuses Python's default User-Agent (error 1010).
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "ralenti-feed-workflow"})
        etag = urllib.request.urlopen(req, timeout=30).headers.get("ETag", "").strip('"')
        return etag == hashlib.md5(apk).hexdigest()
    except Exception as e:
        print(f"::warning::{url}: {e}")
        return False


def describe(tag, body, apk, fallback):
    version = tag.lstrip("v")
    url = f"https://dl.ralenti.app/ralenti-{version}.apk"
    r2 = on_r2(url, apk)
    if not r2:
        print(f"::warning::{url} missing or different: the apps download from {fallback}")
    texts = texts_for(version, body)
    return {"version": version, "notes": texts.get("fr") or body, "texts": texts,
            "apk": url if r2 else fallback, "size": len(apk), "sha256": hashlib.sha256(apk).hexdigest()}


def write(name, info):
    (site / name).write_text(json.dumps(info, ensure_ascii=False))
    print(f"{name}: {info['version']}")


def newer(a, b):
    def key(v):
        m = re.match(r"(\d+)\.(\d+)\.(\d+)(?:-test\.(\d+))?", v)
        x, y, z, t = m.groups()
        return (int(x), int(y), int(z), int(t) if t else 1 << 30)
    return key(a) > key(b)


public_apk = site / "ralenti.apk"
if not public_apk.exists():
    sys.exit("no ralenti.apk in the site: no version.json")
latest = json.loads(gh("release", "view", "--repo", repo, "--json", "tagName,body"))
public = describe(latest["tagName"], latest["body"], public_apk.read_bytes(), "ralenti.apk")
write("version.json", public)

def xy(v):
    return tuple(int(n) for n in re.sub(r"-.*", "", v).split(".")[:2])
log = json.loads(CHANGELOG.read_text())
log["versions"] = [e for e in log["versions"] if xy(e["version"]) <= xy(public["version"])]
(site / "changelog.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))

test = public
releases = json.loads(gh("release", "list", "--repo", repo, "--limit", "30", "--json", "tagName,isPrerelease"))
tests = [r["tagName"] for r in releases if r["isPrerelease"] and re.fullmatch(r"v\d+\.\d+\.\d+-test\.\d+", r["tagName"])]
if tests:
    tag = max(tests, key=lambda t: [int(n) for n in re.findall(r"\d+", t)])
    if newer(tag.lstrip("v"), public["version"]):
        tmp = Path("/tmp/test-apk")
        tmp.mkdir(exist_ok=True)
        gh("release", "download", tag, "--repo", repo, "--pattern", "ralenti.apk", "--dir", str(tmp), "--clobber")
        body = json.loads(gh("release", "view", tag, "--repo", repo, "--json", "body"))["body"]
        test = describe(tag, body, (tmp / "ralenti.apk").read_bytes(),
                        f"https://github.com/{repo}/releases/download/{tag}/ralenti.apk")
write("version-test.json", test)
