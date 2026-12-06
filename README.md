# Ralenti

Sports highlights from YouTube on your Android TV, without the algorithm: pick your
leagues, favorite format and language, then press OK. The game plays inside the app
with YouTube's official embedded player; when a channel doesn't allow it, the YouTube
app (or SmartTube) takes over.

```
backend/   Python crawler: YouTube channel feeds → classified games → feed.json
tv/        Android TV app (Kotlin, Compose for TV) that reads feed.json
```

Leagues: NBA, Premier League, LaLiga, Serie A, Bundesliga, Ligue 1, Eredivisie,
Liga Portugal, Saudi Pro League. About 35 channels in English, French, Spanish,
German, Italian, Portuguese, Dutch, Turkish and Arabic (see
`backend/highlights/catalog.py`).

**Install on a TV:** follow `docs/install/index.html` (also served as the home page
of the published feed). **Licence:** MIT.

## Hosting

`.github/workflows/feed.yml` runs the crawler every 15 minutes on GitHub Actions and
publishes `feed.json`, the install page, `version.json` and the latest `ralenti.apk` at
https://ralenti.app (GitHub Pages; the domain is at Cloudflare, DNS only / grey cloud).
No server to run; the feed is a static file on a CDN, so the number of users
doesn't matter, and the YouTube quota doesn't depend on it either.

Setup, once, on a public repository:

1. Settings → Pages → Source: **GitHub Actions**.
2. Settings → Secrets → Actions: `YT_API_KEY`, and optionally the VPN affiliate
   links `VPN_AFF_NORDVPN`, `VPN_AFF_SURFSHARK`, `VPN_AFF_EXPRESSVPN`,
   `VPN_AFF_PROTONVPN`, `VPN_AFF_PIA`. Without them the app shows the
   official sites.
3. Run the workflow once by hand (Actions → feed → Run workflow).
4. Publish the APK: `gh release create v0.2.0 ralenti.apk` (the file must be
   named `ralenti.apk`); the next feed run copies it next to the install page.

GitHub pauses scheduled workflows after 60 days without commits: push something
or re-enable it in the Actions tab.

VPN offers (prices, devices, countries) live in `backend/highlights/vpns.json`;
check them every few months.

## How it works

1. **Crawl.** Every 15 minutes, the backend reads the public RSS feed of each
   channel. It uses the long-form-only feed, so Shorts are skipped. RSS is free and
   has no quota.
2. **Classify.** Each title is matched against team dictionaries in five languages:
   two teams of one league, a highlight keyword, and no cup / lower division /
   preview / press-conference words. Many broadcasters cover several leagues
   (Sky Sports, DAZN, beIN), so the league comes from the teams, not from the
   channel.
3. **Group.** All versions of the same game (FR, EN, ES… from different countries)
   become one match.
4. **Rank channels.** For each league × language, channels are scored on games
   covered, format, length and how soon they post. This drives "Best in Français:
   🇫🇷 CANAL+" and the **Best channels** screen.
5. **Serve.** One `feed.json` (~6 KB gzipped), with ETag revalidation.

The TV app shows the last saved feed instantly, then refreshes in the background.
Every time you come back to it (from YouTube or from your VPN app), it re-detects
which country you appear to be in and updates the 🔒 badges.

## Backend

Python 3.11+, no dependencies.

```sh
cd backend
python3 -m highlights run        # crawl once + build out/feed.json
python3 -m highlights serve      # crawl every 15 min, serve http://<this-pc>:8787/feed.json
python3 -m highlights audit      # how recent videos were classified (--all to see rejects)
python3 -m highlights resolve @SomeChannel   # channel id, to add a source
uv run pytest                    # tests
```

### YouTube API key (recommended, free)

RSS doesn't give video length or country restrictions. With a key, the backend gets
them for 1 quota unit per 50 videos (the free quota is 10,000 units a day). Without
it, the format comes from the title only and 🔒 badges never show.

1. https://console.cloud.google.com/ → create a project → *APIs & Services* →
   enable **YouTube Data API v3**.
2. *Credentials* → *Create credentials* → **API key** (restrict it to that API).
3. `echo 'YT_API_KEY=your-key' > backend/.env`. The file is gitignored.

### Run it in the background

`~/.config/systemd/user/highlights.service`:

```ini
[Unit]
Description=Highlights feed

[Service]
WorkingDirectory=%h/git/youtube/backend
ExecStart=/usr/bin/python3 -m highlights serve
Restart=on-failure

[Install]
WantedBy=default.target
```

```sh
systemctl --user enable --now highlights
loginctl enable-linger $USER   # keep it running when you're logged out
```

## TV app

```sh
cd tv
./gradlew assembleRelease     # feed: gradle.properties, or feedUrl=... in tv/local.properties
adb connect <tv-ip>:5555       # on the TV: Settings → Device → Developer options → USB/Network debugging
adb install -r app/build/outputs/apk/release/app-release.apk
```

The build needs JDK 17 and the Android SDK (`JAVA_HOME`, and `sdk.dir` in
`tv/local.properties`). The feed address can also be changed in the app's Settings.
Release builds are signed with the key described in
`~/.config/highlights-signing/signing.properties` (or `$HIGHLIGHTS_SIGNING`), else
with the debug key. Keep that key safe: updates must be signed with the same one.

- **OK** on a game opens its versions (flags, languages, lengths, availability), with
  the one that suits you best already selected: your language first, then your
  format, then one that's available where you are. **OK** again plays it. There is
  no long press, and repeated OKs from a remote are ignored for a moment.
- **Left rail** (press Left): All leagues, or one league at a time with its games
  grouped by day. Best channels and Settings are at the bottom.
- **Length tabs** at the top: All · Short · Extended · Condensed, with how many games
  have that length. With a tab on, the version shown and played is that length.
- **VPN** (rail, or **📍 FR · VPN** at the top): opens your VPN app, and compares VPN
  offers (price, devices, countries, refund) with a QR code per offer to open on a
  phone. Affiliate links come from the feed, never from the app's code.
- **Languages:** English, French, Spanish, German, Italian, following the TV's language
  (Android 13+ can also set it for this app alone). Texts are in
  `app/src/main/res/values*/strings.xml`, with the same keys in each file.
- **Spoiler-free** (Settings) hides thumbnails and titles and shows team names only.
- **SmartTube** can be chosen as the player if it's installed.

**VPN and a backend on your PC:** many VPN apps block LAN access by default. Turn on
"Allow LAN access" / "local network" in the VPN app. Otherwise the TV app keeps
showing the last saved feed until the VPN is off.

## Store editions (later)

A Play Store / Samsung / LG / Fire TV edition needs its own branding and none of the
VPN, SmartTube or blocked-video features (Play Store rules on geo-unblocking and
third-party YouTube clients).

**Data upkeep:** team lists change each season (promotions). Check
`python3 -m highlights audit --all` now and then, and add channels as rights move.
