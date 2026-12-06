package dev.highlights.tv

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import dev.highlights.tv.data.EmbedMemory
import dev.highlights.tv.data.Feed
import dev.highlights.tv.data.FeedRepository
import dev.highlights.tv.data.Geo
import dev.highlights.tv.data.Prefs
import dev.highlights.tv.data.PrefsStore
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import okhttp3.OkHttpClient
import java.util.concurrent.TimeUnit

data class UiState(
    val prefs: Prefs,
    val feed: Feed? = null,
    val country: String? = null,
    val vpnOn: Boolean = false,      // checked with the country, each time the app comes back
    val refreshing: Boolean = false,
    val error: String? = null,
)

class AppViewModel(app: Application) : AndroidViewModel(app) {
    private val prefsStore = PrefsStore(app)
    private val client = OkHttpClient.Builder()
        .connectTimeout(3, TimeUnit.SECONDS)
        .readTimeout(10, TimeUnit.SECONDS)
        .build()
    private val repo = FeedRepository(app, client)
    val embed = EmbedMemory(app)

    private val _state = MutableStateFlow(UiState(prefs = prefsStore.load()))
    val state = _state.asStateFlow()

    private var refreshJob: Job? = null
    private var countryJob: Job? = null
    private var lastRefresh = 0L

    init {
        viewModelScope.launch {
            repo.loadCached()?.let { f -> _state.update { if (it.feed == null) it.copy(feed = f) else it } }
        }
    }

    /** Every time the app comes back (from YouTube, from the VPN app...). */
    fun onStart() {
        detectCountry()
        if (System.currentTimeMillis() - lastRefresh > 30_000) refresh()
    }

    fun refresh() {
        if (refreshJob?.isActive == true) return
        refreshJob = viewModelScope.launch {
            _state.update { it.copy(refreshing = true) }
            val result = runCatching { repo.fetch(_state.value.prefs.feedUrl) }
            lastRefresh = System.currentTimeMillis()
            _state.update { s ->
                result.fold(
                    onSuccess = { f -> s.copy(feed = f ?: s.feed, refreshing = false, error = null) },
                    onFailure = { e ->
                        s.copy(refreshing = false, error = getApplication<Application>().getString(R.string.feed_error, e.message ?: e.javaClass.simpleName))
                    },
                )
            }
        }
    }

    private fun detectCountry() {
        _state.update { it.copy(vpnOn = Launcher.vpnConnected(getApplication())) }
        if (countryJob?.isActive == true) return
        countryJob = viewModelScope.launch {
            Geo.country(client)?.let { cc -> _state.update { it.copy(country = cc) } }
        }
    }

    fun updatePrefs(transform: (Prefs) -> Prefs) {
        val old = _state.value.prefs
        val new = transform(old)
        prefsStore.save(new)
        _state.update { it.copy(prefs = new) }
        if (new.feedUrl != old.feedUrl) {
            lastRefresh = 0
            refresh()
        }
    }
}
