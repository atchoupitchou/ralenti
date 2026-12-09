package dev.highlights.tv.data

import kotlin.math.abs
import kotlin.math.min

/** Picks which version of a game to play, and which channels are best per league. Pure logic. */
object Ranking {
    val FORMATS = listOf("short", "extended", "condensed")

    /** How good a channel is for a league: coverage first, then the wanted format, then length. */
    fun sourceScore(stat: SourceStat, format: String): Double {
        val total = stat.formats.values.sum().coerceAtLeast(1)
        val formatShare = (stat.formats[format] ?: 0).toDouble() / total
        val length = min((stat.medianDur ?: 0) / 600.0, 1.0)
        val speed = 1.0 / (1.0 + stat.medianDelayH / 6.0)
        return stat.coverage * 0.55 + formatShare * 0.25 + length * 0.1 + speed * 0.1
    }

    fun bestSources(feed: Feed, league: String, lang: String, format: String): List<SourceStat> =
        feed.stats.filter { it.league == league && it.lang == lang }
            .sortedByDescending { sourceScore(it, format) }

    fun videoScore(v: Video, prefs: Prefs, country: String?, stats: Map<Pair<String, String>, SourceStat>,
                   league: String): Double {
        var s = 0.0
        s += when (v.lang) {
            prefs.language -> 100.0
            "en" -> 20.0
            else -> 0.0
        }
        val d = abs(FORMATS.indexOf(v.fmt) - FORMATS.indexOf(prefs.format))
        s += when (d) { 0 -> 40.0; 1 -> 15.0; else -> 0.0 }
        s += when (v.availableIn(country)) { true -> 25.0; false -> -80.0; null -> 0.0 }
        stats[league to v.src]?.let { s += sourceScore(it, prefs.format) * 20 }
        // With the built-in player: at equal language and length, one that plays in Ralenti comes
        // first (worth more than the channel's record, less than a language or length step).
        if (prefs.player == "auto" && !v.embed) s -= 22.0
        return s
    }

    fun rankedVideos(m: Match, prefs: Prefs, country: String?,
                     stats: Map<Pair<String, String>, SourceStat>): List<Video> =
        m.videos.sortedByDescending { videoScore(it, prefs, country, stats, m.league) }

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
    if (sec == null || sec <= 0) "" else "%d:%02d".format(sec / 60, sec % 60)
