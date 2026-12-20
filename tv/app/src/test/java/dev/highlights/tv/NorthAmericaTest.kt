package dev.highlights.tv

import dev.highlights.tv.data.League
import dev.highlights.tv.data.Match
import dev.highlights.tv.data.northAmerica
import dev.highlights.tv.data.presetLeagues
import dev.highlights.tv.ui.awayFirst
import dev.highlights.tv.ui.sportEmoji
import dev.highlights.tv.ui.weeksForMatchdays
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** The NHL and the NFL beside the NBA (the user, 20 Dec 2026: « oui, un groupe Amérique du Nord »). */
class NorthAmericaTest {
    @Test fun oneGroupInItsOrderWhateverTheFeedsOrder() {
        val keys = listOf("nfl", "epl", "nba", "euroleague", "nhl")
        assertEquals(listOf("nba", "nhl", "nfl"), northAmerica(keys) { it })
    }

    @Test fun theNbaAloneStaysWithBasketball() {
        // a feed without the NHL and the NFL (before their publication): no group, the picker as it was
        assertEquals(emptyList<String>(), northAmerica(listOf("nba", "epl", "euroleague")) { it })
    }

    @Test fun homeLeaguesOfTheUnitedStatesAndCanada() {
        for (country in listOf("US", "CA"))
            assertEquals(listOf("nfl", "nba", "nhl", "mls"), presetLeagues("essential", null, country).added)
    }

    @Test fun theirOwnLeaguesBeforeTheBigFive() {
        for (country in listOf("US", "CA"))
            assertEquals(listOf("nfl", "nba", "nhl", "mls", "epl"), presetLeagues("essential", null, country).leagues.take(5))
        assertEquals("ligue1", presetLeagues("essential", null, "FR").leagues.first())
        assertEquals("epl", presetLeagues("essential", null, "TH").leagues.first())
    }

    @Test fun visitorsFirst() {
        fun game(league: String) = Match(id = "x", league = league, home = "A", away = "B", date = 0, videos = emptyList())
        assertTrue(listOf("nba", "nhl", "nfl").all { awayFirst(game(it)) })
        assertFalse(awayFirst(game("mls")))
    }

    @Test fun theNflCountsWeeks() {
        assertTrue(weeksForMatchdays(League("nfl", "NFL", "american_football", "#013369")))
        assertFalse(weeksForMatchdays(League("epl", "Premier League", "football", "#3D195B")))
        assertFalse(weeksForMatchdays(null))
    }

    @Test fun sportMarks() {
        assertEquals(listOf("🏒", "🏈", "🏀", "⚽"), listOf("hockey", "american_football", "basketball", null).map(::sportEmoji))
    }
}
