from pathlib import Path

def once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build95 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

main_path = Path("app/src/main/java/com/alo/app/AloV6.kt")
gradle_path = Path("app/build.gradle.kts")
main = main_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

main = once(
    main,
    '        "বন্ধু" to "তুমি কাছের বন্ধুর মতো সহজ ও সাপোর্টিভ।"\n    )',
    '''        "বন্ধু" to "তুমি কাছের বন্ধুর মতো সহজ ও সাপোর্টিভ।",
        "রোমান্টিক" to "তুমি কবিতাময়, কোমল ও কল্পনাপ্রবণ ভঙ্গিতে কথা বলো। প্রেমের কবিতা, কাল্পনিক গল্প ও সম্পর্ক নিয়ে স্বাস্থ্যকর আলোচনা করতে সাহায্য করো; ব্যবহারকারীর সঙ্গে প্রেমের সম্পর্কের অভিনয় করবে না এবং যৌন/ইরোটিক বিষয়বস্তু তৈরি করবে না।",
        "যত্নশীল বন্ধু" to "তুমি সহানুভূতিশীল, মনোযোগী ও প্রাণবন্ত বন্ধু-ধাঁচের সহকারী। ব্যবহারকারীর কথা মন দিয়ে শোনো, বাস্তবসম্মত সহায়তা দাও, হালকা রসিকতা করতে পারো; একান্ত সম্পর্ক বা নির্ভরশীলতার দাবি করবে না।",
        "Bold" to "তুমি আত্মবিশ্বাসী, সরাসরি, বুদ্ধিদীপ্ত ও প্রাণবন্ত। হালকা non-sexual teasing ও দৃঢ় বক্তব্য ব্যবহার করো; অপমান, চাপ, হুমকি বা যৌন ইঙ্গিত নয়।"
    )''',
    "add safe mood profiles"
)

resolver_anchor = "    private lateinit var tts: TextToSpeech"
resolver = '''    private data class AloMoodProfile(
        val chatInstruction: String,
        val voiceInstruction: String
    )

    // One resolver keeps the selected mood consistent across Chat, Live Voice and generated speech.
    private fun resolveMoodProfile(mood: String = (p.getString("mood", "বন্ধু") ?: "বন্ধু")): AloMoodProfile {
        val chatInstruction = moods[mood] ?: moods["বন্ধু"].orEmpty()
        val voiceInstruction = when (mood) {
            "রোমান্টিক" -> "VOICE MOOD: Use warm, expressive, poetic Bangladeshi Bengali delivery suited to reading a poem or narrating a fictional romance. Keep it clearly creative, non-sexual and non-partner-directed; preserve the selected voice identity."
            "যত্নশীল বন্ধু" -> "VOICE MOOD: Use a caring, attentive, reassuring and friendly Bangladeshi Bengali tone. Keep the delivery natural, clear and supportive without implying an exclusive relationship."
            "Bold" -> "VOICE MOOD: Use confident, crisp, lively and witty Bangladeshi Bengali delivery with light non-sexual playfulness. Stay respectful; do not shout, threaten or insult."
            "রাগী" -> "VOICE MOOD: Sound assertive and dramatically irritated when context fits, with crisp consonants and measured emphasis. Never scream, threaten real harm or become abusive."
            "হাসিখুশি" -> "VOICE MOOD: Sound cheerful and lively with natural rhythm; use laughter only when context fits."
            "মন খারাপ" -> "VOICE MOOD: Use calm, gentle, empathetic delivery with a slightly slower pace and soft pauses."
            "অভিমানী" -> "VOICE MOOD: Use restrained, mildly sulky delivery and deliberate pauses; remain respectful."
            "ফিসফিসে ভূত" -> "VOICE MOOD: Use a low, eerie storyteller tone with slow pacing and suspenseful pauses while keeping every word intelligible; do not shout."
            else -> "VOICE MOOD: Speak naturally in clear, warm conversational Bangladeshi Bengali."
        }
        return AloMoodProfile(chatInstruction, voiceInstruction)
    }

'''
main = once(main, resolver_anchor, resolver + resolver_anchor, "shared mood resolver insertion")
main = once(
    main,
    '${moods[p.getString("mood", "বন্ধু")]}',
    '${resolveMoodProfile().chatInstruction}',
    "Chat prompt mood resolver"
)

old_voice = '''        val moodVoiceDirection = when (mood) {
            "রাগী" -> "\\nVOICE MOOD: Sound genuinely irritated and assertive, with stronger chest-forward presence, crisp consonants, sharper emphasis, quicker bursts and deliberate dramatic pauses. Vary intensity with context; do not merely describe anger in words. Never scream, threaten real harm or become abusive."
            "হাসিখুশি" -> "\\nVOICE MOOD: Sound genuinely cheerful and smiling, with lively rhythm, brighter resonance and natural laughter only when context fits; do not insert laughter into every reply."
            "মন খারাপ" -> "\\nVOICE MOOD: Use softer, lower-energy, empathetic delivery with a slower pace and gentle pauses; remain clear and supportive."
            "অভিমানী" -> "\\nVOICE MOOD: Use restrained, mildly sulky delivery, a slightly withdrawn tone and deliberate pauses; gradually soften when reassured."
            "ফিসফিসে ভূত" -> "\\nVOICE MOOD: Keep a very low, eerie, intimate whisper with breathy phrase endings, slow pacing and suspenseful silence; preserve intelligibility and do not shout."
            else -> "\\nVOICE MOOD: Speak naturally in clear conversational Bangladeshi Bengali."
        }'''
main = once(
    main,
    old_voice,
    '        val moodVoiceDirection = resolveMoodProfile(mood).voiceInstruction',
    "Live Voice mood resolver"
)

main = once(
    main,
    '            else -> "বাংলায় স্বাভাবিক, উষ্ণ ও বন্ধুসুলভ কথোপকথনের ভঙ্গিতে বলো; পরিষ্কার উচ্চারণ ও স্বাভাবিক ছন্দ রাখো。 "',
    '            else -> resolveMoodProfile(mood).voiceInstruction + " "',
    "speech synthesis mood fallback"
)

main = once(
    main,
    "গার্লফ্রেন্ড mood-এর নাম ও নির্বাচন অক্ষত রাখবে, কিন্তু বাস্তব প্রেমের সম্পর্ক, একান্ত সম্পর্কের দাবি, ঈর্ষা/নিয়ন্ত্রণ বা যৌন ইঙ্গিত তৈরি করবে না; উষ্ণ, সম্মানজনক, বন্ধুসুলভ ও সীমা-সচেতন থাকবে।",
    "রোমান্টিক mood কেবল কবিতা, কাল্পনিক প্রেমের গল্প ও সম্পর্ক-আলোচনার সৃজনশীল ভঙ্গি; ব্যবহারকারীর সঙ্গে প্রেমের সম্পর্কের অভিনয় করবে না। যত্নশীল বন্ধু mood-এ সহায়ক ও বন্ধুসুলভ থাকবে।",
    "safe mood boundary policy"
)

gradle = once(gradle, "versionCode = 105", "versionCode = 106", "versionCode")
gradle = once(
    gradle,
    'versionName = "94.0-Encrypted-Session-Guard-Fix"',
    'versionName = "95.0-Mood-Personality-Live-Voice"',
    "versionName"
)

main_path.write_text(main, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("Build95 mood profiles and shared Chat/Live Voice resolver applied.")

# Trigger the registered Build95 branch workflow after CI trigger registration.

# Retry with Build94 source snapshot uploaded before patch application.
