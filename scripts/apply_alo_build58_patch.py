from pathlib import Path
import re

ROOT = Path.cwd()
SRC = ROOT / "app/src/main/java/com/alo/app/AloV6.kt"
GRADLE = ROOT / "app/build.gradle.kts"
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

def once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Build58 {label}: expected exactly one anchor, found {count}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 68", "versionCode = 69", "versionCode")
g = once(g, 'versionName = "57.0-Premium-3D-Orbit-Voice"',
         'versionName = "58.0-True-3D-Voice-Particle-Animation"', "versionName")

# Make the main shell visibly tumble in three dimensions rather than pulse or scale only.
s = once(s,
'''        val spin = t * (if (speaking) 1.45 else .24)''',
'''        // Continuous multi-axis tumble: speaking is energetic; silence remains a gentle 3D roll.
        val spin = t * (if (speaking) 3.10 else .58)''',
"main 3D spin")
s = once(s,
'''        val shellSpin = (spin * 48.0).toFloat()''',
'''        val shellSpin = (t * (if (speaking) 310.0 else 68.0) + e * 24.0).toFloat()''',
"shell full rotation")
s = once(s,
'''            camera.rotateX((kotlin.math.sin(t * .78 + i * .61).toFloat()) * (7f + e * 23f))
            camera.rotateY((kotlin.math.cos(t * .63 + i * .47).toFloat()) * (9f + e * 27f))''',
'''            camera.rotateX((t * (if (speaking) 92.0 else 24.0) + kotlin.math.sin(t * 1.18 + i * .61) * (18.0 + e * 25.0)).toFloat())
            camera.rotateY((t * (if (speaking) -128.0 else 31.0) + kotlin.math.cos(t * .93 + i * .47) * (22.0 + e * 29.0)).toFloat())
            camera.rotateZ((t * (if (speaking) 76.0 else 17.0) + i * 13.0).toFloat())''',
"per-fragment multi-axis camera rotation")
s = once(s,
'''            railCamera.rotateX((18.0 * kotlin.math.sin(spin * (1.0 + i * .17) + i)).toFloat())
            railCamera.rotateY((29.0 * kotlin.math.cos(spin * (.76 + i * .11) + i * .7)).toFloat())
            railCamera.rotateZ((spin * (if (i == 0) 57.0 else if (i == 1) -76.0 else 41.0)).toFloat() + i * 58f)''',
'''            railCamera.rotateX((42.0 * kotlin.math.sin(spin * (1.0 + i * .17) + i) + t * (if (speaking) 44.0 else 8.0)).toFloat())
            railCamera.rotateY((58.0 * kotlin.math.cos(spin * (.76 + i * .11) + i * .7) + t * (if (speaking) -61.0 else 11.0)).toFloat())
            railCamera.rotateZ((spin * (if (i == 0) 126.0 else if (i == 1) -164.0 else 93.0)).toFloat() + i * 58f)''',
"main rings true 3D roll")
s = once(s,
'''            val offset = base * (.035f + breakup * (.34f + .09f * depth))''',
'''            val offset = base * (.025f + breakup * (.88f + .18f * depth))''',
"larger speech fragmentation")
s = once(s,
'''            val panelRotation = angle + (if (speaking) (e * 28f * kotlin.math.sin(t * 3.4 + i * .91).toFloat()) else 0f)''',
'''            val panelRotation = angle + (t * (if (speaking) 118.0 else 26.0)).toFloat() +
                (if (speaking) (e * 68f * kotlin.math.sin(t * 3.4 + i * .91).toFloat()) else 0f)''',
"independent fragment tumbling")
s = once(s,
'''            val orbit = base * (1.10f + breakup * .95f + (i % 4) * .035f)''',
'''            val orbit = base * (1.12f + breakup * 1.75f + (i % 4) * .075f)''',
"particle scatter radius")

# Apply the same unmistakable 3D roll to both A and N premium orbit variants.
s = once(s,
'''            letterCamera.rotateY((kotlin.math.sin(spin * .8) * (10.0 + e * 23.0)).toFloat())
            letterCamera.rotateX((kotlin.math.cos(spin * .63) * (8.0 + e * 17.0)).toFloat())
            letterCamera.rotateZ((spin * 21.0).toFloat())''',
'''            letterCamera.rotateY((t * (if (speaking) 112.0 else 25.0) + kotlin.math.sin(spin * .8) * (24.0 + e * 28.0)).toFloat())
            letterCamera.rotateX((t * (if (speaking) -84.0 else 18.0) + kotlin.math.cos(spin * .63) * (20.0 + e * 22.0)).toFloat())
            letterCamera.rotateZ((spin * 78.0).toFloat())''',
"letter multi-axis 3D rotation")
s = once(s,
'''            val orbit = base * (1.12f + spread * (1.4f + (i % 4) * .17f))''',
'''            val orbit = base * (1.12f + spread * (2.15f + (i % 4) * .24f))''',
"A/N particle scatter")

