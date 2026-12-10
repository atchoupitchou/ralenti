package dev.highlights.tv.phone

import androidx.compose.foundation.gestures.scrollBy
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Icon
import androidx.tv.material3.Text
import dev.highlights.tv.ui.caps
import dev.highlights.tv.BuildConfig
import dev.highlights.tv.R
import dev.highlights.tv.UiState
import dev.highlights.tv.UpdatePhase
import dev.highlights.tv.data.League
import dev.highlights.tv.data.Prefs
import dev.highlights.tv.data.resetPrefs
import dev.highlights.tv.data.placeOf
import dev.highlights.tv.ui.Accent
import dev.highlights.tv.ui.toggleSport
import dev.highlights.tv.data.VideoCodecs
import dev.highlights.tv.data.flag
import dev.highlights.tv.data.moveLeague
import dev.highlights.tv.data.CUSTOM
import dev.highlights.tv.data.PRESETS
import dev.highlights.tv.data.PresetPlan
import dev.highlights.tv.data.presetLeagues
import dev.highlights.tv.data.gamesPerWeek
import dev.highlights.tv.ui.presetName
import dev.highlights.tv.ui.presetHint
import dev.highlights.tv.ui.leagueGroups
import dev.highlights.tv.data.qualityLabel
import dev.highlights.tv.ui.Condensed
import dev.highlights.tv.ui.LANG_FLAGS
import dev.highlights.tv.ui.Logo
import dev.highlights.tv.ui.Muted
import dev.highlights.tv.ui.Panel
import dev.highlights.tv.ui.fmtLabel
import dev.highlights.tv.ui.languagesOf
import dev.highlights.tv.ui.LangChoice
import dev.highlights.tv.ui.langFlag
import dev.highlights.tv.ui.appLangChoices
import dev.highlights.tv.ui.vidLangChoices
import dev.highlights.tv.ui.pickAppLang
import dev.highlights.tv.ui.leaguesOf
import dev.highlights.tv.ui.sportEmoji
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.heightIn
import androidx.compose.ui.graphics.Brush
import dev.highlights.tv.ui.OnAccent
import dev.highlights.tv.ui.PanelHi
import dev.highlights.tv.ui.parseColor
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.foundation.lazy.items
import dev.highlights.tv.ui.versionLabel
import dev.highlights.tv.ui.newsDate

private val LENGTHS = listOf("short" to R.string.len_short, "extended" to R.string.len_extended, "condensed" to R.string.len_condensed)

