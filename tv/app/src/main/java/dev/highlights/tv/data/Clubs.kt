package dev.highlights.tv.data

import java.util.Calendar

/** The club filter: a game passes when one of its two clubs is picked (or the league has no filter). */
fun Match.passes(clubs: Map<String, Set<String>>): Boolean {
    val picked = clubs[league] ?: return true
    return teams.isEmpty() || teams.any { it in picked }  // feeds older than the filter: shown
}

/** Picking or unpicking one club; back to "all" (no entry) once every club is picked. */
fun toggleClub(clubs: Map<String, Set<String>>, league: League, key: String): Map<String, Set<String>> {
    val all = league.teams.map { it[0] }.toSet()
    val now = clubs[league.key] ?: all
    val next = if (key in now) now - key else now + key
    return if (next.containsAll(all)) clubs - league.key else clubs + (league.key to next)
}

/** What a league's games are grouped by: their round, else the week (Tuesday to Monday, so a
 *  weekend round and its Monday game stay together). Same key = same group. */
fun groupKey(m: Match): String {
    val r = m.round
    return when {
        m.event != null -> "night-${m.event.name}-${m.kickoff}"  // MMA: the night stands for the round
        r?.series != null -> "series-${r.stage}-${r.series}"
        r?.stage != null -> "stage-${r.stage}-${r.md ?: ""}"
        r?.cup != null -> "stage-${r.cup}-"  // a national cup's early round
        r?.week != null -> "week-${r.week}"
        r?.md != null -> "md-${r.md}"
        else -> "from-${weekStart(m.playedAt)}"
    }
}

/**
 * A league's games (newest first) of its latest round only: the home screen's row. Games without
 * a round that came out since that round began stay with it (football-data.org misses a few).
 */
fun <T> latestRound(items: List<Pair<Match, T>>): List<Pair<Match, T>> {
    val first = items.firstOrNull() ?: return items
    val key = groupKey(first.first)
    // MMA: the last night in its card's order, then the nights before (UX: the UFC posts three videos a night,
    // the row would be nearly empty); a night's bouts come out one by one for two weeks, byTier puts them back.
    if (first.first.event != null) return byTier(items).take(MMA_ROW)
    val since = items.filter { groupKey(it.first) == key }.minOf { it.first.date }
    return items.filter { it.first.date >= since }
}

/** How many MMA bouts a home row holds, the last night first. */
const val MMA_ROW = 15

/** A round's games with the top tier first (the Nations League's A, then B, C, D), newest first in each. */
fun <T> byTier(items: List<Pair<Match, T>>): List<Pair<Match, T>> =
    items.sortedWith(compareBy<Pair<Match, T>> { it.first.round?.tier ?: "~" }  // none: last
        // MMA: the latest night first; in a night the card's order, the main event first, and before it the
        // videos of the whole night.
        .thenByDescending { if (it.first.event != null) it.first.kickoff ?: 0L else 0L }
        .thenBy { it.first.event?.let { e -> if (e.night) 0 else e.order ?: 99 } ?: 0 })

/** Start of the Tuesday-to-Monday week holding this time, local midnight, in epoch seconds. */
fun weekStart(epochSec: Long): Long {
    val c = Calendar.getInstance().apply {
        timeInMillis = epochSec * 1000
        set(Calendar.HOUR_OF_DAY, 0); set(Calendar.MINUTE, 0); set(Calendar.SECOND, 0); set(Calendar.MILLISECOND, 0)
    }
    val back = (c.get(Calendar.DAY_OF_WEEK) - Calendar.TUESDAY + 7) % 7
    c.add(Calendar.DAY_OF_YEAR, -back)
    return c.timeInMillis / 1000
}
