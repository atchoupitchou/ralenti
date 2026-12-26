package dev.highlights.tv.phone

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.key
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.highlights.tv.ui.localized
import dev.highlights.tv.AppViewModel
import dev.highlights.tv.ui.Bg
import dev.highlights.tv.ui.HighlightsTheme

/** The phone's screens: a feed to scroll, a game (player on top, its versions below), settings. */
sealed interface PhoneScreen {
    data object Home : PhoneScreen
    data class Game(val id: String) : PhoneScreen
    data object Settings : PhoneScreen
    data object SpoilerSettings : PhoneScreen  // Settings, scrolled to Spoilers
    data class Clubs(val league: String) : PhoneScreen
}

/**
 * Ralenti on a phone: the same feed, preferences and player rules as on the TV, laid out for a
 * thumb and vertical scrolling. Built-in player on the game's page; the YouTube app when a
 * channel refuses it or the user prefers it.
 */
@Composable
fun PhoneApp(vm: AppViewModel) {
    val raw by vm.state.collectAsStateWithLifecycle()
    val ctx = androidx.compose.ui.platform.LocalContext.current
    val state = remember(raw, ctx) { ctx.localized(raw) }
    var stack by remember { mutableStateOf(if (dev.highlights.tv.data.AppLanguage.reopen) listOf(PhoneScreen.Home, PhoneScreen.Settings) else listOf<PhoneScreen>(PhoneScreen.Home)) }
    val holder = rememberSaveableStateHolder()
    // 0.20: no first-run screens; the home itself, with a one-line banner for this session only (the user, UX).
    // It goes on OK, after opening a game, a change of leagues or any other screen, and never comes back.
    var welcomeNow by rememberSaveable { mutableStateOf(false) }
    LaunchedEffect(state.prefs.onboarded, state.prefs.welcome) {
        if (!state.prefs.onboarded || state.prefs.welcome) {
            stack = listOf(PhoneScreen.Home)  // after "Start over" in Settings too
            welcomeNow = true
            vm.updatePrefs { it.copy(onboarded = true, welcome = false) }
        }
    }
    // The launch animation, once per start of the app (ux/logo); not when the app reopens for a change of language.
    var launching by remember { mutableStateOf(!Launch.played && !dev.highlights.tv.data.AppLanguage.reopen) }
    Launch.played = true
    fun push(s: PhoneScreen) { welcomeNow = false; if (stack.last() != s) stack = stack + s }
    fun pop() { stack = stack.dropLast(1) }

    HighlightsTheme {
        Box(Modifier.fillMaxSize().background(Bg)) {
            BackHandler(enabled = stack.size > 1) { pop() }
            when (val s = stack.last()) {
                PhoneScreen.Home -> holder.SaveableStateProvider("home") {
                    PhoneHome(state, onOpen = { push(PhoneScreen.Game(it.id)) },
                        onSettings = { push(PhoneScreen.Settings) },
                        onSpoilers = { push(PhoneScreen.SpoilerSettings) },
                        onClubs = { push(PhoneScreen.Clubs(it)) },
                        onRefresh = vm::refresh, onUpdate = vm::installUpdate,
                        onLocal = { on -> vm.updatePrefs { it.copy(onlyHere = on) } },
                        welcome = welcomeNow, onWelcomeOk = { welcomeNow = false })
                }
                is PhoneScreen.Game -> {
                    val m = state.feed?.matches?.find { it.id == s.id }
                    if (m == null) pop() else key(m.id) {
                        // The end screen's card: the next game takes this one's place, Back returns to the home.
                        PhoneGame(m, state, vm, onBack = ::pop, onPick = { n -> stack = stack.dropLast(1) + PhoneScreen.Game(n.id) })
                    }
                }
                is PhoneScreen.Clubs -> PhoneClubs(state, s.league, vm::updatePrefs, onBack = ::pop)
                PhoneScreen.Settings, PhoneScreen.SpoilerSettings -> PhoneSettings(state, vm::updatePrefs, onBack = ::pop,
                    onCheckUpdate = { vm.checkUpdate(manual = true) }, onUpdate = vm::installUpdate,
                    toSpoilers = s == PhoneScreen.SpoilerSettings)
            }
            if (launching) PhoneLaunch { launching = false }
        }
    }
}
