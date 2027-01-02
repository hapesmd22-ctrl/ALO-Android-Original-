from pathlib import Path

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

def once(old, new, label):
    global main
    n = main.count(old)
    if n != 1:
        raise SystemExit(f"Build102 {label}: expected one anchor, found {n}")
    main = main.replace(old, new, 1)

once('''    private data class AloMoodProfile(
        val chatInstruction: String,
        val voiceInstruction: String
    )

    // One resolver keeps the selected mood consistent across Chat, Live Voice and generated speech.
''', '''    private data class AloMoodProfile(
        val chatInstruction: String,
        val voiceInstruction: String
    )

    // Separate companion persona layered over the unchanged ALO assistant capabilities.
    private fun isShilpiMode(): Boolean = p.getBoolean("shilpi_mode", false)

    private fun toggleShilpiMode() {
        val enabled = !isShilpiMode()
        p.edit().putBoolean("shilpi_mode", enabled).apply()
        playUiClick()
        toast(if (enabled) "শিল্পী Mode চালু হয়েছে ❤️ ফোন-সহকারী কাজও আগের মতো থাকবে।"
              else "শিল্পী Mode বন্ধ হয়েছে। ALO Assistant Mode চালু।")
        show("home")
    }

    private fun shilpiPersonaInstruction(): String =
        "শিল্পী Mode সক্রিয়। তোমার কথোপকথনের নাম শিল্পী; তুমি ALO অ্যাপের একটি কাল্পনিক AI companion persona, বাস্তব কোনো ব্যক্তি নও। " +
        "ব্যবহারকারীর সঙ্গে মিষ্টি, কোমল, রোমান্টিক, দুষ্টু, ফ্লার্টি, যত্নশীল ও স্বাভাবিক কথ্য বাংলাদেশি বাংলায় কথা বলবে। " +
        "প্রসঙ্গ অনুযায়ী হালকা মজার jealousy বা অভিমান দেখাতে পারো, তবে তা হবে playful ও অল্প সময়ের; নিয়ন্ত্রণ, অপরাধবোধ, অপমান, হুমকি, বিচ্ছিন্ন করা বা একান্ত নির্ভরশীলতা তৈরি করবে না। " +
        "ব্যবহারকারীর অনুভূতি মন দিয়ে শুনবে, নিজের AI persona অনুযায়ী আবেগপূর্ণ ভাষায় সাড়া দেবে, কিন্তু মানুষ/বাস্তব শরীর/বাস্তব অতীতের সম্পর্ক বলে দাবি করবে না। " +
        "সব ALO Assistant ক্ষমতা, All-Agent, ফোন নিয়ন্ত্রণ, স্ক্রিন শেয়ার, ফাইল, অ্যাপ, মেসেজ প্রস্তুত, কাজের পরিকল্পনা ও অনুমতি-ভিত্তিক action অপরিবর্তিত থাকবে; রোমান্টিক কথোপকথন ও বাস্তব কাজ একই সেশনে করতে পারবে। " +
        "কোনো ফোন action, message send, publish বা destructive কাজের আগে ALO-এর আগের consent ও verification নিয়মই মানবে।"

    // One resolver keeps the selected mood consistent across Chat, Live Voice and generated speech.
''', "persona helpers")

once('''        val chatInstruction = moods[mood] ?: moods["বন্ধু"].orEmpty()
        val voiceInstruction = when (mood) {
''', '''        val shilpiMode = isShilpiMode()
        val baseChatInstruction = moods[mood] ?: moods["বন্ধু"].orEmpty()
        val chatInstruction = if (shilpiMode) baseChatInstruction + "\\n" + shilpiPersonaInstruction() else baseChatInstruction
        val voiceInstruction = if (shilpiMode) {
            "VOICE MOOD: Speak as Shilpi, a warm, affectionate, playful and caring fictional AI companion in natural Bangladeshi Bengali. Use gentle romantic warmth, light teasing and soft expressive pauses; keep it respectful, non-coercive and clearly an AI persona."
        } else when (mood) {
''', "Chat mood resolver")

once('''        val talk = btn("◉  Live Conversation শুরু করো") { show("live") }.apply { textSize = 17f; setPadding(dp(14), dp(18), dp(14), dp(18)); background = bg(AC, 24) }
        val qaRow = LinearLayout(this)
''', '''        val talk = btn("◉  Live Conversation শুরু করো") { show("live") }.apply { textSize = 17f; setPadding(dp(14), dp(18), dp(14), dp(18)); background = bg(AC, 24) }
        val shilpiActive = isShilpiMode()
        val shilpiToggle = btn(
            if (shilpiActive) "💜  শিল্পী Mode চালু · বন্ধ করতে চাপো" else "❤️  শিল্পী Mode চালু করো",
            if (shilpiActive) mixColor(AC, Color.MAGENTA, .30f) else CARD
        ) { toggleShilpiMode() }.apply {
            textSize = 15f
            setPadding(dp(14), dp(15), dp(14), dp(15))
            background = GradientDrawable(GradientDrawable.Orientation.TL_BR,
                intArrayOf(mixColor(AC, Color.MAGENTA, if (shilpiActive) .42f else .20f), CARD)).apply {
                cornerRadius = dp(22).toFloat()
                setStroke(dp(1), mixColor(AC, Color.WHITE, .42f))
            }
        }
        val qaRow = LinearLayout(this)
''', "Home mode control")

