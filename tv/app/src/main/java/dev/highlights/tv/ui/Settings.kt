package dev.highlights.tv.ui

import dev.highlights.tv.UpdatePhase
import dev.highlights.tv.BuildConfig
import androidx.activity.compose.BackHandler
import dev.highlights.tv.R
import androidx.compose.ui.res.stringResource
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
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
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.ui.text.input.ImeAction
import androidx.tv.material3.ClickableSurfaceDefaults
import androidx.tv.material3.Surface
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusProperties
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Button
import androidx.tv.material3.Text
import dev.highlights.tv.Launcher
import dev.highlights.tv.UiState
import dev.highlights.tv.data.League
import dev.highlights.tv.data.Prefs
import dev.highlights.tv.data.moveLeague
import dev.highlights.tv.data.qualityLabel
import dev.highlights.tv.data.VideoCodecs
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.runtime.key
import androidx.compose.ui.input.key.Key
import androidx.compose.ui.input.key.KeyEventType
import androidx.compose.ui.input.key.key
import androidx.compose.ui.input.key.onPreviewKeyEvent
import androidx.compose.ui.input.key.type
import androidx.tv.material3.Border
import dev.highlights.tv.data.flag

private val DEFAULT_LEAGUES = listOf(
    League("nba", "NBA", "basketball", "#1D428A"),
    League("epl", "Premier League", "football", "#3D195B"),
    League("laliga", "LaLiga", "football", "#FF4B44"),
    League("seriea", "Serie A", "football", "#008FD7"),
    League("bundesliga", "Bundesliga", "football", "#D20515"),
    League("ligue1", "Ligue 1", "football", "#091C3E"),
    League("eredivisie", "Eredivisie", "football", "#E4002B"),
    League("ligaportugal", "Liga Portugal", "football", "#0A2240"),
    League("saudi", "Saudi Pro League", "football", "#00843D"),
    League("superlig", "Süper Lig", "football", "#E30A17"),
    League("betclicelite", "Betclic Élite", "basketball", "#1A2A5E"),
    League("euroleague", "EuroLeague", "basketball", "#F05A22"),
    League("ucl", "Champions League", "football", "#0A1F5C"),
    League("uel", "Europa League", "football", "#F26B1D"),
    League("uecl", "Conference League", "football", "#16A34A"),
    League("unl", "Nations League", "football", "#1E3A8A"),
)
private val DEFAULT_LANGUAGES = listOf(
    "en" to "English", "fr" to "Français", "es" to "Español", "de" to "Deutsch", "it" to "Italiano",
    "pt" to "Português", "nl" to "Nederlands", "tr" to "Türkçe", "ar" to "العربية",
)
val LANG_FLAGS = mapOf("en" to "GB", "fr" to "FR", "es" to "ES", "de" to "DE", "it" to "IT",
    "pt" to "PT", "nl" to "NL", "tr" to "TR", "ar" to "SA")

private class FormatChoice(val key: String, val length: Int, val what: Int, val bar: Float)

private val FORMATS = listOf(
    FormatChoice("short", R.string.len_short, R.string.what_short, 0.18f),
    FormatChoice("extended", R.string.len_extended, R.string.what_extended, 0.5f),
    FormatChoice("condensed", R.string.len_condensed, R.string.what_condensed, 1f),
)

private fun leaguesOf(state: UiState) = state.feed?.leagues ?: DEFAULT_LEAGUES
private fun languagesOf(state: UiState) = state.feed?.languages?.toList() ?: DEFAULT_LANGUAGES

// ---------- Pickers, shared by the first-run steps and Settings ----------

