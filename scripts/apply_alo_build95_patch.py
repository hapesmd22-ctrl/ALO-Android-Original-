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

voice_start = main.index("        val moodVoiceDirection = when (mood) {")
voice_end = main.index("        val instruction = baseInstruction", voice_start)
old_voice = main[voice_start:voice_end].rstrip("\n")
main = once(
    main,
    old_voice,
    '''        val moodVoiceDirection = when (mood) {
            "রোমান্টিক" -> "VOICE MOOD: Use warm, expressive, poetic Bangladeshi Bengali delivery suited to reading a poem or narrating a fictional romance. Keep it clearly creative, non-sexual and non-partner-directed; preserve the selected voice identity."
            "যত্নশীল বন্ধু" -> "VOICE MOOD: Use a caring, attentive, reassuring and friendly Bangladeshi Bengali tone. Keep the delivery natural, clear and supportive without implying an exclusive relationship."
            "Bold" -> "VOICE MOOD: Use confident, crisp, lively and witty Bangladeshi Bengali delivery with light non-sexual playfulness. Stay respectful; do not shout, threaten or insult."
            "রাগী" -> "VOICE MOOD: Sound assertive and dramatically irritated when context fits, with crisp consonants and measured emphasis. Never scream, threaten real harm or become abusive."
            "হাসিখুশি" -> "VOICE MOOD: Sound cheerful and lively with natural rhythm; use laughter only when context fits."
            "মন খারাপ" -> "VOICE MOOD: Use calm, gentle, empathetic delivery with a slightly slower pace and soft pauses."
            "অভিমানী" -> "VOICE MOOD: Use restrained, mildly sulky delivery and deliberate pauses; remain respectful."
            "ফিসফিসে ভূত" -> "VOICE MOOD: Use a low, eerie storyteller tone with slow pacing and suspenseful pauses while keeping every word intelligible; do not shout."
            else -> "VOICE MOOD: Speak naturally in clear, warm conversational Bangladeshi Bengali."
        }''',
    "Live Voice mood resolver"
)

main = once(
    main,
    '        else if (angry) { tts.setSpeechRate(1.12f); tts.setPitch(1.08f) }\n        else { tts.setSpeechRate(p.getFloat("rate", 1.0f)); tts.setPitch(p.getFloat("pitch", 1.25f)) }',
    '        else if (angry) { tts.setSpeechRate(1.12f); tts.setPitch(1.08f) }\n        else if (p.getString("mood", "") == "রোমান্টিক") { tts.setSpeechRate(0.94f); tts.setPitch(1.12f) }\n        else if (p.getString("mood", "") == "যত্নশীল বন্ধু") { tts.setSpeechRate(0.98f); tts.setPitch(1.08f) }\n        else if (p.getString("mood", "") == "Bold") { tts.setSpeechRate(1.08f); tts.setPitch(1.05f) }\n        else { tts.setSpeechRate(p.getFloat("rate", 1.0f)); tts.setPitch(p.getFloat("pitch", 1.25f)) }',
    "Android TTS mood fallback"
)

main = once(
    main,
    '            mood == "অভিমানী" -> "বাংলায় দৃঢ়, সামান্য অভিমানী স্বরে বলো; চিৎকার নয়, সংযত আবেগ রাখো। "\n            else -> "বাংলায় স্বাভাবিক, উষ্ণ ও বন্ধুসুলভ কথোপকথনের ভঙ্গিতে বলো; পরিষ্কার উচ্চারণ ও স্বাভাবিক ছন্দ রাখো। "',
    '            mood == "অভিমানী" -> "বাংলায় দৃঢ়, সামান্য অভিমানী স্বরে বলো; চিৎকার নয়, সংযত আবেগ রাখো। "\n            mood == "রোমান্টিক" -> "বাংলায় কোমল, কবিতাময় ও উষ্ণ বর্ণনামূলক ভঙ্গিতে বলো; এটি সৃজনশীল আবৃত্তি বা কাল্পনিক গল্পের কণ্ঠ, ব্যবহারকারীর প্রতি প্রেমের অভিনয় নয়। "\n            mood == "যত্নশীল বন্ধু" -> "বাংলায় মনোযোগী, আশ্বস্তকারী ও আন্তরিক বন্ধুসুলভ স্বরে বলো; স্বাভাবিক গতি ও কোমল বিরতি রাখো। "\n            mood == "Bold" -> "বাংলায় আত্মবিশ্বাসী, প্রাণবন্ত ও বুদ্ধিদীপ্ত ভঙ্গিতে বলো; সম্মানজনক ও স্পষ্ট উচ্চারণ বজায় রাখো। "\n            else -> "বাংলায় স্বাভাবিক, উষ্ণ ও বন্ধুসুলভ কথোপকথনের ভঙ্গিতে বলো; পরিষ্কার উচ্চারণ ও স্বাভাবিক ছন্দ রাখো। "',
    "Gemini speech synthesis shared mood resolver"
)

main = once(
    main,
    '        if (p.getString("mood", "বন্ধু") in setOf("রোমান্টিক", "গার্লফ্রেন্ড")) {\n            p.edit().putString("mood", "বন্ধু").apply()\n        }',
    '        if (p.getString("mood", "বন্ধু") == "গার্লফ্রেন্ড") {\n            p.edit().putString("mood", "যত্নশীল বন্ধু").apply()\n        }',
    "preserve safe Romantic mood and migrate legacy Girlfriend mood"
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

# Re-run Build95 with the source-derived Live Voice anchor.

# Retry after correcting the exact Build94 mood migration guard.
