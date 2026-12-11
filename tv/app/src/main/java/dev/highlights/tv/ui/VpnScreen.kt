package dev.highlights.tv.ui

import android.graphics.Bitmap
import androidx.annotation.DrawableRes
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Star
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.tv.material3.Border
import androidx.tv.material3.Button
import androidx.tv.material3.Card
import androidx.tv.material3.CardDefaults
import androidx.tv.material3.Icon
import androidx.tv.material3.Text
import com.google.zxing.BarcodeFormat
import com.google.zxing.EncodeHintType
import com.google.zxing.qrcode.QRCodeWriter
import dev.highlights.tv.Launcher
import dev.highlights.tv.R
import dev.highlights.tv.UiState
import dev.highlights.tv.data.VpnOffer
import dev.highlights.tv.data.flag

/**
 * Why a VPN helps, a shortcut to the VPN apps already on the TV, and the five offers side by side
 * with their logos. The focused offer's details and QR code (to open on a phone) sit underneath.
 */
@Composable
fun VpnScreen(state: UiState) {
    val ctx = LocalContext.current
    val guide = state.feed?.vpns
    val offers = guide?.offers.orEmpty()
    val installed = remember { Launcher.vpnApps(ctx) }
    var current by remember { mutableIntStateOf(0) }
    val first = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { first.requestFocus() } }

    Box(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF1B1030), Bg), endY = 700f))) {
        Column(Modifier.fillMaxSize().padding(horizontal = 56.dp, vertical = 28.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
            // Header: the promise, where the TV appears to be, and the VPN apps already installed.
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text(stringResource(R.string.vpn_headline), fontFamily = Condensed, fontSize = 32.sp, color = Color.White)
                    Text(stringResource(R.string.vpn_intro), color = Muted, fontSize = 14.sp, maxLines = 2)
                }
                Spacer(Modifier.width(24.dp))
                Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    state.country?.let {
                        Text(stringResource(R.string.vpn_you_are, "${flag(it)} ${ctx.countryName(it)}"), color = Color.White, fontSize = 14.sp)
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        installed.take(2).forEach { app ->
                            Button(onClick = { Launcher.openApp(ctx, app.pkg) }, colors = buttonColors(translucent = true)) {
                                Text(stringResource(R.string.vpn_open_app, app.label), fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                            }
                        }
                    }
                }
            }
            if (offers.isEmpty()) {
                Text(stringResource(R.string.vpn_none), color = Muted)
                return@Column
            }
            Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                offers.forEachIndexed { i, o ->
                    OfferTile(o, pick = i == 0, modifier = Modifier.weight(1f)
                        .then(if (i == 0) Modifier.focusRequester(first) else Modifier)
                        .onFocusChanged { if (it.isFocused) current = i })
                }
            }
            offers.getOrNull(current)?.let { Details(it, guide!!.checked) }
        }
    }
}

@DrawableRes
private fun logoOf(key: String): Int? = when (key) {
    "nordvpn" -> R.drawable.vpn_nordvpn
    "surfshark" -> R.drawable.vpn_surfshark
    "expressvpn" -> R.drawable.vpn_expressvpn
    "protonvpn" -> R.drawable.vpn_protonvpn
    "pia" -> R.drawable.vpn_pia
    else -> null
}

@Composable
private fun Logo(o: VpnOffer, size: androidx.compose.ui.unit.Dp) {
    val res = logoOf(o.key)
    Box(Modifier.size(size).clip(RoundedCornerShape(size / 4)).background(PanelHi), contentAlignment = Alignment.Center) {
        if (res != null) Image(painterResource(res), o.name, Modifier.fillMaxSize())
        else Text(o.name.take(1), fontFamily = Condensed, fontSize = (size.value / 2).sp, color = Color.White)
    }
}

