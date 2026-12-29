from pathlib import Path

source = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = source.read_text(encoding="utf-8")

def once(old: str, new: str, label: str):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Build50 {label} anchor mismatch: {count}")
    s = s.replace(old, new, 1)

once('''        body += tv("প্রতিটি অনুমতির বিস্তারিত", 17f, AC, true)
        items.forEach { item ->
            val allowed = item.granted()
''', '''        body += card().apply {
            addView(tv("নয়টি বিদ্যমান অ্যাক্সেস · Permission Audit", 15f, TX, true))
            addView(tv("এখানে নতুন বা অপ্রয়োজনীয় অনুমতি যোগ করা হয়নি। Accessibility ও Overlay হলো বিশেষ App Access; Microphone, Camera, Contacts, SMS, Phone ও Notifications হলো Android runtime permission; Live Screen Share প্রতিটি সেশনে Android-এর MediaProjection সম্মতি নিয়ে চলে। Foreground Service চলমান অনুমোদিত সেশন ধরে রাখে—এটি আলাদা ব্যবহারকারী-অনুমতি নয়।", 11.5f, MUT).apply { setPadding(0, dp(7), 0, 0) })
        }
        body += tv("প্রতিটি অনুমতির বিস্তারিত", 17f, AC, true)
        items.forEach { item ->
            val allowed = item.granted()
            val accessType = when (item.title) {
                "Accessibility Service", "Display over other apps" -> "বিশেষ App Access · সিস্টেম সেটিংস থেকে চালু/বন্ধ"
                "Live Screen Share" -> "প্রতি সেশন · MediaProjection consent"
                else -> "Runtime permission · Android App Permissions"
            }
''', "permission audit classification")
once('''                titleBox.addView(tv(item.title, 15f, TX, true))
                titleBox.addView(tv(item.detail, 11f, MUT).apply { setPadding(0, dp(3), 0, 0) })
''', '''                titleBox.addView(tv(item.title, 15f, TX, true))
                titleBox.addView(tv(item.detail, 11f, MUT).apply { setPadding(0, dp(3), 0, 0) })
                titleBox.addView(tv(accessType, 9.5f, AC).apply { setPadding(0, dp(3), 0, 0) })
''', "permission category label")
once('''    private var previousSpeakerphoneOn: Boolean = false
    private var audioFocusRequest: android.media.AudioFocusRequest? = null
''', '''    private var previousSpeakerphoneOn: Boolean = false
    private var audioFocusRequest: android.media.AudioFocusRequest? = null
    @Volatile private var readyAnnouncementSent = false
    private var previousScreenSignature: IntArray? = null
    private var lastScreenPromptAt = 0L
''', "proactive screen state")
once('''        reconnectAttempts = 0
        modelDiscoveryAttempted = false
''', '''        reconnectAttempts = 0
        readyAnnouncementSent = false
        modelDiscoveryAttempted = false
''', "reset ready announcement for new Live session")
once('''                onBubbleState?.invoke("idle")
                say("🟢 Connected — আলো শুনছে, কথা বলো")
                return
''', '''                onBubbleState?.invoke("idle")
                say("🟢 Connected — আলো প্রস্তুত")
                if (!readyAnnouncementSent) {
                    readyAnnouncementSent = true
                    h.postDelayed({
                        if (run && ready) sendProactivePrompt("Live Voice এখন সংযুক্ত। ব্যবহারকারী এখনো কথা বলেনি। নিজে থেকে স্বাভাবিক, সংক্ষিপ্ত ও উষ্ণ বাংলায় বলো: ‘আমি প্রস্তুত—তুমি যা করতে চাও বলো, অথবা স্ক্রিন শেয়ার চালু করলে আমি স্ক্রিনের পরিবর্তন নিজে থেকেই বুঝে জানাব।’ এরপর অপেক্ষা করো; একই প্রস্তুতির কথা পুনরাবৃত্তি কোরো না।")
                    }, 350L)
                }
                return
''', "automatic Live ready greeting")
once('''    private fun send(s: String): Boolean = if (run && ready && !inMandatoryBreak) (ws?.send(s) ?: false) else false
''', '''    private fun send(s: String): Boolean = if (run && ready && !inMandatoryBreak) (ws?.send(s) ?: false) else false

    private fun sendProactivePrompt(text: String): Boolean {
        if (!run || !ready || text.isBlank()) return false
        val turn = JSONObject().put("role", "user").put("parts", JSONArray().put(JSONObject().put("text", text)))
        val payload = JSONObject().put("clientContent", JSONObject()
            .put("turns", JSONArray().put(turn)).put("turnComplete", true))
        return send(payload.toString())
    }
''', "Live proactive prompt sender")
once('''            sharing = true
            screenShareActive = true
            latestScreenFrameBase64 = null
            latestScreenFrameAt = 0L
            fg(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE or ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
''', '''            sharing = true
            screenShareActive = true
            latestScreenFrameBase64 = null
            latestScreenFrameAt = 0L
            previousScreenSignature = null
            lastScreenPromptAt = 0L
            fg(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE or ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
''', "screen-share signature reset")
frame_start = s.index("    private fun frame() {")
frame_end = s.index("\n    private fun stopScreen()", frame_start)
frame_block = s[frame_start:frame_end]
old_frame_state = "            latestScreenFrameBase64 = encoded\n            latestScreenFrameAt = System.currentTimeMillis()\n"
if frame_block.count(old_frame_state) != 1:
    raise SystemExit("Build50 frame state anchor mismatch")
