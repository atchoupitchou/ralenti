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
    "scout" to listOf("epl", "laliga", "seriea", "bundesliga", "ligue1", "eredivisie", "ligaportugal", "superlig",
        "ucl", "uel", "uecl", "unl", "saudi", "mls", "ligamx", "brasileirao", "lpf"),
)

private val BUILT_IN_HOME = mapOf(
    "GB" to listOf("epl"), "ES" to listOf("laliga"), "IT" to listOf("seriea"), "DE" to listOf("bundesliga"),
    "FR" to listOf("ligue1", "top14"), "TH" to listOf("thaileague"), "VN" to listOf("vleague"),
    "MX" to listOf("ligamx"), "US" to listOf("mls"), "CA" to listOf("mls"), "BR" to listOf("brasileirao"),
    "AR" to listOf("lpf"), "PT" to listOf("ligaportugal"), "NL" to listOf("eredivisie"),
    "TR" to listOf("superlig"), "SA" to listOf("saudi"),
)

/** [leagues]: the home rows in order. [added]: the country's leagues the preset itself lacks. */
class PresetPlan(val leagues: List<String>, val added: List<String>)

/** The device's country, which picks the league added to Essential and Scout. */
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
    val front = home.filter { it in big }
    val leagues = (front + big + home + base.drop(5)).distinct()
    return PresetPlan(leagues, home.filter { it !in base })
}

/** [p] with its leagues following its preset (unchanged when the list is the user's own). */
fun settlePreset(p: Prefs, feed: Feed?): Prefs =
    if (p.preset == CUSTOM) p else presetLeagues(p.preset, feed).leagues.let { if (it == p.leagues) p else p.copy(leagues = it) }

/** How many games [leagues] had in the feed's last 7 days. */
fun gamesPerWeek(feed: Feed?, leagues: Collection<String>): Int {
    feed ?: return 0
    val since = feed.generated - 7 * 86400
    val keys = leagues.toSet()
    return feed.matches.count { it.league in keys && it.date >= since }
}