/**
 * The leagues to tap, in the TV's groups (L'essentiel, the other football by continent, then each
 * other sport), each with its flag; a link per group takes all its leagues. The number is the
 * league's place on the home screen.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun LeagueChips(state: UiState, selected: List<String>, onChange: (List<String>) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        leagueGroups(state).forEachIndexed { g, group ->
            Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth().padding(top = if (g == 0) 0.dp else 10.dp)) {
                Text(listOfNotNull(group.emoji, group.label).joinToString("  "), color = Color.White, fontSize = 15.sp,
                    fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                if (group.leagues.size > 1) {
                    val all = group.leagues.all { it.key in selected }
                    Text(stringResource(if (all) R.string.sport_none else R.string.sport_all), color = Accent, fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.clip(RoundedCornerShape(8.dp)).clickable { onChange(toggleSport(selected, group.leagues)) }
                            .padding(horizontal = 8.dp, vertical = 6.dp))
                }
            }
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                group.leagues.forEach { lg ->
                    val i = selected.indexOf(lg.key)
                    LeagueChip(lg, i) { onChange(if (i >= 0) selected - lg.key else selected + lg.key) }
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun LengthChips(selected: String, onPick: (String) -> Unit) {
    val ctx = LocalContext.current
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        LENGTHS.forEach { (f, len) ->
            PChip(selected == f, "${ctx.fmtLabel(f)} · ${stringResource(len)}", { onPick(f) })
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun LanguageChips(choices: List<LangChoice>, selected: String?, onPick: (String?) -> Unit) {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        choices.forEach { c -> PChip(selected == c.code, c.label, { onPick(c.code) }, leading = langFlag(c.flagOf)) }
    }
}

/** Every setting on one page to scroll; each change applies at once. */
@OptIn(ExperimentalLayoutApi::class, ExperimentalFoundationApi::class)
@Composable
fun PhoneSettings(state: UiState, update: ((Prefs) -> Prefs) -> Unit, onBack: () -> Unit,
                  onCheckUpdate: () -> Unit, onUpdate: () -> Unit, toSpoilers: Boolean = false) {
    val p = state.prefs
    // From the home's « Spoiler-free » pill: down to that setting (lazy items: scroll until it is laid out).
    val list = androidx.compose.foundation.lazy.rememberLazyListState()
    // Below the sticky header (status bar + 56 dp), not under it.
    val headerPx = with(androidx.compose.ui.platform.LocalDensity.current) {
        (WindowInsets.statusBars.getTop(this) + 64.dp.roundToPx())
    }
    androidx.compose.runtime.LaunchedEffect(toSpoilers) {
        if (!toSpoilers) return@LaunchedEffect
        repeat(20) {
            list.layoutInfo.visibleItemsInfo.firstOrNull { it.key == "spoilers" }?.let { list.animateScrollToItem(it.index, -headerPx); return@LaunchedEffect }
            if (!list.canScrollForward) return@LaunchedEffect
            list.scrollBy(600f)
        }
    }
    val leagues = leaguesOf(state)
    val bottom = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()
    LazyColumn(Modifier.fillMaxSize(), state = list,
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = bottom + 24.dp),
        verticalArrangement = Arrangement.spacedBy(26.dp)) {
        stickyHeader {
            Row(Modifier.fillMaxWidth().background(dev.highlights.tv.ui.Bg).statusBarsPadding().height(56.dp),
                verticalAlignment = Alignment.CenterVertically) {
                RoundIcon(Icons.AutoMirrored.Filled.ArrowBack, stringResource(R.string.back), onClick = onBack)
                Text(stringResource(R.string.settings), fontFamily = Condensed, fontWeight = FontWeight.ExtraBold,
                    fontSize = 26.sp, color = Color.White)
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.presets_t), stringResource(R.string.phone_presets_h))
                PresetChips(state) { k -> update { it.copy(preset = k) } }
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.leagues), stringResource(R.string.phone_leagues_h))
                LeagueChips(state, p.leagues) { l -> update { it.copy(leagues = l) } }
            }
        }
        val shown = p.leagues.mapNotNull { k -> leagues.find { it.key == k } }
        if (shown.size > 1) item {
            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                PSectionTitle(stringResource(R.string.order_title))
                shown.forEachIndexed { i, lg ->
                    Row(Modifier.fillMaxWidth().background(Panel, RoundedCornerShape(12.dp)).padding(start = 14.dp),
                        verticalAlignment = Alignment.CenterVertically) {
                        Text("${i + 1}", color = Muted, fontSize = 14.sp, fontWeight = FontWeight.Bold, modifier = Modifier.width(26.dp))
                        Text("${sportEmoji(lg.sport)}  ${lg.name}", color = Color.White, fontSize = 15.sp, modifier = Modifier.weight(1f))
                        val visible = leagues.map { it.key }.toSet()
                        RoundIcon(Icons.Default.KeyboardArrowUp, null, enabled = i > 0) {
                            update { it.copy(leagues = moveLeague(it.leagues, visible, lg.key, -1)) }
                        }
                        RoundIcon(Icons.Default.KeyboardArrowDown, null, enabled = i < shown.lastIndex) {
                            update { it.copy(leagues = moveLeague(it.leagues, visible, lg.key, 1)) }
                        }
                    }
                }
            }
        }
        item {
            val ctx = LocalContext.current
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.app_lang), null)
                LanguageChips(appLangChoices(), p.appLang) { c -> if (c != p.appLang) pickAppLang(ctx, c, update) }
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.vid_lang), null)
                LanguageChips(vidLangChoices(state), p.language) { c -> update { it.copy(language = c) } }
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.country_what), stringResource(if (p.onlyHere) R.string.switch_mine_h else R.string.switch_all_h))
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    PChip(p.onlyHere, stringResource(R.string.switch_mine), { update { it.copy(onlyHere = true) } },
                        leading = state.country?.let { flag(it) } ?: "📍")
                    PChip(!p.onlyHere, stringResource(R.string.switch_all), { update { it.copy(onlyHere = false) } }, leading = "🌍")
                }
            }
        }
        item(key = "spoilers") {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.spoilers), stringResource(R.string.spoilers_h))
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    PChip(!p.spoilerFree, stringResource(R.string.show_everything), { update { it.copy(spoilerFree = false) } })
                    PChip(p.spoilerFree, stringResource(R.string.spoiler_free), { update { it.copy(spoilerFree = true) } })
                }
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.play_with))
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    PChip(p.player == "auto", stringResource(R.string.player_builtin), { update { it.copy(player = "auto") } })
                    PChip(p.player == "youtube", "YouTube", { update { it.copy(player = "youtube") } })
                }
            }
        }
        if (p.player == "auto") item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.quality_title),
                    stringResource(R.string.hw_decoders, VideoCodecs.label().ifEmpty { "—" }))
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOfNotNull("auto", "hd2160".takeIf { VideoCodecs.vp9Uhd }, "hd1080", "hd720", "large").forEach { q ->
                        PChip(p.quality == q, if (q == "auto") stringResource(R.string.quality_auto) else qualityLabel(q),
                            { update { it.copy(quality = q) } })
                    }
                }
            }
        }
        if (p.player == "auto") item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.subtitles_title))
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    PChip(!p.subtitles, stringResource(R.string.subtitles_off), { update { it.copy(subtitles = false) } })
                    PChip(p.subtitles, stringResource(R.string.subtitles_on), { update { it.copy(subtitles = true) } })
                }
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.version))
                // Seven taps on the number switch the hidden test channel.
                var taps by remember { mutableIntStateOf(0) }
                var last by remember { mutableLongStateOf(0L) }
                var said by remember { mutableStateOf<Boolean?>(null) }
                Text(stringResource(R.string.version_h, versionLabel(state)), color = Muted, fontSize = 13.sp,
                    modifier = Modifier.clickable {
                        val now = System.currentTimeMillis()
                        taps = if (now - last < 1500) taps + 1 else 1
                        last = now
                        if (taps >= 7) { taps = 0; val on = !state.prefs.testChannel; update { it.copy(testChannel = on) }; said = on }
                    })
                said?.let { Text(stringResource(if (it) R.string.test_on else R.string.test_off), color = Accent, fontSize = 13.sp) }
                val u = state.update
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    PButton(if (u != null) stringResource(R.string.update_title, u.version) else stringResource(R.string.update_check),
                        if (u != null) onUpdate else onCheckUpdate, primary = u != null)
                    when (state.updating) {
                        UpdatePhase.Checking -> Text(stringResource(R.string.update_checking), color = Muted, fontSize = 13.sp)
                        UpdatePhase.UpToDate -> Text(stringResource(R.string.update_none), color = Muted, fontSize = 13.sp)
                        else -> Unit
                    }
                }
            }
        }
        // What changed, newest first.
        item { PSectionTitle(stringResource(R.string.tab_news)) }
        items(state.changelog?.versions.orEmpty(), key = { "news-" + it.version }) { e ->
            Column(Modifier.fillMaxWidth().background(Panel, RoundedCornerShape(12.dp)).padding(14.dp),
                verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Text(e.version, fontFamily = Condensed, fontSize = 20.sp, color = Accent)
                    Text(listOfNotNull(newsDate(e.date), e.releases.takeIf { it.size > 1 }?.let { "${it.first()} – ${it.last()}" })
                        .joinToString(" · "), color = Muted, fontSize = 12.sp)
                }
                Text(e.text(java.util.Locale.getDefault().toLanguageTag()), color = Color.White, fontSize = 14.sp, lineHeight = 20.sp)
            }
        }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                PSectionTitle(stringResource(R.string.reset_title), stringResource(R.string.reset_h))
                // A window to confirm, as on the TV: a stray tap must not wipe every choice.
                var asking by remember { mutableStateOf(false) }
                PButton(stringResource(R.string.reset_btn), { asking = true }, primary = false)
                if (asking) androidx.compose.ui.window.Dialog(onDismissRequest = { asking = false }) {
                    Column(Modifier.fillMaxWidth().background(Panel, androidx.compose.foundation.shape.RoundedCornerShape(16.dp)).padding(20.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        Text(stringResource(R.string.reset_confirm_t), color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                        Text(stringResource(R.string.reset_confirm_h), color = Muted, fontSize = 14.sp)
                        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                            PButton(stringResource(R.string.cancel), { asking = false })
                            PButton(stringResource(R.string.reset_btn), { asking = false; update { resetPrefs(it) } }, primary = false)
                        }
                    }
                }
            }
        }
    }
}

