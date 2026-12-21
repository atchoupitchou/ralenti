package dev.highlights.tv.phone

import android.app.UiModeManager
import android.content.Context
import android.content.pm.PackageManager
import android.content.res.Configuration
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Icon
import androidx.tv.material3.Text
import dev.highlights.tv.ui.caps
import dev.highlights.tv.ui.Accent
import dev.highlights.tv.ui.Condensed
import dev.highlights.tv.ui.Muted
import dev.highlights.tv.ui.OnAccent
import dev.highlights.tv.ui.Panel
import dev.highlights.tv.ui.PanelHi

/** A TV (remote, ten-foot screen) or not: phones and tablets get the touch interface.
 *  No touchscreen counts as a TV too: cheap Android boxes often declare neither TV mode nor
 *  leanback, and they are driven with a remote. */
fun isTv(ctx: Context): Boolean {
    val ui = ctx.getSystemService(Context.UI_MODE_SERVICE) as? UiModeManager
    val pm = ctx.packageManager
    return ui?.currentModeType == Configuration.UI_MODE_TYPE_TELEVISION ||
        pm.hasSystemFeature(PackageManager.FEATURE_LEANBACK) ||
        !pm.hasSystemFeature(PackageManager.FEATURE_TOUCHSCREEN)
}

/** A choice to tap: filled with the accent when on. 40dp tall at least, for a thumb. */
@Composable
fun PChip(selected: Boolean, label: String, onClick: () -> Unit, modifier: Modifier = Modifier,
          leading: String? = null, badge: String? = null) {
    val shape = RoundedCornerShape(20.dp)
    Row(
        modifier.clip(shape)
            .background(if (selected) Accent else Panel)
            .border(1.dp, if (selected) Accent else PanelHi, shape)
            .clickable(onClick = onClick)
            .heightIn(min = 40.dp)
            .padding(horizontal = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        val fg = if (selected) OnAccent else Color.White
        if (badge != null) {
            Box(Modifier.size(20.dp).background(OnAccent, RoundedCornerShape(10.dp)), contentAlignment = Alignment.Center) {
                Text(badge, color = Accent, fontSize = 11.sp, fontWeight = FontWeight.Bold)
            }
        } else if (selected) Icon(Icons.Default.Check, null, tint = fg, modifier = Modifier.size(16.dp))
        if (leading != null) Text(leading, fontSize = 14.sp)
        Text(label, color = fg, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
    }
}

/** « + Ajouter des ligues »: a chip drawn dashed, so it reads as a way in, not a league. */
@Composable
fun AddChip(label: String, onClick: () -> Unit) {
    val shape = RoundedCornerShape(20.dp)
    Row(
        Modifier.clip(shape)
            .drawBehind {
                drawRoundRect(PanelHi, cornerRadius = androidx.compose.ui.geometry.CornerRadius(20.dp.toPx()),
                    style = androidx.compose.ui.graphics.drawscope.Stroke(1.5.dp.toPx(),
                        pathEffect = androidx.compose.ui.graphics.PathEffect.dashPathEffect(floatArrayOf(6.dp.toPx(), 4.dp.toPx()))))
            }
            .clickable(onClick = onClick)
            .heightIn(min = 40.dp)
            .padding(horizontal = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text("+ $label", color = Muted, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
    }
}

@Composable
fun PButton(label: String, onClick: () -> Unit, modifier: Modifier = Modifier, primary: Boolean = true,
            enabled: Boolean = true) {
    val shape = RoundedCornerShape(24.dp)
    Box(
        modifier.clip(shape)
            .background(if (!enabled) PanelHi else if (primary) Accent else Panel)
            .clickable(enabled = enabled, onClick = onClick)
            .heightIn(min = 48.dp)
            .padding(horizontal = 22.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(label, color = if (!enabled) Muted else if (primary) OnAccent else Color.White,
            fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
    }
}

@Composable
fun PSectionTitle(title: String, hint: String? = null, modifier: Modifier = Modifier) {
    androidx.compose.foundation.layout.Column(modifier, verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(title.caps(), fontFamily = Condensed, fontWeight = FontWeight.ExtraBold, fontSize = 20.sp,
            color = Color.White, letterSpacing = 0.6.sp)
        if (hint != null) Text(hint, color = Muted, fontSize = 13.sp, lineHeight = 17.sp)
    }
}
