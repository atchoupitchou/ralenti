<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/readme-logo-dark.svg">
    <img src="docs/brand/readme-logo-light.svg" alt="Ralenti" width="240">
  </picture>
</p>

<p align="center"><b>Every sports highlight on YouTube, sorted for you.</b><br>
40+ competitions (and counting) · 100+ official channels · 4 sports · 16 languages · no account, no algorithm</p>

<p align="center">
  <a href="https://ralenti.app/web/">Watch in your browser</a> ·
  <a href="https://ralenti.app/">Install on Android TV or phone</a> ·
  <a href="https://ralenti.app/match/">Match pages</a> ·
  <a href="https://ralenti.app/en/#nouveautes">What's new</a>
</p>

<p align="center"><i>In beta: something changes almost every day. The timeline is on <a href="https://ralenti.app/en/#nouveautes">ralenti.app</a>.</i></p>

<p align="center"><img src="docs/brand/readme-screens.png" alt="Ralenti on a TV and a phone" width="800"></p>

After a game, its highlights come out on a dozen YouTube channels: the league's own, and
broadcasters in each country, in their language, at different lengths, and often blocked
outside their country. Ralenti gathers every version of each game, picks the one that suits
you (your language, your length, available where you are) and plays it in YouTube's own
player. You pick your leagues, then press OK.

## What it covers

| Sport | Competitions |
|---|---|
| ⚽ Football | Premier League, Championship, Scottish Premiership, LaLiga, Serie A, Bundesliga, Ligue 1, Eredivisie, Liga Portugal, Süper Lig, Pro League, Super League, Saudi Pro League, MLS, Liga MX, Liga Profesional, Brasileirão, J1 League, Thai League 1, V.League 1, BRI Super League, Coupe de France, FA Cup, Carabao Cup, Copa del Rey, Coppa Italia, DFB-Pokal, Champions League, Europa League, Conference League, Nations League, ASEAN Cup |
| 🏀 Basketball | NBA, EuroLeague, Betclic Élite |
| 🏉 Rugby | Top 14, Champions Cup, Challenge Cup, Six Nations, Nations Championship |
| 🥊 MMA | UFC, PFL, Oktagon, Cage Warriors |

Highlights come from leagues, clubs and broadcasters in English, French, Spanish, German,
Italian, Portuguese, Dutch, Turkish, Greek, Arabic, Japanese, Thai, Vietnamese, Chinese and Indonesian. The apps
and the site speak 16 languages.

## Where it runs

| | |
|---|---|
| Android TV, Google TV, Fire TV | APK from ralenti.app (D-pad, remote-first) |
| Android phones | the same APK (touch) |
| Samsung, LG, iPhone, iPad, computers | ralenti.app/web/ in the browser |
| Any browser, no app | ralenti.app/match/ : one page per game, cup brackets, club pages and MMA cards, in 16 languages |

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
   scores are checked against each competition's data source (see Principles).
4. **Rank.** For each league and language, channels are ranked on games covered, length and
   speed, so the best version comes first.
5. **Publish.** Everything ends up in one static file, `feed.json`, served from a CDN at
   https://ralenti.app. The apps read it; there is no server to run.

## Principles

- **Official sources only.** Videos stay on YouTube and play in YouTube's own player
  (or the YouTube app when a channel doesn't allow embedding). Ralenti hosts nothing.
- **Facts from a reliable source.** Titles are guesses; scores, dates and matchdays come from
  football-data.org, UEFA, each competition's organiser, balldontlie (NBA) and Wikipedia
  (national cups, MMA), and a page is only published when both agree. The full list is on
  [ralenti.app/sources/](https://ralenti.app/en/sources/).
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
| `web/` | The web version at ralenti.app/web/ (and its TV copy at /tv/), for TVs without Android, iPhone, iPad and computers |
| `docs/site/` | Builds the site: install pages and match pages in 16 languages |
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
cd tv && ./gradlew assembleFullRelease   # the site APK; bundleStoreRelease: the Play edition
adb install -r app/build/outputs/apk/full/release/app-full-release.apk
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

## Suggest a channel or a league

Missing a broadcaster or a competition? Use the form at the bottom of any page on
ralenti.app, or open an issue with the channel's link and the league it covers.
