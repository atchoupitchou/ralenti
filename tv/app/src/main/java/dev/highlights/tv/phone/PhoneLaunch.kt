package dev.highlights.tv.phone

import android.provider.Settings
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.offset
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.tv.material3.Text
import dev.highlights.tv.ui.Bg
import dev.highlights.tv.ui.RalentiMark
import dev.highlights.tv.ui.Shoulders
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

/** Played once per start of the app (not again on a turn of the phone or a change of language). */
internal object Launch { var played = false }

/**
 * The phone app's launch (ux/logo, chosen by the user): the ▶ falls on a whole ball, which sinks until only its arc
 * stands above the ground, then « RALENTI » fades in; about 3.3 s, over the home while the feed loads. The ball changes
 * at each launch, football then basketball (the user: « fais tourner foot et basket dans l'appli »). With the system's
 * animations off, the still logo at once. A tap ends it. Never on the TV, where the logo stays still.
 */
@Composable
fun PhoneLaunch(onDone: () -> Unit) {
    val ctx = LocalContext.current
    // The system's animation speed: off shows the still logo, slower or faster plays it so.
    val pace = remember { Settings.Global.getFloat(ctx.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) }
    val still = pace == 0f
    val basket = remember {
        val p = ctx.getSharedPreferences("launch", 0)
        p.getBoolean("basket", false).also { p.edit().putBoolean("basket", !it).apply() }
    }
    var t by remember { mutableFloatStateOf(if (still) RalentiMark.END else -.3f) }  // 0.3 s before the fall
    var leaving by remember { mutableStateOf(false) }
    val alpha = remember { Animatable(1f) }
    val scope = rememberCoroutineScope()
    fun leave() {
        if (leaving) return
        leaving = true
        scope.launch { alpha.animateTo(0f, tween(300)); onDone() }
    }
    LaunchedEffect(Unit) {
        if (!still) {
            val start = withFrameNanos { it }
            while (t < RalentiMark.END) withFrameNanos { now -> t = (now - start) / 1e9f / pace - .3f }
        }
        delay(if (still) 700 else 450)
        leave()
    }
    var height by remember { mutableFloatStateOf(0f) }
    val density = LocalDensity.current
    val markW = 140.dp
    val s = with(density) { markW.toPx() } / RalentiMark.WIDTH
    Box(
        Modifier.fillMaxSize().graphicsLayer { this.alpha = alpha.value }.background(Bg)
            .onSizeChanged { height = it.height.toFloat() }
            .pointerInput(Unit) { detectTapGestures { leave() } }
    ) {
        Canvas(Modifier.fillMaxSize().graphicsLayer { this.alpha = (t / .25f).coerceIn(0f, 1f) }) {
            with(RalentiMark) {
                draw(t, scale = s, ox = size.width / 2 - (X0 + X1) / 2 * s, oy = size.height * .5f - GROUND * s, basket = basket)
            }
        }
        // The word, under the ground, fading in during the last half second.
        val word = ((t - (RalentiMark.END - .5f)) / .5f).coerceIn(0f, 1f)
        Text(
            "RALENTI",
            Modifier.fillMaxWidth().offset(y = with(density) { (height * .5f).toDp() } + 26.dp).graphicsLayer { this.alpha = word },
            color = androidx.compose.ui.graphics.Color.White, fontFamily = Shoulders, fontWeight = FontWeight.ExtraBold,
            fontSize = with(density) { 44.dp.toSp() }, textAlign = TextAlign.Center,
        )
    }
}