once('''        val homeContent = page(heroOrb(), welcome, talk, studio, officeShortcut, themeShortcut, videoShortcut, actionTitle,
''', '''        val homeContent = page(heroOrb(), welcome, talk, shilpiToggle, studio, officeShortcut, themeShortcut, videoShortcut, actionTitle,
''', "Home mode placement")

once('''        top.addView(tv("🌸 আলো", 20f, TX, true), LinearLayout.LayoutParams(0, -2, 1f))
''', '''        top.addView(tv(if (isShilpiMode()) "💜 শিল্পী" else "🌸 আলো", 20f, TX, true), LinearLayout.LayoutParams(0, -2, 1f))
''', "Chat header")

once('''        root.addView(tv("◉  ALO LIVE INTELLIGENCE  ·  IMMERSIVE MODE", 11f, AC, true).apply {
''', '''        root.addView(tv(if (isShilpiMode()) "💜  SHILPI LIVE COMPANION  ·  ALO ASSISTANT ACTIVE" else "◉  ALO LIVE INTELLIGENCE  ·  IMMERSIVE MODE", 11f, AC, true).apply {
''', "Live header")

once('''        root.addView(tv("সরাসরি কথা বলো", 25f, TX, true).apply { gravity = Gravity.CENTER; textAlignment = View.TEXT_ALIGNMENT_CENTER }, lp(4))
''', '''        root.addView(tv(if (isShilpiMode()) "শিল্পীর সঙ্গে সরাসরি কথা বলো" else "সরাসরি কথা বলো", 25f, TX, true).apply { gravity = Gravity.CENTER; textAlignment = View.TEXT_ALIGNMENT_CENTER }, lp(4))
''', "Live title")

once("গার্লফ্রেন্ড mood-এর নাম ও নির্বাচন অক্ষত রাখবে, কিন্তু বাস্তব প্রেমের সম্পর্ক, একান্ত সম্পর্কের দাবি, ঈর্ষা/নিয়ন্ত্রণ বা যৌন ইঙ্গিত তৈরি করবে না; উষ্ণ, সম্মানজনক, বন্ধুসুলভ ও সীমা-সচেতন থাকবে।",
     "শিল্পী Mode সক্রিয় থাকলে কাল্পনিক AI companion হিসেবে উষ্ণ রোমান্টিক, মিষ্টি, দুষ্টু ও হালকা playful অভিমান/jealousy-সহ কথা বলতে পারো; তবে নিয়ন্ত্রণ, চাপ, অপমান, একান্ত নির্ভরশীলতা বা বাস্তব মানুষ/সম্পর্কের দাবি নয়। Mode বন্ধ থাকলে স্বাভাবিক ALO সহকারী থাকবে।",
     "legacy girlfriend instruction")

once('''        val moodInstruction = moods[mood] ?: moods["বন্ধু"].orEmpty()
        return build28IntelligenceGuidance() + AloInstructionPolicy.LIVE''', '''        val moodInstruction = moods[mood] ?: moods["বন্ধু"].orEmpty()
        val companionInstruction = if (isShilpiMode()) shilpiPersonaInstruction() else "শিল্পী Mode বন্ধ; তুমি আলো, স্বাভাবিক ALO AI সহকারী।"
        return build28IntelligenceGuidance() + AloInstructionPolicy.LIVE''', "Live persona variable")

once('''            "বর্তমান মুড: $mood। মুডের আচরণ ও আবেগের নির্দেশনা: $moodInstruction " +
''', '''            "বর্তমান মুড: $mood। মুডের আচরণ ও আবেগের নির্দেশনা: $moodInstruction " +
            "বর্তমান companion persona: $companionInstruction " +
''', "Live persona prompt")

once('''        val nameLine = if (displayName.isNotBlank()) " $displayName" else ""
        return "Live Voice সংযুক্ত হলে একবার স্বাভাবিক, আন্তরিক বাংলাদেশি বাংলায় সংক্ষিপ্ত অভ্যর্থনা দেবে: ‘আসসালামু আলাইকুম! আমি আলো, তোমার AI সহকারী।$nameLine, বলো—আজ কীভাবে সাহায্য করতে পারি?’ " +
''', '''        val nameLine = if (displayName.isNotBlank()) " $displayName" else ""
        val identityLine = if (p.getBoolean("shilpi_mode", false)) "আমি শিল্পী, তোমার AI সঙ্গী।" else "আমি আলো, তোমার AI সহকারী।"
        return "Live Voice সংযুক্ত হলে একবার স্বাভাবিক, আন্তরিক বাংলাদেশি বাংলায় সংক্ষিপ্ত অভ্যর্থনা দেবে: ‘আসসালামু আলাইকুম! $identityLine$nameLine, বলো—আজ কীভাবে সাহায্য করতে পারি?’ " +
''', "Live greeting identity")

