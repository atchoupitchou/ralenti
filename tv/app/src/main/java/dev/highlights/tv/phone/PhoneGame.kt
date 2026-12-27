package dev.highlights.tv.phone

import android.annotation.SuppressLint
import android.app.Activity
import android.os.Handler
import android.os.Looper
import android.view.ViewGroup
import android.webkit.JavascriptInterface
import android.webkit.WebView
import android.widget.Toast
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.tv.material3.Icon
import androidx.tv.material3.Text
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import coil3.compose.AsyncImage
import dev.highlights.tv.AppViewModel
import dev.highlights.tv.Launcher
import dev.highlights.tv.R
import dev.highlights.tv.UiState
import dev.highlights.tv.data.Match
import dev.highlights.tv.data.QUALITIES
import dev.highlights.tv.data.Ranking
import dev.highlights.tv.data.Video
import dev.highlights.tv.data.VideoCodecs
import dev.highlights.tv.data.availableIn
import dev.highlights.tv.data.codecsToAvoid
import dev.highlights.tv.data.flag
import dev.highlights.tv.data.formatDuration
import dev.highlights.tv.data.isVideoId
import dev.highlights.tv.ui.Accent
import dev.highlights.tv.ui.Condensed
import dev.highlights.tv.ui.Scoreboard
import dev.highlights.tv.ui.langMark
import dev.highlights.tv.ui.Muted
import dev.highlights.tv.ui.Panel
import dev.highlights.tv.ui.Pill
import dev.highlights.tv.ui.SpoilerArt
import dev.highlights.tv.ui.YOUTUBE_ORIGINS
import dev.highlights.tv.ui.ago
import dev.highlights.tv.ui.dayLabel
import dev.highlights.tv.ui.matchDate
import dev.highlights.tv.ui.gameLine
import dev.highlights.tv.ui.countryName
import dev.highlights.tv.ui.notIn
import dev.highlights.tv.ui.viewsLabel
import dev.highlights.tv.ui.fmtLabel
import dev.highlights.tv.ui.football
import dev.highlights.tv.ui.frameScript
import dev.highlights.tv.ui.playerHtml
import kotlinx.coroutines.delay

/**
 * A game: the player on top, its versions below, best for the user first. It starts on the
 * best one; a tap on another switches. Turned sideways, the player fills the screen.
 */
