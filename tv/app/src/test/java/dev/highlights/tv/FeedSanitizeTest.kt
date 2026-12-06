package dev.highlights.tv

import dev.highlights.tv.data.Feed
import dev.highlights.tv.data.Match
import dev.highlights.tv.data.Video
import dev.highlights.tv.data.isVideoId
import dev.highlights.tv.data.sanitized
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class FeedSanitizeTest {
    private fun v(id: String) = Video(id, "src", "t", "fr", "short", 0)

    @Test fun plainIdsOnly() {
        assertTrue(isVideoId("dQw4w9WgXcQ"))
        assertTrue(isVideoId("a-b_C123456"))
        assertFalse(isVideoId("x');alert(1"))
        assertFalse(isVideoId("dQw4w9WgXcQ&list=1"))
        assertFalse(isVideoId("short"))
        assertFalse(isVideoId("dQw4w9WgXc\n"))
    }

    @Test fun tamperedVideosAndEmptyMatchesAreDropped() {
        val feed = Feed(1, 0, emptyList(), emptyMap(), emptyMap(), emptyList(), listOf(
            Match("ok", "epl", "A", "B", 0, listOf(v("dQw4w9WgXcQ"), v("';evil();//"))),
            Match("bad", "epl", "C", "D", 0, listOf(v("<script>x</script>"))),
        )).sanitized()
        assertEquals(listOf("ok"), feed.matches.map { it.id })
        assertEquals(listOf("dQw4w9WgXcQ"), feed.matches[0].videos.map { it.id })
    }
}
