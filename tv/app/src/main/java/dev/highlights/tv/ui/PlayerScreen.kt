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
import androidx.compose.ui.unit.Dp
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
    /** [slow]: nothing came in time (a slow device, a slow line), not a refusal by YouTube. */
    onFailed: (slow: Boolean) -> Unit,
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
    /**
     * What this TV learnt from a picture that stuttered at 50 or 60 frames a second (Prefs.smooth; the user,
     * 24 Dec 2026: « Q2) A »): 0 nothing; 1 it asks YouTube for H.264 and plays such a video in 720p at most
     * (2: the same, after one stutter in 720p); 3 in 480p at most. When the stutter is measured, this video drops to 480p where it is, without loading
     * again (UX, 23 Dec 2026), the bar says so, and [onSmooth] is given the level to keep for the next ones.
     */
    smooth: Int = 0,
    onSmooth: (Int) -> Unit = {},
    /** Subtitles (Prefs.subtitles), in [language] when the video has it; the remote's CC key toggles them. */
    subtitles: Boolean = false,
    language: String = "en",
    onSubtitles: (Boolean) -> Unit = {},
    /**
     * The bar's second line (the user, 22 Dec 2026). [versions]: this game's versions that play here, this one
     * included, each with its channel and its language's name; [onVersion] plays another one from its start.
     * [slowOther]: the version the bar offers when no picture has come after [SLOW_MS].
     */
    versions: List<Version> = emptyList(),
    onVersion: (Video) -> Unit = {},
    slowOther: Video? = null,
    /** No other version to offer when this one is slow to come: the bar offers the YouTube app for this video ([onSlowYoutube]). */
    slowYoutube: Boolean = false,
    /** A pause before the page loads. On the Fire TV Stick a player opened at the very moment the refused one closes
     *  never became ready, while one opened a little later did (forge, 23 Dec 2026; the cause is not proven). */
    holdMs: Long = 0,
    onSlowYoutube: () -> Unit = {},
    /** The end of the video: the games of the same day and the week's most watched, in the followed leagues. */
    sameDay: List<EndCard> = emptyList(),
    mostWatched: List<EndCard> = emptyList(),
    onPick: (Match, Video) -> Unit = { _, _ -> },
    leagueName: (String) -> String = { "" },
) {
    val failed by rememberUpdatedState(onFailed)
    val playingCb by rememberUpdatedState(onPlaying)
    val closeCb by rememberUpdatedState(onClose)
    val nextCb by rememberUpdatedState(onNext)
    val pickCb by rememberUpdatedState(onPick)
    val versionCb by rememberUpdatedState(onVersion)

    var ready by remember { mutableStateOf(false) }
    var alive by remember { mutableStateOf(false) }       // our page loaded in the WebView (not yet YouTube's player)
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
    // The remote's focus: 0 the video (the timeline), 1 the pills of the second line (Down), 2 a pill's list (OK).
    var qFocus by remember { mutableIntStateOf(0) }
    var qIndex by remember { mutableIntStateOf(0) }
    var pillAt by remember { mutableIntStateOf(0) }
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
    val smoothCb by rememberUpdatedState(onSmooth)
    var manualQ by remember { mutableStateOf(false) }   // the viewer chose a definition for this video: it is theirs
    var netted by remember { mutableStateOf(false) }    // this video already dropped to the net
    var note by remember { mutableStateOf<String?>(null) }  // « … passée en 480p » in the bar, for a while
    var wantCC by remember { mutableStateOf(subtitles) }
    // Subtitles: the tracks YouTube gives for this video and the one showing (read in its frame; none in the store
    // edition, whose list is then Off and On). Speed: the rates YouTube gives; each video starts at 1×.
    var ccTracks by remember { mutableStateOf(emptyList<CcTrack>()) }
    var ccNow by remember { mutableStateOf("") }
    var rates by remember { mutableStateOf(listOf(1.0)) }
    var rate by remember { mutableStateOf(1.0) }
    // No picture after SLOW_MS: the bar offers another version, and the loading goes on.
    var slow by remember { mutableStateOf(false) }
    // The end: which card has the focus, and whether the countdown still runs (any key stops it).
    var endRow by remember { mutableIntStateOf(0) }
    var endCol by remember { mutableIntStateOf(0) }
    var counting by remember { mutableStateOf(true) }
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
                WebViewCompat.addDocumentStartJavaScript(this, frameScript(codecsForFrame(h264 = smooth >= 1)), YOUTUBE_ORIGINS)
            }
        }
    }
    fun js(code: String) = web.evaluateJavascript(code, null)
    fun fail(slow: Boolean = false) {
        if (!done) { done = true; failed(slow) }
    }

    DisposableEffect(Unit) {
        var retry: Runnable? = null
        web.addJavascriptInterface(object {
            /** The page's steps on the way to a ready player, for the log: "page", "api loaded", "api error",
             *  "api ready", "frame made", "frame loaded". YouTube's script that does not come is tried again at once. */
            @JavascriptInterface fun step(what: String) = main.post {
                if (what == "page") alive = true
                if (android.util.Log.isLoggable("RalentiPlayer", android.util.Log.DEBUG))
                    android.util.Log.d("RalentiPlayer", "step ${what.take(20)} for ${video.id}")
                if (what == "api error" && !done) retry?.let { main.removeCallbacks(it); main.post(it) }
            }
            @JavascriptInterface fun ready() = main.post {
                ready = true
                if (android.util.Log.isLoggable("RalentiPlayer", android.util.Log.DEBUG))
                    android.util.Log.d("RalentiPlayer", "player ready for ${video.id}")
                // A measuring switch (adb, « setprop log.tag.RalentiRefuse DEBUG »): the first player of a game gives up
                // as if YouTube had refused it, to try the replacement when no channel refuses that day (forge, 24 Dec 2026).
                if (holdMs == 0L && android.util.Log.isLoggable("RalentiRefuse", android.util.Log.DEBUG)) {
                    android.util.Log.d("RalentiPlayer", "refusal played for ${video.id} (RalentiRefuse)")
                    fail()
                }
            }
            @JavascriptInterface fun state(s: Int) = main.post {
                if (done) return@post
                when (s) {
                    1 -> { playing = true; if (!started) { started = true; playingCb() } }
                    2 -> { playing = false; stutter.reset() }
                    // The end: the next highlight after a countdown, or back to the list.
                    0 -> { done = true; ended = true; EndSeen.ids += match.id; js("p.stopVideo()") }  // nothing to offer: « C'est tout pour aujourd'hui »
                }
            }
            @JavascriptInterface fun rates(list: String) = main.post {
                rates = list.split(",").mapNotNull { it.toDoubleOrNull() }.filter { it > 0 }.distinct().sorted().ifEmpty { listOf(1.0) }
            }
            /** From YouTube's frame: the subtitle tracks ("code|kind<TAB>name" a line) and the one showing ("" for none). */
            @JavascriptInterface fun tracks(list: String, now: String) = main.post {
                ccTracks = list.split("\n").mapNotNull { l ->
                    val (id, name) = l.split("\t").let { if (it.size == 2) it else return@mapNotNull null }
                    if (!Regex("[A-Za-z0-9_-]{1,20}\\|[a-z]{0,10}").matches(id)) return@mapNotNull null
                    val auto = id.endsWith("|asr")
                    CcTrack(id, (if (auto) name.replace(Regex("\\s*[(（][^()（）]*[)）]\\s*$"), "") else name).take(60), auto)
                }
                ccNow = now
            }
            @JavascriptInterface fun time(p: Double, d: Double) = main.post { pos = p; if (d > 0) dur = d }
            @JavascriptInterface fun error(code: Int) = main.post {
                // YouTube's own code (150: the owner refuses other sites; 100: gone), to tell a refusal from a slow start
                if (android.util.Log.isLoggable("RalentiPlayer", android.util.Log.DEBUG))
                    android.util.Log.d("RalentiPlayer", "player error $code on ${video.id}")
                fail()
            }
            /** From YouTube's frame: the definition playing and the ones this video has (best first). */
            @JavascriptInterface fun quality(current: String, available: String) = main.post {
                playingQ = current
                availableQ = available.split(",").filter { it in QUALITIES && it != "auto" }
            }
            /** From YouTube's frame: frames dropped and frames in all since the video began, and what plays ("vp09… 1920x1080@50"). */
            @JavascriptInterface fun frames(dropped: Int, total: Int, info: String) = main.post {
                if (done || !playing || scrub != null) { stutter.reset(); return@post }
                val log = android.util.Log.isLoggable("RalentiPlayer", android.util.Log.DEBUG)
                val fps = fpsOf(info)
                val now = if (wantQ == "auto") playingQ ?: "auto" else wantQ
                // A TV that stuttered before: its 50 and 60 frames-a-second videos start lower.
                val cap = smoothCap(smooth, fps)
                if (!manualQ && cap != null && above(now, cap)) {
                    if (log) android.util.Log.d("RalentiPlayer", "smooth level $smooth: $now -> $cap at $fps fps ($info)")
                    wantQ = cap; js("setQ('$cap')"); stutter.reset()
                    return@post
                }
                val bad = stutter.add(SystemClock.uptimeMillis(), dropped.toLong(), total.toLong())
                if (log) android.util.Log.d("RalentiPlayer", "frames dropped=$dropped total=$total stutter=$bad $info")
                if (bad && !manualQ && !netted && fps >= 50 && above(now, SMOOTH_NET)) {
                    // The net: 480p, which YouTube serves at 25 or 30 frames a second, for this video.
                    val level = nextSmooth(smooth, VideoCodecs.AVC in VideoCodecs.hardware)
                    if (log) android.util.Log.d("RalentiPlayer", "stutter at $fps fps in $now: net $SMOOTH_NET, level $smooth -> $level")
                    netted = true; wantQ = SMOOTH_NET; js("setQ('$SMOOTH_NET')"); stutter.reset()
                    note = qualityLabel(SMOOTH_NET); smoothCb(level)
                } else if (bad && !offered && stutterOk) { offered = true; offer = true; stutterCb(false) }
            }
        }, "Ralenti")
        // The id goes into the page's JavaScript: never anything but a plain YouTube id (the feed
        // is already filtered; this is the last line of defence).
        if (!isVideoId(video.id)) { main.post { fail() }; return@DisposableEffect onDispose { web.destroy() } }
        // YouTube asks embedders to identify themselves with a Referer: the page gets an https origin.
        val load = Runnable {
            if (android.util.Log.isLoggable("RalentiPlayer", android.util.Log.DEBUG))
                android.util.Log.d("RalentiPlayer", "page loads for ${video.id} (held $holdMs ms, ${SystemClock.uptimeMillis() - lastClosed} ms after the last player closed)")
            web.loadDataWithBaseURL("https://ralenti.app/", playerHtml(video.id, quality.takeIf { it in QUALITIES } ?: "hd1080", subtitles,
                language.takeIf { Regex("[a-z]{2}").matches(it) } ?: "en",
                mute = android.util.Log.isLoggable("RalentiMute", android.util.Log.DEBUG),
                cap = smoothCap(smooth, 50).orEmpty()), "text/html", "utf-8", null)
        }
        // A player that never becomes ready: about one start in five on the Philips, opened right after another
        // player closed (forge, 24 Dec 2026: 5 in 20; our page is there within 0.13 s every time, YouTube's player
        // is not, and waiting 30 s does not bring it, while the next start works; waiting 2 s before loading did
        // not help). Ready players take 1.3 to 1.7 s there, 2.1 to 2.6 s on the Fire TV Stick: when none is ready
        // after RELOAD_MS, the page is loaded again, twice at most.
        var tries = 0
        val again = object : Runnable {
            override fun run() {
                if (ready || done || tries >= 2) return
                tries++
                android.util.Log.d("RalentiPlayer", "no player after ${RELOAD_MS * tries} ms for ${video.id} (page there: $alive): loaded again ($tries)")
                load.run()
                main.postDelayed(this, RELOAD_MS)
            }
        }
        retry = again
        val first = Runnable { load.run(); main.postDelayed(again, RELOAD_MS) }
        if (holdMs > 0) main.postDelayed(first, holdMs) else first.run()
        onDispose {
            lastClosed = SystemClock.uptimeMillis()
            main.removeCallbacks(first)
            main.removeCallbacks(again)
            done = true
            web.removeJavascriptInterface("Ralenti")
            web.loadUrl("about:blank")
            web.destroy()
        }
    }

    // Nothing after 10 s, or no picture after 25 s: the YouTube app will do better.
    LaunchedEffect(Unit) {
        // 20 s for the frame to be ready: the Fire TV Stick, opening a second player after a refusal, was not ready
        // in 10 (forge, 23 Dec 2026: three tries out of three ended in YouTube). « Ça prend du temps » shows from 6 s.
        // While the bar offers a way out (« Ça tarde. ▲ … », from 6 s), the person chooses to wait or to leave: the
        // app does not leave Ralenti by itself (UX, 23 Dec 2026). With nothing to offer, it gives up as before.
        delay(20_000)
        if (!ready && android.util.Log.isLoggable("RalentiPlayer", android.util.Log.DEBUG))
            android.util.Log.d("RalentiPlayer", "not ready after 20 s on ${video.id} (offer shown: $slow)")
        if (!ready && !slow) fail(slow = true)
        delay(15_000)
        if (!started && android.util.Log.isLoggable("RalentiPlayer", android.util.Log.DEBUG))
            android.util.Log.d("RalentiPlayer", "not started after 35 s on ${video.id} (offer shown: $slow)")
        if (!started && !slow) fail(slow = true)
    }
    // Counted again from the moment the player is ready: on the Fire TV Stick the picture comes 7 to 7.5 s after OK
    // on an ordinary start, and the line showed for half a second at every start (forge, 24 Dec 2026).
    LaunchedEffect(ready) { delay(SLOW_MS); if (!started && !done && (slowOther != null || slowYoutube)) slow = true }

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
        when (if (ended) 0 else qFocus) {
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

    // The second line: language (another video of the game), subtitles, definition (not in the store edition, where
    // nothing may reach into YouTube's frame), speed.
    val pills = remember { listOfNotNull(PILL_LANG, PILL_CC, PILL_Q.takeIf { !dev.highlights.tv.STORE }, PILL_SPEED) }
    val offText = stringResource(R.string.player_cc_off)
    val onText = stringResource(R.string.player_cc_on)
    val autoText = stringResource(R.string.player_cc_auto)
    // The app's language first, as YouTube names them.
    val ccSorted = remember(ccTracks, language) { ccTracks.sortedByDescending { it.id.startsWith(language) } }
    fun choices(pill: Int): List<Choice> = when (pill) {
        PILL_LANG -> versions.map { Choice(listOfNotNull(it.language, it.source?.let { s -> s.short ?: s.name }).joinToString(" · "),
            formatDuration(it.video.dur).ifEmpty { null }) }
        PILL_CC -> listOf(Choice(offText)) + (ccSorted.map { Choice(it.name, autoText.takeIf { _ -> it.auto }) }.ifEmpty { listOf(Choice(onText)) })
        PILL_Q -> steps.map { Choice(if (it == "auto") qualityText("auto", playingQ.takeIf { wantQ == "auto" }) ?: "Auto" else qualityLabel(it)) }
        else -> rates.map { Choice(rateLabel(it)) }
    }
    fun current(pill: Int): Int = when (pill) {
        PILL_LANG -> versions.indexOfFirst { it.video.id == video.id }
        PILL_CC -> when { !wantCC -> 0; ccSorted.isEmpty() -> 1; else -> ccSorted.indexOfFirst { it.id == ccNow } + 1 }
        PILL_Q -> currentStep()
        else -> rates.indexOf(rate)
    }
    fun value(pill: Int): String = when (pill) {
        PILL_LANG -> versions.firstOrNull { it.video.id == video.id }?.language ?: video.lang.uppercase()
        PILL_CC -> if (!wantCC) offText else ccSorted.firstOrNull { it.id == ccNow }?.name ?: onText
        PILL_Q -> qualityText(wantQ, playingQ) ?: "Auto"
        else -> rateLabel(rate)
    }
    fun choose(pill: Int, i: Int) {
        when (pill) {
            PILL_LANG -> versions.getOrNull(i)?.takeIf { it.video.id != video.id }?.let { done = true; versionCb(it.video) }
            // For this video only: Settings keeps its own yes or no (the remote's CC key changes that one).
            PILL_CC -> when {
                i == 0 -> { wantCC = false; js("setCC(false)") }
                ccSorted.isEmpty() -> { wantCC = true; js("setCC(true)") }
                else -> ccSorted.getOrNull(i - 1)?.let { wantCC = true; ccNow = it.id; js("setTrack('${it.id}')") }
            }
            PILL_Q -> steps.getOrNull(i)?.takeIf { it != wantQ }?.let { manualQ = true; wantQ = it; js("capQ='';setQ('$it')"); stutter.reset() }
            else -> rates.getOrNull(i)?.let { rate = it; js("setRate($it)"); stutter.reset() }
        }
    }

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
    LaunchedEffect(note) { if (note != null) { delay(10_000); note = null } }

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
                if (ended) {
                    // The end's two rows: the arrows move between the cards, OK plays one, Back returns to the game.
                    // The first key stops the countdown of the first card.
                    val rows = endRows(sameDay, mostWatched)
                    counting = false
                    return@onPreviewKeyEvent when (code) {
                        KeyEvent.KEYCODE_DPAD_CENTER, KeyEvent.KEYCODE_ENTER, KeyEvent.KEYCODE_NUMPAD_ENTER,
                        KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE, KeyEvent.KEYCODE_MEDIA_PLAY -> {
                            // The OK that just paused the last seconds may repeat: not a "play now" yet.
                            if (lastKey - lastToggle > 400) {
                                lastToggle = lastKey
                                // Nothing to offer: OK is « ↻ Revoir » (UX, 22 Dec 2026).
                                if (rows.isEmpty()) { ended = false; done = false; counting = true; js("p.seekTo(0,true);p.playVideo()") }
                                else rows.getOrNull(endRow)?.cards?.getOrNull(endCol)?.let { onPick(it.match, it.video) }
                            }
                            true
                        }
                        KeyEvent.KEYCODE_DPAD_LEFT -> { endCol = (endCol - 1).coerceAtLeast(0); true }
                        KeyEvent.KEYCODE_DPAD_RIGHT -> { endCol = (endCol + 1).coerceAtMost((rows.getOrNull(endRow)?.cards?.lastIndex ?: 0).coerceAtLeast(0)); true }
                        KeyEvent.KEYCODE_DPAD_UP, KeyEvent.KEYCODE_DPAD_DOWN -> {
                            endRow = (endRow + if (code == KeyEvent.KEYCODE_DPAD_UP) -1 else 1).coerceIn(0, (rows.lastIndex).coerceAtLeast(0))
                            endCol = endCol.coerceAtMost((rows.getOrNull(endRow)?.cards?.lastIndex ?: 0).coerceAtLeast(0))
                            true
                        }
                        KeyEvent.KEYCODE_BACK -> false
                        else -> true
                    }
                }
                val ok = code == KeyEvent.KEYCODE_DPAD_CENTER || code == KeyEvent.KEYCODE_ENTER || code == KeyEvent.KEYCODE_NUMPAD_ENTER
                // A pill's list: Up and Down choose, OK applies, Back closes (BackHandler).
                val pill = pills.getOrElse(pillAt) { PILL_LANG }
                if (qFocus == 2) return@onPreviewKeyEvent when {
                    code == KeyEvent.KEYCODE_DPAD_UP -> { qIndex = (qIndex - 1).coerceAtLeast(0); true }
                    code == KeyEvent.KEYCODE_DPAD_DOWN -> { qIndex = (qIndex + 1).coerceAtMost(choices(pill).lastIndex); true }
                    ok -> {
                        if (lastKey - lastToggle > 400) {
                            lastToggle = lastKey
                            choose(pill, qIndex)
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
                            // While the video is slow to come, OK does one thing only: this video in YouTube, where the
                            // bar says so (UX, 23 Dec 2026); no pause, no reload.
                            if (ok && !started && slow && slowOther != null && slowYoutube) { done = true; onSlowYoutube() }
                            // On the pill, OK opens the list; on the video it pauses.
                            else if (ok && qFocus == 1) { if (choices(pill).size > 1) { qIndex = current(pill).coerceAtLeast(0); qFocus = 2 } }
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
                    // On the pills, Left and Right go from one to the next; the remote's own rewind and forward keys
                    // always seek.
                    KeyEvent.KEYCODE_DPAD_LEFT -> { if (qFocus == 1) pillAt = (pillAt - 1).coerceAtLeast(0) else nudge(-1, e.nativeKeyEvent.repeatCount > 0); true }
                    KeyEvent.KEYCODE_DPAD_RIGHT -> { if (qFocus == 1) pillAt = (pillAt + 1).coerceAtMost(pills.lastIndex) else nudge(1, e.nativeKeyEvent.repeatCount > 0); true }
                    KeyEvent.KEYCODE_MEDIA_REWIND -> { qFocus = 0; nudge(-1, e.nativeKeyEvent.repeatCount > 0); true }
                    KeyEvent.KEYCODE_MEDIA_FAST_FORWARD -> { qFocus = 0; nudge(1, e.nativeKeyEvent.repeatCount > 0); true }
                    // Down lights the second line, and changes nothing by itself (the user, 21 Dec 2026: Up and
                    // Down used to change the definition, and a stray press froze the video while it reloaded).
                    KeyEvent.KEYCODE_DPAD_DOWN -> { if (started && e.nativeKeyEvent.repeatCount == 0) qFocus = 1; true }
                    // Up: back to the timeline; or, while the bar offers it, another version (the video is slow to
                    // come) or the YouTube app (the picture stutters).
                    KeyEvent.KEYCODE_DPAD_UP -> {
                        if (qFocus == 1) qFocus = 0
                        else if (e.nativeKeyEvent.repeatCount > 0) Unit
                        else if (slow && !started && slowOther != null) { done = true; versionCb(slowOther) }
                        else if (slow && !started && slowYoutube) { done = true; onSlowYoutube() }
                        else if (offer) { offer = false; done = true; stutterCb(true) }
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
                // The loading goes on; Up plays the other version.
                val other = versions.firstOrNull { it.video.id == slowOther?.id }
                if (slow && other != null) Text(stringResource(R.string.player_slow,
                        listOfNotNull(other.source?.let { it.short ?: it.name }, other.language).joinToString(" · "))
                        + (if (slowYoutube) " · " + stringResource(R.string.player_slow_ok) else ""),
                    fontSize = 18.sp, color = Accent, fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 76.dp))
                else if (slow && slowOther == null && slowYoutube) Text(stringResource(R.string.player_slow_youtube),
                    fontSize = 18.sp, color = Accent, fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 76.dp))
            }
        }

        // Covers YouTube's end screen (suggestions, sometimes spoilers) with what comes next.
        // The countdown belongs to the first game of the same day; « À ne pas rater » never starts by itself.
        if (ended) endRows(sameDay, mostWatched).let { rows ->
            EndScreen(match, rows, endRow, endCol, countdown = counting && rows.firstOrNull()?.sameDay == true,
                onGo = { rows.firstOrNull()?.cards?.firstOrNull()?.let { pickCb(it.match, it.video) } })
        }

        // Paused: no ▶ of ours in the middle, YouTube shows its own (the user, 10 Dec 2026); ours is in the bar.

        AnimatedVisibility(!ended && started && (showControls || !playing || qFocus > 0 || offer || note != null), enter = fadeIn(), exit = fadeOut(),
            modifier = Modifier.align(Alignment.BottomCenter)) {
            Controls(match, source, playing, scrub ?: pos, dur, seeking = scrub != null,
                pills = pills.map { pillTitle(it) to value(it) }, pillAt = pillAt, qFocus = qFocus, offer = offer, note = note,
                versionsList = pills.getOrNull(pillAt) == PILL_LANG)
        }
        // Above the pills, inside our bar's shade: never over YouTube's own row at the bottom.
        if (!ended && started && qFocus == 2) {
            val pill = pills.getOrElse(pillAt) { PILL_LANG }
            ChoiceList(
                title = when (pill) {
                    PILL_LANG -> stringResource(R.string.player_versions_title)
                    PILL_CC -> stringResource(R.string.subtitles_title) + " · " + stringResource(R.string.player_cc_source)
                    else -> pillTitle(pill)
                },
                choices = choices(pill), index = qIndex, current = current(pill),
                foot = if (pill == PILL_LANG) null else stringResource(R.string.quality_this_video),
                wide = pill == PILL_LANG || pill == PILL_CC,
                modifier = Modifier.align(Alignment.BottomStart).padding(start = 48.dp, bottom = 218.dp))
        }
    }
}

