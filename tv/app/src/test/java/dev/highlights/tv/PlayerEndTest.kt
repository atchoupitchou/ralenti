package dev.highlights.tv

import dev.highlights.tv.data.Match
import dev.highlights.tv.data.Video
import dev.highlights.tv.ui.EndCard
import dev.highlights.tv.ui.endNotToMiss
import dev.highlights.tv.ui.endRows
import dev.highlights.tv.ui.endSameDay
import dev.highlights.tv.ui.languageName
import dev.highlights.tv.ui.rateLabel
import org.junit.Assert.assertEquals
import org.junit.Test

/** The end of a video: two rows, what follows first, no game twice (the user, 22 Dec 2026). */
class PlayerEndTest {
    private fun match(id: String) = Match(id, "seriea", "A", "B", 0L, emptyList())
    private val video = Video("abcdefghijk", "dazn", "t", "fr", "extended", 0L)
    private fun card(id: String) = EndCard(match(id), video, "Serie A")

    @Test fun `the same day first, and no game shows twice`() {
        val rows = endRows(listOf(card("n"), card("a"), card("b")), listOf(card("a"), card("x"), card("n")))
        assertEquals(listOf("n", "a", "b"), rows[0].cards.map { it.match.id })
        assertEquals(true, rows[0].sameDay)
        assertEquals(listOf("x"), rows[1].cards.map { it.match.id })
    }

    @Test fun `an empty row is left out, and four cards at most`() {
        val rows = endRows(emptyList(), (1..6).map { card("m$it") })
        assertEquals(1, rows.size)
        assertEquals(false, rows[0].sameDay)
        assertEquals(4, rows[0].cards.size)
        assertEquals(emptyList<Any>(), endRows(emptyList(), emptyList()))
    }

    @Test fun `not to miss, two games of one league at most, unless there is nothing else`() {
        fun of(id: String, league: String) = EndCard(Match(id, league, "A", "B", 0L, emptyList()), video, league)
        val nba = (1..5).map { of("n$it", "nba") }
        assertEquals(listOf("n1", "n2", "e1", "s1"), endRows(emptyList(), nba + of("e1", "epl") + of("s1", "seriea"))[0].cards.map { it.match.id })
        assertEquals(listOf("n1", "n2", "e1", "n3"), endRows(emptyList(), nba + of("e1", "epl"))[0].cards.map { it.match.id })
    }

    @Test fun `the same day, the league just watched, then the followed ones, then the others`() {
        val games = listOf(Match("o", "nba", "A", "B", 0L, emptyList()), Match("f", "epl", "A", "B", 0L, emptyList()), match("s"))
        assertEquals(listOf("s", "f", "o"), endSameDay(games, "seriea") { it.league == "epl" }.map { it.id })
    }

    @Test fun `not to miss, by the note then by the views`() {
        fun game(id: String, note: Int, views: Long) = Match(id, "seriea", "A", "B", 0L, listOf(video.copy(views = views)), note = note)
        val games = listOf(game("dull", 0, 900), game("good", 2, 10), game("best", 3, 1), game("seen", 2, 50))
        assertEquals(listOf("best", "seen", "good", "dull"), endNotToMiss(games).map { it.id })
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

    @Test fun aReplacedVersionNamesItsChannels() {
        val dazn = dev.highlights.tv.data.SourceInfo(name = "DAZN France", short = "DAZN FR", country = "FR")
        val serie = dev.highlights.tv.data.SourceInfo(name = "Serie A", country = "IT")
        assertEquals(listOf("Serie A", "DAZN FR"), dev.highlights.tv.ui.otherVersionNames(serie, dazn))
        assertEquals(listOf("Serie A"), dev.highlights.tv.ui.otherVersionNames(serie, serie))
        assertEquals(emptyList<String>(), dev.highlights.tv.ui.otherVersionNames(null, dazn))
    }

    @Test fun `a game is of the day of its kick-off, not of its video`() {
        // The EFL posts about 1 a.m.: Saturday's game, Sunday's video.
        val game = Match("g", "championship", "A", "B", 1_798_329_660L, emptyList(), kickoff = 1_798_288_200L)
        assertEquals(1_798_288_200L, game.playedAt)
        assertEquals(0L, match("m").playedAt)
    }

    @Test fun `back after a chain leads to the page of the game just watched`() {
        val home = dev.highlights.tv.ui.Screen.Home
        fun page(id: String) = dev.highlights.tv.ui.Screen.MatchDetail(id)
        fun player(id: String, chained: Boolean) = dev.highlights.tv.ui.Screen.Player(id, "v", chained)
        val first = player("a", false)
        assertEquals(listOf(home, page("a")), dev.highlights.tv.ui.afterPlayer(listOf(home, page("a"), first), first, "a"))
        val second = player("b", true)
        assertEquals(listOf(home, page("b")), dev.highlights.tv.ui.afterPlayer(listOf(home, page("a"), second), second, "b"))
        assertEquals(listOf(home, page("b")), dev.highlights.tv.ui.afterPlayer(listOf(home, second), second, "b"))
    }
}
