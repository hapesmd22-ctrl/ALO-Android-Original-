package com.alo.app

import java.util.Locale

/** Deterministic local helpers used before any AI-generated command is executed. */
internal object AloInputNormalizer {
    private val banglaDigits = "০১২৩৪৫৬৭৮৯"
    private val asciiDigits = "0123456789"

    fun normalize(raw: String): String {
        val digits = buildString(raw.length) {
            raw.forEach { c ->
                val index = banglaDigits.indexOf(c)
                append(if (index >= 0) asciiDigits[index] else c)
            }
        }
        return digits
            .replace('\u200c'.toString(), "")
            .replace('\u200d'.toString(), "")
            .replace(Regex("[\\t\\r ]+"), " ")
            .replace(Regex("\\s+([,;.!?।])"), "$1")
            .replace(Regex("([,;.!?।]){2,}"), "$1")
            .trim()
    }

    fun splitSteps(raw: String): List<String> {
        val normalized = normalize(raw)
        if (normalized.isBlank()) return emptyList()
        val pieces = normalized.split(Regex("(?i)\\s*(?:;|\\n|,\\s*(?=তারপর|এরপর)|\\bতারপর\\b|\\bএরপর\\b|এবং তারপর)\\s*"))
            .map { it.trim(' ', ',', '।', ';') }
            .filter { it.isNotBlank() }
        return if (pieces.isEmpty()) listOf(normalized) else pieces
    }
}

internal object AloNavigationResolver {
    private val aliases = mapOf(
        "home" to "home", "হোম" to "home", "বাড়ি" to "home", "মূল পৃষ্ঠা" to "home",
        "chat" to "chat", "চ্যাট" to "chat", "কথোপকথন" to "chat",
        "history" to "history", "হিস্ট্রি" to "history", "ইতিহাস" to "history",
        "settings" to "settings", "সেটিংস" to "settings", "সেটিং" to "settings",
        "voices" to "voices", "voice" to "voices", "ভয়েস" to "voices", "কণ্ঠ" to "voices",
        "permissions" to "permissions", "permission" to "permissions", "অনুমতি" to "permissions",
        "studio" to "studio", "creator studio" to "studio", "ক্রিয়েটর স্টুডিও" to "studio", "স্টুডিও" to "studio",
        "videos" to "videos", "video gallery" to "videos", "ভিডিও" to "videos", "ভিডিও গ্যালারি" to "videos",
        "office" to "office", "লাইভ অফিস" to "office", "অফিস" to "office",
        "auth" to "auth", "login" to "auth", "লগইন" to "auth"
    )

    fun resolve(raw: String): String? {
        val key = AloInputNormalizer.normalize(raw).lowercase(Locale.ROOT)
        return aliases[key]
    }
}

internal object AloVoiceCandidateSelector {
    data class Selection(
        val text: String?,
        val confidence: Float?,
        val requiresConfirmation: Boolean,
        val reason: String
    )

    private val riskyWords = listOf("পাঠাও", "পাঠিয়ে দাও", "মুছে দাও", "ডিলিট", "কিনে দাও", "পেমেন্ট", "টাকা", "কল করো", "send", "delete", "buy", "pay", "call")

    fun select(candidates: List<String>, scores: FloatArray?): Selection {
        val cleaned = candidates.map { AloInputNormalizer.normalize(it) }.filter { it.isNotBlank() }.distinct()
        if (cleaned.isEmpty()) return Selection(null, null, true, "কোনো পরিষ্কার শব্দ শনাক্ত হয়নি")
        val ranked = cleaned.mapIndexed { _, value ->
            val originalIndex = candidates.indexOfFirst { AloInputNormalizer.normalize(it) == value }
            val score = scores?.getOrNull(originalIndex)?.takeIf { it >= 0f && it <= 1f }
            Triple(value, score, originalIndex)
        }.sortedWith(compareByDescending<Triple<String, Float?, Int>> { it.second ?: if (it.third == 0) 0.5f else 0.0f }.thenBy { it.third })
        val best = ranked.first()
        val score = best.second
        val ambiguousCandidates = ranked.drop(1).any { !similar(best.first, it.first) }
        val risky = riskyWords.any { best.first.contains(it, ignoreCase = true) }
        val secondScore = ranked.getOrNull(1)?.second
        val lowConfidence = score != null && score < 0.48f
        val riskyUncertain = risky && (score == null || score < 0.78f)
        val noScoreDisagreement = score == null && cleaned.size > 1 && ambiguousCandidates
        val nearTieDisagreement = ambiguousCandidates && score != null && secondScore != null && (score - secondScore) < 0.12f
        val confirm = lowConfidence || riskyUncertain || noScoreDisagreement || nearTieDisagreement
        val reason = when {
            lowConfidence -> "ভয়েস শনাক্তকরণের নির্ভরযোগ্যতা কম"
            riskyUncertain -> "গুরুত্বপূর্ণ নির্দেশের শব্দ নিশ্চিত নয়"
            noScoreDisagreement || nearTieDisagreement -> "ভয়েসের বিকল্প ফলগুলো একে অপরের সঙ্গে মেলেনি"
            else -> "নির্দেশ শনাক্ত হয়েছে"
        }
        return Selection(best.first, score, confirm, reason)
    }

