from pathlib import Path
import re

MAIN = Path("app/src/main/java/com/alo/app/AloV6.kt")
GRADLE = Path("app/build.gradle.kts")
MANIFEST = Path("app/src/main/AndroidManifest.xml")
TILE = Path("app/src/main/java/com/alo/app/AloQuickSettingsTileService.kt")
ICON = Path("app/src/main/res/drawable/alo_tile_icon.xml")

main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")
manifest = MANIFEST.read_text(encoding="utf-8")

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Build98 {label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

# 1. Natural Bengali command variants and truthful notification-shade verification.
old = 'if (text in setOf("স্ক্রিনশট", "স্ক্রিনশট নাও", "স্ক্রিনশট তোলো", "screenshot", "take screenshot", "capture screen")) {'
new = '''if (text in setOf("স্ক্রিনশট", "স্ক্রিনশট নাও", "স্ক্রিনশট তোলো", "screenshot", "take screenshot", "capture screen") ||
            (text.contains("স্ক্রিনশট") && Regex("(নাও|নেও|নিয়ে|তুল|capture|take)").containsMatchIn(text))) {'''
main = once(main, old, new, "natural screenshot command")
old = '''if (text in setOf("টর্চ চালু", "ফ্ল্যাশলাইট চালু", "লাইট চালু", "flashlight on", "torch on") ||
            text in setOf("টর্চ বন্ধ", "ফ্ল্যাশলাইট বন্ধ", "লাইট বন্ধ", "flashlight off", "torch off")) {
            val enabled = text in setOf("টর্চ চালু", "ফ্ল্যাশলাইট চালু", "লাইট চালু", "flashlight on", "torch on")'''
new = '''if (text in setOf("টর্চ চালু", "ফ্ল্যাশলাইট চালু", "লাইট চালু", "flashlight on", "torch on") ||
            text in setOf("টর্চ বন্ধ", "ফ্ল্যাশলাইট বন্ধ", "লাইট বন্ধ", "flashlight off", "torch off") ||
            ((text.contains("ফ্ল্যাশলাইট") || text.contains("টর্চ")) &&
                Regex("(জ্বাল|চালু|on|বন্ধ|নেভ)").containsMatchIn(text))) {
            val enabled = !(text.contains("বন্ধ") || text.contains("নেভ") || text.contains("off"))'''
main = once(main, old, new, "natural flashlight commands")

old = '''            val ok = AloAccess.global(AccessibilityService.GLOBAL_ACTION_NOTIFICATIONS)
            announce(if (ok) "নোটিফিকেশন শাটার নামানোর নির্দেশ পাঠিয়েছি।" else "নোটিফিকেশন শাটার খোলা যায়নি। ALO-এর Accessibility অনুমতি পরীক্ষা করো。")'''
new = '''            thread {
                when (AloAccess.notificationShadeAndVerify(true)) {
                    true -> announce("নোটিফিকেশন বার সত্যিই নামানো হয়েছে।")
                    false -> announce("Android নোটিফিকেশন বার নামানোর নির্দেশ গ্রহণ করেনি। Accessibility অনুমতি পরীক্ষা করো।")
                    null -> announce("নোটিফিকেশন বার নামানোর নির্দেশ পাঠিয়েছি, কিন্তু খোলা হয়েছে কি না নিশ্চিত করতে পারিনি।")
                }
            }'''
if old not in main:
    old = old.replace("。", "।")
main = once(main, old, new, "verified notification shade open")
old = '''            val ok = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                AloAccess.global(AccessibilityService.GLOBAL_ACTION_DISMISS_NOTIFICATION_SHADE)
            } else {
                AloAccess.global(AccessibilityService.GLOBAL_ACTION_BACK)
            }
            announce(if (ok) "নোটিফিকেশন শাটার বন্ধ করার নির্দেশ পাঠিয়েছি।" else "শাটার বন্ধ করা যায়নি।")'''
new = '''            thread {
                when (AloAccess.notificationShadeAndVerify(false)) {
                    true -> announce("নোটিফিকেশন বার সত্যিই বন্ধ হয়েছে।")
                    false -> announce("নোটিফিকেশন বার বন্ধ করার নির্দেশ কার্যকর হয়নি।")
                    null -> announce("বন্ধ করার নির্দেশ পাঠিয়েছি, কিন্তু বন্ধ হয়েছে কি না নিশ্চিত করতে পারিনি।")
                }
            }'''
main = once(main, old, new, "verified notification shade close")

# Add a bounded state check based on Accessibility window transition events.
global_anchor = '''        fun global(a: Int): Boolean {
            val service = inst ?: return false
            return try { service.performGlobalAction(a) } catch (_: Exception) { false }
        }
'''
global_add = '''        fun global(a: Int): Boolean {
            val service = inst ?: return false
            return try { service.performGlobalAction(a) } catch (_: Exception) { false }
        }

        // A dispatched global action is not proof that Android changed the UI.
        // Verify the SystemUI window transition and return null when the OEM exposes no reliable event.
        fun notificationShadeAndVerify(show: Boolean): Boolean? {
            val service = inst ?: return null
            val startSeq = windowChangeSeq
            val action = if (show) AccessibilityService.GLOBAL_ACTION_NOTIFICATIONS
                else if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S)
                    AccessibilityService.GLOBAL_ACTION_DISMISS_NOTIFICATION_SHADE
                else AccessibilityService.GLOBAL_ACTION_BACK
            if (!global(action)) return false
            val deadline = SystemClock.elapsedRealtime() + 1800L
            while (SystemClock.elapsedRealtime() < deadline) {
                if (windowChangeSeq > startSeq) {
                    val pkg = lastWindowChangePackage.lowercase(Locale.ROOT)
                    if (show && pkg.contains("systemui")) return true
                    if (!show && pkg.isNotBlank() && !pkg.contains("systemui")) return true
                }
                try {
                    val systemUiVisible = service.windows.any { window ->
                        val root = window.root
                        root != null && root.isVisibleToUser &&
                            root.packageName?.toString()?.contains("com.android.systemui", true) == true
                    }
                    if (show && systemUiVisible && windowChangeSeq > startSeq) return true
                } catch (_: Exception) {}
                SystemClock.sleep(100L)
            }
            return null
        }
'''
main = once(main, global_anchor, global_add, "notification shade state verifier")

# 2. Strengthen existing Hey ALO service; preserve foreground-service opt-in and add Hey Hello.
start = main.find("class WakeWordService : Service()")
brace_start = main.find("{", start)
if start < 0 or brace_start < 0:
    raise SystemExit("Build98 could not locate WakeWordService class body")
depth = 0
end = -1
for pos in range(brace_start, len(main)):
    if main[pos] == "{":
        depth += 1
    elif main[pos] == "}":
        depth -= 1
        if depth == 0:
            end = pos + 1
            break
if end < 0:
    raise SystemExit("Build98 could not find the end of WakeWordService")

wake = r'''class WakeWordService : Service() {
    private val handler = Handler(Looper.getMainLooper())
    private var recognizer: SpeechRecognizer? = null
    @Volatile private var active = false
    @Volatile private var triggered = false
    private var retryDelayMs = 650L
    private val restartTask = Runnable { if (active && !triggered) beginListening() }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        val channelId = "alo_wake"
        if (Build.VERSION.SDK_INT >= 26) {
            getSystemService(NotificationManager::class.java).createNotificationChannel(
                NotificationChannel(channelId, "আলো Wake Word", NotificationManager.IMPORTANCE_LOW)
            )
        }
        val stopIntent = Intent(this, WakeWordService::class.java).setAction("stop")
        val stopPending = PendingIntent.getService(this, 801, stopIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val notification = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, channelId)
            else Notification.Builder(this)
        startForeground(8, notification.setContentTitle("Hey ALO সক্রিয়")
            .setContentText("‘Hey ALO’ বা ‘Hey Hello’ বললে Live Voice চালু হবে")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_media_pause, "Wake Word বন্ধ", stopPending).build())
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == "stop") {
            getSharedPreferences("alo", MODE_PRIVATE).edit().putBoolean("wakeword", false).apply()
            stopSelf()
            return START_NOT_STICKY
        }
        val prefs = getSharedPreferences("alo", MODE_PRIVATE)
        if (!prefs.getBoolean("localSession", false) || !prefs.getBoolean("wakeword", false)) {
            stopSelf()
            return START_NOT_STICKY
        }
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            prefs.edit().putBoolean("wakeword", false).apply()
            stopSelf()
            return START_NOT_STICKY
        }
        if (!active) {
            active = true
            triggered = false
            beginListening()
        }
        return START_STICKY
    }

    private fun normalizeWakeText(value: String): String =
        value.lowercase(Locale.ROOT).replace(Regex("[^\\p{L}\\p{N}\\s]"), " ")
            .replace(Regex("\\s+"), " ").trim()

    private fun matchesWakeWord(value: String): Boolean {
        val heard = normalizeWakeText(value)
        val phrases = listOf(
            "hey alo", "hey all o", "hey allo", "hey hello", "hey halo",
            "হেই আলো", "হে আলো", "এই আলো", "হ্যালো আলো", "হেই হ্যালো", "হে হ্যালো"
        )
        return phrases.any { heard.contains(it) }
    }

    private fun acceptWakeWord(heard: String): Boolean {
        if (!active || triggered || !matchesWakeWord(heard)) return false
        triggered = true
        active = false
        handler.removeCallbacksAndMessages(null)
        try { recognizer?.cancel() } catch (_: Exception) {}
        val prefs = getSharedPreferences("alo", MODE_PRIVATE)
        if (!AloSecretStore.get(this, prefs, "key").isBlank()) {
            try {
                val liveIntent = Intent(this, LiveService::class.java).setAction("start")
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(liveIntent) else startService(liveIntent)
            } catch (_: Exception) {
                // Do not claim that Live Voice started when Android rejects the service launch.
                prefs.edit().putBoolean("wakeword_last_start_failed", true).apply()
            }
        } else {
            val launch = packageManager.getLaunchIntentForPackage(packageName)
            launch?.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
                ?.let { try { startActivity(it) } catch (_: Exception) {} }
        }
        stopSelf()
        return true
    }

    private fun scheduleRestart(delay: Long = retryDelayMs) {
        if (!active || triggered) return
        retryDelayMs = (delay * 3 / 2).coerceIn(650L, 4000L)
        handler.removeCallbacks(restartTask)
        handler.postDelayed(restartTask, delay.coerceIn(500L, 5000L))
    }

    private fun beginListening() {
        if (!active || triggered) return
        try {
            if (!SpeechRecognizer.isRecognitionAvailable(this)) {
                scheduleRestart(3000L)
                return
            }
            try { recognizer?.cancel(); recognizer?.destroy() } catch (_: Exception) {}
            recognizer = SpeechRecognizer.createSpeechRecognizer(this).apply {
                setRecognitionListener(object : RecognitionListener {
                    override fun onResults(results: Bundle) {
                        if (!active || triggered) return
                        val heard = results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                            ?.joinToString(" ") { it.trim() }.orEmpty()
                        if (!acceptWakeWord(heard)) {
                            retryDelayMs = 650L
                            scheduleRestart(350L)
                        }
                    }
                    override fun onPartialResults(partialResults: Bundle?) {
                        if (!active || triggered || partialResults == null) return
                        val heard = partialResults.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                            ?.joinToString(" ") { it.trim() }.orEmpty()
                        acceptWakeWord(heard)
                    }
                    override fun onError(error: Int) {
                        if (!active || triggered) return
                        if (error == SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS) {
                            getSharedPreferences("alo", MODE_PRIVATE).edit().putBoolean("wakeword", false).apply()
                            stopSelf()
                        } else {
                            scheduleRestart(if (error == SpeechRecognizer.ERROR_RECOGNIZER_BUSY) 1600L else retryDelayMs)
                        }
                    }
                    override fun onReadyForSpeech(params: Bundle?) { retryDelayMs = 650L }
                    override fun onBeginningOfSpeech() {}
                    override fun onRmsChanged(rmsdB: Float) {}
                    override fun onBufferReceived(buffer: ByteArray?) {}
                    override fun onEndOfSpeech() {}
                    override fun onEvent(eventType: Int, params: Bundle?) {}
                })
                startListening(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE, "bn-BD")
                    .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
                    .putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3))
            }
        } catch (_: Exception) {
            scheduleRestart(1500L)
        }
    }

    override fun onDestroy() {
        active = false
        triggered = true
        handler.removeCallbacksAndMessages(null)
        try { recognizer?.cancel(); recognizer?.destroy() } catch (_: Exception) {}
        recognizer = null
        super.onDestroy()
    }
}

'''
main = main[:start] + wake + main[end:]

# Surface the second wake phrase and explain the one-time Quick Settings tile add step.
main = once(
    main,
    'row("Hey ALO Wake Word", if (p.getBoolean("wakeword", false)) "চালু · ‘Hey Alo’ বা ‘হেই আলো’ বললে Live Voice শুরু হবে" else "বন্ধ · চালু করলে নোটিফিকেশনসহ মাইক্রোফোন শুনবে") {',
    'row("Hey ALO / Hey Hello Wake Word", if (p.getBoolean("wakeword", false)) "চালু · ‘Hey ALO’, ‘Hey Hello’ বা ‘হেই আলো’ বললে Live Voice শুরু হবে" else "বন্ধ · চালু করলে নোটিফিকেশনসহ মাইক্রোফোন শুনবে") {',
    "wake-word settings label"
)
main = once(
    main,
    '            row("লাইভ স্ক্রিন শেয়ার", "Live Voice চলাকালে স্ক্রিন শেয়ারের অনুমতি")',
    '            row("ALO Quick Settings Tile", "নোটিফিকেশন প্যানেলের Edit tiles থেকে ALO যোগ করে অ্যাপ না খুলেই Flashlight চালু/বন্ধ করো") { toast("নোটিফিকেশন প্যানেল নামিয়ে Edit tiles বা পেন্সিল চাপো, তারপর ALO টাইলটি যোগ করো।") },\n            row("লাইভ স্ক্রিন শেয়ার", "Live Voice চলাকালে স্ক্রিন শেয়ারের অনুমতি")',
    "Quick Settings tile help row"
)

# 3. Build the user-addable Android Quick Settings ALO flashlight tile.
tile = r'''package com.alo.app

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.hardware.camera2.CameraManager
import android.os.Handler
import android.os.Looper
import android.service.quicksettings.Tile
import android.service.quicksettings.TileService

class AloQuickSettingsTileService : TileService() {
    private val main = Handler(Looper.getMainLooper())
    private var camera: CameraManager? = null
    private var cameraId: String? = null
    @Volatile private var torchOn = false
    private var callback: CameraManager.TorchCallback? = null

    override fun onTileAdded() {
        super.onTileAdded()
        renderTile()
    }

    override fun onStartListening() {
        super.onStartListening()
        camera = getSystemService(CameraManager::class.java)
        resolveCamera()
        if (callback == null) {
            callback = object : CameraManager.TorchCallback() {
                override fun onTorchModeChanged(id: String, enabled: Boolean) {
                    if (id == cameraId) {
                        torchOn = enabled
                        renderTile()
                    }
                }
                override fun onTorchModeUnavailable(id: String) {
                    if (id == cameraId) {
                        main.post {
                            qsTile?.state = Tile.STATE_UNAVAILABLE
                            qsTile?.subtitle = "Flashlight unavailable"
                            qsTile?.updateTile()
                        }
                    }
                }
            }
            try { camera?.registerTorchCallback(callback ?: return, main) } catch (_: Exception) {}
        }
        renderTile()
    }

    private fun resolveCamera() {
        val manager = camera ?: return
        try {
            cameraId = manager.cameraIdList.firstOrNull { id ->
                manager.getCameraCharacteristics(id).get(
                    android.hardware.camera2.CameraCharacteristics.FLASH_INFO_AVAILABLE
                ) == true &&
                manager.getCameraCharacteristics(id).get(
                    android.hardware.camera2.CameraCharacteristics.LENS_FACING
                ) == android.hardware.camera2.CameraCharacteristics.LENS_FACING_BACK
            } ?: manager.cameraIdList.firstOrNull { id ->
                manager.getCameraCharacteristics(id).get(
                    android.hardware.camera2.CameraCharacteristics.FLASH_INFO_AVAILABLE
                ) == true
            }
        } catch (_: Exception) { cameraId = null }
    }

    override fun onClick() {
        super.onClick()
        if (checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            qsTile?.subtitle = "Open ALO to grant Camera access"
            qsTile?.updateTile()
            packageManager.getLaunchIntentForPackage(packageName)?.let { launch ->
                launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)
                try { startActivityAndCollapse(launch) } catch (_: Exception) {}
            }
            return
        }
        if (cameraId == null) resolveCamera()
        val id = cameraId
        if (id == null) {
            qsTile?.state = Tile.STATE_UNAVAILABLE
            qsTile?.subtitle = "No flashlight found"
            qsTile?.updateTile()
            return
        }
        val target = !torchOn
        qsTile?.subtitle = if (target) "Turning on…" else "Turning off…"
        qsTile?.updateTile()
        Thread {
            val result = try {
                com.alo.app.AloAccess.setTorchAndVerify(applicationContext, target)
            } catch (_: Exception) { false }
            main.post {
                if (result == true) {
                    torchOn = target
                    renderTile()
                } else {
                    qsTile?.subtitle = if (result == false) "Command failed · check camera use" else "State unavailable"
                    qsTile?.updateTile()
                }
            }
        }.start()
    }

    private fun renderTile() {
        main.post {
            val tile = qsTile ?: return@post
            tile.label = "ALO"
            tile.state = if (torchOn) Tile.STATE_ACTIVE else Tile.STATE_INACTIVE
            tile.subtitle = if (torchOn) "Flashlight on" else "Flashlight off"
            if (android.os.Build.VERSION.SDK_INT >= 29) {
                tile.contentDescription = if (torchOn) "ALO flashlight on" else "ALO flashlight off"
            }
            tile.updateTile()
        }
    }

    override fun onStopListening() {
        try { callback?.let { camera?.unregisterTorchCallback(it) } } catch (_: Exception) {}
        callback = null
        super.onStopListening()
    }

    override fun onDestroy() {
        try { callback?.let { camera?.unregisterTorchCallback(it) } } catch (_: Exception) {}
        callback = null
        super.onDestroy()
    }
}
'''
manifest_anchor = '    <service android:name=".WakeWordService" android:exported="false" android:foregroundServiceType="microphone"/>'
manifest_tile = '''    <service
        android:name=".AloQuickSettingsTileService"
        android:label="ALO"
        android:icon="@drawable/alo_tile_icon"
        android:permission="android.permission.BIND_QUICK_SETTINGS_TILE"
        android:exported="true">
        <intent-filter>
            <action android:name="android.service.quicksettings.action.QS_TILE"/>
        </intent-filter>
    </service>
''' + manifest_anchor
manifest = once(manifest, manifest_anchor, manifest_tile, "Quick Settings tile manifest registration")

icon = '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="#FFFFFFFF"
        android:pathData="M9,2h6v2h-6zM12,5a7,7 0,0 0,-4 12.75V21h8v-3.25A7,7 0,0 0,12 5zM10,18h4v1h-4zM12,7a5,5 0,0 1,3 9.0l-1,0.7V17h-4v-0.3l-1,-0.7A5,5 0,0 1,12 7z"/>
</vector>
'''

gradle = once(gradle, "versionCode = 108", "versionCode = 109", "versionCode")
gradle = once(gradle, 'versionName = "97.0-Advanced-Voice-Device-Intelligence"', 'versionName = "98.0-Reliable-Voice-Quick-Controls"', "versionName")

MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
MANIFEST.write_text(manifest, encoding="utf-8")
TILE.parent.mkdir(parents=True, exist_ok=True)
TILE.write_text(tile, encoding="utf-8")
ICON.parent.mkdir(parents=True, exist_ok=True)
ICON.write_text(icon, encoding="utf-8")
print("Build98 reliability, Hey Hello wake-word, ALO Quick Settings tile and version metadata applied.")
