package dev.highlights.tv.ui

import dev.highlights.tv.UpdatePhase
import dev.highlights.tv.BuildConfig
import androidx.activity.compose.BackHandler
import dev.highlights.tv.R
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Place
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.tv.material3.Icon
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.withFrameNanos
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
import androidx.compose.ui.graphics.Brush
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
import dev.highlights.tv.data.AppLanguage
import dev.highlights.tv.data.resetPrefs
import dev.highlights.tv.data.availableIn
import dev.highlights.tv.data.moveLeague
import dev.highlights.tv.data.CUSTOM
import dev.highlights.tv.data.PRESETS
import dev.highlights.tv.data.PresetPlan
import dev.highlights.tv.data.presetLeagues
import dev.highlights.tv.data.presetCountry
import dev.highlights.tv.data.gamesPerWeek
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
import dev.highlights.tv.data.Continent
import dev.highlights.tv.data.placeOf

private val DEFAULT_LEAGUES = listOf(
    League("nba", "NBA", "basketball", "#1D428A"),
    League("epl", "Premier League", "football", "#3D195B"),
    League("championship", "Championship", "football", "#1F2A5C"),
    League("scotprem", "Scottish Premiership", "football", "#0B2A6F"),
    League("laliga", "LaLiga", "football", "#FF4B44"),
    League("seriea", "Serie A", "football", "#008FD7"),
    League("bundesliga", "Bundesliga", "football", "#D20515"),
    League("ligue1", "Ligue 1", "football", "#091C3E"),
    League("eredivisie", "Eredivisie", "football", "#E4002B"),
    League("ligaportugal", "Liga Portugal", "football", "#0A2240"),
    League("saudi", "Saudi Pro League", "football", "#00843D"),
    League("superlig", "Süper Lig", "football", "#E30A17"),
    League("proleague", "Pro League", "football", "#1B1F4B"),
    League("gsl", "Super League", "football", "#0D5EAF"),
    League("j1", "J1 League", "football", "#E60012"),
    League("thaileague", "Thai League 1", "football", "#1C2F6B"),
    League("vleague", "V.League 1", "football", "#C8102E"),
    League("idsl", "BRI Super League", "football", "#C8102E"),
    League("ligamx", "Liga MX", "football", "#1B3A2F"),
    League("mls", "MLS", "football", "#001F5B"),
    League("lpf", "Liga Profesional", "football", "#6CACE4"),
    League("brasileirao", "Brasileirão", "football", "#009C3B"),
    League("betclicelite", "Betclic Élite", "basketball", "#1A2A5E"),
    League("euroleague", "EuroLeague", "basketball", "#F05A22"),
    League("ucl", "Champions League", "football", "#0A1F5C"),
    League("uel", "Europa League", "football", "#F26B1D"),
    League("uecl", "Conference League", "football", "#16A34A"),
    League("unl", "Nations League", "football", "#1E3A8A"),
    League("aseancup", "ASEAN Cup", "football", "#0B6E4F"),
    League("top14", "Top 14", "rugby", "#0B3D91"),
    League("championscup", "Champions Cup", "rugby", "#00205B"),
    League("challengecup", "Challenge Cup", "rugby", "#6D2077"),
    League("sixnations", "Six Nations", "rugby", "#0E4C92"),
    League("nationschamp", "Nations Championship", "rugby", "#7A1E3A"),
)
/**
 * A league's name on its chip, where a long one is cut once the chip is chosen (« BRI SUPER LE… »): Indonesia's
 * league without its sponsor — the flag and the Asia group tell it from Greece's (UX, 27 Dec 2026).
 */
private fun chipName(lg: League) = if (lg.key == "idsl") "Super League" else lg.name

private val DEFAULT_LANGUAGES = listOf(
    "en" to "English", "fr" to "Français", "es" to "Español", "de" to "Deutsch", "it" to "Italiano",
    "pt" to "Português", "nl" to "Nederlands", "tr" to "Türkçe", "ar" to "العربية",
    "th" to "ไทย", "vi" to "Tiếng Việt", "el" to "Ελληνικά",
)
val LANG_FLAGS = mapOf("en" to "GB", "fr" to "FR", "es" to "ES", "de" to "DE", "it" to "IT",
    "pt" to "PT", "nl" to "NL", "tr" to "TR", "ar" to "SA", "th" to "TH", "vi" to "VN", "el" to "GR", "ja" to "JP", "id" to "ID")

/** Chinese has no flag: Taiwan writes it and Hong Kong reads it too (the user, 20 Dec 2026: « tuile sans drapeau »). */
const val ZH_MARK = "中"

/** The mark of a highlights language: its usual country's flag, « 中 » for Chinese, null when it has none. */
fun langMark(lang: String): String? = LANG_FLAGS[lang]?.let { flag(it) } ?: ZH_MARK.takeIf { lang == "zh" }

/** Languages the app speaks that the feed may not have videos in yet, by their own name. */
private val OWN_LANGUAGES = mapOf("ja" to "日本語", "nl" to "Nederlands", "tr" to "Türkçe", "el" to "Ελληνικά", "zh" to "中文",
    "id" to "Bahasa Indonesia")

internal fun leaguesOf(state: UiState) = state.feed?.leagues ?: DEFAULT_LEAGUES
internal fun languagesOf(state: UiState): List<Pair<String, String>> {
    val all = state.feed?.languages?.toList() ?: DEFAULT_LANGUAGES
    // The app's own language is always offered, even before the feed has videos in it (Japanese, UX).
    val ui = AppLanguage.languageOf()
    val own = OWN_LANGUAGES[ui]
    return if (own != null && all.none { it.first == ui }) all + (ui to own) else all
}

// ---------- Pickers, shared by the first-run steps and Settings ----------

/** The sports in the order the pickers list them; a sport not listed here comes after. */
private val SPORT_ORDER = listOf("football", "basketball", "hockey", "american_football", "rugby", "tennis", "mma")

