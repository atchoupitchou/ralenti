package dev.highlights.tv

import dev.highlights.tv.data.Match
import dev.highlights.tv.data.Prefs
import dev.highlights.tv.data.Ranking
import dev.highlights.tv.data.Region
import dev.highlights.tv.data.Video
import dev.highlights.tv.data.availableIn
import dev.highlights.tv.data.flag
import org.junit.Assert.assertEquals
import org.junit.Test

class RankingTest {
    private fun v(id: String, lang: String, fmt: String, region: Region? = null) =
        Video(id, "src", "t", lang, fmt, 0, 300, region, checked = true)

    private fun best(m: Match, prefs: Prefs, country: String?) =
        Ranking.rankedVideos(m, prefs, country, emptyMap()).first().id

    private val prefs = Prefs(language = "fr", format = "extended", feedUrl = "x")

    @Test fun languageFirst() {
        val m = Match("m", "epl", "A", "B", 0, listOf(v("en-ext", "en", "extended"), v("fr-short", "fr", "short")))
        assertEquals("fr-short", best(m, prefs, "FR"))
    }

    @Test fun lengthNoLongerRanks() {
        // No preferred length since 0.16: at equal language, the feed's order stays.
        val m = Match("m", "epl", "A", "B", 0, listOf(v("short", "fr", "short"), v("ext", "fr", "extended")))
        assertEquals("short", best(m, prefs, "FR"))
        assertEquals("ext", best(m.copy(videos = m.videos.reversed()), prefs, "FR"))
    }

    @Test fun viewsRankWithinLanguage() {
        fun w(id: String, lang: String, views: Long?, region: Region? = null) =
            Video(id, "src", "t", lang, "short", 0, 300, region, checked = true, views = views)
        val m = Match("m", "epl", "A", "B", 0, listOf(w("fr-few", "fr", 6_000), w("en-many", "en", 900_000),
            w("fr-most", "fr", 80_000), w("fr-blocked", "fr", 2_000_000, Region(allowed = listOf("US")))))
        assertEquals(listOf("fr-most", "fr-few", "en-many", "fr-blocked"),
            Ranking.rankedVideos(m, prefs, "FR", emptyMap()).map { it.id })
        // A missing count, or too few views: the usual order.
        val missing = m.copy(videos = listOf(w("fr-few", "fr", 6_000), w("fr-most", "fr", null)))
        assertEquals("fr-few", best(missing, prefs, "FR"))
        val few = m.copy(videos = listOf(w("fr-a", "fr", 100), w("fr-b", "fr", 4_000)))
        assertEquals("fr-a", best(few, prefs, "FR"))
    }

    @Test fun blockedVersionLosesWhenSomethingElsePlays() {
        val m = Match("m", "epl", "A", "B", 0, listOf(
            v("fr-us-only", "fr", "extended", Region(allowed = listOf("US"))),
            v("en-ok", "en", "extended")))
        assertEquals("en-ok", best(m, prefs, "FR"))
        assertEquals("fr-us-only", best(m, prefs, "US"))  // after switching the VPN
    }

    @Test fun uncheckedAvailabilityIsUnknown() {
        val unchecked = Video("x", "src", "t", "fr", "short", 0)
        assertEquals(null, unchecked.availableIn("FR"))
    }

    @Test fun flags() {
        assertEquals("🇫🇷", flag("FR"))
        assertEquals("🌎", flag("LATAM"))
    }
}
