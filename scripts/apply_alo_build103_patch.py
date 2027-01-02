from pathlib import Path

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
CORE = Path("app/src/main/java/com/alo/app/AloIntelligenceCore.kt")
GRADLE = Path("app/build.gradle.kts")

main = MAIN.read_text(encoding="utf-8")
core = CORE.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build103 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

# Build 27 already supplies encrypted, editable on-device memory. Improve retrieval
# without changing the persisted format or deleting/migrating any user records.
old_rank = '''    private fun rankMemories(query: String, limit: Int = 12): List<String> {
        val all = memList()
        if (all.isEmpty()) return emptyList()
        val q = query.lowercase(Locale.ROOT).trim()
        val tokens = Regex("[\\\\p{L}\\\\p{N}]+").findAll(q)
            .map { it.value }.filter { it.length > 1 }.toSet()
        if (tokens.isEmpty()) return all.takeLast(limit.coerceAtLeast(1))
        return all.mapIndexed { index, memory ->
            val normalized = memory.lowercase(Locale.ROOT)
            val words = Regex("[\\\\p{L}\\\\p{N}]+").findAll(normalized)
                .map { it.value }.filter { it.length > 1 }.toSet()
            val overlap = tokens.count { it in words }
            val phrase = if (q.length >= 4 && normalized.contains(q)) 10 else 0
            val coverage = if (tokens.isNotEmpty()) overlap * 3 else 0
            val recency = index.toFloat() / all.size.toFloat()
            Triple(memory, phrase + coverage, recency)
        }.filter { it.second > 0 }
            .sortedWith(compareByDescending<Triple<String, Int, Float>> { it.second }
                .thenByDescending { it.third })
            .take(limit.coerceAtLeast(1)).map { it.first }
            .ifEmpty { all.takeLast(minOf(5, limit.coerceAtLeast(1))) }
    }'''
new_rank = '''    private fun rankMemories(query: String, limit: Int = 12): List<String> =
        AloMemoryRelevance.rank(query, memList(), limit)
'''
main = replace_once(main, old_rank, new_rank, "ranked memory integration")

# Strengthen Shilpi continuity while keeping the existing companion boundaries.
old_persona = '''        "সব ALO Assistant ক্ষমতা, All-Agent, ফোন নিয়ন্ত্রণ, স্ক্রিন শেয়ার, ফাইল, অ্যাপ, মেসেজ প্রস্তুত, কাজের পরিকল্পনা ও অনুমতি-ভিত্তিক action অপরিবর্তিত থাকবে; রোমান্টিক কথোপকথন ও বাস্তব কাজ একই সেশনে করতে পারবে। " +
        "কোনো ফোন action, message send, publish বা destructive কাজের আগে ALO-এর আগের consent ও verification নিয়মই মানবে."'''
new_persona = '''        "সব ALO Assistant ক্ষমতা, All-Agent, ফোন নিয়ন্ত্রণ, স্ক্রিন শেয়ার, ফাইল, অ্যাপ, মেসেজ প্রস্তুত, কাজের পরিকল্পনা ও অনুমতি-ভিত্তিক action অপরিবর্তিত থাকবে; রোমান্টিক কথোপকথন ও বাস্তব কাজ একই সেশনে করতে পারবে। " +
        "আগের সংরক্ষিত স্মৃতি বর্তমান কথার সঙ্গে প্রাসঙ্গিক হলে স্বাভাবিকভাবে ব্যবহার করবে; একই তথ্য বারবার জিজ্ঞেস করবে না, তবে পুরোনো স্মৃতি ও বর্তমান বক্তব্যে বিরোধ হলে বর্তমান বক্তব্যকে অগ্রাধিকার দিয়ে প্রয়োজনে নিশ্চিত হবে। ব্যবহারকারীর পছন্দ, সীমা ও সংশোধন ধারাবাহিকভাবে মানবে; অনুমানকে স্মৃতি হিসেবে উপস্থাপন করবে না। " +
        "কোনো ফোন action, message send, publish বা destructive কাজের আগে ALO-এর আগের consent ও verification নিয়মই মানবে."'''
main = replace_once(main, old_persona, new_persona, "Shilpi continuity guidance")