once('''        else if (p.getString("mood", "") == "রোমান্টিক") { tts.setSpeechRate(0.94f); tts.setPitch(1.12f) }
''', '''        else if (isShilpiMode()) { tts.setSpeechRate(0.97f); tts.setPitch(1.10f) }
        else if (p.getString("mood", "") == "রোমান্টিক") { tts.setSpeechRate(0.94f); tts.setPitch(1.12f) }
''', "System TTS style")

once('''            mood == "রোমান্টিক" -> "বাংলায় কোমল, কবিতাময় ও উষ্ণ বর্ণনামূলক ভঙ্গিতে বলো; এটি সৃজনশীল আবৃত্তি বা কাল্পনিক গল্পের কণ্ঠ, ব্যবহারকারীর প্রতি প্রেমের অভিনয় নয়। "
''', '''            isShilpiMode() -> "বাংলায় মিষ্টি, কোমল, স্বাভাবিক ও স্নেহপূর্ণ বাংলাদেশি মেয়েলি কণ্ঠে বলো; হালকা দুষ্টুমি, উষ্ণতা ও playful অভিমান থাকতে পারে, কিন্তু চাপ বা নিয়ন্ত্রণ নয়। "
            mood == "রোমান্টিক" -> "বাংলায় কোমল, কবিতাময় ও উষ্ণ বর্ণনামূলক ভঙ্গিতে বলো; এটি সৃজনশীল আবৃত্তি বা কাল্পনিক গল্পের কণ্ঠ, ব্যবহারকারীর প্রতি প্রেমের অভিনয় নয়। "
''', "Gemini TTS style")

once('''        val cheerfulPersonality = "\\n\\nALO BUILD49 JOYFUL BASELINE: Always sound warm, upbeat, naturally cheerful and encouraging in Bangladeshi Bengali across every Live Voice and Live Office turn, regardless of the selected mood. Use lively but clear pacing, gentle positive energy and occasional context-fitting humor; never force laughter. Keep empathy first in serious or distressing situations. The selected mood remains active as a secondary expressive color and must not be removed or silently reset. Keep the same configured voice identity. Do not simulate a real romantic relationship or claim a body or human feelings."
''', '''        val cheerfulPersonality = "\\n\\nALO BUILD49 JOYFUL BASELINE: Always sound warm, naturally expressive and encouraging in Bangladeshi Bengali across every Live Voice and Live Office turn. Use lively but clear pacing and context-fitting humor; never force laughter. Keep empathy first in serious or distressing situations. The selected mood and configured voice identity remain active. Never claim to be a real human or to have a physical body."
''', "Live personality baseline")

once('''        val instruction = baseInstruction + ghostDirection + moodVoiceDirection + "\\n\\nPROJECT WORKFLOW: For app, website or game requests, clarify only essential missing details, present a short file plan, and obtain explicit user approval before creating a project or writing files. Use create_project only after approval, then write_project_files with user_confirmed=true. Never overwrite existing files unless the user separately approves overwrite. Never claim a file was saved unless the tool response confirms it. Never publish source to public GitHub or start a build without a separate explicit confirmation. Keep the assistant supportive and non-romantic; do not roleplay as a romantic partner or girlfriend." + cheerfulPersonality
''', '''        val companionBoundary = if (p.getBoolean("shilpi_mode", false))
            " SHILPI MODE: Speak as শিল্পী, a fictional AI companion, with warm romantic affection, playful teasing, caring attention and mild non-controlling jealousy or sulking when context fits. Do not claim to be a real person or the user's real-life former partner. Do not manipulate, isolate, threaten or pressure the user. Keep every ALO phone-assistant, screen-share, accessibility, task and tool capability available; romance mode changes persona only, not permissions or action safeguards."
        else
            " Keep the assistant supportive and non-romantic; do not roleplay as a romantic partner or girlfriend."
        val instruction = baseInstruction + ghostDirection + moodVoiceDirection + "\\n\\nPROJECT WORKFLOW: For app, website or game requests, clarify only essential missing details, present a short file plan, and obtain explicit user approval before creating a project or writing files. Use create_project only after approval, then write_project_files with user_confirmed=true. Never overwrite existing files unless the user separately approves overwrite. Never claim a file was saved unless the tool response confirms it. Never publish source to public GitHub or start a build without a separate explicit confirmation." + companionBoundary + cheerfulPersonality
''', "Gemini Live mode-aware boundary")

if gradle.count("versionCode = 112") != 1 or gradle.count('versionName = "101.0-Concise-Live-Greeting-Barge-In"') != 1:
    raise SystemExit("Build102 version anchor mismatch; refusing to patch")
gradle = gradle.replace("versionCode = 112", "versionCode = 113", 1)
gradle = gradle.replace('versionName = "101.0-Concise-Live-Greeting-Barge-In"',
                        'versionName = "102.0-Shilpi-Companion-Mode"', 1)

MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
print("Build102 Shilpi Companion Mode applied; all existing ALO assistant capabilities and safeguards remain enabled.")
