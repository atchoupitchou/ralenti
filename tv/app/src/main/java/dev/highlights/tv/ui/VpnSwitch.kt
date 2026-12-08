package dev.highlights.tv.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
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
 * Where to point the VPN: for the user's leagues, the countries that unlock the most versions
 * blocked where the TV appears now. Pure, from the feed's region data.
 */
internal fun unlockingCountries(feed: Feed, leagues: List<String>, here: String?): Pair<Int, List<Pair<String, Int>>> {
    val videos = feed.matches.filter { it.league in leagues }.flatMap { it.videos }
    val locked = videos.filter { it.availableIn(here) == false }
    if (locked.isEmpty()) return 0 to emptyList()
    val candidates = (locked.flatMap { it.region?.allowed.orEmpty() } +
        feed.sources.values.map { it.country } + listOf("GB", "US", "FR", "DE", "ES", "IT", "CA", "AU"))
        .filter { it.length == 2 && it != here }.distinct()
    val ranked = candidates.map { c -> c to locked.count { it.availableIn(c) != false } }
        .filter { it.second > 0 }
        .sortedWith(compareByDescending<Pair<String, Int>> { it.second }.thenBy { it.first })
    return locked.size to ranked.take(5)
}

/**
 * The VPN page when a VPN is already up: no offers, just where the TV appears, which countries
 * would unlock more, and the way back to the user's VPN app to switch. Ralenti sees the new
 * country by itself when it comes back to the front.
 */
@Composable
fun VpnSwitchScreen(state: UiState, onOffers: () -> Unit) {
    val ctx = LocalContext.current
    val apps = remember { Launcher.vpnApps(ctx) }
    // The app chosen in Settings first, else every VPN app found on the TV.
    val targets = apps.filter { it.pkg == state.prefs.vpnPackage }.ifEmpty { apps }.take(3)
    val (locked, best) = remember(state.feed, state.prefs.leagues, state.country) {
        state.feed?.let { unlockingCountries(it, state.prefs.leagues, state.country) } ?: (0 to emptyList())
    }
    val first = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { first.requestFocus() } }
    val here = state.country?.let { "${flag(it)} ${ctx.countryName(it)}" }

    Box(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF0F2A1C), Bg), endY = 700f))) {
        Column(Modifier.fillMaxSize().padding(horizontal = 64.dp, vertical = 40.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Box(Modifier.size(30.dp).background(Color(0xFF22A559), CircleShape), contentAlignment = Alignment.Center) {
                    Icon(Icons.Default.Check, null, tint = Color.White, modifier = Modifier.size(20.dp))
                }
                Text(stringResource(R.string.vpn_on_title).uppercase(), fontFamily = Condensed, fontSize = 34.sp, color = Color.White)
            }
            Text(
                when {
                    here == null -> stringResource(R.string.vpn_on_unknown)
                    locked == 0 -> stringResource(R.string.vpn_on_all, here)
                    else -> pluralStringResource(R.plurals.vpn_on_blocked, locked, here, locked)
                },
                color = Color(0xFFCCCCCC), fontSize = 17.sp,
            )
            if (best.isNotEmpty()) {
                Spacer(Modifier.height(10.dp))
                Text(stringResource(R.string.vpn_on_where).uppercase(), fontFamily = Condensed, fontSize = 18.sp,
                    color = Color.White, letterSpacing = 0.8.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                    best.forEachIndexed { i, (cc, n) ->
                        // Information only: nothing to press here, the switch happens in the VPN app.
                        Column(Modifier.width(150.dp).background(if (i == 0) PanelHi else Panel, RoundedCornerShape(14.dp))
                            .padding(14.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            Text(flag(cc), fontSize = 20.sp)
                            Text(ctx.countryName(cc), color = Color.White, fontSize = 16.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
                            Text(pluralStringResource(R.plurals.vpn_on_more, n, n), color = if (i == 0) Accent else Muted, fontSize = 13.sp)
                        }
                    }
                }
            }
            Spacer(Modifier.weight(1f))
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
                targets.forEachIndexed { i, app ->
                    Button(onClick = { Launcher.openApp(ctx, app.pkg) }, colors = buttonColors(primary = i == 0),
                        modifier = if (i == 0) Modifier.focusRequester(first) else Modifier) {
                        Text(stringResource(R.string.vpn_on_switch, app.label), fontWeight = FontWeight.Bold)
                    }
                }
                // A VPN is already there: other subscriptions stay a quiet last resort.
                Button(onClick = onOffers, colors = buttonColors(translucent = true),
                    modifier = if (targets.isEmpty()) Modifier.focusRequester(first) else Modifier) {
                    Text(stringResource(R.string.vpn_on_offers), fontSize = 13.sp, color = Muted)
                }
            }
            Text(stringResource(if (targets.isEmpty()) R.string.vpn_on_no_app else R.string.vpn_on_back), color = Muted, fontSize = 14.sp)
        }
    }
}