@Composable
fun PhoneGame(m: Match, state: UiState, vm: AppViewModel, onBack: () -> Unit, onPick: (Match) -> Unit = {}) {
    val ctx = LocalContext.current
    val feed = state.feed
    val league = feed?.leagues?.find { it.key == m.league }
    val ranked = remember(m, state.prefs, state.country) {
        Ranking.rankedVideos(m, state.prefs, state.country, feed?.let { Ranking.statsIndex(it) }.orEmpty())
    }
    // The best version the built-in player can show here; else simply the best (the YouTube app plays it).
    val firstPick = remember(ranked) {
        ranked.firstOrNull { state.prefs.player == "auto" && it.availableIn(state.country) != false && vm.embed.shouldTry(it) }
            ?: ranked.first()
    }
    var currentId by rememberSaveable(m.id) { mutableStateOf(firstPick.id) }
    val current = ranked.find { it.id == currentId } ?: ranked.first()
    val builtIn = state.prefs.player == "auto" && vm.embed.shouldTry(current)
    // The end of the video (scope's 2026-12-22-video-suivante.md): the frame keeps its place with « ↻ Revoir »,
    // the two rows come below; the first card of the same day starts by itself after 8 s, unless a finger moves.
    var ended by remember(current.id) { mutableStateOf(false) }
    var replays by remember(current.id) { mutableStateOf(0) }
    var counting by remember(current.id) { mutableStateOf(true) }
    val rows = remember(ended, feed, state.prefs) {
        if (!ended || feed == null) emptyList() else {
            val stats = Ranking.statsIndex(feed)
            val (same, week) = dev.highlights.tv.ui.endCards(feed, state.prefs, m, System.currentTimeMillis() / 1000) { n ->
                Ranking.rankedVideos(n, state.prefs, state.country, stats)
                    .firstOrNull { it.availableIn(state.country) != false && vm.embed.shouldTry(it) }
            }
            dev.highlights.tv.ui.endRows(same, week)
        }
    }

    /** The built-in player gave up on [v]: the next version it can try, else the YouTube app. */
    fun failed(v: Video) {
        vm.embed.failed(v)
        val other = ranked.firstOrNull { it.id != v.id && it.availableIn(state.country) != false && vm.embed.shouldTry(it) }
        if (other != null) {
            currentId = other.id
            Toast.makeText(ctx, dev.highlights.tv.ui.otherVersionText(ctx, feed?.sources?.get(v.src),
                feed?.sources?.get(other.src)), Toast.LENGTH_LONG).show()
        } else {
            val name = feed?.sources?.get(v.src)?.name  // the same words as the match pages and /web (UX)
            Toast.makeText(ctx, if (name != null) ctx.getString(R.string.player_fallback, name)
                else ctx.getString(R.string.player_opening), Toast.LENGTH_SHORT).show()
            Launcher.play(ctx, v.id, "youtube")
        }
    }

    val player: @Composable (Modifier) -> Unit = { mod ->
        Box(mod.background(Color.Black)) {
            if (builtIn && ended) Box(Modifier.fillMaxSize()) {
                Text(stringResource(R.string.end_done, dev.highlights.tv.ui.versus(m, "–")), color = Color.White, fontSize = 15.sp,
                    maxLines = 2, overflow = TextOverflow.Ellipsis, modifier = Modifier.align(Alignment.Center).padding(horizontal = 24.dp))
                Text(stringResource(R.string.end_replay), color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.align(Alignment.TopEnd).padding(8.dp).clip(RoundedCornerShape(8.dp))
                        .background(Color.White.copy(alpha = 0.15f)).clickable { ended = false; replays++ }
                        .padding(horizontal = 12.dp, vertical = 8.dp))
            } else if (builtIn) key(current.id, replays) {
                PhonePlayer(current, state.prefs.quality, state.prefs.subtitles, state.prefs.videoLang,
                    onPlaying = { vm.embed.worked(current) }, onFailed = { failed(current) },
                    onEnded = { dev.highlights.tv.ui.EndSeen.ids += m.id; ended = true; counting = true })
            } else {
                // The YouTube app plays it: the picture, and a button.
                Box(Modifier.fillMaxSize().clickable { Launcher.play(ctx, current.id, state.prefs.player) }) {
                    if (state.prefs.spoilerFree) SpoilerArt(m, league)
                    else AsyncImage(model = current.thumbnail, contentDescription = null, contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize())
                    Box(Modifier.align(Alignment.Center).size(64.dp).background(Accent, CircleShape), contentAlignment = Alignment.Center) {
                        Icon(Icons.Default.PlayArrow, "YouTube", tint = Color.Black, modifier = Modifier.size(36.dp))
                    }
                }
            }
        }
    }
    // One tree whatever the orientation, so the player (and the video) survives turning the phone.
    // Sideways or upright from the space the page gets: with a language chosen in Ralenti, the activity's context
    // is a copy whose configuration was frozen at launch, and its orientation showed the sideways layout upright.
    // The first gesture anywhere stops the countdown.
    BoxWithConstraints(Modifier.fillMaxSize().pointerInput(Unit) {
        awaitPointerEventScope { while (true) { awaitPointerEvent(PointerEventPass.Initial); counting = false } }
    }) {
    // Sideways the video has the whole screen: at its end the page comes back, as upright, for the rows.
    val wide = maxWidth > maxHeight
    val landscape = wide && !ended
    FullScreen(landscape)
    val bottom = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()
    Column(Modifier.fillMaxSize().then(if (landscape) Modifier else Modifier.statusBarsPadding())) {
        if (!landscape) Row(Modifier.fillMaxWidth().height(52.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(48.dp).clip(CircleShape).clickable(onClick = onBack), contentAlignment = Alignment.Center) {
                Icon(Icons.AutoMirrored.Filled.ArrowBack, stringResource(R.string.back), tint = Color.White)
            }
            Text(league?.name ?: "", color = Muted, fontSize = 14.sp)
        }
        player(if (landscape) Modifier.fillMaxSize() else if (wide) Modifier.fillMaxWidth().height(56.dp) else Modifier.fillMaxWidth().aspectRatio(16f / 9f))
        if (!landscape) LazyColumn(Modifier.weight(1f), contentPadding = PaddingValues(bottom = bottom + 16.dp)) {
            // Sideways at the end, the band above already names the game: the room goes to the two rows.
            if (!(wide && ended)) item {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text(dev.highlights.tv.ui.versus(m, "–"), fontFamily = Scoreboard, fontWeight = FontWeight.ExtraBold, fontSize = 28.sp,
                        color = Color.White, lineHeight = 30.sp)
                    val versions = if (m.videos.size > 1) stringResource(R.string.versions_n, m.videos.size) + " · " else ""
                    Text(versions + listOfNotNull(ctx.gameLine(m), ctx.matchDate(m)).joinToString(" · "), color = Muted, fontSize = 13.sp)
                }
            }
            if (ended) item {
                PhoneEnd(m, rows, counting, wide, onPick = { c -> onPick(c.match) })
            }
            items(ranked, key = { it.id }) { v ->
                VersionRow(v, v.id == current.id, state, best = v == ranked.first(), football = state.feed?.football(m.league) ?: true) { currentId = v.id }
            }
        }
    }
    }
}

