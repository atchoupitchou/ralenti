package dev.highlights.tv

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.widget.Toast

/** Hands off to other apps: the YouTube player, and the user's own VPN app. */
object Launcher {
    private const val YOUTUBE_TV = "com.google.android.youtube.tv"
    private const val YOUTUBE = "com.google.android.youtube"
    /** YouTube on a Fire TV: Amazon's own package (forge on the stick, 23 Dec 2026: the offers never showed there). */
    private const val YOUTUBE_FIRE = "com.amazon.firetv.youtube"
    private val SMARTTUBE = listOf("com.teamsmart.videomanager.tv", "com.liskovsoft.smarttubetv.beta")

    data class App(val pkg: String, val label: String)

    /** [account]: the whole YouTube app, signed in, instead of its quick player that comes back at the end. */
    fun play(ctx: Context, videoId: String, player: String, account: Boolean = false) {
        val uri = Uri.parse("https://www.youtube.com/watch?v=$videoId")
        val order = when (player) {
            "smarttube" -> if (STORE) listOf(YOUTUBE_TV, YOUTUBE, YOUTUBE_FIRE) else SMARTTUBE + YOUTUBE_TV + YOUTUBE + YOUTUBE_FIRE
            else -> listOf(YOUTUBE_TV, YOUTUBE, YOUTUBE_FIRE)
        }
        for (pkg in order.filter { installed(ctx, it) }) {
            try {
                // finish_on_ended asks YouTube to close at the end of the video, back to Ralenti. YouTube for
                // Android TV then plays in a player of its own, signed out of the account: one Back to Ralenti,
                // but ads even with Premium (measured on the Philips, 21 Dec 2026). Whoever chose YouTube as
                // their player wants their account: the whole app, without the extra; it does not close at the
                // end. The built-in player's fallback (a video that refuses embedding) keeps the quick way back.
                val intent = Intent(Intent.ACTION_VIEW, uri).setPackage(pkg).putExtra("force_fullscreen", true)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                if (!account) intent.putExtra("finish_on_ended", true)
                ctx.startActivity(intent)
                return
            } catch (_: ActivityNotFoundException) {
            }
        }
        startOrToast(ctx, Intent(Intent.ACTION_VIEW, uri))
    }

    /** Whether YouTube's own app is there to take a video over. */
    fun youtubeInstalled(ctx: Context) = installed(ctx, YOUTUBE_TV) || installed(ctx, YOUTUBE) || installed(ctx, YOUTUBE_FIRE)

    private fun startOrToast(ctx: Context, intent: Intent) {
        try {
            ctx.startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        } catch (_: ActivityNotFoundException) {
            Toast.makeText(ctx, R.string.install_youtube, Toast.LENGTH_LONG).show()
        }
    }

    fun openUrl(ctx: Context, url: String, player: String) {
        val m = Regex("v=([\\w-]{11})").find(url)
        if (m != null) return play(ctx, m.groupValues[1], player)
        val uri = Uri.parse(url)
        if (uri.scheme != "https") return  // links come from the feed: no http, intent: or file:
        val pkg = listOf(YOUTUBE_TV, YOUTUBE).firstOrNull { installed(ctx, it) }
        // The store edition never sends the TV to a browser (many have none, and Play's TV review refuses it).
        if (STORE && pkg == null) {
            Toast.makeText(ctx, R.string.install_youtube, Toast.LENGTH_LONG).show()
            return
        }
        try {
            ctx.startActivity(Intent(Intent.ACTION_VIEW, uri).apply { pkg?.let { setPackage(it) } }
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        } catch (_: ActivityNotFoundException) {
            startOrToast(ctx, Intent(Intent.ACTION_VIEW, uri))
        }
    }

    fun smartTubeInstalled(ctx: Context) = !STORE && SMARTTUBE.any { installed(ctx, it) }

    /**
     * Well-known VPN apps. Many (NordVPN included) keep their VpnService private, so the
     * service query below can't see them: check these by name too. Also listed in <queries>.
     */
    private val KNOWN_VPNS = listOf(
        "com.nordvpn.android",
        "com.expressvpn.vpn",
        "com.surfshark.vpnclient.android",
        "ch.protonvpn.android",
        "com.privateinternetaccess.android",
        "de.mobileconcepts.cyberghost",
        "com.ixolit.ipvanish",
        "net.mullvad.mullvadvpn",
        "com.windscribe.vpn",
        "com.tunnelbear.android",
        "hotspotshield.android.vpn",
        "com.gaditek.purevpnics",
        "com.atlasvpn.free.android.proxy",
        "com.strongvpn",
        "com.vyprvpn.app",
    )

    /** True while the TV's traffic goes through a VPN, whichever app (or router profile) runs it. */
    fun vpnConnected(ctx: Context): Boolean = runCatching {
        val cm = ctx.getSystemService(android.net.ConnectivityManager::class.java)
        cm.getNetworkCapabilities(cm.activeNetwork)
            ?.hasTransport(android.net.NetworkCapabilities.TRANSPORT_VPN) == true
    }.getOrDefault(false)

    /** Installed VPN apps that can be opened from the TV launcher. */
    fun vpnApps(ctx: Context): List<App> {
        val pm = ctx.packageManager
        val byService = pm.queryIntentServices(Intent("android.net.VpnService"), 0).map { it.serviceInfo.packageName }
        return (byService + KNOWN_VPNS.filter { installed(ctx, it) })
            .distinct()
            .filter { launchIntent(ctx, it) != null }
            .map { App(it, pm.getApplicationLabel(pm.getApplicationInfo(it, 0)).toString()) }
            .sortedBy { it.label.lowercase() }
    }

    fun openApp(ctx: Context, pkg: String): Boolean {
        val intent = launchIntent(ctx, pkg) ?: return false
        ctx.startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        return true
    }

    private fun launchIntent(ctx: Context, pkg: String): Intent? =
        ctx.packageManager.getLeanbackLaunchIntentForPackage(pkg)
            ?: ctx.packageManager.getLaunchIntentForPackage(pkg)

    private fun installed(ctx: Context, pkg: String) = try {
        ctx.packageManager.getPackageInfo(pkg, 0); true
    } catch (_: PackageManager.NameNotFoundException) {
        false
    }
}
