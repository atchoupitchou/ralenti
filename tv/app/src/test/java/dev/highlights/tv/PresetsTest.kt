package dev.highlights.tv

import dev.highlights.tv.data.presetLeagues
import org.junit.Assert.assertEquals
import org.junit.Test

class PresetsTest {
    @Test fun countryLeagueAmongTheBigFiveComesFirst() {
        val p = presetLeagues("essential", null, "FR")
        assertEquals(listOf("ligue1", "epl", "laliga", "seriea", "bundesliga", "top14", "ucl"), p.leagues)
        assertEquals(listOf("top14"), p.added)
    }

    @Test fun countryLeagueInThePresetMovesAfterTheBigFive() {
        val p = presetLeagues("scout", null, "MX")
        assertEquals(listOf("epl", "laliga", "seriea", "bundesliga", "ligue1", "ligamx", "ucl", "eredivisie"), p.leagues.take(8))
        assertEquals(emptyList<String>(), p.added)
    }

    @Test fun noCountryLeague() {
        assertEquals(listOf("epl", "laliga", "seriea", "bundesliga", "ligue1", "ucl"), presetLeagues("essential", null, "JP").leagues)
    }
}