# Add a query/category-aware relevance scorer. Existing memory strings and encryption
# remain backward compatible; ordering is only for prompt context.
marker = '''internal object AloInstructionPolicy {'''
addition = '''/**
 * Build103 long-term memory retrieval. Scores direct topic overlap, phrase matches,
 * semantic topic families and recency while leaving the encrypted stored records untouched.
 */
internal object AloMemoryRelevance {
    private val stopWords = setOf(
        "আমি", "আমার", "আমাকে", "আমরা", "তুমি", "তোমার", "তোমাকে", "এই", "সেই",
        "এটা", "ওটা", "করে", "করো", "হবে", "হয়েছে", "আছে", "ছিল", "জন্য",
        "the", "and", "for", "with", "that", "this", "you", "your", "from"
    )
    private val topicFamilies = mapOf(
        "profile" to setOf("নাম", "বয়স", "জন্ম", "ঠিকানা", "পড়াশোনা", "class", "name", "age"),
        "preference" to setOf("পছন্দ", "ভালোবাসি", "প্রিয়", "অপছন্দ", "রং", "খাবার", "voice", "theme"),
        "project" to setOf("অ্যাপ", "প্রজেক্ট", "ওয়েবসাইট", "apk", "build", "alo", "student", "app"),
        "routine" to setOf("প্রতিদিন", "সময়", "রুটিন", "কাজ", "পড়ি", "work", "daily", "schedule"),
        "people" to setOf("মা", "বাবা", "বোন", "বন্ধু", "পরিবার", "স্ত্রী", "স্বামী", "friend", "family")
    )

    fun rank(query: String, memories: List<String>, limit: Int = 12): List<String> {
        val cap = limit.coerceAtLeast(1)
        val all = memories.map { it.trim() }.filter { it.isNotBlank() }.distinct()
        if (all.isEmpty()) return emptyList()
        val q = normalize(query)
        val queryWords = tokens(q)
        if (queryWords.isEmpty()) return all.takeLast(cap)
        val queryFamilies = topicFamilies.filterValues { family ->
            queryWords.any { word -> family.any { word.contains(it) || it.contains(word) } }
        }.keys
        val scored = all.mapIndexed { index, memory ->
            val normalized = normalize(memory)
            val memoryWords = tokens(normalized)
            val overlap = queryWords.count { it in memoryWords }
            val coverage = if (queryWords.isEmpty()) 0.0 else overlap.toDouble() / queryWords.size
            val phrase = if (q.length >= 4 && normalized.contains(q)) 5.0 else 0.0
            val families = topicFamilies.filterValues { family ->
                memoryWords.any { word -> family.any { word.contains(it) || it.contains(word) } }
            }.keys
            val familyMatch = queryFamilies.intersect(families).size * 2.5
            val recency = (index + 1).toDouble() / all.size
            val score = phrase + overlap * 2.0 + coverage * 2.0 + familyMatch + recency * 0.35
            Triple(memory, score, index)
        }.filter { it.second > 0.35 }
            .sortedWith(compareByDescending<Triple<String, Double, Int>> { it.second }
                .thenByDescending { it.third })
            .take(cap).map { it.first }
        return scored.ifEmpty { all.takeLast(minOf(5, cap)) }
    }

    private fun normalize(value: String): String =
        value.lowercase(java.util.Locale.ROOT)
            .replace('\\u200c'.toString(), "")
            .replace('\\u200d'.toString(), "")
            .trim()

    private fun tokens(value: String): Set<String> =
        Regex("[\\\\p{L}\\\\p{N}]+").findAll(value)
            .map { it.value }.filter { it.length > 1 && it !in stopWords }.toSet()
}

'''
core = replace_once(core, marker, addition + marker, "memory relevance helper insertion")

if gradle.count("versionCode = 113") != 1 or gradle.count('versionName = "102.0-Shilpi-Companion-Mode"') != 1:
    raise SystemExit("Build103 version anchor mismatch; refusing unsafe version update")
gradle = gradle.replace("versionCode = 113", "versionCode = 114", 1)
gradle = gradle.replace('versionName = "102.0-Shilpi-Companion-Mode"',
                        'versionName = "103.0-Long-Term-Memory-Personality"', 1)

MAIN.write_text(main, encoding="utf-8")
CORE.write_text(core, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
print("Build103 memory relevance and Shilpi continuity patch applied.")
