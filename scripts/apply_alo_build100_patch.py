from pathlib import Path
import re

ROOT = Path("app/src/main")
MAIN = ROOT / "java/com/alo/app/AloV6.kt"
GRADLE = Path("app/build.gradle.kts")
MANIFEST = ROOT / "AndroidManifest.xml"
TILE = ROOT / "java/com/alo/app/AloQuickSettingsTileService.kt"
GREETING = ROOT / "java/com/alo/app/AloLiveGreeting.kt"

def once(s, old, new, label):
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"Build100 {label}: expected one anchor, found {n}")
    return s.replace(old, new, 1)

def remove_class(s, declaration, label):
    start = s.find(declaration)
    if start < 0:
        raise SystemExit(f"Build100 missing {label}")
    brace = s.find("{", start)
    if brace < 0:
        raise SystemExit(f"Build100 malformed {label}")
    depth = 0
    quote = None
    escaped = False
    for i in range(brace, len(s)):
        c = s[i]
        if quote:
            if escaped: escaped = False
            elif c == "\\" and quote == '"': escaped = True
            elif c == quote: quote = None
            continue
        if c in ('"', "'"):
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                while end < len(s) and s[end] in "\r\n": end += 1
                return s[:start] + s[end:]
    raise SystemExit(f"Build100 unmatched braces in {label}")