/** Rows on the home screen follow the order of selection, so the badge shows that number. */
@Composable
private fun LeaguePicker(leagues: List<League>, selected: List<String>, first: FocusRequester?,
                         height: Dp = 68.dp, below: FocusRequester? = null, compact: Boolean = false,
                         onToggle: (String) -> Unit) {
    // Low tiles, emoji beside the name: all the leagues and the buttons fit on one TV screen.
    // Past five rows of three (16 leagues), the first run lays them out four by four.
    val cols = if (compact && leagues.size > 15) 4 else 3
    val narrow = cols == 4
    Column(verticalArrangement = Arrangement.spacedBy(if (height < 56.dp) 8.dp else if (height < 68.dp) 10.dp else 12.dp)) {
        leagues.chunked(cols).forEachIndexed { row, chunk ->
            Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                chunk.forEachIndexed { i, lg ->
                    val index = selected.indexOf(lg.key)
                    OptionTile(
                        selected = index >= 0,
                        onClick = { onToggle(lg.key) },
                        modifier = (if (row == 0 && i == 0 && first != null) Modifier.focusRequester(first) else Modifier)
                            // Nothing under this tile (last row, or the short row above it): Down goes to the buttons.
                            .then(if (below != null && row * cols + i + cols >= leagues.size)
                                Modifier.focusProperties { down = below } else Modifier),
                        width = if (narrow) 196.dp else 240.dp,
                        height = height,
                        tint = parseColor(lg.color),
                        badge = (index + 1).toString(),
                    ) {
                        Row(Modifier.padding(end = if (narrow) 22.dp else 30.dp), verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(if (narrow) 8.dp else 10.dp)) {
                            Text(leagueEmoji(lg), fontSize = if (narrow) 16.sp else 18.sp)
                            Text(lg.name.uppercase(), fontFamily = Condensed, fontSize = if (narrow) 16.sp else 20.sp,
                                color = Color.White, maxLines = 1)
                        }
                    }
                }
            }
        }
    }
}

