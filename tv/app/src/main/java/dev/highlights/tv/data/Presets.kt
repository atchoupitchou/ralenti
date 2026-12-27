package dev.highlights.tv.data

/**
 * The ready-made league choices of Settings › Leagues. The lists come from the feed (backend
 * catalog.PRESETS), so a league added there joins its presets without an app update; these copies
 * serve until a feed that has them is loaded. "custom" is the user's own frozen list.
 */
val PRESETS = listOf("essential", "scout", "all")
const val CUSTOM = "custom"

private val BUILT_IN = mapOf(
    "essential" to listOf("epl", "laliga", "seriea", "bundesliga", "ligue1", "ucl"),
    "scout" to listOf("epl", "laliga", "seriea", "bundesliga", "ligue1", "ucl", "eredivisie", "ligaportugal", "superlig",
        "proleague", "gsl", "uel", "uecl", "unl", "saudi", "j1", "mls", "ligamx", "brasileirao", "lpf"),
)

/** Countries whose own leagues come before the big five in a preset. */
private val HOME_FIRST = setOf("US", "CA")

private val BUILT_IN_HOME = mapOf(
    "GB" to listOf("epl", "facup", "championship", "scotprem"), "ES" to listOf("laliga", "copadelrey"), "IT" to listOf("seriea", "coppaitalia"),
    "DE" to listOf("bundesliga", "pokal"), "FR" to listOf("ligue1", "cdf"), "TH" to listOf("thaileague"), "VN" to listOf("vleague"), "ID" to listOf("idsl"),
    "MX" to listOf("ligamx"), "US" to listOf("nfl", "nba", "nhl", "mls"), "CA" to listOf("nfl", "nba", "nhl", "mls"),
    "BR" to listOf("brasileirao"),
    "AR" to listOf("lpf"), "PT" to listOf("ligaportugal"), "NL" to listOf("eredivisie"),
    "TR" to listOf("superlig"), "SA" to listOf("saudi"), "BE" to listOf("proleague"), "GR" to listOf("gsl"),
    "JP" to listOf("j1"),
)

/** North America's leagues (the user, 20 Dec 2026: « oui, un groupe Amérique du Nord »): one group in Settings, in
 *  this order whatever their sport, and their games read away @ home. As /web's and /tv's NORTH_AMERICA. */
val NORTH_AMERICA = listOf("nba", "nhl", "nfl")

/** The leagues of [all] that make the « Amérique du Nord » group, in its order; none when only one is there (the
 *  NBA alone stays with basketball, as before the NHL and the NFL). */
fun <T> northAmerica(all: List<T>, key: (T) -> String): List<T> =
    NORTH_AMERICA.mapNotNull { k -> all.firstOrNull { key(it) == k } }.takeIf { it.size > 1 }.orEmpty()

/** [leagues]: the home rows in order. [added]: the country's leagues the preset itself lacks. */
class PresetPlan(val leagues: List<String>, val added: List<String>)

/** The country whose league joins Essential and Scout: 📍's first, else (not seen yet) the device's region. */
val Prefs.presetCountry: String get() = homeCountry ?: deviceCountry()

/** The device's region: the country's league until 📍 is known. */
fun deviceCountry(): String = java.util.Locale.getDefault().country.uppercase()

/**
 * The leagues of [preset]: its list (Scout's then every other league for "all"), with the
 * country's leagues among the big five (the first five) moved first, and the others put right after
 * the big five. Leagues the feed doesn't have are left out.
 */
fun presetLeagues(preset: String, feed: Feed?, country: String = deviceCountry()): PresetPlan {
    val known = feed?.leagues?.map { it.key }
    val lists = feed?.presets?.takeIf { it.isNotEmpty() } ?: BUILT_IN
    val base = when (preset) {
        "all" -> (lists["scout"].orEmpty() + (known ?: BUILT_IN.values.flatten())).distinct()
        else -> lists[preset].orEmpty()
    }.filter { known == null || it in known }
    val home = ((feed?.homeLeagues?.takeIf { it.isNotEmpty() } ?: BUILT_IN_HOME)[country].orEmpty())
        .filter { known == null || it in known }
    val big = base.take(5)
    // The United States and Canada: their own leagues before the five big European ones (the user, 20 Dec 2026:
    // « NFL, NBA, NHL, MLB (quand ça sera en place) et MLS »), so the NFL has its row on a TV's home, which shows
    // eight; elsewhere a country's league leads only when it is one of the five.
    val front = if (country in HOME_FIRST) home else home.filter { it in big }
    val leagues = (front + big + home + base.drop(5)).distinct()
    return PresetPlan(leagues, home.filter { it !in base })
}

/**
 * [p] with its leagues following its preset. On Custom they are the user's own list, kept apart
 * so that trying a preset and coming back to Custom gives it back.
 */
fun settlePreset(p: Prefs, feed: Feed?): Prefs = when {
    p.preset != CUSTOM -> presetLeagues(p.preset, feed, p.presetCountry).leagues.let { if (it == p.leagues) p else p.copy(leagues = it) }
    p.customLeagues != p.leagues -> p.copy(customLeagues = p.leagues)
    else -> p
}

/** What 0.10 and earlier picked on first run: a list still equal to it was never chosen. */
fun legacyDefault(lang: String, country: String): List<String> = when {
    country == "MX" -> listOf("ligamx", "laliga", "ucl")
    country == "AR" -> listOf("lpf", "laliga", "ucl")
    country == "BR" -> listOf("brasileirao", "ucl")
    country == "US" && lang == "es" -> listOf("ligamx", "mls")
    country == "US" -> listOf("mls", "epl", "ucl")
    else -> when (lang) {
        "fr" -> listOf("ligue1", "ucl", "top14")
        "de" -> listOf("bundesliga", "ucl")
        "es" -> listOf("laliga", "ucl")
        "it" -> listOf("seriea", "ucl")
        "pt" -> listOf("ligaportugal", "ucl")
        "th" -> listOf("thaileague", "epl", "ucl")
        "vi" -> listOf("vleague", "epl", "ucl")
        else -> listOf("epl", "ucl")
    }
}

/** How many games [leagues] had in the feed's last 7 days. */
fun gamesPerWeek(feed: Feed?, leagues: Collection<String>): Int {
    feed ?: return 0
    val since = feed.generated - 7 * 86400
    val keys = leagues.toSet()
    return feed.matches.count { it.league in keys && it.date >= since }
}
