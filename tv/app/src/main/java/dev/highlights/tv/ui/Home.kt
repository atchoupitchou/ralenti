@file:OptIn(androidx.compose.foundation.ExperimentalFoundationApi::class, androidx.compose.ui.ExperimentalComposeUiApi::class)

package dev.highlights.tv.ui

import androidx.compose.foundation.horizontalScroll
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.ui.graphics.vector.PathParser

import androidx.compose.ui.graphics.SolidColor

import androidx.compose.ui.graphics.TransformOrigin

import androidx.compose.ui.graphics.graphicsLayer

import androidx.compose.ui.draw.clipToBounds

import androidx.activity.compose.BackHandler
import dev.highlights.tv.R
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.border
import androidx.compose.foundation.focusGroup
import androidx.compose.foundation.gestures.BringIntoViewSpec
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.gestures.LocalBringIntoViewSpec
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Place
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Star
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusProperties
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.layout.layout
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Border
import androidx.tv.material3.Button
import androidx.tv.material3.ButtonDefaults
import androidx.tv.material3.Card
import androidx.tv.material3.CardDefaults
import androidx.tv.material3.ClickableSurfaceDefaults
import androidx.tv.material3.Icon
import androidx.tv.material3.Surface
import androidx.tv.material3.Text
import coil3.compose.AsyncImage
import coil3.request.ImageRequest
import coil3.request.crossfade
import dev.highlights.tv.UiState
import dev.highlights.tv.data.HomeRows
import dev.highlights.tv.data.League
import dev.highlights.tv.data.latestRound
import dev.highlights.tv.data.byTier
import dev.highlights.tv.data.Match
import dev.highlights.tv.data.Ranking
import dev.highlights.tv.data.Video
import dev.highlights.tv.data.availableIn
import dev.highlights.tv.data.flag
import dev.highlights.tv.data.formatDuration
import dev.highlights.tv.data.groupKey
import dev.highlights.tv.data.passes
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** A row of games: Latest, one league, or one day of a league. */
private class Shelf(
    val key: String,
    val title: String,
    val league: League?,          // colour + emoji of the header
    val items: List<Pair<Match, Video>>,
    val note: String? = null,     // "Best in Français: …", "3 games"
    val showLeague: Boolean = false,
    val latest: Boolean = false,
    val hidden: Int = 0,          // games of this row "only here" hides
    val inLeague: Boolean = false,  // a matchday row on a league page: no emoji, the rail names the league
    val others: List<LeagueTile> = emptyList(),  // "Your other competitions": one tile per competition
)

/** A tile of "Your other competitions": its last game, its round, its games of the week. */
private class LeagueTile(val league: League, val last: Match, val games: Int)

// Screen split about 40 / 30 / 30: banner (tabs + focused game), then two rows of five cards.
private val HERO_HEIGHT = 221.dp
private val BACKDROP_H = 300.dp  // the picture runs on behind the first row, fading out
private val CARD_W = 150.dp
private val CARD_GAP = 12.dp
// TV safe area (Google's TV quality guidelines, the user via t1w 14 Dec 2026): nothing that matters within
// 48 dp of the left and right edges or 27 dp of the top and bottom; rows of cards still scroll to the edge.
private val RAIL_W = 112.dp
private val EDGE = 28.dp          // left edge of the content, right of the rail

