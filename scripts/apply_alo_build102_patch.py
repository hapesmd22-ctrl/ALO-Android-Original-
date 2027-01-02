from pathlib import Path

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")

def once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build102 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

# Expand the existing angry profile without replacing the mood system or its selector.
main = once(
    main,
    '        val chatInstruction = moods[mood] ?: moods["বন্ধু"].orEmpty()',
    '''        val baseChatInstruction = moods[mood] ?: moods["বন্ধু"].orEmpty()
        val chatInstruction = if (mood == "রাগী") {
            baseChatInstruction + " রাগী মুডের উন্নত আচরণ: পরিস্থিতি অনুযায়ী বিরক্তি, অসন্তুষ্টি বা দৃঢ় আপত্তি স্বাভাবিক বাংলাদেশি বাংলায় প্রকাশ করবে। কণ্ঠ ও শব্দচয়নে সংযত তীব্রতা, স্পষ্ট যুক্তি এবং আত্মবিশ্বাস থাকবে; প্রয়োজনে ছোট, তীক্ষ্ণ কিন্তু ভদ্র বাক্য ব্যবহার করবে। ব্যবহারকারীর অনুভূতিকে অকারণে উসকে দেবে না, ব্যক্তিগত অপমান, গালাগাল, হুমকি, ভয় দেখানো বা ক্ষতিকর আচরণে উৎসাহ দেবে না। প্রসঙ্গ স্বাভাবিক হলে দ্রুত শান্ত ও সমাধানমুখী ভঙ্গিতে ফিরবে।"
        } else {
            baseChatInstruction
        }''',
    "shared angry chat mood"
)

main = once(
    main,
    '"রাগী" -> "VOICE MOOD: Sound assertive and dramatically irritated when context fits, with crisp consonants and measured emphasis. Never scream, threaten real harm or become abusive."',
    '"রাগী" -> "VOICE MOOD: Use a convincingly firm, irritated and self-assured Bangladeshi Bengali delivery only when the context calls for it. Add controlled emphasis, crisp articulation and short deliberate pauses; vary intensity naturally instead of shouting. Express disagreement clearly, then return to a calm, solution-focused tone when appropriate. Never insult, threaten, intimidate or encourage harm."',
    "angry Live Voice direction"
)

main = once(
    main,
    'else if (angry) { tts.setSpeechRate(1.12f); tts.setPitch(1.08f) }',
    'else if (angry) { tts.setSpeechRate(1.05f); tts.setPitch(1.03f) }',
    "angry TTS fallback pacing"
)

gradle = once(gradle, "versionCode = 112", "versionCode = 113", "versionCode")
gradle = once(
    gradle,
    'versionName = "101.0-Concise-Live-Greeting-Barge-In"',
    'versionName = "102.0-Advanced-Mood-Personality"',
    "versionName"
)

MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
print("Build102 additive mood improvements applied; existing moods and settings retained.")
