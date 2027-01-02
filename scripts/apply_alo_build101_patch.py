from pathlib import Path

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")

main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")

start = main.find("    private fun liveWelcomePrompt(p: SharedPreferences): String {")
end = main.find("    private fun handle(t: String, key: String, p: SharedPreferences, gen: Int) {", start)
if start < 0 or end < 0 or end <= start:
    raise SystemExit("Build101 could not safely locate the Live welcome prompt")

welcome = r'''    private fun liveWelcomePrompt(p: SharedPreferences): String {
        val displayName = p.getString("name", "")?.trim().orEmpty()
        val nameLine = if (displayName.isNotBlank()) " $displayName" else ""
        return "Live Voice সংযুক্ত হলে একবার স্বাভাবিক, আন্তরিক বাংলাদেশি বাংলায় সংক্ষিপ্ত অভ্যর্থনা দেবে: ‘আসসালামু আলাইকুম! আমি আলো, তোমার AI সহকারী।$nameLine, বলো—আজ কীভাবে সাহায্য করতে পারি?’ " +
            "এই অভ্যর্থনা সর্বোচ্চ দুই বা তিনটি ছোট বাক্যে শেষ করবে। অপ্রয়োজনীয় অনুমতি, সেটিংস, স্ক্রিন, ফিচার, পরিকল্পনা বা কাজের তালিকা নিজে থেকে বলবে না। ব্যবহারকারী কোনো নির্দিষ্ট কাজ চাইলে তখনই তার প্রয়োজনমতো বিস্তারিত ব্যাখ্যা দেবে। প্রতিবার একই সংক্ষিপ্ত অভ্যর্থনা ব্যবহার করবে; এলোমেলো পরিচিতি বা দীর্ঘ বক্তৃতা তৈরি করবে না। " +
            "ব্যবহারকারী অভ্যর্থনার মাঝখানে কথা বলা শুরু করলেই সঙ্গে সঙ্গে নিজের কথা ও অডিও থামিয়ে মনোযোগ দিয়ে তার কথা শুনবে; অভ্যর্থনা শেষ করার জন্য অপেক্ষা করবে না, পরে আবার অভ্যর্থনা শুরু করবে না। ব্যবহারকারীর কথা সবসময় অগ্রাধিকার পাবে। " +
            "স্ক্রিন শেয়ার চালু হলে কেবল একবার সংক্ষেপে নিশ্চিত করবে। স্ক্রিনের প্রতিটি পরিবর্তন নিজে থেকে বর্ণনা করবে না। কোনো অনুমতি দরকার হলে শুধু সংশ্লিষ্ট কাজের সময় কারণটি সংক্ষেপে জানাবে এবং Android-এর সম্মতি চাইবে। নির্বাচিত voice, mood, settings, permissions ও navigation পরিবর্তন করবে না।"
    }

'''
main = main[:start] + welcome + main[end:]

# Stop the separate Gemini greeting AudioTrack as soon as Live detects user speech.
interrupt_anchor = '''            if (sc.optBoolean("interrupted")) {
                resetLiveIdleTimer()
                assistantAudioActive = false
                onBubbleState?.invoke("user")
'''
interrupt_replacement = '''            if (sc.optBoolean("interrupted")) {
                resetLiveIdleTimer()
                AloLiveGreeting.stop()
                assistantAudioActive = false
                onBubbleState?.invoke("user")
'''
if main.count(interrupt_anchor) != 1:
    raise SystemExit("Build101 could not safely locate the Live interrupted event")
main = main.replace(interrupt_anchor, interrupt_replacement, 1)

transcription_anchor = '''                if (it.isNotBlank()) {
                    resetLiveIdleTimer()
                    onBubbleState?.invoke("user")
                }
'''
transcription_replacement = '''                if (it.isNotBlank()) {
                    resetLiveIdleTimer()
                    AloLiveGreeting.stop()
                    onBubbleState?.invoke("user")
                }
'''
if main.count(transcription_anchor) != 1:
    raise SystemExit("Build101 could not safely locate the input transcription event")
main = main.replace(transcription_anchor, transcription_replacement, 1)

if gradle.count("versionCode = 111") != 1:
    raise SystemExit("Build101 expected exactly one Build100 versionCode anchor")
if gradle.count('versionName = "100.0-Live-Voice-Natural-Greeting-Screen-Share"') != 1:
    raise SystemExit("Build101 expected exactly one Build100 versionName anchor")
gradle = gradle.replace("versionCode = 111", "versionCode = 112", 1)
gradle = gradle.replace(
    'versionName = "100.0-Live-Voice-Natural-Greeting-Screen-Share"',
    'versionName = "101.0-Concise-Live-Greeting-Barge-In"',
    1
)

MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
print("Build101 concise Live greeting and user-first interruption guidance applied.")
