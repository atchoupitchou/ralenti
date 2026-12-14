#!/usr/bin/env bash
# Puts a released APK on R2 (bucket ralenti-apk, served at https://dl.ralenti.app).
#
#   cloudflare/apk/upload.sh 0.5.9 tv/app/build/outputs/apk/full/release/app-full-release.apk
#   cloudflare/apk/upload.sh 0.12.0-test.1 …   (a test version: ralenti.apk is left alone)
#
# Run it BEFORE `gh release create`: the feed workflow writes version.json, and it points the
# apps to dl.ralenti.app/ralenti-<version>.apk only once that file is there with the release's
# hash (otherwise it falls back to the copy on GitHub Pages).
#
# Two objects: ralenti-<version>.apk, cached for a year (never changes), and ralenti.apk, the
# latest, cached 5 minutes (the short address typed on a TV, ralenti.app/ralenti.apk, redirects
# to it). Token: ~/.config/ralenti/cloudflare-infra.token (R2 Storage: Edit).
set -euo pipefail

version=${1:?version, e.g. 0.5.9}
apk=${2:?path to the APK}
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+(-test\.[0-9]+)?$ ]] || { echo "bad version: $version" >&2; exit 1; }
# Only a public version becomes the latest download (ralenti.app/ralenti.apk).
names=("ralenti-$version.apk"); [[ $version == *-test.* ]] || names+=(ralenti.apk)
[[ -f $apk ]] || { echo "no file: $apk" >&2; exit 1; }

here=$(cd "$(dirname "$0")" && pwd)
wrangler="$here/../feed-trigger/node_modules/.bin/wrangler"
export PATH="$HOME/.local/opt/node/bin:$PATH"
export CLOUDFLARE_ACCOUNT_ID=4b5b9d6f1b23faba9b91cafb37c5bc2d
CLOUDFLARE_API_TOKEN=$(tr -d '[:space:]' < "$HOME/.config/ralenti/cloudflare-infra.token")
export CLOUDFLARE_API_TOKEN

type=application/vnd.android.package-archive
put() {
  "$wrangler" r2 object put "ralenti-apk/$1" --remote --file "$apk" --content-type "$type" \
    --cache-control "$2" --content-disposition "attachment; filename=\"ralenti.apk\""
}
put "ralenti-$version.apk" "public, max-age=31536000, immutable"
[[ ${#names[@]} -gt 1 ]] && put "ralenti.apk" "public, max-age=300"

want=$(sha256sum "$apk" | cut -d' ' -f1)
for name in "${names[@]}"; do
  got=$(curl -fsSL "https://dl.ralenti.app/$name?check=$(date +%s)" | sha256sum | cut -d' ' -f1)
  [[ $got == "$want" ]] || { echo "dl.ralenti.app/$name: hash $got, expected $want" >&2; exit 1; }
  echo "ok  https://dl.ralenti.app/$name  $want"
done