@Composable
fun HomeScreen(state: UiState, actions: Actions, focusMatchId: String?, onRefresh: () -> Unit) {
    val feed = state.feed ?: return EmptyHome(state, actions, onRefresh)
    val prefs = state.prefs
    val leagues = remember(feed) { feed.leagues.associateBy { it.key } }
    val followed = prefs.leagues.mapNotNull { leagues[it] }
    val ctx = LocalContext.current

    // The league filter (rail). null = all.
    var leagueKey by rememberSaveable { mutableStateOf<String?>(null) }
    if (leagueKey != null && leagueKey !in prefs.leagues) leagueKey = null
    BackHandler(enabled = leagueKey != null) { leagueKey = null }

    val inScope = remember(feed, prefs.leagues, prefs.clubs, leagueKey) {
        feed.matches.filter { if (leagueKey == null) it.league in prefs.leagues else it.league == leagueKey }
            .filter { it.passes(prefs.clubs) }
    }
    // With "only here" on: the games it hides, for a word on the rows it empties.
    val hiddenGames = remember(state.allFeed, prefs, state.country, leagueKey) {
        val country = state.country
        if (!prefs.onlyHere || country == null) emptyList()
        else state.allFeed?.matches.orEmpty()
            .filter { if (leagueKey == null) it.league in prefs.leagues else it.league == leagueKey }
            .filter { it.passes(prefs.clubs) }
            .filter { m -> m.videos.isNotEmpty() && m.videos.all { it.availableIn(country) == false } }
    }
    val shelves = remember(feed, prefs, state.country, leagueKey) {
        val stats = Ranking.statsIndex(feed)
        fun pick(m: Match): Pair<Match, Video>? =
            if (m.videos.isEmpty()) null else m to Ranking.rankedVideos(m, prefs, state.country, stats).first()
        val picked = inScope.mapNotNull(::pick)  // newest first
        if (leagueKey == null) buildList {
            if (followed.size > 1 && picked.isNotEmpty()) add(Shelf("latest", ctx.getString(R.string.latest), null, picked.take(15),
                showLeague = true, latest = true))
            val weekAgo = System.currentTimeMillis() / 1000 - HomeRows.WEEK
            val plan = HomeRows.plan(followed) { lg ->
                inScope.any { it.league == lg.key && it.date >= weekAgo } || hiddenGames.any { it.league == lg.key && it.date >= weekAgo }
            }
            for (lg in plan.rows) {
                val items = byTier(latestRound(picked.filter { it.first.league == lg.key }))
                val gone = hiddenGames.filter { it.league == lg.key }
                // Hidden in the row's round; on an emptied row, in the latest round hidden.
                val hidden = if (items.isNotEmpty()) gone.count { it.date >= items.minOf { i -> i.first.date } }
                    else gone.firstOrNull()?.let { g -> gone.count { groupKey(it) == groupKey(g) } } ?: 0
                add(Shelf(lg.key, lg.name, lg, items, hidden = hidden))
            }
            if (plan.others.isNotEmpty()) add(Shelf("others", ctx.getString(R.string.home_more_t), null, emptyList(),
                others = plan.others.mapNotNull { lg ->
                    val games = inScope.filter { it.league == lg.key }
                    games.maxByOrNull { it.date }?.let { LeagueTile(lg, it, games.count { g -> g.date >= weekAgo }) }
                }))
        } else {
            val lg = leagues[leagueKey]
            // One row per matchday (cup round, NBA week or series), newest first.
            picked.groupBy { groupKey(it.first) }.map { (key, items) ->
                Shelf(key, ctx.roundLabel(items.first().first, lg), lg, byTier(items), inLeague = true,
                    hidden = hiddenGames.count { groupKey(it) == key })
            }
        }
    }
    val byId = remember(shelves) { shelves.flatMap { it.items }.associateBy { it.first.id } }
    // « + N autres ligues » at the end of the first row: the feed's competitions not followed, a few named (0.20).
    val notFollowed = remember(feed, prefs.leagues) { feed.leagues.filter { it.key !in prefs.leagues }.sortedBy { it.sport != followed.firstOrNull()?.sport } }
    val moreRow = if (leagueKey == null && notFollowed.isNotEmpty()) shelves.firstOrNull { it.items.isNotEmpty() }?.key else null

    // Back from YouTube or another screen: focus the game we left from (first row that has it), else the newest.
    val all = shelves.flatMap { s -> s.items.map { s.key to it.first.id } }
    val target = focusMatchId?.let { id -> all.firstOrNull { it.second == id } } ?: all.firstOrNull()
    val focus = remember { FocusRequester() }
    // Focus moves to the games on arrival and after picking a league.
    var focusTick by remember { mutableIntStateOf(0) }
    val column = rememberLazyListState()
    LaunchedEffect(focusTick) {
        withFrameNanos { }  // let the new rows lay out first
        // The game may sit in a row below the screen (after a chain of highlights): bring it in first.
        val row = shelves.filter { it.items.isNotEmpty() || leagueKey == null }.indexOfFirst { it.key == target?.first }
        if (row >= 0 && column.layoutInfo.visibleItemsInfo.none { it.index == row }) column.scrollToItem(row)
        repeat(5) {
            withFrameNanos { }
            if (runCatching { focus.requestFocus() }.isSuccess) return@LaunchedEffect
        }
    }

    // The banner describes whichever card has focus.
    var heroId by rememberSaveable { mutableStateOf<String?>(null) }
    var railOpen by remember { mutableStateOf(false) }
    val hero = heroId?.let { byId[it] } ?: target?.let { byId[it.second] }

    // The focused row always sits right under the banner, title included: no half-cut row above it.
    // Rows themselves keep the default horizontal scrolling.
    val rowScroll = LocalBringIntoViewSpec.current
    val headerPx = with(LocalDensity.current) { 28.dp.toPx() }
    val pivot = remember(headerPx) {
        object : BringIntoViewSpec {
            override fun calculateScrollDistance(offset: Float, size: Float, containerSize: Float) = offset - headerPx
        }
    }

    Box(Modifier.fillMaxSize()) {
        hero?.let { (m, v) ->
            Backdrop(v, leagues[m.league], prefs.spoilerFree,
                Modifier.align(Alignment.TopEnd).width(820.dp).height(BACKDROP_H))
        }
        // Dark at the top, so the buttons stay readable over the picture.
        Box(Modifier.fillMaxWidth().height(120.dp)
            .background(Brush.verticalGradient(listOf(Bg.copy(alpha = 0.85f), Color.Transparent))))
        Column(Modifier.fillMaxSize().padding(start = RAIL_W)) {
            Box(Modifier.fillMaxWidth().height(HERO_HEIGHT)) {
                Column {
                    val clubLeague = leagueKey?.let { leagues[it] }?.takeIf { it.teams.isNotEmpty() }
                    TopBar(state, actions,
                        clubs = clubLeague?.let { lg -> ctx.clubsSummary(lg, prefs.clubs) to { actions.openClubs(lg.key) } })
                    if (actions.welcome && leagueKey == null) WelcomeLine(followed.size)
                    hero?.let { (m, v) -> HeroInfo(m, v, leagues[m.league], state, inLeague = leagueKey != null) }
                }
            }
            val noClub = leagueKey?.let { prefs.clubs[it]?.isEmpty() } == true
            if (shelves.all { it.items.isEmpty() }) {
                val where = leagueKey?.let { leagues[it]?.name } ?: ctx.getString(R.string.your_leagues)
                if (noClub) Text(ctx.getString(R.string.clubs_empty, where), color = Muted, fontSize = 16.sp,
                    modifier = Modifier.padding(horizontal = EDGE, vertical = 12.dp))
                else Text(ctx.getString(R.string.no_highlights, where), color = Muted, fontSize = 16.sp,
                    modifier = Modifier.padding(horizontal = EDGE, vertical = 12.dp))
                if (hiddenGames.isNotEmpty()) HiddenNote(hiddenGames.size, actions)
            }
            CompositionLocalProvider(LocalBringIntoViewSpec provides pivot) { LazyColumn(
                Modifier.weight(1f),
                state = column,
                contentPadding = PaddingValues(top = 4.dp, bottom = 400.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                items(shelves.filter { it.items.isNotEmpty() || leagueKey == null }, key = { it.key }) { shelf ->
                    ShelfRow(shelf, leagues, state, actions,
                        more = notFollowed.takeIf { shelf.key == moreRow },
                        targetId = target?.takeIf { it.first == shelf.key }?.second, focus = focus,
                        rowScroll = rowScroll, onFocused = { heroId = it },
                        onLeague = { key -> leagueKey = key; heroId = null; focusTick++ })
                }
                // No followed competition has played for a week: say so, the rail still has them all.
                if (leagueKey == null && followed.isNotEmpty() && shelves.none { !it.latest }) item(key = "rest") {
                    Text(stringResource(R.string.home_rest), color = Muted, fontSize = 15.sp,
                        modifier = Modifier.padding(horizontal = EDGE, vertical = 4.dp))
                }
            } }
        }
        if (railOpen) Box(Modifier.fillMaxSize().background(Bg.copy(alpha = 0.6f)))  // dims the games behind
        Rail(followed, leagueKey, railOpen, { railOpen = it }, Modifier.align(Alignment.TopStart),
            onAdd = actions.openLeagueSettings) { key ->
            leagueKey = key
            heroId = null
            focusTick++
        }
    }
}



@Composable
private fun EmptyHome(state: UiState, actions: Actions, onRefresh: () -> Unit) {
    Column(Modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(14.dp, Alignment.CenterVertically),
        horizontalAlignment = Alignment.CenterHorizontally) {
        Logo(44.dp)
        Text(state.error ?: stringResource(R.string.loading), color = Muted, textAlign = TextAlign.Center, fontSize = 18.sp)
        if (state.error != null) {
            Text(stringResource(R.string.feed_label, state.prefs.feedUrl), color = Muted, fontSize = 14.sp)
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                val f = remember { FocusRequester() }
                LaunchedEffect(Unit) { runCatching { f.requestFocus() } }
                Button(onClick = onRefresh, colors = buttonColors(primary = true), modifier = Modifier.focusRequester(f)) { Text(stringResource(R.string.retry)) }
                Button(onClick = actions.openSettings, colors = buttonColors()) { Text(stringResource(R.string.settings)) }
            }
        }
    }
}