/** The end's rows under the video: two and a half cards on screen, the rest by the finger. No score, no thumbnail. */
@Composable
private fun PhoneEnd(m: Match, rows: List<dev.highlights.tv.ui.EndRow>, counting: Boolean, wide: Boolean, onPick: (dev.highlights.tv.ui.EndCard) -> Unit) {
    val ctx = LocalContext.current
    val first = rows.firstOrNull()?.takeIf { it.sameDay }?.cards?.firstOrNull()
    val go by rememberUpdatedState(onPick)
    var left by remember { mutableStateOf(8) }
    LaunchedEffect(counting, first?.match?.id) {
        if (!counting || first == null) return@LaunchedEffect
        while (left > 0) { delay(1_000); left-- }
        go(first)
    }
    Column(Modifier.padding(top = if (wide) 6.dp else 12.dp), verticalArrangement = Arrangement.spacedBy(if (wide) 6.dp else 8.dp)) {
        if (rows.isEmpty()) Text(stringResource(R.string.end_all_today), color = Muted, fontSize = 15.sp, modifier = Modifier.padding(16.dp))
        rows.forEach { (sameDay, cards) ->
            Row(Modifier.padding(horizontal = 16.dp), verticalAlignment = Alignment.Bottom, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Text(stringResource(if (sameDay) R.string.end_same_day else R.string.end_not_to_miss).uppercase(), color = Accent,
                    fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                Text("· " + if (sameDay) ctx.dayLabel(m.playedAt) else stringResource(R.string.end_most_watched_h), color = Muted, fontSize = 12.sp)
            }
            LazyRow(contentPadding = PaddingValues(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                items(cards, key = { it.match.id }) { card ->
                    val next = counting && card === first
                    // Sideways (UX, 23 Dec 2026): four cards across, the league right under the names, so that both rows
                    // nearly fit on the screen.
                    Column((if (wide) Modifier.fillParentMaxWidth(0.235f) else Modifier.fillParentMaxWidth(0.38f).height(124.dp))
                        .clip(RoundedCornerShape(12.dp)).background(Panel)
                        .then(if (next) Modifier.border(1.dp, Accent, RoundedCornerShape(12.dp)) else Modifier)
                        .clickable { onPick(card) }.padding(10.dp)) {
                        if (card.match.event == null) Row(Modifier.padding(bottom = 6.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            dev.highlights.tv.ui.Crest(card.match.home, 26.dp, dev.highlights.tv.data.Badges.of(card.match, 0))
                            dev.highlights.tv.ui.Crest(card.match.away, 26.dp, dev.highlights.tv.data.Badges.of(card.match, 1))
                        }
                        Text(dev.highlights.tv.ui.versus(card.match, "–"), color = Color.White, fontFamily = Condensed, fontSize = 16.sp,
                            lineHeight = 18.sp, maxLines = if (wide) 1 else 2, overflow = TextOverflow.Ellipsis,
                            modifier = if (wide) Modifier.padding(bottom = 4.dp) else Modifier.weight(1f))
                        // The league, and at the end of its line the countdown, as on the TV.
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                            Text(card.league, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, color = Muted,
                                modifier = Modifier.weight(1f))
                            if (next) Text(stringResource(R.string.up_next_in, left), fontSize = 11.sp, maxLines = 1,
                                fontWeight = FontWeight.SemiBold, color = Accent)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun VersionRow(v: Video, playing: Boolean, state: UiState, best: Boolean, football: Boolean = true, onClick: () -> Unit) {
    val ctx = LocalContext.current
    val src = state.feed?.sources?.get(v.src)
    val available = v.availableIn(state.country)
    val shape = RoundedCornerShape(12.dp)
    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp).clip(shape)
        .background(if (playing) Panel else Color.Transparent)
        .border(1.dp, if (playing) Accent else Color.Transparent, shape)
        .clickable(onClick = onClick).padding(8.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.width(112.dp).height(63.dp).clip(RoundedCornerShape(8.dp)).background(Panel)) {
            if (!state.prefs.spoilerFree) AsyncImage(model = v.thumbnail, contentDescription = null,
                contentScale = ContentScale.Crop, modifier = Modifier.fillMaxSize())
            if (v.dur != null) Pill(formatDuration(v.dur), Modifier.align(Alignment.BottomEnd).padding(3.dp),
                bg = Color(0xCC000000), size = 10)
        }
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("${flag(src?.country ?: "")} ${src?.short ?: src?.name ?: v.src}", color = Color.White,
                    fontSize = 15.sp, fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.weight(1f, fill = false))
                if (best) Pill(stringResource(R.string.best_for_you), bg = Accent, fg = Color.Black, size = 10)
            }
            Text("${langMark(v.lang) ?: v.lang} · ${ctx.fmtLabel(v.fmt, v.dur, football)} · ${ctx.ago(v.published)}" +
                (v.views?.let { " · ${ctx.viewsLabel(it)}" } ?: ""),
                color = Muted, fontSize = 12.sp, maxLines = 1)
            if (available == false) Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                Icon(Icons.Default.Lock, null, tint = Color(0xFFFF8A80), modifier = Modifier.size(12.dp))
                Text(ctx.notIn(state.country),
                    color = Color(0xFFFF8A80), fontSize = 12.sp)
            }
        }
    }
}

/** Sideways: no status or navigation bar, the video alone. Back upright: the bars return. */
@Composable
private fun FullScreen(on: Boolean) {
    val view = LocalView.current
    val window = (LocalContext.current as? Activity)?.window ?: return
    DisposableEffect(on) {
        val ctl = WindowCompat.getInsetsController(window, view)
        if (on) {
            ctl.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
            ctl.hide(WindowInsetsCompat.Type.systemBars())
        } else ctl.show(WindowInsetsCompat.Type.systemBars())
        onDispose { ctl.show(WindowInsetsCompat.Type.systemBars()) }
    }
}

/**
 * YouTube's embedded player with its own touch controls. Same page and frame script as on the
 * TV: the codecs this phone decodes in software are refused, the definition and subtitles follow
 * the settings.
 */
@SuppressLint("SetJavaScriptEnabled")
@Composable
private fun PhonePlayer(video: Video, quality: String, subtitles: Boolean, language: String,
                        onPlaying: () -> Unit, onFailed: () -> Unit, onEnded: () -> Unit = {}) {
    val ctx = LocalContext.current
    val main = remember { Handler(Looper.getMainLooper()) }
    val failedCb by rememberUpdatedState(onFailed)
    val playingCb by rememberUpdatedState(onPlaying)
    val endedCb by rememberUpdatedState(onEnded)
    var ready by remember { mutableStateOf(false) }
    var done by remember { mutableStateOf(false) }
    val web = remember {
        WebView(ctx).apply {
            layoutParams = ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
            setBackgroundColor(android.graphics.Color.BLACK)
            settings.javaScriptEnabled = true
            settings.mediaPlaybackRequiresUserGesture = false
            if (!dev.highlights.tv.STORE && WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
                WebViewCompat.addDocumentStartJavaScript(this, frameScript(codecsToAvoid(VideoCodecs.hardware)), YOUTUBE_ORIGINS)
            }
        }
    }
    fun fail() { if (!done) { done = true; failedCb() } }
    DisposableEffect(Unit) {
        var started = false
        web.addJavascriptInterface(object {
            @JavascriptInterface fun ready() = main.post { ready = true }
            @JavascriptInterface fun state(s: Int) = main.post {
                if (s == 1 && !started) { started = true; playingCb() }
                if (s == 0 && started && !done) endedCb()  // the end: our rows, in place of YouTube's suggestions
            }
            @JavascriptInterface fun rates(list: String) = Unit
            @JavascriptInterface fun tracks(list: String, now: String) = Unit
            @JavascriptInterface fun frames(dropped: Int, total: Int, info: String) = Unit
            @JavascriptInterface fun time(p: Double, d: Double) = Unit
            @JavascriptInterface fun error(code: Int) = main.post { fail() }
            @JavascriptInterface fun quality(current: String, available: String) = Unit
        }, "Ralenti")
        if (!isVideoId(video.id)) { main.post { fail() }; return@DisposableEffect onDispose { web.destroy() } }
        web.loadDataWithBaseURL("https://ralenti.app/",
            playerHtml(video.id, quality.takeIf { it in QUALITIES } ?: "hd1080", subtitles,
                language.takeIf { Regex("[a-z]{2}").matches(it) } ?: "en", touch = true),
            "text/html", "utf-8", null)
        onDispose {
            done = true
            web.removeJavascriptInterface("Ralenti")
            web.loadUrl("about:blank")
            web.destroy()
        }
    }
    // The page never came up: the next version, or the YouTube app.
    LaunchedEffect(Unit) { delay(12_000); if (!ready) fail() }
    // Leaving the app pauses the video.
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    DisposableEffect(lifecycle) {
        val obs = LifecycleEventObserver { _, e -> if (e == Lifecycle.Event.ON_STOP) web.evaluateJavascript("p&&p.pauseVideo()", null) }
        lifecycle.addObserver(obs)
        onDispose { lifecycle.removeObserver(obs) }
    }
    AndroidView(factory = { web }, modifier = Modifier.fillMaxSize())
}
