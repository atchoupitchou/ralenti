package dev.highlights.tv.data

/** Where a competition is played, for the league pickers: a continent, then a flag. */
enum class Continent { Europe, Americas, MiddleEast, Asia, World }

class Place(val region: Continent, val flag: String)

private const val ENGLAND = "🏴󠁧󠁢󠁥󠁮󠁧󠁿"
private const val SCOTLAND = "🏴󠁧󠁢󠁳󠁣󠁴󠁿"

private val PLACES = mapOf(
    "epl" to Place(Continent.Europe, ENGLAND),
    "championship" to Place(Continent.Europe, ENGLAND),
    "scotprem" to Place(Continent.Europe, SCOTLAND),
    "laliga" to Place(Continent.Europe, flag("ES")),
    "seriea" to Place(Continent.Europe, flag("IT")),
    "bundesliga" to Place(Continent.Europe, flag("DE")),
    "ligue1" to Place(Continent.Europe, flag("FR")),
    "eredivisie" to Place(Continent.Europe, flag("NL")),
    "ligaportugal" to Place(Continent.Europe, flag("PT")),
    "superlig" to Place(Continent.Europe, flag("TR")),
    "proleague" to Place(Continent.Europe, flag("BE")),
    "gsl" to Place(Continent.Europe, flag("GR")),
    "ucl" to Place(Continent.Europe, flag("EU")),
    "uel" to Place(Continent.Europe, flag("EU")),
    "uecl" to Place(Continent.Europe, flag("EU")),
    "unl" to Place(Continent.Europe, flag("EU")),
    "betclicelite" to Place(Continent.Europe, flag("FR")),
    "euroleague" to Place(Continent.Europe, flag("EU")),
    "top14" to Place(Continent.Europe, flag("FR")),
    "championscup" to Place(Continent.Europe, flag("EU")),
    "challengecup" to Place(Continent.Europe, flag("EU")),
    "sixnations" to Place(Continent.Europe, "🌍"),  // England, Scotland, Wales are outside the EU (the user, 14 Dec 2026: « oui, mets un globe pour le Six Nations »)
    "nba" to Place(Continent.Americas, flag("US")),
    "nhl" to Place(Continent.Americas, flag("US")),
    "nfl" to Place(Continent.Americas, flag("US")),
    "mls" to Place(Continent.Americas, flag("US")),
    "ligamx" to Place(Continent.Americas, flag("MX")),
    "lpf" to Place(Continent.Americas, flag("AR")),
    "brasileirao" to Place(Continent.Americas, flag("BR")),
    "saudi" to Place(Continent.MiddleEast, flag("SA")),
    "j1" to Place(Continent.Asia, flag("JP")),
    "thaileague" to Place(Continent.Asia, flag("TH")),
    "vleague" to Place(Continent.Asia, flag("VN")),
    "idsl" to Place(Continent.Asia, flag("ID")),
    "aseancup" to Place(Continent.Asia, "🌏"),
    "nationschamp" to Place(Continent.World, "🌍"),
)

fun placeOf(league: String): Place = PLACES[league] ?: Place(Continent.World, "🌍")

private val AMERICAS = setOf("US", "CA", "MX", "BR", "AR", "CO", "CL", "PE", "UY", "PY", "BO", "EC", "VE",
    "CR", "PA", "GT", "HN", "SV", "NI", "DO", "CU", "PR", "JM")
private val ASIA = setOf("TH", "VN", "SA", "AE", "QA", "KW", "BH", "OM", "JO", "ID", "MY", "SG", "PH", "KH",
    "LA", "MM", "JP", "KR", "CN", "TW", "HK", "IN", "PK", "BD", "AU", "NZ")

/** The continents in the pickers' order: the device's own first, the world-wide competitions last. */
fun regionOrder(country: String = java.util.Locale.getDefault().country): List<Continent> {
    val home = when (country.uppercase()) {
        in AMERICAS -> Continent.Americas
        in ASIA -> Continent.Asia
        else -> Continent.Europe
    }
    return listOf(home) + listOf(Continent.Europe, Continent.Americas, Continent.MiddleEast, Continent.Asia).filter { it != home } + Continent.World
}

/** The leagues of one sport, grouped by continent in [regionOrder]. */
fun byRegion(leagues: List<League>): List<Pair<Continent, List<League>>> {
    val groups = leagues.groupBy { placeOf(it.key).region }
    return regionOrder().mapNotNull { r -> groups[r]?.let { r to it } }
}