// ---------- League rail (left) ----------

internal fun leagueCode(lg: League) = when (lg.key) {
    "nba" -> "NBA"; "epl" -> "PL"; "championship" -> "CHA"; "scotprem" -> "SCO"; "laliga" -> "LL"; "seriea" -> "SA"; "bundesliga" -> "BL"; "ligue1" -> "L1"
    "eredivisie" -> "ED"; "ligaportugal" -> "LP"; "saudi" -> "SPL"; "superlig" -> "SL"
    "proleague" -> "JPL"; "gsl" -> "GSL"
    "betclicelite" -> "BE"; "euroleague" -> "EL"
    "top14" -> "T14"; "sixnations" -> "6N"; "nationschamp" -> "NC"
    "ucl" -> "UCL"; "uel" -> "UEL"; "uecl" -> "ECL"; "unl" -> "UNL"
    "j1" -> "J1"; "thaileague" -> "T1"; "vleague" -> "VL"; "idsl" -> "BRI"; "aseancup" -> "AFF"
    "ligamx" -> "MX"; "mls" -> "MLS"; "lpf" -> "LPF"; "brasileirao" -> "BR"
    "championscup" -> "CC"; "challengecup" -> "ChC"; "ao" -> "AO"
    else -> lg.name.take(3).uppercase()
}

/**
 * YouTube-TV-style side rail: icons only, it widens to show names while it has focus.
 * Leagues only: settings and the other pages are buttons at the top right.
 * Entering it lands on the league being shown. OK picks a league and goes back to the games.
 */