/**
 * The home rows in order, as chips. OK picks a league up, Left/Right move it, OK or Back drops it.
 * No long press: TV remotes make it awkward, and OK-then-arrows is discoverable from the hint.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun LeagueOrder(leagues: List<League>, order: List<String>, onMove: (String, Int) -> Unit) {
    val byKey = leagues.associateBy { it.key }
    val shown = order.mapNotNull { byKey[it] }
    var held by remember { mutableStateOf<String?>(null) }
    val requesters = remember { mutableMapOf<String, FocusRequester>() }
    BackHandler(enabled = held != null) { held = null }
    // The moved chip is recomposed at its new place: keep the focus on it.
    LaunchedEffect(order) { held?.let { k -> runCatching { requesters[k]?.requestFocus() } } }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        FlowRow(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            shown.forEachIndexed { i, lg ->
                key(lg.key) {
                    val isHeld = held == lg.key
                    val shape = RoundedCornerShape(10.dp)
                    Surface(
                        onClick = { held = if (isHeld) null else lg.key },
                        modifier = Modifier
                            .focusRequester(requesters.getOrPut(lg.key) { FocusRequester() })
                            .onPreviewKeyEvent { e ->
                                if (!isHeld || e.type != KeyEventType.KeyDown) return@onPreviewKeyEvent false
                                when (e.key) {
                                    Key.DirectionLeft -> { onMove(lg.key, -1); true }
                                    Key.DirectionRight -> { onMove(lg.key, 1); true }
                                    Key.DirectionUp, Key.DirectionDown -> true   // stay on the chip while moving
                                    else -> false
                                }
                            },
                        shape = ClickableSurfaceDefaults.shape(shape),
                        colors = ClickableSurfaceDefaults.colors(
                            containerColor = if (isHeld) Accent else Panel,
                            contentColor = if (isHeld) OnAccent else Color.White,
                            focusedContainerColor = if (isHeld) Accent else Color.White,
                            focusedContentColor = if (isHeld) OnAccent else Bg,
                        ),
                        border = ClickableSurfaceDefaults.border(
                            focusedBorder = Border(BorderStroke(3.dp, if (isHeld) Color.White else Color.Transparent), shape = shape),
                        ),
                        scale = ClickableSurfaceDefaults.scale(focusedScale = if (isHeld) 1.1f else 1.05f),
                    ) {
                        Row(Modifier.padding(horizontal = 12.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            if (isHeld) Text("◀", fontSize = 13.sp)
                            Text("${i + 1}", fontWeight = FontWeight.Bold, fontSize = 15.sp)
                            Box(Modifier.size(10.dp).background(vivid(parseColor(lg.color)), CircleShape))
                            Text(lg.name.uppercase(), fontFamily = Condensed, fontSize = 18.sp, maxLines = 1)
                            if (isHeld) Text("▶", fontSize = 13.sp)
                        }
                    }
                }
            }
        }
        if (held != null) Text(stringResource(R.string.order_moving), color = Accent, fontSize = 14.sp)
    }
}

@Composable
private fun FormatPicker(selected: String, first: FocusRequester?, height: Dp = 140.dp, below: FocusRequester? = null,
                         onPick: (String) -> Unit) {
    Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
        FORMATS.forEachIndexed { i, f ->
            OptionTile(
                selected = f.key == selected,
                onClick = { onPick(f.key) },
                modifier = (if (i == 0 && first != null) Modifier.focusRequester(first) else Modifier)
                    .then(if (below != null) Modifier.focusProperties { down = below } else Modifier),
                width = 260.dp, height = height,
            ) {
                Text(LocalContext.current.fmtLabel(f.key).uppercase(), fontFamily = Condensed, fontSize = 24.sp, color = Color.White)
                Text(stringResource(f.length), color = Color.White, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                Text(stringResource(f.what), color = Muted, fontSize = 13.sp)
                Spacer(Modifier.height(8.dp))
                Box(Modifier.width(200.dp).height(6.dp).background(PanelHi, RoundedCornerShape(3.dp))) {
                    Box(Modifier.width(200.dp * f.bar).height(6.dp).background(Accent, RoundedCornerShape(3.dp)))
                }
            }
        }
    }
}

@Composable
private fun LanguagePicker(languages: List<Pair<String, String>>, selected: String, first: FocusRequester?,
                           below: FocusRequester? = null, onPick: (String) -> Unit) {
    // Five per row: nine languages no longer run off the screen.
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        languages.chunked(5).forEachIndexed { row, chunk ->
            Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                chunk.forEachIndexed { i, (code, name) ->
                    OptionTile(
                        selected = code == selected,
                        onClick = { onPick(code) },
                        modifier = (if (row == 0 && i == 0 && first != null) Modifier.focusRequester(first) else Modifier)
                            .then(if (below != null && row * 5 + i + 5 >= languages.size)
                                Modifier.focusProperties { down = below } else Modifier),
                        width = 150.dp, height = 84.dp,
                    ) {
                        Text(LANG_FLAGS[code]?.let { flag(it) } ?: "🌐", fontSize = 24.sp)
                        Text(name, color = Color.White, fontSize = 16.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
                    }
                }
            }
        }
    }
}

// ---------- First run ----------

private class Step(val title: Int, val hint: Int)

private val STEPS = listOf(
    Step(R.string.onb_leagues_t, R.string.onb_leagues_h),
    Step(R.string.onb_length_t, R.string.onb_length_h),
    Step(R.string.onb_lang_t, R.string.onb_lang_h),
)

/** What Ralenti is, before the three questions: each point says why one of them is asked. */
private class IntroPoint(val icon: String, val title: Int, val text: Int)

private val INTRO = listOf(
    IntroPoint("🏟️", R.string.intro_leagues_t, R.string.intro_leagues),
    IntroPoint("⏱️", R.string.intro_length_t, R.string.intro_length),
    IntroPoint("🗣️", R.string.intro_lang_t, R.string.intro_lang),
)

