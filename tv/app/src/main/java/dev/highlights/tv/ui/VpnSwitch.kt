package dev.highlights.tv.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Button
import androidx.tv.material3.Icon
import androidx.tv.material3.Text
import dev.highlights.tv.Launcher
import dev.highlights.tv.R
import dev.highlights.tv.UiState
import dev.highlights.tv.data.Feed
import dev.highlights.tv.data.availableIn
import dev.highlights.tv.data.flag

/**
 * Where to point the VPN: for the user's leagues, the countries that unlock the most games
 * hidden where the TV appears now (no version plays here). Counted in games, as everywhere.
 * Pure, from the feed's region data.
 */
internal fun unlockingCountries(feed: Feed, leagues: List<String>, here: String?): Pair<Int, List<Pair<String, Int>>> {
    val locked = feed.matches.filter { m ->
        m.league in leagues && m.videos.isNotEmpty() && m.videos.all { it.availableIn(here) == false }
    }
    if (locked.isEmpty()) return 0 to emptyList()
    val candidates = (locked.flatMap { m -> m.videos.flatMap { it.region?.allowed.orEmpty() } } +
        feed.sources.values.map { it.country } + listOf("GB", "US", "FR", "DE", "ES", "IT", "CA", "AU"))
        .filter { it.length == 2 && it != here }.distinct()
    val ranked = candidates.map { c -> c to locked.count { m -> m.videos.any { it.availableIn(c) != false } } }
        .filter { it.second > 0 }
        .sortedWith(compareByDescending<Pair<String, Int>> { it.second }.thenBy { it.first })
    return locked.size to ranked.take(5)
}

/**
 * The country screen (📍 in the top bar): where the TV watches from, VPN or not; what you see
 * (the same switch as the bar); the countries that would show more; and the way to the VPN app
 * to switch, or to the VPN offers. Ralenti sees a new country by itself when it comes back.
 */
@Composable
fun CountryScreen(state: UiState, onScope: (Boolean) -> Unit, onOffers: () -> Unit) {
    val ctx = LocalContext.current
    val apps = remember { if (dev.highlights.tv.STORE) emptyList() else Launcher.vpnApps(ctx) }
    // The app chosen in Settings first, else every VPN app found on the TV.
    val targets = apps.filter { it.pkg == state.prefs.vpnPackage }.ifEmpty { apps }.take(3)
    val (locked, best) = remember(state.allFeed, state.feed, state.prefs.leagues, state.country) {
        (state.allFeed ?: state.feed)?.let { unlockingCountries(it, state.prefs.leagues, state.country) } ?: (0 to emptyList())
    }
    val first = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { first.requestFocus() } }
    val all = !state.prefs.onlyHere

    Box(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0F2A1C), Bg), endY = 700f))) {
        // Scrolls when a language's taller lines push the last button off the screen (Japanese).
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal = 64.dp, vertical = 36.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(stringResource(R.string.country_from), color = Muted, fontSize = 17.sp)
            Text(state.country?.let { "${flag(it)} ${ctx.countryName(it)}" } ?: "📍 ?",
                fontFamily = Condensed, fontSize = 44.sp, color = Color.White)
            val via = when {
                !state.vpnOn -> stringResource(R.string.vpn_state_off)
                targets.size == 1 -> stringResource(R.string.country_via, targets[0].label)
                else -> stringResource(R.string.vpn_state_on)
            }
            // The store edition says nothing of VPNs: the country, the switch, what is hidden here.
            if (!dev.highlights.tv.STORE) Text(via, color = if (state.vpnOn) Accent else Muted, fontSize = 16.sp, fontWeight = FontWeight.SemiBold)

            Spacer(Modifier.height(14.dp))
            Text(stringResource(R.string.country_what).caps(), fontFamily = Condensed, fontSize = 20.sp,
                color = Color.White, letterSpacing = 0.8.sp)
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                ScopeSwitch(all, { onScope(!all) }, Modifier.focusRequester(first), state.country)
                Text(stringResource(if (all) R.string.switch_all_h else R.string.switch_mine_h), color = Muted, fontSize = 15.sp)
            }
            // In both states, so nothing moves when the switch flips: hidden here, or shown with a lock.
            if (locked > 0) Text(if (all) pluralStringResource(R.plurals.hidden_locked, locked, locked)
                else pluralStringResource(R.plurals.hidden_here, locked, locked), color = Muted, fontSize = 14.sp)

            if (best.isNotEmpty() && !dev.highlights.tv.STORE) {
                Spacer(Modifier.height(14.dp))
                Text(stringResource(R.string.country_more).caps(), fontFamily = Condensed, fontSize = 20.sp,
                    color = Color.White, letterSpacing = 0.8.sp)
                // The tiles share the tallest one's height: a long name takes two lines (Greek « Ηνωμένες Πολιτείες »
                // was cut after its first word, UX on the Fire TV Stick, 21 Dec 2026).
                Row(Modifier.height(IntrinsicSize.Min), horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                    best.forEachIndexed { i, (cc, n) ->
                        // Information only: the switch happens in the VPN app.
                        Column(Modifier.width(160.dp).fillMaxHeight().background(if (i == 0) PanelHi else Panel, RoundedCornerShape(14.dp))
                            .padding(14.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            Text(flag(cc), fontSize = 20.sp)
                            Text(ctx.countryName(cc), color = Color.White, fontSize = 16.sp, fontWeight = FontWeight.SemiBold, maxLines = 2,
                                lineHeight = 19.sp, overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                            Text("+" + pluralStringResource(R.plurals.games, n, n), color = if (i == 0) Accent else Muted, fontSize = 13.sp)
                        }
                    }
                }
            }
            Spacer(Modifier.weight(1f))
            if (!dev.highlights.tv.STORE) Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
                targets.forEachIndexed { i, app ->
                    Button(onClick = { Launcher.openApp(ctx, app.pkg) }, colors = buttonColors(primary = i == 0)) {
                        Text(stringResource(R.string.vpn_on_switch, app.label), fontWeight = if (i == 0) FontWeight.Bold else null)
                    }
                }
                // No VPN app on the TV: the offers are the way; with one, a quiet last resort.
                Button(onClick = onOffers, colors = if (targets.isEmpty()) buttonColors(primary = true) else buttonColors(translucent = true)) {
                    Text(stringResource(R.string.country_pick_vpn), fontWeight = if (targets.isEmpty()) FontWeight.Bold else null,
                        color = if (targets.isEmpty()) Color.Unspecified else Muted)
                }
            }
            if (targets.isNotEmpty() && !dev.highlights.tv.STORE) Text(stringResource(R.string.vpn_on_back), color = Muted, fontSize = 14.sp)
        }
    }
}