@Composable
internal fun RoundIcon(icon: ImageVector, label: String?, enabled: Boolean = true, onClick: () -> Unit) {
    Box(Modifier.size(48.dp).clip(CircleShape).clickable(enabled = enabled, onClick = onClick), contentAlignment = Alignment.Center) {
        Icon(icon, label, tint = if (enabled) Color.White else Muted.copy(alpha = 0.4f), modifier = Modifier.size(24.dp))
    }
}

/** First run: what Ralenti is, then the four choices on one page to scroll, and a button that stays. */
@Composable
fun PhoneOnboarding(state: UiState, update: ((Prefs) -> Prefs) -> Unit, onDone: () -> Unit) {
    val p = state.prefs
    Column(Modifier.fillMaxSize()) {
        LazyColumn(Modifier.weight(1f).fillMaxWidth(),
            contentPadding = PaddingValues(horizontal = 20.dp, vertical = 16.dp),
            verticalArrangement = Arrangement.spacedBy(28.dp)) {
            item {
                Column(Modifier.statusBarsPadding().padding(top = 16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Logo(34.dp)
                    Spacer(Modifier.height(8.dp))
                    Text(stringResource(R.string.intro_title).caps(), fontFamily = Condensed, fontWeight = FontWeight.ExtraBold,
                        fontSize = 34.sp, lineHeight = 36.sp, color = Color.White)
                    Text(stringResource(R.string.intro_sub), color = Muted, fontSize = 16.sp)
                }
            }
            item {
                Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    PSectionTitle(stringResource(R.string.onb_leagues_t), stringResource(R.string.onb_leagues_h))
                    PresetChips(state) { k -> update { it.copy(preset = k) } }
                }
            }
            item {
                Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    PSectionTitle(stringResource(R.string.country_what),
                        stringResource(if (p.onlyHere) R.string.switch_mine_h else R.string.switch_all_h))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        PChip(p.onlyHere, stringResource(R.string.switch_mine), { update { it.copy(onlyHere = true) } }, leading = "📍")
                        PChip(!p.onlyHere, stringResource(R.string.switch_all), { update { it.copy(onlyHere = false) } }, leading = "🌍")
                    }
                }
            }
        }
        Column(Modifier.fillMaxWidth().background(Panel).navigationBarsPadding().padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(6.dp)) {
            PButton(stringResource(R.string.start_watching), onDone, Modifier.fillMaxWidth(), enabled = p.leagues.isNotEmpty())
            if (p.leagues.isEmpty()) Text(stringResource(R.string.pick_one_league), color = Muted, fontSize = 13.sp,
                modifier = Modifier.align(Alignment.CenterHorizontally))
        }
    }
}

