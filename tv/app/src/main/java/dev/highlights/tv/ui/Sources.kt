package dev.highlights.tv.ui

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
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.ClickableSurfaceDefaults
import androidx.tv.material3.Surface
import androidx.tv.material3.Text
import dev.highlights.tv.UiState
import dev.highlights.tv.data.Ranking
import dev.highlights.tv.data.SourceStat
import dev.highlights.tv.data.flag
import dev.highlights.tv.data.formatDuration

private val MEDALS = listOf(Color(0xFFFFC94D), Color(0xFFCFD8DC), Color(0xFFD7A15E))

/** "Which country has the best highlights?" per league, in the chosen language. */
@Composable
fun SourcesScreen(state: UiState, actions: Actions) {
    val feed = state.feed ?: return
    var lang by remember { mutableStateOf(state.prefs.language) }
    val first = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { first.requestFocus() } }
    val ctx = LocalContext.current

    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 64.dp, vertical = 36.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item {
            Text(stringResource(R.string.best_channels).uppercase(), fontFamily = Condensed, fontSize = 36.sp, color = Color.White)
            Text(stringResource(R.string.sources_h, ctx.fmtLabel(state.prefs.format)),
                color = Muted, fontSize = 15.sp)
        }
        item {
            LazyRow(Modifier.padding(vertical = 8.dp), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                items(feed.languages.entries.toList(), key = { it.key }) { (code, name) ->
                    Chip(selected = code == lang, onClick = { lang = code }, label = name,
                        modifier = if (code == state.prefs.language) Modifier.focusRequester(first) else Modifier)
                }
            }
        }
        for (league in feed.leagues.sortedBy { state.prefs.leagues.indexOf(it.key).let { i -> if (i < 0) 99 else i } }) {
            val ranked = Ranking.bestSources(feed, league.key, lang, state.prefs.format)
            item(key = league.key) {
                Row(Modifier.padding(top = 16.dp), verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Box(Modifier.size(5.dp, 22.dp).background(vivid(parseColor(league.color)), RoundedCornerShape(3.dp)))
                    Text(league.name.uppercase(), fontFamily = Condensed, fontSize = 22.sp, color = Color.White)
                    Text(sportEmoji(league.sport), fontSize = 16.sp)
                }
                if (ranked.isEmpty()) {
                    val others = feed.stats.filter { it.league == league.key }
                        .sortedByDescending { Ranking.sourceScore(it, state.prefs.format) }
                        .map { it.lang }.distinct().take(3)
                        .joinToString(", ") { feed.languages[it] ?: it }
                    Text(ctx.getString(R.string.no_channel_in, feed.languages[lang] ?: lang) +
                        if (others.isNotEmpty()) " " + ctx.getString(R.string.available_langs, others) else "", color = Muted,
                        modifier = Modifier.padding(top = 6.dp))
                }
            }
            items(ranked.take(4), key = { "${league.key}-${it.src}-${it.lang}" }) { s ->
                SourceRow(ranked.indexOf(s) + 1, s, state, actions)
            }
        }
    }
}

@Composable
private fun SourceRow(rank: Int, s: SourceStat, state: UiState, actions: Actions) {
    val src = state.feed!!.sources[s.src]
    val ctx = LocalContext.current
    Surface(
        onClick = { src?.channel?.let { actions.openUrl("https://www.youtube.com/channel/$it/videos") } },
        modifier = Modifier.fillMaxWidth(),
        shape = ClickableSurfaceDefaults.shape(RoundedCornerShape(12.dp)),
        colors = rowColors(),
        border = rowBorder(),
        scale = ClickableSurfaceDefaults.scale(focusedScale = 1.02f),
    ) {
        Row(Modifier.padding(horizontal = 16.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            Box(Modifier.size(34.dp).background(MEDALS.getOrElse(rank - 1) { PanelHi }, CircleShape),
                contentAlignment = Alignment.Center) {
                Text("$rank", fontFamily = Condensed, fontSize = 18.sp, color = if (rank <= 3) Bg else Color.White)
            }
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text("${flag(s.country)}  ${src?.name ?: s.src}", color = Color.White,
                        fontWeight = FontWeight.SemiBold, fontSize = 17.sp)
                    Text(ctx.countryName(s.country), color = Muted, fontSize = 14.sp)
                    if (src?.official == true) Pill(ctx.getString(R.string.official), size = 11)
                }
                val mainFormat = s.formats.maxByOrNull { it.value }?.key
                Text(listOfNotNull(
                    s.medianDur?.let { "~${formatDuration(it)}" },
                    mainFormat?.let { ctx.getString(R.string.mostly, ctx.fmtLabel(it)) },
                    if (s.medianDelayH < 0.5) ctx.getString(R.string.first_to_post)
                    else ctx.getString(R.string.after_first, s.medianDelayH.toString()),
                ).joinToString("  ·  "), color = Muted, fontSize = 14.sp)
            }
            // Coverage as a bar: the main thing this screen compares.
            Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text(ctx.getString(R.string.games_of, s.matches, s.of), color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                Box(Modifier.width(140.dp).height(6.dp).background(PanelHi, RoundedCornerShape(3.dp))) {
                    Box(Modifier.width(140.dp * s.coverage.toFloat().coerceIn(0f, 1f)).height(6.dp)
                        .background(Accent, RoundedCornerShape(3.dp)))
                }
            }
        }
    }
}
