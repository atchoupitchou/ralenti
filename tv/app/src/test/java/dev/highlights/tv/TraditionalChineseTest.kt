package dev.highlights.tv

import dev.highlights.tv.data.AppLanguage
import dev.highlights.tv.data.pickLanguage
import dev.highlights.tv.ui.dayMonth
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.util.Locale

/** Traditional Chinese (zh-Hant): which locales read it, its dates, and its strings against the English ones. */
class TraditionalChineseTest {
    private fun l(tag: String) = Locale.forLanguageTag(tag)

    @Test fun taiwanAndHongKongReadItSimplifiedChineseReadsEnglish() {
        for (tag in listOf("zh-TW", "zh-HK", "zh-MO", "zh-Hant", "zh-Hant-TW", "zh-Hant-HK", "zh-Hant-CN"))
            assertEquals(tag, "zh-Hant", AppLanguage.codeOf(l(tag)))
        for (tag in listOf("zh", "zh-CN", "zh-SG", "zh-Hans", "zh-Hans-CN", "zh-Hans-HK", "zh-Hans-TW"))
            assertEquals(tag, null, AppLanguage.codeOf(l(tag)))
        assertTrue(AppLanguage.traditionalChinese(l("zh-TW")))
        assertFalse(AppLanguage.traditionalChinese(l("zh-CN")))
        assertFalse(AppLanguage.traditionalChinese(l("ja-JP")))
    }

    @Test fun theOtherLanguagesKeepTheirCodes() {
        assertEquals("pt-BR", AppLanguage.codeOf(l("pt-BR")))
        assertEquals("pt", AppLanguage.codeOf(l("pt-PT")))
        assertEquals("fr", AppLanguage.codeOf(l("fr-CA")))
        assertEquals("ja", AppLanguage.codeOf(l("ja-JP")))
        assertEquals(null, AppLanguage.codeOf(l("ko-KR")))
    }

    @Test fun itIsAChoiceWithItsOwnName() {
        assertTrue("zh-Hant" in AppLanguage.CHOICES)
        assertEquals("繁體中文", AppLanguage.NAMES["zh-Hant"])
        // The tag a chosen language is applied with gives the same code back.
        assertEquals("zh-Hant", AppLanguage.codeOf(l("zh-Hant")))
    }

    @Test fun aDayAndItsMonth() {
        val dec20 = 1797768000L  // 2026-12-20 12:00 UTC: the same day in every time zone a test runs in
        assertEquals("12月20日", dayMonth(dec20, l("zh-Hant-TW")))
        assertEquals("12月20日", dayMonth(dec20, l("zh-HK")))
    }

    @Test fun theChangelogFallsBackToEnglish() {
        val notes = mapOf("fr" to "français", "en" to "English")
        for (tag in listOf("zh-Hant", "zh-Hant-TW", "zh-TW", "zh-HK")) assertEquals("English", pickLanguage(notes, tag))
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
        val zh = read("values-b+zh+Hant")
        assertEquals(en.keys, zh.keys)
        for ((name, texts) in zh) {
            val english = en.getValue(name)
            if ("" !in texts) assertEquals("$name: Chinese has the one form", setOf("other"), texts.keys)
            for ((q, text) in texts) {
                assertEquals("$name: placeholders", placeholders(english[q] ?: english.getValue("other")), placeholders(text))
                assertFalse("$name: a bare apostrophe", Regex("""(?<!\\)'""").containsMatchIn(text))
            }
        }
    }
}
