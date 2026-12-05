package dev.highlights.tv.ui

import android.os.SystemClock
import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.highlights.tv.AppViewModel
import dev.highlights.tv.Launcher
import dev.highlights.tv.R
import dev.highlights.tv.data.Match
import dev.highlights.tv.data.Video
import dev.highlights.tv.data.availableIn

sealed interface Screen {
    data object Home : Screen
    data class MatchDetail(val id: String, val fmt: String? = null) : Screen
    data object Sources : Screen
    data object Settings : Screen
    data object Vpn : Screen
    data class Player(val matchId: String, val videoId: String) : Screen
}

class Actions(
    val play: (Match, Video) -> Unit,
    val openMatch: (Match, String?) -> Unit,  // format tab, if one is on
    val openVpn: () -> Unit,        // straight into the VPN app, else the VPN guide
    val openVpnGuide: () -> Unit,
    val openSources: () -> Unit,
    val openSettings: () -> Unit,
    val openUrl: (String) -> Unit,
)

@Composable
fun App(vm: AppViewModel) {
    val state by vm.state.collectAsStateWithLifecycle()
    val ctx = LocalContext.current
    var stack by remember { mutableStateOf(listOf<Screen>(Screen.Home)) }
    var blocked by remember { mutableStateOf<Pair<Match, Video>?>(null) }
    var lastMatchId by remember { mutableStateOf<String?>(null) }
    val holder = rememberSaveableStateHolder()

    fun push(s: Screen) { stack = stack + s }
    fun pop() { stack = stack.dropLast(1) }
    var lastPlay by remember { mutableStateOf(0L) }

    /** Built-in player first; the YouTube app (or SmartTube) when the user prefers it or the video can't embed. */
    fun startPlayback(m: Match, v: Video) {
        if (state.prefs.player == "auto" && vm.embed.shouldTry(v)) {
            if (stack.last() !is Screen.Player) push(Screen.Player(m.id, v.id))
        } else Launcher.play(ctx, v.id, state.prefs.player)
    }

    val actions = Actions(
        play = { m, v ->
            lastMatchId = m.id
            // A remote that repeats OK must not start YouTube twice.
            val now = SystemClock.uptimeMillis()
            if (now - lastPlay > 1500) {
                lastPlay = now
                if (v.availableIn(state.country) == false) blocked = m to v
                else startPlayback(m, v)
            }
        },
        openMatch = { m, fmt ->
            lastMatchId = m.id
            if (stack.last() !is Screen.MatchDetail) push(Screen.MatchDetail(m.id, fmt))
        },
        openVpn = {
            val pkg = state.prefs.vpnPackage ?: Launcher.vpnApps(ctx).singleOrNull()?.pkg
            if (pkg == null || !Launcher.openApp(ctx, pkg)) push(Screen.Vpn)
        },
        openVpnGuide = { if (stack.last() != Screen.Vpn) push(Screen.Vpn) },
        openSources = { push(Screen.Sources) },
        openSettings = { push(Screen.Settings) },
        openUrl = { url -> Launcher.openUrl(ctx, url, state.prefs.player) },
    )

    HighlightsTheme {
        Box(Modifier.fillMaxSize().background(Bg)) {
            if (!state.prefs.onboarded) {
                OnboardingScreen(state, vm::updatePrefs,
                    onDone = { vm.updatePrefs { it.copy(onboarded = true) } })
                return@Box
            }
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
                Screen.Vpn -> VpnScreen(state)
                Screen.Settings -> SettingsScreen(state, vm::updatePrefs, onDone = { stack = stack.dropLast(1) })
                is Screen.Player -> {
                    val m = state.feed?.matches?.find { it.id == s.matchId }
                    val v = m?.videos?.find { it.id == s.videoId }
                    if (m == null || v == null) pop() else key(v.id) {
                        PlayerScreen(m, v, state.feed?.sources?.get(v.src),
                            onPlaying = { vm.embed.worked(v) },
                            onFailed = {
                                vm.embed.failed(v)
                                pop()
                                Toast.makeText(ctx, R.string.player_fallback, Toast.LENGTH_SHORT).show()
                                Launcher.play(ctx, v.id, "youtube")
                            },
                            onClose = { pop() })
                    }
                }
            }
            blocked?.let { (m, v) ->
                BlockedDialog(
                    video = v, country = state.country,
                    onDismiss = { blocked = null },
                    onVpn = { blocked = null; actions.openVpn() },
                    onOtherVersions = { blocked = null; actions.openMatch(m, null) },
                    onPlayAnyway = { blocked = null; startPlayback(m, v) },
                )
            }
        }
    }
}
