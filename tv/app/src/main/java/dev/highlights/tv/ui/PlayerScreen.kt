package dev.highlights.tv.ui

import android.annotation.SuppressLint
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.KeyEvent
import android.view.ViewGroup
import android.webkit.JavascriptInterface
import android.webkit.WebView
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.focusable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.key.KeyEventType
import androidx.compose.ui.input.key.onPreviewKeyEvent
import androidx.compose.ui.input.key.type
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLifecycleOwner
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.tv.material3.Icon
import androidx.tv.material3.Text
import dev.highlights.tv.R
import dev.highlights.tv.data.Match
import dev.highlights.tv.data.SourceInfo
import dev.highlights.tv.data.Video
import dev.highlights.tv.data.formatDuration
import dev.highlights.tv.data.isVideoId
import dev.highlights.tv.data.QUALITIES
import dev.highlights.tv.data.qualityLabel
import dev.highlights.tv.data.VideoCodecs
import dev.highlights.tv.data.codecsToAvoid
import kotlinx.coroutines.delay

/**
 * Plays a highlight inside the app with YouTube's official embedded player (an iframe in a
 * WebView, as YouTube's terms allow). Our own controls drive it through the iframe API, since
 * its web UI can't be used with a remote. Any refusal (uploader or rights holder blocks
 * embedding, region, VPN...) or a stall calls [onFailed], which hands off to the YouTube app.
 */
