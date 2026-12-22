package dev.highlights.tv.ui

import dev.highlights.tv.R
import androidx.compose.ui.platform.LocalContext
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.ui.res.stringResource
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
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun BlockedDialog(video: Video, country: String?, vpnOn: Boolean, others: Boolean, onDismiss: () -> Unit, onVpn: () -> Unit,
                  onOtherVersions: () -> Unit, onPlayAnyway: () -> Unit) {
    val focus = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { focus.requestFocus() } }
    Dialog(onDismissRequest = onDismiss) {
        Column(
            Modifier.width(820.dp).background(Panel, RoundedCornerShape(20.dp)).padding(32.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Box(Modifier.size(40.dp).background(Accent.copy(alpha = 0.2f), CircleShape), contentAlignment = Alignment.Center) {
                Icon(Icons.Default.Lock, null, tint = Accent, modifier = Modifier.size(20.dp))
            }
            val ctx = LocalContext.current
            Text(ctx.notIn(country).caps(),
                fontFamily = Condensed, fontSize = 26.sp, color = Color.White)
            // Where it does play, by name: "Only visible from: United States 🇺🇸".
            val allowed = video.region?.allowed
            if (!allowed.isNullOrEmpty()) Text(ctx.getString(R.string.blocked_only,
                if (allowed.size <= 3) allowed.joinToString(", ") { "${flag(it)} ${ctx.countryName(it)}" }
                else allowed.take(8).joinToString(" ") { flag(it) } + if (allowed.size > 8) " +${allowed.size - 8}" else ""),
                color = Muted, fontSize = 15.sp)
            // The buttons wrap onto a second line rather than run off the window (long languages).
            // "Other versions" only when one of them plays here.
            FlowRow(Modifier.padding(top = 12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)) {
                @Composable fun Label(id: Int, bold: Boolean = false) =
                    Text(ctx.getString(id), fontWeight = if (bold) FontWeight.Bold else null, maxLines = 1, softWrap = false)
                // The store edition offers no VPN: other versions first, then play anyway.
                val vpnFirst = !dev.highlights.tv.STORE && (vpnOn || !others)
                if (vpnFirst) Button(onClick = onVpn, modifier = Modifier.focusRequester(focus), colors = buttonColors(primary = true)) {
                    Label(if (vpnOn) R.string.vpn_change_country else R.string.open_vpn, bold = true)
                }
                if (others) Button(onClick = onOtherVersions, modifier = if (vpnFirst) Modifier else Modifier.focusRequester(focus),
                    colors = buttonColors(primary = !vpnFirst)) { Label(R.string.other_versions, bold = !vpnFirst) }
                if (!vpnFirst && !dev.highlights.tv.STORE) Button(onClick = onVpn, colors = buttonColors()) { Label(R.string.open_vpn) }
                Button(onClick = onPlayAnyway, colors = buttonColors(primary = dev.highlights.tv.STORE && !others),
                    modifier = if (dev.highlights.tv.STORE && !others) Modifier.focusRequester(focus) else Modifier) {
                    Label(R.string.play_anyway, bold = dev.highlights.tv.STORE && !others)
                }
            }
        }
    }
}

/**
 * After the stutter offer sent one video to the YouTube app: should YouTube stay the player? Asked apart, and found
 * on the way back (the user, 22 Dec 2026). The focus starts on No: nothing changes by a stray OK.
 */
@Composable
fun KeepYoutubeDialog(onYes: () -> Unit, onNo: () -> Unit) {
    val focus = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { focus.requestFocus() } }
    Dialog(onDismissRequest = onNo) {
        Column(Modifier.width(720.dp).background(Panel, RoundedCornerShape(20.dp)).padding(32.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text(stringResource(R.string.keep_youtube_title).caps(), fontFamily = Condensed, fontSize = 26.sp, color = Color.White)
            // The section by its exact name, so it is found again (UX, 22 Dec 2026): « Réglages › Lecture ».
            Text(stringResource(R.string.keep_youtube_body, stringResource(R.string.settings) + " › " + stringResource(R.string.tab_player)),
                color = Muted, fontSize = 15.sp)
            Row(Modifier.padding(top = 12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Button(onClick = onNo, modifier = Modifier.focusRequester(focus), colors = buttonColors(primary = true)) {
                    Text(stringResource(R.string.keep_youtube_no), fontWeight = FontWeight.Bold, maxLines = 1, softWrap = false)
                }
                Button(onClick = onYes, colors = buttonColors()) {
                    Text(stringResource(R.string.keep_youtube_yes), maxLines = 1, softWrap = false)
                }
            }
        }
    }
}
