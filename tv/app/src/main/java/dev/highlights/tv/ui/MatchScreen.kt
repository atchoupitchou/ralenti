package dev.highlights.tv.ui

import android.os.SystemClock
import dev.highlights.tv.R
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Star
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.ClickableSurfaceDefaults
import androidx.compose.ui.res.pluralStringResource
import androidx.tv.material3.Surface
import androidx.tv.material3.Text
import coil3.compose.AsyncImage
import dev.highlights.tv.UiState
import dev.highlights.tv.data.Match
import dev.highlights.tv.data.Ranking
import dev.highlights.tv.data.availableIn
import dev.highlights.tv.data.flag
import dev.highlights.tv.data.formatDuration
import java.text.DateFormat
import java.util.Date

/** Every version of one game, best first for this user, with where each can be watched. */
@Composable
fun MatchScreen(m: Match, fmt: String?, state: UiState, actions: Actions) {
    val feed = state.feed!!
    val league = feed.leagues.find { it.key == m.league }
    // Opened from a length tab: versions of that length come first.
    val all = remember(m, fmt, state.prefs, state.country) {
        Ranking.rankedVideos(m, state.prefs, state.country, Ranking.statsIndex(feed))
            .sortedBy { if (fmt != null && it.fmt != fmt) 1 else 0 }
    }
    // « Mon pays »: the versions that do not play here are left out, one line says they exist (UX, 15 Dec 2026).
    // « Partout » keeps them, with their lock. A game with none playing here shows them all rather than nothing.
    val ranked = remember(all, state.prefs.onlyHere, state.country) {
        if (!state.prefs.onlyHere || state.country == null) all
        else all.filter { it.availableIn(state.country) != false }.ifEmpty { all }
    }
    // Counted in the whole feed: in « Mon pays », state.feed has already lost the versions that do not play here.
    // None when the locked ones are shown anyway (« Partout », or a game with nothing playing here).
    val elsewhere = if (!state.prefs.onlyHere || state.country == null || ranked.any { it.availableIn(state.country) == false }) 0
        else ((state.allFeed?.matches?.find { it.id == m.id } ?: m).videos).count { it.availableIn(state.country) == false }
    val focus = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { focus.requestFocus() } }
    // The OK that opened this page can arrive more than once: ignore presses for a moment.
    val openedAt = remember { SystemClock.uptimeMillis() }

    Column(Modifier.fillMaxSize()) {
        Box(Modifier.fillMaxWidth().height(230.dp)) {
            Backdrop(ranked.firstOrNull(), league, state.prefs.spoilerFree,
                Modifier.align(Alignment.TopEnd).width(640.dp).height(230.dp))
            Column(Modifier.padding(start = 48.dp, top = 32.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    league?.let { LeagueChip(it, size = 13) }
                    SportMark(league, 14)
                    Text(
                        // MMA: the night's day, not the first video's.
                        listOfNotNull(LocalContext.current.gameLine(m),
                            DateFormat.getDateInstance(DateFormat.FULL).format(Date((if (m.event != null) m.kickoff ?: m.date else m.date) * 1000))).joinToString(" · "),
                        color = Muted, fontSize = 14.sp)
                }
                for (i in if (m.isNight) listOf(0) else sides(m))  // the NBA: the visitor first, as everywhere else in the app
                    TeamLine(if (i == 0) m.home else m.away, crest = if (m.event != null && !m.isNight) 0.dp else 44.dp, size = 36,
                        badge = dev.highlights.tv.data.Badges.of(m, i))
                Text(LocalContext.current.resources.getQuantityString(R.plurals.match_versions, ranked.size, ranked.size),
                    color = Muted, fontSize = 14.sp)
            }
        }
        LazyColumn(
            contentPadding = PaddingValues(start = 48.dp, end = 48.dp, top = 8.dp, bottom = 40.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            itemsIndexed(ranked, key = { _, v -> v.id }) { i, v ->
                val src = feed.sources[v.src]
                val available = v.availableIn(state.country)
                Surface(
                    onClick = { if (SystemClock.uptimeMillis() - openedAt > 1000) actions.play(m, v) },
                    modifier = Modifier.fillMaxWidth().then(if (i == 0) Modifier.focusRequester(focus) else Modifier),
                    shape = ClickableSurfaceDefaults.shape(RoundedCornerShape(12.dp)),
                    colors = rowColors(),
                    border = rowBorder(),
                    scale = ClickableSurfaceDefaults.scale(focusedScale = 1f),  // full width: growing would cross the 48 dp TV safe area; the frame shows the focus
                ) {
                    Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(18.dp)) {
                        Box(Modifier.size(176.dp, 99.dp).clip(RoundedCornerShape(8.dp)).background(PanelHi)) {
                            if (state.prefs.spoilerFree) {
                                Text(flag(src?.country ?: ""), fontSize = 26.sp, modifier = Modifier.align(Alignment.Center))
                            } else {
                                AsyncImage(model = v.thumbnail, contentDescription = null,
                                    contentScale = ContentScale.Crop, modifier = Modifier.fillMaxSize())
                            }
                            if (v.dur != null) Pill(formatDuration(v.dur), Modifier.align(Alignment.BottomEnd).padding(6.dp),
                                bg = Color(0xCC000000), size = 12)
                        }
                        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                                Text("${flag(src?.country ?: "")}  ${src?.name ?: v.src}",
                                    fontWeight = FontWeight.SemiBold, fontSize = 18.sp, color = Color.White)
                                // Only when there is a choice, and never on a version that does not play here.
                                if (i == 0 && ranked.size > 1 && available != false)
                                    Pill(stringResource(R.string.best_for_you), bg = Accent, fg = OnAccent, icon = Icons.Default.Star, size = 12)
                                if (src?.official == true) Pill(stringResource(R.string.official), bg = Color.White.copy(alpha = 0.12f), size = 12)
                            }
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                val glass = Color.White.copy(alpha = 0.12f)  // visible on both row colours
                                Pill(feed.languages[v.lang] ?: v.lang.uppercase(), bg = glass, size = 12)
                                val ctx = LocalContext.current
                                Pill(ctx.fmtLabel(v.fmt, v.dur, feed.football(m.league)), bg = glass, size = 12)
                                Pill(ctx.getString(R.string.posted, ctx.ago(v.published)), bg = glass, size = 12)
                                if (v.views != null) Pill(ctx.viewsLabel(v.views), bg = glass, size = 12)
                                if (opensInYouTube(v, state)) Pill(stringResource(R.string.opens_youtube), bg = glass, size = 12)
                            }
                            when (available) {
                                false -> Pill(LocalContext.current.notIn(state.country) +
                                    LocalContext.current.whereAvailable(v.region),
                                    bg = Warn.copy(alpha = 0.2f), fg = Warn, icon = Icons.Default.Lock, size = 12)
                                true -> Text(stringResource(R.string.available_here), color = Ok, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                                null -> {}
                            }
                            if (!state.prefs.spoilerFree) {
                                Text(v.title, color = Muted, fontSize = 13.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                            }
                        }
                    }
                }
            }
            // Focusable, so Down reaches it (a plain line under the last card was never seen on the TV, UX); OK opens
            // the country screen, as on /tv.
            if (elsewhere > 0) item {
                Surface(
                    onClick = actions.openCountry,
                    shape = ClickableSurfaceDefaults.shape(RoundedCornerShape(12.dp)),
                    colors = rowColors(),
                    border = rowBorder(),
                    scale = ClickableSurfaceDefaults.scale(focusedScale = 1f),
                ) {
                    Row(Modifier.padding(horizontal = 18.dp, vertical = 14.dp), verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                        Text(pluralStringResource(R.plurals.versions_elsewhere, elsewhere, elsewhere), fontSize = 15.sp)
                        Text(stringResource(R.string.see_other_country) + " →", fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                    }
                }
            }
        }
    }
}
