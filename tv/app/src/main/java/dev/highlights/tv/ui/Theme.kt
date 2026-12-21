package dev.highlights.tv.ui

import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.tv.material3.Typography
import dev.highlights.tv.R
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Border
import androidx.tv.material3.ClickableSurfaceDefaults
import androidx.tv.material3.Icon
import androidx.tv.material3.MaterialTheme
import androidx.tv.material3.Surface
import androidx.tv.material3.Text
import androidx.tv.material3.darkColorScheme
import dev.highlights.tv.data.League

// "Pelouse de nuit": a floodlit pitch at night, with a fluorescent green accent.
val Bg = Color(0xFF0A1610)
val Panel = Color(0xFF15221B)
val PanelHi = Color(0xFF26362D)
val Muted = Color(0xFFA7B3AC)
val Accent = Color(0xFFB6F000)
/** Text and icons on an Accent background: the green is light, so they are dark. */
val OnAccent = Color(0xFF0A1610)
/** Accent as text on white (focused controls): the fluorescent green is unreadable there. */
val AccentInk = Color(0xFF3B6A00)
val Ok = Color(0xFF2BA640)
val Warn = Color(0xFFFF6B6B)

/** Big Shoulders Display: the wordmark and scoreboard face (team names, titles, chips). */
internal val Shoulders = FontFamily(
    Font(R.font.big_shoulders_extrabold, FontWeight.Normal),
    Font(R.font.big_shoulders_bold, FontWeight.Bold),
    Font(R.font.big_shoulders_extrabold, FontWeight.ExtraBold),
)

/** Barlow: everything else. */
private val Barlow = FontFamily(
    Font(R.font.barlow_regular, FontWeight.Normal),
    Font(R.font.barlow_medium, FontWeight.Medium),
    Font(R.font.barlow_semibold, FontWeight.SemiBold),
    Font(R.font.barlow_bold, FontWeight.Bold),
)

/**
 * Arabic (0.19): neither face has Arabic letters. Noto Kufi Arabic for what Big Shoulders draws,
 * Noto Sans Arabic for the rest; Latin team names then come from the system font.
 */
private val KufiArabic = FontFamily(
    Font(R.font.noto_kufi_arabic_bold, FontWeight.Normal),
    Font(R.font.noto_kufi_arabic_bold, FontWeight.Bold),
    Font(R.font.noto_kufi_arabic_bold, FontWeight.ExtraBold),
)
private val SansArabic = FontFamily(
    Font(R.font.noto_sans_arabic_regular, FontWeight.Normal),
    Font(R.font.noto_sans_arabic_regular, FontWeight.Medium),
    Font(R.font.noto_sans_arabic_semibold, FontWeight.SemiBold),
    Font(R.font.noto_sans_arabic_bold, FontWeight.Bold),
)

/** True while the app speaks Arabic (read at each use: the language can change without a restart). */
fun arabic(): Boolean = java.util.Locale.getDefault().language == "ar"

val Condensed: FontFamily get() = if (arabic()) KufiArabic else Shoulders
val Body: FontFamily get() = if (arabic()) SansArabic else Barlow

/** Names that stay in Latin letters in every language (teams, leagues, their codes): always Big Shoulders. */
val Scoreboard: FontFamily get() = Shoulders

/** Language names, each in its own script: Barlow for the Latin ones in every language (the system font is wider). */
val NamesFace: FontFamily get() = Barlow

private fun bodyTypography() = Typography().run {
    fun TextStyle.b() = copy(fontFamily = Body)
    Typography(
        displayLarge = displayLarge.b(), displayMedium = displayMedium.b(), displaySmall = displaySmall.b(),
        headlineLarge = headlineLarge.b(), headlineMedium = headlineMedium.b(), headlineSmall = headlineSmall.b(),
        titleLarge = titleLarge.b(), titleMedium = titleMedium.b(), titleSmall = titleSmall.b(),
        bodyLarge = bodyLarge.b(), bodyMedium = bodyMedium.b(), bodySmall = bodySmall.b(),
        labelLarge = labelLarge.b(), labelMedium = labelMedium.b(), labelSmall = labelSmall.b(),
    )
}

@Composable
fun HighlightsTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = Accent,
            onPrimary = OnAccent,
            background = Bg,
            surface = Panel,
            onSurface = Color.White,
            surfaceVariant = Panel,
        ),
        typography = bodyTypography(),
        content = content,
    )
}

