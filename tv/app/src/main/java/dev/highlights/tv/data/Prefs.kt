package dev.highlights.tv.data

import android.content.Context
import dev.highlights.tv.BuildConfig

data class Prefs(
    val onboarded: Boolean = false,
    val leagues: List<String> = listOf("nba", "epl", "laliga", "seriea", "bundesliga", "ligue1"),
    val format: String = "extended",
    val language: String = deviceLanguage(),
    val spoilerFree: Boolean = false,
    val player: String = "auto",          // auto (built-in player, YouTube app as fallback) | youtube | smarttube
    val vpnPackage: String? = null,
    val feedUrl: String = BuildConfig.FEED_URL,
)

/** SharedPreferences: read synchronously at startup, so the first frame already has them. */
class PrefsStore(context: Context) {
    private val sp = context.getSharedPreferences("prefs", Context.MODE_PRIVATE)

    fun load(): Prefs {
        val d = Prefs()
        return Prefs(
            onboarded = sp.getBoolean("onboarded", d.onboarded),
            leagues = sp.getString("leagues", null)?.split(",")?.filter { it.isNotBlank() } ?: d.leagues,
            format = sp.getString("format", d.format)!!,
            language = sp.getString("language", d.language)!!,
            spoilerFree = sp.getBoolean("spoilerFree", d.spoilerFree),
            player = sp.getString("player", d.player)!!,
            vpnPackage = sp.getString("vpnPackage", null),
            feedUrl = sp.getString("feedUrl", d.feedUrl)!!,
        )
    }

    fun save(p: Prefs) {
        sp.edit()
            .putBoolean("onboarded", p.onboarded)
            .putString("leagues", p.leagues.joinToString(","))
            .putString("format", p.format)
            .putString("language", p.language)
            .putBoolean("spoilerFree", p.spoilerFree)
            .putString("player", p.player)
            .putString("vpnPackage", p.vpnPackage)
            .putString("feedUrl", p.feedUrl)
            .apply()
    }
}

/** The TV's language when the feed has channels in it, else English. */
fun deviceLanguage(): String = java.util.Locale.getDefault().language
    .takeIf { it in setOf("en", "fr", "es", "de", "it", "pt", "nl", "tr", "ar") } ?: "en"
