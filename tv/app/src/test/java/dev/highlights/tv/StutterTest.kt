package dev.highlights.tv

import dev.highlights.tv.ui.Stutter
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
    @Test fun notBeforeEnoughSteadyPlayback() = assertFalse(play(Stutter(), 15, 0.5))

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
}
