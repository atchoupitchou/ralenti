package dev.highlights.tv.phone

import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Settings
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.res.pluralStringResource
import dev.highlights.tv.ui.caps
import dev.highlights.tv.ui.hiddenCount
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Icon
import androidx.tv.material3.Text
import coil3.compose.AsyncImage
import dev.highlights.tv.R
import dev.highlights.tv.UiState
import dev.highlights.tv.UpdatePhase
import dev.highlights.tv.data.League
import dev.highlights.tv.data.Match
import dev.highlights.tv.data.Ranking
import dev.highlights.tv.data.Video
import dev.highlights.tv.data.availableIn
import dev.highlights.tv.data.flag
import dev.highlights.tv.data.formatDuration
import dev.highlights.tv.ui.Accent
import dev.highlights.tv.ui.Bg
import dev.highlights.tv.ui.Condensed
import dev.highlights.tv.ui.Scoreboard
import dev.highlights.tv.ui.Logo
import dev.highlights.tv.ui.Muted
import dev.highlights.tv.ui.PanelHi
import dev.highlights.tv.ui.Panel
import dev.highlights.tv.ui.Pill
import dev.highlights.tv.ui.SpoilerArt
import dev.highlights.tv.ui.ago
import dev.highlights.tv.ui.matchDate
import dev.highlights.tv.ui.gameLine
import dev.highlights.tv.ui.clubsSummary
import dev.highlights.tv.ui.dayLabel
import dev.highlights.tv.ui.roundLabel
import dev.highlights.tv.data.groupKey
import dev.highlights.tv.data.byTier
import dev.highlights.tv.data.passes
import dev.highlights.tv.ui.parseColor
import dev.highlights.tv.ui.sportEmoji
import dev.highlights.tv.ui.vivid
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * One feed to scroll, newest first, by day. Two filters pinned under the title: the league
 * (all of the user's, or one) and the length. Each game shows the version it would play.
 */
@OptIn(ExperimentalFoundationApi::class)
@Composable
fun PhoneHome(state: UiState, onOpen: (Match) -> Unit, onSettings: () -> Unit, onRefresh: () -> Unit,
              onUpdate: () -> Unit, onClubs: (String) -> Unit = {}, onLocal: (Boolean) -> Unit = {},
              onSpoilers: () -> Unit = onSettings, welcome: Boolean = false, onWelcomeOk: () -> Unit = {}) {
    val ctx = LocalContext.current
    val feed = state.feed
    val prefs = state.prefs
    var leagueKey by rememberSaveable { mutableStateOf<String?>(null) }
    if (leagueKey != null && leagueKey !in prefs.leagues) leagueKey = null

    val leagues = remember(feed) { feed?.leagues.orEmpty().associateBy { it.key } }
    val followed = prefs.leagues.mapNotNull { leagues[it] }
    val days = remember(feed, prefs, state.country, leagueKey) {
        if (feed == null) return@remember emptyList()
        val stats = Ranking.statsIndex(feed)
        feed.matches
            .filter { if (leagueKey == null) it.league in prefs.leagues else it.league == leagueKey }
            .filter { it.passes(prefs.clubs) }
            .mapNotNull { m ->
                if (m.videos.isEmpty()) null else m to Ranking.rankedVideos(m, prefs, state.country, stats).first()
            }
            // All leagues: by day. One league: by matchday (cup round, NBA week or series).
            .groupBy { if (leagueKey == null) "day-" + dayKey(it.first.playedAt) else groupKey(it.first) }.toList()
            // The feed goes by the video's date: a day whose videos came after midnight must not pass before the next one.
            .let { g -> if (leagueKey == null) g.sortedByDescending { it.first } else g }
            .map { (k, g) -> k to (if (leagueKey == null) g else byTier(g)) }
    }
    // A week of the feed, or a league's latest round, then more on demand.
    var chunks by rememberSaveable(leagueKey) { mutableIntStateOf(1) }
    val newest = days.firstOrNull()?.second?.first()?.first?.date
    val shown = when {
        newest == null -> days
        leagueKey == null -> days.filter { (_, g) -> g.first().first.date >= newest - chunks * 7 * 86400L }
        else -> days.take(chunks)
    }
    val bottom = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()

    // Below the status bar, so the pinned filters never slide under it.
    LazyColumn(Modifier.fillMaxSize().statusBarsPadding(), contentPadding = PaddingValues(bottom = bottom + 24.dp)) {
        item {
            Row(Modifier.fillMaxWidth().padding(start = 16.dp, end = 4.dp, top = 8.dp),
                verticalAlignment = Alignment.CenterVertically) {
                Logo(28.dp)
                Spacer(Modifier.weight(1f))
                // Where YouTube places us (VPN included), always; then my country or everywhere, one tap.
                state.country?.let { cc -> Text("📍 ${flag(cc)} $cc", color = if (state.vpnOn) Accent else Muted, fontSize = 13.sp) }
                Spacer(Modifier.width(8.dp))
                PChip(false, stringResource(if (prefs.onlyHere) R.string.switch_mine else R.string.switch_all),
                    { onLocal(!prefs.onlyHere) }, leading = if (prefs.onlyHere) "🟠" else "🟢")
                Box(Modifier.size(48.dp).clip(CircleShape).clickable(onClick = onSettings), contentAlignment = Alignment.Center) {
                    Icon(Icons.Default.Settings, stringResource(R.string.settings), tint = Color.White, modifier = Modifier.size(22.dp))
                }
            }
        }
        state.update?.let { u ->
            item {
                Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp)
                    .background(Panel, RoundedCornerShape(14.dp)).padding(start = 14.dp, end = 8.dp, top = 8.dp, bottom = 8.dp),
                    verticalAlignment = Alignment.CenterVertically) {
                    val phase = state.updating
                    Text(when (phase) {
                        is UpdatePhase.Downloading -> stringResource(R.string.update_downloading, (phase.progress * 100).toInt())
                        is UpdatePhase.Failed -> stringResource(R.string.update_failed, phase.message)
                        else -> stringResource(R.string.update_title, u.version)
                    }, color = Color.White, fontSize = 14.sp, modifier = Modifier.weight(1f))
                    if (phase !is UpdatePhase.Downloading && phase !is UpdatePhase.Installing)
                        PButton(stringResource(R.string.update_install), onUpdate)
                }
            }
        }
        // First run (0.20): what was chosen, once, with the way to add more.
        if (welcome) item(key = "welcome") {
            Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp)
                .background(Panel, RoundedCornerShape(14.dp)).padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text(pluralStringResource(R.plurals.welcome_ready, followed.size, followed.size), color = Color.White, fontSize = 14.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    PButton("+ " + stringResource(R.string.add_leagues), onSettings)
                    PButton(stringResource(R.string.welcome_ok), onWelcomeOk, primary = false)
                }
            }
        }
        // Pinned while scrolling: the two filters.
        stickyHeader {
            Column(Modifier.fillMaxWidth().background(Bg).padding(vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                LazyRow(contentPadding = PaddingValues(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    // Spoiler-free on: said first, else the plain thumbnails look like they don't load (UX);
                    // the header has no room left on a phone. A tap opens the setting.
                    if (prefs.spoilerFree) item { PChip(false, stringResource(R.string.spoiler_free), onSpoilers, leading = "🙈") }
                    item { PChip(leagueKey == null, stringResource(R.string.tab_all), { leagueKey = null }) }
                    items(followed, key = { it.key }) { lg ->
                        PChip(leagueKey == lg.key, lg.name, { leagueKey = if (leagueKey == lg.key) null else lg.key },
                            leading = sportEmoji(lg.sport))
                    }
                    // Always there, after the leagues (0.20).
                    item(key = "add") { AddChip(stringResource(R.string.add_leagues), onSettings) }
                }
                // A fresh row per league: the Teams chip comes in first and must start on screen.
                key(leagueKey) { LazyRow(contentPadding = PaddingValues(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    // In a league: which clubs to show, first.
                    leagueKey?.let { leagues[it] }?.takeIf { it.teams.isNotEmpty() }?.let { lg ->
                        item(key = "clubs") { PChip(lg.key in prefs.clubs, ctx.clubsSummary(lg, prefs.clubs), { onClubs(lg.key) }) }
                    }
                } }
            }
        }
        when {
            feed == null -> item {
                Column(Modifier.fillMaxWidth().padding(32.dp), horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(16.dp)) {
                    Text(state.error ?: stringResource(R.string.loading), color = Muted, textAlign = TextAlign.Center)
                    if (state.error != null) PButton(stringResource(R.string.retry), onRefresh)
                }
            }
            days.isEmpty() -> item {
                val where = leagueKey?.let { leagues[it]?.name } ?: stringResource(R.string.your_leagues)
                val noClub = leagueKey?.let { prefs.clubs[it]?.isEmpty() } == true
                Text(stringResource(if (noClub) R.string.clubs_empty else R.string.no_highlights, where), color = Muted,
                    modifier = Modifier.padding(24.dp))
            }
        }
        // Local mode emptied this page, or nearly: say why, so Ralenti does not look broken.
        val hidden = if (feed == null || !prefs.onlyHere) 0 else hiddenCount(state, leagueKey)
        if (hidden > 0 && shown.sumOf { it.second.size } < 3) item(key = "hidden") {
            Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(pluralStringResource(R.plurals.hidden_here, hidden, hidden), color = Muted, fontSize = 14.sp)
                PButton(stringResource(R.string.hidden_here_action), { onLocal(false) }, primary = false)
            }
        }
        shown.forEach { (day, games) ->
            item(key = day) {
                val first = games.first().first
                Text((if (leagueKey == null) ctx.dayLabel(first.playedAt) else ctx.roundLabel(first, leagues[first.league])).caps(), fontFamily = Condensed, fontWeight = FontWeight.ExtraBold,
                    fontSize = 18.sp, color = Color.White, letterSpacing = 0.6.sp,
                    modifier = Modifier.padding(start = 16.dp, end = 16.dp, top = 18.dp, bottom = 6.dp))
            }
            items(games, key = { it.first.id }) { (m, v) ->
                GameRow(m, v, leagues[m.league], state, showLeague = leagueKey == null) { onOpen(m) }
            }
            // After the first day: the competitions not followed, a few by name (0.20).
            if (leagueKey == null && day == shown.first().first) {
                val others = feed?.leagues.orEmpty().filter { it.key !in prefs.leagues }.sortedBy { it.sport != followed.firstOrNull()?.sport }
                if (others.isNotEmpty()) item(key = "more") {
                    Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp).clip(RoundedCornerShape(14.dp))
                        .border(1.dp, PanelHi, RoundedCornerShape(14.dp)).clickable(onClick = onSettings).padding(14.dp)) {
                        Text(pluralStringResource(R.plurals.more_leagues_n, others.size, others.size), color = Color.White,
                            fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                        Text(others.take(3).joinToString(" · ") { it.name }, color = Muted, fontSize = 13.sp, maxLines = 1,
                            overflow = TextOverflow.Ellipsis)
                    }
                }
            }
        }
        if (shown.size < days.size) item(key = "older") {
            Box(Modifier.fillMaxWidth().padding(16.dp), contentAlignment = Alignment.Center) {
                PButton(stringResource(if (leagueKey == null) R.string.older_days else R.string.older_rounds), { chunks++ })
            }
        }
    }
}