@Composable
fun sportName(sport: String): String = when (sport) {
    "football" -> stringResource(R.string.sport_football)
    "basketball" -> stringResource(R.string.sport_basketball)
    "rugby" -> stringResource(R.string.sport_rugby)
    "tennis" -> stringResource(R.string.sport_tennis)
    "mma" -> stringResource(R.string.sport_mma)
    "hockey" -> stringResource(R.string.sport_hockey)
    "american_football" -> stringResource(R.string.sport_american_football)
    else -> sport.replaceFirstChar { it.uppercase() }
}

@Composable
fun regionName(r: Continent): String = stringResource(when (r) {
    Continent.Europe -> R.string.region_europe
    Continent.Americas -> R.string.region_americas
    Continent.MiddleEast -> R.string.region_middle_east
    Continent.Asia -> R.string.region_asia
    Continent.World -> R.string.region_world
})

/** The selection with every league of a sport added (in the pickers' order), or all of them removed. */
fun toggleSport(selected: List<String>, inSport: List<League>): List<String> {
    val keys = inSport.map { it.key }
    return if (keys.all { it in selected }) selected - keys.toSet() else selected + keys.filter { it !in selected }
}

/** The sports in the pickers' order, each with its leagues by continent. */
internal fun sportsOf(leagues: List<League>) = leagues.groupBy { it.sport }.toList()
    .sortedBy { (sport, _) -> SPORT_ORDER.indexOf(sport).let { if (it < 0) SPORT_ORDER.size else it } }

/** A heading of the league checklist and its leagues. */
internal class LeagueGroup(val label: String, val emoji: String?, val leagues: List<League>)

/**
 * The checklist's groups: L'essentiel, then the other football by continent (Europe, Americas,
 * Middle East, Asia), then « Amérique du Nord » (the NBA, the NHL, the NFL together, whatever their sport: the
 * user, 20 Dec 2026), then one group per other sport with what is left (basketball: Betclic Élite, EuroLeague).
 */
@Composable
internal fun leagueGroups(state: UiState): List<LeagueGroup> {
    val leagues = leaguesOf(state)
    val essential = presetLeagues("essential", state.allFeed, country = "").leagues
    val football = leagues.filter { it.sport == "football" }
    val ess = essential.mapNotNull { k -> football.firstOrNull { it.key == k } }
    val byContinent = (football - ess.toSet()).groupBy { placeOf(it.key).region }
    val groups = mutableListOf<LeagueGroup>()
    if (ess.isNotEmpty()) groups += LeagueGroup(stringResource(R.string.group_big5), sportEmoji("football"), ess)
    for (c in Continent.entries) byContinent[c]?.let { groups += LeagueGroup(regionName(c), null, it) }
    val na = dev.highlights.tv.data.northAmerica(leagues) { it.key }
    if (na.isNotEmpty()) groups += LeagueGroup(stringResource(R.string.group_north_america), null, na)
    for ((sport, inSport) in sportsOf(leagues - na.toSet())) if (sport != "football")
        groups += LeagueGroup(sportName(sport), sportEmoji(sport), inSport)
    return groups
}

/**
 * Settings: the leagues in [leagueGroups], each with its flag; a button per group takes all its
 * leagues. Rows on the home screen follow the order of selection, so the badge shows that number.
 */
@Composable
private fun LeaguePicker(state: UiState, selected: List<String>, first: FocusRequester?,
                         below: FocusRequester? = null, toAdd: FocusRequester? = null,
                         flash: Set<String> = emptySet(), flashTick: Int = 0, onChange: (List<String>) -> Unit) {
    // Four compact tiles a row: the 28 leagues nearly fit one screen, no name cut.
    val cols = 4
    val tileWidth = 160.dp
    val groups = leagueGroups(state)
    // Come to add one: the focus goes to the first league not followed yet (0.20, UX).
    val firstToAdd = remember(groups, selected) { groups.flatMap { it.leagues }.firstOrNull { it.key !in selected }?.key }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        groups.forEachIndexed { g, group ->
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp),
                modifier = Modifier.padding(top = if (g == 0) 0.dp else 8.dp)) {
                Text(listOfNotNull(group.emoji, group.label.caps()).joinToString("  "), fontFamily = Condensed,
                    fontSize = 16.sp, color = Color.White, letterSpacing = 0.8.sp)
                if (group.leagues.size > 1) {
                    val all = group.leagues.all { it.key in selected }
                    // A green word, framed only with the focus: the group's title is what reads first.
                    val shape = RoundedCornerShape(8.dp)
                    Surface(
                        onClick = { onChange(toggleSport(selected, group.leagues)) },
                        shape = ClickableSurfaceDefaults.shape(shape),
                        colors = ClickableSurfaceDefaults.colors(containerColor = Color.Transparent, contentColor = Accent,
                            focusedContainerColor = Color.Transparent, focusedContentColor = Accent),
                        border = ClickableSurfaceDefaults.border(focusedBorder = Border(BorderStroke(3.dp, Color.White), shape = shape)),
                        scale = ClickableSurfaceDefaults.scale(focusedScale = 1.05f),
                    ) {
                        Text(stringResource(if (all) R.string.sport_none else R.string.sport_all), fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(horizontal = 8.dp, vertical = 3.dp))
                    }
                }
            }
            group.leagues.chunked(cols).forEachIndexed { row, chunk ->
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    chunk.forEachIndexed { i, lg ->
                        val lastRow = g == groups.lastIndex && row * cols + i + cols >= group.leagues.size
                        val isFirst = g == 0 && row == 0 && i == 0
                        LeagueTile(lg, selected.indexOf(lg.key), tileWidth, flash = if (lg.key in flash) flashTick else 0,
                            onClick = { onChange(if (lg.key in selected) selected - lg.key else selected + lg.key) },
                            modifier = (if (isFirst && first != null) Modifier.focusRequester(first) else Modifier)
                                .then(if (toAdd != null && lg.key == firstToAdd) Modifier.focusRequester(toAdd) else Modifier)
                                // Nothing under this tile: Down goes to the buttons.
                                .then(if (below != null && lastRow) Modifier.focusProperties { down = below } else Modifier))
                    }
                }
            }
        }
    }
}

