"""The match and team pages on Cloudflare R2 (scope's 2026-12-11-taille-pages-match.md, lever 3; the user,
12 Dec 2026: « on peut passer à R2 aujourd'hui »).

Run by the feed workflow once the site is written (after indexnow.py, which reads the pages):
    python3 .github/r2_sync.py --site site [--strip]

- Sends to the bucket only the files whose content changed since the last run, and deletes those gone. What
  the bucket holds is listed in its own _manifest.json (key -> sha256), read at the start, written at the end.
- Then purges those addresses from Cloudflare's cache (the Worker cloudflare/pages serves them from there first).
- --strip takes the files out of site/, so that GitHub Pages no longer carries them (its limit is 1 GB).
- Credentials: R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY, an R2 API token's keys (Object Read & Write on the bucket);
  CF_PURGE_TOKEN for the purge, as in the workflow.

What goes: match/ and equipe/, and in every other language <lang>/match/ and <lang>/<its team folder>/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ACCOUNT = "4b5b9d6f1b23faba9b91cafb37c5bc2d"
ZONE = "d6553ef878674302f12d23307b31b83c"
BUCKET = "ralenti-pages"
SITE = "https://ralenti.app"
MANIFEST = "_manifest.json"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".json": "application/json", ".xml": "application/xml", ".txt": "text/plain; charset=utf-8",
         ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".webp": "image/webp",
         ".woff2": "font/woff2"}

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "docs" / "site"))
from team_texts import TT  # noqa: E402  each language's team folder (« equipe », « team », « omada »…)


def prefixes() -> list[str]:
    out = ["match/", f"{TT['fr']['dir']}/"]
    for lang, t in TT.items():
        if lang != "fr":
            out += [f"{lang}/match/", f"{lang}/{t['dir']}/"]
    return out


def files(site: Path) -> dict[str, Path]:
    """key -> file, for everything under the prefixes."""
    out = {}
    for p in prefixes():
        d = site / p
        if d.is_dir():
            for f in d.rglob("*"):
                if f.is_file():
                    out[f.relative_to(site).as_posix()] = f
    return out


def s3():
    """R2's S3 API, with the keys of an R2 API token (R2 › Manage API tokens: Access Key ID, Secret Access Key)."""
    import boto3
    from botocore.config import Config
    key_id, secret = os.environ.get("R2_ACCESS_KEY_ID", "").strip(), os.environ.get("R2_SECRET_ACCESS_KEY", "").strip()
    # The token's value rather than its keys (the R2 page shows the three): its id, and the SHA-256 of its value.
    token = key_id if key_id and len(key_id) != 32 else ""
    if token:
        for url in (f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT}/tokens/verify",
                    "https://api.cloudflare.com/client/v4/user/tokens/verify"):
            try:
                req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "User-Agent": "ralenti-site"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    key_id = json.load(r)["result"]["id"]
                break
            except Exception:
                continue
        secret = hashlib.sha256(token.encode()).hexdigest()
    return boto3.client("s3", endpoint_url=f"https://{ACCOUNT}.r2.cloudflarestorage.com", region_name="auto",
                        aws_access_key_id=key_id, aws_secret_access_key=secret,
                        config=Config(max_pool_connections=32, retries={"max_attempts": 5, "mode": "standard"}))


def purge(urls: list[str]) -> None:
    token = os.environ.get("CF_PURGE_TOKEN", "").strip()
    if not token or not urls:
        return
    api = f"https://api.cloudflare.com/client/v4/zones/{ZONE}/purge_cache"
    # Free plan: 30 addresses a call. Past a few hundred (a new page design), the whole cache at once.
    batches = [{"purge_everything": True}] if len(urls) > 600 else \
        [{"files": urls[i:i + 30]} for i in range(0, len(urls), 30)]
    for body in batches:
        req = urllib.request.Request(api, data=json.dumps(body).encode(), method="POST",
                                     headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req, timeout=30).read()
        except Exception as exc:  # the cache lasts 10 minutes anyway
            print(f"r2: purge failed: {exc}", file=sys.stderr)
            return


def url_of(key: str) -> list[str]:
    u = f"{SITE}/{key}"
    return [u, u.removesuffix("index.html")] if key.endswith("index.html") else [u]


def main(site: Path, strip: bool, report: Path | None = None) -> None:
    here = files(site)
    sums = {k: hashlib.sha256(f.read_bytes()).hexdigest() for k, f in here.items()}
    c = s3()
    try:
        old = json.loads(c.get_object(Bucket=BUCKET, Key=MANIFEST)["Body"].read())
    except c.exceptions.NoSuchKey:
        old = {}
    put = [k for k in here if old.get(k) != sums[k]]
    # A sheet named after its content stays when no page links to it any more: a page kept ten minutes by a cache
    # still asks for it, and would show without its style (forge, 26 Dec 2026). A few small files a year.
    gone = [k for k in old if k not in here and not re.fullmatch(r"match/s/[0-9a-f]{12}\.(css|js)", k)]

    def send(k: str) -> None:
        f = here[k]
        c.put_object(Bucket=BUCKET, Key=k, Body=f.read_bytes(),
                     ContentType=TYPES.get(f.suffix) or mimetypes.guess_type(f.name)[0] or "application/octet-stream",
                     CacheControl="public, max-age=600")
    with ThreadPoolExecutor(32) as pool:
        list(pool.map(send, put))
    for i in range(0, len(gone), 1000):
        c.delete_objects(Bucket=BUCKET, Delete={"Objects": [{"Key": k} for k in gone[i:i + 1000]], "Quiet": True})
    # Written last: if a run stops halfway, the next one sends again what this one could not confirm.
    if sums != old:  # a run that changed nothing writes nothing: the manifest alone was 96 writes a day
        c.put_object(Bucket=BUCKET, Key=MANIFEST, Body=json.dumps(sums, separators=(",", ":")).encode(),
                     ContentType="application/json")
    purge([u for k in put + gone for u in url_of(k)])
    if strip:
        for p in prefixes():
            d = site / p
            if d.is_dir():
                import shutil
                shutil.rmtree(d)
    if report:  # for the run's figures (.github/run_pages.py): how much of the pages this run wrote again
        report.write_text(json.dumps({"sent": len(put), "deleted": len(gone), "files": len(here)}))
    print(f"r2: {len(put)} files sent, {len(gone)} deleted, {len(here)} in the bucket"
          + (" (taken out of GitHub Pages)" if strip else ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--site", type=Path, required=True)
    ap.add_argument("--strip", action="store_true", help="take the files out of site/ once they are in R2")
    ap.add_argument("--report", type=Path, help="write {sent, deleted, files} there")
    a = ap.parse_args()
    main(a.site, a.strip, a.report)
