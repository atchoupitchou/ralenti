package dev.highlights.tv.ui

import android.os.SystemClock
import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.highlights.tv.AppViewModel
import dev.highlights.tv.Launcher
import dev.highlights.tv.R
import dev.highlights.tv.data.HomeRows
import dev.highlights.tv.data.Match
import dev.highlights.tv.data.Ranking
import dev.highlights.tv.data.Video
import dev.highlights.tv.data.availableIn
import dev.highlights.tv.data.passes

sealed interface Screen {
    data object Home : Screen
    data class MatchDetail(val id: String, val fmt: String? = null) : Screen
    data object Sources : Screen
    data object Settings : Screen
    data object SpoilerSettings : Screen  // Settings › Playback, focus on the checked spoilers choice
    data object LeagueSettings : Screen   // Settings, focus on the leagues' checked preset
    data object Vpn : Screen         // the VPN offers
    data object Country : Screen     // where the TV watches from, and what you see
    data object Update : Screen
    data class Clubs(val league: String) : Screen
    /** [held]: opened in place of a version YouTube has just refused; its page loads a moment later (see PlayerScreen). */
    data class Player(val matchId: String, val videoId: String, val chained: Boolean = false, val held: Boolean = false) : Screen
}

class Actions(
    val play: (Match, Video) -> Unit,
    val openMatch: (Match, String?) -> Unit,  // format tab, if one is on
    val openVpn: () -> Unit,        // straight into the VPN app, else the VPN guide
    val openVpnGuide: () -> Unit,
    val openSources: () -> Unit,
    val openSettings: () -> Unit,
    val openLeagueSettings: () -> Unit = openSettings,
    val openUrl: (String) -> Unit,
    val openUpdate: () -> Unit = {},
    val openClubs: (String) -> Unit = {},
    val setLocal: (Boolean) -> Unit = {},  // my country: only what plays here; everywhere: locks included
    val openCountry: () -> Unit = {},
    val openSpoilers: () -> Unit = openSettings,
    val welcome: Boolean = false,  // the first run's one-line banner, this session only (0.20)
)

