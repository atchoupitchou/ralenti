package dev.highlights.tv.data

/**
 * The clubs' badges (the user via UX, 14 Dec 2026: « oui, sigle d'usage et pastille A »): the feed gives, beside each
 * league's teams, [code, name, abbreviation, background, text, ring] (backend/highlights/badges.py, from scope's
 * perimetre/clubs/pastilles.json; the contrast is settled there). /web and /tv read the same fields.
 */
data class Badge(val text: String, val bg: Long?, val fg: Long?, val ring: Long? = fg)  // bg/fg null: the old roundel, coloured from the name

object Badges {
    private val HEX = Regex("#[0-9A-Fa-f]{6}")
    @Volatile private var byKey: Map<String, Badge> = emptyMap()  // "league|code"

    private fun argb(hex: String): Long = 0xFF000000L or hex.substring(1).toLong(16)

    /** Called with each feed loaded (cache or network). */
    fun load(feed: Feed) {
        val out = HashMap<String, Badge>()
        for (lg in feed.leagues) for (t in lg.teams) {
            if (t.size >= 5 && t[2].length in 1..5 && HEX.matches(t[3]) && HEX.matches(t[4])) {
                // The ring is the club's colour, decorative: no contrast rule (UX); absent, the text's colour.
                val ring = t.getOrNull(5)?.takeIf { HEX.matches(it) } ?: t[4]
                out["${lg.key}|${t[0]}"] = Badge(t[2], argb(t[3]), argb(t[4]), argb(ring))
            }
        }
        byKey = out
    }

    /** The badge of a match's home (0) or away (1) team. A club missing from the table keeps the old roundel,
     * with the feed's code (« LOSC », « PHI ») rather than three letters made from its name. */
    fun of(m: Match, side: Int): Badge {
        // An MMA night's own entry: the league's letters (« UFC », « OKT », « CW » as /web), not « U33 » made of « UFC 335 ».
        if (m.isNight) return Badge(mapOf("oktagon" to "OKT", "cagewarriors" to "CW")[m.league] ?: m.league.uppercase().take(4), null, null)
        val code = m.teams.getOrNull(side)
        code?.let { byKey["${m.league}|$it"] }?.let { return it }
        val name = if (side == 0) m.home else m.away
        val text = code?.substringAfter(':')?.takeIf { it.length in 1..5 } ?: dev.highlights.tv.ui.teamAbbrev(name)
        return Badge(text, null, null)
    }
}