/**
 * A league of the checklist. Followed ([index] >= 0): its colour, the green outline and its place
 * on the home screen. Not followed: dark, with a thin stripe of its colour on the left.
 */
@Composable
private fun LeagueTile(lg: League, index: Int, width: Dp, onClick: () -> Unit, modifier: Modifier = Modifier, flash: Int = 0) {
    val on = index >= 0
    // A preset just changed this league: a brief light over it.
    val glow = remember { androidx.compose.animation.core.Animatable(0f) }
    LaunchedEffect(flash) { if (flash > 0) { glow.snapTo(1f); glow.animateTo(0f, androidx.compose.animation.core.tween(900)) } }
    val tint = parseColor(lg.color)
    val shape = RoundedCornerShape(10.dp)
    Surface(
        onClick = onClick,
        modifier = modifier.size(width, 29.dp),
        shape = ClickableSurfaceDefaults.shape(shape),
        colors = rowColors(),
        border = ClickableSurfaceDefaults.border(
            border = if (on) Border(BorderStroke(2.dp, Accent), shape = shape) else Border.None,
            focusedBorder = Border(BorderStroke(3.dp, Color.White), shape = shape),
        ),
        scale = ClickableSurfaceDefaults.scale(focusedScale = 1.05f),
    ) {
        Box(Modifier.fillMaxSize().then(
            if (on) Modifier.background(Brush.horizontalGradient(listOf(tint.copy(alpha = 0.75f), Color.Transparent))) else Modifier)) {
            if (!on) Box(Modifier.align(Alignment.CenterStart).fillMaxHeight().width(3.dp).background(tint))
            Row(Modifier.fillMaxSize().padding(start = 9.dp, end = if (on) 22.dp else 6.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                Text(placeOf(lg.key).flag, fontSize = 11.sp)
                Text(chipName(lg).uppercase(), fontFamily = Scoreboard, fontWeight = FontWeight.Bold, fontSize = 12.5.sp,
                    color = Color.White, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
            if (on) Box(Modifier.align(Alignment.CenterEnd).padding(end = 5.dp).size(15.dp).background(Accent, CircleShape),
                contentAlignment = Alignment.Center) {
                Text("${index + 1}", color = OnAccent, fontSize = 9.sp, fontWeight = FontWeight.Bold)
            }
            if (glow.value > 0f) Box(Modifier.matchParentSize().background(Color.White.copy(alpha = 0.5f * glow.value)))
        }
    }
}

internal fun presetName(k: String) = when (k) {
    "essential" -> R.string.preset_essential; "scout" -> R.string.preset_scout
    "all" -> R.string.preset_all; else -> R.string.preset_custom
}

internal fun presetHint(k: String) = when (k) {
    "essential" -> R.string.preset_essential_h; "scout" -> R.string.preset_scout_h
    "all" -> R.string.preset_all_h; else -> R.string.preset_custom_h
}

/** The presets line's moment: the leagues that just changed (a brief flash), and the hand-made list to give back. */
internal class PresetUi {
    var flash by mutableStateOf<Set<String>>(emptySet())
    var flashTick by mutableIntStateOf(0)
    var undo by mutableStateOf<Pair<List<String>, String>?>(null)  // the hand-made list, and the preset that replaced it
}

/**
 * The presets on one line of chips, « L'essentiel · 6 » (the user, after 0.20, as on /web): OK lights its leagues in
 * the grid below, a brief flash on those that change. Under it, a sentence on the active one. A preset replacing a
 * hand-made list says so for 5 s, with Undo below the chips (Down reaches it; no long press).
 */
@Composable
private fun PresetLine(state: UiState, first: FocusRequester?, ui: PresetUi, update: ((Prefs) -> Prefs) -> Unit) {
    val p = state.prefs
    val names = leaguesOf(state).associate { it.key to it.name }
    val chips = remember { PRESETS.associateWith { FocusRequester() } }
    fun pick(k: String) {
        if (k == p.preset) return
        val after = presetLeagues(k, state.allFeed, p.presetCountry).leagues
        ui.undo = if (p.preset == CUSTOM) p.leagues to k else null
        ui.flash = (after.toSet() - p.leagues.toSet()) + (p.leagues.toSet() - after.toSet())
        ui.flashTick++
        update { it.copy(preset = k) }
    }
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            PRESETS.forEachIndexed { i, k ->
                val n = presetLeagues(k, state.allFeed, p.presetCountry).leagues.size
                val home = k == p.preset || (p.preset !in PRESETS && i == 0)
                Chip(selected = k == p.preset, onClick = { pick(k) }, label = stringResource(presetName(k)) + " · " + n,
                    modifier = Modifier.focusRequester(chips.getValue(k))
                        .then(if (home && first != null) Modifier.focusRequester(first) else Modifier))
            }
        }
        val plan = if (p.preset == CUSTOM) PresetPlan(p.leagues.filter { it in names }, emptyList())
            else presetLeagues(p.preset, state.allFeed, p.presetCountry)
        val count = stringResource(R.string.preset_count, plan.leagues.size, gamesPerWeek(state.allFeed, plan.leagues))
        if (p.preset == CUSTOM) Text(stringResource(R.string.preset_custom) + " · " + count, color = Muted, fontSize = 14.sp)
        else {
            val home = plan.added.mapNotNull { names[it] }.takeIf { it.isNotEmpty() }
                ?.let { stringResource(R.string.preset_home, it.joinToString(", ")) }
            Text(listOfNotNull(stringResource(presetHint(p.preset)), home).joinToString(" ") + " · " + count,
                color = Muted, fontSize = 14.sp, maxLines = 2, overflow = TextOverflow.Ellipsis)
        }
        ui.undo?.let { (list, k) ->
            var onUndo by remember { mutableStateOf(false) }
            LaunchedEffect(list) {
                kotlinx.coroutines.delay(5000)
                if (ui.undo?.first != list) return@LaunchedEffect
                if (onUndo) runCatching { chips.getValue(k).requestFocus() }  // the focus doesn't vanish with the line
                ui.undo = null
            }
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(stringResource(R.string.list_replaced), color = Color.White, fontSize = 14.sp)
                Chip(selected = false, check = false, small = true, label = stringResource(R.string.undo),
                    modifier = Modifier.onFocusChanged { onUndo = it.isFocused }, onClick = {
                    ui.flash = (list.toSet() - p.leagues.toSet()) + (p.leagues.toSet() - list.toSet())
                    ui.flashTick++
                    update { it.copy(preset = CUSTOM, leagues = list, customLeagues = list) }
                    ui.undo = null
                    runCatching { chips.getValue(k).requestFocus() }
                })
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
        // Right to left (Arabic): ▶ moves a league towards the end of the list, which is drawn on the left.
        val ahead = if (androidx.compose.ui.platform.LocalLayoutDirection.current == androidx.compose.ui.unit.LayoutDirection.Rtl) -1 else 1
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
                                    Key.DirectionLeft -> { onMove(lg.key, -ahead); true }
                                    Key.DirectionRight -> { onMove(lg.key, ahead); true }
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
                            Text(lg.name.uppercase(), fontFamily = Scoreboard, fontSize = 18.sp, maxLines = 1)
                            if (isHeld) Text("▶", fontSize = 13.sp)
                        }
                    }
                }
            }
        }
        if (held != null) Text(stringResource(R.string.order_moving), color = Accent, fontSize = 14.sp)
    }
}

