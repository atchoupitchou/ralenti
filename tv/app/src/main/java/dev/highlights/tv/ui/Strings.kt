package dev.highlights.tv.ui

import android.content.Context
import dev.highlights.tv.R
import dev.highlights.tv.data.Region
import dev.highlights.tv.data.flag
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale

/** Texts built from data, in the TV's language (res/values-xx/strings.xml). */

fun Context.fmtLabel(f: String): String = getString(
    when (f) {
        "short" -> R.string.fmt_short
        "condensed" -> R.string.fmt_condensed
        else -> R.string.fmt_extended
    }
)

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
    val shown = allowed.take(8).joinToString(" ") { flag(it) } + if (allowed.size > 8) " +${allowed.size - 8}" else ""
    return " · " + getString(R.string.available_in, shown)
}

fun Context.countryName(cc: String): String = when (cc) {
    "LATAM" -> getString(R.string.latam)
    "INT" -> getString(R.string.intl)
    else -> Locale("", cc).getDisplayCountry(Locale.getDefault())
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
        else -> SimpleDateFormat("EEEE d MMMM", Locale.getDefault()).format(day.time)
            .replaceFirstChar { it.titlecase(Locale.getDefault()) }
    }
}
