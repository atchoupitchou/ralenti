package dev.highlights.tv

import dev.highlights.tv.data.presetLeagues
import org.junit.Assert.assertEquals
import org.junit.Test

class PresetsTest {
    @Test fun countryLeagueAmongTheBigFiveComesFirst() {
        val p = presetLeagues("essential", null, "FR")
        // the country's league first, its cup right after the big five (the user, 19 Dec 2026)
        assertEquals(listOf("ligue1", "epl", "laliga", "seriea", "bundesliga", "cdf", "ucl"), p.leagues)
        assertEquals(listOf("cdf"), p.added)
        assertEquals(listOf("thaileague"), presetLeagues("essential", null, "TH").added)
    }

    @Test fun countryLeagueInThePresetMovesAfterTheBigFive() {
        val p = presetLeagues("scout", null, "MX")
        assertEquals(listOf("epl", "laliga", "seriea", "bundesliga", "ligue1", "ligamx", "ucl", "eredivisie"), p.leagues.take(8))
        assertEquals(emptyList<String>(), p.added)
    }

    @Test fun noCountryLeague() {
        assertEquals(listOf("epl", "laliga", "seriea", "bundesliga", "ligue1", "ucl"), presetLeagues("essential", null, "KR").leagues)
    }
}
