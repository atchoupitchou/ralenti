package dev.highlights.tv.data

/**
 * Track A (UX, the user's yes, 10 Dec 2026): which followed competitions get a row on the home screen.
 * Active = a game in the last 7 days (the game's date). Rail order, never by date. At most 8 rows in all,
 * "Latest" included: up to 7 active competitions each get a row; from 8 on, the first 6 keep theirs and
 * the rest become tiles in one last row.
 */
object HomeRows {
    const val WEEK = 7 * 86_400L
    const val MAX_ROWS = 8

    data class Plan<T>(val rows: List<T>, val others: List<T>)

    fun <T> plan(followed: List<T>, active: (T) -> Boolean): Plan<T> {
        val on = followed.filter(active)
        return if (on.size <= MAX_ROWS - 1) Plan(on, emptyList())
        else Plan(on.take(MAX_ROWS - 2), on.drop(MAX_ROWS - 2))
    }
}
