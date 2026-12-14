package dev.highlights.tv

/**
 * The Google Play edition (flavor "store", app.ralenti): Android TV only, without SmartTube, the VPN
 * pages and apps, the in-app update, the script in YouTube's player (definition and subtitles then go
 * through the iframe's official parameters) and links that would need a browser. The APK of
 * ralenti.app is the "full" edition, unchanged.
 */
val STORE: Boolean = BuildConfig.STORE
