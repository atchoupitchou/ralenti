package dev.highlights.tv.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Text
import dev.highlights.tv.R
import dev.highlights.tv.UiState
import dev.highlights.tv.data.Prefs
import dev.highlights.tv.data.toggleClub

/** Which clubs of one league the lists show: All, None, then each club to tick. Saved at once. */
@Composable
fun ClubsScreen(state: UiState, leagueKey: String, onPrefs: ((Prefs) -> Prefs) -> Unit) {
    val league = state.feed?.leagues?.find { it.key == leagueKey } ?: return
    val picked = state.prefs.clubs[leagueKey]
    val first = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { first.requestFocus() } }
    Column(Modifier.fillMaxSize().padding(horizontal = 64.dp, vertical = 36.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Text(stringResource(R.string.clubs_title, league.name).uppercase(), fontFamily = Condensed, fontSize = 34.sp,
            color = Color.White)
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Chip(picked == null, { onPrefs { it.copy(clubs = it.clubs - leagueKey) } },
                stringResource(R.string.clubs_all), Modifier.focusRequester(first))
            Chip(picked?.isEmpty() == true, { onPrefs { it.copy(clubs = it.clubs + (leagueKey to emptySet())) } },
                stringResource(R.string.clubs_none))
        }
        LazyVerticalGrid(GridCells.Fixed(4), contentPadding = PaddingValues(bottom = 48.dp),
            horizontalArrangement = Arrangement.spacedBy(10.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            items(league.teams, key = { it[0] }) { (key, name) ->
                Chip(picked == null || key in picked, { onPrefs { it.copy(clubs = toggleClub(it.clubs, league, key)) } }, name)
            }
        }
    }
}
