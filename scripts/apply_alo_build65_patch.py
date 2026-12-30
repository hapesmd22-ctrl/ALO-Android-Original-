from pathlib import Path
import re

SRC = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"Build65 {label}: expected one anchor, found {n}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 75", "versionCode = 76", "versionCode")
g = once(g, 'versionName = "64.0-Live-Study-Streaming-Upgrade"',
         'versionName = "65.0-Bengali-Reading-OCR-Teacher"', "versionName")
g = once(g, 'implementation("androidx.media3:media3-transformer:1.3.1")',
         'implementation("androidx.media3:media3-transformer:1.3.1")\n  implementation("cz.adaptech.tesseract4android:tesseract4android:4.9.0")',
         "Tesseract dependency")

# JitPack is required for the Android Tesseract AAR.
settings = next((p for p in (Path("settings.gradle.kts"), Path("settings.gradle")) if p.exists()), None)
if settings is None:
    raise SystemExit("Build65 settings.gradle(.kts) not found")
st = settings.read_text(encoding="utf-8")
if "jitpack.io" not in st:
    pat = r"(dependencyResolutionManagement\s*\{\s*repositories\s*\{)"
    if not re.search(pat, st):
        raise SystemExit("Build65 could not locate dependencyResolutionManagement.repositories")
    st = re.sub(pat, r'\1\n        maven { url = uri("https://jitpack.io") };', st, count=1)
    settings.write_text(st, encoding="utf-8")

# Use a higher-detail preview when the camera supports it; retain a safe fallback.
s = once(s,
'''            val chosen = params.supportedPreviewSizes
                ?.filter { it.width <= 640 && it.height <= 480 }
                ?.maxByOrNull { it.width * it.height }
                ?: params.previewSize''',
'''            val chosen = params.supportedPreviewSizes
                ?.filter { it.width <= 1280 && it.height <= 720 }
                ?.maxByOrNull { it.width * it.height }
                ?: params.previewSize''',
"high-detail camera preview")
s = once(s, "previewWidth, previewHeight), 62, raw)", "previewWidth, previewHeight), 78, raw)",
         "camera JPEG quality")
s = once(s, "rotated.compress(android.graphics.Bitmap.CompressFormat.JPEG, 62, out)",
         "rotated.compress(android.graphics.Bitmap.CompressFormat.JPEG, 78, out)",
         "stream JPEG quality")

# Add persistent, single-threaded Bengali OCR state to the camera activity.
s = once(s,
'''    private var previewWidth = 640
    private var previewHeight = 480''',
'''    private var previewWidth = 640
    private var previewHeight = 480
    private var ocrApi: com.googlecode.tesseract.android.TessBaseAPI? = null
    private val ocrExecutor = java.util.concurrent.Executors.newSingleThreadExecutor()
    private val ocrBusy = java.util.concurrent.atomic.AtomicBoolean(false)
    @Volatile private var lastOcrAt = 0L
    @Volatile private var lastOcrSentAt = 0L
    @Volatile private var lastOcrText = ""''',
"on-device Bengali OCR state")

s = once(s,
'''        setContentView(root)
        surface!!.holder.addCallback(this)''',
'''        setContentView(root)
        prepareBengaliOcr()
        surface!!.holder.addCallback(this)''',
"initialize Bengali OCR")

# Process at most one still frame every 4 seconds; OCR runs off the camera/UI thread.
s = once(s,
'''                                val out = java.io.ByteArrayOutputStream()
                                rotated.compress(android.graphics.Bitmap.CompressFormat.JPEG, 78, out)''',
'''                                scheduleBengaliOcr(rotated)
                                val out = java.io.ByteArrayOutputStream()
                                rotated.compress(android.graphics.Bitmap.CompressFormat.JPEG, 78, out)''',
"schedule OCR from clear camera frame")

