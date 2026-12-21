package dev.highlights.tv

import dev.highlights.tv.data.Match
import dev.highlights.tv.data.Video
import dev.highlights.tv.ui.EndCard
import dev.highlights.tv.ui.endRows
import dev.highlights.tv.ui.languageName
import dev.highlights.tv.ui.rateLabel
import org.junit.Assert.assertEquals
import org.junit.Test

/** The end of a video: two rows, what follows first, no game twice (the user, 22 Dec 2026). */
class PlayerEndTest {
    private fun match(id: String) = Match(id, "seriea", "A", "B", 0L, emptyList())
    private val video = Video("abcdefghijk", "dazn", "t", "fr", "extended", 0L)
    private fun card(id: String) = EndCard(match(id), video, "Serie A")

    @Test fun `what follows comes first, and no game shows twice`() {
        val rows = endRows(Triple(match("n"), video, null), listOf(card("a"), card("n"), card("b")),
            listOf(card("a"), card("x"), card("n")), league = { "Serie A" })
        assertEquals(listOf("n", "a", "b"), rows[0].cards.map { it.match.id })
        assertEquals(true, rows[0].sameDay)
        assertEquals(listOf("x"), rows[1].cards.map { it.match.id })
    }

    @Test fun `an empty row is left out, and four cards at most`() {
        val rows = endRows(null, emptyList(), (1..6).map { card("m$it") }, league = { "" })
        assertEquals(1, rows.size)
        assertEquals(false, rows[0].sameDay)
        assertEquals(4, rows[0].cards.size)
        assertEquals(emptyList<Any>(), endRows(null, emptyList(), emptyList()) { "" })
    }

    @Test fun `a rate reads without needless zeros`() {
        java.util.Locale.setDefault(java.util.Locale.ENGLISH)
        assertEquals("1×", rateLabel(1.0))
        assertEquals("1.25×", rateLabel(1.25))
        java.util.Locale.setDefault(java.util.Locale.FRENCH)
        assertEquals("0,5×", rateLabel(0.5))
    }

    @Test fun `a language reads in the app's own`() {
        java.util.Locale.setDefault(java.util.Locale.FRENCH)
        assertEquals("Anglais", languageName("en", "English"))
        assertEquals("Italien", languageName("it", null))
        assertEquals("Xx", languageName("xx", "Xx"))
    }
}
