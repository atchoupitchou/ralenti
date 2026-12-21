package dev.highlights.tv.data

import kotlin.math.min

/** Picks which version of a game to play, and which channels are best per league. Pure logic. */
object Ranking {
    val FORMATS = listOf("short", "extended", "condensed")

    /** How good a channel is for a league: coverage first, then length, then speed (no preferred length since 0.16). */
    fun sourceScore(stat: SourceStat): Double {
        val length = min((stat.medianDur ?: 0) / 600.0, 1.0)
        val speed = 1.0 / (1.0 + stat.medianDelayH / 6.0)
        return stat.coverage * 0.55 + length * 0.1 + speed * 0.1
    }

    fun bestSources(feed: Feed, league: String, lang: String): List<SourceStat> =
        feed.stats.filter { it.league == league && it.lang == lang }
            .sortedByDescending { sourceScore(it) }

    fun videoScore(v: Video, prefs: Prefs, country: String?, stats: Map<Pair<String, String>, SourceStat>,
                   league: String): Double {
        var s = 0.0
        s += when (v.lang) {
            prefs.videoLang -> 100.0
            "en" -> 20.0
            else -> 0.0
        }
        s += when (v.availableIn(country)) { true -> 25.0; false -> -80.0; null -> 0.0 }
        stats[league to v.src]?.let { s += sourceScore(it) * 20 }
        // With the built-in player: at equal language and length, one that plays in Ralenti comes
        // first (worth more than the channel's record, less than a language step).
        if (prefs.player == "auto" && !v.embed) s -= 22.0
        return s
    }

    /** Below this, the most watched version says little: the usual order stays. */
    const val VIEWS_MIN = 5_000L

    fun rankedVideos(m: Match, prefs: Prefs, country: String?,
                     stats: Map<Pair<String, String>, SourceStat>): List<Video> {
        val usual = m.videos.sortedByDescending { videoScore(it, prefs, country, stats, m.league) }
        // Once every version has a count and one is past VIEWS_MIN: what plays here, then the
        // language, then the most watched (the user's yes, 10 Dec 2026).
        if (usual.size < 2 || usual.any { it.views == null } || usual.maxOf { it.views!! } < VIEWS_MIN) return usual
        return usual.sortedWith(compareByDescending<Video> { it.availableIn(country) != false }
            .thenByDescending { it.lang == prefs.videoLang }  // English is no second language here (UX, as /tv and /web)
            .thenByDescending { it.views })
    }

    fun statsIndex(feed: Feed): Map<Pair<String, String>, SourceStat> =
        feed.stats.groupBy { it.league to it.src }.mapValues { (_, l) -> l.maxBy { it.matches } }
}

fun flag(country: String): String = when {
    country.length == 2 -> country.uppercase().map { Character.toChars(0x1F1E6 + (it - 'A')) }
        .joinToString("") { String(it) }
    country == "LATAM" -> "🌎"
    else -> "🌐"
}

fun formatDuration(sec: Int?): String =
    if (sec == null || sec <= 0) "" else String.format(java.util.Locale.ROOT, "%d:%02d", sec / 60, sec % 60)  // Latin digits, Arabic included
