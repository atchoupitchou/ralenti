package dev.highlights.tv.data

import android.content.Context
import dev.highlights.tv.BuildConfig

data class Prefs(
    val onboarded: Boolean = false,
    val welcome: Boolean = true,          // 0.20: the home's one-line banner still to show (a new install), one session
    val preset: String = "essential",     // essential | scout | all (the leagues follow it) | custom (Presets.kt)
    val leagues: List<String> = presetLeagues(preset, null).leagues,
    val customLeagues: List<String> = emptyList(),  // the user's own list, kept while trying a preset
    val format: String = "extended",
    val language: String? = null,         // « Résumés en premier dans »: null follows the app's language
    val appLang: String? = null,          // « Langue de l'appli »: null follows the TV's (AppLanguage.kt)
    val spoilerFree: Boolean = false,
    val player: String = "auto",          // auto (built-in player, YouTube app as fallback) | youtube | smarttube
    val quality: String = "hd1080",       // built-in player: the best definition up to this one (see QUALITIES)
    val subtitles: Boolean = false,       // built-in player: YouTube's subtitles
    val keepYoutubeNo: Long = 0,          // when « keep YouTube as the player? » was last answered No (epoch ms): not asked again for 7 days
    val stutterOffers: Int = 0,           // built-in player: times the bar offered YouTube's app for a stuttering picture
    val smooth: Int = 0,                  // built-in player, after a measured stutter at 50/60 fps: 1 and 2 H.264 and 720p for such videos, 3 480p
    val vpnPackage: String? = null,
    val feedUrl: String = BuildConfig.FEED_URL,
    val clubs: Map<String, Set<String>> = emptyMap(),  // league -> clubs shown; no entry = all of them
    val onlyHere: Boolean = true,         // local: hide what YouTube blocks in the country it sees us in
    val testChannel: Boolean = false,
    // The country whose league joins Essential and Scout: the first one 📍 saw (0.20), fixed so a VPN doesn't move it.
    val homeCountry: String? = null,     // hidden: also offer test versions (7 presses on the version number)
) {
    /** The language whose highlights come first: the chosen one, else the app's. */
    val videoLang: String get() = language ?: java.util.Locale.getDefault().language
}

/** SharedPreferences: read synchronously at startup, so the first frame already has them. */
class PrefsStore(context: Context) {
    private val sp = context.getSharedPreferences("prefs", Context.MODE_PRIVATE)

    fun load(): Prefs {
        val d = Prefs()
        val saved = sp.getString("leagues", null)?.split(",")?.filter { it.isNotBlank() }
            // The cups came after the first users picked their leagues: each is added once, at the end.
            ?.let { s -> s + CUPS.filter { it !in s && it !in offered() } }
        // Before the presets (0.10): a list still equal to the first run's guess was never chosen,
        // so it becomes Essential; any other is the user's own.
        val preset = sp.getString("preset", null) ?: when {
            saved == null -> d.preset
            saved.toSet() == legacyDefault(deviceLanguage(), deviceCountry()).toSet() -> d.preset
            else -> CUSTOM
        }
        return Prefs(
            onboarded = sp.getBoolean("onboarded", d.onboarded),
            // Someone already set up before 0.20 has nothing to be told.
            welcome = sp.getBoolean("welcome", !sp.getBoolean("onboarded", false)),
            preset = preset,
            leagues = saved ?: d.leagues,
            customLeagues = sp.getString("custom_leagues", null)?.split(",")?.filter { it.isNotBlank() }
                ?: saved?.takeIf { preset == CUSTOM }.orEmpty(),
            format = sp.getString("format", d.format)!!,
            // Before 0.18 the language was always saved, the TV's by default: that one now follows the app's.
            language = sp.getString("language", null)?.takeIf { it != deviceLanguage() },
            appLang = sp.getString(AppLanguage.KEY, null),
            spoilerFree = sp.getBoolean("spoilerFree", d.spoilerFree),
            player = sp.getString("player", d.player)!!,
            quality = sp.getString("quality", d.quality)!!.takeIf { it in QUALITIES } ?: d.quality,
            subtitles = sp.getBoolean("subtitles", d.subtitles),
            stutterOffers = sp.getInt("stutter_offers", d.stutterOffers),
            smooth = sp.getInt("smooth", d.smooth).coerceIn(0, 3),
            keepYoutubeNo = sp.getLong("keep_youtube_no", d.keepYoutubeNo),
            // Local for a new install; someone already set up who never chose stays international.
            onlyHere = if (sp.contains("only_here")) sp.getBoolean("only_here", d.onlyHere) else !sp.getBoolean("onboarded", false),
            vpnPackage = sp.getString("vpnPackage", null),
            testChannel = sp.getBoolean("test_channel", false),
            // Set up before 0.20: the device's region, as then, so nobody's list moves.
            homeCountry = sp.getString("home_country", null) ?: deviceCountry().takeIf { sp.getBoolean("onboarded", false) },
            // The feed's first home, saved by earlier versions: now the app's own domain.
            feedUrl = sp.getString("feedUrl", d.feedUrl)!!
                .let { if (it == "https://atchoupitchou.github.io/ralenti/feed.json") d.feedUrl else it },
            clubs = sp.getString("clubs", null).orEmpty().split(";").filter { "=" in it }.associate { e ->
                e.substringBefore("=") to e.substringAfter("=").split(",").filter { it.isNotBlank() }.toSet()
            },
        )
    }

