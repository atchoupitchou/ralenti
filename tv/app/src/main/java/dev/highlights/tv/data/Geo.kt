package dev.highlights.tv.data

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import java.util.concurrent.TimeUnit

/**
 * The country YouTube will see us in, so it follows the VPN. Asked to YouTube first: its small
 * service-worker config (~3 KB) starts with the country it places our IP in. Other geolocation
 * databases (Cloudflare's included) sometimes put a VPN server elsewhere than Google does, and
 * then a version shown as available is refused by YouTube. Cloudflare's trace is the fallback.
 */
object Geo {
    private val YT_COUNTRY = Regex("""\[\[\["[A-Za-z-]*","([A-Z]{2})"""")

    suspend fun country(client: OkHttpClient): String? = withContext(Dispatchers.IO) {
        forced() ?: client.newBuilder().callTimeout(3, TimeUnit.SECONDS).build().let { youtube(it) ?: cloudflare(it) }
    }

    /** Debug builds only, for screenshots by country: adb shell setprop debug.ralenti.country JP. */
    private fun forced(): String? = if (!dev.highlights.tv.BuildConfig.DEBUG) null else runCatching {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, "debug.ralenti.country") as String
    }.getOrNull()?.trim()?.uppercase()?.takeIf { it.length == 2 }

    private fun youtube(client: OkHttpClient): String? = runCatching {
        client.newCall(Request.Builder().url("https://www.youtube.com/sw.js_data")
            .header("User-Agent", "Mozilla/5.0").build())
            .execute().use { r -> r.body?.string()?.take(400)?.let { YT_COUNTRY.find(it)?.groupValues?.get(1) } }
    }.getOrNull()

    private fun cloudflare(fast: OkHttpClient): String? = run {
        runCatching {
            fast.newCall(Request.Builder().url("https://www.cloudflare.com/cdn-cgi/trace").build())
                .execute().use { r ->
                    r.body?.string()?.lineSequence()
                        ?.firstOrNull { it.startsWith("loc=") }
                        ?.removePrefix("loc=")?.trim()?.takeIf { it.length == 2 && it != "XX" }
                }
        }.getOrNull()
    }
}