/** A version of the game in the bar's list: the video, its channel, its language as the feed names it. */
data class Version(val video: Video, val source: SourceInfo?, val language: String)

/** A card of the end's rows: the game, the version that would play, the league's name. */
data class EndCard(val match: Match, val video: Video, val league: String)

internal data class CcTrack(val id: String, val name: String, val auto: Boolean)
internal data class Choice(val label: String, val detail: String? = null)

internal const val PILL_LANG = 0
internal const val PILL_CC = 1
internal const val PILL_Q = 2
internal const val PILL_SPEED = 3

/**
 * No picture after this long: the bar offers another version (UX's mock-up, 22 Dec 2026). Provisional: to be set just
 * above a normal start once measured cold and warm on the Philips and the Fire TV Stick.
 */
internal const val SLOW_MS = 6_000L

/** "1×", "1.25×" ("1,25×" where the language writes a comma), in Latin digits. */
internal fun rateLabel(r: Double): String {
    val sep = java.text.DecimalFormatSymbols.getInstance().decimalSeparator.takeIf { it == ',' } ?: '.'
    return java.math.BigDecimal.valueOf(r).stripTrailingZeros().toPlainString().replace('.', sep) + "×"
}

@Composable
internal fun pillTitle(pill: Int): String = stringResource(when (pill) {
    PILL_LANG -> R.string.lang_t
    PILL_CC -> R.string.subtitles_title
    PILL_Q -> R.string.quality_title
    else -> R.string.player_speed
})

