package dev.highlights.tv

import dev.highlights.tv.data.Feed
import dev.highlights.tv.data.sanitized
import kotlinx.serialization.json.Json
import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.File

/**
 * Debug builds only: how long a device takes to download and read feed.json, run from the APK without installing it
 * (scope's question, 12 Dec 2026):
 *   adb push app-debug.apk /data/local/tmp/bench.apk
 *   adb shell CLASSPATH=/data/local/tmp/bench.apk app_process /data/local/tmp dev.highlights.tv.FeedBench <url> <file>…
 */
object FeedBench {
    @JvmStatic
    fun main(args: Array<String>) {
        val json = Json { ignoreUnknownKeys = true }
        val client = OkHttpClient()
        for (a in args) {
            if (a.startsWith("http")) repeat(3) {
                val t0 = System.nanoTime()
                val body = client.newCall(Request.Builder().url("$a?b=${System.nanoTime()}").build()).execute().use { it.body!!.string() }
                println("download ${body.length / 1024} KB: ${(System.nanoTime() - t0) / 1_000_000} ms")
            } else {
                val text = File(a).readText()
                val times = (1..5).map {
                    val t0 = System.nanoTime()
                    json.decodeFromString<Feed>(text).sanitized()
                    (System.nanoTime() - t0) / 1_000_000
                }
                println("read ${File(a).name} ${text.length / 1024} KB: first ${times[0]} ms, then ${times.drop(1).sorted()[1]} ms")
            }
        }
    }
}