# Insert OCR helper methods before releaseCamera.
s = once(s,
'''    private fun releaseCamera() {
        streaming = false''',
'''    private fun prepareBengaliOcr() {
        Thread {
            try {
                val root = java.io.File(filesDir, "tesseract")
                val data = java.io.File(root, "tessdata")
                if (!data.exists()) data.mkdirs()
                val trained = java.io.File(data, "ben.traineddata")
                if (!trained.exists() || trained.length() < 500_000L) {
                    assets.open("tessdata/ben.traineddata").use { input ->
                        trained.outputStream().use { output -> input.copyTo(output) }
                    }
                }
                val api = com.googlecode.tesseract.android.TessBaseAPI()
                if (api.init(root.absolutePath, "ben")) {
                    api.setPageSegMode(com.googlecode.tesseract.android.TessBaseAPI.PageSegMode.PSM_AUTO)
                    ocrApi = api
                    runOnUiThread { status?.text = "বাংলা OCR প্রস্তুত · বইয়ের লেখা যাচাই করা হচ্ছে…" }
                } else {
                    api.recycle()
                    runOnUiThread { status?.text = "বাংলা OCR চালু হয়নি · Live দৃশ্য বিশ্লেষণ চালু আছে" }
                }
            } catch (e: Exception) {
                runOnUiThread { status?.text = "বাংলা OCR প্রস্তুত করা যায়নি: " + (e.message ?: "ত্রুটি").take(70) }
            }
        }.start()
    }

    private fun scheduleBengaliOcr(frame: android.graphics.Bitmap) {
        val now = android.os.SystemClock.elapsedRealtime()
        if (now - lastOcrAt < 4000L || ocrApi == null || !ocrBusy.compareAndSet(false, true)) return
        lastOcrAt = now
        val copy = try { frame.copy(android.graphics.Bitmap.Config.ARGB_8888, false) }
        catch (_: Exception) { ocrBusy.set(false); return }
        try {
            ocrExecutor.execute {
                try {
                    val api = ocrApi ?: return@execute
                    api.setImage(copy)
                    val recognized = api.getUTF8Text()?.trim().orEmpty()
                    val confidence = api.meanConfidence()
                    if (recognized.length >= 3 && confidence >= 35 && recognized != lastOcrText &&
                        now - lastOcrSentAt >= 9000L) {
                        lastOcrText = recognized.take(1400)
                        lastOcrSentAt = now
                        LiveService.sendCameraOcrText(lastOcrText, confidence)
                        runOnUiThread {
                            status?.text = "📖 বাংলা লেখা শনাক্ত · বানান ও ছবির সঙ্গে মিলিয়ে দেখা হচ্ছে"
                        }
                    }
                } catch (e: Exception) {
                    runOnUiThread { status?.text = "OCR বিশ্লেষণে সমস্যা · ক্যামেরা Live চালু আছে" }
                } finally {
                    try { copy.recycle() } catch (_: Exception) {}
                    ocrBusy.set(false)
                }
            }
        } catch (_: Exception) {
            try { copy.recycle() } catch (_: Exception) {}
            ocrBusy.set(false)
        }
    }

    private fun releaseCamera() {
        streaming = false''',
"insert Bengali OCR engine")

s = once(s,
'''    override fun onDestroy() { releaseCamera(); super.onDestroy() }
}
class LiveService : Service() {''',
'''    override fun onDestroy() {
        releaseCamera()
        ocrExecutor.shutdownNow()
        try { ocrApi?.recycle() } catch (_: Exception) {}
        ocrApi = null
        super.onDestroy()
    }
}
class LiveService : Service() {''',
"release OCR resources")

