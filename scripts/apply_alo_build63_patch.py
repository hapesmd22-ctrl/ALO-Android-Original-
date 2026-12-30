from pathlib import Path

SRC = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"Build63 {label}: expected exactly one anchor, found {n}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 73", "versionCode = 74", "versionCode")
g = once(g, 'versionName = "62.0-Live-Camera-Study-Assistant"',
         'versionName = "63.0-Live-Camera-Streaming"', "versionName")

start = s.index("/**\n * User-initiated, still-image educational camera.")
end = s.index("\nclass LiveService : Service() {", start)
activity = r'''/**
 * Foreground-only educational live camera. Preview is visible locally and sampled
 * at a bounded 1 FPS for Gemini Live. No recording or background capture is performed.
 */
class LiveCameraStudyActivity : Activity(), android.view.SurfaceHolder.Callback {
    private var camera: android.hardware.Camera? = null
    private var surface: android.view.SurfaceView? = null
    private var status: TextView? = null
    @Volatile private var streaming = false
    private var lastFrameAt = 0L
    private var lastStartAttemptAt = 0L
    private var previewWidth = 640
    private var previewHeight = 480

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.BLACK
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(18, 18, 18, 18)
            setBackgroundColor(android.graphics.Color.rgb(12, 17, 30))
        }
        root.addView(TextView(this).apply {
            text = "📷  LIVE CAMERA · STUDY ASSISTANT\nক্যামেরা চালু থাকলে Leda-র কাছে লাইভ ছবি যাবে। বই বা অঙ্ক ক্যামেরার সামনে রাখো।"
            setTextColor(android.graphics.Color.WHITE); textSize = 17f
            setPadding(8, 8, 8, 14)
        })
        surface = android.view.SurfaceView(this)
        root.addView(surface, LinearLayout.LayoutParams(-1, 0, 1f))
        status = TextView(this).apply {
            text = "ক্যামেরা প্রস্তুত করা হচ্ছে…"; textSize = 15f
            setTextColor(android.graphics.Color.rgb(255, 90, 100))
            setPadding(8, 14, 8, 14)
        }
        root.addView(status)
        root.addView(Button(this).apply {
            text = "■  লাইভ ক্যামেরা বন্ধ করে ফিরে যাও"
            setOnClickListener { releaseCamera(); finish() }
        }, LinearLayout.LayoutParams(-1, -2))
        setContentView(root)
        surface!!.holder.addCallback(this)
        if (checkSelfPermission(android.Manifest.permission.CAMERA) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf(android.Manifest.permission.CAMERA), 6301)
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 6301) {
            if (grantResults.isNotEmpty() && grantResults[0] == android.content.pm.PackageManager.PERMISSION_GRANTED) {
                surface?.holder?.let { if (it.surface.isValid) openCamera(it) }
            } else status?.text = "ক্যামেরা অনুমতি দেওয়া হয়নি।"
        }
    }

    override fun surfaceCreated(holder: android.view.SurfaceHolder) {
        if (checkSelfPermission(android.Manifest.permission.CAMERA) == android.content.pm.PackageManager.PERMISSION_GRANTED) openCamera(holder)
    }
    override fun surfaceChanged(holder: android.view.SurfaceHolder, format: Int, width: Int, height: Int) {}
    override fun surfaceDestroyed(holder: android.view.SurfaceHolder) { releaseCamera() }

    private fun openCamera(holder: android.view.SurfaceHolder) {
        if (camera != null || isFinishing) return
        try {
            val c = android.hardware.Camera.open()
            camera = c
            c.setDisplayOrientation(90)
            val params = c.parameters
            params.previewFormat = android.graphics.ImageFormat.NV21
            val chosen = params.supportedPreviewSizes
                ?.filter { it.width <= 640 && it.height <= 480 }
                ?.maxByOrNull { it.width * it.height }
                ?: params.previewSize
            params.setPreviewSize(chosen.width, chosen.height)
            c.parameters = params
            previewWidth = chosen.width
            previewHeight = chosen.height
            c.setPreviewDisplay(holder)
            val bits = android.graphics.ImageFormat.getBitsPerPixel(android.graphics.ImageFormat.NV21)
            val buffer = ByteArray(previewWidth * previewHeight * bits / 8)
            c.setPreviewCallbackWithBuffer { data, activeCamera ->
                if (data == null || activeCamera == null) return@setPreviewCallbackWithBuffer
                try {
                    val now = android.os.SystemClock.elapsedRealtime()
                    if (!streaming && now - lastStartAttemptAt >= 1500L) {
                        lastStartAttemptAt = now
                        streaming = LiveService.startCameraStream()
                        if (streaming) runOnUiThread {
                            status?.text = "🔴 LIVE · Leda-র কাছে লাইভ ক্যামেরা পাঠানো হচ্ছে"
                            status?.setTextColor(android.graphics.Color.rgb(255, 75, 85))
                        }
                    }
                    if (streaming && now - lastFrameAt >= 1000L) {
                        lastFrameAt = now
                        val yuv = android.graphics.YuvImage(data, android.graphics.ImageFormat.NV21,
                            previewWidth, previewHeight, null)
                        val raw = java.io.ByteArrayOutputStream()
                        if (yuv.compressToJpeg(android.graphics.Rect(0, 0, previewWidth, previewHeight), 62, raw)) {
                            val bitmap = android.graphics.BitmapFactory.decodeByteArray(raw.toByteArray(), 0, raw.size())
                            if (bitmap != null) {
                                val matrix = android.graphics.Matrix().apply { postRotate(90f) }
                                val rotated = android.graphics.Bitmap.createBitmap(bitmap, 0, 0,
                                    bitmap.width, bitmap.height, matrix, true)
                                val out = java.io.ByteArrayOutputStream()
                                rotated.compress(android.graphics.Bitmap.CompressFormat.JPEG, 62, out)
                                if (rotated !== bitmap) rotated.recycle()
                                bitmap.recycle()
                                val encoded = android.util.Base64.encodeToString(out.toByteArray(), android.util.Base64.NO_WRAP)
                                if (!LiveService.sendCameraStreamFrame(encoded)) {
                                    streaming = false
                                    runOnUiThread { status?.text = "Live সংযোগ থেমে গেছে। সংযোগ প্রস্তুত হলে আবার চালু হবে।" }
                                }
                            }
                        }
                    }
                } catch (e: Exception) {
                    streaming = false
                    runOnUiThread { status?.text = "লাইভ ফ্রেম পাঠাতে সমস্যা: " + (e.message ?: "অজানা সমস্যা").take(70) }
                } finally {
                    try { activeCamera.addCallbackBuffer(data) } catch (_: Exception) {}
                }
            }
            c.addCallbackBuffer(buffer)
            c.startPreview()
            status?.text = "ক্যামেরা চালু · Live সংযোগ হচ্ছে…"
            status?.setTextColor(android.graphics.Color.WHITE)
        } catch (e: Exception) {
            releaseCamera()
            status?.text = "ক্যামেরা চালু করা যায়নি: " + (e.message ?: "অজানা সমস্যা").take(90)
        }
    }

    private fun releaseCamera() {
        streaming = false
        LiveService.stopCameraStream()
        try { camera?.setPreviewCallbackWithBuffer(null) } catch (_: Exception) {}
        try { camera?.stopPreview() } catch (_: Exception) {}
        try { camera?.release() } catch (_: Exception) {}
        camera = null
    }
    override fun onPause() { releaseCamera(); super.onPause() }
    override fun onDestroy() { releaseCamera(); super.onDestroy() }
}'''
s = s[:start] + activity + s[end:]

