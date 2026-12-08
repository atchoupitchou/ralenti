# Ralenti

Sports highlights from YouTube: a Python crawler (`backend/`) builds a static `feed.json`, served
with the install site from GitHub Pages at ralenti.app; clients read it.

## Two agents work in parallel

| | Android / Android TV | Web (`ralenti.app/tv`, for Tizen, webOS, iOS, browsers) |
|---|---|---|
| Folder | `~/git/youtube` | `~/git/youtube/.claude/worktrees/web` (git worktree) |
| Branch | `main` | `web` |
| Owns | `tv/` | `web/`, and its build output `docs/install/tv/` |

- Stay in your own folders. `backend/`, `docs/site/`, `docs/install/` (outside `tv/`),
  `.github/` and `cloudflare/` belong to the main side; the web side asks before touching them.
- Releases, version numbers and pushes of the feed or site happen from `main` only.
- Versions: the middle number for something users see (a language, a league, a screen, a setting),
  the last for fixes and wording or layout touch-ups; 1.0 when the user calls the app ready to announce.
- The web branch is merged into `main` at each finished step, after the user agrees.
- Tell the other agent about anything that crosses over (feed format, strings, site), with
  `hc send <terminal> "…"` (herdr; `hc ls` shows who is where).

## Shared machine (12 GB RAM)

- One Android emulator at a time, and it belongs to the Android side. Build with
  `./gradlew --no-daemon` and run slow builds in an `hc` terminal.
- The web side tests in a headless browser, not in the emulator.
- Toolchains: JDK 17 at `~/.local/opt/jdk17`, Android SDK at `~/Android/Sdk`, AVDs under
  `~/.config/.android/avd` (set `ANDROID_AVD_HOME`), Node at `~/.local/opt/node`.

## Conventions

- Commits use the GitHub noreply identity. Internal notes in `docs/` are gitignored on purpose.
- The Android package stays `dev.highlights.tv` (applicationId `app.ralenti.tv`); the Python
  module stays `highlights`.
- The app speaks fr, en, de, es, it, pt (European Portuguese), th, vi: every user-facing string exists in all eight.
- The site is generated: edit `docs/site/build.py`, then run it; never edit `docs/install/*.html`.