@Composable
fun PlayerScreen(
    match: Match,
    video: Video,
    source: SourceInfo?,
    /** The highlight that follows, shown at the end with a countdown; null: back to the list. */
    next: Triple<Match, Video, SourceInfo?>?,
    onPlaying: () -> Unit,
    onFailed: () -> Unit,
    onNext: () -> Unit,
    onClose: () -> Unit,
    /** The preferred definition (Prefs.quality): where each video starts. The bar's list changes it for this video only. */
    quality: String = "hd1080",
    /**
     * [stutterOffer]: when the picture stutters, the bar offers the YouTube app, once in this video.
     * [onStutter] is called with false when the offer shows, with true when the viewer takes it (Up).
     */
    stutterOffer: Boolean = false,
    onStutter: (Boolean) -> Unit = {},
    /** Subtitles (Prefs.subtitles), in [language] when the video has it; the remote's CC key toggles them. */
    subtitles: Boolean = false,
    language: String = "en",
    onSubtitles: (Boolean) -> Unit = {},
) {
    val failed by rememberUpdatedState(onFailed)
    val playingCb by rememberUpdatedState(onPlaying)
    val closeCb by rememberUpdatedState(onClose)
    val nextCb by rememberUpdatedState(onNext)
    val hasNext by rememberUpdatedState(next != null)

    var ready by remember { mutableStateOf(false) }
    var started by remember { mutableStateOf(false) }    // first frame shown: our cover goes away
    var playing by remember { mutableStateOf(false) }
    var pos by remember { mutableStateOf(0.0) }
    var dur by remember { mutableStateOf((video.dur ?: 0).toDouble()) }
    var lastKey by remember { mutableLongStateOf(SystemClock.uptimeMillis()) }
    var lastToggle by remember { mutableLongStateOf(0L) }
    var done by remember { mutableStateOf(false) }       // failed or closed: ignore late events
    var ended by remember { mutableStateOf(false) }      // "up next" card showing
    // Seeking: presses move a target on our bar at once; YouTube gets one seek when they stop,
    // instead of reloading for every press (slow, and the bar jumped back meanwhile).
    var scrub by remember { mutableStateOf<Double?>(null) }
    var scrubRun by remember { mutableIntStateOf(0) }     // quick presses in a row: the step grows
    var lastSeekKey by remember { mutableLongStateOf(0L) }
    // Definition: the wish (saved in Prefs), what YouTube plays, what this video offers.
    var wantQ by remember { mutableStateOf(quality) }
    var playingQ by remember { mutableStateOf<String?>(null) }
    var availableQ by remember { mutableStateOf(emptyList<String>()) }
    // The remote's focus: 0 the video, 1 the definition pill (Down), 2 its list (OK on the pill).
    var qFocus by remember { mutableIntStateOf(0) }
    var qIndex by remember { mutableIntStateOf(0) }
    val steps = listOf("auto") + availableQ
    fun currentStep(): Int = steps.indexOf(wantQ).takeIf { it >= 0 }
        ?: steps.indexOfFirst { it != "auto" && QUALITIES.indexOf(it) >= QUALITIES.indexOf(wantQ) }.takeIf { it >= 0 }
        ?: steps.lastIndex
    // Stutter: the frames YouTube's video element drops, read in its frame.
    val stutter = remember { Stutter() }
    var offered by remember { mutableStateOf(false) }
    var offer by remember { mutableStateOf(false) }
    val stutterCb by rememberUpdatedState(onStutter)
    val stutterOk by rememberUpdatedState(stutterOffer)
    var wantCC by remember { mutableStateOf(subtitles) }
    val subtitlesCb by rememberUpdatedState(onSubtitles)
    var seekTick by remember { mutableIntStateOf(0) }

    val ctx = LocalContext.current
    val main = remember { Handler(Looper.getMainLooper()) }
    val web = remember {
        WebView(ctx).apply {
            layoutParams = ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
            setBackgroundColor(android.graphics.Color.BLACK)
            // The remote talks to our controls, never to the web page.
            isFocusable = false
            isFocusableInTouchMode = false
            descendantFocusability = ViewGroup.FOCUS_BLOCK_DESCENDANTS
            @SuppressLint("SetJavaScriptEnabled")
            settings.javaScriptEnabled = true
            settings.mediaPlaybackRequiresUserGesture = false
            // Run in YouTube's own frame (the player is an iframe our page cannot reach).
            // Not in the store edition: YouTube's rules forbid changing its player; subtitles then go through
            // the iframe's own parameters, the definition is YouTube's.
            if (!dev.highlights.tv.STORE && WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
                WebViewCompat.addDocumentStartJavaScript(this, frameScript(codecsToAvoid(VideoCodecs.hardware)), YOUTUBE_ORIGINS)
            }
        }
    }
    fun js(code: String) = web.evaluateJavascript(code, null)
    fun fail() {
        if (!done) { done = true; failed() }
    }

    DisposableEffect(Unit) {
        web.addJavascriptInterface(object {
            @JavascriptInterface fun ready() = main.post { ready = true }
            @JavascriptInterface fun state(s: Int) = main.post {
                if (done) return@post
                when (s) {
                    1 -> { playing = true; if (!started) { started = true; playingCb() } }
                    2 -> { playing = false; stutter.reset() }
                    // The end: the next highlight after a countdown, or back to the list.
                    0 -> { done = true; if (hasNext) { ended = true; js("p.stopVideo()") } else closeCb() }
                }
            }
            @JavascriptInterface fun time(p: Double, d: Double) = main.post { pos = p; if (d > 0) dur = d }
            @JavascriptInterface fun error(code: Int) = main.post { fail() }
            /** From YouTube's frame: the definition playing and the ones this video has (best first). */
            @JavascriptInterface fun quality(current: String, available: String) = main.post {
                playingQ = current
                availableQ = available.split(",").filter { it in QUALITIES && it != "auto" }
            }
            /** From YouTube's frame: frames dropped and frames in all since the video began, and what plays ("vp09… 1920x1080@50"). */
            @JavascriptInterface fun frames(dropped: Int, total: Int, info: String) = main.post {
                if (done || !playing || scrub != null) { stutter.reset(); return@post }
                val bad = stutter.add(SystemClock.uptimeMillis(), dropped.toLong(), total.toLong())
                if (android.util.Log.isLoggable("RalentiPlayer", android.util.Log.DEBUG))
                    android.util.Log.d("RalentiPlayer", "frames dropped=$dropped total=$total stutter=$bad $info")
                if (bad && !offered && stutterOk) { offered = true; offer = true; stutterCb(false) }
            }
        }, "Ralenti")
        // The id goes into the page's JavaScript: never anything but a plain YouTube id (the feed
        // is already filtered; this is the last line of defence).
        if (!isVideoId(video.id)) { main.post { fail() }; return@DisposableEffect onDispose { web.destroy() } }
        // YouTube asks embedders to identify themselves with a Referer: the page gets an https origin.
        web.loadDataWithBaseURL("https://ralenti.app/", playerHtml(video.id, quality.takeIf { it in QUALITIES } ?: "hd1080", subtitles,
            language.takeIf { Regex("[a-z]{2}").matches(it) } ?: "en"), "text/html", "utf-8", null)
        onDispose {
            done = true
            web.removeJavascriptInterface("Ralenti")
            web.loadUrl("about:blank")
            web.destroy()
        }
    }

    // Nothing after 10 s, or no picture after 25 s: the YouTube app will do better.
    LaunchedEffect(Unit) {
        delay(10_000); if (!ready) fail()
        delay(15_000); if (!started) fail()
    }

    // Pause when the TV leaves the app (home button, input switch).
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    DisposableEffect(lifecycle) {
        val obs = LifecycleEventObserver { _, e -> if (e == Lifecycle.Event.ON_STOP) js("p&&p.pauseVideo()") }
        lifecycle.addObserver(obs)
        onDispose { lifecycle.removeObserver(obs) }
    }

    fun nudge(dir: Int, held: Boolean) {
        val now = SystemClock.uptimeMillis()
        scrubRun = if (now - lastSeekKey < 700) scrubRun + 1 else 0
        lastSeekKey = now
        // 10 s a press; 20 s from the 4th quick press; 30 s from the 7th, or while the key is held.
        val step = when { held || scrubRun >= 6 -> 30.0; scrubRun >= 3 -> 20.0; else -> 10.0 }
        val end = if (dur > 1) dur - 1 else Double.MAX_VALUE
        scrub = ((scrub ?: pos) + dir * step).coerceIn(0.0, end)
        seekTick++
    }
    LaunchedEffect(seekTick) {
        val t = scrub ?: return@LaunchedEffect
        delay(450)                     // more presses coming: wait for the last one
        js("p&&p.seekTo&&p.seekTo($t,true)")
        pos = t
        stutter.reset()                // a seek drops frames of its own
        delay(1_500)                   // the player catches up: keep showing the target meanwhile
        if (scrub == t) scrub = null
    }

    BackHandler {
        when (qFocus) {
            2 -> qFocus = 1
            1 -> qFocus = 0
            else -> { done = true; onClose() }
        }
    }

    // A media session while the player is on screen (TV quality: the remote's and Bluetooth media keys
    // wherever the focus is, Google TV's "now playing", the Assistant's "pause"). Android's own, no library.
    val session = remember { android.media.session.MediaSession(ctx, "Ralenti") }
    DisposableEffect(Unit) {
        session.setCallback(object : android.media.session.MediaSession.Callback() {
            override fun onPlay() = js("p&&p.playVideo()")
            override fun onPause() = js("p&&p.pauseVideo()")
            override fun onSeekTo(ms: Long) = js("p&&p.seekTo&&p.seekTo(${ms / 1000.0},true)")
            override fun onFastForward() = nudge(1, false)
            override fun onRewind() = nudge(-1, false)
            override fun onStop() { done = true; closeCb() }
        })
        session.setMetadata(android.media.MediaMetadata.Builder()
            .putString(android.media.MediaMetadata.METADATA_KEY_TITLE, versus(match, "–"))
            .putString(android.media.MediaMetadata.METADATA_KEY_ARTIST, source?.name ?: "")
            .build())
        session.isActive = true
        onDispose { session.isActive = false; session.release() }
    }
    // Playing or paused, from where: Android moves the position on by itself while playing.
    LaunchedEffect(playing, started, seekTick, dur > 0) {
        session.setPlaybackState(android.media.session.PlaybackState.Builder()
            .setActions(android.media.session.PlaybackState.ACTION_PLAY or android.media.session.PlaybackState.ACTION_PAUSE or
                android.media.session.PlaybackState.ACTION_PLAY_PAUSE or android.media.session.PlaybackState.ACTION_SEEK_TO or
                android.media.session.PlaybackState.ACTION_FAST_FORWARD or android.media.session.PlaybackState.ACTION_REWIND or
                android.media.session.PlaybackState.ACTION_STOP)
            .setState(when { !started -> android.media.session.PlaybackState.STATE_BUFFERING
                             playing -> android.media.session.PlaybackState.STATE_PLAYING
                             else -> android.media.session.PlaybackState.STATE_PAUSED },
                ((scrub ?: pos) * 1000).toLong(), if (playing) 1f else 0f)
            .build())
        if (dur > 0) session.setMetadata(android.media.MediaMetadata.Builder()
            .putString(android.media.MediaMetadata.METADATA_KEY_TITLE, versus(match, "–"))
            .putString(android.media.MediaMetadata.METADATA_KEY_ARTIST, source?.name ?: "")
            .putLong(android.media.MediaMetadata.METADATA_KEY_DURATION, (dur * 1000).toLong())
            .build())
    }

    val focus = remember { FocusRequester() }
    LaunchedEffect(Unit) { focus.requestFocus() }

    // Controls show on any key, then hide 3 s later while playing.
    var showControls by remember { mutableStateOf(true) }
    LaunchedEffect(lastKey, playing) {
        showControls = true
        if (playing) { delay(3_000); showControls = false }
    }
    // The pill gives the focus back to the video after 10 s without a key (the user, 21 Dec 2026: « ok, 10 s avec
    // relance à chaque touche »; 5 s were gone before the help was read), the list after 15 s. Any key starts the count again.
    LaunchedEffect(lastKey, qFocus) {
        if (qFocus == 1) { delay(10_000); qFocus = 0 } else if (qFocus == 2) { delay(15_000); qFocus = 0 }
    }
    LaunchedEffect(offer) { if (offer) { delay(15_000); offer = false } }

    Box(
        Modifier
            .fillMaxSize()
            .background(Color.Black)
            .focusRequester(focus)
            .focusable()
            .onPreviewKeyEvent { e ->
                if (e.type != KeyEventType.KeyDown) return@onPreviewKeyEvent false
                val code = e.nativeKeyEvent.keyCode
                lastKey = SystemClock.uptimeMillis()
                if (code == KeyEvent.KEYCODE_MEDIA_NEXT) {
                    if (next != null) { done = true; onNext() }
                    return@onPreviewKeyEvent true
                }
                if (ended) return@onPreviewKeyEvent when (code) {
                    KeyEvent.KEYCODE_DPAD_CENTER, KeyEvent.KEYCODE_ENTER, KeyEvent.KEYCODE_NUMPAD_ENTER,
                    KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE, KeyEvent.KEYCODE_MEDIA_PLAY -> {
                        // The OK that just paused the last seconds may repeat: not a "play now" yet.
                        if (lastKey - lastToggle > 400) onNext()
                        true
                    }
                    KeyEvent.KEYCODE_BACK -> false
                    else -> true
                }
                val ok = code == KeyEvent.KEYCODE_DPAD_CENTER || code == KeyEvent.KEYCODE_ENTER || code == KeyEvent.KEYCODE_NUMPAD_ENTER
                // The definition's list: Up and Down choose, OK applies to this video, Back closes (BackHandler).
                if (qFocus == 2) return@onPreviewKeyEvent when {
                    code == KeyEvent.KEYCODE_DPAD_UP -> { qIndex = (qIndex - 1).coerceAtLeast(0); true }
                    code == KeyEvent.KEYCODE_DPAD_DOWN -> { qIndex = (qIndex + 1).coerceAtMost(steps.lastIndex); true }
                    ok -> {
                        if (lastKey - lastToggle > 400) {
                            lastToggle = lastKey
                            steps.getOrNull(qIndex)?.takeIf { it != wantQ }?.let { wantQ = it; js("setQ('$it')"); stutter.reset() }
                            qFocus = 0
                        }
                        true
                    }
                    code == KeyEvent.KEYCODE_BACK -> false
                    else -> true
                }
                when (code) {
                    KeyEvent.KEYCODE_DPAD_CENTER, KeyEvent.KEYCODE_ENTER, KeyEvent.KEYCODE_NUMPAD_ENTER,
                    KeyEvent.KEYCODE_SPACE, KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE -> {
                        // A remote that repeats OK must not pause and resume at once.
                        if (lastKey - lastToggle > 400) {
                            lastToggle = lastKey
                            // On the pill, OK opens the list; on the video it pauses.
                            if (ok && qFocus == 1) { qIndex = currentStep(); qFocus = 2 }
                            else js(if (playing) "p.pauseVideo()" else "p.playVideo()")
                        }
                        true
                    }
                    KeyEvent.KEYCODE_CAPTIONS -> {
                        wantCC = !wantCC
                        subtitlesCb(wantCC)
                        js("setCC($wantCC)")
                        true
                    }
                    KeyEvent.KEYCODE_MEDIA_PLAY -> { js("p.playVideo()"); true }
                    KeyEvent.KEYCODE_MEDIA_PAUSE -> { js("p.pauseVideo()"); true }
                    // Seeking works from the pill too, and the focus goes back to the video.
                    KeyEvent.KEYCODE_DPAD_LEFT, KeyEvent.KEYCODE_MEDIA_REWIND -> { qFocus = 0; nudge(-1, e.nativeKeyEvent.repeatCount > 0); true }
                    KeyEvent.KEYCODE_DPAD_RIGHT, KeyEvent.KEYCODE_MEDIA_FAST_FORWARD -> { qFocus = 0; nudge(1, e.nativeKeyEvent.repeatCount > 0); true }
                    // Down lights the definition pill, and changes nothing by itself (the user, 21 Dec 2026: Up and
                    // Down used to change the definition, and a stray press froze the video while it reloaded).
                    // availableQ stays empty in the store edition (nothing in YouTube's frame tells it): no pill.
                    KeyEvent.KEYCODE_DPAD_DOWN -> { if (steps.size > 1 && e.nativeKeyEvent.repeatCount == 0) qFocus = 1; true }
                    // Up: back to the video; or, while the bar offers it, on to the YouTube app.
                    KeyEvent.KEYCODE_DPAD_UP -> {
                        if (qFocus == 1) qFocus = 0
                        else if (offer && e.nativeKeyEvent.repeatCount == 0) { offer = false; done = true; stutterCb(true) }
                        true
                    }
                    else -> false
                }
            },
    ) {
        AndroidView(factory = { web }, modifier = Modifier.fillMaxSize())

        // Until the first frame: our own cover, so YouTube's title card (spoilers) never shows.
        if (!started) {
            Box(Modifier.fillMaxSize().background(Bg), contentAlignment = Alignment.Center) {
                Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(14.dp)) {
                    Logo(34.dp)
                    Text(versus(match, "–"), fontFamily = Condensed, fontSize = 26.sp, color = Color.White)
                    Text(stringResource(R.string.player_loading), fontSize = 14.sp, color = Muted)
                }
            }
        }

        // Covers YouTube's end screen (suggestions, sometimes spoilers) with what comes next.
        if (ended && next != null) UpNext(next, onGo = { nextCb() })

        // Paused: no ▶ of ours in the middle, YouTube shows its own (the user, 10 Dec 2026); ours is in the bar.

        AnimatedVisibility(!ended && started && (showControls || !playing || qFocus > 0 || offer), enter = fadeIn(), exit = fadeOut(),
            modifier = Modifier.align(Alignment.BottomCenter)) {
            Controls(match, source, playing, scrub ?: pos, dur, seeking = scrub != null,
                quality = if (dev.highlights.tv.STORE) null else qualityText(wantQ, playingQ), qFocus = qFocus, offer = offer)
        }
        // Above the pill, inside our bar's shade: never over YouTube's own row at the bottom.
        if (!ended && started && qFocus == 2) QualityList(steps, qIndex, currentStep(), playingQ.takeIf { wantQ == "auto" },
            Modifier.align(Alignment.BottomEnd).padding(end = 48.dp, bottom = 146.dp))
    }
}