@Composable
fun App(vm: AppViewModel) {
    val raw by vm.state.collectAsStateWithLifecycle()
    val ctx = LocalContext.current
    val state = remember(raw, ctx) { ctx.localized(raw) }
    // Back from a new app language: still in Settings › Language.
    var stack by remember { mutableStateOf(if (dev.highlights.tv.data.AppLanguage.reopen) listOf(Screen.Home, Screen.Settings) else listOf<Screen>(Screen.Home)) }
    var blocked by remember { mutableStateOf<Pair<Match, Video>?>(null) }
    // The stutter offer just sent a video to the YouTube app: the question waits for the way back.
    var keepYoutube by remember { mutableStateOf(false) }
    var lastMatchId by remember { mutableStateOf<String?>(null) }
    val holder = rememberSaveableStateHolder()

    // 0.20: no first-run screens; the home itself, with a one-line banner for this session only (the user, UX).
    // It goes after a first play, a change of leagues or any other screen opened, and never comes back.
    var welcomeNow by rememberSaveable { mutableStateOf(false) }
    LaunchedEffect(state.prefs.onboarded, state.prefs.welcome) {
        if (!state.prefs.onboarded || state.prefs.welcome) {
            stack = listOf(Screen.Home)  // after "Start over" in Settings too
            welcomeNow = true
            vm.updatePrefs { it.copy(onboarded = true, welcome = false) }
        }
    }

    fun push(s: Screen) { welcomeNow = false; stack = stack + s }
    fun pop() { stack = stack.dropLast(1) }
    var lastPlay by remember { mutableStateOf(0L) }

    /** Built-in player first; the YouTube app (or SmartTube) when the user prefers it or the video can't embed. */
    fun startPlayback(m: Match, v: Video) {
        if (state.prefs.player == "auto" && vm.embed.shouldTry(v)) {
            if (stack.last() !is Screen.Player) push(Screen.Player(m.id, v.id))
        } else Launcher.play(ctx, v.id, state.prefs.player, account = state.prefs.player == "youtube")
    }

    /** The version of [n] the built-in player would show after [v]: the same channel and length when it has it. */
    fun pickFor(n: Match, v: Video, stats: Map<Pair<String, String>, dev.highlights.tv.data.SourceStat>): Video? {
        val ok = Ranking.rankedVideos(n, state.prefs.copy(format = v.fmt), state.country, stats)
            .filter { it.availableIn(state.country) != false && vm.embed.shouldTry(it) }
        return ok.firstOrNull { it.src == v.src && it.fmt == v.fmt } ?: ok.firstOrNull()
    }

    /**
     * What plays after [m]: the previous game of the same league (the feed is newest first), in a
     * version the built-in player can show, so the evening goes on without leaving the app.
     * Same channel and length as the one just watched when that game has it.
     */
    fun nextAfter(m: Match, v: Video): Pair<Match, Video>? {
        val feed = state.feed ?: return null
        if (state.prefs.player != "auto") return null
        val stats = Ranking.statsIndex(feed)
        val later = feed.matches.filter { it.league == m.league }.dropWhile { it.id != m.id }.drop(1)
        for (n in later) return n to (pickFor(n, v, stats) ?: continue)
        return null
    }

    /**
     * The end of a video (scope's 2026-12-22-video-suivante.md): the games of the same day — the same league
     * first, then the followed leagues, then the others — and « À ne pas rater », the week's games of the followed
     * leagues in the order of the feed's note (how lively a game was; the views between equals). Nothing here
     * tells how a game went: no score, and the rows stay as they are without spoilers.
     */
    fun endCards(m: Match, v: Video): Pair<List<EndCard>, List<EndCard>> {
        val feed = state.feed ?: return emptyList<EndCard>() to emptyList()
        val stats = Ranking.statsIndex(feed)
        return endCards(feed, state.prefs, m, System.currentTimeMillis() / 1000) { pickFor(it, v, stats) }
    }

    val actions = Actions(
        play = { m, v ->
            lastMatchId = m.id
            // A remote that repeats OK must not start YouTube twice.
            val now = SystemClock.uptimeMillis()
            if (now - lastPlay > 1500) {
                lastPlay = now
                welcomeNow = false
                if (v.availableIn(state.country) == false) blocked = m to v
                else startPlayback(m, v)
            }
        },
        openMatch = { m, fmt ->
            lastMatchId = m.id
            if (stack.last() !is Screen.MatchDetail) push(Screen.MatchDetail(m.id, fmt))
        },
        // The store edition shows no VPN button: these do nothing there.
        openVpn = {
            if (!dev.highlights.tv.STORE) {
                val pkg = state.prefs.vpnPackage ?: Launcher.vpnApps(ctx).singleOrNull()?.pkg
                if (pkg == null || !Launcher.openApp(ctx, pkg)) push(Screen.Country)
            }
        },
        openVpnGuide = { if (!dev.highlights.tv.STORE && stack.last() != Screen.Vpn) push(Screen.Vpn) },
        openSources = { push(Screen.Sources) },
        openSettings = { push(Screen.Settings) },
        openLeagueSettings = { push(Screen.LeagueSettings) },
        openSpoilers = { push(Screen.SpoilerSettings) },
        openUrl = { url -> Launcher.openUrl(ctx, url, state.prefs.player) },
        openUpdate = { if (stack.last() != Screen.Update) push(Screen.Update) },
        openClubs = { lg -> if (stack.last() !is Screen.Clubs) push(Screen.Clubs(lg)) },
        setLocal = { on -> vm.updatePrefs { it.copy(onlyHere = on) } },
        openCountry = { if (stack.last() != Screen.Country) push(Screen.Country) },
        welcome = welcomeNow,
    )

    HighlightsTheme {
        Box(Modifier.fillMaxSize().background(Bg)) {
            BackHandler(enabled = stack.size > 1) { stack = stack.dropLast(1) }
            when (val s = stack.last()) {
                Screen.Home -> holder.SaveableStateProvider("home") {
                    HomeScreen(state, actions, focusMatchId = lastMatchId, onRefresh = vm::refresh)
                }
                is Screen.MatchDetail -> {
                    val m = state.feed?.matches?.find { it.id == s.id }
                    if (m == null) stack = stack.dropLast(1) else MatchScreen(m, s.fmt, state, actions)
                }
                Screen.Sources -> SourcesScreen(state, actions)
                is Screen.Clubs -> ClubsScreen(state, s.league, vm::updatePrefs)
                Screen.Vpn -> VpnScreen(state)
                Screen.Country -> CountryScreen(state, onScope = { all -> vm.updatePrefs { it.copy(onlyHere = !all) } },
                    onOffers = { push(Screen.Vpn) })
                Screen.Settings, Screen.LeagueSettings, Screen.SpoilerSettings -> SettingsScreen(state, vm::updatePrefs, onDone = { stack = stack.dropLast(1) },
                    onCheckUpdate = { vm.checkUpdate(manual = true) }, onOpenUpdate = actions.openUpdate,
                    intoLeagues = s == Screen.LeagueSettings, intoSpoilers = s == Screen.SpoilerSettings, onCountry = actions.openCountry)
                Screen.Update -> if (state.update == null) pop() else
                    UpdateScreen(state, onInstall = vm::installUpdate, onLater = { stack = stack.dropLast(1) })
                is Screen.Player -> {
                    val m = state.feed?.matches?.find { it.id == s.matchId }
                    val v = m?.videos?.find { it.id == s.videoId }
                    if (m == null || v == null) pop() else key(v.id) {
                        val next = remember(v.id, state.feed) { nextAfter(m, v) }
                        val end = remember(v.id, state.feed) { endCards(m, v) }
                        // The game's versions that play here, in the order of its page; the first other one the
                        // built-in player can show is what the bar offers when this one is slow to come.
                        val ranked = remember(v.id, state.feed) {
                            Ranking.rankedVideos(m, state.prefs, state.country, state.feed?.let { Ranking.statsIndex(it) }.orEmpty())
                                .filter { it.id == v.id || it.availableIn(state.country) != false }
                        }
                        // After a chain, the versions page of the first game means nothing: Back leads to the page of the
                        // game just watched (its other versions, its round), and home is one more Back, as on /tv.
                        fun close() {
                            if (stack.last() != s) return
                            stack = afterPlayer(stack, s, m.id)
                        }
                        fun goNext() {
                            if (stack.last() != s) return     // a repeated OK, or the countdown, already went
                            val (nm, nv) = next ?: return close()
                            lastMatchId = nm.id
                            stack = stack.dropLast(1) + Screen.Player(nm.id, nv.id, chained = true)
                        }
                        PlayerScreen(m, v, state.feed?.sources?.get(v.src),
                            quality = state.prefs.quality,
                            // Stutter: offered three times at most, where YouTube's app can take over. Taking it opens
                            // this video only in YouTube (the user, 22 Dec 2026: « oui, ▲ = cette vidéo seulement »);
                            // a separate question, found on the way back, asks whether YouTube stays the player.
                            stutterOffer = !dev.highlights.tv.STORE && state.prefs.stutterOffers < 3 && Launcher.youtubeInstalled(ctx),
                            onStutter = { took ->
                                if (took) {
                                    // After a No, not asked again for 7 days (UX): ▲ still opens the video in YouTube.
                                    keepYoutube = System.currentTimeMillis() - state.prefs.keepYoutubeNo > 7 * 86_400_000L
                                    pop()
                                    Launcher.play(ctx, v.id, "youtube", account = true)
                                } else vm.updatePrefs { it.copy(stutterOffers = it.stutterOffers + 1) }
                            },
                            smooth = state.prefs.smooth,
                            onSmooth = { level -> vm.updatePrefs { it.copy(smooth = level) } },
                            subtitles = state.prefs.subtitles,
                            language = state.prefs.videoLang,
                            onSubtitles = { on -> vm.updatePrefs { it.copy(subtitles = on) } },
                            next = next?.let { (nm, nv) -> Triple(nm, nv, state.feed?.sources?.get(nv.src)) },
                            onPlaying = { vm.embed.worked(v) },
                            holdMs = if (s.held) 800 else 0,
                            onFailed = { slow ->
                                // A player that was only slow is not held against its channel: two such « failures »
                                // sent every later video of the channel to YouTube (forge on the stick, 23 Dec 2026).
                                if (!slow) vm.embed.failed(v)
                                if (s.chained) {
                                    // Nobody asked for this one: skip it rather than leave the app.
                                    val n = nextAfter(m, v)
                                    if (n == null) close()
                                    else { lastMatchId = n.first.id; stack = stack.dropLast(1) + Screen.Player(n.first.id, n.second.id, chained = true) }
                                } else {
                                    // Often a version barred here (region, or "not on other sites"): the next
                                    // best version of the same game first. YouTube would refuse a region block too.
                                    val stats = state.feed?.let { Ranking.statsIndex(it) }.orEmpty()
                                    val other = Ranking.rankedVideos(m, state.prefs, state.country, stats)
                                        .firstOrNull { it.id != v.id && it.availableIn(state.country) != false && vm.embed.shouldTry(it) }
                                    // After a slow start, no other version in our player (it would be as slow, and
                                    // « ne joue pas ici » would be false): this video in YouTube, said as such.
                                    if (other != null && !slow) {
                                        stack = stack.dropLast(1) + Screen.Player(m.id, other.id, held = true)
                                        Toast.makeText(ctx, otherVersionText(ctx, state.feed?.sources?.get(v.src),
                                            state.feed?.sources?.get(other.src)), Toast.LENGTH_LONG).show()
                                    } else {
                                        pop()
                                        // The same words as the match pages and /web (UX, the user 14 Dec 2026)
                                        val name = state.feed?.sources?.get(v.src)?.name
                                        Toast.makeText(ctx, if (name != null) ctx.getString(R.string.player_fallback, name)
                                            else ctx.getString(R.string.player_opening), Toast.LENGTH_SHORT).show()
                                        Launcher.play(ctx, v.id, "youtube")
                                    }
                                }
                            },
                            versions = ranked.map { Version(it, state.feed?.sources?.get(it.src), languageName(it.lang, state.feed?.languages?.get(it.lang))) },
                            onVersion = { o -> if (stack.last() == s) stack = stack.dropLast(1) + Screen.Player(m.id, o.id, chained = s.chained) },
                            slowOther = ranked.firstOrNull { it.id != v.id && it.embed && vm.embed.shouldTry(it) },
                            // No other version: the YouTube app for this video, where it is there (not in the store edition).
                            slowYoutube = !dev.highlights.tv.STORE && Launcher.youtubeInstalled(ctx),
                            onSlowYoutube = { pop(); Launcher.play(ctx, v.id, "youtube", account = true) },
                            sameDay = end.first, mostWatched = end.second,
                            leagueName = { k -> state.feed?.leagues?.firstOrNull { it.key == k }?.name ?: "" },
                            onPick = { nm, nv ->
                                if (stack.last() == s) { lastMatchId = nm.id; stack = stack.dropLast(1) + Screen.Player(nm.id, nv.id, chained = true) }
                            },
                            onNext = ::goNext,
                            onClose = ::close)
                    }
                }
            }
            if (keepYoutube) KeepYoutubeDialog(
                onYes = { keepYoutube = false; vm.updatePrefs { it.copy(player = "youtube") } },
                onNo = { keepYoutube = false; vm.updatePrefs { it.copy(keepYoutubeNo = System.currentTimeMillis()) } })
            blocked?.let { (m, v) ->
                BlockedDialog(
                    video = v, country = state.country, vpnOn = state.vpnOn,
                    others = m.videos.any { it.id != v.id && it.availableIn(state.country) != false },
                    onDismiss = { blocked = null },
                    onVpn = { blocked = null; actions.openVpn() },
                    onOtherVersions = { blocked = null; actions.openMatch(m, null) },
                    onPlayAnyway = { blocked = null; startPlayback(m, v) },
                )
            }
        }
    }
}

