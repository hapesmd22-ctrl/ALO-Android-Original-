from pathlib import Path

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build103 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

# Build27 already stores up to 250 encrypted memories and uses ranked retrieval
# in both Chat and Live. Replace only the existing ranker, keeping storage unchanged.
start_marker = "    private fun rankMemories(query: String, limit: Int = 12): List<String> {"
if main.count(start_marker) != 1:
    raise SystemExit("Build103 memory ranker: expected exactly one function")
start = main.index(start_marker)
end_marker = "\n    }"
end = main.index(end_marker, start) + len(end_marker)
new_ranker = """    private fun rankMemories(query: String, limit: Int = 12): List<String> {
        val all = memList().map { it.trim() }.filter { it.isNotBlank() }.distinct()
        if (all.isEmpty()) return emptyList()
        val cap = limit.coerceAtLeast(1)
        val q = query.lowercase(Locale.ROOT).trim()
            .replace('\\u200c'.toString(), "").replace('\\u200d'.toString(), "")
        val stopWords = setOf("আমি", "আমার", "আমাকে", "তুমি", "তোমার", "এই", "সেই", "এটা", "করে", "হবে", "আছে", "জন্য", "the", "and", "for", "with", "that", "this")
        fun words(value: String): Set<String> =
            Regex("[\\\\p{L}\\\\p{N}]+").findAll(value.lowercase(Locale.ROOT))
                .map { it.value }.filter { it.length > 1 && it !in stopWords }.toSet()
        val queryWords = words(q)
        if (queryWords.isEmpty()) return all.takeLast(cap)
        val families = mapOf(
            "profile" to setOf("নাম", "বয়স", "জন্ম", "ঠিকানা", "পড়াশোনা", "class", "name", "age"),
            "preference" to setOf("পছন্দ", "ভালোবাসি", "প্রিয়", "অপছন্দ", "রং", "খাবার", "voice", "theme"),
            "project" to setOf("অ্যাপ", "প্রজেক্ট", "ওয়েবসাইট", "apk", "build", "alo", "student", "app"),
            "routine" to setOf("প্রতিদিন", "সময়", "রুটিন", "কাজ", "পড়ি", "work", "daily", "schedule"),
            "people" to setOf("মা", "বাবা", "বোন", "বন্ধু", "পরিবার", "friend", "family")
        )
        fun matchedFamilies(tokens: Set<String>) = families.filterValues { family ->
            tokens.any { token -> family.any { token.contains(it) || it.contains(token) } }
        }.keys
        val queryFamilies = matchedFamilies(queryWords)
        val ranked = all.mapIndexed { index, memory ->
            val normalized = memory.lowercase(Locale.ROOT)
            val memoryWords = words(normalized)
            val overlap = queryWords.count { it in memoryWords }
            val coverage = overlap.toDouble() / queryWords.size
            val phrase = if (q.length >= 4 && normalized.contains(q)) 5.0 else 0.0
            val familyScore = queryFamilies.intersect(matchedFamilies(memoryWords)).size * 2.5
            val recency = (index + 1).toDouble() / all.size
            Triple(memory, phrase + overlap * 2.0 + coverage * 2.0 + familyScore + recency * 0.35, index)
        }.filter { it.second > 0.35 }
            .sortedWith(compareByDescending<Triple<String, Double, Int>> { it.second }.thenByDescending { it.third })
            .take(cap).map { it.first }
        return ranked.ifEmpty { all.takeLast(minOf(5, cap)) }
    }"""
main = main.substring(0, start) + new_ranker + main.substring(end)

# Match the exact punctuation in Build102's actual Shilpi persona instruction.
main = replace_once(
    main,
    "কোনো ফোন action, message send, publish বা destructive কাজের আগে ALO-এর আগের consent ও verification নিয়মই মানবে।",
    "আগের সংরক্ষিত স্মৃতি বর্তমান কথার সঙ্গে প্রাসঙ্গিক হলে স্বাভাবিকভাবে ব্যবহার করবে; একই তথ্য বারবার জিজ্ঞেস করবে না। পুরোনো স্মৃতি ও বর্তমান বক্তব্যে বিরোধ হলে বর্তমান বক্তব্যকে অগ্রাধিকার দিয়ে প্রয়োজনে নিশ্চিত হবে। ব্যবহারকারীর পছন্দ, সীমা ও সংশোধন ধারাবাহিকভাবে মানবে; অনুমানকে স্মৃতি হিসেবে উপস্থাপন করবে না। কোনো ফোন action, message send, publish বা destructive কাজের আগে ALO-এর আগের consent ও verification নিয়মই মানবে।",
    "Shilpi continuity guidance"
)

if gradle.count("versionCode = 113") != 1 or gradle.count('versionName = "102.0-Shilpi-Companion-Mode"') != 1:
    raise SystemExit("Build103 version anchor mismatch; refusing unsafe version update")
gradle = gradle.replace("versionCode = 113", "versionCode = 114", 1)
gradle = gradle.replace('versionName = "102.0-Shilpi-Companion-Mode"',
                        'versionName = "103.0-Long-Term-Memory-Personality"', 1)

MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
print("Build103 long-term memory retrieval and Shilpi continuity patch applied.")