/** Which clubs of one league the lists show: All, None, then each club to tick. Saved at once. */
@OptIn(ExperimentalLayoutApi::class, ExperimentalFoundationApi::class)
@Composable
fun PhoneClubs(state: UiState, leagueKey: String, update: ((Prefs) -> Prefs) -> Unit, onBack: () -> Unit) {
    val league = state.feed?.leagues?.find { it.key == leagueKey } ?: return onBack()
    val picked = state.prefs.clubs[leagueKey]
    val bottom = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()
    LazyColumn(Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = bottom + 24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)) {
        stickyHeader {
            Row(Modifier.fillMaxWidth().background(dev.highlights.tv.ui.Bg).statusBarsPadding().height(56.dp),
                verticalAlignment = Alignment.CenterVertically) {
                RoundIcon(Icons.AutoMirrored.Filled.ArrowBack, stringResource(R.string.back), onClick = onBack)
                Text(stringResource(R.string.clubs_title, league.name), fontFamily = Condensed, fontWeight = FontWeight.ExtraBold,
                    fontSize = 22.sp, color = Color.White, maxLines = 1)
            }
        }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                PChip(picked == null, stringResource(R.string.clubs_all), { update { it.copy(clubs = it.clubs - leagueKey) } })
                PChip(picked?.isEmpty() == true, stringResource(R.string.clubs_none),
                    { update { it.copy(clubs = it.clubs + (leagueKey to emptySet())) } })
            }
        }
        item {
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                for ((key, name) in league.teams) {
                    PChip(picked == null || key in picked, name,
                        { update { it.copy(clubs = dev.highlights.tv.data.toggleClub(it.clubs, league, key)) } })
                }
            }
        }
    }
}

