package dev.highlights.tv

import dev.highlights.tv.data.Updater.newer
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class UpdaterTest {
    @Test fun numbers() {
        assertTrue(newer("0.10.0", "0.9.1"))
        assertFalse(newer("0.9.1", "0.10.0"))
        assertFalse(newer("0.11.0", "0.11.0"))
    }

    @Test fun testVersionsComeBeforeTheirPublicOne() {
        assertTrue(newer("0.12.0-test.1", "0.11.0"))
        assertTrue(newer("0.12.0-test.2", "0.12.0-test.1"))
        assertTrue(newer("0.12.0-test.10", "0.12.0-test.9"))
        assertTrue(newer("0.12.0", "0.12.0-test.3"))
        assertFalse(newer("0.12.0-test.3", "0.12.0"))
        assertFalse(newer("0.11.0", "0.12.0-test.1"))
    }

    @Test fun otherSuffixesAreIgnored() {
        assertFalse(newer("0.11.0", "0.11.0-debug"))
        assertFalse(newer("0.11.0-debug", "0.11.0"))
    }
}
