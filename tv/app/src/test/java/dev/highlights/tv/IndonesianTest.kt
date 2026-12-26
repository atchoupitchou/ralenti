package dev.highlights.tv

import dev.highlights.tv.data.AppLanguage
import dev.highlights.tv.data.Prefs
import dev.highlights.tv.data.pickLanguage
import dev.highlights.tv.ui.dayMonth
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.util.Locale

/** Indonesian (id; « in » for Android before 15 and for the resources' folder): its code, its dates, its strings against the English ones. */
class IndonesianTest {
    private fun l(tag: String) = Locale.forLanguageTag(tag)

    @Test fun theOldCodeAndTheNewOneAreTheSameLanguage() {
        assertEquals("id", AppLanguage.modern("in"))
        assertEquals("id", AppLanguage.modern("id"))
        for (other in listOf("en", "fr", "it", "vi", "zh")) assertEquals(other, AppLanguage.modern(other))
        // Whatever this Java or Android gives for Indonesian's language (« in » before Java 17 and Android 15, « id » after).
        for (locale in listOf(l("id"), l("id-ID"), l("in"), l("in-ID"), Locale("in"), Locale("in", "ID"), Locale("id", "ID"))) {
            assertEquals(locale.toString(), "id", AppLanguage.languageOf(locale))
            assertEquals(locale.toString(), "id", AppLanguage.codeOf(locale))
        }
        assertEquals("it", AppLanguage.codeOf(l("it-IT")))
        assertEquals(null, AppLanguage.codeOf(l("ms-MY")))  // Malay is another language: English
    }

    @Test fun itIsAChoiceWithItsOwnName() {
        assertTrue("id" in AppLanguage.CHOICES)
        assertFalse("in" in AppLanguage.CHOICES)
        assertEquals("Bahasa Indonesia", AppLanguage.NAMES["id"])
        assertEquals(AppLanguage.ORDER.toSet(), AppLanguage.NAMES.keys)
    }

    @Test fun theHighlightsLanguageIsTheFeedsCode() {
        val before = Locale.getDefault()
        try {
            for (locale in listOf(l("id-ID"), Locale("in", "ID"))) {
                Locale.setDefault(locale)
                assertEquals("id", Prefs(feedUrl = "x").videoLang)
            }
        } finally {
            Locale.setDefault(before)
        }
    }

    @Test fun aDayAndItsMonth() {
        val dec20 = 1797768000L  // 2026-12-20 12:00 UTC: the same day in every time zone a test runs in
        assertEquals("20 Desember", dayMonth(dec20, l("id-ID")))
    }

    @Test fun theChangelogInIndonesian() {
        val notes = mapOf("fr" to "français", "en" to "English", "it" to "italiano", "id" to "Indonesia")
        for (tag in listOf("id", "id-ID", "in", "in-ID")) assertEquals(tag, "Indonesia", pickLanguage(notes, tag))
        assertEquals("italiano", pickLanguage(notes, "it-IT"))
        assertEquals("English", pickLanguage(notes - "id", "id-ID"))
        assertEquals("English", pickLanguage(notes - "id", "in-ID"))
    }

    // ---- strings.xml: the same names, the same placeholders, one plural form ----

    private val res = File("src/main/res")
    private val entry = Regex("""<(string|plurals) name="(\w+)"[^>]*>(.*?)</\1>""", RegexOption.DOT_MATCHES_ALL)
    private val item = Regex("""<item quantity="(\w+)">(.*?)</item>""", RegexOption.DOT_MATCHES_ALL)
    private val placeholder = Regex("""%(\d+\$)?[ds]|%%""")

    /** name → its texts (one for a string, one per quantity for a plural). */
    private fun read(dir: String): Map<String, Map<String, String>> =
        entry.findAll(File(res, "$dir/strings.xml").readText()).associate { m ->
            m.groupValues[2] to if (m.groupValues[1] == "string") mapOf("" to m.groupValues[3])
            else item.findAll(m.groupValues[3]).associate { it.groupValues[1] to it.groupValues[2] }
        }

    private fun placeholders(s: String) = placeholder.findAll(s).map { it.value }.sorted().toList()

    @Test fun everyStringIsThereWithItsPlaceholders() {
        assertTrue("run from tv/app", res.isDirectory)
        val en = read("values").filterKeys { it != "app_name" }  // translatable="false"
        val id = read("values-in")
        assertEquals(en.keys.toList(), id.keys.toList())  // the same names in the same order
        for ((name, texts) in id) {
            val english = en.getValue(name)
            if ("" !in texts) assertEquals("$name: Indonesian has the one form", setOf("other"), texts.keys)
            for ((q, text) in texts) {
                assertEquals("$name: placeholders", placeholders(english[q] ?: english.getValue("other")), placeholders(text))
                assertFalse("$name: a bare apostrophe", Regex("""(?<!\\)'""").containsMatchIn(text))
            }
        }
    }
}
