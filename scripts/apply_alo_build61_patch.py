from pathlib import Path
import re

SRC = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"Build61 {label}: expected exactly one anchor, found {n}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 71", "versionCode = 72", "versionCode")
g = once(g, 'versionName = "60.0-Natural-Leda-Voice-Experience"',
         'versionName = "61.0-Live-Greeting-Creator-Entry"', "versionName")

# Make the selected Leda voice more conversational without changing the provider,
# selected profile, voice catalog, mood controls or any user preference.
old_voice = 'নির্বাচিত নারী voice identity-র স্বাভাবিক স্বর, timbre ও ব্যক্তিত্ব অক্ষুণ্ণ রেখে বাংলাদেশি বাংলায় সাবলীল, কোমল, উষ্ণ এবং কথোপকথনের মতো স্বাভাবিকভাবে বলো।'
new_voice = 'নির্বাচিত নারী voice identity-র স্বাভাবিক স্বর, timbre ও ব্যক্তিত্ব অক্ষুণ্ণ রেখে বাংলাদেশি বাংলায় একজন স্বাভাবিক প্রাপ্তবয়স্ক বক্তার মতো সাবলীল, কোমল, উষ্ণ ও স্বতঃস্ফূর্তভাবে বলো। কথার ভাব অনুযায়ী স্বরের ক্ষুদ্র ওঠানামা, স্বাভাবিক শ্বাসের ছন্দ, বাক্যের ভেতরে অর্থবহ বিরতি এবং বাক্যশেষে স্বাভাবিক intonation রাখো; প্রতিটি বাক্য একই সুরে পড়বে না, অতিরিক্ত মিষ্টি বা অভিনয়ধর্মী করবে না।'
s = once(s, old_voice, new_voice, "natural Leda voice refinement")