internal data class EndRow(val sameDay: Boolean, val cards: List<EndCard>)

/**
 * The end's rows (scope's 2026-12-22-video-suivante.md): the games of the same day, then « À ne pas rater », the
 * week's games in the order of the feed's note; no game twice, an empty row is left out.
 */
internal fun endRows(sameDay: List<EndCard>, notToMiss: List<EndCard>): List<EndRow> {
    val first = sameDay.take(END_CARDS)
    // Two games of one league at most among the four (UX, 23 Dec 2026: the NBA, which plays every night, took five
    // of the first six), then the next of another league; a viewer of one league alone still gets four.
    val rest = notToMiss.filter { c -> first.none { it.match.id == c.match.id } }
    val perLeague = mutableMapOf<String, Int>()
    // Not Map.merge: it asks for Android 7, and the app runs from Android 6 (forge's lint, 23 Dec 2026)
    val mixed = rest.filter { c ->
        val n = (perLeague[c.match.league] ?: 0) + 1
        perLeague[c.match.league] = n
        n <= END_PER_LEAGUE
    }
    val second = (mixed + rest.filter { it !in mixed }).take(END_CARDS)
    return listOf(EndRow(true, first), EndRow(false, second)).filter { it.cards.isNotEmpty() }
}

private const val END_CARDS = 4
private const val END_PER_LEAGUE = 2