/**
 * A highlight's language in the app's own (« Anglais », not « English »: UX's read of the player's list, 22 Dec 2026),
 * else as the feed names it.
 */
/** What the two sources of a replaced version are called on screen: [refused, shown], or one name when both are the
 *  same channel, or nothing when a name is missing. */
internal fun otherVersionNames(from: dev.highlights.tv.data.SourceInfo?, to: dev.highlights.tv.data.SourceInfo?): List<String> {
    val a = from?.let { it.short ?: it.name }?.takeIf { it.isNotBlank() } ?: return emptyList()
    val b = to?.let { it.short ?: it.name }?.takeIf { it.isNotBlank() } ?: return emptyList()
    return if (a == b) listOf(b) else listOf(a, b)
}

/** The version the viewer chose does not play here and another one starts: the message names both channels, so that
 *  a change of language is no surprise (gold_standard and UX, 22 Dec 2026). */
internal fun otherVersionText(ctx: android.content.Context, from: dev.highlights.tv.data.SourceInfo?,
                              to: dev.highlights.tv.data.SourceInfo?): String {
    val n = otherVersionNames(from, to)
    return when (n.size) {
        2 -> ctx.getString(R.string.player_other_version_named, n[0], n[1])
        1 -> ctx.getString(R.string.player_other_version_same, n[0])
        else -> ctx.getString(R.string.player_other_version)
    }
}