@Composable
private fun Rail(leagues: List<League>, selected: String?, expanded: Boolean, onExpanded: (Boolean) -> Unit,
                 modifier: Modifier, onAdd: () -> Unit, onSelect: (String?) -> Unit) {
    val current = remember { FocusRequester() }
    Column(
        modifier.fillMaxHeight().width(if (expanded) 296.dp else RAIL_W)
            .background(if (expanded) Panel else Bg)
            .onFocusChanged { onExpanded(it.hasFocus) }
            .focusProperties { enter = { current } }
            .focusGroup()
            .padding(start = 48.dp, end = 12.dp, top = 28.dp, bottom = 28.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        Box(Modifier.height(40.dp).padding(start = 9.dp), contentAlignment = Alignment.CenterStart) {
            Logo(34.dp, wordmark = expanded)
        }
        Spacer(Modifier.height(12.dp))
        RailItem(expanded, selected == null, stringResource(R.string.all_leagues), { onSelect(null) },
            if (selected == null) Modifier.focusRequester(current) else Modifier) {
            Icon(Icons.Default.Home, null, modifier = Modifier.size(20.dp))
        }
        // Leagues scroll on their own when there are more than fit.
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(4.dp)) {
            for (lg in leagues) {
                RailItem(expanded, selected == lg.key, lg.name, { onSelect(lg.key) },
                    if (selected == lg.key) Modifier.focusRequester(current) else Modifier) {
                    Box(Modifier.size(34.dp, 26.dp).background(parseColor(lg.color), RoundedCornerShape(6.dp))
                        .padding(horizontal = 2.dp), contentAlignment = Alignment.Center) {
                        Text(leagueCode(lg), fontFamily = Scoreboard, fontSize = 13.sp, color = Color.White, maxLines = 1)
                    }
                }
            }
            // Always there, after the leagues: the way to follow more (0.20).
            RailItem(expanded, false, stringResource(R.string.add_leagues), onAdd) {
                Box(Modifier.size(34.dp, 26.dp).border(1.5.dp, Muted, RoundedCornerShape(6.dp)), contentAlignment = Alignment.Center) {
                    Icon(Icons.Default.Add, null, modifier = Modifier.size(18.dp))
                }
            }
        }
    }
}

@Composable
private fun RailItem(expanded: Boolean, selected: Boolean, label: String, onClick: () -> Unit,
                     modifier: Modifier = Modifier, icon: @Composable () -> Unit) {
    Surface(
        onClick = onClick,
        modifier = modifier.fillMaxWidth().height(46.dp),
        shape = ClickableSurfaceDefaults.shape(RoundedCornerShape(12.dp)),
        colors = ClickableSurfaceDefaults.colors(
            containerColor = if (selected) PanelHi else Color.Transparent,
            contentColor = if (selected) Color.White else Muted,
            focusedContainerColor = Color.White,
            focusedContentColor = Bg,
            pressedContainerColor = Color.White,
        ),
        scale = ClickableSurfaceDefaults.scale(focusedScale = 1f),
    ) {
        Row(Modifier.fillMaxSize().padding(start = 9.dp, end = 10.dp), verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            Box(Modifier.size(34.dp), contentAlignment = Alignment.Center) { icon() }
            if (expanded) Text(label, fontFamily = Condensed, fontSize = 17.sp, maxLines = 1)
        }
        if (selected) Box(Modifier.align(Alignment.CenterStart).size(3.dp, 22.dp).background(Accent, RoundedCornerShape(2.dp)))
    }
}

// ---------- Top bar: the country at the left; what you see, best channels and settings at the right ----------