    /** Cups already added once (0.3.0 wrote a flag for the first three). */
    private fun offered(): List<String> = sp.getString("offered", null)?.split(",")
        ?: if (sp.getBoolean("cupsAdded", false)) listOf("ucl", "uel", "uecl") else emptyList()

    fun save(p: Prefs) {
        sp.edit()
            .putBoolean("onboarded", p.onboarded)
            .putBoolean("welcome", p.welcome)
            .putString("preset", p.preset)
            .putString("custom_leagues", p.customLeagues.joinToString(","))
            .putString("leagues", p.leagues.joinToString(","))
            .putString("offered", CUPS.joinToString(","))
            .putString("format", p.format)
            .putString("language", p.language)
            .putString(AppLanguage.KEY, p.appLang)
            .putBoolean("spoilerFree", p.spoilerFree)
            .putBoolean("only_here", p.onlyHere)
            .putBoolean("test_channel", p.testChannel)
            .putString("player", p.player)
            .putString("quality", p.quality)
            .putBoolean("subtitles", p.subtitles)
            .putInt("stutter_offers", p.stutterOffers)
            .putInt("smooth", p.smooth)
            .putLong("keep_youtube_no", p.keepYoutubeNo)
            .putString("vpnPackage", p.vpnPackage)
            .putString("home_country", p.homeCountry)
            .putString("feedUrl", p.feedUrl)
            // "ligue1=PSG,OM;ucl=ligue1:PSG": keys never hold = , or ;
            .putString("clubs", p.clubs.entries.joinToString(";") { (lg, keys) -> lg + "=" + keys.joinToString(",") })
            .apply()
    }
}

/** Definitions the built-in player can ask YouTube for, best first; "auto" leaves it to YouTube. */
val QUALITIES = listOf("auto", "hd2160", "hd1440", "hd1080", "hd720", "large", "medium", "small", "tiny")

/** "hd1080" -> "1080p", for the screen. */
fun qualityLabel(q: String): String = when (q) {
    "hd2160" -> "4K"; "hd1440" -> "1440p"; "hd1080" -> "1080p"; "hd720" -> "720p"
    "large" -> "480p"; "medium" -> "360p"; "small" -> "240p"; "tiny" -> "144p"; else -> "Auto"
}

/** The UEFA cups (clubs, then national teams), in the feed's leagues like any other. */
val CUPS = listOf("ucl", "uel", "uecl", "unl")
/** The national cups: a trophy too, but never added to a selection on their own. */
val NATIONAL_CUPS = setOf("facup", "carabao", "copadelrey", "coppaitalia", "cdf", "pokal")

/** The TV's language when the feed has channels in it, else English. */
fun deviceLanguage(): String = java.util.Locale.getDefault().language
    .takeIf { it in setOf("en", "fr", "es", "de", "it", "pt", "nl", "tr", "ar", "th", "vi") } ?: "en"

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

/** Every choice back to a first run's, the first-run questions included; only the feed address stays. */
fun resetPrefs(p: Prefs) = Prefs(feedUrl = p.feedUrl, testChannel = p.testChannel)