internal fun languageName(code: String, fallback: String?): String {
    val here = java.util.Locale.getDefault()
    val name = java.util.Locale.forLanguageTag(code).getDisplayLanguage(here)
    return if (name.isBlank() || name.equals(code, ignoreCase = true)) fallback ?: code.uppercase()
    else name.replaceFirstChar { it.titlecase(here) }
}

/** The screens left when the player [s] of the game [matchId] closes: after a chain, the first game's page gives way to
 *  the page of the game just watched. */
internal fun afterPlayer(stack: List<Screen>, s: Screen.Player, matchId: String): List<Screen> {
    val below = stack.dropLast(1)
    if (!s.chained) return below
    return (if (below.lastOrNull() is Screen.MatchDetail) below.dropLast(1) else below) + Screen.MatchDetail(matchId)
}

/** The end's two lists for [m], before the rows keep four each: [pick] gives the version a card would play, or none. */
internal fun endCards(feed: dev.highlights.tv.data.Feed, prefs: dev.highlights.tv.data.Prefs, m: Match, now: Long,
                      pick: (Match) -> Video?): Pair<List<EndCard>, List<EndCard>> {
    val names = feed.leagues.associate { it.key to it.name }
    val zone = java.util.TimeZone.getDefault()
    fun day(x: Match) = (x.playedAt * 1000 + zone.getOffset(x.playedAt * 1000)) / 86_400_000
    fun followed(x: Match) = x.league in prefs.leagues && x.passes(prefs.clubs)
    fun cards(l: List<Match>) = l.mapNotNull { n -> pick(n)?.let { EndCard(n, it, names[n.league] ?: "") } }
    // Not the games already watched to their end since the app started: two games of one day would send the
    // viewer from one to the other without end (seen on the phone, 23 Dec 2026).
    val others = feed.matches.filter { it.id != m.id && it.id !in EndSeen.ids }
    val same = cards(endSameDay(others.filter { day(it) == day(m) }, m.league, ::followed))
    val week = cards(endNotToMiss(others.filter { followed(it) && it.date >= now - HomeRows.WEEK }).take(12))
    return same to week
}

/** The same day's games: the league just watched first, then the followed leagues, then the others. */
internal fun endSameDay(games: List<Match>, league: String, followed: (Match) -> Boolean): List<Match> =
    games.sortedBy { if (it.league == league) 0 else if (followed(it)) 1 else 2 }

/** « À ne pas rater »: by the feed's note, then by the views. */
internal fun endNotToMiss(games: List<Match>): List<Match> =
    games.sortedWith(compareByDescending<Match> { it.note }.thenByDescending { n -> n.videos.maxOfOrNull { it.views ?: 0L } ?: 0L })

/** The games watched to their end since the app started: the end screen does not offer them again. */
object EndSeen { val ids: MutableSet<String> = java.util.Collections.synchronizedSet(mutableSetOf()) }
