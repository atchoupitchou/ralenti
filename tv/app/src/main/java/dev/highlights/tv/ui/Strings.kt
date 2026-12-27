package dev.highlights.tv.ui

import android.content.Context
import dev.highlights.tv.R
import dev.highlights.tv.data.AppLanguage
import dev.highlights.tv.data.Region
import dev.highlights.tv.data.flag
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale

/** Texts built from data, in the TV's language (res/values-xx/strings.xml). */

/** Under this length, outside football, a version is « Le résumé court »; from it, « Le résumé long » (the user, 17 Dec 2026). */
const val LONG_FROM = 10 * 60

/** A version's name. Football: « Les buts », « Le résumé », « Le match condensé », from the feed's format.
 *  Every other sport has no goals to show: « Le résumé court » under ten minutes, « Le résumé long » from
 *  ten, and « Le match condensé » stays. Without a length, the feed's format decides. */
fun Context.fmtLabel(f: String, dur: Int? = null, football: Boolean = true): String = getString(
    when {
        f == "condensed" -> R.string.fmt_condensed
        f == "full" -> R.string.fmt_full  // MMA: « Le combat entier »
        !football -> if (dur?.let { it < LONG_FROM } ?: (f == "short")) R.string.fmt_hl_short else R.string.fmt_hl_long
        f == "short" -> R.string.fmt_short
        else -> R.string.fmt_extended
    }
)

/** Football, or a league the feed does not know: the football words. */
fun dev.highlights.tv.data.Feed.football(league: String): Boolean =
    (leagues.find { it.key == league }?.sport ?: "football") == "football"

fun Context.ago(epochSec: Long, nowMs: Long = System.currentTimeMillis()): String {
    val h = ((nowMs / 1000 - epochSec) / 3600).toInt()
    return when {
        h < 1 -> getString(R.string.just_now)
        h < 24 -> getString(R.string.hours_ago, h)
        else -> resources.getQuantityString(R.plurals.days_ago, h / 24, h / 24)
    }
}

/** " · available in 🇫🇷 🇧🇪 +3", or "" when the video isn't limited to a list of countries. */
fun Context.whereAvailable(region: Region?): String {
    val allowed = region?.allowed ?: return ""
    if (allowed.isEmpty()) return " · " + getString(R.string.nowhere)
    // « 🇺🇸 seulement », or « visible dans 🇧🇫 🇧🇮 … +19 »: never a colon before a lone flag (UX).
    if (allowed.size == 1) return " · " + getString(R.string.available_only, flag(allowed[0]))
    val shown = allowed.take(8).joinToString(" ") { flag(it) } + if (allowed.size > 8) " +${allowed.size - 8}" else ""
    return " · " + getString(R.string.available_in, shown)
}

/** "en France", "in den USA"… from assets/country_in.json (shared with the web app), in the app's language. */
private var countryIn: org.json.JSONObject? = null

fun Context.inCountry(cc: String): String? {
    val all = countryIn ?: runCatching {
        org.json.JSONObject(assets.open("country_in.json").bufferedReader().use { it.readText() })
    }.getOrNull()?.also { countryIn = it } ?: return null
    val loc = Locale.getDefault()
    // Chinese is one table, « zh-Hant », and only for a Traditional Chinese locale (zh-CN reads the app in English).
    val keys = if (loc.language == "zh") listOfNotNull("zh-Hant".takeIf { AppLanguage.traditionalChinese(loc) })
        else AppLanguage.languageOf(loc).let { listOf("$it-${loc.country}", it) }
    return keys
        .firstNotNullOfOrNull { all.optJSONObject(it)?.optString(cc)?.takeIf { s -> s.isNotEmpty() } }
}

/** "Indisponible en France"; a country without its form: "Indisponible · 🇦🇪 AE"; unknown: "Indisponible ici". */
/** « 9 870 vues », « 120 k vues », « 1,2 M de vues »: whole under 10 000, then the short form
 *  (as on /tv and /web, UX's words); millions take their own string (fr, es, it, pt say « de »). */
