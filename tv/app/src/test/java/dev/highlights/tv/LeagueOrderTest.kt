package dev.highlights.tv

import dev.highlights.tv.data.moveLeague
import org.junit.Assert.assertEquals
import org.junit.Test

class LeagueOrderTest {
    private val all = setOf("nba", "epl", "laliga", "ucl")

    @Test fun movesLeftAndRight() {
        val order = listOf("nba", "epl", "laliga", "ucl")
        assertEquals(listOf("nba", "laliga", "epl", "ucl"), moveLeague(order, all, "laliga", -1))
        assertEquals(listOf("epl", "nba", "laliga", "ucl"), moveLeague(order, all, "nba", 1))
    }

    @Test fun staysPutAtTheEnds() {
        val order = listOf("nba", "epl")
        assertEquals(order, moveLeague(order, all, "nba", -1))
        assertEquals(order, moveLeague(order, all, "epl", 1))
    }

    @Test fun skipsLeaguesTheFeedNoLongerLists() {
        // "old" is not shown: moving epl left swaps it with nba, "old" keeps its slot.
        val order = listOf("nba", "old", "epl")
        assertEquals(listOf("epl", "old", "nba"), moveLeague(order, all, "epl", -1))
    }
}
