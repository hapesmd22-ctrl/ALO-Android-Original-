from pathlib import Path
source = Path("app/src/main/java/com/alo/app/AloV6.kt")
s = source.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build52 {label} anchor mismatch: {n}")
    s = s.replace(old, new, 1)

once("""        @Volatile var lastEventType: Int = 0
        // Prefer the focused window, then the active window during app/launcher transitions.
""", """        @Volatile var lastEventType: Int = 0
        @Volatile var windowChangeSeq: Int = 0
        @Volatile var lastWindowChangeAt: Long = 0L
        @Volatile var lastWindowChangePackage: String = ""
        @Volatile var lastWindowChangeClass: String = ""
        // Only true window transitions are announced; content/scroll events stay silent.
        // Prefer the focused window, then the active window during app/launcher transitions.
""", "accessibility transition fields")

once("""        lastEventAt = System.currentTimeMillis()
        lastEventPackage = e.packageName?.toString().orEmpty()
        lastEventType = e.eventType
""", """        lastEventAt = System.currentTimeMillis()
        lastEventPackage = e.packageName?.toString().orEmpty()
        lastEventType = e.eventType
        if (e.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) {
            val pkg = e.packageName?.toString().orEmpty()
            val cls = e.className?.toString().orEmpty()
            val lower = pkg.lowercase(Locale.ROOT)
            val isKeyboard = lower.contains("inputmethod") || lower.contains("keyboard") || lower.contains("honeyboard")
            if (pkg.isNotBlank() && pkg != this.packageName && !isKeyboard) {
                lastWindowChangeAt = lastEventAt
                lastWindowChangePackage = pkg
                lastWindowChangeClass = cls
                windowChangeSeq++
            }
        }
""", "window transition event capture")

once("""    @Volatile private var screenTaskActiveUntil = 0L
    @Volatile private var screenTaskPromptPending = false
    @Volatile private var screenChangePending = false
    @Volatile private var stableFramesAfterChange = 0
""", """    @Volatile private var screenTaskActiveUntil = 0L
    @Volatile private var screenTaskPromptPending = false
    @Volatile private var screenChangePending = false
    @Volatile private var stableFramesAfterChange = 0
    @Volatile private var screenShareAnnouncementPending = false
    private var lastHandledWindowChangeSeq = 0
    private var lastMajorWindowPromptAt = 0L
""", "screen transition state")