/** The presets as chips (Custom only when it applies), then what the chosen one holds. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun PresetChips(state: UiState, onPick: (String) -> Unit) {
    val p = state.prefs
    val names = leaguesOf(state).associate { it.key to it.name }
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        (PRESETS + listOfNotNull(CUSTOM.takeIf { p.preset == CUSTOM || p.customLeagues.isNotEmpty() })).forEach { k ->
            PChip(k == p.preset, stringResource(presetName(k)), { onPick(k) })
        }
    }
    val plan = if (p.preset == CUSTOM) PresetPlan(p.customLeagues.ifEmpty { p.leagues }.filter { it in names }, emptyList())
        else presetLeagues(p.preset, state.allFeed)
    val home = plan.added.mapNotNull { names[it] }.takeIf { it.isNotEmpty() }
        ?.let { stringResource(R.string.preset_home, it.joinToString(", ")) }
    Text(listOfNotNull(stringResource(presetHint(p.preset)), home).joinToString(" "), color = Muted, fontSize = 14.sp)
    Text(stringResource(R.string.preset_count, plan.leagues.size, gamesPerWeek(state.allFeed, plan.leagues)),
        color = Accent, fontSize = 13.sp)
}

/**
 * A league to tap, as on TV: followed, its colour, the green outline and its place on the home
 * screen; not followed, dark with a thin stripe of its colour on the left. Thumb-sized.
 */
@Composable
private fun LeagueChip(lg: League, index: Int, onClick: () -> Unit) {
    val on = index >= 0
    val tint = parseColor(lg.color)
    // Less round than the other chips: a pill's curve would hide the stripe.
    val shape = RoundedCornerShape(10.dp)
    Box(
        Modifier.clip(shape)
            .background(Panel)
            .then(if (on) Modifier.background(Brush.horizontalGradient(listOf(tint.copy(alpha = 0.75f), Color.Transparent))) else Modifier)
            .border(if (on) 2.dp else 1.dp, if (on) Accent else PanelHi, shape)
            .clickable(onClick = onClick)
            .heightIn(min = 40.dp)
            .height(IntrinsicSize.Min),
    ) {
        if (!on) Box(Modifier.align(Alignment.CenterStart).fillMaxHeight().width(3.dp).background(tint))
        Row(Modifier.align(Alignment.CenterStart).padding(horizontal = 14.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            if (on) Box(Modifier.size(20.dp).background(Accent, RoundedCornerShape(10.dp)), contentAlignment = Alignment.Center) {
                Text("${index + 1}", color = OnAccent, fontSize = 11.sp, fontWeight = FontWeight.Bold)
            }
            Text(placeOf(lg.key).flag, fontSize = 14.sp)
            Text(lg.name, color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
        }
    }
}