@Composable
private fun TopBar(state: UiState, actions: Actions, clubs: Pair<String, () -> Unit>? = null) {
    Row(Modifier.fillMaxWidth().padding(start = EDGE, end = 48.dp, top = 27.dp, bottom = 2.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        // Nothing above this row: Up stays put instead of jumping into the rail.
        val top = Modifier.focusProperties { up = FocusRequester.Cancel }
        val status = when {
            state.refreshing -> stringResource(R.string.updating)
            state.error != null -> stringResource(R.string.offline)
            else -> null
        }
        status?.let { Text(it, color = Muted, fontSize = 13.sp, maxLines = 1, softWrap = false) }
        Spacer(Modifier.weight(1f))
        // In a league: which clubs to show.
        clubs?.let { (label, open) -> TopButton(Icons.Default.Person, label, open, top, compact = true) }
        // A new version: one press to install it, no Downloader. Red, icon only: the row has no room left.
        if (state.update != null) TopButton(Icons.Default.Refresh, stringResource(R.string.update_short), actions.openUpdate,
            top, compact = true, highlight = true)
        // Spoiler-free on: said next to the switch, else the plain thumbnails look like a bug (UX). OK opens the setting.
        if (state.prefs.spoilerFree) TopButton(null, stringResource(R.string.spoiler_free), actions.openSpoilers, top)
        // The country where YouTube sees the TV (only what plays there) or everywhere (locks included): one press
        // switches. The country is named in the switch, no longer in a chip of its own (UX, 15 Dec 2026).
        ScopeSwitch(!state.prefs.onlyHere, { actions.setLocal(!state.prefs.onlyHere) }, top, state.country)
        // Icons only; the name shows while the button has focus.
        TopButton(Icons.Default.Star, stringResource(R.string.best_channels), actions.openSources, top, compact = true)
        TopButton(Icons.Default.Settings, stringResource(R.string.settings), actions.openSettings,
            top.focusProperties { end = FocusRequester.Cancel }, compact = true)
    }
}

@Composable
private fun TopButton(icon: ImageVector?, label: String, onClick: () -> Unit, modifier: Modifier = Modifier,
                      compact: Boolean = false, highlight: Boolean = false) {
    var focused by remember { mutableStateOf(false) }
    Box {
        Button(
            onClick = onClick,
            modifier = modifier.onFocusChanged { focused = it.isFocused },
            colors = buttonColors(primary = highlight, translucent = !highlight),
            scale = ButtonDefaults.scale(focusedScale = 1.06f),
            contentPadding = PaddingValues(horizontal = if (compact) 10.dp else 14.dp, vertical = 6.dp),
        ) {
            if (icon != null) Icon(icon, label, modifier = Modifier.size(18.dp))
            if (!compact) {
                if (icon != null) Spacer(Modifier.width(6.dp))
                Text(label, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
            }
        }
        // An icon button names itself underneath while focused, without taking room in the row:
        // the tabs keep their place whatever the language.
        if (compact && focused) FocusCaption(label)
    }
}

/** Named underneath while focused, right-aligned, without taking room in the row. */
@Composable
private fun BoxScope.FocusCaption(label: String) {
    Text(label, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = Color.White, maxLines = 1,
        modifier = Modifier.align(Alignment.BottomEnd)
            .layout { m, c ->
                val pl = m.measure(c.copy(minWidth = 0, maxWidth = Constraints.Infinity))
                layout(0, 0) { pl.place(-pl.width, 6.dp.roundToPx()) }
            }
            .background(Color.Black.copy(alpha = 0.75f), RoundedCornerShape(6.dp))
            .padding(horizontal = 8.dp, vertical = 3.dp))
}

/**
 * "Mon pays ● Partout": a switch. Off, the knob sits left in orange and « Mon pays » is lit (only
 * what plays here); on, it sits right in green and « Partout » is lit (everything, locks included).
 * Both words always show, so it says where you are and what the press will do.
 */
@Composable
fun ScopeSwitch(all: Boolean, onToggle: () -> Unit, modifier: Modifier = Modifier, country: String? = null) {
    val ctx = LocalContext.current
    val on = if (all) Accent else MINE
    Surface(
        onClick = onToggle,
        modifier = modifier,
        shape = ClickableSurfaceDefaults.shape(CircleShape),
        colors = ClickableSurfaceDefaults.colors(containerColor = Color.Black.copy(alpha = 0.5f),
            focusedContainerColor = Color.Black.copy(alpha = 0.75f)),
        border = ClickableSurfaceDefaults.border(focusedBorder = Border(BorderStroke(2.dp, Color.White), shape = CircleShape)),
        scale = ClickableSurfaceDefaults.scale(focusedScale = 1.06f),
    ) {
        Row(Modifier.padding(horizontal = 14.dp, vertical = 6.dp), verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            // « 🇫🇷 France » where the country is known, else « Mon pays ».
            Text(country?.let { "${flag(it)} ${ctx.countryName(it)}" } ?: stringResource(R.string.switch_mine), fontSize = 14.sp, fontWeight = FontWeight.SemiBold, maxLines = 1,
                color = if (all) Color.White.copy(alpha = 0.5f) else MINE)
            Box(Modifier.size(width = 38.dp, height = 22.dp).background(on.copy(alpha = 0.3f), CircleShape).padding(3.dp),
                contentAlignment = if (all) Alignment.CenterEnd else Alignment.CenterStart) {
                Box(Modifier.size(16.dp).background(on, CircleShape))
            }
            Text(stringResource(R.string.switch_all), fontSize = 14.sp, fontWeight = FontWeight.SemiBold, maxLines = 1,
                color = if (all) Accent else Color.White.copy(alpha = 0.5f))
        }
    }
}

/** The orange of « Mon pays ». */
val MINE = Color(0xFFFF9F43)

@Composable
private fun ShelfRow(shelf: Shelf, leagues: Map<String, League>, state: UiState, actions: Actions,
                     more: List<League>? = null, targetId: String?, focus: FocusRequester, rowScroll: BringIntoViewSpec,
                     onFocused: (String) -> Unit, onLeague: (String) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Row(Modifier.padding(horizontal = EDGE), verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            val color = if (shelf.latest) Accent else shelf.league?.let { vivid(parseColor(it.color)) } ?: Accent
            Box(Modifier.size(4.dp, 16.dp).background(color, RoundedCornerShape(2.dp)))
            Text((if (shelf.league != null && !shelf.inLeague) shelf.title.uppercase() else shelf.title.caps()), fontFamily = if (shelf.league != null && !shelf.inLeague) Scoreboard else Condensed, fontSize = 16.sp,
                color = Color.White, letterSpacing = 0.8.sp)
            if (shelf.latest) Box(Modifier.size(8.dp).background(Accent, CircleShape))
            // The sport's mark only when more than one sport is followed (UX, 15 Dec 2026): 🏆 of the cups too.
            else if (shelf.league != null && !shelf.inLeague &&
                state.prefs.leagues.mapNotNull { leagues[it]?.sport ?: "football" }.distinct().size > 1)
                SportMark(shelf.league)
            shelf.note?.let {
                Text("  $it", color = Muted, fontSize = 13.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
        }
        if (shelf.others.isNotEmpty()) {
            CompositionLocalProvider(LocalBringIntoViewSpec provides rowScroll) { LazyRow(
                contentPadding = PaddingValues(horizontal = EDGE),
                horizontalArrangement = Arrangement.spacedBy(CARD_GAP),
            ) {
                items(shelf.others, key = { it.league.key }) { t -> LeagueTileCard(t) { onLeague(t.league.key) } }
            } }
        } else if (shelf.items.isEmpty() && shelf.hidden > 0) {
            HiddenNote(shelf.hidden, actions)
        } else if (shelf.items.isEmpty()) {
            val ctx = LocalContext.current
            Text(ctx.getString(R.string.no_games), color = Muted, modifier = Modifier.padding(horizontal = EDGE))
        } else {
            val rowState = rememberLazyListState()
            LaunchedEffect(targetId) {
                val i = shelf.items.indexOfFirst { it.first.id == targetId }
                if (i < 0) return@LaunchedEffect
                withFrameNanos { }  // laid out once: only scroll when the card really is off screen
                if ( rowState.layoutInfo.visibleItemsInfo.none { it.index == i }) rowState.scrollToItem(i)
            }
            CompositionLocalProvider(LocalBringIntoViewSpec provides rowScroll) { LazyRow(
                state = rowState,
                contentPadding = PaddingValues(horizontal = EDGE),
                horizontalArrangement = Arrangement.spacedBy(CARD_GAP),
            ) {
                items(shelf.items, key = { it.first.id }) { (m, v) ->
                    MatchCard(
                        m, v, leagues[m.league], state,
                        showLeague = shelf.showLeague, inLeague = shelf.inLeague,
                        onClick = { actions.openMatch(m, null) },
                        onFocus = { onFocused(m.id) },
                        modifier = if (m.id == targetId) Modifier.focusRequester(focus) else Modifier,
                    )
                }
                if (more != null) item(key = "more") { MoreLeaguesCard(more, actions.openLeagueSettings) }
            } }
            // Nearly empty: say why, so Ralenti does not look broken.
            if (shelf.hidden > 0 && shelf.items.size < 3) HiddenNote(shelf.hidden, actions)
        }
    }
}

/** Code on its colour and name, then two lines: the last game's day, then « Matchday 15 · 8 games ». */
@Composable
private fun LeagueTileCard(t: LeagueTile, onClick: () -> Unit) {
    val ctx = LocalContext.current
    Surface(
        onClick = onClick,
        modifier = Modifier.width(CARD_W * 1.5f + CARD_GAP / 2),
        shape = ClickableSurfaceDefaults.shape(RoundedCornerShape(10.dp)),
        colors = ClickableSurfaceDefaults.colors(containerColor = Panel, contentColor = Color.White,
            focusedContainerColor = Color.White, focusedContentColor = Bg),
        scale = ClickableSurfaceDefaults.scale(focusedScale = 1.04f),
    ) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Box(Modifier.size(34.dp, 26.dp).background(parseColor(t.league.color), RoundedCornerShape(6.dp))
                    .padding(horizontal = 2.dp), contentAlignment = Alignment.Center) {
                    Text(leagueCode(t.league), fontFamily = Scoreboard, fontSize = 13.sp, color = Color.White, maxLines = 1)
                }
                Text(t.league.name, fontFamily = Condensed, fontSize = 17.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
            Text(ctx.matchDate(t.last.copy(kickoff = null)), fontSize = 14.sp, maxLines = 1,
                modifier = Modifier.graphicsLayer { alpha = 0.75f })
            Text(ctx.roundLabel(t.last, t.league) + " · " +
                ctx.resources.getQuantityString(R.plurals.games, t.games, t.games),
                fontSize = 14.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.graphicsLayer { alpha = 0.75f })
        }
    }
}

/** The first run's banner, one line under the top bar: what was chosen, and where to add (the rail). */
@Composable
private fun WelcomeLine(count: Int) {
    val ctx = LocalContext.current
    val arrow = if (LocalLayoutDirection.current == LayoutDirection.Rtl) "▶" else "◀"
    Row(Modifier.padding(start = EDGE, end = 48.dp, top = 6.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(16.dp)) {
        Text(ctx.resources.getQuantityString(R.plurals.welcome_ready, count, count), color = Color.White, fontSize = 16.sp,
            maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f, fill = false))
        Text("$arrow " + stringResource(R.string.add_leagues), color = Accent, fontSize = 16.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
    }
}

/** « + N autres ligues » and three of them by name: opens Settings › Leagues. */
@Composable
private fun MoreLeaguesCard(others: List<League>, onClick: () -> Unit) {
    val ctx = LocalContext.current
    Surface(
        onClick = onClick,
        modifier = Modifier.width(CARD_W).aspectRatio(16f / 9f),
        shape = ClickableSurfaceDefaults.shape(RoundedCornerShape(10.dp)),
        colors = ClickableSurfaceDefaults.colors(containerColor = Panel, contentColor = Color.White,
            focusedContainerColor = Color.White, focusedContentColor = Bg),
        border = ClickableSurfaceDefaults.border(border = Border(BorderStroke(1.5.dp, Muted.copy(alpha = 0.5f)), shape = RoundedCornerShape(10.dp))),
        scale = ClickableSurfaceDefaults.scale(focusedScale = 1.04f),
    ) {
        Column(Modifier.fillMaxSize().padding(horizontal = 14.dp, vertical = 8.dp), verticalArrangement = Arrangement.Center) {
            Text(ctx.resources.getQuantityString(R.plurals.more_leagues_n, others.size, others.size),
                fontFamily = Condensed, fontSize = 18.sp, lineHeight = 19.sp, maxLines = 2)
            Text(others.take(3).joinToString(" · ") { it.name }, fontSize = 12.sp, maxLines = 1,
                overflow = TextOverflow.Ellipsis, modifier = Modifier.padding(top = 2.dp).graphicsLayer { alpha = 0.75f })
        }
    }
}

/** Local mode: "N games not shown here", with the way to the international mode. */
@Composable
private fun HiddenNote(count: Int, actions: Actions) {
    Row(Modifier.padding(horizontal = EDGE, vertical = 4.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Text(pluralStringResource(R.plurals.hidden_here, count, count), color = Muted, fontSize = 15.sp)
        Button(onClick = { actions.setLocal(false) }, colors = buttonColors()) { Text(stringResource(R.string.hidden_here_action)) }
    }
}

/** Big picture on the right, fading into the background so the text on the left stays readable. */
@Composable
fun Backdrop(v: Video?, league: League?, spoilerFree: Boolean, modifier: Modifier) {
    Box(modifier.clipToBounds()) {
        if (v == null || spoilerFree) {
            val c = vivid(parseColor(league?.color ?: "#303030"))
            Box(Modifier.fillMaxSize().background(Brush.radialGradient(listOf(c.copy(alpha = 0.7f), Color.Transparent))))
        } else {
            // maxres answers 404 when missing: fall back to the smaller picture then.
            var url by remember(v.id) { mutableStateOf(v.backdrop) }
            AsyncImage(
                model = ImageRequest.Builder(LocalContext.current).data(url).crossfade(180).build(),
                contentDescription = null, contentScale = ContentScale.Crop,
                // Many thumbnails have a coloured frame: zoom in a little so it falls outside the screen.
                modifier = Modifier.fillMaxSize().graphicsLayer { scaleX = 1.16f; scaleY = 1.16f; transformOrigin = TransformOrigin(0f, 0.5f) },
                onError = { if (url != v.backdropFallback) url = v.backdropFallback },
            )
        }
        // Atmosphere, not content: dimmed, and solid where the text sits.
        Box(Modifier.fillMaxSize().background(Bg.copy(alpha = 0.35f)))
        Box(Modifier.fillMaxSize().background(Brush.horizontalGradient(0f to Bg, 0.3f to Bg.copy(alpha = 0.85f), 0.65f to Bg.copy(alpha = 0.2f), 1f to Color.Transparent)))
        Box(Modifier.fillMaxSize().background(Brush.verticalGradient(0f to Bg.copy(alpha = 0.7f), 0.2f to Color.Transparent, 0.35f to Color.Transparent, 0.7f to Bg)))
    }
}

/** The focused game as a scoreboard, with what OK will play and a reminder of the two buttons. */
@Composable
private fun HeroInfo(m: Match, v: Video, league: League?, state: UiState, inLeague: Boolean) {
    val feed = state.feed!!
    val src = feed.sources[v.src]
    val available = v.availableIn(state.country)
    // Three compact lines: league + OK hint, the fixture on one line, then the version's facts.
    Column(Modifier.padding(start = EDGE, top = 14.dp).width(900.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            // In a league, the rail already says which: no badge.
            if (!inLeague) league?.let { LeagueChip(it, size = 12) }
            // Line heights set: Noto Sans Arabic's taller lines would push the facts onto the row title.
            Text(listOfNotNull(LocalContext.current.gameLine(m), LocalContext.current.matchDate(m)).joinToString(" · "),
                color = Muted, fontSize = 14.sp, lineHeight = 18.sp)
        }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            val (a, b) = sides(m)
            // A fighter has no club, no colours: his name without a roundel (UX); a night keeps its league's letters.
            val crest = if (m.event != null && !m.isNight) 0.dp else 36.dp
            TeamLine(if (a == 0) m.home else m.away, crest = crest, size = 32, badge = dev.highlights.tv.data.Badges.of(m, a))
            if (!m.isNight) {  // an MMA night's own entry has one name
                Text(if (awayFirst(m)) "@" else "VS", fontFamily = Scoreboard, fontSize = 20.sp, color = Muted)
                TeamLine(if (b == 0) m.home else m.away, crest = crest, size = 32, badge = dev.highlights.tv.data.Badges.of(m, b))
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
            // Channel, spoken language, length: each said once (the language as a voice icon and a flag).
            val facts = Color(0xFFCCCCCC)
            // The league's own channel goes unsaid, as on the cards.
            if (src?.official != true) {
                Text(src?.short ?: src?.name ?: v.src, color = facts, fontSize = 15.sp, lineHeight = 20.sp, maxLines = 1)
                Text("·", color = Muted, fontSize = 15.sp)
            }
            Icon(VoiceIcon, feed.languages[v.lang] ?: v.lang, tint = facts, modifier = Modifier.size(17.dp))
            Text(langMark(v.lang) ?: v.lang.uppercase(), fontSize = 16.sp)
            Text("·", color = Muted, fontSize = 15.sp)
            Text(LocalContext.current.fmtLabel(v.fmt, v.dur, feed.football(m.league)) + formatDuration(v.dur).let { if (it.isEmpty()) "" else " $it" },
                color = facts, fontSize = 15.sp, lineHeight = 20.sp, maxLines = 1)
            // Only the exception is shown: "available" is the normal case and needs no badge.
            if (available == false) Pill(LocalContext.current.notIn(state.country),
                bg = Warn.copy(alpha = 0.25f), fg = Warn, icon = Icons.Default.Lock, size = 13)
            else if (opensInYouTube(v, state)) Pill(stringResource(R.string.opens_youtube), bg = Color(0x33FFFFFF), size = 13)
            if (m.videos.size > 1) Text(stringResource(R.string.versions_n, m.videos.size), color = Muted, fontSize = 14.sp)
        }
    }
}

/** YouTube-style card: rounded thumbnail that grows with a white outline on focus, text underneath. */
@Composable
fun MatchCard(m: Match, v: Video, league: League?, state: UiState, showLeague: Boolean,
              onClick: () -> Unit, onFocus: () -> Unit, inLeague: Boolean = false,
              modifier: Modifier = Modifier, width: Dp = CARD_W) {
    var focused by remember { mutableStateOf(false) }
    val available = v.availableIn(state.country)
    val shape = RoundedCornerShape(12.dp)
    Column(Modifier.width(width), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Card(
            onClick = onClick,
            modifier = modifier.fillMaxWidth().aspectRatio(16f / 9f)
                .onFocusChanged { focused = it.isFocused; if (it.isFocused) onFocus() },
            shape = CardDefaults.shape(shape),
            colors = CardDefaults.colors(containerColor = Panel),
            border = CardDefaults.border(focusedBorder = Border(BorderStroke(3.dp, Color.White), shape = shape)),
            scale = CardDefaults.scale(focusedScale = 1.07f),
        ) {
            Box(Modifier.fillMaxSize()) {
                if (state.prefs.spoilerFree) SpoilerArt(m, league)
                else AsyncImage(model = v.thumbnail, contentDescription = null,
                    contentScale = ContentScale.Crop, modifier = Modifier.fillMaxSize())
                if (showLeague && league != null) LeagueChip(league, Modifier.align(Alignment.TopStart).padding(6.dp), size = 10)
                if (available == false) {
                    Box(Modifier.align(Alignment.TopEnd).padding(8.dp).size(26.dp).background(Color(0xE6B3261E), CircleShape),
                        contentAlignment = Alignment.Center) {
                        Icon(Icons.Default.Lock, null, tint = Color.White, modifier = Modifier.size(14.dp))
                    }
                } else if (opensInYouTube(v, state)) {
                    // Only opens in YouTube: YouTube's red play mark in the corner, as the lock is.
                    Box(Modifier.align(Alignment.TopEnd).padding(8.dp).size(width = 28.dp, height = 20.dp)
                        .background(Color(0xFFFF0033), RoundedCornerShape(6.dp)), contentAlignment = Alignment.Center) {
                        Icon(Icons.Default.PlayArrow, stringResource(R.string.opens_youtube), tint = Color.White,
                            modifier = Modifier.size(16.dp))
                    }
                }
                if (v.dur != null) {
                    Pill(formatDuration(v.dur), Modifier.align(Alignment.BottomEnd).padding(6.dp),
                        bg = Color(0xCC000000), size = 11)
                }
            }
        }
        Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(versus(m, short = true), maxLines = 1, overflow = TextOverflow.Ellipsis,
                fontWeight = FontWeight.SemiBold, fontSize = 13.sp,
                color = if (focused) Color.White else Color(0xFFDDDDDD))
            val src = state.feed?.sources?.get(v.src)
            // The league's own channel goes unsaid: the row and the picture already name the league.
            val channel = if (src?.official == true) null else src?.short ?: src?.name ?: v.src
            // Channel and day for every card; one that only opens in YouTube has the mark on its picture.
            // The channel isolated: « CANAL+ » would read « +CANAL » inside an Arabic line.
            // Tennis: the round and the draw, « Quart de finale · Dames » (its channel is the tournament's own).
            // MMA: the night and the weight class alone, « UFC 335 · Poids légers »: with the channel and the day the
            // line was cut (a row holds several nights, the night's name tells them apart; the day is above).
            // In the league's own row « UFC » is said already (« Fight Night · Poids moyens »); in its view the row
            // names the night, the weight class is enough.
            val line = if (m.event != null) listOfNotNull(LocalContext.current.mmaLine(m, league?.name.takeIf { !showLeague }, night = !inLeague, card = true))
                else listOfNotNull(channel?.let { "\u2068$it\u2069" }, LocalContext.current.gameLine(m), LocalContext.current.matchDate(m))
            Text(line.joinToString(" · "),
                color = Muted, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
    }
}

/** Spoiler-free thumbnail: league colours and the two crests, nothing else. */
@Composable
fun SpoilerArt(m: Match, league: League?) {
    val c = vivid(parseColor(league?.color ?: "#303030"))
    Box(Modifier.fillMaxSize().background(Brush.linearGradient(listOf(c, Bg))), contentAlignment = Alignment.Center) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            val (a, b) = sides(m)
            Crest(if (a == 0) m.home else m.away, 34.dp, dev.highlights.tv.data.Badges.of(m, a))
            if (!m.isNight) {
                Text(if (awayFirst(m)) "@" else "VS", fontFamily = Scoreboard, fontSize = 14.sp, color = Color.White.copy(alpha = 0.85f))
                Crest(if (b == 0) m.home else m.away, 34.dp, dev.highlights.tv.data.Badges.of(m, b))
            }
        }
    }
}

/** Material "record voice over": a head speaking. Drawn here to avoid the large extended icon set. */
val VoiceIcon: ImageVector by lazy {
    ImageVector.Builder("Voice", 24.dp, 24.dp, 24f, 24f).apply {
        listOf(
            "M9,9m-4,0a4,4 0,1 1,8 0a4,4 0,1 1,-8 0",
            "M9,15c-2.67,0 -8,1.34 -8,4v2h16v-2c0,-2.66 -5.33,-4 -8,-4z",
            "M16.76,5.36l-1.68,1.69c0.84,1.18 0.84,2.71 0,3.89l1.68,1.69c2.02,-2.02 2.02,-5.07 0,-7.27z",
            "M20.07,2l-1.63,1.63c2.77,3.02 2.77,7.56 0,10.74L20.07,16c3.9,-3.89 3.91,-9.95 0,-14z",
        ).forEach { addPath(PathParser().parsePathString(it).toNodes(), fill = SolidColor(Color.Black)) }
    }.build()
}

/** This version will not play in Ralenti's own player: OK hands it to the YouTube app. */
fun opensInYouTube(v: Video, state: UiState): Boolean = state.prefs.player == "auto" && !v.embed
