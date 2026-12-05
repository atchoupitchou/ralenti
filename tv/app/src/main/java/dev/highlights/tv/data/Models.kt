package dev.highlights.tv.data

import kotlinx.serialization.Serializable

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
data class League(val key: String, val name: String, val sport: String, val color: String)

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
)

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