@Composable
private fun OfferTile(o: VpnOffer, pick: Boolean, modifier: Modifier) {
    val shape = RoundedCornerShape(16.dp)
    Card(
        onClick = {},
        modifier = modifier.height(212.dp),
        shape = CardDefaults.shape(shape),
        colors = CardDefaults.colors(containerColor = Panel, focusedContainerColor = Color(0xFF2A2A2A)),
        border = CardDefaults.border(
            border = if (pick) Border(BorderStroke(2.dp, Accent), shape = shape) else Border.None,
            focusedBorder = Border(BorderStroke(3.dp, Color.White), shape = shape),
        ),
        scale = CardDefaults.scale(focusedScale = 1.06f),
    ) {
        Box(Modifier.fillMaxSize()) {
            Column(Modifier.fillMaxSize().padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Logo(o, 52.dp)
                Text(o.name, color = Color.White, fontSize = 17.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
                o.perk?.let { perkLabel(it) }?.let { Text(stringResource(it), color = Muted, fontSize = 12.sp, maxLines = 2, lineHeight = 15.sp) }
                Spacer(Modifier.weight(1f))
                o.price?.let {
                    Row(verticalAlignment = Alignment.Bottom) {
                        Text("%.2f".format(it), fontFamily = Condensed, fontSize = 28.sp, color = Color.White)
                        Text(" " + stringResource(R.string.vpn_per_month, "").trim(), color = Muted, fontSize = 12.sp,
                            modifier = Modifier.padding(bottom = 5.dp))
                    }
                }
                o.speed?.let { SpeedMeter(it) }
            }
            if (pick) Row(
                Modifier.align(Alignment.TopEnd).padding(10.dp).background(Accent, RoundedCornerShape(50)).padding(horizontal = 8.dp, vertical = 3.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                Icon(Icons.Default.Star, null, tint = OnAccent, modifier = Modifier.size(12.dp))
                Text(stringResource(R.string.vpn_pick), color = OnAccent, fontSize = 11.sp, fontWeight = FontWeight.SemiBold)
            }
        }
    }
}

@Composable
private fun SpeedMeter(level: Int) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(stringResource(R.string.vpn_speed), color = Muted, fontSize = 11.sp)
        Spacer(Modifier.width(2.dp))
        repeat(3) { i ->
            Box(Modifier.size(16.dp, 5.dp).background(if (i < level) Ok else PanelHi, RoundedCornerShape(3.dp)))
        }
    }
}

@Composable
private fun Details(o: VpnOffer, checked: String) {
    val ctx = LocalContext.current
    val qr = remember(o.link) { qrBitmap(o.link, 256) }
    Row(Modifier.fillMaxWidth().padding(top = 4.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(24.dp)) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(5.dp)) {
            val facts = listOfNotNull(
                o.tv.takeIf { it.isNotEmpty() }?.let { tv ->
                    ctx.getString(R.string.vpn_apps, tv.joinToString(" · ") { when (it) { "android" -> "Android TV"; "fire" -> "Fire TV"; "apple" -> "Apple TV"; else -> it } })
                },
                o.devices?.let { if (it == 0) ctx.getString(R.string.vpn_unlimited) else ctx.getString(R.string.vpn_devices, it) },
                o.countries?.let { ctx.getString(R.string.vpn_countries, it) },
                o.refundDays?.let { ctx.getString(R.string.vpn_refund, it) },
                if (o.freeTier) ctx.getString(R.string.vpn_free_limited) else null,
            )
            facts.forEach { f ->
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Box(Modifier.size(18.dp).background(Ok.copy(alpha = 0.2f), CircleShape), contentAlignment = Alignment.Center) {
                        Icon(Icons.Default.Check, null, tint = Ok, modifier = Modifier.size(12.dp))
                    }
                    Text(f, color = Color.White, fontSize = 14.sp, maxLines = 1)
                }
            }
        }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            Column(Modifier.width(320.dp), horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text(stringResource(R.string.vpn_scan), color = Color.White, fontSize = 13.sp,
                    textAlign = androidx.compose.ui.text.style.TextAlign.End)
                Text(stringResource(if (o.affiliate.isNotBlank()) R.string.vpn_affiliate else R.string.vpn_official),
                    color = Muted, fontSize = 11.sp)
                Text(stringResource(R.string.vpn_checked, monthName(checked)), color = Muted, fontSize = 11.sp,
                    textAlign = androidx.compose.ui.text.style.TextAlign.End)
            }
            Box(Modifier.size(112.dp).background(Color.White, RoundedCornerShape(10.dp)).padding(8.dp)) {
                Image(qr.asImageBitmap(), contentDescription = o.link, filterQuality = FilterQuality.None,
                    modifier = Modifier.fillMaxSize())
            }
        }
    }
}

private fun perkLabel(perk: String) = when (perk) {
    "unblock" -> R.string.perk_unblock
    "devices" -> R.string.perk_devices
    "simple" -> R.string.perk_simple
    "privacy" -> R.string.perk_privacy
    "cheap" -> R.string.perk_cheap
    else -> null
}

/** Black-on-white QR code; nearest-neighbour scaling keeps it sharp. */
private fun qrBitmap(text: String, size: Int): Bitmap {
    val m = QRCodeWriter().encode(text, BarcodeFormat.QR_CODE, size, size, mapOf(EncodeHintType.MARGIN to 0))
    val px = IntArray(m.width * m.height) { if (m[it % m.width, it / m.width]) 0xFF000000.toInt() else -1 }
    return Bitmap.createBitmap(px, m.width, m.height, Bitmap.Config.ARGB_8888)
}

/** "2026-12" -> "décembre 2026" in the app's language. */
private fun monthName(yyyyMm: String): String = runCatching {
    val d = java.text.SimpleDateFormat("yyyy-MM", java.util.Locale.ROOT).parse(yyyyMm)!!
    java.text.SimpleDateFormat("LLLL yyyy", dev.highlights.tv.data.digitsLocale()).format(d)
}.getOrDefault(yyyyMm)