once("""    private fun isScreenTaskActive(now: Long): Boolean {
        if (now <= screenTaskActiveUntil) return true
        screenTaskPromptPending = false
        screenChangePending = false
        stableFramesAfterChange = 0
        return false
    }
""", """    private fun isScreenTaskActive(now: Long): Boolean {
        if (now <= screenTaskActiveUntil) return true
        screenTaskPromptPending = false
        screenChangePending = false
        stableFramesAfterChange = 0
        return false
    }

    private fun liveWelcomePrompt(p: SharedPreferences): String {
        val displayName = p.getString("name", "")?.trim().orEmpty()
        val missing = mutableListOf<String>()
        if (AloAccess.inst == null) missing += "Accessibility Service — স্ক্রিনের বড় পরিবর্তন ও অ্যাপ শনাক্ত/ফোন নিয়ন্ত্রণ"
        if (Build.VERSION.SDK_INT >= 23 && !Settings.canDrawOverlays(this)) missing += "Display over other apps — ALO bubble/overlay"
        if (checkSelfPermission(Manifest.permission.CAMERA) != android.content.pm.PackageManager.PERMISSION_GRANTED) missing += "Camera — ক্যামেরা/ছবি"
        if (checkSelfPermission(Manifest.permission.READ_CONTACTS) != android.content.pm.PackageManager.PERMISSION_GRANTED) missing += "Contacts — কন্টাক্ট খোঁজা"
        if (checkSelfPermission(Manifest.permission.SEND_SMS) != android.content.pm.PackageManager.PERMISSION_GRANTED) missing += "SMS — অনুমোদিত SMS পাঠানো"
        if (checkSelfPermission(Manifest.permission.CALL_PHONE) != android.content.pm.PackageManager.PERMISSION_GRANTED) missing += "Phone calls — কল শুরু করা"
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED) missing += "Notifications — কাজের নোটিফিকেশন/Wake Word"
        val nameLine = if (displayName.isNotBlank()) "এরপর তাকে নাম ধরে স্বাভাবিকভাবে সম্বোধন করো: $displayName।" else "ব্যবহারকারীর নাম সংরক্ষিত নেই, তাই কোনো নাম অনুমান বা বানিয়ে বলবে না।"
        val permissionLine = if (missing.isEmpty()) "বর্তমানে শনাক্ত করা প্রয়োজনীয় অ্যাক্সেসগুলো চালু আছে।" else
            "এই অ্যাক্সেসগুলো এখন বন্ধ: " + missing.joinToString("; ") + ". অভ্যর্থনার শেষে এক বাক্যে জানাও যে সংশ্লিষ্ট সুবিধা ব্যবহার করতে চাইলে ALO Permission Center থেকে চালু করতে হবে; জোর করো না এবং নিজে থেকে সেটিংস বদলাবে না।"
        return "Live Voice এখন সংযুক্ত এবং মাইক্রোফোন প্রস্তুত। ব্যবহারকারী এখনো কথা বলেনি। এখনই একবার আকর্ষণীয় কিন্তু সংক্ষিপ্ত, স্বাভাবিক বাংলাদেশি বাংলায় অভ্যর্থনা জানাও। ক্রমটি হবে: প্রথমে ‘আসসালামু আলাইকুম!’ বলে সালাম, তারপর ALO-তে স্বাগতম জানাও, তারপর বলো ‘আমি আলো, তোমার AI সহকারী।’ $nameLine এরপর এক বাক্যে বলো যে কথা, তথ্য খোঁজা এবং ব্যবহারকারীর অনুমোদিত ফোনের কাজগুলোতে সাহায্য করবে; স্ক্রিন শেয়ার চালু থাকলে বড় অ্যাপ/উইন্ডো পরিবর্তনও বুঝে জানাবে, কিন্তু সাধারণ স্ক্রল বা ছোট অ্যানিমেশনে বিরক্ত করবে না। $permissionLine একই অভ্যর্থনা একবারই বলবে, পুনরাবৃত্তি করবে না; তারপর ব্যবহারকারীর কথা শোনার জন্য অপেক্ষা করবে।"
    }
""", "welcome and permission audit helper")

once("""                    h.postDelayed({
                        if (run && ready) sendProactivePrompt("Live Voice এখন সংযুক্ত। ব্যবহারকারী এখনো কথা বলেনি। নিজে থেকে স্বাভাবিক, সংক্ষিপ্ত ও উষ্ণ বাংলায় বলো: ‘আমি প্রস্তুত—তুমি যা করতে চাও বলো, অথবা স্ক্রিন শেয়ার চালু করলে আমি স্ক্রিনের পরিবর্তন নিজে থেকেই বুঝে জানাব।’ এরপর অপেক্ষা করো; একই প্রস্তুতির কথা পুনরাবৃত্তি কোরো না।")
                    }, 350L)
""", """                    h.postDelayed({
                        if (run && ready) sendProactivePrompt(liveWelcomePrompt(p))
                    }, 350L)
""", "personalized Live greeting")

once("""            previousScreenSignature = null
            lastScreenPromptAt = 0L
            fg(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE or ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
""", """            previousScreenSignature = null
            lastScreenPromptAt = 0L
            screenShareAnnouncementPending = true
            lastHandledWindowChangeSeq = AloAccess.windowChangeSeq
            lastMajorWindowPromptAt = 0L
            fg(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE or ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
""", "screen share announcement initialization")