    private fun similar(a: String, b: String): Boolean {
        val x = a.lowercase(Locale.ROOT).replace(Regex("[^\\p{L}\\p{N}]"), "")
        val y = b.lowercase(Locale.ROOT).replace(Regex("[^\\p{L}\\p{N}]"), "")
        if (x == y) return true
        if (x.isBlank() || y.isBlank()) return false
        val shorter = minOf(x.length, y.length).toFloat()
        val longer = maxOf(x.length, y.length).toFloat()
        return shorter / longer >= 0.82f && (x.contains(y) || y.contains(x))
    }
}

/** Compact prompt-only continuity excerpt from the already-persisted chat history. */
internal object AloConversationContext {
    fun prompt(recent: List<Pair<String, String>>): String {
        val items = recent.takeLast(6).mapNotNull { (role, raw) ->
            val text = AloInputNormalizer.normalize(raw).take(180)
            if (text.isBlank()) null else (if (role == "user") "ব্যবহারকারী" else "ALO") + ": " + text
        }
        if (items.isEmpty()) return ""
        return "\n\nসীমিত কথোপকথন-ধারাবাহিকতা (শুধু বর্তমান নির্দেশ বুঝতে দরকার হলে ব্যবহার করবে; পুরোনো বাক্য হুবহু পুনরাবৃত্তি করবে না):\n" + items.joinToString("\n")
    }
}

internal object AloInstructionPolicy {
    const val CHAT = """
নির্দেশনা নির্ভুলতা নীতি:
- ব্যবহারকারীর বাক্যকে আগে উদ্দেশ্য, লক্ষ্য, সময়, ব্যক্তি/অ্যাপ এবং সীমাবদ্ধতায় ভাগ করে বোঝো; শব্দের সরল মিল দেখে কাজ চালিও না।
- বাংলা, কথ্য বাংলা, বাংলা-ইংরেজি মিশ্র বাক্য, বাংলা সংখ্যা এবং সমার্থক শব্দ একই অর্থে ব্যবহৃত হলে প্রসঙ্গ অনুযায়ী বোঝো।
- “ওটা/সেটা/আগেরটা/ওখানে” ধরনের রেফারেন্সের লক্ষ্য প্রসঙ্গ থেকে নিশ্চিত না হলে একটি নির্দিষ্ট প্রশ্ন করো।
- একাধিক কাজ থাকলে ধাপগুলো ক্রমানুসারে সাজাও; এক ধাপের ফল যাচাই না করে তার ওপর নির্ভরশীল পরের ধাপ চালিও না।
- ভুল বা অনিশ্চিত ভয়েস ট্রান্সক্রিপশন থেকে কোনো গুরুত্বপূর্ণ কাজ অনুমান করে করো না।
- স্ক্রিন বদলানোর কমান্ডে সঠিক স্ক্রিন/লক্ষ্য নির্দিষ্ট করো; অজানা স্ক্রিনে fallback করে ভুল জায়গায় পাঠিও না।
- কাজের ফল SUCCESS, PARTIAL বা FAILED হিসেবে সত্যভাবে জানাও। শুধু কমান্ড পাঠানো বা বাটন চাপা সম্পন্ন হওয়ার প্রমাণ নয়।
- টাকা, বার্তা পাঠানো, কল, কেনাকাটা, মোছা বা প্রকাশের আগে স্পষ্ট নিশ্চিতকরণ নাও।
"""

    const val LIVE = """

ALO COMMAND RELIABILITY POLICY:
1. Understand the user's intent, not just matching keywords. Prefer natural Bangladeshi Bengali and Bengali-English mixed speech.
2. Resolve references such as “ওটা”, “সেটা”, “আগেরটা” only when the target is unambiguous from recent context; otherwise ask one concise clarification.
3. For multiple requested actions, create an ordered plan and execute one atomic action at a time. Wait for each tool result, then inspect the screen again before the next dependent action.
4. Never issue multiple phone actions concurrently. Do not repeat a command merely because its result is delayed or uncertain.
5. Use only visible screen labels for clicks. Never guess coordinates, button names, app identity, or a destination screen.
6. Before important or externally visible actions, obtain explicit confirmation. If the user has not confirmed, stop before the final action.
7. A tool dispatch is not proof of completion. Verify the resulting screen/state. Report SUCCESS only with observable evidence; otherwise report PARTIAL or FAILED and explain what remains.
8. Keep the current conversation coherent. Use the compact continuity notes only when relevant; do not quote or repeat them.
"""
}
