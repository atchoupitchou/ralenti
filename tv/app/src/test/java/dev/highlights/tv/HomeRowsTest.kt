package dev.highlights.tv

import dev.highlights.tv.data.HomeRows
import org.junit.Assert.assertEquals
import org.junit.Test

class HomeRowsTest {
    @Test fun upToSevenActiveEachGetARow() {
        val p = HomeRows.plan((1..9).toList()) { it <= 7 }
        assertEquals((1..7).toList(), p.rows)
        assertEquals(emptyList<Int>(), p.others)
    }
    @Test fun fromEightOnSixRowsAndTheRestAsTiles() {
        val p = HomeRows.plan((1..30).toList()) { it % 3 != 0 }
        assertEquals(listOf(1, 2, 4, 5, 7, 8), p.rows)
        assertEquals(listOf(10, 11, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26, 28, 29), p.others)
    }
    @Test fun keepsRailOrderAndDropsInactive() {
        val p = HomeRows.plan(listOf("ucl", "epl", "nba")) { it != "epl" }
        assertEquals(listOf("ucl", "nba"), p.rows)
    }
}