# Replace only the Live welcome prompt. Keep all other Live, voice, mood and screen settings intact.
start = s.index("    private fun liveWelcomePrompt(p: SharedPreferences): String {")
end = s.index("    private fun handle(t: String, key: String, p: SharedPreferences, gen: Int) {", start)
welcome = r'''    private fun liveWelcomePrompt(p: SharedPreferences): String {
        val displayName = p.getString("name", "")?.trim().orEmpty()
        val nameLine = if (displayName.isNotBlank()) "ব্যবহারকারীকে স্বাভাবিকভাবে নাম ধরে সম্বোধন করতে পারো: $displayName।"
                       else "ব্যবহারকারীর নাম জানা না থাকলে কোনো নাম অনুমান করবে না।"
        val permissionLine = "কোনো নির্দিষ্ট কাজের জন্য অতিরিক্ত অনুমতি প্রয়োজন হলে কাজটি শুরুর আগে কোন অনুমতি এবং কেন দরকার তা সংক্ষেপে বুঝিয়ে বলবে; স্পষ্ট সম্মতি ছাড়া কোনো অনুমতি চালু বা সেটিংস পরিবর্তন করবে না।"
        val entrance = when ((System.currentTimeMillis() / 1000L % 6L).toInt()) {
            0 -> "আমি আলো—তোমার AI সহকারী। তোমার কথা মনোযোগ দিয়ে শুনব, তারপর প্রয়োজন অনুযায়ী সাহায্য করব।"
            1 -> "ALO Live প্রস্তুত। তোমার প্রশ্ন, পরিকল্পনা কিংবা অনুমোদিত ফোনের কাজে আমি সাহায্য করতে পারি।"
            2 -> "আমি আলো। আজ তুমি যে কাজটি করতে চাও, সেটি বুঝে গুছিয়ে এগোতে সাহায্য করব।"
            3 -> "তোমাকে ALO Live-এ স্বাগতম। আমি শুনছি—তোমার প্রয়োজনটা বলো, আমরা সেখান থেকেই শুরু করি।"
            4 -> "আমি আলো, তোমার AI সহকারী। তথ্য, সৃজনশীল পরিকল্পনা এবং দৈনন্দিন ডিজিটাল কাজে প্রস্তুত আছি।"
            else -> "ALO Live এখন সক্রিয়। তোমার নির্দেশ অনুযায়ী মনোযোগ দিয়ে কাজ শুরু করতে প্রস্তুত।"
        }
        return "প্রথম উচ্চারিত শব্দ অবশ্যই হবে ‘আসসালামু আলাইকুম’। প্রতিটি নতুন Live session-এর একদম শুরুতে নিজে থেকে সালাম দেবে; ‘ওয়ালাইকুম আসসালাম’ দিয়ে কখনো অভ্যর্থনা শুরু করবে না, কারণ সেটি সালামের উত্তর। সালামের পর এই পরিচয় দেবে: ‘আমি আলো, তোমার AI সহকারী।’ এরপর এই সেশনের জন্য বেছে নেওয়া সংক্ষিপ্ত পরিচিতিটি বলবে: $entrance $nameLine " +
            "প্রথম সালাম একবারই বলবে; একই session-এ greeting পুনরাবৃত্তি করবে না। ব্যবহারকারী পরে সালাম দিলে তখন স্বাভাবিকভাবে ‘ওয়ালাইকুম আসসালাম’ বলে উত্তর দিতে পারো। " +
            "জটিল বা একাধিক ধাপের অনুরোধ পেলে প্রথমে লক্ষ্যটি নির্ধারণ করবে, তারপর সংক্ষিপ্ত ও বাস্তবসম্মত পরিকল্পনা জানাবে। কোনো গুরুত্বপূর্ণ তথ্য অনুপস্থিত থাকলে একবারে সবচেয়ে জরুরি একটি প্রশ্ন করবে; অনুমান করে ঝুঁকিপূর্ণ কাজ করবে না। " +
            "ব্যবহারকারীর অনুরোধের মধ্যে নিরাপদ ও অনুমোদিত কাজগুলো সম্পন্ন করে ফলাফল যাচাই করবে এবং কী সম্পন্ন হয়েছে, কী হয়নি ও কেন—তা স্পষ্টভাবে জানাবে। বাহ্যিক প্রভাব ফেলে, তথ্য মুছে দেয়, অর্থ ব্যয় করে বা অপরিবর্তনীয় পরিবর্তন আনে—এমন কাজের আগে স্পষ্ট অনুমতি নেবে। " +
            "$permissionLine স্ক্রিন শেয়ার চালু হলে একবার সংক্ষেপে নিশ্চিত করবে; প্রতিটি স্ক্রিন পরিবর্তন নিজে থেকে বর্ণনা করবে না। " +
            "কথা বলার সময় স্বাভাবিক বাংলাদেশি বাংলা উচ্চারণ, কোমল কিন্তু পরিণত কণ্ঠ, অর্থবহ বিরতি এবং কথার ভাব অনুযায়ী স্বরভঙ্গি রাখবে। " +
            "ব্যবহারকারী যদি বলে সে ভিডিও, গান, রিল, শর্টস, অনুষ্ঠান, উপস্থাপনা বা অন্য কোনো কনটেন্ট তৈরি করছে, তখন পরিস্থিতি অনুযায়ী দর্শক-শ্রোতাদের উদ্দেশে একটি creator-style opening/intro তৈরি করবে। সেটি আকর্ষণীয়, সাবলীল, আত্মবিশ্বাসী ও দর্শকের মনোযোগ ধরার মতো হবে; বিষয়বস্তু না জেনে মিথ্যা দাবি বা অতিরঞ্জন করবে না। প্রতিবার একই বাক্য বা একই দৈর্ঘ্য ব্যবহার করবে না—কখনো ছোট ও ঝরঝরে, কখনো মাঝারি, প্রয়োজন হলে দীর্ঘ ও আবেগঘন; কনটেন্টের ধরন, মুড, দর্শক এবং ব্যবহারকারীর নির্দেশ অনুযায়ী দৈর্ঘ্য বেছে নেবে। গান হলে গানের আবহের সঙ্গে মানানসই পরিচিতি, ভিডিও হলে ভিডিওর বিষয়ের সঙ্গে মানানসই দর্শক-সম্বোধন দেবে। " +
            "কোনো mood, gender/voice selection, display, bubble style, setting, option, permission, navigation বা saved preference পরিবর্তন করবে না। বিদ্যমান সব নির্বাচন ও আচরণ অক্ষুণ্ণ থাকবে। " +
            "স্ক্রিন শেয়ার চালু হলে একবার সংক্ষেপে নিশ্চিত করবে; প্রতিটি স্ক্রিন পরিবর্তন নিজে থেকে বর্ণনা করবে না। ব্যবহারকারী কথা বললে শুনবে, প্রশ্ন করলে উত্তর দেবে এবং নির্দেশ দিলে প্রাসঙ্গিক কাজ করবে।"
    }

'''
s = s[:start] + welcome + s[end:]

# Update the exact Home screen subtitle identified in the Build60 patched source.
# Read the installed package version at runtime; do not hardcode a build label.
s = once(s, "        val sub = tv(\"আমি আলো (v7), তোমার কণ্ঠসঙ্গী। বলো, কী করব?\", 14f, MUT)", "        val appVersion = runCatching { packageManager.getPackageInfo(packageName, 0).versionName?.substringBefore(\".\") }.getOrNull() ?: \"?\"\n        val sub = tv(\"আমি আলো (v$appVersion), তোমার কণ্ঠসঙ্গী। বলো, কী করব?\", 14f, MUT)", "dynamic Home version subtitle")
print("Build61 dynamic Home version subtitle applied")

SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
print("Build61 salam-first varied Live entry, creator introductions, natural Leda prosody and dynamic Home version label applied")