/** One tile of a language list: [code] null is the default, which follows [flagOf]'s language. */
class LangChoice(val code: String?, val label: String, val flagOf: String)

internal fun langFlag(code: String): String =
    if (code == "pt-BR") flag("BR") else langMark(code.substringBefore("-")) ?: "🌐"

/**
 * A language list on the TV: the default first, as wide as two tiles with the flag of the language
 * it follows (UX), then the others five to a row.
 */
@Composable
private fun LanguagePicker(choices: List<LangChoice>, selected: String?, first: FocusRequester? = null,
                           tileWidth: Dp = 116.dp, onPick: (String?) -> Unit) {
    val gap = 16.dp
    val rows = mutableListOf<MutableList<Pair<LangChoice, Int>>>(mutableListOf())
    choices.forEachIndexed { i, c ->
        val span = if (i == 0) 2 else 1
        if (rows.last().sumOf { it.second } + span > 5) rows += mutableListOf<Pair<LangChoice, Int>>()
        rows.last() += c to span
    }
    // Five tiles a row that fit the width: the last one was squeezed and cut its name (UX, Fire TV).
    androidx.compose.foundation.layout.BoxWithConstraints { val tileWidth = minOf(tileWidth, (maxWidth - gap * 4) / 5)
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        rows.forEach { row ->
            Row(horizontalArrangement = Arrangement.spacedBy(gap)) {
                row.forEach { (c, span) ->
                    OptionTile(
                        selected = c.code == selected,
                        onClick = { onPick(c.code) },
                        // Into the tab: on the checked one, as the presets (UX).
                        modifier = if (first != null && c.code == selected) Modifier.focusRequester(first) else Modifier,
                        width = tileWidth * span + gap * (span - 1), height = 88.dp, padV = 8.dp,
                    ) {
                        Text(langFlag(c.flagOf), fontSize = 18.sp, lineHeight = 26.sp)
                        // « Português (Portugal) » on two lines rather than cut.
                        // « Português\n(Portugal) »: the break made explicit (Arabic's line breaker kept it on one cut line).
                        // A word too long for the tile (« Português » on the Fire TV) gets a smaller size, never a cut (UX).
                        val long = c.code != null && c.label.split(' ', '(', ')').any { it.length > 8 }
                        Text(if (c.code == null) c.label else c.label.replace(" (", "\n("), color = Color.White,
                            fontSize = if (long) 13.sp else 15.sp, lineHeight = if (long) 17.sp else 19.sp,
                            fontFamily = if (c.code == null) Body else NamesFace,
                            fontWeight = FontWeight.SemiBold, maxLines = 2,
                            overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                    }
                }
            }
        }
    }
    }
}

/** « Langue de l'appli »: as the TV, then the languages the app speaks. */
@Composable
internal fun appLangChoices(): List<LangChoice> {
    val tv = AppLanguage.followed()
    return listOf(LangChoice(null, stringResource(R.string.app_lang_auto, AppLanguage.NAMES[tv] ?: tv), tv)) +
        AppLanguage.CHOICES.map { LangChoice(it, AppLanguage.NAMES[it] ?: it, it) }
}

/** « Résumés en premier dans »: the app's language, then the languages the feed has highlights in. */
@Composable
internal fun vidLangChoices(state: UiState): List<LangChoice> =
    listOf(LangChoice(null, stringResource(R.string.vid_lang_app), java.util.Locale.getDefault().let { AppLanguage.codeOf(it) ?: AppLanguage.languageOf(it) })) +
        languagesOf(state).sortedBy { AppLanguage.order(it.first) }.map { (code, name) -> LangChoice(code, name, code) }

/** A new app language: saved, then the screen drawn again in it. */
internal fun pickAppLang(context: android.content.Context, code: String?, update: ((Prefs) -> Prefs) -> Unit) {
    update { it.copy(appLang = code) }
    AppLanguage.reopen = true
    var c = context
    while (c is android.content.ContextWrapper && c !is android.app.Activity) c = c.baseContext
    (c as? android.app.Activity)?.recreate()
}

// ---------- Settings ----------

/** Every change applies at once; Back or Done returns home. */
/** The Settings tabs, in the left menu. */
private enum class SettingsTab(val title: Int, val icon: ImageVector) {
    Leagues(R.string.tab_leagues, Icons.AutoMirrored.Filled.List),
    Highlights(R.string.lang_t, VoiceIcon),
    Player(R.string.tab_player, Icons.Default.PlayArrow),
    Vpn(R.string.tab_vpn, Icons.Default.Place),
    News(R.string.tab_news, Icons.Default.Notifications),
    About(R.string.tab_about, Icons.Default.Info),
}