main = MAIN.read_text(encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")
manifest = MANIFEST.read_text(encoding="utf-8")
tile = TILE.read_text(encoding="utf-8")

# Remove the complete opt-in wake-word feature and all of its lifecycle hooks.
main = remove_class(main, "class WakeWordService : Service()", "WakeWordService")
row_start = main.find('            row("Hey ALO / Hey Hello Wake Word",')
if row_start < 0:
    raise SystemExit("Build100 could not locate Wake Word settings row")
row_open = main.find("{", row_start)
depth = 0
row_end = -1
for i in range(row_open, len(main)):
    if main[i] == "{": depth += 1
    elif main[i] == "}":
        depth -= 1
        if depth == 0:
            row_end = i + 1
            break
if row_end < 0:
    raise SystemExit("Build100 could not close Wake Word settings row")
if row_end < len(main) and main[row_end] == ",":
    row_end += 1
main = main[:row_start] + main[row_end:]
main = once(
    main,
    'p.edit().putBoolean("localSession", false).putBoolean("wakeword", false)\n',
    'p.edit().putBoolean("localSession", false)\n',
    "logout wake-word preference cleanup"
)
wake_resume = '''        // Keep the user's opt-in wake-word service alive when ALO returns to foreground.
        if (::p.isInitialized && p.getBoolean("localSession", false) && p.getBoolean("wakeword", false) &&
            checkSelfPermission(Manifest.permission.RECORD_AUDIO) == android.content.pm.PackageManager.PERMISSION_GRANTED) {
            try {
                val wakeIntent = Intent(this, WakeWordService::class.java)
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(wakeIntent) else startService(wakeIntent)
            } catch (_: Exception) {}
        }
'''
main = once(main, wake_resume, "", "foreground wake-word restart hook")
manifest = once(manifest, '    <service android:name=".WakeWordService" android:exported="false" android:foregroundServiceType="microphone"/>\n', "", "WakeWordService manifest entry")

# Notification affordance: the user can retry screen-share consent after declining.
notif_anchor = '''        if (sharing) {
            val stopScreenIntent = Intent(this, LiveService::class.java).setAction("screen_stop")
'''
notif_replacement = '''        if (sharing) {
            val stopScreenIntent = Intent(this, LiveService::class.java).setAction("screen_stop")
'''
main = once(main, notif_anchor, notif_replacement, "notification screen-share action anchor")
# Add the not-sharing action after the existing sharing block, before return b.build().
notif_end = '''            b.addAction(android.R.drawable.ic_menu_close_clear_cancel, "স্ক্রিন শেয়ার বন্ধ", stopScreenPending)
        }
        return b.build()
'''
notif_new = '''            b.addAction(android.R.drawable.ic_menu_close_clear_cancel, "স্ক্রিন শেয়ার বন্ধ", stopScreenPending)
        } else {
            val shareIntent = Intent(this, AloScreenShareConsentActivity::class.java)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            val sharePending = PendingIntent.getActivity(this, 804, shareIntent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
            b.addAction(android.R.drawable.ic_menu_view, "স্ক্রিন শেয়ার", sharePending)
        }
        return b.build()
'''
main = once(main, notif_end, notif_new, "Live notification screen-share action")

# Quick Settings activation opens only the Android consent activity, not the main app.
tile_anchor = '''                if (Build.VERSION.SDK_INT >= 26) startForegroundService(intent) else startService(intent)
                pollLiveState()
'''
tile_new = '''                if (Build.VERSION.SDK_INT >= 26) startForegroundService(intent) else startService(intent)
                val consent = Intent(this, AloScreenShareConsentActivity::class.java)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_EXCLUDE_FROM_RECENTS)
                try {
                    startActivityAndCollapse(consent)
                } catch (_: Exception) {
                    // The Live notification also exposes a Screen Share action if OEM policy blocks this launch.
                    setSubtitle("Live চালু · নোটিফিকেশন থেকে Screen Share চাপো")
                    qsTile?.updateTile()
                }
                pollLiveState()
'''
tile = once(tile, tile_anchor, tile_new, "Quick Settings screen-share consent launch")

# Register the short-lived, translucent system-consent activity.
activity = '''    <activity android:name=".AloScreenShareConsentActivity" android:exported="false"
        android:excludeFromRecents="true" android:noHistory="true"
        android:theme="@android:style/Theme.Translucent.NoTitleBar"/>
'''
manifest = once(manifest, '    <service android:name=".LiveService"', activity + '    <service android:name=".LiveService"', "screen-share consent activity registration")

# Replace the Android robotic TTS greeting with Gemini's selected natural voice.
greeting = r'''package com.alo.app

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.os.Handler
import android.os.Looper
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.util.Calendar
import java.util.Locale

object AloLiveGreeting {
    private val main = Handler(Looper.getMainLooper())
    @Volatile private var generation = 0
    @Volatile private var track: AudioTrack? = null

    fun speak(context: Context) {
        val app = context.applicationContext
        val prefs = app.getSharedPreferences("alo", Context.MODE_PRIVATE)
        val key = AloSecretStore.get(app, prefs, "key")
        if (key.isBlank()) return
        val hour = Calendar.getInstance().get(Calendar.HOUR_OF_DAY)
        val options = when (hour) {
            in 5..11 -> listOf("সুপ্রভাত। আলো প্রস্তুত, বলো কীভাবে সাহায্য করব?", "সকালের শুভেচ্ছা। Live Voice চালু হয়েছে, আমি শুনছি।", "নতুন সকাল, নতুন কাজ। আলো প্রস্তুত—বলো কী করতে হবে।", "সুপ্রভাত। তোমার নির্দেশের অপেক্ষায় আছি।")
            in 12..16 -> listOf("শুভ দুপুর। আলো প্রস্তুত, কী কাজে সাহায্য করব?", "Live Voice চালু হয়েছে। বলো, কোথা থেকে শুরু করব?", "দুপুরের শুভেচ্ছা। তোমার কথা শুনছি।", "আলো প্রস্তুত। আজকের কাজটা বলো।")
            in 17..20 -> listOf("শুভ সন্ধ্যা। আলো প্রস্তুত, বলো কী করতে হবে?", "সন্ধ্যার শুভেচ্ছা। Live Voice চালু হয়েছে, শুনছি।", "আলো এখন প্রস্তুত। তোমার পরের নির্দেশ কী?", "শুভ সন্ধ্যা। কীভাবে সাহায্য করতে পারি?")
            else -> listOf("শুভ রাত্রি। আলো প্রস্তুত, প্রয়োজনটা বলো।", "Live Voice চালু হয়েছে। বলো, কী সাহায্য দরকার?", "রাতের নীরবতায়ও আলো প্রস্তুত। তোমার কথা শুনছি।", "আলো চালু হয়েছে। তোমার নির্দেশের অপেক্ষায় আছি।")
        }
        val previous = prefs.getString("alo_live_greeting_last", "").orEmpty()
        val index = prefs.getInt("alo_live_greeting_index", 0).let { Math.floorMod(it, options.size) }
        val selected = if (options[index] == previous) options[(index + 1) % options.size] else options[index]
        prefs.edit().putString("alo_live_greeting_last", selected)
            .putInt("alo_live_greeting_index", (options.indexOf(selected) + 1) % options.size).apply()
        val request = ++generation
        Thread({
            try {
                val quality = prefs.getString("ttsQuality", "natural") ?: "natural"
                val model = if (quality == "fast") "gemini-3.8-flash-lite-tts" else "gemini-3.8-flash-tts"
                val voice = prefs.getString("gv", "Aoede") ?: "Aoede"
                val instruction = "বাংলাদেশি বাংলায় নির্বাচিত নারী voice identity অক্ষুণ্ণ রেখে স্বাভাবিক, উষ্ণ, পরিষ্কার ও সাবলীল কথোপকথনের ভঙ্গিতে বলো। শব্দের উচ্চারণ, স্বাভাবিক intonation, pitch variation এবং বাক্যের মাঝে ছোট বিরতি বজায় রাখো; robotic বা অতিরিক্ত নাটকীয় হবে না। "
                val body = JSONObject()
                    .put("contents", JSONArray().put(JSONObject().put("parts", JSONArray().put(JSONObject().put("text", instruction + selected)))))
                    .put("generationConfig", JSONObject()
                        .put("responseModalities", JSONArray().put("AUDIO"))
                        .put("maxOutputTokens", 512)
                        .put("speechConfig", JSONObject().put("voiceConfig",
                            JSONObject().put("prebuiltVoiceConfig", JSONObject().put("voiceName", voice)))))
                val conn = URL("https://generativelanguage.googleapis.com/v1beta/models/$model:generateContent?key=$key")
                    .openConnection() as HttpURLConnection
                conn.requestMethod = "POST"
                conn.connectTimeout = 12000
                conn.readTimeout = 20000
                conn.doOutput = true
                conn.setRequestProperty("Content-Type", "application/json")
                conn.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
                val status = conn.responseCode
                val stream = if (status in 200..299) conn.inputStream else conn.errorStream
                val response = stream?.bufferedReader()?.use { it.readText() }.orEmpty()
                conn.disconnect()
                if (status !in 200..299 || request != generation) return@Thread
                val root = JSONObject(response)
                val parts = root.optJSONArray("candidates")?.optJSONObject(0)
                    ?.optJSONObject("content")?.optJSONArray("parts") ?: return@Thread
                var encoded: String? = null
                for (i in 0 until parts.length()) {
                    val data = parts.optJSONObject(i)?.optJSONObject("inlineData")
                    if (data != null) { encoded = data.optString("data", null); if (!encoded.isNullOrBlank()) break }
                }
                val pcm = Base64.decode(encoded ?: return@Thread, Base64.DEFAULT)
                if (pcm.isEmpty() || request != generation) return@Thread
                val audio = AudioTrack.Builder()
                    .setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
                    .setAudioFormat(AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                        .setSampleRate(24000).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                    .setBufferSizeInBytes(pcm.size.coerceAtLeast(4096))
                    .setTransferMode(AudioTrack.MODE_STATIC).build()
                if (request != generation) { audio.release(); return@Thread }
                track = audio
                audio.write(pcm, 0, pcm.size)
                audio.play()
                val frames = pcm.size / 2
                while (request == generation && audio.playbackHeadPosition < frames) Thread.sleep(60)
                try { audio.stop() } catch (_: Exception) {}
                audio.release()
                if (track === audio) track = null
            } catch (_: Exception) {
                // Do not fall back to Android TTS: a robotic greeting is specifically unwanted.
            }
        }, "ALO-Natural-Live-Greeting").start()
    }

    @Synchronized
    fun stop() {
        generation++
        val old = track
        track = null
        try { old?.pause(); old?.flush(); old?.stop(); old?.release() } catch (_: Exception) {}
    }
}
'''
GREETING.write_text(greeting, encoding="utf-8")

# Activity launches the Android-owned consent sheet; screen capture starts only on approval.
consent = r'''package com.alo.app

import android.app.Activity
import android.content.Intent
import android.media.projection.MediaProjectionManager
import android.os.Build
import android.os.Bundle

class AloScreenShareConsentActivity : Activity() {
    private var requested = false

    @Suppress("DEPRECATION")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (savedInstanceState?.getBoolean("requested", false) == true) {
            finish()
            return
        }
        requested = true
        try {
            val manager = getSystemService(MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
            startActivityForResult(manager.createScreenCaptureIntent(), REQUEST_CAPTURE)
        } catch (_: Exception) {
            finish()
        }
    }

    @Suppress("DEPRECATION")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == REQUEST_CAPTURE && resultCode == RESULT_OK && data != null) {
            try {
                val service = Intent(this, LiveService::class.java)
                    .setAction("screen")
                    .putExtra("rc", resultCode)
                    .putExtra("data", data)
                if (Build.VERSION.SDK_INT >= 26) startForegroundService(service) else startService(service)
            } catch (_: Exception) {}
        }
        finish()
    }

    override fun onSaveInstanceState(outState: Bundle) {
        outState.putBoolean("requested", requested)
        super.onSaveInstanceState(outState)
    }

    companion object { private const val REQUEST_CAPTURE = 100 }
}
'''
(ROOT / "java/com/alo/app/AloScreenShareConsentActivity.kt").write_text(consent, encoding="utf-8")

gradle = once(gradle, "versionCode = 110", "versionCode = 111", "versionCode")
gradle = once(gradle, 'versionName = "99.0-Live-Voice-Quick-Panel"', 'versionName = "100.0-Live-Voice-Natural-Greeting-Screen-Share"', "versionName")

MAIN.write_text(main, encoding="utf-8")
GRADLE.write_text(gradle, encoding="utf-8")
MANIFEST.write_text(manifest, encoding="utf-8")
TILE.write_text(tile, encoding="utf-8")
print("Build100 Wake Word removal, Gemini natural greeting and explicit MediaProjection consent flow applied.")
