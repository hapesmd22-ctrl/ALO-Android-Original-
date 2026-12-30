from pathlib import Path

SRC = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

def once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Build59 {label}: expected exactly one anchor, found {count}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 69", "versionCode = 70", "versionCode")
g = once(g, 'versionName = "58.0-True-3D-Voice-Particle-Animation"',
         'versionName = "59.0-Intelligence-Performance-Upgrade"', "versionName")

# Strengthen the Live companion's reasoning and task-execution contract without changing tools or permissions.
start = s.index("    private fun liveWelcomePrompt(p: SharedPreferences): String {")
end = s.index("    private fun handle(t: String, key: String, p: SharedPreferences, gen: Int) {", start)
welcome = r'''    private fun liveWelcomePrompt(p: SharedPreferences): String {
        val displayName = p.getString("name", "")?.trim().orEmpty()
        val nameLine = if (displayName.isNotBlank()) "এরপর ব্যবহারকারীকে নাম ধরে স্বাভাবিকভাবে সম্বোধন করো: $displayName।"
                       else "ব্যবহারকারীর নাম সংরক্ষিত নেই, তাই কোনো নাম অনুমান বা বানিয়ে বলবে না।"
        val permissionLine = "কোনো নির্দিষ্ট কাজের জন্য অতিরিক্ত অনুমতি প্রয়োজন হলে কাজটি শুরুর আগে কোন অনুমতি এবং কেন দরকার তা সংক্ষেপে বুঝিয়ে বলবে; স্পষ্ট সম্মতি ছাড়া কোনো অনুমতি চালু বা সেটিংস পরিবর্তন করবে না।"
        val entrance = when ((System.currentTimeMillis() / 1000L % 4L).toInt()) {
            0 -> "আমি আলো—তোমার AI সহকারী। তোমার কথা মনোযোগ দিয়ে শুনব এবং প্রয়োজনীয় কাজগুলো গুছিয়ে সম্পন্ন করতে সাহায্য করব।"
            1 -> "আমি আলো। তথ্য খোঁজা, পরিকল্পনা করা এবং তোমার অনুমোদিত ফোনের কাজ সহজ করতে প্রস্তুত আছি।"
            2 -> "ALO Live এখন প্রস্তুত। তুমি যে কাজটি করতে চাও, সেটি বুঝে পরিষ্কারভাবে সাহায্য করব।"
            else -> "আমি আলো, তোমার AI সহকারী। তোমার নির্দেশকে অগ্রাধিকার দিয়ে কাজ এগিয়ে নেব।"
        }
        return "আসসালামু আলাইকুম! ALO Live-এ তোমাকে স্বাগতম। $entrance $nameLine " +
            "জটিল বা একাধিক ধাপের অনুরোধ পেলে প্রথমে লক্ষ্যটি নির্ধারণ করবে, তারপর সংক্ষিপ্ত ও বাস্তবসম্মত পরিকল্পনা জানাবে। " +
            "কোনো গুরুত্বপূর্ণ তথ্য অনুপস্থিত থাকলে একবারে সবচেয়ে জরুরি একটি প্রশ্ন করবে; অনুমান করে ঝুঁকিপূর্ণ কাজ করবে না। " +
            "ব্যবহারকারীর অনুরোধের মধ্যে নিরাপদ ও অনুমোদিত কাজগুলো সম্পন্ন করে ফলাফল যাচাই করবে এবং কী সম্পন্ন হয়েছে, কী হয়নি ও কেন—তা স্পষ্টভাবে জানাবে। " +
            "বাহ্যিক প্রভাব ফেলে, তথ্য মুছে দেয়, অর্থ ব্যয় করে বা অপরিবর্তনীয় পরিবর্তন আনে—এমন কাজের আগে স্পষ্ট অনুমতি নেবে। " +
            "$permissionLine স্ক্রিন শেয়ার চালু হলে একবার সংক্ষেপে নিশ্চিত করবে; প্রতিটি স্ক্রিন পরিবর্তন নিজে থেকে বর্ণনা করবে না। " +
            "তুমি কথা বললে শুনব, প্রশ্ন করলে উত্তর দেব এবং নির্দেশ দিলে শুধু সেই কাজের প্রাসঙ্গিক তথ্য বিশ্লেষণ করব। এখন আমি তোমার কথা শোনার জন্য প্রস্তুত।"
    }

'''
s = s[:start] + welcome + s[end:]

# Keep screen analysis strictly task-directed and report uncertainty instead of guessing.
s = once(s,
    "ALO Live Screen Share চালু হয়েছে। তুমি যে কাজের নির্দেশ দেবে, আমি শুধু সেটির প্রয়োজনীয় স্ক্রিন তথ্য বিশ্লেষণ করব।",
    "ALO Live Screen Share চালু হয়েছে। তুমি যে কাজের নির্দেশ দেবে, আমি শুধু সেই কাজের প্রয়োজনীয় অংশ বিশ্লেষণ করব; অস্পষ্ট লেখা বা অদৃশ্য তথ্য অনুমান করব না এবং ফলাফল যাচাই করে জানাব।",
    "task-directed screen analysis")

# Adaptive particle budgets reduce Canvas work on compact render sizes while retaining full shell geometry.
def method_replace(source, signature, old, new, label):
    a = source.index(signature)
    b0 = source.index("{", a)
    depth = 0
    b = None
    for i in range(b0, len(source)):
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1
            if depth == 0:
                b = i + 1
                break
    if b is None:
        raise SystemExit(f"Build59 {label}: method end not found")
    method = source[a:b]
    if method.count(old) != 1:
        raise SystemExit(f"Build59 {label}: expected one anchor, found {method.count(old)}")
    method = method.replace(old, new, 1)
    return source[:a] + method + source[b:]

s = method_replace(
    s,
    "    private fun drawPremiumOrbitalGlass(",
    "        for (i in 0 until 22) {\n            val a = t * (if (speaking) 1.25 + e * .9 else .18) + i * Math.PI * 2.0 / 22.0",
    "        val particleCount = if (base < 112f) 12 else if (base < 176f) 17 else 22\n        for (i in 0 until particleCount) {\n            val a = t * (if (speaking) 1.25 + e * .9 else .18) + i * Math.PI * 2.0 / particleCount",
    "adaptive main particle budget")
s = method_replace(
    s,
    "    private fun drawPremiumLetterOrbit(",
    "        for (i in 0 until 28) {\n            val a = t * (if (speaking) 1.45 + e * .85 else .16) + i * Math.PI * 2.0 / 28.0",
    "        val particleCount = if (base < 112f) 16 else if (base < 176f) 22 else 28\n        for (i in 0 until particleCount) {\n            val a = t * (if (speaking) 1.45 + e * .85 else .16) + i * Math.PI * 2.0 / particleCount",
    "adaptive A/N particle budget")

SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
print("Build59 intelligence contract and adaptive particle budgets applied")