/**
 * Covers YouTube's end screen (suggestions, sometimes spoilers) with ours: the games of the same day, the first one
 * with the countdown of "up next", and the week's games not to miss. No score, no thumbnail, no mark on a card.
 */
@Composable
internal fun EndScreen(match: Match, rows: List<EndRow>, row: Int, col: Int, countdown: Boolean, onGo: () -> Unit) {
    var left by remember { mutableStateOf(UP_NEXT_SECONDS) }
    LaunchedEffect(countdown) {
        if (!countdown) return@LaunchedEffect
        while (left > 0) { delay(1_000); left-- }
        onGo()
    }
    val ctx = LocalContext.current
    Column(Modifier.fillMaxSize().background(Bg).padding(horizontal = 48.dp, vertical = 36.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        Text(stringResource(R.string.end_done, versus(match, "–")), fontFamily = Condensed, fontSize = 26.sp, color = Color.White,
            maxLines = 1, overflow = TextOverflow.Ellipsis)
        rows.forEachIndexed { r, (sameDay, cards) ->
            Row(Modifier.padding(top = 10.dp), verticalAlignment = Alignment.Bottom, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(stringResource(if (sameDay) R.string.end_same_day else R.string.end_not_to_miss).caps(), fontSize = 15.sp,
                    color = Accent, letterSpacing = 2.sp)
                Text("· " + if (sameDay) ctx.dayLabel(match.playedAt) else stringResource(R.string.end_most_watched_h), fontSize = 14.sp, color = Muted)
            }
            Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                cards.forEachIndexed { c, card ->
                    val on = r == row && c == col
                    Column(Modifier.weight(1f).height(134.dp)
                        .then(if (on) Modifier.border(2.dp, Color.White, RoundedCornerShape(10.dp)) else Modifier)
                        .background(if (on) Accent else Color.White.copy(alpha = 0.08f), RoundedCornerShape(10.dp))
                        .padding(horizontal = 14.dp, vertical = 12.dp)) {
                        // The two crests, as /tv's cards: read from afar, and never a score (a fight has names alone).
                        if (card.match.event == null) Row(Modifier.padding(bottom = 8.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Crest(card.match.home, 30.dp, dev.highlights.tv.data.Badges.of(card.match, 0))
                            Crest(card.match.away, 30.dp, dev.highlights.tv.data.Badges.of(card.match, 1))
                        }
                        Text(versus(card.match, "–"), fontFamily = Condensed, fontSize = 21.sp, lineHeight = 24.sp, maxLines = 2,
                            overflow = TextOverflow.Ellipsis, color = if (on) OnAccent else Color.White, modifier = Modifier.weight(1f))
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text(card.league, fontSize = 13.sp, maxLines = 1, overflow = TextOverflow.Ellipsis,
                                color = if (on) OnAccent else Muted, modifier = Modifier.weight(1f))
                            if (countdown && r == 0 && c == 0) Text(stringResource(R.string.up_next_in, left), fontSize = 13.sp,
                                fontWeight = FontWeight.SemiBold, color = if (on) OnAccent else Accent)
                        }
                    }
                }
                repeat(END_CARDS - cards.size) { Box(Modifier.weight(1f)) }
            }
        }
        if (rows.isEmpty()) Text(stringResource(R.string.end_all_today), fontSize = 20.sp, color = Muted, modifier = Modifier.padding(top = 24.dp))
        if (rows.isEmpty()) Text(stringResource(R.string.end_replay), fontSize = 18.sp, fontWeight = FontWeight.SemiBold, color = OnAccent,
            modifier = Modifier.padding(top = 14.dp).border(2.dp, Color.White, RoundedCornerShape(8.dp)).background(Accent, RoundedCornerShape(8.dp))
                .padding(horizontal = 18.dp, vertical = 10.dp))
        Box(Modifier.weight(1f))
        if (rows.isNotEmpty()) Text(stringResource(R.string.end_keys), fontSize = 14.sp, color = Muted)
    }
}

