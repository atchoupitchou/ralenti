package dev.highlights.tv

import dev.highlights.tv.ui.Stutter
import dev.highlights.tv.ui.above
import dev.highlights.tv.ui.fpsOf
import dev.highlights.tv.ui.nextSmooth
import dev.highlights.tv.ui.smoothCap
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class StutterTest {
    /** A reading every 1.5 s of a 50 frames-a-second video that drops [share] of its frames. */
    private fun play(s: Stutter, seconds: Int, share: Double, from: Long = 0, frames0: Long = 0, dropped0: Long = 0): Boolean {
        var bad = false
        var t = 0L
        while (t <= seconds * 1000L) {
            val frames = frames0 + t * 50 / 1000
            bad = s.add(from + t, dropped0 + ((frames - frames0) * share).toLong(), frames) || bad
            t += 1500
        }
        return bad
    }

    @Test fun smoothPlaybackIsNotStutter() = assertFalse(play(Stutter(), 120, 0.01))
    @Test fun aThirdOfTheFramesDroppedIsStutter() = assertTrue(play(Stutter(), 40, 0.33))
    // Heavy stutter (UX, 24 Dec 2026): 30 % or more over 8 s is enough, about 13 s after the start.
    @Test fun notBeforeEnoughSteadyPlayback() = assertFalse(play(Stutter(), 9, 0.5))
    @Test fun halfTheFramesDroppedIsSeenInThirteenSeconds() = assertTrue(play(Stutter(), 14, 0.48))
    @Test fun aFifthOfTheFramesDroppedWaitsForTheLongRule() {
        assertFalse(play(Stutter(), 18, 0.2))
        assertTrue(play(Stutter(), 30, 0.2))
    }

    @Test fun aBurstAfterASeekDoesNotCount() {
        val s = Stutter()
        assertFalse(play(s, 60, 0.0))
        s.reset()
        // 150 frames lost in the 4 s that follow the seek, then smooth again.
        assertFalse(s.add(60_000, 0, 3000))
        assertFalse(s.add(64_000, 150, 3200))
        assertFalse(play(s, 60, 0.0, from = 66_000, frames0 = 3300, dropped0 = 150))
    }

    @Test fun anotherVideoStartsItsCountsAgain() {
        val s = Stutter()
        assertFalse(play(s, 30, 0.02))
        assertFalse(play(s, 12, 0.0, from = 31_000))
    }

    // The user, 24 Dec 2026, « Q2) A »: the player adapts by itself when a 50/60 fps video stutters.
    @Test fun framesASecondAreReadFromYouTubesLine() {
        assertEquals(50, fpsOf("vp09.00.41.08 1920x1080@50 / 1920x1080@50"))
        assertEquals(25, fpsOf("avc1.4d401e 854x480@25"))
        assertEquals(0, fpsOf(""))
        assertEquals(0, fpsOf("avc1.64001f 1280x720"))
    }

    @Test fun aTvThatStutteredStartsItsFastVideosLower() {
        assertNull(smoothCap(0, 50))
        assertEquals("hd720", smoothCap(1, 50))
        assertEquals("hd720", smoothCap(1, 60))
        assertEquals("hd720", smoothCap(2, 50))
        assertEquals("large", smoothCap(3, 50))
        // 25 and 30 frames a second stay as the viewer wishes, whatever the TV learnt
        assertNull(smoothCap(1, 25))
        assertNull(smoothCap(3, 30))
        assertNull(smoothCap(3, 0))
    }

    @Test fun onlyAHigherDefinitionIsLowered() {
        assertTrue(above("hd1080", "hd720"))
        assertTrue(above("hd2160", "large"))
        assertTrue(above("hd720", "large"))
        assertFalse(above("hd720", "hd720"))
        assertFalse(above("large", "hd720"))
        assertFalse(above("medium", "large"))
        assertFalse(above("auto", "large"))
    }

    @Test fun h264FirstThenTheNet() {
        assertEquals(1, nextSmooth(0, avc = true))
        assertEquals(3, nextSmooth(0, avc = false))
        // 720p must stutter on two videos before 480p is kept
        assertEquals(2, nextSmooth(1, avc = true))
        assertEquals(3, nextSmooth(2, avc = true))
        assertEquals(3, nextSmooth(3, avc = true))
    }
}
