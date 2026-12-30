from pathlib import Path
import re

SRC = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
MANIFEST = Path("app/src/main/AndroidManifest.xml")
s = SRC.read_text(encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")
m = MANIFEST.read_text(encoding="utf-8")

def once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"Build62 {label}: expected exactly one anchor, found {n}")
    return text.replace(old, new, 1)

g = once(g, "versionCode = 72", "versionCode = 73", "versionCode")
g = once(g, 'versionName = "61.0-Live-Greeting-Creator-Entry"',
         'versionName = "62.0-Live-Camera-Study-Assistant"', "versionName")

# Register the running Live service instance and expose a narrow, session-gated image path.
s = once(s, "class LiveService : Service() {\n    companion object {\n",
         "class LiveService : Service() {\n    companion object {\n        @Volatile private var activeInstance: LiveService? = null\n        fun sendCameraJpeg(base64: String): Boolean {\n            if (base64.isBlank() || base64.length > 1800000) return false\n            val service = activeInstance ?: return false\n            if (!service.run || !service.ready || service.inMandatoryBreak) return false\n            service.sendProactivePrompt(\"শিক্ষামূলক Live Camera থেকে ব্যবহারকারীর অনুরোধে একটি স্থির ছবি পাঠানো হয়েছে। ছবির বইয়ের লেখা, অঙ্ক, চিত্র বা বিষয়বস্তু যতটা স্পষ্ট দেখা যায় ততটাই বিশ্লেষণ করো। অঙ্ক ধাপে ধাপে সমাধান করে ফল পুনরায় যাচাই করো। ছবি বা লেখা অস্পষ্ট হলে অনুমান না করে কোন অংশটি অস্পষ্ট তা জানাও।\")\n            val payload = JSONObject().put(\"realtimeInput\", JSONObject().put(\"video\", JSONObject()\n                .put(\"mimeType\", \"image/jpeg\").put(\"data\", base64)))\n            return service.send(payload.toString())\n        }\n",
         "LiveService camera sender")
s = once(s, "    override fun onStartCommand(i: Intent?, f: Int, id: Int): Int {\n",
         "    override fun onStartCommand(i: Intent?, f: Int, id: Int): Int {\n        activeInstance = this\n",
         "LiveService active instance registration")
s = once(s, "    override fun onDestroy() { if (run) stopAll(true); super.onDestroy() }",
         "    override fun onDestroy() { if (activeInstance === this) activeInstance = null; if (run) stopAll(true); super.onDestroy() }",
         "LiveService active instance cleanup")
s = once(s, '        root.addView(btn("▣  Live Screen Share", CARD) { if (gl) shareScreen() else toast("আগে Gemini Live Conversation শুরু করো") }, lp(6))',
         '        root.addView(btn("📷  Live Camera · Study Assistant", CARD) {\n            if (!gl) { toast("আগে Gemini Live Conversation শুরু করো"); return@btn }\n            startActivity(Intent(this, LiveCameraStudyActivity::class.java))\n        }, lp(6))\n        root.addView(btn("▣  Live Screen Share", CARD) { if (gl) shareScreen() else toast("আগে Gemini Live Conversation শুরু করো") }, lp(6))',
         "Live Camera entry")
