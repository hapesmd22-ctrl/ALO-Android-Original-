from pathlib import Path

source = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = source.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build51 {label} anchor mismatch: {n}")
    s = s.replace(old, new, 1)

once("""    @Volatile private var readyAnnouncementSent = false
    private var previousScreenSignature: IntArray? = null
    private var lastScreenPromptAt = 0L
""", """    @Volatile private var readyAnnouncementSent = false
    private var previousScreenSignature: IntArray? = null
    private var lastScreenPromptAt = 0L
    @Volatile private var screenTaskActiveUntil = 0L
    @Volatile private var screenTaskPromptPending = false
    @Volatile private var screenChangePending = false
    @Volatile private var stableFramesAfterChange = 0
""", "task gate fields")

once("""    private fun sendProactivePrompt(text: String): Boolean {
        if (!run || !ready || text.isBlank()) return false
        val turn = JSONObject().put("role", "user").put("parts", JSONArray().put(JSONObject().put("text", text)))
        val payload = JSONObject().put("clientContent", JSONObject()
            .put("turns", JSONArray().put(turn)).put("turnComplete", true))
        return send(payload.toString())
    }
""", """    private fun sendProactivePrompt(text: String): Boolean {
        if (!run || !ready || text.isBlank()) return false
        val turn = JSONObject().put("role", "user").put("parts", JSONArray().put(JSONObject().put("text", text)))
        val payload = JSONObject().put("clientContent", JSONObject()
            .put("turns", JSONArray().put(turn)).put("turnComplete", true))
        return send(payload.toString())
    }

    private fun activateScreenTask() {
        screenTaskActiveUntil = System.currentTimeMillis() + 90_000L
        screenTaskPromptPending = true
        screenChangePending = false
        stableFramesAfterChange = 0
    }

    private fun isScreenTaskActive(now: Long): Boolean {
        if (now <= screenTaskActiveUntil) return true
        screenTaskPromptPending = false
        screenChangePending = false
        stableFramesAfterChange = 0
        return false
    }
""", "task activation helpers")

once("VOICE OUTPUT RULE (STRICT):", """SCREEN SPEECH GATE (STRICT): Live video frames are passive visual context, not a request to speak. Never narrate merely because the user scrolls up/down/sideways, opens Home, Recent Apps, switches apps, or because of animations, small visual flicker, or ordinary screen changes. Do not comment on the screen unless the user has explicitly requested a phone/app task and you have started handling that task with the phone tools. During an active task, inspect the current screen silently and speak only when a stable, task-relevant change affects the next step, a real error/permission/decision requires the user's attention, or the requested task has a verified result. Ignore navigation-only and transient changes; do not announce every scroll or intermediate frame. When no task is active, remain silent about screen content even though video frames continue arriving. Never infer a task from passive video alone.\\n\\nVOICE OUTPUT RULE (STRICT):""", "passive video speech policy")

once("""    private fun tool(id: String, name: String, args: JSONObject) {
        val res = when (name) {
""", """    private fun tool(id: String, name: String, args: JSONObject) {
        if (name == "open_app" || name == "screen_text" || name == "phone_do") activateScreenTask()
        val res = when (name) {
""", "explicit task activation")

start = s.index("            if (frameSent && visualChangeDetected")
end = s.index("\\n            }\\n        } catch", start) + len("\\n            }")
replacement = """            if (frameSent && isScreenTaskActive(frameAt)) {
                if (visualChangeDetected) {
                    screenChangePending = true
                    stableFramesAfterChange = 0
                } else if (screenChangePending) {
                    stableFramesAfterChange++
                }
                val firstTaskReadReady = screenTaskPromptPending && !visualChangeDetected
                val stableTaskChangeReady = screenChangePending && stableFramesAfterChange >= 2
                if ((firstTaskReadReady || stableTaskChangeReady) && frameAt - lastScreenPromptAt >= 8000L) {
                    val firstTaskRead = screenTaskPromptPending
                    val sent = sendProactivePrompt(if (firstTaskRead)
                        "ব্যবহারকারী একটি নির্দিষ্ট ফোন/অ্যাপের কাজ চেয়েছেন। বর্তমান স্থিতিশীল স্ক্রিনটি কাজের প্রেক্ষিতে নীরবে বিশ্লেষণ করো। শুধু কাজের পরবর্তী সিদ্ধান্ত বা ব্যবহারকারীর জানা জরুরি বিষয় থাকলে সংক্ষেপে বাংলায় বলো; স্ক্রিনের সাধারণ বর্ণনা বা অপ্রয়োজনীয় অগ্রগতি বলবে না।"
                    else
                        "ব্যবহারকারীর সক্রিয় ফোন/অ্যাপ কাজের সময় নতুন স্থিতিশীল স্ক্রিন পরিবর্তন হয়েছে। আগের লেখা/অবস্থান ধরে নিও না; বর্তমান দৃশ্যমান অংশ পড়ে শুধু কাজের পরবর্তী ধাপ বদলালে, কোনো বাধা/অনুমতি/সিদ্ধান্ত দরকার হলে, অথবা যাচাইকৃত ফল পাওয়া গেলে সংক্ষেপে বাংলায় জানাও। পরিবর্তনটি শুধু স্ক্রল/অ্যাপ নেভিগেশন/অ্যানিমেশন হলে এবং পরবর্তী ধাপে প্রভাব না ফেললে কিছু বলবে না। কোনো সংবেদনশীল কাজ নিজে থেকে সম্পন্ন কোরো না.")
                    if (sent) {
                        lastScreenPromptAt = frameAt
                        screenTaskPromptPending = false
                        screenChangePending = false
                        stableFramesAfterChange = 0
                    }
                }
            }"""
s = s[:start] + replacement + s[end:]

once("""        previousScreenSignature = null
        lastScreenPromptAt = 0L
        val oldDisplay = vd
""", """        previousScreenSignature = null
        lastScreenPromptAt = 0L
        screenTaskActiveUntil = 0L
        screenTaskPromptPending = false
        screenChangePending = false
        stableFramesAfterChange = 0
        val oldDisplay = vd
""", "clear task gate on screen stop")

once("""        sessionStartedAt = 0L; activeLiveKey = ""
""", """        sessionStartedAt = 0L; activeLiveKey = ""
        screenTaskActiveUntil = 0L
        screenTaskPromptPending = false
        screenChangePending = false
        stableFramesAfterChange = 0
""", "clear task gate on Live stop")

source.write_text(s, encoding="utf-8")
gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode = 61") != 1 or g.count('versionName = "50.0-Proactive-Live-Screen-Intelligence"') != 1:
    raise SystemExit("Build51 expected exact Build50 version metadata")
g = g.replace("versionCode = 61", "versionCode = 62", 1)
g = g.replace('versionName = "50.0-Proactive-Live-Screen-Intelligence"', 'versionName = "51.0-Task-Gated-Screen-Intelligence"', 1)
gradle.write_text(g, encoding="utf-8")
print("Build51 task-gated screen narration patch applied")