fun Context.viewsLabel(n: Long): String {
    val loc = dev.highlights.tv.data.digitsLocale()
    // Italian stays whole up to the million (« 120.000 visualizzazioni », as YouTube writes it).
    val whole = if (loc.language == "it") 1_000_000 else 10_000
    val num = if (n >= whole && android.os.Build.VERSION.SDK_INT >= 24)
        android.icu.text.CompactDecimalFormat.getInstance(loc, android.icu.text.CompactDecimalFormat.CompactStyle.SHORT).format(n)
    else java.text.NumberFormat.getIntegerInstance(loc).format(n)
    return if (n >= 1_000_000) getString(R.string.views_millions, num)
    else resources.getQuantityString(R.plurals.views, n.toInt(), num)
}

fun Context.notIn(cc: String?): String = when {
    cc == null -> getString(R.string.not_here)
    else -> inCountry(cc)?.let { getString(R.string.not_in_place, it) } ?: getString(R.string.not_in_code, "${flag(cc)} $cc")
}

fun Context.countryName(cc: String): String = when (cc) {
    "LATAM" -> getString(R.string.latam)
    "INT" -> getString(R.string.intl)
    // Android's Chinese names for these two are the long official ones (« 中國香港特別行政區 »): the usual ones, as the match pages.
    "HK", "MO" -> if (AppLanguage.traditionalChinese()) (if (cc == "HK") "香港" else "澳門") else Locale("", cc).getDisplayCountry(Locale.getDefault())
    else -> Locale("", cc).getDisplayCountry(Locale.getDefault())
}

/** Traditional Chinese week days, Sunday first (Calendar.DAY_OF_WEEK - 1): « 週六 », as the match pages. */
private val ZH_DAYS = listOf("週日", "週一", "週二", "週三", "週四", "週五", "週六")
private fun zhDay(d: java.util.Date) = ZH_DAYS[Calendar.getInstance().apply { time = d }.get(Calendar.DAY_OF_WEEK) - 1]

/**
 * When a game was played, in each country's usual short form, in the device's time zone:
 * fr "DIM 6/12 17h30", de "SO 6.12. 17:30", es/it "DOM 6/12 17:30", pt "DOM 6/12 17h30",
 * vi "CN 6/12 17h30", th "อา. 6/12 17:30", ja "12/6 (日) 17:30", zh-Hant "週日 12/6 17:30", id "MIN 6/12 17.30", en-US "SUN 12/6 5:30 PM", else "SUN 6/12 17:30".
 * Without a known kick-off, the day the first highlights came out, without the time.
 */
/** League names the feed gives in English, said in the app's language (« Open d'Australie », UX). */
private val LEAGUE_NAMES = mapOf("ao" to R.string.league_ao)

/** [s] with the league names of [LEAGUE_NAMES] in the app's language: once, for every screen. */
fun Context.localized(s: dev.highlights.tv.UiState): dev.highlights.tv.UiState {
    val f = s.allFeed?.takeIf { f -> f.leagues.any { it.key in LEAGUE_NAMES } } ?: return s
    return s.copy(allFeed = f.copy(leagues = f.leagues.map { lg -> LEAGUE_NAMES[lg.key]?.let { lg.copy(name = getString(it)) } ?: lg }))
}

/** What a card says of its game beside the day: tennis's round and draw, MMA's night and weight class. */
fun Context.gameLine(m: dev.highlights.tv.data.Match): String? = tennisLine(m) ?: mmaLine(m)

/** An MMA bout's night and weight class, « UFC 335 · Poids légers »; for the night's own entry, « La soirée ». */
const val MMA_LINE = 28