/**
 * Tabs on the left, the chosen tab's settings on the right. Focusing a tab shows it; Right goes
 * into it, Left comes back to the menu. Back leaves Settings.
 */
@OptIn(androidx.compose.ui.ExperimentalComposeUiApi::class)
@Composable
fun SettingsScreen(state: UiState, update: ((Prefs) -> Prefs) -> Unit, onDone: () -> Unit,
                   onCheckUpdate: () -> Unit = {}, onOpenUpdate: () -> Unit = {}, intoLeagues: Boolean = false,
                   intoSpoilers: Boolean = false, onCountry: () -> Unit = {}) {
    var tab by rememberSaveable { mutableStateOf(when {
        AppLanguage.reopen -> SettingsTab.Highlights
        intoSpoilers -> SettingsTab.Player
        else -> SettingsTab.Leagues
    }) }
    val startTab = remember { tab }
    LaunchedEffect(Unit) { AppLanguage.reopen = false }
    val tabFocus = remember { SettingsTab.entries.associateWith { FocusRequester() } }
    var inContent by remember { mutableStateOf(false) }
    val aboutFirst = remember { FocusRequester() }
    val leaguesFirst = remember { FocusRequester() }   // the checked preset
    val leaguesAdd = remember { FocusRequester() }     // the first league not followed
    val presetUi = remember { PresetUi() }
    val content = androidx.compose.foundation.lazy.rememberLazyListState()
    // Come to add: entering the list lands on that league, until the focus first leaves for the menu.
    var toAdd by remember { mutableStateOf(intoLeagues) }
    val langFirst = remember { FocusRequester() }      // the country line, first of the language tab
    val spoilersFirst = remember { FocusRequester() }  // the checked spoilers choice
    LaunchedEffect(Unit) {
        // From the home's « + Ajouter des ligues »: onto the first league not followed, else the checked preset.
        if (intoLeagues) {
            runCatching { content.scrollToItem(0) }  // the leagues' section, laid out
            repeat(10) { withFrameNanos { }; if (runCatching { leaguesAdd.requestFocus() }.isSuccess) return@LaunchedEffect }
            repeat(5) { withFrameNanos { }; if (runCatching { leaguesFirst.requestFocus() }.isSuccess) return@LaunchedEffect }
        }
        // From the home's « Spoiler-free » mark: onto the checked spoilers choice.
        if (intoSpoilers) repeat(5) { withFrameNanos { }; if (runCatching { spoilersFirst.requestFocus() }.isSuccess) return@LaunchedEffect }
        // A few frames, as above: on Android 7 (Fire OS 6) the first try came too early, the focus fell on the
        // first rail item and the tab followed it (Leagues after a language change, UX).
        repeat(5) { withFrameNanos { }; if (runCatching { tabFocus.getValue(startTab).requestFocus() }.isSuccess) return@LaunchedEffect }
    }
    // Back inside a tab goes up to the menu first.
    BackHandler(enabled = inContent) { runCatching { tabFocus.getValue(tab).requestFocus() } }
    // Leaving with no league would leave an empty home.
    BackHandler(enabled = state.prefs.leagues.isEmpty()) {}
    Row(Modifier.fillMaxSize()) {
        Column(
            Modifier.width(254.dp).fillMaxHeight().background(Panel).padding(start = 48.dp, end = 14.dp, top = 32.dp, bottom = 32.dp),
            verticalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            Text(stringResource(R.string.settings), fontFamily = Condensed, fontWeight = FontWeight.ExtraBold,
                fontSize = 32.sp, color = Color.White, modifier = Modifier.padding(start = 8.dp, bottom = 14.dp))
            // The store edition has no VPN tab.
            SettingsTab.entries.filter { !(dev.highlights.tv.STORE && it == SettingsTab.Vpn) }.forEach { t ->
                TabItem(t, selected = t == tab, onFocus = { tab = t }, modifier = Modifier.focusRequester(tabFocus.getValue(t)))
            }
            Spacer(Modifier.weight(1f))
            Text(stringResource(R.string.changes_apply), color = Muted, fontSize = 13.sp, modifier = Modifier.padding(start = 8.dp))
        }
        LazyColumn(
            state = content,
            modifier = Modifier.weight(1f).fillMaxHeight().onFocusChanged { if (inContent && !it.hasFocus) toAdd = false; inContent = it.hasFocus }
                // About: Right from the menu lands on the first button, not the one level with the tab.
                .focusProperties { enter = { when (tab) {
                    SettingsTab.About -> aboutFirst
                    SettingsTab.Leagues -> if (toAdd) leaguesAdd else leaguesFirst
                    SettingsTab.Highlights -> langFirst
                    else -> FocusRequester.Default
                } } },
            contentPadding = PaddingValues(start = 36.dp, end = 48.dp, top = 36.dp, bottom = 36.dp),  // TV safe area
            verticalArrangement = Arrangement.spacedBy(28.dp),
        ) {
            when (tab) {
                SettingsTab.Leagues -> leaguesTab(state, update, leaguesFirst, leaguesAdd, presetUi)
                SettingsTab.Highlights -> highlightsTab(state, update, langFirst, onCountry)
                SettingsTab.Player -> playerTab(state, update, spoilersFirst)
                SettingsTab.Vpn -> vpnTab(state, update)
                SettingsTab.News -> newsTab(state, update)
                SettingsTab.About -> aboutTab(state, update, onCheckUpdate, onOpenUpdate, aboutFirst,
                    onNews = { tab = SettingsTab.News; runCatching { tabFocus.getValue(SettingsTab.News).requestFocus() } })
            }
        }
    }
}