@Composable
private fun UpNext(next: Triple<Match, Video, SourceInfo?>, onGo: () -> Unit) {
    val (m, v, src) = next
    var left by remember { mutableStateOf(UP_NEXT_SECONDS) }
    LaunchedEffect(Unit) {
        while (left > 0) { delay(1_000); left-- }
        onGo()
    }
    Box(Modifier.fillMaxSize().background(Bg), contentAlignment = Alignment.Center) {
        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text(stringResource(R.string.up_next).caps(), fontSize = 15.sp, color = Accent, letterSpacing = 2.sp)
            Text(versus(m, "–"), fontFamily = Condensed, fontSize = 40.sp, color = Color.White,
                maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(listOfNotNull(src?.let { it.short ?: it.name }, formatDuration(v.dur).ifEmpty { null }).joinToString(" · "),
                fontSize = 16.sp, color = Muted)
            Box(Modifier.padding(top = 18.dp).size(width = 320.dp, height = 5.dp).clip(RoundedCornerShape(3.dp))
                .background(Color.White.copy(alpha = 0.2f))) {
                Box(Modifier.fillMaxWidth((UP_NEXT_SECONDS - left).toFloat() / UP_NEXT_SECONDS).height(5.dp).background(Accent))
            }
            Text(stringResource(R.string.up_next_in, left), fontSize = 16.sp, color = Color.White)
            Text(stringResource(R.string.up_next_keys), fontSize = 14.sp, color = Muted)
        }
    }
}