fun Context.mmaLine(m: dev.highlights.tv.data.Match, league: String? = null, night: Boolean = true, card: Boolean = false): String? {
    val e = m.event ?: return null
    if (e.night) return getString(R.string.mma_night)
    val weight = when (e.weight) {
        "ATOMWEIGHT" -> R.string.w_atomweight; "STRAWWEIGHT" -> R.string.w_strawweight
        "FLYWEIGHT" -> R.string.w_flyweight; "BANTAMWEIGHT" -> R.string.w_bantamweight
        "FEATHERWEIGHT" -> R.string.w_featherweight; "LIGHTWEIGHT" -> R.string.w_lightweight
        "WELTERWEIGHT" -> R.string.w_welterweight; "MIDDLEWEIGHT" -> R.string.w_middleweight
        "LIGHT_HEAVYWEIGHT" -> R.string.w_light_heavyweight; "HEAVYWEIGHT" -> R.string.w_heavyweight
        "CATCHWEIGHT" -> R.string.w_catchweight; else -> null
    }
    // night = false: under a row that already names the night (a league's view), the weight class alone (UX).
    val w = weight?.let(::getString)
    val name = nightName(e.name, league)
    // Under a card ([card]) the line holds 28 letters: past that the French class loses « Poids », « Fight Night ·
    // Mi-lourds » (UX); the screens with room keep the whole class.
    val shortW = if (card && night && w != null && name.length + 3 + w.length > MMA_LINE && w.startsWith("Poids "))
        w.removePrefix("Poids ").replaceFirstChar(Char::uppercase) else w
    return listOfNotNull("\u2068$name\u2069".takeIf { night }, shortW).joinToString(" · ").ifEmpty { null }
}

/** A night's name where space is short: « UFC Fight Night: Adesanya vs. Kopylov » is « UFC Fight Night » (the
 *  card's title names the two), and « Fight Night » in a row of the league [league] (« UFC » is said already; a
 *  numbered night keeps its whole name, « UFC 335 », « PFL MENA 12 »). */
fun nightName(name: String, league: String? = null): String {
    val head = name.substringBefore(":").trim()
    val rest = league?.let { head.removePrefix("$it ").takeIf { r -> r != head } } ?: return head
    return if (rest.none(Char::isDigit) && rest.contains(' ')) rest else head
}

/** A tennis game's round and draw, « Quart de finale · Dames »: the cards' line, where the channel would be (UX). */
fun Context.tennisLine(m: dev.highlights.tv.data.Match): String? {
    val draw = when (m.draw) { "MS" -> R.string.draw_ms; "WS" -> R.string.draw_ws; else -> return null }
    val round = when (m.round?.stage) {
        "LAST_128" -> R.string.tennis_round_last_128; "LAST_64" -> R.string.tennis_round_last_64
        "LAST_32" -> R.string.tennis_round_last_32; "LAST_16" -> R.string.tennis_round_last_16
        "QUARTER_FINALS" -> R.string.tennis_round_quarter_finals; "SEMI_FINALS" -> R.string.tennis_round_semi_finals
        "FINAL" -> R.string.tennis_round_final; else -> null
    }
    return listOfNotNull(round?.let(::getString), getString(draw)).joinToString(" · ")
}