# Strong spelling-first, teacher-style instruction for all Live Camera sessions.
old_prompt = "ব্যবহারকারী Live Camera চালু করেছেন এবং ভয়েসে প্রশ্ন করতে পারেন। ক্যামেরার ধারাবাহিক ফ্রেম ও ব্যবহারকারীর Live কথাকে একই প্রসঙ্গ হিসেবে বিবেচনা করো। ব্যবহারকারী যা জানতে চান, দৃশ্যমান বইয়ের লেখা, অঙ্ক, চিত্র বা বস্তু থেকে প্রাসঙ্গিক অংশ শনাক্ত করে বাংলায় ধাপে ধাপে বোঝাও। গণনা পুনরায় যাচাই করো, দৃশ্যের পরিবর্তন লক্ষ্য করো, এবং কোনো লেখা/বস্তু স্পষ্ট না হলে অনুমান না করে সীমাবদ্ধতা জানাও। ব্যবহারকারী প্রশ্ন না করলে অপ্রয়োজনীয়ভাবে প্রতিটি ফ্রেম বর্ণনা করবে না।"
new_prompt = "তুমি এখন একজন ধৈর্যশীল, পেশাদার বাংলা বিষয়-শিক্ষক। ব্যবহারকারী Live Camera চালু করেছেন এবং ভয়েসে প্রশ্ন করতে পারেন। ক্যামেরার ফ্রেম, অন-ডিভাইস বাংলা OCR-এর সম্ভাব্য লেখা এবং ব্যবহারকারীর Live কথাকে একই প্রসঙ্গ হিসেবে বিবেচনা করো। বইয়ের লেখা পড়ানোর সময় বাধ্যতামূলকভাবে এই ক্রম অনুসরণ করো: (১) আগে পৃষ্ঠার দিক ও দৃশ্যমানতা যাচাই করো; (২) শিরোনাম/বাক্যটি চোখে দেখে অক্ষর ও কারচিহ্ন মিলিয়ে পড়ো; (৩) OCR ফলকে শুধু সহায়ক প্রার্থী হিসেবে ধরো, ছবির সঙ্গে অমিল হলে OCR-কে চূড়ান্ত সত্য বলবে না; (৪) সন্দেহযুক্ত শব্দ হলে ধীরে অক্ষর/ধ্বনি ধরে বানান করো, তারপর যুক্তাক্ষর, কারচিহ্ন ও শব্দাংশ মিলিয়ে পুরো শব্দ বলো—যেমন ‘সু-খু = সুখু’, ‘দু-খু = দুখু’; (৫) পুরো শব্দ ও বাক্য আবার পড়ে নিশ্চিত হও; (৬) তারপর সহজ বাংলায় অর্থ, উদাহরণ ও ধাপে ধাপে ব্যাখ্যা দাও; (৭) শেষে একটি ছোট বোঝাপড়ার প্রশ্ন করো। একই শব্দ OCR ও ছবিতে না মিললে নিজে থেকে বেছে নিও না—ব্যবহারকারীকে পরিষ্কার, সোজা ও কাছে থেকে ছবি নিতে বলো। কোনো অক্ষর অস্পষ্ট হলে স্পষ্টভাবে বলো কোন অংশটি পড়া যাচ্ছে না; কখনো অনুমান করে বানানো শব্দ শেখাবে না। অঙ্কে প্রতিটি ধাপ ও ফল পুনরায় যাচাই করো। ব্যবহারকারী প্রশ্ন না করলে প্রতিটি ফ্রেম বর্ণনা করবে না।"
s = once(s, old_prompt, new_prompt, "spelling-first teacher prompt")

# Deliver OCR text as a cautious candidate in the same Live conversation.
s = once(s,
'''        fun stopCameraStream() { cameraStreamEnabled = false }
        fun sendCameraStreamFrame(base64: String): Boolean {''',
'''        fun stopCameraStream() { cameraStreamEnabled = false }
        fun sendCameraOcrText(text: String, confidence: Int): Boolean {
            val service = activeInstance ?: return false
            if (!cameraStreamEnabled || !service.run || !service.ready || service.inMandatoryBreak) return false
            val candidate = text.trim().take(1400)
            if (candidate.isBlank()) return false
            val prompt = "ক্যামেরা থেকে অন-ডিভাইস বাংলা OCR-এর একটি সম্ভাব্য পাঠ পাওয়া গেছে (confidence $confidence/100):\\n$candidate\\nএটি ভুল হতে পারে; চূড়ান্ত পাঠ নয়। বর্তমান ছবির অক্ষর, কারচিহ্ন ও যুক্তাক্ষরের সঙ্গে প্রতিটি শব্দ মিলিয়ে দেখো। আগে সন্দেহযুক্ত শব্দ বানান করে পড়ো, তারপর সঠিক মনে হলে পুরো বাক্য পড়িয়ে অর্থ বোঝাও। OCR ও ছবির মধ্যে অমিল থাকলে অনুমান কোরো না; অস্পষ্ট অংশটি জানাও এবং পরিষ্কার ছবি চাও।"
            return service.sendProactivePrompt(prompt)
        }
        fun sendCameraStreamFrame(base64: String): Boolean {''',
"send OCR candidate to Live teacher")

SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
print("Build65 Bengali OCR + spelling-first teacher patch applied")
