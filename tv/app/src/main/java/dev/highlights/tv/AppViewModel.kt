package dev.highlights.tv

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import dev.highlights.tv.data.Changelog
import dev.highlights.tv.data.ChangelogStore
import dev.highlights.tv.data.EmbedMemory
import dev.highlights.tv.data.Feed
import dev.highlights.tv.data.FeedRepository
import dev.highlights.tv.data.Geo
import dev.highlights.tv.data.Prefs
import dev.highlights.tv.data.PrefsStore
import dev.highlights.tv.data.UpdateEvents
import dev.highlights.tv.data.UpdateInfo
import dev.highlights.tv.data.Updater
import dev.highlights.tv.data.visibleIn
import dev.highlights.tv.data.CUSTOM
import dev.highlights.tv.data.settlePreset
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import okhttp3.OkHttpClient
import java.util.concurrent.TimeUnit

data class UiState(
    val prefs: Prefs,
    val allFeed: Feed? = null,      // as downloaded; screens read feed, which follows "only here"
    val country: String? = null,
    val vpnOn: Boolean = false,      // checked with the country, each time the app comes back
    val refreshing: Boolean = false,
    val error: String? = null,
    val update: UpdateInfo? = null,  // a newer release
    val updating: UpdatePhase = UpdatePhase.Idle,
    val changelog: Changelog? = null, // Settings › What's new
) {
    /** The feed the screens show: with "only here" on, without what YouTube blocks in [country]. */
    val feed: Feed? by lazy { if (prefs.onlyHere) allFeed?.visibleIn(country) else allFeed }
}

sealed interface UpdatePhase {
    data object Idle : UpdatePhase
    data object Checking : UpdatePhase
    data object UpToDate : UpdatePhase
    data class Downloading(val progress: Float) : UpdatePhase
    data object Installing : UpdatePhase       // Android's install screen is up
    data class Failed(val message: String) : UpdatePhase
}

class AppViewModel(app: Application) : AndroidViewModel(app) {
    private val prefsStore = PrefsStore(app)
    private val client = OkHttpClient.Builder()
        .connectTimeout(3, TimeUnit.SECONDS)
        .readTimeout(10, TimeUnit.SECONDS)
        // The audience without a tracker (the user via scope, 17 Dec 2026: « je suis d'accord »): what the app
        // fetches from ralenti.app (feed, changelog, version) names the edition and its version, nothing else,
        // no device identifier. Cloudflare counts the Play app apart from the APK, and the versions installed.
        .addInterceptor { chain ->
            val req = chain.request()
            chain.proceed(
                if (req.url.host == "ralenti.app" || req.url.host.endsWith(".ralenti.app"))
                    req.newBuilder().header("User-Agent",
                        "${if (BuildConfig.STORE) "Ralenti-Play" else "Ralenti"}/${BuildConfig.VERSION_NAME}").build()
                else req)
        }
        .build()
    private val repo = FeedRepository(app, client)
    val embed = EmbedMemory(app)

    private val _state = MutableStateFlow(UiState(prefs = prefsStore.load()))

    /** A preset's leagues follow the feed: each new feed may add some. */
    private fun withFeed(s: UiState, feed: Feed?): UiState {
        val p = settlePreset(s.prefs, feed)
        if (p != s.prefs) prefsStore.save(p)
        return s.copy(allFeed = feed, prefs = p)
    }
    val state = _state.asStateFlow()

    private var refreshJob: Job? = null
    private var countryJob: Job? = null
    private var lastRefresh = 0L
    private var lastUpdateCheck = 0L
    private var updateJob: Job? = null
    private var resumeInstall = false  // sent to the "unknown apps" switch: install again on return

    init {
        viewModelScope.launch {
            UpdateEvents.error.collect { msg ->
                if (msg == null) return@collect
                UpdateEvents.error.value = null
                _state.update { it.copy(updating = if (msg.isEmpty()) UpdatePhase.Idle else UpdatePhase.Failed(msg)) }
            }
        }
        _state.update { it.copy(changelog = ChangelogStore.bundled(app)) }
        viewModelScope.launch {
            repo.loadCached()?.let { f -> _state.update { if (it.allFeed == null) withFeed(it, f) else it } }
        }
    }

    /** Every time the app comes back (from YouTube, from the VPN app...). */
    fun onStart() {
        detectCountry()
        retries = 0  // a series used up during an outage or the TV's sleep starts again with each return (forge)
        if (System.currentTimeMillis() - lastRefresh > 30_000) refresh()
        // Each return to the app after an hour: Android keeps it in memory, so "reopening" it is a return.
        if (System.currentTimeMillis() - lastUpdateCheck > 3600_000L) checkUpdate()
    }

    /** Every time the app is in front again, including after a dialog that covered it without
     *  stopping it: Android's install screens are such dialogs, so onStart alone misses them. */
    fun onResume() {
        // Back from Android's install screen without installing (Cancel, Back, or the permission
        // switch): Android doesn't always tell us, and the update screen would stay without its button.
        if (_state.value.updating == UpdatePhase.Installing) _state.update { it.copy(updating = UpdatePhase.Idle) }
        // Back from the "unknown apps" switch, now on: Android dropped that install (its "Settings"
        // button cancels it), so start it again without a second press.
        if (resumeInstall && Updater.allowed(getApplication()) && updateJob?.isActive != true) {
            resumeInstall = false
            installUpdate()
        }
    }

