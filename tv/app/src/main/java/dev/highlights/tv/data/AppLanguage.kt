package dev.highlights.tv.data

import android.content.Context
import android.content.ContextWrapper
import android.content.res.Resources
import android.content.res.Configuration
import android.os.Build
import java.util.Locale

/**
 * « Langue de l'appli » (0.18): the TV's language unless one is chosen. Applied to the activity's
 * own context in attachBaseContext, which works on every Android Ralenti runs on (Fire OS 6 is
 * Android 7.1), without AppCompat.
 */
object AppLanguage {
    const val KEY = "app_lang"

    /** The languages the app speaks, in the order both lists show (UX): by the name shown, Latin scripts first. */
    val ORDER = listOf("id", "de", "en", "es", "fr", "it", "nl", "pt", "pt-BR", "vi", "tr", "el", "ar", "th", "ja", "zh-Hant")
    private val SPOKEN = ORDER

    /** Each language in its own name; Portuguese twice, as the app speaks both. */
    val NAMES = mapOf("id" to "Bahasa Indonesia", "de" to "Deutsch", "en" to "English", "es" to "Español", "fr" to "Français",
        "it" to "Italiano", "nl" to "Nederlands", "pt" to "Português (Portugal)", "pt-BR" to "Português (Brasil)",
        "vi" to "Tiếng Việt", "tr" to "Türkçe", "el" to "Ελληνικά", "ar" to "العربية", "th" to "ไทย", "ja" to "日本語",
        "zh-Hant" to "繁體中文")
    val CHOICES: List<String> get() = SPOKEN

    /** Sorts language codes as both lists do; unknown ones after, alphabetically. */
    fun order(code: String): Int = ORDER.indexOf(code).let { if (it < 0) 99 else it }

    /**
     * The TV's locale for the app, whatever was chosen in Ralenti: the app's own configuration,
     * which on Android 13 and later also carries the language set for Ralenti in the TV's settings.
     */
    private var tvLocale: Locale = Locale.getDefault()
    fun systemLocale(): Locale = tvLocale

    private fun localeOf(conf: Configuration): Locale =
        if (Build.VERSION.SDK_INT >= 24) conf.locales[0] else @Suppress("DEPRECATION") conf.locale

    /**
     * Traditional Chinese (zh-Hant, written for Taiwan, read in Hong Kong): by the locale's script, or by its
     * region when it names none (zh-TW, zh-HK, zh-MO). Simplified Chinese (zh-CN, zh-SG, zh-Hans) is not spoken:
     * the resources give it English, and so does everything that asks here.
     */
    fun traditionalChinese(l: Locale = Locale.getDefault()): Boolean = l.language == "zh" &&
        (l.script == "Hant" || (l.script.isEmpty() && l.country in setOf("TW", "HK", "MO")))

    /**
     * A language code as the feed, the site and the app's own tables write it: Indonesian is « id », which
     * Android before 15 still reports by its old code « in » (Locale.getLanguage; the strings are in values-in).
     */
    fun modern(code: String): String = if (code == "in") "id" else code

    /** [l]'s language, Indonesian as « id » on every Android. */
    fun languageOf(l: Locale = Locale.getDefault()): String = modern(l.language)

    /** [l] as one of the app's languages ("pt-BR", "zh-Hant", else the bare language), or null when it speaks none of them. */
    fun codeOf(l: Locale): String? = when {
        l.language == "pt" && l.country == "BR" -> "pt-BR"
        l.language == "zh" -> "zh-Hant".takeIf { traditionalChinese(l) }
        else -> languageOf(l).takeIf { it in SPOKEN }
    }

    /** The app language the TV's leads to: its own if the app speaks it, else English. */
    fun followed(): String = codeOf(systemLocale()) ?: "en"

    /** The language the app is drawn in now: the chosen one, else [followed]. */
    fun current(): String = codeOf(Locale.getDefault()) ?: "en"

    /** Set before the activity is drawn again in a new language: it reopens Settings › Language. */
    var reopen = false

    fun chosen(context: Context): String? =
        context.getSharedPreferences("prefs", Context.MODE_PRIVATE).getString(KEY, null)?.takeIf { it in SPOKEN }

    /** The activity's context in the chosen language; the TV's language resets the default after a choice. */
    fun wrap(base: Context): Context {
        tvLocale = localeOf(base.resources.configuration)
        val tag = chosen(base)
        var locale = if (tag == null) systemLocale() else Locale.forLanguageTag(if (tag == "pt") "pt-PT" else tag)
        // Arabic with Latin digits (as /tv and /web): team names are in Latin letters, scores and times read left to right.
        val latnDigits = locale.language == "ar" && locale.getUnicodeLocaleType("nu") != "latn"
        if (latnDigits) locale = Locale.Builder().setLocale(locale).setUnicodeLocaleKeyword("nu", "latn").build()
        // Before Android 7 the resources match a script only when the locale names it: a TV in « zh-TW » would
        // read English. (Not seen on a device: Ralenti's oldest one runs Android 7.1.)
        val hant = Build.VERSION.SDK_INT < 24 && locale.script.isEmpty() && traditionalChinese(locale)
        if (hant) locale = Locale.Builder().setLocale(locale).setScript("Hant").build()
        Locale.setDefault(locale)
        if (tag == null && !latnDigits && !hant) return base
        val conf = Configuration(base.resources.configuration)
        if (locale.language == "ar" && Build.VERSION.SDK_INT < 28) {
            // Before Android 9 the resources can't read « ar-u-nu-latn »: they fell back to English (only the
            // direction turned, UX on a Fire TV Stick, Fire OS 6). Plain « ar » for them, and Latin digits
            // kept by formatting strings' numbers with the default locale, which still carries nu-latn.
            conf.setLocale(Locale(locale.language, locale.country))
            return LatnDigits(base.createConfigurationContext(conf))
        }
        conf.setLocale(locale)
        return base.createConfigurationContext(conf)
    }
}

/**
 * The default locale with Latin digits for Arabic (as /tv and /web). Android 13's per-app language can set the
 * default again after [AppLanguage.wrap], without « nu-latn »: dates and durations then came in Eastern Arabic digits.
 */
fun digitsLocale(): Locale = Locale.getDefault().let { l ->
    if (l.language == "ar" && l.getUnicodeLocaleType("nu") != "latn")
        Locale.Builder().setLocale(l).setUnicodeLocaleKeyword("nu", "latn").build() else l
}

/** Resources whose formatted strings take their digits from Locale.getDefault() (Arabic before Android 9). */
private class LatnDigits(base: Context) : ContextWrapper(base) {
    private val res: Resources by lazy {
        val r = base.resources
        @Suppress("DEPRECATION")
        object : Resources(r.assets, r.displayMetrics, r.configuration) {
            override fun getString(id: Int, vararg formatArgs: Any?): String =
                String.format(Locale.getDefault(), getString(id), *formatArgs)
            override fun getQuantityString(id: Int, quantity: Int, vararg formatArgs: Any?): String =
                String.format(Locale.getDefault(), getQuantityString(id, quantity), *formatArgs)
        }
    }
    override fun getResources(): Resources = res
}
