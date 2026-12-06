package dev.highlights.tv.ui

import android.graphics.Typeface
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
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

// YouTube's dark palette, with a broadcast-red accent.
val Bg = Color(0xFF0F0F0F)
val Panel = Color(0xFF1F1F1F)
val PanelHi = Color(0xFF303030)
val Muted = Color(0xFFAAAAAA)
val Accent = Color(0xFFFF0033)
val Ok = Color(0xFF2BA640)
val Warn = Color(0xFFFF6B6B)

/** Roboto Condensed, shipped with every Android: the scoreboard face. */
val Condensed = FontFamily(Typeface.create("sans-serif-condensed", Typeface.BOLD))

@Composable
fun HighlightsTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = Accent,
            onPrimary = Color.White,
            background = Bg,
            surface = Panel,
            onSurface = Color.White,
            surfaceVariant = Panel,
        ),
        content = content,
    )
}

fun parseColor(hex: String): Color = runCatching {
    Color(android.graphics.Color.parseColor(hex))
}.getOrDefault(PanelHi)

/** League colours like Ligue 1's navy vanish on black: lift the dark ones. */
fun vivid(c: Color): Color = if (c.luminance() < 0.12f) lerp(c, Color.White, 0.3f) else c

fun sportEmoji(sport: String?) = if (sport == "basketball") "🏀" else "⚽"

/** A trophy for the European cups, else the sport's ball. */
fun leagueEmoji(lg: dev.highlights.tv.data.League) =
    if (lg.key in dev.highlights.tv.data.CUPS) "🏆" else sportEmoji(lg.sport)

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
    Text(
        league.name.uppercase(),
        modifier = modifier
            .background(parseColor(league.color), RoundedCornerShape(5.dp))
            .border(1.dp, Color.White.copy(alpha = 0.25f), RoundedCornerShape(5.dp))
            .padding(horizontal = 7.dp, vertical = 2.dp),
        color = Color.White, fontFamily = Condensed, fontSize = size.sp, letterSpacing = 0.6.sp,
    )
}

/** App mark: a play arrow leaving a slow-motion trail, and an italic scoreboard wordmark. */
@Composable
fun Logo(size: Dp = 30.dp, wordmark: Boolean = true) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Canvas(Modifier.size(width = size * 1.25f, height = size)) {
            val h = this.size.height
            val w = h * 0.866f
            val step = (this.size.width - w) / 2
            listOf(0.22f, 0.5f, 1f).forEachIndexed { i, a ->
                val x = i * step
                val p = Path().apply {
                    moveTo(x, 0f); lineTo(x + w, h / 2); lineTo(x, h); close()
                }
                drawPath(p, Accent.copy(alpha = a))
            }
        }
        if (wordmark) Text("RALENTI", fontFamily = Condensed, fontStyle = FontStyle.Italic,
            fontSize = (size.value * 0.8f).sp, letterSpacing = 1.sp, color = Color.White)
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

/** Not the club's real badge: a coloured roundel with its short name, like a scoreboard. */
@Composable
fun Crest(name: String, size: Dp) {
    val c = teamColor(name)
    val fs = with(LocalDensity.current) { (size * 0.34f).toSp() }
    Box(
        Modifier.size(size)
            .background(Brush.linearGradient(listOf(lerp(c, Color.White, 0.15f), lerp(c, Color.Black, 0.25f))), CircleShape)
            .border(2.dp, Color.White.copy(alpha = 0.3f), CircleShape),
        contentAlignment = Alignment.Center,
    ) {
        Text(teamAbbrev(name), fontFamily = Condensed, fontSize = fs,
            color = if (c.luminance() > 0.5f) Color.Black else Color.White)
    }
}

/** One line of the scoreboard: crest + big condensed team name. */
@Composable
fun TeamLine(name: String, crest: Dp = 38.dp, size: Int = 32) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Crest(name, crest)
        Text(name.uppercase(), fontFamily = Condensed, fontSize = size.sp, color = Color.White,
            maxLines = 1, letterSpacing = 0.5.sp)
    }
}

// ---------- Focusable controls ----------

/** Selected = red with a check; focused = white, so the remote's position is always obvious. */
@Composable
fun Chip(selected: Boolean, onClick: () -> Unit, label: String, modifier: Modifier = Modifier, check: Boolean = true) {
    androidx.tv.material3.FilterChip(
        selected = selected,
        onClick = onClick,
        modifier = modifier,
        colors = androidx.tv.material3.FilterChipDefaults.colors(
            containerColor = Panel,
            contentColor = Color.White,
            focusedContainerColor = Color.White,
            focusedContentColor = Bg,
            selectedContainerColor = Accent,
            selectedContentColor = Color.White,
            focusedSelectedContainerColor = Color.White,
            focusedSelectedContentColor = Accent,
        ),
    ) { Text(if (selected && check) "✓  $label" else label, fontWeight = FontWeight.SemiBold) }
}

@Composable
fun buttonColors(primary: Boolean = false, translucent: Boolean = false) = androidx.tv.material3.ButtonDefaults.colors(
    containerColor = when {
        primary -> Accent
        translucent -> Color.Black.copy(alpha = 0.5f)
        else -> PanelHi
    },
    contentColor = Color.White,
    focusedContainerColor = Color.White,
    focusedContentColor = if (primary) Accent else Bg,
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
    content: @Composable ColumnScope.() -> Unit,
) {
    val shape = RoundedCornerShape(14.dp)
    Surface(
        onClick = onClick,
        modifier = modifier.size(width, height),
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
            Column(Modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 12.dp),
                verticalArrangement = Arrangement.Center, content = content)
            if (selected) {
                Box(Modifier.align(Alignment.TopEnd).padding(8.dp).size(24.dp).background(Accent, CircleShape),
                    contentAlignment = Alignment.Center) {
                    if (badge == null) Icon(Icons.Default.Check, null, tint = Color.White, modifier = Modifier.size(16.dp))
                    else Text(badge, color = Color.White, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                }
            }
        }
    }
}
