package dev.highlights.tv.data

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.File

/**
 * Stale-while-revalidate: the last feed is kept on disk and shown instantly at launch,
 * then revalidated with its ETag (usually a bodiless 304).
 */
class FeedRepository(context: Context, private val client: OkHttpClient) {
    private val file = File(context.filesDir, "feed.json")
    private val etagFile = File(context.filesDir, "feed.etag")
    private val json = Json { ignoreUnknownKeys = true }

    suspend fun loadCached(): Feed? = withContext(Dispatchers.IO) {
        runCatching { json.decodeFromString<Feed>(file.readText()).sanitized().also(Badges::load) }.getOrNull()
    }

    /** New feed, or null when unchanged since the cached one. */
    suspend fun fetch(url: String): Feed? = withContext(Dispatchers.IO) {
        val req = Request.Builder().url(url).apply {
            if (file.exists() && etagFile.exists()) header("If-None-Match", etagFile.readText())
        }.build()
        client.newCall(req).execute().use { resp ->
            if (resp.code == 304) return@withContext null
            if (!resp.isSuccessful) error("HTTP ${resp.code}")
            val body = resp.body!!.string()
            val feed = json.decodeFromString<Feed>(body).sanitized().also(Badges::load)
            val tmp = File(file.path + ".tmp")
            tmp.writeText(body)
            tmp.renameTo(file)
            resp.header("ETag")?.let { etagFile.writeText(it) } ?: etagFile.delete()
            feed
        }
    }
}