old = '''        fun sendCameraJpeg(base64: String): Boolean {
            if (base64.isBlank() || base64.length > 1800000) return false
            val service = activeInstance ?: return false
            if (!service.run || !service.ready || service.inMandatoryBreak) return false
            service.sendProactivePrompt("শিক্ষামূলক Live Camera থেকে ব্যবহারকারীর অনুরোধে একটি স্থির ছবি পাঠানো হয়েছে। ছবির বইয়ের লেখা, অঙ্ক, চিত্র বা বিষয়বস্তু যতটা স্পষ্ট দেখা যায় ততটাই বিশ্লেষণ করো। অঙ্ক ধাপে ধাপে সমাধান করে ফল পুনরায় যাচাই করো। ছবি বা লেখা অস্পষ্ট হলে অনুমান না করে কোন অংশটি অস্পষ্ট তা জানাও।")
            val payload = JSONObject().put("realtimeInput", JSONObject().put("video", JSONObject()
                .put("mimeType", "image/jpeg").put("data", base64)))
            return service.send(payload.toString())
        }'''
new = '''        @Volatile private var cameraStreamEnabled = false
        fun startCameraStream(): Boolean {
            val service = activeInstance ?: return false
            if (!service.run || !service.ready || service.inMandatoryBreak) return false
            if (cameraStreamEnabled) return true
            val prompt = "ব্যবহারকারী Live Camera চালু করেছেন। এখন ক্যামেরা থেকে ধারাবাহিক লাইভ ফ্রেম আসবে। দৃশ্যমান বইয়ের লেখা, অঙ্ক, বিজ্ঞানচিত্র বা বস্তু পর্যবেক্ষণ করে ব্যবহারকারীর প্রশ্নের উত্তর দাও। অঙ্ক ধাপে ধাপে সমাধান করে ফল যাচাই করো; কোনো লেখা অস্পষ্ট হলে অনুমান না করে তা জানাও।"
            if (!service.sendProactivePrompt(prompt)) return false
            cameraStreamEnabled = true
            return true
        }
        fun stopCameraStream() { cameraStreamEnabled = false }
        fun sendCameraStreamFrame(base64: String): Boolean {
            if (!cameraStreamEnabled || base64.isBlank() || base64.length > 900000) return false
            val service = activeInstance ?: return false
            if (!service.run || !service.ready || service.inMandatoryBreak) {
                cameraStreamEnabled = false
                return false
            }
            val payload = JSONObject().put("realtimeInput", JSONObject().put("video", JSONObject()
                .put("mimeType", "image/jpeg").put("data", base64)))
            return service.send(payload.toString())
        }'''
s = once(s, old, new, "LiveService streaming sender")
SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
print("Build63 foreground Live Camera streaming patch applied")
