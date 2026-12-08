# Ralenti

**Every sports highlight on YouTube, sorted for you.**

After a game, its highlights come out on a dozen YouTube channels: the league's own, and
broadcasters in each country, in their language, at different lengths, and often blocked
outside their country. Ralenti gathers every version of each game into one place, picks
the one that suits you (your language, your length, available where you are) and plays
it. No account, no algorithm: you pick your leagues, then press OK.

It covers 22 competitions (NBA, the big European football leagues and cups, Top 14,
EuroLeague, Thai League, V.League, ASEAN Cup…) from about 60 channels of leagues, clubs and broadcasters,
in 11 languages. The apps speak English, French, Spanish, German, Italian and Portuguese; the site also
Thai and Vietnamese.

## How it works

```
YouTube channels ──► crawler ──► feed.json ──► apps (Android TV & phone, web)
                    (every 15 min,             └─► site: install pages, match pages
                     no server)
```

1. **Collect.** A crawler reads the public feeds of these channels every 15 minutes.
2. **Understand.** It reads each title: which league, which two teams, which kind of video
   (goals, highlights, condensed game), and drops what isn't a game recap.
3. **Group.** All versions of a game, from every country, become one match; matchdays and
   scores are checked against football-data.org where it covers the league.
4. **Rank.** For each league and language, channels are ranked on games covered, length and
   speed, so the best version comes first.
5. **Publish.** Everything ends up in one static file, `feed.json`, served from a CDN at
   https://ralenti.app. The apps read it; there is no server to run.

## Principles

- **Official sources only.** Videos stay on YouTube and play in YouTube's own player
  (or the YouTube app when a channel doesn't allow embedding). Ralenti hosts nothing.
- **Facts from a reliable source.** Titles are guesses; scores, dates and matchdays come from
  football-data.org, and a page is only published when both agree.
- **Your choice, not an algorithm.** Leagues, teams, language and length are settings, in plain sight.
- **Honest about blocking.** A 🔒 says when a version isn't available in your country, and
  the app offers another one (or explains how a VPN would help).
- **Static and cheap.** One file on a CDN: the number of users changes neither the cost nor
  the YouTube quota.

## What's in the repository

| Folder | What it is |
|---|---|
| `backend/` | The crawler (Python, no dependencies): channels, classifier, `feed.json`, match data |
| `tv/` | The Android app, one APK for TV (D-pad) and phone (touch) — Kotlin, Compose |
| `web/` | The web version at ralenti.app/tv, for TVs without Android, iPhone, iPad and computers |
| `docs/site/` | Builds the site: install pages in eight languages and the match pages |
| `.github/workflows/` | The publishing job: crawl, build, publish to ralenti.app |
| `cloudflare/` | Small helpers: APK downloads (dl.ralenti.app), the 15-minute trigger, country lookup for the web |

The channel and league catalog is `backend/highlights/catalog.py`; team names and their
aliases are in `backend/highlights/teams.py`.

## Running it

**Crawler** (Python 3.11+):

```sh
cd backend
python3 -m highlights run       # crawl once, write out/feed.json
python3 -m highlights serve     # crawl every 15 min and serve the feed on port 8787
python3 -m highlights audit     # how recent videos were classified (--all shows rejects)
uv run pytest                   # tests
```

Put a free YouTube Data API key in `backend/.env` (`YT_API_KEY=…`): it brings video lengths
and country restrictions (about 1 quota unit per 50 videos). `FOOTBALL_DATA_TOKEN`, from a
free football-data.org account, adds matchdays, scores and the match pages.

**Android app** (JDK 17, Android SDK):

```sh
cd tv && ./gradlew assembleRelease
adb install -r app/build/outputs/apk/release/app-release.apk
```

The feed address comes from `gradle.properties` (or `feedUrl=` in `tv/local.properties`).
Release builds are signed with the key in `~/.config/highlights-signing/`; updates must
always use that same key.

**Web version and site:** `python3 web/build.py` and `python3 docs/site/build.py` (generated
pages; never edit `docs/install/*.html` by hand).

## Publishing

The `feed` workflow runs every 15 minutes: it crawls, builds the feed, the site and the match
pages, and publishes them to ralenti.app (GitHub Pages behind Cloudflare). Its secrets:
`YT_API_KEY`, `FOOTBALL_DATA_TOKEN`, optionally `CF_PURGE_TOKEN` (cache purge) and the VPN
affiliate links `VPN_AFF_*` (without them, the app links to the VPNs' own sites).

A new app version: raise `versionCode`/`versionName` in `tv/app/build.gradle.kts`, upload the
APK with `cloudflare/apk/upload.sh <version> <apk>`, then
`gh release create v<version> ralenti.apk`. The next run announces it in `version.json` and
the apps offer to install it.

## Upkeep

- Teams change every season (promotions): check `python3 -m highlights audit --all`; the
  workflow log warns when a league doesn't have its usual number of clubs.
- Broadcasting rights move: add or remove channels in the catalog.
- VPN offers (`backend/highlights/vpns.json`) need a look every few months.

A store edition (Play Store, Samsung, LG) would need its own branding and none of the VPN
or third-party player features. Licence: MIT.
