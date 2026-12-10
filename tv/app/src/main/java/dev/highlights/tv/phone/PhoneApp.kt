package dev.highlights.tv.phone

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.lifecycle.compose.collectAsStateWithLifecycle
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
    val state by vm.state.collectAsStateWithLifecycle()
    var stack by remember { mutableStateOf(if (dev.highlights.tv.data.AppLanguage.reopen) listOf(PhoneScreen.Home, PhoneScreen.Settings) else listOf<PhoneScreen>(PhoneScreen.Home)) }
    val holder = rememberSaveableStateHolder()
    fun push(s: PhoneScreen) { if (stack.last() != s) stack = stack + s }
    fun pop() { stack = stack.dropLast(1) }

    HighlightsTheme {
        Box(Modifier.fillMaxSize().background(Bg)) {
            if (!state.prefs.onboarded) {
                // After "Start over" in Settings, the first run ends on the home screen.
                LaunchedEffect(Unit) { stack = listOf(PhoneScreen.Home) }
                PhoneOnboarding(state, vm::updatePrefs, onDone = { vm.updatePrefs { it.copy(onboarded = true) } })
                return@Box
            }
            BackHandler(enabled = stack.size > 1) { pop() }
            when (val s = stack.last()) {
                PhoneScreen.Home -> holder.SaveableStateProvider("home") {
                    PhoneHome(state, onOpen = { push(PhoneScreen.Game(it.id)) },
                        onSettings = { push(PhoneScreen.Settings) },
                        onSpoilers = { push(PhoneScreen.SpoilerSettings) },
                        onClubs = { push(PhoneScreen.Clubs(it)) },
                        onRefresh = vm::refresh, onUpdate = vm::installUpdate,
                        onLocal = { on -> vm.updatePrefs { it.copy(onlyHere = on) } })
                }
                is PhoneScreen.Game -> {
                    val m = state.feed?.matches?.find { it.id == s.id }
                    if (m == null) pop() else PhoneGame(m, state, vm, onBack = ::pop)
                }
                is PhoneScreen.Clubs -> PhoneClubs(state, s.league, vm::updatePrefs, onBack = ::pop)
                PhoneScreen.Settings, PhoneScreen.SpoilerSettings -> PhoneSettings(state, vm::updatePrefs, onBack = ::pop,
                    onCheckUpdate = { vm.checkUpdate(manual = true) }, onUpdate = vm::installUpdate,
                    toSpoilers = s == PhoneScreen.SpoilerSettings)
            }
        }
    }
}