@Composable
private fun GameRow(m: Match, v: Video, league: League?, state: UiState, showLeague: Boolean, onClick: () -> Unit) {
    val ctx = LocalContext.current
    val src = state.feed?.sources?.get(v.src)
    Row(Modifier.fillMaxWidth().clickable(onClick = onClick).padding(horizontal = 16.dp, vertical = 8.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.width(136.dp).height(77.dp).clip(RoundedCornerShape(10.dp)).background(Panel)) {
            if (state.prefs.spoilerFree) SpoilerArt(m, league)
            else AsyncImage(model = v.thumbnail, contentDescription = null, contentScale = ContentScale.Crop,
                modifier = Modifier.fillMaxSize())
            if (v.dur != null) Pill(formatDuration(v.dur), Modifier.align(Alignment.BottomEnd).padding(4.dp),
                bg = Color(0xCC000000), size = 10)
            if (v.availableIn(state.country) == false) {
                Box(Modifier.align(Alignment.TopEnd).padding(5.dp).size(20.dp).background(Color(0xE6B3261E), CircleShape),
                    contentAlignment = Alignment.Center) {
                    Icon(Icons.Default.Lock, null, tint = Color.White, modifier = Modifier.size(11.dp))
                }
            }
        }
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            if (showLeague && league != null) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Box(Modifier.size(8.dp).background(vivid(parseColor(league.color)), CircleShape))
                    Text(league.name, color = Muted, fontSize = 12.sp, maxLines = 1)
                }
            }
            Text(dev.highlights.tv.ui.versus(m, "–", short = true), fontFamily = Scoreboard, fontWeight = FontWeight.ExtraBold, fontSize = 19.sp,
                color = Color.White, maxLines = 2, overflow = TextOverflow.Ellipsis, lineHeight = 21.sp)
            val versions = if (m.videos.size > 1) " · " + stringResource(R.string.versions_n, m.videos.size) else ""
            // The channel isolated, as on the TV: « CANAL+ » would read « +CANAL » inside an Arabic line (UX).
            // Tennis: the round and the draw where the channel would be, « Quart de finale · Dames » (UX).
            val who = ctx.gameLine(m) ?: "\u2068${src?.short ?: src?.name ?: v.src}\u2069"
            Text("$who · ${ctx.matchDate(m)}$versions", color = Muted, fontSize = 12.sp,
                maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
    }
}

private fun dayKey(epochSec: Long): String = SimpleDateFormat("yyyyMMdd", Locale.US).format(Date(epochSec * 1000))