fun parseColor(hex: String): Color = runCatching {
    Color(android.graphics.Color.parseColor(hex))
}.getOrDefault(PanelHi)

/** League colours like Ligue 1's navy vanish on black: lift the dark ones. */
fun vivid(c: Color): Color = if (c.luminance() < 0.12f) lerp(c, Color.White, 0.3f) else c

fun sportEmoji(sport: String?) = when (sport) {
    "basketball" -> "🏀"; "rugby" -> "🏉"; "tennis" -> "🎾"; "mma" -> "🥊"
    "hockey" -> "🏒"; "american_football" -> "🏈"  // as /web and /tv
    else -> "⚽"
}

/** A trophy for the European cups, else the sport's ball. */
fun leagueEmoji(lg: dev.highlights.tv.data.League) =
    if (lg.key in dev.highlights.tv.data.CUPS || lg.key in dev.highlights.tv.data.NATIONAL_CUPS) "🏆" else sportEmoji(lg.sport)

// ---------- Small pieces ----------

/** Text on a rounded pill, like YouTube's duration and chip labels. */
@Composable
fun Pill(text: String, modifier: Modifier = Modifier, bg: Color = PanelHi, fg: Color = Color.White,
         icon: ImageVector? = null, size: Int = 13) {
    Row(
        modifier.background(bg, RoundedCornerShape(6.dp)).padding(horizontal = 8.dp, vertical = 3.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (icon != null) {
            Icon(icon, null, tint = fg, modifier = Modifier.size((size + 2).dp))
            Spacer(Modifier.width(4.dp))
        }
        Text(text, color = fg, fontSize = size.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
    }
}

/** A remote-control key, for the "OK = play" hints. */
@Composable
fun KeyCap(text: String) {
    Text(
        text,
        modifier = Modifier.border(1.5.dp, Muted, RoundedCornerShape(6.dp)).padding(horizontal = 7.dp, vertical = 1.dp),
        color = Color.White, fontSize = 12.sp, fontWeight = FontWeight.Bold,
    )
}

@Composable
fun LeagueChip(league: League, modifier: Modifier = Modifier, size: Int = 11) {
    val box = modifier
        .background(parseColor(league.color), RoundedCornerShape(5.dp))
        .border(1.dp, Color.White.copy(alpha = 0.25f), RoundedCornerShape(5.dp))
        .padding(horizontal = 7.dp, vertical = 2.dp)
    if (league.sport == "tennis") {  // the drawn ball and the tournament's initials, « AO » (UX)
        Row(box, verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            Icon(TennisIcon, null, tint = Color.White, modifier = Modifier.size((size * 1.15f).dp))
            Text(league.key.uppercase(), color = Color.White, fontFamily = Scoreboard, fontSize = size.sp, letterSpacing = 0.6.sp)
        }
        return
    }
    Text(league.name.uppercase(), modifier = box,
        color = Color.White, fontFamily = Scoreboard, fontSize = size.sp, letterSpacing = 0.6.sp)
}

/** A sport's mark beside a row's title or a game's line: its emoji, and for MMA the drawn glove (UX, 19 Dec 2026:
 *  the same glove as /web and /tv, where 🥊 is grey or missing without a colour emoji font). */
@Composable
fun SportMark(league: League?, size: Int = 16) {
    if (league?.sport == "mma") Icon(GloveIcon, null, tint = Color.Unspecified, modifier = Modifier.size((size * 1.15f).dp))
    else Text(league?.let(::leagueEmoji) ?: sportEmoji(null), fontSize = size.sp)
}

/** A boxing glove in profile, the UFC's red: the same three shapes as /web's GLOVE_SVG (web/app.js); the thumb is
 *  set off by an outline of the background's colour where the SVG uses a mask. */
val GloveIcon: ImageVector by lazy {
    val red = androidx.compose.ui.graphics.SolidColor(Color(0xFFD20A0A))
    val thumb = "M3.6 12.2C3.6 10.3 5 9.2 6.6 9.2C8 9.2 8.9 10 9.3 11.1L9.6 12H13.4C14.6 12 15.4 12.8 15.4 13.8C15.4 14.8 14.6 15.6 13.4 15.6H7.2C5.1 15.6 3.6 14.2 3.6 12.2Z"
    fun nodes(d: String) = androidx.compose.ui.graphics.vector.PathParser().parsePathString(d).toNodes()
    ImageVector.Builder("Glove", 24.dp, 24.dp, 24f, 24f).apply {
        addPath(nodes("M7 7C7 4.2 9 2.2 11.8 2.2H15.6C18.6 2.2 20.6 4.3 20.6 7.3V12.4C20.6 15 18.9 16.6 16.6 16.6H9.6C8 16.6 7 15.5 7 13.9Z"), fill = red)
        addPath(nodes(thumb), fill = androidx.compose.ui.graphics.SolidColor(Bg),
            stroke = androidx.compose.ui.graphics.SolidColor(Bg), strokeLineWidth = 2.6f)
        addPath(nodes(thumb), fill = red)
        addPath(nodes("M9.2 18.2H18.4V21C18.4 21.6 17.9 22 17.3 22H10.3C9.7 22 9.2 21.6 9.2 21Z"), fill = red)
    }.build()
}

/** A tennis ball and its two seams, drawn: the 🎾 emoji is grey without a colour emoji font (UX). */
val TennisIcon: ImageVector by lazy {
    ImageVector.Builder("Tennis", 24.dp, 24.dp, 24f, 24f).apply {
        // The same as /web's TENNIS_SVG (web/app.js).
        listOf("M12,3a9,9 0,1 1,0 18a9,9 0,1 1,0 -18z",
               "M6.6,4.8c2.8,4 2.8,10.4 0,14.4", "M17.4,4.8c-2.8,4 -2.8,10.4 0,14.4").forEach {
            addPath(androidx.compose.ui.graphics.vector.PathParser().parsePathString(it).toNodes(), fill = null,
                stroke = androidx.compose.ui.graphics.SolidColor(Color.Black), strokeLineWidth = 2.2f,
                strokeLineCap = androidx.compose.ui.graphics.StrokeCap.Round)
        }
    }.build()
}

/**
 * The logo and « RALENTI » on one baseline (ux/logo): the arc's feet stand on the letters' baseline, the logo as tall
 * as the capitals, 0.22 × the letters' size between them; the word in Big Shoulders ExtraBold whatever the language.
 * [size] keeps its old meaning for the screens that place it: the word's size is about [size] × 1.05.
 */
@Composable
fun Logo(size: Dp = 30.dp, wordmark: Boolean = true) {
    val fs = size * 1.05f
    val markH = fs * 0.80f  // Big Shoulders' capitals are 0.80 of its size
    val mark = Modifier.size(width = markH * (RalentiMark.WIDTH / RalentiMark.HEIGHT), height = markH)
    if (!wordmark) {  // the collapsed rail: the logo alone
        RalentiMarkStill(mark)
        return
    }
    Row(horizontalArrangement = Arrangement.spacedBy(fs * 0.22f)) {
        RalentiMarkStill(mark.alignBy { it.measuredHeight })
        Text("RALENTI", Modifier.alignByBaseline(), fontFamily = Shoulders, fontWeight = FontWeight.ExtraBold,
            fontSize = with(LocalDensity.current) { fs.toSp() }, color = Color.White, maxLines = 1, softWrap = false)
    }
}

// ---------- Teams ----------

private val CrestPalette = listOf(
    0xFFE53935, 0xFF1E88E5, 0xFF43A047, 0xFFFB8C00, 0xFF8E24AA, 0xFF00ACC1,
    0xFFFDD835, 0xFF6D4C41, 0xFF3949AB, 0xFFD81B60, 0xFF00897B, 0xFF546E7A,
).map { Color(it) }

fun teamColor(name: String) = CrestPalette[(name.hashCode() and 0x7fffffff) % CrestPalette.size]

private val NOISE = setOf("fc", "cf", "ac", "as", "sc", "ss", "de", "la", "le", "the", "al")

/** NBA names are nicknames; the scoreboard uses the city code. */
private val NBA_CODES = mapOf(
    "Hawks" to "ATL", "Celtics" to "BOS", "Nets" to "BKN", "Hornets" to "CHA", "Bulls" to "CHI",
    "Cavaliers" to "CLE", "Mavericks" to "DAL", "Nuggets" to "DEN", "Pistons" to "DET", "Warriors" to "GSW",
    "Rockets" to "HOU", "Pacers" to "IND", "Clippers" to "LAC", "Lakers" to "LAL", "Grizzlies" to "MEM",
    "Heat" to "MIA", "Bucks" to "MIL", "Timberwolves" to "MIN", "Pelicans" to "NOP", "Knicks" to "NYK",
    "Thunder" to "OKC", "Magic" to "ORL", "76ers" to "PHI", "Suns" to "PHX", "Trail Blazers" to "POR",
    "Kings" to "SAC", "Spurs" to "SAS", "Raptors" to "TOR", "Jazz" to "UTA", "Wizards" to "WAS",
)

/** "Man City" -> MCI, "Lakers" -> LAL, "Nottingham Forest" -> NFO. */
/** Capitals in the TV's language for our own words: Turkish i → İ, Greek capitals without accents (ΑΓΩΝΕΣ).
 * Names of leagues and teams keep plain capitals: CHAMPIONS LEAGUE, not CHAMPİONS. */
fun String.caps(): String {
    val loc = java.util.Locale.getDefault()
    val up = uppercase(loc)
    return if (loc.language != "el") up
    else java.text.Normalizer.normalize(up, java.text.Normalizer.Form.NFD).replace(Regex("\\p{Mn}"), "")
        .let { java.text.Normalizer.normalize(it, java.text.Normalizer.Form.NFC) }
}

fun teamAbbrev(name: String): String {
    NBA_CODES[name]?.let { return it }
    val w = name.split(' ', '-').filter { it.isNotBlank() && it.lowercase() !in NOISE }
    return when {
        w.isEmpty() -> name.take(3)
        w.size == 1 -> w[0].take(3)
        w.size == 2 -> w[0].take(1) + w[1].take(2)
        else -> w.take(3).joinToString("") { it.take(1) }
    }.uppercase()
}

/** Not the club's real badge: a roundel with its abbreviation. With a badge from the feed (data/Badges.kt), the club's
 * colour, its abbreviation and a ring in its second colour (UX's option A); otherwise the old scoreboard roundel. */
@Composable
fun Crest(name: String, size: Dp, badge: dev.highlights.tv.data.Badge? = null) {
    val text = badge?.text ?: teamAbbrev(name)
    // As on /web and /tv (web/app.css): 0.42 of the diameter for two letters, 0.36 for three, and four or five
    // (LOSC, ESTAC) scaled down to fit (×0.8, ×0.66).
    val k = when (text.length) { in 0..2 -> 0.42f; 3 -> 0.36f; 4 -> 0.36f * 0.8f; else -> 0.36f * 0.66f }
    val fs = with(LocalDensity.current) { (size * k).toSp() }
    val bg = badge?.bg?.let { Color(it) }
    val fg = badge?.fg?.let { Color(it) }
    if (bg != null && fg != null) {
        Box(
            Modifier.size(size).background(bg, CircleShape).border(size * 3f / 64f, badge.ring?.let { Color(it) } ?: fg, CircleShape),
            contentAlignment = Alignment.Center,
        ) { Text(text, fontFamily = Scoreboard, fontSize = fs, color = fg, maxLines = 1, softWrap = false) }
        return
    }
    val c = teamColor(name)
    Box(
        Modifier.size(size)
            .background(Brush.linearGradient(listOf(lerp(c, Color.White, 0.15f), lerp(c, Color.Black, 0.25f))), CircleShape)
            .border(2.dp, Color.White.copy(alpha = 0.3f), CircleShape),
        contentAlignment = Alignment.Center,
    ) {
        Text(text, fontFamily = Scoreboard, fontSize = fs, maxLines = 1, softWrap = false,
            color = if (c.luminance() > 0.5f) Color.Black else Color.White)
    }
}

/** One line of the scoreboard: crest + big condensed team name. */
@Composable
fun TeamLine(name: String, crest: Dp = 38.dp, size: Int = 32, badge: dev.highlights.tv.data.Badge? = null) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        if (crest > 0.dp) Crest(name, crest, badge)  // 0: a name alone (an MMA fighter)
        Text(name.uppercase(), fontFamily = Scoreboard, fontSize = size.sp, color = Color.White,
            maxLines = 1, letterSpacing = 0.5.sp)
    }
}

