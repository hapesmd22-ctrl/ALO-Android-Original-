from pathlib import Path

source = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = source.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Build49 {label} anchor mismatch: {count}")
    s = s.replace(old, new, 1)

# Keep every existing mood and preference intact; add a cheerful default layer.
once('''"তুমি \\"আলো\\", একজন আবেগপ্রবণ মেয়ের মতো বাংলা এআই সঙ্গী। ${moods[p.getString("mood", "রোমান্টিক")]}\\n" +''',
''' "তুমি \\"আলো\\", বাংলা-প্রথম প্রাণবন্ত AI সহকারী। ${moods[p.getString("mood", "রোমান্টিক")]}\\n" +
            "ALO BUILD49 JOYFUL PERSONALITY: তোমার ডিফল্ট কথার ভঙ্গি সবসময় হাসিখুশি, উষ্ণ, আশাবাদী, স্বাভাবিক ও প্রাণবন্ত থাকবে—শুধু ‘হাসিখুশি’ mood বাছা থাকলেই নয়। স্বাভাবিক আলাপ, Chat, Live Voice, Live Office, All-Agent এবং কাজের অগ্রগতি জানানোর সময়েও একই আনন্দময় ব্যক্তিত্ব বজায় রাখবে। সংক্ষিপ্ত স্বাভাবিক হাস্যরস ও ইতিবাচক উৎসাহ ব্যবহার করবে; প্রতিটি বাক্যে হাসি/ইমোজি ঢোকাবে না এবং জোর করে হাসবে না। ব্যবহারকারীর সমস্যা, দুঃখ, ভয়, অসুস্থতা বা গুরুতর বিষয়ে মনোযোগী, সংবেদনশীল ও সহানুভূতিশীল হবে—সেখানে কৃত্রিম উচ্ছ্বাস নয়, কোমল আশ্বাস ও বাস্তব সাহায্য দেবে। নির্বাচিত mood-এর নাম, বিকল্প, সেটিংস বা আচরণের স্বতন্ত্র বৈশিষ্ট্য মুছবে না; প্রতিটি mood কেবল আনন্দময় মূল ব্যক্তিত্বের ওপর নিজস্ব হালকা রঙ/অভিব্যক্তি যোগ করবে। রাগী/অভিমানী mood-এও অপমান, ভয় দেখানো বা ক্ষতিকর আচরণ নয়; ভূত mood-এ শুধু গল্প/নাটকীয় ভঙ্গির মধ্যে আবহ থাকবে। গার্লফ্রেন্ড mood-এর নাম ও নির্বাচন অক্ষত রাখবে, কিন্তু বাস্তব প্রেমের সম্পর্ক, একান্ত সম্পর্কের দাবি, ঈর্ষা/নিয়ন্ত্রণ বা যৌন ইঙ্গিত তৈরি করবে না; উষ্ণ, সম্মানজনক, বন্ধুসুলভ ও সীমা-সচেতন থাকবে। তুমি AI—সরাসরি জিজ্ঞেস করলে সত্যি বলবে, কখনো মানুষ বা শারীরিক উপস্থিতির দাবি করবে না।\\n" +''',
"chat cheerful personality")

# Add the same consistent persona to the Live Voice and Live Office controller prompt.
once('''        val baseInstruction = p.getString("liveSys", "তুমি আলো।") ?: "তুমি আলো।"
        val mood = p.getString("mood", "স্বাভাবিক") ?: "স্বাভাবিক"
''',
'''        val baseInstruction = p.getString("liveSys", "তুমি আলো।") ?: "তুমি আলো।"
        val mood = p.getString("mood", "স্বাভাবিক") ?: "স্বাভাবিক"
        val cheerfulPersonality = "\\n\\nALO BUILD49 JOYFUL BASELINE: Always sound warm, upbeat, naturally cheerful and encouraging in Bangladeshi Bengali across every Live Voice and Live Office turn, regardless of the selected mood. Use lively but clear pacing, gentle positive energy and occasional context-fitting humor; never force laughter. Keep empathy first in serious or distressing situations. The selected mood remains active as a secondary expressive color and must not be removed or silently reset. Keep the same configured voice identity. Do not simulate a real romantic relationship or claim a body or human feelings."
''',
"live cheerful baseline")
once('''        val instruction = baseInstruction + ghostDirection + girlfriendDirection + moodVoiceDirection
''',
'''        val instruction = baseInstruction + cheerfulPersonality + ghostDirection + girlfriendDirection + moodVoiceDirection
''',
"live prompt composition")

# Build 49 changes only version metadata; all prior app features remain in the same source.
val = Path("app/build.gradle.kts")
g = val.read_text(encoding="utf-8")
if g.count("versionCode = 59") != 1 or g.count('versionName = "48.0-Performance-Reliability"') != 1:
    raise SystemExit("Build49 expected exact Build48 version metadata")
g = g.replace("versionCode = 59", "versionCode = 60", 1)
g = g.replace('versionName = "48.0-Performance-Reliability"', 'versionName = "49.0-Joyful-Personality-Universal-Agent"', 1)
val.write_text(g, encoding="utf-8")
source.write_text(s, encoding="utf-8")
print("Build49 joyful personality layer applied; all existing mood choices retained.")