    /** [manual]: from Settings, which then says "up to date". */
    fun checkUpdate(manual: Boolean = false) {
        if (updateJob?.isActive == true) return
        lastUpdateCheck = System.currentTimeMillis()
        updateJob = viewModelScope.launch {
            if (manual) _state.update { it.copy(updating = UpdatePhase.Checking) }
            val prefs = _state.value.prefs
            // The store edition is updated by Google Play: it only reads the changelog.
            val info = if (STORE) null else Updater.check(client, prefs.feedUrl, test = prefs.testChannel)
            // The published one may tell about newer versions; a test version knows its own entry first.
            ChangelogStore.fetch(client, prefs.feedUrl)?.let { c ->
                _state.update { if (c.versions.size >= (it.changelog?.versions?.size ?: 0)) it.copy(changelog = c) else it }
            }
            _state.update {
                it.copy(update = info ?: it.update,
                        updating = if (manual && info == null && it.update == null) UpdatePhase.UpToDate
                                   else if (manual) UpdatePhase.Idle else it.updating)
            }
        }
    }

    fun installUpdate() {
        if (STORE) return
        val info = _state.value.update ?: return
        if (updateJob?.isActive == true) return
        updateJob = viewModelScope.launch {
            _state.update { it.copy(updating = UpdatePhase.Downloading(0f)) }
            val app = getApplication<Application>()
            resumeInstall = !Updater.allowed(app)
            runCatching {
                val apk = Updater.download(app, client, info) { p ->
                    _state.update { it.copy(updating = UpdatePhase.Downloading(p)) }
                }
                Updater.install(app, apk)
            }.fold(
                onSuccess = { _state.update { it.copy(updating = UpdatePhase.Installing) } },
                onFailure = { e -> _state.update { it.copy(updating = UpdatePhase.Failed(e.message ?: e.javaClass.simpleName)) } },
            )
        }
    }

    /** The waits before each new try after a failed load: about two minutes in all, then the next return to the app. */
    private val RETRY_MS = longArrayOf(5_000, 10_000, 15_000, 30_000, 60_000)
    private var retries = 0
    private var retryJob: Job? = null

    fun refresh() {
        if (refreshJob?.isActive == true) return
        refreshJob = viewModelScope.launch {
            _state.update { it.copy(refreshing = true) }
            val result = runCatching { repo.fetch(_state.value.prefs.feedUrl) }
            // Dated on a success only: a return to the app within 30 s of a failed load tries again (forge).
            if (result.isSuccess) lastRefresh = System.currentTimeMillis()
            _state.update { s ->
                result.fold(
                    onSuccess = { f -> withFeed(s, f ?: s.allFeed).copy(refreshing = false, error = null) },
                    onFailure = { e ->
                        s.copy(refreshing = false, error = getApplication<Application>().getString(R.string.feed_error, e.message ?: e.javaClass.simpleName))
                    },
                )
            }
            // A TV that wakes up opens the app before its network is back: the home said « offline » and stayed
            // so, without the update button, until the app was opened again (forge on the Philips, 0.28.0). Try
            // again by itself, a few times and further apart; once it answers, the update check that failed
            // with it is done again.
            val log = android.util.Log.isLoggable("RalentiPlayer", android.util.Log.DEBUG)  // the measuring switch
            if (result.isFailure) {
                val why = result.exceptionOrNull()?.javaClass?.simpleName
                if (retries < RETRY_MS.size) {
                    val wait = RETRY_MS[retries++]
                    if (log) android.util.Log.d("RalentiPlayer", "feed failed ($why): try $retries of ${RETRY_MS.size} in $wait ms")
                    retryJob?.cancel()
                    retryJob = viewModelScope.launch { delay(wait); refresh() }
                } else if (log) android.util.Log.d("RalentiPlayer", "feed failed ($why): no more tries until the app comes back")
            } else {
                if (log && retries > 0) android.util.Log.d("RalentiPlayer", "feed back after $retries tries: update checked again")
                if (retries > 0) checkUpdate()
                retries = 0
            }
        }
    }

    private fun detectCountry() {
        _state.update { it.copy(vpnOn = Launcher.vpnConnected(getApplication())) }
        if (countryJob?.isActive == true) return
        countryJob = viewModelScope.launch {
            Geo.country(client)?.let { cc ->
                _state.update { it.copy(country = cc) }
                // A new install: the country's league is the one of the first country seen (0.20, UX).
                if (_state.value.prefs.homeCountry == null) updatePrefs { it.copy(homeCountry = cc) }
            }
        }
    }

    fun updatePrefs(transform: (Prefs) -> Prefs) {
        val old = _state.value.prefs
        // Ticking, unticking or moving a league of a preset makes the list the user's own.
        val new = transform(old)
            .let { if (it.leagues != old.leagues && it.preset == old.preset && old.preset != CUSTOM) it.copy(preset = CUSTOM) else it }
            // Back to Custom from a preset: the list kept aside.
            .let { if (it.preset == CUSTOM && old.preset != CUSTOM && it.leagues == old.leagues && it.customLeagues.isNotEmpty()) it.copy(leagues = it.customLeagues) else it }
            .let { settlePreset(it, _state.value.allFeed) }
        prefsStore.save(new)
        _state.update { it.copy(prefs = new) }
        // The test channel switched: what is on offer changes.
        if (new.testChannel != old.testChannel) {
            _state.update { it.copy(update = null) }
            updateJob?.cancel()
            checkUpdate()
        }
        if (new.feedUrl != old.feedUrl) {
            lastRefresh = 0
            refresh()
        }
    }
}