private const val UP_NEXT_SECONDS = 6

@Composable
private fun Controls(match: Match, source: SourceInfo?, playing: Boolean, pos: Double, dur: Double, seeking: Boolean,
                     quality: String? = null, qFocus: Int = 0, offer: Boolean = false) {
    Column(
        Modifier
            .fillMaxWidth()
            // Above YouTube's own bottom row (logo, "More videos"), which must stay visible: the shade
            // stops at our bar and never covers it.
            .padding(bottom = 52.dp)
            // Dark enough to read the help line and the channel on a white picture (UX, 10 Dec 2026).
            // ... and fades out over its last 20 dp instead of ending on a straight edge.
            .drawBehind {
                val fade = (20.dp.toPx() / size.height).coerceIn(0f, 0.3f)
                drawRect(Brush.verticalGradient(0f to Color.Transparent, 0.4f to Color.Black.copy(alpha = 0.72f),
                    (1f - fade) to Color.Black.copy(alpha = 0.9f), 1f to Color.Transparent))
            }
            .padding(start = 48.dp, end = 48.dp, top = 60.dp, bottom = 12.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            if (playing) Row(Modifier.size(30.dp).padding(7.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                repeat(2) { Box(Modifier.size(width = 5.dp, height = 16.dp).background(Color.White)) }
            } else Icon(Icons.Filled.PlayArrow, null, tint = Color.White, modifier = Modifier.size(30.dp))
            Text(versus(match, "–"), fontFamily = Condensed, fontSize = 24.sp, color = Color.White,
                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
            source?.let { Text(it.short ?: it.name, fontSize = 15.sp, color = Muted) }
            if (quality != null) {
                // With the focus: accent and a white ring, as the focused tiles of Settings; its list open: accent alone.
                Text(quality,
                    modifier = Modifier
                        .then(if (qFocus == 1) Modifier.border(2.dp, Color.White, RoundedCornerShape(6.dp)) else Modifier)
                        .background(if (qFocus > 0) Accent else Color.White.copy(alpha = 0.15f), RoundedCornerShape(6.dp))
                        .padding(horizontal = 8.dp, vertical = 3.dp),
                    fontSize = 14.sp, fontWeight = FontWeight.SemiBold, color = if (qFocus > 0) OnAccent else Color.White)
            }
        }
        val frac = if (dur > 0) (pos / dur).coerceIn(0.0, 1.0).toFloat() else 0f
        // Thicker while seeking, so the target reads from the sofa.
        val bar = if (seeking) 9.dp else 5.dp
        Box(Modifier.fillMaxWidth().height(bar).clip(RoundedCornerShape(4.dp)).background(Color.White.copy(alpha = 0.25f))) {
            Box(Modifier.fillMaxWidth(frac).height(bar).background(Accent))
        }
        Row(Modifier.fillMaxWidth()) {
            Text("${formatDuration(pos.toInt()).ifEmpty { "0:00" }} / ${formatDuration(dur.toInt())}",
                fontSize = if (seeking) 20.sp else 14.sp, color = if (seeking) Accent else Color.White,
                fontWeight = if (seeking) FontWeight.Bold else null, modifier = Modifier.weight(1f))
            // The help follows the focus. The store edition has no definition key: that part of the line goes (« ▼ … »).
            if (offer && qFocus == 0) Text(stringResource(R.string.player_stutter), fontSize = 14.sp, color = Accent, fontWeight = FontWeight.SemiBold)
            else Text(stringResource(when {
                qFocus == 1 -> R.string.player_keys_pill
                qFocus == 2 -> R.string.player_keys_list
                playing -> R.string.player_keys
                else -> R.string.player_keys_paused
            }).let { keys ->
                if (dev.highlights.tv.STORE) keys.split(" · ").filterNot { '▲' in it || '▼' in it }.joinToString(" · ") else keys
            }, fontSize = 14.sp, color = Muted)
        }
    }
}

/** The definitions of this video, opened from the pill. [auto]: what YouTube plays when it chooses. */
@Composable
private fun QualityList(steps: List<String>, index: Int, current: Int, auto: String?, modifier: Modifier) {
    Column(modifier.width(190.dp).background(Bg.copy(alpha = 0.96f), RoundedCornerShape(10.dp)).padding(vertical = 8.dp)) {
        Text(stringResource(R.string.quality_title), fontSize = 12.sp, color = Muted,
            modifier = Modifier.padding(start = 14.dp, end = 14.dp, bottom = 4.dp))
        steps.forEachIndexed { i, q ->
            val on = i == index
            Row(Modifier.padding(horizontal = 6.dp).fillMaxWidth().height(32.dp)
                .background(if (on) Accent else Color.Transparent, RoundedCornerShape(6.dp)).padding(horizontal = 8.dp),
                verticalAlignment = Alignment.CenterVertically) {
                Text(if (q == "auto") qualityText("auto", auto) ?: "Auto" else qualityLabel(q), fontSize = 15.sp, maxLines = 1,
                    fontWeight = if (on) FontWeight.SemiBold else null, color = if (on) OnAccent else Color.White,
                    modifier = Modifier.weight(1f))
                if (i == current) Text("✓", fontSize = 15.sp, color = if (on) OnAccent else Accent)
            }
        }
        Box(Modifier.padding(top = 6.dp).fillMaxWidth().height(1.dp).background(Color.White.copy(alpha = 0.12f)))
        Text(stringResource(R.string.quality_this_video), fontSize = 12.sp, color = Muted,
            modifier = Modifier.padding(start = 14.dp, end = 14.dp, top = 6.dp))
    }
}

/**
 * Whether the picture stutters: the share of frames YouTube's video element dropped over the last
 * [window] ms of steady playback. A start, a seek or a change of definition drops frames of its own:
 * [reset] then, and the first [settle] ms after it do not count.
 */
internal class Stutter(private val window: Long = 20_000, private val settle: Long = 5_000, private val share: Double = 0.10) {
    private val samples = ArrayDeque<Triple<Long, Long, Long>>()
    private var first = -1L
    fun reset() { samples.clear(); first = -1 }
    /** A reading: uptime in ms, frames dropped and frames in all since the video began. True when it stutters. */
    fun add(now: Long, dropped: Long, total: Long): Boolean {
        if (first < 0) first = now
        if (now - first < settle) return false
        if (samples.isNotEmpty() && total < samples.last().third) samples.clear()   // another video element: its counts start again
        samples.addLast(Triple(now, dropped, total))
        while (now - samples.first().first > window) samples.removeFirst()
        val (t0, d0, n0) = samples.first()
        val frames = total - n0
        return now - t0 >= window * 3 / 4 && frames >= 200 && (dropped - d0).toDouble() / frames >= share
    }
}

/** "Auto · 720p" when YouTube chooses, else what plays ("1080p"), or the wish while loading. */
private fun qualityText(want: String, playing: String?): String? {
    val now = playing?.takeIf { it in QUALITIES && it != "auto" }?.let { qualityLabel(it) }
    return when {
        want == "auto" -> listOfNotNull("Auto", now).joinToString(" · ")
        else -> now ?: qualityLabel(want)
    }
}

internal val YOUTUBE_ORIGINS = setOf("https://www.youtube.com", "https://www.youtube-nocookie.com")

/**
 * Runs in YouTube's frame. First, the codecs this device would decode in software are said to be
 * unsupported (see VideoCodecs): YouTube streams AV1 to any browser that claims it, and a TV's CPU
 * decoding AV1 in software stutters (the test TV's MediaTek has hardware VP9, H.264, HEVC only).
 * Then it takes the definition and subtitle wishes the page above sends.
 */
internal fun frameScript(avoid: List<String>): String {
    val pattern = avoid.mapNotNull { mapOf("av1" to "av01|av1", "vp9" to "vp09|vp9")[it] }.joinToString("|")
    val codecs = if (pattern.isEmpty()) "" else """
  var no=function(t){ return /$pattern/i.test(String(t||'')); };
  [window.MediaSource, window.ManagedMediaSource].forEach(function(M){
    if(!M||!M.isTypeSupported) return;
    var f=M.isTypeSupported.bind(M);
    M.isTypeSupported=function(t){ return no(t)?false:f(t); };
  });
  var cpt=HTMLMediaElement.prototype.canPlayType;
  HTMLMediaElement.prototype.canPlayType=function(t){ return no(t)?'':cpt.call(this,t); };
  var mc=navigator.mediaCapabilities;
  if(mc&&mc.decodingInfo){
    var d=mc.decodingInfo.bind(mc);
    mc.decodingInfo=function(c){
      if(c&&c.video&&no(c.video.contentType)) return Promise.resolve({supported:false,smooth:false,powerEfficient:false});
      return d(c);
    };
  }"""
    return "(function(){" + codecs + CONTROLS
}

private val CONTROLS = """
  // Definition: the page above sends the wish; the best level up to it is fixed on the player.
  // Asked in YouTube's frame, since the iframe API's own setPlaybackQuality no longer does anything.
  var ORDER=['hd2160','hd1440','hd1080','hd720','large','medium','small','tiny'], want=null, done='';
  var cc=false, lang='', ccDone='';
  // Subtitles: off unless asked (YouTube may turn them on from its own settings); on, in the
  // viewer's language when the video has it, else in the video's own.
  function captions(mp, vid){
    if(!mp.getOption) return;
    var track=mp.getOption('captions','track')||{};
    if(!cc){
      if(track.languageCode){ if(mp.unloadModule){ mp.unloadModule('captions'); mp.unloadModule('cc'); } }
      return;
    }
    if(ccDone===vid&&track.languageCode) return;
    if(mp.loadModule) mp.loadModule('captions');
    var list=mp.getOption('captions','tracklist')||[];
    var mine=list.filter(function(x){ return x.languageCode&&x.languageCode.indexOf(lang)===0; });
    // Chinese: the Traditional track before the Simplified one
    var t=mine.filter(function(x){ return lang==='zh'&&/Hant|TW|HK/i.test(x.languageCode); })[0]||mine[0]||list[0];
    if(t){ mp.setOption('captions','track',t); ccDone=vid; }
  }
  function apply(){
    var mp=document.getElementById('movie_player');
    if(!want||!mp||!mp.getAvailableQualityLevels) return;
    captions(mp, mp.getVideoData?mp.getVideoData().video_id:'');
    var av=(mp.getAvailableQualityLevels()||[]).filter(function(q){ return ORDER.indexOf(q)>=0; });
    if(!av.length) return;
    var key=want+'|'+av.join(',')+'|'+(mp.getVideoData?mp.getVideoData().video_id:'');
    if(key!==done){
      done=key;
      if(want==='auto'){ if(mp.setPlaybackQualityRange) mp.setPlaybackQualityRange('auto','auto'); }
      else {
        var cap=ORDER.indexOf(want), q=av.filter(function(x){ return ORDER.indexOf(x)>=cap; })[0]||av[av.length-1];
        if(mp.setPlaybackQualityRange) mp.setPlaybackQualityRange(q,q);
        if(mp.setPlaybackQuality) mp.setPlaybackQuality(q);
      }
    }
    // Frames dropped by the video element (the page above judges whether it stutters), and what plays.
    var v=document.querySelector('video'), g=v&&v.getVideoPlaybackQuality?v.getVideoPlaybackQuality():null, info='';
    try{ var n=mp.getStatsForNerds?mp.getStatsForNerds():null; if(n) info=String(n.codecs||'')+' '+String(n.resolution||''); }catch(e){}
    parent.postMessage({ralentiQ:mp.getPlaybackQuality(), ralentiQs:av, ralentiDrop:g?g.droppedVideoFrames:-1,
      ralentiFrames:g?g.totalVideoFrames:-1, ralentiInfo:info.slice(0,120)}, '*');
  }
  window.addEventListener('message', function(e){
    var m=e.data;
    if(m&&typeof m.ralentiWant==='string'){
      if(m.ralentiWant!==want) done='';
      if(!!m.ralentiCC!==cc) ccDone='';
      want=m.ralentiWant; cc=!!m.ralentiCC; lang=String(m.ralentiLang||'');
      apply();
    }
  });
  setInterval(apply, 1500);
})();"""

/** controls=0: our own controls. rel=0: suggestions from the same channel only. */
/** [touch]: YouTube's own controls, for a phone; the TV draws its own and drives the player by remote. */
internal fun playerHtml(id: String, quality: String, subtitles: Boolean, lang: String, touch: Boolean = false) = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<style>html,body{margin:0;background:#000;height:100%;overflow:hidden}#p{width:100vw;height:100vh}</style>
</head><body><div id="p"></div>
<script src="https://www.youtube.com/iframe_api"></script>
<script>
var p;
function onYouTubeIframeAPIReady(){ make(0, $subtitles); }
// [cc]: the store edition's subtitles, by the iframe's official parameters in the viewer's language; changing
// them builds the player again where it was (setCC below), since nothing else may reach into YouTube's frame.
function make(start, cc){
  if(!document.getElementById('p')){ var d=document.createElement('div'); d.id='p'; document.body.appendChild(d); }
  var vars={autoplay:1,controls:${if (touch) 1 else 0},disablekb:1,fs:0,rel:0,iv_load_policy:3,playsinline:1};
  // Chinese here is Traditional (zh-Hant): without it YouTube's own labels come in Simplified (UX on the Fire TV
  // Stick, 21 Dec 2026: « 更多视频 »). hl is the iframe's official parameter for the player's interface language.
  if('$lang'==='zh') vars.hl='zh-TW';
  if(${dev.highlights.tv.STORE}){ vars.hl=vars.hl||'$lang'; vars.cc_lang_pref='$lang'==='zh'?'zh-Hant':'$lang'; if(cc) vars.cc_load_policy=1; if(start>0) vars.start=Math.floor(start); }
  p=new YT.Player('p',{videoId:'$id',
    playerVars:vars,
    events:{
      onReady:function(e){ Ralenti.ready(); e.target.playVideo(); },
      onStateChange:function(e){ Ralenti.state(e.data); },
      onError:function(e){ Ralenti.error(e.data); }
    }});
}
setInterval(function(){ if(p&&p.getCurrentTime) Ralenti.time(p.getCurrentTime()||0,p.getDuration()||0); },500);
var wantQ='$quality', wantCC=$subtitles;
function tell(){ var f=document.querySelector('iframe'); if(f) f.contentWindow.postMessage({ralentiWant:wantQ, ralentiCC:wantCC, ralentiLang:'$lang'},'*'); }
function setQ(q){ wantQ=q; tell(); }
function setCC(on){
  wantCC=on;
  if(${dev.highlights.tv.STORE}){ var t=(p&&p.getCurrentTime)?p.getCurrentTime():0; if(p&&p.destroy) p.destroy(); make(t,on); }
  else tell();
}
// The player's frame may load after onReady: keep telling it until it answers (not in the store edition,
// where nothing in YouTube's frame listens).
var told=${dev.highlights.tv.STORE}?0:setInterval(tell,1000);
window.addEventListener('message', function(e){
  var d=e.data; if(!d||typeof d.ralentiQ!=='string') return;
  clearInterval(told); Ralenti.quality(d.ralentiQ, (d.ralentiQs||[]).join(','));
  if(d.ralentiFrames>=0) Ralenti.frames(d.ralentiDrop|0, d.ralentiFrames|0, String(d.ralentiInfo||''));
});
</script></body></html>"""