s = once(s, "class LiveService : Service() {",
         r'''/**
 * User-initiated, still-image educational camera. The camera is opened only while this
 * visible Activity is in the foreground; capture and transmission require an explicit tap.
 */
class LiveCameraStudyActivity : Activity(), android.view.SurfaceHolder.Callback {
    private var camera: android.hardware.Camera? = null
    private var surface: android.view.SurfaceView? = null
    private var status: TextView? = null
    private var capture: Button? = null
    private var permissionPending = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.BLACK
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(18, 18, 18, 18)
            setBackgroundColor(android.graphics.Color.rgb(12, 17, 30))
        }
        root.addView(TextView(this).apply {
            text = "📷  LIVE CAMERA · STUDY ASSISTANT\nবই, অঙ্ক বা চিত্র ক্যামেরায় দেখাও। ছবি পাঠাতে Capture & Ask চাপো।"
            setTextColor(android.graphics.Color.WHITE); textSize = 17f
            setPadding(8, 8, 8, 14)
        })
        surface = android.view.SurfaceView(this)
        root.addView(surface, LinearLayout.LayoutParams(-1, 0, 1f))
        status = TextView(this).apply {
            text = "ক্যামেরা প্রস্তুত করা হচ্ছে…"; textSize = 14f
            setTextColor(android.graphics.Color.WHITE); setPadding(8, 12, 8, 12)
        }
        root.addView(status)
        capture = Button(this).apply {
            text = "📸  Capture & Ask Leda"
            isEnabled = false
            setOnClickListener { captureAndSend() }
        }
        root.addView(capture, LinearLayout.LayoutParams(-1, -2))
        root.addView(Button(this).apply {
            text = "ক্যামেরা বন্ধ করে ফিরে যাও"
            setOnClickListener { releaseCamera(); finish() }
        }, LinearLayout.LayoutParams(-1, -2))
        setContentView(root)
        surface!!.holder.addCallback(this)
        if (checkSelfPermission(android.Manifest.permission.CAMERA) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            permissionPending = true
            requestPermissions(arrayOf(android.Manifest.permission.CAMERA), 6201)
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 6201) {
            permissionPending = false
            if (grantResults.isNotEmpty() && grantResults[0] == android.content.pm.PackageManager.PERMISSION_GRANTED) {
                surface?.holder?.let { if (it.surface.isValid) openCamera(it) }
            } else {
                status?.text = "ক্যামেরা অনুমতি দেওয়া হয়নি।"; capture?.isEnabled = false
            }
        }
    }

    override fun surfaceCreated(holder: android.view.SurfaceHolder) {
        if (!permissionPending && checkSelfPermission(android.Manifest.permission.CAMERA) == android.content.pm.PackageManager.PERMISSION_GRANTED) openCamera(holder)
    }
    override fun surfaceChanged(holder: android.view.SurfaceHolder, format: Int, width: Int, height: Int) {}
    override fun surfaceDestroyed(holder: android.view.SurfaceHolder) { releaseCamera() }

    private fun openCamera(holder: android.view.SurfaceHolder) {
        if (camera != null || isFinishing) return
        try {
            val c = android.hardware.Camera.open()
            camera = c
            c.setDisplayOrientation(90)
            c.setPreviewDisplay(holder)
            c.startPreview()
            status?.text = "ক্যামেরা চালু। ছবি পাঠাতে Capture & Ask চাপো।"
            capture?.isEnabled = true
        } catch (e: Exception) {
            releaseCamera()
            status?.text = "ক্যামেরা চালু করা যায়নি: " + (e.message ?: "অজানা সমস্যা").take(90)
        }
    }

    private fun captureAndSend() {
        val c = camera ?: run { status?.text = "ক্যামেরা প্রস্তুত নয়।"; return }
        capture?.isEnabled = false
        status?.text = "ছবি তোলা হচ্ছে…"
        try {
            c.takePicture(null, null) { bytes, active ->
                try {
                    val bitmap = android.graphics.BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
                    if (bitmap == null) {
                        status?.text = "ছবি পড়া যায়নি। আবার চেষ্টা করো।"
                    } else {
                        val scaled = if (bitmap.width > 1280 || bitmap.height > 1280) {
                            val factor = minOf(1280f / bitmap.width, 1280f / bitmap.height)
                            android.graphics.Bitmap.createScaledBitmap(bitmap, (bitmap.width * factor).toInt().coerceAtLeast(1),
                                (bitmap.height * factor).toInt().coerceAtLeast(1), true)
                        } else bitmap
                        val out = java.io.ByteArrayOutputStream()
                        scaled.compress(android.graphics.Bitmap.CompressFormat.JPEG, 78, out)
                        if (scaled !== bitmap) scaled.recycle()
                        bitmap.recycle()
                        val encoded = android.util.Base64.encodeToString(out.toByteArray(), android.util.Base64.NO_WRAP)
                        val sent = LiveService.sendCameraJpeg(encoded)
                        status?.text = if (sent) "ছবি Live-এ পাঠানো হয়েছে। Leda-কে প্রশ্ন করো।"
                            else "Live session প্রস্তুত নয় বা ছবি পাঠানো যায়নি। Live Conversation চালু আছে কি না দেখো।"
                    }
                } catch (e: Exception) {
                    status?.text = "ছবি পাঠানো যায়নি: " + (e.message ?: "অজানা সমস্যা").take(80)
                } finally {
                    try { active.startPreview() } catch (_: Exception) {}
                    capture?.isEnabled = camera != null
                }
            }
        } catch (e: Exception) {
            status?.text = "ছবি তোলা যায়নি: " + (e.message ?: "অজানা সমস্যা").take(80)
            capture?.isEnabled = true
        }
    }

    private fun releaseCamera() {
        capture?.isEnabled = false
        try { camera?.stopPreview() } catch (_: Exception) {}
        try { camera?.release() } catch (_: Exception) {}
        camera = null
    }
    override fun onPause() { releaseCamera(); super.onPause() }
    override fun onDestroy() { releaseCamera(); super.onDestroy() }
}

class LiveService : Service() {''', "Live Camera activity insertion")

if ('android.permission.CAMERA' not in m):
    m = once(m, '<application', '    <uses-permission android:name="android.permission.CAMERA" />\n    <application', "camera permission")
activity = '<activity android:name=".LiveCameraStudyActivity" android:exported="false" android:screenOrientation="portrait" />'
if "LiveCameraStudyActivity" not in m:
    m = once(m, "</application>", "        " + activity + "\n    </application>", "camera activity manifest registration")

SRC.write_text(s, encoding="utf-8")
GRADLE.write_text(g, encoding="utf-8")
MANIFEST.write_text(m, encoding="utf-8")
print("Build62 Live Camera still-capture study assistant applied")
