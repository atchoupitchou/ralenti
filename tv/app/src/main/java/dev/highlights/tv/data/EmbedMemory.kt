package dev.highlights.tv.data

import android.content.Context

/**
 * Which videos the official embedded player can show. The feed says when the uploader
 * disabled embedding ([Video.embed]); rights holders that block "this site or app" through
 * Content ID only show up when playback fails, so we remember those failures here.
 */
class EmbedMemory(context: Context) {
    private val sp = context.getSharedPreferences("embed", Context.MODE_PRIVATE)

    /** Two failures in a row for a channel: go straight to the YouTube app next time. */
    fun shouldTry(v: Video): Boolean =
        v.embed && !failedIds().contains(v.id) && sp.getInt("src:${v.src}", 0) < 2

    fun failed(v: Video) {
        val ids = (failedIds() + v.id).toList().takeLast(300)
        sp.edit()
            .putString("ids", ids.joinToString(","))
            .putInt("src:${v.src}", sp.getInt("src:${v.src}", 0) + 1)
            .apply()
    }

    fun worked(v: Video) {
        if (sp.getInt("src:${v.src}", 0) != 0) sp.edit().putInt("src:${v.src}", 0).apply()
    }

    private fun failedIds(): Set<String> =
        sp.getString("ids", "")!!.split(",").filter { it.isNotEmpty() }.toCollection(LinkedHashSet())
}