new_frame_state = """            latestScreenFrameBase64 = encoded
            val frameAt = System.currentTimeMillis()
            latestScreenFrameAt = frameAt
            val sample = Bitmap.createScaledBitmap(bmp, 24, 40, true)
            val pixels = IntArray(24 * 40)
            sample.getPixels(pixels, 0, 24, 0, 0, 24, 40)
            sample.recycle()
            val previous = previousScreenSignature
            var changedPixels = if (previous == null || previous.size != pixels.size) pixels.size else 0
            if (previous != null && previous.size == pixels.size) {
                for (i in pixels.indices) {
                    val a = pixels[i]; val b = previous[i]
                    val delta = kotlin.math.abs(android.graphics.Color.red(a) - android.graphics.Color.red(b)) +
                        kotlin.math.abs(android.graphics.Color.green(a) - android.graphics.Color.green(b)) +
                        kotlin.math.abs(android.graphics.Color.blue(a) - android.graphics.Color.blue(b))
                    if (delta >= 42) changedPixels++
                }
            }
            previousScreenSignature = pixels
            val visualChangeDetected = changedPixels >= 6
"""
frame_block = frame_block.replace(old_frame_state, new_frame_state, 1)
lines = frame_block.splitlines()
send_index = next((i for i, line in enumerate(lines) if line.startswith("            send(")), -1)
if send_index < 0:
    raise SystemExit("Build50 frame send call not found")
lines[send_index] = lines[send_index].replace("            send(", "            val frameSent = send(", 1)
lines[send_index+1:send_index+1] = [
    "            if (frameSent && visualChangeDetected && frameAt - lastScreenPromptAt >= 1800L) {",
    "                lastScreenPromptAt = frameAt",
    "                val first = previous == null",
    "                sendProactivePrompt(if (first)",
    "                    \"স্ক্রিন শেয়ার এখন শুরু হয়েছে এবং প্রথম দৃশ্য এসেছে। দৃশ্যমান স্ক্রিনটি নিজে থেকে পড়ে সংক্ষেপে বলো কী দেখা যাচ্ছে এবং ব্যবহারকারীর জন্য পরবর্তী উপযোগী পদক্ষেপ কী হতে পারে। ব্যবহারকারীকে আগে বলতে বাধ্য কোরো না.\"",
    "                else",
    "                    \"সর্বশেষ স্ক্রিন ফ্রেম আগের ফ্রেমের তুলনায় বদলেছে—এতে ছোট পরিবর্তন, নতুন লেখা, স্ক্রল বা নতুন অংশ দেখা যেতে পারে। নতুন দৃশ্যমান viewport নিজে থেকে পড়ো; আগের অবস্থানের লেখা ধরে নিও না। নতুন/পরিবর্তিত অংশ সংক্ষেপে বাংলায় জানাও, বড় লেখা হলে দৃশ্যমান অংশ থেকে পড়া চালিয়ে যাও এবং প্রাসঙ্গিক পরবর্তী পদক্ষেপ প্রস্তাব করো। একই দৃশ্য পুনরাবৃত্তি কোরো না; নিজে থেকে কোনো সংবেদনশীল কাজ সম্পন্ন কোরো না.\")",
    "            }"
]
s = s[:frame_start] + "\n".join(lines) + s[frame_end:]

once('''        latestScreenFrameBase64 = null
        latestScreenFrameAt = 0L
        val oldDisplay = vd
''', '''        latestScreenFrameBase64 = null
        latestScreenFrameAt = 0L
        previousScreenSignature = null
        lastScreenPromptAt = 0L
        val oldDisplay = vd
''', "clear visual signature on screen-share stop")
once('''        sessionStartedAt = 0L; activeLiveKey = ""
''', '''        sessionStartedAt = 0L; activeLiveKey = ""
        readyAnnouncementSent = false
        previousScreenSignature = null
        lastScreenPromptAt = 0L
''', "clear proactive state on Live stop")
source.write_text(s, encoding="utf-8")
gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode = 60") != 1 or g.count('versionName = "49.0-Joyful-Personality-Universal-Agent"') != 1:
    raise SystemExit("Build50 expected exact Build49 version metadata")
g = g.replace("versionCode = 60", "versionCode = 61", 1)
g = g.replace('versionName = "49.0-Joyful-Personality-Universal-Agent"', 'versionName = "50.0-Proactive-Live-Screen-Intelligence"', 1)
gradle.write_text(g, encoding="utf-8")
print("Build50 proactive Live Screen Intelligence and permission audit patch applied")
