package dev.highlights.tv.data

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInstaller
import android.os.Build
import dev.highlights.tv.BuildConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull
import okhttp3.OkHttpClient
import okhttp3.Request
import java.io.File
import java.security.MessageDigest

/** The latest release, as the site publishes it next to the APK (version.json). */
@Serializable
data class UpdateInfo(
    val version: String,
    val notes: String = "",
    val texts: Map<String, String> = emptyMap(),   // the notes in each language (from the changelog)
    val apk: String = "ralenti.apk",
    val size: Long = 0,
    val sha256: String = "",
) {
    @kotlinx.serialization.Transient var apkUrl: String = ""
}

/**
 * Updates without Downloader: the app reads version.json from the site that serves the feed,
 * downloads the APK and hands it to Android's installer. Android checks that the new APK is
 * signed with the same key, and asks once to allow Ralenti to install apps.
 */
object Updater {
    private val json = Json { ignoreUnknownKeys = true }

    /**
     * A newer release than this one, or null (up to date, or no answer). [test]: the test channel
     * (version-test.json), which also carries the public version when it is the newest.
     */
    suspend fun check(client: OkHttpClient, feedUrl: String, test: Boolean = false): UpdateInfo? = withContext(Dispatchers.IO) {
        val base = feedUrl.toHttpUrlOrNull() ?: return@withContext null
        val url = base.resolve(if (test) "version-test.json" else "version.json") ?: return@withContext null
        runCatching {
            client.newCall(Request.Builder().url(url).header("Cache-Control", "no-cache").build()).execute().use { r ->
                if (!r.isSuccessful) return@use null
                val info = json.decodeFromString<UpdateInfo>(r.body!!.string())
                info.apkUrl = url.resolve(info.apk).toString()
                info.takeIf { newer(it.version, BuildConfig.VERSION_NAME) }
            }
        }.getOrNull()
    }

    /**
     * "0.10.0" > "0.9.1"; a test version comes before its public one: "0.12.0-test.2" >
     * "0.12.0-test.1", "0.12.0" > "0.12.0-test.3". Another suffix, like "-debug", is ignored.
     */
    fun newer(a: String, b: String): Boolean {
        fun parts(v: String) = v.substringBefore('-').split('.').map { it.toIntOrNull() ?: 0 }
        // The public version ranks after all its tests.
        fun test(v: String) = Regex("-test\\.(\\d+)").find(v)?.groupValues?.get(1)?.toIntOrNull() ?: Int.MAX_VALUE
        val x = parts(a); val y = parts(b)
        for (i in 0 until maxOf(x.size, y.size)) {
            val d = x.getOrElse(i) { 0 } - y.getOrElse(i) { 0 }
            if (d != 0) return d > 0
        }
        return test(a) > test(b)
    }

    /** Downloads the APK into the cache, checking its size and hash; [progress] gets 0..1. */
    suspend fun download(ctx: Context, client: OkHttpClient, info: UpdateInfo, progress: (Float) -> Unit): File =
        withContext(Dispatchers.IO) {
            val dir = File(ctx.cacheDir, "update").apply { deleteRecursively(); mkdirs() }
            val file = File(dir, "ralenti.apk")
            val sha = MessageDigest.getInstance("SHA-256")
            client.newBuilder().readTimeout(30, java.util.concurrent.TimeUnit.SECONDS).build()
                .newCall(Request.Builder().url(info.apkUrl).build()).execute().use { r ->
                    check(r.isSuccessful) { "HTTP ${r.code}" }
                    val body = r.body!!
                    val total = info.size.takeIf { it > 0 } ?: body.contentLength()
                    body.byteStream().use { input ->
                        file.outputStream().use { out ->
                            val buf = ByteArray(64 * 1024)
                            var done = 0L
                            while (true) {
                                val n = input.read(buf)
                                if (n < 0) break
                                out.write(buf, 0, n); sha.update(buf, 0, n)
                                done += n
                                if (total > 0) progress((done.toFloat() / total).coerceAtMost(1f))
                            }
                        }
                    }
                }
            val hex = sha.digest().joinToString("") { "%02x".format(it) }
            check(info.sha256.isEmpty() || hex.equals(info.sha256, ignoreCase = true)) { "corrupted download" }
            file
        }

    /** Hands the APK to Android: it shows its own install screen (and, the first time, the
     *  "allow this app to install apps" switch). Ralenti closes while it installs. */
    fun install(ctx: Context, apk: File) {
        val installer = ctx.packageManager.packageInstaller
        val params = PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL).apply {
            setAppPackageName(ctx.packageName)
            setSize(apk.length())
            if (Build.VERSION.SDK_INT >= 31) setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED)
        }
        val id = installer.createSession(params)
        installer.openSession(id).use { session ->
            session.openWrite("ralenti.apk", 0, apk.length()).use { out -> apk.inputStream().use { it.copyTo(out) }; session.fsync(out) }
            val intent = Intent(ctx, InstallResult::class.java)
            val flags = PendingIntent.FLAG_UPDATE_CURRENT or (if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0)
            session.commit(PendingIntent.getBroadcast(ctx, id, intent, flags).intentSender)
        }
    }

    /** Can we install without first sending the user to the "unknown apps" switch? */
    fun allowed(ctx: Context): Boolean =
        if (Build.VERSION.SDK_INT >= 26) ctx.packageManager.canRequestPackageInstalls()
        // Before Android 8 (Fire OS 6 and older), one switch for every app: "unknown sources".
        else @Suppress("DEPRECATION") android.provider.Settings.Secure.getInt(
            ctx.contentResolver, android.provider.Settings.Secure.INSTALL_NON_MARKET_APPS, 0) == 1
}

/** Android's answer about the install: usually "the user must confirm", so we show its screen. */
class InstallResult : BroadcastReceiver() {
    override fun onReceive(ctx: Context, intent: Intent) {
        when (intent.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE)) {
            PackageInstaller.STATUS_PENDING_USER_ACTION -> {
                @Suppress("DEPRECATION")
                val confirm = (if (Build.VERSION.SDK_INT >= 33) intent.getParcelableExtra(Intent.EXTRA_INTENT, Intent::class.java)
                               else intent.getParcelableExtra(Intent.EXTRA_INTENT)) ?: return
                ctx.startActivity(confirm.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            }
            // Installed. Android doesn't let us reopen the app from here (background activity start).
            PackageInstaller.STATUS_SUCCESS -> Unit
            PackageInstaller.STATUS_FAILURE_ABORTED -> UpdateEvents.error.value = ""  // "Cancel" on Android's screen
            else -> UpdateEvents.failed(intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE))
        }
    }
}

/** Install failures, for the update screen (the receiver has no other way to reach it); "" = cancelled. */
object UpdateEvents {
    val error = kotlinx.coroutines.flow.MutableStateFlow<String?>(null)
    fun failed(msg: String?) { error.value = msg ?: "install failed" }
}