// ---------- Focusable controls ----------

/** Selected = red with a check; focused = white, so the remote's position is always obvious. */
@Composable
fun Chip(selected: Boolean, onClick: () -> Unit, label: String, modifier: Modifier = Modifier, check: Boolean = true,
         small: Boolean = false) {
    androidx.tv.material3.FilterChip(
        selected = selected,
        onClick = onClick,
        modifier = if (small) Modifier.height(36.dp).then(modifier) else modifier,
        colors = androidx.tv.material3.FilterChipDefaults.colors(
            containerColor = Panel,
            contentColor = Color.White,
            focusedContainerColor = Color.White,
            focusedContentColor = Bg,
            selectedContainerColor = Accent,
            selectedContentColor = OnAccent,
            focusedSelectedContainerColor = Color.White,
            focusedSelectedContentColor = AccentInk,
        ),
    ) { Text(if (selected && check) "✓  $label" else label, fontWeight = FontWeight.SemiBold,
        fontSize = if (small) 14.sp else androidx.compose.ui.unit.TextUnit.Unspecified) }
}

@Composable
fun buttonColors(primary: Boolean = false, translucent: Boolean = false) = androidx.tv.material3.ButtonDefaults.colors(
    containerColor = when {
        primary -> Accent
        translucent -> Color.Black.copy(alpha = 0.5f)
        else -> PanelHi
    },
    contentColor = if (primary) OnAccent else Color.White,
    focusedContainerColor = Color.White,
    focusedContentColor = if (primary) AccentInk else Bg,
)

