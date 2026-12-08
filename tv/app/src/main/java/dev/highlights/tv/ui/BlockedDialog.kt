package dev.highlights.tv.ui

import dev.highlights.tv.R
import androidx.compose.ui.platform.LocalContext
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Lock
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.tv.material3.Button
import androidx.tv.material3.Icon
import androidx.tv.material3.Text
import dev.highlights.tv.data.Video
import dev.highlights.tv.data.flag

/** The chosen version is region-blocked where the user appears to be. */
@Composable
fun BlockedDialog(video: Video, country: String?, vpnOn: Boolean, onDismiss: () -> Unit, onVpn: () -> Unit,
                  onOtherVersions: () -> Unit, onPlayAnyway: () -> Unit) {
    val focus = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { focus.requestFocus() } }
    Dialog(onDismissRequest = onDismiss) {
        Column(
            Modifier.width(640.dp).background(Panel, RoundedCornerShape(20.dp)).padding(32.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Box(Modifier.size(40.dp).background(Accent.copy(alpha = 0.2f), CircleShape), contentAlignment = Alignment.Center) {
                Icon(Icons.Default.Lock, null, tint = Accent, modifier = Modifier.size(20.dp))
            }
            val ctx = LocalContext.current
            Text(ctx.getString(R.string.not_in, country?.let { "${flag(it)} ${ctx.countryName(it)}" }
                ?: ctx.getString(R.string.your_country)).uppercase(),
                fontFamily = Condensed, fontSize = 26.sp, color = Color.White)
            Text(ctx.getString(R.string.blocked_body, ctx.whereAvailable(video.region)), color = Muted, fontSize = 15.sp)
            Row(Modifier.padding(top = 12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                // VPN on: moving to a country where it plays comes first. Off: another version.
                if (vpnOn) Button(onClick = onVpn, modifier = Modifier.focusRequester(focus), colors = buttonColors(primary = true)) {
                    Text(ctx.getString(R.string.vpn_change_country), fontWeight = FontWeight.Bold)
                }
                Button(onClick = onOtherVersions, modifier = if (vpnOn) Modifier else Modifier.focusRequester(focus),
                    colors = buttonColors(primary = !vpnOn)) {
                    Text(ctx.getString(R.string.other_versions), fontWeight = FontWeight.Bold)
                }
                if (!vpnOn) Button(onClick = onVpn, colors = buttonColors()) { Text(ctx.getString(R.string.open_vpn)) }
                Button(onClick = onPlayAnyway, colors = buttonColors()) { Text(ctx.getString(R.string.play_anyway)) }
            }
        }
    }
}