@Composable
private fun IntroScreen(onStart: () -> Unit) {
    val start = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { start.requestFocus() } }
    Column(Modifier.fillMaxSize().padding(horizontal = 64.dp, vertical = 40.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Logo(40.dp)
        Spacer(Modifier.height(22.dp))
        Text(stringResource(R.string.intro_title).uppercase(), fontFamily = Condensed, fontSize = 40.sp, color = Color.White)
        Text(stringResource(R.string.intro_sub), color = Muted, fontSize = 17.sp)
        Spacer(Modifier.height(22.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(20.dp)) {
            INTRO.forEach { pt ->
                Column(Modifier.width(250.dp).background(Panel, RoundedCornerShape(14.dp)).padding(18.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text(pt.icon, fontSize = 26.sp)
                    Text(stringResource(pt.title), color = Color.White, fontSize = 18.sp, fontWeight = FontWeight.SemiBold)
                    Text(stringResource(pt.text), color = Muted, fontSize = 14.sp, lineHeight = 19.sp)
                }
            }
        }
        Spacer(Modifier.weight(1f))
        Row(horizontalArrangement = Arrangement.spacedBy(14.dp), verticalAlignment = Alignment.CenterVertically) {
            Button(onClick = onStart, colors = buttonColors(primary = true), modifier = Modifier.focusRequester(start)) {
                Text(stringResource(R.string.intro_start), fontWeight = FontWeight.Bold)
            }
            Text(stringResource(R.string.intro_three), color = Muted, fontSize = 14.sp)
        }
    }
}

@Composable
fun OnboardingScreen(state: UiState, update: ((Prefs) -> Prefs) -> Unit, onDone: () -> Unit) {
    val p = state.prefs
    var intro by rememberSaveable { mutableStateOf(true) }
    var step by rememberSaveable { mutableIntStateOf(0) }
    if (intro) return IntroScreen(onStart = { intro = false })
    val first = remember { FocusRequester() }
    val next = remember { FocusRequester() }
    LaunchedEffect(step) { runCatching { first.requestFocus() } }
    BackHandler { if (step > 0) step-- else intro = true }

    Column(Modifier.fillMaxSize().padding(horizontal = 64.dp, vertical = 40.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Logo()
            Spacer(Modifier.weight(1f))
            Text(stringResource(R.string.step_n, step + 1, STEPS.size) + "   ", color = Muted, fontSize = 14.sp)
            STEPS.indices.forEach { i ->
                Box(Modifier.padding(start = 6.dp).size(if (i == step) 26.dp else 10.dp, 10.dp)
                    .background(if (i <= step) Accent else PanelHi, CircleShape))
            }
        }
        Spacer(Modifier.height(if (step == 0) 4.dp else 16.dp))
        Text(stringResource(STEPS[step].title).uppercase(), fontFamily = Condensed, fontSize = if (step == 0) 32.sp else 38.sp, color = Color.White)
        Text(stringResource(STEPS[step].hint), color = Muted, fontSize = 16.sp)
        Spacer(Modifier.height(if (step == 0) 4.dp else 16.dp))
        when (step) {
            0 -> LeaguePicker(leaguesOf(state), p.leagues, first, height = 46.dp, below = next, compact = true) { key ->
                update { it.copy(leagues = if (key in it.leagues) it.leagues - key else it.leagues + key) }
            }
            1 -> FormatPicker(p.format, first, below = next) { f -> update { it.copy(format = f) } }
            else -> LanguagePicker(languagesOf(state), p.language, first, below = next) { l -> update { it.copy(language = l) } }
        }
        Spacer(Modifier.weight(1f))
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
            Button(onClick = { if (step > 0) step-- else intro = true }, colors = buttonColors()) { Text(stringResource(R.string.back)) }
            val last = step == STEPS.lastIndex
            Button(
                onClick = { if (last) onDone() else step++ },
                enabled = step != 0 || p.leagues.isNotEmpty(),
                colors = buttonColors(primary = true),
                modifier = Modifier.focusRequester(next),
            ) { Text(stringResource(if (last) R.string.start_watching else R.string.next), fontWeight = FontWeight.Bold) }
            if (step == 0 && p.leagues.isEmpty()) Text(stringResource(R.string.pick_one_league), color = Muted, fontSize = 14.sp)
        }
    }
}

// ---------- Settings ----------

/** Every change applies at once; Back or Done returns home. */
@Composable
fun SettingsScreen(state: UiState, update: ((Prefs) -> Prefs) -> Unit, onDone: () -> Unit,
                   onCheckUpdate: () -> Unit = {}, onOpenUpdate: () -> Unit = {}) {
    val ctx = LocalContext.current
    val p = state.prefs
    val vpnApps = remember { Launcher.vpnApps(ctx) }
    val hasSmartTube = remember { Launcher.smartTubeInstalled(ctx) }
    val noneLabel = stringResource(R.string.none)
    val first = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { first.requestFocus() } }

    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 64.dp, vertical = 36.dp),
        verticalArrangement = Arrangement.spacedBy(30.dp),
    ) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(stringResource(R.string.settings).uppercase(), fontFamily = Condensed, fontSize = 36.sp, color = Color.White)
                Spacer(Modifier.weight(1f))
                Text(stringResource(R.string.changes_apply), color = Muted, fontSize = 14.sp)
            }
        }
        item {
            Section(stringResource(R.string.leagues), stringResource(R.string.leagues_h)) {
                LeaguePicker(leaguesOf(state), p.leagues, first, height = 80.dp) { key ->
                    update { it.copy(leagues = if (key in it.leagues) it.leagues - key else it.leagues + key) }
                }
            }
        }
        if (p.leagues.size > 1) item {
            Section(stringResource(R.string.order_title), stringResource(R.string.order_h)) {
                LeagueOrder(leaguesOf(state), p.leagues) { key, dir ->
                    update { it.copy(leagues = moveLeague(it.leagues, leaguesOf(state).map { l -> l.key }.toSet(), key, dir)) }
                }
            }
        }
        item {
            Section(stringResource(R.string.fav_length), stringResource(R.string.fav_length_h)) {
                FormatPicker(p.format, null, height = 124.dp) { f -> update { it.copy(format = f) } }
            }
        }
        item {
            Section(stringResource(R.string.fav_lang), stringResource(R.string.fav_lang_h)) {
                LanguagePicker(languagesOf(state), p.language, null) { l -> update { it.copy(language = l) } }
            }
        }
        item {
            Section(stringResource(R.string.spoilers), stringResource(R.string.spoilers_h)) {
                Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                    SmallTile(!p.spoilerFree, stringResource(R.string.show_everything), stringResource(R.string.show_everything_h)) {
                        update { it.copy(spoilerFree = false) }
                    }
                    SmallTile(p.spoilerFree, stringResource(R.string.spoiler_free), stringResource(R.string.spoiler_free_h)) { update { it.copy(spoilerFree = true) } }
                }
            }
        }
        item {
            Section(stringResource(R.string.play_with), null) {
                Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                    SmallTile(p.player == "auto", stringResource(R.string.player_builtin), stringResource(R.string.player_builtin_h)) { update { it.copy(player = "auto") } }
                    SmallTile(p.player == "youtube", "YouTube", stringResource(R.string.official_app)) { update { it.copy(player = "youtube") } }
                    if (hasSmartTube) SmallTile(p.player == "smarttube", "SmartTube", stringResource(R.string.installed_tv)) {
                        update { it.copy(player = "smarttube") }
                    }
                }
            }
        }
        if (p.player == "auto") item {
            Section(stringResource(R.string.subtitles_title), stringResource(R.string.subtitles_h)) {
                Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                    SmallTile(!p.subtitles, stringResource(R.string.subtitles_off), stringResource(R.string.subtitles_off_h)) {
                        update { it.copy(subtitles = false) }
                    }
                    SmallTile(p.subtitles, stringResource(R.string.subtitles_on), stringResource(R.string.subtitles_on_h)) {
                        update { it.copy(subtitles = true) }
                    }
                }
            }
        }
        if (p.player == "auto") item {
            Section(stringResource(R.string.quality_title),
                stringResource(R.string.quality_h) + "\n" + stringResource(R.string.hw_decoders, VideoCodecs.label().ifEmpty { "—" })) {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    // 4K only where the chip decodes it.
                    listOfNotNull("auto", "hd2160".takeIf { VideoCodecs.vp9Uhd }, "hd1080", "hd720", "large").forEach { q ->
                        Chip(selected = p.quality == q, onClick = { update { it.copy(quality = q) } },
                            label = if (q == "auto") stringResource(R.string.quality_auto) else qualityLabel(q))
                    }
                }
            }
        }
        item {
            Section(stringResource(R.string.vpn_app), stringResource(if (vpnApps.isEmpty()) R.string.no_vpn else R.string.vpn_h)) {
                LazyRow(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    items(listOf("" to noneLabel) + vpnApps.map { it.pkg to it.label }, key = { it.first }) { (pkg, label) ->
                        Chip(selected = pkg == (p.vpnPackage ?: ""), label = label,
                            onClick = { update { it.copy(vpnPackage = pkg.ifEmpty { null }) } })
                    }
                }
            }
        }
        item {
            Section(stringResource(R.string.feed_address), stringResource(R.string.feed_address_h)) {
                var url by remember { mutableStateOf(p.feedUrl) }
                // A plain row until OK is pressed: moving through Settings must not pop up the keyboard.
                var editing by remember { mutableStateOf(false) }
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
                    if (!editing) {
                        Surface(onClick = { editing = true }, modifier = Modifier.width(520.dp),
                            shape = ClickableSurfaceDefaults.shape(RoundedCornerShape(10.dp)),
                            colors = rowColors(), border = rowBorder(RoundedCornerShape(10.dp)),
                            scale = ClickableSurfaceDefaults.scale(focusedScale = 1f)) {
                            Text(url, color = Color.White, fontSize = 16.sp, maxLines = 1, modifier = Modifier.padding(14.dp))
                        }
                    } else {
                        val field = remember { FocusRequester() }
                        LaunchedEffect(Unit) { runCatching { field.requestFocus() } }
                        BasicTextField(
                            value = url,
                            onValueChange = { url = it },
                            singleLine = true,
                            textStyle = TextStyle(color = Color.White, fontSize = 16.sp),
                            cursorBrush = SolidColor(Accent),
                            keyboardOptions = KeyboardOptions(imeAction = ImeAction.Done),
                            keyboardActions = KeyboardActions(onDone = {
                                update { it.copy(feedUrl = url.trim()) }
                                editing = false
                            }),
                            modifier = Modifier.width(520.dp).background(Panel, RoundedCornerShape(10.dp)).padding(14.dp)
                                .focusRequester(field),
                        )
                    }
                    Button(onClick = { update { it.copy(feedUrl = url.trim()) }; editing = false }, colors = buttonColors()) { Text(stringResource(R.string.save)) }
                }
            }
        }
        item {
            val u = state.update
            Section(stringResource(R.string.version), stringResource(R.string.version_h, BuildConfig.VERSION_NAME)) {
                Row(horizontalArrangement = Arrangement.spacedBy(16.dp), verticalAlignment = Alignment.CenterVertically) {
                    // One button that changes, so it keeps the focus when an update is found.
                    Button(onClick = if (u != null) onOpenUpdate else onCheckUpdate, colors = buttonColors(primary = u != null)) {
                        Text(if (u != null) stringResource(R.string.update_title, u.version) else stringResource(R.string.update_check),
                            fontWeight = if (u != null) FontWeight.Bold else null)
                    }
                    when (state.updating) {
                        UpdatePhase.Checking -> Text(stringResource(R.string.update_checking), color = Muted, fontSize = 14.sp)
                        UpdatePhase.UpToDate -> Text(stringResource(R.string.update_none), color = Muted, fontSize = 14.sp)
                        else -> Unit
                    }
                }
            }
        }
        item {
            Button(onClick = onDone, enabled = p.leagues.isNotEmpty(), colors = buttonColors(primary = true)) {
                Text(stringResource(R.string.done), fontWeight = FontWeight.Bold)
            }
        }
    }
}

@Composable
private fun SmallTile(selected: Boolean, title: String, hint: String, onClick: () -> Unit) {
    // Room for a two-line hint, never cut.
    OptionTile(selected, onClick, width = 220.dp, height = 88.dp) {
        Text(title, color = Color.White, fontSize = 17.sp, fontWeight = FontWeight.SemiBold)
        Text(hint, color = Muted, fontSize = 13.sp, lineHeight = 16.sp, maxLines = 2, overflow = TextOverflow.Ellipsis)
    }
}

@Composable
private fun Section(title: String, hint: String?, content: @Composable () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text(title.uppercase(), fontFamily = Condensed, fontSize = 20.sp, color = Color.White, letterSpacing = 0.8.sp)
        if (hint != null) Text(hint, color = Muted, fontSize = 14.sp)
        Spacer(Modifier.height(6.dp))
        content()
    }
}
