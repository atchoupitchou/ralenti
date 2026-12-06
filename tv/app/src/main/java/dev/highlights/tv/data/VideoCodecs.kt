package dev.highlights.tv.data

import android.media.MediaCodecInfo
import android.media.MediaCodecList
import android.os.Build

/**
 * What this device decodes in hardware, asked to Android once. The built-in player then tells
 * YouTube it cannot play the codecs the chip would decode in software (a TV's CPU can't keep up:
 * the picture stutters), so YouTube streams one the chip decodes.
 */
object VideoCodecs {
    const val AV1 = "video/av01"
    const val VP9 = "video/x-vnd.on2.vp9"
    const val HEVC = "video/hevc"
    const val AVC = "video/avc"

    /** MIME types with a hardware decoder, e.g. {video/avc, video/x-vnd.on2.vp9}. */
    val hardware: Set<String> by lazy {
        runCatching {
            MediaCodecList(MediaCodecList.REGULAR_CODECS).codecInfos
                .filter { !it.isEncoder && isHardware(it) }
                .flatMap { info -> info.supportedTypes.map { it.lowercase() } }
                .filter { it.startsWith("video/") }
                .toSet()
        }.getOrDefault(emptySet())
    }

    /** Whether the hardware VP9 decoder takes 4K (else 4K would be decoded in software, or not at all). */
    val vp9Uhd: Boolean by lazy {
        runCatching {
            MediaCodecList(MediaCodecList.REGULAR_CODECS).codecInfos.any { info ->
                !info.isEncoder && isHardware(info) && info.supportedTypes.any { it.equals(VP9, true) } &&
                    info.getCapabilitiesForType(VP9).videoCapabilities?.isSizeSupported(3840, 2160) == true
            }
        }.getOrDefault(false)
    }

    private fun isHardware(info: MediaCodecInfo): Boolean =
        if (Build.VERSION.SDK_INT >= 29) info.isHardwareAccelerated && !info.isSoftwareOnly
        else !info.name.startsWith("OMX.google.") && !info.name.startsWith("c2.android.") &&
            !info.name.contains(".sw.", ignoreCase = true)

    /** For the settings screen: "VP9, H.264, HEVC". */
    fun label(hw: Set<String> = hardware): String =
        listOf(AV1 to "AV1", VP9 to "VP9", AVC to "H.264", HEVC to "HEVC")
            .filter { it.first in hw }.joinToString(", ") { it.second }
}

/**
 * The codecs YouTube must not send ("av1", "vp9"): those without a hardware decoder, as long as
 * another one YouTube uses on the web (VP9 or H.264) has one. With no hardware decoder at all
 * (an emulator), nothing is ruled out.
 */
fun codecsToAvoid(hw: Set<String>): List<String> {
    val fallback = VideoCodecs.VP9 in hw || VideoCodecs.AVC in hw
    if (!fallback) return emptyList()
    return buildList {
        if (VideoCodecs.AV1 !in hw) add("av1")
        if (VideoCodecs.VP9 !in hw && VideoCodecs.AVC in hw) add("vp9")
    }
}
