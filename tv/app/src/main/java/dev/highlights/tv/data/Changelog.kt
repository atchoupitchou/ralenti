package dev.highlights.tv.data

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull
import okhttp3.OkHttpClient
import okhttp3.Request

/**
 * What changed, version by version (Settings › What's new). The source is the app's own copy
 * (assets/changelog.json, also published as ralenti.app/changelog.json by the feed workflow);
 * the published one is read when it answers, so an older app already tells about newer versions.
 */
@Serializable
data class Changelog(val versions: List<ChangelogEntry> = emptyList())

/** One public version (x.y), its releases (x.y.z) and its text in each language. */
@Serializable
data class ChangelogEntry(
    val version: String,
    val releases: List<String> = emptyList(),
    val date: String = "",
    val notes: Map<String, String> = emptyMap(),
) {
    fun text(lang: String): String = pickLanguage(notes, lang)
}

/** [texts] in [lang] ("pt-BR" falls back to "pt"), else English, else French, else any. */
fun pickLanguage(texts: Map<String, String>, lang: String): String =
    // Indonesian is « id » in the tables; an older Android may still say « in » or « in-ID ».
    texts["id"].takeIf { lang == "in" || lang.startsWith("in-") } ?:
    // Traditional Chinese is « zh-Hant » in the tables, « zh-TW », « zh-HK » or « zh-Hant-TW » on a device.
    texts[lang] ?: texts["zh-Hant"].takeIf { Regex("^zh-(Hant|TW|HK|MO)").containsMatchIn(lang) } ?: texts[lang.substringBefore('-')] ?: texts["en"] ?: texts["fr"] ?: texts.values.firstOrNull().orEmpty()

object ChangelogStore {
    private val json = Json { ignoreUnknownKeys = true }

    fun bundled(ctx: Context): Changelog? = runCatching {
        ctx.assets.open("changelog.json").bufferedReader().use { json.decodeFromString<Changelog>(it.readText()) }
    }.getOrNull()

    /** The published changelog, next to the feed; null without an answer. */
    suspend fun fetch(client: OkHttpClient, feedUrl: String): Changelog? = withContext(Dispatchers.IO) {
        val url = feedUrl.toHttpUrlOrNull()?.resolve("changelog.json") ?: return@withContext null
        runCatching {
            client.newCall(Request.Builder().url(url).build()).execute().use { r ->
                if (!r.isSuccessful) null else json.decodeFromString<Changelog>(r.body!!.string()).takeIf { it.versions.isNotEmpty() }
            }
        }.getOrNull()
    }
}
