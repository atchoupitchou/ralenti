package dev.highlights.tv.data

import kotlinx.serialization.Serializable

/** A YouTube video id: 11 characters, nothing else. Anything else in the feed is dropped. */
private val VIDEO_ID = Regex("[A-Za-z0-9_-]{11}")
fun isVideoId(id: String) = VIDEO_ID.matches(id)

/**
 * The feed with every video whose id isn't a plain YouTube id removed: ids end up in URLs and
 * in the embedded player's JavaScript, so a tampered feed must not be able to inject anything.
 */
fun Feed.sanitized(): Feed = copy(matches = matches.mapNotNull { m ->
    m.copy(videos = m.videos.filter { isVideoId(it.id) }).takeIf { it.videos.isNotEmpty() }
})

/** Mirrors backend/highlights/build.py. Unknown fields are ignored, so the feed can grow. */
@Serializable
data class Feed(
    val version: Int,
    val generated: Long,
    val leagues: List<League>,
    val languages: Map<String, String>,
    val sources: Map<String, SourceInfo>,
    val stats: List<SourceStat>,
    val matches: List<Match>,
    val vpns: VpnGuide? = null,
    val presets: Map<String, List<String>> = emptyMap(),   // Settings' ready-made league lists (Presets.kt)
    @kotlinx.serialization.SerialName("home_leagues") val homeLeagues: Map<String, List<String>> = emptyMap(),
)

@Serializable
data class VpnGuide(val checked: String, val offers: List<VpnOffer>)

/** One line of the VPN comparison. devices = 0 means unlimited. */
@Serializable
data class VpnOffer(
    val key: String,
    val name: String,
    val url: String,
    val price: Double? = null,
    val devices: Int? = null,
    val countries: Int? = null,
    @kotlinx.serialization.SerialName("refund_days") val refundDays: Int? = null,
    @kotlinx.serialization.SerialName("free_tier") val freeTier: Boolean = false,
    val perk: String? = null,
    val affiliate: String = "",
    val speed: Int? = null,               // 3 fastest .. 1 uneven
    val tv: List<String> = emptyList(),   // native TV apps: android, fire, apple
) {
    val link get() = affiliate.ifBlank { url }
}

@Serializable
data class League(val key: String, val name: String, val sport: String, val color: String,
                  val teams: List<List<String>> = emptyList())  // this season's clubs: [key, name]

@Serializable
data class SourceInfo(
    val name: String,
    val short: String? = null,  // for tight spots; the flag and language are shown on their own
    val country: String,
    val official: Boolean = false,
    val channel: String? = null,
)

@Serializable
data class SourceStat(
    val league: String,
    val src: String,
    val lang: String,
    val country: String,
    val matches: Int,
    val of: Int,
    val coverage: Double,
    val medianDur: Int? = null,
    val medianDelayH: Double = 0.0,
    val formats: Map<String, Int> = emptyMap(),
)

@Serializable
data class Match(
    val id: String,
    val league: String,
    val home: String,
    val away: String,
    val date: Long,
    val videos: List<Video>,
    val teams: List<String> = emptyList(),  // catalog keys, for the club filter ("epl:ARS" in the cups)
    val round: Round? = null,
    val kickoff: Long? = null,  // the organiser's kick-off time, when the feed knows it (epoch seconds)
    val short: List<String> = emptyList(),  // tennis: the players' surnames, in the draw's order (« Alcaraz », « Djokovic »)
    val draw: String? = null,  // tennis: "MS" (men's singles) or "WS" (women's)
    val event: Event? = null,  // MMA: the night, and for a bout its place on the card
    val note: Int = 0,  // how lively the game was, 0 to 3, never its score: ranks the end screen's « À ne pas rater »
) {
    /** When the game was played: its kick-off, or the first video's date when the feed has none. A channel that posts
     *  after midnight (the EFL, about 1 a.m.) must not move a Saturday game to Sunday in the lists by day. */
    val playedAt: Long get() = kickoff ?: date
    /** MMA: the night's own entry, its videos of the whole night (« La soirée »): one name, no opponent. */
    val isNight: Boolean get() = event?.night == true

    /** The names a card shows: a tennis player's surname, else the club's name. */
    val homeShort: String get() = short.getOrNull(0) ?: home
    val awayShort: String get() = short.getOrNull(1) ?: away
}

/** MMA (backend/highlights/mma.py): the night (« UFC 335 »); for a bout its place on the card (1: the main event),
 *  its part of the card ("main", "prelim", "early"), its weight class ("LIGHTWEIGHT"), a belt at stake. */
@Serializable
data class Event(val name: String, val order: Int? = null, val card: String? = null, val weight: String? = null,
                 val women: Boolean = false, val title: Boolean = false, val night: Boolean = false)

/** Matchday, cup stage, NBA week or playoff series: see backend/highlights/rounds.py. */
@Serializable
data class Round(val md: Int? = null, val stage: String? = null, val week: Int? = null, val series: String? = null,
                 val tier: String? = null,  // the Nations League's A to D
                 val cup: String? = null)   // a national cup's early round: "LAST_64", "ROUND_2", "PRELIMINARY"

@Serializable
data class Video(
    val id: String,
    val src: String,
    val title: String,
    val lang: String,
    val fmt: String,
    val published: Long,
    val dur: Int? = null,
    val region: Region? = null,
    /** false when the backend had no API key: availability unknown. */
    val checked: Boolean = false,
    /** false when the uploader disabled the embedded player: hand off to the YouTube app. */
    val embed: Boolean = true,
    /** YouTube's view count; null when unknown or hidden by the channel. */
    val views: Long? = null,
) {
    val thumbnail get() = "https://i.ytimg.com/vi/$id/hqdefault.jpg"  // 4:3 with bars, cropped to 16:9 by the cards
    /** 480x360 with letterbox bars: cropped to 16:9 the bars disappear. */
    /** 1280x720, sharp on a TV; a few old uploads lack it, hence [backdropFallback]. */
    val backdrop get() = "https://i.ytimg.com/vi/$id/maxresdefault.jpg"
    val backdropFallback get() = "https://i.ytimg.com/vi/$id/hqdefault.jpg"
}

/** YouTube's regionRestriction: either a list of allowed or of blocked countries. */
@Serializable
data class Region(val allowed: List<String>? = null, val blocked: List<String>? = null) {
    /** null = we don't know where the user is. */
    fun availableIn(country: String?): Boolean? = when {
        country == null -> null
        allowed != null -> country in allowed
        blocked != null -> country !in blocked
        else -> true
    }
}

fun Video.availableIn(country: String?): Boolean? = when {
    country == null || !checked -> null
    else -> region?.availableIn(country) ?: true
}

/**
 * Only what YouTube shows in [country]: blocked versions out, then games left without one. A video
 * whose countries we do not know stays; an unknown country hides nothing.
 */
fun Feed.visibleIn(country: String?): Feed = if (country == null) this else copy(matches = matches.mapNotNull { m ->
    val vs = m.videos.filter { it.availableIn(country) != false }
    when {
        vs.isEmpty() -> null
        vs.size == m.videos.size -> m
        else -> m.copy(videos = vs)
    }
})
