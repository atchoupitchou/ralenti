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
            leagues = sp.getString("leagues", null)?.split(",")?.filter { it.isNotBlank() }
                // The cups came after the first users picked their leagues: each is added once, at the end.
                ?.let { saved -> saved + CUPS.filter { it !in saved && it !in offered() } }
                ?: d.leagues,
            format = sp.getString("format", d.format)!!,
            language = sp.getString("language", d.language)!!,
            spoilerFree = sp.getBoolean("spoilerFree", d.spoilerFree),
            player = sp.getString("player", d.player)!!,
            vpnPackage = sp.getString("vpnPackage", null),
            // The feed's first home, saved by earlier versions: now the app's own domain.
            feedUrl = sp.getString("feedUrl", d.feedUrl)!!
                .let { if (it == "https://atchoupitchou.github.io/ralenti/feed.json") d.feedUrl else it },
        )
    }

    /** Cups already added once (0.3.0 wrote a flag for the first three). */
    private fun offered(): List<String> = sp.getString("offered", null)?.split(",")
        ?: if (sp.getBoolean("cupsAdded", false)) listOf("ucl", "uel", "uecl") else emptyList()

    fun save(p: Prefs) {
        sp.edit()
            .putBoolean("onboarded", p.onboarded)
            .putString("leagues", p.leagues.joinToString(","))
            .putString("offered", CUPS.joinToString(","))
            .putString("format", p.format)
            .putString("language", p.language)
            .putBoolean("spoilerFree", p.spoilerFree)
            .putString("player", p.player)
            .putString("vpnPackage", p.vpnPackage)
            .putString("feedUrl", p.feedUrl)
            .apply()
    }
}

/** The UEFA cups (clubs, then national teams), in the feed's leagues like any other. */
val CUPS = listOf("ucl", "uel", "uecl", "unl")

/** The TV's language when the feed has channels in it, else English. */
fun deviceLanguage(): String = java.util.Locale.getDefault().language
    .takeIf { it in setOf("en", "fr", "es", "de", "it", "pt", "nl", "tr", "ar") } ?: "en"

/**
 * Moves [key] one place left ([dir] = -1) or right (+1) among the leagues the user can see
 * ([visible]), keeping the position of keys the feed no longer lists. Unchanged at either end.
 */
fun moveLeague(order: List<String>, visible: Set<String>, key: String, dir: Int): List<String> {
    val shown = order.filter { it in visible }
    val i = shown.indexOf(key)
    val j = i + dir
    if (i < 0 || j !in shown.indices) return order
    val other = shown[j]
    return order.map { when (it) { key -> other; other -> key; else -> it } }
}
