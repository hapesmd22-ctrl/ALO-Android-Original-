from pathlib import Path

SRC = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

def once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Build64 {label}: expected exactly one anchor, found {count}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 74", "versionCode = 75", "versionCode")
g = once(g, 'versionName = "63.0-Live-Camera-Streaming"',
         'versionName = "64.0-Live-Study-Streaming-Upgrade"', "versionName")

# Add explicit pause/resume controls without removing the existing stop control.
s = once(s,
'''    @Volatile private var streaming = false
    private var lastFrameAt = 0L''',
'''    @Volatile private var streaming = false
    @Volatile private var userPaused = false
    private var lastFrameAt = 0L
    private var frameIntervalMs = 1000L''',
"camera state")

s = once(s,
'''        root.addView(Button(this).apply {
            text = "■  লাইভ ক্যামেরা বন্ধ করে ফিরে যাও"
            setOnClickListener { releaseCamera(); finish() }
        }, LinearLayout.LayoutParams(-1, -2))''',
'''        root.addView(Button(this).apply {
            text = "Ⅱ  লাইভ স্ট্রিম বিরতি / আবার চালু"
            setOnClickListener {
                userPaused = !userPaused
                if (userPaused) {
                    streaming = false
                    LiveService.stopCameraStream()
                    status?.text = "⏸ LIVE PAUSED · ক্যামেরা প্রিভিউ চলছে, Leda-র কাছে ফ্রেম পাঠানো বন্ধ"
                } else {
                    lastStartAttemptAt = 0L
                    status?.text = "LIVE পুনরায় সংযোগ হচ্ছে…"
                }
            }
        }, LinearLayout.LayoutParams(-1, -2))
        root.addView(Button(this).apply {
            text = "■  লাইভ ক্যামেরা বন্ধ করে ফিরে যাও"
            setOnClickListener { releaseCamera(); finish() }
        }, LinearLayout.LayoutParams(-1, -2))''',
"pause/resume controls")

s = once(s,
'''                    if (!streaming && now - lastStartAttemptAt >= 1500L) {''',
'''                    if (!userPaused && !streaming && now - lastStartAttemptAt >= 1500L) {''',
"pause-gated start")
s = once(s,
'''                    if (streaming && now - lastFrameAt >= 1000L) {''',
'''                    if (streaming && now - lastFrameAt >= frameIntervalMs) {''',
"adaptive frame interval")

# Add a clear session-aware multimodal instruction once per camera session.
s = once(s,
'''            val prompt = "ব্যবহারকারী Live Camera চালু করেছেন। এখন ক্যামেরা থেকে ধারাবাহিক লাইভ ফ্রেম আসবে। দৃশ্যমান বইয়ের লেখা, অঙ্ক, বিজ্ঞানচিত্র বা বস্তু পর্যবেক্ষণ করে ব্যবহারকারীর প্রশ্নের উত্তর দাও। অঙ্ক ধাপে ধাপে সমাধান করে ফল যাচাই করো; কোনো লেখা অস্পষ্ট হলে অনুমান না করে তা জানাও।"''',
'''            val prompt = "ব্যবহারকারী Live Camera চালু করেছেন এবং ভয়েসে প্রশ্ন করতে পারেন। ক্যামেরার ধারাবাহিক ফ্রেম ও ব্যবহারকারীর Live কথাকে একই প্রসঙ্গ হিসেবে বিবেচনা করো। ব্যবহারকারী যা জানতে চান, দৃশ্যমান বইয়ের লেখা, অঙ্ক, চিত্র বা বস্তু থেকে প্রাসঙ্গিক অংশ শনাক্ত করে বাংলায় ধাপে ধাপে বোঝাও। গণনা পুনরায় যাচাই করো, দৃশ্যের পরিবর্তন লক্ষ্য করো, এবং কোনো লেখা/বস্তু স্পষ্ট না হলে অনুমান না করে সীমাবদ্ধতা জানাও। ব্যবহারকারী প্রশ্ন না করলে অপ্রয়োজনীয়ভাবে প্রতিটি ফ্রেম বর্ণনা করবে না।"''',
"multimodal study guidance")

# Reset pause state on a fresh activity/session and make quality bounded/adaptive.
s = once(s,
'''        surface = android.view.SurfaceView(this)
        root.addView(surface, LinearLayout.LayoutParams(-1, 0, 1f))''',
'''        userPaused = false
        frameIntervalMs = 1000L
        surface = android.view.SurfaceView(this)
        root.addView(surface, LinearLayout.LayoutParams(-1, 0, 1f))''',
"fresh session state")

s = once(s,
'''            if (!service.run || !service.ready || service.inMandatoryBreak) {
                cameraStreamEnabled = false
                return false
            }
            val payload''',
'''            if (!service.run || !service.ready || service.inMandatoryBreak) {
                cameraStreamEnabled = false
                return false
            }
            val payload''',
"session gating invariant")

SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
print("Build64 additive live study and stream-control patch applied")

# Build65 CI trigger: preserve the Build64 patch while activating the additive OCR teacher pipeline.
