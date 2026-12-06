package dev.highlights.tv

import dev.highlights.tv.data.VideoCodecs.AV1
import dev.highlights.tv.data.VideoCodecs.AVC
import dev.highlights.tv.data.VideoCodecs.HEVC
import dev.highlights.tv.data.VideoCodecs.VP9
import dev.highlights.tv.data.codecsToAvoid
import org.junit.Assert.assertEquals
import org.junit.Test

class VideoCodecsTest {
    @Test fun mediatekWithoutAv1() = assertEquals(listOf("av1"), codecsToAvoid(setOf(AVC, HEVC, VP9)))
    @Test fun recentChipKeepsEverything() = assertEquals(emptyList<String>(), codecsToAvoid(setOf(AVC, VP9, AV1)))
    @Test fun oldChipH264Only() = assertEquals(listOf("av1", "vp9"), codecsToAvoid(setOf(AVC)))
    @Test fun noHardwareAtAll() = assertEquals(emptyList<String>(), codecsToAvoid(emptySet()))
}