private const val UP_NEXT_SECONDS = 8

@Composable
internal fun Controls(match: Match, source: SourceInfo?, playing: Boolean, pos: Double, dur: Double, seeking: Boolean,
                     pills: List<Pair<String, String>>, pillAt: Int, qFocus: Int = 0, offer: Boolean = false, note: String? = null, versionsList: Boolean = false,
                     lift: Dp = 52.dp) {
    Column(
        Modifier
            .fillMaxWidth()
            // Above YouTube's own bottom row (logo, "More videos"), which must stay visible: the shade
            // stops at our bar and never covers it.
            .padding(bottom = lift)
            // Dark enough to read the help line and the channel on a white picture (UX, 10 Dec 2026).
            // ... and fades out over its last 20 dp instead of ending on a straight edge.
            .drawBehind {
                val fade = (20.dp.toPx() / size.height).coerceIn(0f, 0.3f)
                drawRect(Brush.verticalGradient(0f to Color.Transparent, 0.35f to Color.Black.copy(alpha = 0.72f),
                    (1f - fade) to Color.Black.copy(alpha = 0.9f), 1f to Color.Transparent))
            }
            .padding(start = 48.dp, end = 48.dp, top = 60.dp, bottom = 12.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        // First line: the timeline.
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            if (playing) Row(Modifier.size(30.dp).padding(7.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                repeat(2) { Box(Modifier.size(width = 5.dp, height = 16.dp).background(Color.White)) }
            } else Icon(Icons.Filled.PlayArrow, null, tint = Color.White, modifier = Modifier.size(30.dp))
            Text(versus(match, "–"), fontFamily = Condensed, fontSize = 24.sp, color = Color.White,
                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
            source?.let { Text(it.short ?: it.name, fontSize = 15.sp, color = Muted) }
            Text("${formatDuration(pos.toInt()).ifEmpty { "0:00" }} / ${formatDuration(dur.toInt())}",
                fontSize = if (seeking) 20.sp else 14.sp, color = if (seeking) Accent else Color.White,
                fontWeight = if (seeking) FontWeight.Bold else null)
        }
        val frac = if (dur > 0) (pos / dur).coerceIn(0.0, 1.0).toFloat() else 0f
        // Thicker while seeking, so the target reads from the sofa.
        val bar = if (seeking) 9.dp else 5.dp
        Box(Modifier.fillMaxWidth().height(bar).clip(RoundedCornerShape(4.dp)).background(Color.White.copy(alpha = 0.25f))) {
            Box(Modifier.fillMaxWidth(frac).height(bar).background(Accent))
        }
        // Second line: the pills. With the focus: accent and a white ring, as the focused tiles of Settings; its
        // list open: accent alone.
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            pills.forEachIndexed { i, (title, value) ->
                val on = qFocus > 0 && i == pillAt
                Row(Modifier
                        .then(if (on && qFocus == 1) Modifier.border(2.dp, Color.White, RoundedCornerShape(6.dp)) else Modifier)
                        .background(if (on) Accent else Color.White.copy(alpha = 0.15f), RoundedCornerShape(6.dp))
                        .padding(horizontal = 10.dp, vertical = 4.dp),
                    horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text(title, fontSize = 13.sp, color = if (on) OnAccent else Muted)
                    Text(value, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, maxLines = 1, color = if (on) OnAccent else Color.White)
                }
            }
        }
        // Third line: the help, which follows the focus.
        Row {
            if (offer && qFocus == 0) Text(stringResource(R.string.player_stutter), fontSize = 14.sp, color = Accent, fontWeight = FontWeight.SemiBold)
            else if (note != null && qFocus == 0) Text(stringResource(R.string.player_smoothed, note), fontSize = 14.sp, color = Accent, fontWeight = FontWeight.SemiBold)
            else Text(stringResource(when {
                qFocus == 1 -> R.string.player_keys_pill
                qFocus == 2 && versionsList -> R.string.player_keys_versions
                qFocus == 2 -> R.string.player_keys_list
                playing -> R.string.player_keys
                else -> R.string.player_keys_paused
            }), fontSize = 14.sp, color = Muted, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
    }
}

/** A pill's list, opened above the bar: at most [LIST_ROWS] lines show, around the one with the focus. */
@Composable
internal fun ChoiceList(title: String, choices: List<Choice>, index: Int, current: Int, foot: String?, wide: Boolean, modifier: Modifier) {
    val from = (index - LIST_ROWS / 2).coerceIn(0, (choices.size - LIST_ROWS).coerceAtLeast(0))
    Column(modifier.width(if (wide) 400.dp else 190.dp).background(Bg.copy(alpha = 0.96f), RoundedCornerShape(10.dp)).padding(vertical = 8.dp)) {
        Text(title, fontSize = 12.sp, color = Muted, maxLines = 1, overflow = TextOverflow.Ellipsis,
            modifier = Modifier.padding(start = 14.dp, end = 14.dp, bottom = 4.dp))
        choices.drop(from).take(LIST_ROWS).forEachIndexed { k, c ->
            val i = from + k
            val on = i == index
            Row(Modifier.padding(horizontal = 6.dp).fillMaxWidth().height(32.dp)
                .background(if (on) Accent else Color.Transparent, RoundedCornerShape(6.dp)).padding(horizontal = 8.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(if (i == current) "✓" else "", fontSize = 15.sp, color = if (on) OnAccent else Accent, modifier = Modifier.width(14.dp))
                Text(c.label, fontSize = 15.sp, maxLines = 1, overflow = TextOverflow.Ellipsis,
                    fontWeight = if (on) FontWeight.SemiBold else null, color = if (on) OnAccent else Color.White,
                    modifier = Modifier.weight(1f))
                c.detail?.let { Text(it, fontSize = 13.sp, maxLines = 1, color = if (on) OnAccent else Muted) }
            }
        }
        if (foot != null) {
            Box(Modifier.padding(top = 6.dp).fillMaxWidth().height(1.dp).background(Color.White.copy(alpha = 0.12f)))
            Text(foot, fontSize = 12.sp, color = Muted, modifier = Modifier.padding(start = 14.dp, end = 14.dp, top = 6.dp))
        }
    }
}

private const val LIST_ROWS = 7

/**
 * Whether the picture stutters: the share of frames YouTube's video element dropped over the last
 * [window] ms of steady playback. A start, a seek or a change of definition drops frames of its own:
 * [reset] then, and the first [settle] ms after it do not count.
 */
internal class Stutter(private val window: Long = 20_000, private val settle: Long = 5_000, private val share: Double = 0.10,
                       /** A heavy stutter is not left on screen for 20 s (UX, 24 Dec 2026: 48 % lost shows from the first
                        *  second): [heavy] of the frames lost over the last [quick] ms is enough. */
                       private val quick: Long = 8_000, private val heavy: Double = 0.30) {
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
        val (qt, qd, qn) = samples.first { now - it.first <= quick }
        if (now - qt >= quick * 3 / 4 && total - qn >= 100 && (dropped - qd).toDouble() / (total - qn) >= heavy) return true
        return now - t0 >= window * 3 / 4 && frames >= 200 && (dropped - d0).toDouble() / frames >= share
    }
}

/** "Auto · 720p" when YouTube chooses, else what plays ("1080p"), or the wish while loading. */
internal fun qualityText(want: String, playing: String?): String? {
    val now = playing?.takeIf { it in QUALITIES && it != "auto" }?.let { qualityLabel(it) }
    return when {
        want == "auto" -> listOfNotNull("Auto", now).joinToString(" · ")
        else -> now ?: qualityLabel(want)
    }
}

/** How long YouTube's player may take to be ready before the page is loaded again. */
internal const val RELOAD_MS = 4_500L

/** When the last player closed (uptime, ms), for the log. */
private var lastClosed = 0L

/** The definition a stuttering 50 or 60 frames-a-second video drops to: YouTube serves 480p at 25 or 30. */
internal const val SMOOTH_NET = "large"

/** Frames a second of what plays, from YouTube's own line ("avc1.64001f 1280x720@50"); 0 when it does not say. */
internal fun fpsOf(info: String): Int = Regex("@(\\d{2,3})").find(info)?.groupValues?.get(1)?.toIntOrNull() ?: 0

/** Whether definition [q] is higher than [cap] ("auto" is neither). */
internal fun above(q: String, cap: String): Boolean = QUALITIES.indexOf(q).let { it >= 1 && it < QUALITIES.indexOf(cap) }

/** Where a TV that stuttered before starts a video of [fps] frames a second: 720p at level 1 (in H.264, which the
 *  Philips plays at 50 with 2 to 6 % of its frames lost, against 46 % in VP9 1080p: forge, 23 Dec 2026), 480p at
 *  level 3. Level 2 is level 1 after one stutter in 720p. Null: as the viewer wishes (any video at 25 or 30: 0.7 % lost in 1080p). */
internal fun smoothCap(level: Int, fps: Int): String? = if (fps < 50) null else when (level) { 1, 2 -> "hd720"; 3 -> SMOOTH_NET; else -> null }

/** The level kept after a measured stutter: H.264 and 720p first where the chip decodes H.264, else 480p. 720p must
 *  stutter on two videos before the TV is kept in 480p: the Philips loses 4.8 % there, not far under the 10 % that
 *  count, and one busy moment (forge's own measuring: 13 %) must not cost it the definition for good. */
internal fun nextSmooth(level: Int, avc: Boolean): Int = if (level == 0) (if (avc) 1 else 3) else minOf(level + 1, 3)

/** The codecs hidden from YouTube. VP9 is hidden as well where the chip decodes H.264, for a TV that stuttered
 *  ([h264], Prefs.smooth) or by the measuring switch (adb, « setprop log.tag.RalentiH264 DEBUG »: forge's measures of
 *  23 Dec 2026 on the Philips; the user remembered that the codec's choice had mattered). */
internal fun codecsForFrame(h264: Boolean = false): List<String> {
    val avoid = codecsToAvoid(VideoCodecs.hardware)
    return if ((h264 || android.util.Log.isLoggable("RalentiH264", android.util.Log.DEBUG)) && VideoCodecs.AVC in VideoCodecs.hardware)
        (avoid + "vp9").distinct() else avoid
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
  var cc=false, lang='', ccDone='', track='', cap='';
  // Whether this video has a version at 50 or 60 frames a second, from the player's own answer: known before the
  // first picture, so a TV that stuttered before starts such a video lower at once, without a change a second later.
  // When the answer does not say, the video counts as fast: at 25 frames a second 720p shows less than a black
  // second after the start of every fast video (UX, 24 Dec 2026).
  var pace='';
  function fast(mp){
    pace='unknown';
    try{
      var r=mp.getPlayerResponse?mp.getPlayerResponse():null, f=r&&r.streamingData&&r.streamingData.adaptiveFormats||[], known=false;
      for(var i=0;i<f.length;i++){ if(f[i].fps){ known=true; if((f[i].fps|0)>=50){ pace='fast'; return true; } } }
      if(known){ pace='slow'; return false; }
    }catch(e){}
    return true;
  }
  // Subtitles: off unless asked (YouTube may turn them on from its own settings); on, in the
  // viewer's language when the video has it, else in the video's own.
  function tid(x){ return String(x.languageCode||'')+'|'+String(x.kind||''); }
  // The tracks this video has, for our bar's list: read from the player's own answer, since the captions module
  // only lists them once loaded (and stays unloaded while subtitles are off).
  function tracks(mp){
    var out=[];
    try{
      var r=mp.getPlayerResponse?mp.getPlayerResponse():null;
      var l=r&&r.captions&&r.captions.playerCaptionsTracklistRenderer&&r.captions.playerCaptionsTracklistRenderer.captionTracks||[];
      l.forEach(function(x){
        var n=x.name?(x.name.simpleText||(x.name.runs&&x.name.runs[0]&&x.name.runs[0].text)||''):'';
        out.push(tid(x)+'\t'+String(n||x.languageCode).replace(/[\t\n]/g,' '));
      });
    }catch(e){}
    if(!out.length&&mp.getOption) (mp.getOption('captions','tracklist')||[]).forEach(function(x){
      out.push(tid(x)+'\t'+String(x.displayName||x.languageName||x.languageCode).replace(/[\t\n]/g,' '));
    });
    return out.join('\n');
  }
  function captions(mp, vid){
    if(!mp.getOption) return;
    var track=mp.getOption('captions','track')||{};
    if(!cc){
      // YouTube remembers a track picked in an earlier video and shows it again by itself: off means off.
      var on=false; try{ on=!!(mp.isSubtitlesOn&&mp.isSubtitlesOn()); }catch(e){}
      if(on&&mp.toggleSubtitles) mp.toggleSubtitles();
      else if(track.languageCode||on){ if(mp.setOption) mp.setOption('captions','track',{}); if(mp.unloadModule){ mp.unloadModule('captions'); mp.unloadModule('cc'); } }
      return;
    }
    if(ccDone===vid&&track.languageCode) return;
    if(mp.loadModule) mp.loadModule('captions');
    var list=mp.getOption('captions','tracklist')||[];
    var mine=list.filter(function(x){ return x.languageCode&&x.languageCode.indexOf(lang)===0; });
    // The track picked in our bar's list; else, Chinese: the Traditional track before the Simplified one
    var t=list.filter(function(x){ return track&&tid(x)===track; })[0]||
      mine.filter(function(x){ return lang==='zh'&&/Hant|TW|HK/i.test(x.languageCode); })[0]||mine[0]||list[0];
    if(t){ mp.setOption('captions','track',t); ccDone=vid; }
  }
  function apply(){
    var mp=document.getElementById('movie_player');
    if(!want||!mp||!mp.getAvailableQualityLevels) return;
    captions(mp, mp.getVideoData?mp.getVideoData().video_id:'');
    var av=(mp.getAvailableQualityLevels()||[]).filter(function(q){ return ORDER.indexOf(q)>=0; });
    if(!av.length) return;
    var eff=want;
    if(cap&&want!=='auto'&&ORDER.indexOf(want)<ORDER.indexOf(cap)&&fast(mp)) eff=cap;
    var key=eff+'|'+av.join(',')+'|'+(mp.getVideoData?mp.getVideoData().video_id:'');
    if(key!==done){
      done=key;
      if(eff==='auto'){ if(mp.setPlaybackQualityRange) mp.setPlaybackQualityRange('auto','auto'); }
      else {
        var top=ORDER.indexOf(eff), q=av.filter(function(x){ return ORDER.indexOf(x)>=top; })[0]||av[av.length-1];
        if(mp.setPlaybackQualityRange) mp.setPlaybackQualityRange(q,q);
        if(mp.setPlaybackQuality) mp.setPlaybackQuality(q);
      }
    }
    // Frames dropped by the video element (the page above judges whether it stutters), and what plays.
    var v=document.querySelector('video'), g=v&&v.getVideoPlaybackQuality?v.getVideoPlaybackQuality():null, info='';
    try{ var n=mp.getStatsForNerds?mp.getStatsForNerds():null; if(n) info=String(n.codecs||'')+' '+String(n.resolution||''); }catch(e){}
    var now=cc&&mp.getOption?(mp.getOption('captions','track')||{}):{};
    parent.postMessage({ralentiQ:mp.getPlaybackQuality(), ralentiQs:av, ralentiCCs:tracks(mp),
      ralentiCC:now.languageCode?tid(now):'', ralentiDrop:g?g.droppedVideoFrames:-1,
      ralentiFrames:g?g.totalVideoFrames:-1, ralentiInfo:(info.slice(0,100)+(pace?' pace='+pace:''))}, '*');
  }
  window.addEventListener('message', function(e){
    var m=e.data;
    if(m&&typeof m.ralentiWant==='string'){
      cap=String(m.ralentiCap||'');
      if(!!m.ralentiCC!==cc||String(m.ralentiTrack||'')!==track) ccDone='';
      want=m.ralentiWant; cc=!!m.ralentiCC; lang=String(m.ralentiLang||''); track=String(m.ralentiTrack||'');
      apply();
    }
  });
  setInterval(apply, 1500);
})();"""

/** controls=0: our own controls. rel=0: suggestions from the same channel only. */
/** [touch]: YouTube's own controls, for a phone; the TV draws its own and drives the player by remote. */
/** [mute]: for measurements on a TV in a home (the adb switch RalentiMute): the player starts with its sound off. */
/** [cap]: the definition a video at 50 or 60 frames a second starts at, at most (Prefs.smooth); "" for none. */
internal fun playerHtml(id: String, quality: String, subtitles: Boolean, lang: String, touch: Boolean = false, mute: Boolean = false,
                        cap: String = "") = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<style>html,body{margin:0;background:#000;height:100%;overflow:hidden}#p{width:100vw;height:100vh}</style>
</head><body><div id="p"></div>
<script>function st(s){ try{ Ralenti.step(s); }catch(e){} } st('page');</script>
<script>
var p;
function onYouTubeIframeAPIReady(){ st('api ready'); make(0, $subtitles); }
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
      onReady:function(e){
        if($mute){ try{ e.target.mute(); }catch(x){} }
        Ralenti.ready();
        try{ Ralenti.rates((e.target.getAvailablePlaybackRates()||[1]).join(',')); }catch(x){}
        if(rate!==1) e.target.setPlaybackRate(rate);
        e.target.playVideo();
      },
      onStateChange:function(e){ Ralenti.state(e.data); },
      onError:function(e){ Ralenti.error(e.data); }
    }});
  var f=document.querySelector('iframe');
  if(f){ st('frame made'); f.addEventListener('load', function(){ st('frame loaded'); }); }
}
setInterval(function(){ if(p&&p.getCurrentTime) Ralenti.time(p.getCurrentTime()||0,p.getDuration()||0); },500);
var wantQ='$quality', wantCC=$subtitles, wantTrack='', rate=1, capQ='$cap';
function tell(){ var f=document.querySelector('iframe'); if(f) f.contentWindow.postMessage({ralentiWant:wantQ, ralentiCap:capQ, ralentiCC:wantCC, ralentiTrack:wantTrack, ralentiLang:'$lang'},'*'); }
// Speed: the iframe API's own call. The store edition builds its player again for subtitles: the rate follows.
function setRate(r){ rate=r; if(p&&p.setPlaybackRate) p.setPlaybackRate(r); }
function setTrack(id){ wantTrack=id; wantCC=true; tell(); }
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
  Ralenti.tracks(String(d.ralentiCCs||''), String(d.ralentiCC||''));
  if(d.ralentiFrames>=0) Ralenti.frames(d.ralentiDrop|0, d.ralentiFrames|0, String(d.ralentiInfo||''));
});
</script>
<!-- YouTube's script comes AFTER the block that defines onYouTubeIframeAPIReady: it adds a second script (async,
     www-widgetapi.js) which calls that function once and never again. Placed before, the second script, quick
     when cached, sometimes ran first, found no function, and no player ever came: one start in five on the
     Philips when players followed each other (forge, 24 Dec 2026, reproduced in Chromium). -->
<script src="https://www.youtube.com/iframe_api" onload="st('api loaded')" onerror="st('api error')"></script>
</body></html>"""