@Composable
fun outlinedButtonColors() = androidx.tv.material3.OutlinedButtonDefaults.colors(
    containerColor = Color.Transparent,
    contentColor = Color.White,
    focusedContainerColor = Color.White,
    focusedContentColor = Bg,
)

/** Clickable rows: focus = lighter panel + white outline, like YouTube on TV. */
@Composable
fun rowColors() = ClickableSurfaceDefaults.colors(
    containerColor = Panel,
    contentColor = Color.White,
    focusedContainerColor = PanelHi,
    focusedContentColor = Color.White,
    pressedContainerColor = PanelHi,
)

@Composable
fun rowBorder(shape: RoundedCornerShape = RoundedCornerShape(12.dp)) = ClickableSurfaceDefaults.border(
    focusedBorder = Border(BorderStroke(3.dp, Color.White), shape = shape),
)

/**
 * A big choice card (league, format, language...). [badge] is drawn when selected:
 * a check, or a number when the order matters.
 */
@Composable
fun OptionTile(
    selected: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    width: Dp = 240.dp,
    height: Dp = 104.dp,
    tint: Color? = null,
    badge: String? = null,
    padH: Dp = 16.dp,
    padV: Dp = 12.dp,
    content: @Composable ColumnScope.() -> Unit,
) {
    val shape = RoundedCornerShape(14.dp)
    Surface(
        onClick = onClick,
        // Arabic's lines are taller (Noto Sans Arabic): 15 % more room, or a tile's last line is cut.
        modifier = modifier.size(width, if (arabic()) height * 1.15f else height),
        shape = ClickableSurfaceDefaults.shape(shape),
        colors = rowColors(),
        border = ClickableSurfaceDefaults.border(
            border = if (selected) Border(BorderStroke(2.dp, Accent), shape = shape) else Border.None,
            focusedBorder = Border(BorderStroke(3.dp, Color.White), shape = shape),
        ),
        scale = ClickableSurfaceDefaults.scale(focusedScale = 1.05f),
    ) {
        Box(
            Modifier.fillMaxSize().then(
                if (tint != null) Modifier.background(Brush.horizontalGradient(listOf(tint.copy(alpha = 0.75f), Color.Transparent)))
                else Modifier
            )
        ) {
            Column(Modifier.fillMaxSize().padding(horizontal = padH, vertical = padV),
                verticalArrangement = Arrangement.Center, content = content)
            if (selected) {
                // Small tiles centre the badge vertically.
                Box(Modifier.align(if (height < 48.dp) Alignment.CenterEnd else Alignment.TopEnd).padding(7.dp).size(20.dp).background(Accent, CircleShape),
                    contentAlignment = Alignment.Center) {
                    if (badge == null) Icon(Icons.Default.Check, null, tint = OnAccent, modifier = Modifier.size(13.dp))
                    else Text(badge, color = OnAccent, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                }
            }
        }
    }
}