once("""            val frameSent = send("{\\"realtimeInput\\":{\\"video\\":{\\"mimeType\\":\\"image/jpeg\\",\\"data\\":\\"" + encoded + "\\"}}}")
            if (frameSent && isScreenTaskActive(frameAt)) {
""", """            val frameSent = send("{\\"realtimeInput\\":{\\"video\\":{\\"mimeType\\":\\"image/jpeg\\",\\"data\\":\\"" + encoded + "\\"}}}")
            if (frameSent && screenShareAnnouncementPending) {
                if (sendProactivePrompt("ব্যবহারকারী এইমাত্র Android-এর সম্মতি দিয়ে Live Screen Share চালু করেছেন। সংক্ষেপে বাংলায় জানাও: ‘স্ক্রিন শেয়ার চালু হয়েছে—এখন আমি তোমার দৃশ্যমান স্ক্রিন দেখতে পাচ্ছি।’ এরপর শুধু গুরুত্বপূর্ণ অ্যাপ/উইন্ডো পরিবর্তন বা কাজের প্রয়োজনীয় ধাপেই কথা বলবে; সাধারণ স্ক্রল বা অ্যানিমেশন বর্ণনা করবে না।")) {
                    screenShareAnnouncementPending = false
                }
            }
            val currentWindowSeq = AloAccess.windowChangeSeq
            if (frameSent && currentWindowSeq != lastHandledWindowChangeSeq) {
                lastHandledWindowChangeSeq = currentWindowSeq
                val eventAt = AloAccess.lastWindowChangeAt
                val eventPackage = AloAccess.lastWindowChangePackage
                val eventClass = AloAccess.lastWindowChangeClass
                if (frameAt - eventAt in 0L..5000L && eventPackage.isNotBlank() &&
                    eventPackage != packageName && frameAt - lastMajorWindowPromptAt >= 2500L) {
                    val sent = sendProactivePrompt("Live Screen Share চলার সময় Android একটি বড় window/app transition জানিয়েছে। বর্তমান সর্বশেষ ভিডিও ফ্রেম দেখে যাচাই করো। Window package hint: $eventPackage; class hint: $eventClass। যদি এটি Home Screen, Recent Apps, বা নতুন অ্যাপ/গুরুত্বপূর্ণ নতুন উইন্ডো হয়, এক বাক্যে স্বাভাবিক বাংলায় জানাও এখন কোন দৃশ্য/অ্যাপ দেখা যাচ্ছে এবং প্রয়োজনে জিজ্ঞেস করো ব্যবহারকারী কী করতে চান। যদি এটি কেবল keyboard, ক্ষণস্থায়ী overlay, বা অপ্রাসঙ্গিক transition হয়, নীরব থাকো। স্ক্রল, ছোট UI পরিবর্তন বা অ্যানিমেশনকে বড় পরিবর্তন বলবে না।")
                    if (sent) lastMajorWindowPromptAt = frameAt
                }
            }
            if (frameSent && isScreenTaskActive(frameAt)) {
""", "major window transition narration")

once("""        screenTaskActiveUntil = 0L
        screenTaskPromptPending = false
        screenChangePending = false
        stableFramesAfterChange = 0
        val oldDisplay = vd
""", """        screenTaskActiveUntil = 0L
        screenTaskPromptPending = false
        screenChangePending = false
        stableFramesAfterChange = 0
        screenShareAnnouncementPending = false
        lastHandledWindowChangeSeq = AloAccess.windowChangeSeq
        lastMajorWindowPromptAt = 0L
        val oldDisplay = vd
""", "screen stop transition reset")

once("""        stableFramesAfterChange = 0
        readyAnnouncementSent = false
        previousScreenSignature = null
""", """        stableFramesAfterChange = 0
        screenShareAnnouncementPending = false
        lastHandledWindowChangeSeq = AloAccess.windowChangeSeq
        lastMajorWindowPromptAt = 0L
        readyAnnouncementSent = false
        previousScreenSignature = null
""", "Live stop transition reset")

source.write_text(s, encoding="utf-8")
gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
if g.count("versionCode = 62") != 1 or g.count('versionName = "51.0-Task-Gated-Screen-Intelligence"') != 1:
    raise SystemExit("Build52 expected exact Build51 version metadata")
g = g.replace("versionCode = 62", "versionCode = 63", 1)
g = g.replace('versionName = "51.0-Task-Gated-Screen-Intelligence"', 'versionName = "52.0-Major-Screen-Awareness-Welcome"', 1)
gradle.write_text(g, encoding="utf-8")
print("Build52 major screen awareness, welcome and permission audit patch applied")
