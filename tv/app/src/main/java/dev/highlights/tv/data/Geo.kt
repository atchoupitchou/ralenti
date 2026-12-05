package dev.highlights.tv.data

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import java.util.concurrent.TimeUnit

/**
 * The country YouTube will see us in: the public IP's location, so it follows the VPN.
 * Cloudflare's trace endpoint answers in a few ms from the nearest edge, without a key.
 */
object Geo {
    suspend fun country(client: OkHttpClient): String? = withContext(Dispatchers.IO) {
        val fast = client.newBuilder().callTimeout(3, TimeUnit.SECONDS).build()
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