@Composable
private fun TabItem(tab: SettingsTab, selected: Boolean, onFocus: () -> Unit, modifier: Modifier = Modifier) {
    val shape = RoundedCornerShape(10.dp)
    Surface(
        onClick = onFocus,
        modifier = modifier.fillMaxWidth().onFocusChanged { if (it.isFocused) onFocus() },
        shape = ClickableSurfaceDefaults.shape(shape),
        colors = ClickableSurfaceDefaults.colors(
            containerColor = Color.Transparent,
            contentColor = if (selected) Color.White else Muted,
            focusedContainerColor = Color.White,
            focusedContentColor = Bg,
        ),
        scale = ClickableSurfaceDefaults.scale(focusedScale = 1f),
    ) {
        Row(Modifier.padding(horizontal = 12.dp, vertical = 10.dp), verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Box(Modifier.size(3.dp, 18.dp).background(if (selected) Accent else Color.Transparent, RoundedCornerShape(2.dp)))
            Icon(tab.icon, null, modifier = Modifier.size(18.dp))
            Text(stringResource(tab.title), fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
        }
    }
}

private fun LazyListScope.leaguesTab(state: UiState, update: ((Prefs) -> Prefs) -> Unit, first: FocusRequester, toAdd: FocusRequester,
                                     presets: PresetUi) {
    val p = state.prefs
    // One section, the presets' line on top of the grid they light (UX, as /web and /tv).
    item {
        Section(stringResource(R.string.leagues), stringResource(R.string.leagues_h)) {
            Column(verticalArrangement = Arrangement.spacedBy(24.dp)) {
                PresetLine(state, first, presets, update)
                LeaguePicker(state, p.leagues, null, toAdd = toAdd, flash = presets.flash, flashTick = presets.flashTick) { l -> update { it.copy(leagues = l) } }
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
}

private fun LazyListScope.highlightsTab(state: UiState, update: ((Prefs) -> Prefs) -> Unit, first: FocusRequester,
                                        onCountry: () -> Unit) {
    val p = state.prefs
    // Three lines, each with the current choice and « Changer »; a list opens only on OK (UX, 15 Dec 2026).
    // The country is YouTube's (VPN included): « Changer » opens the country screen, as the 📍 chip did.
    item {
        val ctx = LocalContext.current
        val name = state.country?.let { "${flag(it)} ${ctx.countryName(it)} " + stringResource(R.string.country_auto) } ?: "?"
        SettingLine(stringResource(R.string.country_line, name), null, first, onCountry)
    }
    item {
        val ctx = LocalContext.current
        val choices = appLangChoices()
        ChangeLine(stringResource(R.string.app_lang), choices.firstOrNull { it.code == p.appLang }?.label ?: choices[0].label) { first, done ->
            LanguagePicker(choices, p.appLang, first) { c -> done(); if (c != p.appLang) pickAppLang(ctx, c, update) }
        }
    }
    item {
        val choices = vidLangChoices(state)
        ChangeLine(stringResource(R.string.vid_lang), choices.firstOrNull { it.code == p.language }?.label ?: choices[0].label) { first, done ->
            LanguagePicker(choices, p.language, first) { c -> done(); update { it.copy(language = c) } }
        }
    }
}

/** « Label : value · Changer »: OK opens [picker] in place, on the current choice; a choice closes it. */
@Composable
private fun ChangeLine(label: String, value: String,
                       picker: @Composable (first: FocusRequester, done: () -> Unit) -> Unit) {
    var open by rememberSaveable { mutableStateOf(false) }
    val line = remember { FocusRequester() }
    val inList = remember { FocusRequester() }
    Column(verticalArrangement = Arrangement.spacedBy(14.dp)) {
        SettingLine(label, value, line) { open = !open }
        if (open) {
            // The focus goes back to the line before the list leaves, else it falls into the menu and the tab changes.
            picker(inList) { runCatching { line.requestFocus() }; open = false }
            LaunchedEffect(Unit) { repeat(5) { withFrameNanos { }; if (runCatching { inList.requestFocus() }.isSuccess) return@LaunchedEffect } }
        }
    }
}

/** One line of settings: « label : value » then « · Changer » in the accent. */
@Composable
private fun SettingLine(label: String, value: String?, focus: FocusRequester, onClick: () -> Unit) {
    var focused by remember { mutableStateOf(false) }
    Surface(
        onClick = onClick,
        modifier = Modifier.focusRequester(focus).onFocusChanged { focused = it.isFocused },
        shape = ClickableSurfaceDefaults.shape(RoundedCornerShape(12.dp)),
        colors = ClickableSurfaceDefaults.colors(containerColor = Panel, contentColor = Color.White,
            focusedContainerColor = Color.White, focusedContentColor = Bg),
        scale = ClickableSurfaceDefaults.scale(focusedScale = 1.02f),
    ) {
        Row(Modifier.padding(horizontal = 18.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            // « Langue de l'appli : Comme la TV (français) », the choice in bold; the colon's spacing is the language's.
            val full = if (value == null) label else stringResource(R.string.setting_value, label, value)
            val at = if (value == null) -1 else full.lastIndexOf(value)
            Text(androidx.compose.ui.text.buildAnnotatedString {
                append(full)
                if (at >= 0) addStyle(androidx.compose.ui.text.SpanStyle(fontWeight = FontWeight.SemiBold), at, at + value!!.length)
            }, fontSize = 17.sp)
            Text("  ·  " + stringResource(R.string.change), fontSize = 17.sp, fontWeight = FontWeight.SemiBold,
                color = if (focused) Bg else Accent)  // the lime does not read on the white of the focus (UX)
        }
    }
}

private fun LazyListScope.playerTab(state: UiState, update: ((Prefs) -> Prefs) -> Unit, spoilersFirst: FocusRequester) {
    val p = state.prefs
    // The scores, with what is played: the tab before is the language panel since 0.18.
    item {
        Section(stringResource(R.string.spoilers), stringResource(R.string.spoilers_h)) {
            Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                SmallTile(!p.spoilerFree, stringResource(R.string.show_everything), stringResource(R.string.show_everything_h),
                    modifier = if (!p.spoilerFree) Modifier.focusRequester(spoilersFirst) else Modifier) {
                    update { it.copy(spoilerFree = false) }
                }
                SmallTile(p.spoilerFree, stringResource(R.string.spoiler_free), stringResource(R.string.spoiler_free_h),
                    modifier = if (p.spoilerFree) Modifier.focusRequester(spoilersFirst) else Modifier) {
                    update { it.copy(spoilerFree = true) }
                }
            }
        }
    }
    item {
        val hasSmartTube = !dev.highlights.tv.STORE && Launcher.smartTubeInstalled(LocalContext.current)
        Section(stringResource(R.string.play_with), stringResource(R.string.play_with_h)) {
            Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                // Choosing the built-in player again brings the stutter offer back.
                SmallTile(p.player == "auto", stringResource(R.string.player_builtin), stringResource(R.string.player_builtin_h)) { update { it.copy(player = "auto", stutterOffers = 0) } }
                SmallTile(p.player == "youtube", "YouTube", stringResource(R.string.official_app)) { update { it.copy(player = "youtube") } }
                if (hasSmartTube) SmallTile(p.player == "smarttube", "SmartTube", stringResource(R.string.installed_tv)) {
                    update { it.copy(player = "smarttube") }
                }
            }
        }
    }
    // The definition is set from inside YouTube's frame, which the store edition does not touch.
    if (p.player == "auto" && !dev.highlights.tv.STORE) item {
        Section(stringResource(R.string.quality_title),
            stringResource(R.string.quality_h) + "\n" + stringResource(R.string.hw_decoders, VideoCodecs.label().ifEmpty { "—" })) {
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                // 4K only where the chip decodes it.
                listOfNotNull("auto", "hd2160".takeIf { VideoCodecs.vp9Uhd }, "hd1080", "hd720", "large").forEach { q ->
                    // Choosing a definition here forgets what a stutter taught this TV: it measures again.
                    Chip(selected = p.quality == q, onClick = { update { it.copy(quality = q, smooth = 0) } },
                        label = if (q == "auto") stringResource(R.string.quality_auto) else qualityLabel(q))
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
}

private fun LazyListScope.vpnTab(state: UiState, update: ((Prefs) -> Prefs) -> Unit) {
    val p = state.prefs
    // My country or everywhere: on the country screen (📍 in the top bar), no longer here.
    item {
        val ctx = LocalContext.current
        val vpnApps = remember { Launcher.vpnApps(ctx) }
        // No choice made: Ralenti opens the VPN app it finds, so say "automatic" when there is one.
        val noneLabel = stringResource(if (vpnApps.isEmpty()) R.string.none else R.string.vpn_auto)
        // Where the VPN screen opens from, now the 📍 chip is gone: « Réglages › Langue › Pays », or a match (UX).
        val rtl = androidx.compose.ui.platform.LocalLayoutDirection.current == androidx.compose.ui.unit.LayoutDirection.Rtl
        val path = listOf(R.string.settings, R.string.lang_t, R.string.country_word).map { stringResource(it) }
            .joinToString(if (rtl) " ‹ " else " › ")
        Section(stringResource(R.string.vpn_app),
            if (vpnApps.isEmpty()) stringResource(R.string.no_vpn) else stringResource(R.string.vpn_opens_from, path)) {
            // Room on both sides, so the focused chip's growth is not cut (UX on the Fire TV).
            LazyRow(horizontalArrangement = Arrangement.spacedBy(10.dp), contentPadding = PaddingValues(horizontal = 8.dp, vertical = 4.dp),
                modifier = Modifier.offset(x = (-8).dp)) {  // an offset: a negative padding throws (0.25.0-test.2 on the Fire TV)
                items(listOf("" to noneLabel) + vpnApps.map { it.pkg to it.label }, key = { it.first }) { (pkg, label) ->
                    Chip(selected = pkg == (p.vpnPackage ?: ""), label = label,
                        onClick = { update { it.copy(vpnPackage = pkg.ifEmpty { null }) } })
                }
            }
        }
    }
}

private fun LazyListScope.aboutTab(state: UiState, update: ((Prefs) -> Prefs) -> Unit,
                                   onCheckUpdate: () -> Unit, onOpenUpdate: () -> Unit, first: FocusRequester,
                                   onNews: () -> Unit) {
    val p = state.prefs
    item {
        val u = state.update
        Section(stringResource(R.string.version), stringResource(R.string.version_h, versionLabel(state))) {
            Row(horizontalArrangement = Arrangement.spacedBy(16.dp), verticalAlignment = Alignment.CenterVertically) {
                // One button that changes, so it keeps the focus when an update is found. The store edition
                // is updated by Google Play: no button.
                if (!dev.highlights.tv.STORE) Button(onClick = if (u != null) onOpenUpdate else onCheckUpdate,
                    colors = buttonColors(primary = u != null), modifier = Modifier.focusRequester(first)) {
                    Text(if (u != null) stringResource(R.string.update_title, u.version) else stringResource(R.string.update_check),
                        fontWeight = if (u != null) FontWeight.Bold else null)
                }
                // The version number leads to what changed.
                Button(onClick = onNews, colors = buttonColors(),
                    modifier = if (dev.highlights.tv.STORE) Modifier.focusRequester(first) else Modifier) {
                    // The number is on the line above: the button only says where it goes.
                    Text(stringResource(R.string.tab_news))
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
        Section(stringResource(R.string.reset_title), stringResource(R.string.reset_h)) {
            // A window to confirm, focused on Cancel: a double OK on the remote must not wipe every choice.
            var asking by remember { mutableStateOf(false) }
            Button(onClick = { asking = true }, colors = buttonColors()) { Text(stringResource(R.string.reset_btn)) }
            if (asking) ResetDialog(onCancel = { asking = false }, onReset = { asking = false; update { resetPrefs(it) } })
        }
    }
    item {
        Section(stringResource(R.string.feed_address), stringResource(R.string.feed_address_h)) {
            var url by remember { mutableStateOf(p.feedUrl) }
            // A plain row until OK is pressed: moving through Settings must not pop up the keyboard.
            var editing by remember { mutableStateOf(false) }
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
                if (!editing) {
                    Surface(onClick = { editing = true }, modifier = Modifier.width(440.dp),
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
                        modifier = Modifier.width(440.dp).background(Panel, RoundedCornerShape(10.dp)).padding(14.dp)
                            .focusRequester(field),
                    )
                }
                Button(onClick = { update { it.copy(feedUrl = url.trim()) }; editing = false }, colors = buttonColors()) { Text(stringResource(R.string.save)) }
            }
        }
    }
}

@Composable
private fun SmallTile(selected: Boolean, title: String, hint: String, width: Dp = 200.dp,
                      modifier: Modifier = Modifier, onClick: () -> Unit) {
    // Room for a two-line hint, never cut.
    OptionTile(selected, onClick, modifier = modifier, width = width, height = 84.dp) {
        Text(title, color = Color.White, fontSize = 17.sp, fontWeight = FontWeight.SemiBold)
        // No ellipsis: with Arabic's taller lines Compose cut the hint to one line when the tile is tight.
        Text(hint, color = Muted, fontSize = 13.sp, lineHeight = 16.sp, maxLines = 2)
    }
}

@Composable
private fun Section(title: String, hint: String?, content: @Composable () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text(title.caps(), fontFamily = Condensed, fontSize = 20.sp, color = Color.White, letterSpacing = 0.8.sp)
        if (hint != null) Text(hint, color = Muted, fontSize = 14.sp)
        Spacer(Modifier.height(6.dp))
        content()
    }
}

/** The games "only here" hides among the followed leagues (0 while the country is unknown). */
internal fun hiddenCount(state: UiState, league: String? = null): Int {
    val all = state.allFeed ?: return 0
    val country = state.country ?: return 0
    return all.matches.count { m ->
        (if (league == null) m.league in state.prefs.leagues else m.league == league) &&
            m.videos.isNotEmpty() && m.videos.all { it.availableIn(country) == false }
    }
}

@Composable
private fun ResetDialog(onCancel: () -> Unit, onReset: () -> Unit) {
    val focus = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { focus.requestFocus() } }
    androidx.compose.ui.window.Dialog(onDismissRequest = onCancel) {
        Column(Modifier.width(600.dp).background(Panel, RoundedCornerShape(20.dp)).padding(32.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text(stringResource(R.string.reset_confirm_t).caps(), fontFamily = Condensed, fontSize = 26.sp, color = Color.White)
            Text(stringResource(R.string.reset_confirm_h), color = Muted, fontSize = 15.sp)
            Row(Modifier.padding(top = 12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Button(onClick = onCancel, colors = buttonColors(primary = true), modifier = Modifier.focusRequester(focus)) {
                    Text(stringResource(R.string.cancel), fontWeight = FontWeight.Bold)
                }
                Button(onClick = onReset, colors = buttonColors()) { Text(stringResource(R.string.reset_btn)) }
            }
        }
    }
}

/** "0.12.0", and "0.12.0 · test" when the test channel is on. */
@Composable
internal fun versionLabel(state: UiState): String =
    BuildConfig.VERSION_NAME + if (state.prefs.testChannel) " · " + stringResource(R.string.test_badge) else ""

/**
 * What changed, newest first, one focusable card per version so the remote scrolls through them.
 * The version line on top is also the hidden switch of the test channel: seven OKs in a row.
 */
private fun LazyListScope.newsTab(state: UiState, update: ((Prefs) -> Prefs) -> Unit) {
    item {
        Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(stringResource(R.string.tab_news).caps(), fontFamily = Condensed, fontSize = 20.sp, color = Color.White, letterSpacing = 0.8.sp)
            var presses by remember { mutableIntStateOf(0) }
            var last by remember { mutableLongStateOf(0L) }
            var said by remember { mutableStateOf<Boolean?>(null) }
            Surface(
                onClick = {
                    val now = System.currentTimeMillis()
                    presses = if (now - last < 1500) presses + 1 else 1
                    last = now
                    if (presses >= 7 && !dev.highlights.tv.STORE) {  // the store edition has no test channel
                        presses = 0
                        val on = !state.prefs.testChannel
                        update { it.copy(testChannel = on) }
                        said = on
                    }
                },
                shape = ClickableSurfaceDefaults.shape(RoundedCornerShape(8.dp)),
                colors = ClickableSurfaceDefaults.colors(containerColor = Color.Transparent, contentColor = Muted,
                    focusedContainerColor = PanelHi, focusedContentColor = Color.White),
                scale = ClickableSurfaceDefaults.scale(focusedScale = 1f),
            ) {
                Text(stringResource(R.string.version_h, versionLabel(state)), fontSize = 14.sp,
                    modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp))
            }
            said?.let { Text(stringResource(if (it) R.string.test_on else R.string.test_off), color = Accent, fontSize = 14.sp) }
        }
    }
    val lang = java.util.Locale.getDefault().toLanguageTag()
    items(state.changelog?.versions.orEmpty(), key = { it.version }) { e ->
        val shape = RoundedCornerShape(12.dp)
        Surface(
            onClick = {},
            modifier = Modifier.fillMaxWidth(),
            shape = ClickableSurfaceDefaults.shape(shape),
            colors = rowColors(),
            border = ClickableSurfaceDefaults.border(focusedBorder = Border(BorderStroke(3.dp, Color.White), shape = shape)),
            scale = ClickableSurfaceDefaults.scale(focusedScale = 1f),
        ) {
            Column(Modifier.padding(horizontal = 18.dp, vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    Text(e.version, fontFamily = Condensed, fontSize = 24.sp, color = Accent)
                    Text(listOfNotNull(newsDate(e.date), e.releases.takeIf { it.size > 1 }?.let { "${it.first()} – ${it.last()}" })
                        .joinToString(" · "), color = Muted, fontSize = 13.sp)
                }
                Text(e.text(lang), color = Color.White, fontSize = 15.sp, lineHeight = 22.sp)
            }
        }
    }
}

/** "2026-12-09" in the device's words ("9 déc. 2026"). */
internal fun newsDate(iso: String): String? = runCatching {
    // java.time needs Android 8; Ralenti runs from Android 6.
    val d = java.text.SimpleDateFormat("yyyy-MM-dd", java.util.Locale.US).parse(iso)!!
    java.text.DateFormat.getDateInstance(java.text.DateFormat.MEDIUM).format(d)
}.getOrNull()