fun Context.matchDate(m: dev.highlights.tv.data.Match): String {
    val loc = dev.highlights.tv.data.digitsLocale()
    val at = java.util.Date((m.kickoff ?: m.date) * 1000)
    val dow = Calendar.getInstance().apply { time = at }.get(Calendar.DAY_OF_WEEK)  // Sunday = 1
    fun f(pattern: String, l: Locale = loc) = SimpleDateFormat(pattern, l).format(at)
    fun abbr(l: Locale) = f("EEE", l).trimEnd('.').uppercase(l)
    val us = loc.language == "en" && loc.country == "US"
    // Simplified Chinese reads the app in English: its dates too.
    val (day, date, time) = when (AppLanguage.languageOf(loc).takeUnless { it == "zh" && !AppLanguage.traditionalChinese(loc) }) {
        "fr" -> Triple(abbr(loc), f("d/M"), f("H'h'mm"))
        "de" -> Triple(abbr(loc), f("d.M."), f("H:mm"))
        "es", "it" -> Triple(abbr(loc), f("d/M"), f("H:mm"))
        "pt" -> Triple(abbr(loc), f("d/M"), f("H'h'mm"))
        "vi" -> Triple(if (dow == Calendar.SUNDAY) "CN" else "T$dow", f("d/M"), f("H'h'mm"))
        "th" -> Triple(listOf("อา.", "จ.", "อ.", "พ.", "พฤ.", "ศ.", "ส.")[dow - 1], f("d/M"), f("H:mm"))
        "ja" -> Triple(f("M/d"), "(" + f("E") + ")", f("H:mm"))  // 12/6(日) 17:30
        "zh" -> Triple(ZH_DAYS[dow - 1], f("M/d"), f("H:mm"))  // 週六 12/20 20:45: the month first, as Taiwan writes it
        "nl" -> Triple(abbr(loc), f("d/M"), f("H:mm"))  // ZO 6/12 20:45
        "ar" -> Triple(f("EEEE"), f("d/M"), f("H:mm"))  // الأربعاء 9/12 21:00: Arabic has no short day names
        "tr" -> Triple(abbr(loc), f("d.M"), f("H:mm"))  // PAZ 6.12 20:45
        "id" -> Triple(abbr(loc), f("d/M"), f("H.mm"))  // MIN 6/12 20.45: Indonesia writes the time with a dot
        // Greek capitals drop their accents: ΚΥΡ, not ΚΥΡ with a tonos.
        "el" -> Triple(java.text.Normalizer.normalize(abbr(loc), java.text.Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}"), ""), f("d/M"), f("H:mm"))
        else -> Triple(abbr(Locale.ENGLISH), if (us) f("M/d") else f("d/M"),
            if (us) f("h:mm a", Locale.US) else f("H:mm"))
    }
    // MMA: the night's day, the pages give no hour.
    return if (m.kickoff == null || m.event != null) "$day $date" else "$day $date $time"
}

/** "Today", "Yesterday", else "Wednesday 3 December" in the TV's language. */
fun Context.dayLabel(epochSec: Long): String {
    val day = Calendar.getInstance().apply { timeInMillis = epochSec * 1000 }
    val today = Calendar.getInstance()
    val yesterday = Calendar.getInstance().apply { add(Calendar.DAY_OF_YEAR, -1) }
    fun same(a: Calendar, b: Calendar) = a.get(Calendar.YEAR) == b.get(Calendar.YEAR) &&
        a.get(Calendar.DAY_OF_YEAR) == b.get(Calendar.DAY_OF_YEAR)
    return when {
        same(day, today) -> getString(R.string.today)
        same(day, yesterday) -> getString(R.string.yesterday)
        AppLanguage.traditionalChinese() -> SimpleDateFormat("M月d日", Locale.ROOT).format(day.time) + " " + zhDay(day.time)  // 12月20日 週六
        else -> SimpleDateFormat("EEEE d MMMM", dev.highlights.tv.data.digitsLocale()).format(day.time)
            .replaceFirstChar { it.titlecase(Locale.getDefault()) }
    }
}

/** The NFL counts weeks, not matchdays: its « md » reads « Week 15 » (as /web and /tv). */
fun weeksForMatchdays(league: dev.highlights.tv.data.League?) = league?.sport == "american_football"

/** "Matchday 13", "League phase · Matchday 5", "First round · Celtics – Heat", "Week of 1 December", "Week 15". */
fun Context.roundLabel(m: dev.highlights.tv.data.Match, league: dev.highlights.tv.data.League?): String {
    // MMA: the night and its day, « UFC 335 · SAM 12/12 », « Fight Night · SAM 5/12 » (UX: the whole bill would
    // repeat the names of the card below).
    m.event?.let { return nightName(it.name, league?.name) + " · " + matchDate(m) }
    val r = m.round
    val md = r?.md?.let { getString(if (weeksForMatchdays(league)) R.string.round_week else R.string.round_md, it) }
    val stage = r?.stage?.let { s ->
        when (s) {
            "LEAGUE_STAGE" -> R.string.stage_league_stage
            "PLAYOFFS" -> R.string.stage_playoffs
            "LAST_16" -> R.string.stage_last_16
            "QUARTER_FINALS" -> R.string.stage_quarter_finals
            "SEMI_FINALS" -> R.string.stage_semi_finals
            "FINAL" -> R.string.stage_final
            "PLAY_IN" -> R.string.stage_play_in
            "FIRST_ROUND" -> R.string.stage_first_round
            "CONF_SEMIS" -> R.string.stage_conf_semis
            "CONF_FINALS" -> R.string.stage_conf_finals
            "FINALS" -> R.string.stage_finals
            "WILD_CARD" -> R.string.stage_wild_card  // the NFL's play-offs
            "DIVISIONAL" -> R.string.stage_divisional
            "CONFERENCE" -> R.string.stage_conference
            "SUPER_BOWL" -> R.string.stage_super_bowl
            else -> null
        }?.let(::getString) ?: s
    } ?: r?.cup?.let { c ->  // a national cup before its round of 16: « 32es de finale », « 2e tour »
        when {
            c == "LAST_64" -> getString(R.string.stage_last_64)
            c == "LAST_32" -> getString(R.string.stage_last_32)
            c == "PRELIMINARY" -> getString(R.string.stage_preliminary)
            c.startsWith("ROUND_") -> c.removePrefix("ROUND_").toIntOrNull()?.let { if (it == 1) getString(R.string.stage_round_1) else getString(R.string.stage_round_n, it) }
            else -> null
        }
    }
    val names = league?.teams.orEmpty().associate { it[0] to it[1] }
    val series = r?.series?.split("-")?.joinToString(" – ") { names[it] ?: it }
    return when {
        stage != null -> listOfNotNull(stage, md, series).joinToString(" · ")
        r?.week != null -> getString(R.string.round_week, r.week)
        md != null -> md
        else -> getString(R.string.round_week_of, dayMonth(dev.highlights.tv.data.weekStart(m.playedAt)))
    }
}

/** "All teams", "3 of 18", for the club filter's button. */
fun Context.clubsSummary(league: dev.highlights.tv.data.League, clubs: Map<String, Set<String>>): String {
    val picked = clubs[league.key] ?: return getString(R.string.clubs)
    return getString(R.string.clubs) + " · " + getString(R.string.clubs_count, picked.size, league.teams.size)
}

/** "1 December"; in French the first of the month is "1er décembre"; in Traditional Chinese « 12月1日 ». */
fun dayMonth(epochSec: Long, locale: Locale = dev.highlights.tv.data.digitsLocale()): String {
    val d = java.util.Date(epochSec * 1000)
    val c = Calendar.getInstance().apply { time = d }
    return if (AppLanguage.traditionalChinese(locale)) SimpleDateFormat("M月d日", Locale.ROOT).format(d)
    else if (locale.language == "fr" && c.get(Calendar.DAY_OF_MONTH) == 1)
        "1er " + SimpleDateFormat("MMMM", locale).format(d)
    else SimpleDateFormat("d MMMM", locale).format(d)
}

/** « Home vs Away » with each team isolated: in Arabic the home team then reads first, on the right, as on the
 *  match pages (the user, 14 Dec 2026); left to right nothing changes (UX). In Arabic the line opens with a
 *  right-to-left mark: Compose takes the direction from the first strong letter outside the isolates, and « vs »
 *  would turn the line left to right, the home team on the left. */
/** The NBA writes the visitor first, « Lakers @ Timberwolves », as its thumbnails do (the user, 17 Dec 2026):
 *  the other way round reads as the fixture upside down. The NHL and the NFL as it (20 Dec 2026). Every other
 *  competition keeps home, then away. */
fun awayFirst(m: dev.highlights.tv.data.Match) = m.league in dev.highlights.tv.data.NORTH_AMERICA

/** A game's two sides in the order they are written: 0 is the home side, 1 the visitor (Badges.of). */
fun sides(m: dev.highlights.tv.data.Match) = if (awayFirst(m)) listOf(1, 0) else listOf(0, 1)

/** « PSG vs Lyon », « Lakers @ Timberwolves »; short: the names the cards use. */
fun versus(m: dev.highlights.tv.data.Match, sep: String = "vs", short: Boolean = false): String {
    if (m.isNight) return (if (arabic()) "\u200f" else "") + "\u2068${m.home}\u2069"  // a night: its name alone
    val h = if (short) m.homeShort else m.home
    val a = if (short) m.awayShort else m.away
    return if (awayFirst(m)) versus(a, h, "@") else versus(h, a, sep)
}

fun versus(home: String, away: String, sep: String = "vs") =
    (if (arabic()) "\u200f" else "") + "\u2068$home\u2069 $sep \u2068$away\u2069"
