package dev.highlights.tv.ui

import android.annotation.SuppressLint
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.KeyEvent
import android.view.ViewGroup
import android.webkit.JavascriptInterface
import android.webkit.WebView
import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.background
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
                    2 -> playing = false
                    // The end: the next highlight after a countdown, or back to the list.
                    0 -> { done = true; if (hasNext) { ended = true; js("p.stopVideo()") } else closeCb() }
                }
            }
            @JavascriptInterface fun time(p: Double, d: Double) = main.post { pos = p; if (d > 0) dur = d }
            @JavascriptInterface fun error(code: Int) = main.post { fail() }
        }, "Ralenti")
        // The id goes into the page's JavaScript: never anything but a plain YouTube id (the feed
        // is already filtered; this is the last line of defence).
        if (!isVideoId(video.id)) { main.post { fail() }; return@DisposableEffect onDispose { web.destroy() } }
        // YouTube asks embedders to identify themselves with a Referer: the page gets an https origin.
        web.loadDataWithBaseURL("https://ralenti.app/", playerHtml(video.id), "text/html", "utf-8", null)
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
        delay(1_500)                   // the player catches up: keep showing the target meanwhile
        if (scrub == t) scrub = null
    }

    BackHandler { done = true; onClose() }

    val focus = remember { FocusRequester() }
    LaunchedEffect(Unit) { focus.requestFocus() }

    // Controls show on any key, then hide 3 s later while playing.
    var showControls by remember { mutableStateOf(true) }
    LaunchedEffect(lastKey, playing) {
        showControls = true
        if (playing) { delay(3_000); showControls = false }
    }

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
                when (code) {
                    KeyEvent.KEYCODE_DPAD_CENTER, KeyEvent.KEYCODE_ENTER, KeyEvent.KEYCODE_NUMPAD_ENTER,
                    KeyEvent.KEYCODE_SPACE, KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE -> {
                        // A remote that repeats OK must not pause and resume at once.
                        if (lastKey - lastToggle > 400) {
                            lastToggle = lastKey
                            js(if (playing) "p.pauseVideo()" else "p.playVideo()")
                        }
                        true
                    }
                    KeyEvent.KEYCODE_MEDIA_PLAY -> { js("p.playVideo()"); true }
                    KeyEvent.KEYCODE_MEDIA_PAUSE -> { js("p.pauseVideo()"); true }
                    KeyEvent.KEYCODE_DPAD_LEFT, KeyEvent.KEYCODE_MEDIA_REWIND -> { nudge(-1, e.nativeKeyEvent.repeatCount > 0); true }
                    KeyEvent.KEYCODE_DPAD_RIGHT, KeyEvent.KEYCODE_MEDIA_FAST_FORWARD -> { nudge(1, e.nativeKeyEvent.repeatCount > 0); true }
                    KeyEvent.KEYCODE_DPAD_UP, KeyEvent.KEYCODE_DPAD_DOWN -> true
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
                    Text("${match.home} – ${match.away}", fontFamily = Condensed, fontSize = 26.sp, color = Color.White)
                    Text(stringResource(R.string.player_loading), fontSize = 14.sp, color = Muted)
                }
            }
        }

        // Covers YouTube's end screen (suggestions, sometimes spoilers) with what comes next.
        if (ended && next != null) UpNext(next, onGo = { nextCb() })

        AnimatedVisibility(!ended && started && (showControls || !playing), enter = fadeIn(), exit = fadeOut(),
            modifier = Modifier.align(Alignment.BottomCenter)) {
            Controls(match, source, playing, scrub ?: pos, dur, seeking = scrub != null)
        }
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
            Text(stringResource(R.string.up_next).uppercase(), fontSize = 15.sp, color = Accent, letterSpacing = 2.sp)
            Text("${m.home} – ${m.away}", fontFamily = Condensed, fontSize = 40.sp, color = Color.White,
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
private fun Controls(match: Match, source: SourceInfo?, playing: Boolean, pos: Double, dur: Double, seeking: Boolean) {
    Column(
        Modifier
            .fillMaxWidth()
            .background(Brush.verticalGradient(listOf(Color.Transparent, Color.Black.copy(alpha = 0.85f))))
            // Above YouTube's own bottom row (logo, "More videos"), which must stay visible.
            .padding(start = 48.dp, end = 48.dp, top = 60.dp, bottom = 64.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            if (playing) Row(Modifier.size(30.dp).padding(7.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                repeat(2) { Box(Modifier.size(width = 5.dp, height = 16.dp).background(Color.White)) }
            } else Icon(Icons.Filled.PlayArrow, null, tint = Color.White, modifier = Modifier.size(30.dp))
            Text("${match.home} – ${match.away}", fontFamily = Condensed, fontSize = 24.sp, color = Color.White,
                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
            source?.let { Text(it.short ?: it.name, fontSize = 15.sp, color = Muted) }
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
            Text(stringResource(R.string.player_keys), fontSize = 14.sp, color = Muted)
        }
    }
}

/** controls=0: our own controls. rel=0: suggestions from the same channel only. */
private fun playerHtml(id: String) = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<style>html,body{margin:0;background:#000;height:100%;overflow:hidden}#p{width:100vw;height:100vh}</style>
</head><body><div id="p"></div>
<script src="https://www.youtube.com/iframe_api"></script>
<script>
var p;
function onYouTubeIframeAPIReady(){
  p=new YT.Player('p',{videoId:'$id',
    playerVars:{autoplay:1,controls:0,disablekb:1,fs:0,rel:0,iv_load_policy:3,playsinline:1},
    events:{
      onReady:function(e){ Ralenti.ready(); e.target.playVideo(); },
      onStateChange:function(e){ Ralenti.state(e.data); },
      onError:function(e){ Ralenti.error(e.data); }
    }});
  setInterval(function(){ if(p&&p.getCurrentTime) Ralenti.time(p.getCurrentTime()||0,p.getDuration()||0); },500);
}
</script></body></html>"""