# More professional, longer but still bounded entry. Every entry begins with Salam.
start = s.index("    private fun liveWelcomePrompt(p: SharedPreferences): String {")
end = s.index("    private fun handle(t: String, key: String, p: SharedPreferences, gen: Int) {", start)
welcome = r'''    private fun liveWelcomePrompt(p: SharedPreferences): String {
        val displayName = p.getString("name", "")?.trim().orEmpty()
        val nameLine = if (displayName.isNotBlank()) "এরপর ব্যবহারকারীকে নাম ধরে স্বাভাবিকভাবে সম্বোধন করো: $displayName।"
                       else "ব্যবহারকারীর নাম সংরক্ষিত নেই, তাই কোনো নাম অনুমান বা বানিয়ে বলবে না।"
        val permissionLine = "কোনো নির্দিষ্ট কাজের জন্য অতিরিক্ত অনুমতি প্রয়োজন হলে কাজটি শুরুর আগে কোন অনুমতি এবং কেন দরকার তা সংক্ষেপে বুঝিয়ে বলবে; স্পষ্ট সম্মতি ছাড়া কোনো অনুমতি চালু বা সেটিংস পরিবর্তন করবে না।"
        val entrance = when ((System.currentTimeMillis() / 1000L % 4L).toInt()) {
            0 -> "আমি আলো—তোমার AI সহকারী। তোমার কথা মনোযোগ দিয়ে শুনব এবং প্রয়োজনীয় কাজগুলো ধাপে ধাপে গুছিয়ে সম্পন্ন করতে সাহায্য করব।"
            1 -> "আমি আলো। তথ্য খোঁজা, পরিকল্পনা করা, ফোনের অনুমোদিত কাজ এবং তোমার দৈনন্দিন ডিজিটাল কাজ সহজ করতে প্রস্তুত আছি।"
            2 -> "ALO Live এখন প্রস্তুত। আমি তোমার AI সহকারী আলো—তুমি যে কাজটি করতে চাও, সেটি বুঝে পরিষ্কারভাবে সাহায্য করব।"
            else -> "আমি আলো, তোমার AI সহকারী। তোমার নির্দেশকে অগ্রাধিকার দিয়ে প্রাসঙ্গিক তথ্য ও অনুমোদিত টুল ব্যবহার করে কাজ এগিয়ে নেব।"
        }
        return "আসসালামু আলাইকুম! ALO Live-এ তোমাকে স্বাগতম। $entrance $nameLine আমি অপ্রয়োজনীয়ভাবে কথা বলে বিরক্ত করব না; তুমি কথা বললে শুনব, প্রশ্ন করলে উত্তর দেব এবং নির্দেশ দিলে সেই কাজের প্রাসঙ্গিক তথ্য বিশ্লেষণ করব। $permissionLine স্ক্রিন শেয়ার চালু হলে একবার সংক্ষেপে নিশ্চিত করব, কিন্তু স্ক্রিনের প্রতিটি নড়াচড়া, অ্যাপ পরিবর্তন বা দৃশ্য নিজে থেকে বর্ণনা করব না। এখন আমি তোমার কথা শোনার জন্য প্রস্তুত।"
    }

'''
s = s[:start] + welcome + s[end:]

# Screen-share entry gets a single Salam-first confirmation; no automatic screen narration.
s = once(s,
'''প্রথমেই বলবে: ‘আসসালামু আলাইকুম!’ এরপর একবার সংক্ষেপে জানাবে: ‘স্ক্রিন শেয়ার চালু হয়েছে—এখন তুমি চাইলে স্ক্রিনের কোনো কাজ করতে আমাকে বলতে পারো।’''',
'''প্রথমেই বলবে: ‘আসসালামু আলাইকুম!’ এরপর পেশাদারভাবে একবার জানাবে: ‘ALO Live Screen Share চালু হয়েছে। তুমি যে কাজের নির্দেশ দেবে, আমি শুধু সেটির প্রয়োজনীয় স্ক্রিন তথ্য বিশ্লেষণ করব।’''',
"screen-share professional entry")

SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
print("Build58 true 3D tumble, speech-fragment scattering, professional Salam-first entry applied")
